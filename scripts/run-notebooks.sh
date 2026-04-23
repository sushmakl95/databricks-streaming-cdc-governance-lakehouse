#!/usr/bin/env bash
# Execute notebooks sequentially against the local spark master.
set -euo pipefail

for nb in notebooks/01_bronze_setup.py notebooks/02_silver_cdc.py notebooks/03_gold_marts.py notebooks/04_maintenance.py; do
  echo "[nb] running $nb"
  docker compose exec -T spark /opt/bitnami/spark/bin/spark-submit "/opt/spark/work-dir/$nb"
done
