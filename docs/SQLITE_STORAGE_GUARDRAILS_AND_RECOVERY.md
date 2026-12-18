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

The post-write file-size check is a second guard. SQLite page allocation means exact projected growth cannot be guaranteed from serialized row size alone; keep a safety margin and monitor the actual database size.

## Query design

Observations are indexed by `(ticker, trading_date, metric)`. The public query requires a ticker and inclusive start/end dates, orders deterministically, and caps result count. This prevents accidental whole-market scans and unbounded result materialization in normal use.

## Backup and restore

- Backups use SQLite's online backup API, write to a temporary file, run `PRAGMA integrity_check`, then atomically replace the destination.
- Restore validates the backup before copying to a temporary target, validates the restored database, enforces the configured database-size limit, and atomically installs it.
- Restore never overwrites the source backup.
- Keep backups on a separate physical drive or an encrypted user-controlled backup location where practical. This module does not upload backups or manage encryption keys.
- A successful integrity check proves SQLite structural consistency, not that a backup is current or that every business-level record is correct. Periodically perform a restore drill and compare expected row counts/checksums.

## Commands and tests

The module is exercised by `tests/test_storage.py`. It uses temporary directories and synthetic records only. Before production use, add Windows-specific restore drills and measure backup/restore duration on the target PC.

## Not yet approved

No live provider data, raw response bodies, account identifiers, credentials, or personal portfolio records may be written by this utility as part of automated ingestion. No automatic retention deletion or background backup scheduler is included.

## Windows bootstrap (Draft)

Run from PowerShell at the repository root:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_windows.ps1
```

The script requires CPython 3.12 and installs only `requirements.txt` into a repository-local `.venv`. It runs the machine preflight and offline regression suite. Its default data directory is under the current user's `LOCALAPPDATA\FOQ-6\data`. It does not download market history, connect to a provider, create a Windows service, or package an executable. A true desktop launcher remains out of scope until the FOQ-6 runtime has a stable user-facing CLI entry point.
