# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze setup
# MAGIC Provisions Delta Lake bronze tables with CDF enabled and auto-optimise turned on.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Parameters

# COMMAND ----------

dbutils = None  # stand-in so this file imports cleanly outside Databricks
CATALOG = "analytics"
SCHEMA = "bronze"

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE CATALOG IF NOT EXISTS ${CATALOG};
# MAGIC CREATE SCHEMA IF NOT EXISTS ${CATALOG}.${SCHEMA};

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS ${CATALOG}.${SCHEMA}.orders_raw (
# MAGIC     order_id    STRING,
# MAGIC     customer_id STRING,
# MAGIC     country     STRING,
# MAGIC     currency    STRING,
# MAGIC     placed_at   TIMESTAMP,
# MAGIC     total       DECIMAL(18,2),
# MAGIC     email       STRING,
# MAGIC     op          STRING,
# MAGIC     event_ts_ms BIGINT,
# MAGIC     _ingest_ts  TIMESTAMP
# MAGIC )
# MAGIC USING DELTA
# MAGIC TBLPROPERTIES (
# MAGIC     delta.enableChangeDataFeed = true,
# MAGIC     delta.autoOptimize.optimizeWrite = true,
# MAGIC     delta.autoOptimize.autoCompact = true
# MAGIC );
