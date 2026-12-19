"""Explicit, non-migrating SQLite schema-version gate for FOQ-6."""

CURRENT_SCHEMA_VERSION = 1
LEGACY_SCHEMA_VERSION = 0

REQUIRED_OBSERVATION_COLUMNS = frozenset({
    "observation_id",
    "ticker",
    "metric",
    "trading_date",
    "source_id",
    "retrieved_at",
    "verification_status",
    "value_json",
})


def validate_schema(connection) -> int:
    """Validate a database schema without changing it; return its user_version."""
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if version not in (LEGACY_SCHEMA_VERSION, CURRENT_SCHEMA_VERSION):
        raise ValueError(
            f"Unsupported FOQ-6 schema version {version}; "
            f"supported versions are {LEGACY_SCHEMA_VERSION} (legacy) and "
            f"{CURRENT_SCHEMA_VERSION}"
        )

    table = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='observations'"
    ).fetchone()
    if table is None:
        raise ValueError("FOQ-6 observations table is missing")

    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(observations)")
    }
    missing = REQUIRED_OBSERVATION_COLUMNS.difference(columns)
    if missing:
        raise ValueError(
            f"FOQ-6 schema is incomplete; missing columns: {sorted(missing)}"
        )
    return version
