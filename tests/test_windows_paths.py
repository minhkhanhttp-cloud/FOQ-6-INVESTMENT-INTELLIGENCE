import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from foq6.windows_paths import canonical_path, is_within, validate_backup_destination


class WindowsCanonicalPathTests(unittest.TestCase):
    def test_normal_destination_outside_protected_roots_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            repo = root / "repo"
            data = root / "profile" / "FOQ-6" / "data"
            backup = root / "backups" / "foq6.sqlite3"
            repo.mkdir()
            data.mkdir(parents=True)
            result = validate_backup_destination(
                backup, repository=repo, data_directory=data,
                database=data / "foq6.sqlite3",
            )
            self.assertTrue(result["valid"])
            self.assertIn("REALPATH", result["path_resolution"])

    def test_rejects_direct_destination_inside_repository_or_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            repo = root / "repo"
            data = root / "data"
            repo.mkdir()
            data.mkdir()
            for candidate, expected in (
                (repo / "backup.sqlite3", "repository"),
                (data / "backup.sqlite3", "data directory"),
            ):
                with self.subTest(candidate=candidate):
                    with self.assertRaisesRegex(ValueError, expected):
                        validate_backup_destination(
                            candidate, repository=repo, data_directory=data,
                            database=data / "foq6.sqlite3",
                        )

    def test_rejects_symlink_alias_into_repository(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            repo = root / "repo"
            alias = root / "external-alias"
            data = root / "data"
            repo.mkdir()
            data.mkdir()
            try:
                alias.symlink_to(repo, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Directory symlinks are unavailable without Windows Developer Mode/admin")
            candidate = alias / "backup.sqlite3"
            self.assertTrue(is_within(candidate, repo))
            with self.assertRaisesRegex(ValueError, "repository"):
                validate_backup_destination(
                    candidate, repository=repo, data_directory=data,
                    database=data / "foq6.sqlite3",
                )

    def test_rejects_symlink_alias_into_live_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            repo = root / "repo"
            data = root / "data"
            alias = root / "external-data-alias"
            repo.mkdir()
            data.mkdir()
            try:
                alias.symlink_to(data, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Directory symlinks are unavailable without Windows Developer Mode/admin")
            with self.assertRaisesRegex(ValueError, "data directory"):
                validate_backup_destination(
                    alias / "backup.sqlite3", repository=repo,
                    data_directory=data, database=data / "foq6.sqlite3",
                )

    def test_rejects_same_database_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            repo, data = root / "repo", root / "data"
            repo.mkdir()
            data.mkdir()
            with self.assertRaisesRegex(ValueError, "live database"):
                validate_backup_destination(
                    data / "foq6.sqlite3", repository=repo,
                    data_directory=data / "other", database=data / "foq6.sqlite3",
                )

    def test_resolves_existing_parent_for_new_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            real = root / "real"
            alias = root / "alias"
            real.mkdir()
            try:
                alias.symlink_to(real, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Directory symlinks are unavailable")
            self.assertEqual(canonical_path(alias / "new.db"), canonical_path(real / "new.db"))


    def _create_windows_junction(self, alias: Path, target: Path) -> None:
        if os.name != "nt":
            self.skipTest("Windows junction qualification runs only on Windows")
        result = subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(alias), str(target)],
            capture_output=True, text=True, check=False,
        )
        if result.returncode != 0:
            raise AssertionError(
                "Windows runner must support junction creation for this qualification: "
                + (result.stderr or result.stdout).strip()
            )

    def test_rejects_junction_alias_into_repository(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            repo = root / "repo"
            alias = root / "repository-junction"
            data = root / "data"
            repo.mkdir()
            data.mkdir()
            self._create_windows_junction(alias, repo)
            try:
                with self.assertRaisesRegex(ValueError, "repository"):
                    validate_backup_destination(
                        alias / "backup.sqlite3", repository=repo,
                        data_directory=data, database=data / "foq6.sqlite3",
                    )
            finally:
                alias.rmdir()

    def test_canonical_path_resolves_windows_junction_parent(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            real = root / "real"
            alias = root / "junction"
            real.mkdir()
            self._create_windows_junction(alias, real)
            try:
                self.assertEqual(
                    canonical_path(alias / "new.sqlite3"),
                    canonical_path(real / "new.sqlite3"),
                )
            finally:
                alias.rmdir()


if __name__ == "__main__":
    unittest.main()
