# O3D-01 Owner Decision Record v0.1

**Decision:** ACCEPTED — Option C (Tiered + Capability-Based Declaration)  
**Decision date:** 2026-12-27 (Asia/Ho_Chi_Minh)  
**Decision source:** Explicit project-owner approval in the FOQ-6 project conversation  
**Related analysis:** PR #141 — O3D-01 Applicability and Complete-Empty Analysis v0.1  
**Authoritative register update:** `docs/qualification/hpr02-owner-decision-register-v0.1.md` on this branch

## 1. Selected policy

The project owner selected Option C:

1. Every test case declares environment tier and protected-operation capability/applicability separately in its frozen test plan.
2. Schema-only T0 may use an explicit, immutable, plan-bound complete-empty declaration only where the plan establishes that no protected operation is modeled or invoked.
3. Synthetic lifecycle T0 enumerates modeled obligations and carries corresponding synthetic decision/action/observation evidence. The result supports only in-memory validator-semantic claims.
4. T1/T2/T3 lifecycle-capable tests enumerate applicable protected operations and provide evidence appropriate to the actual execution boundary. Higher-tier claims require platform evidence from that tier.
5. T4 production activity requires separate production authorization and evidence.
6. Missing, ambiguous, incomplete, or unbound applicability/inventory evidence is BLOCKED. A positively established prohibited or unauthorized operation is FAIL.
7. Complete-empty closes only the applicability/inventory question; it is not itself PASS and does not authorize a real operation.

## 2. Alternatives not selected

- Option A — universal inventory declaration for every run.
- Option B — lifecycle-only inventory declaration.

## 3. Decision boundaries

This decision accepts O3D-01 only.

It does **not**:
- close umbrella ODR-03, which remains OPEN for action vocabulary, protected-operation discovery/inventory authority, and observation-completeness architecture;
- close ODR-06, which remains OPEN for final zero-obligation representation and field-level semantics;
- decide O3D-02 through O3D-07;
- amend or approve the normative PR #64 contract;
- authorize PR #67 schema, validator, test, runtime, workflow, installer/updater/uninstaller, filesystem, fixture, cleanup, T1/T2/T3/T4, or qualification implementation;
- authorize merging PRs or changing HPR-02, Phase A, or Phase B status.

## 4. Required next governance work

Reconcile this accepted applicability policy into the normative contract and its cross-document decision map through a separate reviewed documentation change. Resolve dependent decisions and normative authority before proposing implementation. Any implementation requires separate explicit scope authorization.

## 5. Provenance qualification

This record transcribes the project owner's explicit selection in the project conversation on the date above. It records the approval as communicated and is not independent evidence of an external governance identity-verification process.
