# Windows Safe Updater Lifecycle Contract (Draft v0.1)

## Status and scope

This document defines a safety contract for a future Windows application updater. It is a design specification only: it does not implement an updater, replace application files, or claim that the current launcher prevents runtime/update races.

The current repository has an OS-backed lifecycle lock used by selected maintenance commands. A long-lived application host is not yet wired to hold that lock for its full lifetime. The current `prepare_upgrade_windows.ps1` command prepares and verifies a database backup only; it does not install or replace application files.

## Non-negotiable invariants

1. **User data is outside the application deployment tree.** The database, WAL/SHM/journal files, user configuration, logs, and backups must never be part of an application-version directory swap.
2. **One cooperative lifecycle lease governs runtime and maintenance.** The runtime holds the OS-backed lease for its entire lifetime. An updater obtains the same lease before inspecting or changing deployment state and holds it until the new version is either committed or rolled back.
3. **No check-then-act gap.** A preflight result is not authorization to update later. Lock ownership must span the entire critical section, including staging activation and rollback.
4. **Stage before switch.** Download/extract/install into a fresh versioned staging directory, never over the active directory.
5. **Verify before activation.** Verify the package manifest, expected version, file inventory, hashes/signature policy, and required entry points before changing the active pointer.
6. **Preserve rollback material.** Keep the previous known-good version until the new version passes a bounded health check. Never overwrite the only known-good copy.
7. **Unknown state fails closed.** An absent, malformed, contradictory, or unsupported transaction journal means `BLOCKED`; do not guess, auto-repair destructively, or delete unknown files.
8. **Never auto-delete recovery artifacts.** Keep lock files, transaction journals, staging directories, rollback directories, SQLite sidecars, and unrecognized temporary files until their ownership and transaction state are proven.
9. **No success claim before verification.** A successful directory rename alone is not a successful upgrade; health check and journal commit must complete.

## Directory layout proposal

Keep deployment and user data on separately governed paths:

- Application root: `%LOCALAPPDATA%\\Programs\\FOQ-6\\`
- Version directories: `versions\\<version>-<build-id>\\`
- Staging: `staging\\<transaction-id>\\`
- Active-version pointer/manifest: `active.json` (or a platform-appropriate atomic pointer)
- Transaction journal: `transactions\\<transaction-id>.json`
- User data: `%LOCALAPPDATA%\\FOQ-6\\data\\`
- Backups: user-selected external destination, validated by the existing canonical-path guard

The actual paths and pointer mechanism must be validated on supported Windows filesystems before implementation. Do not assume directory replacement is atomic across volumes or that an open executable can be replaced.

## Required transaction state machine

Only these forward transitions are valid:

`IDLE -> LEASED -> PREFLIGHT_OK -> BACKUP_VERIFIED -> STAGED -> STAGE_VERIFIED -> SWITCH_PENDING -> SWITCHED -> HEALTHCHECK_OK -> COMMITTED`

Failure handling:

- Before `SWITCH_PENDING`: abort without changing the active version; retain or quarantine staging material for explicit recovery.
- From `SWITCH_PENDING` through `SWITCHED`: on restart, reconcile the journal and actual active pointer under the lifecycle lease. If they disagree, return `BLOCKED`.
- After `SWITCHED` but before `HEALTHCHECK_OK`: restore the previous active pointer/version under the same lease, verify it, then record `ROLLED_BACK`.
- If rollback cannot be verified: retain both versions and journal; return `BLOCKED` and require operator action.
- Only after `COMMITTED` may old versions become eligible for a separate, explicit retention cleanup. Cleanup is not part of the critical upgrade transaction.

Every journal record should include schema version, transaction ID, source and target versions, previous and candidate active paths, timestamps, last completed state, expected hashes, and a checksum or integrity mechanism. Journal writes must use write-to-new-temp, flush, and atomic replace where supported; never silently accept truncated JSON.

## Runtime and updater lease protocol

### Runtime

- The actual long-lived host must acquire the shared OS lease before opening the user database or starting background workers.
- It must retain the lease until all writers and background tasks are stopped and database connections are closed.
- If lease acquisition fails, runtime startup returns a clear `BLOCKED / MAINTENANCE_OR_RUNTIME_ACTIVE` result and does not continue in a reduced, unprotected mode.
- The lock file's existence or PID text is not proof of ownership; the OS lock is authoritative. Never delete the lock file as a way to unlock it.

### Updater

- Acquire the same lease before reading transaction state, running preflight, or changing deployment files.
- Keep it continuously through backup verification, staging verification, switch, health check, commit or rollback.
- If the updater must launch a helper process, the lease ownership protocol must be explicit and tested; do not release and reacquire between helper steps.
- Do not implement this by wrapping every CLI command in the lock: maintenance commands already acquire it, and blanket wrapping would create self-deadlock. Introduce a dedicated runtime-host/updater boundary.

## Backup and data safety requirements

- Use the existing canonical destination checks to reject destinations equal to the live database, inside the repository/application tree, or inside the live data directory.
- Verify live database health before backup and independently verify backup integrity and schema after creation.
- Preserve committed WAL content; use SQLite's supported backup mechanism rather than copying only the main database file.
- Do not move, rename, replace, or delete the live database as part of an application update.
- Restore is a separate explicit operation and must keep its lifecycle lease for the complete restore publication.

## Windows-specific implementation gates

Before implementation, prove on Windows 10/11 and supported filesystem(s):

- Lock contention and process-exit release across independent processes.
- Runtime cannot start while updater owns the lease; updater cannot start while runtime owns it.
- Active-version pointer or directory switch behavior on same-volume paths.
- Behavior when executable/DLL files are open or antivirus/indexing holds handles.
- Crash/power-loss behavior at every state transition, including journal flush and rename boundaries.
- ACLs prevent untrusted users/processes from writing into version, staging, journal, or active-pointer locations.
- Paths containing spaces, Unicode, long paths, junctions, and reparse points are handled safely.
- Disk-full and permission-denied failures leave the prior active version usable.

## Minimum test matrix

| Scenario | Required result |
|---|---|
| Runtime owns lease; updater starts | `BLOCKED`; no deployment or data mutation |
| Updater owns lease; runtime starts | `BLOCKED`; no database open or worker start |
| Package hash/signature mismatch | Abort before switch; active version unchanged |
| Insufficient disk space | Abort before switch; active version unchanged |
| Crash during staging | On restart, preserve journal/staging; old active version remains |
| Crash immediately before switch | Reconcile to old active version; no destructive cleanup |
| Crash immediately after switch | Journal-guided health check or rollback under lease |
| New version health check fails | Restore old active version and verify it |
| Rollback verification fails | `BLOCKED`; retain both versions and all evidence |
| Journal missing/corrupt/unknown schema | `BLOCKED`; do not infer or delete |
| User DB has committed WAL pages | Backup contains committed data; live DB and sidecars remain intact |
| Any update failure | User data bytes/schema remain unchanged |
| Re-run after `COMMITTED` | Idempotent; no duplicate switch or accidental cleanup |

## Implementation sequencing

1. Keep the current process lock primitive and maintenance commands as-is until the host boundary is designed.
2. Add a dedicated runtime-host abstraction that acquires the lease once and owns it for the full runtime lifecycle.
3. Add journal schema, pure state-transition validator, atomic journal persistence, and read-only recovery inventory. Keep pending-file promotion and destructive recovery out of scope until independently reviewed.
4. Add staging/package verification independently of activation.
5. Add Windows-only switch/rollback adapter behind an explicit feature gate.
6. Add crash-injection tests at every journal and filesystem boundary.
7. Only then build the installer/updater UI and enable production update execution.

## Current acceptance status

- **Implemented:** OS-backed lock primitive; lease used by selected maintenance operations; backup preparation and restore hold the lease for their own operation; journal v0.1 schema and transition validator; checksum-protected atomic journal publication; read-only recovery inventory; fail-closed handling of orphaned pending files; reparse-point checks for journal and lock paths; Windows CI process-crash and recovery tests.
- **Not implemented:** full-lifetime runtime-host lease; updater lease spanning app replacement; staging/switch/rollback; health-check-driven activation; explicit recovery/promotion operation; physical power-loss qualification on supported Windows filesystems.
- **Release gate:** do not advertise unattended safe upgrades or enable application replacement until the runtime-host/updater lease integration, staging/switch/rollback, explicit recovery design, and every Windows/filesystem qualification gate above passes.
