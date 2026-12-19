# Runtime Host Lifecycle Lease Design

## Status

Design only. The current repository has a reusable OS-backed RuntimeProcessLock and one-shot CLI maintenance commands. It does not yet have a long-lived desktop/service host to integrate. Do not create a fake host entry point merely to exercise the lock.

## Required ownership model

The long-lived runtime process owns exactly one RuntimeProcessLock from before opening the user database until after every database connection and background worker has stopped.

The same OS-backed lock path is used by:
- the long-lived runtime host;
- updater/installer critical sections;
- restore and maintenance operations that can mutate persistent data.

The lock file's existence and PID text are diagnostic only. The OS-held lock is authoritative. Never delete the lock file to release ownership.

## Startup sequence

1. Resolve the configured data directory to its canonical path and validate protected path/reparse-point policy.
2. Acquire the OS-backed lifecycle lease non-blockingly.
3. If acquisition fails, return BLOCKED / RUNTIME_OR_MAINTENANCE_ACTIVE. Do not open SQLite, initialize a missing database, start background workers, or continue in an unprotected mode.
4. Only after lease acquisition, validate database existence, integrity, and schema version.
5. Open the database and initialize the worker/task supervisor.
6. Keep the lease object owned by the host object; do not acquire/release it around individual commands.

## Shutdown sequence

1. Stop accepting new work and new scheduled jobs.
2. Signal all background workers to stop.
3. Wait for every worker and child task to terminate; do not release the lease while any writer can still run.
4. Commit/rollback active transactions and close every SQLite connection.
5. Flush application-owned state and finish shutdown diagnostics.
6. Release the lifecycle lease last.

A try/finally block and context manager should provide normal exception cleanup. OS process-exit lock release is the crash fallback; atexit handlers are not the safety boundary.

## Subprocess policy

- Prefer in-process workers or managed threads/tasks under the host supervisor.
- If child processes are used, the parent host retains the lease until every child has exited.
- Do not allow a child to outlive the host while it can write to FOQ-6 data.
- Do not rely on inherited lock handles as a portable ownership-transfer protocol.
- An updater helper must use an explicit, tested lease handoff protocol or execute under the parent-owned critical section; never release and reacquire between preflight and file replacement.

## Updater interaction

- The updater must acquire the same lease before inspecting journal state or deployment files and hold it through stage verification, switch, health check, commit, or rollback.
- Runtime startup must fail while the updater owns the lease.
- The existing storage prepare-upgrade command only holds the lease while creating and verifying a database backup. It releases the lease when the CLI exits and does not authorize subsequent application-file replacement.
- A separate updater transaction must reacquire and retain the lease across the complete replacement operation; a backup preflight followed by a later installer run has a check-then-act gap.

## Error and recovery semantics

- Lock contention: BLOCKED, no database open, no writes.
- Unsafe lock path (symlink/junction/reparse point or non-regular file): BLOCKED, no lock metadata write.
- Database invalid/unsupported: release the lease after recording a non-mutating diagnostic; do not repair or initialize over it.
- Shutdown timeout with live worker: retain the lease and report BLOCKED / WORKERS_STILL_ACTIVE; do not permit updater handoff.
- Unknown journal or pending evidence: BLOCKED; preserve all journal and filesystem artifacts.

## Acceptance tests before enabling a real host

1. Runtime acquires the lease before the first SQLite connection is opened.
2. A second runtime process is blocked and does not initialize or modify the database.
3. Updater/restore cannot acquire the lease while runtime is active.
4. Runtime cannot start while updater owns the lease.
5. Exceptions during startup release the lease only after any opened connection is closed.
6. Shutdown waits for background writers and closes connections before lease release.
7. A worker that fails to stop prevents lease release and updater handoff.
8. Process termination releases the OS lock; the persistent lock file remains.
9. Stale PID text does not block a new owner when the OS lock is free.
10. Symlink/junction/reparse-point lock paths are rejected before writing lock metadata.
11. Windows 10/11 and supported filesystems pass independent-process contention tests.
12. Real-machine tests validate the actual desktop/service entry point, not only the CLI.

## Implementation boundary

Do not wire this into foq6.__main__ or wrap every CLI command: those are short-lived maintenance utilities and some already acquire the lease themselves. Implement the host integration only when the actual long-lived GUI/service entry point and its worker/database lifecycle are present. The host must own one lease across the full lifecycle.


## Filesystem trust boundary and residual race

The lock-path checks reject an already-present symlink/reparse point, hard link, or non-regular file, and compare the opened handle identity with the path observed before and after opening. This prevents the ordinary unsafe-path cases covered by the automated tests and ensures no lock metadata is written when the post-open identity check fails.

This is not a complete defense against a hostile process that can concurrently replace directory entries in the data directory after validation. The portable Python open/check sequence does not provide a Windows native CreateFile handle opened with FILE_FLAG_OPEN_REPARSE_POINT plus an atomic directory-entry protection protocol. Therefore:

- The configured data directory and its parent chain must be owned by, or writable only to, the trusted FOQ-6 user/service identity and administrators.
- Do not place the runtime lock in a shared, user-writable, synchronized, or network location unless that filesystem and its locking semantics have been separately qualified.
- A path identity check is a defense-in-depth check, not a substitute for directory ACLs.
- Windows qualification must include a concurrent path-replacement test under the intended ACL model. If the threat model includes an untrusted process with write access to the data directory, replace the portable open path with a native handle-based implementation before enabling the runtime host.
- The persistent lock file is intentionally retained after release. Its PID text may be stale; only successful acquisition of the OS lock establishes ownership.
