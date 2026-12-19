# HPR-02 RuntimeProcessLock Handle-Relative Design v0.1

## Status

**Design proposal only. Not approved for production implementation.**

- HPR-02 production remains **FAIL / BLOCKED**.
- PR #54 remains Draft.
- Do not modify `foq6/process_lock.py` under this proposal.
- This document defines the intended security boundary and review questions; it is not a claim that the current implementation satisfies them.

## 1. Current production defect

The current Windows path in `RuntimeProcessLock`:
1. resolves the configured data directory in the constructor;
2. creates the directory using a path-based operation;
3. checks the lock leaf using `lstat()`;
4. opens the lock leaf using `open(path, "a+b")`;
5. checks path and opened-file identities after the open.

The production HPR-02 actor installs a junction after the initial path validation and before the path-based open. The open follows the junction and creates the external lock leaf. Post-open identity checks are too late to prevent that external side effect.

A pre-check plus post-check cannot repair a path-based open that has already followed an attacker-controlled parent junction.

## 2. Design invariants

The Windows implementation must maintain all of the following:

1. **No mutable descendant path is used for a security-sensitive open, create, write, truncate, lock, or cleanup operation.**
2. The configured path is input to provisioning/validation, not a trust anchor.
3. The trusted volume and directory identities are established by an explicit provisioning operation and stored in a protected record.
4. Every child is opened relative to a retained parent directory handle.
5. Every opened directory handle is queried for volume identity, stable file ID, directory attribute, and reparse state before it becomes the next parent.
6. The lock leaf is opened relative to the retained final data-directory handle.
7. The opened lock-leaf handle is the single handle used for identity checks, byte-range locking, metadata I/O, and release.
8. Any missing API, identity query failure, unexpected status, identity mismatch, unsupported filesystem, or ambiguous result fails closed.
9. There is no fallback to `Path.resolve()`, `lstat()`, `open(path)`, or path-based cleanup after a handle-relative operation fails.
10. The existing POSIX implementation remains a separately tested code path; Windows-specific handle semantics must not leak into POSIX behavior.

## 3. Proposed object boundaries

### 3.1 ProvisionedWindowsDataRoot

A separate provisioning/validation layer should create an immutable descriptor, conceptually:

- policy version;
- canonical volume GUID path;
- volume serial and filesystem type;
- provisioned volume-root identity, if the selected API provides a stable identity;
- expected relative component sequence;
- expected identity for each protected component;
- expected owner/DACL policy result;
- provisioning-record integrity/version metadata.

This descriptor must not be constructible from an arbitrary path alone. It is created only by explicit provisioning or an explicitly approved migration/re-provisioning operation.

Normal lock acquisition must not silently rewrite this record. A mismatch requires operator-visible rejection and an explicit repair/re-provisioning workflow.

### 3.2 WindowsHandleChain

A Windows-specific object owns:
- the trusted volume-root handle;
- each retained parent/child directory handle;
- the identity snapshot associated with each handle;
- the final data-directory handle;
- deterministic close/reverse-order cleanup.

It must be a context-managed owner with idempotent close semantics. A partially opened chain must close every handle if any later component fails.

The chain should expose only narrow operations such as:
- `open_child_directory(component, expected_identity)`;
- `open_lock_leaf(name, create_policy)`;
- `close()`.

It must not expose a reconstructed full path as an alternative I/O route.

### 3.3 RuntimeProcessLock facade

The public `RuntimeProcessLock` API may remain cross-platform, but Windows acquisition should delegate to the new handle-chain backend. The facade must not resolve the Windows data directory in `__init__` in a way that silently changes the identity being authorized.

The object should retain the trusted-root descriptor or a validated immutable reference to it. A plain `Path` is not a security capability.

## 4. Windows acquisition sequence

### Phase A — Validate provisioned trust

Before any directory creation or lock-leaf mutation:
1. Load and validate the provisioning record from its protected control location.
2. Reject missing, malformed, stale, unauthenticated, or unsupported policy versions.
3. Validate that the selected volume is fixed, local, and NTFS under the current allowlist.
4. Verify volume GUID mapping, serial, filesystem type, and provisioned root identity.
5. Reject UNC, mapped network, removable, unsupported, synchronized/virtualized, and unqualified filesystem locations.
6. Confirm the configured path's expected relative components match the provisioned descriptor; do not use the configured path to reopen a descendant.

The exact source of trusted volume-root provenance is an approval blocker. The current volume-root test separately opens absolute prefixes and obtains the final data handle by absolute path; it does not yet demonstrate a component-by-component parent-relative chain from the volume root. An absolute root open plus metadata query is only a prototype, not a sufficient trust establishment protocol.

### Phase B — Acquire and retain the root handle

Open the selected volume root using the reviewed API and exact approved flags. Query identity and compare it to the provisioning record.

If the selected API cannot guarantee the required root provenance on a supported Windows build, reject the platform/configuration. Do not silently use an absolute descendant path instead.

### Phase C — Traverse each component

For each expected component:
1. Validate the component is exactly one safe name: no empty value, dot/dot-dot, separator, alternate-stream syntax, or unexpected encoding.
2. Open exactly that child relative to the retained parent handle.
3. Apply the reviewed no-reparse behavior.
4. Query identity and attributes from the returned child handle.
5. Require the expected volume serial and file ID.
6. Require directory type and reject unexpected reparse attributes/tags.
7. Compare against the provisioned identity for protected components.
8. Retain the child handle and only then close/release the previous parent if the ownership model explicitly permits it. The safer initial implementation should retain the full chain until acquisition completes and the lease is released.

The final data handle is the last returned child handle. Do not reopen the final data directory by path.

### Phase D — Open the lock leaf relative to the data handle

Candidate design, subject to API review and tests:
- relative open/create with `RootDirectory = final_data_handle`;
- single-component lock name `.foq6.runtime.lock`;
- no-reparse semantics;
- non-directory leaf requirement;
- no delete sharing while the lease handle is retained;
- read/write access sufficient for the persistent lock byte and diagnostic metadata;
- create disposition chosen to preserve the existing persistent-lock semantics without truncating an existing leaf.

The precise `DesiredAccess`, `ShareAccess`, `CreateDisposition`, `CreateOptions`, and object attributes must be frozen in a separate API decision record after reviewing the prototype and Windows API contracts. Do not infer them from a single successful CI run.

### Phase E — Validate leaf before any write

Using only the returned leaf handle:
1. Query FileIdInfo and standard file information.
2. Verify expected volume identity.
3. Reject directory, reparse point, delete-pending, or unsupported object type.
4. Require exactly one hard link.
5. Record leaf file ID and link count.
6. Only after all checks pass, perform the byte-range lock operation.
7. Preserve the existing cross-process contention semantics.
8. Only after lock acquisition, write PID/diagnostic metadata after the lock byte and flush according to the established durability contract.

If any check fails, do not write or truncate the leaf. Close the leaf handle and all owned directory handles.

### Phase F — Release

Release must:
1. Unlock using the same opened leaf handle used for acquisition.
2. Never reopen the lock path.
3. Never unlink/delete the persistent lock file by path.
4. Close the leaf handle.
5. Close directory handles in reverse acquisition order.
6. Be idempotent and preserve the original exception if cleanup also fails, while recording cleanup failures as structured diagnostics.

The persistent lock leaf is not removed on normal release. The OS releases the lock when the handle/process closes or exits.

## 5. Lock primitive decision

The production implementation must select and document one lock primitive for Windows:
- native `LockFileEx` / `UnlockFileEx` on the retained HANDLE; or
- a reviewed CRT descriptor conversion around the same retained native HANDLE, if ownership and close semantics are proven; or
- another documented primitive with demonstrated cross-process interoperability.

Do not use one handle for identity checks and a separately reopened handle for locking.

Required tests:
- process A acquires, process B is blocked;
- process A releases, process B acquires;
- process crash releases the OS lock;
- same-handle metadata writes do not alter the lock byte;
- persistent leaf remains present after release;
- no-delete share prevents leaf replacement/deletion while held;
- SQLite WAL, journal atomic replace, backup publish, and updater-journal operations remain compatible with the selected directory/leaf share modes.

## 6. Error contract

Map low-level failures to stable public error categories. Candidate categories:
- `TRUSTED_VOLUME_REQUIRED`;
- `PROVISIONING_RECORD_INVALID`;
- `TRUSTED_ANCHOR_IDENTITY_MISMATCH`;
- `UNSUPPORTED_HANDLE_RELATIVE_API`;
- `UNEXPECTED_REPARSE_COMPONENT`;
- `DIRECTORY_IDENTITY_MISMATCH`;
- `LOCK_LEAF_UNSAFE`;
- `LOCK_ALREADY_HELD`;
- `HANDLE_CHAIN_CLEANUP_FAILED`.

Exact names and exception inheritance require API review. Do not expose raw NTSTATUS as the only user-facing message; preserve it in structured diagnostics.

Any unsupported or ambiguous API status is an error, not permission to fall back to a path-based open.

## 7. Compatibility and migration

- Keep the POSIX `fcntl.flock` path behavior separately covered.
- Preserve the public context-manager and `acquire()/release()` behavior where possible.
- Preserve persistent lock-file semantics; do not delete the leaf on release.
- Existing installations without a valid provisioning record must enter an explicit first-run provisioning/migration flow. Do not silently adopt an existing directory during ordinary acquisition.
- If the configured directory identity changes after upgrade, reject and require an explicit recovery decision; do not auto-trust the new target.
- Any change to the lock byte layout or metadata format requires a compatibility test and migration note.

## 8. Required implementation test gates

Before the implementation can be merged:
1. All current handle/API prototype tests pass on Windows Server 2022 and windows-latest.
2. Reparse injection at every qualified parent-child boundary fails closed.
3. Ordinary rename/replacement tests distinguish blocked rename from reparse rejection.
4. Every opened component's identity is correlated with the actor's original/parked/target identities.
5. Wrong volume, changed volume, mount point, disallowed filesystem, missing identity API, missing no-reparse behavior, malformed provisioning record, and stale identity all reject before mutation.
6. Lock-leaf reparse, hard-link, directory, delete-pending, replacement, and unsupported-query cases reject before write.
7. Cross-process lock interoperability and crash release pass.
8. POSIX tests, all 298+ regression tests, SQLite, journal, backup, and updater workflows pass.
9. The existing production HPR-02 test is retained unchanged as the regression oracle and passes against the new implementation.
10. Independent review confirms no path-based security-sensitive fallback or cleanup remains.

## 9. Explicit non-goals

This design does not claim protection against:
- malicious code executing with the same trusted user identity and equivalent filesystem rights;
- local Administrators, SYSTEM, kernel drivers, or compromised storage drivers;
- offline/physical modification of the volume;
- power-loss durability based solely on process-termination tests.

Those limits must remain explicit in the security model and deployment guidance.

## 10. Approval status

**NOT APPROVED FOR IMPLEMENTATION.**

Approval requires:
- trusted anchor and provisioning policy review;
- exact native API contract review;
- completion of the traversal qualification matrix;
- review of the lock primitive and leaf-open semantics;
- implementation plan with test-first sequencing.

Until approval, do not modify `foq6/process_lock.py`, do not convert PR #54 from Draft, and keep HPR-02 **FAIL / BLOCKED**.
