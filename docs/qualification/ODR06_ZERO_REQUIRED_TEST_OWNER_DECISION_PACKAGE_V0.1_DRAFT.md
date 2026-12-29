# ODR-06 Zero-Required-Test Owner Decision Package v0.1 (Draft)

**Status:** NON-NORMATIVE OWNER REVIEW PACKAGE — MODEL 3 SELECTED BY OWNER (SEMANTIC DIRECTION ONLY)  
**Decision scope:** Zero-required-test authorization and suite-result aggregation only  
**Parent decision:** ODR-06 PARTIALLY ACCEPTED — O6D-01 Option C  
**Related semantic disposition:** CLS-12 Option B — ACCEPT WITH CLARIFICATION (semantic clause only)  
**Parent PR #145 head branch:** `docs/record-odr06-option-c-owner-decision-v0.1`  
**Prepared:** 2026-12-29 (Asia/Ho_Chi_Minh)

## 1. Purpose and decision boundary

This package isolates the unresolved part of umbrella ODR-06: when a plan with zero required Test Cases may be treated as a valid schema-only validation plan, what evidence is necessary to establish that intent and its execution, and how that result may be aggregated. On 2026-12-29, the Owner selected Model 3 as the semantic direction: keep a schema-validation sub-result distinct from the aggregate HPR-02 qualification result. The remaining evidence, status-vocabulary, optional-failure, and downstream-use questions remain unresolved.

It does not reopen or alter O6D-01. The accepted O6D-01 Option C remains limited to zero-obligation representation: a complete-empty obligation inventory, an explicit typed `no_cleanup_obligations` declaration, a substantive rationale, and an approval reference resolving to the approved frozen qualification test plan.

It also preserves the owner-accepted CLS-12 Option B clarification. In particular:
- `test_requirement` is explicitly classified as `required` or `optional` under the applicable approved immutable plan/schema; no default or inference is permitted.
- Required/optional counts and aggregation are derived from Test Case records and checked against the final result.
- A positively failed required test is FAIL.
- A missing, NOT RUN, BLOCKED, or unverifiable required test/evidence item is BLOCKED.
- Optional outcomes are reported separately and cannot conceal or override a required FAIL or BLOCKED result.
- A zero-required-test suite is schema-only only where the immutable plan explicitly declares that intent. T0 / SCHEMA_ONLY schema constraints alone do not prove plan intent.

**Owner decision recorded:** Model 3 was selected on 2026-12-29. This records the semantic direction only; it is not normative adoption, does not resolve the open details listed in §8, and is not an implementation specification.

## 2. Terms that must remain distinct

| Term | Meaning in this package | Must not be inferred as |
|---|---|---|
| Zero Test Cases | No Test Case records are present | A valid schema-only plan |
| Zero required Test Cases | Test Case records exist, but record-derived required count is zero | Proof that requiredness was intentionally waived |
| Schema-only intent | An explicit declaration in the approved frozen plan that the run's purpose is schema validation only | A consequence of T0, SCHEMA_ONLY, or a zero count alone |
| Zero cleanup obligations | O6D-01 complete-empty inventory plus explicit no-obligation declaration and rationale | Zero required tests or zero schema-validation assertions |
| Schema-validation result | Result of the explicitly scoped schema-validation activity | HPR-02 lifecycle qualification PASS |
| Aggregate run result | The result assigned to the run under the approved aggregation contract | A caller-supplied label, CI status, or unverified summary count |

The Test Case requiredness dimension and the cleanup-obligation inventory are separate axes. A valid zero-obligation declaration does not establish schema-only intent; schema-only intent does not prove that the cleanup-obligation inventory is complete.

## 3. Source baseline inspected

The following exact source revisions were inspected for this package:

| Source | Revision | Relevant boundary |
|---|---|---|
| PR #64 qualification evidence schema specification (`docs/FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md`) | `e29653930b2f9740bdf746e7f38db4ff33fe8f08` | §5.1 required/optional classification; §9.1 result aggregation and schema-only exception |
| PR #67 schema/validator | `8164eb5d4736fa1ce711de2bf265327652b25ddc` | Test Case schema, Final Result schema, cross-record validator |
| PR #145 ODR-06 decision branch | `84472de6ac0c16b86a823fec8ce06b7850428457` | O6D-01 Option C and ODR-06 partial acceptance |
| PR #144 cleanup lifecycle supplement | `ae20d3500026d91a7af81f03ad27661f2dfb43d6` | CLS-11 / CLS-12 semantics and ODR-06 open boundary |

At the inspected PR #64 and #67 revisions, the Test Case requiredness field is aligned: `test_requirement` is required and has exactly `required` or `optional`. A contrary statement in PR #67's implementation gap-assessment narrative is stale documentation at those revisions; source-field alignment does not qualify the validator.

The PR #67 Final Result schema constrains a zero-required result to T0 / SCHEMA_ONLY. That constraint is not, by itself, evidence that the frozen plan explicitly declared schema-only intent.

The inspected cross-record validator derives required and optional Test Case sets from records, checks required outcomes, and rejects an empty Test Case collection. However, a non-empty collection consisting only of optional Test Cases can still produce a zero-required set. This source inspection identifies a review target; it is not a claim that the validator has been qualified or that a test was executed.

### 3.1 Model 3 compatibility review — source-level findings

A bounded follow-up inspection of the exact PR #64 and PR #67 revisions identifies a concrete contract/data-model gap:

- **PR #64 source correction:** the requiredness and zero-required/schema-only clauses cited above are in `docs/FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md`, specifically §§5.1 and 9.1. They are not in `docs/HPR02_INDEPENDENT_QUALIFICATION_CONTRACT_V0.1.md`. The source table identifies the actual document and section.
- **Plan-intent representation:** the PR #67 Run Manifest schema requires a plan object containing version, path, and content digest. It does not itself define a typed schema-only-intent field. This does not prove that the frozen plan cannot contain such a declaration; it means the declaration's location, parsing, digest binding, and independent verification remain to be specified.
- **Single result channel:** the PR #67 Final Result schema defines one `classification` field. The cross-record validator likewise returns one `classification` value. Neither inspected artifact defines separate, independently bound schema-validation and aggregate HPR-02 result namespaces.
- **Workflow boundary:** the PR #67 workflow is named “HPR-02 Schema-only T0” and runs schema validation plus synthetic-data cross-record checks. A successful workflow/check run is evidence that those configured checks completed successfully; it is not, by itself, an aggregate HPR-02 lifecycle qualification PASS.
- **Coverage gap:** the inspected cross-record validator tests load a single Test Case fixture. The visible test module has no dedicated all-optional / zero-required case, no plan-intent mismatch case, and no Model 3 dual-result separation case. No tests were run during this review.
- **Optional-failure ambiguity:** PR #64 §5.1 says optional outcomes do not change required-test aggregation, while CLS-12 requires optional outcomes to be reported separately and not to conceal or override required FAIL/BLOCKED outcomes. Neither source fully determines the aggregate treatment of an optional FAIL when the required-test set is empty.

**Compatibility conclusion:** Model 3 is semantically compatible with the separation principle in CLS-12, but it is **not represented by the current inspected PR #67 result schema/validator contract**. It cannot safely be implemented by relabeling the existing single `classification` field. A future normative design must define the two result channels, their evidence bindings, and the rule that prevents a schema-validation PASS from being consumed as an HPR-02 qualification PASS. This is a documentation-level review finding only; no schema, validator, workflow, test, or runtime changes are made or authorized here.

A separate non-normative follow-on design proposal is recorded in `ODR06_MODEL3_RESULT_SEPARATION_SPECIFICATION_PROPOSAL_V0.1_DRAFT.md` in this PR. It distinguishes individual record/schema conformance, cross-record integrity validation, and aggregate HPR-02 qualification; proposes separate evidence-bound result namespaces without adopting field names or enums; and lists the remaining Owner decisions. That proposal does not amend this package's accepted boundaries or authorize implementation.

## 4. Decision models for Owner consideration

These are deliberately named **Models 1–3**, not Options A/B/C, to avoid collision with O6D-01 Option C and other accepted Option C decisions. **Owner disposition (2026-12-29): Model 3 selected.** Models 1 and 2 were not selected.

### Model 1 — Explicit schema-only run may PASS

A zero-required-test run may receive an overall PASS when:
1. The approved frozen plan explicitly declares schema-only intent.
2. The plan defines a complete, independently enumerable set of schema-validation assertions/obligations.
3. The exact schema and validator versions are pinned to the plan.
4. Evidence establishes that every declared required schema-validation assertion was executed and passed.
5. No required evidence is missing, blocked, not run, or unverifiable.
6. The zero-required condition is consistent with the plan's tier and capability/applicability declarations.

**Potential benefit:** permits a bounded schema-only T0 run to report PASS.

**Principal risk:** the plan could declare no required Test Cases and provide an empty or circularly defined validation set, creating a vacuous PASS unless the assertion inventory and execution evidence are independently checkable.

**Unresolved:** what constitutes a complete schema-validation assertion inventory; whether it must be separate from Test Case records; how its completeness is evidenced; and whether optional-test failures affect the result.

### Model 2 — Zero required Test Cases is never overall PASS

Any run whose record-derived required Test Case count is zero is BLOCKED (or otherwise non-PASS) regardless of schema-only intent. Schema validation may still be recorded as a diagnostic or sub-result, but cannot produce an overall PASS.

**Potential benefit:** simple fail-closed aggregation; prevents vacuous overall PASS.

**Principal cost:** schema-only validation cannot independently produce a PASS outcome, even when explicitly planned and fully executed.

**Unresolved:** whether a distinct schema-validation sub-result should be retained and what label/status it may carry without being confused with an HPR-02 qualification result.

### Model 3 — Separate schema-validation result from aggregate qualification result

A plan may explicitly authorize a bounded schema-only activity. The run may report a schema-validation sub-result based on a complete, plan-bound assertion inventory and verifiable execution evidence. That sub-result does not automatically become an overall HPR-02 qualification PASS.

The aggregate result remains governed by the applicable qualification obligations and evidence. Where the run intentionally exercises only schema validation and has no lifecycle qualification obligations, the report must state the limited claim explicitly and must not imply lifecycle preservation, cleanup, observation-completeness, or production qualification.

**Potential benefit:** preserves useful schema-validation reporting while preventing a schema-only PASS from being mistaken for a broader HPR-02 qualification PASS.

**Principal cost:** requires a clear distinction between sub-result and aggregate result, including status vocabulary, report presentation, and downstream consumers.

**Unresolved:** the exact aggregate status for a schema-only run; whether a separate result namespace is necessary; the minimum evidence for the schema-validation sub-result; and how downstream CI or release gates must treat it.

## 5. Common minimum evidence questions

Regardless of model, the Owner should decide whether a schema-only claim requires all of the following evidence categories. These are candidate categories, not an adopted checklist or schema.

1. **Plan intent:** explicit schema-only purpose in the approved frozen plan, with stable plan identity/version/section reference.
2. **Tier and applicability:** T0 and schema-only activity declared separately from protected-operation capability/applicability, consistent with O3D-01 Option C and CLS-11.
3. **Requiredness inventory:** Test Case records are present and each has explicit required/optional classification; counts are recomputed from records.
4. **Schema assertion scope:** the exact schemas, versions, constraints, validator rules, and intended assertions are enumerated in a plan-bound way.
5. **Execution evidence:** evidence identifies which declared assertions were actually evaluated, against which exact source versions, and with what results.
6. **Completeness:** every declared required schema assertion is accounted for; omissions, NOT RUN, BLOCKED, or unverifiable assertions cannot be treated as success.
7. **Integrity and provenance:** plan, assertion inventory, execution evidence, and result are bound without caller-supplied summary values overriding source records.
8. **Claim limitation:** the report explicitly states that schema validation alone does not prove cleanup preservation, protected-operation observation completeness, source closure, or production safety.

Open question: whether any additional independent evidence is required to establish that the plan's schema assertion inventory itself is complete. This package does not assume that the validator can prove its own completeness.

## 6. Candidate result classification matrix

The matrix below is a discussion aid only. It does not replace or amend the accepted CLS-12 classifications.

| Observed condition | Candidate treatment | Reason / open boundary |
|---|---|---|
| No Test Case records | BLOCKED | Existing validator rejects missing Test Cases; absence is not schema-only intent |
| Test Cases exist; all are optional; no explicit schema-only plan intent | BLOCKED | Zero required count cannot imply intent |
| Zero required; plan declaration absent, ambiguous, or unbound | BLOCKED | CLS-12 fail-closed clarification |
| Explicit schema-only intent but schema assertion inventory is absent or completeness is unverifiable | BLOCKED | No basis to establish non-vacuous validation |
| Required schema assertion is NOT RUN, missing, BLOCKED, or unverifiable | BLOCKED | Required evidence is incomplete |
| Positive violation of an applicable required schema constraint | FAIL for the schema-validation claim | Positive contradiction, not mere absence |
| Every explicitly declared required schema assertion is verifiably evaluated and passes | Schema-validation PASS may be reportable under Model 1 or Model 3 | Does not settle aggregate HPR-02 result |
| Optional Test Case fails while no required Test Case exists | OPEN | CLS-12 says optional outcomes cannot conceal/override required outcomes; it does not fully specify optional-failure neutrality |
| Zero cleanup obligations represented under O6D-01 Option C | Not a test result | Complete-empty resolves inventory representation only |

No row in this table grants PASS to an HPR-02 run. Model 3 has been selected as the semantic direction; the remaining open boundaries must be resolved before normative adoption.

## 7. Required negative and positive review cases

The eventual normative contract and any separately authorized implementation review should consider, at minimum:

- no Test Case records;
- non-empty Test Case collection with all tests optional and no schema-only intent;
- all-optional collection with explicit but unapproved schema-only declaration;
- schema-only declaration bound to a stale or mismatched plan version;
- T0 / SCHEMA_ONLY result fields without corresponding plan intent;
- schema-only plan with missing or empty assertion inventory;
- assertion inventory that omits a required schema/validator rule;
- one required assertion NOT RUN or BLOCKED;
- one positive required schema violation;
- all required schema assertions pass, with optional test failure;
- caller-supplied required/optional counts inconsistent with record-derived counts;
- caller-supplied PASS inconsistent with independently derived results;
- schema-validation PASS presented downstream as HPR-02 lifecycle qualification PASS;
- zero-obligation inventory accepted under O6D-01 but no schema-only intent declared;
- schema-only intent declared but a protected operation is modeled or observed.

These are candidate review cases, not mandatory test IDs. No tests were created or run for this package.

## 8. Owner decisions requested

The Owner's model-selection decision is resolved:

1. **Resolved — Model 3 selected (2026-12-29):** keep the schema-validation sub-result distinct from the aggregate HPR-02 qualification result.

The following Owner decisions remain open:

2. What minimum evidence establishes that schema-only intent was explicitly declared in the approved frozen plan?
3. Must the schema-validation assertion inventory be a distinct plan-bound inventory, or may it be derived from another approved immutable source?
4. What exact status vocabulary and aggregation rule distinguish the schema-validation sub-result from an overall HPR-02 qualification result?
5. How should an optional-test FAIL be treated when there are zero required Test Cases?
6. What downstream claims and gate uses must be prohibited for a schema-only result?

Model 3 selection does not silently answer these questions. The Owner may provide further clarifications before normative adoption.

## 9. Preserved decisions and explicit non-authorizations

- O3D-01 Option C remains accepted for tiered, capability-based applicability declarations.
- O6D-01 Option C remains accepted for zero-obligation representation only.
- CLS-11 remains accepted at the semantic level only; complete-empty is not PASS.
- CLS-12 Option B remains accepted at the semantic level only; requiredness, fail-closed classification, and aggregation boundaries are preserved.
- ODR-06 remains PARTIALLY ACCEPTED. Model 3 is selected as a semantic direction, but the remaining evidence, aggregation, optional-failure, and downstream-use questions are unresolved.
- ODR-03 remains OPEN for action vocabulary, independent discovery/inventory authority, and observation completeness.
- ODR-04 and ODR-05 remain OPEN.
- HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED.
- Runs #2–#5 remain unchanged.

This package grants no authority to amend PR #64, change PR #67 schemas or validator, create or execute tests, run workflows, change runtime behavior, access or modify filesystems/fixtures, perform cleanup, perform production activity, qualify HPR-02, approve Phase A/B, or release FOQ-6. Any such work requires separate normative adoption and explicit implementation authorization.

## 10. Source and review notes

- PR #64: https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/64
- PR #67: https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/67
- PR #144: https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/144
- PR #145: https://github.com/minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE/pull/145

This draft is based on bounded source inspection at the exact revisions listed above. It is not an independent validator audit, test result, qualification result, or evidence that no other relevant source exists. Re-fetch all pinned source heads before normative adoption.
