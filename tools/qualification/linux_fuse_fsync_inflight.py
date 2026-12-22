#!/usr/bin/env python3
"""Linux-only FUSE fsync-in-flight termination probe.

This is an opt-in qualification tool, not a unit test. It requires Linux,
FUSE device access, fusepy, and fusermount3. It creates a private temporary
mount and synthetic file; it never accepts a caller-supplied data path.

A CALL-IN-FLIGHT grade means SIGKILL was sent while the child's fsync request
was held outstanding, the FUSE callback was then released, and the child
exited after the callback reply. It does not prove power-loss durability or
interruption at an arbitrary kernel instruction.
"""
from __future__ import annotations

import argparse
import ctypes
import errno
import hashlib
import json
import os
import platform
import signal
import subprocess
import shutil
import sys
import tempfile
import threading
import time
import traceback
from pathlib import Path

try:
    from fuse import FUSE, FuseOSError, Operations, fuse_get_context
except ImportError as exc:  # pragma: no cover - environment dependent
    raise SystemExit(
        "BLOCKED: install fusepy and the system libfuse package before running"
    ) from exc


class HeldFsyncFilesystem(Operations):
    def __init__(self) -> None:
        self.data = bytearray()
        self.created = False
        self.fsync_entered = threading.Event()
        self.release_fsync = threading.Event()
        self.fsync_returned = threading.Event()
        self.callback_error: str | None = None
        self.fsync_request_context: dict[str, int] | None = None
        self.callback_phase = "NOT_ENTERED"

    def getattr(self, path: str, fh: int | None = None):
        now = time.time()
        if path == "/":
            return dict(st_mode=(0o040755), st_nlink=2, st_size=0,
                        st_ctime=now, st_mtime=now, st_atime=now)
        if path == "/probe.bin" and self.created:
            return dict(st_mode=(0o100600), st_nlink=1, st_size=len(self.data),
                        st_ctime=now, st_mtime=now, st_atime=now)
        raise FuseOSError(errno.ENOENT)

    def readdir(self, path: str, fh: int):
        if path != "/":
            raise FuseOSError(errno.ENOENT)
        return [".", "..", "probe.bin"] if self.created else [".", ".."]

    def create(self, path: str, mode: int):
        if path != "/probe.bin" or self.created:
            raise FuseOSError(errno.EEXIST)
        self.created = True
        return 1

    def open(self, path: str, flags: int):
        if path != "/probe.bin" or not self.created:
            raise FuseOSError(errno.ENOENT)
        return 1

    def write(self, path: str, data: bytes, offset: int, fh: int):
        if path != "/probe.bin":
            raise FuseOSError(errno.ENOENT)
        end = offset + len(data)
        if end > len(self.data):
            self.data.extend(b"\x00" * (end - len(self.data)))
        self.data[offset:end] = data
        return len(data)

    def read(self, path: str, size: int, offset: int, fh: int):
        if path != "/probe.bin":
            raise FuseOSError(errno.ENOENT)
        return bytes(self.data[offset:offset + size])

    def fsync(self, path: str, datasync: bool, fh: int):
        if path != "/probe.bin":
            raise FuseOSError(errno.ENOENT)
        self.callback_phase = "callback_entered"
        uid, gid, pid = fuse_get_context()
        self.fsync_request_context = {
            "uid": int(uid),
            "gid": int(gid),
            "pid": int(pid),
        }
        self.callback_phase = "waiting_for_controller_release"
        self.fsync_entered.set()
        if not self.release_fsync.wait(timeout=30):
            self.callback_phase = "controller_release_timeout"
            self.callback_error = "controller did not release held FUSE fsync within 30s"
            raise FuseOSError(errno.ETIMEDOUT)
        self.callback_phase = "controller_released_callback"
        self.fsync_returned.set()
        self.callback_phase = "callback_reply_returned"
        return 0

    def flush(self, path: str, fh: int):
        return 0

    def release(self, path: str, fh: int):
        return 0


CHILD = r"""
import os, sys
path = sys.argv[1]
with open(path, "wb", buffering=0) as stream:
    stream.write(b"FOQ6-FUSE-FSYNC-IN-FLIGHT\x00synthetic")
    os.fsync(stream.fileno())
print("UNEXPECTED: fsync returned before controller termination", flush=True)
"""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def wait_until(predicate, timeout: float, description: str) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.02)
    raise TimeoutError(f"timed out waiting for {description}")


def _set_parent_death_signal(expected_parent_pid: int) -> None:
    """Kill the syscall worker if this probe process exits unexpectedly."""
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0:  # PR_SET_PDEATHSIG
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))
    if os.getppid() != expected_parent_pid:
        os.kill(os.getpid(), signal.SIGKILL)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=20.0)
    args = parser.parse_args()

    if not sys.platform.startswith("linux"):
        print("BLOCKED: this probe is Linux-only")
        return 2
    if not Path("/dev/fuse").exists():
        print("BLOCKED: /dev/fuse is unavailable")
        return 2
    if os.geteuid() != 0:
        print("BLOCKED: run inside a disposable Linux VM with FUSE mount permission")
        return 2

    evidence: dict[str, object] = {
        "scenario": "LSI-01",
        "grade": "NOT_EXERCISED",
        "platform": platform.platform(),
        "python": sys.version,
        "started_unix": time.time(),
    }
    fs = HeldFsyncFilesystem()
    fuse_thread: threading.Thread | None = None
    child: subprocess.Popen[str] | None = None
    mountpoint: Path | None = None
    temp_root: Path | None = None
    daemon_error: list[dict[str, str]] = []
    phase = "initializing"

    try:
        temp_root = Path(tempfile.mkdtemp(prefix="foq6-lsi01-"))
        root = temp_root
        mountpoint = root / "mnt"
        mountpoint.mkdir()
        evidence["fixture_root"] = str(root)
        evidence["mountpoint"] = str(mountpoint)

        def serve() -> None:
            try:
                FUSE(fs, str(mountpoint), foreground=True, nothreads=False)
            except BaseException as exc:  # capture daemon failure for evidence
                daemon_error.append({"error": repr(exc), "traceback": traceback.format_exc()})

        fuse_thread = threading.Thread(target=serve, name="foq6-fuse-daemon", daemon=True)
        fuse_thread.start()
        wait_until(lambda: mountpoint is not None and os.path.ismount(mountpoint),
                   args.timeout, "FUSE mount")

        phase = "fuse_mounted"
        probe = mountpoint / "probe.bin"
        probe_pid = os.getpid()
        phase = "starting_child"
        child = subprocess.Popen(
            [sys.executable, "-c", CHILD, str(probe)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            preexec_fn=lambda: _set_parent_death_signal(probe_pid),
        )

        phase = "child_started_waiting_for_fsync_request"
        if not fs.fsync_entered.wait(args.timeout):
            raise TimeoutError("FUSE daemon did not receive FSYNC request")
        if child.poll() is not None:
            out, err = child.communicate()
            raise RuntimeError(f"child exited before controller kill: {out!r} {err!r}")

        evidence["fsync_request_observed"] = True
        evidence["child_pid"] = child.pid
        evidence["fuse_request_context"] = fs.fsync_request_context
        evidence["fuse_request_pid_matches_child"] = (
            fs.fsync_request_context is not None
            and fs.fsync_request_context["pid"] == child.pid
        )
        evidence["child_alive_while_request_held"] = child.poll() is None
        evidence["fuse_file_size_at_hold"] = len(fs.data)
        evidence["fuse_file_sha256_at_hold"] = sha256(bytes(fs.data))
        evidence["termination_signal"] = "SIGKILL"
        phase = "before_child_kill"
        child.kill()
        phase = "child_kill_returned"
        evidence["kill_sent_while_fsync_held"] = not fs.fsync_returned.is_set()

        # Unblock the held FUSE request before waiting for the killed worker.
        phase = "before_fuse_callback_release"
        fs.release_fsync.set()
        phase = "fuse_callback_release_signaled"
        phase = "before_wait_fuse_callback_reply"
        wait_until(lambda: fs.fsync_returned.is_set() or bool(daemon_error),
                   args.timeout, "FUSE callback release")
        phase = "fuse_callback_reply_observed"
        evidence["fuse_callback_phase"] = fs.callback_phase

        phase = "before_child_communicate"
        out, err = child.communicate(timeout=args.timeout)
        phase = "child_communicate_returned"
        evidence["child_returncode"] = child.returncode
        evidence["child_stdout"] = out
        evidence["child_stderr"] = err
        evidence["child_terminated_after_fsync_reply"] = (
            child.returncode is not None and fs.fsync_returned.is_set()
        )
        evidence["fuse_callback_error"] = fs.callback_error
        evidence["fuse_daemon_errors"] = daemon_error
        evidence["fuse_file_size_after"] = len(fs.data)
        evidence["fuse_file_sha256_after"] = sha256(bytes(fs.data))
        evidence["grade"] = (
            "CALL-IN-FLIGHT"
            if evidence["child_alive_while_request_held"]
            and evidence["kill_sent_while_fsync_held"]
            and evidence["child_terminated_after_fsync_reply"]
            and evidence["fuse_request_pid_matches_child"]
            else "BLOCKED"
        )

        # Unmount before removing the private temporary fixture.
        phase = "before_unmount"
        unmount = shutil_which("fusermount3") or shutil_which("fusermount")
        if os.path.ismount(mountpoint):
            if not unmount:
                raise RuntimeError("fusermount3/fusermount not found")
            result = subprocess.run([unmount, "-u", str(mountpoint)],
                                    capture_output=True, text=True, timeout=10)
            evidence["unmount_returncode"] = result.returncode
            evidence["unmount_stderr"] = result.stderr
            if result.returncode != 0:
                raise RuntimeError("FUSE unmount failed; inspect evidence before cleanup")
    except Exception as exc:
        evidence["failure_phase"] = phase
        evidence["error"] = repr(exc)
        evidence["error_type"] = type(exc).__name__
        evidence["error_errno"] = getattr(exc, "errno", None)
        evidence["traceback"] = traceback.format_exc()
        evidence["fuse_callback_phase_at_failure"] = fs.callback_phase
        evidence["fuse_daemon_errors_at_failure"] = daemon_error
        evidence["grade"] = "BLOCKED"
    finally:
        fs.release_fsync.set()
        if child is not None and child.poll() is None:
            child.kill()
            try:
                child.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                pass
        if mountpoint is not None and os.path.ismount(mountpoint):
            unmount = shutil_which("fusermount3") or shutil_which("fusermount")
            if unmount:
                try:
                    result = subprocess.run([unmount, "-u", str(mountpoint)],
                                            capture_output=True, text=True, timeout=10)
                    evidence["unmount_returncode"] = result.returncode
                    evidence["unmount_stderr"] = result.stderr
                except Exception as exc:
                    evidence["unmount_error"] = repr(exc)
            else:
                evidence["unmount_error"] = "fusermount3/fusermount not found"

        if temp_root is not None and temp_root.exists():
            try:
                shutil.rmtree(temp_root, ignore_errors=False)
            except Exception as exc:
                evidence["temp_cleanup_error"] = repr(exc)
    evidence["finished_unix"] = time.time()
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["grade"] == "CALL-IN-FLIGHT" else 2


def shutil_which(name: str) -> str | None:
    # Avoid a dependency on shell utilities or caller-controlled PATH commands.
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        candidate = Path(directory) / name
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


if __name__ == "__main__":
    raise SystemExit(main())
