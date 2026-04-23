# ADRs

## ADR-001 — Delta Lake + CDF instead of Hudi
**Decision:** Use Delta Lake 3.1 as the sole table format.
**Why:** Databricks-idiomatic; CDF enables trivial downstream streaming reads. Hudi / Iceberg are great but require separate skills.

## ADR-002 — Hand-rolled MERGE instead of APPLY CHANGES INTO
**Decision:** Use `foreachBatch` + `MERGE INTO` in the open-source paths; document `APPLY CHANGES INTO` in DLT SQL.
**Why:** `APPLY CHANGES INTO` requires paid Databricks DLT; our open-source runtime can't execute it. The SQL files show Databricks-native pattern; PySpark code implements the same semantics portably.

## ADR-003 — Apache Polaris for Unity-Catalog-like governance
**Decision:** Run Polaris as the catalog; fall back to Glue (LocalStack) or Hive Metastore for consumers that can't speak REST.
**Why:** Polaris is Unity's closest open-source analogue; it speaks the Iceberg REST catalog API and supports role-based grants and namespaces.

## ADR-004 — Asset Bundles for deployment parity
**Decision:** Commit a real `databricks.yml` + `bundles/*.yml` even though CI doesn't deploy to a paid workspace.
**Why:** Recruiters ask about Asset Bundles specifically; the YAML demonstrates production deployment shape.

## ADR-005 — Chispa over pytest-spark for transform tests
**Decision:** Use `chispa` for DataFrame equality assertions.
**Why:** Chispa offers readable diffs; pytest-spark duplicates fixture work. A single session-scoped Spark fixture in conftest.py is enough.
