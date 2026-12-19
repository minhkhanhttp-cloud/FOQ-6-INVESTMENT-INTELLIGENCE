# HPR-02 Windows Runtime Handle Backend Contract v0.1

**Status:** DESIGN / QUALIFICATION ONLY — NOT APPROVED FOR PRODUCTION  
**Scope:** Contract between `RuntimeProcessLock` and a future Windows handle-anchored acquisition backend.  
**Production files changed:** None.  
**Decision:** HPR-02 remains **FAIL / BLOCKED**.

## 1. Purpose and non-goals

This contract translates the demonstrated Windows prototypes and the failing production race into implementation and test obligations. It is intended to prevent a future implementation from combining individually passing experiments while leaving a race or fallback in the production path.

It does not select or authorize a native API, authenticate a trusted anchor, establish supported filesystem/OS coverage, or authorize edits to `foq6/process_lock.py`.

## 2. Confirmed production defect

The current Windows path in `RuntimeProcessLock.acquire()`:

1. Resolves and creates the configured data directory by pathname.
2. Checks the lock leaf with pathname-based `lstat()`.
3. Opens the lock leaf using `open(self.path, "a+b")`.
4. Compares the opened handle to a second pathname observation.

The deterministic parent-junction actor can replace the parent after validation and before the pathname open. The open then follows the junction. A post-open pathname observation can resolve to the same redirected object as the opened handle, so the equality check does not establish continuity with the intended parent.

The production race must remain a mandatory failing gate until the actual production acquisition path is changed and the unchanged hostile test passes.

## 3. Backend boundary

The intended design is a platform-specific backend behind the existing `RuntimeProcessLock` public lifecycle API:

- POSIX: retain the existing `flock` implementation and behavior, subject to its own tests.
- Windows: a future backend owns the complete directory-handle chain, lock-leaf handle, byte-range lock state, and deterministic cleanup state.
- Shared wrapper: preserves `acquire()`, `release()`, context-manager behavior, `acquired`, and the existing `RuntimeAlreadyActive` / `UnsafeRuntimeLockPath` semantics.

The wrapper must not perform a Windows pathname open before or after calling the backend. The Windows backend must not return a pathname-derived `BinaryIO` as a substitute for its native lock handle. If consumers require a Python file object, any adapter must wrap the exact already-validated native handle without reopening the path.

No caller may be able to bypass the Windows backend through a helper that silently re-resolves the lock path.

## 4. Required state owned by the Windows backend

At minimum, the backend must retain:

| State | Required property |
|---|---|
| Trusted anchor handle | Obtained only from a separately qualified enrollment/provisioning authority; not inferred from drive letter, volume GUID, serial, or current path |
| Ancestor handles | One retained handle per opened component, in root-to-leaf order |
| Identity record | Volume identity + stable file ID + type/reparse state for each opened handle |
| Final data handle | Exact retained handle used as `RootDirectory` for lock-leaf creation |
| Lock leaf handle | Exact handle validated, byte-locked, and used for PID metadata |
| Lock ownership state | Records whether the byte-range lock was actually acquired |
| Cleanup state | Idempotent ownership tracking; each handle closed exactly once in reverse acquisition order |

The backend must keep the ancestor handles alive for the entire lease lifetime unless a reviewed proof establishes a narrower safe lifetime. A temporary open-validate-close sequence is not equivalent.

## 5. Acquisition invariants

### 5.1 Trusted start

1. Load and authenticate a versioned trusted-anchor record through a separately approved trust mechanism.
2. Bind that record to the intended FOQ-6 installation/data namespace and declared volume identity.
3. Reject missing, malformed, stale, rolled-back, ambiguous, or unauthorized records.
4. Open the anchor and verify the opened handle against the authenticated record.
5. Do not bootstrap trust by resolving the configured path and declaring the resulting object trusted.

A fixed drive, NTFS, volume GUID, volume serial, or file ID is an identifier/observation, not an authentication credential.

### 5.2 Parent-relative traversal

For each child component:

1. Validate that the component is a single permitted name (no separators, dot traversal, empty names, or alternate-stream syntax).
2. Open the child relative to the immediately preceding retained parent handle.
3. Use the selected no-reparse policy and inspect the returned handle itself.
4. Verify volume continuity, stable identity, directory type, reparse state, and any required security properties on the opened handle.
5. Retain the child handle before proceeding.
6. On any failure, close every acquired handle exactly once in reverse order and fail closed.

The chain must be tested against both reparse substitution and ordinary directory rename/replacement at every parent-to-child boundary. `OBJ_DONT_REPARSE` alone does not stop ordinary directory substitution.

### 5.3 Ancestor sharing policy

The backend must use an explicitly qualified share-mode policy for each directory handle. It must not assume the integrated `FILE_SHARE_ALL` prototype proves ancestor pinning.

A candidate restrictive ancestor policy must be tested for:

- deterministic rename/delete/replacement attempts at every level;
- concurrent readers and the supported application lifecycle;
- SQLite WAL, SHM, checkpoint, rollback journal, backup and restore;
- updater staging, atomic publication, rollback and recovery;
- diagnostics, backup observers and cleanup;
- process termination and exception cleanup.

If an essential workflow is incompatible, do not silently add broader sharing or fall back to pathname operations. Resolve the compatibility design or explicitly narrow the supported lifecycle before implementation.

### 5.4 Lock-leaf creation and validation

1. Create/open the leaf using the exact retained final data-directory handle as the relative root.
2. Do not follow a reparse point; inspect the opened leaf handle.
3. Require a regular non-directory file, expected volume identity, acceptable reparse state, non-delete-pending state, and exactly one hard link.
4. Verify the leaf identity after any operation that can mutate or replace the leaf; do not use a pathname comparison as proof of parent continuity.
5. Retain the same leaf handle for byte-range lock and metadata I/O.
6. Preserve cross-process lock interoperability with the existing Windows primitive or an explicitly approved replacement.

The existing integrated prototype has demonstrated relative leaf creation, byte-range locking, same-handle PID metadata I/O, stable leaf identity before/after metadata, and no external-target leaf in a disposable runner fixture. It has not demonstrated trusted provisioning or production integration.

### 5.5 Byte-range lock and metadata

- Ensure the lock byte exists before acquiring the lock, using the same retained leaf handle.
- Acquire the exact one-byte range non-blockingly.
- Translate only a genuine lock-contention result to `RuntimeAlreadyActive`; access denied, unsupported API, sharing violation, malformed object, or unexpected status must not be misclassified as contention.
- Keep the lock held while writing diagnostic PID metadata after byte zero.
- Flush metadata using the approved durability contract.
- Do not treat PID text as ownership evidence and never break a lock based on stale PID metadata.
- Release the exact byte range at offset zero, then close the leaf handle.
- If metadata write/flush fails after lock acquisition, release the lock and close all handles before propagating the error.

### 5.6 Release and failure cleanup

- Release is idempotent.
- A failed acquire leaves `acquired == False` and no retained handle.
- On release, unlock the byte range before closing the leaf.
- Close the lock leaf, then directory handles from deepest child to trusted anchor.
- Preserve the first meaningful failure while still attempting all required cleanup; attach cleanup failures without masking the acquisition failure.
- Process termination must release the OS lock naturally; persistent lock-file presence is not proof of a live owner.

## 6. Evidence reconciliation: what is and is not proven

| Evidence group | What it demonstrates | What remains open |
|---|---|---|
| Volume-root relative chain prototype | Each child can be opened relative to the prior retained handle; identities are recorded | Authenticated initial anchor; full race coverage; production use |
| Integrated lock-leaf prototype | Lock leaf can be created relative to retained final data handle after visible path becomes a junction | Trusted root; restrictive ancestor share policy; production integration |
| Handle-anchored/share-mode prototypes | The `test_read_only_ancestors_write_shared_leaf_persistent_lock_preserves_atomic_publish` experiment combines volume-root-relative traversal, read-only ancestor handles, a write-shared data directory, relative lock-leaf creation, byte-range locking, leaf reparse/link-count checks, updater journal, SQLite backup/WAL, atomic replace and hard-link publication. It passed on both Windows runners in Smoke Test #379. | Same-handle PID metadata/identity proof under this exact restrictive-share configuration (test-only follow-up in commit `8d07b348a331aec61d03ed27a0a35d6e38887abe`, PASS on both Windows runners in Smoke Test #380); integration into `RuntimeProcessLock.acquire()`; complete application compatibility matrix and trusted anchor |
| API probes | Tested native calls/structures work on the tested Windows runners | Supported public contract, version/filesystem/architecture support policy |
| Production race | Current production path acquires through substituted parent | Must be fixed in actual production backend and same test must pass |

In particular, distinguish three experiments: (a) the root-relative leaf/PID metadata experiment uses `FILE_SHARE_ALL` in its traversal helper; (b) the restrictive-share experiment does combine root-relative traversal, a relative lock leaf, byte-range locking and selected storage operations; and (c) the production race still executes the unmodified pathname-based `RuntimeProcessLock.acquire()`. The restrictive-share experiment is meaningful combined evidence, but it does not yet verify PID metadata on the same handle under that exact policy, and it bypasses only `acquire()` by manually assigning the already-open lock stream to `RuntimeProcessLock._file` for downstream lease-contract/storage checks. It is therefore not production integration.

### 6.1 Evidence correction — restrictive-share relative-leaf experiment already exists

Source review of `tests/test_windows_hpr02_handle_anchored.py` found that `test_read_only_ancestors_write_shared_leaf_persistent_lock_preserves_atomic_publish` already joins several layers that must not be treated as separate unrelated tests. In Windows Smoke Test #379, it passed on both `windows-latest` and `windows-2022` with `PASS_LEAF_WRITE_SHARE_PERSISTENT_LOCK`. Its evidence records:

- Volume-root-relative traversal with `FILE_SHARE_READ` on mutable ancestors and `FILE_SHARE_READ | FILE_SHARE_WRITE` on the data directory.
- Lock leaf opened relative to the retained data handle, with `FILE_SHARE_READ | FILE_SHARE_WRITE` on the lock leaf; opened-handle checks show one link, not a directory, not delete-pending, and not a reparse point.
- Successful one-byte Windows byte-range lock.
- Rename attempts against data, tenant and anchor blocked with WinError 32.
- Updater journal write/inspection, SQLite backup integrity, WAL use, same-directory atomic replace and backup hard-link publication all passed in the disposable fixture.
- External lock absent and sentinel unchanged.

Remaining gaps are narrower and important: this test does not write PID metadata and revalidate the same leaf identity under this restrictive-share setup; it manually assigns the already-open lock stream to `RuntimeProcessLock._file` to exercise downstream lease consumers, so it deliberately bypasses the production `acquire()` method; its initial volume root is still a test fixture anchor, not authenticated enrollment; and its actor coverage does not replace the separate unchanged production parent-junction race.

Evidence source: [Windows Smoke Test #379](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495254964), job artifacts/logs for both Windows API-probe runners.

## 7. Mandatory unified qualification matrix before production implementation

A test-only harness must join the following dimensions before a production code change is proposed:

| ID | Scenario | Required outcome |
|---|---|---|
| U-01 | Junction/reparse installed between parent pin and child open at every component | Fail closed; no external lock or write |
| U-02 | Ordinary directory rename/replacement at every component boundary | Either blocked by qualified share policy or fail closed without opening the replacement |
| U-03 | Final data pathname replaced after full chain retained | Lock leaf created only in retained original data object |
| U-04 | Existing leaf is junction, non-file, multiply linked, delete-pending, or wrong-volume | Reject based on opened handle |
| U-05 | Leaf name swapped/hard-linked during open/validation | No unauthorized leaf accepted; no path fallback |
| U-06 | Two independent processes contend for the same lock | Second open succeeds where sharing permits; byte lock fails with genuine lock violation; succeeds after release |
| U-07 | PID metadata write/flush after lock | Same handle identity before/after; lock remains held; exact bytes verified |
| U-08 | Failure at each open, validation, lock, write, flush and unlock step | Correct error classification; all handles closed once; no leaked lock |
| U-09 | Process termination while lock held | OS releases lock; persistent leaf remains valid |
| U-10 | SQLite/updater/backup/diagnostics under the exact selected share policy | All supported workflows pass; no broadened sharing workaround |
| U-11 | Trusted-anchor tamper, rollback, volume swap, copied installation and migration | Reject unauthorized or ambiguous enrollment |
| U-12 | Actual `RuntimeProcessLock.acquire()` under unchanged production race | Pass on every declared supported Windows runner; no test bypass |

Each run must preserve raw actor outcomes, handle identities, NTSTATUS/Win32 errors, and artifacts. A skip, missing artifact, timeout, or unsupported environment is **NOT QUALIFIED**, never PASS.

## 8. Native API and platform support gate

Successful hosted-runner probes establish observed behavior only. Before production use, record an authoritative support decision for:

- exact native entry points and structure layouts;
- calling convention, pointer width and alignment;
- required flags and status handling;
- supported Windows releases and architectures;
- NTFS and any other declared filesystem;
- behavior under endpoint protection, enterprise policy and non-admin execution;
- long paths, volume mount points, reparse points and removable/network storage rejection policy.

If the required relative-open contract cannot be supported on a declared platform, fail closed with a clear unsupported-platform error. Do not fall back to `open(path)`.

## 9. Implementation sequencing and authorization

1. Complete the unified test-only matrix and share-mode compatibility review.
2. Close trusted-anchor provisioning/authentication and anti-rollback design.
3. Close native API supportability and target platform matrix.
4. Review backend ownership, exception safety, and public API compatibility.
5. Only then propose a separate production PR for `foq6/process_lock.py`.
6. Run the unchanged hostile production race plus all unified matrix tests on each supported Windows runner.
7. Keep the production PR Draft until all gates pass and review is complete.

No production edit is authorized by this document. PR #54 and PR #56 remain Draft/Open; no merge or rollout is authorized.

## 10. Current decision

**HPR-02: FAIL / BLOCKED.**

- Test-only parent-relative traversal and integrated lock-leaf/PID metadata: observed PASS on `windows-latest` and `windows-2022`.
- General regression/recovery and Quality Checks: PASS within their scoped coverage.
- Current production parent-junction race: FAIL (`FAIL_REDIRECTED_ACQUISITION`).
- Unified share-policy + integrated chain matrix: OPEN.
- Trusted anchor, native API supportability, deployment ACLs, and production handle ownership: OPEN.

The next permitted coding work is test-only: create the unified share-policy/handle-chain harness and expand deterministic actor coverage. Do not change production code, weaken the production race, or add a pathname fallback.

### 6.2 Follow-up test added — same-handle PID metadata under restrictive sharing

Commit `8d07b348a331aec61d03ed27a0a35d6e38887abe` extends `test_read_only_ancestors_write_shared_leaf_persistent_lock_preserves_atomic_publish` to record the lock leaf's volume serial + 128-bit File ID before and after PID metadata is written through the same CRT/native handle. It verifies the exact bytes (`NUL` lock byte followed by the PID record), flushes with `fsync`, and seeks back to byte zero so the existing lease release unlocks the original range.

**Status:** PASS on both `windows-2022` and `windows-latest` in [Windows Smoke Test #380](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495702102). Evidence reports `pid_metadata_same_handle=true`, `pid_metadata_bytes_match=true`, identical volume serial + 128-bit File ID before/after metadata, and successful byte-range lock. This is test-only; it does not alter `foq6/process_lock.py` or bypass any existing assertion.

### 6.3 CI confirmation — restrictive-share metadata qualification

Windows Smoke Test #380 completed the extended `test_read_only_ancestors_write_shared_leaf_persistent_lock_preserves_atomic_publish` successfully on both Windows API-probe runners. The test now combines the previously demonstrated restrictive ancestor/data/leaf share policy and relative lock-leaf creation with same-handle PID metadata writing, flush, identity revalidation, exact-byte verification, and correct byte-zero unlock position. The run also retains the prior evidence for WinError 32 ancestor rename blocking, updater journal, SQLite backup/WAL, atomic replace, hard-link publication, and unchanged external sentinel.

- `windows-2022`: API-probe job **SUCCESS**; `PASS_LEAF_WRITE_SHARE_PERSISTENT_LOCK`.
- `windows-latest`: API-probe job **SUCCESS**; `PASS_LEAF_WRITE_SHARE_PERSISTENT_LOCK`.
- Quality Checks #50495702150: **SUCCESS**.
- Windows Smoke Test #50495702102 overall: **FAIL** because the independent production `RuntimeProcessLock.acquire()` parent-junction race still reports `FAIL_REDIRECTED_ACQUISITION`.
- General Windows regression/recovery: **389 tests PASS**. This does not override the separate HPR-02 production race gate.

The metadata follow-up narrows the test-only gap under the restrictive-share policy. It does not authenticate the root anchor, establish native API supportability, or test the production backend (which remains pathname-based).
