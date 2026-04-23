from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _catalog() -> dict:
    return json.loads((REPO / "src" / "polaris" / "catalog.json").read_text())


def test_catalog_has_three_namespaces():
    cat = _catalog()
    names = {ns["name"] for ns in cat["namespaces"]}
    assert names == {"bronze", "silver", "gold"}


def test_grants_reference_valid_namespaces():
    cat = _catalog()
    namespaces = {ns["name"] for ns in cat["namespaces"]}
    for g in cat["grants"]:
        assert g["namespace"] in namespaces


def test_storage_config_points_to_s3():
    cat = _catalog()
    props = cat["properties"]
    assert props["storage.type"] == "S3"
    assert props["default-base-location"].startswith("s3://")
