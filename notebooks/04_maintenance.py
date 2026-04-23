# Databricks notebook source
# MAGIC %md
# MAGIC # Maintenance — OPTIMIZE, VACUUM, and liquid clustering rebalance.

# COMMAND ----------

# MAGIC %sql
# MAGIC OPTIMIZE analytics.silver.orders;
# MAGIC OPTIMIZE analytics.gold.orders_daily ZORDER BY (ds, country);
# MAGIC VACUUM analytics.silver.orders RETAIN 168 HOURS;
# MAGIC VACUUM analytics.gold.orders_daily RETAIN 168 HOURS;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Time-travel sanity check
# MAGIC SELECT count(*) FROM analytics.silver.orders VERSION AS OF 0;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Describe history (last 10 commits)
# MAGIC DESCRIBE HISTORY analytics.silver.orders LIMIT 10;
