# ODR-08 Owner Disposition — Option A: Immutable Decision; No Supersession

**Date:** 2026-12-27  
**Decision scope:** Semantic policy selection for HPR-02 cleanup lifecycle supplement v0.2.0  
**Owner disposition:** OPTION A SELECTED  
**ODR status:** OPEN — technical specification and evidence requirements unresolved  
**Authority:** Documentation/governance record only

## 1. Owner decision

The Owner selects **Option A — Immutable decision; no supersession for v0.2.0**.

A recorded decision for an obligation is immutable. A later decision MUST NOT replace, supersede or silently revise that decision within the same obligation.

If a decision is mistaken or must change, the only permitted v0.2.0 path is to preserve the original obligation and decision unchanged and create a new obligation/run with new identities, then record a new decision against that new obligation/run. No same-obligation cancellation, revocation, replacement or supersession mechanism is supported in v0.2.0. Any such mechanism is out of scope and requires separate specification, review and Owner approval for a future version.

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
- refusal handling and new-obligation/run transitions; same-obligation cancellation/revocation is out of scope for v0.2.0;
- event vocabulary, ordering/trust model and conflict-resolution mechanics;
- schema, state machine, validator, test matrix or adversarial test implementation.

These matters require separate source-aligned technical specification and review before normative adoption or implementation.

## 4. Technical specification proposal reference

A separate non-normative candidate technical specification is maintained at `docs/qualification/decisions/ODR-08_TECHNICAL_SPECIFICATION_PROPOSAL_V0.1.md`. It is submitted for Owner review only and does not close ODR-08 or select schema, event, digest, storage, validator or test implementation. The proposal identifies dependencies on ODR-02, ODR-03, ODR-04, ODR-05 and ODR-06.

## 5. Governance and safety boundary

This is an Owner semantic policy selection for v0.2.0 only. It does not normatively adopt CLS-02 or any other clause; close ODR-08; approve schema, validator, tests, runtime, workflow, filesystem, fixture, cleanup, production, Phase A, Phase B, release or implementation; or change HPR-02 status.

The technical proposal is not normative and grants no implementation authority. PR #144 remains OPEN · DRAFT · unmerged. HPR-02 remains FAIL / BLOCKED. Phase A remains NOT APPROVED. Phase B remains NOT AUTHORIZED. Runs #2–#5 remain protected from retroactive reinterpretation.


### ODR-08 v0.2.0 scope clarification — Owner confirmation (2026-12-27)

The Owner confirms the following limitation for v0.2.0:

- A recorded decision is immutable within its obligation; no replacement, supersession, silent revision, revocation or cancellation within that same obligation is supported by this version.
- If a decision is mistaken or must change, the only permitted v0.2.0 path is to preserve the original obligation and decision unchanged and create a **new obligation/run with new identities**, then record a new decision against that new obligation/run.
- A new obligation/run does not rewrite, repair, supersede or retroactively validate the earlier obligation or its decision. The relationship between runs must not be inferred from timestamps or record order.
- No protected action may proceed on a disputed, stale, refused or otherwise unverified decision. If the required binding or authorization cannot be established, the affected claim is BLOCKED and the safe stop boundary applies.
- Any same-obligation cancellation/revocation mechanism is OUT OF SCOPE for v0.2.0 and requires a separately specified, reviewed and Owner-approved future change.

This is a semantic scope clarification to the Owner's Option A policy selection, not closure of ODR-08. ODR-08 remains OPEN for technical specification and evidence requirements, including identity, cardinality, immutability proof, duplicate/replay/conflict handling, refusal handling and cross-run binding. No normative adoption, schema, state machine, validator, test matrix/execution, runtime, workflow, filesystem, fixture, cleanup, production, Phase A/B, release or implementation authority is created. HPR-02 remains FAIL / BLOCKED.
