# CLS-04 Owner Disposition v0.1

- **Project:** FOQ-6 / HPR-02 cleanup lifecycle evidence review
- **Clause:** CLS-04 — Fixture class, expected state and preservation evidence
- **Owner decision date:** 2026-12-27
- **Selected option:** **Option B — ACCEPT WITH CLARIFICATION**
- **Disposition level:** Semantic clause only; not normative adoption

## Decision

The owner accepts CLS-04 with the following clarification:

1. Every fixture relevant to a claim must be declared before execution and bound to fixture identity, scope and policy class.
2. Immutable/observe-only fixtures are expected to retain their protected state. A positively verified prohibited mismatch in protected bytes, length, identity or required inventory is **FAIL**. Missing or unverifiable required evidence is **BLOCKED**, unless independent evidence already establishes a specific violation, which remains **FAIL**.
3. Mutable fixtures are evaluated against a predeclared expected post-operation state or transformation, not automatically against byte-for-byte baseline equality.
4. A mutation positively established to exceed the declared policy or contradict the declared expected state is **FAIL**. Missing, ambiguous or unverifiable policy, expected state, fixture binding or comparison evidence is **BLOCKED**.
5. An expected mutation must not be described as preservation. A matching baseline digest is not expected-state proof for a mutable fixture unless the declared expected state is itself unchanged.
6. Fixtures outside the claim's applicability are excluded from evidence for that claim and cannot support preservation or mutation conclusions within its protected scope.
7. A refusal event, authorization decision or cleanup outcome alone does not prove preservation. Matching digest/length alone does not prove provenance, source identity, inventory completeness or durability.
8. CLS-04 does not independently mandate a separate preservation event; that question remains subject to ODR-01.

## Open dependencies

- **ODR-01 — OPEN:** whether a distinct fixture_preserved event is mandatory in addition to a structured preservation proof.
- **ODR-09 — OPEN:** accepted semantics for mutable-fixture expected changes.

This decision does not close, accept or defer either ODR and does not select a fixture schema, mutation-policy vocabulary, expected-state representation, comparison algorithm or proof architecture.

## Authority boundary

This is semantic acceptance only. CLS-04 is not normatively adopted. No schema, validator, harness, test execution, runtime, workflow, filesystem, fixture mutation, cleanup, production, HPR-02 PASS, Phase A approval, Phase B authorization, release or implementation authority is granted. PR #144 remains OPEN · DRAFT · unmerged. HPR-02 remains FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED. Runs #2–#5 remain historical and are not reinterpreted.
