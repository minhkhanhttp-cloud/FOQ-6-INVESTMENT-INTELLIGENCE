# Windows Native Effective-Access Spike Plan v0.1

## Decision

Implement the first native spike as a small, separately testable C# P/Invoke helper invoked by the existing PowerShell CI harness. Keep `inspect_windows_acl_readonly.ps1` diagnostic-only until the helper has passed the complete qualification gate. Do not add an effective-access `PASS` status in this spike.

This is an implementation direction, not approval to enable lifecycle smoke, Runtime Host, updater, or production ACL changes.

## Why this boundary

- PowerShell remains the orchestration and disposable-fixture layer already used by Windows CI.
- Native handle, token, security-descriptor, and authorization API lifetimes are easier to audit in one typed interop boundary than in scattered PowerShell calls.
- The helper can expose structured native diagnostics while keeping the current report schema and fail-closed behavior unchanged.
- The first spike can be compiled in CI without introducing a new persistent runtime dependency; if compilation/runtime support is inconsistent across supported Windows builds, stop and reassess rather than silently falling back.

## Spike 1: current-process token + one object handle

The first prototype is limited to the current process token and a single file or directory. It must:

1. Open the target with read-control/read-attributes access and the appropriate directory flag; use `FILE_FLAG_OPEN_REPARSE_POINT` so a reparse point is identified rather than silently traversed.
2. Obtain the final path and stable file identity from that same handle. Do not close and reopen by path between identity and security-descriptor reads.
3. Read the owner and DACL from the handle using a handle-based native security query. A missing/null DACL, unreadable descriptor, unsupported object type, or failed identity query must not be interpreted as safe.
4. Obtain the actual current process token with `OpenProcessToken`; query TokenUser, TokenGroups (including enabled/deny-only attributes), TokenRestrictedSids, TokenIntegrityLevel, and relevant privileges. Preserve attributes; do not rebuild a token from account names or SID strings.
5. Call `AccessCheck` with the real token, the descriptor read from the same object handle, and the documented file generic mapping. Allocate/retry the privilege-set buffer using the API-reported required size. Preserve the API call result, granted mask, access status, and native error.
6. Evaluate each requested operation independently. At minimum: file read data, write data, append data, write attributes, delete, write DACL, and take ownership; directory list/read, create file, create directory, delete child, write attributes, delete, write DACL, and take ownership. Never infer all-write safety from a single generic write probe.
7. Revalidate the handle's file identity and final path immediately before emitting the result. Any mismatch or inability to revalidate is `UNKNOWN`.
8. Return a structured diagnostic object only. Until the full threat model and matrix are qualified, the public gate remains `UNKNOWN` (or `BLOCKED` for a conclusive policy violation).

## AccessCheck / Authz comparison

The first spike uses `AccessCheck` for ordinary discretionary ACL evaluation with the actual process token. A second, separate comparison must evaluate whether `AuthzAccessCheck` is needed for resource-manager context, claims, conditional ACEs, or other advanced authorization semantics.

Do not claim the APIs are interchangeable. If the descriptor/token contains semantics the selected API path does not faithfully support, return `UNKNOWN`. Do not write a custom ACE-ordering or group-expansion algorithm.

## Required spike fixtures

All fixtures are created under a unique disposable `%TEMP%` directory and removed only after evidence is captured:

- read-only current token: read succeeds; every enumerated mutation probe is denied;
- explicit write ACE for the current test principal: exact write probe is granted;
- applicable deny ACE combined with allow ACE: result follows native Windows authorization;
- inherited allow and protected DACL: effective result and descriptor metadata both recorded;
- deny-only group and restricted token: attributes preserved and unsupported semantics fail closed;
- unresolved SID, null/unreadable DACL, unsupported ACE: `UNKNOWN` unless native evaluation is conclusive;
- reparse point and handle/path replacement attempt: no path-only success;
- file and directory operation masks tested independently.

The harness must capture SDDL, owner, file identity, file hashes, and directory-entry inventory before and after every inspection. Any difference is a test failure and the reported gate is `UNKNOWN`.

## CI and release constraints

- Run on supported Windows 10 and Windows 11 environments before qualification.
- Keep the existing three lifecycle smoke steps behind `FOQ6_ENABLE_WINDOWS_LIFECYCLE_SMOKE == 'true'`; do not set this variable as part of the spike.
- The native helper must not call Set-Acl, icacls mutation commands, take ownership, or change any descriptor.
- Preserve the existing inspector's `BLOCKED` / `UNKNOWN`-only contract.
- PR #43 remains Draft. No merge, deployment, real data-directory inspection, Runtime Host activation, or updater activation is authorized by this plan.
