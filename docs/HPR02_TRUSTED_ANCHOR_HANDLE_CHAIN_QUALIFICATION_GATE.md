# HPR-02 Trusted Anchor and Handle-Chain Qualification Gate

**Status:** DESIGN / QUALIFICATION ONLY  
**Baseline:** `1b0e3a6f831cbbea5c08e66933436d7f10660eb4`  
**Branch:** `qualification/hpr02-anchor-chain-gates`  
**Production changes:** None  
**Merge / rollout authority:** Not granted

## 1. Decision

HPR-02 remains **FAIL / BLOCKED**. The path-based `RuntimeProcessLock.acquire()` is still vulnerable to parent-directory junction redirection. The volume-root and parent-relative prototypes are evidence about candidate primitives, not a production security boundary.

This document separates two gates that must both pass:

- **TA-01 — Trusted-anchor authentication:** prove who authorized the anchor and that the anchor belongs to the intended installation/data-store identity.
- **HC-01 — Handle-chain integrity:** prove every path component and the lock leaf are opened and used relative to retained, verified handles without pathname fallback.

Passing HC-01 does not authenticate TA-01. A volume GUID, volume serial, file ID, fixed-drive classification, NTFS check, or successful CI run is not by itself proof of trusted provisioning.

## 2. Evidence baseline and limits

The current qualification history records:

- Parent-relative volume-root traversal and 128-bit FileIdInfo observations on Windows 2022 and windows-latest.
- Junction substitution at fixture-root and child boundaries rejected by the tested relative-open prototype with `STATUS_REPARSE_POINT_ENCOUNTERED`.
- Ancestor pinning with no delete sharing blocked tested rename attempts.
- The split-share candidate exercised journal atomic replacement, SQLite backup, WAL operations, cross-process byte-range locking, and lock-leaf hard-link controls.
- A handle-anchored lock-leaf prototype acquired the lock in the parked original directory after a parent junction swap.
- The dedicated production-path race still reports `FAIL_REDIRECTED_ACQUISITION`.

These are test-runner observations. They do not establish a supported, version-independent user-mode API contract, safe initial anchor acquisition, provisioning authenticity, ACL authorization, or compatibility with every supported filesystem and deployment topology.

## 3. TA-01 — Trusted-anchor authentication requirements

### 3.1 Authority and enrollment

Before an anchor can be trusted, the design must identify:

1. The authorized principal that creates or approves the data root (installer, elevated setup flow, managed deployment, or another explicitly selected authority).
2. The authenticated channel by which runtime receives the enrollment record.
3. The integrity protection and access-control boundary for that record.
4. The binding between product installation identity, data-root identity, volume identity, and permitted migration/restore operations.
5. The recovery/re-enrollment process when a volume is replaced, restored, cloned, or migrated.

No runtime process may silently enroll an arbitrary path merely because it exists, is on NTFS, or has plausible metadata.

### 3.2 Identity tuple

Qualification should record and compare, at minimum:

- Volume GUID path and volume serial (as identifiers, not credentials).
- Root/data directory volume serial and 128-bit file ID obtained from an opened handle.
- Expected owner SID and security descriptor / DACL.
- Reparse status for each component.
- Enrollment-record version, product/install identity, issuer identity, and integrity verification result.

The identity tuple detects mismatch; only the authenticated enrollment authority establishes trust. File IDs may legitimately change under supported restore/migration workflows, which must require an explicit authorized re-enrollment rather than silent acceptance.

### 3.3 Authorization checks

The ACL/AccessCheck work is currently not qualified. Required tests:

- Expected owner and DACL accepted.
- Unexpected owner, broad write access, inherited untrusted write access, and unauthorized principals rejected.
- Runtime's actual token and impersonation state are used for access evaluation.
- AccessCheck result is not inferred from ACL text parsing alone.
- Reparse points and mount-point transitions are rejected at every path component.
- Wrong-volume and changed-root identity are rejected before any lock, journal, database, or sentinel write.

**Gate TA-01 remains OPEN** until an implementable authority/enrollment protocol and adversarial ACL tests are independently reviewed.

## 4. HC-01 — Handle-chain integrity requirements

### 4.1 Acquisition invariant

Starting from an authenticated anchor handle:

1. Open each next component using exactly one relative child name against the immediately preceding retained parent handle.
2. Inspect the opened handle itself for identity, volume, directory type, and reparse attributes.
3. Reject unexpected volume changes, reparse tags, identity mismatches, and unsupported statuses.
4. Retain the complete ancestor chain for the duration of operations that depend on it.
5. Never reconstruct or reopen a verified ancestor through an absolute pathname after the chain is established.

### 4.2 Share-mode policy

The test-only split-share candidate currently observes:

- Mutable ancestors opened without delete sharing to block tested rename/replacement attempts.
- Data leaf opened with read/write sharing but without delete sharing.
- Persistent lock leaf opened relative to the pinned data handle and retained without delete sharing.

This is a candidate policy, not yet a universal guarantee. Qualification must document why each requested share mode is needed by all supported consumers (updater, journal, SQLite, backup, diagnostics, cleanup) and test actual concurrent behavior. Do not assume a handle to a child protects ancestors unless every ancestor is separately pinned.

### 4.3 Lock-leaf invariant

Before any PID/diagnostic metadata write:

- Open the leaf relative to the retained data-directory handle.
- Reject reparse points and non-regular files.
- Query metadata from the opened handle, not only from a pathname.
- Require exactly one hard link; reject delete-pending or directory objects.
- Retain the same handle without delete sharing.
- Acquire the existing Windows byte-range lock on that same handle.
- Never fall back to path-based `open()` if relative open or metadata validation fails.

### 4.4 Native API support gate

The current prototype uses user-mode `NtCreateFile`, `OBJ_DONT_REPARSE`, and related native handle-relative operations. Runtime observations on two hosted Windows images do not by themselves prove a stable public support contract.

Before production use, obtain authoritative documentation or an explicit compatibility decision covering:

- Supported user-mode use of `NtCreateFile` with a retained directory `RootDirectory`.
- The exact `OBJ_DONT_REPARSE` semantics for this operation.
- Required create-option combinations and reparse behavior.
- Supported Windows versions and filesystems.
- Error/status mapping and fallback prohibition.

An unresolved or undocumented contract is a release blocker, not an invitation to silently rely on observed behavior.

## 5. Required adversarial qualification matrix

| Area | Required negative case | Required evidence | Status |
|---|---|---|---|
| Anchor provenance | Unenrolled / wrong volume | Reject before writes | OPEN |
| Anchor identity | Root replaced or identity changed | Handle identity mismatch | OPEN |
| ACL authorization | Untrusted writer / owner mismatch | AccessCheck + token evidence | OPEN |
| Initial traversal | Junction at each component boundary | Relative open fails closed | Prototype evidence; support gate OPEN |
| Ancestor pinning | Rename/replacement at each ancestor | Share denial or fail-closed identity check | Prototype evidence |
| Data leaf | Reparse mutation before lock creation | No external lock; no fallback | Prototype evidence |
| Lock leaf | Pre-existing hard link | Link count != 1; no metadata write | Prototype evidence |
| Lock leaf | Post-open rename/replacement | Denied while retained handle held | Prototype evidence |
| Lifecycle compatibility | Journal replace, SQLite WAL/backup, updater | Actual production functions pass | Partial prototype evidence |
| Process lifecycle | Crash/termination at every acquisition stage | No leaked/incorrect lease; recoverable state | OPEN |
| API contract | Native API semantics | Authoritative support decision | OPEN |
| Production integration | Production acquisition through verified handles | HPR-02 race passes on supported matrix | BLOCKED |

## 6. Failure semantics

All failures before successful lease acquisition must be fail-closed:

- No PID metadata write.
- No database/journal operation.
- No creation in a redirected target.
- No pathname fallback.
- Close every handle acquired by the failed attempt exactly once.
- Preserve diagnostic evidence without traversing attacker-controlled paths.
- Return a typed, actionable error that distinguishes trust failure, reparse rejection, identity mismatch, unsupported API behavior, and lock contention.

## 7. Exit criteria

HPR-02 may be reconsidered only after all of the following are true:

1. TA-01 authority, enrollment, identity, ACL, migration, and recovery design is approved.
2. HC-01 complete-chain acquisition and lock-leaf semantics are independently reviewed.
3. Native API support/compatibility is documented for the declared platform matrix.
4. Adversarial tests cover every component boundary, wrong volume, changed identity, ACL tampering, reparse substitution, hard links, process interruption, and cleanup.
5. Actual lifecycle operations pass using the candidate handle/share policy.
6. The production-path HPR-02 regression passes without weakening assertions or excluding the hostile race.
7. Windows and non-Windows regression suites pass; unsupported platforms fail closed with explicit behavior.
8. A separate production implementation PR is reviewed. This qualification branch must not modify `foq6/process_lock.py`.

## 8. Explicit non-goals

This qualification branch does not:

- Modify `foq6/process_lock.py`.
- Implement or ship an updater/provisioner.
- Change the HPR-02 assertion to obtain green CI.
- Treat hosted-runner volume inventory as trusted provisioning.
- Treat prototype PASS as production approval.
- Authorize merge of PR #54.

**Current decision: retain PR #54 as Draft/Open and keep HPR-02 blocked.**


## 9. Repository artifact crosswalk and current qualification state

This gate consolidates existing work; it does not replace or silently upgrade the status of the following artifacts:

| Concern | Existing repository artifact | What it establishes | What remains unqualified |
|---|---|---|---|
| Provisioning record structure | `docs/WINDOWS_HPR02_PROVISIONING_RECORD_QUALIFICATION_V0.1.md`, `schemas/hpr02_provisioning_record_v0.1.schema.json`, `tests/test_hpr02_provisioning_record_schema.py` | Candidate v0.1 schema and test-only strict parser/relationship checks | Record authenticity, protected storage, key custody/rotation/revocation, anti-rollback, freshness policy, authorized re-enrollment |
| ACL inventory and policy | `docs/WINDOWS_DATA_DIRECTORY_ACL_QUALIFICATION_PLAN.md`, `scripts/inspect_windows_acl_readonly.ps1` | Read-only owner/ACE/inheritance inventory; obvious unsafe allow ACE can be flagged | Effective access across actual token groups, deny ordering, privileges/claims, target deployment identity; current result must remain UNKNOWN absent qualified AccessCheck |
| Trusted-anchor policy | `docs/WINDOWS_HPR02_TRUSTED_ANCHOR_POLICY.md`, `docs/HPR02_TRUSTED_ANCHOR_DESIGN_GATE_V0.1.md` | Design constraints for provenance and anchor identity | Approved authority, authenticated enrollment channel, key lifecycle, migration/restore/recovery approval |
| Handle-chain behavior | `tests/test_windows_hpr02_volume_root_relative_prototype.py`, `tests/test_windows_hpr02_traversal_boundary_races.py`, handle-anchored and share-mode tests | Test-only parent-relative traversal, identity checks, reparse rejection and tested share-mode behavior | Supported API contract, supported filesystem/deployment matrix, authenticated starting anchor, production integration |
| Production HPR-02 | `tests/test_windows_hpr02_race.py` | Deterministic hostile parent-junction reproduction | Still fails against current path-based runtime; no production fix is qualified |

### 9.1 Current CI evidence snapshot

Checked directly against PR #54 head `1b0e3a6f831cbbea5c08e66933436d7f10660eb4`:

- Windows Smoke Test #356: both HPR-02 API-probe jobs (`windows-2022` and `windows-latest`) completed successfully.
- The dedicated Windows Python 3.12 storage/recovery job failed at the production-path HPR-02 test with `FAIL_REDIRECTED_ACQUISITION`.
- The preserved failure evidence reports `external_lock_exists=true` and `external_lock_exists_after_release=true`; the external target received the lock leaf. The sentinel remained unchanged, which does not make the unauthorized lock creation acceptable.
- The same job emitted passing test-only prototype evidence for component pinning, parent-relative traversal, reparse rejection, and handle-anchored lock acquisition. Those results do not override the production-path failure.
- The selected regression command reported 367 tests and the job failure summary identifies the dedicated HPR-02 assertion as the failure.
- Quality Checks #523 completed successfully. This is independent quality evidence, not a security qualification of HPR-02.

Run links:
- [Windows Smoke Test #356](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50471671223)
- [Quality Checks #523](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50471671205)
- [PR #54](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/54)

### 9.2 TA-01 execution order (no production implementation)

The next evidence-producing work must proceed in this order:

1. **Freeze the authority model before writing an enrollment consumer.** Name the exact provisioning principal and deployment mode; specify where the record is created, who can replace/delete it, and how the runtime obtains verification material without gaining authority to mint a new trusted record.
2. **Resolve record authenticity and anti-rollback independently.** Specify canonical bytes, issuer/key identity, verification-key protection, rotation/revocation, backup/restore replay detection, and fail-closed behavior when verification material is unavailable. A checksum or ACL-protected JSON file alone is not authentication.
3. **Turn the ACL plan into a real effective-access experiment.** Use the exact intended runtime token (including enabled/deny-only groups and impersonation state) and separately model untrusted local principals. Capture owner SID, DACL, inherited ACE origin, requested rights, token identity, AccessCheck result and API errors. Include positive and negative fixtures for explicit/inherited allow, deny ordering, broad principals, WRITE_DAC, WRITE_OWNER, delete-child and generic rights. Until this is implemented and independently reviewed, record status as UNKNOWN.
4. **Test identity drift and lifecycle explicitly.** Wrong volume, replaced root, changed FileIdInfo, cloned volume, restore, migration and re-enrollment must each have an expected result and evidence. Never auto-enroll a changed identity during normal runtime startup.
5. **Only then consider an isolated test-only evaluator.** Its output must be tri-state (PASS/BLOCKED/UNKNOWN); exceptions, unsupported ACEs, incomplete token information, races, and API errors must never collapse to PASS. Do not wire it into production runtime or updater code in this phase.

### 9.3 Evidence recording rules

Every future result must identify the exact commit, Windows build, filesystem, token SID and group context, fixture policy, API call and requested access mask. Preserve raw structured output and distinguish:
- `PASS`: all required checks executed and the exact policy condition was demonstrated;
- `BLOCKED`: a forbidden condition was positively detected;
- `UNKNOWN`: evidence is incomplete, unsupported, raced, or cannot be interpreted;
- `NOT_RUN`: the test was skipped or its gate was disabled.

A workflow step completing with exit code zero is not itself an ACL or provisioning PASS. Do not replace UNKNOWN/NOT_RUN with PASS based on inventory output, schema validity, or hosted-runner defaults.

**Current gate decision remains unchanged:** TA-01 OPEN; HC-01 prototype evidence only; production HPR-02 FAIL/BLOCKED; PR #54 Draft/Open; no production runtime changes authorized.


### 9.4 CI evidence update — run #367 / #534 (2026-12-19)

Checked against qualification branch commit `eb6edbab12256d87d3583d2b5684ea564915ae53`:

- Quality Checks #534 completed successfully. The prior provisioning-record duplicate-identity assertion-order failure from #533 is corrected by checking each child File ID for repetition before advancing the expected-parent chain. This is test-only validation evidence.
- Windows Smoke Test #367 still fails at the dedicated production-path parent-junction race. Preserved evidence reports `JUNCTION_INSTALLED`, `FAIL_REDIRECTED_ACQUISITION`, `external_lock_exists=true`, and `external_lock_exists_after_release=true`. The sentinel hash remains unchanged, but the external lock creation is still a security failure.
- Both HPR-02 API-probe jobs (windows-2022 and windows-latest) completed successfully.
- The selected Windows regression command, which excludes the dedicated HPR-02 production race, reports 380 tests and OK. This does not override the failing production race.
- The volume-root parent-relative prototype emitted `PASS_VOLUME_ROOT_PARENT_RELATIVE_CHAIN` with per-component parent/child File IDs and volume serial evidence. This is prototype-only handle-chain evidence, not trusted-anchor authentication or production qualification.
- Test-only token acquisition reported `TOKEN_ACQUIRED_AND_DUPLICATED`; AccessCheck and token-metadata qualification remain open. The unexpected thread-token failure seam correctly reported UNKNOWN and did not fall back to the process token. The no-thread-token seam attempted process fallback and reported failure to open the process token.
- The native AccessCheck spike remains `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED` / UNKNOWN. The report has no owner SID and explicitly lists token groups, restricted SIDs, integrity level, privileges, AuthzAccessCheck comparison and race resistance as limitations. Do not infer effective-access PASS from individual granted-right observations.

Run links:
- [Windows Smoke Test #367](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50491858816)
- [Quality Checks #534](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50491858826)

**Updated decision:** schema/regression quality check PASS; Windows prototype probes PASS within their stated scope; TA-01 remains OPEN / UNKNOWN; HC-01 remains prototype-only; production HPR-02 remains FAIL/BLOCKED. PR #54 remains Draft/Open and no production runtime changes are authorized.


### 9.5 CI evidence update — run #368 / #535 and production-path root-cause review (2026-12-19)

Checked against qualification branch commit `b7f535349b00af61aea69ffc7219c8cde9e5b7fa`:

- Quality Checks #535 completed successfully: schema validation and FOQ-6 contract tests passed.
- Windows Smoke Test #368 completed with failure in the dedicated `test_parent_junction_swap_before_path_open_fails_closed` test. Both HPR-02 API-probe jobs (windows-2022 and windows-latest) passed.
- The race fixture confirms the original directory was parked with its original identity, the intended path resolves to the external target junction, and the runtime still creates `.foq6.runtime.lock` in that external target. Evidence: `JUNCTION_INSTALLED`, `FAIL_REDIRECTED_ACQUISITION`, `external_lock_exists=true`, and `external_lock_exists_after_release=true`. The sentinel bytes/hash remain unchanged; this does not mitigate the unauthorized external lock creation.
- NTFS smoke checks passed for fsync, same-volume replace, process-crash recovery and SQLite WAL recovery. Power-loss durability remains UNKNOWN. These results do not qualify HPR-02.
- The isolated native relative-rename probe had successful native `NtSetInformationFile` cases, while several Win32 `SetFileInformationByHandle` relative cases returned error 87 / UNKNOWN. The probe itself is capability evidence only and explicitly does not qualify hostile races or production behavior.

#### Root-cause analysis from the current production path (diagnostic only; no production edit)

The inspected `foq6/process_lock.py` flow explains the observed race:

1. `RuntimeProcessLock.__init__` resolves the configured directory once and stores a pathname for the lock leaf.
2. `acquire()` performs a pathname-based `lstat()` check of the leaf.
3. The race test pauses immediately after that first validation, parks the original parent directory, and replaces the parent pathname with a junction.
4. `open(self.path, "a+b")` then resolves the pathname through the substituted parent and creates/opens the leaf in the junction target.
5. The subsequent leaf `lstat()` and `fstat()` both describe that same redirected regular file. Since the leaf was absent before the race, there is no prior leaf identity to compare; matching post-open pathname/handle identity therefore does not authenticate the parent directory.

**Finding:** current checks validate the lock leaf object but do not bind the parent directory used by pathname resolution to a previously authenticated and retained directory handle. This is consistent with the reproducible redirected acquisition. It is a code-path diagnosis, not a proposed patch or proof that any prototype is production-ready.

#### Safe next implementation boundary

- Keep `foq6/process_lock.py` unchanged on this qualification branch.
- Continue using the hostile race as a mandatory red test.
- In a separate test-only prototype, demonstrate that the exact lock leaf is opened relative to a retained, identity-verified data-directory handle and that the lock is acquired on that returned handle; no pathname fallback is allowed on any failure.
- Add explicit assertions that no external lock leaf is created, no metadata is written to the redirected target, and all handles from rejected attempts are closed.
- Before any production proposal, resolve the supported API contract and TA-01 anchor provenance/ACL gates. The passing prototype/API probes do not close these gates.

Run links:
- [Windows Smoke Test #368](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50491999782)
- [Quality Checks #535](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50491999786)
- [PR #56](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/56)

**Updated decision:** schema/regression quality PASS; API probes PASS within their limited scope; NTFS process-crash smoke checks PASS with power-loss durability UNKNOWN; TA-01 OPEN / UNKNOWN; HC-01 prototype-only; production HPR-02 FAIL / BLOCKED. PR #54 remains Draft/Open; no production runtime changes are authorized.


### 9.6 Test-only handle prototype audit — gaps before a combined qualification harness

A source review of `tests/test_windows_hpr02_handle_anchored.py` and `tests/test_windows_hpr02_native_api_seam.py` identifies the following boundaries. These are test-only findings; no production source was changed.

1. **Initial directory acquisition is still pathname-based.** The handle-anchored prototype's `_nt_open_directory()` builds an absolute NT path (`\\??\\...`) with `RootDirectory=None`; its object attributes do not request `OBJ_DONT_REPARSE`, and its create options do not include `FILE_OPEN_REPARSE_POINT`. It therefore demonstrates that a handle retained before a later parent-path swap can anchor a child open, but it does not demonstrate safe initial anchor acquisition or reject a reparse point at that initial boundary.
2. **The prototype deliberately allows delete sharing.** `_nt_open_directory()` defaults to `FILE_SHARE_ALL`. This is useful for the race that proves relative child creation remains bound to the already-open directory object even after its pathname is replaced. It does not prove ancestor rename prevention. The separate no-share-delete test is a distinct candidate policy and must remain separately reported.
3. **The anchored lock-leaf helper is not a complete leaf validator.** `_nt_create_lock_relative()` opens relative to the retained handle and requests `FILE_OPEN_REPARSE_POINT`, but the helper itself does not query the returned leaf's attributes, volume/file ID, link count, or delete-pending state before treating it as a lock. The separate native API seam does query FileIdInfo and reparse/directory attributes, but its current identity-shape validation is not a combined parent-to-child volume/identity policy.
4. **The current seam tests validate cleanup at selected injected failures, not all native ownership transitions.** They are valuable contract tests for the wrapper, but they do not establish kernel-level failure behavior, race freedom between open and validation, or that the same validated handle is the one locked across every supported Windows build.
5. **The candidate requests need least-privilege review.** The prototype requests `GENERIC_READ | GENERIC_WRITE | DELETE` for the lock leaf. The final requested access mask must be justified against actual byte-range locking, metadata writes, and lifecycle operations; excess DELETE access should not be retained without a demonstrated requirement.

#### Required combined test-only acceptance criteria

Before calling HC-01 prototype qualification complete, one harness must demonstrate all of the following in one acquisition flow:

- Acquire the initial anchor under an explicitly declared trusted-anchor precondition; reject an initial reparse/mount-point boundary and capture volume serial plus 128-bit file ID from that exact handle.
- Open the data directory chain relative to its immediate retained parent, validate each returned handle (type, reparse attributes, volume and file identity), and retain the chain.
- Open the lock leaf relative to the verified data-directory handle with no pathname fallback; validate reparse/type/link-count/identity from that same leaf handle.
- Acquire the Windows byte-range lock and perform any test metadata write using that exact validated handle, not a reopened pathname.
- Exercise both threat models separately: (a) parent path swapped after handle acquisition, where relative create must remain in the pinned object; (b) ancestor rename/replacement while no-delete-share handles are retained, where the rename must be denied or acquisition must fail closed.
- Inject failures at create, identity query, attribute query, link-count query, lock acquisition, metadata write and close; prove no redirected external leaf, no metadata write after failed validation, and deterministic handle cleanup.
- Record requested access/share masks, NTSTATUS/Win32 errors, Windows build, filesystem, parent and leaf identities, and the exact handle ownership transfer.

Until these are demonstrated, retain **HC-01 = prototype evidence only**. These gaps do not explain away the production race: the production implementation still opens the lock leaf by pathname and the dedicated hostile race remains mandatory.



### 9.7 CI evidence update — Windows Smoke Test #369 / Quality Checks #536 (2026-12-19)

Run #369 executed commit `fe9519f60c8a319a5522212dd8e0c08f5d2694ba` (the branch head advanced afterward to `fd9b5451c9bd898e8ecf85c85c26ad14808b83e1` while the run was in progress):

- **Windows Smoke Test #369: FAIL.** The mandatory production-path parent-junction test again emitted `FAIL_REDIRECTED_ACQUISITION`; the external target received `.foq6.runtime.lock`. The sentinel remained unchanged, but redirected lock creation remains a hard failure.
- Both HPR-02 API-probe jobs (`windows-latest` and `windows-2022`) completed successfully.
- The selected regression/storage-recovery step completed successfully, as did the test-only prototype evidence steps. This does not change the overall Windows job/run failure.
- The handle-anchored path-swap prototype reported `PASS_HANDLE_ANCHORED_PATH_SWAP_DETECTED`: the lock leaf existed under the parked original directory, the external target did not contain a lock, and the byte-range lock succeeded.
- The integrated volume-root-to-data relative chain reported `PASS_INTEGRATED_VOLUME_ROOT_TO_DATA_READ_SHARE_CHAIN`, with six opened components, handle-derived volume/file identity evidence, no external lock, byte-range lock PASS, and SQLite WAL reopen evidence.
- Component-by-component no-delete-share pinning reported rename blocked for data, tenant, and anchor. The hard-link fixtures reported detection of a pre-existing two-link leaf and blocking of post-open replacement. Cross-process lock contention behaved as expected.
- These prototype outputs remain scoped to disposable NTFS fixtures and the tested hosted Windows images. They do not qualify trusted provisioning, initial anchor authenticity, effective ACL authorization, the public support contract of the native APIs, or production integration.
- Quality Checks #536 completed successfully on the same workflow-triggering commit.

Run links:
- [Windows Smoke Test #369](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492130129)
- [Quality Checks #536](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492130124)

**Updated decision:** production-path HPR-02 FAIL/BLOCKED; schema/regression quality PASS; test-only handle-chain and race prototypes PASS within their recorded scope; TA-01 OPEN/UNKNOWN; HC-01 prototype-only. PR #54 remains Draft/Open and no production runtime change is authorized.



### 9.8 Re-run evidence — Windows Smoke Test #370 attempt 3 / Quality Checks #537–#538 (2026-12-19)

The interrupted Windows workflow was retried without changing the qualification branch. Run #370 attempt 3 executed commit `fd9b5451c9bd898e8ecf85c85c26ad14808b83e1`; it is **not** evidence for later branch head `555abdb89a67b2c0413a537023a414bb5d1fc6b1`.

- **Windows Smoke Test #370, attempt 3: FAIL.** The mandatory parent-directory junction race again emitted `FAIL_REDIRECTED_ACQUISITION`. Evidence records `external_lock_exists=true` and `external_lock_exists_after_release=true`; the sentinel bytes/hash remained unchanged. The test fails because the production lock was acquired through the substituted parent junction and an external lock leaf remained after release. The fixture was uploaded as artifact `hpr02-windows-fixture-50492210086`.
- The selected Windows regression/storage-recovery step completed successfully after the mandatory HPR-02 race step failed. Do not conflate that regression PASS with the overall Windows job, which failed.
- Both isolated API-probe jobs completed successfully on `windows-latest` and `windows-2022`. These are capability probes, not proof of supported production contracts.
- The test-only native rename probe reports successful `NtSetInformationFile` relative rename operations, including a distinct target-directory handle opened with minimal `TRAVERSE | READ_ATTRIBUTES` access. Several Win32 `SetFileInformationByHandle` relative/cross-directory variants returned error 87 and remain **UNKNOWN**; do not silently treat the native and Win32 interfaces as interchangeable.
- Test-only ACL inventory, token-acquisition v0.2, AccessCheck prototype, and handle-relative open/identity/rename steps completed with successful workflow step status. This is smoke evidence only; effective deployment ACL authorization and the full trusted-token policy remain unqualified.
- NTFS disposable-runner checks passed file flush, same-volume replace, process-termination recovery, SQLite WAL recovery, and directory-entry flush. Overall NTFS qualification remains **UNKNOWN** because power-loss durability is not tested by process termination. The runner explicitly reports `CI_RUNNER_SMOKE_NOT_TARGET_MACHINE_QUALIFICATION`.
- Quality Checks #537 (on `fd9b545...`) and #538 (on `555abdb...`) both completed successfully. The latter is the quality result on the current documented branch head.

Run links:
- [Windows Smoke Test #370](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492210086) (attempt 3)
- [Windows Smoke Test #371](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492244000) (cancelled; do not count as qualification)
- [Quality Checks #537](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492210085)
- [Quality Checks #538](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492244077)
- [Preserved race fixture artifact](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492210086/artifacts/17311243676)

**Updated decision:** production HPR-02 remains **FAIL / BLOCKED**. Schema/regression quality PASS; isolated API probes PASS within their limited scope; native relative rename probe PASS but Win32 relative rename variants UNKNOWN; ACL/token prototypes remain non-qualifying; NTFS power-loss durability UNKNOWN; TA-01 OPEN / UNKNOWN; HC-01 test-only prototype evidence only. No production runtime change is authorized. PR #54 and PR #56 remain Draft/Open.



### 9.9 CI evidence update — Windows Smoke Test #372 / Quality Checks #539 (2026-12-19)

Run #372 was triggered by the documentation-only commit `8ee015dd432a074202fe584b06c5e11f900ff5d4` on `qualification/hpr02-run359-anchor-gate`.

- **Windows Smoke Test #372: FAIL.** The dedicated Windows Python 3.12 job failed at the mandatory production-path parent-directory junction race. The recorded evidence again reports `external_lock_exists=true`, `external_lock_exists_after_release=true`, and `result=FAIL_REDIRECTED_ACQUISITION`. The sentinel bytes and SHA-256 remained unchanged, but this does not mitigate the confirmed redirected lock acquisition. The assertion states that `RuntimeProcessLock` acquired through the parent junction.
- The separate regression/storage-recovery step passed (380 selected tests; the hostile race test is run separately). This is a scoped regression result, not an overall Windows Smoke Test pass.
- Both isolated HPR-02 API probe jobs (`windows-2022` and `windows-latest`) completed successfully.
- The test-only handle-anchored path-swap prototype again reported `PASS_HANDLE_ANCHORED_PATH_SWAP_DETECTED`: the lock existed in the parked original directory, no external lock was created, and byte-range locking passed.
- Test-only component pinning reported that rename attempts against data, tenant, and anchor were blocked while retained no-delete-share handles were open. The volume-root-to-data chain recorded seven pinned components, stable before/after identities, successful relative lock creation, and no external lock. Parent-to-child reparse-boundary tests failed closed at anchor, tenant, and data boundaries; the disposable fixture's sentinel remained unchanged.
- Existing-hardlink detection and post-open hardlink-swap blocking passed in the disposable fixtures. These results are prototype evidence only; they do not qualify the initial trusted-anchor provenance, production integration, or the complete supported-platform contract.
- ACL inventory, test-only token acquisition, AccessCheck prototype, and NTFS durability/recovery workflow steps completed with successful step status. They remain non-qualifying smoke evidence; effective deployment ACL authorization, trusted-token policy, and power-loss durability are still unproven.
- **Quality Checks #539: SUCCESS** on the same commit. It does not override the Windows HPR-02 failure.

Run links:
- [Windows Smoke Test #372](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492615008)
- [Quality Checks #539](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492614981)
- [Preserved Windows race fixture artifact](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492615008/artifacts/17311039580)
- [Traversal-boundary artifact — windows-2022](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492615008/artifacts/17311124515)
- [Traversal-boundary artifact — windows-latest](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492615008/artifacts/17312055382)

**Updated decision:** production HPR-02 remains **FAIL / BLOCKED**. Schema/regression quality PASS; Windows API probes and test-only handle-chain prototypes PASS within their limited recorded scope; trusted-anchor provenance and effective ACL authorization remain OPEN / UNKNOWN; HC-01 remains prototype-only. PR #54 and PR #56 remain Draft/Open. No production runtime change is authorized.


### 9.10 CI evidence update — Windows Smoke Test #373 / Quality Checks #540 (2026-12-19)

Run #373 executed the documentation-only commit 00f7ebc4782be28ad37822b9b7e77e1268a05df9.

- **Windows Smoke Test #373: FAIL.** The required production-path parent-directory junction race again reached the known vulnerable pathname open. Evidence shows external_lock_exists=true, external_lock_exists_after_release=true, and FAIL_REDIRECTED_ACQUISITION; the sentinel hash and bytes are unchanged. The failure is the unauthorized lock creation through the redirected parent, not sentinel modification.
- The separate regression/storage-recovery step passed. This is not an overall Windows job pass and does not satisfy HPR-02.
- Both API-probe matrix jobs completed successfully. On windows-latest, the isolated handle-anchored path-swap, component no-delete-share pinning, volume-root-to-data relative chain, hard-link checks, byte-range lock, SQLite WAL reopen, and deterministic reparse-boundary tests passed in their disposable fixtures. The integrated chain recorded six opened components from the volume root through the data directory; the seven-component volume-root prototype separately included the temporary fixture's path components.
- The OBJ_DONT_REPARSE experiment rejected a junction component (NTSTATUS 0xC000050B) but a separate ordinary-directory replacement control succeeded. Therefore OBJ_DONT_REPARSE is a reparse-boundary control, not an identity pin or defense against ordinary directory substitution by itself. The no-delete-share retained-handle tests are a distinct control and must remain in the combined acquisition contract.
- **Native rename probe source audit:** scripts/probe_windows_handle_api.py uses Win32 FILE_INFO_BY_HANDLE_CLASS.FileRenameInfo = 3 for SetFileInformationByHandle, and native FILE_INFORMATION_CLASS.FileRenameInformation = 10 for NtSetInformationFile. It uses the same variable-length FILE_RENAME_INFO buffer builder for both APIs. The builder sets ReplaceIfExists, RootDirectory, and UTF-16 filename bytes, with offsets and buffer bytes captured on Win32 failures. The probe intentionally varies source/target handle provenance, same- vs cross-directory moves, absolute vs relative names, and minimal target-directory access. The native calls succeeding while Win32 calls return error 87 does not isolate the cause: the current probe still combines multiple dimensions, including API entry point, information-class numbering, target-handle provenance/access, and same-/cross-directory semantics. No one variable can yet be named as the cause. Preserve these Win32 cases as UNKNOWN; do not replace the native path with an unqualified Win32 path or assume ABI layout is the cause.
- The next diagnostic should be a strictly test-only one-factor-at-a-time matrix: first compare identical source/target handles, same leaf name, same directory, no replacement, and identical buffer bytes while changing only the API entry point and the correctly paired information-class value; then vary target handle provenance/access and cross-directory behavior independently. Record GetLastError immediately after each failed Win32 call, NTSTATUS plus IO_STATUS_BLOCK.Information for native calls, process bitness, structure offsets/size, buffer length/hex, source access/share mask, target access/share mask, and post-operation file identity. Add a known-good absolute Win32 control and a known-good native relative control in every run. Keep each fixture disposable and verify no unintended source/target mutation.
- **Quality Checks #540: SUCCESS** on the same commit. It is not a Windows HPR-02 pass.

Run links:
- [Windows Smoke Test #373](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492733337)
- [Quality Checks #540](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50492733317)

**Updated decision:** production HPR-02 remains **FAIL / BLOCKED**. Schema/regression quality PASS; native handle-relative and boundary prototypes PASS only within their disposable test scope; Win32 relative rename variants remain UNKNOWN; initial trusted-anchor provenance, effective ACL authorization, and full production handle ownership remain OPEN / UNKNOWN. HC-01 remains prototype-only. PR #54 and PR #56 remain Draft/Open. No production runtime change is authorized.

### 9.11 CI evidence update — Windows Smoke Test #50494797115 / Quality Checks #50494797111 (2026-12-19)

Run #50494797115 executed the HPR-02 qualification branch with the production-path race kept as a mandatory independent gate.

- **Windows Smoke Test #50494797115: FAIL.** `test_parent_junction_swap_before_path_open_fails_closed` again reports `FAIL_REDIRECTED_ACQUISITION`. The actor successfully parks the intended `data` directory and installs a junction to the external target after the first leaf validation; `RuntimeProcessLock.acquire()` then acquires through that junction. The external sentinel remains unchanged, but this does not mitigate the redirected lock acquisition.
- The failure is confirmed by the implementation path in `RuntimeProcessLock`: `Path.resolve()` / `mkdir()`, pathname-based `_reject_unsafe_lock_path()`, `open(self.path, "a+b")`, and post-open pathname/handle comparisons. The first validation and pathname open are separated by the adversarial replacement window; post-open equality can compare the opened external object to the same redirected pathname and therefore accept it.
- **Quality Checks #50494797111: SUCCESS.** The Windows storage/recovery job's general regression step completed 389 tests successfully, but the separately executed HPR-02 production race failed. The regression result is scoped and does not override the HPR-02 failure.
- Both isolated API-probe matrix jobs (`windows-2022` and `windows-latest`) passed. The integrated test-only volume-root → data handle chain → relative lock-leaf prototype again passed; it created the lock in the parked original directory, created no external lock, preserved the sentinel, and acquired the byte-range lock on the leaf handle. This remains runner-volume prototype evidence, not authenticated production provisioning.
- The integrated prototype currently qualifies lock-leaf creation and byte-range locking on the retained leaf handle. A follow-up test-only change now extends the same test to write `pid=<process id>` metadata after the lock byte on that same CRT/native handle, flush it, and assert that the handle's volume/File ID identity is unchanged before and after metadata writing. The follow-up also verifies the parked lock's exact metadata bytes. This change is pending Windows CI and must not be counted as passed yet.
- No change has been made to `foq6/process_lock.py`. Do not weaken or skip the production race, do not add pathname fallback, and do not treat the test-only handle chain as production qualification.

Run links:
- [Windows Smoke Test #50494797115](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50494797115)
- [Quality Checks #50494797111](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50494797111)

**Updated decision:** production HPR-02 remains **FAIL / BLOCKED**. Quality/regression checks PASS within scope; isolated API probes and integrated test-only lock-leaf chain PASS within scope; PID-metadata-on-same-handle follow-up is pending CI; production pathname race FAIL; trusted-anchor provenance, effective ACL authorization, token qualification, and production handle ownership remain OPEN / UNKNOWN. PR #54 and PR #56 remain Draft/Open. No production runtime change is authorized.

### 9.12 CI evidence update — Windows Smoke Test #50495254964 / Quality Checks #50495254986 (2026-12-19)

Head commit `b43a96c24a2d622e9176ebe5d87eb412bceb7b1e` corrects the test-only byte-range unlock position after PID metadata I/O. The `msvcrt.locking` unlock call is now preceded by `seek(0)`, matching the byte offset originally locked; it is not skipped and the lock remains held through metadata write, flush, and identity revalidation.

- **Quality Checks #50495254986: SUCCESS.**
- **Windows Smoke Test #50495254964: FAILURE overall**, solely because the independent production HPR-02 parent-junction race remains exploitable. The race test still reports `FAIL_REDIRECTED_ACQUISITION`: `RuntimeProcessLock` acquires via the swapped parent junction. This is the expected unresolved security blocker, not a reason to weaken the race assertion.
- Both isolated API-probe jobs (`windows-latest` and `windows-2022`) completed **SUCCESS**. In both, `test_integrated_volume_root_chain_creates_lock_from_retained_final_data_handle` completed successfully with `PASS_INTEGRATED_CHAIN_LOCK_LEAF_ANCHORED`.
- The integrated evidence now verifies the retained volume-root → `a` → `_temp` → fixture → `anchor` → `tenant` → `data` chain; lock leaf opened relative to the retained final data handle; byte-range lock; PID metadata write on the same CRT/native handle; equal lock File ID/volume identity before and after metadata; `pid_metadata_bytes_match=true`; one hard link; non-directory and not delete-pending; no external lock; unchanged sentinel.
- Windows regression/recovery step completed **SUCCESS** (389 tests), as did read-only ACL inventory, test-only token acquisition v0.2, native AccessCheck disposable fixture probe, P0 native handle-relative open/identity/rename probe, and NTFS flush/replace/crash-recovery qualification. The overall Windows job remains failed because the production race step is a separate mandatory gate.
- The earlier prototype test error `PermissionError` during unlock was caused by the file pointer having advanced during metadata write. The correction restores the pointer to byte zero before unlocking the exact acquired range. This correction is covered by both Windows API-probe runners; no test was removed or relaxed.
- These successful tests establish runner-volume prototype behavior only. They do not authenticate the trusted volume, prove provisioning-record authenticity/anti-rollback, establish deployment ACL correctness, or demonstrate production `RuntimeProcessLock` uses the retained handle chain.

Run links:
- [Windows Smoke Test #50495254964](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495254964)
- [Quality Checks #50495254986](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495254986)

**Updated decision:** production HPR-02 remains **FAIL / BLOCKED**. Test-only integrated handle-chain and same-handle PID metadata checks are now **PASS on windows-latest and windows-2022**; regression/recovery and Quality Checks are **PASS**; production pathname race remains **FAIL**. No production runtime change is authorized. PR #54 and PR #56 remain Draft/Open.

### 9.13 CI evidence update — Windows Smoke Test #380 / Quality Checks #50495702150 (2026-12-19)

Commit `8d07b348a331aec61d03ed27a0a35d6e38887abe` extends the restrictive-share prototype so the exact configuration that pins ancestors and supports the relative lock leaf also writes PID metadata on the same handle and verifies stable identity.

- **Windows Smoke Test #50495702102: FAILURE overall.** The dedicated production race remains `FAIL_REDIRECTED_ACQUISITION`; the unchanged `RuntimeProcessLock.acquire()` still acquires through the swapped parent junction.
- **Quality Checks #50495702150: SUCCESS.**
- Both HPR-02 API-probe jobs (`windows-2022` and `windows-latest`): **SUCCESS**. `test_read_only_ancestors_write_shared_leaf_persistent_lock_preserves_atomic_publish` passes on both, with `pid_metadata_same_handle=true`, `pid_metadata_bytes_match=true`, matching volume/File ID before and after metadata, successful byte-range lock, ancestor rename blocked with WinError 32, updater-journal operations, SQLite backup/WAL, atomic replace and hard-link publication all retained.
- The independent integrated root-relative chain/junction test also passes on both, with the lock leaf created under the retained final data handle and no external lock.
- Windows regression/recovery: **389 tests PASS**. The production race is a separate mandatory security gate and remains failed.

This improves test-only evidence for handle-chain + restrictive share + same-handle metadata, but it does not establish authenticated trusted-anchor provisioning, native API supportability, or production integration. No production change, pathname fallback, merge, or rollout is authorized. HPR-02 remains **FAIL / BLOCKED**.

Run links:
- [Windows Smoke Test #50495702102](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495702102)
- [Quality Checks #50495702150](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50495702150)


## 9.14 CI evidence update — exact commit e3cbf3e6 / Windows Smoke Test #382 (2026-12-19)

The exact-head workflow pair for `e3cbf3e6a68118bce6b00c36e2b5313a3c5101ee` completed:

- [Windows Smoke Test #50496064045](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496064045): **FAILURE**.
- [Quality Checks #50496064055](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496064055): **SUCCESS**.
- Both isolated HPR-02 API probe jobs (windows-latest and windows-2022) passed.
- The unchanged production test `test_parent_junction_swap_before_path_open_fails_closed` failed with `FAIL_REDIRECTED_ACQUISITION`. Evidence shows the junction resolved to the external target, the external lock existed both during acquisition and after release, and the runtime acquired through the substituted parent. The sentinel content/hash remained unchanged.
- The token probe remains test-only; its report explicitly leaves AccessCheck and token metadata qualification open. The injected thread-token access-denied case returned UNKNOWN without process-token fallback.
- The native AccessCheck spike remains `NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED` / UNKNOWN; required token-group, restricted-SID, integrity, privilege and Authz comparison evidence is incomplete.

The workflow's subsequent regression/recovery and other qualification steps do not supersede the failed mandatory production race. No assertion was weakened, and the failing test remains in the required Windows gate.

**Decision unchanged:** TA-01 OPEN; HC-01 prototype evidence only; native API supportability OPEN; production integration BLOCKED. No edits to `foq6/process_lock.py`, no pathname fallback, no merge, and no rollout. PR #54 and PR #56 remain Draft/Open.


### 9.15 CI evidence update — exact commit 35f63970 / Windows Smoke Test #401 (2026-12-19)

**Commit:** 35f63970abf4359b8fbb4fbd7c46b16fb4118486  
**Windows Smoke Test:** [50496222657](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496222657) — **FAILURE**  
**Quality Checks:** [50496222694](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496222694) — **SUCCESS**

Exact-head findings:

- Both HPR-02 API probe jobs (windows-latest and windows-2022) completed **SUCCESS**.
- The dedicated production test test_parent_junction_swap_before_path_open_fails_closed failed with FAIL_REDIRECTED_ACQUISITION; RuntimeProcessLock still acquired through the substituted parent junction. The mandatory race remains a confirmed production-path failure.
- The independent regression/recovery suite ran 389 tests successfully. This does not override the separate mandatory race failure.
- Test-only integrated volume-root → retained parent chain → final data handle → relative lock leaf passed, including same-handle PID metadata identity checks and byte-range locking. Scope is explicitly a test-only runner-volume anchor, not authenticated production provisioning.
- The restrictive-share leaf prototype also passed: ancestor renames were blocked, lock deletion was blocked while held, metadata identity remained stable, SQLite/WAL and updater-journal checks completed. These are prototype results, not production integration.
- Native rename probing is mixed: a native NtSetInformationFile(FileRenameInformation) cross-directory operation with a distinct target directory handle passed, while several Win32 SetFileInformationByHandle relative/cross-directory layouts returned WinError 87 / UNKNOWN. This is not yet a complete documented Win32 alternative or a security contract.
- Token probe status remains UNKNOWN: this runner had no thread token (error 1008) and obtained a process primary token; the injected thread-token access-denied seam correctly returned UNKNOWN without process-token fallback. Token metadata / effective-access qualification remains open.
- Native AccessCheck remains UNKNOWN / NOT QUALIFIED; owner SID was null and group/restricted-SID/integrity/privilege and Authz comparison requirements remain open.
- NTFS durability smoke reported file flush, atomic replace, crash-before/after-replace, WAL recovery and directory flush as PASS, but overall target qualification remains UNKNOWN; power-loss durability is not simulated.

The three run artifacts preserve the fixture and traversal-boundary evidence. No test was weakened or skipped. These findings refine the prototype/API investigation but do not change the security decision.

**Decision:** production HPR-02 remains **FAIL / BLOCKED**. TA-01 trusted-anchor provenance, native API supportability, effective-access qualification and production integration remain open. No change to foq6/process_lock.py, no pathname fallback, no merge, and no rollout. PR #54 and #56 remain Draft/Open.

### 9.16 CI evidence update — exact commit 6d91feb / Windows Smoke Test #402 (2026-12-19)

**Windows Smoke Test:** [50496443734](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496443734) — **FAILURE**  
**Quality Checks:** [50496443710](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496443710) — **SUCCESS**

- The mandatory production test test_parent_junction_swap_before_path_open_fails_closed again reports FAIL_REDIRECTED_ACQUISITION. RuntimeProcessLock acquired through the substituted parent junction; the external lock leaf existed during acquisition and after release. The sentinel remained unchanged. Evidence fixture retained.
- Both API-probe jobs (windows-latest and windows-2022) passed. The 389-test Windows regression/recovery suite passed.
- New/expanded test-only evidence passed on both runners: volume-root-to-data parent-relative handle chain, race at each parent/child boundary, reparse rejection, retained-handle identity continuity, same-handle lock-leaf PID metadata, byte-range lock, cross-process contention, no-delete-share replacement blocking, and SQLite WAL / updater publication compatibility.
- These tests use disposable runner-volume anchors and do not authenticate a production trusted anchor or modify RuntimeProcessLock.
- Token probe remains UNKNOWN: thread-token acquisition returned error 1008 (no thread token), so a process primary token was observed; injected access-denied and no-token seams remained fail-closed. Effective token metadata remains unqualified.
- Native AccessCheck remains UNKNOWN / NOT QUALIFIED: owner SID is null; group attributes, restricted SIDs, integrity, privileges, Authz comparison and full race resistance are incomplete.
- NTFS durability smoke returned overall UNKNOWN; power_loss_durability is UNKNOWN. Process termination is not a power-loss simulation, and directory-entry flush may be unsupported.

**Decision:** HPR-02 remains FAIL / BLOCKED. Test-only handle-chain evidence is stronger, but production race is still failing and trusted-anchor, API supportability, effective-access and durability qualifications remain open. No production code change, pathname fallback, weakened test, merge or rollout. PR #54 and #56 remain Draft/Open.

### 9.17 CI evidence update — exact commit e96f4ff / Windows Smoke Test #403 (2026-12-19)

**Windows Smoke Test:** [50496571528](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496571528) — **FAILURE**  
**Quality Checks:** [50496571231](https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/actions/runs/50496571231) — **SUCCESS**

- The production test test_parent_junction_swap_before_path_open_fails_closed again reports FAIL_REDIRECTED_ACQUISITION. The junction resolves to the external target; external_lock_exists=true and external_lock_exists_after_release=true. The sentinel hash is unchanged and the evidence fixture is retained. This remains a production-path security failure.
- Both isolated API-probe jobs (windows-2022 and windows-latest) passed. The independent Windows regression/recovery suite passed all 389 tests.
- Expanded test-only traversal evidence passed: volume-root provenance inventory, root-to-data parent-relative handle chain, per-boundary reparse substitution race checks, retained handle identity continuity, same-handle lock-leaf metadata, byte-range locking, process contention, restrictive share behavior, and SQLite WAL/backup plus updater publication compatibility. The runner-volume observation is not authenticated trusted-anchor provisioning.
- Token probe reported UNKNOWN with PROCESS_FALLBACK_NO_THREAD_TOKEN: thread token was absent (error 1008); a process primary token was observed and queried for user/groups/restricted SIDs/integrity/privileges. This is not evidence of the effective impersonation token for the production caller. The injected thread-token access-denied seam returned UNKNOWN and did not fall back; process-token access failure also returned UNKNOWN.
- Native AccessCheck remains NATIVE_ACCESSCHECK_SPIKE_NOT_QUALIFIED / UNKNOWN. File and directory sample operations returned granted results, but owner_sid was null and token group attributes, restricted-SID semantics, integrity, privileges, Authz comparison and race resistance remain unqualified. Positive sample grants cannot establish the deployment ACL gate.
- Native rename probing remains mixed: NtSetInformationFile(FileRenameInformation) with a retained target directory handle succeeded in a disposable test; all exercised Win32 SetFileInformationByHandle(FileRenameInfo) relative/cross-directory layouts returned WinError 87 / UNKNOWN. No documented, supported Win32 replacement is established.
- NTFS smoke overall_status=UNKNOWN. File flush, same-volume atomic replace, process-termination before/after replace and SQLite WAL crash checks ran; directory-entry flush was accepted on this runner. power_loss_durability remains UNKNOWN because process termination is not controlled power-loss testing. No production data or ACLs were changed.

**Decision unchanged:** HPR-02 remains **FAIL / BLOCKED**. Production parent-junction race, trusted-anchor provenance/authentication, supported API contract, effective-access qualification and power-loss durability remain open. No production lock code change, pathname fallback, weakened test, merge or rollout. PR #54 and #56 remain Draft/Open.