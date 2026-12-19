"""Small offline CLI for the local FOQ-6 runtime.

No provider connections, data downloads, or automatic database repair are performed.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import shutil
import sqlite3
import sys
from pathlib import Path

from foq6.storage import SQLiteObservationStore, StoragePolicy
from foq6.recovery import find_recovery_temp_candidates
from foq6.windows_paths import validate_backup_destination
from foq6.process_lock import RuntimeAlreadyActive, RuntimeProcessLock


def default_data_directory() -> Path:
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "FOQ-6" / "data"
    return Path.home() / ".local" / "share" / "FOQ-6" / "data"


def default_database_path() -> Path:
    return default_data_directory() / "foq6.sqlite3"


def emit(payload: dict) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def doctor(data_directory: Path, database_path: Path) -> int:
    data_directory = data_directory.expanduser().resolve()
    database_path = database_path.expanduser().resolve()
    data_directory.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(data_directory).free
    try:
        jsonschema_version = importlib.metadata.version("jsonschema")
        jsonschema_ok = True
    except importlib.metadata.PackageNotFoundError:
        jsonschema_version = None
        jsonschema_ok = False

    schema_version = None
    if database_path.exists() and database_path.stat().st_size == 0:
        database_integrity = "failed: empty database file"
    elif database_path.exists():
        try:
            connection = sqlite3.connect(database_path)
            try:
                integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
            finally:
                connection.close()
            if integrity != "ok":
                database_integrity = f"failed: {integrity}"
            else:
                schema_version = SQLiteObservationStore._validate_schema(database_path)
                database_integrity = "ok"
        except sqlite3.DatabaseError as exc:
            database_integrity = f"failed: {exc}"
    else:
        database_integrity = "not_present"

    checks = {
        "python_3_12_or_newer": sys.version_info >= (3, 12),
        "sqlite_available": bool(sqlite3.sqlite_version),
        "jsonschema_installed": jsonschema_ok,
        "free_disk_reserve_512_mib": free >= 512 * 1024 * 1024,
        "existing_database_integrity": not database_integrity.startswith("failed"),
    }
    result = {
        "runtime": "FOQ-6 local offline utility",
        "checks": checks,
        "all_passed": all(checks.values()),
        "python_version": sys.version.split()[0],
        "sqlite_version": sqlite3.sqlite_version,
        "jsonschema_version": jsonschema_version,
        "data_directory": str(data_directory),
        "database_path": str(database_path),
        "database_integrity": database_integrity,
        "database_schema_version": schema_version,
        "free_disk_bytes": free,
        "provider_connection": "disabled",
        "market_data_download": "disabled",
        "automatic_repair": "disabled",
    }
    emit(result)
    return 0 if result["all_passed"] else 2


def storage_status(database_path: Path, policy: StoragePolicy) -> int:
    database_path = database_path.expanduser().resolve()
    if not database_path.exists():
        emit({
            "state": "NOT_INITIALIZED",
            "database_path": str(database_path),
            "message": "No database found. No file was created.",
        })
        return 0
    if database_path.stat().st_size == 0:
        emit({
            "state": "INVALID_DATABASE",
            "database_path": str(database_path),
            "message": "An empty database file exists. It was preserved; investigate before use.",
        })
        return 2
    store = SQLiteObservationStore(database_path, policy)
    emit({"state": "READY", "database_path": str(database_path), **store.status()})
    return 0


def storage_check(database_path: Path) -> int:
    database_path = database_path.expanduser().resolve()
    if not database_path.is_file():
        emit({"integrity": "NOT_FOUND", "database_path": str(database_path)})
        return 2
    if database_path.stat().st_size == 0:
        emit({"integrity": "INVALID_EMPTY_FILE", "database_path": str(database_path)})
        return 2
    connection = sqlite3.connect(database_path)
    try:
        result = connection.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        connection.close()
    if result != "ok":
        emit({"integrity": result, "database_path": str(database_path)})
        return 2
    schema_version = SQLiteObservationStore._validate_schema(database_path)
    emit({
        "integrity": result,
        "schema_version": schema_version,
        "database_path": str(database_path),
    })
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="foq6",
        description="FOQ-6 lightweight local/offline runtime utilities",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    doctor_parser = commands.add_parser("doctor", help="inspect local runtime without creating a database")
    doctor_parser.add_argument("--data-directory", type=Path, default=default_data_directory())
    doctor_parser.add_argument("--database", type=Path, default=default_database_path())

    storage = commands.add_parser("storage", help="inspect, back up, or restore local SQLite storage")
    actions = storage.add_subparsers(dest="storage_command", required=True)

    status = actions.add_parser("status", help="show database size and disk budget")
    status.add_argument("--database", type=Path, default=default_database_path())
    status.add_argument("--max-db-mib", type=int, default=256)
    status.add_argument("--min-free-mib", type=int, default=512)

    check = actions.add_parser("check", help="run SQLite integrity_check")
    check.add_argument("--database", type=Path, default=default_database_path())

    backup = actions.add_parser("backup", help="create a verified backup")
    backup.add_argument("--database", type=Path, default=default_database_path())
    backup.add_argument("--destination", type=Path, required=True)
    backup.add_argument("--min-free-mib", type=int, default=512)

    restore = actions.add_parser("restore", help="explicitly restore from a verified backup")
    restore.add_argument("--source", type=Path, required=True)
    restore.add_argument("--destination", type=Path, required=True)
    restore.add_argument("--max-db-mib", type=int, default=256)
    restore.add_argument("--min-free-mib", type=int, default=512)
    restore.add_argument("--data-directory", type=Path, default=default_data_directory())

    audit = actions.add_parser(
        "audit-recovery-temp",
        help="list old recovery staging files for manual review only; never deletes files",
    )
    audit.add_argument("--directory", type=Path, default=default_data_directory())
    audit.add_argument("--minimum-age-seconds", type=int, default=3600)

    lock_check = actions.add_parser(
        "assert-runtime-stopped",
        help="verify the FOQ-6 runtime process lease is currently available",
    )
    lock_check.add_argument("--data-directory", type=Path, default=default_data_directory())

    prepare = actions.add_parser(
        "prepare-upgrade",
        help="hold the runtime lease while validating paths and creating/verifying a pre-upgrade backup",
    )
    prepare.add_argument("--database", type=Path, default=default_database_path())
    prepare.add_argument("--data-directory", type=Path, default=default_data_directory())
    prepare.add_argument("--backup", type=Path, required=True)
    prepare.add_argument("--repository", type=Path, required=True)
    prepare.add_argument("--min-free-mib", type=int, default=512)

    path_check = actions.add_parser(
        "validate-backup-path",
        help="reject backup destinations resolving inside repository or live data",
    )
    path_check.add_argument("--backup", type=Path, required=True)
    path_check.add_argument("--repository", type=Path, required=True)
    path_check.add_argument("--data-directory", type=Path, required=True)
    path_check.add_argument("--database", type=Path, required=True)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "doctor":
            return doctor(args.data_directory, args.database)

        if args.storage_command == "status":
            policy = StoragePolicy(
                max_database_bytes=args.max_db_mib * 1024 * 1024,
                min_free_disk_bytes=args.min_free_mib * 1024 * 1024,
            )
            return storage_status(args.database, policy)

        if args.storage_command == "check":
            return storage_check(args.database)

        if args.storage_command == "audit-recovery-temp":
            candidates = find_recovery_temp_candidates(
                args.directory, minimum_age_seconds=args.minimum_age_seconds
            )
            emit({
                "state": "REVIEW_ONLY",
                "directory": str(args.directory.expanduser().resolve()),
                "candidate_count": len(candidates),
                "automatic_cleanup": False,
                "candidates": candidates,
            })
            return 0

        if args.storage_command == "assert-runtime-stopped":
            lock = RuntimeProcessLock(args.data_directory)
            try:
                lock.acquire()
            except RuntimeAlreadyActive:
                emit({
                    "state": "BLOCKED",
                    "reason": "RUNTIME_LOCK_HELD",
                    "lock_path": str(lock.path),
                    "message": "A FOQ-6 runtime process holds the OS lock. Close it before upgrade or recovery.",
                })
                return 3
            else:
                lock.release()
                emit({
                    "state": "AVAILABLE",
                    "lock_path": str(lock.path),
                    "message": "No process currently holds the FOQ-6 runtime lease.",
                })
                return 0

        if args.storage_command == "prepare-upgrade":
            lock = RuntimeProcessLock(args.data_directory)
            try:
                lock.acquire()
            except RuntimeAlreadyActive:
                emit({
                    "state": "BLOCKED",
                    "reason": "RUNTIME_LOCK_HELD",
                    "lock_path": str(lock.path),
                    "message": "Another FOQ-6 process holds the lifecycle lease; upgrade preparation was not started.",
                })
                return 3
            try:
                result = validate_backup_destination(
                    args.backup,
                    repository=args.repository,
                    data_directory=args.data_directory,
                    database=args.database,
                )
                if Path(args.backup).expanduser().exists():
                    raise FileExistsError("Backup destination already exists; refusing overwrite")
                if not args.database.is_file() or args.database.stat().st_size == 0:
                    raise FileNotFoundError(f"Database does not exist or is empty: {args.database}")
                health = doctor(args.data_directory, args.database)
                if health != 0:
                    raise RuntimeError("Pre-upgrade health check failed")
                store = SQLiteObservationStore(
                    args.database,
                    StoragePolicy(min_free_disk_bytes=args.min_free_mib * 1024 * 1024),
                )
                store.verify_integrity()
                backup_result = store.backup(args.backup)
                verified = SQLiteObservationStore(args.backup).verify_integrity()
                emit({
                    "state": "BACKUP_VERIFIED",
                    "lifecycle_lock_held_during_preparation": True,
                    "backup_path": backup_result["backup_path"],
                    "backup_bytes": backup_result["backup_bytes"],
                    "integrity": verified["integrity"],
                    "schema_version": verified["schema_version"],
                    "path_validation": result,
                    "application_files_changed": False,
                    "live_database_changed": False,
                    "note": "The lease ends when this command exits. The installer must independently hold the same lease during file replacement.",
                })
                return 0
            finally:
                lock.release()

        if args.storage_command == "validate-backup-path":
            result = validate_backup_destination(
                args.backup,
                repository=args.repository,
                data_directory=args.data_directory,
                database=args.database,
            )
            emit(result)
            return 0

        if args.storage_command == "backup":
            if not args.database.is_file() or not args.database.stat().st_size:
                raise FileNotFoundError(f"Database does not exist or is empty: {args.database}")
            policy = StoragePolicy(min_free_disk_bytes=args.min_free_mib * 1024 * 1024)
            store = SQLiteObservationStore(args.database, policy)
            emit(store.backup(args.destination))
            return 0

        if args.storage_command == "restore":
            lock = RuntimeProcessLock(args.data_directory)
            try:
                lock.acquire()
            except RuntimeAlreadyActive:
                emit({
                    "state": "BLOCKED",
                    "reason": "RUNTIME_LOCK_HELD",
                    "message": "A FOQ-6 runtime process holds the lifecycle lease; restore was not started.",
                })
                return 3
            try:
                policy = StoragePolicy(
                    max_database_bytes=args.max_db_mib * 1024 * 1024,
                    min_free_disk_bytes=args.min_free_mib * 1024 * 1024,
                )
                store = SQLiteObservationStore.restore(args.source, args.destination, policy)
                emit({
                    "restored": True,
                    "lifecycle_lock_held_during_restore": True,
                    "database_path": str(store.path),
                    "integrity": store.verify_integrity()["integrity"],
                })
                return 0
            finally:
                lock.release()
    except (OSError, sqlite3.DatabaseError, ValueError, RuntimeError) as exc:
        emit({"error": type(exc).__name__, "message": str(exc)})
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
