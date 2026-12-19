# HPR-02 AccessCheck Spike Static Audit v0.1

## Status and scope

Static source review only. This document records source-level findings against the repository snapshot at commit `1b0e3a6f831cbbea5c08e66933436d7f10660eb4`. No Windows execution was performed by this audit, no ACL was changed, and no runtime source was modified.

Reviewed:
- `scripts/windows_effective_access_probe.cs`
- `scripts/test_windows_effective_access_probe.ps1`
- `scripts/inspect_windows_acl_readonly.ps1`
- `docs/WINDOWS_EFFECTIVE_ACCESS_QUALIFICATION_DESIGN.md`
- `docs/WINDOWS_NATIVE_EFFECTIVE_ACCESS_SPIKE_PLAN.md`

This is not a security certification and must not be treated as a test PASS.

## 1. Findings

### A-01 — Thread impersonation token is not queried

**Severity: BLOCKER for claims about the token used by an operation.**

The helper calls `OpenProcessToken(GetCurrentProcess(), ...)` and duplicates that process token. It never calls `OpenThreadToken`, nor does it determine whether the current thread is impersonating. A protected filesystem operation made while impersonating can therefore be authorized using a different token from the one the operation uses.

Required correction in a future test-only iteration:
- explicitly query the current thread token with `OpenThreadToken` and `OpenAsSelf=TRUE` where appropriate;
- distinguish `ERROR_NO_TOKEN` (no thread token; process token is applicable) from other errors;
- if impersonating, evaluate that token and record token type/level; do not silently fall back after an unexpected token-query failure;
- record token user, groups with attributes, restricted SIDs, integrity level and privileges.
- test both non-impersonating and impersonating fixtures.

### A-02 — Group and privilege semantics are not captured

**Severity: BLOCKER for effective-access qualification.**

The report records only the current user SID. It does not capture TokenGroups and their attributes, TokenRestrictedSids, TokenIntegrityLevel, or TokenPrivileges. The API call does receive a duplicated token, so Windows performs the access check using that token, but the evidence is insufficient to establish which token semantics were exercised or to diagnose why a right was granted/denied.

Required correction:
- query and report token metadata without reconstructing or modifying the token;
- preserve enabled, deny-only and mandatory group attributes;
- capture restricted SIDs and relevant privileges;
- redact secrets and avoid persisting token handles or credentials;
- if any required query fails, keep the result UNKNOWN.

### A-03 — Handle identity revalidation does not close path/ancestor races

**Severity: BLOCKER for race-resistant path-chain claims.**

The helper opens one object by absolute path with `FILE_FLAG_OPEN_REPARSE_POINT`, permits `FILE_SHARE_DELETE`, and queries the same handle identity twice. The same handle continues to refer to the same object, but this does not prove that the pathname still names that object, that ancestors were not replaced, or that the path chain is trusted. The open-reparse flag applies to the final component; it does not pin or validate every ancestor.

Required correction:
- keep this spike explicitly single-handle and non-race-qualified;
- do not describe the before/after same-handle identity comparison as path revalidation;
- a separate handle-chain test must open and validate each component relative to the preceding retained parent handle, with explicit share-mode policy;
- test parent replacement and final-component replacement independently;
- never use this helper as a production path authorization gate.

### A-04 — Owner SID is queried but not emitted

**Severity: MAJOR evidence gap.**

`GetSecurityInfo` returns the owner pointer, but the report does not convert or emit it. The design requires owner identity and policy treatment.

Required correction: emit the owner SID and distinguish missing owner, invalid owner SID and query failure. Do not infer that owner status alone grants all rights.

### A-05 — Null DACL and absent DACL are conflated

**Severity: MAJOR fail-closed diagnostic gap.**

The helper checks whether the returned DACL pointer is null and labels the result `NULL_OR_ABSENT`. It does not inspect the security descriptor control bits to distinguish a present null DACL from an absent DACL. These states have materially different Windows security semantics; neither may be treated as safe.

Required correction:
- query `SE_DACL_PRESENT` and `SE_DACL_PROTECTED` from the descriptor control;
- distinguish absent DACL, present-null DACL and present-empty DACL;
- keep all unqualified states UNKNOWN or BLOCKED according to the approved policy; do not silently treat them as equivalent.

### A-06 — API success and access grant are separate, but reporting needs explicit semantics

**Severity: MAJOR reporting requirement.**

The helper correctly has separate `api_call_succeeded` and `access_granted` fields. A successful `AccessCheck` call can legitimately return `accessStatus=false` when access is denied; that is not an API failure. The evidence schema and tests must preserve this distinction and must not treat a denied access as a failed API call.

Required correction:
- retain native API success, access status, granted mask, required privilege-set length and last-error only when the API call fails;
- assert both allowed and denied cases with known fixture ACLs;
- record requested and granted masks independently;
- do not infer that a zero granted mask on API failure means denial.

### A-07 — Generic mapping and object-specific masks need independent validation

**Severity: MAJOR correctness gate.**

The helper uses hard-coded generic mapping values and a set of file/directory-specific masks. The source review alone does not establish that every mapping matches the documented Windows file object mapping for every supported OS/filesystem and that all required rights are covered.

Required correction:
- verify constants against the Windows SDK definitions and documented file generic mapping;
- test generic read/write/execute/all mapping separately for file and directory objects;
- include FILE_ADD_FILE, FILE_ADD_SUBDIRECTORY, FILE_DELETE_CHILD, FILE_WRITE_ATTRIBUTES, FILE_WRITE_EA, DELETE, READ_CONTROL, WRITE_DAC and WRITE_OWNER;
- assert each right individually and include combined-mask tests only as supplemental evidence.

### A-08 — Advanced ACE and descriptor states are not detected

**Severity: BLOCKER for broad descriptor support claims.**

The helper passes the descriptor to `AccessCheck` but does not inventory ACE types or establish support for callback/conditional/object ACEs, claims, resource attributes, mandatory labels, or other advanced policy inputs. A successful API return is not proof that all policy semantics required by the deployment have been evaluated.

Required correction:
- parse descriptor control and ACE types for evidence only; do not implement a custom access algorithm;
- define an explicit supported descriptor profile;
- route unsupported or unqualified ACE forms to UNKNOWN;
- separately evaluate whether Authz resource-manager semantics are required;
- keep unsupported forms in negative fixtures.

### A-09 — PowerShell harness has incomplete non-mutation evidence

**Severity: MAJOR test coverage gap.**

The harness captures the file hash and SDDL for one file and SDDL for one directory. It does not capture owner separately, directory-entry inventory, all object identities, or SDDL/owner for every inspected object before and after. The temporary fixture cleanup occurs in `finally`, so evidence must be emitted and retained before cleanup.

Required correction:
- snapshot owner, SDDL, identity, file hashes and directory-entry inventory for all fixture objects before and after;
- compare exact snapshots;
- preserve structured reports as CI artifacts before cleanup;
- if any snapshot is missing or differs, fail the fixture and report UNKNOWN.

### A-10 — API probe currently has no policy decision authority

**Severity: EXPECTED LIMITATION; retain.**

The helper intentionally always emits `UNKNOWN` and `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED`. This is correct for a spike. Do not change it to PASS as a quick CI fix. A future evaluator needs policy inputs, full token evidence, descriptor coverage and a qualified fixture matrix before it can return PASS.

## 2. Prioritized next implementation boundary

Do not expand this helper into a production dependency. The next safe iteration, if approved, should be a test-only v0.2 spike on disposable Windows CI fixtures:

1. Add token acquisition provenance: thread token first, explicit no-thread-token handling, process token fallback only in that exact case.
2. Emit token user, group attributes, restricted SIDs, integrity level and privileges.
3. Emit owner SID and descriptor control state, distinguishing absent/null/empty DACL.
4. Verify generic mapping constants and complete the individual file/directory rights matrix.
5. Expand before/after non-mutation snapshots for every fixture object.
6. Keep path/ancestor race qualification out of scope and retain UNKNOWN for the overall gate.
7. Add fixtures for process token versus impersonation token, deny-only group, restricted token, null/absent/empty DACL, explicit/inherited ACE and unsupported ACE.
8. Preserve the public result as UNKNOWN until independent review and full matrix execution.

Do not add a new PASS branch in this iteration. Do not edit `foq6/process_lock.py`, updater/provisioner code, or PR #54 production behavior.

## 3. Evidence still required

| Gate | Current status | Evidence needed |
|---|---|---|
| Token source and impersonation | OPEN | Real process and thread-token fixtures with attributes |
| Owner/DACL state | OPEN | Owner SID and DACL control-state fixtures |
| Generic mapping and rights coverage | OPEN | SDK-backed constants and deterministic per-mask tests |
| Advanced ACE handling | OPEN | Supported profile plus UNKNOWN tests for unsupported forms |
| Non-mutation | OPEN | Full before/after object snapshots |
| Ancestor race resistance | OPEN | Separate parent-relative handle-chain qualification |
| Trusted anchor authentication | OPEN | Authenticated enrollment and anti-rollback evidence |
| Production HPR-02 | FAIL / BLOCKED | Production acquisition no longer redirected under adversarial race |

## 4. Current decision

**The native helper is a useful prototype, not an effective-access qualification result.** The highest-priority correctness gap is that it checks the process token even when an operation may execute under a thread impersonation token. The highest-priority security-boundary gap is that a single absolute-path handle does not authenticate or pin the ancestor chain.

ACL effective access remains UNKNOWN. Trusted-anchor qualification remains OPEN. Production HPR-02 remains FAIL / BLOCKED. PR #54 remains Draft/Open and must not merge on this evidence.
