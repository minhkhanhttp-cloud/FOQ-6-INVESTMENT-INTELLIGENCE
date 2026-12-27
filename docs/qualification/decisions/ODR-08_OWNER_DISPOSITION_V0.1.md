# ODR-08 Owner Disposition — Option A: Immutable Decision; No Supersession

**Date:** 2026-12-27  
**Decision scope:** Semantic policy selection for HPR-02 cleanup lifecycle supplement v0.2.0  
**Owner disposition:** OPTION A SELECTED  
**ODR status:** OPEN — technical specification and evidence requirements unresolved  
**Authority:** Documentation/governance record only

## 1. Owner decision

The Owner selects **Option A — Immutable decision; no supersession for v0.2.0**.

A recorded decision for an obligation is immutable. A later decision MUST NOT replace, supersede or silently revise that decision within the same obligation.

If a decision is mistaken or must change, the permitted path is a new obligation/run, or a separately specified and approved cancellation mechanism. This decision does not define, authorize or imply that cancellation mechanism.

## 2. Required semantic boundaries

- Decision history MUST NOT be rewritten.
- Timestamp, record order or later appearance MUST NOT be used to infer replacement.
- Two contradictory outcomes positively asserted as effective for the same decision identity remain FAIL under the CLS-02 same-identity conflict rule.
- Unresolved obligation-to-decision binding, uniqueness or effective disposition remains BLOCKED.
- An operation after an effective refusal remains FAIL when positively attributable to that refusal.
- No later decision may silently convert a refusal into authorization within the same obligation.

## 3. Technical matters left OPEN

ODR-08 remains OPEN. This selection does not resolve:
- authoritative obligation identity and decision identity;
- cardinality and uniqueness evidence for decisions per obligation;
- the exact record/evidence representation of immutable decisions;
- refusal, cancellation and new-obligation/run transitions;
- event vocabulary, ordering/trust model and conflict-resolution mechanics;
- schema, state machine, validator, test matrix or adversarial test implementation.

These matters require separate source-aligned technical specification and review before normative adoption or implementation.

## 4. Governance and safety boundary

This is an Owner semantic policy selection for v0.2.0 only. It does not normatively adopt CLS-02 or any other clause; close ODR-08; approve schema, validator, tests, runtime, workflow, filesystem, fixture, cleanup, production, Phase A, Phase B, release or implementation; or change HPR-02 status.

PR #144 remains OPEN · DRAFT · unmerged. HPR-02 remains FAIL / BLOCKED. Phase A remains NOT APPROVED. Phase B remains NOT AUTHORIZED. Runs #2–#5 remain protected from retroactive reinterpretation.
