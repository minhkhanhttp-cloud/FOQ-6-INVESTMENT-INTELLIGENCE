# HPR-02 Publication Handle Probe — CI Run 50500246243

**Reviewed commit:** `90ab698ad88b827ddc35d07647442c973c1c3b12`  
**PR:** #57 — Draft/Open  
**Decision:** HPR-02 remains **FAIL / BLOCKED**. No production code changed.

## 1. CI result

- [Windows Smoke Test #50500246243](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50500246243): **FAIL**.
- [Quality Checks #50500246319](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50500246319): **PASS**.
- HPR-02 API probe on `windows-2022`: **PASS**.
- HPR-02 API probe on `windows-latest`: **PASS**.
- Windows Python 3.12 storage/recovery job: overall **FAIL** solely because the unchanged production parent-directory junction race test failed. The separate regression and Windows file recovery step completed successfully; the test runner reported 392 tests.

## 2. Publication probe evidence

Both Windows API-probe jobs completed the duplicated-source/retained-target publication probe successfully, including:

- Duplicate source handle retained the original file identity after the original handle was closed.
- Replacing the source pathname with a decoy did not redirect the publication; the published object identity matched the original source identity.
- Replacing the target directory pathname with a junction did not redirect publication; publication was observed in the parked original target directory and not in the external target.
- Hard-link case: after handle-relative publication, the remaining alias still existed, retained the same file identity as the published object, and returned the expected bytes. The test deliberately verifies bytes through that alias rather than reopening the published pathname while the retained DELETE-capable source handle remains open.
- No-replace collision and concurrent two-publisher probe passed: one publisher won, the other received collision status, and the existing destination/source preservation checks passed.

These are disposable NTFS runner observations using test-only native calls. They do not establish production integration, full linearizability, all filesystem semantics, or public API supportability.

## 3. Production race remains reproducibly red

The unchanged production test `test_parent_junction_swap_before_path_open_fails_closed` still fails with:

`FAIL_REDIRECTED_ACQUISITION`

The assertion in the Windows job is:

`HPR-02 FAIL: RuntimeProcessLock acquired through the parent junction.`

The test pauses after the initial lock-leaf validation, parks the intended data directory, installs a junction at the configured data pathname, and then allows the real `RuntimeProcessLock.acquire()` to continue. Production still uses pathname-based `open(self.path, "a+b")`; the lock leaf is therefore created under the external target. The post-open identity comparison can match the redirected pathname because both observations occur after the parent substitution.

The external sentinel remained unchanged, but that does not mitigate the unauthorized lock-leaf creation. The production acquisition invariant is still violated.

## 4. Independent prototype evidence

The same run includes successful test-only volume-root/parent-relative traversal and handle-relative lock-leaf experiments. The fixtures demonstrate that a retained directory handle can anchor a relative leaf open despite a later pathname junction substitution. Some restrictive-share experiments also blocked tested rename attempts. These results strengthen the prototype design evidence only.

## 5. Other qualification gates

- Trusted-anchor provisioning/authentication: **OPEN**.
- Effective thread token and authorization/AccessCheck: **UNKNOWN / OPEN**. The run reports thread-token open error 1008 and process-token fallback; this does not qualify the effective thread security context.
- Native API supportability/compatibility: **OPEN**.
- Power-loss durability: **UNKNOWN**; disposable-runner flush/crash tests are not power-loss proof.
- Production acquisition race: **FAIL**.

## 6. Boundaries and next action

- Do not modify `foq6/process_lock.py` as part of this test-only evidence update.
- Do not modify or relax `tests/test_windows_hpr02_race.py`.
- No pathname fallback.
- Keep PR #57 Draft/Open; do not merge or roll out.
- Next engineering step is a design-level production integration plan that binds the trusted/authenticated anchor, each retained parent handle, and the final lock-leaf handle. Before any production edit, separately close the trusted-anchor, token/ACL, native API supportability, storage compatibility, and cleanup/error-path questions. Then validate the actual production path against the unchanged hostile race test.

**Final status: HPR-02 FAIL / BLOCKED.**