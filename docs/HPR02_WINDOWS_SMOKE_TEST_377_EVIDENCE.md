# HPR-02 Windows Smoke Test #377 Evidence

**Run:** [#377](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50493674104)  
**Commit tested:** `ad1221620dd373a4a863906bf7e8297394438683`  
**Completed:** 2026-12-19T13:34:54Z  
**Overall result:** FAILURE  
**Production files changed by this evidence update:** None

## 1. Job outcomes

| Job | Result |
|---|---|
| Windows Python 3.12 storage and recovery tests | FAIL |
| HPR-02 API probe (windows-latest) | PASS |
| HPR-02 API probe (windows-2022) | PASS |
| Quality Checks #544 on the same commit | PASS |

The Windows test log reports 380 tests executed. The overall Windows Python job fails on the intentionally retained production-path parent-junction race.

## 2. Production-path hostile race

The deterministic parent-directory junction actor completed successfully:

- Original data directory identity equals parked directory identity.
- Junction resolves to the external target.
- `external_lock_exists=true`.
- `external_lock_exists_after_release=true`.
- Result: `FAIL_REDIRECTED_ACQUISITION`.
- Sentinel bytes and SHA-256 remain unchanged.

The lock leaf was nevertheless created in the external target. Sentinel integrity does not negate unauthorized lock creation. This is a reproduced production-path failure, not a flaky or inconclusive test.

Fixture artifact: `hpr02-windows-fixture-50493674104` (artifact ID `17312191262`).

## 3. Prototype evidence in the same run

The two traversal-boundary artifacts (IDs `17312316126` and `17311779016`) provide test-only evidence:

- Integrated volume-root-to-data handle-relative chain created the lock relative to the retained data handle; after the visible pathname was replaced by a junction, the lock remained in the parked original directory and no external lock was created.
- Volume-root parent-relative race cases at anchor, tenant and data boundaries failed closed; external lock absent and sentinel hashes unchanged.
- Integrated chain retained six component handles with `FILE_SHARE_READ`; attempted renames at the tested boundaries were blocked with WinError 32.
- Ancestor pinning, byte-range lock, SQLite WAL/reopen, journal atomic replace, backup integrity and selected updater-journal checks reported PASS in their respective test-only cases.
- The explicit ordinary-directory replacement experiment still records the known limitation of `OBJ_DONT_REPARSE`: it does not by itself prevent ordinary non-reparse directory substitution. The separate restrictive-share ancestor-pin experiment is the tested mitigation, not a general proof against every mutation.

These are prototype results on hosted Windows runners. They do not establish authenticated production anchor provisioning, supported API contract, complete filesystem/OS compatibility, or production integration.

## 4. Token and authorization gates

Real token probe remains `UNKNOWN`:

- Thread token acquisition returned error 1008 (no thread token).
- Process fallback acquired and duplicated a primary process token.
- Token metadata queries were obtained.
- Finding: `TOKEN_ACQUIRED_AND_DUPLICATED; ACCESSCHECK_AND_TOKEN_METADATA_QUALIFICATION_REMAIN_OPEN`.

Adversarial seams remain UNKNOWN:
- Unexpected thread-token error 5 correctly did not fall back to process token: `OPEN_THREAD_TOKEN_FAILED_NO_FALLBACK`.
- Process-token fallback error 5 produced `OPEN_PROCESS_TOKEN_FAILED`.

No token or AccessCheck production security gate is PASS.

## 5. Qualification decision

HPR-02 remains **FAIL / BLOCKED**.

Do not:
- change `foq6/process_lock.py` as part of evidence-only work;
- weaken or remove `test_parent_junction_swap_before_path_open_fails_closed`;
- add a pathname fallback;
- treat API probe PASS, 380-test run, prototype PASS, or Quality Checks PASS as production HPR-02 PASS;
- merge PR #56 or authorize rollout.

## 6. Next qualification work

1. Preserve #377 as a failed production-path regression with its fixture and traversal artifacts.
2. Continue test-only review of the retained-handle chain, particularly root provenance, ordinary directory replacement, ancestor sharing compatibility, handle cleanup and supported Windows/filesystem matrix.
3. Close trusted-anchor provisioning and ACL/AccessCheck qualification independently.
4. Resolve native API supportability separately; successful runner observations are not a supported-contract determination.
5. Only after those gates are independently closed should a production integration proposal be prepared. It must run the unchanged hostile production-path race and demonstrate no external lock creation.
