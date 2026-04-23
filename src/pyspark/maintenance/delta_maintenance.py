"""Periodic Delta maintenance: OPTIMIZE + VACUUM + liquid clustering + CDF."""

from __future__ import annotations

from src.pyspark.helpers.merge_sql import (
    liquid_cluster_sql,
    optimize_zorder_sql,
    vacuum_sql,
)


def generate_maintenance_plan(
    tables: list[tuple[str, list[str]]],
    retain_hours: int = 168,
) -> list[str]:
    """Given [(table, zorder_cols), ...], emit ordered maintenance SQL."""
    plan: list[str] = []
    for table, cols in tables:
        plan.append(liquid_cluster_sql(table, cols))
        plan.append(optimize_zorder_sql(table, cols))
        plan.append(vacuum_sql(table, retain_hours))
    return plan


def main() -> None:  # pragma: no cover
    tables = [
        ("spark_catalog.silver.orders", ["country", "currency"]),
        ("spark_catalog.gold.orders_daily", ["ds", "country"]),
    ]
    for stmt in generate_maintenance_plan(tables):
        print(stmt)


if __name__ == "__main__":  # pragma: no cover
    main()
