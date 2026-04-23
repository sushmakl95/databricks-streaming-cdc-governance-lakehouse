from __future__ import annotations

from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]


def _policies() -> dict:
    return yaml.safe_load((REPO / "configs" / "governance_policies.yml").read_text())


def test_row_filters_cover_gold_mart():
    doc = _policies()
    tables = {rf["table"] for rf in doc["policies"]["row_filters"]}
    assert "analytics.gold.orders_daily" in tables


def test_column_masks_target_silver():
    doc = _policies()
    tables = {cm["table"] for cm in doc["policies"]["column_masks"]}
    assert "analytics.silver.orders" in tables


def test_tag_based_access_has_pii_rule():
    doc = _policies()
    tags = [t["lf_tag"] for t in doc["policies"]["tag_based_access"]]
    assert {"Classification": "PII"} in tags
