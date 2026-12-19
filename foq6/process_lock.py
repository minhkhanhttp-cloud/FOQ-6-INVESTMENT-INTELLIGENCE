"""Cross-platform advisory single-instance lock for the FOQ-6 runtime.

The lock is an OS-held byte-range/file lock, not the presence of a lock file.
The file is intentionally persistent; the OS releases the lock on process exit
or crash. PID text is diagnostic only and is never used to break a lock.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import BinaryIO


class RuntimeAlreadyActive(RuntimeError):
    """Raised when another process owns the FOQ-6 runtime lease."""


class RuntimeProcessLock:
    def __init__(self, data_directory: str | Path):
        self.data_directory = Path(data_directory).expanduser().resolve()
        self.path = self.data_directory / ".foq6.runtime.lock"
        self._file: BinaryIO | None = None

    def acquire(self) -> "RuntimeProcessLock":
        if self._file is not None:
            return self
        self.data_directory.mkdir(parents=True, exist_ok=True)
        handle = open(self.path, "a+b")
        try:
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
