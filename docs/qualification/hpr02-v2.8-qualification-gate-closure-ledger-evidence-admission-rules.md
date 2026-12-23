# HPR-02 v2.8 — Qualification Gate Closure Ledger & Evidence Admission Rules

**Status:** Proposal for owner review; non-normative; not approved  
**Workstream:** HPR-02  
**Version:** 2.8  
**Predecessor:** v2.7 Qualification Claim Boundary & Residual Risk Register  
**Baseline main SHA at branch creation:** `54528cc62e63746c294f1ddd9631a57ecf3d7aae`

## 1. Purpose

This document proposes a controlled ledger for determining whether an HPR-02 qualification gate is:

- **NOT ASSESSED** — no admissible assessment package has been reviewed;
- **BLOCKED** — a prerequisite, decision, authority, or required evidence is missing or unresolved;
- **EVIDENCE SUBMITTED** — candidate evidence has been identified but not yet admitted;
- **IN REVIEW** — an authorized review is actively evaluating an admitted package;
- **SATISFIED (PROVISIONAL)** — the stated gate criteria appear met within the reviewed scope, pending required owner disposition;
- **CLOSED** — the gate has been formally closed by the verified authority under an approved process;
- **REOPENED** — new evidence, contradiction, scope change, defect, or expiry invalidates a prior closure.

These are proposed ledger states, not currently approved project statuses. The document does not declare any existing gate closed.

The purpose is to prevent a document, workflow status, digest, test result, or unsupported assertion from being mistaken for gate closure. Each gate must have explicit entry criteria, admissible evidence, exclusions, review authority, closure record, and reopening triggers.

## 2. Current governance baseline

The following is carried forward without change:

- HPR-02 overall status: **FAIL / BLOCKED**.
- ODR-01 through ODR-09: proposals; none approved.
- NDP-01 through NDP-08: proposals; none approved.
- PRs #93–#100: independent Draft PRs; none is merged by this work.
- Owner identity, decision authority, and authoritative approval channel: not established.
- Independent external observer E5: not established.
- Reviewer independence and reproducible review package: not established.
- Complete authoritative obligation inventory: not established.
- Complete preservation proof chain: not established.
- Durability under named failure models: not established.
- Finalization/post-finalization telemetry policy: conflicted.
- No residual risk is accepted by this document.

A proposed gate ledger cannot manufacture authority. Until the owner and approval channel are verified, the states “SATISFIED (PROVISIONAL)” and “CLOSED” cannot be assigned as authoritative project outcomes.

## 3. Gate record model

Each gate record should contain, at minimum:

| Field | Requirement |
|---|---|
| `gate_id` | Stable, unique gate identifier. |
| `gate_name` | Short descriptive name. |
| `gate_version` | Version of the criteria applied. |
| `gate_state` | One of the proposed states in Section 1. |
| `scope` | Exact environment, lifecycle, artifacts, and claim boundary. |
| `entry_criteria` | Preconditions that must be satisfied before assessment. |
| `obligations` | Authoritative obligation IDs covered by the gate. |
| `evidence_manifest` | Exact evidence references, digests where applicable, and source metadata. |
| `admission_decisions` | Per-evidence accept/reject/defer decision and rationale. |
| `exclusions` | Evidence and claims explicitly not covered. |
| `dependencies` | Upstream gate and decision IDs. |
| `review_record` | Reviewer identity, authority, independence basis, findings, and date. |
| `owner_disposition` | Authorized decision, approval reference, and scope. |
| `closure_record` | Closure basis, exact version, evidence snapshot, authority, and timestamp. |
| `reopen_triggers` | Events or changes that invalidate or require reassessment. |

No field name in this proposal authorizes a schema change. The record model is conceptual until approved through the project's decision process.

## 4. Evidence admission rules

Evidence admission is a gate-specific decision. The existence of an artifact does not imply admissibility.

### 4.1 Minimum admission checks

Before evidence is admitted for a claim or gate, the reviewer should assess:

1. **Identity:** Is the exact artifact or record uniquely identified?
2. **Integrity:** Are the exact bytes and any digest available and consistent?
3. **Provenance:** Is the origin and chain of custody known to the required level?
4. **Authority:** Is the source authorized to assert the fact being claimed?
5. **Scope:** Does the evidence cover the relevant environment, event, lifecycle, and failure model?
6. **Temporal relevance:** Was it produced within the applicable version and review period?
7. **Completeness:** Are all required records present, including explicit treatment of missing or empty sets?
8. **Semantic validity:** Does the content actually establish the claimed property rather than merely contain a label?
9. **Independence:** Is the observer independent to the degree required, with common-mode risks documented?
10. **Reproducibility:** Can an authorized reviewer reproduce the assessment from the supplied package?
11. **Normative applicability:** Does an approved requirement define this evidence as sufficient?
12. **Contradictions:** Are there conflicting records, policies, or decisions that prevent admission?

A failed or unknown check must be recorded. Unknown is not equivalent to pass.

### 4.2 Evidence disposition

Each evidence item should receive one explicit proposed disposition:

- **ADMIT:** Meets all applicable admission criteria for the stated claim and scope.
- **ADMIT-WITH-LIMITATION:** Admissible only for a narrower, explicitly stated claim.
- **DEFER:** Potentially relevant, but a prerequisite or clarification is missing.
- **REJECT:** Fails an applicable admission criterion or is inapplicable.
- **CONFLICTED:** Contradicted by another applicable record or unresolved normative rule.
- **NOT-ASSESSED:** No authorized assessment has been performed.

An evidence item may be admitted for one claim and rejected or limited for another. Admission never implies that the entire gate is satisfied.

### 4.3 Non-substitution rules

The following substitutions are prohibited unless an approved normative rule explicitly permits them:

- workflow SUCCESS for obligation coverage;
- a digest for provenance or semantic truth;
- artifact existence for preservation proof;
- same-trust-domain tools for independent observation;
- a bounded synthetic test for production or durability claims;
- a draft decision document for owner approval;
- a zero-count manifest for proof that no obligations exist;
- risk acceptance for missing evidence or a false claim;
- a review-ready package for completed independent review.

## 5. Proposed qualification gate ledger

The ledger below is an initial control map. It is deliberately conservative and does not assert that every possible HPR-02 requirement has been identified. The authoritative obligation inventory is itself a blocking prerequisite.

| Gate ID | Gate | Entry criteria / required evidence | Exclusion / key dependency | Current proposed state |
|---|---|---|---|---|
| QG-00 | Governance and decision authority | Verified owner identity, decision authority, approval channel, decision-record rules. | No inferred owner or informal approval. Depends on governance decisions. | BLOCKED |
| QG-01 | Normative decision baseline | Approved, internally consistent ODR/NDP decisions with version and supersession rules. | Draft PRs are not approval. ODR-07 conflict must be resolved. | BLOCKED |
| QG-02 | Obligation inventory completeness | Authoritative complete obligation inventory, stable identities/cardinality, explicit empty-set semantics where applicable. | 0/9 satisfied is not an empty inventory. Depends on ODR-06 and NDP-01/02. | BLOCKED |
| QG-03 | Requirement-to-evidence traceability | Every in-scope obligation mapped to exact evidence and acceptance criterion; unmapped items visible. | A mapping proposal alone is not evidence. Depends on QG-02 and approved identity model. | BLOCKED |
| QG-04 | Evidence source authority and provenance | Qualified source registry, exact references, provenance/chain-of-custody basis, scope and authority. | Digest alone is insufficient. Depends on ODR-03 and approved source authority rules. | BLOCKED |
| QG-05 | Evidence integrity and semantic admission | Exact bytes/digests where applicable, semantic checks, applicability, contradictions and admission dispositions. | Byte integrity does not establish truth or completeness. Depends on QG-04. | BLOCKED |
| QG-06 | Lifecycle event and preservation proof | Approved event/proof semantics, complete linked lifecycle records, preservation applicability and evidence. | Artifact existence or isolated event labels are insufficient. Depends on ODR-01/08/09 and NDP-03/04. | BLOCKED |
| QG-07 | Cleanup disposition safety | Approved cleanup authorization/preconditions and explicit preserved/not-applicable/separately-authorized disposition with proof. | No cleanup action is authorized by this ledger. Depends on NDP-05 and preservation semantics. | BLOCKED |
| QG-08 | Durability and failure-model qualification | Approved failure models/tiers and evidence for each claimed durability property. | Run #5 synthetic FUSE correlation result does not prove power-loss or production durability. Depends on ODR-02 and NDP-06. | BLOCKED |
| QG-09 | Independent observation and reviewer qualification | Defined independence model, qualified external observer where required, independent reviewer and reproducible package. | Shared hosted runner trust domain is not E5 independence. Depends on QG-04 and governance. | BLOCKED |
| QG-10 | Finalization and post-finalization telemetry | Owner-resolved finalization boundary, event classes, package membership and later telemetry handling. | ODR-07 conflict remains unresolved. Depends on NDP-07. | BLOCKED |
| QG-11 | Cross-stage receipt and atomicity | Approved Stage A manifest → Stage B receipt → Final Result linkage, retry/idempotency/atomicity semantics and evidence. | No assumed transaction semantics. Depends on NDP-08 and upstream identity decisions. | BLOCKED |
| QG-12 | End-to-end closure and qualification decision | All mandatory gates closed, exceptions and residual risks explicitly dispositioned, complete decision/evidence snapshot and authorized final decision. | No aggregate pass from partial gate success. Depends on all mandatory gates and verified owner. | BLOCKED |

The gate IDs are proposed identifiers only. Their order is a dependency-oriented review aid, not a certified execution sequence or a normative declaration that the dependency graph is acyclic.

## 6. Gate closure protocol

A gate should move through the following controlled stages:

1. **Register:** Create a versioned gate record with scope, criteria, obligations, dependencies, and owner.
2. **Establish prerequisites:** Verify that upstream decisions and gates are closed or explicitly handled under an approved exception.
3. **Submit evidence:** Reference immutable evidence objects; do not copy or rewrite historical artifacts to make them fit.
4. **Admit evidence:** Record per-item dispositions and reasons under Section 4.
5. **Assess criteria:** Evaluate every criterion against the admitted evidence; record pass, fail, blocked, or not applicable with rationale.
6. **Independent review:** Obtain the level of reviewer independence required by the approved policy.
7. **Owner disposition:** Obtain an explicit decision from the verified authority.
8. **Close:** Create a closure record bound to the exact gate version, scope, criteria, evidence snapshot, review record, and decision reference.
9. **Monitor:** Apply reopening triggers and preserve subsequent telemetry according to the approved finalization policy.

This is a proposed protocol. No stage is currently authorized merely because it appears here.

## 7. Closure invariants

The following invariants are proposed for owner approval:

- **GCI-01 — No evidence, no closure:** A gate cannot close without evidence for every mandatory criterion.
- **GCI-02 — No authority, no authoritative closure:** A closure decision requires a verified authorized decision-maker and approval channel.
- **GCI-03 — Scope binding:** Closure applies only to the exact recorded scope and version.
- **GCI-04 — Evidence binding:** Closure references an immutable evidence snapshot; later changes do not silently alter the historical closure basis.
- **GCI-05 — No implicit inheritance:** An upstream gate's closure does not close a dependent gate.
- **GCI-06 — No aggregate substitution:** A successful subset cannot stand in for all mandatory gates.
- **GCI-07 — Unknown is not pass:** Missing, ambiguous, or unreviewed evidence cannot satisfy a criterion.
- **GCI-08 — Conflict blocks affected closure:** An unresolved contradiction affecting a criterion blocks that gate.
- **GCI-09 — Limited admission remains limited:** Evidence admitted with limitations cannot support broader claims.
- **GCI-10 — Risk acceptance is separate:** Accepted residual risk does not convert an unmet factual criterion into a satisfied one.
- **GCI-11 — Reopening is explicit:** New contradictory evidence, scope changes, expired assumptions, or defects trigger reassessment.
- **GCI-12 — History is immutable:** A closure record is not overwritten; corrections and supersessions are appended with traceable references.

These invariants are proposals, not approved schema or runtime rules.

## 8. Reopening and invalidation triggers

A previously closed gate should be flagged for reassessment if any of the following occurs:

- new evidence contradicts a previously admitted item;
- a source is found to be unauthorized, compromised, or outside the accepted trust boundary;
- a digest mismatch or artifact identity collision is discovered;
- the applicable requirement, schema, runtime, workflow, environment, or scope changes;
- a previously hidden obligation or missing evidence item is discovered;
- a reviewer independence or reproducibility defect is identified;
- a normative decision is superseded, revoked, or found to be invalid;
- a residual-risk acceptance expires or its assumptions no longer hold;
- a finalization/telemetry event violates the approved policy;
- the closure package cannot be reproduced from its recorded references.

Reopening does not delete or rewrite the original closure record. It creates a linked reassessment record and preserves the historical decision.

## 9. Gate-specific evidence admission cautions

### QG-00 / QG-01 — Governance and normative baseline

A document marked Draft, a discussion comment, or a proposed decision matrix is not an approved normative decision. Admission requires evidence of the decision-maker's authority, the exact decision, its scope, effective version, and any supersession relationship.

### QG-02 / QG-03 — Inventory and traceability

A coverage percentage is meaningful only against an authoritative denominator. The inventory must define obligation identity, cardinality, applicability, and the handling of justified empty sets. A test identifier or a field named `test_requirement` cannot by itself establish completeness.

### QG-04 / QG-05 — Source authority and admission

A source must be authoritative for the specific fact asserted. Evidence should be assessed for origin, integrity, scope, semantic meaning, and common-mode failure. A platform-generated digest or status is not independent corroboration of the underlying event.

### QG-06 / QG-07 — Preservation and cleanup

The lifecycle chain must distinguish authorization, action/event, observation, preservation proof, and final disposition. Cleanup must not be inferred from absence of an artifact. No cleanup operation is authorized by this document.

### QG-08 — Durability

Each durability claim must name the failure model, storage boundary, acknowledgement point, recovery expectation, and acceptance criterion. A test under one failure model cannot be generalized to another without evidence.

### QG-09 — Independence

Independence must be demonstrated by architecture and control separation, not tool count or labels. The reviewer package must make it possible to reproduce the exact assessment without relying solely on the same producer trust domain.

### QG-10 / QG-11 — Finalization and cross-stage receipt

The package boundary, permitted telemetry, event identity, atomicity, retry, and idempotency semantics must be approved before evidence can be admitted as proof of those properties. Conflicting proposals block affected closure.

### QG-12 — End-to-end decision

The final decision must enumerate mandatory gates, closed gate records, exclusions, unresolved risks, deviations, and the exact evidence snapshot. “All documents completed” is not an acceptance criterion.

## 10. Proposed closure record template

The following is a review template only; it is not a schema declaration.

| Field | Value to be supplied by authorized process |
|---|---|
| Gate ID / version | [stable ID and criteria version] |
| Scope | [environment, lifecycle, artifact set, claim boundary] |
| Obligations covered | [authoritative obligation IDs] |
| Criteria results | [criterion-by-criterion outcome and rationale] |
| Evidence snapshot | [immutable references, digests, source metadata] |
| Evidence dispositions | [ADMIT / ADMIT-WITH-LIMITATION / DEFER / REJECT / CONFLICTED / NOT-ASSESSED] |
| Exclusions | [explicit non-covered claims and evidence] |
| Dependencies | [upstream gate and decision references] |
| Reviewer | [verified identity, authority, independence basis] |
| Findings | [issues, limitations, contradictions] |
| Owner decision | [decision, scope, approval reference] |
| Residual risks | [risk IDs, acceptance status, expiry/review triggers] |
| Closure timestamp | [authoritative timestamp] |
| Reopen triggers | [specific conditions and monitoring owner] |
| Supersedes / reopens | [prior record references, if applicable] |

A blank, incomplete, or unverified field must not be silently treated as satisfied.

## 11. Current ledger assessment

Based on the carried-forward project status, all gates QG-00 through QG-12 are currently proposed as **BLOCKED**. This is a conservative planning assessment, not a fresh evidence audit.

Reasons include:

- no verified decision authority or approval channel;
- no approved normative ODR/NDP baseline;
- no established complete obligation inventory;
- no established end-to-end preservation proof chain;
- no approved durability failure-model contract or corresponding evidence;
- no established independent external observer or reviewer independence;
- unresolved finalization/telemetry conflict;
- unresolved cross-stage atomicity, retry, and idempotency semantics.

Run #5 remains a bounded reported result only. It does not satisfy the gates above by itself.

## 12. Non-authorization and preservation constraints

This document authorizes none of the following:

- tests, probes, workflow dispatch, fault injection, or environment changes;
- artifact retrieval, mutation, replacement, deletion, or cleanup;
- external observer procurement or evidence collection;
- schema, validator, runtime, workflow, fixture, installer, updater, uninstaller, or cleanup implementation;
- owner decisions, normative approval, risk acceptance, gate closure, merge, or qualification status change.

The document is additive and proposal-only. Historical artifacts and PRs #93–#100 must remain untouched. Any future activity requires separate explicit authorization and must follow the project's preservation-first, reversible, least-privilege rules.

## 13. Exit criteria for this documentation step

The v2.8 documentation step is complete when:

- a proposed gate ledger is recorded with explicit blocking states;
- evidence admission rules distinguish identity, integrity, provenance, authority, scope, completeness, semantics, independence, and reproducibility;
- closure and reopening rules are explicit;
- gate-specific exclusions and dependencies are visible;
- the closure record template binds decisions to exact scope and evidence;
- no gate is represented as closed without verified authority and admissible evidence;
- the artifact is submitted as a separate Draft PR.

Completion of v2.8 does not close any gate, approve ODR/NDP, accept residual risk, authorize implementation, or qualify HPR-02.

---

**Current conclusion:** HPR-02 remains **FAIL / BLOCKED**. The gate ledger is a proposed control framework; every listed gate remains blocked pending approved normative decisions, authoritative and admissible evidence, required independent review, and verified owner disposition.
