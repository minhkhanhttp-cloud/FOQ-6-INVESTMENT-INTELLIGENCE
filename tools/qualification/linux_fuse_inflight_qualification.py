#!/usr/bin/env python3
"""Repeatable Linux FUSE in-flight qualification runner.

Runs LSI-01 and both LSI-02 destination states three times each by default.
Every child stdout/stderr stream is retained in a new evidence directory.
The runner never deletes evidence and writes a SHA-256 manifest last.

Run only in a disposable Linux VM with /dev/fuse and root mount permission.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import platform
import signal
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


def request_pid_matches_child(evidence: dict[str, object]) -> bool:
    """Fail closed unless the kernel FUSE request PID equals the child PID."""
    context = evidence.get("fuse_request_context")
    child_pid = evidence.get("child_pid")
    return (
        evidence.get("fuse_request_pid_matches_child") is True
        and isinstance(context, dict)
        and isinstance(child_pid, int)
        and context.get("pid") == child_pid
    )


def correlation_checks(
    scenario: str, case: str, evidence: dict[str, object]
) -> bool:
    """Validate that probe evidence belongs to the exact scheduled case."""
    if scenario == "LSI-01":
        return (
            evidence.get("scenario") == "LSI-01"
            and evidence.get("fsync_request_observed") is True
            and evidence.get("child_alive_while_request_held") is True
            and evidence.get("kill_sent_while_fsync_held") is True
            and evidence.get("fuse_callback_phase") == "callback_reply_returned"
            and evidence.get("child_terminated_after_fsync_reply") is True
            and evidence.get("child_returncode") == -signal.SIGKILL
            and request_pid_matches_child(evidence)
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
        and evidence.get("kill_sent_while_rename_held") is True
        and evidence.get("fuse_callback_phase") == "callback_reply_raised_EINTR"
        and evidence.get("child_terminated_after_rename_reply") is True
        and evidence.get("child_returncode") == -signal.SIGKILL
        and request_pid_matches_child(evidence)
    )


def append_journal(path: Path, record: dict[str, object]) -> None:
    """Append one durable trial-state event; never rewrite prior events."""
    payload = (json.dumps(record, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    with os.fdopen(fd, "ab") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())


def terminate_process_group(process: subprocess.Popen[bytes], grace: float = 1.0) -> None:
    """Stop the complete probe process group, escalating from TERM to KILL."""
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    # Give the probe and any descendants a bounded opportunity to unwind.
    time.sleep(grace)
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=5.0)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def _set_parent_death_signal(expected_parent_pid: int) -> None:
    """Make a probe fail closed if SIGKILL terminates its runner.

    Linux PR_SET_PDEATHSIG is delivered when the immediate runner parent exits.
    The parent-PID check closes the race between fork and prctl.
    """
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0:  # PR_SET_PDEATHSIG
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))
    if os.getppid() != expected_parent_pid:
        os.kill(os.getpid(), signal.SIGKILL)


def run_probe(
    command: list[str], cwd: Path, stdout_stream, stderr_stream, timeout: float
) -> tuple[int | None, bool]:
    """Run a probe in its own session and bind its lifetime to this runner."""
    parent_pid = os.getpid()
    process = subprocess.Popen(
        command, cwd=cwd, stdout=stdout_stream, stderr=stderr_stream,
        start_new_session=True,
        preexec_fn=lambda: _set_parent_death_signal(parent_pid),
    )
    try:
        return process.wait(timeout=timeout), False
    except subprocess.TimeoutExpired:
        terminate_process_group(process)
        return None, True
    except BaseException:
        terminate_process_group(process)
        raise


def write_manifest(evidence_dir: Path, manifest: dict[str, object]) -> Path:
    """Publish the final summary exclusively; raw evidence remains untouched."""
    manifest_path = evidence_dir / "manifest.json"
    write_exclusive(
        manifest_path,
        (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8"),
    )
    return manifest_path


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
    journal_path = evidence_dir / "trial-events.jsonl"
    write_exclusive(journal_path, b"")
    cases = (
        [("LSI-01", "fsync", [])]
        + [("LSI-02", "rename_destination_absent", [])]
        + [("LSI-02", "rename_destination_exists", ["--destination-exists"])]
    )
    interrupted = False
    original_handlers = {}

    def interrupt_handler(signum, frame):
        raise KeyboardInterrupt(f"received signal {signum}")

    for sig in (signal.SIGINT, signal.SIGTERM):
        original_handlers[sig] = signal.signal(sig, interrupt_handler)

    try:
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
                append_journal(journal_path, {
                    "event": "trial_started", "scenario": scenario,
                    "case": case, "trial": trial, "started_unix": started,
                    "stdout_file": stdout_path.name,
                    "stderr_file": stderr_path.name,
                })
                timeout_error = None
                exit_code = None
                with stdout_path.open("xb") as stdout_stream, stderr_path.open("xb") as stderr_stream:
                    exit_code, timed_out = run_probe(
                        command, ROOT, stdout_stream, stderr_stream,
                        timeout=max(90.0, args.timeout * 4),
                    )
                    if timed_out:
                        timeout_error = "runner subprocess/process-group timeout"
                stdout = stdout_path.read_text(encoding="utf-8", errors="replace") if stdout_path.exists() else ""
                try:
                    probe_evidence = parse_json_output(stdout)
                except ValueError as exc:
                    probe_evidence = {"scenario": scenario, "grade": "BLOCKED",
                                      "parse_error": str(exc)}
                grade = probe_evidence.get("grade")
                correlated = correlation_checks(scenario, case, probe_evidence)
                passed = grade == "CALL-IN-FLIGHT" and correlated and exit_code == 0
                record = {
                    "scenario": scenario, "case": case, "trial": trial,
                    "started_unix": started, "finished_unix": time.time(),
                    "command": command, "exit_code": exit_code,
                    "timeout_error": timeout_error, "reported_grade": grade,
                    "correlation_checks_passed": correlated,
                    "runner_result": "PASS" if passed else "BLOCKED",
                    "stdout_file": stdout_path.name,
                    "stderr_file": stderr_path.name,
                }
                records.append(record)
                append_journal(journal_path, {
                    "event": "trial_finished", "record": record,
                })
    except KeyboardInterrupt:
        interrupted = True
        print("INTERRUPTED: preserving completed trials and append-only trial journal", file=sys.stderr)
    finally:
        for sig, handler in original_handlers.items():
            signal.signal(sig, handler)

    file_records = []
    for path in sorted(evidence_dir.iterdir()):
        if path.is_file() and path.name != "manifest.json":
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
        "overall": ("INTERRUPTED" if interrupted else ("PASS" if passed_count == len(records) else "BLOCKED")),
        "interrupted": interrupted,
        "trial_journal": journal_path.name,
        "records": records,
        "files": file_records,
        "limitations": [
            "CALL-IN-FLIGHT only; not a kernel-internal instruction interruption.",
            "FUSE daemon namespace state is fixture state, not post-kernel metadata state.",
            "No power-loss durability or production recovery is tested.",
            "A passing runner result does not qualify HPR-02.",
        ],
    }
    manifest_path = write_manifest(evidence_dir, manifest)
    print(json.dumps({
        "overall": manifest["overall"],
        "passed_trials": passed_count,
        "total_trials": len(records),
        "evidence_directory": str(evidence_dir),
        "manifest": str(manifest_path),
        "manifest_sha256": sha256(manifest_path),
    }, indent=2, sort_keys=True))
    return 130 if interrupted else (0 if passed_count == len(records) else 2)


if __name__ == "__main__":
    raise SystemExit(main())
