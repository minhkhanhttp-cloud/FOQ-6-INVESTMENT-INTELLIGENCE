# HPR-02 NDP Resolution and Contract Consistency Review v0.1

**Status:** Read-only review; non-normative; owner decisions remain OPEN.
**Scope:** Cross-document review of PR #71 (NDP), PR #73 (validator gap audit), and PR #75 (v0.2 normative contract draft), with dependencies on PR #64, #67, #69, #70, #72 and #74.
**Safety boundary:** Documentation only. No schema, validator, runtime, workflow, migration, fixture, filesystem, cleanup, or test changes are authorized. Runs #2–#5 and all existing evidence artifacts remain untouched.

## 1. Executive disposition

This review distinguishes (a) technical convergence in the documents from (b) an owner-approved normative decision. None of NDP-01..08 is considered owner-approved by this review.

| NDP | Subject | Cross-document finding | Review disposition |
|---|---|---|---|
| NDP-01 | Test requiredness | PR #73 confirms `test_requirement` already exists in PR #67 v0.1 schema and is consumed by the validator. PR #75 explicitly preserves that existing field and semantics. PR #71's “accept field” wording is therefore imprecise if read as a request to add a new schema field. | TECHNICALLY ALIGNED; owner acceptance still OPEN. Contract harmonization only; no duplicate field or v0.1 schema change. |
| NDP-02 | Cleanup decision identity | PR #71 binds `decision_id` to run/test/fixture/operation/scope. PR #75 introduces a plan-bound `obligation_id` and links decisions/actions to it. | PARTIALLY ALIGNED; define cardinality and identity relationship among obligation, decision, operation, and scope before freeze. |
| NDP-03 | Authorization/refusal | Both documents reject conflicting effective decisions and actions after refusal. PR #75 allows a possible superseded record only if auditable, but exact supersession semantics are unresolved. | PARTIALLY ALIGNED; owner decision required on supersession and effective-decision selection. |
| NDP-04 | Preservation proof | PR #71 requires event-to-capture linkage; PR #73 identifies the missing linkage; PR #75 defines a Preservation Proof bound to exact before/after captures and decision. | TECHNICAL DIRECTION ALIGNED; owner decision remains OPEN on whether a separate `fixture_preserved` event is mandatory. |
| NDP-05 | Cleanup disposition | PR #71 defines `preserved`, `not_applicable`, and `separately_authorized`. PR #75 strengthens plan-bound obligation completeness and proof requirements but does not fully standardize this disposition vocabulary. | PARTIALLY ALIGNED; define disposition enum, plan predicates, and required proof per disposition. |
| NDP-06 | Evidence flush/durability | Both require evidence stronger than write/close/upload. PR #75 still leaves durability tiers, failure models, and platform-specific guarantees unresolved. | OPEN; no tier or durability claim may be inferred. |
| NDP-07 | Finalization | PR #71 prohibits later dispositive events. PR #72 blueprint states no event after FINALIZED in the same run. PR #75 permits explicitly separate non-dispositive telemetry outside the finalized evidence inventory. | BLOCKING CROSS-DOCUMENT CONFLICT; owner must select a consistent terminality/telemetry policy and dependent documents must be reconciled. |
| NDP-08 | Acyclic closure | PR #71 and #75 converge on pre-finalization manifest followed by a receipt binding that manifest, with Final Result referencing both. | DESIGN DIRECTION ALIGNED; exact receipt/event identity, atomicity, digest inputs and idempotency remain OPEN, including ODR-07 dependencies. |

## 2. Detailed resolution findings

### 2.1 NDP-01 — requiredness is contract alignment, not schema addition

PR #67 already declares `test_requirement` as a required Test Case field with values `required` and `optional`; its validator partitions test cases and recomputes the corresponding counts and required-result aggregation. PR #73 confirms this. PR #64 defines required/optional aggregation but does not define the Test Case field with matching explicit semantics. PR #75 preserves the existing v0.1 field.

**Safe resolution wording:** “Align the normative contract with the existing v0.1 Test Case `test_requirement` field and validator semantics.” Do not add a second field, alter the v0.1 schema, or retroactively reinterpret historical records.

### 2.2 NDP-02 / NDP-03 — identity and decision lifecycle

The v0.2 contract should explicitly distinguish:
- `obligation_id`: one plan-declared cleanup obligation;
- `decision_id`: one effective decision made for that obligation;
- `operation_id`: the planned/observed operation identity;
- scope definition and deterministic scope digest;
- typed Action Observation linked to the obligation and decision.

Before freeze, specify whether one obligation may have multiple historical decision records, how a superseding decision is represented, how the effective decision is selected deterministically, and how duplicate/conflicting records classify. A refusal must not authorize an action. An observed action without a valid obligation/decision binding or outside the authorized scope must not be treated as harmless absence.

### 2.3 NDP-04 / NDP-05 — proof, event and disposition

Keep these concepts separate:
1. Sentinel Captures record observed before/after state and provenance.
2. Preservation Proof links the exact captures, fixture, obligation/decision and comparison.
3. An optional or mandatory lifecycle event records that a proof-backed preservation conclusion was reached.

An event alone is not proof. A refusal alone is not proof of preservation. The contract must define each disposition, its allowed plan preconditions, and whether a proof/event is required. In particular, `not_applicable` must not be inferred from a missing obligation inventory.

### 2.4 NDP-06 — durability claims

Do not select durability tiers by naming convention. For each proposed tier, specify the failure model, required operations, read-back procedure, platform/storage assumptions, and what the evidence does and does not establish. A checksum or read-back at one point in time does not independently prove power-loss or device-failure durability. If a required property cannot be demonstrated, classification remains BLOCKED; contradictory bytes/evidence are FAIL.

### 2.5 NDP-07 — terminality and telemetry

There is a direct wording conflict:
- PR #72: no event after FINALIZED in the same run.
- PR #71: no later dispositive event.
- PR #75: explicitly classified non-dispositive telemetry may exist outside the finalized evidence inventory.

Owner decision must choose and define one policy. If separate telemetry is allowed, define at minimum its stream identity, run correlation, sequence namespace, immutable/non-dispositive status, exclusion from manifest and aggregate result, and prohibition on altering or supplementing dispositive evidence. Then reconcile PR #72, #71, #75 and ODR-07 artifacts together. Until then, do not claim the protocol is consistent.

### 2.6 NDP-08 — closure protocol

The shared design direction is:
1. freeze a complete pre-finalization evidence inventory and closure boundary;
2. calculate and persist the pre-finalization manifest;
3. create one terminal receipt binding the manifest;
4. calculate Final Result from validated evidence and reference both manifest and receipt.

This avoids a circular digest dependency. It does not yet settle transaction atomicity/recovery, receipt identity, canonical JSON, digest domain separation, retry equality, or idempotency. Those remain linked to ODR-04/05/07 and must not be silently decided here.

## 3. Owner decision register for this review

| Review item | Required owner choice | Current status |
|---|---|---|
| R-01 / NDP-01 | Accept or reject contract alignment with existing `test_requirement` semantics; no schema addition implied | OPEN |
| R-02 / NDP-02 | Confirm obligation/decision/operation identity model and cardinality | OPEN |
| R-03 / NDP-03 | Permit or prohibit auditable supersession; define effective-decision rule | OPEN |
| R-04 / NDP-04 | Require or not require a distinct proof-backed `fixture_preserved` event | OPEN |
| R-05 / NDP-05 | Approve disposition vocabulary and preconditions | OPEN |
| R-06 / NDP-06 | Approve durability tiers only after failure-model evidence is specified | OPEN |
| R-07 / NDP-07 | Select strict same-run terminality or explicitly separated non-dispositive telemetry; define boundary | OPEN |
| R-08 / NDP-08 | Approve two-stage closure direction; defer exact digest/atomicity/idempotency details to linked decisions | OPEN |

No recommendation in this document constitutes owner acceptance.

## 4. Dependency and reconciliation order

1. Reconcile PR #64 and #67 on NDP-01 without modifying v0.1 schema or historical evidence.
2. Resolve NDP-02 through NDP-05 as a coherent obligation/decision/action/preservation model.
3. Resolve NDP-06 only with explicit durability failure models and evidence requirements.
4. Resolve NDP-07 across PR #72, #71 and #75 before describing post-finalization behavior as normative.
5. Carry NDP-08 into the ODR-07 protocol decisions, preserving the open atomicity, canonicalization, digest, retry and idempotency questions.
6. Only after owner decisions, prepare a separately versioned normative contract revision and trace each accepted invariant to schema fields, validator rules and synthetic acceptance cases.

Stacked PR branches must retain their actual base dependencies; this document does not authorize retargeting, rebasing, merging, or closing any PR.

## 5. Explicit non-actions and current disposition

- No owner decision is recorded as accepted.
- No PR is merged, retargeted, rebased, closed, or modified by this review.
- No schema, validator, runtime, workflow, migration, fixture, filesystem, or cleanup operation is performed.
- No test or qualification is claimed as run.
- Runs #2–#5 and existing evidence artifacts remain unchanged.
- HPR-02 remains **FAIL / BLOCKED**.
- ODR-01..09 remain **OPEN**.
- Implementation authorization remains **NOT GRANTED**.

This is a documentation-only consistency review, not a normative contract, implementation approval, merge approval, or qualification result.
