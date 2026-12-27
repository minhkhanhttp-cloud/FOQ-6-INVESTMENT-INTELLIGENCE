# ODR-08 Technical Specification Proposal v0.1 — Immutable Decision / No Supersession

**Status:** NON-NORMATIVE TECHNICAL PROPOSAL — OWNER REVIEW REQUIRED  
**Applies to:** HPR-02 cleanup lifecycle v0.2.0 draft only  
**Owner policy input:** Option A, immutable decision; no same-obligation supersession, cancellation or revocation in v0.2.0  
**ODR status:** OPEN — this proposal does not close ODR-08  
**Authority:** Documentation and design review only

## 1. Purpose and source basis

This proposal translates the Owner's ODR-08 Option A selection into candidate identity, cardinality, refusal, mismatch, replay and evidence rules. It is intended to close the technical questions identified in the ODR-08 row of the HPR-02 v1.2 Decision Dependency & Approval Closure Matrix (PR #85), without selecting a schema, event vocabulary, cryptographic mechanism, storage tier, validator behavior or implementation.

Source basis reviewed:
- Owner Decision Register v0.1, ODR-08, at commit `16cadf223a2759039277b673c711dc13dd4961c`.
- HPR-02 v1.2 Decision Dependency & Approval Closure Matrix, at commit `3590fa57dcc8cd9734f3d0ae18bde3a811bef0df`.
- Owner ODR-08 Option A disposition and v0.2.0 no-cancellation clarification on the PR #144 documentation branch.

The source matrix marks ODR-08 R2 (decision-ready), while requiring a refusal/cancel safe path and immutable-decision, revision-binding, refusal/cancel, stale/mismatch evidence. The Owner has now excluded same-obligation cancellation/revocation from v0.2.0. This proposal therefore specifies a new-obligation/new-run path only; it does not invent a cancellation state.

## 2. Governing v0.2.0 policy boundary

The following are treated as fixed inputs from the Owner's semantic decision:

1. A decision, once recorded for an obligation, is immutable.
2. There is no second decision that replaces, supersedes, revises, revokes or cancels the first decision within that same obligation.
3. If a decision is mistaken or must change, preserve the original obligation and decision unchanged; create a new obligation and a new run with new identities, then record a decision for the new obligation in the new run.
4. The new obligation/run does not repair, replace, supersede or retroactively validate the old obligation or decision.
5. A refusal remains a refusal for its original obligation. A later obligation/run cannot convert it into authorization.
6. If the required obligation/decision/run binding or authorization cannot be established, the affected claim is BLOCKED and the safe stop boundary applies.
7. Same-obligation cancellation/revocation is OUT OF SCOPE for v0.2.0.

These are policy constraints, not evidence that an implementation enforces them.

## 3. Candidate identity model (logical, not schema)

The contract needs to distinguish at least three independently identifiable subjects:

| Logical subject | Candidate meaning | Required property |
|---|---|---|
| Obligation identity | One declared protected decision requirement in a plan/run context | Stable, unique within its declared identity domain; not inferred from display text or pathname |
| Run identity | The exact execution/evidence run to which the obligation belongs | Stable and explicit; a decision from another run cannot be silently imported |
| Decision identity | One immutable authorization/refusal record for one obligation | Stable, unique; content and binding cannot be silently changed |

Candidate binding rule: a decision must be explicitly and verifiably bound to exactly one obligation and the exact run/plan context in which that obligation is declared. The validator must not infer binding from timestamps, filenames, record order, proximity, actor display names or free text.

The exact identity fields, namespace, generation method, collision resistance, authority of the issuer, and serialized representation remain OPEN. This proposal does not prescribe field names or an ID algorithm.

### 3.1 Identity invariants proposed for review

- An obligation identity MUST NOT be reused for a different obligation.
- A decision identity MUST NOT be reused for different decision content or a different obligation/run binding.
- A run identity MUST NOT be reused to represent a different execution.
- A decision MUST bind to one obligation identity and one exact run identity; ambiguous or multiple bindings are BLOCKED unless positive contradictory binding is established, in which case FAIL.
- An obligation declared in one run MUST NOT borrow a decision from another run.
- Display labels and timestamps are descriptive only; they are not identity or authorization evidence.

## 4. Cardinality and effective-decision rules

Candidate v0.2.0 invariant: **exactly one immutable decision record is permitted for each obligation that requires an authorization/refusal decision.** There is no “latest decision wins” rule.

| Observed condition | Candidate result | Rationale / qualification |
|---|---|---|
| Required obligation has exactly one valid, correctly bound decision | Eligible for downstream evaluation | Does not itself authorize an operation or prove action-observation completeness |
| Required obligation has no decision | BLOCKED | No authorization/refusal disposition can be established |
| Two distinct decision identities are positively bound to the same obligation | FAIL | Violates one-decision cardinality; neither record wins by timestamp/order |
| Same decision identity has positively contradictory immutable content or outcome | FAIL | Identity reuse/content mutation conflict |
| Binding to obligation or run is ambiguous/unverifiable | BLOCKED | Do not guess the intended binding |
| Positive evidence shows a decision bound to the wrong obligation/run | FAIL | Proven scope/identity contradiction |
| Apparent duplicates cannot be classified as replay versus distinct decision | BLOCKED | Deduplication must not be guessed |

A decision count is evaluated against the complete, approved obligation inventory. An incomplete or untrusted inventory cannot establish “exactly one”; that completeness dependency remains subject to ODR-03/ODR-06 and the governing plan contract.

## 5. Duplicate, replay and conflict handling

The technical contract must distinguish record identity from delivery/observation identity. Repeated delivery of one record is not automatically a second decision, but it must not be silently discarded without a verifiable deduplication basis.

| Case | Candidate classification |
|---|---|
| Same decision identity, same immutable content, same independently verifiable record identity, repeated delivery | One logical decision only if an approved replay/deduplication rule proves identity; otherwise BLOCKED |
| Same decision identity, different outcome or binding/content | FAIL when the contradiction is positively established |
| Different decision identities, same obligation | FAIL when both are positively established as distinct decisions for that obligation |
| Duplicate-looking records with missing identity/provenance | BLOCKED |
| Same payload copied into a new record identity | Not automatically a harmless replay; BLOCKED until the record/replay semantics are established |
| Repeated observation with conflicting source attribution | BLOCKED unless positive evidence establishes fabrication, identity reuse or prohibited mutation, then FAIL |

No idempotency key, event ID, source journal, deduplication window, canonicalization algorithm or replay-protection mechanism is selected here. Those require separate source-aligned design and dependency review.

## 6. Refusal and protected-action handling

A refusal is an immutable decision outcome for its bound obligation. It is not a temporary state that a later record can clear.

| Condition | Candidate result |
|---|---|
| Effective, correctly bound refusal; no protected action is observed | No authorization is created; preservation and closure claims still require their own evidence |
| Protected action is positively observed and attributable to the refused obligation/decision | FAIL |
| Protected action is observed but its obligation/decision attribution is missing or unverifiable | BLOCKED, unless independent evidence proves a specific violation |
| Action observation is absent but observation completeness is not established | BLOCKED for any claim that depends on proving no action occurred |
| A later decision attempts to authorize the same obligation after refusal | FAIL if positively established as a second distinct decision; otherwise BLOCKED while identity/cardinality is unresolved |
| A new obligation/run is created after the refusal | It is a separate decision context; it does not change the old refusal or authorize actions under the old obligation |

The exact protected-action vocabulary, trusted observation source, completeness boundary and event ordering remain ODR-03 dependencies. This proposal cannot claim that no action occurred merely because no action record was found.

## 7. New-obligation / new-run path

Candidate safe path when an existing decision is mistaken or no longer suitable:

1. Stop the protected action under the original obligation. Do not edit, delete, revoke or replace the original decision.
2. Preserve the original obligation, decision and evidence history unchanged.
3. Create a new obligation identity and a new run identity. The new obligation must be explicitly declared in the new run's approved plan/context.
4. Record exactly one new immutable decision bound to that new obligation and run.
5. Evaluate and authorize any action only against the new obligation's own valid decision and scope. Do not carry forward the old decision, authorization, refusal or scope by implication.
6. Keep any cross-reference to the prior obligation/decision as provenance only. It must not confer authority, imply supersession or rewrite the old result.
7. If creation, identity, plan inclusion, decision binding or authorization for the new context cannot be verified, remain BLOCKED and do not perform the protected action.

The precise cross-run provenance fields and whether such a link is mandatory remain OPEN. The safety rule does not depend on a link: no cross-run decision inheritance is permitted.

## 8. Stale, mismatched and out-of-context decisions

“Stale” must not be inferred from age or timestamp alone. In v0.2.0, the relevant question is whether the decision is bound to the exact obligation, run, plan revision and scope required by the protected action.

| Condition | Candidate result |
|---|---|
| Decision is explicitly bound to another run/obligation and is presented for the current one | FAIL when the mismatch is positively established |
| Decision's required binding fields are missing, ambiguous or unverifiable | BLOCKED |
| Decision is bound to an earlier plan/scope revision, and the mismatch is positively established | FAIL for attempted use outside its declared context |
| Applicable plan/scope revision cannot be established | BLOCKED |
| A newer timestamp exists but no approved binding relationship exists | No precedence inference; BLOCKED if the effective binding cannot otherwise be established |
| Old decision is presented as authorization for a new obligation/run | FAIL if cross-context use is positively established; otherwise BLOCKED |

A new run is not a superseding revision of an old run. It is a distinct context. No implicit migration, carry-forward or authorization inheritance is allowed.

## 9. Immutability evidence requirements

A current record that merely appears internally consistent does not prove that it was never altered. Before an immutability claim can be evaluated, the approved evidence contract must establish:

- the original decision record and its exact content;
- the decision, obligation and run identities and their binding;
- provenance sufficient to establish where the record came from and which source is authoritative;
- a verifiable means to compare the presented record with the recorded original;
- protection against silent replacement, deletion, truncation, replay or identity reuse;
- the declared durability level and failure model under which the record is claimed to persist;
- deterministic handling of missing, conflicting or unverifiable evidence.

Positive evidence that an immutable decision's content or binding was altered/reused is FAIL. Missing provenance, unsupported durability, unavailable original evidence or unverifiable comparison is BLOCKED.

The digest/canonical-byte mechanism is not selected (ODR-04); durability tier and failure model are not selected (ODR-02); source/action observation and completeness remain ODR-03. Therefore, this proposal does not claim cryptographic immutability or durable storage.

## 10. Candidate adversarial evidence set

The following are proposed review vectors, not mandatory tests and not execution evidence.

| ID | Adversarial case | Candidate expected result |
|---|---|---|
| O8-T01 | Required obligation has no decision | BLOCKED |
| O8-T02 | One authorization decision is correctly bound to its obligation/run | Eligible for downstream evaluation only |
| O8-T03 | One refusal decision is correctly bound; no action evidence | No authorization; preservation still separately evidenced |
| O8-T04 | Two distinct decision identities bind to one obligation | FAIL |
| O8-T05 | Same decision identity appears with contradictory outcomes | FAIL |
| O8-T06 | Same decision payload is replayed but replay identity/provenance is unavailable | BLOCKED |
| O8-T07 | Decision record is positively bound to a different run | FAIL |
| O8-T08 | Obligation/run binding is absent or ambiguous | BLOCKED |
| O8-T09 | Protected action is positively attributable to a refusal | FAIL |
| O8-T10 | No action record exists but observation completeness is unproven | BLOCKED |
| O8-T11 | New run attempts to inherit old authorization | FAIL if positively established; otherwise BLOCKED |
| O8-T12 | New obligation/run and new decision are correctly bound; old decision remains unchanged | Eligible for downstream evaluation only |
| O8-T13 | Original decision content is positively altered under same identity | FAIL |
| O8-T14 | Original decision/provenance is unavailable, so immutability cannot be verified | BLOCKED |
| O8-T15 | Timestamp suggests a later decision but no valid binding is established | No precedence inference; BLOCKED |

These vectors require mapping to approved clauses, plan applicability, trusted evidence sources and an owner-approved test matrix before any test is mandatory or executable.

## 11. Dependencies and unresolved design choices

| Dependency / question | Why it remains open | Required closure evidence |
|---|---|---|
| ODR-03 — action vocabulary/discovery | Cannot prove action attribution or absence without trusted observation and completeness | Typed action classes, source/trust model, ordering and completeness boundary |
| ODR-04 — canonicalization | Cannot define stable digest bytes or cross-language equality | Standard/profile, pinned implementation and conformance vectors |
| ODR-02 — durability | Cannot claim decision record survives a declared failure model | Named tier, failure model, platform scope and evidence |
| ODR-06 — obligation inventory | Cannot prove exactly-one cardinality over an incomplete inventory | Complete plan-bound obligation inventory, including explicit empty semantics |
| ODR-05 — scope binding | Cannot verify decision/action scope identity and digest | Exact structured scope and source-aligned serialization after ODR-04 |
| Identity and authority model | No authoritative ID namespace, issuer authentication or record provenance contract selected | Stable identity contract, issuer/trust rules and collision/reuse handling |
| Replay/idempotency | No source event identity or deduplication contract selected | Distinct record identity vs delivery identity; deterministic replay rules |
| Run lineage | No mandatory cross-run provenance representation selected | Explicit non-authoritative lineage semantics and examples |

ODR-08 must remain OPEN until the identity/cardinality/replay/refusal/stale-mismatch requirements are reconciled with these dependencies and the source contracts. ODR-03, ODR-04, ODR-02, ODR-05 and ODR-06 remain independently OPEN; this proposal does not close them.

## 12. Owner review questions required before ODR-08 closure

The Owner is asked to review these candidate technical rules, not to authorize implementation:

1. **Cardinality:** accept exactly one distinct immutable decision per decision-required obligation, with a proven second distinct decision for the same obligation classified FAIL?
2. **Duplicate/replay:** accept BLOCKED unless a separately approved identity/provenance rule proves that repeated observations are the same record delivery?
3. **New-run boundary:** accept that a new obligation and new run must have new identities and that no authorization/refusal/scope is inherited from the old context?
4. **Mismatch:** accept FAIL for positively proven cross-obligation/run use, and BLOCKED for unresolved binding?
5. **Immutability proof:** accept that absent original/provenance/durability evidence is BLOCKED, while positively proven alteration or identity reuse is FAIL?

A response accepting these rules would be semantic/technical-contract direction only. It would not close ODR-08 until exact source alignment, evidence references, dependencies, and the authoritative decision record are reconciled. It would not authorize schema, validator, tests, runtime or implementation.

## 13. Governance boundary

- This document is a non-normative technical proposal only.
- It does not amend PR #76, PR #85, PR #64, PR #67 or any source contract.
- It does not close ODR-08 or any other ODR.
- It does not normatively adopt CLS-02 or any CLS clause.
- It does not select schema fields, event vocabulary, canonicalization, cryptographic mechanism, storage tier, validator architecture or test execution.
- It grants no runtime, workflow, filesystem, fixture, cleanup, production, Phase A, Phase B, release or implementation authority.
- PR #144 remains OPEN · DRAFT · unmerged; HPR-02 remains FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED.
- Runs #2–#5 remain protected from retroactive reinterpretation.

