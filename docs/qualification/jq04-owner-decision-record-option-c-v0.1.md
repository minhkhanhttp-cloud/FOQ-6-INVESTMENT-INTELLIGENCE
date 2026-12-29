# JQ-04 Owner Decision Record — Option C v0.1

**Decision ID:** JQ-04  
**Parent:** ODR-03 / O3D-03 Option B  
**Status:** ACCEPTED — OPTION C, DESIGN DIRECTION ONLY  
**Decision date:** 2026-12-29 (Asia/Ho_Chi_Minh)  
**Record type:** Owner decision transcription; documentation only.

## 1. Owner selection

The project Owner selected **Option C — Immutable finalization plus separately versioned late-evidence reassessment** as the JQ-04 architectural/design direction.

This selection records the Owner's choice among the four options presented in the JQ-04 Owner Decision Package v0.1. It does not adopt the package as a normative contract.

## 2. Accepted design direction

At the design-direction level:

1. A finalized evidence package is an immutable, explicitly bounded snapshot. Its original evidence set, provenance, assessment, and result are retained as issued; later evidence must not silently mutate or overwrite that snapshot.
2. Evidence discovered after finalization that may relate to the earlier observation interval is preserved separately in a linked late-evidence/reassessment record or package.
3. Any reassessment is separately versioned and carries explicit lineage to the original finalized snapshot, the late evidence considered, and the assessment's stated impact.
4. The original finalized snapshot remains inspectable as historical evidence. A later reassessment is a new assessment, not an in-place edit to the original.
5. Late evidence must be evaluated for its relationship to the original interval and its effect on the earlier claim. Unresolved materiality or interpretation remains unresolved; it must not be silently discarded or treated as harmless.
6. The design must distinguish late evidence about an earlier interval from an operation that actually occurred after that interval's closure boundary.

These points express the selected architecture only. They do not define operational mechanics or normative acceptance criteria.

## 3. Preserved constraints and dependencies

The selected direction preserves all applicable JQ-01/JQ-02/JQ-03 constraints:

- AO and IOJ remain independent sources with separate source identities, source epochs, provenance, health, continuity, integrity, and coverage.
- A shared comparison boundary does not require AO and IOJ source identities or source epochs to be equal.
- MATCHED does not establish authorization, coverage completeness, interval closure, or PASS.
- Zero records observed remains a raw observation; it is not proof that no protected operation occurred.
- Missing, delayed, unverifiable, incomplete, or unresolved evidence remains BLOCKED unless positive evidence independently establishes prohibited, unauthorized, unbound, or out-of-scope activity under the existing FAIL rule.
- Closure cannot repair an upstream discovery, coverage, health, continuity, integrity, or reconciliation gap.
- JQ-04 alone cannot establish HPR-02 PASS, Phase A approval, Phase B authorization, or release.

The accepted direction remains dependent on sufficiently specified and reviewed JQ-01, JQ-02, JQ-03, and O3D-03 evidence boundaries. This decision does not create a formal crosswalk to ODR-02, ODR-04, ODR-07, or CLS-05/06/07; related subject matter does not establish identifier equivalence or automatic normative authority.

## 4. Questions deliberately left open

This decision does not select or resolve:

1. Which evidence is material to an earlier observation interval, and the exact classification/precedence rules for late, duplicate, replayed, conflicting, or unverifiable records.
2. The authoritative time, ordering, clock, watermark, or source-terminality model.
3. Closure phases, drain/flush/acknowledgement mechanisms, grace periods, timeouts, retry counts, or maximum delivery delays.
4. Finalization receipts, manifests, digests, signatures, canonicalization, persistence, durability, or retention formats.
5. Who may initiate closure or reassessment, under what authority, and what review is required.
6. How the currently effective assessment is identified, how supersession is represented, and whether/how downstream gate decisions are reconsidered.
7. Any schema, event vocabulary, diagnostic code, validator behavior, runtime behavior, test design, or qualification acceptance threshold.

No implementation default, technical mechanism, or qualification criterion may silently resolve these questions.

## 5. Governance and authorization boundary

The Owner expressly limited this selection to **design direction only**. Accordingly, this record does not authorize:

- implementation of any schema, validator, runtime, instrumentation, collector, adapter, workflow, installer, or test;
- qualification, test execution, T0/T1/T2/T3/T4 execution, or any claim of qualification;
- merge of this PR, PR #152, or any stacked PR;
- filesystem, fixture, cleanup, migration, preservation, or user-data operations;
- changes to Runs #2–#5;
- amendment or normative adoption of PR #64, the O3D-03 specification, or the cleanup-lifecycle supplement;
- automatic reopening, automatic gate changes, or automatic PASS/FAIL recomputation;
- closure of JQ-04 or ODR-03, HPR-02 PASS, Phase A approval, Phase B authorization, or release.

**Project status remains:** JQ-04 Option C ACCEPTED as design direction only; JQ-04 remains OPEN pending detailed specification, consistency review, and separate qualification/governance approval. ODR-03 remains PARTIALLY ACCEPTED. HPR-02 remains FAIL / BLOCKED. Phase A remains NOT APPROVED. Phase B remains NOT AUTHORIZED. Runs #2–#5 remain unchanged.

## 6. Provenance

This record transcribes the project Owner's explicit selection and governance limits communicated in the FOQ-6 project conversation on 2026-12-29 (Asia/Ho_Chi_Minh). It records the approval as communicated; it is not independent evidence of an external identity-verification process and does not supersede higher-level governance requirements.
