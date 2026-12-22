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
                "subprocess.Popen([sys.executable,'-c',sys.argv[0],sys.argv[1],sys.argv[2],sys.argv[3]]); "
                "pathlib.Path(sys.argv[4]).write_text(json.dumps("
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


if __name__ == "__main__":
    unittest.main()
