# JQ-02 Owner Decision Record — Option C v0.1

**Decision ID:** O3D-03 / JQ-02  
**Status:** ACCEPTED — OPTION C (Layered, dual-source, bounded negative-evidence qualification)  
**Owner decision date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Decision source:** Explicit Owner selection in the FOQ-6 project conversation.  
**Related architecture:** O3D-03 Option B — typed Action Observation plus independently collected operation journal.  
**Related discovery direction:** JQ-01 Option C — governed baseline catalogue + platform discovery profiles + frozen-plan-bound source coverage attestations.  
**Decision package:** `o3d03-jq02-negative-evidence-coverage-completeness-owner-decision-package-v0.1.md`.

## 1. Owner selection

The Owner explicitly selected:

**Option C — Layered, dual-source, bounded negative-evidence qualification.**

The Owner's acceptance selects the design direction described in the JQ-02 decision package, including its bounded-claim conditions, fail-closed disposition, and operational-usability requirements inherited from JQ-01.

## 2. Rationale and accepted principle

An empty or silent Action Observation (AO) stream or independent operation journal (IOJ) does not establish that no protected operation occurred. It establishes only that the source returned no matching records.

A bounded negative conclusion requires independent, source-specific evidence for:
1. the frozen operation universe and declared execution boundary;
2. AO coverage and IOJ coverage for the same claimed scope and interval;
3. source identity, provenance, integrity, health, and continuity;
4. loss, overflow, buffering, restart, crash, startup/shutdown, and interval-gap handling;
5. predeclared independent coverage challenges;
6. AO/IOJ reconciliation, including unmatched, duplicate, reordered, conflicting, unknown, and late records;
7. interval closure and late-evidence disposition.

The accepted design must distinguish:
- no record observed;
- source active;
- source coverage established;
- operation-universe/scope completeness established;
- bounded negative conclusion justified.

No earlier statement implies a later one.

## 3. Interim rule — no negative conclusion before dependent qualification

Until JQ-01, JQ-03, and JQ-04 are sufficiently specified, reviewed, and qualified for the claimed scope:

- No conclusion that “no protected operation occurred” may be drawn from empty/silent AO or IOJ evidence.
- The raw fact “zero matching records observed” may be retained, but it MUST NOT be promoted to an absence/completeness claim.
- Unknown/unsupported operation paths, missing or mismatched source coverage, uncertain collector health/continuity, loss/overflow, unverifiable provenance/integrity, unresolved AO/IOJ reconciliation, unbounded intervals, and unresolved late evidence remain BLOCKED.
- Positive evidence of a prohibited, unauthorized, unbound, or out-of-scope operation is FAIL.
- Missing evidence is not converted to FAIL unless a prohibited operation is positively established.
- A future qualified bounded negative conclusion is not HPR-02 PASS by itself.

This interim restriction is part of the accepted JQ-02 decision, not an optional recommendation.

## 4. Accepted Option C controls

The following controls are accepted as the design direction:

1. Bind the claim to an immutable frozen plan snapshot, exact catalogue/profile versions, platform/build, application/runtime, tier/capability, run, and observation interval.
2. Establish the operation discovery boundary under JQ-01; unknown or unsupported paths remain explicit gaps.
3. Obtain separate AO and IOJ coverage attestations for the same claimed boundary and interval.
4. Establish source-specific health, continuity, loss/overflow, startup/shutdown, provenance, and integrity evidence.
5. Challenge coverage with predeclared representative and adversarial probes, independently reviewed from the collector implementation path.
6. Reconcile both sources and resolve unmatched, conflicting, duplicate, unknown, reordered, and late records.
7. Require approved closure and late-evidence semantics under JQ-04 before finalizing a negative conclusion.
8. State the exact bounded conclusion and residual blind spots; never generalize beyond the qualified scope.
9. Reuse compatible, approved, versioned evidence and automate deterministic checks where possible, while keeping actionable exceptions visible and preserving fail-closed behavior.

## 5. Rejected alternatives

- **Option A — Silence/empty-output inference:** rejected. It confuses absence of records with absence of operations and cannot establish coverage or collector health.
- **Option B — Single-source qualified negative evidence:** not selected as the project-level completeness model. It may support source-local diagnostic statements only; it does not satisfy the accepted independent AO/IOJ cross-check architecture.
- **Option D — Defer all negative-evidence design:** not selected as the long-term architecture. Its conservative restriction is retained as the interim operating rule until dependent specifications and qualification are complete.

## 6. Dependencies and residual open items

This decision does not close the following:

- **JQ-01:** Option C direction is accepted, but catalogue/profile structure, discovery methods, coverage semantics, invalidation, and platform-specific qualification details remain to be specified.
- **JQ-03:** AO/IOJ identity, correlation, multiplicity, ordering, mismatch, duplicate, and reconciliation semantics remain OPEN.
- **JQ-04:** interval closure, delayed/late records, finalization, and post-closure evidence treatment remain OPEN.
- **ODR-03:** remains PARTIALLY ACCEPTED. O3D-03 architecture is selected, but exact vocabulary, discovery authority details, independent-source qualification, observation completeness, and final classification semantics remain unresolved until the linked JQ work is completed and reconciled.
- **ODR-07:** any normative finalization/terminality dependency remains OPEN.
- **O3D-01:** tier/capability applicability remains a boundary; evidence cannot exceed the declared and qualified tier.
- **O6D-01:** complete-empty inventory remains distinct from zero observed operations.

No concrete journal technology, OS API, provider, adapter, trust root, signing scheme, event schema, correlation algorithm, coverage guarantee, diagnostic code, or durability tier is selected by this decision.

## 7. Implementation and governance boundary

This decision accepts a design direction only. It does NOT authorize:

- amendment or merge of PR #64;
- normative contract adoption or schema changes;
- validator, runtime, instrumentation, collector, adapter, or test implementation;
- filesystem, fixture, cleanup, migration, or preservation operations;
- T1/T2/T3/T4 execution or qualification;
- changes to Runs #2–#5;
- closure of JQ-01/JQ-02/JQ-03/JQ-04 or ODR-03;
- merge of this or any stacked PR;
- HPR-02 PASS, Phase A approval, Phase B authorization, or release.

**Current gates remain:** ODR-03 PARTIALLY ACCEPTED; HPR-02 FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED.

## 8. Provenance

This record transcribes the Owner's explicit selection of Option C in the FOQ-6 project conversation on 2026-12-29 (Asia/Ho_Chi_Minh). It records the decision as communicated and is not independent evidence of an external governance identity-verification process.
