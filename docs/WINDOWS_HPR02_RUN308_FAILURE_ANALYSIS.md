# HPR-02 Windows Smoke Test #308 — failure analysis

**Status: FAIL / BLOCKED. PR #54 remains Draft.**  
**Scope:** evidence analysis and test/design guidance only. This note does not authorize or implement a production change.

## 1. Run and artifact identity

- Workflow: Windows Smoke Test #308
- Run ID: `50465583239`
- Tested PR head: `77909831cce676fcf879ae3d828755835b17a6dd`
- Dedicated path-based HPR-02 job: failed at `test_parent_junction_swap_before_path_open_fails_closed`.
- Separate Windows API-probe jobs: passed on `windows-2022` and `windows-latest`.
- General selected Windows regression and Quality Checks #475: passed independently.
- Preserved artifact: `hpr02-windows-fixture-50465583239.zip`.

The evidence JSON reports:

- Actor status: `JUNCTION_INSTALLED`; `junction_resolves_to_target=true`.
- Original directory identity equals the parked directory identity.
- External target identity differs from the original directory identity.
- `external_lock_exists=true`.
- Result: `FAIL_REDIRECTED_ACQUISITION`.
- Sentinel bytes and SHA-256 are unchanged.

The lock file is intentionally persistent in this implementation. Therefore `external_lock_exists_after_release=true` is not, by itself, evidence of a failed unlock or leaked handle. The security failure is that acquisition created/used the lock leaf in the redirected external target. Release drops the OS lock; it does not delete the persistent leaf.

## 2. Exact path-resolution gap

The current `RuntimeProcessLock.acquire()` sequence is path-based:

1. `__init__` stores `Path(data_directory).expanduser().resolve()` and derives the lock path as a pathname.
2. `acquire()` calls `mkdir`, then validates only the lock leaf using `_reject_unsafe_lock_path(self.path)`.
3. The race test pauses immediately after that first leaf validation returns.
4. The actor renames the intended data directory and installs a junction at the original pathname.
5. `open(self.path, "a+b")` resolves the parent pathname again and follows the newly installed junction.
6. The later leaf `lstat` and opened-file `fstat` compare the leaf object reached through the redirected parent. They do not prove that the parent chain still identifies the provisioned data directory.

The initial leaf check returns `None` because the lock leaf did not exist. After the actor's swap, the leaf is created in the external target; the subsequent path-based leaf check and `fstat` can agree with each other. No retained parent-directory handle or expected parent identity participates in this comparison.

**Root cause established by the test:** validation of a leaf pathname does not bind the later open to the directory object that was validated or intended. `Path.resolve()` canonicalizes a name at one point in time; it does not pin the filesystem object or prevent later path-component substitution.

## 3. What the prototypes establish — and what they do not

### Evidence established on both Windows runners

The independent prototype jobs demonstrate:

- The runner's temporary volume was observed as fixed NTFS, with volume GUID path and consistent serial observations. This is runner inventory, not authenticated trusted-volume provisioning.
- A volume-root-to-data chain can be opened one component at a time relative to retained parent handles in the tested environment, with per-handle identity records.
- Reparse substitution at the tested fixture boundaries was rejected by the parent-relative prototype with `STATUS_REPARSE_POINT_ENCOUNTERED`.
- The external sentinel remained unchanged and no external lock leaf was created in those prototype race cases.

These results support continued test-only design work. They do not qualify production acquisition.

### Important limitations in the handle-anchored lock prototype

The direct lock-leaf prototype is intentionally narrow:

- Its initial data-directory handle is opened by an absolute test-fixture path before the actor starts. It does not establish a production trusted anchor.
- The first post-open race case demonstrates that a retained directory handle can direct a relative leaf creation into the original directory after its pathname is replaced. That is a useful capability demonstration, not a complete production traversal.
- The helper `_nt_create_lock_relative` currently uses `OBJ_CASE_INSENSITIVE`, `FILE_OPEN_REPARSE_POINT`, and `FILE_SHARE_ALL`; it requests `DELETE` access. This is not the final lock-leaf policy and must not be copied into production unchanged.
- Other tests separately explore no-delete-share pinning, reparse inspection, and hard-link checks. Their combined results do not automatically establish one integrated, supported, end-to-end acquisition contract.
- The full volume-root traversal/race prototype and the direct lock-leaf prototype are separate tests. Passing both does not prove that a single integrated flow correctly carries the authenticated root handle through every component and into lock creation.

## 4. Required production design properties before implementation

Any future production proposal must specify and test all of the following before code changes are considered:

1. **Trusted root provenance:** independently selected and authenticated volume identity; protected provisioning record; fixed/local/NTFS allowlist and explicit rejection behavior.
2. **Parent-relative traversal:** each child opened as one component relative to the immediately retained parent handle; no descendant re-resolution by absolute path.
3. **Handle identity checks:** volume serial and stable file ID queried from each opened handle and matched against policy; directory/reparse attributes and tags checked from that same handle.
4. **Share-mode policy:** exact rights and share modes for ancestors, data directory, and lock leaf; tests must prove both intended race resistance and compatibility with journal, backup, SQLite WAL, and cross-process lock behavior.
5. **Lock-leaf validation:** relative open from the retained final data-directory handle; inspect reparse/tag, object type, link count, delete-pending state, and volume identity before any write; retain that same handle for metadata and byte-range lock.
6. **No path fallback:** any unsupported API, identity mismatch, reparse status, or incomplete verification must fail closed. Never retry through ordinary `open(path)`.
7. **Handle lifecycle:** bounded cleanup for every partial-open/error path; no deletion or cleanup through mutable pathnames after identity failure.
8. **API supportability:** documented user-mode contract and supported OS/filesystem matrix for every native call/flag. CI success alone is not an API support guarantee.
9. **Integrated adversarial evidence:** production-path race tests on both Windows runners plus the full regression suite, with independent review of the resulting implementation.

## 5. Next test-only work, in order

1. Preserve the #308 artifact and this root-cause analysis.
2. Add an explicit regression assertion for the parent-chain identity gap at the precise pre-open boundary, retaining the current hard failure if acquisition follows the junction.
3. Strengthen the prototype evidence so one test records the chain of retained handles from the trusted test root through the final data handle and then creates the lock leaf from that exact final handle. Keep the prototype label explicit; do not call it production qualification.
4. Add failure-path coverage for partial traversal and lock-leaf open/query failures, asserting all acquired handles are closed and no path-based fallback occurs.
5. Keep wrong-volume, changed-volume/directory identity, provisioning-record trust/staleness, ACL, mount-point/reparse-tag, and unsupported-API cases as separate qualification gates.

## 6. Explicit non-actions

- Do not edit `foq6/process_lock.py`.
- Do not implement production parser, provisioner, or trusted-anchor authentication.
- Do not select an authentication or anti-rollback design.
- Do not weaken or skip the path-based HPR-02 security assertion to make CI green.
- Do not mark HPR-02 qualified, remove Draft status, or merge PR #54.

**Current disposition: HPR-02 FAIL / BLOCKED.**

## Follow-up evidence: Windows Smoke Test #311

Commit `6c67f33521959abdd024acc3ebefbe067995a538` adds the test-only
`test_mid_chain_open_failure_closes_every_previously_acquired_handle`.

Observed on the Windows 2025 runner (Python 3.12.10):

- The integrated volume-root-to-data retained-handle lock-leaf prototype passed.
- The new mid-chain failure cleanup test passed. The deliberately missing child
  returned `STATUS_OBJECT_NAME_NOT_FOUND` (`0xC0000034`); all previously
  acquired parent handles and the volume-root handle were closed, and
  `GetHandleInformation` confirmed they were no longer valid.
- The parent-relative race-boundary tests and volume-root traversal prototype
  passed.
- The Windows regression runner completed 322 tests successfully.
- Both isolated API-probe jobs (`windows-2022` and `windows-latest`) passed.
- Quality Checks #478 passed.
- The dedicated production-path HPR-02 assertion still reported
  `FAIL_REDIRECTED_ACQUISITION`; Windows Smoke Test #311 therefore remains
  failed by design as a security gate.

Run references:
- Windows Smoke Test #311:
  https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50466709527
- Quality Checks #478:
  https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50466709577

This follow-up is test evidence only. It does not establish authenticated
production anchor provenance, a supported production API contract, or HPR-02
qualification. No production runtime file was changed, no assertion was
weakened, and PR #54 remains Draft/Open.

## Follow-up evidence: Windows Smoke Test #314

Commit `58ece1ee2fefd377641f0530c875d94a7d6a6978`; run
[Windows Smoke Test #314](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50467139758).

Observed results:

- The dedicated production-path test
  `test_parent_junction_swap_before_path_open_fails_closed` still fails with
  the explicit assertion that `RuntimeProcessLock` acquired through the
  substituted parent junction. The fixture was preserved. This is the
  expected unresolved HPR-02 security finding, not a regression-suite failure.
- The independent Windows regression command completed **328 tests, all
  passing**. It excludes only the separately executed path-based HPR-02 race
  module. All six tests in
  `test_hpr02_lock_leaf_failure_injection.py` executed and passed on Windows.
  These remain Python contract/failure-injection tests; they do not constitute
  a native Windows API adapter integration test.
- The volume-root-to-data parent-relative chain recorded each component's
  parent/child file ID, volume serial, and reparse status. The integrated
  prototype created the lock leaf relative to the retained final data handle,
  obtained a byte-range lock, and kept the external target untouched.
- The integrated read-share-only directory-chain test passed SQLite WAL
  creation/reopen and byte-range locking. Its separate atomic-publication
  characterization showed that a read-only share policy blocks
  `os.replace` and hard-link publication, whereas the tested write-shared
  configuration permits those operations. This is compatibility evidence
  from disposable fixtures only; it does not select a production share-mode
  policy.
- Both isolated API probe jobs (`windows-2022` and `windows-latest`) passed,
  including traversal-boundary race probes.

Artifact/run references:
- Windows Smoke Test #314:
  https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50467139758
- Run #314 job logs: Windows Python 3.12 storage and recovery tests
  (job ID `155719723131`).

Interpretation and remaining gates:

1. The integrated handle-relative prototype is stronger evidence for the
   test-only chain and lock-leaf operation, but the production path remains
   vulnerable and HPR-02 remains **FAIL / BLOCKED**.
2. The share-mode results expose a real design trade-off: rename/reparse
   resistance must be evaluated together with journal, backup, atomic replace,
   SQLite WAL, and cross-process lock compatibility. No share-mode policy is
   approved by this test.
3. The six failure-injection tests validate the abstract Python adapter
   contract only. A native API seam with injected failures and explicit
   proof of no pathname fallback/write/lock before validation remains future
   test-only work.
4. Trusted-root provenance, production-supported API contracts, and
   production-path adversarial qualification remain unresolved.

No production runtime file was changed, no security assertion was weakened,
and PR #54 remains Draft/Open and unmerged.


## Follow-up evidence: Windows Smoke Test #319 — native seam

Commit `40346d45c3203480ad20a1d28069d49468db6f17`; run
[Windows Smoke Test #319](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50467774379)
and [Quality Checks #486](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50467774451).

Observed results:

- Quality Checks #486: PASS.
- Both isolated API-probe jobs passed on `windows-2022` and `windows-latest`.
- The new test-only injectable native Windows API seam suite passed on both runners. It exercises real relative `NtCreateFile`, `GetFileInformationByHandleEx(FileIdInfo)`, and `CloseHandle` operations on disposable NTFS fixtures, with injected failures at the adapter boundary.
- The native seam suite is not kernel fault injection, not an integrated production lock implementation, and not proof that production has no pathname fallback.
- The dedicated production-path HPR-02 test still failed:
  `test_parent_junction_swap_before_path_open_fails_closed`.
  The runner reported: `RuntimeProcessLock acquired through the parent junction`.
- The independent Windows regression/recovery command completed 339 tests successfully.
- Volume-root parent-relative traversal prototype emitted a successful component identity chain, but remains a separate test-only prototype.
- PR #54 remains Draft/Open. `foq6/process_lock.py` was not changed; no assertion was weakened.

### Interpretation

The new native seam evidence improves confidence that the selected native calls can be invoked and that adapter-level error paths can be exercised on both tested Windows runners. It does not close the demonstrated production gap. The failing race is still caused by path-based acquisition: `RuntimeProcessLock.acquire()` calls `open(self.path, "a+b")` after a leaf-path validation, so a replaced parent junction is followed during the open. Subsequent leaf `lstat` and handle `fstat` can agree on the redirected target and therefore do not authenticate the intended parent directory.

The next work remains test/design-only: preserve the failing assertion, document a single integrated retained-handle chain from a trusted test root through the final data-directory handle, then open the lock leaf relative to that exact handle. Add negative tests for partial traversal cleanup, metadata/identity failures, and the explicit absence of any pathname fallback. Do not change `foq6/process_lock.py` until the trusted-anchor provenance, native API supportability, share-mode policy, and integrated race contract have been independently reviewed.


## Follow-up evidence: Windows Smoke Test #323 — native seam and integrated prototype

Tested commit: `897b343256d793fbb451822fab4ee767bed1441d`.

Run references:
- [Windows Smoke Test #323](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50468060147) — FAIL.
- [Quality Checks #490](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50468060106) — PASS.

Observed on both `windows-2022` and `windows-latest` API-probe jobs:

- The injectable native Windows API seam completed **9 tests, all passing**. This includes the handle-identity binding check and malformed-identity cleanup case added after the earlier handle-conversion failure.
- The traversal-boundary reparse race command completed **2 tests, all passing**.
- The volume-root relative traversal prototype completed **6 tests, all passing**, including the integrated root-to-data chain, per-boundary identity recording, and cleanup when a child open fails.
- The broader Windows storage/recovery regression command completed **341 tests**. Its job nevertheless failed because the separately gated production-path HPR-02 race test failed.

The exact remaining failure is unchanged:
`test_parent_junction_swap_before_path_open_fails_closed` raised
`AssertionError: HPR-02 FAIL: RuntimeProcessLock acquired through the parent junction`.
The race fixture was preserved. The failure confirms that the production path still follows the substituted parent junction; passing prototypes do not alter this result.

Interpretation:

1. The most recent native seam fix is verified on both Windows runner families; the previous handle-conversion exception is no longer present.
2. The test-only volume-root traversal and relative leaf prototype now have useful integrated evidence, including partial-chain cleanup. They still do not authenticate a production trusted root: the runner volume root is only a test anchor, not an authenticated provisioning record.
3. The remaining design gates are trusted-root provenance and anti-staleness policy, documented/supportable native API and filesystem contract, approved ancestor/data/leaf share modes compatible with storage operations, and a production-path implementation with no pathname fallback.
4. The production HPR-02 assertion remains mandatory and failing. No production runtime code was changed, no assertion was weakened, and PR #54 remains Draft/Open and unmerged.

Disposition: **HPR-02 FAIL / BLOCKED**. The next step is design review of the trust-anchor and API/share-mode contract against the test-only evidence; it is not yet safe to implement or deploy the production parser/provisioner.


## Follow-up evidence: Windows Smoke Test #324 — retained-handle chain and production gate

Tested commit: `5231b39be0746f992914fa344039aa7700fd43ae`.

Run references:
- [Windows Smoke Test #324](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50468238103) — FAIL.
- [Quality Checks #491](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50468238107) — PASS.

Observed evidence:

- The independent Windows storage/recovery suite completed **341 tests, all passing**.
- The integrated test-only volume-root → parent-relative components → final data handle → relative lock-leaf flow passed. The recorded evidence shows a successful byte-range lock, one link on the lock leaf, no delete-pending state, no external-target lock, and unchanged external sentinel.
- The adversarial actor successfully redirected the mutable directory name to the external target after the handle chain was retained. The lock leaf remained attached to the parked original directory object, not the junction target. This is evidence of handle anchoring in the prototype, not production behavior.
- Mid-chain failure cleanup passed.
- Both isolated API-probe jobs passed on `windows-2022` and `windows-latest`; the boundary probes rejected junction/reparse substitutions at the tested parent-child boundaries.
- Runner-volume inventory observed a fixed NTFS volume and consistent serial observations. Its scope remains the current CI runner only; it is not an authenticated provisioning record or a trusted production anchor.

The dedicated production assertion still fails exactly as before:
`test_parent_junction_swap_before_path_open_fails_closed` produced
`FAIL_REDIRECTED_ACQUISITION` and
`RuntimeProcessLock acquired through the parent junction`.
The job failed because this release-blocking security assertion remains red; it is not to be skipped or weakened.

### Design-review disposition after #324

| Gate | Evidence/status | Decision |
|---|---|---|
| Test-only relative open + identity query | Repeated Windows runner PASS | Useful prototype evidence only |
| Retained parent/child handle chain | Integrated chain and adversarial rename behavior PASS | Does not authenticate the initial root |
| Partial traversal cleanup | Mid-chain failure cleanup PASS | Continue negative-path review |
| Production parent-junction race | Reproduced redirected acquisition | **FAIL / BLOCKED** |
| Trusted volume/root provenance | Runner inventory only; provisioning authentication and anti-rollback unresolved | **NOT QUALIFIED** |
| Native API supportability | Runtime behavior observed; user-mode ABI/flag/filesystem support contract not approved | **NOT QUALIFIED** |
| Share-mode policy | Read-share-only tests demonstrate rename resistance but can constrain atomic publication; no complete compatibility matrix approved | **NOT DECIDED** |
| Production integration / no fallback | Production still uses path-based acquisition | **NOT IMPLEMENTED** |

### Next test/design work

1. Keep the trust-anchor decision separate from traversal mechanics. A CI volume root is not a deployment trust authority. The record issuer, protected storage, authentication, key lifecycle, and anti-rollback mechanism must be reviewed before the record can authorize a root.
2. Prepare an API contract matrix by Windows build, filesystem, Python/native architecture, API/flag, status mapping, and documented support level. Explicitly separate documented Win32 contracts from observed user-mode use of native/WDK interfaces.
3. Run a dedicated share-mode compatibility matrix for directory-chain handles and leaf handles: rename/delete resistance, SQLite WAL create/reopen, backup/read access, atomic replace/publication, cross-process lock contention, and cleanup. Do not infer a universal policy from the current fixture.
4. Only after those reviews, design the production adapter and its no-fallback contract. Keep the production race assertion as the acceptance gate and run it against the actual production path.

No production runtime file was changed; no assertion was weakened; PR #54 remains Draft/Open and unmerged. HPR-02 remains **FAIL / BLOCKED**.
