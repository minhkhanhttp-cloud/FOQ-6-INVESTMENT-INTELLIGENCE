# HPR-02 Windows Smoke Test #360 Evidence

## Status

**HPR-02: FAIL / BLOCKED.** This report records CI evidence only. It does not authorize production changes, provisioning, or merge.

- PR: #56 (Draft).
- PR head at the time of run: `632d93da554e4061013ba0327362ae992bf6a0ab`.
- GitHub Actions merge checkout recorded in the job log: `762170b9764016e9de097bf860f87a33b7d7d67e`.
- Windows Smoke Test run: [#360](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50491190268).
- Quality Checks run: [#527](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50491190236).

## Results

| Gate | Result | Interpretation |
|---|---|---|
| HPR-02 API probe, windows-2022 | PASS | Test-only API and traversal probes completed. |
| HPR-02 API probe, windows-latest | PASS | Test-only API and traversal probes completed. |
| Windows Python 3.12 storage/recovery job | FAIL | The production-path HPR-02 race test failed. |
| Quality Checks #527 | PASS | Schema validation and contract/regression checks passed. |

The two API probe jobs are capability/prototype evidence only. Their success does not qualify production lock acquisition, trusted-volume provenance, or ACL policy.

## Production-path race evidence

The failed test was `test_parent_junction_swap_before_path_open_fails_closed` in `tests/test_windows_hpr02_race.py`.

The preserved evidence reported:

- Actor status: `JUNCTION_INSTALLED`.
- `junction_resolves_to_target: true`.
- Original directory and parked directory identities matched.
- External target identity differed from the original directory identity.
- `external_lock_exists: true`.
- `external_lock_exists_after_release: true`.
- Result: `FAIL_REDIRECTED_ACQUISITION`.
- External sentinel bytes and SHA-256 remained unchanged.

The unchanged sentinel does not mitigate the failure: the production lock acquisition created/used a lock leaf through the redirected parent junction. This is an unauthorized external side effect and the test must remain red.

The workflow log identifies the runner as Windows Server 2025, build 10.0.26100, Python 3.12.10. This is an additional runner observation, not a production supportability qualification.

## Separate probe boundaries

- The API probe jobs completed successfully, but are test-only.
- The disposable NTFS storage/recovery probe reported process-level flush/replace/recovery checks as PASS and power-loss durability as UNKNOWN. Process termination is not a power-loss simulation.
- The CI runner smoke probe does not qualify the user's target machine, deployment ACLs, trusted-anchor provenance, or hostile path replacement.
- Schema and regression CI passing means the candidate schema/contract checks execute successfully; it does not authenticate provisioning records, protect their storage, or prevent rollback.

## Decision and next gates

1. Keep PR #54, #55, and #56 unmerged; PR #56 remains Draft.
2. Do not modify `foq6/process_lock.py` or introduce production provisioning/parser/native adapter code.
3. Keep HPR-02 at **FAIL / BLOCKED** until the production-path race is eliminated by an independently reviewed handle-anchored implementation and the adversarial test passes.
4. Before any production candidate, close the separate trusted-anchor gates: issuer/authentication and protected record storage, anti-rollback, deployment ACL evidence, and documented native API supportability.
5. Treat each prototype, schema, ACL inventory, and storage smoke result as its own evidence class; do not aggregate them into a production PASS.
