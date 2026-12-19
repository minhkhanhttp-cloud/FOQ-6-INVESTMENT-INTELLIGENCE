# HPR-02 Trusted Anchor Policy v0.1

## Status and decision

**Policy proposal for review only. No production runtime changes are authorized.**

HPR-02 remains **FAIL / BLOCKED**. PR #54 remains Draft. This policy does not establish that the current RuntimeProcessLock is safe and does not authorize a production implementation.

The policy distinguishes:
1. **Configured location** — the path the user or installer intends FOQ-6 to use.
2. **Trusted anchor** — a provisioned volume and directory identity whose provenance is established independently of a mutable descendant path.
3. **Operation handles** — retained parent/child handles used for all subsequent traversal and lock-leaf operations.

A path string, successful Path.resolve(), or one-time absolute-path open is not a trusted anchor.

## 1. Threat model

The protected operation must resist a distinct, untrusted process that can race directory-entry replacement or install a reparse point in a writable ancestor during traversal.

This does not claim to sandbox arbitrary code running with the same trusted FOQ-6 user identity and all the same filesystem rights. Local Administrators, SYSTEM, kernel drivers, compromised storage stacks, and physical/offline volume modification remain outside this threat model.

Deployment ACLs must prevent principals outside the approved FOQ-6 identity, SYSTEM, and Administrators from changing the provisioned data root or protected ancestors. ACL qualification is a separate release gate; this policy does not infer ACL safety from a successful handle-relative test.

## 2. Provisioned location and origin

### 2.1 Default origin

The installer's documented default location is %LOCALAPPDATA%\\FOQ-6\\data. That default is a location choice, not proof of trust. Provisioning must resolve the actual Windows volume and directory objects and record their identities. If profile redirection places this directory on an unsupported volume or filesystem, provisioning must reject it.

### 2.2 Explicit custom locations

A custom --data-directory is not automatically trusted merely because the caller supplied it. It may be accepted only through an explicit provisioning operation that:
- validates the volume and filesystem against the allowlist below;
- establishes the directory chain from the trusted volume anchor;
- verifies owner/DACL policy for the protected root and required ancestors;
- records the resulting volume and directory identities in a protected provisioning record;
- requires explicit re-provisioning if any recorded identity changes.

No implicit fallback from a rejected custom location is allowed. The selected location and rejection reason must be visible to the operator.

### 2.3 Provisioning record

The provisioning record is policy state, not a substitute for handle validation. It must be stored in an application-controlled location with access controls no weaker than the protected data root and contain at least:
- policy/schema version;
- canonical volume GUID path and volume serial number;
- filesystem type;
- volume-root file identity, where the selected API exposes it reliably;
- provisioned anchor, tenant, and data directory identities;
- expected relative component names;
- owner and DACL qualification result, timestamp, and tool/version provenance.

A missing, malformed, stale, unreadable, or identity-mismatched record is a hard rejection. Do not regenerate it automatically during ordinary lock acquisition.

## 3. Volume allowlist

### Allowed only after qualification
- Local, fixed, NTFS volumes.
- A volume explicitly selected and recorded during provisioning.
- A volume whose identity, filesystem, and required directory ACLs can be queried and verified on every supported Windows runner and target environment.

### Rejected by default
- UNC paths and mapped network drives.
- SMB, WebDAV, cloud/network-backed filesystems, and network redirectors.
- Removable, hot-plug, or transient volumes.
- ReFS, FAT/exFAT, and filesystems other than the specifically qualified local NTFS configuration.
- OneDrive or other synchronized/virtualized locations unless separately qualified.
- Volume mount points, directory mount points, junctions, symlinks, or unexpected reparse components in the protected chain.
- A volume whose serial, volume GUID mapping, filesystem type, or root identity differs from the provisioning record.
- A volume for which identity or reparse metadata cannot be queried unambiguously.

Local NTFS is a provisional allowlist, not a claim that every NTFS configuration is already qualified. Windows edition/build, Python architecture, filesystem layout, and relevant API behavior remain explicit matrix dimensions.

## 4. Trusted anchor establishment

The trusted anchor must be derived from a volume identity selected during provisioning, not from an arbitrary descendant path supplied at runtime.

Before implementation approval, the design review must settle:
1. How the volume GUID is obtained and mapped to the selected fixed local volume.
2. How the volume-root directory handle is opened without following an untrusted reparse or mount-point substitution.
3. Which documented API contract supports root-handle acquisition and subsequent relative opens on every supported Windows build.
4. How the root handle's volume identity and file identity are queried and compared with the protected provisioning record.
5. Which handle rights and share modes prevent unauthorized rename/delete replacement for the duration of traversal and operation.
6. How unsupported, ambiguous, or unavailable API behavior is surfaced as BLOCKED.

The current test helper that opens a volume root by absolute path is a probe, not sufficient evidence of trusted provenance. The NtCreateFile user-mode documentation and observed OBJ_DONT_REPARSE behavior require explicit supportability review. A passing CI capability probe does not establish a supported production contract.

## 5. Component-by-component traversal contract

Starting from the qualified volume-root handle:
1. Open exactly one child component relative to the retained parent handle. Never re-resolve a full descendant path during protected traversal.
2. Reject empty, dot, dot-dot, separators, alternate-stream syntax, and input that is not a single expected component name.
3. Use reviewed no-reparse semantics. Do not follow junctions, symlinks, mount points, or unexpected reparse tags.
4. Query metadata from the newly opened handle, not from a second path lookup.
5. Record and verify the opened handle's volume identity and stable file identity (volume serial plus the selected file-ID representation).
6. Require the child to be on the expected volume and match the provisioned identity for that component.
7. Retain the child handle and use it as the parent for the next component.
8. Apply the approved share mode consistently. Candidate READ-only share mode and no-delete behavior require API review and adversarial qualification.
9. On any mismatch, unexpected reparse tag, unsupported query, or ambiguous status, close all acquired handles and fail closed.

The final data-directory handle must be the handle returned by the last relative child-open operation. Do not perform a second absolute-path open of the configured data path.

## 6. Identity rules

### Directory identity

For every opened directory handle, record:
- volume serial number;
- stable file ID in the documented width/representation for the selected API;
- directory attribute;
- reparse-point attribute and tag;
- expected component name and parent identity;
- API status and Windows build.

Identity comparisons must use actual opened handles. Path-string equality, case-folded path equality, and os.path.samefile() alone are insufficient proof of the entire traversal chain.

If the filesystem/API does not provide a stable, comparable identity, the component is not qualified and traversal must stop.

### Lock-leaf identity

The lock leaf must be opened relative to the retained final data-directory handle. Before any byte write, truncate, PID metadata update, or lock acquisition:
- reject a reparse-point leaf;
- reject directories and non-regular objects;
- query the opened handle's file identity and standard information;
- require NumberOfLinks == 1;
- reject DeletePending;
- verify the leaf belongs to the expected volume;
- retain and use that same handle for byte-range locking and metadata I/O;
- do not reopen or clean up through a mutable path.

The exact create/open disposition and behavior for a missing versus pre-existing leaf require separate review. No write is permitted before all required checks pass.

## 7. Root and path rejection behavior

Reject before acquiring a runtime lease or mutating any file when:
- the configured path is outside the provisioned root policy;
- the path resolves to another volume or a disallowed filesystem;
- the volume or any provisioned directory identity differs;
- any component is a reparse point or mount point;
- an ancestor cannot be opened relative to its retained parent;
- a required identity, tag, owner, or DACL query is unavailable or ambiguous;
- the native API or required flag is unavailable on the current Windows build;
- the provisioning record is absent, corrupt, stale, or cannot be authenticated against the provisioned location.

Return a stable, machine-readable failure reason (candidate examples: TRUSTED_VOLUME_REQUIRED, TRUSTED_ANCHOR_IDENTITY_MISMATCH, UNSUPPORTED_HANDLE_RELATIVE_API, UNEXPECTED_REPARSE_COMPONENT, PROVISIONING_RECORD_INVALID). Exact public reason-code names require API review.

Do not:
- downgrade to Path.resolve() plus path-based open();
- silently choose another drive or data directory;
- rewrite the provisioning record during normal acquisition;
- delete a lock leaf or temporary file by mutable path after a failed identity check;
- treat an unchanged sentinel hash as proof that no unauthorized file was created.

## 8. Required qualification evidence

The qualification suite must include:
- trusted volume-root acquisition provenance and identity on Windows Server 2022 and windows-latest;
- complete root-to-anchor-to-tenant-to-data relative traversal with per-handle identity records;
- deterministic reparse and rename/replacement actors at every parent-to-child boundary, including the first child under the volume root;
- actor evidence proving whether each mutation was installed or blocked;
- no external lock leaf or metadata creation and unchanged external sentinels;
- wrong-volume, changed-volume-identity, changed-directory-identity, disallowed-filesystem, mount-point, reparse-tag, unreadable-identity, and missing-API cases;
- malformed/missing/stale provisioning-record cases;
- lock-leaf hard-link, reparse, delete-pending, directory, and replacement cases;
- complete handle cleanup and fail-closed behavior for every error path;
- HPR-01, HPR-02, POSIX lock, journal, SQLite, and full regression coverage.

Every test must use a unique disposable fixture, bounded actor synchronization, and preserved evidence on failure. No test may accept an arbitrary production path or mutate real user data.

## 9. Current evidence versus remaining gaps

### Evidence available in the current PR/run
- The dedicated deterministic reparse-boundary test covers junction substitution at anchor, tenant, and data after the parent handle is pinned and before the child open. The actor proves each replacement junction resolves to the external fixture target; the relative open with OBJ_DONT_REPARSE fails closed on Windows 2022 and windows-latest for those three injected boundaries.
- The current volume-root prototype separately opens each absolute path prefix with `CreateFileW` and inspects reparse attributes/tags; it does not open each child relative to the previously retained parent handle. It then obtains the final data handle using an absolute-path `_nt_open_directory` call and opens only the lock leaf relative to that handle.
- The prototype records `anchor`, `tenant`, and `data` identities using `os.stat()` before and after selected ordinary rename attempts. It does not record a stable file ID from every retained prefix handle or correlate all parent/child identities in one relative traversal chain.
- Selected ordinary rename attempts are blocked while handles are retained. This is useful evidence, but it is not a complete parent-relative traversal or the same as injecting a successful reparse substitution at every component boundary.
- The separate temp-root -> disposable fixture-root race does use a retained parent handle and a relative child open, but covers only that single fixture boundary.
- The current API matrix records per-runner test counts and artifacts.
- The path-based production HPR-02 test still reproduces redirected acquisition.

### Not yet qualified
- Trusted volume-root acquisition provenance and the volume allowlist contract.
- Trusted provenance of the volume-root handle and an independently enforced volume allowlist; the current test obtains the root handle by an absolute root path and cross-checks volume metadata, but does not establish the full provisioning trust contract.
- Junction/reparse substitution races at every component boundary from the first child under the volume root through the final data directory. The existing dedicated reparse race covers three named boundaries, while the integrated full chain currently tests ordinary rename blocking at selected boundaries.
- A single evidence record correlating the pinned parent identity, actor's original/parked/target identities, and failed relative child-open result for every injected reparse boundary.
- Formal user-mode API supportability of selected native calls/flags across the declared support matrix.
- Production implementation and target-machine ACL qualification.

Therefore this policy does not change HPR-02 status: **FAIL / BLOCKED**.

## 10. Approval gates

No production edit to foq6/process_lock.py until all of the following are reviewed and accepted:
1. Trusted volume-root provenance and allowlist are specified and independently reviewed.
2. Every component's opened-handle identity is recorded and compared to policy.
3. Every traversal boundary has deterministic race tests and evidence on both Windows runners.
4. API supportability, OS/filesystem matrix, and fallback prohibition are settled.
5. RuntimeProcessLock handle-relative design specifies exact access/share/disposition flags, error mapping, metadata order, locking semantics, and cleanup.
6. HPR-02 adversarial test and full regression pass against the production implementation on both runners.
7. Independent review confirms no security-sensitive operation falls back to a mutable path.

Until then: keep PR #54 Draft, do not merge, do not modify production RuntimeProcessLock, and report HPR-02 as FAIL / BLOCKED.
