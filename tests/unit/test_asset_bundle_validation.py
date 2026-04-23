from __future__ import annotations

from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]


def _load(p: Path) -> dict:
    return yaml.safe_load(p.read_text())


def test_databricks_bundle_structure():
    doc = _load(REPO / "databricks.yml")
    assert doc["bundle"]["name"] == "streaming-cdc-lakehouse"
    assert "dev" in doc["targets"]
    assert "prod" in doc["targets"]
    assert doc["targets"]["dev"]["default"] is True


def test_pipeline_bundle_has_clusters_and_notebooks():
    doc = _load(REPO / "bundles" / "pipelines" / "cdc_pipeline.yml")
    pipeline = doc["resources"]["pipelines"]["cdc_medallion_pipeline"]
    assert pipeline["continuous"] is True
    assert pipeline["edition"] == "ADVANCED"
    libs = pipeline["libraries"]
    assert any("02_silver_cdc.py" in lib["notebook"]["path"] for lib in libs)


def test_job_bundle_has_task_dependencies():
    doc = _load(REPO / "bundles" / "jobs" / "medallion_job.yml")
    job = doc["resources"]["jobs"]["daily_medallion_backfill"]
    task_keys = [t["task_key"] for t in job["tasks"]]
    assert task_keys == ["bronze_backfill", "silver_cdc", "gold_marts", "maintenance"]
    silver = next(t for t in job["tasks"] if t["task_key"] == "silver_cdc")
    assert silver["depends_on"][0]["task_key"] == "bronze_backfill"


@pytest.mark.parametrize(
    "path",
    [
        "dlt_pipelines/bronze_raw.sql",
        "dlt_pipelines/silver_cleaned.sql",
        "dlt_pipelines/gold_aggregated.sql",
    ],
)
def test_dlt_sql_files_exist_and_nonempty(path):
    p = REPO / path
    assert p.exists() and p.stat().st_size > 0
