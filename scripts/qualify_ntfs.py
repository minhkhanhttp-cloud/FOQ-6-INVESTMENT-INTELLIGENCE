"""Disposable-root NTFS durability/replace qualification probe for Windows.

This is an evidence collector, not a power-loss certification. It never opens
the configured FOQ-6 production data directory and never changes ACLs.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import platform
import shutil
import sqlite3
import stat
import subprocess
import sys
import uuid
from pathlib import Path


def check(name: str, status: str, detail: str, **extra) -> dict:
    return {"name": name, "status": status, "detail": detail, **extra}


def path_has_reparse_component(path: Path) -> str | None:
    absolute = path.absolute()
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        attributes = getattr(info, "st_file_attributes", 0)
        reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        if stat.S_ISLNK(info.st_mode) or (attributes & reparse_flag):
            return str(current)
    return None


def volume_information(path: Path) -> dict:
    if os.name != "nt":
        return {"status": "UNKNOWN", "reason": "WINDOWS_REQUIRED"}
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetVolumePathNameW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    kernel32.GetVolumePathNameW.restype = wintypes.BOOL
    kernel32.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetDriveTypeW.restype = wintypes.UINT
    kernel32.GetVolumeInformationW.argtypes = [
        wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD), wintypes.LPWSTR, wintypes.DWORD,
    ]
    kernel32.GetVolumeInformationW.restype = wintypes.BOOL
    volume_root = ctypes.create_unicode_buffer(32768)
    if not kernel32.GetVolumePathNameW(str(path), volume_root, len(volume_root)):
        return {"status": "UNKNOWN", "reason": "GET_VOLUME_PATH_FAILED", "winerror": ctypes.get_last_error()}
    fs_name = ctypes.create_unicode_buffer(64)
    serial = ctypes.c_ulong()
    max_component = ctypes.c_ulong()
    flags = ctypes.c_ulong()
    ok = kernel32.GetVolumeInformationW(
        volume_root.value, None, 0, ctypes.byref(serial),
        ctypes.byref(max_component), ctypes.byref(flags), fs_name, len(fs_name),
    )
    if not ok:
        return {"status": "UNKNOWN", "reason": "GET_VOLUME_INFORMATION_FAILED", "winerror": ctypes.get_last_error()}
    drive_type = kernel32.GetDriveTypeW(volume_root.value)
    return {
        "status": "PASS" if fs_name.value.upper() == "NTFS" and drive_type == 3 else "UNKNOWN",
        "volume_root": volume_root.value,
        "filesystem": fs_name.value,
        "drive_type": int(drive_type),
        "volume_serial": f"{serial.value:08X}",
        "reason": None if fs_name.value.upper() == "NTFS" and drive_type == 3 else "LOCAL_FIXED_NTFS_REQUIRED",
    }


def write_and_flush(path: Path, payload: bytes) -> str:
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        written = os.write(fd, payload)
        if written != len(payload):
            raise OSError(f"SHORT_WRITE:{written}/{len(payload)}")
        os.fsync(fd)
    finally:
        os.close(fd)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def directory_flush_probe(path: Path) -> dict:
    if os.name != "nt":
        return check("directory_entry_flush", "UNKNOWN", "WINDOWS_REQUIRED")
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_file = kernel32.CreateFileW
    create_file.restype = ctypes.c_void_p
    create_file.argtypes = [
        ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32,
        ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p,
    ]
    handle = create_file(
        str(path), 0xC0000000, 0x00000001 | 0x00000002 | 0x00000004,
        None, 3, 0x02000000 | 0x00200000, None,
    )
    invalid = ctypes.c_void_p(-1).value
    if handle == invalid:
        return check(
            "directory_entry_flush", "UNKNOWN",
            "Directory handle with write access was unavailable; portable directory flush is not established.",
            winerror=ctypes.get_last_error(),
        )
    try:
        if not kernel32.FlushFileBuffers(ctypes.c_void_p(handle)):
            return check(
                "directory_entry_flush", "UNKNOWN",
                "FlushFileBuffers on directory handle is unsupported or denied; no durability claim.",
                winerror=ctypes.get_last_error(),
            )
        return check(
            "directory_entry_flush", "PASS",
            "FlushFileBuffers accepted the directory handle; this still does not simulate power loss.",
        )
    finally:
        kernel32.CloseHandle(ctypes.c_void_p(handle))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test-root", required=True, type=Path)
    parser.add_argument("--confirm-disposable-root", action="store_true")
    parser.add_argument("--confirm-not-synced", action="store_true")
    parser.add_argument("--ci-smoke", action="store_true")
    args = parser.parse_args()

    if os.name != "nt":
        print(json.dumps({"overall_status": "UNKNOWN", "reason": "WINDOWS_REQUIRED"}, indent=2))
        return 3
    if not args.confirm_disposable_root or not args.confirm_not_synced:
        print(json.dumps({
            "overall_status": "BLOCKED",
            "reason": "EXPLICIT_DISPOSABLE_AND_NOT_SYNCED_CONFIRMATION_REQUIRED",
            "writes_performed": False,
        }, indent=2))
        return 2

    root = args.test_root.expanduser().absolute()
    if not root.is_dir():
        print(json.dumps({"overall_status": "BLOCKED", "reason": "TEST_ROOT_MUST_ALREADY_EXIST", "writes_performed": False}, indent=2))
        return 2
    reparse = path_has_reparse_component(root)
    if reparse:
        print(json.dumps({"overall_status": "BLOCKED", "reason": "REPARSE_COMPONENT", "path": reparse, "writes_performed": False}, indent=2))
        return 2

    canonical_root = root.resolve()
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        protected = (Path(local_appdata) / "FOQ-6").resolve()
        if canonical_root == protected or protected in canonical_root.parents:
            print(json.dumps({"overall_status": "BLOCKED", "reason": "PRODUCTION_FOQ6_ROOT_REFUSED", "writes_performed": False}, indent=2))
            return 2
    if any((ancestor / ".git").exists() for ancestor in (canonical_root, *canonical_root.parents)):
        print(json.dumps({"overall_status": "BLOCKED", "reason": "REPOSITORY_ROOT_REFUSED", "writes_performed": False}, indent=2))
        return 2
    if str(canonical_root).startswith("\\\\"):
        print(json.dumps({"overall_status": "UNKNOWN", "reason": "NETWORK_PATH_NOT_QUALIFIED", "writes_performed": False}, indent=2))
        return 3

    volume = volume_information(canonical_root)
    if volume["status"] != "PASS":
        print(json.dumps({
            "overall_status": "UNKNOWN", "reason": "LOCAL_FIXED_NTFS_REQUIRED",
            "volume": volume, "writes_performed": False,
        }, indent=2))
        return 3

    if shutil.disk_usage(canonical_root).free < 32 * 1024 * 1024:
        print(json.dumps({"overall_status": "UNKNOWN", "reason": "INSUFFICIENT_FREE_SPACE", "writes_performed": False}, indent=2))
        return 3

    test_dir = canonical_root / f".foq6-ntfs-qualification-{uuid.uuid4().hex}"
    test_dir.mkdir()
    checks = []
    try:
        # 1. Python os.fsync -> FlushFileBuffers on a real NTFS file.
        payload = b"FOQ6-NTFS-FLUSH-PROBE-" + os.urandom(4096)
        digest = write_and_flush(test_dir / "flush.bin", payload)
        if hashlib.sha256((test_dir / "flush.bin").read_bytes()).hexdigest() == digest:
            checks.append(check("file_flush", "PASS", "Python os.fsync completed and the closed file hash verified.", sha256=digest))
        else:
            checks.append(check("file_flush", "FAIL", "Hash mismatch after os.fsync."))

        # 2. Same-volume atomic replace using the same Python API as the runtime.
        target = test_dir / "atomic-target.bin"
        pending = test_dir / "atomic-pending.bin"
        target.write_bytes(b"OLD-COMPLETE-GENERATION")
        digest_new = write_and_flush(pending, b"NEW-COMPLETE-GENERATION")
        os.replace(pending, target)
        if target.read_bytes() == b"NEW-COMPLETE-GENERATION" and not pending.exists():
            checks.append(check("same_volume_atomic_replace", "PASS", "os.replace published the complete new generation.", sha256=digest_new))
        else:
            checks.append(check("same_volume_atomic_replace", "FAIL", "Target/pending state did not match atomic replacement expectation."))

        # 3. Termination after pending-file flush but before replace: old target and evidence survive.
        before_target = test_dir / "crash-before-target.json"
        before_pending = test_dir / "crash-before-target.pending"
        before_target.write_text("old-generation", encoding="utf-8")
        child_before = (
            "import os,sys; "
            "fd=os.open(sys.argv[2],os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600); "
            "os.write(fd,b'new-generation'); os.fsync(fd); os.close(fd); "
            "os._exit(71)"
        )
        proc = subprocess.run([sys.executable, "-c", child_before, str(before_target), str(before_pending)], check=False)
        if proc.returncode == 71 and before_target.read_text(encoding="utf-8") == "old-generation" and before_pending.exists():
            checks.append(check("crash_before_replace", "PASS", "Process termination preserved the old target and pending evidence."))
        else:
            checks.append(check("crash_before_replace", "FAIL", f"Unexpected child exit/state: {proc.returncode}."))

        # 4. Termination immediately after replace: target is a complete new generation.
        after_target = test_dir / "crash-after-target.json"
        after_pending = test_dir / "crash-after-target.pending"
        after_target.write_text("old-generation", encoding="utf-8")
        new_generation = repr(b'{"generation":"new"}')
        child_after = (
            "import os,sys; "
            f"payload={new_generation}; "
            "fd=os.open(sys.argv[2],os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600); "
            "os.write(fd,payload); os.fsync(fd); os.close(fd); "
            "os.replace(sys.argv[2],sys.argv[1]); os._exit(72)"
        )
        proc = subprocess.run([sys.executable, "-c", child_after, str(after_target), str(after_pending)], check=False)
        if proc.returncode == 72 and after_target.read_bytes() == b'{"generation":"new"}' and not after_pending.exists():
            checks.append(check("crash_after_replace", "PASS", "Process termination after os.replace left one complete new generation."))
        else:
            checks.append(check("crash_after_replace", "FAIL", f"Unexpected child exit/state: {proc.returncode}."))

        # 5. A committed FULL-synchronous WAL transaction survives abrupt process exit.
        wal_db = test_dir / "wal-crash.sqlite3"
        child_wal = (
            "import os,sqlite3,sys; c=sqlite3.connect(sys.argv[1]); "
            "c.execute('PRAGMA journal_mode=WAL'); c.execute('PRAGMA synchronous=FULL'); "
            "c.execute('CREATE TABLE sample (id INTEGER PRIMARY KEY, value TEXT NOT NULL)'); "
            "c.execute('INSERT INTO sample(value) VALUES (?)', ('committed',)); "
            "c.commit(); os._exit(73)"
        )
        proc = subprocess.run([sys.executable, "-c", child_wal, str(wal_db)], check=False)
        try:
            with sqlite3.connect(wal_db) as connection:
                integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
                rows = connection.execute("SELECT COUNT(*) FROM sample").fetchone()[0]
            if proc.returncode == 73 and integrity == "ok" and rows == 1:
                checks.append(check("sqlite_wal_committed_crash", "PASS", "Committed FULL-synchronous WAL transaction recovered after process termination."))
            else:
                checks.append(check("sqlite_wal_committed_crash", "FAIL", f"Exit={proc.returncode}, integrity={integrity}, rows={rows}."))
        except Exception as exc:
            checks.append(check("sqlite_wal_committed_crash", "FAIL", f"SQLite reopen failed: {type(exc).__name__}: {exc}"))

        # 6. Directory-entry flush is not assumed to be available on Windows.
        checks.append(directory_flush_probe(test_dir))

        # 7. A process kill cannot simulate power loss or controller-cache loss.
        checks.append(check(
            "power_loss_durability", "UNKNOWN",
            "Not testable by process termination; requires a controlled power-loss/VM snapshot qualification on the target storage stack.",
        ))
    except Exception as exc:
        checks.append(check("probe_execution", "FAIL", f"{type(exc).__name__}: {exc}"))

    overall = "FAIL" if any(item["status"] == "FAIL" for item in checks) else (
        "UNKNOWN" if any(item["status"] == "UNKNOWN" for item in checks) else "PASS"
    )
    result = {
        "schema_version": "0.1",
        "overall_status": overall,
        "qualification_scope": "CI_RUNNER_SMOKE_NOT_TARGET_MACHINE_QUALIFICATION" if args.ci_smoke else "MANUAL_DISPOSABLE_ROOT_ON_THIS_MACHINE",
        "platform": sys.platform,
        "windows_release": platform.release(),
        "windows_version": platform.version(),
        "python_version": sys.version.split()[0],
        "test_root": str(canonical_root),
        "test_directory": str(test_dir),
        "volume": volume,
        "checks": checks,
        "production_data_touched": False,
        "acl_changed": False,
        "automatic_cleanup": False,
        "evidence_retained": True,
        "limitations": [
            "Process termination is not power-loss simulation.",
            "Directory-entry flush may be unsupported and remains UNKNOWN when unavailable.",
            "This probe does not qualify ACLs, hostile path-replacement races, network/synchronized storage, or the user's actual target machine when run in CI.",
            "Artifacts are intentionally retained in the disposable test directory for review.",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if overall == "FAIL":
        return 2
    if overall == "UNKNOWN":
        return 0 if args.ci_smoke else 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
