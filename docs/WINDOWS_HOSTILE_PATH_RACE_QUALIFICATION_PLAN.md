# Windows Hostile Path-Race Qualification Plan v0.1

## Status

Design and test plan only. No native path implementation is approved by this document. No production path, ACL, database, journal, lock, backup, or recovery artifact is opened or modified by this plan.

The cooperative lease and journal race tests are passing. They do not establish resistance to a separate process that can replace directory entries concurrently. Hostile path replacement remains a release-blocking `UNKNOWN`.

## Security question and threat boundary

Determine whether lock acquisition and journal inspection/publication can be redirected outside the configured FOQ-6 data root by a process racing path validation and file operations.

The adversarial test actor is a separate process with explicitly granted write/delete-child rights on a disposable test directory or one of its disposable ancestors. Tests must use a unique temporary root, sentinel files outside the intended child directory but still inside the disposable test volume, and a watchdog timeout.

Important limits:

- A process executing with the same effective user token and all the same rights as FOQ-6 may be able to modify the application and its data directly. Path-race hardening is not a sandbox against arbitrary code running as the trusted user.
- Local Administrators, SYSTEM, kernel drivers, and storage-stack compromise are outside the ordinary-user threat model; document separately rather than implying protection.
- The intended deployment ACL must prevent untrusted principals from writing the canonical data root and every ancestor. If this cannot be established, do not enable the runtime host or unattended updater.
- A lifecycle lease serializes cooperating FOQ-6 processes. It does not prevent an unrelated process with directory write access from renaming or replacing path components.

## Current implementation boundary

The portable implementation performs path-component reparse checks and compares the lock file identity observed before/after open with the opened handle identity. Journal persistence similarly checks path components before reading and replacing. These are useful checks but are not atomic with the later path-based operation.

The following must remain explicit:

- `lstat -> open -> fstat` is not a complete hostile concurrent replacement defense.
- A path check followed by `Path.read_bytes()`, `Path.exists()`, `tempfile.mkstemp(dir=...)`, or `os.replace(path, target)` can re-resolve a mutable path.
- A successful cooperative race test does not prove hostile-race resistance.
- No AccessCheck prototype result may be promoted to ACL PASS or runtime authorization.

## Native Windows strategy to evaluate

The implementation review must compare two possible release strategies:

### Strategy A — trusted-directory ACL boundary

Use this only if the deployment threat model excludes untrusted writers to the data root and all ancestors.

1. Canonicalize the configured data root once.
2. Qualify the DACL and owner for every existing ancestor and protected directory.
3. Require write-capable rights to be limited to the exact FOQ-6 user/service SID, SYSTEM, and Administrators, subject to documented exceptions.
4. Recheck the directory identity at the operation boundary.
5. Keep the shared lifecycle lease continuously held for the complete mutation.
6. Fail closed on unreadable ACLs, unresolved SIDs, unsupported ACE semantics, or identity changes.

This strategy is not a defense against another process running as the same trusted identity.

### Strategy B — handle-anchored native operations

Required if the threat model includes a distinct untrusted writer capable of changing entries while FOQ-6 is operating.

The design review must evaluate:

1. Open each directory component from a trusted volume/root anchor using native Windows handle-based operations. Avoid re-resolving the full mutable path for each later operation.
2. Use no-follow/reparse-point controls when opening components; inspect the reparse tag and reject unexpected reparse points rather than silently traversing them.
3. Retain directory handles for the lifetime of the operation and record stable volume/file identity from the opened handles.
4. Open the lock and journal relative to the retained directory handle where supported. Do not assume that adding `FILE_FLAG_OPEN_REPARSE_POINT` to a final-path open protects mutable ancestor components.
5. Perform reads, flushes, and identity checks through the opened file handle. Avoid reopening by string path after validation.
6. Publish a journal generation using a handle-based rename/replace operation anchored to the already-open parent directory where the selected Windows API supports it. Validate the exact replace semantics, sharing modes, and failure behavior on supported Windows builds.
7. Define how the implementation handles sharing violations, delete-pending files, reparse tags, hard links, volume changes, and directory-handle invalidation.
8. Keep the directory and file handles alive until post-publication verification is complete.
9. If the required relative-open or handle-based replace semantics cannot be implemented and qualified, return BLOCKED/UNKNOWN; do not silently fall back to path-based operations.

The engineering review must explicitly assess the relevant Win32 and NT native APIs, including whether a root-directory-relative open is necessary. A final-path `CreateFileW` call alone is not accepted as proof that parent-directory replacement races are closed.

## Adversarial test matrix

All tests run only in a newly created disposable root on a local test volume. The test harness must create its own fixtures and must never accept an arbitrary production path.

| ID | Race scenario | Required invariant |
|---|---|---|
| HPR-01 | Replace lock leaf between validation and open | No lock metadata or writes reach the replacement target; operation fails closed or retains the verified original handle |
| HPR-02 | Replace the immediate data directory with a junction/reparse point | No operation follows the replacement outside the original directory identity |
| HPR-03 | Replace an ancestor directory while opening the lock | The operation remains anchored to the verified directory chain or fails closed |
| HPR-04 | Replace journal leaf between validation and read | No unverified replacement journal is treated as trusted evidence |
| HPR-05 | Replace journal parent between pending-file creation and publication | No pending or target file is created/replaced outside the retained parent identity |
| HPR-06 | Race a hard-link or reparse-point leaf into the target name | No external sentinel content is modified |
| HPR-07 | Race rename/delete of the opened journal after handle acquisition | Publication and verification use the intended file and parent identities, or fail without destructive recovery |
| HPR-08 | Repeat each race under allowed and denied ACL configurations | Allowed configuration produces only documented outcomes; denied configuration blocks before mutation |

Each race must use deterministic barriers/hooks where possible, plus repeated stress runs. A probabilistic stress loop alone is insufficient evidence that the intended interleaving was exercised.

## Evidence and assertions

For every case preserve:

- Windows edition/build, Python version, filesystem and volume serial;
- actor and victim process identities/SIDs and the exact test ACL fixture;
- canonical path, opened-handle volume/file IDs, and reparse tags before and after;
- synchronization/barrier trace identifying the forced interleaving;
- before/after hashes of all sentinel files and journal/lock fixtures;
- operation result and structured reason code;
- proof that no path outside the disposable root was modified.

The harness must have a hard timeout, terminate its child processes on failure, and retain its disposable evidence directory for review. It must not automatically clean up evidence after an unexpected state.

## Acceptance criteria

A hostile path-race sub-gate can be marked PASS only when:

1. The selected threat model and ACL assumptions are explicit.
2. The native implementation uses retained directory/file handles for all security-sensitive operations; no path-string fallback remains in the protected operation.
3. All HPR cases pass on each supported Windows build and supported local NTFS layout.
4. Forced race interleavings are demonstrated in test output.
5. No sentinel outside the intended object is changed and no untrusted replacement is accepted as the intended object.
6. Failure, cancellation, and sharing-violation paths preserve evidence and do not release the lifecycle lease while a writer remains active.
7. Independent review confirms the API semantics and the test evidence.

A single failure, skipped mandatory case, unsupported API behavior, unresolved identity, or missing target-machine evidence keeps the sub-gate BLOCKED/UNKNOWN.

## Release gates that remain separate

Passing this plan would not by itself certify:

- the target machine's actual ACL configuration;
- arbitrary code running under the trusted FOQ-6 user identity;
- power-loss or controller-cache durability;
- network, cloud-synchronized, removable, or non-NTFS storage;
- a long-lived Runtime Host or updater that has not yet been implemented.

Runtime Host and unattended updater remain disabled until all applicable ACL, hostile path-race, lifecycle, recovery, and target-machine qualification gates are independently satisfied.
