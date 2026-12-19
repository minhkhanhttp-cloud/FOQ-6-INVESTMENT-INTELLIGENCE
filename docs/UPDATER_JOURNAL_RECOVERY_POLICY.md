# Updater Journal Recovery Policy v0.1

## Scope

This policy defines read-only classification for the updater journal and its same-directory `.pending` files after an interrupted write. It does not implement recovery, activation, rollback, cleanup, or an updater.

The caller must hold the shared updater lifecycle lease while inspecting state. Without the lease, another process could create, replace, or remove evidence during the inspection.

## Classification

| Journal target | Pending evidence | Result | Required behavior |
|---|---|---|---|
| Valid | None | `READY` | Journal may be used as current state after lease ownership is confirmed. |
| Missing | None | `JOURNAL_MISSING` | Do not infer transaction state or create a non-initial state. |
| Invalid/corrupt | None | `JOURNAL_INVALID` | Block; preserve the target for operator review. |
| Valid or missing or invalid | One or more pending files | `PENDING_RECOVERY_REQUIRED` | Block; inspect all evidence explicitly. |
| Parent directory missing | N/A | `JOURNAL_DIRECTORY_MISSING` | Do not create directories or journals during inspection. |
| Path includes symlink/junction/reparse point | N/A | Exception / blocked | Do not follow or modify the path. |

A pending file may itself be complete, schema-valid, and checksum-valid. That does **not** make it authoritative. The inspection API always returns `selected_candidate: null`. No timestamp, filename, sequence number, or checksum alone is sufficient to promote a pending file.

## Evidence preservation

- Inspection is read-only. It does not rename, truncate, replace, delete, or write any file.
- Both the target journal and every matching pending file remain available for manual review.
- A malformed pending file is still evidence and is reported as invalid; it is not deleted.
- If both target and pending files exist, the result remains `PENDING_RECOVERY_REQUIRED`, even if the target is valid.
- If the target is corrupt and a pending file is valid, the result remains `PENDING_RECOVERY_REQUIRED`; the valid pending file is not auto-promoted.
- The database, SQLite WAL/SHM/journal sidecars, backups, rollback directories, and other recovery artifacts are outside this journal procedure and must remain untouched.

## Future explicit recovery gate

Any future recovery implementation must be a separate reviewed operation and must:

1. Acquire the same OS-backed lifecycle lease for the entire inspection and recovery operation.
2. Inventory the journal target and all pending files, recording path, size, hash, schema result, checksum result, and timestamps without changing source evidence.
3. Reconcile journal identity and sequence with the actual active-version pointer and immutable package manifest.
4. Require a deterministic, independently verifiable reason to select a generation; never choose solely by newest timestamp or highest sequence.
5. Publish a recovered journal to a new destination and independently verify it before any state transition is allowed.
6. Preserve all original evidence; no automatic deletion or overwrite is permitted in this phase.
7. Return `BLOCKED` if evidence is incomplete, contradictory, unsupported, or cannot be independently verified.

## Validation boundary

Automated tests simulate process-level interruption, truncated writes, failed flush, failed replace, and post-replace verification failure. They do not prove physical power-loss durability on NTFS. Windows/filesystem power-interruption qualification remains a release gate.


## Enforced lease boundary (2026-12-19)

The journal persistence and read-only inspection APIs require both the configured `data_directory` and the live `RuntimeProcessLock` object acquired for that exact canonical directory. Calls with a missing, released, or mismatched lease fail closed before inspecting or changing journal evidence. A persistent lock file or PID text cannot satisfy this contract.

This is API-boundary enforcement, not a complete updater transaction. A future updater coordinator must acquire one lease and retain the same object continuously across journal inspection, preflight, backup/staging verification, activation, health check, and commit/rollback. No updater or long-lived Runtime Host exists yet, and this change does not create one.
