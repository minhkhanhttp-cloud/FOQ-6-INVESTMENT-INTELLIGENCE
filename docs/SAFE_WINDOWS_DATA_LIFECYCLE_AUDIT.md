# Windows data-lifecycle safety audit (Draft)

## Safety invariants

1. The repository, Python virtual environment, live database, and backups are separate locations.
2. Missing database and invalid database are different states. An existing zero-byte or corrupt file is never treated as a clean first install.
3. Backup and restore publish to a new destination only. Existing files are never replaced by these operations.
4. A failed check or recovery operation stops the workflow. It does not repair, truncate, delete, or silently replace the source.
5. The original backup is retained; recovery experiments use a separate new destination.
6. No upgrade script changes application code or database schema automatically.
7. Backup-path validation resolves existing symlink/junction components before comparing protected roots.

## Installation

- Use CPython 3.12 and the Windows Python Launcher.
- Setup creates or reuses the repository-local `.venv`; persistent data remains under `%LOCALAPPDATA%\FOQ-6\data`.
- Setup may contact the configured Python package index through pip. It does not download market data or connect to a broker/provider.
- Run `doctor` and the offline regression tests after setup.
- A real-machine first-install smoke test is still required; GitHub-hosted Windows CI is not proof of success on every personal PC.

## Before replacing application files

1. Close FOQ-6 processes.
2. Run `scripts\prepare_upgrade_windows.ps1` with a unique backup filename on a separate location.
3. The guard uses Python `realpath` to resolve existing symlink/junction components in the repository, data directory, and backup path. Lexical `GetFullPath` alone is insufficient.
4. Confirm health checks and the independent backup integrity check pass.
5. Keep the verified backup outside the repository and live data directory.
6. Only then replace application files.
7. Re-run setup, doctor, storage status/check, and offline tests.

## Backup and restore rules

- A backup destination inside the repository/live data directory is refused, including when an existing parent directory is reached through a symlink or Windows junction.
- A destination that already exists is also refused, even if it is empty.
- Canonical path checking resolves existing path components and supports a not-yet-created final backup filename. It is a conservative preflight, not a defense against a malicious process concurrently replacing a parent directory after validation.
- A restore source must pass both SQLite integrity and FOQ-6 schema checks. A restore destination that already exists is refused. Restore to a new path, verify it, and only then decide whether a separate manual replacement is appropriate.
- Publication uses a same-directory atomic hard link from a verified temporary file. If the filesystem does not support this operation, the command fails safely; it does not fall back to an overwrite-capable rename.
- Every temporary file is cleaned up on normal failure paths. A process/power failure can leave a hidden temporary file; it is not automatically deleted because it may be useful for diagnosis.

## Schema-version gate

- New databases are stamped with SQLite `PRAGMA user_version = 1` at first creation.
- Existing unversioned databases (`user_version = 0`) are accepted only when the required FOQ-6 observations table and columns are present. They remain unversioned; startup does not silently migrate them.
- Version 1 is the current supported schema. Unknown future versions and incomplete schemas fail closed before normal use, backup, or restore publication.
- Schema compatibility is not a migration: no columns are added, removed, renamed, or rewritten by the version gate.
- A future schema change requires a separately reviewed migration plan, explicit backup/rollback procedure, and old/new database regression tests.

## Invalid database handling

- Missing file: `NOT_INITIALIZED`.
- Existing zero-byte file: failed preflight/doctor integrity check, `INVALID_DATABASE` in storage status, and `INVALID_EMPTY_FILE` in storage check.
- Existing corrupt SQLite file: integrity check fails and the source bytes are preserved.
- A structurally valid SQLite file that lacks the required FOQ-6 `observations` table/columns is rejected before startup initialization, backup, or restore publication.
- No path treats a zero-byte file as permission to initialize a fresh database over it.

## Recovery temporary-file audit (read-only)

- Backup staging files use a hidden same-directory name ending in `.tmp`; restore staging files end in `.restore`.
- A process crash or power loss can leave a staging file behind even though normal exception handling removes temporary files.
- The recovery audit reports only old files matching the application's private temporary-file naming pattern. The default review age is one hour.
- Reports are explicitly marked `REVIEW_ONLY`. A matching name and age do not prove that a file is abandoned; an operator must first confirm no FOQ-6 process is active.
- The audit never opens file contents, deletes, renames, truncates, or modifies candidates. Symlinks and unrelated files are excluded.
- Automatic cleanup is intentionally out of scope until process-liveness and ownership checks can be proven safe on supported Windows versions.

## File-lock verification status

- The OS-backed runtime lease is a cooperative application-process guard, not a universal SQLite connection detector. SQLite's transaction locks do not reveal an idle connection that is not holding a transaction.
- The CLI restore and pre-upgrade backup-preparation paths acquire the lease. The long-lived application host and every other writer still need to acquire and retain the same lease before the guard can prove that FOQ-6 is stopped.
- Windows CI and synthetic symlink tests do not replace a real-machine test with an actual NTFS junction.


## Runtime process lock (advisory lease)

- `foq6.process_lock.RuntimeProcessLock` uses an operating-system-held nonblocking exclusive lock: a one-byte Windows `msvcrt.locking` lock or POSIX `flock`.
- The persistent `.foq6.runtime.lock` file is not itself evidence of a running process. OS lock ownership is authoritative; stale PID text is diagnostic only and is never used to break a lock.
- The OS releases the lock when the owning process exits or crashes. The lock file is intentionally not deleted.
- `storage assert-runtime-stopped` attempts to acquire and immediately release the lease. It returns `BLOCKED` if another process currently holds it. The Windows pre-upgrade script uses this check for an uninitialized installation (no database to back up); initialized installations use `storage prepare-upgrade`, which holds the lease through path validation, health checks, backup creation, and independent backup verification.
- `storage restore` holds the same lease for the complete restore operation and returns `BLOCKED` without publishing a destination when another FOQ-6 process owns the lease.
- **Integration requirement:** every long-lived FOQ-6 application/runtime entry point must acquire this lease once and retain it for the entire runtime lifetime. This repository currently exposes the lock primitive and pre-upgrade check; until the actual long-lived application host is wired to acquire it, an AVAILABLE result is not proof that every possible SQLite client has exited.
- A check-then-upgrade race remains if a new runtime can start after the preflight releases the lease. The future updater must hold a maintenance lease across the entire replacement operation or disable runtime launch during the update. The current prepare script only creates and verifies a backup; it does not perform application replacement.
- SQLite connections from external tools that do not participate in this lease are not detected. SQLite busy/locking behavior remains a separate last line of defense, not a substitute for the application lease.
- The lease tests cover contention between processes, release on process exit, idempotent acquisition, the distinction between stale lock-file presence and an OS-held lock, and release after successful or failed maintenance operations. Windows CI is required to validate the Windows implementation.
