# HPR-02 Native API Supportability Audit v0.1

**Status:** DOCUMENTATION REVIEW — NOT A PRODUCTION API APPROVAL  
**Reviewed:** 2026-12-19  
**Scope:** User-mode Windows relative file opens, reparse rejection, and the exact native API contract used by the HPR-02 prototypes.  
**Production changes:** None.  
**Decision:** Keep HPR-02 **FAIL / BLOCKED**; do not implement the native backend in `foq6/process_lock.py`.

## 1. Executive finding

The public Microsoft documentation establishes the individual concepts that HPR-02 needs:

- User-mode `NtCreateFile` accepts an `OBJECT_ATTRIBUTES` structure.
- A non-NULL `RootDirectory` can be a directory handle obtained by a prior `NtCreateFile`, and `ObjectName` is interpreted relative to that directory.
- The general `OBJECT_ATTRIBUTES` reference defines `OBJ_DONT_REPARSE` as preventing reparse traversal during parsing and describes `STATUS_REPARSE_POINT_ENCOUNTERED` on detection.

However, the user-mode `NtCreateFile` page describes the `Attributes` member more narrowly as zero or `OBJ_CASE_INSENSITIVE`. Microsoft's published pages therefore do not unambiguously establish the exact combination required by this prototype: user-mode `NtCreateFile` + filesystem directory `RootDirectory` + `OBJ_DONT_REPARSE`.

A Microsoft Q&A moderator response dated 2026-11-02 explicitly advises not treating that exact combination as a fully documented, version-stable user-mode security contract. This is stronger than a generic absence of documentation, but it is still a Q&A clarification rather than a normative API specification.

**Qualification decision:** The combination remains **UNQUALIFIED** for production. Successful CI observations are useful empirical compatibility evidence only. No fallback to pathname opens is permitted if the native operation fails or is unavailable.

## 2. Source-by-source contract

### 2.1 User-mode NtCreateFile

Microsoft's Win32 `NtCreateFile` reference documents:

- `ObjectAttributes` as an `OBJECT_ATTRIBUTES` input.
- `RootDirectory` as an optional directory handle obtained by a preceding `NtCreateFile`.
- A non-NULL `RootDirectory` makes `ObjectName` relative to that directory.
- The page's `Attributes` description lists zero or `OBJ_CASE_INSENSITIVE`.

Source: https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile

This supports the relative-directory-handle concept. It does not clearly enumerate `OBJ_DONT_REPARSE` as an accepted user-mode attribute for this function.

### 2.2 General OBJECT_ATTRIBUTES definition

Microsoft's `OBJECT_ATTRIBUTES` reference defines:

- `RootDirectory`: if non-NULL, a handle to the root directory for relative name resolution.
- `OBJ_DONT_REPARSE`: no reparse points are followed while parsing the associated object name; encountering one results in `STATUS_REPARSE_POINT_ENCOUNTERED`.

Source: https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes

This establishes the general structure semantics. It does not, by itself, settle the narrower user-mode `NtCreateFile` parameter documentation.

### 2.3 Microsoft Q&A clarification

A Microsoft moderator response on 2026-11-02 reviewed the two pages above and concluded that the exact combination should not be treated as a fully documented, version-stable user-mode security contract because the `NtCreateFile` page lists a narrower set of `Attributes` values.

Source: https://learn.microsoft.com/en-us/answers/questions/6056645/does-user-mode-ntcreatefile-support-obj-dont-repar

A separate Microsoft Q&A response dated 2026-10-28 similarly says the references do not clearly resolve whether the narrower list is an intentional restriction or a documentation omission.

Source: https://learn.microsoft.com/en-us/answers/questions/6052628/documented-user-mode-ntcreatefile-contract-for-fil

These responses are authoritative enough to preserve the ambiguity as a release blocker, but they do not constitute a formal compatibility guarantee.

### 2.4 User-mode Native System Services

Microsoft explains that user-mode applications can access native system services through system calls, and that user-mode calls should use the `Nt` prefix. It also notes that typical user-mode applications usually call Win32 APIs instead.

Source: https://learn.microsoft.com/en-us/windows-hardware/drivers/kernel/using-nt-and-zw-versions-of-the-native-system-services-routines

This explains the user-mode calling convention. It does not make every native parameter combination a supported, version-stable application contract.

## 3. HPR-02 evidence classification

| Claim | Evidence | Status |
|---|---|---|
| Relative name resolution from a directory handle is documented | User-mode `NtCreateFile` reference describes non-NULL `RootDirectory` | DOCUMENTED CONCEPT |
| `OBJ_DONT_REPARSE` semantics are documented generally | `OBJECT_ATTRIBUTES` reference | DOCUMENTED STRUCT SEMANTICS |
| Exact user-mode combination of `NtCreateFile` + filesystem `RootDirectory` + `OBJ_DONT_REPARSE` is a stable supported contract | Function page's narrower Attributes description and Microsoft Q&A clarification | UNRESOLVED / NOT QUALIFIED |
| The prototype works on tested hosted Windows images | Repository Windows CI evidence | EMPIRICAL ONLY |
| The prototype is supported across Windows versions/filesystems/architectures | No complete authoritative compatibility matrix | NOT QUALIFIED |
| Safe initial anchor acquisition is established | Separate TA-01 gate remains open | NOT QUALIFIED |
| Production `RuntimeProcessLock.acquire()` is safe | Dedicated hostile race still reports `FAIL_REDIRECTED_ACQUISITION` | FAIL |

## 4. Production policy

Until the API contract is resolved:

1. Do not ship this exact `OBJ_DONT_REPARSE` + relative `RootDirectory` combination as the sole production security boundary.
2. Do not infer support from successful runs on Windows Server 2025 / Windows 11 or NTFS alone.
3. Do not silently retry with `OBJ_DONT_REPARSE` removed.
4. Do not fall back to `Path.resolve()`, `open(path)`, or any other pathname-based lock-leaf open.
5. On an unsupported or ambiguous status, fail closed with a typed diagnostic.
6. Keep the API decision separate from trusted-anchor authentication, ACL authorization, share-mode compatibility, and production integration; passing one does not pass the others.

## 5. Evidence needed to close the supportability gate

At least one of the following is required before production approval:

- A normative Microsoft API specification or written Microsoft support statement explicitly covering user-mode `NtCreateFile` with a filesystem directory `RootDirectory` and `OBJ_DONT_REPARSE`, including the relevant Windows support range; or
- A reviewed alternative based on documented Win32 APIs that provides the same complete-chain, no-reparse and race-resistant guarantees without a pathname fallback.

Any proposed alternative must still prove:
- initial trusted-anchor provenance;
- component-by-component relative opens;
- reparse rejection at every boundary;
- retained parent-handle continuity;
- leaf creation and metadata I/O on the same handle;
- share-mode compatibility with SQLite, updater publication, backup and recovery;
- unchanged production hostile-race test passes on the declared support matrix.

A test result cannot substitute for the missing support contract.

## 6. Next permitted work

Permitted:
- Continue test-only API probes and preserve raw NTSTATUS / Win32 error evidence.
- Compare documented Win32 alternatives against the full HPR-02 invariants.
- Keep a platform/filesystem support matrix with UNKNOWN entries where evidence is absent.
- Continue trusted-anchor and effective-access design review without provisioning real user data.

Not permitted:
- Modify `foq6/process_lock.py`.
- Add a pathname fallback.
- Weaken or skip the production race.
- Claim production readiness or merge the qualification PR.

**Current disposition: API supportability OPEN; HPR-02 FAIL / BLOCKED.**


## 7. CI evidence update — exact commit e3cbf3e6 / Windows Smoke Test #382

**Commit:** `e3cbf3e6a68118bce6b00c36e2b5313a3c5101ee`  
**Windows Smoke Test run:** [50496064045](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496064045)  
**Quality Checks run:** [50496064055](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496064055)

Results on this exact head:

- Quality Checks: **SUCCESS**.
- HPR-02 API probe on `windows-latest`: **SUCCESS**.
- HPR-02 API probe on `windows-2022`: **SUCCESS**.
- Windows Python 3.12 storage/recovery job: **FAILURE**, solely because the mandatory production parent-directory junction race failed.
- The unchanged production test `test_parent_junction_swap_before_path_open_fails_closed` reported `FAIL_REDIRECTED_ACQUISITION`; the runtime acquired through the substituted parent junction and the external lock leaf existed. The sentinel remained byte-for-byte unchanged. This is a confirmed production-path security failure, not a flaky or infrastructure-only failure.
- The test-only token acquisition probe completed, but its own report says `TOKEN_ACQUIRED_AND_DUPLICATED; ACCESSCHECK_AND_TOKEN_METADATA_QUALIFICATION_REMAIN_OPEN`. An injected thread-token access-denied case correctly remained `UNKNOWN` and did not fall back to the process token.
- The native AccessCheck spike reported `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED` / `UNKNOWN`; owner SID was not obtained, and token groups, restricted SIDs, integrity level, privileges, Authz comparison and race resistance remain unqualified.
- Other later workflow steps continued after the dedicated race failed, but their success does not override the failed security gate.

**Disposition:** no production implementation change, no pathname fallback, no weakening or skipping of the race, no merge or rollout. HPR-02 remains **FAIL / BLOCKED**. This CI run confirms the native prototype probes execute on both hosted Windows images; it does not resolve the documented supportability ambiguity or establish trusted-anchor / effective-access security.


## 8. CI evidence update — exact commit 35f63970 / Windows Smoke Test #401

**Commit:** 35f63970abf4359b8fbb4fbd7c46b16fb4118486  
**Windows Smoke Test:** [50496222657](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496222657) — **FAILURE**  
**Quality Checks:** [50496222694](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496222694) — **SUCCESS**

- Both isolated API-probe jobs passed, and the 389-test regression/recovery suite passed.
- The mandatory production parent-junction race still failed as FAIL_REDIRECTED_ACQUISITION; no API-probe or regression result changes that outcome.
- The integrated relative-open chain and same-handle lock metadata prototype passed on the hosted runner. This remains empirical test-only evidence and does not qualify trusted-anchor provisioning or production use.
- Native cross-directory rename evidence is mixed: native NtSetInformationFile(FileRenameInformation) with a distinct target directory handle passed, while tested Win32 relative/cross-directory SetFileInformationByHandle layouts returned WinError 87 / UNKNOWN. This does not yet establish a documented, supported Win32 replacement.
- Token acquisition and native AccessCheck remain UNKNOWN / incomplete. The AccessCheck probe did not obtain owner SID and has not qualified group attributes, restricted SIDs, integrity, privileges or Authz equivalence.
- NTFS file-flush/replace/crash-recovery smoke checks passed, but overall target qualification remains UNKNOWN and power-loss durability is not tested.

**Disposition unchanged:** API supportability OPEN; trusted-anchor and effective-access qualification OPEN; production race FAIL; HPR-02 BLOCKED. Do not modify production lock code, add pathname fallback, weaken the race, merge, or roll out.

## 9. CI evidence update — exact commit 6d91feb / Windows Smoke Test #402

**Windows Smoke Test:** [50496443734](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496443734) — **FAILURE**  
**Quality Checks:** [50496443710](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496443710) — **SUCCESS**

- Both API-probe runners passed; 389 Windows regression/recovery tests passed.
- Production parent-junction race remains FAIL_REDIRECTED_ACQUISITION; the external lock leaf existed during acquisition and after release. The sentinel was unchanged and evidence retained.
- Expanded test-only root-relative handle-chain, per-boundary junction race, reparse rejection, lock-leaf same-handle metadata, byte-range locking, process contention and storage compatibility probes passed.
- Token qualification remains UNKNOWN (no thread token in the real runner context; process primary token observation only; fail-closed seams tested).
- Native AccessCheck remains UNKNOWN / NOT QUALIFIED; owner SID and full token/ACL/Authz requirements remain incomplete.
- NTFS durability smoke overall status is UNKNOWN; power-loss durability is not simulated.

**Disposition:** This empirical evidence does not qualify the native API contract or trusted-anchor provisioning, and it does not fix production RuntimeProcessLock. HPR-02 remains FAIL / BLOCKED; no production integration, pathname fallback, test relaxation, merge or rollout.

## 10. CI evidence update — exact commit e96f4ff / Windows Smoke Test #403

**Windows Smoke Test:** [50496571528](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496571528) — **FAILURE**  
**Quality Checks:** [50496571231](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496571231) — **SUCCESS**

- Production parent-junction race failed again as FAIL_REDIRECTED_ACQUISITION; the external lock leaf existed during and after release. Sentinel bytes/hash remained unchanged.
- Both Windows API probe jobs passed and 389 regression/recovery tests passed.
- Root-relative handle-chain, per-boundary reparse-race, same-handle lock metadata, contention/share-mode and storage compatibility prototypes passed in disposable runner fixtures only.
- Native rename API evidence remains mixed: NtSetInformationFile relative rename passed, tested Win32 SetFileInformationByHandle layouts returned WinError 87 / UNKNOWN.
- Token acquisition is UNKNOWN because no thread token was present; process primary token data was observed, but it does not qualify production impersonation behavior. Native AccessCheck remains UNKNOWN despite sample granted operations because owner SID and full token/ACL/Authz semantics are incomplete.
- NTFS durability overall is UNKNOWN; power-loss durability is not simulated.

**Disposition:** This run does not close the API, anchor, effective-access, durability or production-race gates. HPR-02 remains FAIL / BLOCKED. No production integration, pathname fallback, test relaxation, merge or rollout.

## 11. Reassessment: native handle-relative rename contract

The native rename result needs a more precise supportability classification than simply calling it an undocumented API.

### 11.1 What Microsoft documents

Microsoft publishes an `NtSetInformationFile` reference in the Windows driver DDI documentation. It identifies `FileRenameInformation (10)`, describes the source file handle, information buffer and information class, and states that the caller must hold DELETE access on the source file for this operation. Its remarks explicitly say that when the call occurs in user mode, the `NtSetInformationFile` name is used rather than `ZwSetInformationFile`.

Microsoft's `FILE_RENAME_INFORMATION` reference documents the target `RootDirectory` handle, the relative target-name form, and the required source DELETE access plus appropriate access to create the target entry. It also describes same-volume constraints and replacement behavior. It recommends opening the target `RootDirectory` with only TRAVERSE | READ_ATTRIBUTES to avoid a sharing conflict with the internal target open.

Sources:
- https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntsetinformationfile
- https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information

The Win32 counterpart is separately documented: `SetFileInformationByHandle` accepts `FILE_RENAME_INFO`, and the Win32 structure reference permits a non-NULL `RootDirectory` for relative target resolution:
- https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-setfileinformationbyhandle
- https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info

### 11.2 What the current evidence does not establish

The native DDI documentation is stronger than an undocumented-structure inference: it explicitly describes the native operation and its user-mode `Nt` naming convention. However, the page is published as a driver DDI, lists WDK/kernel-oriented header and library requirements, and does not provide a complete user-mode application support statement or a version/filesystem compatibility guarantee for a Python process resolving the export from `ntdll.dll`.

Accordingly, the evidence classifications are now:

| Claim | Evidence | Status |
|---|---|---|
| Native rename class 10 and `FILE_RENAME_INFORMATION` layout/semantics are documented | Microsoft `NtSetInformationFile` and `FILE_RENAME_INFORMATION` references | DOCUMENTED NATIVE CONTRACT |
| The documentation contemplates a user-mode caller using the `Nt` name | `NtSetInformationFile` remarks | DOCUMENTED USER-MODE NAMING |
| A supported, version-stable user-mode application contract for dynamically calling `NtSetInformationFile` through `ntdll.dll` is established | No explicit application API support matrix or user-mode compatibility guarantee in the cited references | NOT QUALIFIED |
| The probe's same-directory and cross-directory operations work on tested hosted Windows images | Disposable CI evidence; target reopened by handle and file identity matched | EMPIRICAL ONLY |
| Native rename is safe under hostile target-directory replacement, ACL changes, process interruption, and production updater lifecycle | No complete adversarial or production integration qualification | NOT QUALIFIED |

This distinction matters: the probe's success is not evidence that the operation is wholly undocumented, but neither does the DDI page alone approve this user-mode production dependency. Do not silently promote the empirical probe to a supported application API.

### 11.3 Required follow-up before selecting a publication backend

1. Obtain a Microsoft support statement or other authoritative clarification specifically covering user-mode application use of `NtSetInformationFile` via `ntdll.dll`, the supported Windows builds, and filesystem scope; alternatively select a fully documented Win32 route.
2. Keep the source handle opened with the documented DELETE right and qualify the exact target-directory access mask and share mode against updater staging, replace, rollback, backup and recovery.
3. Test destination-exists behavior for both replace and no-replace modes, including open destination handles, read-only files, directories, hard links, and reparse points.
4. Verify the returned NTSTATUS and `IO_STATUS_BLOCK.Status`, then reopen the published leaf relative to the retained target handle and compare volume + file ID with the original source handle.
5. Test same-volume rejection, cross-directory publication, interruption before/after rename, and deterministic replacement of the visible target pathname while the target directory handle remains retained.
6. Preserve the independent `NtCreateFile` + `OBJ_DONT_REPARSE` supportability question. Resolving rename semantics does not resolve the directory traversal API contract or trusted-anchor authentication.

**Decision:** Native handle-relative rename is a documented-semantic candidate with an unresolved user-mode supportability gate. It remains test-only. No production updater or `RuntimeProcessLock` integration is authorized.


## 12. Alternative final-component inspection route — FILE_OPEN_REPARSE_POINT (2026-12-21)

A separate test-only probe was added in `tests/test_windows_hpr02_volume_root_relative_prototype.py` to compare a route that does not pass `OBJ_DONT_REPARSE` and does not combine `FILE_DIRECTORY_FILE` with `FILE_OPEN_REPARSE_POINT`.

### 12.1 Documentation reconciliation

The current Microsoft user-mode `NtCreateFile (winternl.h)` reference states that:

- `NtCreateFile` is the user-mode equivalent of the WDK `ZwCreateFile` function.
- A non-NULL `OBJECT_ATTRIBUTES.RootDirectory` is a directory handle obtained by a preceding `NtCreateFile`, and the object name is relative to it.
- The documented `Attributes` values are zero or `OBJ_CASE_INSENSITIVE` (the page does not list `OBJ_DONT_REPARSE`).
- The page says not to specify FILE_READ_DATA, FILE_WRITE_DATA, FILE_APPEND_DATA or FILE_EXECUTE when opening a directory; it does not prohibit FILE_READ_ATTRIBUTES for directory inspection.

The general `OBJECT_ATTRIBUTES` page separately documents `OBJ_DONT_REPARSE`, but this does not remove the narrower function-page ambiguity already recorded in sections 1–3.

A Microsoft external moderator response dated 2026-11-03 further distinguishes the supported pieces: the individual parameters `OBJ_CASE_INSENSITIVE`, `FILE_READ_ATTRIBUTES`, `FILE_OPEN`, and `FILE_OPEN_REPARSE_POINT` are consistent with the user-mode function documentation when neither `FILE_DIRECTORY_FILE` nor `FILE_NON_DIRECTORY_FILE` is specified. The returned handle does not itself enforce that the object is a directory; the caller must inspect the handle attributes. With `FILE_OPEN_REPARSE_POINT`, the final reparse-point component is opened directly rather than following normal reparse processing. A handle may be reused as `RootDirectory` only after confirming it is a directory and not a reparse point. The moderator also states that the published material does not provide a single normative guarantee for the exact combination across all Windows versions, filesystems and filter drivers; a Microsoft Support case is the route for a formal support statement.

Sources:
- Microsoft Learn, [NtCreateFile (winternl.h)](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile).
- Microsoft Learn, [OBJECT_ATTRIBUTES (ntdef.h)](https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes).
- Microsoft Q&A, [Is NtCreateFile with FILE_OPEN_REPARSE_POINT supported for relative directory opens on Windows 11?](https://learn.microsoft.com/en-us/answers/questions/6059405/is-ntcreatefile-with-file-open-reparse-point-suppo), moderator response 2026-11-03.

### 12.2 Test-only empirical result

Exact PR #57 head `1278f8993543003f57b9e9940a10d2a94c4307a2`, Windows Smoke Test run #50729516315:

- `windows-2022`: the new `test_relative_file_open_reparse_point_opens_link_itself_for_handle_inspection` passed. Evidence: normal directory and nested child opens returned NTSTATUS `0x00000000`; after a deterministic actor replaced the visible child with a junction, the relative open returned `0x00000000`, and the opened handle reported `FILE_ATTRIBUTE_REPARSE_POINT` with tag `0xA0000003` (mount-point junction). The external lock was absent and the sentinel SHA-256 was unchanged.
- `windows-latest`: the same test passed with the same result: ordinary/nested relative opens succeeded, the opened junction handle reported reparse tag `0xA0000003`, no external lock was created, and the sentinel hash remained unchanged.
- Both API-probe jobs completed SUCCESS; Quality Checks for this exact head completed SUCCESS. The Windows storage/recovery job still separately fails the unchanged production parent-junction race.
- The probe now emits `HPR02_FILE_OPEN_REPARSE_POINT_EVIDENCE` and preserves a success evidence JSON file in the traversal artifact directory.

This result supports a promising alternative *inspection mechanism* for the final component. It does not establish that every intermediate component, filter-driver reparse implementation, cloud/offline file, or supported Windows/filesystem combination has identical behavior. It does not replace the need for restrictive ancestor pinning, trusted-anchor authentication, ACL authorization, API supportability review, and actual production integration. In particular, do not treat this two-runner result as a blanket API support guarantee or change the existing production path on its basis.

### 12.3 Follow-up qualification boundary

1. Compare this final-component open-and-inspect approach with the existing `OBJ_DONT_REPARSE` approach at each parent/child boundary, including junction, symlink, mount point and dangling reparse cases supported by the fixture.
2. Confirm that no reparse handle is ever reused as `RootDirectory`; only verified ordinary directory handles may advance the chain.
3. Preserve exact NTSTATUS, `IO_STATUS_BLOCK.Status`, attributes, reparse tag, volume + 128-bit file ID, and actor/sentinel evidence.
4. Obtain authoritative Microsoft support clarification for the precise user-mode API combination and declared Windows/filesystem/filter matrix before any production dependency is selected.

**Decision:** this alternative probe is **PASS on the two tested disposable Windows runners**, while the broad API supportability gate remains **NOT QUALIFIED**. HPR-02 remains **FAIL / BLOCKED** due the independently reproducible production pathname race. No production edit, pathname fallback, race-test relaxation, merge or rollout is authorized.

### 12.4 Directory symlink and dangling-symlink probes — exact head 758b801b

The test-only fixture was extended to create (a) a directory symbolic link to an existing external target and (b) a directory symbolic link whose target does not exist. Both entries were opened relative to a retained ordinary parent handle with the same final-component FILE_OPEN_REPARSE_POINT inspection route.

Evidence from Windows Smoke Test run #50745680151:

- windows-2022: both relative opens returned NTSTATUS 0x00000000; both returned handles reported FILE_ATTRIBUTE_REPARSE_POINT and tag 0xA000000C (IO_REPARSE_TAG_SYMLINK). The ordinary-directory RootDirectory guard rejected both handles. Neither handle was reused as RootDirectory; no external lock appeared; sentinel SHA-256 was identical before, after, and after cleanup.
- windows-latest: the same two tests passed with the same NTSTATUS and reparse-tag classification; both handles were rejected by the RootDirectory guard; no external lock appeared; sentinel SHA-256 remained unchanged.
- The Windows API-probe jobs completed SUCCESS on both runners, and Quality Checks for exact head 758b801b9152f1a5389705e96210e688f143e4d8 completed SUCCESS.

These results add empirical coverage for live and dangling directory symbolic links on the hosted NTFS fixtures. They remain test-only, and do not establish behavior for all reparse tags, filesystems, Windows builds or minifilter stacks.

**Important distinction — actual volume mount point not yet tested:** a junction and a volume mount point both use the mount-point reparse tag 0xA0000003, but tag equality alone does not prove that a fixture is a volume mount point. The current junction test does not create a separate volume-GUID mount point or inspect its mount-point substitute name. Therefore the follow-up item in 12.3 covering volume mount points remains OPEN; do not report it as passed.

### 12.5 Updated decision

The alternative final-component inspection prototype now has empirical PASS evidence for a junction, a live directory symlink, and a dangling directory symlink on two disposable hosted Windows runners. It still lacks a true volume-GUID mount-point fixture, authoritative API supportability confirmation, and production integration. HPR-02 remains **FAIL / BLOCKED** because the production parent-directory junction race is still independently failing. No production code change, pathname fallback, race-test relaxation, merge or rollout is authorized.

## 12.6 CI recheck — exact PR head 8c3f58c2 / run 50747818467

**PR head:** `8c3f58c2a7b32b6ee86a81030e40aed71d9faa94`  
**Windows Smoke Test:** [50747818467](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50747818467) — **FAILURE**  
**Quality Checks:** [50747818346](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50747818346) — **SUCCESS**

Evidence from the completed jobs:

- The unchanged production test `test_parent_junction_swap_before_path_open_fails_closed` again reported `FAIL_REDIRECTED_ACQUISITION`. Its assertion states that `RuntimeProcessLock` acquired through the substituted parent junction. The external-target fixture and evidence were preserved. This is the mandatory production security gate and remains failed.
- The Windows storage/recovery job continued after that gate: the regression/recovery suite reported **398 tests OK**; the later disposable-runner NTFS, token, and AccessCheck steps completed according to their individual job-step outcomes. Their success does not override the failed production race.
- Both isolated API-probe jobs completed **SUCCESS**: `windows-latest` job 156597562270 and `windows-2022` job 156597562274.
- On both API runners, `HPR02_FILE_OPEN_REPARSE_POINT_EVIDENCE` reported `PASS_OPENED_REPARSE_OBJECT_AND_DETECTED_TAG` for the junction fixture, with NTSTATUS `0x00000000`, reparse tag `0xA0000003`, no external lock, and unchanged sentinel hash.
- On both API runners, `HPR02_SYMLINK_REPARSE_EVIDENCE` reported `PASS_LIVE_AND_DANGLING_SYMLINK_OBJECTS_OPENED_AND_TAGGED`. Both live and dangling directory symlink handles reported tag `0xA000000C`; the RootDirectory reuse guard rejected both, neither handle was reused, no external lock appeared, and the sentinel hash remained unchanged.

**Qualification boundary unchanged:** these are disposable-fixture, test-only observations. They do not test a true volume-GUID mount point, establish normative API supportability, authenticate a trusted anchor, or repair the production `RuntimeProcessLock` path.

**Decision:** Quality Checks and the two API-probe jobs pass; the production race gate fails. HPR-02 remains **FAIL / BLOCKED**. PR #57 remains Draft/Open. No production edits, pathname fallback, race-test relaxation, merge, or rollout.
