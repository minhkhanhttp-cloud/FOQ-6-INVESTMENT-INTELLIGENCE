# HPR-02 Trusted Anchor and Handle-Relative Traversal Gate — v0.1

**Status:** design/qualification note only. No production authorization.
**Applies to:** Windows runtime lock path resolution and updater-journal directory access.
**Current decision:** HPR-02 remains BLOCKED. `foq6/process_lock.py` is unchanged.

## 1. Problem statement

The current lock flow resolves a configured directory path, creates missing directories, checks the lock leaf with `lstat`, and then opens the leaf by pathname. The parent-junction race test demonstrates that a parent component can be replaced after the leaf validation and before the pathname open. Leaf-only reparse checks and post-open leaf identity comparisons do not establish that the opened leaf is beneath the intended directory.

The test-only prototype shows that a chain of retained directory handles, with each child opened relative to its immediate parent and with reparse traversal disabled, can keep the final lock creation anchored to the retained directory even after the visible pathname is replaced. This is a mechanism experiment, not a production trust decision.

## 2. Trusted-anchor decision is still unresolved

A volume root handle is not automatically a trusted anchor. Observing a volume GUID, NTFS, a fixed-drive type, volume serial, and a root file ID describes the runner volume; it does not prove that the volume or configured application directory is authorized for FOQ-6 state.

Before implementation, the owner must define and approve:

- **Provisioning authority:** which installer/service/account creates the application data root, and how that authority is established independently of the path being checked.
- **Anchor identity:** the expected volume identity and root/tenant directory file identities, including whether identities are provisioned, enrolled, or revalidated on every start.
- **Allowed volume policy:** fixed local NTFS only, or an explicit allow-list for other filesystems/volumes; network, removable, mount-point and volume-substitution behavior must be explicit.
- **Ownership and ACL policy:** expected owner SID, DACL requirements, inherited ACE policy, and effective-access evaluation for the runtime identity. A read-only ACL inventory is not an authorization check.
- **Reprovisioning and recovery:** how legitimate directory replacement, restore, migration, volume replacement, backup restore, and identity changes are approved without silently trusting a new path target.
- **Failure behavior:** missing anchor, changed volume serial, changed file ID, inaccessible security descriptor, unknown SID, unsupported filesystem, or failed native API call must fail closed and must not create the lock or journal path.

No anchor may be accepted solely because it is the current process temp directory, a caller-supplied path, a path returned by `Path.resolve()`, or a volume root opened from an untrusted pathname.

## 3. Required traversal protocol

A future implementation proposal must specify and test this sequence:

1. Obtain the approved anchor through the provisioning/trust mechanism; retain its native directory handle for the complete operation.
2. Query and record volume identity, 128-bit file ID, file attributes/reparse tag, and security identity from the handle itself.
3. For every relative component, reject empty, dot, dot-dot, separator-containing, device, and alternate-stream names; open the child relative to the immediately preceding retained parent handle.
4. Use native open semantics that prevent reparse traversal (including the required object attributes and create options); inspect the returned handle, not a second pathname lookup.
5. Verify every child is a directory, not a reparse point, on the expected volume, and record its file ID. Apply explicit mount-point and hard-link policy.
6. Retain all handles until the operation is complete. Do not close a parent and later reopen it by path.
7. Open/create the lock leaf relative to the retained final directory handle. Inspect leaf handle attributes, file ID, volume, link count and type before writing or locking.
8. Acquire the OS byte-range lock on that exact handle. Ensure the native handle ownership transfer to the CRT/Python descriptor is single-owner and all error paths close handles exactly once.
9. Release handles in reverse order. On every failure, leave external targets and recovery evidence unchanged.

The implementation must define the exact Windows API contracts, NTSTATUS handling, access/share modes, inheritance, case sensitivity, maximum component length, and behavior on Windows versions actually supported by FOQ-6. It must not treat a successful native call as proof that all policy checks passed.

## 4. Prototype evidence: what it does and does not establish

The existing test-only volume-root prototype records volume serial and 128-bit file ID for the volume root and each opened child; it checks reparse attributes and same-volume identity, retains the final data handle, swaps the visible data path to a junction, and creates the lock leaf relative to the retained handle. It also checks that the external target receives no lock file and its sentinel remains unchanged.

This establishes a useful API/mechanism proof on the disposable CI fixture. It does **not** establish:

- that the root handle is an authenticated/approved FOQ-6 anchor;
- that the application data directory is provisioned with trusted ownership and ACLs;
- that every path component's ACL/effective access has been authorized;
- that the approach works across every supported Windows build, filesystem, volume type, and deployment configuration;
- that all production call sites use the handle-relative protocol;
- that the lock and journal share one approved anchor and lifecycle;
- that native handle lifetime, cancellation, exception, process termination and concurrent provisioning are fully qualified;
- that power-loss durability or updater recovery is safe.

## 5. Required adversarial qualification matrix

Before production code is proposed, add isolated tests for:

- parent rename/junction swap before each component open, not only before the leaf open;
- reparse point at every ancestor depth, including mount points and dangling links;
- volume substitution and cross-volume child;
- changed volume serial or file ID between provisioning and startup;
- hard-linked lock leaf, directory leaf, existing reparse leaf, and leaf replacement races;
- denied/ambiguous ACL access, owner mismatch, inherited and explicit ACE combinations;
- concurrent provisioning and two runtime acquisitions;
- native API failure at each step, including partial handle-chain cleanup;
- process termination while handles are retained and immediately after leaf creation;
- supported Windows builds and explicitly supported filesystem configurations.

Every test must identify the exact handle/file IDs involved, prove no redirected object was opened or modified, and preserve failure fixtures for review.

## 6. Exit criteria and decision

HPR-02 remains **BLOCKED** until all of the following are reviewed:

- approved trusted-anchor and provisioning policy;
- security/ACL and volume policy;
- complete handle-relative production design covering every relevant call site;
- adversarial race and cleanup matrix passing on supported Windows targets;
- independent review of native API use and handle ownership;
- exact-head CI evidence;
- explicit decision on crash/power-loss and storage durability boundaries.

Until then: do not modify `process_lock.py`, do not switch production lock acquisition to the prototype, do not enable automatic updater recovery, and do not merge PR #54.


## 7. CI qualification observations — 2026-12-19

Evidence below is tied to commit `b9d34e713a4f474029ec92eeb2c2c9104b242736`, Windows Smoke Test run `50471039842` (run #349), and is a record of capability experiments rather than production authorization.

- **Production race remains reproducibly FAIL:** `RuntimeProcessLock` acquired through the swapped parent junction (`FAIL_REDIRECTED_ACQUISITION`). The external sentinel hash remained unchanged, but the external lock file existed. This is still a security failure because lock acquisition was redirected.
- **Separate integrated handle-chain prototype PASS:** six components were opened relative to retained parent handles, with volume serial and 128-bit file IDs recorded; no reparse tags were observed; the final relative lock open and byte-range lock succeeded. Attempted rename/replacement of pinned components was blocked by Windows sharing violation (WinError 32). This supports a no-share-delete pinning mechanism on the disposable NTFS runner only; it does not authenticate the root or prove the production call path uses it.
- **Parent-relative leaf API capability:** `NtCreateFile` relative open, `FileIdInfo`, and `FlushFileBuffers` passed on the disposable runner. In the same probe, the Win32 `SetFileInformationByHandle(FileRenameInfo)` attempt with a non-null `RootDirectory` returned error 87 and was recorded as `UNKNOWN`. The probe's overall capability status must not be read as proof that relative rename works. No implementation may depend on this unqualified rename path.
- **ACL authorization remains UNKNOWN:** the native AccessCheck spike reported `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED`, with `owner_sid: null`; its own limitations exclude token group attributes, restricted SIDs, integrity level, privileges, AuthzAccessCheck comparison and full race resistance. Its successful API calls are not an ACL authorization PASS.
- **Provisioning-record tests remain structural only:** the candidate record explicitly says `authentication.status = NOT_QUALIFIED`. Schema/relationship validation cannot prove who issued a record or whether its contents are current and trusted.
- **Regression/recovery suite:** passed on this run; this does not override the separate HPR-02 race failure.

### Required follow-up before a production design can rely on these mechanisms

1. Keep the handle-chain prototype isolated; add a dedicated test proving exact handle ownership and cleanup for every failed component open and exception path.
2. Resolve a supported, documented handle-relative publication/rename strategy. Until then, do not assume a pathname-based `os.replace` remains anchored merely because the parent directory handle is retained.
3. Define authenticated provisioning-record issuance and verification, including key/identity lifecycle and rollback/reprovision policy; a JSON schema is not authentication.
4. Qualify owner SID and effective access using a complete token/security-descriptor model, including restricted SIDs, privileges, integrity level and AuthzAccessCheck comparison.
5. Re-run the production parent-junction race after any separately reviewed production implementation change; require exact-head CI and verify that no external lock was created.


## 8. Leaf-level reparse qualification gap — 2026-12-19

A review of the test-only `NativeWindowsApiSeam.create_relative()` found that parent-relative opening alone did not explicitly request `FILE_OPEN_REPARSE_POINT` for the leaf. A retained parent handle prevents redirection of the parent lookup, but does not by itself prove that an existing leaf reparse point will not be followed.

The test seam now:
- requests `FILE_OPEN_REPARSE_POINT` together with `FILE_NON_DIRECTORY_FILE`;
- queries `FileAttributeTagInfo` on the exact opened leaf handle after querying `FileIdInfo`;
- rejects leaf handles carrying `FILE_ATTRIBUTE_REPARSE_POINT` or `FILE_ATTRIBUTE_DIRECTORY`;
- closes the exact newly created handle when either metadata validation fails;
- tests the parent handle binding, required create-option flags, reparse rejection, directory rejection, and close-on-rejection behavior.

**Boundary:** this is test-only seam hardening. It is not a production patch, does not prove every Windows filesystem/OS combination, and does not replace the need for per-component parent-chain reparse checks. The new Windows tests require an exact-head Windows CI run before their result can be called PASS.


## 9. Exact-head Windows CI results — 2026-12-19

Commit `49657d734f560a0a4424d80793d1c2d6c3ace476` was tested by:
- Quality Checks run `50471368107` (#520): **PASS**.
- Windows Smoke Test run `50471368095` (#353): **FAIL** overall.

Windows Smoke job breakdown:
- Windows Python 3.12 storage/recovery job: **FAIL** only because the dedicated production parent-junction race still reports `FAIL_REDIRECTED_ACQUISITION`; the regression/recovery suite in the same job passed (`Ran 366 tests`, `OK`).
- HPR-02 API probe on `windows-2022`: **PASS**.
- HPR-02 API probe on `windows-latest`: **PASS**.
- The native seam tests, including parent-handle binding, required create-option flags, reparse-leaf rejection, and directory-leaf rejection, passed in both API-probe jobs.

The API-probe successes qualify isolated native capabilities and test contracts only. They do not override the production race failure. The run preserved the race fixture and traversal-boundary evidence as CI artifacts.

A further real-filesystem test is being added to create an existing symlink leaf, open it through the relative API, require rejection of the reparse handle, and verify the external target bytes remain unchanged. That new test is not covered by run #353 and must be qualified on a later exact-head Windows run.

**Gate remains:** HPR-02 production FAIL/BLOCKED; no change to `process_lock.py`; no updater/provisioner production rollout; PR remains Draft and unmerged.


## 10. Real symlink-leaf test and latest Windows CI — 2026-12-19

Commit `f524f20b64bd4a8f6388022dd35ad511eae6926e` was tested by:
- Quality Checks run `50471547381` (#522): **PASS**.
- Windows Smoke Test run `50471547386` (#355): **FAIL** overall.

The new real-filesystem test `test_existing_symlink_leaf_is_opened_as_reparse_and_never_follows_target` passed on both `windows-2022` and `windows-latest`. It creates an actual symlink leaf to an external sentinel file, opens the leaf through the relative native API, requires reparse-point rejection, and verifies that the symlink remains and the target bytes are unchanged.

The full native API probe jobs passed on both Windows versions. The Windows storage/recovery job's regression suite passed (`Ran 367 tests`), but the dedicated production parent-junction race again reported `FAIL_REDIRECTED_ACQUISITION`. The external target and fixture were preserved; this does not reduce the severity of the redirected lock acquisition.

**Interpretation:** the no-follow leaf-open contract now has both injected seam coverage and a real Windows symlink-leaf test on two runner versions. This closes that narrow leaf-level test gap only. It does not fix the production parent-path race, authenticate the trusted anchor, qualify ACL authorization, or establish a production-ready handle-relative lock implementation.

**Gate remains:** HPR-02 production FAIL/BLOCKED; no change to `process_lock.py`; no automatic updater recovery or production rollout; PR #54 remains Draft and unmerged.


## 8. CI qualification observations — Windows Smoke Test #359 (2026-12-19)

Evidence is tied to PR #55 head `97492c2d3021e776dd6061ec2722d45cca1ed152`, merge checkout `1706b155a8e589bc5dcf22de70c3c600726cfde0`, and run [50490348169](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50490348169).

- Production HPR-02 parent-junction race: **FAIL** in job `155791439096`, test `test_parent_junction_swap_before_path_open_fails_closed`.
- Evidence: `external_lock_exists=true`, `external_lock_exists_after_release=true`, `result=FAIL_REDIRECTED_ACQUISITION`; the assertion states that `RuntimeProcessLock` acquired through the parent junction.
- The external sentinel hash was unchanged. This confirms the sentinel payload was preserved, but does not mitigate the unauthorized lock-leaf creation.
- Separate HPR-02 API/prototype job passed on both `windows-2022` and `windows-latest` (`155791438716`, `155791439075`). Those steps include native API seam, traversal race and volume-root parent-relative traversal experiments. They remain test-only evidence.
- Test-only Windows token acquisition v0.2 and native AccessCheck prototype steps passed in the storage job. These are not authenticated provisioning-record verification and do not qualify production impersonation-token handling.
- Quality Checks #526 passed. This is independent of the failing Windows production race gate.

### Decision

HPR-02 remains **FAIL / BLOCKED**. PR #54 and PR #55 must remain Draft and unmerged. `foq6/process_lock.py` must remain unchanged until a separately reviewed production candidate exists.

The provisioning-record candidate schema explicitly fixes `authentication.status` to `NOT_QUALIFIED`; its parser rejects malformed structure but does not authenticate record bytes or protect storage against replacement/rollback. ACL `PASS` values in test fixtures are assertions in synthetic data, not observed deployment evidence. Therefore neither the record nor the fixture may authorize a trusted anchor.

### Next admissible engineering work

1. Complete the provisioning trust design before writing a production record consumer: issuer identity, protected record storage, authenticity/integrity, anti-rollback, key protection/rotation/recovery, and explicit re-provisioning behavior.
2. Define a deployment ACL evaluator and collect evidence from the actual supported installation layout and runtime identity; do not treat temporary CI fixture ACLs as representative.
3. Review volume-root handle acquisition and native API supportability against the declared Windows support matrix.
4. Only after those gates are approved, implement an isolated candidate adapter and make the existing production race test invoke that candidate directly. Keep production `RuntimeProcessLock` unchanged until exact-head Windows CI demonstrates fail-closed behavior.
