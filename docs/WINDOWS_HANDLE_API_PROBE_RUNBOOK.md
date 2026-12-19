# Windows Handle API Probe Runbook v0.1

## Purpose

This runbook describes the isolated P0 capability probe in `scripts/probe_windows_handle_api.py`. It is not a production design approval or a hostile path-race qualification.

## Safety boundary

- The probe creates one unique temporary directory per invocation.
- It accepts no path argument and does not access the FOQ-6 application data directory.
- It does not change ACLs.
- Fixture files are created only inside the probe-owned root.
- All tested child opens use `NtCreateFile` with `OBJECT_ATTRIBUTES.RootDirectory`.
- Rename tests use handle-relative names. There is no `os.replace` or path-string fallback in the protected sequence.
- The temporary root is cleaned only after opened handles are closed.

## Test stages

1. Open the temporary root as a directory handle with list, add-file, traverse, read-attributes and synchronize rights.
2. Open each fixture file relative to that directory handle using `NtCreateFile`, requesting `FILE_OPEN_REPARSE_POINT`.
3. Query `FileIdInfo` and flush through the opened file handle.
4. Independently test Win32 `SetFileInformationByHandle(FileRenameInfo=3)`.
5. Independently test native `NtSetInformationFile(FileRenameInformation=10)`.
6. Reopen the published name relative to the retained directory handle and compare volume serial + file ID to the source handle.

The Win32 and native rename paths use separate disposable source/target pairs. A failure in one is recorded and does not silently fall back to the other. CI succeeds only if at least one handle-relative rename path succeeds and identity is preserved.

## Current observed evidence

Windows Smoke Test #143 initially showed:
- Relative open, FileIdInfo and file flush succeeded.
- Win32 FileRenameInfo returned ERROR_INVALID_PARAMETER (87).
- The probe stopped and correctly left the later NTFS step skipped.

A subsequent revision added FILE_TRAVERSE to the disposable parent handle and a UTF-16 terminator in the variable-length rename buffer. Windows Smoke Test #144 still reported ERROR_INVALID_PARAMETER for the Win32 rename call. This remains an unresolved API behavior, not a pass.

The next revision separately invokes native `NtSetInformationFile` with native information class 10. This is a distinct native API test, not an assertion that the Win32 failure is harmless. Its result must be captured on Windows CI before any design decision.

## Interpretation

- `relative_open_file_id_and_flush = PASS` proves only those three operations on the CI temporary directory.
- Win32 rename failure remains UNKNOWN for that route.
- Native rename can be considered a candidate only if its own status is success and the published handle identity matches the original source identity.
- A successful P0 probe does not prove resistance to a hostile process swapping directory entries. P1 deterministic race tests remain mandatory.
- NTFS physical power-loss durability, target-machine ACL qualification, and Runtime Host lifecycle remain separate release gates.

## API class values

- Win32 `FILE_INFO_BY_HANDLE_CLASS.FileRenameInfo`: 3.
- Native `FILE_INFORMATION_CLASS.FileRenameInformation`: 10.

These are different enum domains and must not be interchanged.
