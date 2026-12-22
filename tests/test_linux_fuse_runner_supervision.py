"""Linux runner supervision tests; synthetic child processes only."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


class FUSERunnerSupervisionTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux PR_SET_PDEATHSIG only")
    def test_probe_is_killed_when_runner_receives_sigkill(self):
        repository = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix="foq6-pdeathsig-") as folder:
            root = Path(folder)
            marker = root / "probe.pid"
            parent_code = r"""
import os, sys
from pathlib import Path
from tools.qualification.linux_fuse_inflight_qualification import run_probe
root = Path(sys.argv[1])
marker = root / "probe.pid"
child_code = "import os,time; open(sys.argv[1], 'w').write(str(os.getpid())); time.sleep(60)"
with (root / "probe.stdout").open("wb") as out, (root / "probe.stderr").open("wb") as err:
    run_probe([sys.executable, "-c", "import os,sys,time; open(sys.argv[1], 'w').write(str(os.getpid())); time.sleep(60)", str(marker)],
              root, out, err, 120)
"""
            runner = subprocess.Popen(
                [sys.executable, "-c", parent_code, str(root)],
                cwd=repository, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            )
            try:
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline and not marker.exists():
                    if runner.poll() is not None:
                        _, stderr = runner.communicate()
                        self.fail(f"runner exited before launching probe: {stderr!r}")
                    time.sleep(0.02)
                self.assertTrue(marker.is_file(), "probe did not publish its PID marker")
                probe_pid = int(marker.read_text(encoding="ascii"))
                os.kill(runner.pid, 9)
                runner.wait(timeout=5)

                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    proc_stat = Path(f"/proc/{probe_pid}/stat")
                    if not proc_stat.exists():
                        break
                    try:
                        state = proc_stat.read_text(encoding="ascii").split()[2]
                    except (OSError, IndexError):
                        break
                    if state == "Z":
                        break
                    time.sleep(0.02)
                proc_stat = Path(f"/proc/{probe_pid}/stat")
                if proc_stat.exists():
                    try:
                        state = proc_stat.read_text(encoding="ascii").split()[2]
                    except (OSError, IndexError):
                        state = "gone"
                    self.assertIn(state, ("Z", "gone"),
                                  "probe survived SIGKILL of its runner")
            finally:
                if runner.poll() is None:
                    runner.kill()
                    runner.wait(timeout=5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
