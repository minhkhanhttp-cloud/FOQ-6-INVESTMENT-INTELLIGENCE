"""Bounded, single-user SQLite storage with safe backup and restore.

This module stores only caller-authorized normalized observations. It never
fetches provider data and never retains raw provider payloads automatically.
"""
from __future__ import annotations

import json
import os
from contextlib import closing
import shutil
import sqlite3
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


class StorageBudgetError(RuntimeError):
    """Raised before a write or recovery operation that exceeds storage limits."""


class StorageIntegrityError(sqlite3.DatabaseError):
    """Raised when an existing database fails its startup integrity check."""


@dataclass(frozen=True)
class StoragePolicy:
    max_database_bytes: int = 256 * 1024 * 1024
    min_free_disk_bytes: int = 512 * 1024 * 1024
    warning_ratio: float = 0.80
    critical_ratio: float = 0.95

    def __post_init__(self):
        if self.max_database_bytes <= 0 or self.min_free_disk_bytes < 0:
            raise ValueError("Storage limits must be positive (free-space may be zero)")
        if not 0 < self.warning_ratio < self.critical_ratio < 1:
            raise ValueError("Require 0 < warning_ratio < critical_ratio < 1")


class SQLiteObservationStore:
    """SQLite observation store with hard budget checks and indexed lookups."""

    def __init__(self, database_path: str | Path, policy: StoragePolicy | None = None):
        self.path = Path(database_path).expanduser().resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.policy = policy or StoragePolicy()
        if self.path.exists():
            if self.path.stat().st_size == 0:
                raise StorageIntegrityError("SQLite database file is empty; preserve it and investigate instead of initializing over it")
            self._integrity_check(self.path)
            self._validate_schema(self.path)
            if self.path.stat().st_size > self.policy.max_database_bytes:
                raise StorageBudgetError(
                    "DATABASE_LIMIT: existing database exceeds configured limit; opened read-only recovery is required"
                )
        self._initialize()

    def connect(self):
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with closing(self.connect()) as connection:
            connection.execute("PRAGMA journal_mode=DELETE")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS observations (
                    observation_id TEXT PRIMARY KEY,
                    ticker TEXT NOT NULL,
                    metric TEXT NOT NULL,
                    trading_date TEXT NOT NULL,
                    source_id TEXT NOT NULL,
                    retrieved_at TEXT NOT NULL,
                    verification_status TEXT NOT NULL,
                    value_json TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_observations_ticker_date
                ON observations(ticker, trading_date, metric)
            """)

    def database_bytes(self) -> int:
        if not self.path.exists():
            return 0
        return self.path.stat().st_size

    def status(self) -> dict:
        size = self.database_bytes()
        usage = shutil.disk_usage(self.path.parent)
        ratio = size / self.policy.max_database_bytes
        if ratio >= self.policy.critical_ratio:
            level = "CRITICAL"
        elif ratio >= self.policy.warning_ratio:
            level = "WARNING"
        else:
            level = "NORMAL"
        free_ok = usage.free >= self.policy.min_free_disk_bytes
        return {
            "database_bytes": size,
            "database_limit_bytes": self.policy.max_database_bytes,
            "database_ratio": round(ratio, 4),
            "free_disk_bytes": usage.free,
            "minimum_free_disk_bytes": self.policy.min_free_disk_bytes,
            "level": level if free_ok else "LOW_DISK",
            "writes_allowed": free_ok and size < self.policy.max_database_bytes,
        }

    def _check_budget(self, incoming_bytes: int = 0):
        state = self.status()
        if state["free_disk_bytes"] - incoming_bytes < self.policy.min_free_disk_bytes:
            raise StorageBudgetError("LOW_DISK: write blocked to preserve free-space reserve")
        if state["database_bytes"] + incoming_bytes > self.policy.max_database_bytes:
            raise StorageBudgetError("DATABASE_LIMIT: write blocked; no automatic deletion performed")
        return state

    def insert_observations(self, observations: Iterable[dict]) -> dict:
        records = list(observations)
        if not records:
            return {"inserted": 0, "status": self.status()}
        required = {
            "observation_id", "ticker", "metric", "trading_date", "source_id",
            "retrieved_at", "verification_status",
        }
        encoded = []
        for record in records:
            missing = required.difference(record)
            if missing:
                raise ValueError(f"Missing required observation fields: {sorted(missing)}")
            encoded.append((
                str(record["observation_id"]), str(record["ticker"]).upper(),
                str(record["metric"]), str(record["trading_date"]),
                str(record["source_id"]), str(record["retrieved_at"]),
                str(record["verification_status"]),
                json.dumps(record.get("value"), ensure_ascii=False, sort_keys=True, separators=(",", ":")),
            ))
        incoming = sum(sum(len(str(v).encode("utf-8")) for v in row) for row in encoded)
        self._check_budget(incoming)
        connection = self.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            connection.executemany("""
                INSERT INTO observations
                (observation_id, ticker, metric, trading_date, source_id,
                 retrieved_at, verification_status, value_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, encoded)
            page_count = connection.execute("PRAGMA page_count").fetchone()[0]
            page_size = connection.execute("PRAGMA page_size").fetchone()[0]
            projected_database_bytes = page_count * page_size
            if projected_database_bytes > self.policy.max_database_bytes:
                connection.rollback()
                raise StorageBudgetError(
                    "DATABASE_LIMIT: transaction rolled back to preserve configured database budget"
                )
            connection.commit()
        except Exception:
            if connection.in_transaction:
                connection.rollback()
            raise
        finally:
            connection.close()
        return {"inserted": len(encoded), "status": self.status()}

    def query(self, ticker: str, start_date: str, end_date: str, limit: int = 5000) -> list[dict]:
        if limit < 1 or limit > 100000:
            raise ValueError("limit must be between 1 and 100000")
        with closing(self.connect()) as connection:
            rows = connection.execute("""
                SELECT observation_id, ticker, metric, trading_date, source_id,
                       retrieved_at, verification_status, value_json
                FROM observations
                WHERE ticker = ? AND trading_date >= ? AND trading_date <= ?
                ORDER BY trading_date, metric, observation_id
                LIMIT ?
            """, (ticker.upper(), start_date, end_date, limit)).fetchall()
        return [{
            "observation_id": row["observation_id"], "ticker": row["ticker"],
            "metric": row["metric"], "trading_date": row["trading_date"],
            "source_id": row["source_id"], "retrieved_at": row["retrieved_at"],
            "verification_status": row["verification_status"],
            "value": json.loads(row["value_json"]),
        } for row in rows]

    @staticmethod
    def _integrity_check(path: Path):
        with closing(sqlite3.connect(path)) as connection:
            result = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if result != "ok":
            raise StorageIntegrityError(f"SQLite integrity check failed: {result}")

    @staticmethod
    def _validate_schema(path: Path):
        """Reject structurally valid SQLite files that are not FOQ-6 stores."""
        required_columns = {
            "observation_id", "ticker", "metric", "trading_date", "source_id",
            "retrieved_at", "verification_status", "value_json",
        }
        with closing(sqlite3.connect(path)) as connection:
            row = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='observations'"
            ).fetchone()
            if row is None:
                raise StorageIntegrityError(
                    "SQLite file is structurally valid but does not contain the FOQ-6 observations table"
                )
            actual_columns = {
                item[1] for item in connection.execute("PRAGMA table_info(observations)")
            }
        missing = required_columns.difference(actual_columns)
        if missing:
            raise StorageIntegrityError(
                f"FOQ-6 database schema is incomplete; missing columns: {sorted(missing)}"
            )

    def verify_integrity(self) -> dict:
        """Run a full SQLite integrity check without modifying the database."""
        self._integrity_check(self.path)
        return {"integrity": "ok", "database_bytes": self.database_bytes()}

    def _check_recovery_space(self, directory: Path, required_bytes: int):
        free_bytes = shutil.disk_usage(directory).free
        if free_bytes - required_bytes < self.policy.min_free_disk_bytes:
            raise StorageBudgetError(
                "LOW_DISK: recovery operation blocked to preserve free-space reserve"
            )

    @staticmethod
    def _publish_new_file(temp_path: Path, target: Path) -> None:
        """Atomically publish a completed file without replacing an existing path."""
        try:
            # Same-directory hard links are atomic and fail if target already exists.
            # If unsupported by the filesystem, fail safely instead of overwriting.
            os.link(temp_path, target)
        except FileExistsError:
            raise FileExistsError(f"Refusing to overwrite existing destination: {target}")
        temp_path.unlink()

    def backup(self, destination: str | Path) -> dict:
        target = Path(destination).expanduser().resolve()
        if target == self.path:
            raise ValueError("Backup destination must differ from the live database")
        target.parent.mkdir(parents=True, exist_ok=True)
        self._check_recovery_space(target.parent, self.database_bytes())
        fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
        os.close(fd)
        temp_path = Path(temp_name)
        try:
            self._validate_schema(self.path)
            with closing(self.connect()) as source, closing(sqlite3.connect(temp_path)) as backup:
                source.backup(backup)
            self._integrity_check(temp_path)
            self._validate_schema(temp_path)
            self._publish_new_file(temp_path, target)
        finally:
            if temp_path.exists():
                temp_path.unlink()
        return {"backup_path": str(target), "backup_bytes": target.stat().st_size, "integrity": "ok"}

    @classmethod
    def restore(cls, backup_path: str | Path, destination: str | Path,
                policy: StoragePolicy | None = None) -> "SQLiteObservationStore":
        source = Path(backup_path).expanduser().resolve()
        target = Path(destination).expanduser().resolve()
        if source == target:
            raise ValueError("Restore source and destination must differ")
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite existing restore destination: {target}")
        if not source.is_file():
            raise FileNotFoundError(source)
        cls._integrity_check(source)
        cls._validate_schema(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        active_policy = policy or StoragePolicy()
        source_bytes = source.stat().st_size
        if source_bytes > active_policy.max_database_bytes:
            raise StorageBudgetError("DATABASE_LIMIT: backup exceeds configured restore limit")
        free_bytes = shutil.disk_usage(target.parent).free
        if free_bytes - source_bytes < active_policy.min_free_disk_bytes:
            raise StorageBudgetError("LOW_DISK: restore blocked to preserve free-space reserve")
        fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".restore", dir=target.parent)
        os.close(fd)
        temp_path = Path(temp_name)
        try:
            with closing(sqlite3.connect(source)) as backup, closing(sqlite3.connect(temp_path)) as restored:
                backup.backup(restored)
            cls._integrity_check(temp_path)
            cls._validate_schema(temp_path)
            if temp_path.stat().st_size > active_policy.max_database_bytes:
                raise StorageBudgetError("DATABASE_LIMIT: restored database exceeds configured limit")
            cls._publish_new_file(temp_path, target)
        finally:
            if temp_path.exists():
                temp_path.unlink()
        return cls(target, policy)
