# HPR-02 v0.2 ODR-06 Zero Obligations and Zero Required Tests Analysis 0.1

- Status: **DESIGN / REVIEW ONLY — NOT NORMATIVE**
- Related PR: #77 (documentation-only)
- Owner decision: **ODR-06 OPEN**
- HPR-02 disposition: **FAIL / BLOCKED**
- Baseline inspected: `test/hpr02-schema-implementation-v0.1-clean`, including v0.1 Test Case, Run Manifest, Final Result schemas and cross-record validator.
- Execution: no tests, filesystem operations, fixture mutation, cleanup, migration, or qualification actions were performed.

## 1. Purpose

ODR-06 addresses a dangerous ambiguity: a run with zero required tests is not necessarily a run with zero cleanup obligations, and neither fact proves that the relevant inventory is complete.

The system must distinguish at least these independent dimensions:

1. **Test inventory:** which test cases belong to the run, and which are required or optional?
2. **Obligation inventory:** which cleanup/preservation-affecting obligations exist for the run?
3. **Inventory completeness:** what evidence establishes that each inventory is complete, including when it is empty?
4. **Lifecycle closure:** have all other required evidence, observation, durability, preservation and finalization conditions been satisfied?

A count of zero is a value. It is not evidence of completeness, authority, or absence.

This analysis proposes no owner choice and does not authorize v0.2 implementation. v0.1 and all historical artifacts remain unchanged.

## 2. Verified v0.1 baseline

### 2.1 Test Case schema

The v0.1 Test Case schema already requires `test_requirement` with values `required` or `optional`. It also requires `fixture_specification.fixture_ids`, which is an array with `minItems: 1` and unique string entries. The case includes `run_id`, `test_id`, and `plan_digest`.

Therefore:
- do not add a duplicate `test_requirement` field;
- do not infer that zero cleanup obligations follow from zero test cases;
- a Test Case fixture list is not a complete cleanup-obligation inventory;
- the schema's non-empty fixture list means a zero-fixture Test Case is not representable under this v0.1 schema, but this does not settle how v0.2 should represent a run with no test cases or no obligations.

### 2.2 Run Manifest schema

The v0.1 Run Manifest requires `fixture_ids` as an array with unique string entries, but no `minItems` constraint is present on that array. It also binds plan version/path/content digest and run identity.

This is a declared run-level fixture list. It does not state that the list is an independently verified complete inventory of cleanup obligations. An empty `fixture_ids` array is not equivalent to an approved, complete-empty cleanup-obligation inventory.

### 2.3 Final Result schema

The v0.1 Final Result requires non-negative integer `required_test_count` and `optional_test_count`, plus `test_results`. A schema conditional requires T0 / SCHEMA_ONLY when `required_test_count=0`.

That conditional is a tier/profile rule, not proof that the run has no obligations. The schema does not itself prove that all planned test cases were supplied, that the obligation inventory is complete, or that a zero count is justified.

### 2.4 Cross-record validator

The inspected v0.1 validator:
- derives required and optional case lists from the supplied Test Case records;
- checks that their combined count equals the supplied test-case count;
- compares the declared Final Result counts with those derived counts;
- compares Run Manifest `fixture_ids` with the fixture IDs accumulated from supplied Test Cases and rejects duplicates/mismatches.

These are useful consistency checks over the records supplied to the validator. They do not independently establish that the supplied Test Case collection is the complete plan-defined case inventory, or that the fixture list is a complete cleanup-obligation inventory. In particular, a set-equality check among supplied records cannot prove that an omitted source record never existed unless the validator also verifies an authoritative, complete inventory boundary.

**Important boundary:** this is source inspection, not test execution. No claim is made that any tests passed in this work.

## 3. Four states that must not be conflated

| State | Meaning | Can it justify skipping per-obligation processing? |
|---|---|---|
| A. No required tests | Complete test inventory contains zero cases marked required. | No. Cleanup obligations and other lifecycle gates remain independent. |
| B. No test cases | Complete test inventory contains zero cases total. | No. Only if the plan explicitly permits an empty test plan; all other run requirements remain. |
| C. No cleanup obligations | Complete obligation inventory contains zero obligations. | It may skip per-obligation decision/action transitions only; it does not skip evidence closure, observation model qualification, durability, integrity or finalization. |
| D. Obligation inventory absent/incomplete | The system cannot establish what obligations exist. | No. This is BLOCKED, not an empty inventory. |

A fifth useful state is **non-empty complete inventory with all obligations explicitly resolved**. It is fundamentally different from a zero-obligation inventory and must be validated obligation by obligation.

## 4. Candidate inventory model

The owner may choose the exact record shape. A candidate v0.2 inventory envelope could contain:

| Candidate field | Candidate purpose |
|---|---|
| `inventory_id` | Stable identity of this inventory snapshot. |
| `run_id` | Bind inventory to exactly one run. |
| `inventory_kind` | Distinguish `test_case`, `fixture`, and `cleanup_obligation` inventories; avoid overloading one count. |
| `inventory_version` | Version of the inventory contract. |
| `source_plan_ref` | Immutable plan identity and digest from which inventory was derived. |
| `status` | Explicit completeness state, e.g. `complete` or `incomplete`; missing is not complete. |
| `entries` | Complete enumerated entries; may be empty only when completeness is positively established. |
| `entry_count` | Optional redundant count, recomputed by validator rather than trusted. |
| `inventory_digest` | Digest over the exact versioned inventory envelope, subject to ODR-04/05. |
| `discovery_method` | How the entries were derived from the plan/source. |
| `provenance_ref` | Evidence that the discovery process covered the authoritative source boundary. |
| `no_entries_reason` | Optional explanation for a complete-empty inventory; not a substitute for provenance. |
| `approval_ref` | Optional policy/owner approval where empty inventories require explicit authorization. |

This is a candidate model, not approved schema. Do not add fields to v0.1.

### 4.1 Complete-empty declaration

A complete-empty inventory should require all of:
- explicit inventory record and kind;
- explicit completeness status;
- authoritative source plan identity/version/digest;
- documented discovery method and covered source boundary;
- exact empty entries array (not omitted or null);
- recomputed count equal to zero;
- valid inventory digest under the approved ODR-04/05 profile;
- same-run binding;
- policy approval where the operation class requires it.

The `no_entries_reason` field may aid audit but must never be the only basis for treating an inventory as complete.

### 4.2 Incomplete or missing inventory

Missing inventory, missing provenance, truncated enumeration, unknown discovery method, unresolved plan source, digest mismatch, or unsupported inventory version cannot be treated as zero. Candidate result is BLOCKED unless there is positive evidence of tampering or contradiction, in which case FAIL may apply.

## 5. Independent inventories and count reconciliation

Test cases, fixtures, and cleanup obligations are different entity types. Their counts must not be substituted for one another.

Candidate reconciliation:

- `required_test_count` = count of complete test-case inventory entries with `test_requirement=required`.
- `optional_test_count` = count of complete test-case inventory entries with `test_requirement=optional`.
- `fixture_count` = count of the complete fixture inventory, not a proxy for obligation count.
- `cleanup_obligation_count` = count of complete cleanup-obligation inventory entries.
- `resolved_obligation_count` = number of obligations whose decision/action/observation/proof lifecycle is complete under the accepted ODR policies.

Validation must verify:
1. Every count is recomputed from its own authoritative inventory.
2. Every entry ID is unique within its inventory and correctly bound to run/plan.
3. Cross-inventory references resolve and have compatible identities.
4. No obligation is silently omitted because it is not associated with a Test Case.
5. No test case is inferred from a cleanup obligation or vice versa.
6. Counts and digests are recomputed, not accepted as caller assertions.
7. The inventories cover the same frozen plan version; a plan change invalidates the prior inventory snapshot and requires a new authorized run/plan snapshot.

A run may have zero required tests but non-zero optional tests, fixtures, or cleanup obligations. It may also have zero cleanup obligations but non-zero tests. These combinations must be representable and tested independently if the owner approves them.

## 6. State-machine implications

A complete-empty cleanup-obligation inventory can justify only the absence of per-obligation decision/action transitions for that run. It cannot bypass:

- validation of the inventory source and completeness;
- ODR-03 action vocabulary and observer completeness;
- detection of an observed cleanup or preservation-affecting action that has no declared obligation;
- evidence integrity, closure and durability requirements;
- ODR-07 terminality/finalization requirements;
- any required tests, assertions, fault evidence or other run-level gates.

If an action is observed while the complete obligation inventory is empty, the system must not silently add an obligation after the fact. Candidate handling:
- proven unplanned/prohibited action => FAIL;
- action evidence exists but classification or observation is incomplete => BLOCKED;
- no action is observed but observer completeness is unproven => BLOCKED, not PASS.

This preserves the ODR-03 rule: absence of an event is not evidence that no action occurred.

## 7. Candidate result/classification table

| Condition | Candidate result | Rationale |
|---|---|---|
| Required-test count is zero, but test inventory completeness is unproven. | BLOCKED | Count cannot establish omitted-case absence. |
| Required-test count is zero; complete test inventory has optional cases. | Continue through applicable gates. | Zero required is not zero total. |
| Test inventory is complete and empty, and the plan/policy explicitly permits it. | Continue through applicable gates. | Empty test plan may be valid only if explicitly allowed. |
| Cleanup-obligation inventory is missing. | BLOCKED | Unknown is not empty. |
| Inventory exists but status is incomplete or provenance is missing. | BLOCKED | Cannot establish coverage. |
| Inventory claims complete-empty but entries/count/digest disagree. | FAIL for proven contradiction; otherwise BLOCKED if evidence is incomplete. | Integrity/completeness contradiction. |
| Complete-empty inventory is valid and no out-of-inventory action is observed, with observation completeness proven. | Skip only per-obligation transitions; continue all other gates. | Narrow consequence of proven emptiness. |
| Complete-empty inventory but a prohibited/unplanned action is proven. | FAIL | Observed action contradicts plan/scope. |
| Complete-empty inventory but observer coverage is incomplete. | BLOCKED | No-action conclusion is not justified. |
| Non-empty inventory has unresolved obligations. | BLOCKED | Lifecycle is not closed. |
| Required test exists but has no result or is NOT RUN. | BLOCKED / NOT RUN under the aggregate policy. | Required evidence is absent. |
| Zero required tests and all other required gates pass. | Eligible for PASS only if owner-approved policy permits zero-required-test runs. | Zero count alone never yields PASS. |

## 8. Candidate test matrix

The following are proposed synthetic cases, not verified exact HLV/MIG/CLAV mappings and not executed.

| ID | Scenario | Candidate expected result |
|---|---|---|
| O6-01 | Complete test inventory with required=0 and optional>0. | Counts reconcile; continue applicable gates. |
| O6-02 | Complete test inventory with zero total cases; plan explicitly permits empty. | Continue applicable gates; no automatic PASS. |
| O6-03 | Zero supplied Test Cases but authoritative plan inventory is non-empty. | FAIL for omission/tampering if proven. |
| O6-04 | Test inventory absent or incomplete. | BLOCKED. |
| O6-05 | Complete cleanup-obligation inventory with empty entries and valid provenance/digest. | Skip only per-obligation transitions; continue remaining gates. |
| O6-06 | Cleanup-obligation inventory absent, despite zero supplied obligations. | BLOCKED. |
| O6-07 | Inventory claims complete but source plan reference is missing or mismatched. | BLOCKED if source unavailable; FAIL if mismatch is proven. |
| O6-08 | Complete-empty inventory digest/count does not match entries. | FAIL for recomputation mismatch. |
| O6-09 | Non-empty obligation inventory with one unresolved obligation. | BLOCKED. |
| O6-10 | Empty obligation inventory but an unplanned cleanup action is observed. | FAIL. |
| O6-11 | Empty obligation inventory and no action event, but observer coverage is incomplete. | BLOCKED. |
| O6-12 | Zero required tests, but a separate lifecycle evidence requirement is missing. | BLOCKED. |
| O6-13 | Zero obligations with non-zero tests; verify inventories remain independent. | Continue applicable gates; no count substitution. |
| O6-14 | Non-zero obligations with zero required tests. | Obligations still require full lifecycle resolution. |
| O6-15 | Duplicate obligation IDs or duplicate inventory entries. | FAIL. |
| O6-16 | Inventory is derived from a stale plan digest after plan change. | FAIL if stale binding is proven; otherwise BLOCKED pending source. |
| O6-17 | An obligation is omitted because it is not linked to any Test Case. | FAIL if authoritative plan shows omission. |
| O6-18 | Inventory enumeration is truncated or discovery source coverage is partial. | BLOCKED. |

Before acceptance, map each scenario to exact catalogue case IDs and inspect the actual expected-result text. The existing matrix references HLV-01, HLV-24, HLV-26, HLV-27, HLV-30, MIG-03, MIG-12 and CLAV-04 as candidate pointers only. This analysis has not independently revalidated those cases.

## 9. Dependencies and unresolved owner choices

ODR-06 interacts with:
- **ODR-03:** authoritative action vocabulary and observation completeness; a complete-empty inventory cannot prove no action if observation is incomplete.
- **ODR-04/05:** inventory/scope digest serialization and domain rules; do not freeze digest preimages before canonicalization and scope decisions.
- **ODR-07:** evidence closure and terminality still apply when there are zero obligations.
- **ODR-08:** plan/inventory changes and any replacement decision must not retroactively rewrite a run.
- **ODR-09:** expected mutations are not preservation and must be represented independently.

Owner decisions still required:
1. Is an empty test inventory permitted for any run profile, or must every run have at least one test case?
2. Is a complete-empty cleanup-obligation inventory permitted for every operation class, or only explicitly approved classes?
3. What authoritative source and discovery process prove inventory completeness?
4. Must a complete-empty inventory receive a separate owner/policy approval?
5. What is the lifecycle response when a valid empty inventory conflicts with an observed action?
6. How are inventory snapshots invalidated by plan changes?
7. Which inventory kinds require independent provenance and which can be derived from a signed/hashed plan?
8. What exact aggregate classification applies when required_test_count=0 but other evidence gates are satisfied?

No default is being selected on the owner's behalf.

## 10. Disposition

- ODR-06: **OPEN**.
- v0.1 `test_requirement`: **EXISTS — DO NOT DUPLICATE**.
- v0.1 required/optional count reconciliation: **EXISTS FOR SUPPLIED CASES**.
- Complete test inventory proof: **NOT ESTABLISHED BY COUNT RECONCILIATION ALONE**.
- Complete cleanup-obligation inventory: **NOT PRESENT IN INSPECTED v0.1 RECORDS**.
- Complete-empty inventory semantics: **DESIGN ONLY**.
- Exact HLV/MIG/CLAV case mapping: **PENDING CATALOGUE REVALIDATION**.
- Test execution: **NOT RUN**.
- Schema / validator / runtime / workflow / migration / filesystem changes: **NOT AUTHORIZED**.
- HPR-02: **FAIL / BLOCKED**.
