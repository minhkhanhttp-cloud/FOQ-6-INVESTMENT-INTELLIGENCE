# FOQ-6 Windows local operations (Draft)

This guide covers the lightweight single-user Windows runtime. It is an operational guide for the current CLI utility, not a claim that the complete FOQ-6 investment-analysis application, GUI, or EXE is finished.

## What is installed where

- Repository and scripts: the folder where this Git repository is checked out.
- Python environment: `.venv\` inside the repository; it contains Python packages, not the user's FOQ-6 database.
- Default application data: `%LOCALAPPDATA%\FOQ-6\data\foq6.sqlite3`.
- Backups: a separate path explicitly chosen by the user. Prefer a location outside both the repository and the live data directory (for example, a dedicated backup folder on another drive).

The setup script may contact the configured Python package index through `pip` to install the small declared dependencies. After setup, the documented maintenance CLI and its tests run locally. Setup does not fetch market history or connect to SSI, Vietstock, VNDirect, or another market-data provider.

## First installation

From the repository root, open PowerShell and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_windows.ps1
.\scripts\run_foq6.ps1 doctor
.\scripts\run_foq6.ps1 storage status
```

The setup expects CPython 3.12 and the Windows Python Launcher (`py.exe`). It creates a local virtual environment if needed, installs `requirements.txt`, runs the test suite and performs a local preflight. It does not create market-data records.

## Before updating application files

1. Close any running FOQ-6 CLI process.
2. Run `scripts\prepare_upgrade_windows.ps1` with a new backup path that does not already exist.
3. Confirm the script reports successful health and database integrity checks and independently verifies the backup.
4. Retain the backup. Do not store the only backup beside the live database or inside the repository being replaced.
5. Only then update or replace repository files.
6. Run `scripts\setup_windows.ps1`, then `doctor`, `storage status`, and the offline test suite.

Example:

```powershell
.\scripts\prepare_upgrade_windows.ps1 -BackupPath "E:\FOQ-6-Backups\foq6-before-upgrade-2026-12-18.sqlite3"
```

The guard refuses an existing backup destination. It does not overwrite the live database, run Git, replace code, migrate schemas, delete files, or download market data. A successful backup is a prerequisite for proceeding, not a guarantee that a future application version is compatible with the old database.

## Recovery principles

- Preserve the original backup as read-only evidence; make a separate working copy before any recovery experiment.
- Use `storage check` to verify a candidate database before relying on it.
- Restore only to an explicitly selected separate destination first. Do not point restore at the live database as a routine test.
- Compare the recovered copy and verify its integrity before considering any manual replacement of live data.
- If integrity checks fail, stop. Do not delete, overwrite, or automatically repair the damaged database.

## Removing the local runtime

There is currently no automated uninstaller. Removing the repository folder removes the checked-out code and its local `.venv`, but it does not remove the default data directory under `%LOCALAPPDATA%\FOQ-6\data` or backups stored elsewhere. Preserve or separately back up the data before removing code. Do not manually delete the data directory unless you have independently confirmed it is no longer needed.

## Current boundaries

- This is a single-user local maintenance CLI, not the complete FOQ-6 analysis application.
- No GUI or packaged EXE is provided by this phase.
- No background service, Docker container, remote server, or cloud database is required.
- No provider adapter is enabled; SSI remains blocked pending provider-access, terms, and data-retention qualification.
- Passing CI proves the tested code paths on GitHub-hosted runners, not successful installation on the user's own PC. The first local installation still needs a real-machine smoke test.
