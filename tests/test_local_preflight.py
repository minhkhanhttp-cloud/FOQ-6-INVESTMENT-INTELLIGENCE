import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path

from scripts.check_local_environment import inspect_environment


class LocalPreflightTests(unittest.TestCase):
    def test_preflight_reports_absent_database_without_creating_it(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            result = inspect_environment(data, minimum_free_mb=0)
            self.assertEqual(result["database_integrity"], "not_present")
            self.assertFalse(Path(result["database_path"]).exists())
            self.assertTrue(result["checks"]["existing_database_integrity"])

    def test_preflight_flags_zero_byte_database_without_modifying_it(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            database = data / "foq6.sqlite3"
            database.write_bytes(b"")
            result = inspect_environment(data, minimum_free_mb=0)
            self.assertTrue(result["database_integrity"].startswith("failed"))
            self.assertFalse(result["checks"]["existing_database_integrity"])
            self.assertFalse(result["all_passed"])
            self.assertEqual(database.read_bytes(), b"")


    def test_preflight_rejects_future_schema_version_without_modifying_it(self):
        import sqlite3

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            database = data / "foq6.sqlite3"
            from foq6.storage import SQLiteObservationStore, StoragePolicy
            SQLiteObservationStore(database, StoragePolicy(min_free_disk_bytes=0))
            with closing(sqlite3.connect(database)) as connection:
                connection.execute("PRAGMA user_version = 99")
            original = database.read_bytes()
            result = inspect_environment(data, minimum_free_mb=0)
            self.assertTrue(result["database_integrity"].startswith("failed"))
            self.assertFalse(result["checks"]["existing_database_integrity"])
            self.assertFalse(result["all_passed"])
            self.assertEqual(database.read_bytes(), original)

    def test_preflight_detects_corrupt_database_without_modifying_it(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            database = data / "foq6.sqlite3"
            database.write_bytes(b"corrupt database bytes")
            original = database.read_bytes()
            result = inspect_environment(data, minimum_free_mb=0)
            self.assertTrue(result["database_integrity"].startswith("failed"))
            self.assertFalse(result["checks"]["existing_database_integrity"])
            self.assertFalse(result["all_passed"])
            self.assertEqual(database.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
