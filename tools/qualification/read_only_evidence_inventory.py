#!/usr/bin/env python3
"""Read-only inventory for FOQ-6 evidence directories interrupted by SIGKILL.

This tool never creates a manifest, repairs a journal, or changes evidence.
It writes its report only to stdout. Run it against a quiescent evidence
directory; it deliberately does not attempt to acquire the runner's lease.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
from pathlib import Path, PurePosixPath


def _is_reparse_point(metadata: os.stat_result) -> bool:
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    attributes = getattr(metadata, "st_file_attributes", 0)
    return stat.S_ISLNK(metadata.st_mode) or bool(attributes & flag)


def _safe_relative(value: object) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    parts = value.split("/")
    windows_drive = len(parts[0]) >= 2 and parts[0][1] == ":"
    return (not path.is_absolute() and not windows_drive
            and all(part not in ("", ".", "..") for part in parts))


def _read_regular(path: Path) -> tuple[bytes, os.stat_result]:
    before = path.lstat()
    if _is_reparse_point(before) or not stat.S_ISREG(before.st_mode):
        raise OSError("not a regular non-reparse file")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags)
    try:
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
            raise OSError("file identity changed during open")
        chunks = []
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        after = os.fstat(fd)
        if (opened.st_size, opened.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise OSError("file changed while being read")
        return b"".join(chunks), after
    finally:
        os.close(fd)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _walk(root: Path) -> tuple[list[dict], list[dict]]:
    files: list[dict] = []
    issues: list[dict] = []
    stack = [root]
    while stack:
        directory = stack.pop()
        try:
            entries = sorted(os.scandir(directory), key=lambda item: item.name)
        except OSError as exc:
            issues.append({"path": str(directory.relative_to(root)), "issue": "DIRECTORY_UNREADABLE", "detail": str(exc)})
            continue
        for entry in entries:
            path = Path(entry.path)
            relative = path.relative_to(root).as_posix()
            try:
                metadata = entry.stat(follow_symlinks=False)
                if _is_reparse_point(metadata):
                    issues.append({"path": relative, "issue": "REPARSE_POINT_NOT_FOLLOWED"})
                elif stat.S_ISDIR(metadata.st_mode):
                    stack.append(path)
                elif stat.S_ISREG(metadata.st_mode):
                    try:
                        data, opened = _read_regular(path)
                        files.append({
                            "path": relative,
                            "size_bytes": len(data),
                            "sha256": _sha256(data),
                            "device": opened.st_dev,
                            "inode": opened.st_ino,
                            "read_status": "READ_OK",
                        })
                    except OSError as exc:
                        issues.append({"path": relative, "issue": "FILE_UNREADABLE_OR_CHANGED", "detail": str(exc)})
                else:
                    issues.append({"path": relative, "issue": "NON_REGULAR_FILE_NOT_READ"})
            except OSError as exc:
                issues.append({"path": relative, "issue": "STAT_FAILED", "detail": str(exc)})
    return sorted(files, key=lambda item: item["path"]), sorted(issues, key=lambda item: item["path"])


def _journal_inventory(root: Path, files_by_path: dict[str, dict]) -> dict:
    journal = files_by_path.get("trial-events.jsonl")
    if journal is None:
        return {"status": "JOURNAL_MISSING", "events": 0, "malformed_lines": [], "incomplete_trials": [], "orphan_finished_trials": [], "referenced_files_missing": []}

    try:
        raw, _ = _read_regular(root / "trial-events.jsonl")
    except OSError as exc:
        return {"status": "JOURNAL_UNREADABLE", "detail": str(exc), "events": 0,
                "malformed_lines": [], "incomplete_trials": [], "orphan_finished_trials": [], "referenced_files_missing": []}

    events = []
    malformed = []
    lines = raw.splitlines(keepends=True)
    for number, line in enumerate(lines, 1):
        if not line.endswith((b"\n", b"\r")):
            malformed.append({"line": number, "issue": "TRUNCATED_OR_UNTERMINATED_LINE", "sha256": _sha256(line), "size_bytes": len(line)})
            continue
        try:
            value = json.loads(line)
            if not isinstance(value, dict) or value.get("event") not in ("trial_started", "trial_finished"):
                raise ValueError("unsupported event shape")
            events.append((number, value))
        except (json.JSONDecodeError, ValueError) as exc:
            malformed.append({"line": number, "issue": "MALFORMED_EVENT", "detail": str(exc), "sha256": _sha256(line), "size_bytes": len(line)})

    started: dict[tuple, list[int]] = {}
    finished: dict[tuple, list[int]] = {}
    referenced = set()
    for number, event in events:
        if event["event"] == "trial_started":
            key = (event.get("scenario"), event.get("case"), event.get("trial"))
            started.setdefault(key, []).append(number)
            for field in ("stdout_file", "stderr_file"):
                name = event.get(field)
                if isinstance(name, str):
                    referenced.add(name)
        else:
            record = event.get("record")
            if not isinstance(record, dict):
                malformed.append({"line": number, "issue": "FINISH_RECORD_MISSING"})
                continue
            key = (record.get("scenario"), record.get("case"), record.get("trial"))
            finished.setdefault(key, []).append(number)
            for field in ("stdout_file", "stderr_file"):
                name = record.get(field)
                if isinstance(name, str):
                    referenced.add(name)

    incomplete = []
    orphan = []
    for key, start_lines in started.items():
        finish_lines = finished.get(key, [])
        if len(start_lines) != 1 or len(finish_lines) > 1:
            incomplete.append({"scenario": key[0], "case": key[1], "trial": key[2], "start_lines": start_lines, "finish_lines": finish_lines, "issue": "DUPLICATE_EVENT"})
        elif not finish_lines:
            incomplete.append({"scenario": key[0], "case": key[1], "trial": key[2], "start_lines": start_lines, "finish_lines": [], "issue": "START_WITHOUT_FINISH"})
    for key, finish_lines in finished.items():
        if key not in started:
            orphan.append({"scenario": key[0], "case": key[1], "trial": key[2], "finish_lines": finish_lines})

    missing = sorted(name for name in referenced if name not in files_by_path)
    status = "JOURNAL_INCOMPLETE" if malformed or incomplete or orphan or missing else "JOURNAL_COMPLETE"
    return {
        "status": status,
        "events": len(events),
        "malformed_lines": malformed,
        "incomplete_trials": incomplete,
        "orphan_finished_trials": orphan,
        "referenced_files_missing": missing,
    }


def _manifest_inventory(root: Path, files: list[dict], files_by_path: dict[str, dict]) -> dict:
    manifest = files_by_path.get("manifest.json")
    if manifest is None:
        return {"status": "MISSING_MANIFEST", "declared_files": 0, "missing_files": [], "unexpected_files": [], "mismatches": [], "invalid_entries": []}
    try:
        raw, _ = _read_regular(root / "manifest.json")
        document = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        return {"status": "MANIFEST_UNREADABLE_OR_INVALID", "detail": str(exc), "declared_files": 0, "missing_files": [], "unexpected_files": [], "mismatches": [], "invalid_entries": []}
    if not isinstance(document, dict) or not isinstance(document.get("files"), list):
        return {"status": "MANIFEST_SCHEMA_INVALID", "declared_files": 0, "missing_files": [], "unexpected_files": [], "mismatches": [], "invalid_entries": []}

    declared = {}
    invalid = []
    for index, item in enumerate(document["files"]):
        if not isinstance(item, dict) or not _safe_relative(item.get("path")) or item.get("path") == "manifest.json":
            invalid.append({"index": index, "issue": "INVALID_PATH_OR_ENTRY"})
            continue
        name = item["path"]
        if name in declared:
            invalid.append({"index": index, "path": name, "issue": "DUPLICATE_PATH"})
            continue
        declared[name] = item

    actual_names = set(files_by_path) - {"manifest.json"}
    declared_names = set(declared)
    missing = sorted(declared_names - actual_names)
    unexpected = sorted(actual_names - declared_names)
    mismatches = []
    for name in sorted(declared_names & actual_names):
        entry = declared[name]
        actual = files_by_path[name]
        size = entry.get("size")
        digest = entry.get("sha256")
        if type(size) is not int or size < 0 or not isinstance(digest, str) or len(digest) != 64:
            mismatches.append({"path": name, "issue": "INVALID_SIZE_OR_HASH_FIELDS"})
            continue
        if size != actual["size_bytes"] or digest != actual["sha256"]:
            mismatches.append({"path": name, "issue": "SIZE_OR_SHA256_MISMATCH",
                               "declared_size": size, "actual_size": actual["size_bytes"],
                               "declared_sha256": digest, "actual_sha256": actual["sha256"]})
    status = "MANIFEST_VALID" if not (missing or unexpected or mismatches or invalid) else "MANIFEST_MISMATCH"
    return {"status": status, "declared_files": len(declared), "missing_files": missing,
            "unexpected_files": unexpected, "mismatches": mismatches, "invalid_entries": invalid}


def inventory_evidence_directory(directory: str | Path) -> dict:
    """Return a read-only inventory. No files are created, repaired, renamed or removed."""
    root = Path(os.path.abspath(Path(directory).expanduser()))
    try:
        for component in (root, *root.parents):
            component_meta = component.lstat()
            if _is_reparse_point(component_meta):
                return {"overall": "BLOCKED", "root": str(root),
                        "error": f"evidence path contains a symlink/reparse point: {component}",
                        "files": [], "issues": []}
        root_meta = root.lstat()
    except OSError as exc:
        return {"overall": "BLOCKED", "root": str(root), "error": str(exc), "files": [], "issues": []}
    if not stat.S_ISDIR(root_meta.st_mode):
        return {"overall": "BLOCKED", "root": str(root), "error": "evidence root must be a real directory", "files": [], "issues": []}

    files, issues = _walk(root)
    by_path = {item["path"]: item for item in files}
    journal = _journal_inventory(root, by_path)
    manifest = _manifest_inventory(root, files, by_path)
    if issues or journal["status"] == "JOURNAL_UNREADABLE":
        overall = "BLOCKED"
    elif journal["status"] != "JOURNAL_COMPLETE" or manifest["status"] != "MANIFEST_VALID":
        overall = "INCOMPLETE_EVIDENCE"
    else:
        overall = "INVENTORY_INTEGRITY_OK"
    return {
        "schema_version": "1.0",
        "mode": "READ_ONLY",
        "overall": overall,
        "root": str(root.resolve()),
        "journal": journal,
        "manifest": manifest,
        "file_count": len(files),
        "files": files,
        "issues": issues,
        "mutations_performed": False,
        "manifest_created_or_replaced": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", required=True)
    args = parser.parse_args()
    report = inventory_evidence_directory(args.evidence_dir)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["overall"] == "INVENTORY_INTEGRITY_OK" else 2


if __name__ == "__main__":
    raise SystemExit(main())
