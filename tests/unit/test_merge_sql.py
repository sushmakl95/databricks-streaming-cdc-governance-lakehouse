from __future__ import annotations

from src.pyspark.helpers.merge_sql import (
    cdc_merge_sql,
    enable_cdf_sql,
    liquid_cluster_sql,
    optimize_zorder_sql,
    scd2_merge_sql,
    time_travel_sql,
    vacuum_sql,
)


def test_cdc_merge_contains_op_branches():
    sql = cdc_merge_sql("silver.orders", "staging.orders_batch", "order_id")
    assert "MERGE INTO silver.orders" in sql
    assert "USING staging.orders_batch" in sql
    assert "WHEN MATCHED AND s.op = 'd' THEN DELETE" in sql
    assert "WHEN MATCHED AND s.op IN ('u', 'r', 'c') THEN UPDATE SET *" in sql
    assert "WHEN NOT MATCHED AND s.op IN ('c', 'r', 'u') THEN INSERT *" in sql


def test_scd2_merge_sets_is_current_false_on_match():
    sql = scd2_merge_sql("silver.orders", "select * from stg", "order_id", ["country", "total"])
    assert "t._is_current = false" in sql
    assert "t._valid_to = current_timestamp()" in sql
    assert "t.country <> s.country OR t.total <> s.total" in sql


def test_optimize_zorder():
    sql = optimize_zorder_sql("silver.orders", ["country", "ds"])
    assert sql == "OPTIMIZE silver.orders ZORDER BY (country, ds)"


def test_vacuum():
    sql = vacuum_sql("silver.orders", 120)
    assert sql == "VACUUM silver.orders RETAIN 120 HOURS"


def test_liquid_cluster():
    sql = liquid_cluster_sql("silver.orders", ["country", "currency"])
    assert sql == "ALTER TABLE silver.orders CLUSTER BY (country, currency)"


def test_enable_cdf():
    assert enable_cdf_sql("bronze.orders_raw").endswith("(delta.enableChangeDataFeed = true)")


def test_time_travel_int():
    assert time_travel_sql("silver.orders", 42) == "SELECT * FROM silver.orders VERSION AS OF 42"


def test_time_travel_timestamp():
    sql = time_travel_sql("silver.orders", "2026-04-10 00:00:00")
    assert "TIMESTAMP AS OF '2026-04-10 00:00:00'" in sql
