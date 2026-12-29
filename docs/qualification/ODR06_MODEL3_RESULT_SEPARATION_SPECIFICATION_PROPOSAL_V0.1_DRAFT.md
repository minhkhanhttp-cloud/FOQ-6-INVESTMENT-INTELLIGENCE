# ODR-06 Model 3 Result Separation Specification Proposal v0.1 (Draft)

**Status:** NON-NORMATIVE DESIGN PROPOSAL — OWNER SELECTED MODEL 3 AS SEMANTIC DIRECTION ONLY  
**Decision boundary:** Separate a bounded schema-validation sub-result from the aggregate HPR-02 qualification result  
**Parent decision record:** ODR-06 PARTIALLY ACCEPTED; Model 3 selected 2026-12-29  
**Related accepted semantic boundaries:** CLS-12 Option B; O6D-01 Option C  
**Prepared:** 2026-12-29 (Asia/Ho_Chi_Minh)

## 1. Purpose and authority

This proposal translates the Owner's Model 3 selection into a reviewable result-separation design. It is intended to expose the minimum semantic layers, evidence relationships, failure boundaries, and unresolved Owner decisions before any normative amendment is considered.

The Owner selected Model 3 as a semantic direction: a schema-validation sub-result must remain distinct from the aggregate HPR-02 qualification result. This proposal does not claim that the detailed result model has been approved.

This document is **not**:
- a normative amendment to the qualification evidence specification, JSON Schemas, validator contract, workflow, or ODR-06;
- an implementation plan or authorization to modify executable code;
- evidence that any schema, validator, workflow, or qualification check has passed;
- authorization to create fixtures, execute tests, run qualification, perform cleanup, or conduct production activity.

ODR-06 remains PARTIALLY ACCEPTED. HPR-02 remains FAIL / BLOCKED; Phase A remains NOT APPROVED; Phase B remains NOT AUTHORIZED.

## 2. Governing principles

The following constraints are treated as inherited boundaries, not reopened decisions:

1. **Model 3 separation:** schema-validation reporting must not be conflated with aggregate HPR-02 qualification.
2. **CLS-12 requiredness:** each Test Case explicitly declares `required` or `optional`; no default or inference. Counts are derived from Test Case records and reconciled with the Final Result.
3. **CLS-12 required outcomes:** required FAIL means FAIL; required BLOCKED, NOT RUN, missing, or unverifiable evidence prevents PASS and is BLOCKED.
4. **CLS-12 optional outcomes:** optional outcomes are reported separately and cannot conceal or override required FAIL/BLOCKED. The exact aggregate treatment of optional FAIL when there are zero required Test Cases remains open.
5. **Frozen-plan intent:** T0, SCHEMA_ONLY, a zero count, or a CI job name does not independently prove that the approved immutable plan declared schema-only intent.
6. **O6D-01 separation:** zero cleanup obligations is a separate inventory assertion. It does not establish zero required tests, schema-only intent, or a successful schema-validation result.
7. **Fail closed on uncertainty:** missing, ambiguous, mismatched, incomplete, or unverifiable evidence cannot be upgraded to PASS by a caller-supplied summary.

## 3. Three distinct technical layers

The inspected PR #67 artifacts expose an important distinction. The design should not collapse the following layers:

### Layer A — Individual record/schema conformance

This layer evaluates whether each supplied record conforms to its applicable, pinned JSON Schema (for example, Run Manifest, Test Case, Event, Assertion Result, and Final Result records).

A successful result at this layer means only that the evaluated records satisfy the specific schema versions and constraints actually checked. It does not prove:
- cross-record identity or count consistency;
- completeness of the records supplied for validation;
- that the frozen plan authorized the activity;
- that a required assertion was actually executed;
- cleanup preservation, protected-operation observation completeness, lifecycle correctness, or production safety.

### Layer B — Cross-record integrity validation

This layer evaluates relationships among the supplied records and referenced evidence, such as run identity, plan digest relationships, required/optional Test Case counts, Test Result closure, event sequence, assertion references, sentinel relationships, and checksum references.

The inspected PR #67 cross-record validator explicitly reports its scope as `in-memory-cross-record-integrity-only` and states that its result is not an HPR-02 qualification result. Its output currently has a single `classification` for that validator operation.

A successful result at this layer means only that the validator found no disqualifying cross-record inconsistency within its declared input and scope. It does not independently prove source authenticity, durable evidence storage, complete external observation, lifecycle preservation, or HPR-02 qualification.

### Layer C — Aggregate HPR-02 qualification

This layer evaluates the approved qualification obligations for the declared tier/profile and applicable lifecycle scope. It must be based on the approved frozen plan, applicable required obligations, and complete, valid, independently bound evidence.

A schema-conformance result or cross-record-integrity result may be an input to this layer where the approved plan requires it. Neither result, alone or combined, automatically establishes aggregate HPR-02 PASS.

**Open scope question:** whether the Owner's phrase “schema-validation sub-result” is intended to cover Layer A only, or a bounded package containing both Layer A and Layer B with separately visible component outcomes. This proposal deliberately does not silently decide that boundary.

## 4. Proposed result separation

### 4.1 Conceptual result objects

The following names are illustrative design labels only. They are not approved field names, schema properties, enums, or a normative data contract.

| Conceptual object | Meaning | Minimum claim boundary |
|---|---|---|
| Schema-conformance component result | Outcome of the pinned individual-record JSON Schema evaluations | Only the enumerated record types, schema revisions, instances, and assertions evaluated |
| Cross-record-integrity component result | Outcome of the pinned cross-record validator over the declared input bundle | Only the declared validator version, input set, and integrity rules evaluated |
| Schema-validation sub-result | Owner-defined bounded reportable result for the schema-validation activity | Must disclose whether it includes Layer A only or Layers A+B |
| Aggregate HPR-02 qualification result | Result of the approved HPR-02 qualification obligations | Must not be derived solely from the schema-validation sub-result |

The proposal recommends preserving the two component outcomes even if the Owner later chooses to group them under one schema-validation sub-result. That prevents a successful JSON Schema check from concealing a blocked cross-record integrity check, or vice versa.

### 4.2 Illustrative separation envelope

A future result contract could represent distinct namespaces conceptually similar to:

- `schema_validation`: scope, status, plan binding, schema/validator identities, assertion inventory identity, execution evidence references, component outcomes, reasons, and limitations;
- `aggregate_qualification`: applicable plan obligations, tier/profile, evidence closure, aggregate status, reasons, and limitations;
- `relationship`: immutable run identity and explicit references binding both result objects to the same approved plan and evidence package.

These are illustrative labels, not a proposed drop-in JSON fragment. Exact property names, requiredness, cardinality, status enums, and nesting require Owner disposition and separate schema review.

### 4.3 No status inheritance

The design must prohibit implicit status inheritance in either direction:

- Schema-validation PASS does not set aggregate HPR-02 PASS.
- Aggregate HPR-02 PASS, if ever established under its own approved obligations, does not rewrite or conceal a schema-validation FAIL/BLOCKED result.
- A workflow/job/check success is evidence about that configured workflow execution, not a substitute for either result object.
- A missing result object is not equivalent to PASS, NOT APPLICABLE, or zero obligations.

## 5. Evidence binding and provenance proposal

A reportable schema-validation sub-result would need enough immutable references for an independent reviewer to reconstruct exactly what was checked. Candidate evidence categories:

1. **Approved plan identity:** immutable plan version and digest, approval reference, and exact declaration location for schema-only intent.
2. **Plan-intent authority:** evidence that the declaration is part of the approved frozen plan, not a runtime argument, mutable manifest label, CI name, or post-run annotation.
3. **Schema inventory:** exact schema identifiers, versions/revisions, and the complete set of record types/constraints included in scope.
4. **Validator identity:** exact validator implementation revision, version, configuration, and declared scope. If Layer B is included, its identity must be separately visible.
5. **Assertion inventory:** stable inventory identity and digest, including a defensible completeness basis. The validator cannot establish the completeness of its own assertion inventory merely by reporting that its listed assertions passed.
6. **Input inventory:** complete list of record instances evaluated, their identities/digests, and the run/plan relationships.
7. **Execution evidence:** per-assertion or otherwise independently enumerable execution evidence, including PASS/FAIL/BLOCKED/NOT RUN disposition and reasons.
8. **Result integrity:** immutable binding of the component outcomes, schema-validation sub-result, aggregate result, and their evidence references to the same run identity.
9. **Claim limitations:** explicit statement of what was not evaluated and what the result cannot establish.

This is a candidate evidence model, not an adopted checklist. In particular, the Owner has not yet decided whether the assertion inventory must be a distinct plan-bound artifact or may be derived from another approved immutable source.

## 6. Candidate status and aggregation boundaries

No new status vocabulary is selected by this proposal. Existing vocabulary visible in the current evidence contract includes PASS, FAIL, BLOCKED, and NOT RUN. Whether these values are sufficient for both result namespaces, or whether a distinct non-qualification state is needed for the aggregate result of a schema-only activity, remains an Owner decision.

The following boundaries are proposed for review:

| Condition | Schema-validation sub-result | Aggregate HPR-02 result |
|---|---|---|
| Required in-scope schema assertion has a positive violation | Candidate FAIL | Must not be PASS; exact aggregate classification follows approved obligations and remains to be specified |
| Required schema assertion missing, NOT RUN, BLOCKED, or unverifiable | Candidate BLOCKED | Must not be PASS |
| All declared schema assertions verifiably pass, but plan intent is absent/unapproved/unbound | BLOCKED or not reportable; exact label open | Must not be PASS on this basis |
| Schema validation passes, but lifecycle qualification evidence is missing or incomplete | May be PASS within its narrow scope | BLOCKED under the applicable required-evidence rules |
| Schema validation passes, but no lifecycle qualification obligations were declared for this activity | May be reportable within its narrow scope | No automatic PASS; exact aggregate status for a schema-only-only activity is an Owner decision |
| Cross-record integrity is BLOCKED while individual JSON Schema checks pass | Must preserve both component outcomes; grouped sub-result cannot conceal the blocked component | Must not be PASS where the blocked evidence is required |
| Optional Test Case FAIL with zero required Test Cases | Report optional outcome separately | OPEN; no aggregate rule is adopted here |
| No Test Case records | Not proof of schema-only success | Preserve current fail-closed boundary; no PASS |

### 6.1 Required and optional test interaction

CLS-12 remains controlling for required Test Case aggregation. The proposed result separation does not redefine `test_requirement`, required/optional counts, or the treatment of required FAIL/BLOCKED/NOT RUN.

The zero-required / all-optional case is not resolved by simply observing that the required-test aggregation loop has no required items. A complete schema-only claim still needs approved plan intent, a complete assertion inventory, verifiable execution, and independent evidence binding. The current inspected validator's ability to derive a zero-required set is not proof that these requirements are enforced.

Optional outcomes must remain visible. The Owner must decide whether an optional FAIL:
- affects only the optional-results report;
- prevents the schema-validation sub-result from being PASS;
- affects the aggregate result under a separately defined policy; or
- has a different treatment depending on whether the optional test is within or outside the schema-only activity.

No option is selected here.

## 7. Downstream consumption and anti-confusion controls

A future normative contract should define an explicit allow-list of permitted consumers for each result namespace. Candidate restrictions:

**Schema-validation sub-result may support only:**
- a claim that the enumerated schema/validator assertions were evaluated against the pinned inputs and versions;
- a narrowly scoped schema/contract regression gate whose policy explicitly accepts that result type;
- internal diagnostics and evidence review within the stated scope.

**Schema-validation sub-result must not, by itself, support:**
- HPR-02 lifecycle qualification PASS;
- Phase A approval or Phase B authorization;
- release, installation, update, rollback, cleanup, filesystem-preservation, or production-safety claims;
- proof of protected-operation observation completeness or absence;
- proof of zero cleanup obligations;
- proof that the frozen plan or assertion inventory was complete unless those facts are separately evidenced.

Every downstream consumer should identify the result type it accepts. A generic `PASS` string without a result-type namespace and source binding is insufficient to authorize a broader gate.

This is a candidate control boundary for Owner review, not an adopted gate policy.

## 8. Compatibility observations from inspected revisions

This proposal is grounded in source inspection only:

- PR #64 qualification evidence schema specification at `e29653930b2f9740bdf746e7f38db4ff33fe8f08`, §§5.1 and 9.1, defines explicit required/optional Test Case classification and a zero-required/schema-only exception.
- PR #67 schema/validator revision at `8164eb5d4736fa1ce711de2bf265327652b25ddc` contains a Final Result schema with one `classification` field and a cross-record validator returning one `classification` for its explicitly limited in-memory scope.
- The inspected Run Manifest schema binds a plan version, path, and content digest, but does not itself define a typed schema-only-intent property.
- The inspected cross-record validator test module has no dedicated all-optional/zero-required, plan-intent mismatch, or Model 3 dual-result separation case.
- The PR #67 workflow's schema-only T0 label and successful configured checks, if any, must not be interpreted as aggregate HPR-02 lifecycle qualification.

No test was executed for this proposal. No CI result is asserted. Source inspection is not qualification.

## 9. Open Owner decisions

The following decisions remain open and must not be inferred from the Model 3 selection:

1. **Sub-result scope:** Does “schema-validation sub-result” cover Layer A only, or Layer A and Layer B with separate component outcomes?
2. **Plan-intent evidence:** What exact approved-plan declaration, approval binding, and immutable reference are sufficient?
3. **Assertion inventory:** Must it be a distinct plan-bound inventory, or may it be derived from another approved immutable source? What proves completeness independently?
4. **Status vocabulary:** Are PASS/FAIL/BLOCKED/NOT RUN sufficient for both namespaces? Is a distinct aggregate state needed when the activity is schema-only and has no lifecycle obligations?
5. **Aggregation:** What exact conditions make the aggregate HPR-02 result BLOCKED, FAIL, NOT RUN, or another approved state when no required lifecycle tests are present?
6. **Optional failure:** What is the treatment of optional FAIL when the required-test set is empty, and can it affect either the schema-validation sub-result or aggregate result?
7. **Downstream allow-list:** Which named gates may consume a schema-validation sub-result, and which claims/gates are expressly prohibited?
8. **Result cardinality and closure:** Must both result objects be emitted for every run, or can one be absent under a typed, plan-authorized applicability rule? How is absence distinguished from missing evidence?
9. **Independent review:** What independent review/qualification evidence is required before this design can be adopted normatively?

The Owner may answer these questions separately. Selecting Model 3 does not answer them by implication.

## 10. Preserved decisions and non-authorizations

- Model 3 remains selected as semantic direction only.
- CLS-12 Option B remains accepted at its stated semantic boundary only.
- O6D-01 Option C remains accepted for zero-cleanup-obligation representation only.
- ODR-06 remains PARTIALLY ACCEPTED.
- ODR-03, ODR-04, and ODR-05 retain their separately recorded open/partial states; this proposal does not amend them.
- HPR-02 remains FAIL / BLOCKED.
- Phase A remains NOT APPROVED.
- Phase B remains NOT AUTHORIZED.
- Runs #2–#5 remain unchanged.

No JSON Schema, validator, workflow, test, runtime, fixture, filesystem, cleanup, production, or qualification operation is performed or authorized by this proposal. No PR merge or gate transition is requested.

## 11. Suggested review sequence (non-authorizing)

1. Owner reviews the nine open decisions in §9.
2. Resolve the sub-result scope and plan-intent evidence first; other choices depend on those boundaries.
3. Prepare a normative contract amendment only after the Owner's semantic choices are explicit.
4. Conduct independent source/contract review of the proposed amendment.
5. Separately request authorization before any schema, validator, test, workflow, or runtime implementation work.

**End of non-normative proposal.**