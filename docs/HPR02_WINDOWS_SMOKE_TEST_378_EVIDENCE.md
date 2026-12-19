# HPR-02 Windows Smoke Test #378 Evidence

**Run:** [#378](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50493801594)  
**Commit tested:** `83537d728f9d3088e8c05ac5c35d6444c04b5063`  
**Completed:** 2026-12-19T13:36:14Z  
**Overall result:** FAILURE

## 1. Job outcomes

| Job | Result |
|---|---|
| Windows Python 3.12 storage and recovery tests | FAIL |
| HPR-02 API probe (windows-latest) | PASS |
| HPR-02 API probe (windows-2022) | PASS |
| Quality Checks #545 on the same commit | PASS |

The selected Windows regression command reports 380 tests. The job fails because the intentionally retained production-path parent-junction test reproduces redirected acquisition.

## 2. Production-path race — unchanged failure

The log records:

- `external_lock_exists=true`
- `external_lock_exists_after_release=true`
- `result=FAIL_REDIRECTED_ACQUISITION`
- Assertion: `RuntimeProcessLock acquired through the parent junction`.

This remains a hard security failure. The external target receives the lock leaf even though the sentinel remains unchanged.

Fixture artifact ID: `17312041758`.

## 3. Test-only prototype evidence

The same run contains positive but explicitly test-only observations:

- Component-by-component ancestor pinning blocked rename attempts for data, tenant and anchor with WinError 32; byte-range locking succeeded; the lock existed in the original data directory and no external lock existed.
- Integrated six-handle volume-root-to-data chain used `FILE_SHARE_READ`; tested rename attempts at the temporary root, anchor, tenant and data were blocked. The retained data handle was used for relative lock creation and byte-range locking.
- Handle-anchored path-swap experiment detected that the configured pathname no longer matched the pinned directory; the relative lock was created in the parked original data directory and no external lock appeared.
- A separate data-leaf test with read-only ancestors and a write-shared data leaf passed selected journal atomic replace, SQLite WAL/reopen, backup integrity, updater-journal state transitions, lock-file delete blocking and byte-range lock checks.
- Junction/reparse boundary tests returned fail-closed statuses and did not create external lock leaves.
- The ordinary-directory replacement test explicitly demonstrates that `OBJ_DONT_REPARSE` alone does not prevent non-reparse directory substitution. This is a known limitation, not a successful defense. The restrictive ancestor-share tests are separate controls.

Artifacts:
- `hpr02-traversal-boundary-windows-2022-50493801594`: ID `17311996984`
- `hpr02-traversal-boundary-windows-latest-50493801594`: ID `17311508604`
- `hpr02-windows-fixture-50493801594`: ID `17312041758`

These results are limited to disposable hosted-runner fixtures and the exact tested operations. They do not authenticate the volume-root starting handle or qualify every Windows/filesystem/deployment combination.

## 4. Token and effective-access status

The real token probe remains `UNKNOWN`:
- Thread token open returned 1008 (no thread token).
- Process fallback opened and duplicated a primary token.
- User, groups, restricted SIDs, integrity level and privileges were queried.
- Finding remains `TOKEN_ACQUIRED_AND_DUPLICATED; ACCESSCHECK_AND_TOKEN_METADATA_QUALIFICATION_REMAIN_OPEN`.

The unexpected thread-token error 5 seam correctly did not fall back; the no-thread-token seam attempted process fallback and reported process-token error 5. Both remain UNKNOWN.

Native AccessCheck remains `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED` / UNKNOWN. The report has `owner_sid: null` and explicitly excludes full group-attribute, restricted-SID, integrity, privilege, AuthzAccessCheck comparison and race qualification. No ACL PASS is possible.

## 5. Qualification decision

HPR-02 remains **FAIL / BLOCKED**. The passing prototype cases do not override the production race failure.

- No changes to `foq6/process_lock.py`.
- No weakening/removal of `test_parent_junction_swap_before_path_open_fails_closed`.
- No pathname fallback.
- No production authorization from prototype, API-probe or Quality Checks results.
- PR #56 remains Draft/Open and unmerged.

## 6. Next permitted work

1. Keep trusted-anchor provenance/authentication separate from handle-chain mechanics. The current policy describes a per-user default under `%LOCALAPPDATA%\\FOQ-6\\data`, but does not select an authenticated issuer, protected verification-key arrangement, anti-rollback source, or recovery/re-enrollment authority.
2. Resolve whether the supported deployment is strictly per-user or includes a Windows service. Do not design a machine-wide SYSTEM/service issuer by assumption.
3. Specify the record issuer, verifier trust bootstrap, canonical bytes, key lifecycle, storage protection and rollback/recovery model before writing a record consumer.
4. Continue ACL work only as a test-only tri-state evaluator using the exact runtime token and reviewed file/directory generic mappings. Preserve UNKNOWN for incomplete token or unsupported ACE semantics.
5. Keep production integration blocked until the unchanged hostile production-path race passes on the declared support matrix.
