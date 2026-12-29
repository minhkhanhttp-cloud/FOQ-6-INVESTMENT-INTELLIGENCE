# O3D-03 JQ-04 — Time/Interval Semantics and Late-Evidence Materiality Review v0.1

**Record date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Record type:** Documentation-only design analysis; non-normative.  
**Parent:** PR #156 — Snapshot Identity/Integrity and Source Closure Evidence Review v0.1.  
**Decision authority:** JQ-04 Owner Decision Record — Option C.  
**Purpose:** Analyze the distinction between evidence delivered after closure that pertains to an earlier interval and an operation that actually occurred after that interval's boundary. Identify the evidence needed to classify late materiality without selecting a clock, ordering mechanism, source API, threshold, schema, or qualification criterion.

## 1. Status and governing limits

The Owner accepted **JQ-04 Option C — Immutable finalization plus separately versioned late-evidence reassessment** as a design direction only.

This review is a continuation of the non-normative analysis in PR #156. It does not close JQ-04, adopt new technical semantics, select a time source, or define a qualification rule.

The following remain controlling:

- AO and IOJ remain independent sources with distinct source identities, epochs, provenance, health, continuity, integrity, and source-local ordering/position evidence.
- A shared comparison boundary does not require equal AO/IOJ source IDs, epochs, sequence values, or positions.
- JQ-03 requires a partial order where supported; wall-clock timestamps or semantic similarity must not be used to manufacture a total order.
- MATCHED does not establish authorization, coverage completeness, interval closure, qualification, or PASS.
- Under JQ-02, zero/silent AO or IOJ evidence cannot support a “no protected operation occurred” conclusion until JQ-01, JQ-03, and JQ-04 are sufficiently specified, reviewed, and qualified for the claimed scope.
- Missing, ambiguous, delayed, unverifiable, or incomplete evidence remains BLOCKED unless positive evidence independently establishes prohibited, unauthorized, unbound, or out-of-scope activity under existing rules.
- The original finalized snapshot must remain inspectable; later evidence must not silently mutate it.

## 2. Core distinction: occurrence versus evidence availability

A record's arrival after closure is a statement about evidence availability. It is not, by itself, a statement about when the represented operation occurred.

At least five conceptually distinct temporal facts may be relevant:

| Temporal fact | Meaning | Limitation |
|---|---|---|
| Event occurrence | When the represented operation actually occurred | May be unavailable, estimated, or reported by a source with bounded clock uncertainty |
| Source observation | When a particular source observed or captured the operation | Does not necessarily equal occurrence time |
| Record creation/emission | When the source or collection path created/emitted the evidence record | Does not independently prove event occurrence |
| Receipt/ingestion | When the evidence entered the receiving system or evidence package | Establishes availability to the receiver, not event time |
| Observation-interval boundary/closure | The declared end boundary of the observation/obligation interval, under its still-unresolved inclusion and source semantics | Does not establish that all source records or closure attestations have arrived, or that a snapshot has been finalized |
| Source-closure assertion | When a source/collector issues an assertion about its final covered position/extent, health, continuity, and pending/buffered-record disposition | Is an evidence artifact about source-local coverage; its issue time is not automatically the interval end or snapshot-finalization time, and the assertion does not prove its own completeness |
| Snapshot finalization | When a specific evidence-set inventory and assessment are frozen/issued as a snapshot | Does not redefine the observation interval boundary, substitute for source-closure evidence, or prove source coverage completeness |

These facts must not be collapsed into a single timestamp or treated as interchangeable.

A later receipt can represent:
1. an operation that occurred inside the earlier interval but was observed, emitted, transported, or ingested later;
2. an operation that occurred after the earlier interval boundary;
3. a record whose interval relationship cannot currently be established; or
4. a duplicate, replay, correction, conflict, or derivative representation of evidence already known.

The classification must be supported by provenance and source-specific semantics, not by receipt time alone.

## 3. Interval boundary semantics remain an explicit open question

A declared interval requires an unambiguous boundary reference. The design must eventually clarify, without presuming a particular representation:

- which governed run/obligation and frozen plan the interval belongs to;
- which boundary definition is used for the beginning and end of the interval;
- whether boundary inclusion/exclusion is defined and how an event exactly at a boundary is treated;
- which temporal fact governs interval membership for the relevant claim (operation occurrence, source observation/capture, or another explicitly justified source event), especially when occurrence and observation straddle the interval boundary;
- whether the source's claimed coverage is defined by operation occurrence, observation/capture, or a separately specified collection guarantee; these must not be assumed equivalent;
- how observation-interval closure is distinguished from source-closure assertion/attestation and snapshot finalization, including periods between these events in which records or closure evidence can still arrive;
- which clock domain or source-local ordering facts are relevant;
- how clock uncertainty, discontinuity, adjustment, restart, and unavailable time are represented;
- how the interval relates to source-local epochs and final covered positions;
- how a later correction to a temporal assertion is attributed and preserved.

This review does **not** choose closed/open interval notation, a timestamp precision, clock source, monotonic clock, watermark, sequence convention, tolerance, grace period, or tie-breaking rule.

A timestamp that numerically falls before a boundary is not sufficient by itself if its provenance, clock domain, uncertainty, or relationship to the represented event is unsupported.

Likewise, a timestamp after a boundary is not sufficient by itself to prove that the operation occurred after closure.

## 4. Source-local temporal evidence and partial ordering

AO and IOJ must be evaluated independently.

For each source, a future specification must identify what source-local evidence can support:
- the source identity and epoch to which the record belongs;
- the source-local position/extent represented by the record;
- the relationship between the record and that source's final covered position;
- whether a restart, discontinuity, loss, overflow, truncation, or unobserved period affects the ordering claim;
- whether the source's temporal assertions are original, derived, corrected, or reconstructed.

Cross-source ordering must not be inferred merely because AO and IOJ timestamps appear comparable. If a causal or ordering relationship is not supported, the relationship remains unknown or partially ordered.

A source-local final position is not a shared global boundary and need not equal the other source's final position. Reconciliation must preserve both positions and explain the supported relationship to the shared declared interval.

## 5. Late-evidence materiality is more than interval membership

Determining that a record pertains to an earlier interval is necessary but not sufficient to determine its impact.

Materiality review should keep at least these questions distinct:

1. **Identity and provenance:** Is this a raw source record, a source correction, a collector derivative, a replay, or a reconstructed artifact? Can its origin and custody be supported?
2. **Interval relationship:** What evidence connects the represented operation to the earlier interval and its frozen boundary?
3. **Source coverage relationship:** Does it fall within the source's claimed covered extent, after its reported final position, or in a known gap/unknown region?
4. **Integrity and authenticity:** Is the record unchanged from the relevant source assertion, and is the source/issuer attribution supportable?
5. **Multiplicity and replay:** Is it a distinct operation, duplicate delivery, replay, correction, split/aggregate representation, or unresolved conflict? Similar attributes or timestamps must not collapse distinct operations.
6. **Correlation:** What affirmative evidence supports any AO/IOJ relationship? Preserve unmatched and ambiguous records; do not manufacture a match.
7. **Scope and authority:** Does the represented operation map to the frozen plan, catalogue/profile, platform/build, tier/capability, run, and obligation? A temporal match does not establish authorization.
8. **Assessment impact:** Does the evidence change coverage, continuity, reconciliation, a positive prohibited-activity finding, or the support for a previously issued bounded conclusion?
9. **Downstream impact:** Which later decisions or gate assessments relied on the original assessment, and what separately authorized review is required?

Materiality is therefore an evidence-and-impact assessment, not merely a comparison of two timestamps.

## 6. Candidate classification matrix for review

The following matrix is an analytical aid only. It is not a normative disposition table or an approved precedence rule.

| Evidence condition | Safe interpretation pending approved rules |
|---|---|
| Receipt occurs after finalization; affirmative evidence supports occurrence within the earlier interval | Candidate late evidence for a separately versioned reassessment; preserve original snapshot |
| Receipt occurs after finalization; affirmative evidence supports occurrence after the earlier interval boundary | Candidate subsequent-interval/obligation evidence; do not insert into the earlier snapshot |
| Receipt occurs after finalization; occurrence interval cannot be established | BLOCKED for the affected interval claim; preserve separately pending classification |
| Source-local position places the record within a supported earlier covered extent, with provenance and continuity intact | Relevant source-local evidence candidate; still assess integrity, multiplicity, scope, correlation, and impact |
| Record appears beyond the source's final covered position | Do not infer either an earlier-interval event or a post-closure event from position alone; resolve source semantics and boundary relationship |
| Source epoch changed or ordering continuity is broken | BLOCKED where the break prevents a supportable interval/order claim |
| Timestamp conflicts with source-local ordering or causal evidence | Preserve the conflict; do not silently select one clock or fabricate a total order |
| Record is a confirmed duplicate/replay of already inventoried evidence | Preserve provenance and multiplicity accounting; do not count it as a distinct operation without support |
| Record may be a duplicate or a distinct operation, but evidence is insufficient | BLOCKED for the affected reconciliation/materiality claim |
| Record is a correction to an earlier source assertion | Preserve both the prior assertion and correction lineage; assess the effect through reassessment |
| Record positively establishes prohibited, unauthorized, unbound, or out-of-scope activity | Apply the existing positive-evidence FAIL rule; preserve original and reassessment lineage |
| Record is relevant but does not alter the supported assessment | Record the reassessment and its rationale; do not rewrite the original snapshot |
| Record undermines a source-coverage or continuity assertion | The affected claim cannot rely on the earlier assertion without separately supported reassessment; unresolved scope remains BLOCKED |

No new FAIL condition is created by uncertainty, lateness, missing timestamps, or source disagreement alone.

## 7. Reassessment consequences under the accepted Option C direction

The selected direction requires immutable finalization and separately versioned reassessment. This review identifies the following questions as necessary to resolve later, without selecting their answers:

- What uniquely identifies the original snapshot and each reassessment?
- How is each late item linked to the exact source, source epoch, original interval, and original evidence-set inventory?
- How is the distinction between newly received evidence and a correction to previously inventoried evidence preserved?
- How is the rationale for interval classification and materiality attributed to an authorized reviewer/process?
- How are the original assessment, new assessment, and their respective evidence inventories kept inspectable?
- How is the currently effective assessment identified without deleting or rewriting historical assessments?
- What happens when a later reassessment changes a prior negative-evidence support claim, identifies positive prohibited activity, or remains BLOCKED?
- How are downstream decisions identified and referred for separately governed reconsideration?

The original snapshot's historical status and its later challenge must remain distinguishable. “Finalized” means the issued evidence set and assessment are frozen as issued; it does not mean immune to later evidence or challenge.

No automatic reopening, gate transition, supersession policy, or PASS/FAIL recomputation is selected here.

## 8. Interaction with snapshot and source closure

The time/interval analysis must connect to the two assurance areas reviewed in PR #156:

- **Snapshot identity/integrity:** the original snapshot must identify the exact evidence set and assessment issued. Late evidence and reassessment must have separate identities and explicit lineage.
- **Source closure:** each source's closure evidence must support its own final covered position, health, continuity, loss/overflow state, and pending/buffered-record disposition.
- **Evidence-set accounting:** closure evidence, source-local positions, and their provenance must be included in or explicitly referenced by the snapshot inventory. Their later arrival must be represented as later evidence, not silently implied to have been present at finalization.
- **Boundary linkage:** the source-local temporal assertions must be related to the exact frozen interval and plan without requiring AO/IOJ identity or position equality.
- **Uncertainty:** if closure evidence arrives late or its relationship to the original interval cannot be established, the affected claim remains unresolved/BLOCKED pending approved rules.

A finalized snapshot can be immutable yet incomplete. A source closure statement can be authentic yet fail to prove complete coverage. Neither assurance claim substitutes for the other.

## 9. Adversarial and ambiguity scenarios to resolve before qualification design

These are design-review scenarios, not approved test cases and not authorization to execute tests:

1. Event occurs before the boundary but record is emitted and received after finalization.
2. Event occurs after the boundary but a source clock reports an earlier time.
3. Source clock moves backward or is corrected across a restart.
4. Source epoch changes while buffered records from the prior epoch remain in transit.
5. Record arrives after closure with a source-local position that conflicts with the claimed final covered position.
6. AO and IOJ provide apparently conflicting times but no supported cross-source causal ordering.
7. A delayed record duplicates an earlier record with a different transport/receipt identity.
8. A correction changes an earlier timestamp, operation identity, or source-local position.
9. Multiple real operations share similar timestamps and attributes and must retain multiplicity.
10. A record is split or aggregated across source records, making one-to-one correlation unsupported.
11. A record arrives after finalization with missing or unverifiable provenance.
12. Closure evidence itself arrives late and changes the support for source health, continuity, or pending-record disposition.
13. The record is temporally relevant but outside the frozen plan/catalogue/profile applicability.
14. A late record changes the evidence supporting a previously issued assessment relied upon by a downstream decision.
15. An operation is asserted to have occurred before the interval boundary but is first observed/captured after that boundary; determine whether the applicable claim is occurrence-based or observation-coverage-based without conflating the two.

No expected PASS/FAIL threshold, synthetic-to-host inference, or execution result is defined by this list.

## 10. Unresolved decisions and sequencing dependencies

Before qualification design, the project still needs explicit review and resolution of:

1. Interval boundary definition and boundary inclusion semantics, including which temporal fact governs membership for each claimed scope.
2. Temporal fact vocabulary and provenance for occurrence, observation/capture, creation/emission, receipt/ingestion, observation-interval closure, and snapshot finalization, keeping the latter two distinct.
3. Source-specific clock/ordering capabilities, uncertainty, restart, epoch, and continuity semantics.
4. Source-local final covered position and its relationship to pending/buffered/in-transit records.
5. Rules for partial ordering and the limits of cross-source temporal comparison.
6. Evidence sufficiency for classifying earlier-interval late evidence versus a subsequent operation.
7. Materiality dimensions and impact on coverage, reconciliation, assessment, and downstream decisions.
8. Duplicate/replay/correction/conflict and multiplicity handling.
9. Reassessment attribution, version lineage, effective assessment, and downstream review authority.
10. Cross-decision consistency and explicit identification of any separately governed interfaces.

These dependencies do not authorize selection of a mechanism or qualification criterion. No formal crosswalk to ODR-02/04/07 or CLS-05/06/07 is inferred.

## 11. Explicit non-authorization

This document does not authorize:
- normative adoption or amendment of any JQ, ODR, CLS, O3D-03, or PR #64 contract;
- selection of a clock, timestamp authority, interval notation, watermark, sequence convention, source API, timeout, grace period, drain/flush/acknowledgement mechanism, retry policy, schema, algorithm, diagnostic code, or qualification threshold;
- schema, validator, runtime, collector, instrumentation, adapter, workflow, installer, or test implementation;
- test execution, T0/T1/T2/T3/T4 execution, or qualification;
- filesystem, fixture, cleanup, migration, preservation, or user-data operations;
- changes to Runs #2–#5;
- merge of this or any stacked PR;
- closure of JQ-04 or ODR-03, HPR-02 PASS, Phase A approval, Phase B authorization, or release.

No tests or qualification were run. This is documentation-only design analysis and remains non-normative.

## 12. Provenance

Prepared as a continuation of PR #156 by reviewing the JQ-04 Owner Decision Record and option package, the JQ-03 layered independent-correlation package, the JQ-04 cross-decision consistency review, and the snapshot/source-closure review. This document records analysis of temporal and materiality gaps; it is not independent operational evidence and does not supersede any Owner Decision Record.
