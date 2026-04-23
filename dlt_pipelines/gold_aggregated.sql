-- DLT gold aggregates with expectations (data quality constraints).

CREATE OR REFRESH LIVE TABLE gold_orders_daily (
    CONSTRAINT valid_country EXPECT (country RLIKE '^[A-Z]{2}$')           ON VIOLATION DROP ROW,
    CONSTRAINT valid_currency EXPECT (currency IN ('USD', 'EUR', 'GBP', 'INR')) ON VIOLATION DROP ROW,
    CONSTRAINT non_negative_gmv EXPECT (gmv >= 0)                          ON VIOLATION FAIL UPDATE
)
COMMENT "Daily aggregates with embedded DLT expectations"
TBLPROPERTIES (
    "delta.autoOptimize.optimizeWrite" = "true",
    "quality" = "gold",
    "pipelines.autoOptimize.zOrderCols" = "ds,country"
)
AS
SELECT
    ds,
    country,
    currency,
    count(distinct order_id)   as orders,
    sum(total)                 as gmv,
    count(distinct customer_id) as unique_customers,
    current_timestamp()        as computed_at
FROM LIVE.silver_orders_view
GROUP BY ds, country, currency;
