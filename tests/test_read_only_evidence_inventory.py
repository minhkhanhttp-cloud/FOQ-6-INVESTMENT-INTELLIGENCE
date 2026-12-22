import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.qualification.read_only_evidence_inventory import inventory_evidence_directory


def snapshot(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            info = path.stat()
            result[path.relative_to(root).as_posix()] = (
                path.read_bytes(), info.st_size, info.st_mtime_ns, getattr(info, "st_ino", None)
            )
    return result


def write_valid_manifest(root):
    entries = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            data = path.read_bytes()
            entries.append({
                "path": path.relative_to(root).as_posix(),
                "size": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
    (root / "manifest.json").write_text(
        json.dumps({"schema_version": "1.0", "files": entries}) + "\n",
        encoding="utf-8",
    )


class ReadOnlyEvidenceInventoryTests(unittest.TestCase):
    def test_real_sigkill_leaves_incomplete_trial_and_missing_manifest_untouched(self):
        if os.name != "posix":
            self.skipTest("SIGKILL process semantics are POSIX-only")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "evidence"
            root.mkdir()
            child_code = r"""
import json, os, signal, sys
from pathlib import Path
root = Path(sys.argv[1])
event = {"event":"trial_started","scenario":"LSI-01","case":"fsync","trial":1,
         "stdout_file":"lsi-01.stdout.json","stderr_file":"lsi-01.stderr.txt"}
with (root / "trial-events.jsonl").open("ab") as stream:
    stream.write((json.dumps(event, sort_keys=True) + "\n").encode())
    stream.flush()
    os.fsync(stream.fileno())
(root / "lsi-01.stdout.json").write_bytes(b'{"scenario":"LSI-01","grade":"CALL-IN-FLIGHT"')
(root / "lsi-01.stderr.txt").write_bytes(b"")
os.kill(os.getpid(), signal.SIGKILL)
"""
            child = subprocess.run([sys.executable, "-c", child_code, str(root)], check=False)
            self.assertEqual(child.returncode, -signal.SIGKILL)
            before = snapshot(root)

            report = inventory_evidence_directory(root)

            self.assertEqual(report["overall"], "INCOMPLETE_EVIDENCE")
            self.assertEqual(report["manifest"]["status"], "MISSING_MANIFEST")
            self.assertEqual(report["journal"]["status"], "JOURNAL_INCOMPLETE")
            self.assertEqual(report["journal"]["incomplete_trials"][0]["issue"], "START_WITHOUT_FINISH")
            self.assertEqual(report["journal"]["referenced_files_missing"], [])
            self.assertFalse(report["mutations_performed"])
            self.assertFalse(report["manifest_created_or_replaced"])
            self.assertEqual(snapshot(root), before)
            self.assertNotIn("manifest.json", {p.name for p in root.iterdir()})

    def test_complete_manifest_and_journal_verify_all_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            event_start = {"event": "trial_started", "scenario": "LSI-01", "case": "fsync",
                           "trial": 1, "stdout_file": "out.json", "stderr_file": "err.txt"}
            record = {"scenario": "LSI-01", "case": "fsync", "trial": 1,
                      "stdout_file": "out.json", "stderr_file": "err.txt"}
            event_finish = {"event": "trial_finished", "record": record}
            (root / "trial-events.jsonl").write_text(
                json.dumps(event_start) + "\n" + json.dumps(event_finish) + "\n", encoding="utf-8"
            )
            (root / "out.json").write_text('{"grade":"CALL-IN-FLIGHT"}', encoding="utf-8")
            (root / "err.txt").write_text("", encoding="utf-8")
            write_valid_manifest(root)

            report = inventory_evidence_directory(root)

            self.assertEqual(report["overall"], "INVENTORY_INTEGRITY_OK", json.dumps(report, sort_keys=True))
            self.assertEqual(report["journal"]["status"], "JOURNAL_COMPLETE")
            self.assertEqual(report["manifest"]["status"], "MANIFEST_VALID")
            self.assertEqual(report["file_count"], 4)
            self.assertTrue(all(item["read_status"] == "READ_OK" for item in report["files"]))

    def test_hash_mismatch_is_reported_without_rewriting_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "trial-events.jsonl").write_text("", encoding="utf-8")
            (root / "raw.bin").write_bytes(b"original")
            write_valid_manifest(root)
            (root / "raw.bin").write_bytes(b"tampered")
            before = snapshot(root)

            report = inventory_evidence_directory(root)

            self.assertEqual(report["overall"], "INCOMPLETE_EVIDENCE")
            self.assertEqual(report["manifest"]["status"], "MANIFEST_MISMATCH")
            self.assertEqual(report["manifest"]["mismatches"][0]["path"], "raw.bin")
            self.assertEqual(snapshot(root), before)

    def test_truncated_journal_tail_is_detected_and_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            raw = b'{"event":"trial_started","scenario":"LSI-01"'
            (root / "trial-events.jsonl").write_bytes(raw)
            before = snapshot(root)

            report = inventory_evidence_directory(root)

            self.assertEqual(report["journal"]["status"], "JOURNAL_INCOMPLETE")
            self.assertEqual(report["journal"]["malformed_lines"][0]["issue"], "TRUNCATED_OR_UNTERMINATED_LINE")
            self.assertEqual(snapshot(root), before)

    def test_missing_declared_file_and_unexpected_file_are_both_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "trial-events.jsonl").write_text("", encoding="utf-8")
            (root / "extra.bin").write_bytes(b"extra")
            manifest = {"files": [
                {"path": "trial-events.jsonl", "size": 0, "sha256": hashlib.sha256(b"").hexdigest()},
                {"path": "missing.bin", "size": 1, "sha256": "0" * 64},
            ]}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            report = inventory_evidence_directory(root)

            self.assertEqual(report["manifest"]["status"], "MANIFEST_MISMATCH")
            self.assertEqual(report["manifest"]["missing_files"], ["missing.bin"])
            self.assertEqual(report["manifest"]["unexpected_files"], ["extra.bin"])

    def test_symlink_is_reported_without_following_target(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "target.bin"
            target.write_bytes(b"do not follow")
            link = root / "linked.bin"
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            report = inventory_evidence_directory(root)
            self.assertEqual(report["overall"], "BLOCKED")
            self.assertIn({"path": "linked.bin", "issue": "REPARSE_POINT_NOT_FOLLOWED"}, report["issues"])
            self.assertNotIn("linked.bin", {item["path"] for item in report["files"]})

    def test_symlink_root_is_blocked(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            real = base / "real"
            real.mkdir()
            alias = base / "alias"
            try:
                alias.symlink_to(real, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            report = inventory_evidence_directory(alias)
            self.assertEqual(report["overall"], "BLOCKED")


    def test_manifest_parent_traversal_and_windows_drive_paths_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "trial-events.jsonl").write_text("", encoding="utf-8")
            manifest = {"files": [
                {"path": "../outside.bin", "size": 1, "sha256": "0" * 64},
                {"path": "C:/outside.bin", "size": 1, "sha256": "0" * 64},
            ]}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            report = inventory_evidence_directory(root)

            self.assertEqual(report["manifest"]["status"], "MANIFEST_MISMATCH")
            self.assertEqual(len(report["manifest"]["invalid_entries"]), 2)



    def test_reparse_point_in_parent_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            real_parent = base / "real"
            evidence = real_parent / "evidence"
            evidence.mkdir(parents=True)
            alias = base / "alias"
            try:
                alias.symlink_to(real_parent, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("directory symlinks unavailable")
            report = inventory_evidence_directory(alias / "evidence")
            self.assertEqual(report["overall"], "BLOCKED")
            self.assertIn("symlink/reparse point", report["error"])



if __name__ == "__main__":
    unittest.main()
