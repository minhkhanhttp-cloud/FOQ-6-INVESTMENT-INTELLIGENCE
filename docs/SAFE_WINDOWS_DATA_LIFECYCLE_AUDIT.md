# Windows data-lifecycle safety audit (Draft)

## Safety invariants

1. The repository, Python virtual environment, live database, and backups are separate locations.
2. Missing database and invalid database are different states. An existing zero-byte or corrupt file is never treated as a clean first install.
3. Backup and restore publish to a new destination only. Existing files are never replaced by these operations.
4. A failed check or recovery operation stops the workflow. It does not repair, truncate, delete, or silently replace the source.
5. The original backup is retained; recovery experiments use a separate new destination.
6. No upgrade script changes application code or database schema automatically.

## Installation

- Use CPython 3.12 and the Windows Python Launcher.
- Setup creates or reuses the repository-local `.venv`; persistent data remains under `%LOCALAPPDATA%\FOQ-6\data`.
- Setup may contact the configured Python package index through pip. It does not download market data or connect to a broker/provider.
- Run `doctor` and the offline regression tests after setup.
- A real-machine first-install smoke test is still required; GitHub-hosted Windows CI is not proof of success on every personal PC.

## Before replacing application files

1. Close FOQ-6 processes.
2. Run `scripts\prepare_upgrade_windows.ps1` with a unique backup filename on a separate location. The guard rejects backup destinations inside the repository or live data directory.
3. Confirm health checks and the independent backup integrity check pass.
4. Keep the verified backup outside the repository and live data directory.
5. Only then replace application files.
6. Re-run setup, doctor, storage status/check, and offline tests.

## Backup and restore rules

- A backup destination inside the repository/live data directory is refused. A destination that already exists is also refused, even if it is empty.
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

## Removal and migration

- Removing the repository folder removes code and its local virtual environment, not data under `%LOCALAPPDATA%` or backups elsewhere.
- There is no automatic uninstaller or automatic data deletion.
- For migration to another PC, copy a verified backup to a new destination on the target PC, run integrity check there, and preserve the source backup until the recovered copy is confirmed.

## Verification status

The Windows CI suite exercises the setup/launcher, pre-upgrade guard, synthetic backup/restore, crash recovery, zero-byte database refusal, and destination-preservation cases. Passing CI covers those test paths only. It does not establish compatibility with every disk format, antivirus policy, filesystem permission model, or the user's personal Windows configuration.


## Recovery temporary-file audit (read-only)

- Backup staging files use a hidden same-directory name ending in `.tmp`; restore staging files end in `.restore`.
- A process crash or power loss can leave a staging file behind even though normal exception handling removes temporary files.
- The recovery audit reports only old files matching the application's private temporary-file naming pattern. The default review age is one hour.
- Reports are explicitly marked `REVIEW_ONLY`. A matching name and age do not prove that a file is abandoned; an operator must first confirm no FOQ-6 process is active.
- The audit never opens file contents, deletes, renames, truncates, or modifies candidates. Symlinks and unrelated files are excluded.
- Run `python -m foq6 storage audit-recovery-temp --directory ` followed by the data directory path to display candidates. The command returns `REVIEW_ONLY` and `automatic_cleanup: false`; it never changes candidate files.
- Automatic cleanup is intentionally out of scope until process-liveness and ownership checks can be proven safe on supported Windows versions.
