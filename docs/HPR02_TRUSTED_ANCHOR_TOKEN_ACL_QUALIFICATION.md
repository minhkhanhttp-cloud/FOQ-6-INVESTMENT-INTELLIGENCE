# HPR-02 Trusted-Anchor and Token/ACL Qualification Gate

Status: **NOT QUALIFIED / BLOCKED**
Scope: test-only qualification planning for PR #57. This document does not authorize production changes, rollout, or a change to the existing production race test.

## Evidence already available

The Windows qualification runs have demonstrated that a retained volume-root handle can be used as the starting point for parent-relative traversal, with per-component handle identity and reparse checks. The integrated test-only prototype also creates the lock leaf relative to the retained final data-directory handle.

The existing tests demonstrate useful sharing behavior:
- mutable ancestors are opened without FILE_SHARE_DELETE, preventing rename/replacement while retained;
- the data directory retains write sharing needed by same-directory journal/backup operations;
- the lock leaf is opened without delete sharing and remains tied to the handle used for byte-range locking and PID metadata;
- journal atomic replacement, backup hard-link publication, and SQLite WAL/backup checks pass in the prototype.

These results establish a viable experiment, not a production trust decision. In particular, the volume root is currently the Windows runner's volume root. It is not an authenticated FOQ-6 installation anchor.

## Gate A — trusted anchor provenance

Before any production adapter is considered, define and test how the installation/data root becomes trusted.

Required evidence:
1. An explicit provisioning source identifies the expected installation root. The root must not be inferred solely from the process current directory, an environment variable, or a caller-controlled path.
2. Provisioning records the expected volume identity and root-directory file identity (volume serial plus 128-bit file ID where supported).
3. At runtime, the implementation opens the volume root and walks every component relative to the preceding retained handle. Each component is checked for expected identity where provisioned, directory type, and reparse status.
4. Mount-point and volume-boundary behavior is explicit. A path crossing to another volume must either be rejected or validated against an independently provisioned volume identity; it must not be silently accepted.
5. Provisioning replacement, reinstall, relocation, backup/restore, and legitimate data-directory migration have documented re-enrollment rules.
6. If the platform/filesystem cannot provide the required identity guarantees, fail closed with a documented diagnostic rather than silently falling back to pathname-based open.

Acceptance tests:
- Replace each path component with a junction/symlink between discovery and open; the retained-handle walk must either remain bound to the originally validated object or fail closed.
- Substitute a different volume or mount point at every supported boundary; assert the configured policy.
- Recreate a directory with the same name but a different file ID; reject it unless a deliberate re-provisioning operation updates the trusted identity.
- Exercise legitimate relocation/re-provisioning and verify that trust changes only through the explicit provisioning path.
- Preserve forensic evidence and fixtures on failure; cleanup must never traverse a substituted junction.

## Gate B — effective token and ACL qualification

The current HPR-02 prototype does not yet prove effective access under the actual process/thread security token. Existing test-only probes provide partial evidence, but the gate remains UNKNOWN and must not be used as a production authorization.

Required evidence:
1. Capture whether the thread is impersonating. Resolve the effective token using the thread token when present, otherwise the process token; record token type, impersonation level, user SID, enabled groups, restricted SIDs, integrity level, and relevant privileges. Do not log secrets or token handles.
2. Build controlled temporary directory ACL fixtures with explicit allow and deny cases for the effective user/group and a restricted token.
3. Evaluate requested directory and lock-leaf access using Windows access-check APIs against the effective token and actual security descriptor. Compare the result with the native open result; explain expected differences caused by mandatory integrity, privileges, share modes, or filesystem semantics.
4. Exercise an impersonated thread and a non-impersonated thread. Verify that a helper does not accidentally open with the process token when the operation is intended to honor the thread's effective token.
5. Test least-privilege desired-access masks for ancestor directories, data directory, and lock leaf. Avoid requesting broad rights merely because a prototype happened to succeed.
6. Test ACL changes while handles are retained and document intended semantics: existing handles retain granted access, while new opens are evaluated against the updated security descriptor.
7. Treat unsupported token information classes, API errors, and ambiguous access decisions as a qualification failure, not as an allow.

Acceptance tests:
- User allowed / group denied; user denied / group allowed; explicit deny overriding allow; inherited ACE; restricted-token SID; low-integrity token where supported.
- Process token versus impersonation token, including impersonation disabled and reverted.
- ACL changed between preflight and open; the actual open must be authoritative and must not rely on a stale preflight AccessCheck.
- AccessCheck prediction and native open outcomes are captured side-by-side with exact desired-access and share-access masks.
- Run on Windows latest and Windows Server 2022; keep OS/API behavior distinct from test-harness assertions.

## Gate C — native API and filesystem supportability

The prototype currently uses NtCreateFile with OBJECT_ATTRIBUTES.RootDirectory and OBJ_DONT_REPARSE. Before production use:
- document supported Windows versions and filesystem types;
- verify status handling, handle ownership, cancellation, and cleanup on every failure boundary;
- test whether the chosen API surface is supportable for the project's deployment and maintenance policy;
- provide a documented fail-closed path when a required primitive is unavailable;
- do not replace native relative-open behavior with a path-based fallback.

## Gate D — production integration entry criteria

No production adapter or change to foq6/process_lock.py until Gates A–C have reviewable evidence. When integration is authorized, it must preserve:
- the existing production parent-directory junction-race test unchanged;
- persistent lock and byte-range locking semantics;
- PID metadata on the same opened file identity;
- updater journal atomic replace, backup publication, and SQLite behavior;
- cleanup and handle-lifecycle guarantees.

## Latest token/ACL probe findings (Windows CI run #445)

- The existing PowerShell/C# token-acquisition probe exercises the real runner thread token path, including the strict ERROR_NO_TOKEN-only process fallback. Its real-run result is intentionally UNKNOWN; deterministic error seams pass. This is branch/identity evidence, not proof of effective ACL access.
- The existing PowerShell/C# native AccessCheck spike uses GetSecurityInfo on a real disposable file and directory, duplicates a token, and invokes AccessCheck. In the recorded #445 run its AccessCheck calls succeeded, but the report deliberately remains UNKNOWN. It does not yet cover a controlled allow/deny DACL matrix, restricted-token cases, impersonated-thread AccessCheck, or side-by-side native open outcomes.
- A separate Python ctypes duplicate was attempted and failed with WinError 1338 on both Windows runners, including after conversion to an absolute security descriptor. That duplicate has been removed from the workflow and deleted rather than leaving a known-failing parallel probe. The existing C# spike is retained as the supported test harness pending extension; this cleanup does not qualify Gate B.
- The #445 Windows run still failed the unchanged production parent-directory junction race with FAIL_REDIRECTED_ACQUISITION. Prototype relative-handle and storage-consumer evidence remains separate and cannot override this result.

## Current decision

- Production parent-directory junction race: **FAIL**.
- HPR-02: **FAIL / BLOCKED**.
- Test-only volume-root/relative-handle prototype: **PASS in recorded Windows CI runs**, but uses a runner-volume anchor and is not trusted provisioning.
- Effective token / ACL qualification: **PARTIAL PROTOTYPE ONLY — UNKNOWN / NOT QUALIFIED**.
- Production code: **NO CHANGE**.
- Merge / rollout: **NOT AUTHORIZED**.

Next work item: extend the existing C# AccessCheck spike with controlled allow/deny DACL fixtures and compare AccessCheck decisions against actual native opens under the selected effective token; add impersonation and restricted-token cases. Run on both Windows CI runners. Keep trusted-anchor provisioning as a separate gate; do not treat an ACL probe as proof that the anchor itself is trusted.

## Follow-up source audit — effective-token mismatch

A source-level audit of the existing C# AccessCheck spike found a concrete mismatch between the intended Gate B contract and the implementation:

- `WindowsEffectiveAccessProbe.Inspect()` calls `OpenProcessToken(GetCurrentProcess(), ...)` directly.
- It then duplicates that process token and passes the duplicate to `AccessCheck`.
- It does not call `OpenThreadToken`, detect `ERROR_NO_TOKEN`, or select the thread impersonation token.
- Therefore, on an impersonating thread, the AccessCheck result describes the process token rather than the thread's effective impersonation token. Matching user SID in the ordinary non-impersonating runner case does not close this gap.
- The separate `Hpr02TokenAcquisitionProbe` does implement thread-token-first acquisition and strict `ERROR_NO_TOKEN`-only process fallback, but its selected token is not currently passed into the AccessCheck spike. The two probes are separate evidence paths, not an end-to-end token-to-ACL test.

This is a qualification defect in the test harness, not a demonstrated production ACL defect. No production source or race test was changed.

Required correction before claiming Gate B evidence:
1. Refactor the AccessCheck spike to consume one explicitly selected effective token handle, obtained with the same thread-first / `ERROR_NO_TOKEN`-only fallback contract.
2. Keep that selected token alive for both AccessCheck and the paired native open. Do not reacquire a potentially different token between the two operations.
3. Run the paired native open on the same thread while the intended impersonation context is active; capture desired-access and share masks plus the native error.
4. Add a controlled impersonation fixture where the thread token has deliberately different access from the process token. Assert that the AccessCheck and native-open outcomes follow the thread token, not the process token.
5. Retain explicit UNKNOWN/FAIL behavior for unsupported token types, missing required token information, API errors, or mismatched AccessCheck/native-open results.

## Latest workflow observation — commit 9a87de6

- Quality Checks run #614 completed successfully.
- Windows Smoke Test run #447 is not a full green result: the `windows-latest` HPR-02 API-probe job completed successfully, while the `windows-2022` HPR-02 API-probe job and the separate Windows storage/recovery job were cancelled before checkout/test execution.
- Consequently, run #447 supplies one-runner test-only prototype evidence only. It does not re-run the unchanged production parent-directory junction-race test and does not qualify Gate B.

## Effective-token selection correction in the AccessCheck spike

Commit `20db14d` updates the C# spike so it no longer unconditionally evaluates the process token:

- It calls `OpenThreadToken` on the current thread first.
- It falls back to `OpenProcessToken` only when the thread call fails with `ERROR_NO_TOKEN` (1008).
- Any other thread-token error is recorded as a finding and stops the probe; it does not silently switch identities.
- The selected token handle is duplicated once and that duplicate is supplied to the existing AccessCheck calls.
- The PowerShell harness now asserts the reported source and requires the process fallback error to equal 1008.

This closes the previously identified process-token-only selection defect for the AccessCheck calls. It does **not** yet establish Gate B: the harness still lacks a deliberately impersonated thread fixture with process/thread permissions that differ, controlled allow/deny DACL cases, restricted-token cases, and a paired native open under the same impersonation context and desired-access mask. The probe status remains UNKNOWN and cannot authorize production.

The target metadata handle is still opened by the probe before token selection; this is only a read-only descriptor-inspection fixture. It is not the native-open comparison required by Gate B.

## Follow-up — retained original OpenThreadToken vs DuplicateToken after RevertToSelf (Windows Smoke Test #487)

Reviewed PR head: `ece48fceec3eb5b7e18cf9176ed2d8d276ba690f`.

The test-only impersonation fixture now retains two handles across `RevertToSelf`:

1. The original impersonation-token handle returned directly by `OpenThreadToken` while the fixture thread is impersonating.
2. A new `DuplicateToken` copy made from that exact retained `OpenThreadToken` handle (not from the original primary token).

The test then evaluates both retained handles against the **same real filesystem security descriptor** after the current thread has reverted to the process identity. It also rechecks the target file identity before and after the paired AccessCheck operations.

### Observed result

Windows Smoke Test #487: [run 50756184209](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50756184209).

- The original retained token SID and duplicate token SID both equal the disposable fixture user's SID.
- The original token handle remains usable after `RevertToSelf`.
- The duplicate token handle remains usable after `RevertToSelf`.
- Against the same filesystem descriptor, both handles grant `READ_DATA` and deny `WRITE_DATA`.
- `same_access_decisions=true`; target file identity is stable across the comparison.
- During impersonation, the earlier direct-vs-duplicate AccessCheck comparison also produced matching READ-grant / WRITE-deny results.
- The separate native-open fixture still observes read allowed and write denied under the impersonated thread, then process write allowed after `RevertToSelf`.
- Both HPR-02 API-probe matrix jobs (Windows Server 2022 and windows-latest) passed; Quality Checks #654 passed; the regression/recovery stage passed.

### Interpretation and limits

For the tested disposable local NTFS file and requested READ_DATA / WRITE_DATA masks, no access-decision difference was observed between the retained original `OpenThreadToken` handle and its `DuplicateToken` copy, including after `RevertToSelf`. This rules out the specific hypothesis that the earlier AccessCheck failure was caused merely by using the original token handle rather than its duplicate in this fixture.

It does **not** establish full token equivalence. The next token-specific qualification should compare the security-relevant token metadata (token type and impersonation level, user SID, enabled group SIDs and attributes, restricted SIDs, integrity SID, mandatory policy, and privileges), while treating token-instance identifiers such as TokenId/ModifiedId separately. It should also retain the native-open comparison under the same effective thread context and exact requested access masks. Any unavailable or ambiguous token information remains UNKNOWN.

The Windows Smoke Test overall remains **FAIL** because the unchanged production parent-directory junction race still reports `FAIL_REDIRECTED_ACQUISITION`, with `external_lock_exists=true` and `external_lock_exists_after_release=true`. This token result cannot override that production gate.

**Decision unchanged:** HPR-02 **FAIL / BLOCKED**; PR #57 Draft/Open; no changes to `foq6/process_lock.py` or `tests/test_windows_hpr02_race.py`; no pathname fallback, merge, or rollout.


## Windows Smoke Test #488 — repeated gate result and token metadata follow-up

Reviewed head: `55c5907ac12e433f3616aafcde6411ae803421cf`.

Run [50756431819](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50756431819):
- Both isolated HPR-02 API-probe matrix jobs (Windows Server 2022 and windows-latest) passed, including the volume GUID mount-point probe, publication-handle probe, handle-lifecycle probes, and token/AccessCheck fixtures.
- Regression/recovery tests passed.
- The unchanged production parent-directory junction-race qualification failed with `FAIL_REDIRECTED_ACQUISITION`; the captured evidence reports `external_lock_exists=true` and `external_lock_exists_after_release=true`.
- The run therefore remains a failed Windows Smoke Test. Passing isolated probes do not override the production race failure.

The next token-specific experiment remains a semantic metadata comparison of the retained original `OpenThreadToken` handle and the `DuplicateToken` handle derived from it. Required fields are token type, impersonation level, user SID, group SIDs and attributes, restricted SIDs, integrity SID, mandatory policy, and privileges/attributes. Token instance identifiers (TokenId, AuthenticationId, ModifiedId) must be reported separately and must not be treated as identity-equivalence assertions. Variable-length token information must be parsed by structure and SID boundaries; raw buffer equality is not valid because structures contain pointers and padding. Missing/unsupported fields remain UNKNOWN.

No production code or locked race test was changed. HPR-02 remains FAIL / BLOCKED; PR #57 remains Draft/Open; no pathname fallback, merge, or rollout.


## Retained token semantic metadata probe — implementation awaiting Windows CI

Added a test-only structured comparison to `WindowsEffectiveAccessProbe.CompareTokenMetadata`, wired into the disposable impersonation fixture and PowerShell assertions.

The parser reads `GetTokenInformation` classes individually and normalizes:
- Token type and impersonation level.
- User SID.
- Group SIDs with attributes, sorted for order-independent comparison.
- Restricted SIDs with attributes.
- Integrity SID and its attributes (`TOKEN_MANDATORY_LABEL` layout).
- Mandatory policy.
- Privilege LUIDs and attributes, sorted for order-independent comparison.

`TokenId`, `AuthenticationId`, and `ModifiedId` are reported separately from semantic equality. The parser does not compare raw variable-length token buffers, because token structures contain pointers, architecture-dependent alignment, and padding. Missing or malformed fields yield UNKNOWN/incomplete evidence; no PASS state is emitted by the probe.

The fixture asserts stable semantic properties only: both handles are impersonation tokens at SecurityImpersonation level, both user SIDs match the disposable fixture SID, all required metadata fields were returned, and the semantic field comparison matches. It does not assert equality of token instance identifiers.

Implementation commits:
- `7c8e5ec881ec8242d58862339038481b7c166a1c` — structured token metadata parser and comparison.
- `0412fe75f134e8c887f06581570c7473c627c9e6` — fixture wiring.
- `fb3385847470fd248eedabfa963b9638688c1f0e` — PowerShell semantic assertions.
- `5551cf3543306a319064709f26ce55c8c426c8f4` — corrected TOKEN_MANDATORY_LABEL parsing and TOKEN_STATISTICS offsets.

The Windows run that started during these successive pushes was cancelled by a newer commit before completing the final parser revision. Therefore the new parser is **not yet CI-qualified**; the next Windows Smoke run must target the final commit and its logs must be inspected. HPR-02 remains FAIL / BLOCKED until the unchanged production race gate passes.


## Windows Smoke Test #494 — structured token metadata result

Run [50761893831](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50761893831), head `c71d981cbae408fcff7fdfc572ccb3cfcc383ec6):
- Both HPR-02 isolated API-probe jobs passed: Windows Server 2022 and windows-latest.
- The disposable real impersonation fixture and the new retained-token metadata comparison completed successfully; the PowerShell assertions passed.
- Original and duplicate handles matched for token type (`IMPERSONATION`), impersonation level (`SECURITY_IMPERSONATION`), user SID, all parsed group SID/attribute entries, restricted SID list, integrity SID/attributes, mandatory policy, and privilege LUID/attribute entries.
- The fixture's `TokenId` differed between original and duplicate handles, while `AuthenticationId` and `ModifiedId` matched in this run. This is why token instance identifiers are reported separately and are not semantic-equivalence gates.
- Both retained handles continued to return the same filesystem AccessCheck decisions after `RevertToSelf`: READ_DATA allowed and WRITE_DATA denied. Target file identity remained stable.
- The Windows Smoke workflow still failed overall because the unchanged production parent-directory junction race returned `FAIL_REDIRECTED_ACQUISITION`; the log states that `RuntimeProcessLock` was acquired through the parent junction and records the external target lock. This remains the blocking production failure.

Interpretation: the test fixture now provides positive evidence that `DuplicateToken` preserved the enumerated semantic security fields for this disposable impersonation token. It does not establish universal equivalence for all token classes, dynamic token mutation, every Windows version, Authz semantics, or production authorization. The probe remains diagnostic and reports UNKNOWN. HPR-02 remains FAIL / BLOCKED.


## Windows Smoke Test #497 — decoded group/privilege flags and corrected probe build

Reviewed head: `44b6753da8de3c5e9ad4c18d2b13290a8d54ec7b`.

The immediately preceding Smoke Test #496 exposed a C# compile error in the new semantic comparison expression: a literal backslash-n had been inserted instead of a source newline. The retained-token and AccessCheck fixtures therefore did not execute in #496. The source was corrected in commit `44b6753...`; no assertions were removed or weakened.

Run [50762547491](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50762547491):
- Both isolated HPR-02 API-probe jobs passed on windows-latest and Windows Server 2022.
- The Windows Python/storage job completed with only the unchanged production parent-directory junction race failing. The real impersonation fixture and native AccessCheck prototype steps passed on this corrected build.
- The fixture acquired the real thread impersonation token (`OpenThreadToken`, SecurityImpersonation), retained it and a duplicate derived from that exact handle, then compared parsed metadata after `RevertToSelf`.
- `semantic_fields_match=true`. Both handles matched for token type/level, User SID and its attributes, Group SIDs with decoded attribute flags, Restricted SIDs, Integrity SID/attributes, Mandatory Policy, and privilege LUIDs with decoded attribute flags.
- Observed group flags included MANDATORY, ENABLED_BY_DEFAULT, ENABLED; the logon SID additionally carried LOGON_ID. Integrity SID attributes were INTEGRITY and INTEGRITY_ENABLED. The fixture had no restricted SIDs in this run.
- Observed privileges included one ENABLED_BY_DEFAULT + ENABLED privilege and one privilege with no enabled flags. The exact LUID/attribute entries were equal across both handles.
- TokenId differed between the original and duplicate; AuthenticationId and ModifiedId matched. Instance identifiers remain informational only and are excluded from semantic equality.
- Retained-handle AccessCheck decisions matched after `RevertToSelf` on the same file identity: READ_DATA allowed, WRITE_DATA denied.

The production race test still failed with `FAIL_REDIRECTED_ACQUISITION`: `RuntimeProcessLock` acquired through the parent junction. The run is therefore a Windows Smoke **FAIL**, notwithstanding the successful isolated probes and token fixture.

The new decoded flag names are diagnostic normalization only. They do not qualify all Windows token classes, token mutation, Authz equivalence, deployment ACL policy, or production authorization. HPR-02 remains **FAIL / BLOCKED**.


## Windows Smoke Test #498 — production/pathname differential and handle-chain evidence

Reviewed head: 91ae46a4ffbd4d8ee08c64c0a978947bab942dc1.

Run [50762741048](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50762741048) completed with overall **FAIL**. Quality Checks run [50762740972](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50762740972) succeeded. Both isolated API-probe jobs (Windows Server 2022 and windows-latest) succeeded. The Windows Python/storage job failed only at the unchanged production parent-directory junction race test; its other 399 discovered tests completed.

### Exact production failure

The synchronized race test completed its initial _reject_unsafe_lock_path(lock_path) check, then installed a junction at the parent data-directory path before RuntimeProcessLock.acquire() reached its pathname-based open(path, "a+b"). The junction was verified to resolve to the external fixture target. Production nevertheless acquired the lock through that junction:
- result=FAIL_REDIRECTED_ACQUISITION
- external_lock_exists=true
- external_lock_exists_after_release=true
- The external sentinel SHA-256 was unchanged; the test preserved the fixture for inspection.

This directly demonstrates the vulnerable interval: checking the leaf path and then opening it by pathname does not pin the parent directory object. The subsequent identity checks occur after the open has already reached the redirected target; they cannot prevent the external lock file from being created.

### Differential test-only evidence from the same Windows Smoke run

The separate handle-relative prototypes passed:
- Component-by-component pinning from the volume root used retained parent handles, OBJ_DONT_REPARSE, and restrictive ancestor share modes. Attempts to rename pinned ancestors/data were blocked with WinError 32.
- The integrated volume-root-to-data chain verified volume provenance and volume+128-bit file identities for every opened component. Reparse attributes/tags were checked before proceeding.
- The persistent lock leaf was opened relative to the retained data-directory handle using NtCreateFile; byte-range locking, same-handle PID metadata, journal transitions, SQLite WAL/backup integrity, and atomic journal/backup publication passed.
- The leaf share mode was write-shared to permit the tested atomic publication operations; ancestor handles were read-share-only. Separate tests showed the lock leaf's no-delete-share behavior blocks post-open replacement.
- The test-only anchored path-swap prototype created the lock in the parked original directory and not in the external junction target. External sentinel bytes remained unchanged.

These tests establish a viable Windows primitive and characterize share-mode compatibility for the tested NTFS runner. They do **not** constitute production qualification: the integrated prototype manually constructs the native handle chain and attaches the resulting file object to a test lease; it does not exercise a production implementation or authenticate/provision the configured data root. The ordinary-directory substitution test also confirms that OBJ_DONT_REPARSE alone is insufficient: it blocks reparse traversal but does not stop replacement by an ordinary directory. Therefore the trust anchor and ancestor identity/share policy remain essential.

### Root-cause conclusion and next gate

The evidence now isolates the production gap to pathname-based acquisition without a retained, validated parent-handle chain. A future production design would need to establish an explicit trusted volume/root anchor, traverse every component relative to the retained parent handle while rejecting reparses and verifying volume/file identity, retain the necessary ancestor handles/share modes for the lease lifetime, then create/open the lock leaf relative to the final data-directory handle. It must also preserve the measured journal/SQLite atomic-publication compatibility and existing hard-link/reparse protections.

No production implementation change is authorized by this evidence alone. Do not replace the locked production race test with a prototype, and do not weaken the gate. HPR-02 remains **FAIL / BLOCKED**; PR #57 remains Draft/Open; no pathname fallback, merge, or rollout.
