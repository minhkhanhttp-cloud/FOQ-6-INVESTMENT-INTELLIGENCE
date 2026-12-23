"""Preflight checks for a lightweight local FOQ-6 installation."""
import argparse
import importlib.metadata
import json
import shutil
import sqlite3
import sys
from pathlib import Path


def inspect_environment(data_directory, minimum_free_mb=512):
    target = Path(data_directory).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    usage = shutil.disk_usage(target)
    free_mb = round(usage.free / (1024 * 1024), 1)
    try:
        schema_version = sqlite3.sqlite_version
        sqlite_ok = True
    except Exception:
        schema_version = None
        sqlite_ok = False
    try:
        jsonschema_version = importlib.metadata.version("jsonschema")
        jsonschema_ok = True
    except importlib.metadata.PackageNotFoundError:
        jsonschema_version = None
        jsonschema_ok = False

    checks = {
        "python_3_12_or_newer": sys.version_info >= (3, 12),
        "sqlite_available": sqlite_ok,
        "jsonschema_installed": jsonschema_ok,
        "minimum_free_disk_available": free_mb >= minimum_free_mb,
    }
    return {
        "checks": checks,
        "all_passed": all(checks.values()),
        "python_version": sys.version.split()[0],
        "sqlite_version": schema_version,
        "jsonschema_version": jsonschema_version,
        "data_directory": str(target),
        "free_disk_mb": free_mb,
        "minimum_free_disk_mb": minimum_free_mb,
        "note": "No network, provider credentials, or market data are accessed.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-directory", default="data/local")
    parser.add_argument("--minimum-free-mb", type=int, default=512)
    args = parser.parse_args()
    if args.minimum_free_mb < 0:
        parser.error("--minimum-free-mb must be non-negative")
    result = inspect_environment(args.data_directory, args.minimum_free_mb)
    print(json.dumps(result, indent=2))
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
