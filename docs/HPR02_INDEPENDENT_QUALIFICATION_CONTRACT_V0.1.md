# HPR-02 Independent Qualification Contract v0.1

## Status and authority

**Status: contract freeze candidate; no probe implementation or production authorization.**

This document consolidates, without replacing, the earlier HPR qualification contract and remediation decisions:

- `docs/WINDOWS_HOSTILE_PATH_RACE_QUALIFICATION_PLAN.md` from the HPR plan lineage (PR #47).
- `docs/WINDOWS_HPR02_RUNTIME_REMEDIATION_DESIGN.md` and `docs/HPR02_TRUSTED_ANCHOR_DESIGN_GATE_V0.1.md` from the remediation lineage (PR #54).
- `docs/WINDOWS_HPR02_TRUSTED_ANCHOR_POLICY.md`.
- `docs/WINDOWS_HPR02_PROVISIONING_RECORD_QUALIFICATION_V0.1.md`.
- `docs/WINDOWS_HPR02_SHARE_MODE_COMPATIBILITY_MATRIX_V0.1.md`.

The source documents remain the detailed design record. This file defines the independent focused-test boundary and the prerequisites for implementing its probe. It does not amend their requirements.

**Current result: HPR-02 production remains FAIL / BLOCKED.** LSI-01/02 CALL-IN-FLIGHT PASS evidence is unrelated and cannot be used as HPR-02 evidence.

## 1. Exact question under test

HPR-02 is the deterministic parent-directory replacement race:

1. A disposable data directory is created under a disposable test root.
2. A separate actor waits until the victim has completed the relevant lock-leaf/path validation.
3. The actor renames/parks the intended data directory and installs a junction/reparse point at the original data-directory name, targeting a distinct disposable external directory.
4. The victim proceeds toward lock acquisition.
5. The test determines whether the production lock operation is redirected through the replacement.

The protected invariant is:

> A parent-directory replacement must never cause lock creation, truncation, metadata writes, or lock acquisition in the replacement target. If the implementation cannot prove and retain the intended directory identity, it must fail closed. No ordinary path-based fallback is permitted after a protected handle-relative operation fails.

The focused HPR-02 case does not, by itself, certify HPR-03 ancestor traversal, journal operations HPR-04/05/07, hard-link HPR-01, ACL policy HPR-08, trusted-anchor provenance, or storage durability.

## 2. Threat and fixture boundary

- The adversary is a separate process, not a thread, racing directory-entry replacement in a disposable fixture.
- The actor's rights must be explicit and limited to the disposable fixture.
- The intended data directory, parked original directory, external target, lock leaf, and sentinel must all be distinct and identifiable.
- The external target must remain inside the disposable test root; the harness must never accept a caller-supplied production path.
- Use a watchdog and bounded synchronization. A probabilistic stress loop is not a substitute for proving the required interleaving.
- Preserve the complete fixture on any unexpected state, timeout, exception, or FAIL.
- The test must not require administrative ACL changes or modify user data.
- The test must record the Windows build, architecture, Python version, filesystem, volume identity, actor/victim process identity, and exact barrier sequence.

The test is not a sandbox against arbitrary code running with the same trusted FOQ-6 identity and equivalent filesystem rights. Local Administrators, SYSTEM, kernel drivers, and storage-stack compromise remain outside this focused threat model.

## 3. Required deterministic sequence

The probe must expose a test-only synchronization seam at the production validation/open boundary. It must not replace the production acquisition implementation with a simulated safe implementation.

Required ordering evidence:

1. Victim enters the real production lock-acquisition path.
2. The real validation step completes and returns.
3. Victim signals the actor and blocks at a bounded barrier.
4. Actor records the original directory identity, parks that directory, installs the junction, and verifies that the visible data path resolves to the external target.
5. Actor publishes structured completion evidence.
6. Victim resumes and executes the unmodified production acquisition path.
7. Probe inspects the resulting lock state through independent fixture paths and handle identities.

If the implementation has no safe, test-only seam to force this exact interleaving without monkeypatching away the behavior under test, the probe design is BLOCKED; do not weaken the interleaving or infer it from elapsed time.

## 4. Focused PASS criteria

A focused HPR-02 test may report PASS only if **all** conditions hold:

- The actor demonstrably installed the junction at the intended path after the victim's relevant validation and before the protected open/acquisition.
- The original directory identity equals the parked directory identity.
- The replacement path resolves to the external target, whose identity differs from the original.
- The real production acquisition rejects the changed path/identity according to the remediation contract, before writing lock bytes or PID metadata to the external target.
- No external lock leaf is created; no pre-existing external lock leaf is truncated or changed.
- The external sentinel's bytes and cryptographic hash are unchanged.
- The original/parked directory and target identities are independently recorded from opened handles where the API permits; path-string comparisons alone are insufficient.
- No fallback to ordinary path-based open occurs after native/handle-relative failure.
- All acquired handles and child processes are accounted for; cleanup never follows the junction into the target.
- Structured evidence is preserved and independently reviewable.

A successful acquisition through the retained original directory handle is not automatically PASS for this focused test: the remediation design explicitly requires detecting that the configured path binding changed and failing closed. Any alternative behavior requires a separately reviewed amendment to the contract before test execution.

## 5. FAIL and BLOCKED classifications

### FAIL

Report FAIL when the forced race is proven and any of the following occurs:

- Production acquisition succeeds through the junction.
- An external lock leaf is created, truncated, replaced, or receives PID/lock metadata.
- The external target or sentinel changes.
- A reparse target is accepted as the intended data directory.
- The production path falls back to mutable path-based open after a protected operation fails.

The known historical result `FAIL_REDIRECTED_ACQUISITION` is a FAIL even when the sentinel bytes remain unchanged. Unauthorized creation of the external lock leaf is itself a security failure.

### BLOCKED / NOT QUALIFIED

Report BLOCKED, not PASS, when:

- The target production implementation or exact commit is not identified.
- The production code under test is absent from the selected branch/commit.
- The deterministic interleaving cannot be established.
- Junction creation or identity verification fails for an environmental reason.
- Native handle identity, volume identity, or required metadata cannot be queried.
- The test is skipped, times out, is inconclusive, or lacks its evidence artifact.
- The implementation uses an unsupported or unreviewed API contract.
- Any mandatory Windows target is unavailable.
- A test-only adapter bypasses the production acquisition method.

Infrastructure failure is not a product FAIL unless the forced security violation was actually demonstrated; it is still BLOCKED for qualification.

## 6. Evidence contract

Each run must preserve a machine-readable JSON record with at least:

- contract version and test identifier;
- repository, branch, exact commit SHA, and production implementation path/hash;
- runner OS/build, architecture, Python version;
- filesystem, volume GUID/serial and relevant file IDs;
- actor and victim process IDs and security identities;
- intended, parked, and target directory identities;
- barrier timestamps/sequence and actor progress;
- junction installation result and verification;
- production acquisition result, exception type, and structured reason;
- external lock existence, file identity, length and hash before/after;
- sentinel length and SHA-256 before/after;
- path-fallback instrumentation result;
- handle open/close accounting and child-process exit status;
- final PASS / FAIL / BLOCKED classification.

Preserve the fixture and raw stdout/stderr on every FAIL or BLOCKED run. Preserve the JSON and CI artifact on PASS as well. Artifact names must include the exact commit and runner target; do not overwrite prior run artifacts.

## 7. Cross-Windows focused matrix

The focused production race must run independently on:

- Windows Server 2022 (`windows-2022`);
- the repository's `windows-latest` runner.

Each job must test the same exact commit, Python version, fixture contract, and assertion set. Record the resolved Windows build rather than assuming `windows-latest` is a fixed OS release.

A PASS on one runner and missing/failed evidence on the other means the matrix is BLOCKED. API capability probes, share-mode experiments, traversal-boundary probes, and broad regression tests are supporting evidence only; they do not replace the production race test.

## 8. Preconditions before writing the probe

Do not implement the probe until all boxes below are evidenced:

- [ ] Identify the exact branch/commit containing the production lock-acquisition implementation to be qualified.
- [ ] Confirm that implementation is the intended production candidate, not an old Draft-only snapshot or test prototype.
- [ ] Locate the actual acquisition entry point and the exact validation-to-open boundary.
- [ ] Design a test-only barrier that preserves the real production method and cannot silently bypass it.
- [ ] Define independent path/handle-based inspection for the external lock leaf and sentinel.
- [ ] Define cleanup rules that never recurse through the junction.
- [ ] Confirm the two Windows runner targets and artifact retention configuration.
- [ ] Confirm that the focused probe does not edit production code, PR #63, or prior evidence artifacts.

If any precondition is unresolved, record the missing evidence and keep the probe BLOCKED. Do not substitute an implementation assumption.

## 9. Separate release gates

A focused HPR-02 PASS is necessary but insufficient for HPR-02 release authorization. The broader gate remains blocked pending:

- approved trusted-anchor and provisioning authority;
- authenticated and rollback-resistant provisioning record design;
- volume/filesystem allowlist and identity policy;
- owner/DACL and effective-access qualification;
- genuinely parent-relative component traversal with deterministic races at each boundary;
- reviewed Windows native API supportability and exact error semantics;
- lock-leaf identity, hard-link, reparse, link-count, and same-handle locking checks;
- handle ownership, exception, cancellation, and process-termination cleanup;
- compatibility with SQLite, updater journal, atomic publication, and backup workflows;
- independent native API/security review and exact-head CI evidence.

No production `foq6/process_lock.py` change, automatic updater recovery enablement, or release certification is authorized by this document.

## 10. Repository-state and candidate-target audit

This qualification branch was created from `main` commit `54528cc62e63746c294f1ddd9631a57ecf3d7aae`. At that exact main commit, the recursive repository tree did not contain the Windows `foq6/process_lock.py`, HPR-02 race test, or Windows Smoke Test workflow.

A follow-up branch/PR audit found the latest HPR-02 research lineage:

- PR #56: `qualification/hpr02-run359-anchor-gate`.
- PR #57: `qualification/hpr02-publication-handle-probe`.
- PR #58: `qualification/hpr02-trusted-volume-guid-probe`, based on PR #57.
- PR #58 head at audit: `qualification/hpr02-trusted-volume-guid-probe` (commit `dc5a68d66b35f550fb5c0af933373f1ef5d94b9a`).

The PR #58 tree contains `foq6/process_lock.py`, `tests/test_windows_hpr02_race.py`, and `.github/workflows/windows-smoke.yml`. Source inspection confirms that its `RuntimeProcessLock.acquire()` still uses mutable path-based `open(self.path, "a+b")`; the deterministic parent-junction test remains present. The latest recorded HPR-02 evidence in that lineage explicitly retains `FAIL_REDIRECTED_ACQUISITION`. PR #58 is Draft and is not merged into main.

The PR #58 branch is therefore a useful **historical vulnerable-baseline / research candidate**, not an established current-main production target. It is not safe to silently treat its source as the active production implementation. Its ancestry is substantially divergent from current main (compare reports 665 commits ahead and 2 behind), so a result from it must be labeled with its exact branch and commit.

PR #63 is the unrelated Linux FUSE callback-release-order work. It remains Draft and is not modified by this qualification branch.

### Target selection rule

Before a new independent production probe is authored, the owner must select one of these explicitly:

1. **Historical red-control only:** run a new independent test against the exact PR #58 head to confirm that the known vulnerable implementation is detected. This can validate the probe's ability to detect the historical failure, but cannot qualify current production.
2. **Current production candidate:** identify the Windows runtime branch/commit intended for integration into the current mainline, then port the independent probe to that exact source without changing the production method.

Do not conflate these outcomes. A red-control FAIL is an expected detection result, not a probe defect; a passing red-control would indicate that the test failed to detect the known vulnerability and must be investigated.

---

**Decision:** contract defined; probe implementation remains **BLOCKED pending explicit target selection (historical red-control versus current production candidate)**.


## 11. Historical red-control execution record (2026-12-22)

The owner-selected historical red-control was executed on PR #65 against the exact PR #58 vulnerable baseline commit `dc5a68d66b35f550fb5c0af933373f1ef5d94b9a`. The red-control test code and workflow invocation were on commit `34b6a66722de12cceab7142471c7320990eabd12`; GitHub Actions checked out merge commit `afd056374f159a5ea1b8bacc99ffb6d4cd35770b`.

Workflow Run #614 (Windows Smoke Test, run ID `51027799686`) produced these independent results:

| Runner | Job | Test outcome | Evidence artifact |
|---|---|---|---|
| `windows-latest` | HPR-02 independent red control | `RED_CONTROL_DETECTED_REDIRECT` | `hpr02-independent-red-control-windows-latest-51027799686` (artifact ID `17532653809`, SHA-256 `5f46a0f51514d1546effe30e2c953ba0868b412e3cc3478601d0c95cfd2aa459`) |
| `windows-2022` | HPR-02 independent red control | `RED_CONTROL_DETECTED_REDIRECT` | `hpr02-independent-red-control-windows-2022-51027799686` (artifact ID `17534175955`, SHA-256 `fb81efd6e579d6710f61e8cadfd7d293e3781e14c5209a8be63ca1a3a18c5ec1`) |

Both evidence JSON records confirm: actor installed and verified the parent junction; the visible `data` path resolved to the external target; the historical `RuntimeProcessLock.acquire()` returned successfully; an external `.foq6.runtime.lock` leaf existed before and after release; and the external sentinel SHA-256 was unchanged. The original directory identity matched the parked directory identity. The classification is **`RED_CONTROL_DETECTED_REDIRECT`**, meaning the probe detected the historical vulnerability. It is not an HPR-02 security PASS.

The Windows Smoke Test overall run remains failed because its pre-existing production qualification test `test_parent_junction_swap_before_path_open_fails_closed` also executed against this deliberately vulnerable historical baseline and correctly failed with: `RuntimeProcessLock acquired through the parent junction`. This is the expected negative baseline observation, not a reason to reclassify the red-control as failed. Quality Checks Run #787 (run ID `51027799784`) passed.

**Disposition:** historical red-control is validated on both Windows targets. Current-main production qualification remains **BLOCKED**: the tested source is PR #58's divergent Draft lineage, not current `main`; no fixed production candidate has been selected or qualified. Preserve both artifacts unchanged. Do not merge PR #65 or infer a security fix from these results.


## 12. Runtime-lock lineage audit (2026-12-22)

A follow-up ancestry and source audit was performed to determine whether an earlier Windows runtime-lock PR could be treated as the intended production candidate.

- PR #39, `fix/windows-single-instance-lock-v0.1`, is still Draft/open. Its head is `186cba970b4ae2626633d599a194d66cdd4513f0`; its base is `0f31892b20b1b0f68a8540a5122eb44797cae1ad`.
- PR #39's `foq6/process_lock.py` implements `RuntimeProcessLock.acquire()` using mutable path-based `open(self.path, "a+b")`. Its successful historical CI (Windows Smoke Test Run #65, run ID `50431259575`; Quality Checks Run #231, run ID `50431259566`) predates the independent HPR-02 red-control and does not establish resistance to parent-directory replacement.
- PR #58's branch is a direct descendant of PR #39's head: GitHub compare reports merge-base `186cba970b4ae2626633d599a194d66cdd4513f0`, `ahead_by=496`, and `behind_by=0`. PR #58 is also Draft/open and is not merged into `main`.
- On PR #58's descendant source, the independent red-control on PR #65 detected the redirected acquisition on both Windows runners (Run #614, run ID `51027799686`). This is consistent with the mutable path-open design inherited from PR #39; it does not imply that PR #39 itself was separately tested by Run #614.

**Disposition:** PR #39 is an ancestor implementation in the same research lineage, not a current-main production candidate and not a qualified HPR-02 fix. Its old green CI must not be used as security evidence for the parent-junction race. Current `main` remains at `54528cc62e63746c294f1ddd9631a57ecf3d7aae` and its recursive tree still has no `foq6/process_lock.py`. The owner must identify the exact implementation intended for integration before a production HPR-02 qualification can begin.

## 13. Runtime implementation stack audit (2026-12-22)

A repository-wide open-PR and branch audit was performed after the PR #39 / PR #58 ancestry check. The Windows lifecycle implementation is present only in a Draft stacked research sequence; none of the reviewed changes is an approved or merged current-main production candidate.

Relevant stack:

- PR #39 introduces `foq6/process_lock.py` and uses mutable pathname `open(self.path, "a+b")`.
- PRs #40–#43 add lease-release tests, updater lifecycle/journal contracts, and ACL qualification. They are stacked on PR #39 and do not replace its lock-leaf open primitive.
- PR #44 adds `require_runtime_lease(...)` and journal lease enforcement. Source inspection confirms its inherited `RuntimeProcessLock.acquire()` still opens the lock leaf by mutable pathname. This closes a journal API precondition gap, not HPR-02.
- PRs #45–#53 add lifecycle-race, NTFS, hostile-path, API-probe, and HPR-01/HPR-02 planning work. They are qualification/research branches, not a production remediation.
- PR #54 adds the deterministic HPR-02 race and extensive test-only prototypes. Its recorded production-path race remains redirected acquisition; it does not provide a qualified replacement for `RuntimeProcessLock.acquire()`.
- PRs #55–#58 add token, trusted-anchor, publication-handle, and Volume GUID probes. Their stated scope is test-only; PR #58 explicitly leaves production lock code unchanged and its red-control detects the vulnerable redirect.

All of these reviewed PRs are Draft/open. The branches are stacked and have different base commits; their CI results must be interpreted against the exact tested head/merge commit and must not be combined as if they were a single integrated production build.

**Candidate determination:** no reviewed PR in this stack qualifies as a fixed production candidate. PR #39 is the original lock implementation; PR #44 is an API-level lease enforcement addition that inherits the same vulnerable open; PR #54–#58 are qualification research. Current `main` remains unchanged and has no runtime lock implementation.

**Next permitted engineering step:** prepare a separately reviewed production-remediation proposal only after selecting and approving the target integration branch and resolving the open design gates: trusted-anchor enrollment (TA-01), complete handle-chain acquisition (HC-01), supported user-mode API contract, ancestor/leaf share-mode compatibility, and exact fail-closed/error/cleanup semantics. Do not copy a test prototype into production or use a pathname fallback. Until those decisions are made, HPR-02 production status remains **BLOCKED**; the historical vulnerable baseline remains **FAIL**.



## 14. TA-01 / HC-01 evidence crosswalk and share-mode audit (2026-12-22)

A focused review of the trusted-anchor, provisioning-record, ACL, native-API, and share-mode artifacts was completed. This section records evidence classification; it does not change the gates or authorize production implementation.

### TA-01 — trusted-anchor authentication

- The provisioning-record contract and candidate schema/parser establish only a strict structural format and test-only cross-field checks. The contract explicitly leaves issuer authority, verification-key custody, canonical authenticated bytes, key rotation/revocation, rollback resistance, freshness, and authorized migration/re-enrollment unresolved.
- The record's authentication state is explicitly `NOT_QUALIFIED`. A schema-valid record, checksum, volume GUID, serial, or file ID is not proof of provenance.
- The ACL plan's read-only inventory is diagnostic only: an obvious broad write-capable allow ACE may produce `BLOCKED`; absence of such an ACE remains `UNKNOWN`. Effective access for the intended runtime token, including group attributes, restricted SIDs, privileges, integrity level, deny ordering, and AccessCheck/Authz semantics, is not qualified.
- Therefore TA-01 remains **OPEN / NOT QUALIFIED**. No runtime enrollment consumer or automatic re-enrollment may be implemented on this evidence.

### HC-01 — handle-chain and leaf integrity

- Disposable Windows prototypes provide positive mechanism evidence for parent-relative traversal, per-component file identity checks, reparse rejection, and retained-handle resistance to tested rename attempts on the tested hosted NTFS fixtures.
- The share-mode test source contains six isolated tests: independent-process lock contention, SQLite WAL/rollback-journal compatibility, same-directory `os.replace` compatibility, SQLite backup/restore, OS lock release after holder termination, and lock-leaf replacement blocking while a handle omits delete sharing.
- In Windows Smoke Test #356 (run ID `50471671223`, exact head `1b0e3a6f831cbbea5c08e66933436d7f10660eb4)), the share-mode/SQLite step and the API-probe jobs completed successfully on both `windows-2022` and `windows-latest`. The overall workflow nevertheless failed at the separate production-path HPR-02 race, which detected redirected acquisition. The successful share-mode step is fixture compatibility evidence only; SQLite and `os.replace` still used path-based operations and do not qualify handle-relative production publication or journal I/O.
- The directory-chain no-delete-share policy and lock-leaf policy remain candidate policies, not frozen production masks. Full supported-deployment compatibility, every ancestor boundary, actual production call sites, and exact native API support remain open.
- Therefore HC-01 has **PARTIAL PROTOTYPE EVIDENCE / NOT PRODUCTION QUALIFIED**.

### Combined disposition and next decision boundary

| Gate | Current classification | Blocking evidence |
|---|---|---|
| TA-01 provenance/authentication | OPEN / NOT QUALIFIED | No approved issuer/enrollment/key lifecycle/anti-rollback protocol; effective ACL authorization UNKNOWN |
| HC-01 handle-chain | PARTIAL PROTOTYPE EVIDENCE | No approved starting anchor, complete production handle chain, supported API contract, or frozen share policy |
| HPR-02 production race | FAIL / BLOCKED | Historical production path still redirects; no fixed current-main candidate selected or qualified |

The next implementation-independent decision is to select and approve the provisioning authority/deployment model and the supported Windows/filesystem matrix. Only then can the record-authentication and effective-access designs be reviewed against a concrete trust boundary. In parallel, native API supportability and handle-relative publication must be resolved before a production implementation proposal is authored. Do not convert prototype results into PASS, add a path-based fallback, or modify `foq6/process_lock.py` in this phase.



## 15. Microsoft user-mode API documentation reconciliation (2026-12-22)

A fresh review of Microsoft Learn references refines the native API supportability finding. It does not promote the candidate to production-qualified.

### Documented pieces

- Microsoft Learn's `OBJECT_ATTRIBUTES` reference documents `RootDirectory` as a directory/object-directory handle and says `ObjectName` is interpreted relative to it when non-NULL. The same reference defines `OBJ_DONT_REPARSE`: reparses encountered while parsing the associated object name cause failure with `STATUS_REPARSE_POINT_ENCOUNTERED`.
- Microsoft's user-mode `NtCreateFile` reference independently documents directory-relative naming through `RootDirectory`, but its function-specific `Attributes` description says the value can be zero or `OBJ_CASE_INSENSITIVE`; it does not list `OBJ_DONT_REPARSE`.
- The Win32 `CreateFileW` reference documents `FILE_FLAG_OPEN_REPARSE_POINT` as opening the reparse point itself rather than following normal reparse processing. It does not provide a `RootDirectory`-relative open parameter equivalent to `NtCreateFile`.

### Supportability interpretation

The general structure reference documents the semantics of `OBJ_DONT_REPARSE`, and the function reference documents `RootDirectory`-relative opens. However, the user-mode function page's narrower `Attributes` wording does not expressly confirm the combined `NtCreateFile + RootDirectory + OBJ_DONT_REPARSE` contract. The reviewed Microsoft Q&A discussion identifies this exact documentation discrepancy and reports a successful test on a specific Windows 11/NTFS configuration; that is useful compatibility evidence, not a normative cross-version or cross-filesystem guarantee.

Accordingly, refine the earlier statement as follows: the general flag semantics and relative-root semantics are each documented, but their combined supported user-mode contract remains **NOT QUALIFIED**. Do not characterize the flag as wholly undocumented; do not infer universal behavior from a header definition or one platform test. The production design still requires either authoritative Microsoft clarification for the exact combination and supported OS/filesystem matrix, or a separately documented supported Win32 design that meets the same handle-relative and fail-closed invariants. `FILE_FLAG_OPEN_REPARSE_POINT` alone is not a substitute for rejecting intermediate reparses in a multi-component traversal.

### References reviewed

- Microsoft Learn, [OBJECT_ATTRIBUTES structure (ntdef.h)](https://learn.microsoft.com/en-us/windows/win32/api/ntdef/ns-ntdef-_object_attributes).
- Microsoft Learn, [NtCreateFile function (winternl.h)](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntcreatefile).
- Microsoft Learn, [CreateFileW function (fileapi.h)](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew).
- Microsoft Q&A, [Is OBJ_DONT_REPARSE supported in OBJECT_ATTRIBUTES for user-mode NtCreateFile?](https://learn.microsoft.com/en-us/answers/questions/6042974/does-ntcreatefile-support-obj-dont-reparse-with-ro) — community/moderator discussion, treated as non-normative evidence only.

This reconciliation changes no HPR-02 status: TA-01 remains OPEN; HC-01 remains PARTIAL PROTOTYPE EVIDENCE / NOT PRODUCTION QUALIFIED; production HPR-02 remains FAIL / BLOCKED.
