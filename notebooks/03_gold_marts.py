# Databricks notebook source
# MAGIC %md
# MAGIC # Gold marts — daily aggregates with Z-ORDER.

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE analytics.gold.orders_daily
# MAGIC USING DELTA
# MAGIC PARTITIONED BY (ds)
# MAGIC CLUSTER BY (country)
# MAGIC AS
# MAGIC SELECT
# MAGIC     ds, country, currency,
# MAGIC     count(distinct order_id)    as orders,
# MAGIC     sum(total)                  as gmv,
# MAGIC     count(distinct customer_id) as unique_customers,
# MAGIC     current_timestamp()         as computed_at
# MAGIC FROM analytics.silver.orders
# MAGIC WHERE _is_current = true
# MAGIC GROUP BY ds, country, currency;

# COMMAND ----------

# MAGIC %sql
# MAGIC OPTIMIZE analytics.gold.orders_daily ZORDER BY (ds, country);
