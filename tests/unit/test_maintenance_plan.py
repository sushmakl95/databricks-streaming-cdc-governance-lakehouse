from __future__ import annotations

from src.pyspark.maintenance.delta_maintenance import generate_maintenance_plan


def test_plan_includes_cluster_optimize_vacuum_in_order():
    plan = generate_maintenance_plan(
        [("silver.orders", ["country", "currency"])],
        retain_hours=240,
    )
    assert len(plan) == 3
    assert plan[0].startswith("ALTER TABLE")
    assert plan[1].startswith("OPTIMIZE")
    assert plan[2].startswith("VACUUM")
    assert "RETAIN 240 HOURS" in plan[2]


def test_plan_for_multiple_tables():
    plan = generate_maintenance_plan(
        [
            ("silver.orders", ["country"]),
            ("gold.orders_daily", ["ds", "country"]),
        ]
    )
    assert len(plan) == 6
