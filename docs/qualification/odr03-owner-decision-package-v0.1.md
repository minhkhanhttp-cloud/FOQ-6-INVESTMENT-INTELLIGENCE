# ODR-03 Owner Decision Package v0.1

**Status: OWNER REVIEW REQUIRED / O3D-01 ACCEPTED — OPTION C / O3D-02..06 OPEN / NON-NORMATIVE**
**Parent reconciliation:** PR #139 — `docs/qualification/odr03-normative-reconciliation-pr64-pr69-pr67-v0.1.md`
**Purpose:** present the decisions needed to resolve ODR-03 and its coupled cleanup-lifecycle evidence questions without selecting an option or authorizing implementation.

## 1. Decision control and boundaries

This package is a decision aid, not an approval record. No option is selected by ordering, recommendation, or inclusion. A decision becomes binding only after the owner records the selected option (or explicit defer/reject), rationale, affected contract/schema/test versions, approver and date in the authoritative decision register and the relevant contract is updated through review.

The package preserves the distinction between:
- **ODR-03 proper:** action vocabulary, protected-operation discovery/inventory, and observation completeness;
- **cleanup lifecycle semantics:** authorization/refusal, preservation, evidence flush and finalization, which are related but not a substitute for the full ODR-03 problem;
- **existing ODR-01..09:** the nine OPEN decisions already listed in PR #76. This package cross-references them; it does not rename, close, or supersede them.

### Explicitly out of scope

- No amendment or merge of PR #64, #67, #69, #76, or #139.
- No selection of ODR-03 architecture A/B/C.
- No schema, validator, test, runtime, workflow, installer/updater/uninstaller, or production changes.
- No filesystem, fixture, cleanup, migration, T1, or qualification operation.
- No claim of HPR-02 PASS or of a newly completed qualification run.

Current governance remains: **HPR-02 FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED.** Runs #2–#5 remain preserved.

## 2. Executive decision register

| Package ID | Owner decision | Existing register linkage | Status |
|---|---|---|---|
| O3D-01 | Applicability and explicit no-cleanup/complete-empty declaration | ODR-06; ODR-03 | **ACCEPTED — OPTION C** (owner decision record in Draft PR #142; not merged) |
| O3D-02 | Normative authority and precedence for CLI-INV / CLAV | ODR-03; PR #64 / #69 | OPEN — OWNER DECISION REQUIRED |
| O3D-03 | Action vocabulary, discovery and observation architecture | ODR-03 | OPEN — OWNER DECISION REQUIRED |
| O3D-04 | Decision identity, cardinality, refusal and supersession | ODR-08; ODR-03 | OPEN — OWNER DECISION REQUIRED |
| O3D-05 | Scope, operation inventory and preservation/expected-effect model | ODR-01; ODR-05; ODR-06; ODR-09 | OPEN — OWNER DECISION REQUIRED |
| O3D-06 | Evidence flush, durability and finalization closure | ODR-02; ODR-07 | OPEN — OWNER DECISION REQUIRED |
| O3D-07 | PR #67 `test_requirement` conformance to PR #64 §5.1 | PR #64 evidence specification / PR #67 implementation | TECHNICAL CONFORMANCE REVIEW — NOT AN OWNER DECISION |

## 3. Decision records

### O3D-01 — Applicability and complete-empty semantics

**Question.** Which evidence tiers and test classes must declare cleanup obligations and produce decision/action observations? How is a legitimate run with no cleanup-capable operation distinguished from an omitted or incomplete inventory?

**Options**
- **A — Universal declaration, conditional records.** Every run declares an operation/obligation inventory and its completeness. Decision/action records are required only where the frozen plan declares a relevant obligation. A complete empty inventory is valid when no applicable operation exists.
- **B — Lifecycle-only declaration.** Only tests that exercise or model cleanup declare the inventory. Schema-only tests rely on their immutable test plan to establish that cleanup is outside scope.
- **C — Tiered declaration.** Schema-only T0 uses an explicit plan-level no-cleanup declaration; synthetic lifecycle T0 and higher tiers carry a complete typed inventory with obligation-level applicability.

**Trade-offs**
- A gives one uniform validation model but adds metadata to schema-only runs.
- B minimizes T0 changes but risks inconsistent discovery of whether cleanup was in scope.
- C aligns evidence burden to tier, but requires clear, versioned tier rules and prevents lower-tier evidence from being represented as higher-tier proof.

**Owner decision:** ACCEPTED — Option C (Tiered + Capability-Based Declaration), recorded in Draft PR #142. The accepted policy and boundaries are reproduced in the linked owner decision record; this package does not independently amend the normative contract or grant implementation authority.

**Follow-through required for normative reconciliation**
1. A tier/applicability matrix naming schema-only T0, synthetic lifecycle T0, T1 isolated-process, and any future filesystem/VM/production tier.
2. Frozen plan fields identifying applicable operation classes and inventory completeness.
3. Positive and negative examples distinguishing complete-empty from omitted, truncated, or undiscovered inventory.
4. Proof that an unexpected operation absent from the plan cannot be silently added or ignored.

**Dependencies:** ODR-06; ODR-03; ODR-05.  
**Blocks:** obligation inventory schema, no-obligation validation, applicability-specific PASS/BLOCKED rules.

### O3D-02 — Normative authority and precedence

**Question.** What formal status should CLI-INV-01..10 and CLAV-01..25 from PR #69 receive relative to the PR #64 contract set?

**Options**
- **A — Incorporate into PR #64 v0.1 by reviewed amendment.** Update the applicable PR #64 contract/specification text and version/revision history; PR #69 remains supporting adversarial rationale.
- **B — Approve a separate supplemental normative contract.** Give it an explicit identifier, version, scope, precedence rule, compatibility statement and cross-reference from PR #64.
- **C — Keep PR #69 non-normative.** Use it as a test-design proposal only; independently author and approve the required normative semantics elsewhere before implementation.

**Trade-offs**
- A consolidates authority but risks destabilizing a contract-freeze candidate and requires a careful version decision.
- B preserves source history and modularity but creates a multi-document authority graph that must be unambiguous.
- C avoids premature adoption but leaves implementation blocked until an authoritative source is created.

**Non-binding review position.** B is the clearest path if the lifecycle semantics are materially additive; A may be appropriate if the owner wants a single consolidated contract. C is the safe interim state. No option is selected here.

**Follow-through required for normative reconciliation**
1. Clause-level redline identifying every proposed normative addition and its source.
2. Explicit precedence rule for conflicts, omissions and version mismatches.
3. Versioning/compatibility decision, including whether v0.1 remains immutable.
4. Owner approval recorded in the authoritative register before implementation references the new rules as normative.

**Dependencies:** O3D-01; O3D-03 through O3D-06.  
**Blocks:** normative implementation baseline and acceptance-test authority.

### O3D-03 — Action vocabulary, discovery and observation architecture

**Question.** Which mechanism establishes the complete set of protected actions and proves that actions were observed across the relevant boundary?

**Options already present in PR #76 ODR-03**
- **A — Closed typed event vocabulary.** Each protected operation emits a versioned, allow-listed Action Observation. Completeness depends on trusted instrumentation.
- **B — Typed event plus independent operation journal.** Action Observations are reconciled against a separate operation journal or trusted execution trace.
- **C — Adapter-specific observation contracts.** Each executor/provider declares an observation adapter, identity/version, coverage and completeness statement; the validator checks its identified output.

**Trade-offs**
- A is the smallest architecture but has a single instrumentation completeness dependency.
- B offers an independent cross-check and better detection of missing observations, at the cost of a second evidence source, correlation logic and reconciliation failures.
- C supports heterogeneous executors but creates adapter-specific trust, signing/identity, coverage and qualification obligations.

**Non-binding review position.** PR #76 recommends reviewing B for high-assurance cleanup qualification; A may be suitable for synthetic in-memory validator tests only. C may be justified if multiple executor/provider types must be supported. This package does not choose.

**Minimum acceptance criteria**
1. Every action class has stable type ID, schema/version, actor class, target/effect semantics and permitted/prohibited/conditional classification.
2. Discovery produces an independently checkable inventory with explicit complete/complete-empty/incomplete status.
3. Each observation binds run, obligation, operation, effective decision, actor, scope, observer/channel and evidence references.
4. Coverage interval, blind spots, dropped events, overflow, observer failure and shutdown status are explicit.
5. Absence of an event is never treated alone as proof that no action occurred.
6. Unknown action types, unbound actions and out-of-scope actions cannot establish PASS.
7. A refusal followed by an attributed action is FAIL; unresolved observation loss/incompleteness is BLOCKED unless prohibited action is positively established.

**Evidence required before acceptance**
- Threat model for missed, suppressed, reordered, duplicated and forged observations.
- Demonstration that the selected architecture detects a protected operation without a matching decision.
- Independent review of the completeness claim and failure modes.
- A/B/C comparative test catalogue and resource/complexity estimate.

**Dependencies:** ODR-03; ODR-05; ODR-06; ODR-08; O3D-01.  
**Blocks:** Action Observation schema, operation discovery, observation-completeness proof and refusal/scope validator.

### O3D-04 — Decision identity, cardinality, refusal and supersession

**Question.** What is the authoritative decision state for each obligation, and can a decision be replaced before action begins?

**Options**
- **A — Immutable single decision.** One authorization or refusal per obligation; correction requires a new obligation/run or a separately defined cancellation model.
- **B — Explicit supersession chain.** A later decision references the prior decision, reason, actor, sequence and unchanged/approved scope; only the final valid decision is effective, and supersession is forbidden after action begins.
- **C — Explicit revoke then re-decide.** Revocation is its own typed event, followed by a new decision with a complete causal chain.

**Trade-offs**
- A is easiest to audit and validate but may require restarting after operator error.
- B supports correction while increasing chain-resolution and cycle-prevention complexity.
- C makes revocation explicit but adds state transitions and cardinality rules.

**Non-binding review position.** PR #76 ODR-08 recommends A for the initial v0.2.0 contract. Retain that as the candidate default for review, not as an approved decision.

**Minimum acceptance criteria**
1. Every applicable obligation has exactly one effective authorization/refusal outcome.
2. Both authorization and refusal for the same effective decision is FAIL; missing required decision is BLOCKED.
3. A refusal cannot be bypassed by an equivalent hidden action; an attributed action after refusal is FAIL.
4. Authorization binds exact operation, actor/authority, policy version, target set and scope digest.
5. Duplicate, conflicting, superseded or revoked decisions have deterministic outcomes and immutable history.
6. No retroactive decision change is permitted after an action starts.

**Evidence required before acceptance**
- State-transition table with cardinality and event ordering.
- Same-obligation, duplicate-decision, refusal-then-action, reauthorization, revocation and post-action correction vectors.
- Clear actor/authority provenance and decision-to-action correlation rules.

**Dependencies:** ODR-03; ODR-05; O3D-03.  
**Blocks:** decision schema, effective-decision resolver, refusal/action tests.

### O3D-05 — Scope, operation inventory and preservation/expected-effect model

**Question.** How are authorized targets and allowed effects defined, independently discovered, and compared with actual outcomes without conflating preservation with an expected mutation?

**Options**
- **A — Preservation-only baseline.** Required protected fixtures remain byte-identical; mutable/expected-change fixtures are excluded from preservation claims and handled separately.
- **B — Policy-aware expected-state model.** A frozen plan defines each object's allowed mutation and expected post-state; validator compares actual outcome with that model.
- **C — Separate fixture classes.** Immutable/observe-only fixtures require preservation proof; mutable fixtures require distinct mutation authorization and expected-outcome proof.

**Trade-offs**
- A is narrow and simple but cannot fully express legitimate cleanup behavior.
- B is flexible but requires deterministic expected-state definitions and robust identity binding.
- C makes the semantic distinction explicit but increases schema and test complexity.

**Non-binding review position.** PR #76 ODR-09 recommends C. ODR-01 also remains OPEN on whether a distinct preservation event and proof are both mandatory. ODR-05 scope serialization must be resolved before action/decision binding can be finalized.

**Minimum acceptance criteria**
1. Inventory source, authority, version, digest and completeness are declared independently of the action event stream.
2. Scope is exact and versioned; target object identity, allowed effects, exclusions and actor are explicit.
3. Any scope digest is recomputed from the approved structured scope under the selected canonicalization rule.
4. Immutable/observe-only changes are FAIL; missing/ambiguous capture or identity is BLOCKED.
5. Authorized expected mutation is not mislabeled as preservation; actual state must match its approved expected outcome.
6. Changed-after-scan identity or ambiguous ownership triggers revalidation/refusal, never broader cleanup.
7. A preservation claim requires valid before/after evidence and provenance; a digest alone is not proof of origin or completeness.

**Evidence required before acceptance**
- Data dictionary for inventory, scope, object identity and fixture class.
- Positive and adversarial cases for rename/reparse/junction, identity substitution, omitted objects, changed-after-scan, allowed mutation and unauthorized mutation.
- Demonstration that the inventory is not derived solely from the same observations it is intended to validate.

**Dependencies:** ODR-01; ODR-04; ODR-05; ODR-06; ODR-09; O3D-01; O3D-03.  
**Blocks:** scope schema, preservation proof, inventory validator, expected-effect comparison.

### O3D-06 — Evidence flush, durability and finalization closure

**Question.** What durability claim is required at each tier, and what exact evidence boundary makes finalization complete and terminal?

**Options**
- **A — Process-visible read-back.** Evidence is readable and digest-matching after writer close/read-back in the same running environment; no crash/power-loss claim.
- **B — Host-crash durability.** A defined flush/sync protocol plus read-back after controlled process/host restart supports a specified host-crash model and platform matrix.
- **C — Power-loss durability.** Only claim with platform-specific guarantees and independent failure-model evidence.
- **D — Declared multiple tiers.** Each evidence class declares a minimum durability tier; validator checks evidence against that tier.

For post-finalization records, PR #76 ODR-07 offers strict terminality, dispositive terminality with telemetry outside the package, or a narrowly defined non-dispositive trailer.

**Trade-offs**
- Stronger durability claims add platform-specific test and operational burden.
- Strict terminality is simple; external telemetry requires separate identity and must never alter the finalized evidence package.
- A finalization receipt that includes itself in the manifest creates circularity; closure must be acyclic.

**Non-binding review position.** PR #76 recommends declared tiers (D), with A as the default minimum until stronger tiers are approved; and dispositive terminality (ODR-07 option B), with post-finalization telemetry outside the finalized package. These remain OPEN.

**Minimum acceptance criteria**
1. Every tier names its failure model, platform support, required operations, observable evidence and limitations.
2. Declared durability above demonstrated evidence is BLOCKED; byte/read-back mismatch is FAIL.
3. Flush, read-back and manifest verification precede finalization as required by the selected tier.
4. Finalization binds a complete pre-finalization evidence inventory and closure boundary through an acyclic receipt design.
5. No later record can alter decisions, captures, flush results, assertions, fault evidence or aggregate result.
6. Any out-of-band telemetry has a separate stream/package identity and cannot become dispositive evidence.

**Evidence required before acceptance**
- Tier-to-failure-model matrix and platform-specific test design.
- Ordering/state machine and acyclic manifest/receipt construction.
- Crash/restart, truncated write, missing artifact, post-finalization mutation and telemetry-separation vectors.

**Dependencies:** ODR-02; ODR-07; ODR-04; O3D-02.  
**Blocks:** flush schema, durability claims, finalization receipt, terminality validator and PASS rules.

### O3D-07 — PR #67 `test_requirement` conformance review (non-decision)

**Purpose.** Verify that the existing PR #67 Test Case field and cross-record aggregation conform to PR #64 §5.1. PR #64 already defines this field; no A/B/C owner choice or contract-extension adoption is outstanding.

**Normative requirements to verify**
1. Every Test Case MUST contain `test_requirement`; omission is invalid and there is no implicit default.
2. The value MUST be exactly one of the case-sensitive strings `required` or `optional`.
3. Final Result required/optional test counts MUST be recomputed from Test Case records and MUST equal the declared counts.
4. Final Result `test_results` MUST map one-to-one to the Test Case set: no duplicate, missing, or unplanned test-result IDs.
5. Test-level requiredness MUST remain distinct from required/optional assertion designation; test outcomes and counts must not be inferred from assertion labels.
6. A required test classified `FAIL` makes the suite `FAIL`; a required test classified `BLOCKED` or `NOT RUN` prevents suite `PASS` and makes it `BLOCKED`; only required-test `PASS` satisfies that test's required-result condition.
7. Optional tests MUST be reported separately and MUST NOT conceal or override required-test failure or missing required evidence.
8. Zero required tests are invalid unless the immutable qualification plan explicitly declares and authorizes a schema-only validation run; T0/`SCHEMA_ONLY` labels alone do not prove plan authorization.
9. No defaulting, coercion, or retroactive reinterpretation of historical v0.1 records is permitted.

**Conformance evidence**
- Exact field/type/enum/requiredness comparison between PR #64 §5.1 and PR #67 Test Case schema.
- Cross-record validator and synthetic-vector evidence for count recomputation, mismatches, missing Test Cases, required FAIL/BLOCKED/NOT RUN, optional isolation, and zero-required-test plan authorization.
- Historical compatibility check confirming no retroactive interpretation.

**Disposition.** Record only observed conformance gaps. Do not amend schema, validator, runtime or tests under this checklist. PR #64 remains OPEN/DRAFT and is not declared contract-frozen by this review.

**Dependencies:** PR #64 §5.1 as the current normative Draft; PR #67 schema and validator crosswalk; ODR-06 only for the zero-required-test/plan-applicability distinction.  
**Blocks:** no owner decision or ODR-03 architecture; unresolved conformance gaps remain implementation/adoption blockers as applicable.

## 4. Cross-decision dependency graph

The dependency graph below expresses prerequisites, not an order that silently approves any option.

```text
O3D-01 Applicability / complete-empty
  ├── O3D-03 Action vocabulary, discovery, observation
  ├── O3D-04 Decision cardinality and refusal
  └── O3D-05 Scope / inventory / preservation

ODR-04 Canonicalization ──> ODR-05 Scope serialization ──> O3D-04 decision/action binding
ODR-06 Zero-obligation inventory ──> O3D-01 applicability
ODR-01 Preservation proof ──┐
ODR-09 Expected mutation ───┼──> O3D-05 preservation/effect semantics
ODR-03 Action model ────────┘

ODR-02 Durability ──┐
ODR-07 Finalization ─┴──> O3D-06 evidence closure
O3D-02 Normative authority ──> authoritative baseline for all implementation decisions
PR #64 §5.1 `test_requirement` ──> PR #67 schema/validator conformance review (O3D-07; no separate owner decision)
```

### Required ordering constraints

1. Decide applicability and inventory completeness before requiring or interpreting per-obligation decision/action records.
2. Decide normative authority before treating PR #69 identifiers as mandatory acceptance criteria.
3. Resolve canonicalization (ODR-04) before finalizing scope digests (ODR-05).
4. Resolve action architecture and inventory authority before claiming observation completeness.
5. Resolve decision/supersession semantics before implementing exactly-one-effective-decision checks.
6. Resolve durability and post-finalization semantics before defining a finalization PASS rule.
7. Verify PR #67 `test_requirement` conformance to PR #64 §5.1; this is a technical crosswalk, not a separate ODR or prerequisite to ODR-03 architecture.

## 5. Existing ODR-01..09 register alignment

| Existing decision | Status in PR #76 | How this package uses it |
|---|---|---|
| ODR-01 preservation event vs proof | OPEN | Input to O3D-05; no event/proof choice made |
| ODR-02 durability tiers | OPEN | Input to O3D-06; no tier chosen |
| ODR-03 action vocabulary/discovery | OPEN | Core of O3D-03; A/B/C reproduced without selection |
| ODR-04 canonical JSON/library | OPEN | Prerequisite for ODR-05 scope digest |
| ODR-05 scope serialization/digest | OPEN | Prerequisite for decision/action binding |
| ODR-06 zero-obligation representation | OPEN | Input to O3D-01 applicability/complete-empty |
| ODR-07 post-finalization telemetry | OPEN | Input to O3D-06 closure |
| ODR-08 decision supersession | OPEN | Input to O3D-04 decision lifecycle |
| ODR-09 mutable fixture expected changes | OPEN | Input to O3D-05 expected-effect model |

No existing ODR item is closed, accepted, rejected or deferred by this package.

## 6. Evidence and governance gate before implementation

Before any schema/validator/test implementation proposal can be approved, the repository should contain:

1. An owner-approved decision record for each remaining applicable owner-decision item (O3D-02..06), including explicit defer/reject where appropriate. O3D-01 Option C is recorded in Draft PR #142; O3D-07 is a technical conformance checklist, not an owner-decision item.
2. A versioned normative source and precedence rule (or an explicit decision to retain the current proposal-only status).
3. A field-level mapping from approved concepts to the six PR #67 core records, supplementary checksum manifest, and any justified new record type.
4. A test catalogue mapping each accepted invariant to positive, negative, incomplete-evidence and contradictory-evidence cases.
5. A threat/evidence argument for inventory completeness and observation completeness.
6. A scope statement separating synthetic in-memory T0 from T1, filesystem/VM and production qualification.
7. Independent review and explicit authorization for the exact implementation scope.

Until these gates are satisfied, unknown or incomplete evidence must remain BLOCKED; proven prohibited or unauthorized actions remain FAIL. No missing event, empty array, checksum, successful CI run or PR approval alone can establish that an operation did not occur.

## 7. Owner decision response template

For each remaining owner-decision item (O3D-02..06), record. O3D-01 is already accepted as Option C and recorded in Draft PR #142. O3D-07 is handled by its conformance checklist, not by selecting an owner option:

- **Decision ID / revision:**
- **Selected option:** A / B / C / D / DEFER / REJECT (as applicable)
- **Rationale and accepted trade-offs:**
- **Applicability / tier:**
- **Normative source and version impact:**
- **Required evidence / acceptance criteria:**
- **Approver and date:**
- **Implementation authorization:** NOT GRANTED unless separately and explicitly stated.

A conversational approval can direct preparation of a proposed repository update, but the authoritative register and source documents must still be updated and verified before a decision is represented as formally recorded in the repository.

## 8. Disposition

- O3D-01: **ACCEPTED — OPTION C**, recorded in Draft PR #142 (head `0670fdb44c07e5a8d42a88329b288a1a051b3335`; owner decision record blob `f00b130a1367b28e09ca1ef2863c5246b7a79d11`). PR #142 remains OPEN/DRAFT and unmerged.
- O3D-02..06: **OPEN — OWNER DECISION REQUIRED**.
- O3D-07: **TECHNICAL CONFORMANCE REVIEW — NOT AN OWNER DECISION**; PR #64 §5.1 already defines `test_requirement`.
- Existing ODR-01..09: **remain OPEN**.
- PR #69 CLI-INV / CLAV: **proposal; not adopted**.
- PR #64 source set: **unchanged**.
- PR #67 schema/validator/tests: **unchanged**.
- No tests run; no runtime or filesystem operations performed.
- HPR-02 remains **FAIL / BLOCKED**; Phase A **NOT APPROVED**; Phase B **NOT AUTHORIZED**.
- Runs #2–#5 remain preserved.

**Conclusion:** this package reflects the already accepted O3D-01 Option C decision and identifies the remaining owner choices. It does not convert other recommendations into decisions or documentation review into implementation authority.
