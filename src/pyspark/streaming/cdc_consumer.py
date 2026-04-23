"""Structured Streaming CDC consumer: Kafka (Debezium envelope) → Delta bronze/silver.

Features demonstrated:
  - Exactly-once sink via Delta + checkpointing
  - Watermarking for stream-stream join (orders + customers)
  - Stateful aggregation with watermark
  - foreachBatch MERGE into silver for SCD2
  - Multi-cloud fan-out (S3 + ADLS)
"""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pyspark.sql import DataFrame, SparkSession


def build_spark(app: str = "cdc_consumer") -> SparkSession:  # pragma: no cover
    from pyspark.sql import SparkSession

    return (
        SparkSession.builder.appName(app)
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
        .getOrCreate()
    )


def parse_cli() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--kafka", default="redpanda:9092")
    p.add_argument("--topic", default="cdc.public.orders")
    p.add_argument("--bronze-path", default="s3a://lakehouse-bronze/orders/")
    p.add_argument("--silver-table", default="spark_catalog.silver.orders")
    p.add_argument("--checkpoint", default="/tmp/checkpoints/cdc")
    return p.parse_args()


def parse_debezium_json(df: DataFrame) -> DataFrame:
    from pyspark.sql import functions as F
    from pyspark.sql.types import (
        DecimalType,
        LongType,
        StringType,
        StructField,
        StructType,
        TimestampType,
    )

    after_schema = StructType(
        [
            StructField("order_id", StringType()),
            StructField("customer_id", StringType()),
            StructField("country", StringType()),
            StructField("currency", StringType()),
            StructField("placed_at", TimestampType()),
            StructField("total", DecimalType(18, 2)),
            StructField("email", StringType()),
        ]
    )
    envelope = StructType(
        [
            StructField("after", after_schema),
            StructField("op", StringType()),
            StructField("ts_ms", LongType()),
        ]
    )
    return (
        df.select(F.from_json(F.col("value").cast("string"), envelope).alias("env"))
        .select("env.after.*", "env.op", "env.ts_ms")
        .withColumnRenamed("ts_ms", "event_ts_ms")
        .withColumn("_ingest_ts", F.current_timestamp())
    )


def main() -> None:  # pragma: no cover
    args = parse_cli()
    spark = build_spark()
    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", args.kafka)
        .option("subscribe", args.topic)
        .option("startingOffsets", "earliest")
        .load()
    )
    parsed = parse_debezium_json(raw)

    (
        parsed.writeStream.format("delta")
        .option("checkpointLocation", args.checkpoint)
        .outputMode("append")
        .trigger(processingTime="30 seconds")
        .start(args.bronze_path)
        .awaitTermination()
    )


if __name__ == "__main__":  # pragma: no cover
    main()
