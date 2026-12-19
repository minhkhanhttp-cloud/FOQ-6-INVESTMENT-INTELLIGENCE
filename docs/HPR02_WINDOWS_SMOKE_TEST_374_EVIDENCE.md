# HPR-02 Windows Smoke Test #374 Evidence

## Status

**HPR-02 remains FAIL / BLOCKED.** This is test and prototype evidence only. It does not authorize production changes, provisioning, or merge.

- PR: #56 — Open / Draft.
- Branch: `qualification/hpr02-run359-anchor-gate`.
- Tested head: `7d3d3c456e262bac7b17a9c453af80b37f97579c`.
- Windows Smoke Test #374: [workflow run](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492934020).
- Run ID: `50492934020`; completed 2026-12-19T13:27:43Z.
- Quality Checks #541: [workflow run](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492934016), completed successfully on the same head.

## Job results

| Job | Result | Evidence boundary |
|---|---|---|
| Windows Python 3.12 storage/recovery | FAIL | Production-path parent-junction race failed. Later prototype and recovery steps still ran. |
| HPR-02 API probe (windows-2022) | PASS | Test-only handle/reparse, native seam, share-mode, traversal and volume-root test suites. |
| HPR-02 API probe (windows-latest) | PASS | Same test-only suite on Windows Server 2025. |
| Quality Checks #541 | PASS | Schema/regression checks only; not HPR-02 production qualification. |

The API-contract jobs are separate from the P0 rename capability probe, which ran in the Windows Python 3.12 job after the race failure. Do not conflate their PASS statuses.

## Production-path race

Failed step: `test_parent_junction_swap_before_path_open_fails_closed` in `tests/test_windows_hpr02_race.py`.

The preserved fixture artifact reports:

- Actor status: `JUNCTION_INSTALLED`; the junction resolves to the external target.
- Original directory identity equals the parked original directory identity; target identity differs.
- `external_lock_exists: true` and `external_lock_exists_after_release: true`.
- Result: `FAIL_REDIRECTED_ACQUISITION`.
- External sentinel bytes and SHA-256 are unchanged.

The unchanged sentinel does not mitigate the unauthorized external lock-leaf creation. The production-path race remains a hard failure.

## P0 Win32/native rename capability matrix

The P0 script `scripts/probe_windows_handle_api.py` completed on the Windows Server 2025 runner (build `10.0.26100`, Python `3.12.10`, 64-bit). Its scope was a disposable CI temporary directory; `production_data_touched=false`, `acl_changes=false`. Probe overall status was PASS because the native relative rename path succeeded and identity was verified. Individual Win32 cases remain UNKNOWN where shown.

| Variant | Observed result | Detail |
|---|---|---|
| Relative open + FileIdInfo + FlushFileBuffers | PASS | Native relative open and identity/flush succeeded. |
| Win32 `SetFileInformationByHandle`, class 3, absolute target, `RootDirectory=NULL` | PASS | Absolute disposable target accepted. |
| Win32 class 3, relative leaf, non-NULL directory `RootDirectory` | UNKNOWN | Win32 error 87 (`ERROR_INVALID_PARAMETER`). |
| Win32 class 3, relative leaf, `RootDirectory=NULL`, CWD set to disposable directory | PASS | Control case accepted; it is not a safe retained-handle-relative operation. |
| Win32 class 3, relative target with directory handle from `NtCreateFile` | UNKNOWN | Win32 error 87. |
| Win32 class 22 (`FileRenameInfoEx`), relative target with non-NULL `RootDirectory` | UNKNOWN | Win32 error 87. |
| Win32 class 3, cross-directory target handle | UNKNOWN | Win32 error 87. |
| Win32 class 22, cross-directory target handle | UNKNOWN | Win32 error 87. |
| Win32 class 3, cross-directory target handle opened with minimal `TRAVERSE | READ_ATTRIBUTES` access | UNKNOWN | Win32 error 87. |
| Win32 class 3, cross-directory target handle opened natively with minimal access | UNKNOWN | Win32 error 87. |
| Win32 class 22, cross-directory minimal target handle | UNKNOWN | Win32 error 87. |
| Win32 class 3, cross-directory with source handle opened for DELETE | UNKNOWN | Win32 error 87. |
| Native `NtSetInformationFile`, class 10, relative same-directory rename | PASS | `NTSTATUS=0x00000000`; reopened destination identity matched source. |
| Native class 10, cross-directory rename | PASS | `NTSTATUS=0x00000000`; target identity matched. |
| Native class 10, cross-directory rename with minimal target-directory handle | PASS | `NTSTATUS=0x00000000`. |
| Win32 class 22, absolute target, `RootDirectory=NULL` | PASS | Absolute disposable target accepted. |

### Interpretation — deliberately limited

The new run confirms that the Win32 error 87 is not limited to one tested directory-handle acquisition path or to class 3: the tested non-NULL `RootDirectory` variants for class 3 and class 22 all returned 87, while the absolute `RootDirectory=NULL` controls passed. Native class 10 relative rename passed in same-directory and cross-directory cases.

This comparison narrows the observed boundary but **does not identify the cause** of error 87. It is not evidence that Win32 relative rename is unsupported in general, nor that a particular structure layout, access mask, handle origin, or flag is the root cause. No causal conclusion is drawn.

## Other prototype evidence

The Windows API-contract jobs reported successful test-only evidence for:
- component-by-component retained directory handles and rename blocking;
- `OBJ_DONT_REPARSE` and reparse-point inspection/race cases;
- hard-link detection and post-open replacement blocking;
- relative lock creation and cross-process lock contention;
- volume-root-to-data parent-relative traversal and file identity checks;
- fail-closed behavior at tested traversal boundaries.

The integrated volume-root-to-lock-leaf artifact reports `PASS_INTEGRATED_CHAIN_LOCK_LEAF_ANCHORED`, but explicitly scopes this to a test-only runner-volume anchor, not authenticated production provisioning. These prototype results do not override the failing production-path race.

## Artifacts and retention

All three artifacts published for run #374 were downloaded and inspected:

| Artifact | Artifact ID | Contents |
|---|---:|---|
| `hpr02-traversal-boundary-windows-2022-50492934020` | `17311522357` | Five JSON evidence files: integrated chain, fixture-root race, volume provenance, volume-root chain and volume-root race. |
| `hpr02-windows-fixture-50492934020` | `17311144960` | Failed production-path fixture, `HPR02_EVIDENCE.json`, actor markers, external lock and sentinel. |
| `hpr02-traversal-boundary-windows-latest-50492934020` | `17311014593` | Five JSON evidence files from Windows Latest. |

GitHub reported a 14-day retention window ending 2027-01-02 for these artifacts. The two API-contract jobs' separate `hpr02-api-probe-*` upload steps warned that no matching fixture files were found; their job logs remain the evidence source for those test-suite results.

## Next controlled Win32/native matrix

1. Preserve the current baseline and run on the same Windows build before changing multiple variables.
2. Add one-variable-at-a-time cases around the Win32 variable-length rename buffer: structure layout/offsets and alignment, filename byte length and terminator handling, and exact buffer allocation. Record the raw buffer and API error for every case.
3. Independently vary source-handle access, target-directory handle access/origin, same-directory versus cross-directory target, target existence/replacement semantics, and class 3 versus class 22. Do not combine changes in one case.
4. Keep the successful native class-10 cases as controls and verify destination volume serial + file ID after each successful rename.
5. Retain all failed fixtures and logs. Do not add a path-string fallback and do not weaken the adversarial race test.

The matrix is diagnostic only. Any Win32 result remains UNKNOWN until reproducible evidence explains the behavior and a separate supportability review approves the API contract.

## Decision

- Keep PR #56 Open / Draft and unmerged.
- Do not modify `foq6/process_lock.py`.
- Do not promote prototype, API probe, ACL inventory, or schema results to production PASS.
- HPR-02 remains **FAIL / BLOCKED** until the production-path parent-junction race is fixed and adversarial regression coverage passes, with trusted-anchor and provisioning gates independently satisfied.
