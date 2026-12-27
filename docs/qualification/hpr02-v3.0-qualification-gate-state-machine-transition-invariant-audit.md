# HPR-02 v3.0 — Qualification Gate State Machine & Transition Invariant Audit

**Status:** DRAFT / NON-NORMATIVE — owner review required  
**Overall qualification:** FAIL / BLOCKED  
**Gate disposition:** QG-00 through QG-12 remain BLOCKED; no gate is closed  
**Scope:** Document design and transition audit only  
**Predecessors:** HPR-02 v2.8 Qualification Gate Closure Ledger & Evidence Admission Rules; v2.9 Qualification Gate Dependency & Closure Sequencing Audit  
**Implementation authorization:** NOT GRANTED

## 1. Purpose

This document proposes a fail-closed state machine for qualification gates. It defines legal transitions, transition guards, forbidden transitions, reopening and supersession behavior, and immutable state history.

The state machine is a proposal. It does not approve any ODR/NDP decision, certify the v2.9 dependency graph, admit new evidence, close a gate, change HPR-02 status, or authorize implementation.

## 2. Non-negotiable scope and safety boundary

- HPR-02 remains **FAIL / BLOCKED**.
- QG-00–QG-12 remain **BLOCKED**; no gate closure is performed or implied.
- ODR-01–ODR-09 remain OPEN unless an independently recorded owner decision says otherwise; no such decision is created here.
- NDP decisions remain proposals and unapproved.
- No schema, validator, runtime, workflow, fixture, installer, updater, uninstaller, filesystem, cleanup, or production behavior is changed.
- No tests, probes, workflow dispatch, fault injection, evidence collection, artifact retrieval/mutation, or historical Run #2–#5 modification is performed.
- Existing PRs and historical artifacts remain untouched.

## 3. State model: three independent dimensions

A single mutable status field is insufficient. The proposal separates:

1. **Gate lifecycle state** — where the gate is in its assessment lifecycle.
2. **Evidence review state** — the disposition of each submitted evidence item and the review package.
3. **Closure decision** — the formal outcome, if any, supported by an authorized review.

These dimensions MUST NOT be collapsed into one another. Evidence submission, evidence admission, review completion, and gate satisfaction are distinct events.

### 3.1 Gate lifecycle states

| State | Meaning | Closure effect |
|---|---|---|
| NOT_ASSESSED | No valid assessment has been recorded for this gate version/scope. | None |
| BLOCKED | One or more mandatory prerequisites, authority conditions, or dependencies are unmet, invalid, or conflicted. | None |
| EVIDENCE_PENDING | Evidence is missing, incomplete, stale, or awaiting a required source. | None |
| READY_FOR_REVIEW | Required inputs appear assembled and can be submitted for review; this is not a positive finding. | None |
| IN_REVIEW | An authorized reviewer is actively assessing the exact gate version, scope, and evidence snapshot. | None |
| SATISFIED | All mandatory criteria have been reviewed and accepted by the required authority. | Positive gate decision, subject to continuing validity |
| NOT_SATISFIED | A completed review found one or more mandatory criteria unmet. | Negative gate decision; not closure-as-success |
| DEFERRED | An authorized decision postpones assessment or action, with reason and revisit conditions. | None |
| REOPENED | A previously SATISFIED gate has been invalidated and requires reassessment. | Prior satisfaction decision no longer current |
| SUPERSEDED | This gate record/version has been replaced by an explicitly linked successor. | No inference about successor or prior correctness |

CLOSED is deliberately not a free-standing lifecycle state. If a user interface or report needs a closed indicator, it MUST be a derived presentation of a valid closure decision record, never an independently writable status.

### 3.2 Evidence review states

Evidence items retain the v2.8 dispositions: ADMIT, ADMIT-WITH-LIMITATION, DEFER, REJECT, CONFLICTED, and NOT-ASSESSED.

The review process additionally distinguishes these process events:

- NOT_SUBMITTED
- SUBMITTED
- INTAKE_CHECKED
- UNDER_REVIEW
- REVIEW_ACCEPTED
- REVIEW_REJECTED
- REVIEW_WITH_LIMITATION
- WITHDRAWN
- SUPERSEDED

An item-level ADMIT disposition means it may be considered in the evidence package under its stated scope. It does not mean the claim is proven or the gate is satisfied. ADMIT-WITH-LIMITATION carries its limitation into every downstream claim. CONFLICTED, REJECT, or unresolved NOT-ASSESSED evidence cannot be silently treated as accepted evidence.

### 3.3 Closure decision

The closure decision is one of:

- NONE
- SATISFIED
- NOT_SATISFIED
- DEFERRED
- INVALIDATED
- SUPERSEDED

Only SATISFIED is a positive gate closure. A NOT_SATISFIED finding is a completed negative review, not a successful closure. DEFERRED is not closure. INVALIDATED withdraws the current force of a prior satisfaction decision without erasing its history.

## 4. Legal transition model

All transitions are explicit events with a source state, target state, actor, timestamp, reason, applicable gate version, scope identifier, dependency snapshot, evidence snapshot, and authority basis.

### 4.1 Allowed transitions and mandatory guards

| From | To | Required guards |
|---|---|---|
| NOT_ASSESSED | BLOCKED | A specific unmet prerequisite/blocker is recorded with provenance. |
| NOT_ASSESSED | EVIDENCE_PENDING | Assessment identifies missing evidence and its requirement mapping. |
| BLOCKED | EVIDENCE_PENDING | Blocker is classified as evidence-remediable; no unresolved hard prerequisite is hidden. |
| BLOCKED | READY_FOR_REVIEW | Every blocking prerequisite is demonstrably resolved, dependencies are valid, and authority/scope are established. |
| EVIDENCE_PENDING | READY_FOR_REVIEW | Mandatory evidence inventory is complete for the declared scope; conflicts and limitations are explicitly handled. |
| READY_FOR_REVIEW | IN_REVIEW | Authorized reviewer accepts the review assignment and exact immutable review-package reference. |
| IN_REVIEW | SATISFIED | All mandatory predicates pass; evidence is accepted for the specific claims; reviewer authority and required independence are established; closure record is complete and attributable. |
| IN_REVIEW | NOT_SATISFIED | Review concludes at least one mandatory predicate fails; findings and evidence references are recorded. |
| IN_REVIEW | EVIDENCE_PENDING | Review identifies missing, stale, insufficient, or out-of-scope evidence; reason and exact gap are recorded. |
| IN_REVIEW | BLOCKED | A prerequisite, authority, scope, dependency, or trust condition is invalidated or conflicted. |
| NOT_SATISFIED | EVIDENCE_PENDING | A remediation path is documented; prior rejection remains in history. |
| NOT_SATISFIED | DEFERRED | Authorized deferral records rationale, owner, revisit trigger/date, and consequences of delay. |
| EVIDENCE_PENDING | DEFERRED | Same deferral requirements; no positive closure inference. |
| BLOCKED | DEFERRED | Deferral authority explicitly accepts only the postponement; blockers remain visible and unresolved. |
| DEFERRED | EVIDENCE_PENDING | Reassessment resumes under current scope and dependency snapshot. |
| DEFERRED | BLOCKED | Reassessment confirms a blocking prerequisite remains unmet. |
| SATISFIED | REOPENED | A defined invalidation trigger is evidenced and recorded; the old closure is retained but marked no longer current. |
| REOPENED | BLOCKED | Reassessment finds a hard blocker or invalid dependency/authority. |
| REOPENED | EVIDENCE_PENDING | Reassessment requires additional or refreshed evidence. |
| REOPENED | SUPERSEDED | An authorized successor record explicitly replaces this record and preserves lineage. |
| SATISFIED | SUPERSEDED | Authorized scope/version replacement; successor starts independently and inherits no satisfaction automatically. |

Any transition not listed above is prohibited unless a separately approved future revision explicitly adds it. No implicit transitions are permitted.

### 4.2 Transition atomicity

A transition is valid only when its event and required supporting record are committed as one logically indivisible decision. If the event record is missing, incomplete, contradictory, or cannot be linked to its evidence and authority basis, the transition MUST be treated as not established.

A display update, label edit, branch merge, document revision, or status synchronization is not itself a qualification transition.

## 5. Explicitly forbidden transitions

| Forbidden transition or shortcut | Why prohibited |
|---|---|
| BLOCKED → CLOSED | Skips blocker resolution, readiness, review, and closure proof. |
| BLOCKED → SATISFIED | A label change cannot establish prerequisites or evidence. |
| EVIDENCE_PENDING → SATISFIED | Skips review and acceptance. |
| SUBMITTED → REVIEW_ACCEPTED | Submission is not an independent review outcome. |
| ADMIT → SATISFIED | Evidence admission is not claim acceptance or gate closure. |
| READY_FOR_REVIEW → SATISFIED | Readiness is not a review result. |
| IN_REVIEW → SATISFIED without reviewer decision | State movement cannot substitute for an attributable review. |
| DEFERRED → SATISFIED | Deferral has no positive evidentiary force. |
| NOT_SATISFIED → SATISFIED by editing the same record | Requires a new remediation/review cycle and a new decision event. |
| SUPERSEDED → SATISFIED | A superseded record is immutable; successor requires its own lifecycle. |
| Scope/evidence snapshot changed without a new version | Breaks closure binding and permits stale approval reuse. |
| Closure authorized solely by evidence submitter where independent review is required | Collapses evidence production and acceptance authority. |

A gate MUST NOT be marked satisfied because another gate was satisfied, because a dependency graph was edited, because an aggregate count changed, or because a downstream document describes it as complete.

## 6. Transition invariants

The following are proposed normative invariants. They remain unapproved until explicit owner adoption.

- **TI-01 — No evidence, no closure:** no positive closure exists without claim-mapped evidence meeting applicable requirements.
- **TI-02 — No review, no satisfaction:** no gate can enter SATISFIED without a completed, attributable review by required authorized reviewer(s).
- **TI-03 — No authority, no authoritative closure:** reviewer identity, authority, decision scope, and required independence must be established.
- **TI-04 — No prerequisite bypass:** every HARD dependency and activated CONDITIONAL dependency must be resolved before READY_FOR_REVIEW or SATISFIED.
- **TI-05 — Exact-snapshot binding:** satisfaction binds to exact gate ID/version, scope, dependency snapshot, requirement set, and evidence snapshot. Material change makes the decision stale and triggers reassessment or reopening.
- **TI-06 — Submission/admission/acceptance separation:** submission, intake, evidence admission, review acceptance, and gate satisfaction are distinct states.
- **TI-07 — No label-only transition:** changing a status string, badge, metadata field, dashboard value, or heading cannot create a valid transition.
- **TI-08 — Append-only history:** prior state events, evidence dispositions, review findings, closure decisions, invalidations, and supersession links are retained. Corrections append; they do not rewrite.
- **TI-09 — Reopening preserves history:** reopening invalidates the current force of prior satisfaction but does not erase the historical decision.
- **TI-10 — Supersession is not inheritance:** successor gates do not inherit evidence acceptance, review outcome, or satisfaction unless revalidated for their exact scope.
- **TI-11 — Fail-closed ambiguity:** missing, contradictory, stale, unauthenticated, out-of-scope, or unreviewed information cannot satisfy a mandatory predicate.
- **TI-12 — Aggregate status is derived:** HPR-02 status is computed from gate decisions, dependencies, and global blockers; it cannot be manually promoted by editing a summary field.
- **TI-13 — No self-certification:** where separation of duties is required, submitter, producer, and closure reviewer cannot be treated as independent merely because they use different labels or accounts.
- **TI-14 — No retroactive approval:** later approval does not silently rewrite validity of an earlier transition; a new valid decision is required.
- **TI-15 — Idempotent replay:** replaying the same transition event ID cannot create a second logical closure. Conflicting replays are integrity conflicts and block the gate.

## 7. Reopening policy

A SATISFIED gate MUST be reopened when a material invalidation trigger affects the basis of its decision. Candidate triggers include:

- Required evidence is withdrawn, revoked, found inauthentic, or materially contradicted.
- Source/reviewer authority or required reviewer independence is invalidated.
- Requirement set, scope, gate version, or relevant dependency graph changes materially.
- A prerequisite previously treated as satisfied becomes blocked or is superseded by contradictory evidence.
- Closure record is incomplete, corrupted, unbound to the reviewed snapshot, or attributable to an unauthorized actor.
- A previously unknown conflict is discovered that would have changed the review outcome.

Reopening requires a reasoned invalidation event linked to the affected closure record. The old decision remains visible as historical, but MUST NOT be represented as currently valid.

A cosmetic edit, non-material clarification, or unrelated document change does not automatically reopen a gate. Materiality must be reasoned and recorded. Uncertainty about materiality cannot be silently resolved in favor of continued satisfaction.

## 8. Supersession policy

Supersession is a lineage operation, not a closure shortcut.

A valid supersession record must identify:

- predecessor gate ID and exact version;
- successor gate ID and exact version;
- reason for replacement;
- changed requirements, scope, dependencies, and evidence expectations;
- which predecessor findings remain relevant, require revalidation, or are obsolete;
- authority approving the replacement;
- effective point and cross-reference in both records.

The predecessor becomes SUPERSEDED only after successor identity and lineage are established. The successor starts as NOT_ASSESSED, BLOCKED, or EVIDENCE_PENDING according to its actual condition. It does not start SATISFIED.

A superseded gate cannot be reopened in place to conceal the successor. Corrections to predecessor history append a new event while preserving the supersession chain.

## 9. Immutable transition history

Each transition event should be represented in an append-only conceptual ledger. This section specifies documentation requirements only; it does not define or modify a runtime schema.

Minimum event fields:

| Field | Purpose |
|---|---|
| event_id | Unique event identity; duplicate replay detection. |
| gate_id | Stable gate identity. |
| gate_version | Version of the gate definition. |
| from_state / to_state | Exact transition. |
| event_time | Time of decision/event with timezone. |
| actor_identity | Attributable submitter, reviewer, or authority. |
| actor_role | Role and decision authority basis. |
| reason | Human-readable rationale. |
| scope_ref | Exact scope under review. |
| dependency_snapshot_ref | Dependency graph version/snapshot. |
| evidence_snapshot_ref | Exact evidence package/version. |
| review_record_ref | Review record where required. |
| closure_record_ref | Closure decision record where applicable. |
| supersedes_event_id | Prior event being corrected/replaced, if any. |
| invalidation_ref | Trigger and record when reopening. |

Corrections MUST be append-only. The system of record must reconstruct the complete state history and identify the event establishing current state. If history cannot be reconstructed, current state is not authoritative and the gate remains blocked.

## 10. Closure predicate

A proposed positive closure predicate is conjunctive:

    SATISFIED(gate, version, scope) iff
        gate_definition_is_approved
    AND decision_authority_is_established
    AND all_HARD_dependencies_are_satisfied
    AND all_activated_CONDITIONAL_dependencies_are_satisfied
    AND mandatory_requirements_are_mapped
    AND evidence_inventory_is_complete_for_scope
    AND each_mandatory_evidence_item_is_admitted_within_scope
    AND conflicts_and_limitations_are_resolved_or_explicitly_non_blocking
    AND reviewer_authority_and_required_independence_are_established
    AND review_is_complete_for_exact_snapshot
    AND all_mandatory_review_predicates_pass
    AND closure_record_is_complete_and_attributable
    AND no_material_invalidation_trigger_is_open

If any conjunct is false, unknown, stale, or conflicted, positive closure is prohibited. The gate remains in the most accurate non-satisfied state, normally BLOCKED, EVIDENCE_PENDING, or IN_REVIEW.

This predicate is a design proposal, not an assertion that the current project meets any condition.

## 11. Gate-level application: QG-00 through QG-12

The v2.8 ledger's thirteen gate identities are preserved. This audit does not change their requirements or declare any prerequisite resolved.

| Gate | v3.0 state | Transition disposition |
|---|---|---|
| QG-00 | BLOCKED | No transition authorized |
| QG-01 | BLOCKED | No transition authorized |
| QG-02 | BLOCKED | No transition authorized |
| QG-03 | BLOCKED | No transition authorized |
| QG-04 | BLOCKED | No transition authorized |
| QG-05 | BLOCKED | No transition authorized |
| QG-06 | BLOCKED | No transition authorized |
| QG-07 | BLOCKED | No transition authorized |
| QG-08 | BLOCKED | No transition authorized |
| QG-09 | BLOCKED | No transition authorized |
| QG-10 | BLOCKED | No transition authorized |
| QG-11 | BLOCKED | No transition authorized |
| QG-12 | BLOCKED | No transition authorized |

The table intentionally does not invent gate-specific transition readiness. The v2.9 dependency graph remains proposed and uncertified; ODR/NDP decisions remain unresolved/unapproved as previously recorded.

## 12. Adversarial transition audit catalogue

These are proposed review cases only. They have not been executed.

| ID | Adversarial attempt | Expected disposition |
|---|---|---|
| STA-01 | Set BLOCKED directly to CLOSED. | Reject; remain BLOCKED; record invalid transition attempt. |
| STA-02 | Set EVIDENCE_PENDING to SATISFIED after upload only. | Reject; submission is not review. |
| STA-03 | Treat item-level ADMIT as gate-level satisfaction. | Reject; admission is not acceptance. |
| STA-04 | Mark READY_FOR_REVIEW as satisfied without reviewer assignment. | Reject. |
| STA-05 | Reviewer accepts evidence but does not evaluate every mandatory predicate. | No closure; remain IN_REVIEW or EVIDENCE_PENDING. |
| STA-06 | Evidence submitter self-approves where independent review is required. | Reject; authority/independence guard fails. |
| STA-07 | Change scope after review but reuse old closure. | Invalidate/reopen; require new version/snapshot review. |
| STA-08 | Edit status label while leaving transition ledger unchanged. | No state change; detect label/state mismatch. |
| STA-09 | Remove a blocker from a summary without evidence it was resolved. | Remain BLOCKED. |
| STA-10 | Reopen gate by deleting prior closure record. | Reject; append invalidation event and preserve prior record. |
| STA-11 | Create successor and copy predecessor SATISFIED state. | Reject; successor starts independently. |
| STA-12 | Replay an already-applied closure event. | Idempotent no-op; no duplicate closure. |
| STA-13 | Replay same event ID with different payload. | Integrity conflict; block transition. |
| STA-14 | Change dependency graph after closure without reassessment. | Mark closure stale; reopen where material. |
| STA-15 | Mark DEFERRED as closed to improve dashboard totals. | Reject; deferral is not closure. |
| STA-16 | Change NOT_SATISFIED to SATISFIED by editing the same record. | Reject; require remediation and fresh review cycle. |
| STA-17 | Remove conflicted evidence without recording disposition. | Reject; evidence inventory/snapshot completeness fails. |
| STA-18 | Approve closure with unknown reviewer authority. | Reject; no authoritative closure. |
| STA-19 | Supersede a gate without successor identity or lineage. | Reject; predecessor remains current and unresolved. |
| STA-20 | Present historical SATISFIED event as current after invalidation. | Reject; current status must reflect REOPENED/blocked lifecycle. |

## 13. Transition failure handling

- A prohibited transition MUST NOT be normalized into a valid state.
- A failed guard MUST preserve the last valid state and record the failed attempt or auditable rejection where the future approved design supports such recording.
- If event history is incomplete or contradictory, fail closed; do not infer intended state from the latest label.
- If actor authority cannot be established, no authoritative transition occurs.
- If two competing transitions target the same gate version, the conflict requires explicit reconciliation; last-write-wins is not an acceptable decision rule.
- A transition failure does not authorize automatic cleanup, evidence deletion, or rewriting prior events.

## 14. Open design questions for owner review

1. Who is the authoritative gate decision-maker, and how is that authority evidenced?
2. What minimum reviewer independence applies to each gate and evidence class?
3. Which state transitions require one approver versus multiple approvals?
4. What is the authoritative time/ordering source for concurrent transition events?
5. Which changes are material enough to force reopening, and who determines materiality?
6. What retention, integrity, and access-control guarantees are required for the append-only transition ledger?
7. How are emergency invalidations and disputed transitions handled without rewriting history?
8. How does the state machine reconcile with unresolved ODR-01..09, NDP-01..08, and the proposed v2.9 dependency graph?
9. What is the precise mapping between v2.8 evidence dispositions and future implementation-level review states?
10. What independent verification is required before this proposal itself can be adopted as normative?

No default is implied for any unanswered question.

## 15. Acceptance criteria for a future normative revision

A future revision may be considered for owner approval only when:

- Gate identities, requirements, and scopes are reconciled with the authoritative ledger.
- The dependency graph and all relevant prerequisite decisions have explicit approved status.
- Every state and transition has a defined authority, guard, event record, and failure behavior.
- Reopening and supersession semantics preserve historical decisions and prevent stale closure reuse.
- Evidence submission, admission, review acceptance, and gate satisfaction remain separate.
- The closure predicate is traceable to the requirement/evidence verification contract.
- Transition audit cases are mapped to future verification requirements without claiming they have passed.
- Owner authority, review process, and approval record are established.

Acceptance of this document would still not constitute implementation authorization, qualification PASS, or permission to modify runtime/validator/workflow behavior. Those require separate explicit approvals.

## 16. Current disposition

**HPR-02: FAIL / BLOCKED.**

- QG-00–QG-12: BLOCKED.
- ODR-01–ODR-09: remain OPEN absent separately recorded owner decisions.
- NDP-01–NDP-08: remain unapproved proposals.
- v2.9 dependency graph: proposed, not certified.
- v3.0 state machine: proposed, not approved.
- Runtime/schema/validator/workflow: unchanged.
- Historical Runs #2–#5: unchanged.
- Implementation authorization: NOT GRANTED.

**This document creates no gate closure, no evidence admission, no owner decision, no risk acceptance, and no qualification result.**
