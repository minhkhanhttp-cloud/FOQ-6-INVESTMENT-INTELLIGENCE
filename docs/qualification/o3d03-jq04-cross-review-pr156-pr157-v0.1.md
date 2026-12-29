# O3D-03 JQ-04 — Cross-Review of Snapshot/Source Closure and Time/Late-Evidence Reviews v0.1

**Record date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Record type:** Documentation-only cross-review; non-normative.  
**Reviewed artifacts:** PR #156 (snapshot identity/integrity and source closure); PR #157 (time/interval semantics and late-evidence materiality).  
**Purpose:** Check semantic consistency across source closure, interval boundaries, snapshot finalization, late-evidence classification, and reassessment lineage. This review does not select technical semantics or qualification criteria.

## 1. Review scope and limits

This review compares the exact changed-file patches in PR #156 and PR #157 and the current PR metadata. Both PRs are Open, Draft, unmerged, and reported mergeable at review time. PR #157 is stacked on PR #156.

The review is limited to document-level consistency. It is not independent operational evidence, a qualification result, a test plan, or an Owner decision.

The accepted JQ-04 Option C remains a design direction only: immutable finalization plus separately versioned late-evidence reassessment. JQ-02's interim prohibition on deriving “no protected operation occurred” from empty/silent AO/IOJ evidence remains controlling until JQ-01, JQ-03, and JQ-04 are sufficiently specified, reviewed, and qualified for the claimed scope. AO and IOJ remain independent sources; JQ-03 partial-order constraints remain in force.

## 2. Cross-review result

**No direct contradiction requiring rollback was identified.** One terminology conflation and one material interval-membership gap were identified and clarified in the PR #157 working document. Several substantive semantics remain intentionally OPEN.

### CR-01 — Observation-interval closure and snapshot finalization were conflated

**Finding:** The original PR #157 temporal-facts table used a combined “Closure/finalization” row to describe both the end of the declared interval and issuance of a frozen snapshot/assessment. These are distinct events and must not share one temporal referent.

**Why it matters:** An interval may have ended while source records or closure attestations are still arriving; snapshot finalization may occur later. Treating the two as one boundary can misclassify late evidence or falsely imply that source closure and snapshot issuance are simultaneous.

**Disposition:** Clarified in the PR #157 working branch. The table now distinguishes:
- observation-interval boundary/closure;
- source-closure assertion/attestation; and
- snapshot finalization.

The amendment is a semantic clarification of an open question, not a selected clock or normative boundary rule.

### CR-02 — Operation occurrence and source observation may straddle the interval boundary

**Finding:** PR #157 correctly distinguishes event occurrence from source observation, but its earlier version did not explicitly ask which temporal fact governs interval membership for each claim.

**Why it matters:** An operation may be asserted to have occurred before the interval boundary but first be observed/captured after it. That can be relevant late evidence about an earlier operation, while also exposing a gap in the source's claimed observation coverage. Those are separate assurance questions. The record must not be classified solely by receipt time, nor should occurrence-time evidence automatically be treated as proof that the source observed the operation within the interval.

**Disposition:** Clarified in the PR #157 working branch by adding explicit unresolved questions and an adversarial scenario. No rule was selected for whether a particular claim is occurrence-based, observation-based, or based on another source-specific event.

### CR-03 — Source closure assertion is not the interval boundary

**Finding:** PR #156 treats source closure as a source-local evidence claim tied to final covered position, health, continuity, and pending/buffered-record disposition. PR #157 now separately identifies the source-closure assertion/attestation as an evidence artifact.

**Why it matters:** The time when a source issues a closure assertion may differ from the interval end and from snapshot finalization. Its assertion time does not prove that the claimed final position is complete or that pending/in-transit records are resolved.

**Disposition:** The distinction is explicit in the PR #157 working document. The evidence sufficiency and source-specific semantics remain OPEN under JQ-04.

### CR-04 — Closure evidence and snapshot evidence-set accounting

**Finding:** PR #156 says closure evidence and provenance must be included in or linked from the finalized snapshot's evidence-set accounting, while also requiring late closure evidence to be treated as late evidence. PR #157 clarifies that evidence arriving later must not be implied to have been present at original finalization.

**Assessment:** These statements are compatible if the evidence inventory is time-bounded to what was actually included/referenced at original finalization, and later-arriving closure evidence is separately inventoried and linked through the separately versioned reassessment. Neither document authorizes silently backfilling the original snapshot.

**Remaining question:** The exact evidence-set boundary, representation of unavailable/not-yet-received closure artifacts, and lineage from original snapshot to reassessment remain unresolved. This review does not define them.

### CR-05 — Source-local final covered position is not a global time boundary

**Finding:** Both documents preserve source-local identity/epoch/position and reject equality assumptions across AO and IOJ. PR #157 also warns against inferring interval membership from a record merely appearing beyond a source's final covered position.

**Assessment:** No direct inconsistency identified. A source-local position cannot, by itself, prove when an operation occurred relative to the shared interval boundary.

**Remaining question:** Each source's qualified meaning of final covered position, and its relationship to pending, buffered, delayed, or in-transit records, remains unresolved.

### CR-06 — Reassessment identity and effective assessment remain open

**Finding:** PR #156 requires separately identifiable reassessment lineage and asks how a reviewer determines the currently effective assessment. PR #157 asks the same question and adds downstream-impact review.

**Assessment:** The documents are aligned but do not yet specify:
- stable identity of original snapshot and each reassessment;
- evidence-set and source-local closure linkage;
- treatment of corrections versus newly received evidence;
- authorized attribution of materiality decisions;
- identification of the currently effective assessment;
- downstream decision inventory and review authority.

These are unresolved design questions, not a reason to infer a schema or supersession mechanism.

## 3. Consolidated semantic chain for further review

The current documents support the following conceptual separation, without selecting a technical representation:

1. **Operation occurrence:** when the represented operation is asserted to have happened.
2. **Source observation/capture:** when a particular source observed or captured it.
3. **Record creation/emission:** when the source or collection path created/emitted the record.
4. **Observation-interval boundary:** the declared temporal boundary for the applicable observation/obligation claim.
5. **Source-closure assertion:** when a source/collector issues its source-local closure/coverage statement and pending-record disposition.
6. **Receipt/ingestion:** when the receiving system obtains the record or closure evidence.
7. **Snapshot finalization:** when a specific evidence-set inventory and assessment are frozen/issued.
8. **Late-evidence reassessment:** a separately identifiable later assessment that preserves the original snapshot and records the new evidence and rationale.

These are distinct temporal or evidentiary facts. Their ordering is not presumed to be identical across sources or records. No total order may be fabricated from wall-clock timestamps or semantic similarity.

## 4. Items that remain OPEN

Before qualification design, the following still require explicit Owner/reviewer resolution:

1. Which temporal fact governs interval membership for each relevant claim, and how occurrence/observation divergence is treated.
2. Interval start/end boundary semantics, including inclusion/exclusion and boundary uncertainty.
3. Source-specific clock/ordering capabilities, epoch/restart continuity, and partial-order limits.
4. Meaning and sufficiency of each source's final covered position.
5. Evidence supporting pending, buffered, delayed, queued, and in-transit record disposition.
6. Source-closure attestation provenance, timing, and relationship to the interval and snapshot.
7. Exact evidence-set inventory boundary at original snapshot finalization.
8. Late-evidence identity, interval/source linkage, materiality rationale, and reassessment lineage.
9. Effective-assessment identification and downstream reconsideration authority.
10. Explicit cross-decision interfaces, without inferring formal crosswalks from semantic similarity.

## 5. Explicit non-authorization

This cross-review does not:
- adopt new normative semantics or amend JQ-01/JQ-02/JQ-03/JQ-04, ODR, CLS, O3D-03, or PR #64;
- close JQ-04 or ODR-03;
- select a clock, interval notation, watermark, sequence convention, source API, timeout, grace period, schema, algorithm, validator, or qualification threshold;
- authorize implementation, test execution, T0/T1/T2/T3/T4 execution, or qualification;
- authorize filesystem, fixture, cleanup, migration, preservation, or user-data operations;
- change Runs #2–#5;
- authorize merge of PR #156, #157, or this review;
- establish HPR-02 PASS, Phase A approval, Phase B authorization, or release.

No tests or qualification were run. This is a documentation-only, non-normative cross-review.

## 6. Provenance

Prepared by comparing the PR #156 and PR #157 changed-file patches and current PR metadata on 2026-12-29 (Asia/Ho_Chi_Minh). The PR #157 working document was clarified after the cross-review identified the closure/finalization conflation and the occurrence-versus-observation interval-membership gap. This record is a review artifact, not independent operational evidence and does not supersede any Owner Decision Record.
