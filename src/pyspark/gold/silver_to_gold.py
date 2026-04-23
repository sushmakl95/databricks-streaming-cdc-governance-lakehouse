"""Silver → Gold aggregation functions (pure)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pyspark.sql import DataFrame


def daily_sales(df: DataFrame) -> DataFrame:
    from pyspark.sql import functions as F

    return (
        df.groupBy("ds", "country", "currency")
        .agg(
            F.countDistinct("order_id").alias("orders"),
            F.sum("total").alias("gmv"),
            F.countDistinct("customer_id").alias("unique_customers"),
        )
        .withColumn("computed_at", F.current_timestamp())
    )
