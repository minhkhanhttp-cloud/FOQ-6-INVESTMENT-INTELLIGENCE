"""Cross-platform syntax smoke tests for opt-in Linux FUSE qualification probes.

These tests compile source only. They do not import fusepy, mount FUSE, or
claim that either low-level syscall probe has been executed.
"""
from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBES = (
    ROOT / "tools" / "qualification" / "linux_fuse_fsync_inflight.py",
    ROOT / "tools" / "qualification" / "linux_fuse_rename_inflight.py",
    ROOT / "tools" / "qualification" / "linux_fuse_inflight_qualification.py",
)


class LowLevelProbeSourceTests(unittest.TestCase):
    def test_linux_fuse_qualification_sources_compile_without_optional_fuse_dependency(self):
        for path in PROBES:
            with self.subTest(probe=path.name):
                source = path.read_text(encoding="utf-8")
                compile(source, str(path), "exec")


if __name__ == "__main__":
    unittest.main()
