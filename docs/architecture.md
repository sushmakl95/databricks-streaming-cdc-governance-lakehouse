# Architecture — Sequence Diagrams

## 1. End-to-end streaming CDC

```mermaid
sequenceDiagram
    autonumber
    actor Prod as Production App
    participant PG as Postgres
    participant DBZ as Debezium Connector
    participant KC as Kafka Connect
    participant KFK as Redpanda
    participant STR as PySpark Structured Streaming<br/>cdc_consumer.py
    participant S3 as S3 (LocalStack)
    participant ADLS as ADLS (Azurite)
    participant BRZ as bronze_orders_raw<br/>(Delta + CDF)
    participant SIL as silver_orders<br/>(SCD2 MERGE)
    participant GLD as gold_orders_daily
    participant POL as Apache Polaris<br/>(OSS Unity)
    participant QRY as Query engine<br/>(Trino / Spark)

    Prod->>PG: INSERT / UPDATE / DELETE
    PG->>DBZ: WAL replication (pgoutput)
    DBZ->>KC: envelope {before, after, op, ts_ms}
    KC->>KFK: publish cdc.public.orders
    STR->>KFK: readStream (exactly-once)
    par multi-cloud fan-out
        STR->>S3: write Delta bronze (CDF enabled)
        STR->>ADLS: write Delta bronze (replica)
    end
    STR->>BRZ: commit version N
    SIL->>BRZ: readStream (readChangeFeed=true)
    SIL->>SIL: foreachBatch MERGE (SCD2)
    SIL->>POL: register silver.orders metadata
    GLD->>SIL: aggregate by ds/country/currency
    GLD->>POL: register gold.orders_daily
    QRY->>POL: catalog lookup
    POL-->>QRY: table metadata (location, schema, permissions)
    QRY->>S3: scan gold Delta
```

## 2. Liquid clustering + OPTIMIZE flow

```mermaid
sequenceDiagram
    autonumber
    participant Sched as Scheduler
    participant SPK as Spark SQL
    participant DLT as Delta Table
    participant LOG as _delta_log

    Sched->>SPK: ALTER TABLE silver.orders CLUSTER BY (country, currency)
    SPK->>DLT: set clustering columns in commit metadata
    Sched->>SPK: OPTIMIZE silver.orders
    SPK->>DLT: rewrite_data_files by clustering keys
    SPK->>LOG: commit new snapshot (N+1)
    Sched->>SPK: VACUUM silver.orders RETAIN 168 HOURS
    SPK->>DLT: remove expired data files
```

## 3. Databricks Asset Bundle deploy

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Engineer
    participant CLI as databricks CLI
    participant WS as Workspace
    participant DLT as DLT Pipeline
    participant JOB as Workflow Job

    Dev->>CLI: databricks bundle validate --target prod
    CLI->>CLI: parse databricks.yml + bundles/*
    Dev->>CLI: databricks bundle deploy --target prod
    CLI->>WS: upload notebooks under /Workspace/bundles/...
    CLI->>WS: apply pipeline + job resource definitions
    WS-->>CLI: deploy complete
    Dev->>CLI: databricks bundle run daily_medallion_backfill
    CLI->>JOB: trigger job_run
    JOB->>DLT: start pipeline update
    DLT->>DLT: refresh streaming tables
    DLT-->>JOB: complete
```

## 4. Time-travel query

```mermaid
flowchart LR
    Q[Analyst query<br/>WHERE ds = '2026-04-10'] --> E[Spark SQL]
    E --> L[_delta_log/*.json]
    L --> S{snapshot resolution}
    S --> V20["VERSION AS OF 20<br/>(commit at 2026-04-10)"]
    S --> TS["TIMESTAMP AS OF<br/>'2026-04-10 23:59:59'"]
    V20 --> F[filter parquet files]
    TS --> F
    F --> R[result]
```
