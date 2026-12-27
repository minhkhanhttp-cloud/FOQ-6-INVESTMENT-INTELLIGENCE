# ODR-03 O3D-02 — Normative Authority and Precedence Decision Package v0.1

**Status: READ-ONLY DECISION PACKAGE / NON-NORMATIVE / OWNER DECISION REQUIRED**  
**Decision:** O3D-02 — Normative authority and precedence  
**Parent decision context:** ODR-03 owner decision package v0.1; O3D-01 Option C has been accepted and recorded separately.  
**Source baseline reviewed:** PR #64, PR #69, PR #76, PR #139, PR #140, PR #141 and PR #142 as inspected on 2026-12-27.

## 1. Purpose and decision question

This package asks the project owner to decide what formal authority, if any, the cleanup-lifecycle material in PR #69 should receive relative to the HPR-02 contract set in PR #64.

The exact choice is not whether the PR #69 ideas are useful. The choice is how to make any accepted lifecycle requirements authoritative without:
- silently changing the scope or meaning of PR #64;
- treating an independent proposal branch as normative merely because it contains MUST statements;
- confusing normative invariants with adversarial test cases;
- allowing PR #67 implementation details to become an accidental source of requirements; or
- retrospectively changing v0.1 contracts or historical evidence.

**O3D-02 options**
- **A — Amend PR #64 v0.1 by reviewed amendment.** Update applicable PR #64 contract/specification text and record the exact revision/version impact. PR #69 remains supporting rationale and test-design source.
- **B — Approve a separate supplemental normative contract.** Create a separately identified, versioned and owner-approved lifecycle supplement with an explicit scope, precedence rule, compatibility statement and cross-references to PR #64. PR #69 remains source material, not the normative instrument.
- **C — Keep PR #69 non-normative.** Retain it only as a proposal/test-design catalogue. Do not rely on its CLI-INV/CLAV content as mandatory requirements; independently authored and approved normative semantics remain a prerequisite to implementation.

No option is selected by this package.

## 2. Source-aligned findings

### 2.1 PR #64 authority statement and scope

The PR #64 HPR-02 Independent Qualification Contract v0.1 describes itself as a contract-freeze candidate and says it consolidates the earlier HPR qualification/remediation lineage without replacing it; the source documents remain the detailed design record; it defines the independent focused-test boundary and prerequisites for implementing the probe; and it does not amend the source requirements.

Its principal subject is the deterministic HPR-02 parent-directory replacement race, including the production lock-acquisition boundary, threat/fixture constraints, deterministic interleaving, focused PASS/FAIL/BLOCKED criteria, evidence contract, Windows matrix and separate release gates.

It is therefore not safe to treat PR #64 as if it already contained every cleanup lifecycle evidence rule proposed later in PR #69. Conversely, PR #69 cannot silently weaken or override PR #64's HPR-02 race and release constraints.

### 2.2 PR #69 status and structure

The PR #69 Cleanup Lifecycle Adversarial Validation v0.1 document explicitly states:
- its branch is independent and is not stacked on PR #64 or PR #67;
- its scope is documentation-only qualification contract and synthetic test design;
- it does not authorize production cleanup, real fixture mutation, T1 or production qualification;
- its rules require reconciliation with PR #64 and PR #67 before validator implementation; and
- it remains NOT YET QUALIFIED, with HPR-02 FAIL / BLOCKED.

PR #69 contains two different kinds of material which must not be conflated:

1. **CLI-INV-01..10:** proposed cross-record lifecycle invariants, including decision cardinality, refusal/action conflict, scope, preservation evidence, flush/finalization ordering, identity binding and fail-closed handling.
2. **CLAV-01..25:** synthetic adversarial test vectors and expected dispositions intended to test lifecycle semantics.

The invariant identifiers and test-vector identifiers originate in PR #69. Their existence does not by itself make them normative requirements of PR #64.

### 2.3 PR #67 implementation is not an authority source

PR #67 supplies schemas, validators and synthetic tests. Its implementation may demonstrate or expose a semantic gap, but it cannot independently establish the normative requirement that the implementation is supposed to satisfy.

A future crosswalk must distinguish:
- approved normative clause;
- schema/field representation;
- validator enforcement;
- positive/negative/incomplete-evidence test;
- observed implementation status.

A PR #67 field, enum or passing synthetic test must not be treated as an approved requirement solely because it exists in code.

### 2.4 Existing decision and analysis documents

- PR #76 is the owner decision register; its ODR items remain OPEN unless a specific linked decision is recorded as accepted.
- PR #139 reconciles PR #64, #67 and #69; it is an analysis document, not itself a normative amendment.
- PR #140 is an owner decision package; its recommendations are not decisions.
- PR #141 analyzes O3D-01; its Option C recommendation was separately accepted by the owner and recorded through PR #142. That acceptance does not select an O3D-02 authority model.
- PR #142 records O3D-01 only. It does not approve PR #69, CLI-INV, CLAV, a normative supplement or implementation.

## 3. Clause/test distinction

The following separation is required under any option that eventually adopts lifecycle requirements:

| Material | Intended role | Must it be normative? |
|---|---|---|
| Approved lifecycle invariant (derived from CLI-INV) | Defines mandatory behavior and FAIL/BLOCKED conditions | Yes, if adopted |
| CLAV adversarial vector | Demonstrates one way to test an invariant | No; test catalogue / acceptance mapping |
| PR #67 schema field | Represents a requirement in machine-readable form | No; implementation artifact subordinate to the approved contract |
| PR #67 validator rule | Enforces a requirement | No; implementation evidence subordinate to contract |
| CI result | Shows a defined check ran and its result | No; evidence of tested scope only |
| PR #139/#140/#141 analysis | Explains gaps, options and dependencies | No; decision-support material |

A CLAV test may become a required acceptance test through an explicit approved test matrix, but the test ID itself is not the normative clause. Conversely, a normative invariant may require more than one test vector, including missing-evidence and contradictory-evidence cases.

## 4. Options and trade-offs

### Option A — Amend PR #64 v0.1 by reviewed amendment

**Advantages**
- One consolidated contract location for HPR-02 and lifecycle evidence rules.
- Fewer normative documents and a simpler apparent authority graph.
- Direct traceability from the amended contract to implementation and acceptance tests.

**Risks**
- PR #64 currently defines a focused HPR-02 race/probe boundary; adding a broader lifecycle evidence contract may materially expand its scope.
- A change described as an amendment to v0.1 needs an explicit revision/version policy. It must not silently mutate the meaning of the existing v0.1 baseline.
- The amendment may require coordinated edits across multiple PR #64 documents, not just insertion of CLI-INV identifiers.
- Historical evidence and prior decisions must not be retroactively reinterpreted.

**Minimum safeguards**
1. Publish a clause-level redline against the exact PR #64 head.
2. Identify which PR #64 document owns each accepted clause.
3. Record a version/revision and compatibility policy before modifying source documents.
4. Preserve the original v0.1 text and historical evidence semantics.
5. Keep CLAV as a test catalogue, not as a second normative layer.

### Option B — Separate supplemental normative contract

**Advantages**
- Preserves PR #64's focused HPR-02 contract boundary and history.
- Gives cleanup lifecycle evidence semantics a dedicated, versioned home.
- Allows PR #69 to remain traceable as proposal/rationale without making its independent branch itself authoritative.
- Supports a narrow scope and explicit compatibility mapping.

**Risks**
- Creates a multi-document normative authority graph.
- Without a precise precedence rule, readers may not know which contract controls a conflict.
- Supplement version drift or mismatched PR #64 baselines could produce ambiguous evidence interpretation.
- A supplement could accidentally duplicate or contradict existing requirements.

**Minimum safeguards**
1. Assign a stable document ID, version, status and owner.
2. Declare the exact PR #64 contract/source versions it supplements.
3. Define its scope narrowly as cleanup lifecycle evidence semantics; do not replace HPR-02 race/probe or release-gate requirements.
4. Include a clause-level source traceability table from PR #69 CLI-INV proposals to the approved supplement clauses.
5. Keep CLAV-01..25 as a separate test catalogue mapped to approved clauses.
6. Include an explicit conflict/omission/version-mismatch rule.
7. Require owner approval of the supplement before any implementation treats its clauses as normative.

### Option C — Keep PR #69 non-normative

**Advantages**
- Safest immediate choice if the semantic additions are not yet ready for normative adoption.
- Avoids premature authority and versioning decisions.
- Leaves PR #64 unchanged and avoids an expanding contract graph.

**Risks**
- The CLI-INV/CLAV material cannot be cited as mandatory acceptance criteria.
- Implementation must remain blocked wherever the required lifecycle behavior has no other approved normative source.
- Teams may incorrectly treat the strong MUST language in PR #69 as binding unless the non-normative status is prominently maintained.

**Minimum safeguards**
1. Mark PR #69 as proposal/test design only in all relevant crosswalks.
2. Do not implement a PR #69-only invariant as a mandatory PASS criterion.
3. Keep unresolved lifecycle behavior BLOCKED where it affects qualification.
4. Create a separate owner-approved normative source before relying on the proposed rules.

## 5. Proposed authority and precedence model if Option B is selected

This section is a **non-binding design proposal**, not an adopted rule.

### 5.1 Document roles

1. **PR #64 contract set:** remains authoritative for its declared HPR-02 focused race, production probe boundary, evidence required for that focused test, and broader HPR-02 release gates, subject to its own approval/freeze process.
2. **New lifecycle supplement:** would be authoritative only for the cleanup lifecycle evidence semantics explicitly listed in its scope, such as decision records, operation/fixture linkage, preservation evidence, flush/finalization closure and related result classification.
3. **PR #69:** remains source proposal and adversarial rationale. It is not the normative instrument.
4. **CLAV catalogue:** remains a test-design/acceptance catalogue mapped to supplement clauses.
5. **PR #67:** remains an implementation/schema/validator layer. It must conform to approved normative sources and cannot override them.
6. **PR #76 and O3D decision packages:** remain governance/decision-support records, not runtime requirements.

### 5.2 Precedence rules

If Option B is selected, the proposed rules are:

- **Scope-specific authority:** PR #64 controls HPR-02 race/probe mechanics and release gates. The approved lifecycle supplement controls only the lifecycle evidence topics explicitly assigned to it.
- **Additive, not substitutive:** the supplement adds lifecycle evidence requirements; it does not relax a PR #64 safety invariant or convert a focused HPR-02 PASS into release authorization.
- **No silent override:** any direct conflict with an explicit PR #64 requirement must be entered in a conflict register and resolved by an owner-approved amendment to the affected source(s). Until resolved, the affected qualification claim is BLOCKED.
- **No inferred requirements:** an item appearing only in PR #69, PR #67, a test name or a CI result is not normative until mapped to an approved clause.
- **Version mismatch:** a run whose declared contract/supplement versions do not match the approved compatibility matrix is BLOCKED; validators must not guess or silently upgrade the interpretation.
- **Historical immutability:** new clauses apply prospectively to runs that declare the approved version. They do not rewrite prior run results or evidence.

### 5.3 Required precedence/conflict register fields

At minimum:
- conflict ID;
- exact source document/version and clause on each side;
- conflict type (direct contradiction, omission, scope overlap, version mismatch, ambiguous term);
- affected test tier and evidence claim;
- interim disposition (normally BLOCKED where the conflict affects PASS);
- owner decision and rationale;
- amendment/supplement revision that resolves it;
- compatibility and historical-evidence impact.

## 6. Source-to-authority traceability required before adoption

The following is a preliminary source map, not an approved clause mapping:

| PR #69 source | Subject | Required treatment before adoption |
|---|---|---|
| CLI-INV-01 | One effective authorized/refused decision | Define decision identity, cardinality and effective-decision semantics |
| CLI-INV-02 | Refusal followed by attributed action | Define action attribution and FAIL proof |
| CLI-INV-03 | Authorized action within exact scope | Link to approved scope model and ODR-05 |
| CLI-INV-04 | Required fixture before/after evidence | Link to preservation obligations and ODR-01 |
| CLI-INV-05 | Preservation provenance and digest | Define provenance authority; digest alone is insufficient |
| CLI-INV-06 | Flush before finalization | Link to ODR-02 durability tier and ODR-07 terminality |
| CLI-INV-07 | Complete evidence set at finalization | Define inventory completeness and acyclic closure |
| CLI-INV-08 | No dispositive lifecycle mutation after finalization | Resolve ODR-07 |
| CLI-INV-09 | Run identity and causal references | Define cross-record identity and sequence semantics |
| CLI-INV-10 | Unknown/omitted safety-critical values fail closed | Define per-field missing/unknown versus contradiction outcomes |
| CLAV-01..25 | Adversarial synthetic vectors | Map each vector to one or more approved clauses and expected disposition; retain as tests, not normative prose |

This map must be expanded to exact clause IDs, data fields, schema locations and test IDs in the normative supplement or amendment. A test vector must not be mapped to a requirement that has not been approved.

## 7. Versioning and compatibility proposal

If Option B is selected, the following controls are recommended for the draft supplement:

1. Give it a stable identifier such as HPR02-CLEANUP-LIFECYCLE-SUPPLEMENT, with an explicit initial version (proposed 0.1.0, subject to owner approval).
2. Pin the exact PR #64 contract-set baseline and its relevant source document versions.
3. Pin the PR #69 source revision used for traceability; do not treat the PR #69 branch as a live normative dependency.
4. Define whether a future PR #64 revision requires a compatibility review or a new supplement revision.
5. Require every evidence run to declare the exact contract and supplement versions it claims to satisfy.
6. Prohibit silent reinterpretation of existing v0.1 evidence; any migration or historical re-evaluation requires a separate explicit decision.
7. Treat incompatible or unknown version combinations as BLOCKED.

The supplement version and its final normative wording must be reviewed and accepted separately. Selecting Option B would authorize preparation of that controlled normative draft; it would not automatically approve every CLI-INV clause or CLAV expected result.

## 8. Evidence required before O3D-02 can be closed

Before recording an O3D-02 selection as accepted, the decision record should include:
1. Selected option and rationale.
2. Exact source revisions reviewed.
3. Clause/test distinction.
4. Explicit authority and precedence model, including conflict handling.
5. Versioning and historical compatibility policy.
6. Scope boundary and non-authorization statement.
7. Acknowledgement that O3D-01 Option C is accepted, while ODR-03 and ODR-06 remain OPEN.
8. Required next artifact and review/approval gate.

## 9. Non-binding recommendation

**Recommended for owner consideration: Option B — a separate supplemental normative contract**, with the strict safeguards in Sections 5–7.

Reasoning:
- PR #64 is a focused HPR-02 race/probe contract and explicitly preserves its source requirements; it should not be expanded by implication.
- PR #69 introduces a broader cleanup lifecycle evidence model and was deliberately authored on an independent branch.
- A narrow supplement preserves PR #64's role while providing an explicit normative home for approved lifecycle semantics.
- Separating normative clauses from CLAV test vectors avoids turning test identifiers into accidental requirements.
- A precise scope-specific precedence rule and conflict-to-BLOCKED behavior can control the complexity of a multi-document authority graph.

**Important:** this recommendation is not owner approval. Option C remains the safe interim status until the owner selects an option and the resulting normative source is reviewed and approved.

## 10. Owner decision request

Please select exactly one:

- **A — Amend PR #64 v0.1 by reviewed amendment.**
- **B — Approve a separate supplemental normative contract**, using the scope-specific precedence and version controls proposed above.
- **C — Keep PR #69 non-normative**; no CLI-INV/CLAV-only implementation or mandatory acceptance criteria.

If B is selected, the next deliverable will be a clause-level normative supplement draft and a PR #64/PR #69 conflict-and-compatibility crosswalk. It will remain a draft until separately reviewed and approved.

## 11. Decision boundaries and current disposition

- O3D-02: **OPEN — OWNER DECISION REQUIRED**.
- O3D-01: **ACCEPTED — Option C**, recorded separately; not reopened here.
- O3D-03..07: OPEN.
- Umbrella ODR-03: OPEN.
- ODR-01..09: remain OPEN except for separately recorded linked subdecisions; ODR-03 and ODR-06 remain OPEN.
- PR #64 source documents: unchanged by this package.
- PR #69: remains proposal/test-design source; no normative adoption is implied.
- PR #67 schema/validator/tests: unchanged.
- No tests run; no schema, validator, runtime, workflow, filesystem, fixture, cleanup, T1/T2/T3/T4 or qualification operation performed.
- No merge or gate transition is authorized.
- HPR-02 remains **FAIL / BLOCKED**; Phase A **NOT APPROVED**; Phase B **NOT AUTHORIZED**; Runs #2–#5 remain preserved.

**Conclusion:** this package makes the O3D-02 authority choice explicit and supplies a controlled path for each option. It does not make PR #69 normative and does not authorize implementation.
