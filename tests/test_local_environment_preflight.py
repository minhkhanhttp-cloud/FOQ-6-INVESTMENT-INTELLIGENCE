import tempfile
import unittest
from pathlib import Path

from scripts.check_local_environment import inspect_environment


class LocalEnvironmentPreflightTests(unittest.TestCase):
    def test_preflight_reports_environment_without_network_access(self):
        with tempfile.TemporaryDirectory(prefix="foq6-preflight-") as temp_dir:
            result = inspect_environment(temp_dir, minimum_free_mb=0)
            self.assertIn("python_3_12_or_newer", result["checks"])
            self.assertIn("sqlite_available", result["checks"])
            self.assertIn("jsonschema_installed", result["checks"])
            self.assertGreaterEqual(result["free_disk_mb"], 0)
            self.assertTrue(Path(result["data_directory"]).is_dir())
            self.assertIn("No network", result["note"])

    def test_preflight_flags_insufficient_disk_threshold(self):
        with tempfile.TemporaryDirectory(prefix="foq6-preflight-") as temp_dir:
            result = inspect_environment(temp_dir, minimum_free_mb=10**12)
            self.assertFalse(result["checks"]["minimum_free_disk_available"])
            self.assertFalse(result["all_passed"])


if __name__ == "__main__":
    unittest.main()
