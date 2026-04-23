# Unity Catalog vs. Apache Polaris

| Capability | Unity Catalog (Databricks) | Apache Polaris (OSS) | This repo |
|---|---|---|---|
| Catalog namespace | catalog.schema.table | catalog.namespace.table | matches Unity style |
| Iceberg REST API | via Lakehouse Federation | native | `src/polaris/catalog.json` |
| External locations | storage credential + ext loc | storage credential + storage config | Terraform examples |
| Grants | `GRANT SELECT ON ...` | `grants[]` entries | `src/polaris/catalog.json` |
| Delta Sharing | native | via external integration | documented in runbook |
| Row / column-level access | row filters + column masks | namespace ACLs + external solutions | `configs/governance_policies.yml` |
| Tags | tags on tables / columns | metadata properties | `properties` in catalog.json |
| Audit log | built-in | events via webhooks / queue | TODO for real deployment |

## Migration path

1. Stand up Polaris locally to develop the catalog model.
2. Port `src/polaris/catalog.json` to Unity via the Databricks Terraform provider (`databricks_catalog`, `databricks_schema`, `databricks_grants`).
3. Keep table names, schema names, and grants stable so the switch is a no-op for consumers.
