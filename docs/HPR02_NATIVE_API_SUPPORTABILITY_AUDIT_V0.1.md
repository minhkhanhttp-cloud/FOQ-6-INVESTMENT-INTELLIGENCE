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
