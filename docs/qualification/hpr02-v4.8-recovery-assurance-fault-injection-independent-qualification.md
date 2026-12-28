# HPR-02 v4.8 — Recovery Assurance, Fault Injection & Independent Resilience Qualification

**DOCUMENT-ONLY RECONSTRUCTION — DRAFT**

- Implementation authorization: **NOT GRANTED**
- Fault-injection execution: **NOT VERIFIED**
- Independent qualification: **NOT VERIFIED**
- Production qualification: **UNCHANGED**
- Closure activation: **NO AUTOMATIC REACTIVATION**
- Source: recovered Library artifact `Markdown đã dán (1)(1).md`, HPR-02 v4.8 section.
- This is a new repository reconstruction, not proof of an original historical v4.8 commit.

## 1. Purpose and assurance levels

v4.7 defined lifecycle recovery and historical consistency. v4.8 adds an assurance layer to test whether the recovery design covers failure scenarios, contains failures, remains independent and preserves cross-version and Closure controls.

Seven workstreams:
1. Fault Injection Matrix.
2. Recovery Coverage Proof.
3. Failure Containment Verification.
4. Recovery Independence Audit.
5. Cross-Version Resilience.
6. Closure Survival Audit.
7. Qualification Boundary.

| Level | Name | Meaning |
|---|---|---|
| A0 | Specified | Architecture/specification and invariants exist |
| A1 | Designed | Test design and expected results exist |
| A2 | Executed | Tests executed in a defined environment with evidence |
| A3 | Independently Qualified | Results independently verified against approved criteria |

Writing a test does not by itself establish A1 if expected results and test design are incomplete. Reasoning or simulation by discussion does not establish A2. Source declares v4.8 at proposed A0/A1 only; no execution evidence is supplied.

## 2. Fault Injection Matrix

Every test must identify: failure domain, fault condition, injection point, expected containment boundary, expected recovery behavior, forbidden behavior, required evidence and independent verification criteria.

A test may correctly return BLOCKED or UNKNOWN where fail-closed behavior was specified in advance. Actual PASS requires evidence that actual behavior matches the expected result without invariant violation.

### 2.1 Failure Domain Taxonomy

| Domain | Scope |
|---|---|
| FD-01 | Identity and canonical ledger |
| FD-02 | Event history |
| FD-03 | Snapshot and checkpoint |
| FD-04 | Transition execution |
| FD-05 | Evidence custody |
| FD-06 | Authority and approval |
| FD-07 | Normative audit oracle |
| FD-08 | Reliance graph |
| FD-09 | Decision and Closure |
| FD-10 | Recovery journal |
| FD-11 | Recovery proof package |
| FD-12 | Independent audit |

### 2.2 Representative Fault Injection Matrix

| Test ID | Domain | Injected fault | Expected result |
|---|---|---|---|
| FI-01 | FD-02 | Missing event | Detect sequence gap |
| FI-02 | FD-02 | Duplicate event | Deduplicate with audit trail |
| FI-03 | FD-02 | Out-of-order event | Detect ordering violation |
| FI-04 | FD-03 | Invalid snapshot digest | Reject snapshot |
| FI-05 | FD-03 | Missing snapshot parent | Recovery BLOCKED |
| FI-06 | FD-04 | Crash before commit | No false commit |
| FI-07 | FD-04 | Crash after commit | Preserve history |
| FI-08 | FD-04 | Competing transitions | Reject stale commit |
| FI-09 | FD-05 | Evidence custody break | Provenance UNKNOWN |
| FI-10 | FD-06 | Authority revoked | Block dependent action |
| FI-11 | FD-07 | Normative rule superseded | Do not replay old rule as current |
| FI-12 | FD-08 | Missing reliance edge | Impact UNKNOWN |
| FI-13 | FD-09 | Restore Closure from old snapshot | No automatic ACTIVE |
| FI-14 | FD-10 | Recovery journal altered | Integrity failure |
| FI-15 | FD-11 | Missing manifest artifact | Do not close recovery |
| FI-16 | FD-12 | Auditor dependent on operator | Independence unproven |

These 16 representative FI rows do not replace the 48 proposed v4.7 recovery tests or the 32 additional v4.8 tests.

## 3. Recovery Coverage Proof

Required traceability chain:

`Failure Mode → Affected Object → Invariant → Recovery Path → Test Case → Evidence → Verdict`

### 3.1 Recovery Coverage Record (RCV)

Proposed fields:

```text
coverage_record_id
failure_mode_id
failure_domain
affected_object_types
affected_lifecycle_states
applicable_invariants
recovery_path_id
test_case_ids
expected_result
required_evidence
coverage_status
uncovered_reason
reviewer
```

### 3.2 Six coverage dimensions

| Dimension | Question |
|---|---|
| Object coverage | Which objects may be affected? |
| State coverage | Which lifecycle states may be affected? |
| Transition coverage | Which transitions may be interrupted? |
| Authority coverage | Which permissions may be lost or revoked? |
| Evidence coverage | Which evidence may lose validity? |
| Closure coverage | Which Closure requires suspension or revalidation? |

### 3.3 Coverage status vocabulary

- `COVERED_BY_DESIGN`: a specified handling path exists.
- `COVERED_BY_TEST`: a corresponding test case exists.
- `EXECUTION_VERIFIED`: test executed with evidence.
- `INDEPENDENTLY_VERIFIED`: result independently checked.
- `PARTIALLY_COVERED`: only part of the failure mode is covered.
- `NOT_COVERED`: no handling measure specified.
- `UNKNOWN`: insufficient data to conclude.

`COVERED_BY_TEST` must never be substituted for `EXECUTION_VERIFIED`.

### 3.4 Coverage acceptance predicate

`FC = O AND S AND T AND A AND E AND C`

Where O = object impact identified; S = state impact identified; T = transition path identified; A = authority boundary identified; E = evidence requirement identified; C = Closure impact identified. Missing any dimension requires PARTIALLY_COVERED or UNKNOWN.

## 4. Failure Containment Verification

A recovery design must show that a local fault does not silently corrupt unrelated control domains.

### 4.1 Containment boundaries

| Level | Scope | Example |
|---|---|---|
| CB-0 | Artifact | One corrupted snapshot |
| CB-1 | Object | One DEC cannot be reconstructed |
| CB-2 | Dependency cluster | Multiple DEC objects rely on faulty evidence |
| CB-3 | System-wide | Ledger or authority infrastructure is untrusted |

Rules:
- Do not expand impact scope without dependency evidence.
- Do not shrink scope merely to achieve a recovery result.
- Use `UNKNOWN_SCOPE` when the boundary cannot be established.
- If a foundational domain is untrusted, consider suspending dependent operations.

### 4.2 Blast-radius assessment

`BR = f(D, M, R, A, H)`, where D = dependency reachability; M = dependency materiality; R = reconstructability; A = authority validity; H = historical consistency.

This is a risk-classification aid only. A composite score must not automatically decide Closure; authority, evidence and safety gates remain separately mandatory.

### 4.3 Containment invariants

| ID | Invariant |
|---|---|
| CI-01 | A fault in one artifact does not automatically corrupt all other objects |
| CI-02 | A canonical-ledger fault blocks operations dependent on that ledger |
| CI-03 | Do not conclude unaffected where the dependency graph is incomplete |
| CI-04 | Containment scope requires evidence |
| CI-05 | Do not continue transitions in a domain suspected of lost integrity |
| CI-06 | Recovery in one domain cannot conceal a fault in another |
| CI-07 | Every containment-scope change is recorded |
| CI-08 | Expansion or reduction of containment requires appropriate authority |

## 5. Recovery Independence Audit

v4.8 extends validator-independence principles to the recovery process.

### 5.1 Independence dimensions

| ID | Dimension |
|---|---|
| ID-01 | Organizational independence |
| ID-02 | Role separation |
| ID-03 | Authority independence |
| ID-04 | Evidence-access independence |
| ID-05 | Tooling independence |
| ID-06 | Execution independence |
| ID-07 | Verdict independence |
| ID-08 | Conflict-of-interest disclosure |

### 5.2 Independence levels

| Level | Condition |
|---|---|
| I0 | Same operator self-certifies |
| I1 | Another person checks but relies on operator's result |
| I2 | Independent reviewer rechecks evidence and part of the result |
| I3 | Independent reviewer reconstructs from controlled evidence sources |

I3 is the proposed design target for recovery cases materially affecting decisions or Closure. The required level must be set by an approved risk classification; it is not asserted that every operation always requires the same level.

### 5.3 Independence failure conditions

Mark `INDEPENDENCE_UNPROVEN` if:
- Auditor cannot access original evidence sources.
- Auditor receives only the operator's summary report.
- Verification tooling depends entirely on recovery-tool output.
- Key or signing-permission control is unknown.
- Auditor directly participated in the decision being audited.
- An unmanaged conflict of interest exists.

### 5.4 Independent Verdict Contract

Separate recovery verdict from independent verdict. Proposed fields:

```text
recovery_verdict
independent_verdict
scope_verified
source_evidence_verified
reconstruction_method
independence_level
exceptions
limitations
reviewer_authority
```

If verdicts conflict, do not automatically prefer the newer result or the more senior person's result. Use `CONFLICT_UNRESOLVED` until an approved conflict-resolution process is applied.

## 6. Cross-Version Resilience

A design may recover within one version yet fail when restoring data produced by different schema or normative versions.

Required scenarios:
1. Snapshot created with an older schema.
2. Event recorded with a schema newer than its snapshot.
3. Normative invariant superseded.
4. Authority model changed.
5. Evidence-admissibility policy changed.
6. Reliance graph gains a new edge type.
7. Closure state machine gains a new state.
8. Recovery package contains artifacts from multiple versions.

### 6.1 Version Compatibility Matrix

| Component | Compatibility question | Required control |
|---|---|---|
| Canonical Ledger | Is identity still compatible? | Identity mapping |
| Event Schema | Can old events be read? | Versioned parser |
| Snapshot Schema | Can it be reconstructed? | Snapshot migration record |
| Invariant Registry | Which rule is applicable? | Normative version binding |
| Authority Model | Did capability change? | Authority reassessment |
| Evidence Model | Did admissibility change? | Revalidation |
| Reliance Graph | Did dependency types change? | Graph migration audit |
| Closure Model | Did transitions change? | State-transition reconciliation |

### 6.2 Migration Invariants

| ID | Invariant |
|---|---|
| VI-01 | Migration does not lose object identity |
| VI-02 | Migration does not overwrite the original version |
| VI-03 | Migration records source and target schema versions |
| VI-04 | Unclear mapping is UNKNOWN |
| VI-05 | Migration does not automatically change a normative verdict |
| VI-06 | Migration does not restore authority |
| VI-07 | Migration does not activate Closure |
| VI-08 | Migrated artifact can be traced to its source artifact |
| VI-09 | Migration failure is not hidden by a default output |
| VI-10 | Material migration receives independent review |

### 6.3 Normative Version Binding

Replay using a new schema is not equivalent to reassessing historical records under a new normative rule. Each historical verdict retains references to invariant version, oracle version, test-definition version, evidence manifest, authority context and decision time.

If reassessment under a new rule is required, create a new revalidation record; do not edit the historical verdict.

## 7. Closure Survival Audit

### 7.1 Closure survival scenarios

| Test ID | Scenario | Required result |
|---|---|---|
| CSA-01 | Restore snapshot with Closure ACTIVE | Not automatically ACTIVE |
| CSA-02 | Replay historical ACTIVE event | Check later events |
| CSA-03 | Evidence supporting Closure revoked | Assess reliance impact |
| CSA-04 | Approval revoked during downtime | Do not restore authority |
| CSA-05 | Reliance graph has missing edge | Closure cannot be confirmed |
| CSA-06 | Normative rule superseded | Revalidate under applicable rule |
| CSA-07 | Recovery succeeds but auditor has not verified | Do not reconfirm |
| CSA-08 | Compensation creates new DEC | Reassess dependencies |
| CSA-09 | Closure proof found incomplete | REOPENED or UNDER_REVIEW |
| CSA-10 | Recovery package complete but decision validity UNKNOWN | Do not reconfirm |

### 7.2 Closure Survival Contract

Proposed fields:

```text
closure_id
pre_recovery_closure_state
post_recovery_technical_state
post_recovery_historical_state
decision_revalidation_status
authority_revalidation_status
evidence_revalidation_status
reliance_revalidation_status
independent_review_status
closure_reconfirmation_status
```

Do not use one `closure_status` field to represent all these properties.

### 7.3 Closure safety invariant

`ACTIVE_post implies CR = TRUE`.

Closure may be ACTIVE after recovery only if all Closure Reconfirmation conditions have been proven and confirmed by valid authority. If `CR = UNKNOWN`, Closure must not be presented as confirmed.

## 8. Qualification Boundary

Four independent gates are proposed:

| Gate | Name | Required basis |
|---|---|---|
| G0 | Design Completeness | Architecture, state machine, invariants, test specification and acceptance criteria |
| G1 | Controlled Pilot Authorization | Explicit approval for scope, environment, data, personnel, access, backup and rollback |
| G2 | Pilot Execution & Evidence Review | Actual test results, logs, artifacts, exception register and independent review |
| G3 | Independent Qualification | Evidence against approved criteria, exception disposition and formal approval |

**G0 does not grant G1. G1 does not prove G2. G2 does not automatically grant G3.**

### 8.1 G0 — Design Completeness Gate

Proposed conditions:
- No critical invariant remains unspecified.
- Every critical failure mode has a recovery path.
- Every recovery path has a test case.
- Every test has an expected result.
- Authority boundaries are defined.
- Independent-verification contract exists.
- Exception handling exists.
- Cross-version reconciliation exists.

### 8.2 G1 — Pilot Authorization Gate

Separate approval is required for pilot environment, permitted data scope, read/write/restore permissions, backup and restore procedure, operators and reviewers, impact limits, stop conditions and failure-recovery plan.

Production data or actions that may affect user data must not be used without corresponding authorization.

### 8.3 G2 — Pilot Execution Gate

Required evidence includes test execution ID, environment manifest, software/schema version, test-input manifest, actual and expected results, deviations, logs, reviewer, timestamp/time source and artifact-integrity record.

### 8.4 G3 — Independent Qualification Gate

Only consider qualification when critical tests have executed, safety-relevant failures are resolved, recovery and independent reconstruction have been checked, historical consistency is proven, Closure survival is verified, exceptions have dispositions and an authorized person has approved.

A pass percentage alone cannot automatically advance a gate.

## 9. Fault Injection Execution Protocol

### 9.1 Before test
1. Identify test case and failure domain.
2. Identify authorized environment and dataset.
3. Create baseline manifest.
4. Define expected and forbidden results.
5. Identify operator and verifier.
6. Confirm stop conditions and environment-recovery capability.
7. Approve the test plan.

### 9.2 During test
- Assign a unique ID to each injection.
- Record time and injection point.
- Record before/after state.
- Preserve original logs.
- Do not manipulate results to obtain PASS.
- Stop if scope is exceeded.
- Record failures and tests that could not be run.

### 9.3 After test
- Create execution manifest.
- Compare expected and actual results.
- Identify affected invariants.
- Determine recovery outcome.
- Assess impact on decisions and Closure.
- Independently reconstruct critical tests.
- Preserve exceptions and remediation records.

### 9.4 Execution verdicts

| Verdict | Meaning |
|---|---|
| PASS | Actual result meets expected result |
| FAIL | Actual result violates criteria |
| BLOCKED | Unsafe to execute or required condition missing |
| UNKNOWN | Insufficient evidence to conclude |
| NOT_APPLICABLE | Outside scope with an approved reason |

BLOCKED is not PASS. NOT_APPLICABLE must not conceal a difficult or failed test.

## 10. v4.8 Adversarial Test Catalogue

The source proposes 32 additional test cases, bringing the specified v4.7–v4.8 recovery/resilience test total to 80. This is a design inventory; no test execution is claimed.

| ID | Test | Expected result |
|---|---|---|
| V48-01 | Event loss coverage | Detect uncovered event range |
| V48-02 | Event duplication coverage | Detect duplicate |
| V48-03 | Event ordering coverage | Detect ordering error |
| V48-04 | Snapshot lineage coverage | Reject invalid parent |
| V48-05 | Partial transaction coverage | No false commit |
| V48-06 | Concurrent recovery coverage | Block split-brain |
| V48-07 | Authority revocation coverage | Block revoked authority |
| V48-08 | Evidence custody coverage | UNKNOWN on custody gap |
| V48-09 | Reliance graph coverage | UNKNOWN when graph incomplete |
| V48-10 | Closure restore coverage | No automatic ACTIVE |
| V48-11 | Schema migration coverage | Preserve identity |
| V48-12 | Normative version coverage | Do not change old verdict |
| V48-13 | Oracle version coverage | Version binding exists |
| V48-14 | Recovery journal tampering | Integrity failure |
| V48-15 | Recovery package omission | Do not close case |
| V48-16 | Independent replay mismatch | No qualification |
| V48-17 | Shared operator/auditor | Independence unproven |
| V48-18 | Auditor source restriction | BLOCKED |
| V48-19 | Backup authenticity failure | Do not use backup |
| V48-20 | Clock drift | Do not rely on timestamp alone |
| V48-21 | Split-brain detection | Identify only one valid history |
| V48-22 | Stale checkpoint | Reject commit |
| V48-23 | Compensation replay | Do not duplicate compensation |
| V48-24 | Reversal authority missing | Do not recognize reversal |
| V48-25 | Recovery scope expansion | New authority and record required |
| V48-26 | Recovery scope reduction | Require explanation |
| V48-27 | Cross-version reference loss | UNKNOWN |
| V48-28 | Closure proof mutation | Reopen/review |
| V48-29 | Post-recovery evidence revocation | Impact reassessment |
| V48-30 | Recovery closure without independent review | Do not close |
| V48-31 | Unsupported RTO/RPO claim | Reject claim |
| V48-32 | G0 bypass attempt | Do not grant G1 |

## 11. Global Resilience Invariants

Twenty proposed invariants:

| ID | Invariant |
|---|---|
| RAI-01 | Every critical failure mode has a coverage record |
| RAI-02 | Coverage by design is not execution verification |
| RAI-03 | Every fault injection has expected results defined before execution |
| RAI-04 | Expected results cannot be changed after testing to turn FAIL into PASS |
| RAI-05 | Fault containment requires evidence |
| RAI-06 | Do not conclude unaffected when dependency graph is incomplete |
| RAI-07 | Recovery operator does not verify their own result |
| RAI-08 | Auditor can access required evidence sources |
| RAI-09 | Independent verdict is stored separately |
| RAI-10 | Conflicting verdicts are handled transparently |
| RAI-11 | Schema migration does not lose identity |
| RAI-12 | Normative version is preserved |
| RAI-13 | Replay does not replace normative revalidation |
| RAI-14 | Closure does not automatically become ACTIVE after recovery |
| RAI-15 | Recovery PASS does not imply Closure PASS |
| RAI-16 | PASS percentage alone cannot grant qualification |
| RAI-17 | Each gate has its own authority |
| RAI-18 | Pilot cannot exceed approved scope |
| RAI-19 | RTO/RPO cannot be claimed without measured results |
| RAI-20 | Every qualification claim is traceable to evidence |

## 12. Cross-Version Reconciliation v4.0–v4.8

| Versions | Control chain |
|---|---|
| v4.0–v4.1 | Traceability, canonical identity and referential integrity |
| v4.2–v4.3 | Adversarial verification and normative audit oracle |
| v4.4–v4.5 | Evidence custody, admissibility, authority and temporal validity |
| v4.6–v4.7 | Decision reliance, Closure state machine and recovery lifecycle |
| v4.8 | Fault injection, resilience assurance and independent qualification |

Rules:
- Existing invariants remain applicable unless validly superseded.
- New invariants enter a normative baseline only after review and approval.
- A new test does not automatically supersede an old invariant.
- Conflicts are recorded in a Normative Conflict Register.
- Recovery/fault-injection results do not rewrite historical verdicts.
- Every qualification conclusion identifies the version of each evaluated component.

### 12.1 Questions requiring real artifacts

1. Can every test be traced to an invariant and requirement?
2. Does any failure mode lack a recovery path?
3. Does any recovery path lack independent verification?
4. Can any Closure become ACTIVE without sufficient evidence?
5. Does any schema migration lose identity or change a verdict?
6. Can authority be restored from a backup despite having been revoked?
7. Is any test marked PASS when it was actually BLOCKED or UNKNOWN?

These questions cannot be answered conclusively without repository, schema, test-artifact and execution-result inspection.

## 13. Acceptance Criteria v4.8

| ID | Criterion |
|---|---|
| AC-01 | Failure Domain Taxonomy exists |
| AC-02 | Fault Injection Matrix exists |
| AC-03 | Coverage Record Schema exists |
| AC-04 | Recovery Coverage Predicate exists |
| AC-05 | Containment Boundary Contract exists |
| AC-06 | Blast-radius assessment exists |
| AC-07 | Independence Dimensions exist |
| AC-08 | Independent Verdict Contract exists |
| AC-09 | Cross-Version Compatibility Matrix exists |
| AC-10 | Migration Invariants exist |
| AC-11 | Closure Survival Contract exists |
| AC-12 | Qualification Boundary exists |
| AC-13 | Fault Injection Execution Protocol exists |
| AC-14 | 32 additional test cases specified |
| AC-15 | 20 Resilience Invariants specified |
| AC-16 | Cross-version reconciliation specified |
| AC-17 | Exception handling specified |
| AC-18 | No automatic qualification path |
| AC-19 | No automatic Closure reactivation |
| AC-20 | Every claim has evidence binding |

Meeting these specification criteria permits consideration of design completion only; it does not establish qualification.

## 14. Open Risks

| ID | Unresolved issue | Proposed direction |
|---|---|---|
| OR-48-01 | No failure-domain map from actual architecture | Reconcile with implementation architecture |
| OR-48-02 | Minimum coverage level undefined | Approve risk-based coverage policy |
| OR-48-03 | No fault-injection environment | Build isolated environment |
| OR-48-04 | No independently authenticated backup source | Backup trust qualification |
| OR-48-05 | Tooling independence undefined | Independent tooling review |
| OR-48-06 | No actual migration data | Schema migration pilot |
| OR-48-07 | No fault-injection results | Execute only after authorization |
| OR-48-08 | No independent reconstruction | Establish auditor and method |
| OR-48-09 | No approved RTO/RPO | Establish operational requirements |
| OR-48-10 | No qualification authority identified | Identify authorized approver |

## 15. Source-Declared Status and Next Version

### 15.1 Source-declared design inventory

| Component | Quantity |
|---|---:|
| Failure domains | 12 |
| Additional fault-injection tests | 32 |
| v4.7–v4.8 recovery tests specified | 80 |
| New resilience invariants | 20 |
| Acceptance criteria | 20 |
| Qualification gates | 4 |

These are source-declared design quantities, not execution or acceptance results.

### 15.2 Proposed next phase — v4.9

The source proposes **HPR-02 v4.9 — Normative Baseline Freeze, Cross-Version Conflict Resolution & Qualification Evidence Ledger**, focusing on normative baseline freeze, cross-version conflict resolution, invariant supersession audit, qualification evidence ledger, unresolved-conflict containment, baseline change control and independent baseline review.

## 16. Reconstruction Audit and Governance Disposition

### 16.1 Preserved source inventory
- FD-01–FD-12: 12 failure domains.
- FI-01–FI-16: 16 representative fault-injection rows.
- V48-01–V48-32: 32 proposed additional adversarial tests.
- RAI-01–RAI-20: 20 proposed resilience invariants.
- CI-01–CI-08: 8 containment invariants.
- VI-01–VI-10: 10 migration invariants.
- CSA-01–CSA-10: 10 Closure survival scenarios.
- AC-01–AC-20: 20 proposed acceptance criteria.
- OR-48-01–OR-48-10: 10 open risks.
- G0–G3: 4 proposed independent qualification gates.

### 16.2 Source boundaries and unresolved issues
- The source's 16-row FI table is explicitly representative and does not replace v4.7's 48 tests.
- The 80-test total is the source's cumulative v4.7–v4.8 design inventory; it is not a count of executed tests.
- Source describes v4.8 as proposed A0/A1; it provides no verified A2 execution or A3 independent qualification evidence.
- Source states actual architecture-to-failure-domain mapping, minimum coverage, test environment, independent backup trust, tooling independence, migration evidence, RTO/RPO and qualification authority remain unresolved.
- Cross-version reconciliation is a design requirement; source says actual repository/schema/test artifacts must be inspected before conclusions can be made.

### 16.3 Explicit non-inference boundary
This reconstruction does not establish historical authorship or original commit lineage, approval, authorization, test execution, pilot completion, independent qualification or production readiness. A Draft PR is a review artifact only.

### 16.4 Current disposition
- HPR-02 qualification: **FAIL / BLOCKED remains unchanged**.
- Implementation authorization: **NOT GRANTED**.
- Fault-injection execution: **NOT VERIFIED**.
- Independent qualification: **NOT VERIFIED**.
- Production qualification: **UNCHANGED**.
- Closure activation: **NO AUTOMATIC REACTIVATION**.
- No runtime, schema, workflow, permissions, tests, adapters, providers, installers, filesystem or production changes are included.
- Keep this PR Draft pending source-lineage review, cross-version conflict resolution, normative-baseline governance and explicit authorization.
