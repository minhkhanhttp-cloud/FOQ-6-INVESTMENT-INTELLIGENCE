#!/usr/bin/env python3
"""Linux FUSE rename-in-flight termination probe (test-only, synthetic data).

Requires a disposable Linux VM, /dev/fuse, root mount permission, fusepy,
libfuse, and fusermount3 or fusermount. This demonstrates a real rename syscall
waiting for a held FUSE RENAME reply; it does not demonstrate an internal
kernel mutation point or power-loss durability.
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
import sys
import tempfile
import threading
import time
import traceback
from pathlib import Path

try:
    from fuse import FUSE, FuseOSError, Operations, fuse_get_context
except ImportError as exc:  # pragma: no cover - environment dependent
    raise SystemExit("BLOCKED: install fusepy and the system libfuse package") from exc


class HeldRenameFilesystem(Operations):
    def __init__(self, destination_exists: bool) -> None:
        self.files = {
            "/source.bin": b"FOQ6-LSI02-SOURCE-SYNTHETIC",
        }
        if destination_exists:
            self.files["/destination.bin"] = b"FOQ6-LSI02-OLD-DESTINATION"
        self.rename_entered = threading.Event()
        self.release_rename = threading.Event()
        self.rename_replied = threading.Event()
        self.callback_error: str | None = None
        self.rename_args: tuple[str, str] | None = None
        self.rename_request_context: dict[str, int] | None = None
        self.callback_phase = "NOT_ENTERED"

    def getattr(self, path: str, fh: int | None = None):
        now = time.time()
        if path == "/":
            return dict(st_mode=0o040755, st_nlink=2, st_size=0,
                        st_ctime=now, st_mtime=now, st_atime=now)
        if path in self.files:
            return dict(st_mode=0o100600, st_nlink=1,
                        st_size=len(self.files[path]),
                        st_ctime=now, st_mtime=now, st_atime=now)
        raise FuseOSError(errno.ENOENT)

    def readdir(self, path: str, fh: int):
        if path != "/":
            raise FuseOSError(errno.ENOENT)
        return [".", ".."] + sorted(name[1:] for name in self.files)

    def open(self, path: str, flags: int):
        if path not in self.files:
            raise FuseOSError(errno.ENOENT)
        return 1

    def read(self, path: str, size: int, offset: int, fh: int):
        if path not in self.files:
            raise FuseOSError(errno.ENOENT)
        return self.files[path][offset:offset + size]

    def rename(self, old: str, new: str):
        self.callback_phase = "callback_entered"
        uid, gid, pid = fuse_get_context()
        self.rename_request_context = {
            "uid": int(uid),
            "gid": int(gid),
            "pid": int(pid),
        }
        self.rename_args = (old, new)
        self.callback_phase = "waiting_for_controller_release"
        self.rename_entered.set()
        if not self.release_rename.wait(timeout=60):
            self.callback_phase = "controller_release_timeout"
            self.callback_error = "controller did not release held FUSE rename within 60s"
            raise FuseOSError(errno.ETIMEDOUT)
        self.callback_phase = "controller_released_callback"
        self.rename_replied.set()
        # Deliberately do not mutate the synthetic namespace. The controller
        # has already killed the caller and captured the pre-reply namespace.
        self.callback_phase = "callback_reply_raised_EINTR"
        raise FuseOSError(errno.EINTR)


CHILD = r"""
import os, sys
os.replace(sys.argv[1], sys.argv[2])
print("UNEXPECTED: os.replace returned before controller termination", flush=True)
"""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def which(name: str) -> str | None:
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        candidate = Path(directory) / name
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def wait_for(predicate, timeout: float, label: str) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.02)
    raise TimeoutError(f"timed out waiting for {label}")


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
    parser.add_argument("--destination-exists", action="store_true",
                        help="run replacement case; default tests absent destination")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if not sys.platform.startswith("linux"):
        print(json.dumps({"scenario": "LSI-02", "grade": "BLOCKED",
                          "error": "Linux-only probe"}, indent=2))
        return 2
    if not Path("/dev/fuse").exists() or os.geteuid() != 0:
        print(json.dumps({"scenario": "LSI-02", "grade": "BLOCKED",
                          "error": "requires /dev/fuse and root mount permission"}, indent=2))
        return 2

    fs = HeldRenameFilesystem(args.destination_exists)
    evidence: dict[str, object] = {
        "scenario": "LSI-02",
        "case": "destination_exists" if args.destination_exists else "destination_absent",
        "grade": "NOT_EXERCISED",
        "platform": platform.platform(),
        "python": sys.version,
        "started_unix": time.time(),
    }
    daemon_errors: list[dict[str, str]] = []
    phase = "initializing"
    child: subprocess.Popen[str] | None = None
    mountpoint: Path | None = None
    try:
        with tempfile.TemporaryDirectory(prefix="foq6-lsi02-") as temp:
            mountpoint = Path(temp) / "mnt"
            mountpoint.mkdir()

            def serve() -> None:
                try:
                    FUSE(fs, str(mountpoint), foreground=True, nothreads=False)
                except BaseException as exc:
                    daemon_errors.append({"error": repr(exc), "traceback": traceback.format_exc()})

            daemon = threading.Thread(target=serve, name="foq6-lsi02-fuse", daemon=True)
            daemon.start()
            wait_for(lambda: os.path.ismount(mountpoint), args.timeout, "FUSE mount")

            phase = "fuse_mounted"
            source = mountpoint / "source.bin"
            destination = mountpoint / "destination.bin"
            probe_pid = os.getpid()
            phase = "starting_child"
            child = subprocess.Popen(
                [sys.executable, "-c", CHILD, str(source), str(destination)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                preexec_fn=lambda: _set_parent_death_signal(probe_pid),
            )
            phase = "child_started_waiting_for_rename_request"
            if not fs.rename_entered.wait(args.timeout):
                raise TimeoutError("FUSE daemon did not receive RENAME request")
            if child.poll() is not None:
                out, err = child.communicate()
                raise RuntimeError(f"child exited before termination: {out!r} {err!r}")

            evidence["rename_request_observed"] = True
            evidence["rename_arguments"] = fs.rename_args
            evidence["child_pid"] = child.pid
            evidence["fuse_request_context"] = fs.rename_request_context
            evidence["fuse_request_pid_matches_child"] = (
                fs.rename_request_context is not None
                and fs.rename_request_context["pid"] == child.pid
            )
            evidence["child_alive_while_request_held"] = child.poll() is None
            evidence["termination_signal"] = "SIGKILL"
            phase = "before_child_kill"
            child.kill()
            phase = "child_kill_returned"
            evidence["kill_sent_while_rename_held"] = not fs.rename_replied.is_set()

            # Snapshot the FUSE daemon's synthetic namespace before replying.
            # This is the state at the held request boundary, not post-kernel
            # mutation evidence. No repair or retry is performed.
            snapshot = {
                name: {"size": len(data), "sha256": digest(data)}
                for name, data in sorted(fs.files.items())
            }
            evidence["namespace_snapshot_before_reply"] = snapshot
            evidence["namespace_names_before_reply"] = sorted(fs.files)
            evidence["callback_namespace_mutated"] = False

            phase = "before_fuse_callback_release"
            fs.release_rename.set()
            phase = "fuse_callback_release_signaled"
            phase = "before_wait_fuse_callback_reply"
            wait_for(lambda: fs.rename_replied.is_set() or bool(daemon_errors),
                     args.timeout, "held RENAME callback reply")
            phase = "fuse_callback_reply_observed"
            evidence["fuse_callback_phase"] = fs.callback_phase
            evidence["daemon_errors"] = daemon_errors
            evidence["callback_error"] = fs.callback_error

            phase = "before_child_communicate"
            out, err = child.communicate(timeout=args.timeout)
            phase = "child_communicate_returned"
            evidence["child_returncode"] = child.returncode
            evidence["child_stdout"] = out
            evidence["child_stderr"] = err
            evidence["child_terminated_after_rename_reply"] = (
                child.returncode is not None and fs.rename_replied.is_set()
            )
            evidence["grade"] = (
                "CALL-IN-FLIGHT"
                if evidence["child_alive_while_request_held"]
                and evidence["kill_sent_while_rename_held"]
                and evidence["child_terminated_after_rename_reply"]
                and evidence["fuse_request_pid_matches_child"]
                and fs.rename_args == ("/source.bin", "/destination.bin")
                else "BLOCKED"
            )

            phase = "before_unmount"
            unmount = which("fusermount3") or which("fusermount")
            if os.path.ismount(mountpoint):
                if not unmount:
                    raise RuntimeError("fusermount3/fusermount not found")
                result = subprocess.run([unmount, "-u", str(mountpoint)],
                                        capture_output=True, text=True, timeout=10)
                evidence["unmount_returncode"] = result.returncode
                evidence["unmount_stderr"] = result.stderr
                if result.returncode != 0:
                    raise RuntimeError("FUSE unmount failed")
    except Exception as exc:
        evidence["failure_phase"] = phase
        evidence["error"] = repr(exc)
        evidence["error_type"] = type(exc).__name__
        evidence["error_errno"] = getattr(exc, "errno", None)
        evidence["traceback"] = traceback.format_exc()
        evidence["fuse_callback_phase_at_failure"] = fs.callback_phase
        evidence["fuse_daemon_errors_at_failure"] = daemon_errors
        evidence["grade"] = "BLOCKED"
    finally:
        if child is not None and child.poll() is None:
            child.kill()
            try:
                child.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                pass
        fs.release_rename.set()
        if mountpoint is not None and os.path.ismount(mountpoint):
            unmount = which("fusermount3") or which("fusermount")
            if unmount:
                try:
                    result = subprocess.run([unmount, "-u", str(mountpoint)],
                                            capture_output=True, text=True, timeout=10)
                    evidence["final_unmount_returncode"] = result.returncode
                    evidence["final_unmount_stderr"] = result.stderr
                except Exception as exc:
                    evidence["final_unmount_error"] = repr(exc)
            else:
                evidence["final_unmount_error"] = "fusermount3/fusermount not found"

    evidence["finished_unix"] = time.time()
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["grade"] == "CALL-IN-FLIGHT" else 2


if __name__ == "__main__":
    raise SystemExit(main())
