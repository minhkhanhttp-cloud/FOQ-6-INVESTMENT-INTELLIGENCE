# Windows Data-Directory ACL Qualification Plan v0.1

## Status

Design and qualification plan only. No ACL inspection command is enabled by this document, and no permission is changed. Current ACL safety status is `UNKNOWN` until the checks below have been implemented, exercised on supported Windows versions, and reviewed on the intended installation layout.

## Objective

Prove that the canonical FOQ-6 data directory, runtime lock, journal, backup and restore destinations cannot be modified by an untrusted local principal. This is a prerequisite for relying on the portable Python path checks.

The policy must cover both:
- accidental exposure through inherited permissions or broad local groups; and
- a hostile concurrent process attempting to replace directory entries after path validation.

ACL checks do not replace reparse-point checks, lifecycle locking, SQLite integrity checks, or backup verification.

## Protected objects and scope

Inspect the canonical path and every existing ancestor from the volume root to the target. Do not create missing directories merely to inspect them.

| Object | ACL scope |
|---|---|
| Configured data directory | Directory DACL, owner, inheritance flags, and parent chain |
| Runtime lock and updater journal | Leaf file plus containing directory; the directory controls replacement/deletion |
| Backup destination | Existing file if present; otherwise nearest existing parent directory and its full parent chain |
| Restore destination | Existing file if present; otherwise nearest existing parent directory and its full parent chain |
| Application versions, staging, active pointer | Separate deployment-root review before updater activation |

Resolve the canonical path before inspection. If any path component is a symlink, junction, mount point, or other reparse point, return `BLOCKED` or `UNKNOWN` according to the component and do not follow it silently. Re-check path identity immediately before any later operation; this plan itself performs no writes.

## Trust principals

The deployment must explicitly identify the expected user or service SID. Do not infer the intended identity from a display name, folder name, or current interactive session.

The baseline trusted principals are:
- the exact FOQ-6 user/service SID;
- Local System (`S-1-5-18`);
- local Administrators (`S-1-5-32-544`).

Additional principals may be allowed only through a documented, least-privilege exception reviewed for the deployment. Do not hard-code localized account names.

Broad principals that require scrutiny include Everyone, Authenticated Users, BUILTIN Users, Interactive, and remote/network logon groups. Their presence alone is not a definitive effective-access result: evaluate the actual allow/deny ACEs, group membership, inheritance, and requested rights. Do not use a simplistic string match as a security decision.

## Rights that matter

Evaluate effective write-capable access, including:
- create files / write data;
- create directories / append data;
- write attributes and extended attributes where they can affect application behavior;
- delete child, delete, and modify;
- write permissions (WRITE_DAC) and take ownership (WRITE_OWNER);
- generic write, generic all, and inherited equivalents.

A principal able to change a parent directory's DACL, ownership, or child entries may be able to bypass a safe-looking leaf ACL. Therefore inspect the complete ancestor chain, not only the data directory itself.

Read-only rights such as list/read/traverse are not a write violation by themselves. Deny ACEs must be evaluated with Windows effective-access semantics; a raw ACE listing is diagnostic evidence, not proof that access is denied.

## Initial diagnostic implementation

`scripts/inspect_windows_acl_readonly.ps1` provides an initial read-only ACL inventory for an existing file or directory and its existing parent chain. It records owner, ACE identity/SID, allow/deny type, rights, inheritance, and path-level findings. It does not create missing paths or change ACLs or file contents.

This is deliberately not the final effective-access checker:
- an obvious write-capable allow ACE for a broad or non-approved SID yields `BLOCKED`;
- absence of such an ACE yields `UNKNOWN`, never `PASS`;
- unresolved identities, unreadable ACLs, and reparse points remain visible as unknown findings;
- the Windows CI smoke test checks that the script runs, never emits `PASS`, and leaves a sentinel file unchanged.

The diagnostic is useful for collecting evidence, but it does not yet calculate effective access across nested group membership, deny ACE ordering, privileges, claims, or all Windows authorization semantics. Do not use it as an updater authorization gate.

## Required read-only assessment behavior

A future preflight command must:
1. Run without elevation where possible and report the identity/SID used for assessment.
2. Read owner, DACL, inheritance state, and ACE details without changing them.
3. Evaluate effective access for the intended identity and relevant untrusted local principals using Windows access-check semantics, including group membership and ACE order.
4. Distinguish explicit from inherited ACEs and identify the ancestor from which each inherited permission originates.
5. Report unresolved SIDs, unsupported ACE types, unreadable ACLs, unavailable effective-access evaluation, and races as `UNKNOWN`, never as `PASS`.
6. Recheck canonical path and file identity before reporting a stable result.
7. Emit structured output with per-path status, principal, rights, ACE origin, and reason codes.
8. Never call `Set-Acl`, `icacls /grant`, `icacls /reset`, take ownership, create directories, or alter file attributes.
9. Never delete, rename, replace, or rewrite the database, WAL/SHM files, backups, journal, lock, staging, or rollback artifacts.

## Status model

| Status | Meaning | Gate behavior |
|---|---|---|
| `PASS` | Effective write access is limited to the approved trusted principals and all path components were inspected | May satisfy the ACL sub-gate only |
| `BLOCKED` | A non-approved principal has effective write-capable access, or a forbidden reparse/path condition is found | Stop; no updater or runtime activation |
| `UNKNOWN` | ACL cannot be read/evaluated completely, SID is unresolved, path changed during inspection, or platform semantics are unsupported | Fail closed; operator review required |
| `PASS_WITH_WARNING` | Only documented, approved exceptions exist and are explicitly visible in the report | Does not silently satisfy a stricter production policy; explicit review required |

Missing directory, inaccessible ancestor, unsupported filesystem, and network/synchronized storage must not be reported as `PASS`.

## Qualification matrix

Run on Windows 10 and Windows 11, on each supported filesystem and installation layout:

- default per-user installation under `%LOCALAPPDATA%\FOQ-6\data`;
- custom data directory on another local volume;
- service identity, if a Windows service is introduced;
- inherited broad write ACE on the data directory;
- explicit broad write ACE on an ancestor;
- approved user plus Administrators and SYSTEM only;
- unresolved SID and unreadable ancestor ACL;
- inheritance disabled and protected DACL;
- concurrent rename/reparse-point replacement attempt during inspection;
- backup and restore targets under both safe and unsafe parents.

For each case, assert the expected status and prove the checker did not modify any ACL, file content, directory entry, or recovery artifact. Preserve the before/after ACL and file hashes in CI diagnostics where feasible.

## Concurrency and native-handle boundary

A read-only ACL report is a point-in-time observation. It cannot prevent a process with directory write access from racing a later open/replace. The production operation must therefore:
- require trusted ACLs on the data root and ancestors;
- hold the shared lifecycle lease for the entire mutation;
- revalidate path identity at the operation boundary; and
- use a native Windows handle-based implementation with appropriate reparse-point controls if the threat model includes an untrusted writer who can modify the directory concurrently.

Do not claim that a Python `lstat`/open/`fstat` sequence closes this race.

## Release decision

Until this plan is implemented and qualified on the actual target installation:
- ACL status remains `UNKNOWN`;
- Windows runtime-host and unattended updater activation remain blocked;
- the current offline CLI and explicit backup/restore operations retain their existing narrow scope;
- no automatic ACL repair or permission broadening is authorized.

This plan does not authorize changing any user or system permissions.
