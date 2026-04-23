#!/usr/bin/env bash
# Offline check: parse all Asset Bundle YAMLs and assert required keys exist.
set -euo pipefail

python3 - <<'PY'
import pathlib, yaml
root = pathlib.Path(__file__).resolve().parents[1] if False else pathlib.Path('.')
bundle = yaml.safe_load((root / 'databricks.yml').read_text())
assert 'bundle' in bundle and 'targets' in bundle, "missing top-level keys"
for p in root.glob('bundles/**/*.yml'):
    doc = yaml.safe_load(p.read_text())
    assert 'resources' in doc, f"{p} has no 'resources' root"
print("Asset bundle validation: OK")
PY
