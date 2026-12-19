# HPR-02 AccessCheck v0.2 Token Fixture Specification

## Status

Test-only implementation specification. No source code or workflow changes are authorized by this document. No Windows test execution is claimed. The public ACL gate remains UNKNOWN; production HPR-02 remains FAIL/BLOCKED.

## Objective

Prove which Windows security token is evaluated by the AccessCheck spike, especially when the calling thread is impersonating. Capture enough token metadata to make each result auditable without attempting to reconstruct a token or implement Windows authorization semantics in application code.

## 1. Token selection contract

The helper must select the token in this order:

1. Call `OpenThreadToken(GetCurrentThread(), TOKEN_QUERY | TOKEN_DUPLICATE, TRUE, ...)`.
2. If and only if the call fails with `ERROR_NO_TOKEN`, record `token_source=PROCESS_FALLBACK_NO_THREAD_TOKEN` and call `OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY | TOKEN_DUPLICATE, ...)`.
3. If the thread-token call fails for any other reason, return UNKNOWN with the exact Win32 error. Do not silently use the process token.
4. If a thread token is returned, record `token_source=THREAD_IMPERSONATION`. Query its token type and impersonation level. If the token cannot be duplicated at SecurityImpersonation for the AccessCheck call, return UNKNOWN.
5. Never use `WindowsIdentity.GetCurrent()` alone as proof of the token passed to AccessCheck. The report must derive the evaluated identity from the actual selected token handle.

The helper must close every token handle on every return/exception path. It must not enable privileges, adjust token groups, change impersonation state, or call RevertToSelf on the caller's thread.

## 2. Minimum token evidence

For the exact token handle passed to AccessCheck, report:

- TokenUser SID.
- TokenType and, for an impersonation token, TokenImpersonationLevel.
- TokenGroups as SID plus raw attributes and decoded flags (enabled, enabled-by-default, deny-only, integrity, integrity-enabled, logon-ID, resource).
- TokenRestrictedSids as SID plus attributes.
- TokenIntegrityLevel SID and mandatory policy where available.
- TokenPrivileges as LUID plus attributes (enabled/default-enabled); do not resolve privilege names as a prerequisite for preserving the raw identity.
- Query status and Win32 error separately for each information class.

Do not persist credentials, token handles, authentication material, or environment secrets. Avoid logging user names where SID evidence is sufficient. Any required information class that cannot be queried makes the report UNKNOWN; it must not be silently omitted.

## 3. Disposable fixture design

All ACL mutations occur only under a uniquely named temporary directory created by the test harness. No fixture may target the user's real FOQ-6 data directory.

### TF-01 — No thread impersonation

- Start the helper on a normal CI thread with no impersonation token.
- Expected source: `PROCESS_FALLBACK_NO_THREAD_TOKEN`.
- Expected evaluated user SID: the process token's TokenUser SID.
- Expected status: UNKNOWN (the spike is not qualified).

### TF-02 — Thread impersonation token differs from process token

- Create or obtain an isolated disposable local test identity using the approved CI mechanism; do not embed passwords or credentials in source or logs.
- Log on that identity and obtain its real token.
- Impersonate on the test thread only for the duration of the probe.
- Ensure the test identity SID differs from the process identity SID.
- Expected source: `THREAD_IMPERSONATION`.
- Expected evaluated user SID: the impersonated thread token SID, not the process token SID.
- Expected status: UNKNOWN.

If CI cannot safely create or log on an isolated identity, TF-02 is NOT_RUN. A fabricated SID or hand-built token is not an acceptable substitute.

### TF-03 — Unexpected thread-token query failure

- Exercise a controlled test seam that returns a non-`ERROR_NO_TOKEN` failure.
- Expected behavior: UNKNOWN with the exact error; process-token fallback must not occur.
- This seam tests branching only and is not evidence of Windows token authorization behavior.

### TF-04 — Deny-only group and restricted token

- Use a real restricted/deny-only token fixture if supported by the runner and safe to create.
- Preserve group attributes and restricted SID entries exactly.
- If the environment cannot produce a real token with the required attributes, mark NOT_RUN; do not synthesize a token or infer semantics from SID strings.

### TF-05 — Cleanup and non-mutation

- Always revert thread impersonation in the fixture's own controlled scope and close logon/token handles.
- Verify the original thread/process security context is restored after the test.
- Snapshot fixture file hashes, owner, SDDL and directory entries before/after inspection.
- A cleanup or snapshot failure is a test failure and leaves the overall result UNKNOWN.

## 4. AccessCheck result contract

For each individual requested access mask, preserve:
- API call success/failure;
- accessStatus (granted/denied) only when API call succeeded;
- granted access mask;
- privilege-set buffer size and retry count;
- Win32 error only for API failure;
- exact token-source and token identity evidence;
- object identity and descriptor fingerprint associated with the check.

A successful API call with `accessStatus=false` is a successful denial decision, not an API failure. A failed API call is UNKNOWN, not a denial. No aggregate PASS may be emitted by this spike.

## 5. Required negative tests

- Thread token exists and differs from process token: process token must never be used.
- Thread token query returns access denied or another unexpected error: no process fallback.
- Thread token query returns ERROR_NO_TOKEN: process fallback is allowed and recorded.
- TokenGroups contains deny-only SID: raw attributes preserved.
- Restricted SID list is non-empty: raw entries preserved.
- Token information query fails: UNKNOWN with information-class identifier and error.
- AccessCheck API fails: UNKNOWN, not access denied.
- AccessCheck succeeds but denies requested mask: record successful denial.
- Cleanup fails or original context is not restored: fail test and preserve evidence.

## 6. CI integration boundaries

- Add a separate test step only after the implementation is reviewed.
- Run on Windows 2022 and windows-latest; expand to supported Windows 10/11 and filesystems before qualification.
- Keep the existing HPR-02 production-path race test independent and mandatory.
- Do not set `FOQ6_ENABLE_WINDOWS_LIFECYCLE_SMOKE` as part of this work.
- Do not modify `foq6/process_lock.py`, updater/provisioner runtime, production ACLs, or trusted-anchor enrollment.
- Do not change PR #54 from Draft or merge it because token fixtures pass.

## 7. Acceptance criteria

The token-provenance subtest can be called PASS only when all applicable fixtures execute on Windows and prove the exact token handle passed to AccessCheck. Overall ACL qualification remains UNKNOWN until descriptor coverage, complete rights matrix, non-mutation evidence, API contract review and supported-platform qualification also pass.

The HPR-02 production gate remains FAIL/BLOCKED until the production acquisition path no longer creates or retains the lock leaf in an attacker-controlled redirected target under the adversarial race test.


## 8. v0.2 test-only implementation status

The isolated helper \`scripts/windows_token_acquisition_probe.cs\` and harness
\`scripts/test_windows_token_acquisition_probe.ps1\` implement the token-selection
branch and are wired as a separate Windows Smoke Test step.

Implemented checks:
- Real current-thread \`OpenThreadToken\` attempt with \`OpenAsSelf=TRUE\`.
- Process-token fallback only for \`ERROR_NO_TOKEN\`.
- Unexpected thread-token errors preserve the error and prohibit fallback.
- Selected token user SID is read from the selected handle; the duplicated token's
  user SID must match.
- Token type and impersonation level applicability are recorded.
- TokenUser, TokenGroups, TokenRestrictedSids, TokenIntegrityLevel,
  TokenMandatoryPolicy and TokenPrivileges information classes are queried;
  raw returned buffers are retained as Base64 evidence alongside per-query status.
- Deterministic injected-delegate seams exercise the unexpected-error and
  ERROR_NO_TOKEN branches without pretending to create real Windows tokens.
- Selected and duplicate handles are closed in a finally block.

Explicit limitations:
- TF-02 (real thread impersonation with a different user SID) is not created by
  this change; it remains NOT_RUN unless the CI environment can safely supply
  an isolated identity and logon mechanism.
- TF-04 (real deny-only/restricted token) remains NOT_RUN.
- Raw token information buffers are diagnostic evidence; this first harness
  does not yet decode every group SID/attribute, restricted SID entry, integrity
  SID/policy, or privilege LUID/attributes into a normalized schema.
- No AccessCheck decision, ACL qualification, or production authorization claim
  is made by this helper. Overall status remains UNKNOWN.
- CI execution must be inspected before calling even the token-acquisition
  branch tests PASS. Compilation or API failures remain failures, not waivers.
