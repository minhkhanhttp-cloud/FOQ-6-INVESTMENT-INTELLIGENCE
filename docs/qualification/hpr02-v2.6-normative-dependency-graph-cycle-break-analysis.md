# HPR-02 v2.6 — Normative Decision Dependency Graph & Cycle-Break Analysis

**Status:** Analytical proposal; not owner-approved and not a certified dependency graph.  
**Base:** `main` at `54528cc62e63746c294f1ddd9631a57ecf3d7aae` when the branch was created.  
**Inputs:** ODR/NDP proposal history and HPR-02 v2.4/v2.5 draft proposals.  
**Scope:** Decision-level dependency classification, partial-order constraints, potential cycle analysis, and conditions required before a graph can be certified.

## 1. Purpose

v2.4 enumerated owner decisions. v2.5 identified cross-decision conflicts and potential logical cycles. v2.6 organizes those findings into a typed dependency model so that the project can distinguish:
- decisions that are genuine prerequisites;
- decisions that must be accepted together;
- decisions that are conditional on the qualification scope;
- decisions that depend on evidence rather than another normative choice;
- decisions that may be deferred without silently weakening downstream claims.

The result is a **proposed partial-order model**, not a certified DAG. An edge in this document is a review hypothesis, not an approved normative requirement.

## 2. Governance and immutable baseline

At preparation time, PRs #93–#98 were checked and remained open, draft, and unmerged. The current `main` ref was `54528cc62e63746c294f1ddd9631a57ecf3d7aae`. This branch is based on that `main` commit. The unmerged PRs are proposal inputs only and have not been merged or modified by this document.

Unchanged disposition:
- ODR-01..ODR-09: OPEN.
- NDP-01..NDP-08: proposed and not owner-approved.
- Decision authority and approval channel: NOT ESTABLISHED.
- Dependency graph: proposed, not certified.
- Independent external observer and reviewer independence: NOT ESTABLISHED.
- HPR-02: FAIL / BLOCKED.
- Implementation authorization: absent.

Runs #2–#5 and their original artifacts remain immutable. Run #5 remains limited to its bounded synthetic hosted-Linux FUSE CALL-IN-FLIGHT correlation scope; it does not establish power-loss durability, production recovery, or independent external observation.

## 3. Node model

The graph uses decision clusters rather than treating every paragraph or field as a separate decision node. Individual decisions remain separately recorded and accepted.

| Node | Included decisions | Normative subject |
|---|---|---|
| G0 | Authority prerequisite | Verified decision-maker, authority basis, approval channel, durable record. This is a governance prerequisite, not an ODR/NDP item. |
| G1 | ODR-06, NDP-02 | Authoritative obligation population, obligation identity, inventory completeness, identity/cardinality. |
| G2 | ODR-04, ODR-05 | Canonicalization profile, scope grammar, digest inputs and binding. |
| G3 | NDP-01 | Test-requirement semantics and mapping to obligations. |
| G4 | ODR-08, NDP-03 | Decision immutability, refusal, authorization, retry, supersession semantics. |
| G5 | ODR-09, NDP-04, NDP-05 | Object classification, preservation proof/event distinction, cleanup disposition. |
| G6 | ODR-01 | Preservation proof applicability, baseline, observation, and proof acceptance. |
| G7 | ODR-02, NDP-06 | Durability tiers and named failure models. |
| G8 | ODR-03 | Event/operation journal, source authority, observer independence, correlation and ordering. |
| G9 | ODR-07, NDP-07 | Finalization boundary and post-finalization telemetry policy. |
| G10 | NDP-08 | Manifest/receipt/final-result lifecycle, atomicity, retry and recovery semantics. |
| G11 | Cross-decision integration | Reconciled, owner-reviewed dependency graph and conflict disposition. This is a review output, not a normative decision. |

The grouping does not merge the underlying decisions or imply that accepting one automatically accepts another.

## 4. Edge taxonomy

Every edge in a future certified graph must use exactly one primary type, with optional explanatory tags:

| Type | Meaning | Gate effect |
|---|---|---|
| HARD | Target decision cannot be accepted or relied upon coherently until source decision is accepted. | Target remains BLOCKED. |
| CONDITIONAL | Dependency applies only when a defined scope, feature, or claim is in use. | Target blocked only for affected scope/claim. |
| CO-DECISION | Decisions must be reviewed and accepted as a coordinated set; neither is sufficient alone. | Both remain BLOCKED until jointly reconciled. |
| EVIDENCE | A decision may be accepted, but a dependent claim requires separately qualified evidence. | Claim remains BLOCKED; decision need not. |
| GOVERNANCE | Verified authority/process is required before a decision can become effective. | No decision may be marked ACCEPTED. |
| TRACEABILITY | Records must reference another decision, but no semantic prerequisite is asserted. | No automatic block unless traceability is mandatory for the claim. |

Do not use a generic “depends on” edge without stating its type, direction, rationale, scope, and acceptance consequence.

## 5. Proposed typed edge register

Direction: `A → B` means B depends on A.

| Edge | Type | Scope / rationale | Current state |
|---|---|---|---|
| G0 → G1..G10 | GOVERNANCE | All normative decisions require verified authority and an approved durable decision channel. | BLOCKED; authority not established. |
| G1 → G2 | HARD | Canonical digest and scope claims need a stable obligation population and identity domain. | Proposed. |
| G1 → G3 | HARD | Test-requirement mapping needs an independently defined obligation population. | Proposed. |
| G1 → G10 | HARD | Finalization must bind a complete, frozen obligation population. | Proposed. |
| G2 → G10 | HARD | Manifest/receipt/result digest binding needs a fixed canonicalization and scope profile. | Proposed. |
| G4 → G8 | CO-DECISION | Journal semantics must preserve authorization, refusal, retries, and decision lineage. | Proposed. |
| G4 → G10 | HARD | Final result must resolve the effective decision and authorization history. | Proposed. |
| G5 → G6 | HARD | Preservation proof applicability depends on pre-action object classification. | Proposed. |
| G5 → G8 | TRACEABILITY | Classification, preservation, and cleanup transitions must be traceable in the journal. | Proposed. |
| G6 → G7 | CO-DECISION | Preservation guarantees must be bounded by accepted failure models and observation points. | Proposed. |
| G7 → G6 | CO-DECISION | Failure-model tier bounds what preservation proof can claim. | Proposed. |
| G6 → G10 | CONDITIONAL | Applies when finalization claims preservation of protected objects or cleanup outcomes. | Proposed. |
| G7 → G10 | CONDITIONAL | Applies when final result includes durability claims. | Proposed. |
| G8 → G9 | HARD | Event identity, ordering, trust domain and observer policy are prerequisites for telemetry/finalization semantics. | Proposed. |
| G8 → G10 | HARD | Manifest/receipt/result lifecycle requires authoritative operation/event correlation. | Proposed. |
| G9 → G10 | CO-DECISION | Receipt/final-result publication must obey the accepted finalization and telemetry boundary. | Explicit conflict unresolved. |
| G4 → G9 | CO-DECISION | Post-finalization adverse telemetry cannot silently supersede immutable decisions. | Proposed. |
| G1 → G11 | HARD | Integration graph must bind to an authoritative obligation and identity model. | Proposed. |
| G2 → G11 | HARD | Integration graph must bind exact scope/digest semantics where used. | Proposed. |
| G3 → G11 | CONDITIONAL | Include test mapping only where the qualification claim relies on it. | Proposed. |
| G4 → G11 | HARD | Decision/action lineage must be stable before dependency certification. | Proposed. |
| G5 → G11 | HARD | Preservation and cleanup semantics must be internally consistent. | Proposed. |
| G6 → G11 | HARD | Preservation proof obligations must be defined. | Proposed. |
| G7 → G11 | CONDITIONAL | Include durability tiers only for claims within their scope. | Proposed. |
| G8 → G11 | HARD | Evidence authority and observer model must be defined. | Proposed. |
| G9 → G11 | HARD | Finalization/telemetry policy must be reconciled. | Proposed. |
| G10 → G11 | HARD | Manifest/receipt/result lifecycle must be defined. | Proposed. |

**Important:** G6 ↔ G7 is intentionally represented as CO-DECISION, not as two HARD edges in a DAG. The two decisions jointly define a bounded guarantee. They must be reviewed together or decomposed by the owner into a valid one-way dependency after the exact claims are specified.

## 6. Partial-order constraints

The following ordering constraints are the strongest defensible proposal at this stage:

1. G0 must precede acceptance of every normative decision.
2. G1 must precede G2, G3, and G10 for obligation-completeness claims.
3. G2 must precede digest-dependent finalization claims.
4. G4 must be reconciled before action, refusal, retry, or supersession claims.
5. G5 and G6 must be reconciled before preservation or cleanup claims.
6. G6 and G7 must be co-decided for claims spanning their shared guarantee boundary.
7. G8 must be defined before lifecycle-event, observer-independence, and finalization claims.
8. G9 and G10 must be co-decided before any finalization/receipt/telemetry closure claim.
9. G11 can be produced only after the relevant decisions and their residual blockers are recorded.

This is not a total ordering. Independent decisions may proceed in parallel for review, but cannot be treated as accepted until G0 is satisfied.

## 7. Potential cycles and proposed cycle-break conditions

These are logical cycles in the current proposal semantics, not proven code-level graph cycles. Each proposed break condition requires owner acceptance.

### CY-01 — Obligation population ↔ test mapping

**Cycle risk:** ODR-06 defines obligations; NDP-01 maps tests to obligations. If the test inventory is used to define the obligation population while obligation coverage is used to validate the test inventory, each depends on the other for completeness.

**Proposed break:** Define the authoritative obligation population independently of test inventory. Then map zero or more tests to each obligation and report uncovered obligations explicitly.

**Resulting direction:** G1 → G3. Never infer G1 from G3.

**Acceptance test for the rule:** The inventory authority can enumerate obligations even when no tests exist; a zero-test state cannot be mistaken for zero obligations.

### CY-02 — Manifest/receipt/final-result circularity

**Cycle risk:** Receipt issuance may require FINALIZED, while FINALIZED may require a receipt. A result may be required to validate the receipt while the receipt is required to publish the result.

**Proposed break options:**
1. Owner defines a staged state machine with a pre-final receipt and an explicit commit point.
2. Owner defines one atomic finalization record that binds manifest and receipt references.
3. Owner defines another protocol with explicit partial-state, retry, abort, and recovery semantics.

**Required invariant:** Exactly one authoritative transition determines when finalization becomes effective. A receipt cannot both be a prerequisite for and a consequence of the same transition without a defined intermediate state.

**Resulting direction:** No graph edge is certified until owner selects and specifies the protocol.

### CY-03 — Finalization telemetry ↔ decision supersession

**Cycle risk:** Whether telemetry is dispositive depends on whether it can change a decision; whether a decision can be superseded depends on what telemetry may reveal after finalization.

**Proposed break:** Define a typed adverse-telemetry policy and a separate requalification/new-lifecycle path. Historical finalized records remain immutable. Any later change to effective qualification status must be represented by a new linked record under accepted ODR-08 semantics, not by rewriting the old result.

**Resulting direction:** G4 and G9 remain CO-DECISION until accepted. No “non-dispositive” label can override the event's actual effect.

### CY-04 — Preservation classification ↔ preservation proof

**Cycle risk:** Proof obligations depend on whether an object is immutable or mutable; if classification is determined only by observing the result of an action, the action determines its own proof requirement.

**Proposed break:** Classify each object before action, using an authorized and reviewable rule. Keep original fixtures immutable by default; represent expected transitions as separate outputs unless an explicit exception is approved. Preserve baseline evidence independently.

**Resulting direction:** G5 → G6. Never infer classification from post-action state.

### CY-05 — Observer independence ↔ evidence authority

**Cycle risk:** A source registry may rely on observer claims, while the observer's authority is justified by the registry. A single actor may inadvertently qualify itself.

**Proposed break:** Evaluate three independent dimensions separately:
- authority to support the specific claim;
- independence of the observation trust domain from the actor/probe;
- reviewer independence and reproducibility.

No one dimension substitutes for another. The source's authority must be claim-specific and externally reviewable.

**Resulting direction:** G8 has distinct authority and independence predicates; no circular self-qualification.

### CY-06 — Durability tier ↔ preservation proof

**Cycle risk:** Preservation claims require a failure model, while durability tiers may be defined by what the preservation evidence demonstrates.

**Proposed break:** Owner specifies the required failure model and target guarantee first, then evidence design is assessed against it. If only a narrower failure model is evidenced, narrow the claim; do not inflate the tier.

**Resulting direction:** G6/G7 remain CO-DECISION for shared claims. Evidence sufficiency is a later EVIDENCE gate, not a substitute for normative selection.

## 8. Scope-sensitive dependency handling

Conditional edges must state their activation predicate. Examples:

| Claim or feature | Dependencies activated |
|---|---|
| “All obligations satisfied” | G1, G2 if digest-bound, G3 for test mapping, G8 for evidence traceability, G10 if finalized. |
| “Protected fixtures preserved” | G5, G6, relevant G7 failure model, G8 observer/evidence journal. |
| “Cleanup safely completed” | G4 authorization/refusal, G5 classification/cleanup semantics, G6 preservation proof, G8 traceability. |
| “Durable across host crash/power loss” | G7 named tier and failure model plus independently qualified evidence; G6 only for preservation properties actually claimed. |
| “Finalized result is complete and reproducible” | G1 population, G2 canonical scope/digest, G8 journal/authority, G9 finalization policy, G10 receipt/result protocol, retention evidence. |
| “Post-finalization telemetry is non-dispositive” | G4 effective-decision semantics, G8 event taxonomy/observer, G9 telemetry policy, explicit adverse-event handling. |

If a claim is narrowed to exclude a feature, its conditional dependency may be inactive only when the exclusion is explicit, enforceable, and independently reviewable.

## 9. Deferral and gate propagation

A deferred decision must propagate its BLOCKED state through every active downstream edge. It must not be treated as a weak PASS or as a default choice.

| Deferred node | Minimum downstream blocks |
|---|---|
| G1 | G2/G3/G10 completeness and identity claims. |
| G2 | Digest, scope integrity, reproducibility, and digest-bound finalization claims. |
| G3 | Test coverage claims only; obligation population remains independently assessable. |
| G4 | Authorization, refusal, retry, supersession, cleanup authorization, and effective-decision claims. |
| G5 | Fixture classification, preservation applicability, cleanup claims. |
| G6 | Preservation and protected-object closure claims. |
| G7 | Durability claims above any separately accepted narrower scope. |
| G8 | Event ordering, independent observation, lifecycle traceability, telemetry and receipt claims. |
| G9 | Finalization and post-finalization telemetry claims. |
| G10 | Receipt validity, final-result completeness, atomicity and recovery claims. |

A deferral may be accepted only by the verified decision authority, with scope, trigger/date, residual risk, and blocked descendants recorded.

## 10. Conditions to certify a DAG

The graph must remain “proposed” until all of the following are satisfied:

1. Decision authority and approval channel are verified (G0).
2. Every ODR/NDP node has a durable decision record: ACCEPTED, REJECTED, or DEFERRED.
3. Each accepted decision includes exact scope, version, effective boundary, rationale, and residual risks.
4. Each edge has a type, direction, scope predicate, rationale, source decision, and gate consequence.
5. Every CO-DECISION cluster has a joint decision record or an owner-approved decomposition.
6. All potential cycles CY-01..CY-06 have explicit owner-approved break conditions.
7. A graph-cycle check is run on the resulting HARD and active CONDITIONAL edges after CO-DECISION clusters are resolved. This check must be separately authorized if it requires tooling or code execution.
8. Evidence dependencies are kept separate from normative decision edges.
9. An independent reviewer verifies graph construction against the accepted decision records.
10. The graph is versioned and tied to the exact contract/schema revisions it governs.

A graph that merely has no mathematical cycle is not necessarily normatively coherent. Semantic conflict review remains mandatory.

## 11. Proposed owner outputs

The authorized owner/review process should produce:
- a verified authority record;
- one decision record per ODR/NDP item;
- a conflict disposition for v2.5 findings C-01..C-15;
- owner acceptance/rejection/deferral of the candidate invariants I-01..I-10;
- a versioned typed edge register;
- explicit cycle-break records for CY-01..CY-06;
- a graph certification record with reviewer attestation;
- a traceability map from decision nodes to governed artifacts and claim boundaries.

This document does not fill or sign any of those records.

## 12. Current gate disposition

| Gate | State | Reason |
|---|---|---|
| G0 authority | BLOCKED | Authority and approval channel not established. |
| G1 obligation population/identity | BLOCKED | ODR-06/NDP-02 not approved. |
| G2 canonicalization/scope | BLOCKED | ODR-04/05 not approved. |
| G3 test mapping | BLOCKED where relied upon | NDP-01 not approved. |
| G4 decision/action semantics | BLOCKED | ODR-08/NDP-03 not approved. |
| G5 object/cleanup classification | BLOCKED | ODR-09/NDP-04/05 not approved. |
| G6 preservation proof | BLOCKED | ODR-01 not approved; proof chain incomplete. |
| G7 durability | BLOCKED | ODR-02/NDP-06 not approved; named failure model not qualified. |
| G8 journal/observer | BLOCKED | ODR-03 not approved; independent observer not established. |
| G9 finalization/telemetry | BLOCKED | ODR-07/NDP-07 conflict unresolved. |
| G10 manifest/receipt/result | BLOCKED | NDP-08 not approved; atomicity unresolved. |
| G11 graph certification | BLOCKED | Upstream decisions, cycle breaks, and independent review absent. |

## 13. Explicit non-authorization

This document authorizes no implementation, schema, validator, runtime, workflow, test, fixture, installer/updater/uninstaller, filesystem, cleanup, or data mutation. It authorizes no tests, probes, workflow dispatch, fault injection, external observer procurement, evidence collection, historical artifact retrieval/mutation, or merge.

PRs #93–#98 remain independent draft proposals. Runs #2–#5 and their artifacts remain unchanged.

**Final disposition:** The proposed model is a typed partial-order and cycle-break analysis only. It does not certify a DAG or close any dependency. ODR-01..09 remain OPEN; NDP-01..08 remain unapproved; HPR-02 remains FAIL / BLOCKED.
