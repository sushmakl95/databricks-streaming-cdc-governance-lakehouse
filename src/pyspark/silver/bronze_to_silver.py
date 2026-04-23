"""Pure transformation functions used by the silver step — unit-testable with chispa."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pyspark.sql import DataFrame


def clean_and_mask(df: DataFrame) -> DataFrame:
    from pyspark.sql import functions as F

    return (
        df.withColumn("placed_at", F.to_timestamp("placed_at"))
        .withColumn("ds", F.to_date("placed_at"))
        .withColumn("email_hash", F.sha2(F.col("email"), 256))
        .withColumn("country", F.upper(F.trim("country")))
        .withColumn("currency", F.upper(F.trim("currency")))
        .drop("email")
        .dropDuplicates(["order_id"])
    )
