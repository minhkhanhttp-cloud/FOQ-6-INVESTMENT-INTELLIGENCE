# Windows Handle-Anchored API Review v0.1

## Status

Research/design only. No runtime code or ACL changes are approved. Hostile path-race remains **UNKNOWN / RELEASE BLOCKING**; PR #47 HPR-01..HPR-08 remains authoritative.

## API review

| Concern | Candidate | Documented capability | Unproven boundary |
|---|---|---|---|
| Relative child open | User-mode `NtCreateFile` + `OBJECT_ATTRIBUTES.RootDirectory` | Non-NULL RootDirectory makes ObjectName relative to a directory handle; FILE_OPEN_REPARSE_POINT opens the reparse point itself. | Initial trusted-anchor selection, component-chain safety, filesystem-filter behavior, native API ABI/compatibility on supported builds. |
| No reparse traversal | `OBJ_DONT_REPARSE` and component-by-component opens | OBJECT_ATTRIBUTES documents OBJ_DONT_REPARSE as preventing reparses during parsing. | User-mode availability, status codes and exact interaction with RootDirectory must be probed; header constants alone are insufficient. |
| Directory handle | `CreateFileW` + `FILE_FLAG_BACKUP_SEMANTICS` | Microsoft documents this flag to obtain directory handles. | Full-path CreateFileW, even with FILE_FLAG_OPEN_REPARSE_POINT, does not prove ancestor safety. Use only for trusted bootstrap or fixtures. |
| Object identity | `GetFileInformationByHandleEx(FileIdInfo)` | Volume serial + 128-bit file ID compare whether two open handles refer to the same file on one computer. | Filesystem-specific; not a timeless global identity. Keep handles open and scope claims to qualified volumes. |
| Relative publication | `SetFileInformationByHandle(FileRenameInfo)` + `FILE_RENAME_INFO.RootDirectory` | Relative destination can be resolved from a directory handle; operation acts on source handle. | Replace/collision/share-mode semantics, required access, filesystem/build differences and rename behavior need forced-race qualification. |
| File flush | `FlushFileBuffers(file_handle)` | Flushes buffered data for the specified file handle; GENERIC_WRITE required. | Does not prove directory-entry durability after rename or survival of physical power loss/controller-cache failure. |

## Candidate architecture — hypothesis only

1. Bootstrap from a deployment-trusted volume/root anchor. Explicitly qualify its ACL and trust; opening an untrusted final path does not make its ancestors trusted.
2. Walk data-root components one at a time relative to the prior retained directory handle. Request no-follow/reparse-safe behavior, inspect attributes/reparse tag and FileIdInfo, and reject unexpected objects. Never use a reparse-point handle as the next RootDirectory.
3. Retain all directory handles through the complete operation; record volume serial + file ID for each component and final parent.
4. Open lock/journal leaves relative to the retained parent. Perform reads, writes, flushes and identity checks through the same handles. Apply a documented hard-link policy.
5. Create a unique pending journal leaf relative to that parent; write/validate/flush through its handle. Publish by renaming the pending file handle to the fixed leaf with a relative destination rooted at the retained parent.
6. Keep parent/source/target handles alive through verification. Reopen the published leaf relative to the retained parent and compare volume/file identity. Ambiguous outcomes preserve evidence and fail closed; no path-string fallback.
7. Hold the lifecycle lease until the operation is definitive and all operation handles are closed.

Critical hypothesis to test: whether a retained directory handle remains the correct anchor when its directory name is renamed/replaced, and whether relative rename-with-replacement behaves as required under forced races.

## Prototype phases

### P0 — isolated capability probe (no adversarial actor)

- Unique self-created temporary root only; no arbitrary path argument.
- Record Windows build, architecture/Python version, filesystem, volume serial and all API/NTSTATUS/Win32 errors.
- Open directory handle; query FileIdInfo; open child relative to it; compare identities.
- Test same-parent relative rename with absent and existing disposable targets.
- Flush and read back through handles; close every handle on success/failure.
- Retain evidence if any assertion fails.

### P1 — deterministic race harness (only after P0 review)

- Separate actor/victim processes and explicit barriers.
- Force parent rename/replacement between parent acquisition and child open; repeat between pending creation and publication.
- Force leaf replacement, junction/reparse insertion, hard-link insertion, delete-pending and sharing-violation cases.
- Assert operation remains attached to intended object or fails closed; compare handle IDs and sentinel hashes.
- Watchdog required. Preserve disposable evidence on unexpected state; do not auto-clean failed fixtures.

## Stop conditions

Any mutable full-path operation after trusted anchor establishment; fallback to Path.read_bytes/exists, mkstemp(dir=...), os.replace(path,target) or equivalent; unresolved reparse/identity; unsupported semantics; ambiguous rename; changed outside sentinel; or unproven forced interleaving => BLOCKED/UNKNOWN.

## Implementation decision

Do not modify `foq6/process_lock.py` or `foq6/updater_journal_store.py` yet. Complete and review P0 first, then design P1. Python ctypes is acceptable only as a probe; production NtCreateFile use requires separate ABI/compatibility review. Prefer a small audited native helper if ctypes cannot be proven.

## Microsoft references

- NtCreateFile: https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile
- OBJECT_ATTRIBUTES: https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes
- CreateFileW: https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew
- Directory handles: https://learn.microsoft.com/en-us/windows/win32/fileio/obtaining-a-handle-to-a-directory
- GetFileInformationByHandleEx: https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getfileinformationbyhandleex
- FILE_ID_INFO: https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info
- SetFileInformationByHandle: https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-setfileinformationbyhandle
- FILE_RENAME_INFO: https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info
- FlushFileBuffers: https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers

No release gate changes: target ACL, hostile race, actual Runtime Host/updater lifecycle and physical power-loss durability remain separate. Runtime Host and unattended updater remain disabled.
