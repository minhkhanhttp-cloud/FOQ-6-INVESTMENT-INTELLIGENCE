# HPR-02 v3.1 — Cross-State Consistency & Transition Reachability Audit

**Status:** DRAFT / NON-NORMATIVE — owner review required  
**Overall qualification:** FAIL / BLOCKED  
**Gate disposition:** QG-00–QG-12 remain BLOCKED; no gate is closed  
**Scope:** Documentation-only logical audit; no runtime or validator work  
**Predecessor:** HPR-02 v3.0 Qualification Gate State Machine & Transition Invariant Audit  
**Implementation authorization:** NOT GRANTED

## 1. Purpose and audit boundary

v3.1 examines the state machine globally rather than evaluating each transition in isolation. It asks whether every reachable state is coherent, whether every positive outcome has a valid path, whether conflicting decisions can coexist, whether history can be reconciled with current state, and whether aggregate HPR-02 status can overstate qualification.

This document is a proposed audit specification. It does not certify v3.0, adopt its states as normative, approve any ODR/NDP decision, certify the v2.9 dependency graph, admit evidence, close gates, or authorize implementation.

### 1.1 Preserved safety boundary

- HPR-02 remains **FAIL / BLOCKED**.
- QG-00–QG-12 remain **BLOCKED**.
- ODR-01–ODR-09 remain OPEN absent separately recorded owner decisions.
- NDP-01–NDP-08 remain unapproved proposals.
- v2.9 dependency graph remains proposed and uncertified.
- v3.0 remains a draft proposal, not an approved normative baseline.
- No runtime, schema, validator, workflow, fixture, installer, updater, uninstaller, filesystem, cleanup, or production behavior is changed.
- No tests, probes, workflow dispatch, fault injection, evidence collection, artifact retrieval/mutation, or historical Run #2–#5 modification is performed.
- No existing PR or historical artifact is changed.

## 2. Audit model and terminology

The audit treats each gate as a versioned object identified by:

`(gate_id, gate_version, scope_id)`

A gate's current state is not merely its most recent displayed label. It is the result of replaying its valid, attributable, append-only transition history, while considering invalidation and supersession events.

The audit distinguishes:

- **Reachable state:** a state that can be reached through a sequence of allowed transitions whose guards all hold.
- **Valid path:** a path whose every transition is authorized, correctly ordered, and bound to its required evidence/dependency snapshots.
- **Current decision:** the latest non-invalidated authoritative decision for the exact gate/version/scope.
- **Historical decision:** a decision that remains in the audit record but may no longer be current.
- **Aggregate status:** a derived HPR-02 result computed from all in-scope gates, dependencies, and global blockers.

No implementation semantics are assumed by these definitions.

## 3. Class A — State reachability audit

### 3.1 Reachability requirements

Every lifecycle state must have a defined entry condition and a defined interpretation. A state must not be reachable through a path that bypasses mandatory guards.

| State | Required entry proof | Reachability concern |
|---|---|---|
| NOT_ASSESSED | New gate/version/scope record with no prior assessment | Must not be used to erase an existing gate's history. |
| BLOCKED | Identified blocker with provenance | Cannot be entered or exited by label edit alone. |
| EVIDENCE_PENDING | Explicit evidence gap or reassessment requirement | Cannot be skipped by merely uploading a file. |
| READY_FOR_REVIEW | Complete mandatory evidence inventory and prerequisite checks | Readiness is not acceptance. |
| IN_REVIEW | Authorized reviewer assignment bound to an immutable package | Reviewer authority and package identity must be verifiable. |
| SATISFIED | Valid completed review and all closure predicates pass | Must be reachable only through the authorized review path. |
| NOT_SATISFIED | Completed review finds a mandatory predicate fails | Must not be converted by in-place editing. |
| DEFERRED | Authorized postponement with reason and revisit trigger | Must not be treated as a positive or terminal success. |
| REOPENED | Material invalidation event linked to prior satisfaction | Historical closure remains visible but not current. |
| SUPERSEDED | Authorized successor and lineage record exist | Terminal for the predecessor record; no inheritance to successor. |

### 3.2 Required path properties

**RA-01 — Positive-path constraint**

Every path to SATISFIED must include, in order:

1. a valid gate definition and scope;
2. resolution of all required HARD and activated CONDITIONAL dependencies;
3. evidence inventory completion;
4. READY_FOR_REVIEW;
5. authorized IN_REVIEW;
6. completed review for the exact snapshot;
7. attributable closure decision.

Any path that reaches SATISFIED without all seven elements is invalid.

**RA-02 — No direct positive reachability**

The following must be unreachable: BLOCKED → SATISFIED, EVIDENCE_PENDING → SATISFIED, READY_FOR_REVIEW → SATISFIED, DEFERRED → SATISFIED, and NOT_SATISFIED → SATISFIED by record mutation.

**RA-03 — Reopening must require requalification**

REOPENED must not transition directly to SATISFIED. It must return through BLOCKED or EVIDENCE_PENDING, then satisfy all normal readiness and review guards.

**RA-04 — Superseded predecessor is terminal**

SUPERSEDED must have no outgoing lifecycle transition. Corrections to its history are append-only correction events; a successor is a separate gate/version/scope object.

**RA-05 — No orphan state**

A gate must not be considered validly current if its current state cannot be reconstructed from an initial record and valid transition events. Such a record is integrity-blocked pending reconciliation.

### 3.3 Reachability matrix

The following is a logical review matrix derived from the proposed v3.0 transition catalogue. It is not the result of an executed model checker.

| State | Reachable from | Permitted next states |
|---|---|---|
| NOT_ASSESSED | Initial creation of a new gate/version/scope | BLOCKED, EVIDENCE_PENDING |
| BLOCKED | NOT_ASSESSED, IN_REVIEW, REOPENED, DEFERRED | EVIDENCE_PENDING, READY_FOR_REVIEW, DEFERRED |
| EVIDENCE_PENDING | NOT_ASSESSED, BLOCKED, IN_REVIEW, NOT_SATISFIED, DEFERRED, REOPENED | READY_FOR_REVIEW, DEFERRED |
| READY_FOR_REVIEW | BLOCKED, EVIDENCE_PENDING | IN_REVIEW |
| IN_REVIEW | READY_FOR_REVIEW | SATISFIED, NOT_SATISFIED, EVIDENCE_PENDING, BLOCKED |
| SATISFIED | IN_REVIEW | REOPENED, SUPERSEDED |
| NOT_SATISFIED | IN_REVIEW | EVIDENCE_PENDING, DEFERRED |
| DEFERRED | BLOCKED, EVIDENCE_PENDING, NOT_SATISFIED | EVIDENCE_PENDING, BLOCKED |
| REOPENED | SATISFIED | BLOCKED, EVIDENCE_PENDING, SUPERSEDED |
| SUPERSEDED | SATISFIED, REOPENED | None |

The matrix is intentionally conservative. Any future need for additional edges requires explicit design review and a new normative revision; it must not be introduced as an undocumented exception.

## 4. Class B — Transition path integrity

### 4.1 Path-level invariants

- **PI-01 — Guard preservation:** every edge in a path must satisfy its own transition guard at the time the event is accepted.
- **PI-02 — No guard laundering:** a later transition cannot retroactively make an earlier invalid transition valid.
- **PI-03 — Evidence continuity:** the evidence snapshot reviewed must be the same snapshot referenced by the closure decision.
- **PI-04 — Dependency continuity:** the dependency snapshot used to establish readiness must remain valid through closure; material change requires reassessment.
- **PI-05 — Scope continuity:** a path cannot change scope silently between readiness, review, and closure.
- **PI-06 — Authority continuity:** the actor authorizing each event must possess authority for that event type and exact scope.
- **PI-07 — No skipped review:** any path to SATISFIED must contain a completed IN_REVIEW interval and review decision.
- **PI-08 — No hidden reset:** returning to NOT_ASSESSED requires a new gate version or explicitly defined new assessment object; it cannot erase an existing lifecycle.
- **PI-09 — No terminal-state escape:** SUPERSEDED cannot be revived; REOPENED requires a new review cycle.
- **PI-10 — Ordered events:** event ordering must be unambiguous. Concurrent or unordered events affecting the same gate version require conflict resolution, not last-write-wins.

### 4.2 Cycle analysis

Cycles are not automatically defects. Remediation and reassessment necessarily create cycles. The relevant distinction is between controlled remediation cycles and cycles that permit bypass.

| Cycle pattern | Assessment | Required control |
|---|---|---|
| IN_REVIEW → EVIDENCE_PENDING → READY_FOR_REVIEW → IN_REVIEW | Legitimate remediation/review loop | New or refreshed evidence snapshot and review assignment. |
| IN_REVIEW → BLOCKED → EVIDENCE_PENDING → READY_FOR_REVIEW → IN_REVIEW | Legitimate if prerequisite is resolved | Blocker resolution must be evidenced independently. |
| NOT_SATISFIED → EVIDENCE_PENDING → READY_FOR_REVIEW → IN_REVIEW | Legitimate remediation path | Preserve negative finding and create a new review decision. |
| SATISFIED → REOPENED → EVIDENCE_PENDING → READY_FOR_REVIEW → IN_REVIEW | Legitimate reassessment path | Prior closure remains historical and is not current during reassessment. |
| DEFERRED → EVIDENCE_PENDING → READY_FOR_REVIEW → IN_REVIEW | Legitimate resume path | Deferral authority and revisit trigger must be recorded. |
| BLOCKED ↔ READY_FOR_REVIEW without blocker proof | Invalid oscillation | Require proof of blocker resolution before READY_FOR_REVIEW. |
| SATISFIED → REOPENED → SATISFIED directly | Forbidden shortcut | Must pass the complete reassessment path. |
| SUPERSEDED → any lifecycle state | Forbidden | Successor is a separate object. |

### 4.3 Liveness versus safety

The design must preserve both:

- **Safety:** nothing invalid is ever accepted as SATISFIED.
- **Liveness:** a blocked or unsatisfied gate can progress when genuine prerequisites, evidence, authority, and review conditions are met.

Liveness does not justify weakening safety guards. A gate may remain BLOCKED indefinitely if its prerequisites remain unresolved. That is an accurate outcome, not a state-machine defect.

## 5. Class C — Decision uniqueness and conflict control

### 5.1 Uniqueness key

For a given `(gate_id, gate_version, scope_id, decision_type)`, there must be at most one current authoritative decision at a time.

Historical decisions may be multiple, but they must be ordered and explicitly linked through supersession, invalidation, or correction events.

### 5.2 Conflicting decision cases

| Case | Expected disposition |
|---|---|
| Two reviewers issue contradictory outcomes for the same review package | Conflict; no positive closure until authorized adjudication. |
| Same reviewer submits two different closure decisions without superseding the first | Integrity conflict; no implicit latest-write-wins. |
| Two closure events reference different evidence snapshots for same version/scope | At most one may be current; exact snapshot and authority must be reconciled. |
| Closure decision and invalidation event are concurrent or ordering is unknown | Current status unresolved; fail closed. |
| One reviewer accepts while a required second reviewer rejects | No satisfaction unless the approved decision rule resolves the disagreement. |
| A reviewer lacks authority but the record is otherwise complete | Decision is non-authoritative; gate cannot be SATISFIED. |
| Duplicate event ID with identical payload | Idempotent replay; no second logical decision. |
| Duplicate event ID with different payload | Integrity conflict; block affected gate. |

### 5.3 Adjudication boundary

This proposal does not invent a tie-breaker or assume that a particular person has final authority. Conflicting decisions require a separately approved adjudication rule specifying:

- who can adjudicate;
- whether adjudicator independence is required;
- which evidence/review snapshot is authoritative;
- whether prior decisions are invalidated or superseded;
- how the resolution is recorded without deleting conflicting history.

Until that rule exists, the affected gate remains BLOCKED or otherwise non-satisfied.

## 6. Class D — Historical/current state consistency

### 6.1 Reconstruction rule

Current state must be reconstructible from:

1. the gate identity, version, and scope;
2. the initial lifecycle event;
3. the ordered append-only transition events;
4. linked evidence/review/closure records;
5. invalidation and supersession events;
6. the applicable dependency snapshot.

A displayed state that cannot be reproduced from these records is non-authoritative.

### 6.2 Historical decision rules

- A historical SATISFIED decision remains in history after reopening.
- Once invalidated, that decision cannot be presented as the current decision.
- A superseded predecessor remains historically inspectable.
- A successor does not inherit the predecessor's decision.
- A correction appends a correction event; it does not overwrite the original.
- A missing event, broken reference, inconsistent timestamp, or ambiguous ordering prevents authoritative reconstruction.

### 6.3 Current-state precedence

No simple timestamp-only rule is sufficient. The current decision is determined by valid event causality and authority, not merely by whichever record has the latest timestamp.

If two events cannot be causally ordered or one lacks authority, the system must surface a conflict state for resolution. It must not silently choose the newest event.

## 7. Class E — Aggregate HPR-02 consistency

### 7.1 Aggregate status is derived, never independently writable

HPR-02 aggregate status must be derived from the authoritative gate ledger, dependency graph, global blockers, and decision records. A manually edited summary label, dashboard count, or release note cannot promote aggregate qualification.

### 7.2 Proposed aggregate decision rule

HPR-02 may be reported as **PASS** only if all of the following are true:

- the normative baseline and gate definitions are approved;
- every in-scope gate has a current authoritative SATISFIED decision;
- every HARD dependency is satisfied;
- every activated CONDITIONAL dependency is satisfied;
- no gate is BLOCKED, EVIDENCE_PENDING, READY_FOR_REVIEW, IN_REVIEW, NOT_SATISFIED, DEFERRED, REOPENED, or SUPERSEDED without an approved successor disposition;
- no unresolved evidence conflict, authority conflict, invalidation, or integrity issue exists;
- all global blockers are resolved through authorized decisions;
- the aggregate is computed from one consistent ledger/dependency snapshot;
- the aggregate decision itself is attributable and auditable.

If any condition is false, unknown, stale, or conflicted, aggregate PASS is prohibited.

### 7.3 Aggregate status mapping

| Condition | Permitted aggregate result |
|---|---|
| One or more mandatory gates BLOCKED | FAIL / BLOCKED |
| Evidence or review incomplete | NOT QUALIFIED / BLOCKED |
| Conflicting authoritative decisions | UNRESOLVED / BLOCKED |
| A previously satisfied gate is REOPENED | FAIL / BLOCKED pending reassessment |
| A required gate is DEFERRED | NOT QUALIFIED; deferral is not PASS |
| A gate is SUPERSEDED but successor is not qualified | NOT QUALIFIED / BLOCKED |
| All gate decisions appear satisfied but dependency snapshot is stale | UNRESOLVED / BLOCKED |
| All predicates pass on one authoritative snapshot | Eligible for owner-authorized aggregate decision; not auto-approved by this document |

The current HPR-02 result remains FAIL / BLOCKED.

## 8. Cross-state adversarial audit catalogue

The following cases are proposed logical review cases. They have not been executed and are not test results.

| ID | Adversarial condition | Expected result |
|---|---|---|
| CSA-01 | Find a path to SATISFIED that omits IN_REVIEW. | Path invalid; positive state unreachable by that path. |
| CSA-02 | Reach SATISFIED while a HARD dependency is BLOCKED. | Reject closure; dependency invariant violated. |
| CSA-03 | Reopen a gate and immediately mark it SATISFIED. | Reject; full reassessment path required. |
| CSA-04 | Create two current closure decisions for same gate/version/scope. | Conflict; neither may silently override the other. |
| CSA-05 | Create contradictory reviewer outcomes. | Block pending authorized adjudication. |
| CSA-06 | Reuse evidence snapshot A for review but closure references snapshot B. | Reject closure; snapshot binding fails. |
| CSA-07 | Change dependency graph between readiness and closure. | Mark review basis stale; reassess. |
| CSA-08 | Edit current-state label without appending transition event. | No valid state change. |
| CSA-09 | Remove a prior invalidation event from the displayed history. | History integrity failure; current state non-authoritative. |
| CSA-10 | Present pre-reopening SATISFIED decision as current. | Reject; historical/current mismatch. |
| CSA-11 | Copy predecessor SATISFIED decision to successor. | Reject; supersession is not inheritance. |
| CSA-12 | Set aggregate HPR-02 to PASS while one gate is BLOCKED. | Reject aggregate PASS. |
| CSA-13 | Set aggregate PASS while one mandatory gate is DEFERRED. | Reject aggregate PASS. |
| CSA-14 | Mark aggregate PASS using mixed dependency snapshots. | Reject; snapshot consistency fails. |
| CSA-15 | Replay same closure event twice. | Idempotent; no duplicate decision. |
| CSA-16 | Reuse event ID with altered reviewer or outcome. | Integrity conflict. |
| CSA-17 | Two concurrent events cannot be causally ordered. | Unresolved; fail closed. |
| CSA-18 | Gate oscillates BLOCKED ↔ READY_FOR_REVIEW without blocker proof. | Reject transition; guard not met. |
| CSA-19 | SUPERSEDED predecessor receives a new lifecycle transition. | Reject; successor must be a distinct object. |
| CSA-20 | A gate is marked SATISFIED while its closure record is not attributable. | Reject; no authoritative closure. |
| CSA-21 | All gates appear SATISFIED but a global blocker remains open. | Aggregate remains FAIL / BLOCKED. |
| CSA-22 | A later timestamp is used to override an earlier authorized decision without causal authority. | Reject timestamp-only precedence. |
| CSA-23 | A NOT_SATISFIED finding is deleted before remediation. | Reject; append-only history violation. |
| CSA-24 | A material requirement change is treated as cosmetic to preserve closure. | Reopen or block pending materiality adjudication. |

## 9. Findings and unresolved design risks

This is a design review, not an execution report. The following risks are identified for owner resolution:

1. **Decision concurrency:** v3.0 does not yet define an authoritative event-ordering and adjudication mechanism for concurrent decisions.
2. **Uniqueness enforcement:** the conceptual uniqueness key is defined here, but no approved source of truth or enforcement design exists.
3. **Aggregate semantics:** the fail-closed aggregate rule is proposed; exact mapping to the project's authoritative gate ledger and global blocker inventory still needs reconciliation.
4. **Materiality determination:** reopening depends on material change, but the authority and criteria for materiality remain OPEN.
5. **Successor qualification:** supersession lineage is defined conceptually, but successor identity/version policy requires owner approval.
6. **State reconstruction:** immutable event requirements are specified conceptually, but retention, integrity, ordering, and access-control guarantees are not yet approved.
7. **Normative dependency:** v3.0 itself is a draft; v3.1 cannot be treated as an approved implementation contract until the predecessor and related decisions are reconciled.

No issue is silently resolved by this audit.

## 10. Acceptance criteria for a future revision

A future revision may be considered for owner approval only when:

- every state has a defined and justified reachability profile;
- every path to SATISFIED is proven to include all mandatory guards;
- remediation cycles are distinguishable from bypass cycles;
- decision uniqueness and concurrent conflict handling are explicitly approved;
- current state can be reconstructed from immutable, ordered, attributable events;
- invalidation and supersession preserve history and prevent stale decision reuse;
- aggregate PASS is impossible while any mandatory gate, dependency, or global blocker remains unresolved;
- all proposed adversarial cases are translated into separately authorized verification requirements;
- the v2.8 ledger, v2.9 dependency proposal, v3.0 transition proposal, ODR decisions, NDP decisions, and HPR-02 normative baseline are reconciled;
- owner authority and approval evidence are explicit.

Acceptance of this document would not itself authorize tests, runtime changes, validator changes, workflow changes, evidence admission, gate closure, or qualification PASS.

## 11. Current disposition

**HPR-02: FAIL / BLOCKED.**

- QG-00–QG-12: BLOCKED.
- ODR-01–ODR-09: remain OPEN absent separately recorded owner decisions.
- NDP-01–NDP-08: remain unapproved proposals.
- v2.9 dependency graph: proposed, not certified.
- v3.0 state machine: draft, not approved.
- v3.1 cross-state audit: draft, not approved.
- Runtime/schema/validator/workflow: unchanged.
- Historical Runs #2–#5: unchanged.
- Tests/probes: not run.
- Implementation authorization: NOT GRANTED.

**This document creates no gate closure, no evidence admission, no owner decision, no risk acceptance, no qualification result, and no implementation authorization.**
