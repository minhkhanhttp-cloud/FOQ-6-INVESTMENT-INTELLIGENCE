# HPR-02 publication handle probe — CI evidence 50498866474

Date: 2026-12-19  
Workflow: [FOQ-6 Windows Smoke Test](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50498866474)  
PR: [#57](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/57)

## Scope

The test-only module `tests/test_windows_hpr02_publication_handle_probe.py` exercises native handle-relative publication on disposable Windows runner storage. It does not import or modify `RuntimeProcessLock`, and it does not modify application data.

The test duplicates the source file handle with `DuplicateHandle`, closes the original handle, retains the duplicate, and calls `NtSetInformationFile(FileRenameInformation=10)` with a retained target-directory handle. A separate actor renames the target directory and installs a junction at the old pathname while both handles remain open.

## Results

Both API-matrix jobs completed successfully:

- `HPR-02 API probe (windows-2022)`: SUCCESS.
- `HPR-02 API probe (windows-latest)`: SUCCESS.
- `FOQ-6 Quality Checks`: SUCCESS ([run 50498866337](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50498866337)).

Each Windows matrix job ran both new tests successfully.

### A. Duplicate source handle + retained target directory handle

Observed on both Windows matrix images:

- The source handle was duplicated, then the original handle was closed.
- The duplicate's volume serial + 128-bit file ID matched the source identity recorded before closing the original.
- The target directory was renamed to a parked name; a junction was installed at its former pathname and resolved to the external directory.
- `NtSetInformationFile` returned `NTSTATUS=0x00000000`; `IO_STATUS_BLOCK.Status=0x00000000`.
- Reopening the published leaf relative to the retained target-directory handle returned the same volume serial + file ID as the duplicated source handle.
- The published file appeared in the parked original target directory, not in the external junction target.
- The external sentinel remained byte-for-byte unchanged.

Representative evidence from the two jobs:

| Observation | windows-2022 | windows-latest |
|---|---|---|
| Rename NTSTATUS | `0x00000000` | `0x00000000` |
| IO_STATUS_BLOCK.Status | `0x00000000` | `0x00000000` |
| Publication destination | Parked original directory | Parked original directory |
| External publication | Absent | Absent |
| External sentinel | Unchanged | Unchanged |
| Source identity == published identity | Yes | Yes |

### B. No-replace collision + concurrent publishers

Observed on both Windows matrix images:

- Attempting to publish to an existing destination with replace disabled returned `0xC0000035` in both NTSTATUS and IO_STATUS_BLOCK.Status.
- Existing destination bytes remained unchanged; the source remained present and retained its original identity.
- Two independent source handles competed for one destination name. Exactly one operation returned success and the other returned `0xC0000035`.
- The destination file ID matched the winning source file ID.

This is an empirical result from two disposable CI executions. It is not a formal proof of linearizability under all schedules or filesystems, and it does not establish recovery when completion status is lost.

## Independent mandatory production gate

The same workflow completed with overall conclusion FAILURE because the unchanged production step `Run HPR-02 parent-directory junction race qualification` failed.

The regression and Windows file-recovery suite completed successfully (`Ran 391 tests ... OK`), and the NTFS disposable-runner recovery qualification step succeeded. Neither result overrides the production race failure.

The production race continues to demonstrate redirected acquisition. The test-only publication result does not repair or qualify the existing `RuntimeProcessLock` acquisition path.

## API supportability boundary

Microsoft documents that `DuplicateHandle` returns a handle referring to the same object as the original. Microsoft also documents the source-handle-based rename operation and relative target `RootDirectory` semantics:

- [DuplicateHandle](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)
- [NtSetInformationFile](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntsetinformationfile)
- [FILE_RENAME_INFORMATION](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information)
- [FILE_RENAME_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info)

The native DDI references describe operation semantics and mention the `Nt` name for user-mode callers. They do not, by themselves, establish a complete supported, version-stable user-mode application contract for dynamically calling `NtSetInformationFile` through `ntdll.dll`. This supportability gate remains OPEN / NOT QUALIFIED.

The separate Win32 `SetFileInformationByHandle(FileRenameInfo)` relative-`RootDirectory` probe still returns WinError 87 in the current prototype. Do not interpret this empirical failure as overriding the documented Win32 structure contract; investigate the call contract and ABI separately. The new passing tests use the native class-10 operation, not the Win32 API.

## Decision and next tests

**Decision: test-only PASS for the narrow retained-source / retained-target identity scenario; HPR-02 production remains FAIL / BLOCKED.**

Next qualification cases:

1. Destination already open by another process, with exact share modes recorded.
2. Read-only destination and destination directory behavior under replace/no-replace.
3. Destination reparse point and hard-link cases, proving which directory entry is replaced and that no external target is touched.
4. Cross-volume rejection and explicit same-volume boundary.
5. Source pathname replacement/deletion after duplication, verifying the duplicate remains bound to the original file object and recording expected operation failures.
6. Interruption / lost completion outcome and recovery classification; do not infer commit status from a missing response.

No changes are authorized to `foq6/process_lock.py` or `tests/test_windows_hpr02_race.py`. No pathname fallback, production updater integration, merge, or rollout is authorized.
