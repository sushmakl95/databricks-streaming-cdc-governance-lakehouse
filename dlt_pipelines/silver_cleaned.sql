-- DLT silver with APPLY CHANGES INTO for SCD2 semantics.

CREATE OR REFRESH STREAMING TABLE silver_orders (
    order_id    STRING NOT NULL,
    customer_id STRING,
    country     STRING,
    currency    STRING,
    placed_at   TIMESTAMP,
    total       DECIMAL(18, 2),
    email_hash  STRING,
    ds          DATE,
    _is_current BOOLEAN,
    _valid_from TIMESTAMP,
    _valid_to   TIMESTAMP
)
PARTITIONED BY (ds)
CLUSTER BY (country, currency)
TBLPROPERTIES (
    "delta.enableChangeDataFeed" = "true"
)
COMMENT "Cleansed silver with PII hashing + liquid clustering";

APPLY CHANGES INTO LIVE.silver_orders
FROM STREAM(LIVE.bronze_orders_raw)
KEYS (order_id)
APPLY AS DELETE WHEN op = 'd'
SEQUENCE BY event_ts_ms
COLUMNS * EXCEPT (op, event_ts_ms, email, _ingest_ts)
STORED AS SCD TYPE 2;

CREATE OR REFRESH LIVE TABLE silver_orders_view AS
SELECT
    order_id, customer_id, country, currency, placed_at, total,
    sha2(coalesce(email_hash, ''), 256) as email_hash,
    cast(placed_at as date) as ds
FROM LIVE.silver_orders
WHERE _is_current = true;
