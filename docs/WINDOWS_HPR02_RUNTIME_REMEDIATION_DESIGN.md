# HPR-02 Runtime Remediation Design v0.1

## Status

**Design only. No production code changes are authorized by this document.**

Windows CI reproduced the parent-directory junction redirect in the disposable HPR-02 test. RuntimeProcessLock acquired the lock through the junction and created a lock leaf in the external target. HPR-02 is **FAIL / BLOCKED** until a separately reviewed implementation and adversarial regression demonstrate fail-closed behavior.

Evidence:
- Windows Smoke Test run [50449186721](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50449186721).
- Artifact `hpr02-windows-fixture-50449186721`, artifact ID `17293679159`, retained through 2027-01-02.
- Result: `FAIL_REDIRECTED_ACQUISITION`; actor status: `JUNCTION_INSTALLED`.
- Original directory identity equals parked-directory identity; target identity differs.
- `external_lock_exists=true` and `external_lock_exists_after_release=true`: the target received the lock file.
- Sentinel bytes and SHA-256 were unchanged. This does not negate unauthorized lock-file creation.
- Quality Checks run `50449186981` passed; this does not qualify HPR-02.

## 1. Confirmed vulnerable sequence

The current `foq6/process_lock.py` resolves and stores a directory path, validates the lock leaf, opens it with path-based `open(self.path, "a+b")`, rechecks the leaf, compares leaf identity with `fstat(handle)`, and then acquires the OS lock. The checks do not bind the open to the intended parent-directory identity. HPR-02 demonstrates that swapping the parent to a junction in the validation/open window redirects the open; a regular lock leaf is created in the target.

## 2. Security invariant

- Open the lock leaf relative to a retained handle for the intended directory object, not by re-resolving the full mutable path after validation.
- Parent replacement/reparse redirection must never cause creation, truncation, metadata writes, or lock acquisition in the replacement target.
- If directory identity cannot be established and preserved, fail closed before writing lock bytes or PID metadata.
- Verify the opened lock handle identity; perform all lock and metadata operations through that handle.
- Close all native handles on every failure path. Never fall back to ordinary path-based `open()` if handle-relative open is unavailable.

## 3. Candidate remediation architecture

### A. Pin and validate the data-directory handle

Open the directory as a directory handle with minimum required rights and reparse-point-safe semantics (for example, Win32 `CreateFileW` with `FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT`). Inspect the opened handle's attributes and stable file identity.

Distinguish the pinned directory identity from the identity currently reached by the configured path. A one-shot path open can itself be raced before the handle is pinned. If the threat model includes replacement during initial acquisition, traverse components from an explicitly trusted anchor, retaining each parent handle and opening each child relative to its parent. `Path.resolve()` alone is not proof of safe initial traversal.

### B. Open the leaf relative to the pinned directory

Candidate Windows primitive: native `NtCreateFile` with `OBJECT_ATTRIBUTES.RootDirectory` set to the retained directory handle and a single-component leaf name. Use restrictive create/open semantics, request `FILE_OPEN_REPARSE_POINT`, and reject directory/reparse-point leaves. Query the opened handle's file ID.

The existing `scripts/probe_windows_handle_api.py` is only a disposable capability probe, not production qualification. Native NT APIs have compatibility/supportability costs. Do not ship a ctypes implementation merely because it works on one GitHub-hosted Windows image. Review supported Windows versions, Python architecture, API contracts, error mapping, and packaging first. A small maintained native helper/extension may be safer than fragile ctypes layouts, but adds build and audit requirements.

### C. Revalidate path binding; fail closed

After relative open, independently determine whether the configured directory path still resolves to the pinned identity. If it changed, reject acquisition even if the relative open safely reached the original object. This check is not a substitute for handle-relative I/O: the path can change again immediately afterward. All sensitive operations must remain on the retained file handle.

### D. Preserve lock semantics

Keep Windows non-blocking byte-range locking and POSIX non-blocking `flock`. File existence and PID text are not ownership. Do not unlink the persistent lock leaf on release. Write metadata only after identity checks and successful lock acquisition, through the already-validated handle.

Define cleanup behavior if a leaf was created in the original pinned directory before path revalidation detects a swap. Never delete by mutable path. A persistent empty leaf in the original directory may be safer than path-based cleanup, but requires explicit review.

## 4. Required test matrix

1. Keep the current deterministic HPR-02 test red against vulnerable runtime; do not weaken its invariant.
2. Swap the configured parent after pinning the directory handle; assert no lock leaf or metadata appears in the junction target and acquisition fails closed.
3. Define and test a parent swap before pinning, including the trusted-anchor boundary.
4. Retain HPR-01 hard-link leaf coverage and add supported Windows reparse-leaf cases.
5. Replace the leaf between relative open and validation; prove handle identity is authoritative and no path fallback occurs.
6. Rename/move the directory after pinning; ensure operations remain bound to the pinned object and reject a stale configured path.
7. Verify cross-process lock contention and no metadata truncation.
8. Verify native handle cleanup and OS lock release on exceptions/process termination.
9. Unsupported API, filesystem, or Windows version must return explicit BLOCKED/UNKNOWN, never downgrade to path-based open.
10. Preserve POSIX `flock` regression coverage.

All tests use disposable roots, bounded synchronization, no ACL changes/admin privileges, and preserved evidence on failure.

## 5. Review gates before implementation

- Confirm supported Windows versions and filesystem matrix.
- Review Microsoft API documentation and native API supportability; choose native helper versus isolated native call.
- Specify directory identity/reparse policy for all ancestor components in scope.
- Specify exact access/share flags and create/open disposition/options.
- Review TOCTOU boundaries in initial traversal, leaf creation, identity checks, and path revalidation.
- Define error classes, fail-closed behavior, and resource cleanup.
- Obtain independent review before changing `foq6/process_lock.py`.
- Keep HPR-02 FAIL/BLOCKED until the adversarial Windows test and full regression suite pass.

## 6. Explicit non-goals

This design does not qualify ACL correctness, network/synchronized filesystems, power-loss durability, updater journal safety, or every Windows reparse-point type. It does not authorize runtime edits, merges, or weakening the HPR-02 assertion.
