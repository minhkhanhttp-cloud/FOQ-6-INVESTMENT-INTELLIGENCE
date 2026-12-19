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

## 7. P0 capability probe result (Windows Smoke Test #159)

The P0 step was deliberately configured with `if: always()` so it runs after the HPR-02 test fails. On GitHub-hosted `Windows-2025Server-10.0.26100`, Python 3.12.10 x64, the disposable probe reported:

- `NtCreateFile` using a retained directory handle as `OBJECT_ATTRIBUTES.RootDirectory` opened a single-component leaf; `GetFileInformationByHandleEx(FileIdInfo)` and `FlushFileBuffers` succeeded.
- Native `NtSetInformationFile(FileRenameInformation=10)` renamed/replaced a disposable target using the retained directory handle; reopening the target relative to that handle produced the same volume/file ID as the source handle.
- Win32 `SetFileInformationByHandle(FileRenameInfo=3)` returned `ERROR_INVALID_PARAMETER (87)` in this probe. This is **UNKNOWN**, not evidence that the Win32 API cannot support relative rename; the structure/buffer and call contract need separate review.
- The probe's `overall_status=PASS` means only that the native relative-open + identity + flush + native rename capability path succeeded on this one runner. It does not qualify hostile races, directory-handle acquisition, supported OS coverage, or production readiness.
- HPR-02 in the same run remained `FAIL_REDIRECTED_ACQUISITION`; the fixture artifact uploaded successfully. Quality Checks #323 passed.

Run: [Windows Smoke Test #159](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50449498967). Artifact: `hpr02-windows-fixture-50449498967`, ID `17294475233`, retained through 2027-01-02.

### API supportability boundary

Microsoft's user-mode `NtCreateFile` documentation expressly describes `RootDirectory`-relative names and `FILE_OPEN_REPARSE_POINT`, but its documented `OBJECT_ATTRIBUTES.Attributes` values are narrower than the general `OBJECT_ATTRIBUTES` page's `OBJ_DONT_REPARSE` description. The exact user-mode combination must therefore not be assumed to have a fully specified contract across supported Windows versions/filesystems. The published `NtSetInformationFile` documentation is a WDK/driver DDI page; a successful call from this user-mode probe is an observation, not by itself a supported public user-mode API guarantee.

References:
- [NtCreateFile (Win32 apps)](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile)
- [OBJECT_ATTRIBUTES](https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes)
- [NtSetInformationFile (WDK)](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/content/ntifs/nf-ntifs-ntsetinformationfile)
- [FILE_RENAME_INFORMATION (WDK)](https://learn.microsoft.com/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information)

**Decision:** retain native relative open as a research candidate, not a production implementation decision. Before any runtime edit, separately qualify (1) safe initial directory acquisition and ancestor traversal, (2) no-reparse behavior for each component, (3) directory handle granted rights/share modes and rename/delete resistance, (4) Win32 rename structure behavior, (5) OS/filesystem matrix, and (6) a deterministic HPR-02 regression against the eventual implementation. No runtime changes are authorized by this result.

### Win32 rename A/B probe (Windows Smoke Test #161)

A controlled A/B was added to separate the Win32 structure from the relative-root behavior:

- Win32 `SetFileInformationByHandle(FileRenameInfo=3)` with `RootDirectory=NULL` and an absolute disposable target path: **PASS**; reopened target File ID matched the source.
- Same Win32 API with a non-null retained directory handle and a simple relative target name: **UNKNOWN**, `ERROR_INVALID_PARAMETER (87)`.
- Native `NtSetInformationFile(FileRenameInformation=10)` with the same retained directory handle: **PASS**; target File ID matched source.

The absolute-path success makes a general malformed-buffer or missing source DELETE-access explanation less likely, but does not prove the precise cause of error 87. Microsoft’s Win32 `FILE_RENAME_INFO` documentation explicitly allows a non-null `RootDirectory` handle when `FileName` is relative, and `SetFileInformationByHandle` is a documented Win32 API. The relative-call failure therefore remains an unresolved implementation/handle/parameter discrepancy, not a documented prohibition.

The next isolated probe removes target replacement as a variable by using a nonexistent relative target and `ReplaceIfExists=FALSE`. If it still fails, test a directory handle opened through `NtCreateFile` (rather than `CreateFileW`) and capture the exact handle access/share flags and buffer bytes. Do not adopt a path-based fallback as a remediation.

Reference: [Win32 FILE_RENAME_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info) and [SetFileInformationByHandle](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-setfileinformationbyhandle).

### Win32 relative-target no-replace result (Windows Smoke Test #160)

The probe was tightened so the Win32 relative target did not exist and `ReplaceIfExists=FALSE`. This removed target replacement as a confounding variable. On Windows Server 2025 build 26100 / Python 3.12.10 x64:

- Win32 absolute target + `RootDirectory=NULL`: **PASS**.
- Win32 simple relative target + retained `CreateFileW` directory handle + `ReplaceIfExists=FALSE`: **UNKNOWN**, `ERROR_INVALID_PARAMETER (87)`.
- Native `NtSetInformationFile` relative rename: **PASS**.

Therefore, target-exists/replacement semantics do not explain the Win32 relative failure. The documented Win32 contract permits a non-null `RootDirectory` for a relative name, so error 87 is still unexplained. Do not record the Win32 relative form as unsupported.

A next A/B now opens a second disposable directory handle using `NtCreateFile(FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT)`, with the same directory access/share mask, then repeats the Win32 relative rename against that handle. This isolates whether the issue is associated with the directory handle provenance/type rather than the rename buffer or relative-name semantics. The test also retains the native `NtSetInformationFile` control. No runtime change follows from this probe.

The run's P0 capability result was PASS; HPR-02 itself remained FAIL and its evidence artifact uploaded. [Windows Smoke Test #160](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50449894025), [artifact](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50449894025/artifacts/17294665160).

Microsoft's Win32 contract explicitly says a non-null `RootDirectory` may resolve a relative `FileName`; `FileNameLength` is measured in bytes and does not require a terminating null. `SetFileInformationByHandle` requires suitable access on the source handle. The docs do not identify which member caused error 87:
- [FILE_RENAME_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info)
- [SetFileInformationByHandle](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-setfileinformationbyhandle)

### Directory-handle provenance A/B result (Windows Smoke Test #167)

The follow-up probe opened a second disposable directory handle using `NtCreateFile(FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT)`, with the same access/share mask as the `CreateFileW` directory handle. The relative target was absent and `ReplaceIfExists=FALSE`.

Observed on Windows Server 2025 build 26100 / Python 3.12.10 x64:

- Win32 `SetFileInformationByHandle(FileRenameInfo=3)` with the original `CreateFileW` directory handle: **UNKNOWN**, error 87.
- The same Win32 call with the directory handle returned by `NtCreateFile`: **UNKNOWN**, error 87. Directory open itself returned NTSTATUS `0x00000000`.
- Native `NtSetInformationFile(FileRenameInformation=10)` with the original retained directory handle: **PASS**, NTSTATUS `0x00000000`, target File ID matched source.
- Absolute Win32 rename with `RootDirectory=NULL`: **PASS**.

This rules out only the simple hypothesis that Win32 error 87 was caused solely by the directory handle having been obtained through `CreateFileW`. It does not identify the rejected Win32 parameter. The probe did not capture the underlying NTSTATUS from inside the Win32 wrapper. Keep the Win32 relative form **UNKNOWN**.

The API documentation states that `RootDirectory` may be a directory handle for a relative name and that the filename length is in bytes; error 87 alone is insufficient to claim the documented form is unsupported. A next diagnostic should capture exact FILE_RENAME_INFO buffer bytes/offsets and call-level inputs, then if needed use debugger/API tracing to observe the lower-level NTSTATUS. Do not change production runtime based on this one-host observation.

Run: [Windows Smoke Test #167](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50454358709). Artifact: [HPR-02 evidence #167](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50454358709/artifacts/17296022641). HPR-02 remained **FAIL_REDIRECTED_ACQUISITION** and the artifact uploaded successfully.

### Windows Smoke Test #172 – independent test execution

The workflow was refined so independent checks continue after the dedicated HPR-02 failure, but only when dependency installation succeeded. The HPR-02 artifact-upload step remains unconditional. The general regression runner excludes only `test_windows_hpr02_race`, which is executed separately as the dedicated red gate.

Verified on Windows Server 2025 build 26100 / Python 3.12.10 x64:

- HPR-02: **FAIL_REDIRECTED_ACQUISITION**. Evidence reports `external_lock_exists=true` and `external_lock_exists_after_release=true`; sentinel bytes remain unchanged. Artifact [#172](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50454622183/artifacts/17295344670).
- General regression: **279 tests passed**; exactly one HPR-02 test was excluded and run separately. No HPR-02 assertion was weakened.
- Synthetic SQLite footprint: step passed.
- Read-only ACL inventory: step passed.
- Native AccessCheck prototype: step executed, but report status remains **UNKNOWN / NOT QUALIFIED**. It is not a production access gate.
- P0: relative `NtCreateFile` open, identity query, flush, and native relative rename passed on the disposable runner. Win32 relative rename remained UNKNOWN/error 87 with both `CreateFileW` and `NtCreateFile` directory handles; absolute Win32 rename passed.
- NTFS: file flush, same-volume atomic replace, process-termination-before/after-replace recovery, committed SQLite WAL recovery, and directory-entry flush reported PASS. Actual power-loss durability remains **UNKNOWN**; process termination is not a power-loss test.
- Lifecycle preflight/bootstrap/upgrade-guard tests were skipped because the repository variable gate was not enabled.
- Quality Checks #339 passed. The Windows job remains failed because the dedicated HPR-02 test correctly preserves the reproduced runtime defect.

### Next Win32 diagnostic

The P0 probe now adds a `RootDirectory=NULL` + simple relative leaf control while the process current directory is temporarily set to the disposable fixture directory. This distinguishes whether Win32 rejects relative leaf names generally or specifically rejects the non-null `RootDirectory` form. On every Win32 failure it records the raw `FILE_RENAME_INFO` bytes, field offsets, buffer length, filename byte length, replace flag, and directory handle value. The working directory is restored in a `finally` block. This remains a diagnostic-only fixture; it does not change production code or introduce a path-based fallback.

### Windows Smoke Test #174 – Win32 RootDirectory isolated

The added current-directory control produced the decisive diagnostic split on Windows Server 2025 build 26100 / Python 3.12.10 x64:

- Win32 `RootDirectory=NULL` + absolute target: **PASS**.
- Win32 `RootDirectory=NULL` + simple relative leaf while CWD was temporarily the disposable fixture directory: **PASS**.
- Win32 non-null `RootDirectory` + the same simple relative-leaf form: **UNKNOWN**, `ERROR_INVALID_PARAMETER (87)`, for both a `CreateFileW`-opened and an `NtCreateFile`-opened directory handle.
- Native `NtSetInformationFile(FileRenameInformation=10)` + non-null directory handle + relative leaf: **PASS**, file identity preserved.

The failing Win32 call now records raw buffer evidence. Example from #174:
- `RootDirectory` offset 8, value 628 (`0x274`) for the first relative test.
- `FileNameLength` offset 16, value 50 bytes.
- `FileName` offset 20.
- `FILE_RENAME_INFO` structure size 24 bytes; submitted buffer size 72 bytes, including the UTF-16 terminator.
- The raw bytes show the non-null handle in the expected field and the expected UTF-16 simple leaf. The second directory-handle provenance test independently had the same error 87.

This isolates the observed difference to the non-null `RootDirectory` field in the Win32 call path on this runner. It does **not** prove that Windows generally rejects the documented form: Microsoft's Win32 documentation explicitly permits a directory handle for relative names. It also does not reveal which lower-level parameter/status is responsible. Keep this result **UNKNOWN**, not an API-contract conclusion. Native relative rename remains a research candidate only; no production code change is authorized.

The control changes only the disposable process current directory and restores it in `finally`. It does not provide a secure remediation because current-directory-relative path resolution is mutable and not handle-anchored.

Run: [Windows Smoke Test #174](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50454845021). HPR-02 still reported `FAIL_REDIRECTED_ACQUISITION`; artifact [#174](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50454845021/artifacts/17296540929). General regression passed 279 tests with only the separately executed HPR-02 module excluded. Quality Checks #341 passed.

### Next public Win32 API candidate: FileRenameInfoEx

Microsoft documents `FileRenameInfoEx` as a `FILE_INFO_BY_HANDLE_CLASS` value and states that the `Flags` union member of `FILE_RENAME_INFO` is used for that class. The same structure documentation allows a non-null `RootDirectory` when `FileName` is relative. This is a public Win32 API candidate distinct from the native `NtSetInformationFile` research path:
- [FILE_INFO_BY_HANDLE_CLASS](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ne-minwinbase-file_info_by_handle_class)
- [FILE_RENAME_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info)

The P0 probe now tests `SetFileInformationByHandle(FileRenameInfoEx=22)` with flags=0, a non-null directory handle, and an absent simple relative target. It records the exact buffer on failure and verifies the renamed target by File ID on success. This is diagnostic only; no runtime path is changed until the result and supported-OS behavior are reviewed.

### Refinement: same-parent versus cross-directory RootDirectory semantics

A further review of Microsoft's WDK `FILE_RENAME_INFORMATION` documentation exposed an important qualification: for a same-directory rename, the native structure specifies `RootDirectory=NULL`; a non-null root handle identifies the target directory when the file is moved to a different directory. The Win32 `FILE_RENAME_INFO` page is broader in its wording, but the same-parent handle tests above should therefore be treated as **diagnostic-only**, not as proof that a documented cross-directory form is rejected.

The P0 probe now adds three cross-directory tests on one disposable NTFS volume:
- Win32 `FileRenameInfo=3`, source opened relative to its original parent, target directory handle obtained via `CreateFileW`.
- Win32 `FileRenameInfoEx=22`, same cross-directory target-directory form with flags=0.
- Native `NtSetInformationFile(FileRenameInformation=10)`, target directory handle obtained via `NtCreateFile`.

Each uses a simple relative leaf in a distinct target directory and verifies the resulting target by volume/File ID. This is the more relevant contract test for a non-null `RootDirectory`. Results pending in the next Windows Smoke Test. No runtime change is authorized.

### Windows Smoke Test #189 – two handle-anchored defenses passed

The latest Windows run executed both HPR-02 prototype tests in the general regression suite (281 tests total, all PASS; the separate path-based HPR-02 red test is excluded from that suite and remains a dedicated failure).

1. **Pin + relative-open + detect path swap**
   - Opened the intended data directory handle before the actor replaced its path with a junction.
   - The actor successfully moved the directory and installed the junction.
   - `NtCreateFile` using the retained handle created the lock leaf in the parked original directory; the external target had no lock leaf.
   - Windows byte-range lock: PASS.
   - The configured path's post-swap File ID differed from the pinned directory's identity; the prototype explicitly recorded `configured_path_matches_pinned_directory=false`.
   - Sentinel unchanged.
   - Result: `PASS_HANDLE_ANCHORED_PATH_SWAP_DETECTED`.

2. **Deny delete/rename sharing on the pinned directory**
   - Opened the data directory with `CreateFileW` using `FILE_TRAVERSE | FILE_READ_ATTRIBUTES` and `FILE_SHARE_READ | FILE_SHARE_WRITE`, deliberately omitting `FILE_SHARE_DELETE`.
   - The actor's directory rename was blocked with **WinError 32 / ERROR_SHARING_VIOLATION**; no junction was installed.
   - Relative lock leaf creation via the retained directory handle and Windows byte-range lock: PASS.
   - External target lock absent; sentinel unchanged.
   - Result: `PASS_SHARE_DELETE_DENIED_BLOCKS_PARENT_SWAP`.

Microsoft documents that delete access permits rename and that `FILE_SHARE_DELETE` controls whether later opens may request delete access; the observed sharing violation is consistent with that contract. [CreateFileW documentation](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew).

**Security boundary:** the second prototype blocks renaming the directory object that was opened. It does not by itself prevent an attacker from renaming/replacing an ancestor directory above it. A production design must acquire and retain handles component-by-component from a trusted anchor, reject reparse points at every component, and keep the relevant handles open for the protected lifetime. It must also ensure the configured path still matches the pinned identity before any path-based database access; the safer design is to perform all protected storage opens relative to the retained handles. These tests do not qualify OneDrive/synchronized folders, network filesystems, non-NTFS volumes, or all supported Windows builds.

Run: [Windows Smoke Test #189](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50456110511). HPR-02 path-based acquisition still reported `FAIL_REDIRECTED_ACQUISITION`; fixture artifact [#189](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50456110511/artifacts/17296328074). Quality Checks #356 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

### Component-by-component ancestor pinning prototype (pending CI)

A third disposable Windows test now opens and retains handles to the test trusted anchor, its `tenant` child, and the `data` directory. Each handle is opened with `FILE_TRAVERSE | FILE_READ_ATTRIBUTES`, `FILE_SHARE_READ | FILE_SHARE_WRITE`, and deliberately without `FILE_SHARE_DELETE`.

A separate actor then attempts, independently and from deepest to highest level, to rename:
- `anchor/tenant/data`
- `anchor/tenant`
- `anchor`

If a rename succeeds, the actor attempts to install a junction at the replaced path. The test requires every rename to fail with WinError 32, all three directory identities to remain unchanged, and the lock leaf created relative to the pinned data handle to remain inside the original data directory. It also checks byte-range locking and an external-target sentinel.

This test evaluates the proposed component-pinning control under a bounded local NTFS fixture. It does not establish protection above the explicitly trusted anchor (the anchor's parent is outside the test threat boundary), nor does it establish safe initial traversal or production lifetime management. Results pending Windows Smoke Test.

### Windows Smoke Test #193 – ancestor component pinning passed

The latest completed Windows run executed 282 selected regression tests successfully. The separately gated path-based HPR-02 test remained red and reproduced redirected acquisition.

The new component-by-component prototype opened and retained Win32 directory handles for `anchor`, `tenant`, and `data`, each with `FILE_SHARE_READ | FILE_SHARE_WRITE` and without `FILE_SHARE_DELETE`. The independent actor attempted rename/replacement from deepest to highest component. All three attempts returned WinError 32 / `ERROR_SHARING_VIOLATION`. All three volume/File ID pairs remained identical; a lock leaf created relative to the retained data handle remained in the original data directory; byte-range locking passed; the external target had no lock; sentinel hash remained unchanged.

Result: `PASS_ALL_PINNED_COMPONENTS_REJECT_RENAME`. This establishes the expected sharing behavior for the three already-opened components in this disposable local Windows fixture. The test anchor's own parent remains outside the threat boundary.

### API-contract qualification – do not overstate the NtCreateFile prototype

The earlier `_nt_open_directory` proof-of-concept combines `FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT`. Microsoft’s user-mode `NtCreateFile` documentation lists the compatible options for `FILE_DIRECTORY_FILE` without listing `FILE_OPEN_REPARSE_POINT`. Microsoft Q&A clarification states that support for this combination cannot be established from the published documentation; runtime success on one runner is not a supported API contract. Therefore this combination is **not approved for production design** pending authoritative API clarification or a documented alternative.

A separate Win32 test has now been added using the documented `CreateFileW` combination `FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT`, followed by `GetFileInformationByHandleEx(FileAttributeTagInfo)`, to verify that an existing junction can be opened as the reparse point itself and identified by its reparse tag. The ancestor-pinning test also inspects every opened component handle and rejects `FILE_ATTRIBUTE_REPARSE_POINT`. These tests are pending CI.

References:
- [NtCreateFile (winternl.h)](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile)
- [CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)
- [Microsoft Q&A: FILE_DIRECTORY_FILE and FILE_OPEN_REPARSE_POINT compatibility](https://learn.microsoft.com/en-us/answers/questions/6042972/is-file-directory-file-compatible-with-file-open-r)

Run: [Windows Smoke Test #193](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50456553524). HPR-02 path-based acquisition remained `FAIL_REDIRECTED_ACQUISITION`; artifact [#193](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50456553524/artifacts/17297465257). Quality Checks #360 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

### Windows Smoke Test #197 – reparse inspection and documented directory-open flags passed

The prototype was tightened after the API-contract review: the initial test-owned directory handle now uses `FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT` without `FILE_OPEN_REPARSE_POINT`. This is the documented compatible option set. The test fixture is created by the test itself and no actor runs until after the handle is opened; therefore this test only demonstrates post-open parent replacement resistance, not safe acquisition from an untrusted initial path.

Windows Smoke Test #197 results:
- 283 selected regression tests passed.
- Component-by-component pinning test passed: all three rename attempts (data, tenant, anchor) returned WinError 32; identities unchanged; lock created under original data handle; external target untouched.
- Win32 junction-inspection test passed: `CreateFileW(FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT)` plus `GetFileInformationByHandleEx(FileAttributeTagInfo)` returned `FILE_ATTRIBUTE_REPARSE_POINT` and mount-point tag `0xA0000003`.
- The original path-based HPR-02 test still reproduced `FAIL_REDIRECTED_ACQUISITION`; it was not weakened or excluded from its dedicated workflow gate.
- Quality Checks #364 passed.
- Local environment preflight, bootstrap/CLI, and pre-upgrade guard were skipped by repository variable gate.

Run: [Windows Smoke Test #197](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50456810867). HPR-02 fixture artifact: [#197](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50456810867/artifacts/17297147413).

**Remaining production boundary:** the test-owned directory path is trusted at initial open. A production implementation still needs a documented, supported way to establish the first trusted anchor and traverse each subsequent component without following reparse points, while keeping all opened ancestors protected for the full lifetime. The current tests do not establish that end-to-end acquisition contract.

### Windows Smoke Test #200 – volume-root component pinning passed

The test pinned all seven absolute path components on the runner from `D:\\` through `D:\\a\\_temp\\<fixture>\\anchor\\tenant\\data`, using Win32 `CreateFileW` with `FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT`, `FILE_SHARE_READ | FILE_SHARE_WRITE` (no `FILE_SHARE_DELETE`), and `GetFileInformationByHandleEx(FileAttributeTagInfo)`. All seven handles were non-reparse. The actor's rename attempts against `data`, `tenant`, and `anchor` all returned WinError 32; identities stayed stable; a lock created relative to an NtCreateFile-opened data handle remained in the original directory; external lock absent; sentinel unchanged. Result: `PASS_VOLUME_ROOT_TO_DATA_COMPONENT_PINNING`. Selected regression: 284 tests PASS. This is local runner evidence; the volume root is the explicit trust anchor and no parent above it exists.

### Windows Smoke Test #202 – OBJ_DONT_REPARSE static and race probes passed

The test used a parent directory handle obtained through `NtCreateFile`, then opened one relative child component with `OBJECT_ATTRIBUTES.Attributes = OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE` and the documented `FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT` CreateOptions combination.

Observed controls:
- Normal directory + `OBJ_DONT_REPARSE`: `STATUS_SUCCESS` (`0x00000000`).
- Junction + `OBJ_DONT_REPARSE`: `STATUS_REPARSE_POINT_ENCOUNTERED` (`0xC000050B`).
- Same junction without `OBJ_DONT_REPARSE`: `STATUS_SUCCESS`, and the returned handle described the resolved target, not a reparse point.

A separate race actor then renamed the not-yet-opened `tenant` directory after its parent handle had been pinned, installed a junction at the original child name, and signaled completion. The subsequent relative `NtCreateFile` with `OBJ_DONT_REPARSE` returned `0xC000050B`; the parked directory identity matched the original identity, the external target received no lock file, and its sentinel hash remained unchanged. Result: `PASS_OBJ_DONT_REPARSE_BLOCKS_RACING_JUNCTION`.

Selected regression: 286 tests PASS. The dedicated path-based HPR-02 qualification remains `FAIL_REDIRECTED_ACQUISITION`; it is not weakened. Quality Checks #370 passed. Run: [Windows Smoke Test #203](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457307986); HPR-02 artifact [#203](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457307986/artifacts/17296613825).

### OBJ_DONT_REPARSE API-contract boundary

The general Microsoft `OBJECT_ATTRIBUTES` reference explicitly documents `OBJ_DONT_REPARSE`: no reparse points are followed while parsing the associated object name, and encountering one fails with `STATUS_REPARSE_POINT_ENCOUNTERED`. However, the function-specific `NtCreateFile` page describes its `Attributes` values as zero or `OBJ_CASE_INSENSITIVE` and does not explicitly list `OBJ_DONT_REPARSE`. The runtime behavior above is strong proof-of-concept evidence on the tested Windows runner, but the function-specific documentation mismatch remains unresolved. Do not ship this in production until the supported user-mode contract is confirmed for the target Windows versions/filesystems.

References:
- [OBJECT_ATTRIBUTES](https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes)
- [NtCreateFile (winternl.h)](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile)

### Windows Smoke Test #203 – volume-root and OBJ_DONT_REPARSE evidence

The completed run executed 286 selected regression tests successfully. The volume-root prototype pinned seven path components from `D:\\` through `anchor\\tenant\\data`; each handle was non-reparse, and rename attempts for `data`, `tenant`, and `anchor` were blocked with WinError 32. Relative lock creation and byte-range locking passed, the external target remained untouched, and the sentinel hash did not change.

The OBJ_DONT_REPARSE race prototype pinned the path from the volume root through `anchor` using relative `NtCreateFile` calls. The actor then renamed the not-yet-opened `tenant` directory and installed a junction at the original name. Opening `tenant` relative to the pinned parent with `OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE` returned `STATUS_REPARSE_POINT_ENCOUNTERED (0xC000050B)`. The actor's parked File ID equaled the original File ID; the external target received no lock file; the sentinel remained unchanged. Result: `PASS_OBJ_DONT_REPARSE_BLOCKS_RACING_JUNCTION`.

The static controls also passed: normal directory + OBJ_DONT_REPARSE returned success; junction + OBJ_DONT_REPARSE returned 0xC000050B; omitting the flag followed the junction target. The function-specific API-contract caveat above remains open; these are runtime results, not production approval.

Run: [Windows Smoke Test #203](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457307986). Dedicated HPR-02 remained `FAIL_REDIRECTED_ACQUISITION`; artifact [#203](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457307986/artifacts/17296613825). Quality Checks #370 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

### Cross-version HPR-02 API matrix – Windows 2022 and Windows latest

The isolated API-probe matrix was moved into the existing active `windows-smoke.yml` workflow so it runs on ordinary pull-request updates (rather than depending on a newly introduced workflow file).

On Windows Smoke Test #207, both matrix jobs passed:
- `windows-2022`: 7/7 isolated HPR-02 handle/reparse tests passed.
- `windows-latest`: 7/7 isolated HPR-02 handle/reparse tests passed.

Both environments independently reproduced the race actor installing a junction after the parent handle was pinned; relative `NtCreateFile` with `OBJ_DONT_REPARSE` returned `0xC000050B`, the parked File ID matched the original, and the external sentinel remained unchanged. The full Windows smoke job also passed its 286-test selected regression suite; its overall result remained failure solely because the dedicated path-based HPR-02 test correctly reproduced `FAIL_REDIRECTED_ACQUISITION`. Quality Checks #374 passed. Local environment preflight/bootstrap/upgrade guard remained skipped by the repository variable gate.

Run: [Windows Smoke Test #207](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457666894). HPR-02 red-fixture artifact: [#207](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457666894/artifacts/17296429802).

**Interpretation:** the prototype behavior is now reproduced on two Windows runner families, but the API documentation mismatch for `OBJ_DONT_REPARSE` remains a production gate. No production runtime code has been changed.

### Windows Smoke Test #209 – ordinary-directory substitution boundary confirmed

A new negative-boundary test demonstrates what `OBJ_DONT_REPARSE` does **not** guarantee. With the parent handle pinned, the actor renamed the not-yet-opened `tenant` directory and created a new, ordinary directory at the same child name (not a junction). Relative `NtCreateFile` with `OBJ_DONT_REPARSE` returned `STATUS_SUCCESS`; the opened directory had no reparse attribute, and its File ID differed from the parked original directory's File ID. The external sentinel remained unchanged.

This is an expected-pass limitation test: `PASS_EXPECTED_OBJ_DONT_REPARSE_NORMAL_DIRECTORY_LIMITATION`. It proves that a no-reparse flag cannot establish that a child name still refers to the intended directory when an attacker can replace it with an ordinary directory before the child handle is opened.

**Production consequence:** the traversal design must also ensure untrusted principals cannot replace ordinary directory entries. That requires a qualified ACL/ownership policy on every parent component, or an independently trusted expected-identity mechanism. The current AccessCheck prototype intentionally reports `UNKNOWN` and is not sufficient to enforce this policy. Do not treat the successful OBJ_DONT_REPARSE race test as a complete path-integrity solution.

### Windows Smoke Test #209 – regression and cross-version results

- Windows 2022 API matrix: 8/8 isolated tests passed.
- Windows latest API matrix: 8/8 isolated tests passed.
- Full Windows selected regression suite: 287 tests passed.
- Dedicated path-based HPR-02 remained `FAIL_REDIRECTED_ACQUISITION`, as required; it remains the only expected red gate in the main Windows job.
- Quality Checks #376 passed.
- Local environment preflight, bootstrap/CLI, and pre-upgrade guard remained skipped by repository variable gate.

Run: [Windows Smoke Test #209](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457894431). HPR-02 red-fixture artifact: [#209](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50457894431/artifacts/17297655772).

### Remaining qualification gates before any runtime patch

1. Obtain authoritative confirmation for `OBJ_DONT_REPARSE` as an `NtCreateFile` `OBJECT_ATTRIBUTES.Attributes` value across the supported Windows versions and filesystems.
2. Qualify ACL/ownership policy for every parent component. The AccessCheck probe must remain `UNKNOWN` until token group attributes, restricted SIDs, integrity level, privileges, and independent Authz comparison are addressed.
3. Test whether an already-open directory can have its reparse metadata changed through a second write-capable handle while the first handle allows `FILE_SHARE_WRITE`; establish the minimum safe share mask without breaking normal storage operations.
4. Only after these gates, produce an independently reviewed production fix plan and end-to-end race regression.

No production runtime code has been modified.

### Windows Smoke Test #211 – reparse metadata mutation on an already-pinned directory

A disposable test opened an empty `victim` directory through a retained NtCreateFile handle with `FILE_SHARE_READ | FILE_SHARE_WRITE` (no `FILE_SHARE_DELETE`). A second handle successfully opened the same directory for `GENERIC_WRITE` and successfully applied `FSCTL_SET_REPARSE_POINT`, turning that same directory object into a mount-point junction while the original handle remained open.

The pinned handle's `FileAttributeTagInfo` then reported `FILE_ATTRIBUTE_REPARSE_POINT` and tag `0xA0000003`. An attempt to open an external sentinel relative to that already-pinned handle with `OBJ_DONT_REPARSE` returned `0xC0000280` (`STATUS_REPARSE_POINT_NOT_RESOLVED`), not success. The external sentinel hash remained unchanged. This shows:
- `FILE_SHARE_WRITE` does permit a second write-capable handle to mutate reparse metadata on an already-open empty directory.
- The tested RootDirectory-relative open did not escape to the external target; it failed closed with `STATUS_REPARSE_POINT_NOT_RESOLVED`.
- This is an availability/denial-of-service possibility; it is not evidence that the object remains an ordinary directory after pinning.

The test is now tightened to require exactly `0xC0000280`, not merely any nonzero status. Cross-version rerun pending.

Reference for status meaning: [Microsoft NTSTATUS values](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-erref/596a1078-e883-4972-9bbc-49e60bebca55).

### Windows Smoke Test #218 – no-share-write pinning compatibility passed

The no-share-write probe was extended to exercise the actual storage operations that matter:
- The pinned directory handle used `FILE_SHARE_READ` only, omitting both `FILE_SHARE_WRITE` and `FILE_SHARE_DELETE`.
- A second handle requesting `GENERIC_WRITE` was denied with WinError 32 / `ERROR_SHARING_VIOLATION`, so it could not issue `FSCTL_SET_REPARSE_POINT` against the pinned directory.
- Path-based creation of a child file still passed.
- Python SQLite opened a database beneath the pinned directory, switched to WAL mode, created a table, inserted and committed a row, closed, reopened, and read the row successfully.
- Path-based creation/open of `.foq6.runtime.lock` and the Windows one-byte `msvcrt.locking` operation passed.
- NtCreateFile handle-relative child creation passed.
- External sentinel remained unchanged.

Both cross-version matrix jobs passed 10/10 tests on Windows 2022 and Windows latest. Full Windows selected regression passed 289 tests. The dedicated path-based HPR-02 test remains red with `FAIL_REDIRECTED_ACQUISITION`; Quality Checks #385 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

Run: [Windows Smoke Test #218](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50458441848). HPR-02 fixture artifact: [#218](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50458441848/artifacts/17297762023).

**Design implication:** omitting `FILE_SHARE_WRITE` on pinned directory handles is now a promising candidate control: it blocks the tested reparse-metadata writer while preserving path-based child creation, SQLite WAL, lock-file creation, and byte-range locking on the tested local NTFS runners. This remains a prototype, not a production guarantee. Broader application compatibility, other Windows versions/filesystems, and ordinary child-directory replacement via ACL/ownership remain open.

### Windows Smoke Test #220 – read-only-share parent blocks ordinary child replacement

The new child-replacement test opened the parent `anchor` handle with `FILE_SHARE_READ` only, omitting both `FILE_SHARE_WRITE` and `FILE_SHARE_DELETE`. Before the child `tenant` handle was opened, the actor attempted to rename `tenant` to a parked name. Windows blocked the operation with WinError 32 / `ERROR_SHARING_VIOLATION`; the original tenant File ID remained at the configured name. The test then opened `tenant` and `data` relative to retained handles, created/opened the runtime-style lock file by path, acquired the one-byte `msvcrt.locking` lock, and verified the external sentinel remained unchanged.

Together with the no-share-write compatibility probe:
- A second `GENERIC_WRITE` handle to a pinned directory was denied with WinError 32.
- Path-based child-file creation passed.
- SQLite WAL create/write/commit/close/reopen/readback passed.
- Path-based runtime lock-file creation and byte-range locking passed.
- NtCreateFile handle-relative child creation passed.

Both Windows 2022 and Windows latest matrix jobs passed 11/11 tests. The full Windows selected regression suite passed 290 tests. The dedicated path-based HPR-02 test remained `FAIL_REDIRECTED_ACQUISITION`; Quality Checks #387 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

Run: [Windows Smoke Test #220](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50458616276). HPR-02 red-fixture artifact: [#220](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50458616276/artifacts/17298415030).

**Design implication:** a parent directory handle opened with `FILE_SHARE_READ` only appears to block both (a) write-capable handles that could mutate reparse metadata on that directory and (b) rename/replacement of its child directory entries, while preserving the tested SQLite WAL and runtime lock-file operations. This is now the leading candidate share mode for each pinned path component, but it is still a prototype. Full volume-root-to-data traversal using NtCreateFile-relative opens with this share mask remains to be tested as one integrated sequence.

### Windows Smoke Test #223 – integrated volume-root-to-data chain passed

The integrated prototype now performs the full candidate sequence in one test:
1. Open the volume root as the explicit trust anchor.
2. Traverse each remaining component (`a`, `_temp`, test root, `anchor`, `tenant`, `data`) one at a time with `NtCreateFile`, using the retained parent handle as `RootDirectory`.
3. For every child component, set `OBJ_CASE_INSENSITIVE | OBJ_DONT_REPARSE`, use `FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT`, and share `FILE_SHARE_READ` only (no write/delete sharing).
4. Retain every component handle and inspect each opened component as non-reparse.
5. Have the actor attempt to rename `data`, `tenant`, and `anchor`; all three attempts returned WinError 32 / `ERROR_SHARING_VIOLATION`, and all three identities remained unchanged.
6. Exercise the existing path-based lock-file create/open and one-byte `msvcrt.locking` operation, then SQLite WAL create/write/commit/close/reopen/readback while the entire mutable path chain remains pinned.

Result: `PASS_INTEGRATED_VOLUME_ROOT_TO_DATA_READ_SHARE_CHAIN`. The external target received no lock file and its sentinel hash remained unchanged.

Cross-version matrix: 12/12 isolated tests passed on Windows 2022 and 12/12 on Windows latest. Full Windows selected regression: 291 tests passed. Dedicated path-based HPR-02 remained `FAIL_REDIRECTED_ACQUISITION` (the expected unresolved production bug). Quality Checks #390 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

Run: [Windows Smoke Test #223](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50458926290). HPR-02 red-fixture artifact: [#223](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50458926290/artifacts/17298136414).

**Current leading remediation candidate (still test-only):** open each mutable directory component relative to its retained parent handle with `OBJ_DONT_REPARSE` and `FILE_SHARE_READ` only; keep every handle alive for the protected lifetime. This combination blocked both reparse traversal and ordinary child-directory rename in the tested races, prevented reparse metadata mutation through a second write handle, and preserved the tested path-based SQLite WAL and runtime lock-file operations on two Windows runner families.

**Remaining production gates:** resolve the `OBJ_DONT_REPARSE` NtCreateFile documentation mismatch; independently qualify the volume-root/trusted-anchor establishment and ACL/ownership policy; broaden compatibility tests beyond hosted local NTFS runners; then obtain independent review before any runtime patch. No production code has changed.

### Windows Smoke Test #226 – atomic updater/backup publication requires write sharing on the data leaf

The atomic-publish characterization ran on both Windows 2022 and Windows latest:

| Data-directory handle share mask | `os.replace(temp, target)` | `os.link(temp, target)` | `temp.unlink()` |
|---|---|---|---|
| `FILE_SHARE_READ` only | Blocked, WinError 32 | Blocked, WinError 32 | Passed |
| `FILE_SHARE_READ | FILE_SHARE_WRITE` (no delete) | Passed | Passed | Passed |

This matters because the current updater journal writer uses same-directory `os.replace`, and the SQLite backup publisher uses `os.link` followed by temp unlink. Applying `FILE_SHARE_READ` only to the **data leaf** would break these existing persistence operations. The no-write/no-delete mask remains suitable for ancestor components, where the goal is to prevent directory-entry replacement.

**Revised candidate:** use `FILE_SHARE_READ` only for every ancestor component; use `FILE_SHARE_READ | FILE_SHARE_WRITE` (still no delete sharing) for the data leaf so atomic journal/backup operations can work. The data leaf then needs a persistent lock-file handle opened relative to its pinned handle with no delete sharing. That lock file should keep the directory non-empty and resist deletion; the next test must verify that this prevents `FSCTL_SET_REPARSE_POINT` on the data leaf while preserving atomic replace, hard-link backup publication, SQLite WAL, and byte-range locking. This is a hypothesis until that integrated test passes.

Run: [Windows Smoke Test #226](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50459244417). The dedicated path-based HPR-02 test remains red as expected; artifact [#226](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50459244417/artifacts/17297667654). Both Windows API matrix jobs passed 13/13; full regression selected 292 tests; Quality Checks #393 passed.

### Windows Smoke Test #228 – split-share data-leaf candidate passed

The revised candidate was tested end-to-end on both Windows runner families:

- Volume root is the trust anchor.
- Every mutable ancestor through `tenant` is opened relative to its retained parent using `OBJ_DONT_REPARSE` and `FILE_SHARE_READ` only.
- The `data` leaf is opened relative to `tenant` with `OBJ_DONT_REPARSE` and `FILE_SHARE_READ | FILE_SHARE_WRITE`, omitting `FILE_SHARE_DELETE`.
- A persistent `.foq6.runtime.lock` is opened relative to the data handle with `OBJ_DONT_REPARSE` and share READ|WRITE but no DELETE; the handle is retained and byte-range locked.
- The lock file could not be unlinked while held (WinError 32).
- A second write-capable handle to the data directory could open, but `FSCTL_SET_REPARSE_POINT` failed with WinError 145 / `ERROR_DIR_NOT_EMPTY` because the persistent lock file kept the directory non-empty. The data handle remained non-reparse.
- Actor rename attempts for `data`, `tenant`, and `anchor` were all blocked with WinError 32; identities remained unchanged.
- Updater journal-style same-directory `os.replace` passed.
- SQLite backup-style `os.link` followed by temp unlink passed.
- SQLite WAL create/write/commit/close/reopen/readback passed.
- Runtime-style one-byte `msvcrt.locking` passed.
- External target received no lock; sentinel hash unchanged.

Result: `PASS_LEAF_WRITE_SHARE_PERSISTENT_LOCK`. This combines the path-protection share mode on ancestors with the write-sharing needed by updater/backup operations on the data leaf.

Cross-version API matrix: 14/14 tests passed on Windows 2022 and 14/14 on Windows latest. Full Windows selected regression: 293 tests passed. Dedicated path-based HPR-02 remains `FAIL_REDIRECTED_ACQUISITION`; Quality Checks #395 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

Run: [Windows Smoke Test #228](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50459441005). HPR-02 red-fixture artifact: [#228](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50459441005/artifacts/17298267449).

**Leading remediation candidate (still test-only):** pin ancestors with READ-only sharing; open the data leaf with READ|WRITE but no DELETE; open and retain the lock file relative to the data handle with READ|WRITE but no DELETE. The persistent lock file keeps the leaf non-empty, blocking the tested mount-point reparse mutation, while the parent chain blocks rename/replacement. The exact supported Windows/filesystem matrix, root-anchor policy, ACL/ownership policy, and independent review remain mandatory before production implementation.

### Windows Smoke Test #230 – pre-lock reparse race fails closed

The reparse-mutation test now also attempts to create the actual `.foq6.runtime.lock` leaf relative to the pinned data-directory handle after a second write-capable handle has converted that directory object into a junction. This models the race in which the attacker wins **before** the persistent lock file has been created.

Observed on both Windows 2022 and Windows latest:
- The second write-capable handle successfully installed the mount-point reparse tag on the still-empty data directory.
- The retained handle reported `FILE_ATTRIBUTE_REPARSE_POINT` and tag `0xA0000003`.
- Relative open of the external sentinel returned `0xC0000280` (`STATUS_REPARSE_POINT_NOT_RESOLVED`).
- Relative creation/open of `.foq6.runtime.lock` with `OBJ_DONT_REPARSE` and `FILE_OPEN_IF` also returned `0xC0000280`; no external lock file was created.
- Sentinel bytes/hash remained unchanged.

This establishes the required fail-closed startup rule: if the attacker wins the interval between opening the data directory and creating the persistent lock leaf, lock acquisition must fail with the reparse status and the process must stop. **There must be no fallback to path-based `open()`** after a relative open fails. Once the lock leaf is successfully created and held without delete sharing, the prior test showed that the directory becomes non-empty and a later `FSCTL_SET_REPARSE_POINT` attempt fails with WinError 145.

Windows 2022 and latest API matrix: 14/14 tests each. Full Windows selected regression: 293 tests passed. Dedicated path-based HPR-02 remains `FAIL_REDIRECTED_ACQUISITION`; artifact [#230](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50459642588/artifacts/17297309988). Quality Checks #397 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

### Windows Smoke Test #232 – handle-anchored lock leaf hard-link controls passed

The candidate now has separate HPR-01-style hard-link controls:

1. **Hard link exists before lock open:** the test creates `.foq6.runtime.lock` as a hard link to an external sentinel, then opens it relative to the pinned data handle with `OBJ_DONT_REPARSE`. `GetFileInformationByHandleEx(FileStandardInfo)` reports `NumberOfLinks = 2`; the lock path is the same file as the external sentinel. The probe performs no PID write and confirms sentinel bytes unchanged. This proves the opened handle exposes the hard-link condition; production must reject before writing whenever `NumberOfLinks != 1`.
2. **Hard-link swap after lock open:** the test creates/opens the lock leaf relative to the data handle with `FILE_SHARE_READ | FILE_SHARE_WRITE` but no `FILE_SHARE_DELETE`. A separate actor attempts to rename the lock leaf and replace it with a hard link to the external sentinel. Rename is blocked with WinError 32; no hard link is installed and the sentinel remains unchanged.

Both Windows 2022 and Windows latest API matrix jobs passed 16/16 tests. Full Windows selected regression passed 295 tests. The dedicated path-based HPR-02 test remains `FAIL_REDIRECTED_ACQUISITION`; artifact [#232](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50459877418/artifacts/17298222142). Quality Checks #399 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

**Required production lock-leaf checks:** open relative to the pinned data handle; reject reparse points; query the opened handle's `FILE_STANDARD_INFO` and require `NumberOfLinks == 1` before writing PID metadata; retain the handle without delete sharing; acquire the byte-range lock on that same handle. The existing path-based `RuntimeProcessLock` has not yet been changed.

### OBJ_DONT_REPARSE documentation review – behavior confirmed, supported contract still unresolved

A fresh review of Microsoft sources narrows the discrepancy but does not eliminate it:

- The general Microsoft `OBJECT_ATTRIBUTES` page lists `OBJ_DONT_REPARSE` and says that any reparse encountered while parsing the associated object name must fail with `STATUS_REPARSE_POINT_ENCOUNTERED`.
- The Windows SDK `winternl.h` definition is `OBJ_DONT_REPARSE = 0x00001000`; `OBJ_VALID_ATTRIBUTES = 0x00001FF2` includes that bit.
- The user-mode `NtCreateFile` page still describes `Attributes` as zero or `OBJ_CASE_INSENSITIVE`, without listing `OBJ_DONT_REPARSE`.
- A Microsoft Q&A External Staff Moderator reported testing user-mode `NtCreateFile` with a directory `RootDirectory` and one relative component on Windows 11 build 26200/local NTFS, confirming `OBJ_DONT_REPARSE | OBJ_CASE_INSENSITIVE` returned `STATUS_REPARSE_POINT_ENCOUNTERED`. The moderator also explicitly noted that the relative-name case and version/filesystem conditions are not expressly documented.
- A separate Microsoft Q&A answer states that Q&A responses cannot establish a supported contract or be referred to the Windows product/documentation team through that thread.

References:
- [OBJECT_ATTRIBUTES – Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes)
- [NtCreateFile – Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile)
- [Microsoft Q&A: directory-relative OBJ_DONT_REPARSE test report](https://learn.microsoft.com/en-us/answers/questions/6001857/)
- [Microsoft Q&A: documentation/support-contract limits](https://learn.microsoft.com/en-us/answers/questions/6042974/)

**Status:** the behavior is now independently reproduced by this repository's tests on Windows Server 2022 and Windows latest, in addition to the moderator's Windows 11 test. The general structure/header definitions support the flag, but the function-specific documentation and absence of an authoritative product-team confirmation mean the supported contract remains a release gate. Do not describe it as a guaranteed, version-independent contract.

### Windows Smoke Test #236 – actual updater-journal and SQLite backup functions passed

The split-share candidate test now exercises the repository's real persistence functions rather than only reproducing their underlying filesystem primitives:

- It constructs a test-only `RuntimeProcessLock` lease object and attaches the already-acquired native, relative-open lock handle to it. This bypasses only the current class's path-based `acquire()`; it does not modify or claim to qualify that production method.
- Calls the actual `write_journal_atomic` twice, transitioning `LEASED` to `PREFLIGHT_OK`; both writes and the same-directory `os.replace` publication pass.
- Calls the actual `inspect_journal_recovery`; result is `READY`.
- Creates an actual `SQLiteObservationStore` and calls `backup()`; the actual `_publish_new_file` hard-link + temp-unlink path passes and the returned backup integrity is `ok`.
- The earlier SQLite WAL, lock-file, FSCTL non-empty-directory, and directory-rename checks remain in the same candidate test and pass.

Both Windows 2022 and Windows latest API matrix jobs passed 16/16 tests. Full Windows selected regression passed 295 tests; the separately run path-based HPR-02 race remains the one expected failure. Quality Checks #403 passed. Lifecycle preflight/bootstrap/upgrade guard remain skipped by repository variable gate.

Run: [Windows Smoke Test #236](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50460212036). HPR-02 red-fixture artifact: [#236](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50460212036/artifacts/17298271540).

**Qualification boundary:** this validates the existing journal and backup functions under the candidate directory-handle/share-mode arrangement. It does not qualify the production `RuntimeProcessLock.acquire()`, because that method still opens the lock leaf by mutable path and has not been changed. The candidate lock handle is supplied by a test-only adapter. Production implementation remains blocked pending independent design review and API/support-matrix sign-off.

### Windows Smoke Test #238 – cross-process native lock interoperability passed

A second process now opens the same `.foq6.runtime.lock` by its ordinary path while the first process holds the candidate lock acquired through NtCreateFile relative to the pinned data-directory handle.

Observed on both Windows 2022 and Windows latest:
- Parent process acquired the one-byte `msvcrt.locking(LK_NBLCK)` lock using the relative native handle.
- Second process opened the same lock file and its nonblocking byte-range lock attempt returned an OS lock violation (`BLOCKED_WHILE_PARENT_HELD`).
- Parent released and closed its handle.
- The same second-process handle then successfully acquired and released the lock (`ACQUIRED_AFTER_PARENT_RELEASE`).

This confirms that the candidate native relative-open handle interoperates with the existing cross-process Windows byte-range locking primitive and does not introduce a private lock protocol.

Both API matrix jobs passed 17/17 tests; full Windows selected regression passed 296 tests. Dedicated path-based HPR-02 remains `FAIL_REDIRECTED_ACQUISITION`; Quality Checks #405 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.

Run: [Windows Smoke Test #238](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50460391204). HPR-02 red-fixture artifact: [#238](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50460391204/artifacts/17298282036).

### HPR-01 regression retained in the latest HPR-02 branch

The full regression log for Windows Smoke Test #238 explicitly ran `test_lock_leaf_hardlink_swap_after_validation_fails_closed` from `test_windows_hpr01_race.HPR01DeterministicRaceTests`; it passed. The newly added handle-relative hard-link probes also passed in the two-version matrix. Thus the HPR-02 work has not silently dropped the existing HPR-01 race regression.

### Opened lock-leaf identity metadata verified before use (Windows Smoke Test #241)

The split-share candidate now queries the opened lock handle itself before converting it to a CRT descriptor or writing/locking it. `GetFileInformationByHandleEx(FileStandardInfo)` returned:
- `NumberOfLinks = 1`
- `DeletePending = false`
- `Directory = false`

`FileAttributeTagInfo` also confirmed the opened lock leaf is not a reparse point. The separate pre-existing hard-link test returned `NumberOfLinks = 2` for the external sentinel hard link. Thus the handle-level metadata distinguishes the expected single-link lock leaf from the HPR-01 hard-link condition. Production must enforce these checks before any PID metadata write.

Windows 2022 and latest API matrix: 17/17 tests each. Full Windows selected regression: 296 tests. Dedicated path-based HPR-02 remains `FAIL_REDIRECTED_ACQUISITION`; artifact [#241](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50460697952/artifacts/17298756617). Quality Checks #408 passed. Lifecycle preflight/bootstrap/upgrade guard remain skipped.


### Independent audit of the volume-root traversal prototype (run #244) — qualification gap found

A source-level review of `tests/test_windows_hpr02_handle_anchored.py::HPR02VolumeRootTraversalTests` found that the test name and earlier summary overstate what the prototype proves.

The test currently:

- Builds absolute path prefixes from `Path(parts[0])` down to the temporary `data` directory.
- Opens **each prefix independently by absolute path** with `CreateFileW(str(path), ...)`; it does not open each child relative to the previously retained parent handle.
- Uses `FILE_SHARE_READ | FILE_SHARE_WRITE` for these component handles, not the READ-only ancestor share mode described by the leading candidate.
- After pinning those independent handles, it obtains `nt_data_handle` by calling `_nt_open_directory(ntdll, data)`, which again resolves the full absolute path instead of deriving the final handle from the retained parent handle.
- Starts the adversarial actor only after all handles have been opened. The actor tests rename attempts, not a reparse/rename swap between validation of a parent and opening its child.

Therefore the PASS result proves only that the tested already-open directory handles resist the actor's later rename attempts and that a separately opened absolute-path data handle supports the relative lock-leaf probe. It does **not** prove race-free, component-by-component traversal from the volume root. In particular, it does not close the interval where an ancestor can be changed after its absolute-prefix inspection but before a deeper absolute path is opened.

This is a test/design qualification gap, not a production fix. The previous statement that the integrated volume-root-to-data chain passed must be read with this limitation; it must not be used as evidence that the chain is safely bound.

#### Required replacement qualification

1. Establish and retain an explicitly identified volume-root handle; document how its identity and DOS/volume mapping are trusted. The exact root-acquisition contract remains open.
2. Open exactly one child component at a time relative to the retained parent handle; do not re-resolve an absolute descendant path.
3. Apply the intended ancestor share mode (currently READ-only in the candidate) and no-delete semantics consistently, then query the opened handle's attributes/tag and identity before proceeding.
4. Add deterministic actors at every traversal boundary: after parent validation but before child open, attempt both parent reparse mutation and rename/replacement. Require fail-closed behavior and prove no child handle or lock leaf is acquired through the substituted path.
5. Obtain the final data handle from the final relative child-open operation and use that same handle for relative lock-leaf creation. Do not call `_nt_open_directory(data)` by absolute path as a second resolution step.
6. Repeat on Windows Server 2022 and Windows latest, and preserve fixtures for every injected race. Keep the production runtime unchanged until this test and the Windows API supportability gate are independently reviewed.

#### Documentation contract check

The current Microsoft references support directory-relative naming through `OBJECT_ATTRIBUTES.RootDirectory` and separately define `OBJ_DONT_REPARSE`, but the user-mode `NtCreateFile` page does not expressly list `OBJ_DONT_REPARSE` among the allowed `Attributes` values. A Microsoft Q&A moderator reports measured behavior on Windows 11/local NTFS but explicitly says the relative-name/platform scope is not expressly documented. This remains a release gate, not a guaranteed cross-version contract.

The volume-root handle's provenance is a separate open question: published `NtCreateFile` wording describes `RootDirectory` as a directory handle obtained by a preceding `NtCreateFile` call, while the current test uses `CreateFileW` for its prefix handles and then separately opens the final directory by absolute path. No supportability conclusion should be inferred from the current prototype.

References:
- [OBJECT_ATTRIBUTES — Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes)
- [NtCreateFile (user mode) — Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile)
- [Microsoft Q&A: OBJ_DONT_REPARSE with a directory-relative name](https://learn.microsoft.com/en-us/answers/questions/6001857/)
- [Microsoft Q&A: volume-root handle provenance question](https://learn.microsoft.com/en-us/answers/questions/6074895/)

**Status:** volume-root traversal remains **NOT QUALIFIED**. HPR-02 production remains **FAIL / BLOCKED**. No production runtime changes are authorized by this finding.

### Windows Smoke Test #246 — documentation commit CI recheck

Commit `ad259676c4d45e81af64c8eaa291b891e2456fea` triggered both required workflows. Final results:

- Quality Checks #413: **PASS**.
- Windows Smoke Test #246: **FAIL**, because the dedicated deterministic test `test_parent_junction_swap_before_path_open_fails_closed` again demonstrated that production `RuntimeProcessLock` acquired through the parent junction. The test reports `HPR-02 FAIL: RuntimeProcessLock acquired through the parent junction`; the disposable fixture was preserved.
- The Windows general regression suite ran **297 tests and passed**. This is separate from the dedicated HPR-02 red gate; it does not convert the Windows Smoke Test to PASS.
- HPR-02 API probes on `windows-latest` and `windows-2022`: **PASS**. These are API capability probes, not proof that production acquisition is safe.
- The NTFS qualification smoke report returned `overall_status=UNKNOWN`: file flush, same-volume atomic replace, process-termination recovery, SQLite WAL recovery, and directory-entry flush passed, but power-loss durability remains UNKNOWN. It explicitly does not qualify hostile path-replacement races or the user's target machine.
- The volume-root traversal source audit above remains applicable. No test in this run closes the component-by-component initial traversal gap.

Run: [Windows Smoke Test #246](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50461050759). Quality: [#413](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50461050744).

**Decision:** HPR-02 remains **FAIL / BLOCKED**. The API probes and 297-test regression are supporting evidence only; neither authorizes production changes. The next implementation task is a test-only, genuinely parent-relative component traversal with deterministic mutation actors between each parent validation and child open, followed by the two-runner matrix. Production `foq6/process_lock.py` remains unchanged.

### Follow-up source audit — later integrated relative-chain test narrows, but does not close, the traversal gap

A second pass found a newer test in the same file: `HPR02IntegratedVolumeRootChainTests.test_volume_root_to_data_relative_chain_uses_read_share_only_and_preserves_storage_ops`. This test is materially stronger than the earlier `HPR02VolumeRootTraversalTests` audit target and must be accounted for separately:

- It opens the volume root once, then opens each descendant component with `NtCreateFile` using the previous handle as `OBJECT_ATTRIBUTES.RootDirectory`; it does not re-resolve each descendant by absolute path.
- It uses `FILE_SHARE_READ` for each traversed component and queries `FileAttributeTagInfo` to reject a reparse component.
- It retains the resulting handles and checks that later actor rename attempts against the completed chain are blocked.
- It exercises a path-based byte-range lock and SQLite WAL while the chain handles remain open.

However, it still does **not** qualify the adversarial interval at each traversal boundary:

1. The actor is signalled only after the entire chain has been opened. It does not replace or reparse a child after its parent has been validated but before that child is opened.
2. The test does not query and record each opened handle's stable file identity (for example, volume serial + file ID) and compare that identity with the intended component identity.
3. The volume-root handle is still acquired by `_nt_open_directory(ntdll, Path(root.anchor))`; its acquisition/provenance and mapping policy remain a separate trust-anchor gate.
4. The post-traversal rename actor is useful evidence for share-mode protection after handles are retained, but cannot establish fail-closed behavior when a race wins before a descendant handle is acquired.
5. The lock-file and SQLite checks in this test use ordinary path-based operations; they are compatibility probes under retained directory handles, not proof that production lock creation is relative to the final data handle.

**Revised conclusion:** the repository contains a genuine component-by-component relative traversal prototype, so the earlier absolute-prefix-only audit applies specifically to the older test and must not be generalized to every test in the file. The integrated relative chain is a useful partial result. The full volume-root traversal remains **NOT QUALIFIED** until deterministic actors run at every parent-to-child boundary, opened-handle identities are recorded and validated, root-handle provenance is resolved, and the final lock leaf is opened relative to the exact final data handle. Production remains unchanged and HPR-02 remains **FAIL / BLOCKED**.

### Windows Smoke Test #265 – component-by-component relative traversal race is now directly tested

**Clarification to the earlier source audit:** `HPR02VolumeRootTraversalTests` is an absolute-prefix identity/provenance probe; by itself it is not the proof of parent-relative race safety. The new, separate `tests/test_windows_hpr02_traversal_boundary_races.py` supplies that proof.

For each of `anchor`, `tenant`, and `data`, the test:
1. Opens the trusted fixture directory as a parent handle.
2. Opens any ancestor components relative to the retained parent handle.
3. Starts a separate actor after the parent is pinned but before the child is opened.
4. The actor renames the intended child and installs a junction at the original child name, verifying that the path resolves to the external target.
5. The test opens the child by a single relative name with `RootDirectory=parent_handle` and `OBJ_DONT_REPARSE`.

On both Windows 2022 and windows-latest, all three actors successfully installed their junctions, and all three relative child opens failed closed with `0xC000050B` (`STATUS_REPARSE_POINT_ENCOUNTERED`). No external lock file was created and the sentinel hash remained unchanged in every case.

Separately, `HPR02IntegratedVolumeRootChainTests` traverses the full seven-component path from the volume root through `a`, `_temp`, the disposable root, `anchor`, `tenant`, and `data`, using each retained parent handle as `RootDirectory` for the next component. Its deterministic actors attempt ordinary renames between parent pin and child open; those attempts are blocked with WinError 32. The volume-root-only share pin test also blocks renaming a disposable first child directly under the volume root. Thus the test suite now covers both independent defenses: parent-handle share modes block ordinary entry replacement, while `OBJ_DONT_REPARSE` rejects a reparse substitution when the actor is allowed to install one.

Run: [Windows Smoke Test #265](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50462011973). Both API matrix jobs passed 18/18 handle/reparse tests and 3/3 traversal-boundary race cases. Full Windows selected regression passed 298 tests. The dedicated path-based HPR-02 test remains `FAIL_REDIRECTED_ACQUISITION`; artifact [#265](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50462011973/artifacts/17299785282). Quality Checks #432 passed. Lifecycle preflight/bootstrap/upgrade guard remained skipped by repository variable gate.
