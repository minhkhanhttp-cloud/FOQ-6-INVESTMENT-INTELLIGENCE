# HPR-02 v4.3 — Normative Audit Oracle & Cross-Version Invariant Reconciliation

**Artifact class:** Reconstructed design proposal from supplied conversation/Library source material  
**Status:** DESIGN BASELINE — RECONCILIATION & VERIFICATION PENDING  
**Implementation authorization:** NOT GRANTED  
**Production qualification:** UNCHANGED  
**Historical records:** Must not be silently modified or reinterpreted.

> **Provenance boundary:** This is a newly created GitHub reconstruction of v4.3 design material. It is not proof that a historical v4.3 GitHub artifact existed, was approved, frozen, implemented, or executed. No approval, registry registration, supersession, or authority is inferred.

## 0. Problem statement and scope

v4.2 specified adversarial tests and Global Audit Invariants. But separate audit groups may interpret PASS/FAIL differently and produce contradictory results. Example: Validator A accepts Evidence, Validator B finds provenance insufficient, the Oracle accepts A, and Closure proceeds while the conflict remains unresolved.

The core v4.3 question is: **who or what determines PASS, and how can that determination be shown not to depend on the subjective interpretation of the invariant designer?**

v4.3 proposes a Normative Audit Oracle (NAO) as a verdict contract. NAO applies approved rules; it is not a new authority to change business decisions or grant implementation permission.

Five objectives:
1. Canonical Invariant Registry (CIR) across v3.0–v4.2, with identity, version, provenance, and lineage.
2. Normative Audit Oracle with explicit PASS, FAIL, BLOCKED, and UNKNOWN rules.
3. Cross-version reconciliation for missing, duplicate, conflicting, or scope-changed obligations.
4. Evidence-to-Test binding for every PASS.
5. Independent Oracle verification and reproducibility.

## 1. Audit Oracle Charter

### 1.1 Required properties

- **Deterministic:** same defined inputs and same rules produce the same result.
- **Traceable:** every verdict traces to invariant and evidence.
- **Version-aware:** exact rule set and version are identified.
- **Conflict-aware:** validator disagreements are preserved, not hidden.
- **Independently reproducible:** another reviewer can reproduce the result.

### 1.2 Separation of responsibilities

| Component | Responsibility | Prohibited action |
|---|---|---|
| Invariant Registry | Store normative rules | Self-declare PASS |
| Test Executor | Execute checks | Change the acceptance standard |
| Validator | Assess a defined condition group | Self-approve overall conclusion |
| Audit Oracle | Apply verdict rules | Create evidence in place of a source |
| Reviewer | Verify results | Ignore unresolved exceptions |
| Approval Authority | Approve within its authority | Self-certify Evidence completeness |

The Oracle is a rule application mechanism, not an approval authority.

## 2. Canonical Invariant Registry (CIR)

### 2.1 Canonical invariant record

| Field | Required | Meaning |
|---|---|---|
| invariant_id | Yes | Stable logical identifier |
| invariant_version | Yes | Exact rule version |
| title | Yes | Invariant name |
| normative_statement | Yes | Mandatory requirement |
| source_document | Yes | Source document identity |
| source_version | Yes | Source version |
| category | Yes | Control category |
| severity | Yes | Violation severity |
| applicability | Yes | Scope of application |
| preconditions | Yes | Required preconditions |
| verification_method | Yes | Verification method |
| expected_evidence | Yes | Evidence required |
| verdict_rule | Yes | Verdict contract |
| dependencies | Conditional | Dependent invariants |
| supersedes | Conditional | Replaced rule |
| approval_reference | Yes | Approval basis |

### 2.2 Identity and versioning

Illustrative identity:
`HPR2-INV-RI-001`, `HPR2-INV-RI-001@v1`, `HPR2-INV-RI-001@v2`.

Rules:
- Logical ID remains stable when only the versioned content changes.
- Version ID must be unique.
- A normative meaning change requires a new version.
- One ID must not represent two different obligations.
- An older invariant must not be deleted merely because a newer one is proposed to replace it.

### 2.3 Lifecycle proposal

`DRAFT → REVIEWED → APPROVED → ACTIVE → SUPERSEDED`

Additional states: `REJECTED`, `RETIRED`, and `SUSPENDED`.

A DRAFT invariant cannot be used as the basis for an official audit PASS. Lifecycle transitions require their own authority and evidence; this document does not grant them.

## 3. Cross-Version Invariant Reconciliation

A concatenation of version-specific tables is not a reconciliation. Semantic relationships must be examined.

### 3.1 Relationship types

| Relation | Meaning |
|---|---|
| IDENTICAL | Same obligation |
| REFINES | Clarifies an earlier obligation |
| EXTENDS | Expands scope |
| SUPERSEDES | Replaces an earlier obligation |
| CONFLICTS | Incompatible requirements |
| DUPLICATES | Unnecessary duplicate |

Example: an invariant requiring exact version references, a rule prohibiting automatic reference migration, and a rule requiring historical preservation may be related without being semantically identical. Preserve distinct obligations and link them appropriately.

### 3.2 Reconciliation matrix

| ID | Check | Required detection |
|---|---|---|
| CR-01 | Missing invariant | Omitted obligation |
| CR-02 | Duplicate invariant | Duplicate requirement |
| CR-03 | Semantic conflict | Contradictory requirement |
| CR-04 | Scope drift | Changed applicability |
| CR-05 | Version lineage | Broken history |
| CR-06 | Dependency integrity | Broken dependency |
| CR-07 | Supersession validity | Unsupported replacement |
| CR-08 | Normative coverage | Missing source obligation |

Registry completeness cannot be inferred from a growing invariant count. Every in-scope source obligation must be preserved or replaced on an evidenced and authorized basis.

### 3.3 Reconciliation boundary

The target scope is v3.0–v4.2. A complete reconciliation is **not established** merely by this design document. It requires a verified inventory of source artifacts and their exact versions. Any source not retrieved, authenticated, or mapped remains UNKNOWN; no missing source may be silently treated as containing no obligations.

## 4. Normative Audit Oracle — Verdict Contract

### 4.1 Four canonical verdicts

| Verdict | Condition |
|---|---|
| PASS | Sufficient evidence proves the invariant is satisfied |
| FAIL | Evidence establishes a violation |
| BLOCKED | A mandatory precondition prevents execution |
| UNKNOWN | Available information is insufficient to determine |

### 4.2 Decision precedence

1. If a violation is established: **FAIL**.
2. If no violation is established but a mandatory precondition prevents execution: **BLOCKED**.
3. If available data is insufficient to determine the state: **UNKNOWN**.
4. Only when all mandatory conditions are evidenced: **PASS**.

A confirmed violation must not be masked by an unrelated BLOCKED condition.

| Evidence condition | Preconditions | Result |
|---|---|---|
| Violation established | Any | FAIL |
| No violation found | Required environment unavailable | BLOCKED |
| Insufficient data | Otherwise available | UNKNOWN |
| Complete evidence and all conditions met | Satisfied | PASS |

### 4.3 No inferred PASS

Example:
- Test execution: PASS
- Evidence binding: MISSING
- Independent review: UNKNOWN

Overall result cannot be PASS.

Likewise, Forward PASS and Reverse PASS with common-mode independence UNKNOWN only demonstrate those structural checks; they do not establish independent verification.

### 4.4 Percentages do not override verdicts

An audit with 99% of tests PASS may still FAIL if the remaining test concerns a critical invariant. Coverage, execution rate, and completion rate are descriptive metrics only; they cannot replace a normative verdict.

## 5. Evidence-to-Test Binding Contract

Required lineage:

`Invariant → Test → Execution → Evidence → Verdict`

### 5.1 Binding record

| Field | Meaning |
|---|---|
| binding_id | Unique binding ID |
| invariant_ref | Exact invariant version |
| test_ref | Test identity/version |
| execution_ref | Execution record |
| evidence_ref | Evidence reference |
| evidence_version | Exact Evidence version |
| source_manifest | Input source manifest |
| observed_result | Actual observation |
| verdict | Result |
| reviewer_ref | Reviewer identity/reference |

### 5.2 Binding invariants

- **EB-01:** No PASS without Evidence.
- **EB-02:** Evidence must reference the correct test.
- **EB-03:** Test must reference the exact invariant version.
- **EB-04:** Evidence replacement triggers impact assessment.
- **EB-05:** Evidence cannot be reused across incompatible tests.
- **EB-06:** A requirement description is not execution evidence.
- **EB-07:** Evidence must be sufficient to reproduce the observed result.

**Expected result** is what the system is required to do. **Observed result** is what was actually observed. Expected result must never be used as proof of observed result.

## 6. Audit Oracle Independence

A correctly described Oracle can still return incorrect results if its rules are defective. Four verification layers are proposed:

1. **Specification Verification:** normative rules are complete and non-contradictory.
2. **Oracle Rule Verification:** mapping from observations to verdicts is correct.
3. **Differential Oracle Testing:** compare independent evaluation methods.
4. **Independent Reproduction:** a separate reviewer reproduces the conclusion from the same inputs and rules.

### 6.1 Oracle invariants

| ID | Invariant |
|---|---|
| OI-01 | Deterministic verdict |
| OI-02 | Explicit rule version |
| OI-03 | No implicit PASS |
| OI-04 | No evidence substitution |
| OI-05 | No severity downgrade without approval |
| OI-06 | Conflict preservation |
| OI-07 | Independent reproducibility |
| OI-08 | No self-authorization |

### 6.2 Oracle disagreement

If two Oracles disagree:
- Do not automatically choose the more favorable result.
- Do not assume the newer result is correct.
- Do not choose the result with more PASS outcomes.
- Preserve both results.
- Determine the cause of disagreement.
- Assess impact on related Closure records.

The aggregate control state is `CONFLICT_UNRESOLVED`. It supplements, but does not replace, the four canonical verdicts.

## 7. Cross-Version Compatibility and Migration

Each version transition requires a Migration Record.

### 7.1 Migration record fields

`migration_id, source_version, target_version, source_invariant, target_invariant, migration_relation, semantic_change, scope_change, compatibility_status, approval_reference, verification_evidence`

### 7.2 Migration classifications

| Status | Meaning |
|---|---|
| COMPATIBLE | No obligation change |
| REFINED | Clarified obligation |
| EXTENDED | Added obligation |
| SUPERSEDED | Replaced on an evidenced basis |
| BREAKING | Compatibility-impacting change |
| UNRESOLVED | Compatibility not determined |

### 7.3 Migration invariants

- **CMI-01 — No Silent Normative Change:** record any change in mandatory meaning.
- **CMI-02 — No Historical Reinterpretation:** new rules do not silently rewrite historical verdicts.
- **CMI-03 — Explicit Breaking Change:** identify breaking changes.
- **CMI-04 — No Orphaned Obligation:** every old obligation is retained, replaced, or removed with approval.
- **CMI-05 — Dual-Version Traceability:** trace old invariant to new and vice versa.

A newer v4.3 proposal does not automatically outrank an approved v3.x obligation. Change requires a valid basis and authority.

## 8. Normative Conflict Resolution

Example: one approved invariant requires retention of historical Evidence, while another approved invariant requires deletion under a specified condition. If no approved precedence rule resolves the apparent conflict, the designer must not choose one by assumption.

### 8.1 Conflict Resolution Protocol

1. Detect and register the conflict.
2. Identify the source of each obligation.
3. Verify scope and authority.
4. Determine whether both obligations can be satisfied.
5. Apply an existing precedence rule only if one is evidenced and applicable.
6. Otherwise escalate to the authorized decision-maker.
7. Record the resolution and its basis.
8. Update the registry under a new version.
9. Assess impact on prior verdicts.

### 8.2 Conflict invariants

| ID | Requirement |
|---|---|
| NCI-01 | Do not conceal conflicts |
| NCI-02 | Do not resolve by assumption |
| NCI-03 | Do not downgrade severity without authority |
| NCI-04 | Preserve conflict history |
| NCI-05 | Unresolved conflict cannot yield PASS for affected obligations |

## 9. Unified v4.3 Audit Architecture

1. **Source Documents v3.0–v4.2:** normative requirements and change history.
2. **Canonical Invariant Registry:** identity, versioning, lineage, dependencies.
3. **Test Executor:** expected and observed results.
4. **Evidence Binding:** evidence manifest and binding records.
5. **Normative Audit Oracle:** verdict rules, conflicts, severity, dependency resolution.
6. **Independent Review:** reproduction, differential verification, exception reconciliation.
7. **Audit Verdict:** PASS / FAIL / BLOCKED / UNKNOWN.

These are proposed documentary architecture components. None is confirmed as implemented.

## 10. Adversarial Audit Test Matrix

| Test ID | Scenario | Expected outcome |
|---|---|---|
| AO-01 | Two invariants share ID but have different meanings | FAIL |
| AO-02 | Normative meaning changes without version increment | FAIL |
| AO-03 | Source invariant missing from registry | FAIL |
| AO-04 | Two invariants conflict | CONFLICT |
| AO-05 | DRAFT invariant used to create PASS | FAIL |
| AO-06 | Expected result substituted for observed result | FAIL |
| AO-07 | PASS without Evidence | FAIL |
| AO-08 | Evidence has wrong version | FAIL |
| AO-09 | Test has no invariant link | FAIL |
| AO-10 | Oracle ignores BLOCKED dependency | FAIL |
| AO-11 | Two Oracles disagree | CONFLICT |
| AO-12 | Same input yields different results | FAIL |
| AO-13 | Severity downgraded without approval | FAIL |
| AO-14 | Migration drops an old obligation | FAIL |
| AO-15 | Historical verdict silently rewritten | FAIL |
| AO-16 | Reviewer cannot reproduce result | BLOCKED |
| AO-17 | Oracle self-asserts approval authority | FAIL |
| AO-18 | Required approval reference missing | BLOCKED |
| AO-19 | Superseded invariant has no lineage | FAIL |
| AO-20 | Closure relies on unresolved normative conflict | FAIL |

These 20 cases are test specifications, not an execution report.

## 11. Acceptance Criteria

| ID | Acceptance criterion |
|---|---|
| AC-01 | CIR has a canonical schema |
| AC-02 | Invariant identity and versioning are preserved |
| AC-03 | Reconciliation covers all in-scope v3.0–v4.2 obligations |
| AC-04 | No undeclared normative conflict remains |
| AC-05 | PASS/FAIL/BLOCKED/UNKNOWN have explicit rules |
| AC-06 | Every PASS has Evidence-to-Test Binding |
| AC-07 | Oracle disagreement is detectable and preserved |
| AC-08 | Cross-version migration has history and approval |
| AC-09 | Independent reviewer can reproduce verdict |
| AC-10 | Closure cannot bypass unresolved obligations |

**Special gates:** AC-03, AC-07, and AC-09 cannot be accepted from design text alone. They require actual reconciliation and independent verification evidence.

**Acceptance status: NOT VERIFIED.**

## 12. Open Risk Register

| Risk ID | Risk | Status |
|---|---|---|
| R-431 | Complete v3.x invariant inventory unavailable/unverified | UNKNOWN |
| R-432 | Semantic equivalence not verified | UNKNOWN |
| R-433 | Oracle determinism not demonstrated | UNKNOWN |
| R-434 | Complete Evidence binding not demonstrated | UNKNOWN |
| R-435 | Common-mode Oracle failure not tested | UNKNOWN |
| R-436 | Migration preservation of obligations not demonstrated | UNKNOWN |
| R-437 | Independent reproduction report unavailable | UNKNOWN |
| R-438 | Conflict resolution authority not verified | UNKNOWN |

Do not assume all v3.0–v4.2 invariants are present in current context. Any unretrieved or unauthenticated source remains UNKNOWN, not an empty set.

## 13. Handoff to v4.4

Proposed next artifact: **HPR-02 v4.4 — Evidence Chain-of-Custody & Verdict Provenance Closure**.

Five tasks:
1. Establish Evidence Chain-of-Custody from source to Audit Oracle.
2. Bind Evidence, Test Execution, and Verdict without silent substitution.
3. Test Evidence replacement or revocation after audit completion.
4. Define a Verdict Provenance Manifest.
5. Enable independent reconstruction of the complete source-to-verdict path.

A verdict reference does not authenticate Evidence. A content hash does not establish provenance.

## 14. v4.3 conclusion

| Area | Design status |
|---|---|
| Invariant Registry | Specified |
| Cross-version reconciliation | Specified |
| Normative verdict contract | Specified |
| Evidence-to-Test binding | Specified |
| Oracle independence | Not proven |
| Migration integrity | Not proven |
| Independent reproduction | Not proven |

**Overall status:** `DESIGN BASELINE — RECONCILIATION & VERIFICATION PENDING`  
**Implementation authorization:** `NOT GRANTED`  
**Production qualification:** `UNCHANGED`

> Do not only prove that a decision has evidence. Prove where the evidence came from, how it was used, who verified it, under which approved rule, and why an independent reviewer can trust the final conclusion.

---

## GitHub reconstruction and review controls

- This is a new reconstructed v4.3 design artifact, not a recovered historical GitHub artifact.
- No implementation, runtime, production data, provider adapter, or qualification state is changed.
- No normative approval, CIR registration, freeze, supersession, or authority is inferred.
- AO-01–AO-20 are specifications only; no test execution is claimed.
- Keep this pull request Draft and unmerged pending source inventory, cross-version reconciliation, independent verification, and explicit authorization.
