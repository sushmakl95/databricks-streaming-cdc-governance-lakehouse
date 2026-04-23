"""Static schema definitions for bronze/silver/gold Delta tables."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Column:
    name: str
    type: str
    nullable: bool = True
    comment: str = ""


@dataclass(frozen=True)
class TableSpec:
    name: str
    columns: list[Column]
    partition_cols: list[str] = field(default_factory=list)
    cluster_cols: list[str] = field(default_factory=list)
    tbl_properties: dict[str, str] = field(default_factory=dict)


BRONZE_ORDERS_RAW = TableSpec(
    name="bronze_orders_raw",
    columns=[
        Column("order_id", "STRING", nullable=False, comment="PK from source"),
        Column("customer_id", "STRING"),
        Column("country", "STRING"),
        Column("currency", "STRING"),
        Column("placed_at", "TIMESTAMP"),
        Column("total", "DECIMAL(18,2)"),
        Column("email", "STRING", comment="PII — hashed at silver"),
        Column("op", "STRING", comment="Debezium op (c/u/d/r)"),
        Column("event_ts_ms", "BIGINT"),
        Column("_ingest_ts", "TIMESTAMP"),
    ],
    tbl_properties={
        "delta.enableChangeDataFeed": "true",
        "delta.autoOptimize.optimizeWrite": "true",
        "delta.autoOptimize.autoCompact": "true",
    },
)


SILVER_ORDERS = TableSpec(
    name="silver_orders",
    columns=[
        Column("order_id", "STRING", nullable=False),
        Column("customer_id", "STRING"),
        Column("country", "STRING"),
        Column("currency", "STRING"),
        Column("placed_at", "TIMESTAMP"),
        Column("total", "DECIMAL(18,2)"),
        Column("email_hash", "STRING"),
        Column("ds", "DATE"),
        Column("_is_current", "BOOLEAN"),
        Column("_valid_from", "TIMESTAMP"),
        Column("_valid_to", "TIMESTAMP"),
    ],
    partition_cols=["ds"],
    cluster_cols=["country", "currency"],
    tbl_properties={"delta.enableChangeDataFeed": "true"},
)


def ddl(spec: TableSpec) -> str:
    cols = ",\n    ".join(
        f"{c.name} {c.type}{'' if c.nullable else ' NOT NULL'}"
        + (f" COMMENT '{c.comment}'" if c.comment else "")
        for c in spec.columns
    )
    parts = [f"CREATE TABLE IF NOT EXISTS {spec.name} (\n    {cols}\n)", "USING DELTA"]
    if spec.partition_cols:
        parts.append(f"PARTITIONED BY ({', '.join(spec.partition_cols)})")
    if spec.cluster_cols:
        parts.append(f"CLUSTER BY ({', '.join(spec.cluster_cols)})")
    if spec.tbl_properties:
        kv = ", ".join(f"'{k}' = '{v}'" for k, v in spec.tbl_properties.items())
        parts.append(f"TBLPROPERTIES ({kv})")
    return "\n".join(parts)
