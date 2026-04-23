"""Airflow DAG: drives Databricks Asset Bundle deploy + one-shot backfill.

Emits tasks equivalent to `databricks bundle deploy` + `databricks bundle run`.
Kept stand-alone so this repo remains functional without the airflow DAG-import
infrastructure of the sibling `airflow-multicloud-medallion-platform` repo.
"""

from __future__ import annotations

DAG_ID = "databricks_cdc_backfill"
SCHEDULE = "@weekly"
DEFAULT_ARGS = {"owner": "data-platform", "retries": 2}


def _commands() -> list[str]:
    return [
        "databricks bundle validate --target stage",
        "databricks bundle deploy   --target stage",
        (
            "databricks bundle run daily_medallion_backfill "
            "--target stage --params '{\"lookback_days\":7}'"
        ),
    ]


if __name__ == "__main__":  # pragma: no cover
    for c in _commands():
        print(c)
