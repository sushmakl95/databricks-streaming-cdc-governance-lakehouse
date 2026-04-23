"""Chispa-based tests for silver/gold transformation functions.

These need a Spark session (provided by the conftest `spark` fixture). Tests are
skipped if pyspark isn't importable (keeps pure-python CI fast if we ever skip
the Spark install).
"""

from __future__ import annotations

import decimal

import pytest

pytest.importorskip("pyspark")
pytest.importorskip("chispa")

from chispa.dataframe_comparer import assert_df_equality  # noqa: E402

from src.pyspark.gold.silver_to_gold import daily_sales  # noqa: E402
from src.pyspark.silver.bronze_to_silver import clean_and_mask  # noqa: E402


@pytest.fixture(scope="module")
def silver_sample(spark):
    rows = [
        {
            "order_id": "o-1",
            "customer_id": "c-1",
            "country": "us",
            "currency": "usd",
            "placed_at": "2026-04-20 10:00:00",
            "total": decimal.Decimal("100.00"),
            "email": "a@b.com",
        },
        {
            "order_id": "o-2",
            "customer_id": "c-2",
            "country": " in ",
            "currency": "INR",
            "placed_at": "2026-04-20 11:00:00",
            "total": decimal.Decimal("200.00"),
            "email": "c@d.com",
        },
        {
            "order_id": "o-1",  # duplicate on order_id
            "customer_id": "c-1",
            "country": "US",
            "currency": "USD",
            "placed_at": "2026-04-20 10:00:00",
            "total": decimal.Decimal("100.00"),
            "email": "a@b.com",
        },
    ]
    return spark.createDataFrame(rows)


def test_clean_and_mask_drops_duplicates_and_hashes(silver_sample, spark):
    out = clean_and_mask(silver_sample)
    assert out.count() == 2
    countries = {r["country"] for r in out.collect()}
    assert countries == {"US", "IN"}
    assert "email" not in out.columns
    assert "email_hash" in out.columns
    assert "ds" in out.columns


def test_daily_sales_aggregates(spark):
    rows = [
        ("2026-04-20", "US", "USD", "o-1", "c-1", decimal.Decimal("10.00")),
        ("2026-04-20", "US", "USD", "o-2", "c-2", decimal.Decimal("20.00")),
        ("2026-04-20", "IN", "INR", "o-3", "c-3", decimal.Decimal("500.00")),
    ]
    df = spark.createDataFrame(
        rows, ["ds", "country", "currency", "order_id", "customer_id", "total"]
    )
    out = daily_sales(df).drop("computed_at").orderBy("country")
    expected = spark.createDataFrame(
        [
            ("2026-04-20", "IN", "INR", 1, decimal.Decimal("500.00"), 1),
            ("2026-04-20", "US", "USD", 2, decimal.Decimal("30.00"), 2),
        ],
        ["ds", "country", "currency", "orders", "gmv", "unique_customers"],
    ).orderBy("country")
    assert_df_equality(out, expected, ignore_nullable=True)
