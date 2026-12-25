# HPR-02 v4.9 — NDP-07 / NDP-08 Joint Protocol Reconstruction v0.1

**Artifact class:** DOCUMENT-ONLY / ANALYTICAL RECONSTRUCTION  
**Status:** PROPOSAL — NOT OWNER-APPROVED — NOT NORMATIVE  
**Related work:** PR #71 (NDP proposals), #72 (lifecycle blueprint), #75 (v0.2 contract draft), #82 (NDP consistency review), #98 (cross-decision conflict audit), #99 (dependency graph/cycle analysis), and PR #124 (v4.9 baseline reconstruction).  
**Implementation authorization:** NOT GRANTED  
**HPR-02:** FAIL / BLOCKED — unchanged

> This document reconstructs a joint protocol proposal for NDP-07 and NDP-08. It does not record an Owner decision, resolve ODR-07/ODR-08, amend a schema or validator, authorize implementation, or establish qualification.

## 1. Executive finding

NDP-07 and NDP-08 are a coupled decision set, not independent items.

- NDP-07 determines the finalization boundary, same-run event admissibility, and treatment of late telemetry.
- NDP-08 determines how the evidence inventory, finalization receipt, and Final Result are bound without circularity, and how interrupted publication is recovered.
- ODR-03 supplies event identity, ordering, provenance, and observer semantics.
- ODR-07 governs finalization and lifecycle closure.
- ODR-08 governs decision immutability, supersession, and the effect of later adverse information.
- NDP-02/NDP-03 supply obligation/decision identity and refusal/retry semantics.

The current proposal set contains a material conflict: PR #72 says no event may follow FINALIZED in the same run; PR #71 prohibits later dispositive events; PR #75 allows explicitly non-dispositive telemetry outside the finalized evidence inventory. The latter is not safe or precise until the identity and lifecycle of that telemetry are defined.

**Disposition:** retain the conflict as BLOCKING. The protocol below is a candidate resolution for Owner review only.

## 2. Source reconciliation

| Source | Relevant statement | Reconciliation finding |
|---|---|---|
| PR #71, NDP-07 | One terminal `run_finalized` event binds a closed event-sequence boundary and complete pre-finalization inventory; no later dispositive event. | Establishes terminality for dispositive evidence, but does not fully define a separate telemetry identity domain. |
| PR #72, run state machine | A later event in the same run after FINALIZED is FAIL; terminal receipt binds the closed evidence set. | Strict same-run terminality. |
| PR #75, v0.2 draft | Later non-dispositive telemetry may be permitted if explicitly classified and excluded from inventory/result calculation. | Potentially compatible only if telemetry is not a same-run event and cannot alter the finalized evidence or result. |
| PR #82, NDP consistency review | Direct conflict among #71/#72/#75; owner must choose and define event/run identity, stream, sequence, exclusion and adverse-event handling. | Conflict remains OPEN. |
| PR #98, C-01/C-02/C-14 | Finalization/telemetry, receipt atomicity, and adverse telemetry/supersession are coupled blockers. | Must be resolved jointly with ODR-03/07/08. |
| PR #99, G9/G10 and CY-02/CY-03 | NDP-07 and NDP-08 are CO-DECISION; one authoritative finalization transition is required; adverse telemetry needs a linked new lifecycle. | Supports joint protocol treatment; graph remains proposed, not certified. |

## 3. Candidate NDP-07 policy: strict run closure with a separate follow-up stream

### 3.1 Same-run terminality

Candidate invariant:

1. A run has one authoritative ordered event journal.
2. The accepted finalization receipt closes that journal at an explicit sequence boundary.
3. No event may be appended to that run after the boundary.
4. A duplicate or conflicting terminal receipt is FAIL.
5. Missing, unverifiable, or incomplete closure evidence is BLOCKED.
6. No post-boundary record may modify or supplement the run's manifest, assertions, decisions, captures, flush results, evidence inventory, aggregate classification, or Final Result.

This adopts the stricter interpretation in PR #72 and avoids interpreting “non-dispositive” as permission to append to a closed run.

### 3.2 Late telemetry identity

If late telemetry is required, it is recorded outside the finalized run in a distinct follow-up record/stream. Minimum proposed identity fields:

- `followup_id`: immutable identity of the follow-up record;
- `source_stream_id`: identity of the independent telemetry stream;
- `source_event_id`: identity assigned by the source;
- `related_run_id`: correlation to the finalized run;
- `observed_at` and `received_at`: separate observation and receipt times;
- `source/provenance`: producer, method/version, trust domain and integrity metadata;
- `classification`: informational, review-triggering, or confirmed adverse;
- `payload_digest`: integrity binding for the retained payload;
- `review_case_id`: required when review is opened.

These records are not events in the original run, are not assigned a sequence in its journal, and are excluded from its pre-finalization manifest and original Final Result.

### 3.3 Dispositive classification is effect-based

A record is dispositive in substance if it changes, invalidates, reinterprets, or replaces any accepted decision, evidence item, qualification predicate, aggregate result, or qualification status. A label such as `telemetry`, `informational`, or `non-dispositive` cannot override its actual effect.

Candidate handling:

- Informational telemetry: retain in the follow-up stream; no change to the finalized run.
- Potentially adverse telemetry: open a linked review case; do not silently change the old verdict.
- Confirmed adverse evidence: require an authorized new review/requalification lifecycle under ODR-08; preserve the original run and verdict unchanged.
- If no authorized review decision exists, status of the new review remains OPEN/BLOCKED; the old record remains historically immutable.

A follow-up record may trigger review. It cannot itself grant authority, supersede a decision, or rewrite the original qualification result.

## 4. Candidate NDP-08 protocol: manifest first, receipt as the commit point

### 4.1 Objects and digest boundaries

**Pre-finalization Manifest (PFM)**

The PFM freezes the complete evidence inventory up to the proposed closure boundary. It includes the run identity, protocol/schema versions, last included event sequence, inventory revision, canonicalization profile, and references/digests for all required evidence.

The PFM MUST NOT include its own digest, the finalization receipt, or the Final Result. Its canonical bytes and digest are calculated after the inventory is frozen.

**Finalization Receipt (FR)**

The FR binds at least:

- run identity and finalization identity;
- PFM identity and digest;
- last included event sequence / closure boundary;
- protocol and canonicalization versions;
- computed aggregate classification and its derivation reference;
- receipt identity, issuer/provenance, and integrity metadata.

The FR is the single authoritative commit record that makes finalization effective. It is not a prerequisite that can only be created after an already-effective FINALIZED state.

**Final Result**

The Final Result is a deterministic projection derived from the validated PFM and FR. It references both by stable identity and digest. It is not an input to the PFM digest and is not required to create the FR.

### 4.2 Proposed state transition

`OPEN → EVIDENCE_CLOSING → READY_TO_FINALIZE → FINALIZED`

- `OPEN`: run journal and evidence may be recorded.
- `EVIDENCE_CLOSING`: execution is closed; required evidence is checked and flushed.
- `READY_TO_FINALIZE`: inventory, references, required checks, and aggregate classification validate; PFM is frozen and its digest is verified.
- `FINALIZED`: exactly one valid FR is durably accepted and binds the PFM.

`BLOCKED` and `FAILED` are terminal aggregate outcomes with diagnostic closure records. They must not be silently reopened as the same run.

**Commit-point rule:** before a valid FR exists, the run is not FINALIZED. Acceptance of the unique valid FR is the finalization commit point. This resolves the circularity in which the receipt would otherwise be both prerequisite and consequence of FINALIZED.

### 4.3 Partial publication and recovery

| Observed state | Classification / permitted recovery |
|---|---|
| No PFM | Not finalized; remain in closing or BLOCKED according to missing evidence. |
| PFM written but digest/read-back cannot be verified | BLOCKED; do not issue FR. |
| Valid PFM exists, no FR | Not finalized. A deterministic retry may re-verify the same PFM; it must not invent a different closure boundary. |
| Valid FR exists, Final Result absent | Finalization is committed. Recompute/re-publish the Final Result deterministically from the PFM and FR; do not append a new run event or issue a second effective FR. |
| Retry produces a different PFM digest or closure boundary for the same finalization identity | FAIL or conflict requiring explicit adjudication; never silently replace the original PFM. |
| Multiple different FRs claim the same run/finalization identity | FAIL. |
| FR references missing, mismatched, or unverifiable PFM | BLOCKED if absent/unverifiable; FAIL if contradictory identity/digest evidence is proven. |

This is a logical recovery contract, not a claim that any storage backend currently provides atomic or durable writes.

### 4.4 Idempotency and atomicity requirements still open

Before normative acceptance, specify:

1. Exact idempotency key and uniqueness scope.
2. Canonical serialization, digest algorithm/domain separation, and excluded fields.
3. How PFM and FR writes achieve the declared durability tier.
4. Whether FR creation uses an atomic create-if-absent primitive or an equivalent verifiable mechanism.
5. Crash points before, during, and after FR publication.
6. Recovery authority and handling of ambiguous write outcomes.
7. Retention and independent read-back requirements for PFM and FR.
8. Whether a valid FR can be independently verified without relying on the producer's in-memory state.

No atomicity, crash-safety, or durability guarantee may be inferred from a successful API call, process close, checksum, or hosted-CI artifact upload alone.

## 5. Joint invariant set proposed for Owner review

| ID | Candidate invariant | Failure consequence |
|---|---|---|
| JF-01 | One run has one ordered event journal and one immutable closure boundary. | Contradictory ordering/identity: FAIL; missing boundary: BLOCKED. |
| JF-02 | No same-run event is admissible after finalization. | Proven post-finalization append: FAIL. |
| JF-03 | Follow-up telemetry has a distinct identity/stream and explicit correlation to the closed run. | Missing/unverifiable provenance: BLOCKED; identity collision/forgery: FAIL. |
| JF-04 | Follow-up telemetry cannot mutate original evidence, PFM, FR, or Final Result. | Proven mutation: FAIL. |
| JF-05 | Dispositive effect is determined by semantic impact, not producer-supplied label. | Misclassification that changes a result: FAIL. |
| JF-06 | Adverse follow-up information triggers a linked review/requalification path; it does not rewrite history. | Missing required review: BLOCKED; unauthorized supersession/edit: FAIL. |
| JF-07 | PFM is frozen and verified before FR issuance. | Missing/unverifiable PFM: BLOCKED; digest contradiction: FAIL. |
| JF-08 | Exactly one valid FR is the finalization commit point. | Missing FR: BLOCKED; conflicting FRs: FAIL. |
| JF-09 | Final Result is derived from and references the PFM and FR; it is not included in the PFM digest. | Missing link: BLOCKED; contradictory digest/result: FAIL. |
| JF-10 | Retries are idempotent and cannot change the closure boundary or replace historical evidence. | Ambiguous outcome: BLOCKED; conflicting replacement: FAIL. |

These are proposed invariants only. They must not be added to an active normative baseline without verified authority and approval.

## 6. Dependency closure

| Decision / register | Required joint treatment |
|---|---|
| ODR-03 | Event identity, ordering, provenance, source authority, trust domain, and observer independence. |
| ODR-04 / ODR-05 | Canonicalization, scope grammar, digest inputs, inventory identity and revision binding. |
| ODR-06 / NDP-02 | Complete obligation population and stable identity/cardinality before the PFM can claim completeness. |
| NDP-03 / ODR-08 | Refusal, retry, immutable decisions, supersession authority, effective-decision resolution. |
| ODR-07 / NDP-07 | Run terminality, late telemetry, follow-up stream, adverse-event trigger and retention. |
| NDP-08 | PFM/FR/Final Result protocol, commit point, idempotency, partial publication and recovery. |
| PR #124 v4.9 | Conflict register, source/authority/effective-time traceability, QEL completeness and baseline change control. |

PR #99's G9 → G10 CO-DECISION relationship remains appropriate as a proposal. It must not be converted to a certified dependency edge until the joint decision is accepted and all active dependencies are reconciled.

## 7. Adversarial acceptance matrix — specification only

| Case | Input condition | Expected result |
|---|---|---|
| A01 | Same-run event appended after valid FR | FAIL |
| A02 | Follow-up telemetry references unknown run | BLOCKED |
| A03 | Follow-up telemetry attempts to alter PFM/FR/result | FAIL |
| A04 | Telemetry labelled non-dispositive but changes qualification status | Treat as dispositive; require authorized review path |
| A05 | Adverse follow-up record exists but no review authority/decision | Review BLOCKED; original run unchanged |
| A06 | PFM missing or digest cannot be verified | BLOCKED |
| A07 | FR absent after PFM publication | Not FINALIZED; deterministic retry only |
| A08 | FR exists but Final Result projection is missing | Recompute projection; no second FR |
| A09 | Two conflicting FRs | FAIL |
| A10 | Retry changes PFM digest or closure boundary | FAIL / conflict adjudication |
| A11 | Final Result digest/reference disagrees with PFM or FR | FAIL |
| A12 | FR claims durability unsupported by its declared failure model | BLOCKED |
| A13 | Historical verdict is edited instead of creating a linked new review | FAIL |
| A14 | Valid informational follow-up record with no adverse effect | Retain separately; original result unchanged |

These cases are proposed test requirements; no tests were executed by this document.

## 8. Unresolved Owner decisions

The following decisions are still required and are not inferred from this reconstruction:

1. Select strict same-run terminality and approve or reject the separate follow-up stream model.
2. Define the authoritative source and trust model for follow-up telemetry.
3. Define the adverse-event review trigger and who may authorize requalification/supersession.
4. Select the finalization commit-point semantics: FR acceptance as commit point, or an alternative fully specified protocol.
5. Approve the PFM/FR/Final Result identity and digest boundaries.
6. Define atomicity, idempotency, crash recovery, durability tier and independent verification requirements.
7. Define the relationship between the historical run verdict and any later qualification-status notice.

Each decision requires exact scope, rationale, effective boundary, authority basis, approval record and residual risks.

## 9. Explicit non-actions and gate disposition

- No ODR or NDP item is marked ACCEPTED by this document.
- No normative conflict is marked RESOLVED.
- No dependency graph is certified.
- No schema, validator, runtime, workflow, fixture, filesystem, cleanup, or migration change is made.
- No test, T1, production operation, or qualification run is executed.
- Runs #2–#5 and their evidence remain untouched.
- HPR-02 remains **FAIL / BLOCKED**.
- T1 / production qualification remains **NOT AUTHORIZED**.

**Review outcome:** NDP-07/NDP-08 remain a coupled BLOCKING decision package. The candidate protocol is ready for Owner review only after ODR-03/07/08 and the relevant digest/obligation dependencies are reconciled.
