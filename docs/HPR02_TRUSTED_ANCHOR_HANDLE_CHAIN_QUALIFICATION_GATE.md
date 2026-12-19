# HPR-02 Trusted Anchor and Handle-Chain Qualification Gate

**Status:** DESIGN / QUALIFICATION ONLY  
**Baseline:** `1b0e3a6f831cbbea5c08e66933436d7f10660eb4`  
**Branch:** `qualification/hpr02-anchor-chain-gates`  
**Production changes:** None  
**Merge / rollout authority:** Not granted

## 1. Decision

HPR-02 remains **FAIL / BLOCKED**. The path-based `RuntimeProcessLock.acquire()` is still vulnerable to parent-directory junction redirection. The volume-root and parent-relative prototypes are evidence about candidate primitives, not a production security boundary.

This document separates two gates that must both pass:

- **TA-01 — Trusted-anchor authentication:** prove who authorized the anchor and that the anchor belongs to the intended installation/data-store identity.
- **HC-01 — Handle-chain integrity:** prove every path component and the lock leaf are opened and used relative to retained, verified handles without pathname fallback.

Passing HC-01 does not authenticate TA-01. A volume GUID, volume serial, file ID, fixed-drive classification, NTFS check, or successful CI run is not by itself proof of trusted provisioning.

## 2. Evidence baseline and limits

The current qualification history records:

- Parent-relative volume-root traversal and 128-bit FileIdInfo observations on Windows 2022 and windows-latest.
- Junction substitution at fixture-root and child boundaries rejected by the tested relative-open prototype with `STATUS_REPARSE_POINT_ENCOUNTERED`.
- Ancestor pinning with no delete sharing blocked tested rename attempts.
- The split-share candidate exercised journal atomic replacement, SQLite backup, WAL operations, cross-process byte-range locking, and lock-leaf hard-link controls.
- A handle-anchored lock-leaf prototype acquired the lock in the parked original directory after a parent junction swap.
- The dedicated production-path race still reports `FAIL_REDIRECTED_ACQUISITION`.

These are test-runner observations. They do not establish a supported, version-independent user-mode API contract, safe initial anchor acquisition, provisioning authenticity, ACL authorization, or compatibility with every supported filesystem and deployment topology.

## 3. TA-01 — Trusted-anchor authentication requirements

### 3.1 Authority and enrollment

Before an anchor can be trusted, the design must identify:

1. The authorized principal that creates or approves the data root (installer, elevated setup flow, managed deployment, or another explicitly selected authority).
2. The authenticated channel by which runtime receives the enrollment record.
3. The integrity protection and access-control boundary for that record.
4. The binding between product installation identity, data-root identity, volume identity, and permitted migration/restore operations.
5. The recovery/re-enrollment process when a volume is replaced, restored, cloned, or migrated.

No runtime process may silently enroll an arbitrary path merely because it exists, is on NTFS, or has plausible metadata.

### 3.2 Identity tuple

Qualification should record and compare, at minimum:

- Volume GUID path and volume serial (as identifiers, not credentials).
- Root/data directory volume serial and 128-bit file ID obtained from an opened handle.
- Expected owner SID and security descriptor / DACL.
- Reparse status for each component.
- Enrollment-record version, product/install identity, issuer identity, and integrity verification result.

The identity tuple detects mismatch; only the authenticated enrollment authority establishes trust. File IDs may legitimately change under supported restore/migration workflows, which must require an explicit authorized re-enrollment rather than silent acceptance.

### 3.3 Authorization checks

The ACL/AccessCheck work is currently not qualified. Required tests:

- Expected owner and DACL accepted.
- Unexpected owner, broad write access, inherited untrusted write access, and unauthorized principals rejected.
- Runtime's actual token and impersonation state are used for access evaluation.
- AccessCheck result is not inferred from ACL text parsing alone.
- Reparse points and mount-point transitions are rejected at every path component.
- Wrong-volume and changed-root identity are rejected before any lock, journal, database, or sentinel write.

**Gate TA-01 remains OPEN** until an implementable authority/enrollment protocol and adversarial ACL tests are independently reviewed.

## 4. HC-01 — Handle-chain integrity requirements

### 4.1 Acquisition invariant

Starting from an authenticated anchor handle:

1. Open each next component using exactly one relative child name against the immediately preceding retained parent handle.
2. Inspect the opened handle itself for identity, volume, directory type, and reparse attributes.
3. Reject unexpected volume changes, reparse tags, identity mismatches, and unsupported statuses.
4. Retain the complete ancestor chain for the duration of operations that depend on it.
5. Never reconstruct or reopen a verified ancestor through an absolute pathname after the chain is established.

### 4.2 Share-mode policy

The test-only split-share candidate currently observes:

- Mutable ancestors opened without delete sharing to block tested rename/replacement attempts.
- Data leaf opened with read/write sharing but without delete sharing.
- Persistent lock leaf opened relative to the pinned data handle and retained without delete sharing.

This is a candidate policy, not yet a universal guarantee. Qualification must document why each requested share mode is needed by all supported consumers (updater, journal, SQLite, backup, diagnostics, cleanup) and test actual concurrent behavior. Do not assume a handle to a child protects ancestors unless every ancestor is separately pinned.

### 4.3 Lock-leaf invariant

Before any PID/diagnostic metadata write:

- Open the leaf relative to the retained data-directory handle.
- Reject reparse points and non-regular files.
- Query metadata from the opened handle, not only from a pathname.
- Require exactly one hard link; reject delete-pending or directory objects.
- Retain the same handle without delete sharing.
- Acquire the existing Windows byte-range lock on that same handle.
- Never fall back to path-based `open()` if relative open or metadata validation fails.

### 4.4 Native API support gate

The current prototype uses user-mode `NtCreateFile`, `OBJ_DONT_REPARSE`, and related native handle-relative operations. Runtime observations on two hosted Windows images do not by themselves prove a stable public support contract.

Before production use, obtain authoritative documentation or an explicit compatibility decision covering:

- Supported user-mode use of `NtCreateFile` with a retained directory `RootDirectory`.
- The exact `OBJ_DONT_REPARSE` semantics for this operation.
- Required create-option combinations and reparse behavior.
- Supported Windows versions and filesystems.
- Error/status mapping and fallback prohibition.

An unresolved or undocumented contract is a release blocker, not an invitation to silently rely on observed behavior.

## 5. Required adversarial qualification matrix

| Area | Required negative case | Required evidence | Status |
|---|---|---|---|
| Anchor provenance | Unenrolled / wrong volume | Reject before writes | OPEN |
| Anchor identity | Root replaced or identity changed | Handle identity mismatch | OPEN |
| ACL authorization | Untrusted writer / owner mismatch | AccessCheck + token evidence | OPEN |
| Initial traversal | Junction at each component boundary | Relative open fails closed | Prototype evidence; support gate OPEN |
| Ancestor pinning | Rename/replacement at each ancestor | Share denial or fail-closed identity check | Prototype evidence |
| Data leaf | Reparse mutation before lock creation | No external lock; no fallback | Prototype evidence |
| Lock leaf | Pre-existing hard link | Link count != 1; no metadata write | Prototype evidence |
| Lock leaf | Post-open rename/replacement | Denied while retained handle held | Prototype evidence |
| Lifecycle compatibility | Journal replace, SQLite WAL/backup, updater | Actual production functions pass | Partial prototype evidence |
| Process lifecycle | Crash/termination at every acquisition stage | No leaked/incorrect lease; recoverable state | OPEN |
| API contract | Native API semantics | Authoritative support decision | OPEN |
| Production integration | Production acquisition through verified handles | HPR-02 race passes on supported matrix | BLOCKED |

## 6. Failure semantics

All failures before successful lease acquisition must be fail-closed:

- No PID metadata write.
- No database/journal operation.
- No creation in a redirected target.
- No pathname fallback.
- Close every handle acquired by the failed attempt exactly once.
- Preserve diagnostic evidence without traversing attacker-controlled paths.
- Return a typed, actionable error that distinguishes trust failure, reparse rejection, identity mismatch, unsupported API behavior, and lock contention.

## 7. Exit criteria

HPR-02 may be reconsidered only after all of the following are true:

1. TA-01 authority, enrollment, identity, ACL, migration, and recovery design is approved.
2. HC-01 complete-chain acquisition and lock-leaf semantics are independently reviewed.
3. Native API support/compatibility is documented for the declared platform matrix.
4. Adversarial tests cover every component boundary, wrong volume, changed identity, ACL tampering, reparse substitution, hard links, process interruption, and cleanup.
5. Actual lifecycle operations pass using the candidate handle/share policy.
6. The production-path HPR-02 regression passes without weakening assertions or excluding the hostile race.
7. Windows and non-Windows regression suites pass; unsupported platforms fail closed with explicit behavior.
8. A separate production implementation PR is reviewed. This qualification branch must not modify `foq6/process_lock.py`.

## 8. Explicit non-goals

This qualification branch does not:

- Modify `foq6/process_lock.py`.
- Implement or ship an updater/provisioner.
- Change the HPR-02 assertion to obtain green CI.
- Treat hosted-runner volume inventory as trusted provisioning.
- Treat prototype PASS as production approval.
- Authorize merge of PR #54.

**Current decision: retain PR #54 as Draft/Open and keep HPR-02 blocked.**
