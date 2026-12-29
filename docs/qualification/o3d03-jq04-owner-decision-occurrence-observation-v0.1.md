# O3D-03 JQ-04 — Owner Decision Package: Occurrence vs Observation Interval Membership v0.1

**Record date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Record type:** Owner Decision Package; analysis-only, non-normative, pending Owner review.  
**Parent review chain:** PR #156 (snapshot/source closure), PR #157 (time/interval and late-evidence materiality), PR #158 (cross-review).  
**Purpose:** Present materially different ways to reason about interval membership when an operation's asserted occurrence and a source's observation/capture may fall on opposite sides of a declared interval boundary. No option is selected by this package.

## 1. Decision status and controlling limits

This package requests an Owner-level direction only if and when the Owner chooses to make one. It does not record an Owner decision.

The accepted JQ-04 Option C remains a design direction only: immutable snapshot finalization plus separately versioned late-evidence reassessment. JQ-02's interim restriction remains controlling: empty or silent AO/IOJ evidence cannot support the conclusion “no protected operation occurred” until JQ-01, JQ-03, and JQ-04 are sufficiently specified, reviewed, and qualified for the claimed scope.

AO and IOJ remain independent sources. Preserve source identity, epoch, provenance, health, continuity, integrity, and source-local ordering/position. JQ-03 partial-order constraints remain in force; do not manufacture a total order from wall-clock timestamps or semantic similarity. MATCHED does not establish authorization, coverage completeness, interval closure, qualification, or PASS.

JQ-04 remains OPEN. ODR-03 remains OPEN to the extent already recorded. HPR-02 remains FAIL/BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED. No Runs #2–#5 changes are proposed.

## 2. The decision problem

A declared observation/obligation interval has a boundary. An operation may be asserted to have occurred before that boundary while a source first observes/captures it after the boundary. Conversely, a source may report an observation before the boundary while the represented operation is asserted to have occurred later, or the temporal relationship may be unknown.

At least three distinct claims may be involved:

1. **Operation-membership claim:** whether the represented operation occurred within the governed interval.
2. **Source-observation-coverage claim:** whether a particular source observed/captured the operation within its claimed coverage of that interval.
3. **Evidence-availability claim:** whether the relevant record was created/emitted, received/ingested, and included in the original finalized evidence set or a later reassessment.

These claims are related but not interchangeable. The question is not simply which timestamp is “the right timestamp”; it is which claim the interval is intended to support and what evidence can support that claim.

**Evidence availability is not an interval-membership basis by itself.** Record creation/emission, receipt/ingestion, transport, and inclusion/reference in an evidence-set inventory describe when evidence was created, became available, or was accounted for. Snapshot finalization describes when a particular evidence set and assessment were frozen/issued. None of these facts becomes the operation-occurrence time or source-observation time merely because it determines when a record became available or entered a snapshot. Their relationships to the governed interval and to reassessment remain separate questions.

## 3. Comparison models for Owner consideration

The three labels below are local **comparison-model labels, not an exhaustive or closed choice set**. They are unrelated to the accepted **JQ-04 Option C**, which refers only to immutable snapshot finalization plus separately versioned late-evidence reassessment. No crosswalk between that accepted governance direction and any model below is intended or implied.

They do not exhaust the unresolved questions recorded in PR #157. Another explicitly justified claim-specific temporal fact/event may be considered as a possible basis for interval membership only where its role in the relevant claim is independently justified. Separately, a collection guarantee may support a source-coverage claim if that guarantee is independently specified and justified. A collection guarantee is not itself a temporal fact or an interval-membership basis by default; it must not be treated as one unless a future explicit, claim-specific justification defines that role. These are distinct unresolved questions. No alternative temporal basis or collection guarantee is defined, recommended, or adopted here, and no additional model is implied merely because either concept exists.

### Comparison Model A — Occurrence-based interval membership

**Concept:** Membership of the represented operation in the interval is determined by the supported operation-occurrence fact, rather than by when a particular source first observed/captured it.

**Potential strengths**
- Aligns interval membership with the time the protected operation is asserted to have happened.
- Allows a record first received after interval closure/finalization to be considered late evidence about an earlier-interval operation, if its occurrence relationship is affirmatively supported.
- Avoids treating observation delay alone as proof that the operation belongs to a later interval.

**Material risks and limitations**
- Operation occurrence may be unavailable, estimated, source-reported, clock-uncertain, or difficult to authenticate.
- A source may not have observed the operation within the interval; occurrence evidence cannot silently prove source-observation coverage.
- If occurrence is reconstructed from a later record, provenance and temporal attribution may be circular or insufficient.
- A source-local final covered position does not by itself establish occurrence time or interval membership.

**Evidence questions**
- What source or independent evidence can support occurrence time and operation identity?
- How are clock domain, uncertainty, correction, restart, and causal provenance represented?
- How is an occurrence claim distinguished from a later reconstruction or assertion?
- What happens when occurrence is unknown or conflicts with source-local ordering?

**Late-evidence consequence**
- Later receipt may be classified as candidate late evidence for the earlier operation interval only where affirmative evidence supports occurrence membership.
- The same record may still reveal a gap or limitation in the source's observation coverage.
- If occurrence membership cannot be supported, the affected interval claim remains unresolved/BLOCKED under the controlling interim posture.

### Comparison Model B — Observation-based interval membership

**Concept:** Membership for the relevant source-coverage claim is determined by when that source observed/captured the operation, rather than by the operation's asserted occurrence time.

**Potential strengths**
- Ties the claim directly to the source's observable coverage and source-local evidence.
- Can make the source-coverage question more directly assessable where the source provides qualified capture semantics and continuity evidence.
- Avoids assuming that a later source record proves the source observed the operation within the earlier interval.

**Material risks and limitations**
- An operation that occurred inside the interval but was observed after its boundary may be excluded from that source's in-interval observation claim, even though it remains relevant to the earlier operation interval.
- This can conflate “not observed within the interval” with “operation did not occur within the interval” unless the claims are carefully separated.
- Observation/capture semantics may differ across AO and IOJ; source-specific definitions and guarantees would be required.
- Source observation time alone does not establish operation occurrence time, authorization, or scope.

**Evidence questions**
- What exactly constitutes observation/capture for each source?
- Does the source timestamp represent capture, detection, buffering, record creation, or later emission?
- What evidence establishes source continuity and treatment of buffered, queued, delayed, or in-transit records?
- How are observations first captured after the boundary but attributed to earlier operations represented?

**Late-evidence consequence**
- A record first observed after the boundary would not, solely by its observation time, establish in-interval observation coverage.
- It may nevertheless be relevant to an earlier operation-membership claim, which this option alone does not resolve.
- Missing or delayed observation evidence cannot be used to infer absence under JQ-02.

### Comparison Model C — Dual independent claims: operation membership plus source-observation coverage

**Concept:** Keep operation interval membership and each source's observation-coverage relationship as separate claims. Evaluate each with its own relevant temporal fact and evidence; do not force one to substitute for the other.

**Potential strengths**
- Represents the occurrence/observation straddle without collapsing two different assurance questions.
- Makes it possible to say, where evidence supports it, that an operation belongs to an earlier interval while a source first observed it after that interval.
- Preserves the ability to identify a source-coverage gap or limitation without misclassifying the operation itself.
- Fits the existing distinction between operation occurrence, source observation, source closure, evidence receipt, snapshot finalization, and reassessment.

**Material risks and limitations**
- Requires more than one claim and may increase evidence, review, and reassessment complexity.
- Needs explicit boundaries for each claim, source-specific observation semantics, and a clear statement of what each source can actually attest.
- Does not itself solve uncertain occurrence, weak provenance, broken source continuity, or missing closure evidence.
- Without disciplined claim separation, downstream consumers may still collapse the two results into one status.

**Evidence questions**
- Which governed claim is being made for each interval and source?
- What evidence independently supports operation identity/occurrence and source observation/capture?
- How are the two claims linked without assuming equal source IDs, epochs, sequence values, or positions?
- How are disagreement, unknown relationships, source gaps, and later corrections preserved?
- How does the evidence-set inventory record both claims and their distinct source artifacts?

**Late-evidence consequence**
- A late record can affect the operation-membership claim, the source-observation-coverage claim, both, or neither; the impact must be stated separately.
- A record may support earlier operation occurrence while remaining outside the source's in-interval observation coverage.
- Reassessment can update the affected claim(s) without silently rewriting the original finalized snapshot.
- Unresolved classification remains BLOCKED for the affected claim; it does not create a new FAIL condition by lateness or uncertainty alone.

## 4. Side-by-side comparison

| Dimension | Comparison Model A: occurrence-based | Comparison Model B: observation-based | Comparison Model C: dual claims |
|---|---|---|---|
| Primary question | Did the operation occur in the interval? | Did this source observe/capture it in the interval? | Answer both questions independently |
| Temporal fact primarily relevant | Supported occurrence | Source-specific observation/capture | Occurrence for operation claim; observation for source-coverage claim |
| Late record first received after finalization | May be late evidence for earlier operation if occurrence is supported | Receipt alone does not establish in-interval observation | Assess each claim separately |
| Operation before boundary, observation after | Earlier operation membership may be supported; source coverage remains separate/open | Not in the source's in-interval observation claim solely on this evidence | Earlier operation claim may be supported; in-interval source observation claim may not be |
| Source closure relevance | Supports source evidence/coverage context, not occurrence by itself | Central to source-coverage claim, subject to sufficiency | Supports each source-coverage claim independently |
| Main ambiguity risk | Weak or reconstructed occurrence time | Confusing observation coverage with operation occurrence | Complexity and accidental downstream collapse |
| AO/IOJ independence | Must remain | Must remain | Must remain separately for each source |
| JQ-02 negative-evidence restriction | Unchanged | Unchanged | Unchanged |

This table is comparative analysis, not a precedence rule or approved disposition matrix.

## 5. Worked boundary scenarios

The following scenarios are conceptual examples only. They are not test cases and define no expected PASS/FAIL outcome.

### Scenario 1 — Occurrence before boundary; first observation after boundary

- An operation is asserted to have occurred before the interval boundary.
- AO first captures/records it after the boundary.
- The record is received after snapshot finalization.

Questions:
- What supports the occurrence assertion and its relationship to the interval?
- Does AO's later capture expose an in-interval observation-coverage gap, a delayed capture, or an unresolved source behavior?
- Is there source-local continuity and closure evidence covering the relevant period?
- Does the record change the original snapshot's assessment, and what separately versioned reassessment is required?

Comparison Model A must not treat later receipt as proof of later occurrence. Comparison Model B must not treat occurrence evidence as proof of in-interval AO observation. Comparison Model C keeps both claims distinct.

### Scenario 2 — Observation before boundary; occurrence after boundary

- A source observation/capture is timestamped before the boundary.
- The represented operation is supported as occurring after the boundary, or the temporal relationship is disputed.

Questions:
- Does the source timestamp refer to capture, detection, buffering, or another event?
- Is the record misattributed, predictive, pre-operation context, or a different operation?
- Can source-local ordering or causal evidence resolve the relationship?

No option permits silently substituting observation time for operation occurrence.

### Scenario 3 — Occurrence and observation times unavailable or conflicting

- Receipt is after finalization.
- Source clocks are uncertain or discontinuous.
- AO and IOJ evidence cannot be placed in a supported cross-source order.

Questions:
- Which claim, if any, remains supportable from independent evidence?
- Which claim is BLOCKED?
- Are there source-local facts that remain valid despite the cross-source uncertainty?

Do not manufacture a total order. Uncertainty alone does not create a new FAIL condition.

### Scenario 4 — Source closure evidence arrives after snapshot finalization

- The original snapshot is frozen without a closure artifact that has not yet arrived.
- A source-closure assertion later arrives and claims a final covered position and pending-record disposition.

Questions:
- What exactly was included/referenced in the original evidence-set inventory?
- How is the late closure artifact separately inventoried and linked to the original snapshot?
- Does it support, qualify, or undermine the source-coverage claim?
- What reassessment identity and downstream review are required?

Do not backfill the original snapshot or infer completeness from the closure assertion's existence alone.

## 6. Interaction with snapshot, source closure, and JQ-04 Option C

Whichever direction is eventually selected, the following distinctions remain necessary:

- **Observation-interval boundary:** defines the interval for a specified claim; its inclusion and temporal semantics remain unresolved.
- **Source-closure assertion:** a source-local evidence artifact about covered extent/position, health, continuity, and pending/buffered records; its issue time is not the interval boundary.
- **Snapshot finalization:** freezes the evidence inventory and assessment actually issued at that time; it does not prove complete source coverage.
- **Late-evidence reassessment:** has a distinct identity and evidence lineage; it does not silently mutate the original snapshot.

The original snapshot inventory must represent what was actually included or referenced at original finalization. Evidence arriving later must be represented as later evidence and linked through a separately versioned reassessment. Exact identity, inventory, and lineage semantics remain OPEN.

A source closure artifact may be authentic without proving complete coverage. A snapshot may be immutable without being complete. Neither substitutes for the other.

### 6.1 Source-closure sufficiency dependencies retained from PR #156

Choosing among Comparison Model A, Comparison Model B, and Comparison Model C does not resolve whether a source has adequately supported its own closure/coverage claim. All source-closure questions in PR #156 remain OPEN, including at least:

- **Exact binding:** the closure artifact's binding to the exact frozen plan, declared interval, applicable profile, source identity, and source epoch.
- **Source-local final covered position/extent:** what the source claims as its final covered position/extent and what source-specific evidence supports that claim. AO and IOJ positions are independent; equality is not presumed.
- **Health and continuity:** evidence of source/collector health over the relevant period and at closure, including gaps, restart, reconnect, disabled periods, truncation, loss, and overflow.
- **Pending and in-flight disposition:** what is known about records buffered, queued, delayed, or in transit; how disposition is evidenced; and where pending state is unknown.
- **Provenance, integrity, and retrievability:** who/what issued the closure artifact, how its origin and integrity are supported, and whether the artifact can be retrieved and inspected.
- **Independent source treatment:** one source's closure evidence cannot attest on behalf of the other; cross-source reconciliation must preserve distinct identities, epochs, positions, and provenance.
- **Residual uncertainty:** the limitations that remain and whether they prevent the particular bounded coverage claim.

Process exit, a quiet period, an empty queue, successful status, or an unsupported “complete” flag is not independently sufficient to establish source closure. A terminal-looking status cannot erase an earlier health/continuity gap or prove that all delayed/in-flight records have been accounted for.

This list preserves the unresolved dependencies identified in PR #156; it does not define a complete normative checklist, evidence threshold, or qualification rule.

## 7. Cross-cutting questions not answered by choosing A, B, or C

The comparison models are not exhaustive. Any other explicitly justified claim-specific temporal fact/event potentially relevant to interval membership must be separately specified and justified for the relevant claim. A separately specified collection guarantee may support a source-coverage claim, but is not by default an interval-membership basis. These two questions must remain distinct; neither is inferred or adopted by this package.

Even an Owner direction on interval membership would not by itself resolve:

1. Interval start/end boundary inclusion and uncertainty.
2. Source-specific meaning of observation/capture and source-local final covered position.
3. Source epochs, restart, continuity, loss, overflow, buffering, queues, and in-transit records.
4. Provenance and integrity of occurrence assertions and observation records.
5. AO/IOJ partial ordering and limits of cross-source correlation.
6. Duplicate, replay, correction, conflict, split/aggregate, and multiplicity handling.
7. Snapshot evidence-set boundary and treatment of not-yet-received artifacts.
8. Reassessment identity, attribution, effective assessment, and downstream decision review.
9. Claim-specific BLOCKED/unknown handling and consistency with JQ-02.
10. Explicit interfaces with other decisions, without inferring formal crosswalks from semantic similarity.

## 8. Decision requested — not yet made

If the Owner wishes to decide this issue, the decision should state:

- whether interval membership is to be considered for operation claims, source-observation claims, or both as distinct claims;
- which comparison model or explicitly described alternative is accepted as a design direction;
- the precise scope of the direction and any exceptions;
- which questions remain OPEN and which records must be updated;
- whether a separate follow-on package is required before any normative specification.

**No option is recommended or adopted by this package.** The comparative analysis is intended to expose trade-offs for Owner review, not to steer or pre-empt the decision.

## 9. Explicit non-authorization

This package does not:
- adopt or amend normative semantics for JQ-01, JQ-02, JQ-03, JQ-04, ODR, CLS, O3D-03, or PR #64;
- close JQ-04 or ODR-03;
- select a clock, timestamp authority, interval notation, watermark, sequence convention, source API, timeout, grace period, drain/flush/acknowledgement mechanism, retry policy, schema, algorithm, diagnostic code, or qualification threshold;
- authorize schema, validator, runtime, collector, instrumentation, adapter, workflow, installer, or test implementation;
- authorize test execution, T0/T1/T2/T3/T4 execution, or qualification;
- authorize filesystem, fixture, cleanup, migration, preservation, or user-data operations;
- change Runs #2–#5;
- authorize merge of this or any stacked PR;
- establish HPR-02 PASS, Phase A approval, Phase B authorization, or release.

No tests or qualification were run. This is documentation-only Owner decision analysis and remains non-normative.

## 10. Provenance

Prepared as a continuation of the PR #156/#157/#158 documentation review chain and refined in response to the documentation-only cross-review recorded in PR #160. The package uses the temporal-fact distinctions and unresolved issues recorded in PR #157, the snapshot/source-closure dependencies recorded in PR #156, and the cross-review findings recorded in PR #158 and PR #160. It does not claim to reproduce or supersede any Owner Decision Record. Formal crosswalks to other decision IDs are not inferred.
