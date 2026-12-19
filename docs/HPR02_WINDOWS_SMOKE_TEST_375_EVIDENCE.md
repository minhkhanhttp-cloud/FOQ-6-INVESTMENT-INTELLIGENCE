# HPR-02 Windows Smoke Test #375 Evidence

## Decision

**HPR-02 remains FAIL / BLOCKED.** PR #56 remains Open / Draft and unmerged. This run does not authorize production changes.

- PR: #56
- Branch: `qualification/hpr02-run359-anchor-gate`
- Tested commit: `2397fd7ac57d0eaa94b7ac4158be6641e61a73f3`
- Windows Smoke Test #375: [workflow run](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50493305388)
- Run ID: `50493305388`; completed 2026-12-19T13:31:07Z.
- Result: workflow FAILURE.

## Job results

| Job | Result | Evidence |
|---|---|---|
| Windows Python 3.12 storage/recovery | FAIL | The production-path parent-directory junction race reproduced redirected lock acquisition. |
| HPR-02 API probe (windows-2022) | PASS | Test-only API contract suites completed; 18 traversal/reparse/share tests, 13 native API seam tests, 6 share-mode tests and 2 traversal-boundary race tests reported OK. |
| HPR-02 API probe (windows-latest) | PASS | Same test-only suites reported successful completion. |
| Schema/regression | Not present in this workflow run | Do not infer a result from the API jobs. |

The API jobs are not a substitute for the production-path adversarial race test.

## Production-path race — reproduced

Failed test: `test_parent_junction_swap_before_path_open_fails_closed`.

The preserved fixture artifact `hpr02-windows-fixture-50493305388` reports:

- Actor successfully installed a junction and confirmed it resolves to the external target.
- Original directory identity equals parked original identity; target identity is distinct.
- `external_lock_exists=true`.
- `external_lock_exists_after_release=true`.
- Result: `FAIL_REDIRECTED_ACQUISITION`.
- Sentinel bytes and SHA-256 are unchanged.

This is a hard security failure: the external lock leaf was created through the substituted parent. Unchanged sentinel bytes do not make the acquisition safe.

## Positive test-only evidence

The other Windows job suites passed their scoped tests and preserved artifacts:

- Reparse-point inspection detected the junction without following it.
- Mutation of a pinned directory through a second write-capable handle was detected; relative opens/lock creation failed closed.
- A directory handle without share-delete blocked the tested parent-junction rename (WinError 32).
- Volume-root share-read-only pinning blocked first-component rename.
- Parent-relative traversal from volume root recorded component identities and rejected reparse substitutions at each tested boundary.
- Integrated volume-root → data handle → relative lock-leaf prototype succeeded in disposable runner fixtures; external lock absent and sentinel unchanged.

These are prototype/isolated API tests. The integrated chain explicitly uses a test-only runner-volume anchor, not authenticated production provisioning. They do not override the production-path race failure.

## Token acquisition and AccessCheck gates

The test-only token acquisition probe ran and recorded:

- Real runner context: a primary process token was acquired and duplicated; token metadata queries returned data.
- No-thread-token branch: thread-token query returned error 1008; process-token fallback was exercised.
- Unexpected thread-token error branch: error 5 returned UNKNOWN and did not fall back.
- No-token branch: process-token open error 5 returned UNKNOWN.
- Probe finding: `TOKEN_ACQUIRED_AND_DUPLICATED; ACCESSCHECK_AND_TOKEN_METADATA_QUALIFICATION_REMAIN_OPEN`.

The separate native AccessCheck prototype reported `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED` / `UNKNOWN` for both file and directory. Its limitations include unqualified group attributes, restricted SIDs, integrity level, privileges, comparison against AuthzAccessCheck and full race resistance. The prototype explicitly cannot produce a production PASS.

## Artifact retention

All three artifacts for #375 were downloaded and inspected:

| Artifact | Artifact ID | Contents |
|---|---:|---|
| `hpr02-traversal-boundary-windows-2022-50493305388` | `17311428189` | Five JSON files: integrated chain, fixture-root race, volume provenance, volume-root chain and volume-root race. |
| `hpr02-windows-fixture-50493305388` | `17311353333` | Failed production-path fixture, actor markers, external lock leaf, sentinels and `HPR02_EVIDENCE.json`. |
| `hpr02-traversal-boundary-windows-latest-50493305388` | `17311113911` | Five JSON files from Windows Latest. |

GitHub artifact retention is 14 days; preserve/download evidence before expiry.

## Next steps

1. Keep the failing parent-junction race unchanged as a release-blocking regression. Do not alter its assertion or weaken the adversarial setup.
2. Trace the production acquisition call path used by `RuntimeProcessLock` and identify the exact path-based open reached after the actor installs the junction. Review the current implementation and call-site inputs before proposing a fix; do not patch production in this qualification phase.
3. Keep the successful handle-relative volume-root prototype isolated. Compare its trusted-anchor and handle-chain preconditions with the production path, without treating the test fixture root as a production trust anchor.
4. Continue token/AccessCheck qualification separately. Keep all results UNKNOWN until token semantics, group/restricted SID handling, integrity/privilege evaluation and independent comparison are verified.
5. Keep the Win32/native rename matrix diagnostic. Do not infer the cause of Win32 error 87; use the #374 raw-buffer evidence and vary one factor per new case.
6. After a reviewed, isolated candidate fix exists, run the same adversarial race and full regression matrix before any production qualification decision.

## Non-negotiable boundaries

- Do not modify `foq6/process_lock.py` as part of evidence documentation.
- Do not add a path-string fallback.
- Do not promote prototype/API/AccessCheck/schema results to production PASS.
- Keep PR #56 Open / Draft and unmerged.
- HPR-02 remains **FAIL / BLOCKED** until the production-path race is eliminated, adversarial regression passes, and trusted-anchor/provisioning and token/authorization gates are independently qualified.
