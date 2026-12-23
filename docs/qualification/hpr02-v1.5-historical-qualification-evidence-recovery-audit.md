# HPR-02 v1.5 — Historical Qualification Evidence Recovery & Integrity Audit

**Status:** Historical evidence recovered and inspected; no new qualification executed  
**Inspection date:** 2026-12-23  
**Repository:** `minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE`  
**Workflow:** `Linux FUSE qualification (test/lsi-fuse-callback-release-order-v0.1)`  
**Workflow ID:** `463569908`  
**Workflow definition ref:** `main` at `54528cc62e63746c294f1ddd9631a57ecf3d7aae`

## 1. Scope and preservation boundary

This audit recovers Runs #2–#5, downloads their existing GitHub Actions artifacts, checks the artifact ZIP SHA-256 against GitHub's recorded artifact digest, inspects the ZIP contents and nested evidence archives, and reads the corresponding workflow job logs.

No workflow was dispatched or rerun. No original GitHub artifact was modified, replaced, deleted, or expired. No test, probe, or qualification was executed during this audit. Downloaded copies were inspected in an isolated analysis workspace; no repository files other than this new audit document were changed.

The audit distinguishes:
- GitHub workflow/job conclusion;
- qualification runner result in the evidence manifest;
- inventory/manifest/journal integrity result;
- semantic scope and limitations of the probe.

These are separate result layers and must not be collapsed into one PASS/FAIL label.

## 2. Run index

All four runs were completed on the same workflow-definition commit on `main`, but they checked out different source refs/commits for the qualification probe.

| Run | Run ID | Workflow conclusion | Probe source ref | Checked-out probe SHA | Artifact ID |
|---|---:|---|---|---|---:|
| #2 | `51010739227` | SUCCESS | `test/integrated-updater-crash-matrix-v0.1` | `6b1240edda509df730e1f25e0a7d80f8ace630e4` | `17527621531` |
| #3 | `51014622398` | SUCCESS | `test/lsi-fuse-phase-instrumentation-v0.1` | `072736dd4de10f853384ec0328e90a21f93ad67c` | `17528409567` |
| #4 | `51019696662` | SUCCESS | `test/lsi-fuse-callback-release-order-v0.1` | `5f9d778bae650643379619a98390c013cf375336` | `17530028932` |
| #5 | `51023168753` | SUCCESS | `test/lsi-fuse-callback-release-order-v0.1` | `81503b6cc9989375cbab374acf3a104868c1f5d8` | `17531542241` |

The workflow run head SHA for all four is `54528cc62e63746c294f1ddd9631a57ecf3d7aae`. The source-ref SHA above is the separate commit checked out by the job for the probe source. This distinction matters: the workflow definition was held constant while the probe implementation evolved.

## 3. Artifact identity and integrity

GitHub's artifact metadata and upload logs agree with the locally computed SHA-256 of each downloaded ZIP.

| Run | ZIP bytes | GitHub / computed ZIP SHA-256 | Nested TAR.GZ SHA-256 | Expired at inspection? |
|---|---:|---|---|---|
| #2 | 4,924 | `76907c5de73bbb763fff51e404e6fa801b00b5ad88598f2a7d3246dc64c1410b` | `0faefc2ace77c4c358754180781b4f80d748e62e802644cbbd4192dd079f6ccb` | No |
| #3 | 6,435 | `f344e0c67175fab0cbd15426c161441cbcf36aa96c38f582cad170d7da23da19` | `2dbc185072e0284854555f89d668cc914e9eb38cf12aeb8f3090ff326542f035` | No |
| #4 | 5,167 | `df72ac7debe8b4e04fe752b9def93cd89660f4de305cf2c2eb77b67dd0fb83b7` | `24704343ae89eac603bc13341e99985deafc57213297e78d790d60967e09692a` | No |
| #5 | 5,154 | `200424cd9c87213663aeae0c9d699fbb465c4c978dacf910a59a4d6e67409d57` | `e2ef2f849ca676ece3981df1a18c905dbbafcbf564db95674169d0c7014d26d9` | No |

Each ZIP contains exactly two entries:
1. `foq6-lsi-fuse-inventory.json`
2. `foq6-lsi-fuse-evidence.tar.gz`

All four inventory JSON files report:
- `mode = READ_ONLY`
- `mutations_performed = false`
- `manifest_created_or_replaced = false`
- `overall = INVENTORY_INTEGRITY_OK`
- `file_count = 20`
- `journal.status = JOURNAL_COMPLETE`, with 18 journal events, no incomplete trials, malformed lines, orphan finished trials, or missing referenced files
- `manifest.status = MANIFEST_VALID`, with 19 declared files and no invalid entries, mismatches, missing files, or unexpected files
- `issues = []`

These are artifact self-inventory claims corroborated by successful parsing and the outer ZIP digest check. They establish package/file consistency, not semantic correctness of the probe or the truth of every assertion inside it.

## 4. Per-run semantic results

### 4.1 Run #2 — blocked by read-only filesystem errors

- Workflow run: `51010739227`; job: `157486111179`.
- Source ref: `test/integrated-updater-crash-matrix-v0.1`; checked-out SHA: `6b1240edda509df730e1f25e0a7d80f8ace630e4`.
- Manifest: `overall = BLOCKED`; `passed_trials = 0 / 9`.
- All nine LSI-01/LSI-02 trials report `grade = BLOCKED` and `OSError(30, 'Read-only file system')`.
- The FUSE request was observed and its request PID matched the child PID, but evidence for child completion and callback release was not established for these trials.
- The artifact inventory and journal are internally valid, but the qualification result is BLOCKED.

**Interpretation:** the green GitHub job means the workflow completed its evidence-preservation/upload path. It does not mean the probe passed. The evidence manifest is authoritative for the probe outcome and says BLOCKED.

### 4.2 Run #3 — blocked by controller-release timeout and cleanup failure

- Workflow run: `51014622398`; job: `157499179386`.
- Source ref: `test/lsi-fuse-phase-instrumentation-v0.1`; checked-out SHA: `072736dd4de10f853384ec0328e90a21f93ad67c`.
- Manifest: `overall = BLOCKED`; `passed_trials = 0 / 9`.
- All nine records are BLOCKED and fail correlation checks.
- The first captured trial records `failure_phase = before_child_communicate` and `fuse_callback_phase_at_failure = controller_release_timeout`.
- Its traceback shows the child `communicate(timeout=30.0)` timing out while the syscall remained blocked. During exception unwinding, `TemporaryDirectory.__exit__` attempted cleanup and encountered `OSError: [Errno 30] Read-only file system` on the still-mounted FUSE mountpoint.
- Equivalent blocked outcomes are recorded across the fsync and both rename destination cases.

**Interpretation:** the primary failure path is a child/controller wait that did not complete within the probe timeout; the read-only filesystem exception appears in the cleanup path while unwinding. The evidence does not establish a successful callback-release/child-termination sequence.

### 4.3 Run #4 — probe reaches CALL-IN-FLIGHT, but runner correlation gate rejects all trials

- Workflow run: `51019696662`; job: `157516325157`.
- Source ref: `test/lsi-fuse-callback-release-order-v0.1`; checked-out SHA: `5f9d778bae650643379619a98390c013cf375336`.
- Each of the nine probe output files reports `grade = CALL-IN-FLIGHT`, and the child is terminated with return code `-9` after callback reply.
- The runner manifest nevertheless reports `overall = BLOCKED`, `passed_trials = 0 / 9`, and `correlation_checks_passed = false` for every record.

**Root cause confirmed by source/evidence comparison:** the Run #4 runner's correlation checker expected the older keys `child_terminated_before_fsync_reply` and `child_terminated_before_rename_reply`. The probe evidence actually emitted `kill_sent_while_fsync_held` / `kill_sent_while_rename_held`, `fuse_callback_phase`, and `child_terminated_after_fsync_reply` / `child_terminated_after_rename_reply`. Thus the checker rejected otherwise matching CALL-IN-FLIGHT evidence because its expected field vocabulary no longer matched the probe output.

This is a validation/contract mismatch, not evidence that Run #4 passed. Its manifest remains BLOCKED.

### 4.4 Run #5 — all nine trials pass the corrected correlation gate

- Workflow run: `51023168753`; job: `157528073639`.
- Source ref: `test/lsi-fuse-callback-release-order-v0.1`; checked-out SHA: `81503b6cc9989375cbab374acf3a104868c1f5d8`.
- Manifest: `overall = PASS`; `passed_trials = 9 / 9`.
- LSI-01 fsync: 3/3 PASS.
- LSI-02 rename with destination absent: 3/3 PASS.
- LSI-02 rename with destination already present: 3/3 PASS.
- All nine records have `correlation_checks_passed = true`, exit code 0, and runner result PASS.
- Evidence confirms the held FUSE request, request PID/child PID match, SIGKILL sent while request held, callback reply observed, child terminated with return code `-9`, and successful unmount.

**Interpretation:** Run #5 closes the specific runner/probe correlation mismatch exposed by Run #4 for this tested source revision and hosted Ubuntu environment.

## 5. Run #4 → Run #5 source correction

GitHub compare between:
- Run #4 source SHA: `5f9d778bae650643379619a98390c013cf375336`
- Run #5 source SHA: `81503b6cc9989375cbab374acf3a104868c1f5d8`

shows three commits:
- `26deafd03dc6ffd2b868b55d618c8db3ba13c161` — Fix FUSE trial correlation to match callback-release evidence.
- `de24c5df8f7578925f52d0270a838043a2470e32` — Align FUSE correlation fixtures with callback-release evidence.
- `81503b6cc9989375cbab374acf3a104868c1f5d8` — Keep SIGKILL exit-code check portable in Windows contract tests.

The relevant change in `tools/qualification/linux_fuse_inflight_qualification.py` replaced the stale “terminated before callback reply” expectations with checks for:
- `kill_sent_while_fsync_held` or `kill_sent_while_rename_held`;
- the exact callback phase (`callback_reply_returned` or `callback_reply_raised_EINTR`);
- `child_terminated_after_fsync_reply` or `child_terminated_after_rename_reply`;
- exact child return code `-9`;
- the existing request/child PID correlation.

The corresponding source fixtures in `tests/test_low_level_probe_sources.py` were aligned. This source diff explains the Run #4 → Run #5 change from nine rejected trials to nine accepted trials without claiming that the earlier Run #4 artifact itself passed.

## 6. What Run #5 does and does not prove

Run #5 provides positive evidence for a bounded, synthetic, hosted-Linux **CALL-IN-FLIGHT** scenario:
- an fsync request can be held in a FUSE callback while the child process is killed, then the callback reply is released;
- rename requests for both destination states can be held while the child process is killed, then the callback returns EINTR without mutating the synthetic FUSE namespace;
- request PID correlation, callback phase, child termination, and unmount checks passed for three trials per case.

The artifacts explicitly state these limitations:
1. CALL-IN-FLIGHT only; not a kernel-internal instruction interruption.
2. FUSE daemon namespace state is fixture state, not post-kernel metadata state.
3. No power-loss durability or production recovery is tested.
4. A passing runner result does not qualify HPR-02.

Therefore Run #5 does **not** prove:
- host crash, kernel crash, sudden power-loss, or storage-device durability;
- post-kernel on-disk metadata state or production recovery behavior;
- correctness across other Linux kernels, filesystems, FUSE versions, hardware, or user-machine environments;
- independent Action Observation or operation-journal completeness;
- preservation and cleanup invariants for FOQ-6 installation/uninstallation;
- HPR-02 finalization or lifecycle closure.

## 7. Consolidated evidence matrix

| Run | Inventory integrity | Probe trials | Runner correlation | Qualification conclusion |
|---|---|---:|---|---|
| #2 | PASS (self-inventory) | 0/9 | Failed / incomplete | BLOCKED |
| #3 | PASS (self-inventory) | 0/9 | Failed | BLOCKED |
| #4 | PASS (self-inventory) | 0/9 | Failed due stale field contract | BLOCKED |
| #5 | PASS (self-inventory) | 9/9 | Passed | PASS for bounded CALL-IN-FLIGHT scope only |

A workflow/job conclusion of SUCCESS occurred for all four runs because the evidence-collection/upload path completed. It must not be substituted for the per-run probe manifest result. This distinction is demonstrated directly by Runs #2–#4, where the workflow conclusion is SUCCESS while the manifest is BLOCKED.

## 8. ODR impact

| Decision | What this recovery adds | What remains unresolved |
|---|---|---|
| ODR-02 — durability tiers | Repeatable, integrity-checked evidence for a narrow Linux FUSE callback in-flight scenario; Run #5 is 9/9 PASS | No host/power-loss durability, production storage backend, recovery test, or cross-platform filesystem guarantee |
| ODR-03 — Action Observation / journal | Each artifact contains an append-only trial-events journal with 18 events and internally consistent inventory | This is a runner-local trial journal; it does not prove an independent authoritative journal for every FOQ-6 filesystem mutation, nor independent trust/completeness |
| ODR-04 — canonical JSON | No material closure evidence | RFC 8785/JCS conformance and pinned implementation remain unproven |
| ODR-07 — post-finalization telemetry | No material closure evidence | Remains dependent on unresolved lifecycle decisions and evidence closure |

## 9. Decision

**Historical recovery status: COMPLETE for Runs #2–#5.** All four artifacts were retrieved and inspected; the ZIP digests match GitHub's recorded digests; nested evidence, manifest and trial records were parsed.

**HPR-02 status remains FAIL / BLOCKED.**

- Run #2: BLOCKED.
- Run #3: BLOCKED.
- Run #4: BLOCKED (correlation contract mismatch).
- Run #5: PASS for nine bounded CALL-IN-FLIGHT trials only.
- ODR-02: OPEN; evidence improved but durability tier not closed.
- ODR-03: OPEN; local trial journal is not an independent HPR-02 operation journal.
- ODR-04: OPEN.
- Dependency graph: NOT CERTIFIED.
- Normative contract: NOT FROZEN.
- Implementation authorization: NOT GRANTED.

This PR adds one documentation file only. No tests, probes, workflows, dependencies, schemas, runtime code, fixtures, filesystem operations, cleanup, or user-machine changes were performed.
