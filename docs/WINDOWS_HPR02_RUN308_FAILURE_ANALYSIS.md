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
