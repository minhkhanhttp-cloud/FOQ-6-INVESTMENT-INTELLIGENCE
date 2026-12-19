"""Disposable byte-store harness for HPR-02 tests only.

This module owns its TemporaryDirectory and accepts no caller-supplied path.
It is intentionally not imported by production code and provides no trust,
ACL, authentication, anti-rollback, or Windows handle-relative guarantees.
"""
from __future__ import annotations

import os
import tempfile
import uuid
from pathlib import Path


class TestOnlyRecordStore:
    """Store opaque bytes beneath a self-created disposable temporary root."""

    RECORD_NAME = "provisioning-record.synthetic.json"

    def __init__(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="foq6-hpr02-record-test-")
        self._root = Path(self._temporary.name).resolve(strict=True)
        self._closed = False

    @property
    def fixture_root(self) -> Path:
        self._ensure_open()
        return self._root

    @property
    def record_path(self) -> Path:
        self._ensure_open()
        return self._root / self.RECORD_NAME

    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError("TEST_FIXTURE_CLOSED")

    def _assert_fixture_child(self, path: Path) -> None:
        self._ensure_open()
        # The only supported target is the fixed leaf directly under our root.
        if path.parent != self._root or path.name != self.RECORD_NAME:
            raise ValueError("TEST_FIXTURE_PATH_OUTSIDE_FIXED_LEAF")
        if self._root.is_symlink():
            raise ValueError("TEST_FIXTURE_ROOT_REPARSE_REJECTED")
        if path.is_symlink():
            raise ValueError("TEST_RECORD_REPARSE_REJECTED")

    def read(self) -> bytes:
        path = self.record_path
        self._assert_fixture_child(path)
        if not path.exists():
            raise FileNotFoundError("TEST_RECORD_NOT_FOUND")
        if not path.is_file():
            raise ValueError("TEST_RECORD_NOT_REGULAR_FILE")
        return path.read_bytes()

    def write(self, payload: bytes) -> Path:
        if not isinstance(payload, bytes):
            raise TypeError("TEST_RECORD_PAYLOAD_MUST_BE_BYTES")
        path = self.record_path
        self._assert_fixture_child(path)
        if path.exists() and (path.is_symlink() or not path.is_file()):
            raise ValueError("TEST_RECORD_TARGET_NOT_REGULAR_FILE")

        pending = self._root / (".record-" + uuid.uuid4().hex + ".pending")
        try:
            with pending.open("xb") as stream:
                stream.write(payload)
                stream.flush()
            # Same-directory replacement exercises basic publication mechanics.
            # No fsync/directory-flush or crash-durability guarantee is claimed.
            self._replace(pending, path)
        except BaseException:
            # Preserve the pending artifact for assertions and diagnosis.
            raise
        return path

    @staticmethod
    def _replace(source: Path, target: Path) -> None:
        os.replace(source, target)

    def pending_files(self) -> tuple[Path, ...]:
        self._ensure_open()
        return tuple(sorted(self._root.glob(".record-*.pending")))

    def close(self) -> None:
        if not self._closed:
            self._temporary.cleanup()
            self._closed = True

    def __enter__(self) -> "TestOnlyRecordStore":
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()
