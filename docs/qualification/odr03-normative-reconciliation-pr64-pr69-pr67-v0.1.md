# ODR-03 Normative Reconciliation — PR #64 vs PR #69 vs PR #67 v0.1

**Status: READ-ONLY SOURCE RECONCILIATION / NON-NORMATIVE / NOT OWNER-APPROVED**

## 1. Purpose and scope

This document reconciles the authority and requirements of:

- **PR #64** — HPR-02 Independent Qualification Contract and its linked FOQ-6 qualification evidence, lifecycle, harness, rollback, data-safety and trust documents;
- **PR #69** — Cleanup Lifecycle Adversarial Validation (CLAV-01..25 and CLI-INV-01..10);
- **PR #67** — executable HPR-02 v0.1 schema, schema/checksum validators, in-memory cross-record validator and synthetic tests.

It answers three separate questions:

1. Which requirements are actually stated in the PR #64 design/normative source set?
2. Which requirements are additions or clarifications proposed by PR #69?
3. Which of those requirements are represented and enforced by PR #67?

This is a static document/source review. It does not amend PR #64, adopt PR #69, select ODR-03 option A/B/C, authorize code/test changes, run tests, create/mutate filesystem fixtures, perform cleanup, or qualify HPR-02.

## 2. Source identity and authority

| Source | Exact path / branch | Role and authority |
|---|---|---|
| PR #64 | `docs/HPR02_INDEPENDENT_QUALIFICATION_CONTRACT_V0.1.md`, branch `test/hpr02-independent-qualification-contract-v0.1`, blob `ba116c3d0ba8434a98e8bbafb1fdbf41397de0f7` | HPR-02 focused production-path qualification contract. Its status says contract-freeze candidate and no probe/production authorization. |
| PR #64 | `docs/FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md`, same branch, blob `7de1c293125001f684e19b932fa06339d8169df0` | Normative design requirements for future evidence records; explicitly not machine-enforced until implemented and independently tested. |
| PR #64 | `docs/FOQ6_INSTALL_UPGRADE_UNINSTALL_DATA_SAFETY_CONTRACT_V0.1.md`, same branch, blob `d96ef8766cbb492e501d0a628b6672615b21f4ce` | Owner-level safety requirement for ownership, preservation, deletion and consent. |
| PR #64 | `docs/FOQ6_UPDATE_LIFECYCLE_QUALIFICATION_PLAN_V0.1.md`, same branch, blob `292ead8374b54ad3af8b17f0f515af49d9d921df` | Documentation-only qualification plan; synthetic/disposable fixtures and lifecycle scenarios. |
| PR #64 | `docs/FOQ6_UPDATE_QUALIFICATION_HARNESS_DESIGN_V0.1.md`, same branch, blob `e80e3e9eea8b957cba44b5ef3687d87732edd205` | Harness design requirements: evidence-before-cleanup, ownership verification, cleanup gate and fail-closed classification. |
| PR #64 | `docs/FOQ6_UPDATE_ROLLBACK_LIFECYCLE_CONTRACT_V0.1.md`, same branch, blob `60a7311a51ca8709068f6744f73511a1bf7340b5` | Transactional update/rollback states and conservative cleanup requirements. |
| PR #69 | `docs/qualification/cleanup-lifecycle-adversarial-validation-v0.1.md`, branch `test/cleanup-lifecycle-adversarial-validation-v0.1`, blob `c2954a7bab5d14c6961a63ac41f730fc82296d3a` | Independent, documentation-only proposed cleanup lifecycle contract, invariants and synthetic adversarial test catalogue. Explicitly says it is not implementation and must be reconciled with PR #64 before implementation. |
| PR #67 | `tools/hpr02_cross_record_validator.py`, branch `test/hpr02-schema-implementation-v0.1-clean`, blob `af71b0da0772ccdde1c71ed9c778030e7240c5f6` | Executable pure in-memory cross-record validator. |
| PR #67 | `tests/hpr02_cross_record_validator_test.py`, same branch, blob `c43b3c9cba9ba0868f6a63c5b89c1a696fa1d8e1` | 21 cross-record unit tests. |
| PR #67 | `docs/HPR02_SCHEMA_V0.1_IMPLEMENTATION_GAP_ASSESSMENT.md`, same branch, blob `5b8b049bb5b1eb308267aa9fac6de71db027a6d9` | Existing implementation-vs-PR64 crosswalk, XW-01..12 and scope limits. |

**Authority rule:** PR #69's own status and exit criteria make it a proposal requiring reconciliation and explicit authorization. Its CLI-INV and CLAV IDs are authoritative identifiers *within PR #69*, but they are not automatically normative PR #64 clauses. PR #67 implementation behavior cannot silently amend either contract.

## 3. PR #64 requirements relevant to cleanup and preservation

### 3.1 Directly stated preservation and cleanup requirements

The strongest direct owner requirement is in the PR #64 data-safety contract:

- User data, databases, configuration, exports, backups, evidence and unrelated host state MUST NOT be damaged, deleted, corrupted, overwritten or adversely altered.
- When ownership, scope or safety is uncertain, the operation MUST stop, preserve state and report a reason; it must not guess or broaden cleanup scope.
- Mutable application state and evidence are preserved by default; ambiguous ownership is NOT FOQ-6-OWNED.
- Uninstaller may remove only positively owned resources at the exact expected path/identity, not needed for data/recovery/audit.
- Optional data deletion requires distinct explicit confirmation; refusal must not be bypassed by an equivalent hidden action.
- Junction/reparse cleanup must not follow/delete outside verified owned scope; changed-after-scan identity requires revalidation and refusal if unsafe.

These are direct requirements for product installer/updater/uninstaller behavior. They establish a preservation/ownership/consent obligation, but do not define the complete HPR-02 Action Observation record, event correlation algorithm, observer completeness proof or finalization receipt.

### 3.2 Evidence schema requirements

PR #64's Qualification Evidence Schema Specification states:

- All records in a run share run identity; test IDs resolve to immutable plan snapshots; source/harness/plan/subject/tier/profile are consistent.
- Event sequence numbers are strictly increasing and unique; timestamp alone is not an ordering primitive.
- Missing evidence is not an empty successful result; invalid records cannot establish PASS.
- Event types include `cleanup_authorized`, `cleanup_refused`, `fixture_preserved`, `evidence_flush_completed`, and `run_finalized`.
- Event details are to be restricted to the declared event-type schema.
- Sentinel manifests record fixture identity, before/after phase, root identity, enumerated object identities, paths, lengths, digests, mutation policy and capture completeness.
- A checksum proves byte identity, not authenticity, completeness, origin or durable storage.
- Only all required tests PASS with valid complete evidence can make the suite PASS.

**Important boundary:** the PR #64 schema specification names the lifecycle event types and general evidence properties, but does not itself spell out the CLI-INV-01..10 decision/action/finalization semantics or a dedicated Action Observation schema.

### 3.3 HPR-02 focused production-path contract

The HPR-02 contract focuses on a deterministic parent-directory replacement race. It requires the complete fixture to be preserved on unexpected state/timeout/exception/FAIL, an external sentinel unchanged for PASS, no ordinary path-based fallback, handles/processes accounted for, and cleanup that never follows the junction into the external target. It requires structured evidence and explicit FAIL/BLOCKED classifications.

It explicitly says this focused HPR-02 case does not by itself certify updater journal operations, trusted-anchor provenance, or storage durability. Therefore it cannot be stretched into a complete cleanup lifecycle contract.

### 3.4 Harness and lifecycle design

The PR #64 harness design adds the architectural rule **evidence before cleanup**: evidence must be flushed and validated before fixture teardown is considered; the cleanup gate requires a fresh ownership check; otherwise the fixture remains intact. The lifecycle plan requires optional data removal to be tested separately with a distinct explicit consent event and exact manifest. The rollback contract requires explicit auditable lifecycle states and cleanup that never removes user data, recovery material or evidence.

These are strong design requirements, but the PR #64 documents remain design/plan material and explicitly do not authorize production implementation or destructive qualification.

## 4. PR #69 additions and refinements

PR #69 adds a much more explicit cross-record model:

1. One immutable run identity and fixture/decision/operation identity for applicable events.
2. Exactly one effective authorization/refusal per decision ID; both is FAIL, neither is BLOCKED when required.
3. Refusal cannot be followed by an action attributed to that decision.
4. Authorization is limited to exact declared target set, operation, reason and policy version.
5. Preservation requires baseline and after-operation evidence, length/digest equality, object identity/inventory checks, capture provenance and decision/operation references.
6. Flush completion requires complete evidence set/manifest, artifact identities/lengths/digests, flush/sync result, read-back, checksum verification and writer/platform context.
7. Finalization is terminal and references resolved decisions, preservation evidence, completed flush/manifest verification, final result, evidence bundle and prior event-chain boundary.
8. Finalization needs acyclic durable closure (e.g. pre-finalization manifest plus separate finalization receipt).
9. CLI-INV-01..10 encode decision cardinality, refusal/action, scope, fixture evidence, provenance, flush ordering, finalization inventory, post-finalization mutation, identity references and fail-closed unknown values.
10. CLAV-01..25 supply synthetic adversarial examples.

PR #69 expressly labels itself documentation-only, says it is not proof PR #67 enforces the rules, and requires reconciliation with PR #64 plus explicit authorization for a separate synthetic-only implementation/test PR.

## 5. Normative reconciliation matrix

Status key:
- **PR64 EXPLICIT** — requirement is directly present in a PR #64 source.
- **PR64 PARTIAL / GENERAL** — PR #64 has a related principle or field, but not the complete CLAV semantic.
- **PR69 ADDITION** — detailed invariant is introduced by PR #69 and is not stated with equivalent specificity in PR #64.
- **PR67 ENFORCED / PARTIAL / GAP** — actual executable behavior observed in PR #67; not a statement of normative authority.

| CLI-INV | PR #69 requirement | PR #64 source reconciliation | PR #67 implementation state | Classification |
|---|---|---|---|---|
| 01 | Exactly one effective authorized/refused decision per decision ID; both FAIL, neither BLOCKED if required | PR64 schema names both event types; data-safety contract requires scoped consent/refusal and no bypass. No explicit per-decision cardinality or decision-ID semantics found. | Event schema has cleanup labels and limited required fields; cross-record validator does not pair decisions or enforce cardinality. | PR64 PARTIAL / PR69 ADDITION / PR67 GAP |
| 02 | Refused decision has no attributed cleanup action | PR64 data-safety contract explicitly says refusal must not be bypassed or followed by equivalent hidden action. It does not define machine-readable attribution to one decision ID. | No typed action observation or decision/action join. | PR64 EXPLICIT principle / PR69 adds machine-checkable binding / PR67 GAP |
| 03 | Authorized action is within exact declared scope | PR64 data-safety contract requires exact ownership/path/identity verification and no broadening; evidence schema requires typed allow-listed operations targeting previously verified fixture objects. | Operation enum exists in Test Case, but operation parameters are unconstrained; no action target/decision scope comparison. | PR64 EXPLICIT principle / PR67 PARTIAL |
| 04 | Every required fixture has valid before/after evidence | PR64 schema defines before/after sentinel captures, object inventory, identity, length/digest and capture completeness; missing evidence cannot equal empty success. | Sentinel pair, fixture declaration and immutable-field checks exist; no link to every cleanup decision/action or CLAV fixture requirement. | PR64 EXPLICIT / PR67 PARTIAL |
| 05 | Preservation claim has provenance and digest verification | PR64 requires sentinel captures and says checksum alone does not prove authenticity/completeness/origin/durability. | Sentinel capture fields and digest comparison exist; independent capture provenance and observer completeness are not established. | PR64 EXPLICIT principle / PR67 PARTIAL |
| 06 | Flush and manifest verification complete before finalization | PR64 event enum includes flush/finalized and event order is strict; harness says evidence before cleanup. No explicit cross-event prerequisite/order invariant found in schema specification. | Validator does not require flush completion or enforce flush-before-finalize. | PR64 PARTIAL / PR69 ADDITION / PR67 GAP |
| 07 | Finalization references complete internally consistent evidence set | PR64 says result invalid until referenced evidence exists/validates and all required evidence complete. It does not define the PR69 finalization receipt/complete inventory binding. | Validator checks references and at least one finalization event; no finalization-to-complete-inventory binding. | PR64 PARTIAL / PR67 PARTIAL |
| 08 | No dispositive lifecycle mutation follows finalization | PR64 says append-only event order and run finalization event, but no explicit terminal-event semantics/post-finalization rejection located in the schema specification. | Validator checks existence of finalization, not exactly one terminal event or post-finalization dispositive event rejection. | PR64 PARTIAL / PR69 ADDITION / PR67 GAP |
| 09 | All records share run identity and valid causal references | PR64 common validation explicitly requires same run_id, references resolve within run, unique increasing event sequence. | Run identity, references, event IDs/sequences/order are checked in memory. | PR64 EXPLICIT / PR67 PARTIAL-to-PRESENT for modeled references; decision/action causal references absent |
| 10 | Unknown/omitted/malformed safety-critical values never default to PASS | PR64 rejects unknown fields by default, missing evidence is not empty success, invalid record cannot establish PASS. | JSON Schema enum rejects unknown event_type; validator downgrades incomplete modeled evidence. No action-vocabulary unknown policy exists. | PR64 EXPLICIT general fail-closed / PR67 PARTIAL |

## 6. CLAV-to-PR64/PR67 reconciliation summary

| CLAV group | PR64 normative/design basis | What PR69 makes more precise | PR67 observed state |
|---|---|---|---|
| CLAV-01..06: decision/action/scope | Consent/refusal, ownership and typed allow-listed operations | Decision cardinality, decision/action attribution and exact action scope | No decision/action binding; scope only indirectly modeled in fixture and operation fields |
| CLAV-07..11: preservation evidence | Sentinel before/after, fixture/object identity, same-run evidence and missing-evidence rules | Every required fixture tied to decision/operation with provenance | Sentinel pair and some identity checks; no cleanup decision join or independent provenance proof |
| CLAV-12..14: flush/checksum ordering | Event type names, evidence checksums, append-only order; harness evidence-before-cleanup | Flush/sync, read-back, manifest verification and strict ordering before finalization | Checksum bytes can be checked separately; no flush lifecycle ordering |
| CLAV-15..18: finalization | Final Result validity and event sequence | Terminal event, complete inventory binding, exactly one finalization and durable receipt | Presence of run_finalized only; no terminality or durable receipt |
| CLAV-19..22: enum/PASS/fixture completeness | Closed enums, invalid evidence cannot PASS, test/fixture identity | Unknown safety-critical values, no truthiness coercion, explicit required fixture set | Event enum and general PASS downgrade exist; no complete cleanup-obligation/action inventory |
| CLAV-23..25: protected fixture, refusal, durable closure | Preservation and evidence durability limits | Explicit temporary-vs-protected target separation, refusal not proof, acyclic finalization receipt | Sentinel comparison partial; no decision binding or durable finalization receipt |

## 7. Important contract boundaries and unresolved questions

### 7.1 Applicability of CLAV to T0/T1 and production

PR #69 says its tests are synthetic/in-memory and does not authorize T1 or production. PR #64 separately distinguishes evidence tiers and states that a T0/T1 result cannot be represented as higher-tier evidence. Before making cleanup decision records mandatory in every bundle, the owner must decide whether the requirement applies to:
- schema-only T0 runs with no cleanup-capable operation;
- synthetic in-memory lifecycle tests that model cleanup decisions;
- T1 isolated-process tests with synthetic fixtures;
- later filesystem/VM or production qualification.

A schema-only run with no cleanup obligation should not be forced to invent an authorization/refusal event. Conversely, if the test plan declares a cleanup disposition required, absence must not be treated as proof of no action. The plan needs an explicit, immutable applicability/obligation declaration and a verifiable complete-empty state where appropriate.

### 7.2 PR #67 `test_requirement` is already defined by PR #64 §5.1

PR #64 §5.1 explicitly defines Test Case `test_requirement` as a required field with the case-sensitive values `required` and `optional`, no implicit default, and test-level aggregation semantics for Final Result counts and suite outcomes. PR #67's field is therefore not a contract extension and does not require a new owner option to adopt the field into the current normative Draft.

The remaining task is a conformance review: verify that PR #67's schema and cross-record validator implement §5.1 exactly, including recomputed required/optional counts, required-test outcome aggregation, and the zero-required-test restriction. PR #64 remains OPEN/DRAFT; this correction does not declare the whole contract frozen, approved, or merged. This issue is separate from CLI-INV-01..10 and ODR-03 action-observation architecture.

### 7.3 PR #69's CLI-INV namespace correction

CLI-INV-01..10 are explicitly present in PR #69 section 3. They are valid source identifiers for the proposed cleanup lifecycle contract. They are **not** absent or invented IDs. The earlier PR #138 wording that the source search did not establish this namespace was incorrect and has been corrected in the PR #138 branch. Their status remains proposed, not PR #64 normative.

### 7.4 ODR-03 remains broader than CLAV

CLAV covers cleanup decision, fixture preservation, evidence closure and finalization. It does not by itself define:
- the complete versioned action vocabulary across all protected operation classes;
- an independently complete operation/obligation inventory;
- observer/channel identity and per-action-class coverage;
- loss, overflow, blind spots and observer-health evidence;
- independent journal reconciliation.

Those remain ODR-03 vocabulary, discovery and observation questions. PR #69 cannot be treated as a complete ODR-03 resolution.

## 8. Owner decisions required before implementation

No owner decision is required merely to complete this source reconciliation. Before a synthetic validator implementation proposal is accepted, the following decisions must be made explicitly:

1. **Applicability:** which run tiers/profiles and cleanup-capable obligations require a cleanup decision record; how no-cleanup/complete-empty is declared.
2. **Normative status:** whether to adopt CLI-INV-01..10 into PR #64 or maintain them as a separate approved supplemental contract with explicit precedence/version.
3. **Decision model:** decision identity, authorization/refusal cardinality, re-authorization/supersession semantics and operation attribution.
4. **Preservation model:** required fixture inventory authority, capture provenance, object identity, and treatment of unsupported metadata.
5. **Evidence closure:** flush/read-back/durability level required at each tier and the acyclic finalization receipt model.
6. **ODR-03 architecture:** action vocabulary, discovery/inventory authority, observer/independent-journal option and completeness proof.
7. **PR #67 conformance review:** verify its `test_requirement` schema and aggregation behavior against PR #64 §5.1; this is a technical crosswalk, not a separate owner decision. Event-details schema closure remains a distinct implementation gap.

These are owner decisions; this audit does not select answers.

## 9. Recommended next sequence

1. Review this reconciliation and resolve applicability/normative-precedence questions.
2. Create a small owner-decision register update that records only approved choices; do not rewrite PR #64 until approval.
3. Produce a field-level mapping from approved decision/event semantics to the six PR #67 records and any justified new record type.
4. Prepare a synthetic-only schema/validator/test proposal with explicit expected diagnostics and FAIL/BLOCKED precedence.
5. Obtain independent review and explicit authorization before opening an implementation/test PR.
6. Keep all filesystem, fixture, cleanup, updater and production work separately gated.

## 10. Governance and disposition

- PR #64 source set: unchanged.
- PR #69 CLAV/CLI-INV: proposal; not adopted by this reconciliation.
- PR #67 schema/T0 validator: existing bounded implementation; not upgraded by this document.
- ODR-03: OPEN; no option A/B/C selected.
- HPR-02: FAIL / BLOCKED.
- Phase A: NOT APPROVED.
- Phase B: NOT AUTHORIZED.
- No tests run; no filesystem/fixture/cleanup operations; Runs #2–#5 remain preserved.

**Conclusion:** PR #64 already establishes substantial preservation, ownership, consent, sentinel, evidence-integrity and fail-closed principles. PR #69 adds the missing explicit cross-record decision/action, flush/finalization and receipt semantics. PR #67 implements some adjacent schema and sentinel/evidence checks but does not enforce those added lifecycle invariants. The right next step is owner-level applicability and precedence decisions followed by a synthetic-only implementation proposal—not production cleanup or observer implementation.
