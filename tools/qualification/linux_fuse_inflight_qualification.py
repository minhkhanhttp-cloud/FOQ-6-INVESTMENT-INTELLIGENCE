#!/usr/bin/env python3
"""Repeatable Linux FUSE in-flight qualification runner.

Runs LSI-01 and both LSI-02 destination states three times each by default.
Every child stdout/stderr stream is retained in a new evidence directory.
The runner never deletes evidence and writes a SHA-256 manifest last.

Run only in a disposable Linux VM with /dev/fuse and root mount permission.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBES = {
    "LSI-01": ROOT / "tools" / "qualification" / "linux_fuse_fsync_inflight.py",
    "LSI-02": ROOT / "tools" / "qualification" / "linux_fuse_rename_inflight.py",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_exclusive(path: Path, data: bytes) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def parse_json_output(stdout: str) -> dict[str, object]:
    decoder = json.JSONDecoder()
    for index in range(len(stdout) - 1, -1, -1):
        if stdout[index] != "{":
            continue
        try:
            value, end = decoder.raw_decode(stdout[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict) and "scenario" in value and "grade" in value:
            return value
    raise ValueError("probe stdout did not contain a valid scenario evidence JSON object")


def correlation_checks(
    scenario: str, case: str, evidence: dict[str, object]
) -> bool:
    """Validate that probe evidence belongs to the exact scheduled case."""
    if scenario == "LSI-01":
        return (
            evidence.get("scenario") == "LSI-01"
            and evidence.get("fsync_request_observed") is True
            and evidence.get("child_alive_while_request_held") is True
            and evidence.get("child_terminated_before_fsync_reply") is True
            and evidence.get("child_returncode") is not None
        )
    expected_case = {
        "rename_destination_absent": "destination_absent",
        "rename_destination_exists": "destination_exists",
    }.get(case)
    return (
        scenario == "LSI-02"
        and expected_case is not None
        and evidence.get("scenario") == "LSI-02"
        and evidence.get("case") == expected_case
        and evidence.get("rename_request_observed") is True
        and evidence.get("rename_arguments") == ["/source.bin", "/destination.bin"]
        and evidence.get("child_alive_while_request_held") is True
        and evidence.get("child_terminated_before_rename_reply") is True
        and evidence.get("child_returncode") is not None
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-dir", required=True,
                        help="new, non-existing directory for immutable run evidence")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--timeout", type=float, default=30.0,
                        help="per-probe request/mount timeout in seconds")
    args = parser.parse_args()
    if args.trials < 3:
        parser.error("--trials must be at least 3 to meet the qualification plan")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if not sys.platform.startswith("linux"):
        print("BLOCKED: Linux-only runner")
        return 2
    if os.geteuid() != 0 or not Path("/dev/fuse").exists():
        print("BLOCKED: requires root and /dev/fuse inside a disposable Linux VM")
        return 2
    for probe in PROBES.values():
        if not probe.is_file():
            print(f"BLOCKED: missing probe script: {probe}")
            return 2

    requested = Path(args.evidence_dir).expanduser()
    if requested.exists() or requested.is_symlink():
        print("BLOCKED: evidence directory already exists; refusing to overwrite")
        return 2
    parent = requested.parent.resolve(strict=True)
    evidence_dir = parent / requested.name
    if evidence_dir.name in ("", ".", ".."):
        print("BLOCKED: invalid evidence directory name")
        return 2
    evidence_dir.mkdir(mode=0o700)
    os.chmod(evidence_dir, 0o700)

    run_started = time.time()
    records: list[dict[str, object]] = []
    cases = (
        [("LSI-01", "fsync", [])]
        + [("LSI-02", "rename_destination_absent", [])]
        + [("LSI-02", "rename_destination_exists", ["--destination-exists"])]
    )
    for scenario, case, extra in cases:
        for trial in range(1, args.trials + 1):
            stem = f"{scenario.lower()}-{case}-trial-{trial:02d}"
            stdout_path = evidence_dir / f"{stem}.stdout.json"
            stderr_path = evidence_dir / f"{stem}.stderr.txt"
            command = [
                sys.executable, str(PROBES[scenario]),
                "--timeout", str(args.timeout), *extra,
            ]
            started = time.time()
            try:
                completed = subprocess.run(
                    command, cwd=ROOT, capture_output=True, text=True,
                    timeout=max(90.0, args.timeout * 4), check=False,
                )
                stdout = completed.stdout
                stderr = completed.stderr
                exit_code = completed.returncode
                timeout_error = None
            except subprocess.TimeoutExpired as exc:
                stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
                exit_code = None
                timeout_error = "runner subprocess timeout"
            write_exclusive(stdout_path, stdout.encode("utf-8", errors="replace"))
            write_exclusive(stderr_path, stderr.encode("utf-8", errors="replace"))

            try:
                probe_evidence = parse_json_output(stdout)
            except ValueError as exc:
                probe_evidence = {"scenario": scenario, "grade": "BLOCKED",
                                  "parse_error": str(exc)}
            grade = probe_evidence.get("grade")
            correlated = correlation_checks(scenario, case, probe_evidence)
            passed = grade == "CALL-IN-FLIGHT" and correlated and exit_code == 0
            records.append({
                "scenario": scenario,
                "case": case,
                "trial": trial,
                "started_unix": started,
                "finished_unix": time.time(),
                "command": command,
                "exit_code": exit_code,
                "timeout_error": timeout_error,
                "reported_grade": grade,
                "correlation_checks_passed": correlated,
                "runner_result": "PASS" if passed else "BLOCKED",
                "stdout_file": stdout_path.name,
                "stderr_file": stderr_path.name,
            })

    file_records = []
    for path in sorted(evidence_dir.iterdir()):
        if path.is_file():
            file_records.append({
                "path": path.name,
                "size": path.stat().st_size,
                "sha256": sha256(path),
            })
    passed_count = sum(record["runner_result"] == "PASS" for record in records)
    manifest = {
        "schema_version": "1.0",
        "runner": "linux_fuse_inflight_qualification",
        "platform": platform.platform(),
        "python": sys.version,
        "root": str(ROOT),
        "evidence_directory": str(evidence_dir),
        "started_unix": run_started,
        "finished_unix": time.time(),
        "trials_per_case": args.trials,
        "cases": ["LSI-01/fsync", "LSI-02/rename_destination_absent",
                  "LSI-02/rename_destination_exists"],
        "passed_trials": passed_count,
        "total_trials": len(records),
        "overall": "PASS" if passed_count == len(records) else "BLOCKED",
        "records": records,
        "files": file_records,
        "limitations": [
            "CALL-IN-FLIGHT only; not a kernel-internal instruction interruption.",
            "FUSE daemon namespace state is fixture state, not post-kernel metadata state.",
            "No power-loss durability or production recovery is tested.",
            "A passing runner result does not qualify HPR-02.",
        ],
    }
    manifest_path = evidence_dir / "manifest.json"
    write_exclusive(manifest_path, (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({
        "overall": manifest["overall"],
        "passed_trials": passed_count,
        "total_trials": len(records),
        "evidence_directory": str(evidence_dir),
        "manifest": str(manifest_path),
        "manifest_sha256": sha256(manifest_path),
    }, indent=2, sort_keys=True))
    return 0 if passed_count == len(records) else 2


if __name__ == "__main__":
    raise SystemExit(main())
