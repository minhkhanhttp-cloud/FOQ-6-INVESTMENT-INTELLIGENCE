import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from foq6.cli import main
from foq6.process_lock import RuntimeProcessLock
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

    def test_recovery_temp_audit_is_read_only_and_review_only(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            candidate = root / ".foq6.sqlite3.abcd1234.tmp"
            candidate.write_bytes(b"preserve this staging file")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([
                    "storage", "audit-recovery-temp", "--directory", str(root),
                    "--minimum-age-seconds", "0",
                ])
            result = json.loads(output.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(result["state"], "REVIEW_ONLY")
            self.assertFalse(result["automatic_cleanup"])
            self.assertEqual(result["candidate_count"], 1)
            self.assertEqual(candidate.read_bytes(), b"preserve this staging file")

    def test_recovery_temp_audit_rejects_negative_age(self):
        with tempfile.TemporaryDirectory() as folder:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([
                    "storage", "audit-recovery-temp", "--directory", folder,
                    "--minimum-age-seconds", "-1",
                ])
            self.assertEqual(code, 2)
            self.assertIn("minimum_age_seconds", json.loads(output.getvalue())["message"])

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
                 "--destination", str(restored), "--data-directory", str(root / "maintenance"),
                 "--min-free-mib", "0"],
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

    def test_runtime_lock_check_reports_available_when_no_process_holds_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["storage", "assert-runtime-stopped", "--data-directory", folder])
            self.assertEqual(code, 0)
            result = json.loads(output.getvalue())
            self.assertEqual(result["state"], "AVAILABLE")

    def test_runtime_lock_check_blocks_when_another_process_holds_lease(self):
        import subprocess
        import sys

        with tempfile.TemporaryDirectory() as folder:
            code = (
                "import sys; from foq6.process_lock import RuntimeProcessLock; "
                "lock=RuntimeProcessLock(sys.argv[1]).acquire(); "
                "print('READY', flush=True); sys.stdin.readline(); lock.release()"
            )
            child = subprocess.Popen(
                [sys.executable, "-c", code, folder],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True,
            )
            try:
                self.assertEqual(child.stdout.readline().strip(), "READY")
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    code = main(["storage", "assert-runtime-stopped", "--data-directory", folder])
                self.assertEqual(code, 3)
                result = json.loads(output.getvalue())
                self.assertEqual(result["state"], "BLOCKED")
                self.assertEqual(result["reason"], "RUNTIME_LOCK_HELD")
            finally:
                try:
                    if child.poll() is None:
                        child.stdin.write("\n")
                        child.stdin.flush()
                        child.wait(timeout=10)
                finally:
                    for stream in (child.stdin, child.stdout, child.stderr):
                        if stream is not None:
                            stream.close()


    def test_prepare_upgrade_holds_lease_and_creates_verified_external_backup(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            repository = root / "repo"
            external = root / "external"
            data.mkdir()
            repository.mkdir()
            external.mkdir()
            database = data / "foq6.sqlite3"
            store = SQLiteObservationStore(database)
            store.insert_observations([{
                "observation_id": "UPGRADE-1", "ticker": "VIB", "metric": "close",
                "trading_date": "2026-12-18", "source_id": "TEST",
                "retrieved_at": "2026-12-18T10:00:00+07:00",
                "verification_status": "UNVERIFIED", "value": 13000,
            }])
            backup = external / "pre-upgrade.sqlite3"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([
                    "storage", "prepare-upgrade", "--database", str(database),
                    "--data-directory", str(data), "--backup", str(backup),
                    "--repository", str(repository), "--min-free-mib", "0",
                ])
            self.assertEqual(code, 0, output.getvalue())
            self.assertTrue(backup.is_file())
            self.assertEqual(SQLiteObservationStore(backup).verify_integrity()["integrity"], "ok")
            self.assertEqual(
                SQLiteObservationStore(database).query("VIB", "2026-12-18", "2026-12-18")[0]["value"],
                13000,
            )

    def test_prepare_upgrade_is_blocked_when_runtime_lease_is_held(self):
        import subprocess
        import sys

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            repository = root / "repo"
            external = root / "external"
            data.mkdir()
            repository.mkdir()
            external.mkdir()
            database = data / "foq6.sqlite3"
            SQLiteObservationStore(database)
            backup = external / "blocked.sqlite3"
            code = (
                "import sys; from foq6.process_lock import RuntimeProcessLock; "
                "lock=RuntimeProcessLock(sys.argv[1]).acquire(); "
                "print('READY', flush=True); sys.stdin.readline(); lock.release()"
            )
            child = subprocess.Popen(
                [sys.executable, "-c", code, str(data)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True,
            )
            try:
                self.assertEqual(child.stdout.readline().strip(), "READY")
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    result = main([
                        "storage", "prepare-upgrade", "--database", str(database),
                        "--data-directory", str(data), "--backup", str(backup),
                        "--repository", str(repository), "--min-free-mib", "0",
                    ])
                self.assertEqual(result, 3)
                self.assertFalse(backup.exists())
            finally:
                try:
                    if child.poll() is None:
                        child.stdin.write("\n")
                        child.stdin.flush()
                        child.wait(timeout=10)
                finally:
                    for stream in (child.stdin, child.stdout, child.stderr):
                        if stream is not None:
                            stream.close()

    def test_restore_is_blocked_when_runtime_lease_is_held(self):
        import subprocess
        import sys

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            source = root / "verified-backup.sqlite3"
            SQLiteObservationStore(source)
            destination = root / "restored.sqlite3"
            code = (
                "import sys; from foq6.process_lock import RuntimeProcessLock; "
                "lock=RuntimeProcessLock(sys.argv[1]).acquire(); "
                "print('READY', flush=True); sys.stdin.readline(); lock.release()"
            )
            child = subprocess.Popen(
                [sys.executable, "-c", code, str(data)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True,
            )
            try:
                self.assertEqual(child.stdout.readline().strip(), "READY")
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    result = main([
                        "storage", "restore", "--source", str(source),
                        "--destination", str(destination), "--data-directory", str(data),
                        "--min-free-mib", "0",
                    ])
                self.assertEqual(result, 3)
                self.assertEqual(json.loads(output.getvalue())["state"], "BLOCKED")
                self.assertFalse(destination.exists())
            finally:
                try:
                    if child.poll() is None:
                        child.stdin.write("\n")
                        child.stdin.flush()
                        child.wait(timeout=10)
                finally:
                    for stream in (child.stdin, child.stdout, child.stderr):
                        if stream is not None:
                            stream.close()

    def test_successful_restore_releases_lifecycle_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            data.mkdir()
            source = root / "verified-backup.sqlite3"
            SQLiteObservationStore(source)
            destination = root / "restored.sqlite3"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([
                    "storage", "restore", "--source", str(source),
                    "--destination", str(destination), "--data-directory", str(data),
                    "--min-free-mib", "0",
                ])
            self.assertEqual(code, 0, output.getvalue())
            self.assertTrue(destination.is_file())
            # A subsequent maintenance operation must be able to acquire the
            # lease; this catches a leaked descriptor after the restore returns.
            with RuntimeProcessLock(data):
                pass

    def test_failed_prepare_upgrade_releases_lifecycle_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "data"
            repository = root / "repo"
            external = root / "external"
            data.mkdir()
            repository.mkdir()
            external.mkdir()
            database = data / "foq6.sqlite3"
            SQLiteObservationStore(database)
            existing_backup = external / "already-exists.sqlite3"
            existing_backup.write_bytes(b"preserve")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([
                    "storage", "prepare-upgrade", "--database", str(database),
                    "--data-directory", str(data), "--backup", str(existing_backup),
                    "--repository", str(repository), "--min-free-mib", "0",
                ])
            self.assertEqual(code, 2)
            self.assertEqual(existing_backup.read_bytes(), b"preserve")
            with RuntimeProcessLock(data):
                pass


if __name__ == "__main__":
    unittest.main()
