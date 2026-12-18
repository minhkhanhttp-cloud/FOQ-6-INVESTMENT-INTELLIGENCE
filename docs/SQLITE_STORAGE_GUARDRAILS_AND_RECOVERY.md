# SQLite Storage Guardrails and Recovery (Draft v0.1)

## Scope and safety boundary

This is a local, single-user SQLite utility. It accepts normalized records supplied by the caller; it does not connect to SSI, Vietstock, FastConnect, or any other provider. Provider-data persistence remains disabled until exact rights to store and retain the relevant fields are approved. Synthetic fixtures are the only CI data.

## Storage controls

- Default database budget: 256 MiB; configurable by constructing `StoragePolicy`.
- Default free-space reserve: 512 MiB; writes are blocked if the reserve would be breached.
- Warning at 80% and critical at 95% of the configured database budget.
- A write is rejected before the transaction if its estimated incoming size would exceed the budget.
- No automatic pruning, overwrite of historical observations, or silent deletion is permitted.
- The status report exposes database size, budget ratio, free disk, and write eligibility.

The transaction checks SQLite page allocation before commit, in addition to estimating incoming bytes. SQLite page allocation and filesystem behavior still vary; the free-space reserve is deliberately conservative. No implementation can promise protection against a physical disk failure or a filesystem that violates SQLite's durability assumptions.

## Query design

Observations are indexed by `(ticker, trading_date, metric)`. The public query requires a ticker and inclusive start/end dates, orders deterministically, and caps result count. This prevents accidental whole-market scans and unbounded result materialization in normal use.

## Backup and restore

- Backups use SQLite's online backup API, write to a temporary file, run `PRAGMA integrity_check`, then atomically replace the destination.
- Restore validates the backup before copying to a temporary target, validates the restored database, enforces the configured database-size limit, and atomically installs it.
- Restore never overwrites the source backup. A failed restore leaves an existing destination database untouched.
- Backup and restore check destination free space before creating temporary files; the configured free-space reserve remains protected.
- Existing databases receive a full integrity check when the store opens. A corrupt or oversized database is rejected; the application does not silently recreate, repair, or delete it.
- A subprocess crash test terminates a writer during an uncommitted transaction, then reopens the database and verifies SQLite journal recovery and integrity.
- A failed backup must not replace a previously existing backup file.
- Keep backups on a separate physical drive or an encrypted user-controlled backup location where practical. This module does not upload backups or manage encryption keys.
- A successful integrity check proves SQLite structural consistency, not that a backup is current or that every business-level record is correct. Periodically perform a restore drill and compare expected row counts/checksums.

## Commands and tests

The module is exercised by `tests/test_storage.py` and `tests/test_local_preflight.py`. Tests use temporary directories and synthetic records only, including abrupt process termination mid-transaction, corrupt-database detection, and preservation of prior backup/restore destinations. The benchmark now uses the same observation schema and indexed query path as the store; it reports database bytes per row, insertion throughput, query latency, and whether SQLite selects the intended ticker/date index. Run `python scripts/benchmark_local_storage.py --rows 25000 --batch-size 500` locally for a larger synthetic sample.

## Not yet approved

No live provider data, raw response bodies, account identifiers, credentials, or personal portfolio records may be written by this utility as part of automated ingestion. No automatic retention deletion or background backup scheduler is included.

## Windows bootstrap (Draft)

Run from PowerShell at the repository root:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_windows.ps1
```

The script requires CPython 3.12 and installs only `requirements.txt` into a repository-local `.venv`. It runs the machine preflight and offline regression suite. Its default data directory is under the current user's `LOCALAPPDATA\FOQ-6\data`. It does not download market history, connect to a provider, create a Windows service, or package an executable. A true desktop launcher remains out of scope until the FOQ-6 runtime has a stable user-facing CLI entry point.


## Startup preflight and recovery boundary

The Windows setup preflight checks the configured database file, if present, with `PRAGMA integrity_check`. It never attempts automatic repair. A failed check stops setup and reports the database path so the user can preserve the damaged file and recover from a verified backup. Store initialization applies the same fail-closed behavior. A recovery operation must be an explicit user action with a separate backup source and destination.


## Offline command-line entry point

After running the Windows setup script, use the PowerShell launcher from the repository root:

```powershell
.\scripts\run_foq6.ps1 doctor
.\scripts\run_foq6.ps1 storage status
.\scripts\run_foq6.ps1 storage check
.\scripts\run_foq6.ps1 storage backup --destination "D:\FOQ-6-Backups\foq6.sqlite3"
.\scripts\run_foq6.ps1 storage restore --source "D:\FOQ-6-Backups\foq6.sqlite3" --destination "$env:LOCALAPPDATA\FOQ-6\data\restored.sqlite3"
```

The CLI is an offline maintenance utility, not yet the full FOQ-6 investment-analysis application or a GUI. `doctor`, `status`, and `check` do not download data. A missing database is not silently created by `status` or `backup`. Backup and restore require explicit paths; restore is an explicit destructive replacement of the destination path, so the user must select a separate destination and retain the source backup.


## Safe Windows pre-upgrade procedure (Draft)

Before replacing or updating the FOQ-6 repository files, run the pre-upgrade guard from the repository root and choose a new backup filename that does not already exist:

```powershell
.\\scripts\\prepare_upgrade_windows.ps1 -BackupPath "E:\\FOQ-6-Backups\\foq6-before-upgrade-2026-12-18.sqlite3"
```

The script:

1. Refuses a backup path that already exists; it never overwrites an earlier backup.
2. Runs the local runtime/database health check.
3. If a database exists, runs SQLite integrity verification, creates a separate backup, and verifies the backup independently.
4. Stops on any failed check and leaves the live database untouched.
5. If no database exists, reports that no backup was needed and does not create one. The runtime health check may create the configured data directory, but it does not create or modify a database or backup file.

Only proceed with replacing application files after the script exits successfully and the backup is retained. This is a pre-upgrade safeguard, not an automatic updater: it does not run Git, download packages, replace code, migrate a database, delete files, or change provider-data permissions. After an application update, rerun the Windows setup script and the offline tests. Do not point restore at the live database unless performing a deliberate, separately reviewed recovery operation.

The current Windows setup uses pip to install the small declared runtime dependencies into the local virtual environment; it may contact the configured Python package index. It does not download market history or connect to a market-data provider. A fully offline installer and a packaged EXE are not part of this phase.
