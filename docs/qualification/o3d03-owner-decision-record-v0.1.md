# O3D-03 Owner Decision Record v0.1

**Decision:** ACCEPTED — Option B (typed Action Observation + independent operation journal)  
**Linked decision:** ODR-03 / O3D-03  
**Decision date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Decision source:** Explicit project-owner choice in the FOQ-6 project conversation  
**Related decision package:** PR #140 — ODR-03 Owner Decision Package v0.1  
**Related register:** `docs/qualification/hpr02-owner-decision-register-v0.1.md`

## 1. Owner decision

The project owner selected **Option B — Typed Action Observation plus an independent operation journal**.

**Owner rationale:** “Chọn B vì cần đối chiếu Action Observation với nguồn ghi nhận thao tác độc lập để phát hiện operation bị bỏ sót.”

The architecture uses two evidence sources:
1. Typed, versioned Action Observation records.
2. A separate operation journal or trusted execution trace independently collected from the Action Observation instrumentation.

The purpose is to detect protected operations that appear in the independent journal but are absent from Action Observations, including operations lacking a valid decision binding.

## 2. Accepted architectural semantics

1. Protected operations are represented by typed, versioned Action Observation records.
2. Action Observations are reconciled against a separate operation journal or trusted execution trace.
3. The journal must be independently collected; merely duplicating the same emitter's output into a second file or stream does not satisfy the decision.
4. The journal is not automatically authoritative truth. Its provenance, trust boundary, coverage, integrity, retention and failure modes must be established.
5. Absence of an Action Observation alone does not prove that no operation occurred. A silent or empty journal also cannot prove completeness without independently established coverage and collection health.
6. T0 synthetic/in-memory journal records must be labelled synthetic and support only the corresponding model/validator claim. They cannot establish real OS/process observation or higher-tier qualification.
7. A positively observed prohibited, unauthorized, unbound or out-of-scope protected operation is FAIL. Missing, lossy, unverifiable, unsupported or incomplete observation evidence is BLOCKED unless a prohibited operation is positively established.

## 3. Alternatives not selected

- **Option A — Closed typed event vocabulary:** rejected as the primary architecture because completeness would depend on a single instrumentation path.
- **Option C — Adapter-specific observation contracts:** not selected as the primary architecture. Adapter-specific implementations may be considered later only if they preserve the independent-source requirement; no adapter architecture is approved here.

## 4. Design work still required before normative adoption

The following are requirements for a future design proposal, not decisions already made:

1. **Action vocabulary:** stable action type IDs, schema/version, actor class, target/effect semantics and permitted/prohibited/conditional classification.
2. **Source independence:** journal identity, collection mechanism, trust/privilege boundary, provenance, tamper resistance and evidence that it does not share the Action Observation emitter's failure mode.
3. **Correlation:** stable run/test/fixture/operation/obligation/decision identifiers, causal ordering, duplicate handling, clock assumptions and reconciliation rules.
4. **Coverage:** monitored boundary, collection interval, supported operation classes, blind spots, dropped records, overflow, buffering, shutdown and collector failure.
5. **Reconciliation outcomes:** journal-only operations, event-only observations, mismatched identities/scopes, duplicate/reordered records, unknown operation types and incomplete intervals.
6. **Threat model and adversarial cases:** suppressed, omitted, forged, altered, duplicated, reordered, truncated and unavailable observations.
7. **Independent review:** demonstrate that the journal detects a protected operation without a matching decision, then independently review the demonstration and its limits.

## 5. Relationship to accepted decisions and open dependencies

- **O3D-01 — ACCEPTED, Option C:** tiered + capability-based applicability remains controlling.
- **O6D-01 — ACCEPTED, Option C:** complete-empty inventory plus explicit no-obligation declaration remains controlling for zero-obligation representation.
- Neither accepted decision substitutes for independent operation observation.
- **ODR-03 is PARTIALLY ACCEPTED:** the architecture direction is selected, but the action vocabulary, discovery authority, journal independence qualification, observation coverage/completeness and detailed classification rules remain open.
- O3D-02, O3D-04, O3D-05 and O3D-06 remain OPEN. ODR-01, ODR-02, ODR-04, ODR-05, ODR-07, ODR-08 and ODR-09 remain OPEN.

## 6. Scope and authorization boundary

This is a documentation-only record of the Owner's architecture choice. It does **not** select a concrete journal technology, OS API, provider, adapter, trust root, signing scheme, event schema, correlation algorithm, coverage guarantee, diagnostic code or durability tier.

It does not authorize:
- amendments to PR #64's normative contract;
- schema, validator or test changes in PR #67;
- instrumentation, journal collector, runtime or workflow implementation;
- filesystem, fixture, cleanup or migration operations;
- T1/T2/T3/T4 execution or qualification;
- PR merge or any HPR-02, Phase A or Phase B gate transition.

HPR-02 remains **FAIL / BLOCKED**; Phase A remains **NOT APPROVED**; Phase B remains **NOT AUTHORIZED**. Runs #2–#5 remain preserved.

## 7. Provenance qualification

This record transcribes the project owner's explicit Option B choice and rationale in the project conversation on 2026-12-29 (Asia/Ho_Chi_Minh). It records the approval as communicated and is not independent evidence of an external governance identity-verification process.

## 8. Current disposition

- O3D-03: **ACCEPTED — Option B** for architecture direction.
- ODR-03: **PARTIALLY ACCEPTED**; detailed vocabulary, independent-source qualification and observation-completeness semantics remain OPEN.
- O3D-01: **ACCEPTED — Option C**.
- O6D-01: **ACCEPTED — Option C**.
- HPR-02: **FAIL / BLOCKED**.
- Phase A: **NOT APPROVED**.
- Phase B: **NOT AUTHORIZED**.
- No implementation or qualification operation was performed or authorized by this decision.
