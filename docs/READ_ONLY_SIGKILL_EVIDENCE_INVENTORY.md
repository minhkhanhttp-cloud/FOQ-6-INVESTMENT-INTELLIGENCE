# Read-only SIGKILL evidence inventory

## Purpose and safety boundary

`tools/qualification/read_only_evidence_inventory.py` inspects an existing
FOQ-6 Linux FUSE qualification evidence directory after an abrupt process exit,
including SIGKILL before the runner can publish `manifest.json`.

The command is strictly read-only:

- It never creates, reconstructs, replaces, truncates, renames, or deletes a manifest or raw evidence file.
- It does not repair or append to `trial-events.jsonl`.
- It hashes every readable regular file under the evidence root, including a present manifest.
- It does not follow symlinks or Windows reparse points, including reparse points in parent path components. A symlink/reparse point, unreadable file, changed-during-read file, or unsupported filesystem object is surfaced as an issue and blocks a clean result.
- It emits the inventory report to stdout only.

Run against a quiescent evidence directory after the runner and all descendants have stopped. This utility does not acquire the FOQ-6 runner lease and cannot prevent another process from changing the directory concurrently. It detects some read-time identity/metadata changes and fails closed, but it is not a filesystem snapshot or a cryptographic provenance attestation.

## Invocation

```bash
python tools/qualification/read_only_evidence_inventory.py \
  --evidence-dir /absolute/path/to/existing/evidence-directory
```

Exit code 0 means the journal is structurally complete and the existing manifest agrees with the observed files. Exit code 2 means incomplete evidence, a mismatch, an unreadable object, or a blocked root. The report is JSON on stdout; redirect it only to a separate operator-selected location, never into the evidence directory being inspected.

## Classifications

- `MISSING_MANIFEST`: no manifest exists. This is expected after SIGKILL during or before final manifest publication; it is not repaired.
- `MANIFEST_VALID`: every manifest-listed non-manifest file exists and its observed size and SHA-256 match, with no unexpected regular files.
- `MANIFEST_MISMATCH`: missing/extra files, duplicate or unsafe entries, invalid integrity fields, or size/hash mismatches.
- `JOURNAL_INCOMPLETE`: malformed/truncated journal lines, a trial start without a matching finish, duplicate events, orphan finish events, or missing stdout/stderr files referenced by events.
- `INCOMPLETE_EVIDENCE`: manifest or journal is incomplete/mismatched, but all observed files could be read.
- `BLOCKED`: root is unsafe/unavailable, or an evidence object cannot safely be inspected.
- `INVENTORY_INTEGRITY_OK`: existing manifest and journal are internally consistent with the read-only file inventory. This is not a qualification PASS and does not prove provenance or power-loss durability.

A valid hash only proves that the bytes read now match the bytes declared by the existing manifest. A missing manifest is never treated as permission to synthesize one. The manifest itself is hashed and listed in the report, but cannot be self-verified against its own `files` array; artifact transport digest or a separately retained trusted digest is required for that question.

## Required test coverage

`tests/test_read_only_evidence_inventory.py` covers a real child process killed by SIGKILL after its durable `trial_started` journal event and partial stdout are written, plus manifest success, missing/extra entries, hash mismatch, truncated journal tail, symlink refusal, and byte/metadata preservation. All fixtures are synthetic and disposable.
