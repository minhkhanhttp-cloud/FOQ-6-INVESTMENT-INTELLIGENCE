"""Linux runner supervision tests; synthetic process trees only."""
from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


class FUSERunnerSupervisionTests(unittest.TestCase):
    def test_fuse_probes_import_signal_for_pdeathsig(self):
        repository = Path(__file__).resolve().parents[1]
        for filename in (
            "linux_fuse_inflight_qualification.py",
            "linux_fuse_fsync_inflight.py",
            "linux_fuse_rename_inflight.py",
        ):
            with self.subTest(filename=filename):
                source = (repository / "tools" / "qualification" / filename).read_text(
                    encoding="utf-8"
                )
                tree = ast.parse(source, filename=filename)
                imported = {
                    alias.name
                    for node in ast.walk(tree)
                    if isinstance(node, ast.Import)
                    for alias in node.names
                }
                self.assertIn(
                    "signal", imported,
                    f"{filename} uses signal-based parent-death supervision and must import signal",
                )

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux PR_SET_PDEATHSIG only")
    def test_runner_sigkill_stops_probe_and_syscall_worker(self):
        repository = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix="foq6-pdeathsig-") as folder:
            root = Path(folder)
            probe_marker = root / "probe.pid"
            worker_marker = root / "worker.pid"
            parent_code = r"""
import os, sys
from pathlib import Path
from tools.qualification.linux_fuse_inflight_qualification import run_probe
root = Path(sys.argv[1])
probe_marker = root / "probe.pid"
worker_marker = root / "worker.pid"
probe_code = r'''
import ctypes, os, signal, subprocess, sys, time
def pdeath(expected):
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "prctl")
    if os.getppid() != expected:
        os.kill(os.getpid(), signal.SIGKILL)
probe_pid = os.getpid()
open(sys.argv[1], "w").write(str(probe_pid))
worker_code = "import os,sys,time; open(sys.argv[1], 'w').write(str(os.getpid())); time.sleep(60)"
worker = subprocess.Popen([sys.executable, "-c", worker_code, sys.argv[2]],
                          preexec_fn=lambda: pdeath(probe_pid))
time.sleep(60)
'''
with (root / "probe.stdout").open("wb") as out, (root / "probe.stderr").open("wb") as err:
    run_probe([sys.executable, "-c", probe_code, str(probe_marker), str(worker_marker)],
              root, out, err, 120)
"""
            runner = subprocess.Popen(
                [sys.executable, "-c", parent_code, str(root)],
                cwd=repository, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            try:
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline and not worker_marker.exists():
                    if runner.poll() is not None:
                        self.fail(f"runner exited before launching process tree (code={runner.returncode})")
                    time.sleep(0.02)
                self.assertTrue(probe_marker.is_file(), "probe did not publish its PID marker")
                self.assertTrue(worker_marker.is_file(), "syscall worker did not publish its PID marker")
                pids = [int(probe_marker.read_text(encoding="ascii")),
                        int(worker_marker.read_text(encoding="ascii"))]
                os.kill(runner.pid, 9)
                runner.wait(timeout=5)

                for pid in pids:
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        proc_stat = Path(f"/proc/{pid}/stat")
                        if not proc_stat.exists():
                            break
                        try:
                            state = proc_stat.read_text(encoding="ascii").split()[2]
                        except (OSError, IndexError):
                            break
                        if state == "Z":
                            break
                        time.sleep(0.02)
                    proc_stat = Path(f"/proc/{pid}/stat")
                    if proc_stat.exists():
                        try:
                            state = proc_stat.read_text(encoding="ascii").split()[2]
                        except (OSError, IndexError):
                            state = "gone"
                        self.assertIn(state, ("Z", "gone"),
                                      f"descendant PID {pid} survived runner SIGKILL")
            finally:
                if runner.poll() is None:
                    runner.kill()
                    runner.wait(timeout=5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
