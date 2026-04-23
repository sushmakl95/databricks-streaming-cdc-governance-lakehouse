"""Generators for Delta MERGE INTO statements, SCD2 updates, and maintenance SQL."""

from __future__ import annotations


def cdc_merge_sql(target: str, source: str, key: str) -> str:
    """Construct a CDC-aware MERGE INTO that honours Debezium `op` column.

    Debezium op semantics:
      c = create -> INSERT
      u = update -> UPDATE
      d = delete -> DELETE (tombstone)
      r = read (snapshot) -> treat as upsert
    """
    return (
        f"MERGE INTO {target} t "
        f"USING {source} s "
        f"ON t.{key} = s.{key} "
        "WHEN MATCHED AND s.op = 'd' THEN DELETE "
        "WHEN MATCHED AND s.op IN ('u', 'r', 'c') THEN UPDATE SET * "
        "WHEN NOT MATCHED AND s.op IN ('c', 'r', 'u') THEN INSERT *"
    )


def scd2_merge_sql(target: str, source: str, key: str, change_cols: list[str]) -> str:
    """Type-2 SCD merge with valid_from / valid_to / is_current semantics."""
    col_diff = " OR ".join(f"t.{c} <> s.{c}" for c in change_cols)
    return (
        f"MERGE INTO {target} t "
        f"USING ({source}) s "
        f"ON t.{key} = s.{key} AND t._is_current = true "
        f"WHEN MATCHED AND ({col_diff}) THEN "
        "  UPDATE SET t._is_current = false, t._valid_to = current_timestamp() "
        "WHEN NOT MATCHED THEN "
        "  INSERT (*, _is_current, _valid_from, _valid_to) VALUES "
        "  (*, true, current_timestamp(), null)"
    )


def optimize_zorder_sql(table: str, cols: list[str]) -> str:
    return f"OPTIMIZE {table} ZORDER BY ({', '.join(cols)})"


def vacuum_sql(table: str, retain_hours: int = 168) -> str:
    return f"VACUUM {table} RETAIN {retain_hours} HOURS"


def liquid_cluster_sql(table: str, cols: list[str]) -> str:
    return f"ALTER TABLE {table} CLUSTER BY ({', '.join(cols)})"


def enable_cdf_sql(table: str) -> str:
    return f"ALTER TABLE {table} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)"


def time_travel_sql(table: str, version_or_ts: int | str) -> str:
    if isinstance(version_or_ts, int):
        return f"SELECT * FROM {table} VERSION AS OF {version_or_ts}"
    return f"SELECT * FROM {table} TIMESTAMP AS OF '{version_or_ts}'"
