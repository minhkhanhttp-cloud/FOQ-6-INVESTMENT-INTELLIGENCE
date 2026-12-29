# ODR-06 Owner Decision Record v0.1

**Decision:** PARTIALLY ACCEPTED — Option C for zero-obligation representation  
**Linked subdecision:** O6D-01  
**Decision date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Decision source:** Explicit project-owner choice in the FOQ-6 project conversation  
**Related register:** `docs/qualification/hpr02-owner-decision-register-v0.1.md`  
**Related accepted policy:** O3D-01 — Option C (tiered + capability-based declaration)

## 1. Decision

The project owner selected **Option C — both a complete-empty inventory and an explicit no-obligation declaration**, with two refinements:

- **Approval reference:** the approved frozen qualification test plan.
- **Rationale:** mandatory.

This decision resolves the representation choice for a valid zero-obligation plan. It does not close every issue grouped under umbrella ODR-06.

## 2. Accepted semantics

A valid zero-obligation plan must satisfy all of the following:

1. The operation/obligation inventory is explicitly present and has state `complete`.
2. The inventory's `obligations` array is explicitly present and empty.
3. A typed `no_cleanup_obligations` declaration is also present.
4. A substantive, non-empty rationale is mandatory. It must explain why no protected cleanup operation is modeled or applicable for the declared test tier and capability/applicability.
5. The declaration's approval reference resolves to the approved frozen qualification test plan through a stable plan identity/version/section locator. A separate Owner approval for each run is not required by this choice.
6. The declaration and inventory bind to the same frozen plan snapshot and must not contradict its tier, capability/applicability, or operation scope.
7. Plan identity/digest binding is supplied by the immutable plan snapshot and its run-manifest reference. If the declaration is embedded in the plan, its approval locator must not create a self-referential digest.
8. Omitted inventory, empty inventory without explicit completeness, missing declaration, missing rationale, unresolved approval reference, or inconsistent plan binding is **BLOCKED**.
9. A positively established prohibited or unauthorized operation is **FAIL**. Complete-empty does not itself establish PASS and does not authorize any operation.
10. An operation discovered during execution but absent from the frozen plan must not be silently appended or ignored. Its final classification remains subject to ODR-03's unresolved discovery/observation contract and the accepted O3D-01 failure boundary.

## 3. Alternatives not selected

- **Option A:** complete-empty inventory without an explicit declaration.
- **Option B:** explicit declaration without a complete-empty inventory.

## 4. Interaction with O3D-01

O3D-01 Option C remains controlling for tier and capability applicability:

- Schema-only T0 may use plan-bound complete-empty only where the plan establishes that no protected operation is modeled or invoked.
- Synthetic lifecycle T0 must enumerate modeled obligations and carry corresponding synthetic decision/action/observation evidence.
- T1/T2/T3 lifecycle-capable tests require inventories and evidence appropriate to their actual execution boundary.
- T4 remains separately subject to production authorization and evidence.

ODR-06 does not broaden or weaken these tier boundaries.

## 5. Unresolved dependencies and decision boundaries

1. **ODR-06 is only partially accepted.** The separate zero-required-test authorization and suite-aggregation semantics remain OPEN. This decision does not authorize a zero-required-test PASS.
2. **ODR-03 remains OPEN** for action vocabulary, independent protected-operation discovery/inventory authority, and observation completeness.
3. **ODR-04 and ODR-05 remain OPEN.** This record does not select canonicalization, scope serialization, or scope-digest rules.
4. **ODR-07 remains OPEN** for finalization and evidence-closure semantics.
5. The exact normative field names, JSON shape, schema version, validator reason codes, and test vectors are not selected here; these require normative reconciliation and separate review.
6. No PR #64 normative amendment, PR #67 schema/validator/test change, runtime, workflow, installer/updater/uninstaller, filesystem, fixture, cleanup, T1/T2/T3/T4, or qualification implementation is authorized.
7. No PR merge or HPR-02 / Phase A / Phase B gate transition is authorized.

## 6. Required follow-through

Before implementation can be considered:

- Reconcile this decision into the normative contract after normative authority and dependent decision conflicts are resolved.
- Define the plan locator and digest-binding rules without circularity.
- Prepare positive and negative semantic examples for complete-empty, omitted inventory, missing rationale, invalid plan reference, contradictory capability, and unexpected operation.
- Preserve the distinction between plan-level applicability evidence and independent action-observation completeness.
- Obtain separate implementation-scope authorization after the applicable normative and governance gates are satisfied.

## 7. Provenance qualification

This record transcribes the project owner's explicit selection in the project conversation on 2026-12-29 (Asia/Ho_Chi_Minh). It records the approval as communicated and is not independent evidence of an external governance identity-verification process.

## 8. Current disposition

- O6D-01: **ACCEPTED — Option C**.
- Umbrella ODR-06: **PARTIALLY ACCEPTED**; zero-required-test semantics remain OPEN.
- ODR-03: **OPEN**.
- HPR-02: **FAIL / BLOCKED**.
- Phase A: **NOT APPROVED**.
- Phase B: **NOT AUTHORIZED**.
- No implementation or qualification operation was performed or authorized by this decision.
