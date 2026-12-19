"""Preflight checks for a lightweight local FOQ-6 installation."""
import argparse
import importlib.metadata
import json
import shutil
import sqlite3
import sys
from pathlib import Path

# Support direct execution as: python scripts/check_local_environment.py
_REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(_REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPOSITORY_ROOT))

from foq6.storage import SQLiteObservationStore


def inspect_environment(data_directory, minimum_free_mb=512, database_path=None):
    target = Path(data_directory).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    usage = shutil.disk_usage(target)
    free_mb = round(usage.free / (1024 * 1024), 1)
    try:
        sqlite_version = sqlite3.sqlite_version
        sqlite_ok = True
    except Exception:
        sqlite_version = None
        sqlite_ok = False
    try:
        jsonschema_version = importlib.metadata.version("jsonschema")
        jsonschema_ok = True
    except importlib.metadata.PackageNotFoundError:
        jsonschema_version = None
        jsonschema_ok = False

    db_path = Path(database_path).expanduser().resolve() if database_path else target / "foq6.sqlite3"
    database_schema_version = None
    if db_path.exists() and db_path.stat().st_size == 0:
        database_integrity = "failed: empty database file"
    elif db_path.exists():
        try:
            connection = sqlite3.connect(db_path)
            try:
                integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
            finally:
                connection.close()
            if integrity != "ok":
                database_integrity = f"failed: {integrity}"
            else:
                database_schema_version = SQLiteObservationStore._validate_schema(db_path)
                database_integrity = "ok"
        except sqlite3.DatabaseError as exc:
            database_integrity = f"failed: {exc}"
    else:
        database_integrity = "not_present"

    checks = {
        "python_3_12_or_newer": sys.version_info >= (3, 12),
        "sqlite_available": sqlite_ok,
        "jsonschema_installed": jsonschema_ok,
        "minimum_free_disk_available": free_mb >= minimum_free_mb,
        "existing_database_integrity": not database_integrity.startswith("failed"),
    }
    return {
        "checks": checks,
        "all_passed": all(checks.values()),
        "python_version": sys.version.split()[0],
        "sqlite_version": sqlite_version,
        "jsonschema_version": jsonschema_version,
        "data_directory": str(target),
        "database_path": str(db_path),
        "database_integrity": database_integrity,
        "database_schema_version": database_schema_version,
        "free_disk_mb": free_mb,
        "minimum_free_disk_mb": minimum_free_mb,
        "note": "No network, provider credentials, or market data are accessed. Existing database files are inspected, never repaired or overwritten.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-directory", default="data/local")
    parser.add_argument("--database-path", default=None)
    parser.add_argument("--minimum-free-mb", type=int, default=512)
    args = parser.parse_args()
    if args.minimum_free_mb < 0:
        parser.error("--minimum-free-mb must be non-negative")
    result = inspect_environment(
        args.data_directory, args.minimum_free_mb, args.database_path
    )
    print(json.dumps(result, indent=2))
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
