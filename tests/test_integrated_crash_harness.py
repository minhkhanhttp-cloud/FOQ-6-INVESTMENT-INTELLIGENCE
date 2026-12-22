"""Real child-process crash tests for the integrated lease/SQLite qualification.

All databases and lock files are synthetic and isolated. CI may set
FOQ6_TEST_EVIDENCE_ROOT to retain immutable evidence for artifact upload.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from pathlib import Path, PureWindowsPath

from foq6.process_lock import RuntimeAlreadyActive, RuntimeProcessLock
from foq6.recovery import find_recovery_temp_candidates
from foq6.storage import SQLiteObservationStore, StoragePolicy


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _verify_evidence_manifest(root: Path) -> None:
    """Fail closed if a captured manifest is unsafe, incomplete, or tampered."""
    root = root.resolve(strict=True)
    manifest_path = root / "manifest.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise AssertionError("Evidence manifest is missing or is a symlink")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema_version") != "0.1" or manifest.get("status") != "CAPTURED":
        raise AssertionError("Unsupported or incomplete evidence manifest")
    entries = manifest.get("evidence")
    if not isinstance(entries, list):
        raise AssertionError("Evidence manifest entries must be a list")
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or not {"path", "size_bytes", "sha256"}.issubset(entry):
            raise AssertionError("Evidence entry is missing required integrity fields")
        raw_path = entry["path"]
        if not isinstance(raw_path, str) or not raw_path:
            raise AssertionError("Evidence path must be a non-empty string")
        relative = Path(raw_path)
        windows_relative = PureWindowsPath(raw_path)
        if relative.is_absolute() or windows_relative.is_absolute() or windows_relative.drive or ".." in relative.parts or ".." in windows_relative.parts or not relative.parts:
            raise AssertionError("Evidence path escapes the manifest root")
        normalized = relative.as_posix()
        if normalized in seen or normalized == "manifest.json":
            raise AssertionError("Duplicate or recursive manifest evidence path")
        seen.add(normalized)
        target = root / relative
        current = root
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                raise AssertionError(f"Evidence path traverses a symlink: {normalized}")
        try:
            resolved_target = target.resolve(strict=True)
            resolved_target.relative_to(root)
        except (OSError, ValueError):
            raise AssertionError(f"Evidence path escapes the manifest root or is missing: {normalized}")
        if not resolved_target.is_file():
            raise AssertionError(f"Evidence file is not a regular file: {normalized}")
        size_bytes = entry["size_bytes"]
        digest = entry["sha256"]
        if not isinstance(size_bytes, int) or isinstance(size_bytes, bool) or size_bytes < 0:
            raise AssertionError(f"Evidence size is invalid: {normalized}")
        if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise AssertionError(f"Evidence SHA-256 is invalid: {normalized}")
        if resolved_target.stat().st_size != size_bytes or _sha256(resolved_target) != digest:
            raise AssertionError(f"Evidence integrity mismatch: {normalized}")


def _wait_for_file(path: Path, process: subprocess.Popen, timeout: float = 15.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.is_file():
            return
        if process.poll() is not None:
            stdout, stderr = process.communicate()
            raise AssertionError(
                f"Child exited before phase marker (code={process.returncode})\n"
                f"stdout={stdout}\nstderr={stderr}"
            )
        time.sleep(0.025)
    raise AssertionError(f"Timed out waiting for child phase marker: {path}")


class IntegratedCrashHarnessTests(unittest.TestCase):
    """Process termination, OS lease release, SQLite WAL recovery and evidence."""

    def setUp(self):
        configured = os.environ.get("FOQ6_TEST_EVIDENCE_ROOT")
        if configured:
            root = Path(configured).expanduser().resolve()
            root.mkdir(parents=True, exist_ok=True)
            self.evidence_root = root / f"run-{uuid.uuid4().hex}"
            self.evidence_root.mkdir()
            self._temporary = None
        else:
            self._temporary = tempfile.TemporaryDirectory(prefix="foq6-integrated-crash-")
            self.evidence_root = Path(self._temporary.name)
        if self._temporary is not None:
            self.addCleanup(self._temporary.cleanup)
        self.addCleanup(self._write_manifest)

    def _write_manifest(self):
        manifest = {
            "schema_version": "0.1",
            "run_id": self.evidence_root.name,
            "python": sys.version,
            "platform": sys.platform,
            "evidence": [],
            "status": "CAPTURED",
        }
        for path in sorted(self.evidence_root.rglob("*")):
            if path.is_file() and path.name != "manifest.json":
                try:
                    manifest["evidence"].append({
                        "path": str(path.relative_to(self.evidence_root)),
                        "size_bytes": path.stat().st_size,
                        "sha256": _sha256(path),
                    })
                except OSError as exc:
                    manifest["evidence"].append({
                        "path": str(path.relative_to(self.evidence_root)),
                        "status": "UNREADABLE",
                        "error": type(exc).__name__,
                    })
        target = self.evidence_root / "manifest.json"
        target.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
        _verify_evidence_manifest(self.evidence_root)

    def test_evidence_manifest_rejects_tampering_and_path_escape(self):
        root = self.evidence_root / "manifest-contract"
        root.mkdir()
        evidence = root / ".captured-hidden.bin"
        evidence.write_bytes(b"original-evidence")
        manifest = {
            "schema_version": "0.1",
            "run_id": root.name,
            "python": sys.version,
            "platform": sys.platform,
            "evidence": [{
                "path": ".captured-hidden.bin",
                "size_bytes": evidence.stat().st_size,
                "sha256": _sha256(evidence),
            }],
            "status": "CAPTURED",
        }
        manifest_path = root / "manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        _verify_evidence_manifest(root)

        evidence.write_bytes(b"tampered-evidence")
        with self.assertRaisesRegex(AssertionError, "integrity mismatch"):
            _verify_evidence_manifest(root)

        manifest["evidence"][0]["path"] = "../outside.bin"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "escapes"):
            _verify_evidence_manifest(root)

    def test_killed_backup_before_publish_preserves_source_and_reports_temp(self):
        root = self.evidence_root / "backup-interruption"
        root.mkdir()
        database = root / "source.sqlite3"
        backup = root / "backup.sqlite3"
        policy = StoragePolicy(min_free_disk_bytes=0)
        SQLiteObservationStore(database, policy)
        source_before = (database.stat().st_size, _sha256(database))
        ready = root / "backup-ready.json"
        child_code = r"""
import json, sys, time
from pathlib import Path
from foq6.storage import SQLiteObservationStore, StoragePolicy
root = Path(sys.argv[1])
store = SQLiteObservationStore(root / "source.sqlite3", StoragePolicy(min_free_disk_bytes=0))
def pause_before_publish(temp_path, target):
    (root / "backup-ready.json").write_text(json.dumps({"temp": str(temp_path), "target": str(target)}), encoding="utf-8")
    while True:
        time.sleep(0.05)
SQLiteObservationStore._publish_new_file = staticmethod(pause_before_publish)
store.backup(root / "backup.sqlite3")
"""
        child = subprocess.Popen([sys.executable, "-c", child_code, str(root)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            _wait_for_file(ready, child)
            phase = json.loads(ready.read_text(encoding="utf-8"))
            temp_path = Path(phase["temp"])
            self.assertTrue(temp_path.is_file())
            child.terminate()
            child.communicate(timeout=15)
            self.assertNotEqual(child.returncode, 0)
            self.assertFalse(backup.exists(), "Interrupted backup must not publish a destination")
            self.assertEqual((database.stat().st_size, _sha256(database)), source_before)
            candidates = find_recovery_temp_candidates(root, now=time.time() + 1, minimum_age_seconds=0)
            self.assertTrue(any(item["path"] == str(temp_path) and item["kind"] == "backup_temp" for item in candidates))
            self.assertTrue(temp_path.is_file(), "Recovery inventory must not delete the interrupted temp")
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)

    def test_killed_restore_before_publish_preserves_backup_and_reports_temp(self):
        root = self.evidence_root / "restore-interruption"
        root.mkdir()
        database = root / "source.sqlite3"
        backup = root / "verified-backup.sqlite3"
        restored = root / "restored.sqlite3"
        policy = StoragePolicy(min_free_disk_bytes=0)
        store = SQLiteObservationStore(database, policy)
        store.backup(backup)
        backup_before = (backup.stat().st_size, _sha256(backup))
        ready = root / "restore-ready.json"
        child_code = r"""
import json, sys, time
from pathlib import Path
from foq6.storage import SQLiteObservationStore, StoragePolicy
root = Path(sys.argv[1])
def pause_before_publish(temp_path, target):
    (root / "restore-ready.json").write_text(json.dumps({"temp": str(temp_path), "target": str(target)}), encoding="utf-8")
    while True:
        time.sleep(0.05)
SQLiteObservationStore._publish_new_file = staticmethod(pause_before_publish)
SQLiteObservationStore.restore(root / "verified-backup.sqlite3", root / "restored.sqlite3", StoragePolicy(min_free_disk_bytes=0))
"""
        child = subprocess.Popen([sys.executable, "-c", child_code, str(root)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            _wait_for_file(ready, child)
            phase = json.loads(ready.read_text(encoding="utf-8"))
            temp_path = Path(phase["temp"])
            self.assertTrue(temp_path.is_file())
            child.terminate()
            child.communicate(timeout=15)
            self.assertNotEqual(child.returncode, 0)
            self.assertFalse(restored.exists(), "Interrupted restore must not publish a destination")
            self.assertEqual((backup.stat().st_size, _sha256(backup)), backup_before)
            candidates = find_recovery_temp_candidates(root, now=time.time() + 1, minimum_age_seconds=0)
            self.assertTrue(any(item["path"] == str(temp_path) and item["kind"] == "restore_temp" for item in candidates))
            self.assertTrue(temp_path.is_file(), "Recovery inventory must not delete the interrupted temp")
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)

    def test_killed_backup_after_hardlink_publish_preserves_both_names(self):
        root = self.evidence_root / "backup-after-publish"
        root.mkdir()
        database = root / "source.sqlite3"
        backup = root / "backup.sqlite3"
        SQLiteObservationStore(database, StoragePolicy(min_free_disk_bytes=0))
        source_before = (database.stat().st_size, _sha256(database))
        ready = root / "backup-linked.json"
        child_code = r"""
import json, os, sys, time
from pathlib import Path
from foq6.storage import SQLiteObservationStore, StoragePolicy
root = Path(sys.argv[1])
store = SQLiteObservationStore(root / "source.sqlite3", StoragePolicy(min_free_disk_bytes=0))
real_link = os.link
def link_then_pause(source, target):
    real_link(source, target)
    (root / "backup-linked.json").write_text(json.dumps({"temp": str(source), "target": str(target)}), encoding="utf-8")
    while True:
        time.sleep(0.05)
os.link = link_then_pause
store.backup(root / "backup.sqlite3")
"""
        child = subprocess.Popen([sys.executable, "-c", child_code, str(root)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            _wait_for_file(ready, child)
            phase = json.loads(ready.read_text(encoding="utf-8"))
            temp_path, target = Path(phase["temp"]), Path(phase["target"])
            self.assertTrue(temp_path.is_file())
            self.assertTrue(target.is_file(), "Real hard-link publish must have created the backup destination")
            self.assertTrue(os.path.samefile(temp_path, target), "Published destination and pending temp must be the same file identity")
            self.assertEqual(_sha256(temp_path), _sha256(target))
            child.terminate()
            child.communicate(timeout=15)
            self.assertNotEqual(child.returncode, 0)
            self.assertEqual((database.stat().st_size, _sha256(database)), source_before)
            candidates = find_recovery_temp_candidates(root, now=time.time() + 1, minimum_age_seconds=0)
            self.assertTrue(any(item["path"] == str(temp_path) and item["kind"] == "backup_temp" for item in candidates))
            self.assertTrue(temp_path.exists() and target.exists(), "Read-only inventory must preserve both hard-link names")
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)

    def test_killed_restore_after_hardlink_publish_preserves_both_names(self):
        root = self.evidence_root / "restore-after-publish"
        root.mkdir()
        database = root / "source.sqlite3"
        backup = root / "verified-backup.sqlite3"
        restored = root / "restored.sqlite3"
        store = SQLiteObservationStore(database, StoragePolicy(min_free_disk_bytes=0))
        store.backup(backup)
        backup_before = (backup.stat().st_size, _sha256(backup))
        ready = root / "restore-linked.json"
        child_code = r"""
import json, os, sys, time
from pathlib import Path
from foq6.storage import SQLiteObservationStore, StoragePolicy
root = Path(sys.argv[1])
real_link = os.link
def link_then_pause(source, target):
    real_link(source, target)
    (root / "restore-linked.json").write_text(json.dumps({"temp": str(source), "target": str(target)}), encoding="utf-8")
    while True:
        time.sleep(0.05)
os.link = link_then_pause
SQLiteObservationStore.restore(root / "verified-backup.sqlite3", root / "restored.sqlite3", StoragePolicy(min_free_disk_bytes=0))
"""
        child = subprocess.Popen([sys.executable, "-c", child_code, str(root)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            _wait_for_file(ready, child)
            phase = json.loads(ready.read_text(encoding="utf-8"))
            temp_path, target = Path(phase["temp"]), Path(phase["target"])
            self.assertTrue(temp_path.is_file())
            self.assertTrue(target.is_file(), "Real hard-link publish must have created the restore destination")
            self.assertTrue(os.path.samefile(temp_path, target), "Published destination and pending temp must be the same file identity")
            self.assertEqual(_sha256(temp_path), _sha256(target))
            child.terminate()
            child.communicate(timeout=15)
            self.assertNotEqual(child.returncode, 0)
            self.assertEqual((backup.stat().st_size, _sha256(backup)), backup_before)
            candidates = find_recovery_temp_candidates(root, now=time.time() + 1, minimum_age_seconds=0)
            self.assertTrue(any(item["path"] == str(temp_path) and item["kind"] == "restore_temp" for item in candidates))
            self.assertTrue(temp_path.exists() and target.exists(), "Read-only inventory must preserve both hard-link names")
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)

    def test_force_terminated_lease_owner_releases_os_lock_without_bypass(self):
        root = self.evidence_root / "lease"
        root.mkdir()
        ready = root / "owner-ready.json"
        child_code = r"""
import json, os, sys, time
from pathlib import Path
from foq6.process_lock import RuntimeProcessLock
root = Path(sys.argv[1])
with RuntimeProcessLock(root) as lease:
    marker = root / "owner-ready.json"
    marker.write_text(json.dumps({"pid": os.getpid(), "acquired": lease.acquired}), encoding="utf-8")
    while True:
        time.sleep(0.1)
"""
        child = subprocess.Popen(
            [sys.executable, "-c", child_code, str(root)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        try:
            _wait_for_file(ready, child)
            owner = json.loads(ready.read_text(encoding="utf-8"))
            self.assertTrue(owner["acquired"])
            self.assertNotEqual(owner["pid"], os.getpid())

            with self.assertRaises(RuntimeAlreadyActive):
                RuntimeProcessLock(root).acquire()

            child.terminate()
            child.communicate(timeout=15)
            self.assertNotEqual(child.returncode, 0, "Force termination unexpectedly looked like normal completion")

            # The lock file is persistent evidence; ownership is determined by
            # the OS-held lock, never by stale PID metadata or file presence.
            lock_path = root / ".foq6.runtime.lock"
            self.assertTrue(lock_path.is_file())
            with RuntimeProcessLock(root) as successor:
                self.assertTrue(successor.acquired)
            self.assertTrue(lock_path.is_file())
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)

    def test_killed_process_immediately_after_wal_truncate_checkpoint_preserves_committed_state(self):
        root = self.evidence_root / "sqlite-checkpoint"
        root.mkdir()
        database = root / "checkpoint.sqlite3"
        ready = root / "checkpoint-complete.json"
        import sqlite3

        connection = sqlite3.connect(database)
        try:
            self.assertEqual(connection.execute("PRAGMA journal_mode=WAL").fetchone()[0].lower(), "wal")
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("CREATE TABLE events (event_id TEXT PRIMARY KEY, value TEXT NOT NULL)")
            connection.execute("INSERT INTO events VALUES ('baseline', 'keep')")
            connection.commit()
        finally:
            connection.close()

        child_code = r"""
import json, os, sqlite3, sys, time
from pathlib import Path
from foq6.process_lock import RuntimeProcessLock
root = Path(sys.argv[1])
database = root / "checkpoint.sqlite3"
marker = root / "checkpoint-complete.json"
with RuntimeProcessLock(root):
    connection = sqlite3.connect(database, timeout=5)
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("PRAGMA synchronous=FULL")
    connection.execute("INSERT INTO events VALUES ('checkpointed-commit', 'keep')")
    connection.commit()
    checkpoint = connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
    marker.write_text(json.dumps({
        "pid": os.getpid(),
        "phase": "TRUNCATE_CHECKPOINT_RETURNED",
        "checkpoint": list(checkpoint),
        "database_size": database.stat().st_size,
        "wal_exists": Path(str(database) + "-wal").exists(),
        "wal_size": Path(str(database) + "-wal").stat().st_size if Path(str(database) + "-wal").exists() else 0,
    }), encoding="utf-8")
    while True:
        time.sleep(0.05)
"""
        child = subprocess.Popen([sys.executable, "-c", child_code, str(root)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            _wait_for_file(ready, child)
            phase = json.loads(ready.read_text(encoding="utf-8"))
            self.assertEqual(phase["phase"], "TRUNCATE_CHECKPOINT_RETURNED")
            self.assertEqual(phase["checkpoint"][0], 0, "Checkpoint must not report a busy reader/writer")
            self.assertGreaterEqual(phase["checkpoint"][2], 0)
            child.terminate()
            child.communicate(timeout=15)
            self.assertNotEqual(child.returncode, 0)

            evidence_root = self.evidence_root / "sqlite-checkpoint-pre-open-evidence"
            evidence_root.mkdir()
            observed = []
            for source in (database, Path(str(database) + "-wal"), Path(str(database) + "-shm")):
                if source.exists():
                    target = evidence_root / source.name
                    shutil.copy2(source, target)
                    observed.append((target, _sha256(target), target.stat().st_size))
            self.assertTrue(any(path.name == database.name for path, _, _ in observed))

            with RuntimeProcessLock(root):
                recovered = sqlite3.connect(database)
                try:
                    self.assertEqual(recovered.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    rows = dict(recovered.execute("SELECT event_id, value FROM events"))
                    self.assertEqual(rows, {"baseline": "keep", "checkpointed-commit": "keep"})
                finally:
                    recovered.close()
            for snapshot, digest, size in observed:
                self.assertTrue(snapshot.is_file())
                self.assertEqual(snapshot.stat().st_size, size)
                self.assertEqual(_sha256(snapshot), digest)
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)

    def test_killed_sqlite_wal_writer_rolls_back_uncommitted_rows_and_preserves_evidence(self):
        root = self.evidence_root / "sqlite-wal"
        root.mkdir()
        database = root / "synthetic.sqlite3"
        ready = root / "writer-ready.json"

        import sqlite3
        connection = sqlite3.connect(database)
        try:
            self.assertEqual(connection.execute("PRAGMA journal_mode=WAL").fetchone()[0].lower(), "wal")
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("CREATE TABLE events (event_id TEXT PRIMARY KEY, value TEXT NOT NULL)")
            connection.execute("INSERT INTO events VALUES ('committed-baseline', 'keep')")
            connection.commit()
            self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        finally:
            connection.close()

        child_code = r"""
import json, os, sqlite3, sys, time
from pathlib import Path
db = Path(sys.argv[1])
marker = Path(sys.argv[2])
c = sqlite3.connect(db, timeout=5)
c.execute("PRAGMA journal_mode=WAL")
c.execute("PRAGMA synchronous=FULL")
c.execute("BEGIN IMMEDIATE")
c.execute("INSERT INTO events VALUES ('uncommitted-crash-row', 'must-rollback')")
marker.write_text(json.dumps({
    "pid": os.getpid(),
    "journal_mode": c.execute("PRAGMA journal_mode").fetchone()[0],
    "synchronous": c.execute("PRAGMA synchronous").fetchone()[0],
    "phase": "AFTER_INSERT_BEFORE_COMMIT"
}), encoding="utf-8")
while True:
    time.sleep(0.1)
"""
        child = subprocess.Popen(
            [sys.executable, "-c", child_code, str(database), str(ready)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        preserved = root / "pre-recovery-evidence"
        preserved.mkdir()
        try:
            _wait_for_file(ready, child)
            phase = json.loads(ready.read_text(encoding="utf-8"))
            self.assertEqual(phase["phase"], "AFTER_INSERT_BEFORE_COMMIT")
            self.assertEqual(phase["journal_mode"].lower(), "wal")
            self.assertEqual(int(phase["synchronous"]), 2)

            child.terminate()
            child.communicate(timeout=15)
            self.assertNotEqual(child.returncode, 0)

            # Snapshot database sidecars before SQLite performs restart recovery.
            observed = []
            for source in (database, Path(str(database) + "-wal"), Path(str(database) + "-shm")):
                if source.exists():
                    target = preserved / source.name
                    shutil.copy2(source, target)
                    observed.append({
                        "name": source.name,
                        "source_size": source.stat().st_size,
                        "snapshot_size": target.stat().st_size,
                        "source_sha256": _sha256(source),
                        "snapshot_sha256": _sha256(target),
                    })
            self.assertTrue(any(item["name"].endswith("-wal") for item in observed),
                            "Expected WAL sidecar was not observable before recovery")
            for item in observed:
                self.assertEqual(item["source_sha256"], item["snapshot_sha256"])
                self.assertEqual(item["source_size"], item["snapshot_size"])

            # Reopening the DB triggers SQLite's own WAL recovery; no manual
            # deletion, checkpoint, repair, or journal-mode change is performed.
            recovered = sqlite3.connect(database)
            try:
                integrity = recovered.execute("PRAGMA integrity_check").fetchone()[0]
                self.assertEqual(integrity, "ok")
                rows = dict(recovered.execute("SELECT event_id, value FROM events"))
                self.assertEqual(rows, {"committed-baseline": "keep"})
                self.assertNotIn("uncommitted-crash-row", rows)
            finally:
                recovered.close()

            # Recovery may legitimately consume/change WAL/SHM. The captured
            # pre-recovery evidence copies must remain byte-identical.
            for item in observed:
                snapshot = preserved / item["name"]
                self.assertTrue(snapshot.is_file())
                self.assertEqual(_sha256(snapshot), item["snapshot_sha256"])
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
