"""Cross-platform syntax smoke tests for opt-in Linux FUSE qualification probes.

These tests compile source only. They do not import fusepy, mount FUSE, or
claim that either low-level syscall probe has been executed.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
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
            "kill_sent_while_rename_held": True,
            "fuse_callback_phase": "callback_reply_raised_EINTR",
            "child_terminated_after_rename_reply": True,
            "child_returncode": -9,
            "child_pid": 4321,
            "fuse_request_context": {"uid": 1000, "gid": 1000, "pid": 4321},
            "fuse_request_pid_matches_child": True,
        }
        self.assertTrue(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_absent", evidence
        ))
        self.assertFalse(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_exists", evidence
        ))

    def test_missing_fuse_request_context_fails_closed(self):
        evidence = {
            "scenario": "LSI-01",
            "fsync_request_observed": True,
            "child_alive_while_request_held": True,
            "kill_sent_while_fsync_held": True,
            "fuse_callback_phase": "callback_reply_returned",
            "child_terminated_after_fsync_reply": True,
            "child_returncode": -9,
            "child_pid": 4321,
            "fuse_request_context": None,
            "fuse_request_pid_matches_child": False,
        }
        self.assertFalse(RUNNER.correlation_checks("LSI-01", "fsync", evidence))

    def test_rename_evidence_must_match_the_expected_syscall_paths(self):
        evidence = {
            "scenario": "LSI-02",
            "case": "destination_exists",
            "rename_request_observed": True,
            "rename_arguments": ["/wrong.bin", "/destination.bin"],
            "child_alive_while_request_held": True,
            "kill_sent_while_rename_held": True,
            "fuse_callback_phase": "callback_reply_raised_EINTR",
            "child_terminated_after_rename_reply": True,
            "child_returncode": -9,
            "child_pid": 4321,
            "fuse_request_context": {"uid": 1000, "gid": 1000, "pid": 4321},
            "fuse_request_pid_matches_child": True,
        }
        self.assertFalse(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_exists", evidence
        ))


    def test_fsync_evidence_requires_kernel_request_pid_to_match_child(self):
        evidence = {
            "scenario": "LSI-01",
            "fsync_request_observed": True,
            "child_alive_while_request_held": True,
            "kill_sent_while_fsync_held": True,
            "fuse_callback_phase": "callback_reply_returned",
            "child_terminated_after_fsync_reply": True,
            "child_returncode": -9,
            "child_pid": 4321,
            "fuse_request_context": {"uid": 1000, "gid": 1000, "pid": 4321},
            "fuse_request_pid_matches_child": True,
        }
        self.assertTrue(RUNNER.correlation_checks("LSI-01", "fsync", evidence))
        evidence["fuse_request_context"]["pid"] = 9999
        self.assertFalse(RUNNER.correlation_checks("LSI-01", "fsync", evidence))

    def test_rename_evidence_requires_kernel_request_pid_to_match_child(self):
        evidence = {
            "scenario": "LSI-02",
            "case": "destination_absent",
            "rename_request_observed": True,
            "rename_arguments": ["/source.bin", "/destination.bin"],
            "child_alive_while_request_held": True,
            "kill_sent_while_rename_held": True,
            "fuse_callback_phase": "callback_reply_raised_EINTR",
            "child_terminated_after_rename_reply": True,
            "child_returncode": -9,
            "child_pid": 4321,
            "fuse_request_context": {"uid": 1000, "gid": 1000, "pid": 4321},
            "fuse_request_pid_matches_child": True,
        }
        self.assertTrue(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_absent", evidence
        ))
        evidence["fuse_request_pid_matches_child"] = False
        self.assertFalse(RUNNER.correlation_checks(
            "LSI-02", "rename_destination_absent", evidence
        ))

    def test_fuse_probe_sources_capture_request_context(self):
        for path in PROBES[:2]:
            with self.subTest(probe=path.name):
                source = path.read_text(encoding="utf-8")
                self.assertIn("fuse_get_context", source)
                self.assertIn("uid, gid, pid = fuse_get_context()", source)
                self.assertIn('"pid": int(pid)', source)

    def test_trial_journal_is_append_only_and_records_unfinished_trial(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = Path(directory) / "trial-events.jsonl"
            RUNNER.append_journal(journal, {
                "event": "trial_started", "scenario": "LSI-02",
                "case": "rename_destination_exists", "trial": 1,
            })
            RUNNER.append_journal(journal, {
                "event": "trial_finished", "record": {
                    "runner_result": "BLOCKED", "exit_code": None,
                },
            })
            events = [
                json.loads(line)
                for line in journal.read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual(len(events), 2)
            self.assertEqual(events[0]["event"], "trial_started")
            self.assertEqual(events[1]["event"], "trial_finished")

    def test_interrupted_trial_journal_can_be_identified_without_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = Path(directory) / "trial-events.jsonl"
            RUNNER.append_journal(journal, {
                "event": "trial_started", "scenario": "LSI-01",
                "case": "fsync", "trial": 2,
            })
            events = [
                json.loads(line)
                for line in journal.read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual([event["event"] for event in events], ["trial_started"])
            self.assertFalse((Path(directory) / "manifest.json").exists())

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux /proc process-state check required")
    def test_probe_timeout_terminates_the_entire_process_group(self):
        import os
        import subprocess
        import sys
        import time

        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "grandchild.pid"
            child_code = (
                "import subprocess,sys,time,pathlib; "
                "p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)']); "
                "pathlib.Path(sys.argv[1]).write_text(str(p.pid)); "
                "time.sleep(60)"
            )
            command = [sys.executable, "-c", child_code, str(marker)]
            with (Path(directory) / "out").open("wb") as stdout_stream, \
                 (Path(directory) / "err").open("wb") as stderr_stream:
                exit_code, timed_out = RUNNER.run_probe(
                    command, Path(directory), stdout_stream, stderr_stream, 0.5
                )
            self.assertTrue(timed_out)
            self.assertIsNone(exit_code)
            descendant_pid = int(marker.read_text(encoding="utf-8"))
            # A killed descendant may briefly remain as a zombie until reaped by init.
            try:
                os.kill(descendant_pid, 0)
            except ProcessLookupError:
                pass
            else:
                stat_path = Path(f"/proc/{descendant_pid}/stat")
                if stat_path.exists():
                    self.assertEqual(stat_path.read_text().split()[2], "Z")

    def test_linux_fuse_qualification_sources_compile_without_optional_fuse_dependency(self):
        for path in PROBES:
            with self.subTest(probe=path.name):
                source = path.read_text(encoding="utf-8")
                compile(source, str(path), "exec")


if __name__ == "__main__":
    unittest.main()
