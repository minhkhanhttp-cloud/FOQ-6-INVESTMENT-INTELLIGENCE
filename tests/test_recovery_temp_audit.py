import os
import tempfile
import unittest
from pathlib import Path

from foq6.recovery import find_recovery_temp_candidates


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
