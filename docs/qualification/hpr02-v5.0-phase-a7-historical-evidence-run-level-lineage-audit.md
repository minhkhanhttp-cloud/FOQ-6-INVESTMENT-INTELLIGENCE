# HPR-02 v5.0 Phase A.7 — Historical Evidence & Run-Level Claim-to-Source Lineage Audit

- Document ID: HPR02-V5-PHA7-001
- Version: 0.1.0-draft
- Status: PROPOSED / BOUNDED HISTORICAL LINEAGE AUDIT
- Snapshot date: 2026-12-23
- Parent audit: HPR02-V5-PHA-001 through PHA6 (PR #113)
- Audit mode: Read-only review of exact PR-head historical audit artifacts and repository metadata
- Repository base snapshot carried by historical records: `54528cc62e63746c294f1ddd9631a57ecf3d7aae`

## 1. Purpose and boundary

This audit traces material historical HPR-02 claims to the run IDs, workflow revision, checked-out source commits, artifact IDs, digest records and scope statements reported in the historical evidence-recovery audit. It distinguishes source-reported historical retrieval from fresh independent retrieval in this phase.

**Important scope qualification:** the present Phase A.7 inspection reviewed the exact historical audit documents on PR #88–#92 and related proposal records. It did not freshly download the historical GitHub Actions artifacts, rerun any workflow, execute tests, verify signatures, or independently reproduce the historical parsing. The primary artifact retrieval and digest comparison described below are claims recorded by the PR #88 audit, not new retrieval operations performed by this Phase A.7 pass.

No workflow was dispatched or rerun. No test, probe, validator, graph algorithm or qualification was executed. No evidence object was modified, replaced, deleted or reinterpreted. No schema, validator, runtime, workflow, fixture, permission, gate state or production configuration was changed. No approval, implementation authorization or qualification decision is made.

The inventory is bounded to the inspected records. Unavailable, expired, inaccessible or unverified source objects remain UNMAPPED / NOT VERIFIED; narrative summaries must not be used to reconstruct missing primary bytes.

## 2. Source set and lineage boundaries

| Source | Exact artifact | What it contributes | Audit treatment |
|---|---|---|---|
| PR #67 | `HPR02_SCHEMA_V0.1_IMPLEMENTATION_GAP_ASSESSMENT.md` | Schema-only T0, cross-record and parser/checksum test claims | Historical implementation/test report; not rerun here |
| PR #67 | Implementation branch head `a141e0643a67c76a8456101be2b4d1d6266ca073` | Exact PR branch snapshot for the implementation-bearing proposal | PR remains Open/Draft; head SHA is not a test-run SHA unless a run record binds it |
| PR #88 | `hpr02-v1.5-historical-qualification-evidence-recovery-audit.md` | Run #2–#5 index, artifact IDs, digests and reported semantic outcomes | Primary documentary source for the historical run lineage |
| PR #89 | `hpr02-v1.6-evidence-to-requirement-traceability-audit.md` | Evidence classes E1–E5 and scenario-to-run mapping | Cross-check of claim boundaries |
| PR #91 | `hpr02-v1.8-evidence-authenticity-chain-of-custody-audit.md` | Producer, transfer, retention and custody gaps | Authenticity/custody assessment |
| PR #92 | `hpr02-v1.9-reviewer-verification-independence-audit.md` | Reviewer reproducibility and independent-observation limits | Independence assessment |
| PR #100 | `hpr02-v2.7-qualification-claim-boundary-residual-risk-register.md` | Permissible claim language and residual risks | Claim-strength guardrail |

All cited PRs were observed as proposal branches, not an approved canonical normative baseline. PR #67 is implementation-bearing but remains Open/Draft and unmerged. Its implementation content must not be treated as authorized production behavior.

## 3. Historical workflow and run lineage

PR #88 reports the workflow definition as:

- Workflow: `Linux FUSE qualification (test/lsi-fuse-callback-release-order-v0.1)`
- Workflow ID: `463569908`
- Workflow definition ref: `main`
- Workflow definition commit: `54528cc62e63746c294f1ddd9631a57ecf3d7aae`
- Workflow head SHA for Runs #2–#5: the same commit above.
- Probe source refs and checked-out SHAs differ by run, as shown below.

| Run | Workflow run ID | Job ID | Probe source ref | Checked-out probe SHA | Artifact ID | Workflow conclusion | Probe conclusion |
|---|---:|---:|---|---|---:|---|---|
| #2 | 51010739227 | 157486111179 | `test/integrated-updater-crash-matrix-v0.1` | `6b1240edda509df730e1f25e0a7d80f8ace630e4` | 17527621531 | SUCCESS | BLOCKED, 0/9 |
| #3 | 51014622398 | 157499179386 | `test/lsi-fuse-phase-instrumentation-v0.1` | `072736dd4de10f853384ec0328e90a21f93ad67c` | 17528409567 | SUCCESS | BLOCKED, 0/9 |
| #4 | 51019696662 | 157515130783 | `test/lsi-fuse-callback-release-order-v0.1` | `5f9d778bae650643379619a98390c013cf375336` | 17530028932 | SUCCESS | BLOCKED, 0/9 |
| #5 | 51023168753 | 157526080734 | `test/lsi-fuse-callback-release-order-v0.1` | `81503b6cc9989375cbab374acf3a104868c1f5d8` | 17531542241 | SUCCESS | PASS, 9/9 bounded trials |

The workflow definition SHA is not the same thing as the probe source SHA. A workflow run may execute a fixed workflow definition while checking out a different probe implementation. Any claim that omits this distinction is inadequately bound to its source.

The PR #88 report records the run/job IDs above. This Phase A.7 pass has not independently queried each run or job record from the platform; these identifiers are documentary lineage references.

## 4. Artifact identity and integrity claims

PR #88 reports that the four ZIP artifacts were downloaded, their ZIP SHA-256 values compared with GitHub's recorded artifact digests, and nested TAR.GZ evidence parsed.

| Run | Reported ZIP size | Reported ZIP SHA-256 | Reported nested TAR.GZ SHA-256 | Artifact ID | PR #88 expiry status |
|---|---:|---|---|---:|---|
| #2 | 4,924 bytes | `76907c5de73bbb763fff51e404e6fa801b00b5ad88598f2a7d3246dc64c1410b` | `0faefc2ace77c4c358754180781b4f80d748e62e802644cbbd4192dd079f6ccb` | 17527621531 | Not expired at that inspection |
| #3 | 6,435 bytes | `f344e0c67175fab0cbd15426c161441cbcf36aa96c38f582cad170d7da23da19` | `2dbc185072e0284854555f89d668cc914e9eb38cf12aeb8f3090ff326542f035` | 17528409567 | Not expired at that inspection |
| #4 | 5,167 bytes | `df72ac7debe8b4e04fe752b9def93cd89660f4de305cf2c2eb77b67dd0fb83b7` | `24704343ae89eac603bc13341e99985deafc57213297e78d790d60967e09692a` | 17530028932 | Not expired at that inspection |
| #5 | 5,154 bytes | `200424cd9c87213663aeae0c9d699fbb465c4c978dacf910a59a4d6e67409d57` | `e2ef2f849ca676ece3981df1a18c905dbbafcbf564db95674169d0c7014d26d9` | 17531542241 | Not expired at that inspection |

PR #88 reports each ZIP contains two entries:
1. `foq6-lsi-fuse-inventory.json`
2. `foq6-lsi-fuse-evidence.tar.gz`

It further reports that the inventory JSON records READ_ONLY mode, no mutations, 20 inventory files, 18 journal events, 19 declared manifest files, and no inventory/manifest issues.

**Interpretation boundary:** the reported ZIP digest comparison supports byte identity of the retrieved ZIP against the platform-reported digest at the time and under the retrieval path described by PR #88. The inventory and journal checks are self-inventory/self-reported package checks. They do not independently prove producer identity, semantic truth, complete capture of all relevant actions, pre-inventory tamper resistance, or durable archival. The historical “not expired” status is time-bound and does not establish present availability.

## 5. Run-level claim reconstruction

### 5.1 Run #2

- PR #88 reports all nine LSI-01/LSI-02 trials BLOCKED by read-only filesystem errors.
- The FUSE request and request/child PID correlation were reported, but child completion and callback release were not established.
- The workflow job concluded SUCCESS because the evidence-preservation/upload path completed.
- Correct classification: workflow SUCCESS; probe BLOCKED; no qualification PASS.

### 5.2 Run #3

- PR #88 reports a controller-release timeout, followed by a cleanup-path read-only filesystem exception.
- All nine trials were BLOCKED.
- Correct classification: workflow SUCCESS; probe BLOCKED; child/controller release sequence not established.

### 5.3 Run #4

- PR #88 reports that probe output reached CALL-IN-FLIGHT, but the runner correlation checker expected stale field names.
- The probe emitted `kill_sent_while_fsync_held` / `kill_sent_while_rename_held`, `fuse_callback_phase`, and `child_terminated_after_fsync_reply` / `child_terminated_after_rename_reply`.
- The checker expected older `child_terminated_before_...` names, so all nine correlation trials were rejected.
- Correct classification: workflow SUCCESS; probe manifest BLOCKED; correlation contract mismatch; not a PASS.

### 5.4 Run #5

- PR #88 reports the corrected correlation vocabulary and nine accepted trials: three fsync, three rename with destination absent, and three rename with destination present.
- The reported scope is a synthetic hosted-Linux FUSE CALL-IN-FLIGHT sequence.
- The report states request PID correlation, callback phase, child termination after reply and unmount checks passed for the nine trials.
- Correct classification: workflow SUCCESS; runner/probe correlation PASS for the bounded test; not HPR-02 qualification.

The Run #4 → Run #5 correction is a narrow source/runner compatibility correction. It does not retroactively turn Run #4 into PASS and does not demonstrate unrelated preservation, cleanup, durability, or installation/uninstallation guarantees.

## 6. Separate evidence stream: PR #67 schema T0

PR #67 reports:
- six core JSON Schema records plus one supplementary checksum-manifest schema;
- 49/49 structural T0 vectors passed on the previously tested implementation commit;
- 19 parser/JCS tests, 21 checksum-manifest tests and 21 cross-record tests passed in the latest reported suites;
- the cross-record validator operates on in-memory synthetic records and does not read files or perform filesystem operations;
- the current synthetic evidence bundle remains BLOCKED because required evidence references/inventory are unresolved and the final record reports evidence validation false.

PR #67's inspected PR head is `a141e0643a67c76a8456101be2b4d1d6266ca073`. Its PR metadata reports 92 commits, 33 changed files, Open/Draft and unmerged. The PR #67 document says the 49/49 T0 result belongs to the previously tested implementation commit; this audit does not infer that the PR head SHA above is necessarily that exact test-run SHA. The precise run-to-commit binding must be obtained from the original workflow run record before making an exact-HEAD claim.

**No cross-credit:** PR #67 schema T0 vectors and Runs #2–#5 Linux FUSE callback trials are different test streams, different code paths, different acceptance criteria and different evidence packages. Their results must not be added together or used as substitutes for one another. Neither stream proves the complete HPR-02 obligation population or overall qualification.

## 7. Claim-to-evidence strength matrix

| Claim ID | Claim | Strongest documentary evidence | Permitted classification | Not established |
|---|---|---|---|---|
| RL-01 | Workflow jobs for Runs #2–#5 completed successfully | Run/job metadata reported by PR #88 | PLATFORM-ATTESTED / historical report | Probe PASS or qualification |
| RL-02 | Run #2 had nine blocked trials | Artifact manifest/trial records reported by PR #88 | BOUNDED-REPORTED | Successful callback-release sequence |
| RL-03 | Run #3 had nine blocked trials after timeout/cleanup failure | Artifact manifest/log records reported by PR #88 | BOUNDED-REPORTED | Successful controller-release sequence |
| RL-04 | Run #4 produced CALL-IN-FLIGHT outputs but failed correlation | Probe fields and runner predicate comparison reported by PR #88 | BOUNDED-REPORTED / source-correlated | Accepted correlation PASS |
| RL-05 | Run #5 passed nine corrected correlation trials | Manifest, trial records and runner source analysis reported by PR #88 | BOUNDED-REPORTED within synthetic hosted-Linux FUSE scope | Independent semantic witness, durability, production recovery |
| RL-06 | ZIP bytes matched GitHub-reported digests at historical retrieval | Four digest comparisons reported by PR #88 | BYTE-INTEGRITY-VERIFIED as historically reported | Authenticity, completeness, semantic truth, present availability |
| RL-07 | Artifact package inventory was internally consistent | Inventory/manifest/journal checks reported by PR #88 | BOUNDED-REPORTED / self-inventory | Independent completeness oracle or capture-time immutability |
| RL-08 | Schema T0 had 49/49 vectors pass | PR #67 implementation gap assessment | BOUNDED-REPORTED / test claim | Exact-HEAD binding until run metadata is recovered; filesystem or qualification behavior |
| RL-09 | Parser/JCS, checksum and cross-record suites passed | PR #67 report | BOUNDED-REPORTED / test claim | Independent rerun or production qualification |
| RL-10 | Independent external observation E5 exists for Runs #2–#5 | PR #89, #91 and #92 report none identified | NOT ESTABLISHED | Independent semantic corroboration |
| RL-11 | End-to-end authenticity and custody are established | PR #91 says not established | NOT ESTABLISHED | Authenticated producer, signed payload, continuous custody receipts, durable archive |
| RL-12 | Independent reviewer verification is complete | PR #92 says not established | NOT ESTABLISHED | Independent reviewer identity, trust boundary, reproducible package and disposition |
| RL-13 | HPR-02 overall qualification passed | PR #88–#92 and #100 explicitly retain FAIL/BLOCKED | UNSUPPORTED / BLOCKED | Normative baseline, full evidence, independent verification and authorized closure |

## 8. Provenance, custody, retention and independence gaps

PR #91 identifies these chain-of-custody stages as not established or only partially supported:

1. Source selection and approval: exact source SHAs are identified, but prior approval binding is not established.
2. Run authorization and identity: run IDs and workflow metadata exist, but a tamper-evident authorization binding operator, purpose, source, inputs and policy is not established.
3. Capture-time evidence: probe output and local JSONL journal are reported, but trusted producer identity and capture-time immutability are not established.
4. Manifest construction: runner-generated SHA-256 inventory exists, but normative canonicalization, authenticated completeness and domain binding are not established.
5. Signing/attestation: no signature or attestation was identified in the reviewed paths.
6. Transfer/upload: platform digest comparison provides partial byte-integrity evidence, not a complete custody receipt chain.
7. Storage/retention: PR #91 reports 30-day workflow artifact retention; durable, access-controlled, independently recoverable archival is not established.
8. Retrieval/verification: historical ZIP digest checks are reported, but producer identity, signature, custody continuity and completeness are not established.
9. Review/decision: audit documents exist, but an independent decision record linked to immutable evidence digests is not established.

PR #92 separately concludes:
- reviewer personnel independence: NOT ESTABLISHED;
- source revision identification: PARTIAL;
- data/byte reviewability: PARTIAL;
- independent tooling and trust domain: PARTIAL / NOT ESTABLISHED;
- independent semantic observation: NOT ESTABLISHED;
- reviewer disposition: NOT ESTABLISHED;
- reproducible reviewer package: NOT IDENTIFIED.

A second run by the same producer, another process in the same trust domain, or a signed self-report does not automatically create an independent witness.

## 9. Run-to-requirement and ODR boundary

PR #89 maps Runs #2–#5 to the narrow LSI-01/LSI-02 scenarios only. It explicitly excludes inference to:
- complete HPR-02 obligation coverage;
- arbitrary FOQ-6 data/configuration preservation;
- an authoritative independent operation journal;
- RFC 8785/JCS conformance from generic sorted-key JSON;
- canonical scope digest semantics;
- finalization/post-finalization telemetry policy;
- decision supersession;
- production fixture preservation;
- host/kernel crash, power loss, storage-device durability or production recovery.

ODR-01 through ODR-09 remain OPEN in the reviewed traceability record. The narrow FUSE results may inform bounded discussion of the tested callback behavior, but they do not close the normative decisions.

## 10. Unresolved source and exactness items

| Item | Current status | Safe handling |
|---|---|---|
| Fresh retrieval of Runs #2–#5 artifacts in this Phase A.7 pass | NOT PERFORMED | Treat hashes and parsed contents as PR #88 historical report, not newly verified |
| Current availability/retention of artifact IDs | NOT VERIFIED | Do not assume historical “not expired” still holds |
| Exact workflow run record for PR #67's 49/49 T0 | NOT RECOVERED in this pass | Do not bind 49/49 to PR #67 head SHA without run metadata |
| Exact commit for the 19/21/21 suites | PARTIAL in PR #67 report | Require exact workflow/run/test commit binding for stronger claim |
| Signed producer identity or attestation | NOT IDENTIFIED by PR #91 | No authenticity claim |
| Independent external witness E5 | NOT IDENTIFIED | No independent semantic verification claim |
| Durable archival and full custody receipts | NOT ESTABLISHED | No durability/retention claim |
| v4.0–v4.9 original artifacts | UNMAPPED / NOT VERIFIED | Do not reconstruct from conversation summaries |
| Complete HPR-02 obligation population | NOT ESTABLISHED | No overall coverage percentage or zero-obligation inference |

## 11. Phase A.7 findings

- **A7-F01 — Workflow status conflation risk (CRITICAL):** Runs #2–#5 all report workflow SUCCESS, while probe outcomes differ. Workflow completion must never be substituted for probe PASS.
- **A7-F02 — Source revision binding must be explicit (HIGH):** workflow definition SHA and checked-out probe SHA differ; run claims require both.
- **A7-F03 — Run #4 is not a PASS (HIGH):** stale runner field expectations rejected all nine correlation checks; Run #5 correction does not rewrite Run #4.
- **A7-F04 — Run #5 claim is narrow (CRITICAL):** 9/9 supports only the declared synthetic hosted-Linux FUSE CALL-IN-FLIGHT behavior.
- **A7-F05 — PR #67 test stream is separate (CRITICAL):** schema T0 and FUSE trials cannot be combined or cross-credited.
- **A7-F06 — Historical digest claims are not full custody (CRITICAL):** byte integrity does not establish authenticity, completeness, provenance, semantic truth or durability.
- **A7-F07 — No independent observer/reviewer established (CRITICAL):** E5 and independent semantic review remain NOT ESTABLISHED.
- **A7-F08 — Run-level evidence does not establish obligation completeness (CRITICAL):** no frozen authoritative HPR-02 denominator is bound to these runs.
- **A7-F09 — Historical artifact availability is time-dependent (MEDIUM):** retention status at the PR #88 inspection is not proof of present availability.
- **A7-F10 — v4.x historical source gap remains (HIGH):** no original v4.0–v4.9 artifact was recovered by this phase.

## 12. Phase A.7 disposition

| Subject | Result |
|---|---|
| Runs #2–#5 documentary lineage | RECOVERED IN PR #88 REPORT; NOT FRESHLY RE-DOWNLOADED IN A.7 |
| Run #2 | BLOCKED, 0/9 |
| Run #3 | BLOCKED, 0/9 |
| Run #4 | BLOCKED, 0/9 due correlation mismatch |
| Run #5 | BOUNDED 9/9 PASS only |
| PR #67 schema T0 | 49/49 PASS REPORTED; exact run/commit binding not independently recovered in A.7 |
| Artifact byte integrity | HISTORICALLY REPORTED; not fresh verification |
| Authenticity / end-to-end custody | NOT ESTABLISHED |
| Independent E5 observation | NOT ESTABLISHED |
| Independent reviewer verification | NOT ESTABLISHED |
| Complete HPR-02 obligation inventory | NOT ESTABLISHED |
| ODR-01..09 | OPEN |
| NDP-01..08 | UNAPPROVED |
| QG-00..QG-12 | BLOCKED |
| Canonical normative baseline | NOT ESTABLISHED |
| HPR-02 | FAIL / BLOCKED — unchanged |
| Implementation authorization | NOT GRANTED |
| Production qualification | UNCHANGED |
| Tests, probes, artifact retrieval, qualification | NOT RUN / NOT PERFORMED in this phase |

## 13. Recommended next phase

Proceed to **Phase A.8 — Historical Source Completeness & Evidence Availability Reconciliation**.

A.8 should be a read-only inventory of whether each primary source object needed to independently reproduce the documentary claims is currently accessible and identifiable, including:
- exact workflow run/job metadata and workflow definition revision;
- exact checked-out probe source commits;
- original artifact IDs, current availability and retention/expiry state;
- exact artifact byte digests and retrieval metadata, if accessible;
- exact PR #67 T0 workflow run, commit and test suite records;
- primary source references for any claimed run-level evidence;
- original v4.0–v4.9 documents, if they exist outside the inspected PR history.

If the primary bytes or platform records are unavailable, record the item as UNAVAILABLE / NOT VERIFIED with its last known documentary reference. Do not reconstruct artifacts, rerun tests, regenerate historical evidence, or claim historical recovery is complete beyond the exact bounded scope already documented.

No artifact download, test, probe, external evidence collection, schema/validator change, gate transition, approval, merge, implementation or qualification is authorized by this recommendation.

---

**Conclusion:** the historical documents provide a useful run-level lineage for Runs #2–#5 and a bounded account of PR #67's schema test claims. They do not establish independent authenticity, complete custody, independent observation, a complete HPR-02 obligation denominator or overall qualification. The strongest defensible positive result remains Run #5's reported 9/9 synthetic hosted-Linux FUSE CALL-IN-FLIGHT trials. HPR-02 remains **FAIL / BLOCKED**.
