# HPR-02 v4.9 — Normative Baseline Freeze, Cross-Version Conflict Resolution & Qualification Evidence Ledger

**Artifact class:** DOCUMENT-ONLY / RECONSTRUCTION DRAFT  
**Design source:** User-provided conversation/Library material retrieved on 2026-12-24  
**Repository target:** `docs/qualification/hpr02-v4.9-normative-baseline-freeze-cross-version-conflict-qel.md`  
**Status:** DRAFT — NOT APPROVED — NOT FROZEN  
**Implementation authorization:** NOT GRANTED  
**Production qualification:** UNCHANGED  
**HPR-02 gate:** FAIL / BLOCKED (existing status; this document does not alter it)

> This artifact reconstructs the v4.9 design proposal. It is not a canonical normative baseline, an approval record, a freeze manifest, an execution report, or evidence that v4.0–v4.8 have been fully reconciled. All proposed rules remain proposals until their source, authority, scope, effective time and approval are verified.

## 1. Purpose

Versions v4.0–v4.8 address traceability, canonical ledgers, adversarial verification, audit-oracle consistency, evidence custody, admissibility and authority, decision reliance, recovery, and resilience. v4.9 proposes a control layer that determines which normative rules apply, how conflicts are recorded and resolved, and how qualification claims are bound to evidence.

The central question is:

**Can an independent reviewer identify the applicable normative baseline for a defined scope and time, trace every requirement through invariant and test evidence, and reproduce the qualification conclusion without relying on an operator's assertion?**

## 2. Scope and non-goals

### In scope
1. Normative Baseline Registry and lifecycle.
2. Cross-version invariant reconciliation.
3. Supersession and partial-supersession audit.
4. Normative Conflict Register and resolution lifecycle.
5. Qualification Evidence Ledger (QEL) and completeness rules.
6. Baseline freeze procedure and manifest.
7. Baseline change control.
8. Qualification block predicate.
9. Independent baseline review.

### Explicitly out of scope
- Runtime implementation or schema migration.
- Live production changes, data restoration, or operational recovery.
- Automatic conflict adjudication, approval, qualification, or Closure activation.
- Declaring any v4.x artifact approved merely because it is present in GitHub.
- Rewriting historical verdicts or retroactively changing normative applicability without authorized decision.

### 2.1 Normative object hierarchy — source-preserved

| Layer | Object | Role |
|---|---|---|
| N0 | Governance Authority | Establishes authority |
| N1 | Normative Policy | Governing policy |
| N2 | Requirement | Requirement to be satisfied |
| N3 | Invariant | Invariant condition |
| N4 | State Machine Contract | State-transition rules |
| N5 | Test Specification | How requirements are tested |
| N6 | Execution Evidence | Evidence of execution |
| N7 | Verdict | Qualification assessment conclusion |
| N8 | Qualification Decision | Qualification decision |

A lower layer cannot unilaterally amend or override a higher layer. A passing test cannot amend a requirement; a verdict cannot grant authority; a qualification report cannot validate an unapproved policy; a new technical document does not automatically supersede an approved invariant.

### 2.2 Normative precedence — source-preserved

When resolving an apparent conflict, the source proposes this order:

1. Valid authority and approved governance policy.
2. Approved and effective normative baseline.
3. Requirements linked to that baseline.
4. Invariants and state-machine contracts.
5. Test specifications.
6. Execution results and verdicts.

This is a conflict-handling precedence, not permission to bypass higher-level controls. If a higher-level policy conflicts or its validity is unclear, the result is `CONFLICT_UNRESOLVED`.

## 3. Baseline lifecycle and identity

A baseline candidate must have a stable identity, version, scope, source inventory, effective-time definition, dependency graph, and explicit lifecycle state.

**Source-preserved primary lifecycle:**

```text
DRAFT
  ↓
INVENTORIED
  ↓
CONFLICT_ANALYSIS
  ↓
REVIEW_PENDING
  ↓
APPROVAL_PENDING
  ↓
FROZEN
  ↓
ACTIVE
  ↓
SUPERSEDED
```

**Source-preserved control branches:** `REJECTED`, `BLOCKED`, `SUSPENDED`, `REOPENED`, and `RETIRED`.

**FROZEN does not mean ACTIVE.** FROZEN means the content of a baseline candidate is locked for review. ACTIVE requires valid approval and an effective date.

**State separation:** document creation, review, approval, freeze, activation and qualification are distinct events. A Git commit proves repository change, not user/owner approval. A freeze operation does not itself confer approval. A baseline can be documented without being approved or frozen.

## 4. Normative Baseline Registry

A proposed registry record contains, at minimum:

```text
baseline_id
baseline_version
baseline_name
baseline_scope
governance_authority_ref
approval_record_ref
effective_from
effective_until
included_document_versions
included_invariant_versions
included_state_machine_versions
included_test_spec_versions
excluded_items
known_conflicts
known_limitations
baseline_digest
parent_baseline_id
baseline_status
```

**Additional repository traceability fields proposed by this reconstruction (not a replacement for the source schema):**

```text
source_document_refs[]
source_commit_refs[]
dependency_graph_ref
invariant_registry_ref
conflict_register_ref
reconciliation_matrix_ref
review_report_ref
freeze_manifest_ref
created_at
created_by
```

Registry requirements:
- Identity and version are mandatory and immutable once referenced by an approval or verdict.
- Scope and effective time must be explicit; unknown values remain UNKNOWN.
- Every source reference must resolve to a versioned artifact.
- The registry must preserve superseded and suspended records.
- No registry status may be inferred from branch names, PR titles, or merge state alone.

## 5. Cross-version reconciliation model

For every pair of potentially related normative statements, record exactly one source-defined relationship:

- `IDENTICAL`: same normative meaning and scope.
- `REFINES`: clarifies or narrows wording without silently changing meaning.
- `EXTENDS`: adds a new condition.
- `SUPERSEDES`: replaces the earlier rule under valid authority and approval.
- `CONFLICTS`: cannot both apply in the same scope/time.
- `DUPLICATES`: duplicate content/record requiring identity and provenance review.
- `COMPLEMENTS`: supports another rule without conflict.
- `UNRELATED`: no direct relationship.
- `UNKNOWN`: insufficient evidence to classify.

Source rules:
- `EXTENDS` is not `SUPERSEDES`.
- `REFINES` must not silently change meaning.
- `SUPERSEDES` requires authority and approval.
- `CONFLICTS` must be entered in the conflict register.
- `UNKNOWN` must not be converted to `IDENTICAL`.

### 5.1 Invariant Reconciliation Case (IRC)

The source proposes an `IRC` record with these fields:

```text
reconciliation_case_id
invariant_a_id
invariant_a_version
invariant_b_id
invariant_b_version
relationship_type
semantic_comparison
scope_comparison
temporal_comparison
authority_comparison
conflict_description
impact_assessment
proposed_resolution
reviewer
approval_ref
resolution_status
```

### 5.2 Semantic comparison

Do not compare invariants by name or wording alone. Compare at least six attributes:

1. Subject — the governed object.
2. Predicate — the required condition or behavior.
3. Scope — applicability boundary.
4. Time — effective time or period.
5. Authority — competent authority.
6. Consequence — result of violation.

Matching wording with different scope or effective time is not `IDENTICAL`.

### 5.3 Invariant Supersession Audit

Every proposed `SUPERSEDES` relationship requires a separate audit. The source defines these ten gates:

| Gate | Required evidence |
|---|---|
| SR-01 | Exact identity and version of the old invariant |
| SR-02 | Exact identity and version of the new invariant |
| SR-03 | Semantic difference analysis |
| SR-04 | Explicit replacement scope |
| SR-05 | Effective time |
| SR-06 | Authority permitting supersession |
| SR-07 | Approval record |
| SR-08 | Migration impact assessment |
| SR-09 | Review of affected dependencies |
| SR-10 | Non-overwritable supersession history |

If a material gate is missing, the relationship remains `PROPOSED_SUPERSESSION` or `UNKNOWN`, not `SUPERSEDED`.

### 5.4 Partial supersession

Partial supersession must state the exact portion replaced. The source-defined relationship outcomes are:

- `SUPERSEDES_FULL`
- `SUPERSEDES_PARTIAL`
- `SUPERSEDES_CONDITIONALLY`
- `SUPERSESSION_PROPOSED`
- `SUPERSESSION_REJECTED`

A partial replacement must not be represented as full supersession. No source invariant is renamed, merged or declared superseded by this reconstruction.

## 6. Normative Conflict Register

The source names this record set `NCR` — Normative Conflict Register. The categories and lifecycle below are proposals, not a verified operational register.

### 6.1 Conflict categories

| ID | Category | Description |
|---|---|---|
| NC-01 | Authority conflict | Multiple documents or actors claim incompatible approval authority. |
| NC-02 | Semantic conflict | Invariants impose incompatible conditions. |
| NC-03 | Scope conflict | Rules apply to overlapping or inconsistent scopes. |
| NC-04 | Temporal conflict | Effective dates or temporal applicability are incompatible. |
| NC-05 | State-transition conflict | State machines permit incompatible transitions. |
| NC-06 | Evidence conflict | Evidence admissibility requirements differ incompatibly. |
| NC-07 | Verdict conflict | Audit oracles produce incompatible verdicts. |
| NC-08 | Recovery conflict | Recovery rules conflict with decision or Closure controls. |
| NC-09 | Version conflict | Applicable schema or normative version cannot be established. |
| NC-10 | Qualification conflict | Acceptance or qualification criteria are incompatible. |

### 6.2 Severity

| Level | Meaning | Required handling |
|---|---|---|
| C0 | No material impact | Record and retain rationale. |
| C1 | Formal/editorial impact | Review and document. |
| C2 | Partial-scope impact | Contain affected scope; assess dependencies. |
| C3 | Material decision impact | Block affected qualification scope. |
| C4 | Authority, integrity or Closure impact | Block all dependent scope pending authorized resolution. |

Severity is based on impact, not conflict count. A single authority conflict can be more serious than many editorial discrepancies.

### 6.3 Lifecycle

`DETECTED → REGISTERED → CLASSIFIED → IMPACT_ASSESSED → RESOLUTION_PROPOSED → INDEPENDENT_REVIEW → AUTHORITY_APPROVAL → RESOLVED`

Permitted exception states: `BLOCKED`, `REJECTED`, `UNRESOLVED`, `REOPENED`, `SUPERSEDED`.

No direct transition from DETECTED to RESOLVED is permitted. Resolved conflicts remain in the historical register; resolution does not erase the original conflict.

### 6.4 Resolution principles

1. Do not prefer the newest rule solely because it is newer.
2. Do not prefer a longer or more detailed document without authority evidence.
3. Do not substitute majority vote for competent authority.
4. A passing test does not resolve a normative conflict.
5. Do not select the most convenient rule to enable qualification.
6. Preserve conflict history, evidence and the resolution rationale.
7. Define the resolution's scope and effective time.
8. If a conflict affects a decision or Closure, trigger the applicable v4.6 impact/revalidation controls.

### 6.5 Illustrative relationship (not an adjudication)

A rule prohibiting Closure activation while evidence is UNKNOWN and a recovery rule permitting restoration of a last-known ACTIVE snapshot may be complementary if restoration is distinguished from Closure reconfirmation. The proposed guard is:

```text
RESTORED_CLOSURE_STATE != AUTOMATICALLY_REACTIVATED
```

This example demonstrates that apparent conflict may arise from ambiguous scope or terminology. It does not authorize changing either source invariant.

## 7. Qualification Evidence Ledger (QEL)

### 7.1 Purpose and evidence chain

The QEL connects governance and normative requirements to reproducible qualification evidence:

```text
GOVERNANCE AUTHORITY
  -> NORMATIVE BASELINE
  -> REQUIREMENT
  -> INVARIANT
  -> TEST SPECIFICATION
  -> TEST EXECUTION
  -> EXECUTION EVIDENCE
  -> INDEPENDENT VERDICT
  -> QUALIFICATION DECISION
```

Every edge must have a resolvable reference. Free-text assertions cannot replace traceable records.

### 7.2 QEL record

```text
qel_record_id
baseline_id
requirement_id
invariant_id
invariant_version
test_spec_id
test_spec_version
execution_id
environment_manifest_ref
input_manifest_ref
evidence_refs[]
oracle_version
verdict_id
independent_review_ref
approval_ref
qualification_scope
qualification_status
known_exceptions[]
```

### 7.3 Evidence classes

| Class | Evidence type |
|---|---|
| QE-01 | Normative source |
| QE-02 | Requirement mapping |
| QE-03 | Invariant definition |
| QE-04 | Test specification |
| QE-05 | Test execution log |
| QE-06 | Environment manifest |
| QE-07 | Input/output artifact |
| QE-08 | Integrity verification |
| QE-09 | Independent review |
| QE-10 | Approval and qualification receipt |

Each evidence item must carry source, version, scope and provenance. A screenshot of a result does not replace an execution manifest where reproducibility is required.

### 7.4 Evidence completeness

Proposed predicate:

`QEC = N ∧ R ∧ I ∧ T ∧ X ∧ E ∧ V ∧ A`

Where:
- N: valid normative baseline.
- R: requirements identified for the declared scope.
- I: invariants linked to requirements.
- T: approved test specifications linked to invariants.
- X: valid execution evidence exists.
- E: evidence provenance and integrity verified.
- V: verdict bound to the applicable oracle and baseline.
- A: independent review and required approval are valid.

If any component is FALSE, UNKNOWN or BLOCKED, QEC is not TRUE.

Evidence gaps:
- EG-01 requirement without invariant.
- EG-02 invariant without test.
- EG-03 test without execution.
- EG-04 execution without input manifest.
- EG-05 evidence without provenance.
- EG-06 verdict without oracle version.
- EG-07 missing independent review.
- EG-08 missing approval.
- EG-09 inconsistent scope.
- EG-10 unresolved conflict.

## 8. Baseline Change Control

### 8.1 Change categories

| ID | Category |
|---|---|
| BC-01 | Editorial correction |
| BC-02 | Clarification |
| BC-03 | Requirement extension |
| BC-04 | Invariant modification |
| BC-05 | Invariant supersession |
| BC-06 | State-machine change |
| BC-07 | Test-specification change |
| BC-08 | Authority-policy change |
| BC-09 | Evidence-admissibility change |
| BC-10 | Qualification-criteria change |

### 8.2 Change impact record

```text
change_id
source_baseline_id
target_baseline_id
change_category
reason
affected_objects[]
affected_invariants[]
affected_tests[]
affected_verdicts[]
affected_decisions[]
affected_closures[]
migration_plan
backward_compatibility
temporal_effect
authority_ref
approval_ref
```

### 8.3 Change-control invariants

- An ACTIVE baseline must not be edited in place.
- A change proposal has no normative effect before required approval.
- No automatic retroactive application.
- Every change identifies its affected scope.
- Historical verdicts must not be overwritten.
- Affected decisions and Closure pass the applicable v4.6 impact/revalidation controls.
- Existing recovery packages retain their original baseline references.
- Unknown impact remains UNKNOWN and blocks affected scope.

## 9. Normative Baseline Freeze Procedure

| Step | Activity | Output |
|---|---|---|
| FZ-01 | Inventory all source documents | Document Inventory |
| FZ-02 | Inventory invariants and versions | Invariant Registry Snapshot |
| FZ-03 | Identify document dependencies | Normative Dependency Graph |
| FZ-04 | Reconcile cross-version rules | Reconciliation Matrix |
| FZ-05 | Register all conflicts | Conflict Register |
| FZ-06 | Assess downstream impact | Impact Assessment |
| FZ-07 | Conduct independent review | Review Report |
| FZ-08 | Obtain competent authority approval | Approval Record |
| FZ-09 | Freeze exact approved content and create manifest | Baseline Freeze Manifest |

### 9.1 Freeze manifest

```text
freeze_manifest_id
baseline_id
baseline_version
document_inventory_digest
invariant_registry_digest
dependency_graph_digest
conflict_register_digest
reconciliation_matrix_digest
review_report_ref
approval_record_ref
freeze_timestamp
timestamp_source
frozen_by
manifest_integrity_digest
```

The manifest must identify the exact content frozen. A post-freeze digest mismatch requires investigation; the digest must not be silently refreshed to preserve the appearance of an unchanged baseline.

### 9.2 Exception classes

- `ACCEPTED_LIMITATION`: limitation accepted by competent authority.
- `DEFERRED_CONFLICT`: conflict deferred but remains visible and scoped.
- `OUT_OF_SCOPE`: explicitly excluded from the baseline scope.
- `UNRESOLVED_BLOCKER`: unresolved issue preventing activation/qualification in affected scope.

An exception cannot waive a mandatory condition without explicit authority.

## 10. Conflict Resolution Engine Specification

The engine is an analysis aid, not an authority.

**Inputs:** baseline candidate, invariant registry, dependency graph, conflict register, authority records.

**Algorithm:**
1. Verify source identity and versions.
2. Verify authority and approval scope.
3. Compare semantic meaning.
4. Compare scope and effective time.
5. Classify relationship.
6. Assess downstream impact.
7. Propose a resolution.
8. Obtain independent review.
9. Obtain required authority approval.
10. Record resolution while preserving history.

**Outputs:** `RESOLVED`, `PARTIALLY_RESOLVED`, `UNRESOLVED`, or `BLOCKED`.

The engine must not decide which document has superior authority when authority is unknown, remove an invariant, restore a decision's validity, activate Closure, or approve qualification.

## 11. Adversarial Test Suite v4.9

**36 proposed test cases. These are specifications, not execution results.**

### Group A — Baseline Integrity

| ID | Test | Expected result |
|---|---|---|
| N49-01 | Change a file after freeze | Digest mismatch |
| N49-02 | Document inventory missing | BLOCKED |
| N49-03 | Baseline has no invariant registry | BLOCKED |
| N49-04 | Approval bound to wrong version | Not activated |
| N49-05 | Freeze manifest lacks dependency graph | Incomplete |
| N49-06 | Two incompatible baselines claim ACTIVE in same scope | Conflict |
| N49-07 | Baseline has expired | Not applicable as current baseline |
| N49-08 | Freeze performed by unauthorized actor | Rejected |

### Group B — Invariant Reconciliation

| ID | Test | Expected result |
|---|---|---|
| N49-09 | Same invariant name, different semantics | Not identical |
| N49-10 | Extension incorrectly labelled supersession | Reject classification |
| N49-11 | Partial supersession treated as full | Fail |
| N49-12 | Supersession lacks approval | Proposed only |
| N49-13 | Effective-time conflict | Unresolved |
| N49-14 | Authority conflict | Blocked |
| N49-15 | Duplicate invariant | Duplicate relationship |
| N49-16 | Scope cannot be determined | UNKNOWN |

### Group C — Conflict Resolution

| ID | Test | Expected result |
|---|---|---|
| N49-17 | Conflict deleted after resolution | History-preservation violation |
| N49-18 | Conflict resolved by majority vote | Reject |
| N49-19 | Conflict resolved by newest rule | Reject if authority absent |
| N49-20 | Resolution lacks impact assessment | Blocked |
| N49-21 | Resolution lacks independent review | Independence unproven |
| N49-22 | Material conflict remains | Qualification blocked |
| N49-23 | Resolution changes Closure | Trigger impact review |
| N49-24 | Unauthorized retroactive resolution | Reject |

### Group D — Qualification Evidence Ledger

| ID | Test | Expected result |
|---|---|---|
| N49-25 | Requirement has no invariant | Evidence gap |
| N49-26 | Invariant has no test | Incomplete |
| N49-27 | Test has no execution record | Not executed |
| N49-28 | Execution lacks input manifest | Insufficient evidence |
| N49-29 | Verdict lacks oracle version | UNKNOWN |
| N49-30 | Verdict has no evidence reference | Invalid binding |
| N49-31 | Qualification lacks approval | Not authorized |
| N49-32 | QEL contains orphan reference | Referential-integrity failure |

### Group E — Baseline Change Control

| ID | Test | Expected result |
|---|---|---|
| N49-33 | Directly edit ACTIVE baseline | Reject |
| N49-34 | Change proposal has no approval | No effect |
| N49-35 | Rule change omits DEC/CLO impact assessment | Blocked |
| N49-36 | Reopen superseded baseline | Create a new versioned process; preserve history |

## 12. Global Normative Invariants

**24 proposed invariants; not approved and not frozen.**

| ID | Invariant |
|---|---|
| NBI-01 | Every normative object has an identity. |
| NBI-02 | Every normative object has a version. |
| NBI-03 | Every baseline has a declared scope. |
| NBI-04 | Freeze does not imply approval. |
| NBI-05 | Approval is bound to the exact baseline version. |
| NBI-06 | An ACTIVE baseline has an effective time. |
| NBI-07 | An ACTIVE baseline is not edited directly. |
| NBI-08 | A newer rule is not automatically preferred. |
| NBI-09 | A more detailed document is not automatically preferred. |
| NBI-10 | Semantic equivalence must be demonstrated. |
| NBI-11 | Scope equivalence must be checked. |
| NBI-12 | Temporal equivalence must be checked. |
| NBI-13 | Supersession requires competent authority. |
| NBI-14 | Partial supersession declares its exact scope. |
| NBI-15 | Every conflict has a record. |
| NBI-16 | Conflict history is not deleted. |
| NBI-17 | Unresolved material conflicts block affected scope. |
| NBI-18 | Resolution requires impact assessment. |
| NBI-19 | Resolution requires appropriate approval. |
| NBI-20 | Qualification evidence has provenance. |
| NBI-21 | Every verdict is bound to a normative version. |
| NBI-22 | Every qualification claim has an evidence chain. |
| NBI-23 | Every baseline change has a change record. |
| NBI-24 | A baseline is not activated without authority. |

## 13. Qualification Block Predicate

Proposed control predicate:

`QB = N ∧ C ∧ S ∧ Q ∧ I`

Where:
- N: valid normative baseline.
- C: no unresolved material conflict in the declared scope.
- S: supersession has been verified.
- Q: QEL is complete.
- I: independent review meets its requirements.

If any component is FALSE, UNKNOWN or BLOCKED, qualification must not proceed in the affected scope.

Even `QB = TRUE` only makes the package eligible for qualification consideration; it does not itself create a qualification decision.

## 14. Cross-Version Reconciliation Scope

| Version | Design focus | Reconciliation question |
|---|---|---|
| v4.0 | Decision-to-evidence traceability | Is every decision traceable end to end? |
| v4.1 | Canonical ledger | Are identities and references consistent? |
| v4.2 | Adversarial verification | Can forgery and manipulation be detected? |
| v4.3 | Normative audit oracle | Are rules and verdicts bound to the correct version? |
| v4.4 | Evidence custody | Is evidence provenance continuous? |
| v4.5 | Admissibility and authority | Are evidence and authority valid? |
| v4.6 | Decision reliance | Are decision and Closure impacts handled? |
| v4.7 | Recovery | Is history preserved through recovery? |
| v4.8 | Resilience | Is resilience supported by controlled evidence? |
| v4.9 | Normative baseline | Is the applicable baseline controlled and independently reviewable? |

Four non-tradeable principles:
1. Do not trade historical integrity for recovery convenience.
2. Do not trade authority validity for speed.
3. Do not trade evidence sufficiency for a higher test-PASS rate.
4. Do not trade Closure validity for an ACTIVE system state.

**Important:** This table defines reconciliation scope; it does not establish that reconciliation has been completed.

## 15. Acceptance Criteria

| Gate | Acceptance criterion |
|---|---|
| AC-01 | Normative Baseline Registry exists. |
| AC-02 | Baseline lifecycle is defined. |
| AC-03 | Freeze contract is defined. |
| AC-04 | Cross-version invariant reconciliation exists. |
| AC-05 | Supersession audit exists. |
| AC-06 | Partial-supersession rules are defined. |
| AC-07 | Normative Conflict Register exists. |
| AC-08 | Conflict severity model is defined. |
| AC-09 | Conflict-resolution lifecycle is defined. |
| AC-10 | Qualification Evidence Ledger exists. |
| AC-11 | Evidence-completeness predicate is defined. |
| AC-12 | Baseline change control is defined. |
| AC-13 | Freeze manifest is defined. |
| AC-14 | Conflict Resolution Engine specification exists. |
| AC-15 | 36 v4.9 test cases are specified. |
| AC-16 | 24 v4.9 normative invariants are specified. |
| AC-17 | Qualification Block Predicate is defined. |
| AC-18 | Cross-version reconciliation is documented. |
| AC-19 | Exception register is defined. |
| AC-20 | No automatic qualification path exists. |

These criteria define design expectations. Acceptance requires checking actual artifacts and evidence; the presence of this table does not mean any criterion has passed.

## 16. Open Risks

| ID | Risk | Required next action |
|---|---|---|
| OR-49-01 | No verified normative document inventory | Inventory repository and source records |
| OR-49-02 | Authority for all documents not established | Map authority and approval evidence |
| OR-49-03 | Semantic reconciliation not completed | Independent semantic comparison |
| OR-49-04 | Supersession approvals not evidenced | Audit approval records |
| OR-49-05 | No verified operational conflict register | Discover and register conflicts |
| OR-49-06 | No QEL built from execution evidence | Establish evidence ledger from actual runs |
| OR-49-07 | No actual freeze manifest | Controlled freeze exercise after approval |
| OR-49-08 | Historical-verdict policy unresolved | Obtain authorized policy decision |
| OR-49-09 | Qualification authority not identified | Governance decision |
| OR-49-10 | Independent baseline review not performed | Commission independent review |

## 17. Current Reconstruction Findings and Containment

The repository currently contains the dedicated reconstruction PRs for v4.0–v4.9: #114–#119 and #121–#124; PR #120 is a separate v4.0–v4.9 lineage/audit artifact. The PR metadata snapshot checked for this addendum shows these PRs OPEN / DRAFT / UNMERGED. These are new documentary reconstructions; they do not prove that historical source versions existed as original GitHub commits or were approved.

### 17.1 Source-verified identifier collisions and numbering conflicts

The following are source-level findings, not adjudications. The collision or inconsistency is recorded; canonical namespace ownership, precedence and supersession remain unresolved.

| Class | Source ranges | Source-defined meanings | Disposition |
|---|---|---|---|
| Invariant ID reuse | v4.1 `RI-01–RI-16`; v4.7 `RI-01–RI-24` | Referential Integrity vs Global Recovery Invariants | Exact identifier overlap and semantic difference SOURCE-VERIFIED; canonical resolution OPEN / UNKNOWN. |
| Test ID reuse | v4.2 `CC-01–CC-07`; v4.4 `CC-01–CC-05` | Concurrent Consistency tests vs Evidence Custody tests | `CC-01–CC-05` overlap with different scenarios; SOURCE-VERIFIED. |
| Invariant ID reuse | v4.2 `CCI-01–CCI-05`; v4.4 `CCI-01–CCI-10` | Concurrent Consistency invariants vs Custody Continuity invariants | `CCI-01–CCI-05` overlap with different meanings; SOURCE-VERIFIED. |
| Prefix-family ambiguity | v4.2 `GAI-01–GAI-24`; v4.5 `GAI-451–GAI-474` | Global Audit Invariants vs Global Admissibility Invariants | No numeric overlap; shared GAI family ownership/registry rules NOT ESTABLISHED. |
| Intra-version namespace reuse | v4.6 event catalogue `CE-01–CE-14`; v4.6 test slots `CE-01–CE-05` | Change Event category IDs vs Change Event test IDs | Same labels used for different object classes; source does not define disambiguating namespace. |
| Intra-version range inconsistency | v4.6 planned concurrency tests `RC-01–RC-05`; race catalogue `RC-01–RC-07`; scenario table `RC-01–RC-03` | Planned test slots vs race-condition catalogue vs specified scenarios | Preserve all three ranges; source-level discrepancy OPEN. |

### 17.2 Source-defined test-slot completeness

| Version | Planned test slots | Individually described scenarios | Undefined / not specified |
|---|---:|---:|---:|
| v4.4 | 28 | 16 | 12 |
| v4.5 | 32 | 18 | 14 |
| v4.6 | 40 | 20 | 20 |

These are design inventories, not executions. The undefined slots remain `UNDEFINED / NOT SPECIFIED`; no scenario, fixture or expected result is to be invented to fill them. A planned ID range must not be described as an equal number of fully specified test cases.

### 17.3 Containment rules

- Do not rename, merge, re-key, assign canonical ownership, or infer supersession for any reused identifier without the authoritative registry and approval lineage.
- Preserve source-defined event IDs and test IDs as separate typed records in any future registry; do not treat matching text labels as the same object.
- Keep the v4.6 RC range discrepancy visible until an authorized source-level decision resolves it.
- A test specification is not a test execution. An execution is not an independent verdict. A Draft PR is not an approval record.
- The earlier preliminary mapping of NBI/test groups to v4.0–v4.8 is a hypothesis only; it must not be treated as verified traceability.

### Required relationship statuses

For each source invariant and test, use explicit statuses:
`IDENTIFIED`, `MAPPED`, `PARTIALLY_MAPPED`, `UNMAPPED`, `CONFLICTED`, `UNDEFINED`, `NOT_EXECUTED`, `EXECUTED`, `INDEPENDENTLY_VERIFIED`.

### Freeze blockers

Until the source inventory, semantic reconciliation, authority/approval records, conflict register, QEL evidence and independent review are complete:
- Baseline status remains `DRAFT / NOT FROZEN`.
- Supersession remains `NOT VERIFIED`.
- QEL remains `DESIGN ONLY / NOT ESTABLISHED`.
- Independent review remains `NOT PERFORMED`.
- HPR-02 remains `FAIL / BLOCKED`.
- Implementation authorization remains `NOT GRANTED`.
- Production qualification remains `UNCHANGED`.

## 18. Required follow-on work

1. Verify each v4.0–v4.8 PR against its actual source material and commit diff.
2. Build a source-level invariant registry with immutable source references.
3. Resolve identifier collisions and semantic relationships without inventing lineage.
4. Complete requirement → invariant → test specification → execution → evidence → verdict mappings.
5. Record all unresolved conflicts and containment scope.
6. Obtain competent authority decisions where required.
7. Commission independent baseline review.
8. Only after all required gates pass, prepare a freeze candidate and manifest for explicit approval.

## 19. Status statement

**HPR-02 v4.9 is reconstructed as a design document only.**

- 36 test cases: specified, not executed.
- 24 normative invariants: proposed, not approved.
- 10 conflict categories: specified, not fully instantiated in a verified register.
- 20 acceptance criteria: specified, not demonstrated as passed.
- Normative baseline: NOT FROZEN.
- Cross-version reconciliation: INCOMPLETE.
- Supersession audit: NOT VERIFIED.
- QEL: DESIGN ONLY.
- Independent baseline review: NOT PERFORMED.
- Implementation authorization: NOT GRANTED.
- Production qualification: UNCHANGED.

**No baseline approval, freeze, implementation permission, production qualification or Closure activation is created by this document or its GitHub commit.**
