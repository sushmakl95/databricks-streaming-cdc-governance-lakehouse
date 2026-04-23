-- DLT-style declarative bronze raw ingest with Change Data Feed enabled.

CREATE OR REFRESH STREAMING TABLE bronze_orders_raw (
    order_id    STRING NOT NULL,
    customer_id STRING,
    country     STRING,
    currency    STRING,
    placed_at   TIMESTAMP,
    total       DECIMAL(18, 2),
    email       STRING,
    op          STRING,
    event_ts_ms BIGINT,
    _ingest_ts  TIMESTAMP
)
TBLPROPERTIES (
    "delta.enableChangeDataFeed" = "true",
    "delta.autoOptimize.optimizeWrite" = "true",
    "delta.autoOptimize.autoCompact" = "true"
)
COMMENT "Raw CDC orders landing from Debezium envelope"
AS
SELECT
    cast(after.order_id as string)      as order_id,
    cast(after.customer_id as string)   as customer_id,
    cast(after.country as string)       as country,
    cast(after.currency as string)      as currency,
    cast(after.placed_at as timestamp)  as placed_at,
    cast(after.total as decimal(18, 2)) as total,
    cast(after.email as string)         as email,
    cast(op as string)                  as op,
    cast(ts_ms as bigint)               as event_ts_ms,
    current_timestamp()                 as _ingest_ts
FROM cloud_files("/mnt/bronze/orders", "json");
