import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from foq6.recovery import find_recovery_temp_candidates
from foq6.storage import SQLiteObservationStore, StoragePolicy


class RecoveryTempAuditTests(unittest.TestCase):
    def test_reports_only_old_matching_files_without_modifying_them(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            old_backup = root / ".foq6.sqlite3.abcd1234.tmp"
            old_restore = root / ".restored.sqlite3.zxy987.restore"
            fresh = root / ".foq6.sqlite3.fresh123.tmp"
            unrelated = root / "notes.tmp"
            for path in (old_backup, old_restore, fresh, unrelated):
                path.write_bytes(b"synthetic")
            os.utime(old_backup, (1000, 1000))
            os.utime(old_restore, (1000, 1000))
            os.utime(fresh, (9950, 9950))
            before = {path: path.read_bytes() for path in (old_backup, old_restore, fresh, unrelated)}

            results = find_recovery_temp_candidates(root, now=10000, minimum_age_seconds=3600)

            self.assertEqual([item["kind"] for item in results], ["backup_temp", "restore_temp"])
            self.assertTrue(all(item["state"] == "REVIEW_ONLY" for item in results))
            self.assertTrue(all(item["automatic_cleanup"] is False for item in results))
            self.assertEqual({path: path.read_bytes() for path in before}, before)

    def test_audits_real_backup_staging_file_left_by_abrupt_process_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            live = root / "live.sqlite3"
            SQLiteObservationStore(live, StoragePolicy(min_free_disk_bytes=0))
            destination = root / "backup.sqlite3"
            code = (
                "import os, sys; "
                "from foq6.storage import SQLiteObservationStore, StoragePolicy; "
                "SQLiteObservationStore._publish_new_file = staticmethod(lambda temp, target: os._exit(41)); "
                "SQLiteObservationStore(sys.argv[1], StoragePolicy(min_free_disk_bytes=0)).backup(sys.argv[2])"
            )
            child = subprocess.run(
                [sys.executable, "-c", code, str(live), str(destination)],
                check=False,
            )
            self.assertEqual(child.returncode, 41)
            self.assertFalse(destination.exists())

            candidates = list(root.glob(".backup.sqlite3.*.tmp"))
            self.assertEqual(len(candidates), 1)
            staged_file = candidates[0]
            original_bytes = staged_file.read_bytes()
            SQLiteObservationStore._integrity_check(staged_file)

            results = find_recovery_temp_candidates(
                root,
                now=staged_file.stat().st_mtime + 3601,
                minimum_age_seconds=3600,
            )
            self.assertEqual(len(results), 1)
            self.assertEqual(Path(results[0]["path"]).resolve(), staged_file.resolve())
            self.assertEqual(results[0]["kind"], "backup_temp")
            self.assertEqual(results[0]["state"], "REVIEW_ONLY")
            self.assertFalse(results[0]["automatic_cleanup"])
            self.assertEqual(staged_file.read_bytes(), original_bytes)

    def test_audits_real_restore_staging_file_left_by_abrupt_process_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            live = root / "live.sqlite3"
            store = SQLiteObservationStore(live, StoragePolicy(min_free_disk_bytes=0))
            backup = root / "source-backup.sqlite3"
            store.backup(backup)
            destination = root / "restored.sqlite3"
            code = (
                "import os, sys; "
                "from foq6.storage import SQLiteObservationStore, StoragePolicy; "
                "SQLiteObservationStore._publish_new_file = staticmethod(lambda temp, target: os._exit(42)); "
                "SQLiteObservationStore.restore(sys.argv[1], sys.argv[2], StoragePolicy(min_free_disk_bytes=0))"
            )
            child = subprocess.run(
                [sys.executable, "-c", code, str(backup), str(destination)],
                check=False,
            )
            self.assertEqual(child.returncode, 42)
            self.assertFalse(destination.exists())

            candidates = list(root.glob(".restored.sqlite3.*.restore"))
            self.assertEqual(len(candidates), 1)
            staged_file = candidates[0]
            original_bytes = staged_file.read_bytes()
            SQLiteObservationStore._integrity_check(staged_file)

            results = find_recovery_temp_candidates(
                root,
                now=staged_file.stat().st_mtime + 3601,
                minimum_age_seconds=3600,
            )
            self.assertEqual(len(results), 1)
            self.assertEqual(Path(results[0]["path"]).resolve(), staged_file.resolve())
            self.assertEqual(results[0]["kind"], "restore_temp")
            self.assertEqual(results[0]["state"], "REVIEW_ONLY")
            self.assertFalse(results[0]["automatic_cleanup"])
            self.assertEqual(staged_file.read_bytes(), original_bytes)

    def test_missing_directory_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(find_recovery_temp_candidates(Path(folder) / "missing"), [])

    def test_negative_age_threshold_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                find_recovery_temp_candidates(folder, minimum_age_seconds=-1)

    def test_symlink_is_not_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "target"
            target.write_bytes(b"synthetic")
            link = root / ".foq6.sqlite3.link123.tmp"
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("Symlinks are unavailable in this Windows test environment")
            # Derive a synthetic future clock from the link's own metadata.
            # This avoids os.utime(..., follow_symlinks=False), which is not
            # implemented by some Windows Python/filesystem combinations.
            synthetic_now = link.lstat().st_mtime + 3601
            self.assertEqual(find_recovery_temp_candidates(root, now=synthetic_now), [])


if __name__ == "__main__":
    unittest.main()
