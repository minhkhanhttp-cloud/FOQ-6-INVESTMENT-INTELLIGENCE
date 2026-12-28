# HPR-02 v0.2 Decision Impact Matrix 0.1

**Status:** Documentation-only crosswalk for owner review. Not normative; no decision is approved by this matrix.
**Scope:** Cross-check ODR-01..09 against the v0.2 contract proposal, v0.1 schema/validator, lifecycle blueprint, and HLV/MIG/CLAV synthetic test catalogues.
**Safety:** No schema, validator, runtime, workflow, or test changes. No test execution, migration, filesystem access, fixture mutation, cleanup, T1, or qualification action. v0.1 and Runs #2–#5 remain immutable.
**Disposition:** HPR-02 remains **FAIL / BLOCKED**.

## 1. Reading rules

- **Existing** means directly present in the inspected v0.1 schema/validator or a published test catalogue.
- **Proposed** means a v0.2 contract/design requirement only; it is not implemented.
- **Gap** means the current v0.1 implementation does not enforce the requirement.
- A test marked **conditional** has an expected outcome that depends on the owner decision and must not be treated as settled.
- A test catalogue entry is not evidence that the corresponding validator behavior exists.

The nine ODR decisions remain OPEN in PR #76. Recommendations in that register are not approvals.

## 2. Decision impact matrix

| Decision | Contract/schema impact | Validator impact | State-machine impact | Existing test crosswalk | Principal conflict / gate |
|---|---|---|---|---|---|
| ODR-01 Preservation event vs proof | Defines whether `fixture_preserved` is mandatory and its references to exact proof/capture IDs. v0.1 Sentinel Manifest already has before/after capture structure; Event schema has event vocabulary but no exact decision/capture linkage. | Add event-to-proof linkage if option A; under B validate proof without requiring event. Never let event alone prove preservation. | Add a proof-backed preservation transition; no transition to PRESERVATION_PROVEN from an unbacked event or refusal. | HLV-08..13, especially HLV-10 (conditional); CLAV-07, CLAV-10, CLAV-20, CLAV-24; MIG-05, MIG-08. | HLV-10 explicitly has two possible outcomes. Resolve policy before freezing expected result. CLAV-24 confirms refusal is not proof. |
| ODR-02 Durability tiers | Adds declared durability tier, failure model, flush method/result, read-back evidence and platform applicability. v0.1 checksum manifest records byte length/digest but does not define flush/read-back durability. | Verify tier-specific receipts and read-back digest/length. Unsupported requested tier => BLOCKED; observed mismatch => FAIL. | EVIDENCE_CLOSING cannot advance to READY_TO_FINALIZE until required artifact flush/read-back proof is complete. | HLV-14..16, HLV-19; CLAV-12..14, CLAV-25; MIG-06, MIG-14, MIG-15. | Do not infer host-crash or power-loss durability from writer close, CI upload, checksum match, or generic fsync. ODR-02 must define failure model before PASS language. |
| ODR-03 Action vocabulary / discovery | Adds typed Action Observation and binds it to obligation, decision, operation, fixture and scope. v0.1 Event schema has cleanup event vocabulary but no complete typed action-observation primitive. | Detect unbound, unknown, duplicate, refused-followed-by-action, out-of-scope and undeclared actions. Define how observation completeness is established. | AUTHORIZED may transition to ACTION_OBSERVED only for exact planned operation/scope; REFUSED must never transition to action. | HLV-01..07, HLV-24, HLV-27; CLAV-03..06, CLAV-23; MIG-04, MIG-13. | Absence of an event cannot prove absence of an action. ODR-03 needs an explicit observation-completeness model; the recommendation for an independent journal is not yet accepted. |
| ODR-04 Canonical JSON / library | Selects exact canonicalization standard/profile and pinned implementation for digest-bearing v0.2 records. v0.1 has a separately recorded RFC 8785/JCS decision and pinned dependency work; that does not automatically settle v0.2 library/runtime compatibility. | Recompute every digest using one versioned algorithm; reject duplicate keys and malformed inputs; run cross-implementation vectors. | No lifecycle transition should rely on an unverified or ambiguously computed digest. | MIG-10, MIG-18; HLV-07, HLV-15, HLV-20; CLAV-08, CLAV-13, CLAV-25. | ODR-04 is a prerequisite for ODR-05. Avoid treating the existing v0.1 canonicalization choice as implicit approval of the v0.2 dependency pin. |
| ODR-05 Scope serialization / digest | Defines versioned structured scope fields and digest binding; scope includes operation, fixture/root identity, target set, allowed effects, exclusions and policy reference. | Recompute digest from structured scope; compare plan, authorization and observed action; reject missing/extra/altered scope fields and wildcard expansion. | AUTHORIZED is scoped, not blanket. ACTION_OBSERVED requires exact identity and scope match. | HLV-05..07, HLV-24, HLV-27; CLAV-06, CLAV-23; MIG-03, MIG-13. | Depends on ODR-04. A digest string alone is insufficient unless validator can reconstruct and verify the canonical structured scope. |
| ODR-06 Zero obligations / zero required tests | Adds explicit complete obligation inventory and unambiguous empty-plan representation. v0.1 Test Case includes required/optional `test_requirement`; validator recomputes counts. It has no plan-bound cleanup-obligation inventory. | Distinguish complete-empty from absent/incomplete inventory; reject unplanned observed actions; preserve required/optional aggregation. | A zero-obligation run may bypass per-decision transitions only after completeness is proven; it does not bypass evidence closure or other required tests. | HLV-01, HLV-24, HLV-26, HLV-27, HLV-30; MIG-03, MIG-12; CLAV-04. | Important correction: `test_requirement` already exists in v0.1 schema and validator. This is normative alignment, not a new schema field. Empty inventory must not be inferred from missing records. |
| ODR-07 Post-finalization telemetry | Defines strict terminality vs separate non-dispositive telemetry. Contract proposal uses a closed pre-finalization manifest plus terminal receipt. | Enforce exactly one terminal receipt, closed sequence boundary and no post-finalization dispositive record; distinguish out-of-band telemetry by separate identity/package. | FINALIZED is terminal for dispositive evidence. No transition back to OPEN/CLOSING. | HLV-17..21, especially HLV-18/19; CLAV-14..18, CLAV-25; MIG-14, MIG-15. | Keep telemetry outside the finalized evidence package unless a separately specified trailer format is approved. HLV-19 and CLAV-16 require FAIL for post-finalization dispositive activity. |
| ODR-08 Decision supersession | Defines immutable single decision or an explicit supersession/revocation chain. v0.1 has no decision identity/state chain. | Resolve exactly one effective decision per obligation; detect duplicates, cycles, invalid order, scope changes and post-action supersession if chain option is chosen. | No retroactive state rewrite. Under recommended no-supersession option, a second decision is conflict; any future chain must be acyclic and pre-action. | HLV-01..04, HLV-24; CLAV-03..05; MIG-13. | Current CLAV-INV-01 says one effective decision but allows later separately identified supersession only if explicitly supported. ODR-08 must settle this tension and align the normative text. |
| ODR-09 Mutable fixture expected-change semantics | Distinguishes immutable preservation from authorized mutable-fixture transition with policy and expected post-state. v0.1 sentinel comparison protects immutable/observe-only objects; no complete expected-state policy model exists. | Compare actual after-state to predeclared expected state; report authorized mutation separately, never as preservation. Missing policy => BLOCKED; out-of-policy change => FAIL. | Add separate EXPECTED_MUTATION_PROVEN outcome or equivalent; do not route mutable change through PRESERVATION_PROVEN. | HLV-12 and HLV mutable-object group; CLAV-08, CLAV-09, CLAV-23; MIG-09. | Test coverage gap: current HLV/MIG/CLAV catalogues do not fully enumerate expected-state success, missing mutation policy, and unexpected-but-digest-consistent object replacement. Add explicit cases before acceptance. |

## 3. Cross-document conflict register

| Conflict ID | Documents / tests | Finding | Required resolution |
|---|---|---|---|
| DIM-X01 | ODR-01; HLV-10; CLAV-07/24 | HLV-10 permits event-missing BLOCKED or proof-only policy; CLAV requires proof and treats refusal as insufficient. | Owner selects A/B/C. Update HLV-10 expected result and event schema requirements together. |
| DIM-X02 | ODR-02; HLV-16; CLAV-12/25; v0.1 checksum validator | Digest integrity is not durability. Existing v0.1 checksum validation cannot prove flush, read-back or crash survival. | Specify tier/failure-model table and evidence receipt before implementing tier claims. |
| DIM-X03 | ODR-03; HLV-05; CLAV-02/05 | No action event is not proof no action occurred; refusal requires independent action-observation completeness. | Choose authoritative observation mechanism and completeness boundary. |
| DIM-X04 | ODR-04/05; migration contract | Scope digest depends on canonical bytes, schema version and domain separation. | Freeze ODR-04 before ODR-05; never migrate by guessing missing digest inputs. |
| DIM-X05 | ODR-06; v0.1 Test Case; HLV-26; MIG-12 | Required-test count zero and cleanup-obligation count zero are distinct facts. | Keep `test_requirement` semantics; add separate explicit obligation completeness model. |
| DIM-X06 | ODR-07; HLV-18/19; CLAV-16/18; migration | “At least one run_finalized” in v0.1 is weaker than exactly one terminal receipt and closed boundary. | v0.2 must define exact-one terminality; do not silently reinterpret v0.1. |
| DIM-X07 | ODR-08; CLAV-INV-01; state-machine blueprint | Blueprint's exactly-one-decision state model and CLAV's conditional supersession allowance are not identical. | Choose immutable decision or formally specified supersession chain; align all transition tables and tests. |
| DIM-X08 | ODR-09; sentinel rules; HLV-12; CLAV-08/23 | Immutable preservation and authorized mutation are different claims; current test catalogue has insufficient positive/negative expected-state vectors. | Add a distinct mutable-fixture policy and expected-state test group. |

## 4. Test coverage closure requirements

Before the matrix can be marked review-complete, the following additions or clarifications are required:

1. **ODR-01:** one test where proof is valid but event absent, with owner-selected expected result; one event present with dangling/wrong proof must BLOCK or FAIL according to absence vs contradiction.
2. **ODR-02:** tier-by-tier positive and negative vectors; distinguish digest mismatch (FAIL) from unsupported/unproven durability (BLOCKED); state the exact crash model.
3. **ODR-03:** action-observation completeness failure, unobserved action detected by independent journal, unknown action type, and action outside plan inventory.
4. **ODR-04:** duplicate JSON keys, Unicode edge cases, numeric edge cases, absent vs null, canonical byte equality across independent implementations, and dependency integrity.
5. **ODR-05:** scope tampering, scope version mismatch, altered target set, wildcard/implicit expansion, and digest domain-separation mismatch.
6. **ODR-06:** absent inventory vs explicit complete empty inventory vs non-empty inventory; undeclared observed action; zero required tests with incomplete lifecycle proof.
7. **ODR-07:** exactly one terminal receipt; missing receipt; duplicate receipt; out-of-band telemetry; in-package non-dispositive trailer if option C is considered.
8. **ODR-08:** duplicate decision, authorized/refused conflict, supersession before action, supersession after action, cycle, dangling predecessor, and scope widening (where supersession is supported).
9. **ODR-09:** immutable fixture unchanged; immutable fixture changed; mutable fixture reaches exact expected state; mutable fixture deviates; mutation policy absent; mutation incorrectly labeled preserved.

All additions remain synthetic and in-memory. This list does not authorize running tests or creating fixtures.

## 5. Dependency order and release gates

1. Owner decisions ODR-01..09 are explicitly ACCEPTED, REJECTED or DEFERRED; no inferred approval.
2. Resolve ODR-04 before finalizing ODR-05.
3. Resolve ODR-01/02/03/06/07/08/09 before freezing the v0.2 normative contract.
4. Update the contract and trace every accepted choice to schema fields, validator invariants, state transitions, diagnostic codes, and positive/negative tests.
5. Keep v0.1 schemas, validator semantics, and historical evidence unchanged.
6. Only after separate authorization may a new v0.2 schema/validator/test implementation begin; filesystem/fixture qualification remains a separate authorization gate.

## 6. Current assessment

- **Decision coverage:** 9/9 decisions mapped.
- **Existing implementation coverage:** partial; v0.1 has structural schemas, digest checks and selected cross-record rules, but not the full v0.2 lifecycle contract.
- **Test traceability:** HLV-01..30, MIG-01..18 and CLAV-01..25 mapped where applicable; conditional outcomes and missing test vectors explicitly recorded.
- **Normative consistency:** NOT READY — DIM-X01..DIM-X08 require owner resolution or explicit safe defaults.
- **Implementation authorization:** NOT GRANTED.
- **HPR-02:** **FAIL / BLOCKED**.

This matrix is a review aid only. It does not approve ODR decisions, amend v0.1, authorize implementation, establish durability, prove preservation, authorize cleanup, or change any qualification result.
