import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from foq6.cli import main
from foq6.storage import SQLiteObservationStore


class LocalCliTests(unittest.TestCase):
    def test_status_does_not_create_missing_database(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "not-created.sqlite3"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["storage", "status", "--database", str(database),
                             "--min-free-mib", "0"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue())["state"], "NOT_INITIALIZED")
            self.assertFalse(database.exists())

    def test_status_flags_zero_byte_database_as_invalid_without_modifying_it(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "empty.sqlite3"
            database.write_bytes(b"")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["storage", "status", "--database", str(database), "--min-free-mib", "0"])
            self.assertEqual(code, 2)
            self.assertEqual(json.loads(output.getvalue())["state"], "INVALID_DATABASE")
            self.assertEqual(database.read_bytes(), b"")

    def test_doctor_flags_zero_byte_database_as_failed_and_preserves_it(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            database = root / "empty.sqlite3"
            database.write_bytes(b"")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["doctor", "--data-directory", str(root), "--database", str(database)])
            result = json.loads(output.getvalue())
            self.assertEqual(code, 2)
            self.assertFalse(result["checks"]["existing_database_integrity"])
            self.assertIn("empty", result["database_integrity"])
            self.assertEqual(database.read_bytes(), b"")

    def test_backup_does_not_create_missing_database(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "missing.sqlite3"
            backup = Path(folder) / "backup.sqlite3"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["storage", "backup", "--database", str(database),
                             "--destination", str(backup), "--min-free-mib", "0"])
            self.assertEqual(code, 2)
            self.assertFalse(database.exists())
            self.assertFalse(backup.exists())

    def test_cli_backup_refuses_to_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            database = root / "live.sqlite3"
            SQLiteObservationStore(database)
            destination = root / "existing-backup.sqlite3"
            destination.write_bytes(b"keep this")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["storage", "backup", "--database", str(database),
                             "--destination", str(destination), "--min-free-mib", "0"])
            self.assertEqual(code, 2)
            self.assertEqual(destination.read_bytes(), b"keep this")

    def test_cli_backup_and_restore_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            database = root / "live.sqlite3"
            store = SQLiteObservationStore(database)
            store.insert_observations([{
                "observation_id": "CLI-1", "ticker": "VIB", "metric": "close",
                "trading_date": "2026-12-18", "source_id": "SYNTHETIC_ONLY",
                "retrieved_at": "2026-12-18T10:00:00+07:00",
                "verification_status": "UNVERIFIED", "value": 13000,
            }])
            backup = root / "backup.sqlite3"
            restored = root / "restored.sqlite3"
            for command in (
                ["storage", "backup", "--database", str(database),
                 "--destination", str(backup), "--min-free-mib", "0"],
                ["storage", "restore", "--source", str(backup),
                 "--destination", str(restored), "--min-free-mib", "0"],
            ):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    code = main(command)
                self.assertEqual(code, 0, output.getvalue())
            reopened = SQLiteObservationStore(restored)
            self.assertEqual(
                reopened.query("VIB", "2026-12-18", "2026-12-18")[0]["value"],
                13000,
            )


if __name__ == "__main__":
    unittest.main()
