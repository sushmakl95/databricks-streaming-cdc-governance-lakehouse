# Real Databricks resources — only apply against a real workspace.
# In local dev, we build on delta-spark without invoking these.

# Uncomment and set DATABRICKS_TOKEN to apply:
#
# resource "databricks_catalog" "analytics" {
#   name         = "analytics"
#   comment      = "Production analytics catalog"
#   storage_root = "s3://lakehouse-catalogs/analytics"
# }
#
# resource "databricks_schema" "bronze" {
#   catalog_name = databricks_catalog.analytics.name
#   name         = "bronze"
#   comment      = "Raw CDC landing"
# }
#
# resource "databricks_schema" "silver" {
#   catalog_name = databricks_catalog.analytics.name
#   name         = "silver"
# }
#
# resource "databricks_schema" "gold" {
#   catalog_name = databricks_catalog.analytics.name
#   name         = "gold"
# }
#
# resource "databricks_grants" "analyst_read_gold" {
#   catalog    = databricks_catalog.analytics.name
#   grant {
#     principal  = "data-analysts"
#     privileges = ["USE_CATALOG"]
#   }
# }
