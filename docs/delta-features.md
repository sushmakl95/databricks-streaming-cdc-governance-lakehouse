# Delta Lake features demonstrated

| Feature | Where |
|---|---|
| Change Data Feed (CDF) | `dlt_pipelines/bronze_raw.sql`, notebooks |
| MERGE INTO (upsert/delete) | `src/pyspark/helpers/merge_sql.py` + silver notebook |
| SCD Type 2 | silver notebook + `scd2_merge_sql` macro |
| Z-ORDER | gold notebook + maintenance module |
| Liquid clustering | silver table + `liquid_cluster_sql` |
| VACUUM with retention | maintenance module + notebook 04 |
| Time travel (VERSION AS OF / TIMESTAMP AS OF) | notebook 04 + `time_travel_sql` |
| Generated columns | silver `ds` from `placed_at` |
| Auto-optimize / auto-compact | TBLPROPERTIES across bronze |
| DESCRIBE HISTORY | notebook 04 |
| Structured Streaming exactly-once | `cdc_consumer.py` |
| Watermarks + stateful agg | `cdc_consumer.py` (documented) |
| Checkpointing | `cdc_consumer.py` |
| foreachBatch MERGE | silver notebook |
| DLT expectations (data quality) | `dlt_pipelines/gold_aggregated.sql` |
| Photon-accelerated cluster | `bundles/pipelines/cdc_pipeline.yml` |
