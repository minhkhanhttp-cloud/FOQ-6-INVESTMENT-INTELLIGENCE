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

## 8A. Volume-root provenance inventory probe (test-only; verified in run #297)

A read-only probe has been added to `tests/test_windows_hpr02_volume_root_relative_prototype.py` to record, on each Windows API-probe runner:
- the mount path returned for the actual runner temp directory;
- the corresponding volume GUID path;
- `GetDriveTypeW` classification;
- filesystem type and the Win32 volume serial from `GetVolumeInformationW`;
- volume-root handle identity from `GetFileInformationByHandleEx(FileIdInfo)` and the legacy handle serial cross-check.

The probe requires a fixed drive, NTFS, a volume-GUID path, and agreement between the documented 32-bit serial from `GetVolumeInformationW` and `BY_HANDLE_FILE_INFORMATION`. It writes `HPR02_VOLUME_PROVENANCE_EVIDENCE.json` into the existing traversal artifact directory.

**Strict boundary:** this is only an inventory of the GitHub runner's current volume. It does not authenticate the selected volume against a protected provisioning record, prove that the mapping is immutable, qualify a production trusted anchor, or simulate a genuinely different physical volume. A successful run must not be reported as trusted-volume provenance PASS. Wrong-volume and changed-identity rejection remain open. The probe passed on both API-probe runners in run #297; this verifies only that the inventory works on those two runner images.

### Windows Smoke Test #297 – volume inventory probe verified

- Tested PR head: `09f31e41e924fb22abfdc00f032b09b5bfa43300`; workflow merge checkout: `2aca6487e261954970f8849cbf5515a3b1ac00d7`.
- Both HPR-02 API-probe jobs (`windows-2022` and `windows-latest`) passed. The volume-root prototype ran 4 tests on each runner, including the new provenance inventory.
- Both runners reported the temp volume as a fixed drive (`GetDriveTypeW=3`), NTFS, a volume-GUID mount path, and matching `GetVolumeInformationW` / legacy handle serials. The volume-root handle returned a 128-bit FileIdInfo identity. Evidence artifact files include `HPR02_VOLUME_PROVENANCE_EVIDENCE.json` and the traversal-chain/race records.
- The selected Windows regression suite passed 303 tests. Quality Checks #464 passed.
- The separate production-path HPR-02 test still failed with `FAIL_REDIRECTED_ACQUISITION`; actor installed the junction, `external_lock_exists=true`, and `external_lock_exists_after_release=true`. Windows Smoke Test #297 therefore remains failed at the intentional production security gate.
- Lifecycle preflight/bootstrap/upgrade checks remained skipped by the repository-variable gate.
- Evidence: [Windows Smoke Test #297](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50464904458) · [Quality Checks #464](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50464904468).

**Interpretation:** volume GUID/fixed-drive/NTFS/serial inventory is now runtime-observed on both runners. It is not authenticated provisioning, does not establish an allowlisted production volume, and does not prove that a selected volume mapping cannot be substituted. Wrong-volume and changed-identity fail-closed tests remain unimplemented.

## 9. Current evidence versus remaining gaps

### Evidence available in Windows Smoke Tests #286 and #288

**Run #286** (tested commit `e26ded25ebb31f9882aa755dd3f026a4fcb4269d`) established the initial two-runner prototype behavior. **Run #288** (tested PR head `ac686c25efcbe70c476bd5859f7667aa7ee8a7e3`) then re-ran the Windows API probe jobs successfully after the FileIdInfo upgrade.

- The new volume-root prototype opened the volume root, then six child components (the runner temp path, disposable fixture root, `anchor`, `tenant`, and `data`) one at a time relative to the immediately preceding retained parent handle.
- Every opened child was reported as a non-reparse directory on the same volume serial. Evidence correlated each child file ID with its parent file ID and recorded the relative-open NTSTATUS. In run #288, the identity records use `GetFileInformationByHandleEx(FileIdInfo)` (128-bit file ID and 64-bit volume serial), with the legacy 64-bit file index retained as a cross-check.
- Separate actors successfully renamed each intended child and installed a junction at the original name for all three tested protected boundaries: `anchor`, `tenant`, and `data`.
- At all three boundaries, the relative `NtCreateFile` open with `OBJ_DONT_REPARSE` returned `0xC000050B` (`STATUS_REPARSE_POINT_ENCOUNTERED`). The parked original's file ID matched the pre-race child ID; the external target's file ID differed; no external lock leaf appeared; and the sentinel SHA-256 was unchanged.
- In run #286, the original two prototype tests passed on each runner. In run #288, the upgraded prototype and the three existing race cases also passed on both API-probe runners; Quality Checks #455 passed. The Windows workflow overall remained red because the separate legacy production-path HPR-02 test reproduced `FAIL_REDIRECTED_ACQUISITION`.
- The dedicated legacy production-path HPR-02 test still failed with `FAIL_REDIRECTED_ACQUISITION`: the current path-based `RuntimeProcessLock` acquired through the swapped parent junction. This is the expected red security gate and confirms the production vulnerability remains.
- Evidence artifacts: [Windows Smoke Test #286](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50463578327) and [Windows Smoke Test #288](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50464232407).

### Identity hardening verified in run #288

The FileIdInfo upgrade was exercised by both Windows API-probe jobs in run #288. The evidence now records 128-bit file IDs and 64-bit volume serials, with legacy 64-bit file indexes retained as a cross-check. This closes the earlier CI-pending identity-query delta for that tested commit.

### Not yet qualified

- **Trusted volume-root provenance:** the test opens the volume root from a drive-root path. It does not yet prove that the drive/volume mapping was independently selected, authenticated, and matched against a protected provisioning record.
- **Complete reparse-race coverage:** Windows Smoke Test #291 executed the new fixture-root boundary race on both API-probe runners. The race actor replaced the disposable fixture-root name with a junction while the test retained the TEMP parent handle; the parent-relative open returned `0xC000050B` (`STATUS_REPARSE_POINT_ENCOUNTERED`), the parked original identity matched the pre-race child identity, the external target identity differed, no external lock leaf appeared, and the sentinel SHA-256 was unchanged. The earlier `anchor`, `tenant`, and `data` boundary races also passed. The first system path components under the volume root are shared runner infrastructure and are opened/identity-checked, not renamed.
- **Provisioning trust:** no production provisioning-record authentication, stale-record rejection, wrong-volume rejection, or identity-change rejection has been implemented and qualified.
- **ACL enforcement:** runner tests do not establish the target machine's owner/DACL policy or prevent unauthorized principals from modifying provisioned ancestors.
- **API supportability:** the Windows SDK/header evidence and two-runner behavior support the observed native-call behavior, but the formal user-mode supported contract for the exact `NtCreateFile` + `OBJ_DONT_REPARSE` pattern remains a release gate. Do not infer version-independent support from CI success.
- **Filesystem/OS scope:** only the tested GitHub Windows runner configurations and their local NTFS temp volumes are covered. Other Windows builds, architectures, volume layouts, and filesystems remain unqualified.
- **Production integration:** `RuntimeProcessLock.acquire()` remains path-based and demonstrably vulnerable. No production code change is authorized.
- **Lifecycle gates:** local environment preflight, bootstrap, and upgrade smoke tests remain skipped by the repository-variable gate in the cited run.

### Windows Smoke Test #291 – fixture-root race verified

- Tested PR head: `bda5f5e178e4dc10bb4bef0e39837aea34e31597` (workflow merge checkout `c18119f76b16b67b46b52d940bd29b05640071b6`).
- Both HPR-02 API-probe jobs (`windows-2022` and `windows-latest`) completed successfully, including the volume-root traversal prototype and fixture-root boundary race.
- Fixture-root evidence: `PASS_FIXTURE_ROOT_FAIL_CLOSED`; relative-open NTSTATUS `0xC000050B`; original and parked 128-bit file IDs matched; external target file ID differed; `external_lock_exists=false`; sentinel hashes matched.
- The selected Windows regression suite passed 302 tests. The separate legacy production-path HPR-02 test failed as expected with `FAIL_REDIRECTED_ACQUISITION`: `RuntimeProcessLock` acquired through the parent junction and the external lock file existed. This is a production vulnerability, not a false-positive prototype failure.
- Quality Checks #458 passed. Windows Smoke Test #291 overall remains failed because the intentionally red production-path gate failed.
- Evidence: [Windows Smoke Test #291](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50464487597); [Quality Checks #458](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50464487658).

Therefore the prototype has materially improved the test evidence, but this policy does not change HPR-02 status: **FAIL / BLOCKED**.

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
