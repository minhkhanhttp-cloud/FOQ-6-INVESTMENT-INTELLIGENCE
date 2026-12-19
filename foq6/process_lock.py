"""Cross-platform advisory single-instance lock for the FOQ-6 runtime.

The lock is an OS-held byte-range/file lock, not the presence of a lock file.
The file is intentionally persistent; the OS releases the lock on process exit
or crash. PID text is diagnostic only and is never used to break a lock.
"""
from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import BinaryIO


class RuntimeAlreadyActive(RuntimeError):
    """Raised when another process owns the FOQ-6 runtime lease."""


class UnsafeRuntimeLockPath(RuntimeError):
    """Raised when the lock path is a reparse point or not a regular file."""


def _file_identity(info):
    return (getattr(info, "st_dev", None), getattr(info, "st_ino", None))


def _reject_unsafe_lock_path(path: Path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    attributes = getattr(info, "st_file_attributes", 0)
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    if stat.S_ISLNK(info.st_mode) or (attributes & reparse_flag):
        raise UnsafeRuntimeLockPath(f"Runtime lock path is a reparse point: {path}")
    if not stat.S_ISREG(info.st_mode):
        raise UnsafeRuntimeLockPath(f"Runtime lock path is not a regular file: {path}")
    if getattr(info, "st_nlink", 1) > 1:
        raise UnsafeRuntimeLockPath(f"Runtime lock path has multiple hard links: {path}")
    return info


def _open_lock_file(path: Path) -> BinaryIO:
    """Open the lock leaf; kept separate for deterministic TOCTOU testing."""
    return open(path, "a+b")


class RuntimeProcessLock:
    def __init__(self, data_directory: str | Path):
        self.data_directory = Path(data_directory).expanduser().resolve()
        self.path = self.data_directory / ".foq6.runtime.lock"
        self._file: BinaryIO | None = None

    def acquire(self) -> "RuntimeProcessLock":
        if self._file is not None:
            return self
        self.data_directory.mkdir(parents=True, exist_ok=True)
        before = _reject_unsafe_lock_path(self.path)
        handle = _open_lock_file(self.path)
        try:
            after = _reject_unsafe_lock_path(self.path)
            opened = os.fstat(handle.fileno())
            if not stat.S_ISREG(opened.st_mode) or after is None:
                raise UnsafeRuntimeLockPath(f"Runtime lock handle is not a regular file: {self.path}")
            if _file_identity(opened) != _file_identity(after):
                raise UnsafeRuntimeLockPath(f"Runtime lock path changed while opening: {self.path}")
            if before is not None and _file_identity(before) != _file_identity(opened):
                raise UnsafeRuntimeLockPath(f"Runtime lock path changed before acquisition: {self.path}")
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\0")
                handle.flush()
                os.fsync(handle.fileno())
            handle.seek(0)
            if os.name == "nt":
                import msvcrt
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                except OSError as exc:
                    raise RuntimeAlreadyActive(
                        f"FOQ-6 runtime lock is held: {self.path}"
                    ) from exc
            else:
                import fcntl
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError as exc:
                    raise RuntimeAlreadyActive(
                        f"FOQ-6 runtime lock is held: {self.path}"
                    ) from exc

            # Keep metadata after the lock byte. It is informational only.
            handle.seek(1)
            handle.truncate()
            handle.write(f"pid={os.getpid()}\n".encode("ascii"))
            handle.flush()
            os.fsync(handle.fileno())
            self._file = handle
            return self
        except Exception:
            handle.close()
            raise

    def release(self) -> None:
        handle, self._file = self._file, None
        if handle is None:
            return
        try:
            handle.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()

    @property
    def acquired(self) -> bool:
        return self._file is not None

    def __enter__(self) -> "RuntimeProcessLock":
        return self.acquire()

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.release()


class RuntimeLeaseRequired(RuntimeError):
    """Raised when a journal operation lacks the expected held lifecycle lease."""


def require_runtime_lease(lease, data_directory: str | Path) -> "RuntimeProcessLock":
    """Require the acquired OS lease for the configured FOQ-6 data directory."""
    if not isinstance(lease, RuntimeProcessLock):
        raise RuntimeLeaseRequired("LIFECYCLE_LEASE_REQUIRED")
    expected_directory = Path(data_directory).expanduser().resolve()
    if lease.data_directory != expected_directory:
        raise RuntimeLeaseRequired("LIFECYCLE_LEASE_DIRECTORY_MISMATCH")
    if not lease.acquired:
        raise RuntimeLeaseRequired("LIFECYCLE_LEASE_NOT_HELD")
    return lease
