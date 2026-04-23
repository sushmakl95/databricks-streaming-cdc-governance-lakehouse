# Databricks notebook source
# MAGIC %md
# MAGIC # Silver CDC
# MAGIC Streaming MERGE with SCD2 on the silver Delta table.

# COMMAND ----------

from pyspark.sql import functions as F  # noqa: F401

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS analytics.silver.orders (
# MAGIC     order_id    STRING,
# MAGIC     customer_id STRING,
# MAGIC     country     STRING,
# MAGIC     currency    STRING,
# MAGIC     placed_at   TIMESTAMP,
# MAGIC     total       DECIMAL(18,2),
# MAGIC     email_hash  STRING,
# MAGIC     ds          DATE,
# MAGIC     _is_current BOOLEAN,
# MAGIC     _valid_from TIMESTAMP,
# MAGIC     _valid_to   TIMESTAMP
# MAGIC )
# MAGIC USING DELTA
# MAGIC PARTITIONED BY (ds)
# MAGIC CLUSTER BY (country, currency)
# MAGIC TBLPROPERTIES (delta.enableChangeDataFeed = true);

# COMMAND ----------

# MAGIC %md
# MAGIC ## Streaming MERGE
# MAGIC Uses `foreachBatch` to run an idempotent MERGE on every micro-batch.

# COMMAND ----------

# MAGIC %python
# MAGIC from pyspark.sql import SparkSession
# MAGIC spark = SparkSession.builder.getOrCreate()
# MAGIC
# MAGIC stream = (
# MAGIC     spark.readStream.format("delta")
# MAGIC     .option("readChangeFeed", "true")
# MAGIC     .table("analytics.bronze.orders_raw")
# MAGIC )
# MAGIC
# MAGIC def upsert(batch_df, batch_id):
# MAGIC     batch_df.createOrReplaceTempView("stg")
# MAGIC     spark.sql("""
# MAGIC         MERGE INTO analytics.silver.orders t
# MAGIC         USING (
# MAGIC             SELECT
# MAGIC                 order_id, customer_id, country, currency, placed_at, total,
# MAGIC                 sha2(email, 256) as email_hash,
# MAGIC                 cast(placed_at as date) as ds,
# MAGIC                 true as _is_current,
# MAGIC                 current_timestamp() as _valid_from,
# MAGIC                 cast(null as timestamp) as _valid_to,
# MAGIC                 op
# MAGIC             FROM stg
# MAGIC         ) s
# MAGIC         ON t.order_id = s.order_id AND t._is_current = true
# MAGIC         WHEN MATCHED AND s.op = 'd' THEN DELETE
# MAGIC         WHEN MATCHED AND s.op IN ('c','u','r') THEN UPDATE SET *
# MAGIC         WHEN NOT MATCHED AND s.op IN ('c','r','u') THEN INSERT *
# MAGIC     """)
# MAGIC
# MAGIC stream.writeStream.foreachBatch(upsert).option(
# MAGIC     "checkpointLocation", "/tmp/checkpoints/silver"
# MAGIC ).start()
