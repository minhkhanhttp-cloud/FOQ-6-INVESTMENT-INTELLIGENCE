# HPR-02 v3.2 — Temporal Consistency, Event Ordering & Concurrent Decision Audit

- **Document status:** DRAFT — NON-NORMATIVE; proposed audit contract only.
- **Assessment status:** HPR-02 remains **FAIL / BLOCKED**.
- **Gate status:** QG-00 through QG-12 remain **BLOCKED** unless separately changed by an authorized, evidenced decision.
- **Implementation authorization:** NOT GRANTED.
- **Scope:** Document-only analysis. This document does not implement or certify a temporal ledger, concurrency controller, event processor, or state machine.

## 1. Purpose

This audit extends the state-machine and cross-state consistency work in HPR-02 v3.0 and v3.1. It examines whether the qualification record can remain correct when events are delayed, reordered, duplicated, corrected, or submitted concurrently.

The central risk is a record whose final visible state appears plausible but whose history is causally invalid. In particular, a later-arriving closure event must not silently override a causally prior invalidation, and two conflicting reviewer decisions must not be resolved by whichever write happens last.

**Last-write-wins is explicitly rejected as a decision-resolution rule.**

## 2. Non-goals and boundaries

This proposal does not:
- change runtime code, schemas, validators, workflows, permissions, or branch protections;
- define a production clock service, database isolation level, distributed lock, or event-bus implementation;
- execute tests, probes, fault injection, workflow dispatches, or evidence collection;
- retrieve, rewrite, or reinterpret historical Runs #2–#5;
- approve any gate, admit any evidence, close any blocker, or grant implementation authority.

All mechanisms below are conceptual requirements for owner review, not implementation commitments.

## 3. Temporal vocabulary

Each material event should be distinguishable by at least the following temporal attributes:

| Attribute | Meaning | Audit use |
|---|---|---|
| occurred_at | Time the underlying action or observation actually occurred, as asserted by its source | Descriptive chronology; may be externally asserted |
| recorded_at | Time the authoritative record accepted or recorded the event | Audit trail and ingestion delay |
| effective_at | Time from which an authorized decision is intended to apply | Decision semantics; must not be backdated without authority |
| reviewed_at | Time a reviewer completed a review | Review chronology |
| sequence / ledger_position | Authoritative ordering position, if assigned | Deterministic record order |
| causal_parent_ids | Identifiers of events on which this event depends | Causal ordering and dependency checks |

Timestamps MUST include an explicit timezone or normalized UTC representation and a declared precision. A timestamp alone MUST NOT be treated as proof of causal order. Clock skew, low timestamp precision, delayed delivery, and independently generated clocks can make wall-clock ordering ambiguous.

The record SHOULD preserve the source clock identity and the asserted timestamp provenance where relevant. Missing or unverifiable temporal metadata MUST remain visible; it MUST NOT be silently filled with a guessed time.

## 4. Event identity and authority

A material event should have a stable event identifier and an immutable payload identity. The audit record should distinguish:
1. event creation or proposal;
2. submission/receipt;
3. validation and authorization;
4. acceptance/commit to the authoritative ledger;
5. rejection;
6. supersession or correction by a new event.

Only an event accepted by the applicable authority and process may affect reconstructed current state. A submitted, pending, rejected, or merely observed event does not become authoritative solely because it has a later timestamp.

Duplicate event identifiers with identical payloads may be recognized as replay only under an explicitly approved idempotency policy. The same identifier with different payloads is a hard integrity conflict and MUST fail closed.

Corrections MUST be represented by new, linked events. Historical events and their original timestamps/payloads MUST NOT be overwritten or erased. A correction does not retroactively make an earlier invalid transition valid unless an authorized policy explicitly defines that effect.

## 5. Ordering model

The proposed ordering hierarchy is:

1. **Causal dependency:** if event B depends on event A, A MUST precede B in the authoritative history.
2. **Authoritative ledger order:** accepted events receive a stable ordering position from the authority responsible for the record.
3. **Wall-clock time:** used as supporting chronology, not as the sole conflict resolver.

If two events have no established causal relation and cannot be ordered by an authoritative ledger position, their relative order is **unresolved**. The system MUST NOT invent an order from arrival order or timestamp comparison alone where that would affect a gate decision.

An event may arrive after a causally later event. Late arrival MUST trigger consistency evaluation against the event's causal dependencies and the already accepted history. It MUST NOT be blindly appended as if it were the newest decision.

## 6. Decision preconditions and concurrency

A decision proposal should identify the exact state it evaluated, including:
- gate identifier and scope/version;
- expected prior gate-state version or equivalent state fingerprint;
- evidence-set or evidence-snapshot identity;
- dependency-state snapshot;
- reviewer identity and authority basis;
- decision type and rationale;
- causal parent events.

A decision based on stale preconditions MUST NOT commit as though it evaluated the current state. It must be rejected, returned for re-evaluation, or held unresolved under an owner-approved conflict policy.

The conceptual control is serialized acceptance per gate/scope or an equivalent atomic compare-and-set mechanism. This is a requirement to prevent conflicting commits, not a mandate for any particular technology.

Two reviewers may independently submit opinions. Their submissions remain distinct review events. Conflicting outcomes MUST be surfaced as a decision conflict; they MUST NOT be collapsed into a single result by arrival order, timestamp, role-name sorting, or last-write-wins.

A reviewer’s authority does not by itself resolve a conflict unless the governing decision policy explicitly grants that reviewer the relevant adjudication authority and the authority is evidenced.

## 7. Closure and invalidation race rules

### 7.1 Closure versus reopening

If a reopening event is causally prior to a proposed closure, the closure precondition is stale and the closure MUST NOT take effect. The gate must undergo the required remediation and review path.

If closure and reopening are concurrent or their causal order is unknown, the gate MUST remain unresolved / blocked pending authoritative conflict resolution. The later recorded or later timestamped event does not automatically win.

### 7.2 Closure versus dependency invalidation

A closure decision is valid only against the dependency state it evaluated. If a required dependency becomes invalid before the closure in causal order, the closure MUST be rejected or invalidated under the approved policy.

If dependency invalidation is discovered after closure but asserts an earlier effective condition, the record MUST preserve both events and initiate a controlled re-evaluation. It MUST NOT silently rewrite the closure history.

### 7.3 Evidence snapshot changes

A review or closure based on evidence snapshot E1 MUST NOT silently apply to a changed evidence set E2. A material evidence addition, withdrawal, invalidation, or supersession that affects the decision preconditions requires re-evaluation.

### 7.4 Supersession versus closure

A superseded gate definition, evidence item, or decision cannot be treated as current merely because its closure event arrived later. The successor relationship and its effective authority must be explicit and auditable.

## 8. Proposed temporal and concurrency invariants

### Temporal Consistency Invariants (TCI)

- **TCI-01 — Timestamp provenance:** material timestamps identify timezone/normalization, precision, and provenance where available.
- **TCI-02 — No timestamp-only causality:** wall-clock order alone cannot establish causal precedence.
- **TCI-03 — Causal predecessor integrity:** an accepted event cannot precede an unmet causal parent.
- **TCI-04 — Immutable history:** corrections append linked events; accepted historical payloads are not silently rewritten.
- **TCI-05 — Explicit effective time:** effective time is distinct from occurrence and recording time.
- **TCI-06 — Late-event reconciliation:** delayed events are checked against current authoritative history before acceptance.
- **TCI-07 — Ambiguity fails closed:** unresolved ordering that can affect a decision prevents automatic satisfaction or closure.
- **TCI-08 — Deterministic reconstruction:** the same authoritative event set and ordering metadata yield the same reconstructed state.

### Concurrent Decision Invariants (CCI)

- **CCI-01 — Stale-precondition rejection:** decisions against stale gate/dependency/evidence versions cannot commit as current.
- **CCI-02 — Conflict visibility:** incompatible concurrent decisions remain visible as a conflict until resolved by authorized policy.
- **CCI-03 — No last-write-wins:** arrival time, write time, or timestamp recency is not a conflict-resolution policy.
- **CCI-04 — Idempotency integrity:** duplicate replay is distinguished from identifier collision with different payload.
- **CCI-05 — Single authoritative commit:** at most one conflicting decision may become authoritative for the same state version without an explicit adjudication path.
- **CCI-06 — Authority evidence:** conflict resolution records the adjudicator and the authority basis.
- **CCI-07 — Snapshot binding:** decisions are bound to the evidence and dependency snapshots actually reviewed.
- **CCI-08 — Re-evaluation after material change:** material precondition changes invalidate readiness for closure until reviewed.

### Race Safety Invariants (RSI)

- **RSI-01 — Reopen dominance by causality:** a causally prior reopening prevents a stale closure from taking effect.
- **RSI-02 — Invalidation protection:** a causally prior dependency invalidation prevents dependent closure.
- **RSI-03 — Concurrent ambiguity hold:** unresolved closure/invalidation ordering cannot produce SATISFIED.
- **RSI-04 — No historical erasure:** a later correction or adjudication preserves the prior event and links the resolution.
- **RSI-05 — No implicit retroactivity:** backdated effective time requires explicit authority and rationale.
- **RSI-06 — Replay safety:** replaying an accepted event cannot create a second state transition.

## 9. Adversarial race matrix

The following are proposed review cases, not executed tests.

| ID | Competing or delayed events | Required safe outcome |
|---|---|---|
| RACE-01 | Closure and reopening submitted concurrently | Conflict hold; no automatic closure |
| RACE-02 | Reopening causally precedes delayed closure arrival | Reject stale closure |
| RACE-03 | Dependency invalidation precedes closure but arrives later | Reconcile causality; closure cannot override invalidation |
| RACE-04 | Two authorized reviewers submit opposite decisions | Preserve both; invoke explicit adjudication |
| RACE-05 | Evidence withdrawn while review is in progress | Invalidate snapshot readiness; re-review |
| RACE-06 | Evidence added after reviewer snapshot | Determine materiality; require re-review if decision-relevant |
| RACE-07 | Same event ID replayed with same payload | Idempotent handling only under approved policy |
| RACE-08 | Same event ID reused with different payload | Integrity conflict; fail closed |
| RACE-09 | Event timestamp is earlier but ingestion is much later | Use causal/ledger evidence; no timestamp-only ordering |
| RACE-10 | Clock skew makes two events appear reversed | Mark ordering uncertain unless causal/ledger order resolves it |
| RACE-11 | Offline reviewer submits stale decision after a new decision commits | Reject or hold stale decision; do not overwrite |
| RACE-12 | Supersession and closure race | Require explicit successor/current-version resolution |
| RACE-13 | Duplicate closure arrives through retry | No duplicate transition |
| RACE-14 | Correction claims an earlier effective time | Preserve original; require explicit retroactivity authority |
| RACE-15 | Two events have equal timestamps and no causal link | Unresolved; no arbitrary tie-break |
| RACE-16 | A late invalidation challenges an already closed gate | Preserve closure history; initiate controlled re-evaluation |
| RACE-17 | Dependency changes between precondition check and commit | Atomic precondition failure or equivalent rejection |
| RACE-18 | Adjudicator attempts to resolve conflict without authority evidence | Resolution is not admissible |
| RACE-19 | Accepted event is replayed after ledger restore/recovery | Detect replay; reconstruct without duplicate effect |
| RACE-20 | Event references missing causal parent | Hold/reject; do not accept as complete history |

## 10. Authoritative state reconstruction

A reconstructed gate state must be derived from the accepted authoritative event history, applicable transition rules, causal relationships, and approved conflict resolutions.

The reconstruction process MUST:
- distinguish proposed, pending, rejected, accepted, corrected, and superseded events;
- validate causal parents and state-version preconditions;
- detect duplicate IDs, payload collisions, and unresolved concurrent decisions;
- identify late events that challenge prior decisions;
- retain provenance for every state-affecting event;
- return an unresolved/blocked result when the history is incomplete or ambiguous.

A material conflict or missing causal predecessor MUST NOT be hidden by selecting the event with the maximum timestamp or latest arrival position.

## 11. Proposed conflict-resolution lifecycle

The following is a conceptual lifecycle for owner review:

DETECTED → QUARANTINED → EVIDENCE_GATHERING → AUTHORIZED_ADJUDICATION → RESOLVED or UNRESOLVED

- **DETECTED:** a stale precondition, ordering ambiguity, duplicate collision, or incompatible decision is identified.
- **QUARANTINED:** conflicting events are prevented from silently changing authoritative gate state.
- **EVIDENCE_GATHERING:** relevant event provenance, causal links, snapshots, and authority records are assembled.
- **AUTHORIZED_ADJUDICATION:** an explicitly authorized decision-maker applies a documented policy.
- **RESOLVED:** a new append-only resolution event records outcome, rationale, authority, and affected event IDs.
- **UNRESOLVED:** conflict remains visible and the affected gate remains blocked.

This lifecycle is proposed and does not establish that an adjudication role or mechanism currently exists.

## 12. Open owner decisions

The following questions require explicit owner decisions before any normative adoption or implementation:

1. What is the trusted source, or set of sources, for time provenance?
2. Which authority assigns the canonical event sequence / ledger position?
3. What clock-skew and timestamp-precision tolerances are acceptable, if any?
4. Are offline submissions permitted, and how are stale offline events handled?
5. Who may adjudicate conflicting reviewer decisions, and what evidence proves that authority?
6. What event-retention and audit-integrity requirements apply?
7. Under what narrowly defined conditions, if any, may a decision have retroactive effective time?
8. What constitutes a material evidence or dependency change requiring re-review?
9. How are ledger recovery, replay, and duplicate detection governed?
10. Which conflicts require owner escalation rather than delegated adjudication?

No default values are assumed for these questions.

## 13. Relationship to prior HPR-02 proposals

This proposal is intended to complement:
- v3.0 — Qualification Gate State Machine & Transition Invariant Audit;
- v3.1 — Cross-State Consistency & Transition Reachability Audit.

It does not certify either document, resolve their open questions, or convert proposed invariants into approved normative controls. Any inconsistency among proposals remains open for owner review.

## 14. Current status and closure boundary

At the time of this draft:
- HPR-02 remains **FAIL / BLOCKED**.
- QG-00 through QG-12 remain **BLOCKED**.
- ODR-01 through ODR-09 remain **OPEN**.
- NDP-01 through NDP-08 remain unapproved proposals.
- Implementation authorization remains **NOT GRANTED**.
- No evidence is admitted and no qualification gate is closed by this document.

No tests, probes, fault injection, workflow runs, runtime operations, or evidence collection were performed as part of this document-only change. The adversarial cases are design-time review scenarios only.

## 15. Suggested next step

After owner review of v3.2, the next document-only step may be **HPR-02 v3.3 — Event Provenance, Authority Chain & Audit Ledger Integrity Audit**, focused on proving who or what was authorized to emit, accept, correct, adjudicate, and preserve each state-affecting event. This remains a proposal, not an automatic authorization to proceed with implementation.
