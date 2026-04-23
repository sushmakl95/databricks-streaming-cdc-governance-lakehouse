from __future__ import annotations

from src.pyspark.helpers.schema import BRONZE_ORDERS_RAW, SILVER_ORDERS, ddl


def test_bronze_includes_cdf_property():
    sql = ddl(BRONZE_ORDERS_RAW)
    assert "TBLPROPERTIES" in sql
    assert "delta.enableChangeDataFeed" in sql


def test_silver_has_partition_and_cluster():
    sql = ddl(SILVER_ORDERS)
    assert "PARTITIONED BY (ds)" in sql
    assert "CLUSTER BY (country, currency)" in sql


def test_silver_primary_key_non_nullable():
    sql = ddl(SILVER_ORDERS)
    assert "order_id STRING NOT NULL" in sql


def test_every_bronze_column_present():
    sql = ddl(BRONZE_ORDERS_RAW)
    for col in (
        "order_id",
        "customer_id",
        "country",
        "currency",
        "placed_at",
        "total",
        "email",
        "op",
    ):
        assert col in sql
