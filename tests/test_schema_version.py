import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path

from foq6.storage import SQLiteObservationStore, StorageIntegrityError, StoragePolicy


def make_legacy_database(path: Path) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.execute("""
            CREATE TABLE observations (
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
            CREATE INDEX idx_observations_ticker_date
            ON observations(ticker, trading_date, metric)
        """)
        connection.execute(
            "INSERT INTO observations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            ("legacy-1", "VIB", "close", "2026-12-18", "SYNTHETIC_ONLY",
             "2026-12-18T10:00:00+07:00", "UNVERIFIED", "13000"),
        )
        connection.execute("PRAGMA user_version = 0")
        connection.commit()
    finally:
        connection.close()


class SchemaVersionGateTests(unittest.TestCase):
    def test_new_database_is_created_at_current_schema_version(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "new.sqlite3"
            store = SQLiteObservationStore(path, StoragePolicy(min_free_disk_bytes=0))
            with closing(sqlite3.connect(path)) as connection:
                version = connection.execute("PRAGMA user_version").fetchone()[0]
            self.assertEqual(version, 1)
            self.assertEqual(store.verify_integrity()["schema_version"], 1)

    def test_legacy_unversioned_database_is_accepted_without_migration(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "legacy.sqlite3"
            make_legacy_database(path)
            before = path.read_bytes()
            store = SQLiteObservationStore(path, StoragePolicy(min_free_disk_bytes=0))
            self.assertEqual(
                store.query("VIB", "2026-12-18", "2026-12-18")[0]["value"], 13000
            )
            with closing(sqlite3.connect(path)) as connection:
                self.assertEqual(connection.execute("PRAGMA user_version").fetchone()[0], 0)
            self.assertEqual(path.read_bytes(), before)

    def test_future_schema_version_is_rejected_without_modification(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "future.sqlite3"
            make_legacy_database(path)
            with closing(sqlite3.connect(path)) as connection:
                connection.execute("PRAGMA user_version = 2")
            before = path.read_bytes()
            with self.assertRaisesRegex(StorageIntegrityError, "Unsupported FOQ-6 schema version 2"):
                SQLiteObservationStore(path, StoragePolicy(min_free_disk_bytes=0))
            self.assertEqual(path.read_bytes(), before)


    def test_backup_rejects_future_schema_without_creating_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "future.sqlite3"
            make_legacy_database(path)
            with closing(sqlite3.connect(path)) as connection:
                connection.execute("PRAGMA user_version = 2")
            before = path.read_bytes()
            store = object.__new__(SQLiteObservationStore)
            store.path = path
            store.policy = StoragePolicy(min_free_disk_bytes=0)
            destination = Path(folder) / "backup.sqlite3"
            with self.assertRaisesRegex(StorageIntegrityError, "Unsupported FOQ-6 schema version 2"):
                store.backup(destination)
            self.assertEqual(path.read_bytes(), before)
            self.assertFalse(destination.exists())
            self.assertEqual(list(Path(folder).glob(".backup.sqlite3.*.tmp")), [])

    def test_restore_rejects_future_schema_without_publishing_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "future-backup.sqlite3"
            make_legacy_database(source)
            with closing(sqlite3.connect(source)) as connection:
                connection.execute("PRAGMA user_version = 2")
            before = source.read_bytes()
            destination = root / "restored.sqlite3"
            with self.assertRaisesRegex(StorageIntegrityError, "Unsupported FOQ-6 schema version 2"):
                SQLiteObservationStore.restore(
                    source, destination, StoragePolicy(min_free_disk_bytes=0)
                )
            self.assertEqual(source.read_bytes(), before)
            self.assertFalse(destination.exists())

    def test_missing_required_column_is_rejected_without_modification(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "incomplete.sqlite3"
            with closing(sqlite3.connect(path)) as connection:
                connection.execute("CREATE TABLE observations (observation_id TEXT PRIMARY KEY)")
            before = path.read_bytes()
            with self.assertRaisesRegex(StorageIntegrityError, "schema is incomplete"):
                SQLiteObservationStore(path, StoragePolicy(min_free_disk_bytes=0))
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
