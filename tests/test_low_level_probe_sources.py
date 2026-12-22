"""Cross-platform syntax smoke tests for opt-in Linux FUSE qualification probes.

These tests compile source only. They do not import fusepy, mount FUSE, or
claim that either low-level syscall probe has been executed.
"""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBES = (
    ROOT / "tools" / "qualification" / "linux_fuse_fsync_inflight.py",
    ROOT / "tools" / "qualification" / "linux_fuse_rename_inflight.py",
    ROOT / "tools" / "qualification" / "linux_fuse_inflight_qualification.py",
)


RUNNER_PATH = ROOT / "tools" / "qualification" / "linux_fuse_inflight_qualification.py"
SPEC = importlib.util.spec_from_file_location("foq6_fuse_qualification_runner", RUNNER_PATH)
assert SPEC is not None and SPEC.loader is not None
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


class LowLevelProbeSourceTests(unittest.TestCase):
    def test_rename_evidence_must_match_the_scheduled_destination_case(self):
        evidence = {
            "scenario": "LSI-02",
            "case": "destination_absent",
            "rename_request_observed": True,
            "rename_arguments": ["/source.bin", "/destination.bin"],
            "child_alive_while_request_held": True,
            "child_terminated_before_rename_reply": True,
            "child_returncode": -9,
        }
        self.assertTrue(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_absent", evidence
        ))
        self.assertFalse(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_exists", evidence
        ))

    def test_rename_evidence_must_match_the_expected_syscall_paths(self):
        evidence = {
            "scenario": "LSI-02",
            "case": "destination_exists",
            "rename_request_observed": True,
            "rename_arguments": ["/wrong.bin", "/destination.bin"],
            "child_alive_while_request_held": True,
            "child_terminated_before_rename_reply": True,
            "child_returncode": -9,
        }
        self.assertFalse(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_exists", evidence
        ))

    def test_linux_fuse_qualification_sources_compile_without_optional_fuse_dependency(self):
        for path in PROBES:
            with self.subTest(probe=path.name):
                source = path.read_text(encoding="utf-8")
                compile(source, str(path), "exec")


if __name__ == "__main__":
    unittest.main()
