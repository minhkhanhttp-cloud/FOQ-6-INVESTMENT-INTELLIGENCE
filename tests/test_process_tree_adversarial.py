"""Adversarial, Linux-only tests for the FUSE qualification runner's process cleanup.

These tests exercise process-group cleanup only. They do not mount FUSE or
claim that LSI-01/LSI-02 syscalls have been qualified.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import importlib.util


ROOT = Path(__file__).resolve().parents[1]
RUNNER_PATH = ROOT / "tools" / "qualification" / "linux_fuse_inflight_qualification.py"
SPEC = importlib.util.spec_from_file_location("foq6_fuse_runner_adversarial", RUNNER_PATH)
assert SPEC is not None and SPEC.loader is not None
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


def proc_state(pid: int) -> str | None:
    """Return Linux /proc state, tolerating a process that has already exited."""
    stat = Path(f"/proc/{pid}/stat")
    try:
        raw = stat.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    # comm is parenthesized and may contain spaces; fields after its final ')'
    # begin with state, then ppid, then process group.
    tail = raw[raw.rfind(")") + 2 :].split()
    return tail[0] if tail else None


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux process groups and /proc required")
class ProcessTreeAdversarialTests(unittest.TestCase):
    def test_timeout_kills_three_generations_that_ignore_sigterm(self):
        with tempfile.TemporaryDirectory(prefix="foq6-process-tree-") as directory:
            root = Path(directory)
            evidence = root / "pids.json"
            grandchild_code = (
                "import json,os,signal,sys,time,pathlib; "
                "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                "pathlib.Path(sys.argv[1]).write_text(json.dumps("
                "{'grandchild':os.getpid(),'pgid':os.getpgrp()})); "
                "time.sleep(60)"
            )
            child_code = (
                "import json,os,signal,subprocess,sys,time,pathlib; "
                "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                "p=subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2]]); "
                "pathlib.Path(sys.argv[3]).write_text(json.dumps("
                "{'child':os.getpid(),'pgid':os.getpgrp()})); "
                "time.sleep(60)"
            )
            root_code = (
                "import json,os,signal,subprocess,sys,time,pathlib; "
                "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                "p=subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]]); "
                "pathlib.Path(sys.argv[5]).write_text(json.dumps("
                "{'root':os.getpid(),'pgid':os.getpgrp()})); "
                "time.sleep(60)"
            )
            child_evidence = root / "child.json"
            grandchild_evidence = root / "grandchild.json"
            command = [
                sys.executable, "-c", root_code,
                child_code, grandchild_code,
                str(grandchild_evidence), str(child_evidence), str(evidence),
            ]

            with (root / "stdout.bin").open("wb") as stdout_stream, \
                 (root / "stderr.bin").open("wb") as stderr_stream:
                exit_code, timed_out = RUNNER.run_probe(
                    command, root, stdout_stream, stderr_stream, 0.5
                )

            self.assertTrue(timed_out)
            self.assertIsNone(exit_code)
            self.assertTrue(evidence.exists(), "root process did not publish its PID evidence")
            self.assertTrue(child_evidence.exists(), "child process did not publish its PID evidence")
            self.assertTrue(grandchild_evidence.exists(), "grandchild process did not publish its PID evidence")

            records = [
                json.loads(evidence.read_text(encoding="utf-8")),
                json.loads(child_evidence.read_text(encoding="utf-8")),
                json.loads(grandchild_evidence.read_text(encoding="utf-8")),
            ]
            pids = [record[key] for record, key in zip(records, ("root", "child", "grandchild"))]
            pgids = [record["pgid"] for record in records]
            self.assertEqual(len(set(pids)), 3, "expected three distinct process IDs")
            self.assertEqual(set(pgids), {pids[0]}, "all generations must share the isolated process group")

            # SIGKILL is asynchronous; allow the kernel to publish exit states.
            deadline = time.monotonic() + 3.0
            remaining_live = {}
            while time.monotonic() < deadline:
                remaining_live = {
                    pid: proc_state(pid)
                    for pid in pids
                    if proc_state(pid) not in (None, "Z")
                }
                if not remaining_live:
                    break
                time.sleep(0.05)
            self.assertEqual(
                remaining_live, {},
                "a process in the timed-out process group remained alive",
            )


    def test_runner_signal_interrupt_cleans_descendant_process_tree(self):
        """SIGTERM to the runner must unwind run_probe and kill all probe descendants."""
        with tempfile.TemporaryDirectory(prefix="foq6-signal-tree-") as directory:
            root = Path(directory)
            evidence = root / "pids.json"
            ready = root / "ready"
            child_evidence = root / "child.json"
            grandchild_evidence = root / "grandchild.json"

            grandchild_code = (
                "import json,os,signal,sys,time,pathlib; "
                "signal.signal(signal.SIGTERM,signal.SIG_IGN); "
                "pathlib.Path(sys.argv[1]).write_text(json.dumps("
                "{'pid':os.getpid(),'pgid':os.getpgrp()})); time.sleep(60)"
            )
            child_code = (
                "import json,os,signal,subprocess,sys,time,pathlib; "
                "signal.signal(signal.SIGTERM,signal.SIG_IGN); "
                "subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2]]); "
                "pathlib.Path(sys.argv[3]).write_text(json.dumps("
                "{'pid':os.getpid(),'pgid':os.getpgrp()})); time.sleep(60)"
            )
            root_code = (
                "import json,os,signal,subprocess,sys,time,pathlib; "
                "signal.signal(signal.SIGTERM,signal.SIG_IGN); "
                "subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]]); "
                "pathlib.Path(sys.argv[5]).write_text(json.dumps("
                "{'pid':os.getpid(),'pgid':os.getpgrp()})); time.sleep(60)"
            )
            harness = r"""
import importlib.util, pathlib, signal, sys
runner_path, root, root_code, child_code, grandchild_code, grandchild_file, child_file, root_file, ready = sys.argv[1:]
spec = importlib.util.spec_from_file_location("runner_under_test", runner_path)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
for sig in (signal.SIGINT, signal.SIGTERM):
    signal.signal(sig, lambda signum, frame: (_ for _ in ()).throw(KeyboardInterrupt("signal")))
command = [sys.executable, "-c", root_code, child_code, grandchild_code, grandchild_file, child_file, root_file]
pathlib.Path(ready).write_text("ready")
try:
    with open(pathlib.Path(root) / "out", "wb") as out, open(pathlib.Path(root) / "err", "wb") as err:
        runner.run_probe(command, pathlib.Path(root), out, err, 60.0)
except KeyboardInterrupt:
    raise SystemExit(130)
"""
            command = [
                sys.executable, "-c", harness, str(RUNNER_PATH), str(root),
                root_code, child_code, grandchild_code, str(grandchild_evidence),
                str(child_evidence), str(evidence), str(ready),
            ]
            runner_process = subprocess.Popen(command, cwd=ROOT)
            try:
                deadline = time.monotonic() + 8.0
                while time.monotonic() < deadline:
                    if ready.exists() and evidence.exists() and child_evidence.exists() and grandchild_evidence.exists():
                        break
                    if runner_process.poll() is not None:
                        self.fail(f"runner harness exited early: {runner_process.returncode}")
                    time.sleep(0.05)
                else:
                    self.fail("process tree did not become ready before signal deadline")

                records = [
                    json.loads(evidence.read_text()),
                    json.loads(child_evidence.read_text()),
                    json.loads(grandchild_evidence.read_text()),
                ]
                pids = [record["pid"] for record in records]
                pgids = {record["pgid"] for record in records}
                self.assertEqual(len(set(pids)), 3)
                self.assertEqual(pgids, {pids[0]})

                runner_process.send_signal(signal.SIGTERM)
                self.assertEqual(runner_process.wait(timeout=8.0), 130)

                deadline = time.monotonic() + 3.0
                remaining_live = {}
                while time.monotonic() < deadline:
                    remaining_live = {
                        pid: proc_state(pid) for pid in pids
                        if proc_state(pid) not in (None, "Z")
                    }
                    if not remaining_live:
                        break
                    time.sleep(0.05)
                self.assertEqual(remaining_live, {}, "SIGTERM left a probe descendant executing")
            finally:
                if runner_process.poll() is None:
                    runner_process.kill()
                    runner_process.wait()

    def test_unexpected_wait_exception_still_terminates_process_group(self):
        class FakeProcess:
            pid = 424242

            def __init__(self):
                self.wait_calls = 0
                self.kill_calls = 0

            def wait(self, timeout=None):
                self.wait_calls += 1
                if self.wait_calls == 1:
                    raise OSError("injected wait failure")
                return -9

            def kill(self):
                self.kill_calls += 1

        process = FakeProcess()
        with tempfile.TemporaryDirectory() as directory:
            with (Path(directory) / "out").open("wb") as stdout_stream, \
                 (Path(directory) / "err").open("wb") as stderr_stream, \
                 mock.patch.object(RUNNER.subprocess, "Popen", return_value=process), \
                 mock.patch.object(RUNNER.os, "killpg") as killpg, \
                 mock.patch.object(RUNNER.time, "sleep"):
                with self.assertRaisesRegex(OSError, "injected wait failure"):
                    RUNNER.run_probe(
                        ["unused"], Path(directory), stdout_stream, stderr_stream, 1.0
                    )

        self.assertEqual(
            [call.args for call in killpg.call_args_list],
            [(process.pid, signal.SIGTERM), (process.pid, signal.SIGKILL)],
        )
        self.assertEqual(process.wait_calls, 2)


    def test_runner_interrupt_preserves_completed_trial_journal_and_manifest(self):
        """An interrupted run must seal a manifest over completed and partial evidence."""
        with tempfile.TemporaryDirectory(prefix="foq6-runner-interrupt-") as directory:
            parent = Path(directory)
            evidence_dir = parent / "evidence"
            original_exists = Path.exists

            def exists_with_fuse(path):
                if str(path) == "/dev/fuse":
                    return True
                return original_exists(path)

            calls = 0

            def interrupted_probe(command, cwd, stdout_stream, stderr_stream, timeout):
                nonlocal calls
                calls += 1
                if calls == 1:
                    stdout_stream.write(b'{"grade":"BLOCKED"}\\n')
                    stdout_stream.flush()
                    stderr_stream.write(b"first trial completed\\n")
                    stderr_stream.flush()
                    return 1, False
                raise KeyboardInterrupt("injected between trial start and completion")

            argv = [
                "linux_fuse_inflight_qualification.py",
                "--evidence-dir", str(evidence_dir),
                "--trials", "3",
                "--timeout", "1",
            ]
            with mock.patch.object(RUNNER.sys, "argv", argv), mock.patch.object(RUNNER.os, "geteuid", return_value=0), mock.patch.object(Path, "exists", exists_with_fuse), mock.patch.object(RUNNER, "run_probe", side_effect=interrupted_probe):
                self.assertEqual(RUNNER.main(), 130)

            manifest_path = evidence_dir / "manifest.json"
            journal_path = evidence_dir / "trial-events.jsonl"
            self.assertTrue(manifest_path.is_file())
            self.assertTrue(journal_path.is_file())
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            events = [
                json.loads(line)
                for line in journal_path.read_text(encoding="utf-8").splitlines()
            ]

            self.assertEqual(manifest["overall"], "INTERRUPTED")
            self.assertTrue(manifest["interrupted"])
            self.assertEqual(manifest["total_trials"], 1)
            self.assertEqual(len(manifest["records"]), 1)
            self.assertEqual(
                [event["event"] for event in events],
                ["trial_started", "trial_finished", "trial_started"],
            )
            self.assertEqual(calls, 2)

            # The first trial's record and raw streams are retained and hashed.
            recorded_names = {item["path"] for item in manifest["files"]}
            self.assertIn("trial-events.jsonl", recorded_names)
            self.assertIn("lsi-01-fsync-trial-01.stdout.json", recorded_names)
            self.assertIn("lsi-01-fsync-trial-01.stderr.txt", recorded_names)
            for item in manifest["files"]:
                path = evidence_dir / item["path"]
                self.assertTrue(path.is_file(), item["path"])
                self.assertEqual(path.stat().st_size, item["size"])
                self.assertEqual(RUNNER.sha256(path), item["sha256"])

            # The interrupted second trial has only a start event and empty
            # raw streams; it is not falsely represented as a completed trial.
            partial_stdout = evidence_dir / "lsi-01-fsync-trial-02.stdout.json"
            partial_stderr = evidence_dir / "lsi-01-fsync-trial-02.stderr.txt"
            self.assertTrue(partial_stdout.is_file())
            self.assertTrue(partial_stderr.is_file())
            self.assertEqual(partial_stdout.read_bytes(), b"")
            self.assertEqual(partial_stderr.read_bytes(), b"")


    def test_external_sigterm_during_runner_trial_seals_evidence_and_kills_probe(self):
        """An OS signal during a real child wait must clean it up and seal evidence."""
        with tempfile.TemporaryDirectory(prefix="foq6-runner-sigterm-") as directory:
            root = Path(directory)
            evidence_dir = root / "evidence"
            pid_file = root / "probe.pid"
            probe_script = root / "held_probe.py"
            probe_script.write_text(
                """import os, pathlib, signal, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
pathlib.Path(os.environ["FOQ6_TEST_CHILD_PID_FILE"]).write_text(str(os.getpid()))
time.sleep(60)
""",
                encoding="utf-8",
            )
            harness = r"""
import importlib.util, os, pathlib, sys
runner_path, evidence_dir, probe_path, pid_file = sys.argv[1:]
spec = importlib.util.spec_from_file_location("runner_under_test", runner_path)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
original_exists = pathlib.Path.exists
def exists_with_fuse(path):
    if str(path) == "/dev/fuse":
        return True
    return original_exists(path)
pathlib.Path.exists = exists_with_fuse
os.environ["FOQ6_TEST_CHILD_PID_FILE"] = pid_file
runner.os.geteuid = lambda: 0
runner.PROBES = {"LSI-01": pathlib.Path(probe_path), "LSI-02": pathlib.Path(probe_path)}
sys.argv = [
    "linux_fuse_inflight_qualification.py",
    "--evidence-dir", evidence_dir,
    "--trials", "3",
    "--timeout", "1",
]
raise SystemExit(runner.main())
"""
            command = [
                sys.executable, "-c", harness, str(RUNNER_PATH),
                str(evidence_dir), str(probe_script), str(pid_file),
            ]
            runner_process = subprocess.Popen(command, cwd=ROOT)
            try:
                deadline = time.monotonic() + 8.0
                while time.monotonic() < deadline:
                    if pid_file.exists():
                        break
                    if runner_process.poll() is not None:
                        self.fail(f"runner exited before probe started: {runner_process.returncode}")
                    time.sleep(0.05)
                else:
                    self.fail("probe child did not start before SIGTERM deadline")

                child_pid = int(pid_file.read_text(encoding="utf-8"))
                runner_process.send_signal(signal.SIGTERM)
                self.assertEqual(runner_process.wait(timeout=8.0), 130)

                deadline = time.monotonic() + 3.0
                child_state = proc_state(child_pid)
                while time.monotonic() < deadline and child_state not in (None, "Z"):
                    time.sleep(0.05)
                    child_state = proc_state(child_pid)
                self.assertIn(child_state, (None, "Z"), "SIGTERM cleanup left probe child executing")

                manifest_path = evidence_dir / "manifest.json"
                journal_path = evidence_dir / "trial-events.jsonl"
                self.assertTrue(manifest_path.is_file())
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                events = [
                    json.loads(line)
                    for line in journal_path.read_text(encoding="utf-8").splitlines()
                ]
                self.assertEqual(manifest["overall"], "INTERRUPTED")
                self.assertTrue(manifest["interrupted"])
                self.assertEqual(manifest["total_trials"], 0)
                self.assertEqual([event["event"] for event in events], ["trial_started"])
                for item in manifest["files"]:
                    path = evidence_dir / item["path"]
                    self.assertTrue(path.is_file(), item["path"])
                    self.assertEqual(path.stat().st_size, item["size"])
                    self.assertEqual(RUNNER.sha256(path), item["sha256"])
            finally:
                if runner_process.poll() is None:
                    runner_process.kill()
                    runner_process.wait()


    def test_external_sigterm_preserves_partial_child_stdout_stderr_and_manifest_hashes(self):
        """SIGTERM after flushed partial output must preserve exact raw bytes."""
        with tempfile.TemporaryDirectory(prefix="foq6-partial-output-sigterm-") as directory:
            root = Path(directory)
            evidence_dir = root / "evidence"
            pid_file = root / "probe.pid"
            probe_script = root / "partial_probe.py"
            expected_stdout = b'{"grade":"CALL-IN-FLIGHT","phase":"started"'
            expected_stderr = b"probe: entered held phase; response pending"
            probe_script.write_text(
                """import os, pathlib, signal, sys, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
sys.stdout.buffer.write(%r)
sys.stdout.buffer.flush()
sys.stderr.buffer.write(%r)
sys.stderr.buffer.flush()
pathlib.Path(os.environ["FOQ6_TEST_CHILD_PID_FILE"]).write_text(str(os.getpid()))
time.sleep(60)
""" % (expected_stdout, expected_stderr),
                encoding="utf-8",
            )
            harness = r"""
import importlib.util, os, pathlib, sys
runner_path, evidence_dir, probe_path, pid_file = sys.argv[1:]
spec = importlib.util.spec_from_file_location("runner_under_test", runner_path)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
original_exists = pathlib.Path.exists
def exists_with_fuse(path):
    if str(path) == "/dev/fuse":
        return True
    return original_exists(path)
pathlib.Path.exists = exists_with_fuse
os.environ["FOQ6_TEST_CHILD_PID_FILE"] = pid_file
runner.os.geteuid = lambda: 0
runner.PROBES = {"LSI-01": pathlib.Path(probe_path), "LSI-02": pathlib.Path(probe_path)}
sys.argv = ["linux_fuse_inflight_qualification.py", "--evidence-dir", evidence_dir,
            "--trials", "3", "--timeout", "1"]
raise SystemExit(runner.main())
"""
            command = [
                sys.executable, "-c", harness, str(RUNNER_PATH),
                str(evidence_dir), str(probe_script), str(pid_file),
            ]
            runner_process = subprocess.Popen(command, cwd=ROOT)
            try:
                deadline = time.monotonic() + 8.0
                while time.monotonic() < deadline:
                    if pid_file.exists():
                        break
                    if runner_process.poll() is not None:
                        self.fail(f"runner exited before partial output: {runner_process.returncode}")
                    time.sleep(0.05)
                else:
                    self.fail("probe did not flush partial stdout/stderr before SIGTERM")

                child_pid = int(pid_file.read_text(encoding="utf-8"))
                runner_process.send_signal(signal.SIGTERM)
                self.assertEqual(runner_process.wait(timeout=8.0), 130)

                deadline = time.monotonic() + 3.0
                child_state = proc_state(child_pid)
                while time.monotonic() < deadline and child_state not in (None, "Z"):
                    time.sleep(0.05)
                    child_state = proc_state(child_pid)
                self.assertIn(child_state, (None, "Z"), "SIGTERM cleanup left probe executing")

                stdout_path = evidence_dir / "lsi-01-fsync-trial-01.stdout.json"
                stderr_path = evidence_dir / "lsi-01-fsync-trial-01.stderr.txt"
                self.assertEqual(stdout_path.read_bytes(), expected_stdout)
                self.assertEqual(stderr_path.read_bytes(), expected_stderr)

                manifest_path = evidence_dir / "manifest.json"
                journal_path = evidence_dir / "trial-events.jsonl"
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                events = [
                    json.loads(line)
                    for line in journal_path.read_text(encoding="utf-8").splitlines()
                ]
                self.assertEqual(manifest["overall"], "INTERRUPTED")
                self.assertTrue(manifest["interrupted"])
                self.assertEqual(manifest["total_trials"], 0)
                self.assertEqual([event["event"] for event in events], ["trial_started"])
                self.assertEqual(events[0]["stdout_file"], stdout_path.name)
                self.assertEqual(events[0]["stderr_file"], stderr_path.name)

                inventory = {item["path"]: item for item in manifest["files"]}
                for path, expected in (
                    (stdout_path, expected_stdout),
                    (stderr_path, expected_stderr),
                    (journal_path, None),
                ):
                    item = inventory[path.name]
                    raw = path.read_bytes()
                    if expected is not None:
                        self.assertEqual(raw, expected)
                    self.assertEqual(len(raw), item["size"])
                    self.assertEqual(RUNNER.sha256(path), item["sha256"])
            finally:
                if runner_process.poll() is None:
                    runner_process.kill()
                    runner_process.wait()


    def test_sigkill_before_manifest_leaves_unsealed_partial_evidence(self):
        """SIGKILL bypasses runner finalization; partial files must remain unsealed."""
        with tempfile.TemporaryDirectory(prefix="foq6-runner-sigkill-") as directory:
            root = Path(directory)
            evidence_dir = root / "evidence"
            pid_file = root / "probe.pid"
            probe_script = root / "partial_probe.py"
            expected_stdout = b'{"grade":"CALL-IN-FLIGHT","phase":"kernel-request-pending"'
            expected_stderr = b"probe: partial diagnostic before forced runner death"
            probe_script.write_text(
                """import os, pathlib, signal, sys, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
sys.stdout.buffer.write(%r)
sys.stdout.buffer.flush()
sys.stderr.buffer.write(%r)
sys.stderr.buffer.flush()
pathlib.Path(os.environ["FOQ6_TEST_CHILD_PID_FILE"]).write_text(str(os.getpid()))
time.sleep(60)
""" % (expected_stdout, expected_stderr),
                encoding="utf-8",
            )
            harness = r"""
import importlib.util, os, pathlib, sys
runner_path, evidence_dir, probe_path, pid_file = sys.argv[1:]
spec = importlib.util.spec_from_file_location("runner_under_test", runner_path)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
original_exists = pathlib.Path.exists
def exists_with_fuse(path):
    if str(path) == "/dev/fuse":
        return True
    return original_exists(path)
pathlib.Path.exists = exists_with_fuse
os.environ["FOQ6_TEST_CHILD_PID_FILE"] = pid_file
runner.os.geteuid = lambda: 0
runner.PROBES = {"LSI-01": pathlib.Path(probe_path), "LSI-02": pathlib.Path(probe_path)}
sys.argv = ["linux_fuse_inflight_qualification.py", "--evidence-dir", evidence_dir,
            "--trials", "3", "--timeout", "1"]
raise SystemExit(runner.main())
"""
            command = [
                sys.executable, "-c", harness, str(RUNNER_PATH),
                str(evidence_dir), str(probe_script), str(pid_file),
            ]
            runner_process = subprocess.Popen(command, cwd=ROOT)
            child_pid = None
            try:
                deadline = time.monotonic() + 8.0
                while time.monotonic() < deadline:
                    if pid_file.exists():
                        break
                    if runner_process.poll() is not None:
                        self.fail(f"runner exited before probe started: {runner_process.returncode}")
                    time.sleep(0.05)
                else:
                    self.fail("probe did not flush partial output before SIGKILL")
                child_pid = int(pid_file.read_text(encoding="utf-8"))

                # SIGKILL cannot run the runner's KeyboardInterrupt/finally path.
                runner_process.kill()
                self.assertEqual(runner_process.wait(timeout=5.0), -signal.SIGKILL)

                # The probe owns a separate session/process group; clean it up
                # explicitly after proving runner death, so the test leaks no child.
                try:
                    os.killpg(child_pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                deadline = time.monotonic() + 3.0
                child_state = proc_state(child_pid)
                while time.monotonic() < deadline and child_state not in (None, "Z"):
                    time.sleep(0.05)
                    child_state = proc_state(child_pid)
                self.assertIn(child_state, (None, "Z"), "test cleanup left probe executing")

                stdout_path = evidence_dir / "lsi-01-fsync-trial-01.stdout.json"
                stderr_path = evidence_dir / "lsi-01-fsync-trial-01.stderr.txt"
                journal_path = evidence_dir / "trial-events.jsonl"
                manifest_path = evidence_dir / "manifest.json"
                self.assertFalse(manifest_path.exists(), "SIGKILL unexpectedly produced a sealed manifest")
                self.assertEqual(stdout_path.read_bytes(), expected_stdout)
                self.assertEqual(stderr_path.read_bytes(), expected_stderr)
                events = [
                    json.loads(line)
                    for line in journal_path.read_text(encoding="utf-8").splitlines()
                ]
                self.assertEqual(len(events), 1)
                self.assertEqual(events[0]["event"], "trial_started")
                self.assertEqual(events[0]["stdout_file"], stdout_path.name)
                self.assertEqual(events[0]["stderr_file"], stderr_path.name)
                self.assertFalse(any(path.name == "manifest.json" for path in evidence_dir.iterdir()))
            finally:
                if runner_process.poll() is None:
                    runner_process.kill()
                    runner_process.wait()
                if child_pid is not None:
                    try:
                        os.killpg(child_pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass


if __name__ == "__main__":
    unittest.main()
