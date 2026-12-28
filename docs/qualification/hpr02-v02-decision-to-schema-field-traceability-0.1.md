# HPR-02 v0.2 Decision-to-Schema Field Traceability Matrix 0.1

**Status:** Documentation-only field traceability proposal; not normative and not owner-approved.
**Parent review:** PR #77 — HPR-02 v0.2 Decision Impact Matrix.
**Baseline inspected:** PR #67 schema/validator branch `test/hpr02-schema-implementation-v0.1-clean`; owner decisions in PR #76; v0.2 normative draft in `docs/hpr02-v02-normative-contract-draft-0.1`.
**Disposition:** HPR-02 remains **FAIL / BLOCKED**.

## 1. Rules for interpreting this matrix

- **EXISTS-v0.1:** field is present in the inspected v0.1 schema. Presence does not prove lifecycle enforcement.
- **REUSE-v0.1:** an existing field can be reused as a reference or input, but does not carry the full v0.2 meaning.
- **PROPOSED-v0.2:** candidate field/record needed if the relevant ODR option is accepted. It is not present in v0.1 and must not be treated as implemented.
- **VALIDATOR-GAP:** v0.1 validator does not enforce the required cross-record relationship, even if individual records are schema-valid.
- Field names below are candidate names for design discussion. They are not a frozen schema or a migration instruction.

## 2. Existing v0.1 record inventory (verified)

| Record | Existing fields relevant to HPR-02 | What they establish | What they do not establish |
|---|---|---|---|
| Event | `run_id`, `event_id`, `sequence`, `occurred_at_utc`, `event_type`, `test_id`, `details`, `artifact_refs` | Run identity, ordered event envelope, event vocabulary, generic references | Decision identity, operation identity, exact scope, causal links, terminality |
| Event.details | `fixture_id`, `artifact_id`, `digest`, `reason_code`, `identity_token`, `from_state`, `to_state` | Minimal event-specific metadata; cleanup_authorized requires fixture_id; cleanup_refused requires reason_code; fixture_preserved requires fixture_id; evidence_flush_completed requires artifact_id | Proof ID, before/after capture IDs, decision ID, action observation, scope digest, durability tier/read-back receipt |
| Sentinel Manifest | `run_id`, `test_id`, `fixture_id`, `capture_phase`, `captured_at_utc`, `sequence`, `volume_identity`, `fixture_root_identity`, `objects`, `capture_complete`, `mutation_policy` | Before/after capture records, fixture/root identity, object inventory, byte length/digest, owner/mutation class | Direct event-to-proof reference, decision/action linkage, independent capture provenance receipt, expected post-state policy |
| Sentinel object | `object_id`, `relative_path`, `object_type`, `logical_role`, `owner_class`, `content_length`, `digest`, `mutation_policy` | Per-object identity and content evidence; distinguishes immutable, declared_mutable, observe_only | Typed authorized operation and exact expected after-state semantics |
| Test Case | `test_id`, `plan_digest`, `fixture_specification.fixture_ids`, `cleanup_policy`, `test_requirement` | Test/plan identity, declared fixtures, preserve policy, required/optional test designation | Complete cleanup-obligation inventory, operation list, authorization scope, explicit complete-empty declaration |
| Run Manifest | `run_id`, repository/harness identity, `plan`, `fixture_ids`, `evidence_policy` | Run, plan, harness and fixture context; canonicalization metadata currently pinned to RFC8785 / rfc8785 0.1.4 in v0.1 | v0.2 scope object and its domain-separated digest; cleanup obligation completeness |
| Checksum Manifest | `run_id`, `artifacts[].artifact_id`, `relative_path`, `byte_length`, `digest` | Artifact inventory and raw-byte SHA-256 integrity metadata | Flush/sync execution, read-back, crash model, power-loss durability |
| Final Result | `run_id`, `finalized_at_utc`, `required_test_count`, `optional_test_count`, `test_results`, summaries, `checksum_manifest_ref`, `cleanup_disposition`, `classification`, `reason_codes` | Aggregate result, summary assertions, manifest reference and declared cleanup disposition | Finalization receipt/manifest boundary, exact-one terminal event, fixture preservation proof linkage, durability tier proof |

## 3. ODR-to-field traceability

### ODR-01 — Preservation event versus proof

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Event | `event_type=fixture_preserved`, `run_id`, `test_id`, `sequence`, `details.fixture_id` | `details.preservation_proof_id` (PROPOSED-v0.2) | If owner selects event+proof, resolve exactly one proof in same run/test/fixture; event cannot prove preservation by itself. |
| Preservation Proof | No dedicated record | `proof_id`, `run_id`, `test_id`, `fixture_id`, `decision_id`, `before_capture_ref`, `after_capture_ref`, `comparison_result`, `provenance_ref` (PROPOSED-v0.2) | Both capture refs resolve to matching before/after Sentinel Manifests; fixture/run/test identity must match; length/digest/object checks pass. |
| Sentinel | `capture_phase`, `sequence`, `objects[].content_length`, `objects[].digest`, `capture_complete` | Reuse as proof inputs; optionally add capture provenance fields only if ODR/contract requires them | Missing capture/provenance => BLOCKED; mismatch or identity contradiction => FAIL. |

**Gap:** v0.1 has sentinel comparison structures, but no event-to-proof-to-decision chain.

### ODR-02 — Durability tiers

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Event | `event_type=evidence_flush_completed`, `details.artifact_id`, `artifact_refs` | `details.flush_receipt_id` (PROPOSED-v0.2) | Flush event must resolve to a receipt; event presence alone is not durability proof. |
| Flush Receipt | No dedicated record | `receipt_id`, `run_id`, `artifact_id`, `tier`, `failure_model`, `flush_operation`, `flush_result`, `readback_ref`, `readback_digest`, `readback_byte_length`, `platform_id`, `tool_version` (PROPOSED-v0.2) | Requested tier must be demonstrated by approved evidence; read-back mismatch => FAIL; unsupported/unproven tier => BLOCKED. |
| Checksum Manifest | `artifacts[].byte_length`, `artifacts[].digest` | Reuse as expected artifact identity, not as flush proof | Digest equality alone cannot satisfy host-crash or power-loss tier. |

**Gap:** checksum manifest proves declared artifact integrity metadata, not durability or flush completion semantics.

### ODR-03 — Action vocabulary and discovery

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Event | `cleanup_authorized`, `cleanup_refused`; minimal `details.fixture_id` or `details.reason_code` | Typed `action_observed` event or separate Action Observation record | Unknown action type, unbound action, action after refusal, or out-of-scope action => FAIL. |
| Decision | No dedicated decision record/identity | `decision_id`, `obligation_id`, `operation_id`, `decision`, `scope_ref`, `policy_version`, `actor_ref` (PROPOSED-v0.2) | Exactly one effective decision per obligation under ODR-08 policy. |
| Action Observation | No dedicated record | `action_id`, `run_id`, `obligation_id`, `decision_id`, `operation_id`, `action_type`, `scope_digest`, `observed_outcome`, `evidence_refs`, `observer_id`, `observation_sequence` (PROPOSED-v0.2) | Compare action to frozen plan and decision scope; independently establish observation completeness. |

**Gap:** absence of a cleanup event is not proof that no operation occurred. The authoritative observation source/completeness contract remains unresolved.

### ODR-04 — Canonical JSON and library

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Run Manifest / Final Result | `harness.canonicalization.algorithm=RFC8785`, `implementation=rfc8785`, `version=0.1.4` | Versioned canonicalization profile identity and dependency integrity reference if v0.2 requires a different runtime/package pin | Reject duplicate keys before canonicalization; validate approved vectors and independent implementation byte equality. |
| Digest objects | `algorithm=sha256`, `encoding=hex_lower`, `value`, `scope` | Optional `canonicalization_profile_id` and `domain` where v0.2 digest semantics require them | Digest recomputation must bind exact schema/profile/domain. |

**Gap / caution:** v0.1 already pins RFC8785 and a library version in Run Manifest and Final Result. ODR-04 is still OPEN for v0.2; do not silently inherit or alter the v0.1 pin.

### ODR-05 — Scope serialization and digest

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Test Case / plan | `plan_digest`, `plan_section`, `fixture_specification.fixture_ids`, `cleanup_policy` | `cleanup_obligations[]` and versioned `scope` object (PROPOSED-v0.2) | Plan inventory must be complete and frozen; no inference from missing entries. |
| Scope object | No dedicated scope object | `scope_version`, `operation_type`, `fixture_id`, `root_identity`, `targets[]`, `allowed_effects[]`, `exclusions[]`, `policy_ref` (PROPOSED-v0.2) | Strict schema; no implicit wildcard expansion; normalize without filesystem access in pure validator. |
| Scope digest | Generic SHA-256 digest object exists | `scope_digest` computed over canonical structured scope with domain separation (PROPOSED-v0.2) | Recompute, do not trust supplied digest; decision and action must bind same digest. |

**Dependency:** ODR-04 must be resolved before ODR-05 is frozen.

### ODR-06 — Zero-obligation / zero-required-test representation

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Test Case | `test_requirement=required|optional` | Keep unchanged in v0.1; harmonize normative text | Required/optional counts must be recomputed from test cases. |
| Cleanup plan | No explicit cleanup-obligation inventory | `cleanup_obligation_inventory.status=complete`, `obligations=[]`, `inventory_digest`, optional `no_obligations_reason` and approval ref (PROPOSED-v0.2) | Distinguish complete empty inventory from absent inventory; zero tests does not imply zero obligations. |
| Final Result | `required_test_count`, `optional_test_count`, `test_results` | No new result shortcut; include lifecycle aggregate reason codes | A zero required-test count must not bypass lifecycle evidence or other required conditions. |

**Correction preserved:** `test_requirement` is already a required v0.1 Test Case field. This is contract harmonization, not a request to add a duplicate field.

### ODR-07 — Post-finalization telemetry

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Event | `sequence`, `event_type=run_finalized`, `details.reason_code` | Explicit `finalization_receipt_id` and closed sequence boundary | Exactly one terminal receipt; no dispositive event after closure. |
| Finalization Receipt | No dedicated receipt | `receipt_id`, `run_id`, `pre_finalization_manifest_digest`, `closed_through_sequence`, `final_result_ref`, `receipt_digest` (PROPOSED-v0.2) | Acyclic two-stage closure; receipt independently verifiable and terminal. |
| Telemetry | No separate stream identity | Separate `telemetry_stream_id` / package identity, explicitly non-dispositive (PROPOSED-v0.2) | Out-of-band telemetry cannot alter or supplement finalized evidence. |

### ODR-08 — Decision supersession

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Decision | No decision ID or decision record | `decision_id`, `obligation_id`, `decision_status` (PROPOSED-v0.2) | Exactly one decision per obligation if owner selects immutable/no-supersession option. |
| Supersession | No chain fields | If later accepted: `supersedes_decision_id`, `supersession_reason`, `decision_sequence` (PROPOSED-v0.2; not recommended for initial v0.2) | Acyclic, immutable, scope-consistent chain; forbidden after action begins. |
| State | Event details permit generic `from_state` / `to_state` strings | Typed state transition reference to decision ID and obligation ID | No retroactive rewrite; duplicate/conflicting decision => FAIL. |

### ODR-09 — Mutable fixture expected-change semantics

| Layer | Existing v0.1 fields | Proposed v0.2 fields / relationship | Required validation |
|---|---|---|---|
| Sentinel object | `owner_class=declared_mutable`, `mutation_policy=declared_mutable`, `content_length`, `digest` | Reuse classification; add plan-bound mutation authorization/policy ref | A mutable label alone does not authorize a specific mutation. |
| Mutation policy | No complete expected-state policy record | `mutation_policy_id`, `fixture_id`, `object_id`, `allowed_operations[]`, `expected_post_state`, `policy_digest` (PROPOSED-v0.2) | Policy declared before execution and bound to exact fixture/object/operation. |
| Result | `sentinel_comparison_summary`, `cleanup_disposition` | Separate `expected_mutation_summary` or equivalent (PROPOSED-v0.2) | Authorized expected transition is never labeled preserved; missing policy => BLOCKED; out-of-policy result => FAIL. |

## 4. Consolidated candidate field additions

These are candidate additions only. The final names and record boundaries depend on owner decisions and normative contract review.

| Candidate record | Candidate required fields | ODR |
|---|---|---|
| Preservation Proof | `proof_id`, `run_id`, `test_id`, `fixture_id`, `before_capture_ref`, `after_capture_ref`, `comparison_result`, `provenance_ref` | 01 |
| Flush Receipt | `receipt_id`, `run_id`, `artifact_id`, `tier`, `failure_model`, `flush_result`, `readback_ref`, `readback_digest`, `readback_byte_length`, `platform_id` | 02 |
| Cleanup Obligation | `obligation_id`, `run_id`, `test_id`, `fixture_id`, `operation_id`, `required`, `scope_ref` | 03, 06 |
| Cleanup Decision | `decision_id`, `obligation_id`, `decision`, `scope_digest`, `policy_version`, `actor_ref` | 03, 08 |
| Action Observation | `action_id`, `obligation_id`, `decision_id`, `operation_id`, `action_type`, `scope_digest`, `observed_outcome`, `observer_id`, `evidence_refs` | 03, 05 |
| Scope | `scope_version`, `operation_type`, `fixture_id`, `root_identity`, `targets`, `allowed_effects`, `exclusions`, `policy_ref`, `scope_digest` | 05 |
| Obligation Inventory | `inventory_status`, `obligations`, `inventory_digest`, optional `no_obligations_reason` | 06 |
| Finalization Receipt | `receipt_id`, `run_id`, `pre_finalization_manifest_digest`, `closed_through_sequence`, `final_result_ref`, `receipt_digest` | 07 |
| Mutation Policy | `mutation_policy_id`, `fixture_id`, `object_id`, `allowed_operations`, `expected_post_state`, `policy_digest` | 09 |

## 5. Schema design constraints before v0.2 freeze

1. Keep v0.1 schema IDs, fields, enum meanings, fixtures and historical evidence immutable.
2. Use versioned v0.2 schema IDs or a separately versioned record envelope; do not widen v0.1 with silent backward-incompatible semantics.
3. Use `additionalProperties: false` for typed records and nested scope/policy objects unless an explicit extension mechanism is designed.
4. Bind every cross-record reference to the same `run_id`; where relevant also bind `test_id`, `fixture_id`, `obligation_id`, and exact operation identity.
5. Distinguish missing evidence (normally BLOCKED) from observed contradiction (FAIL).
6. Keep PASS eligibility as a validator-derived aggregate; caller-provided `classification` cannot override lifecycle blockers/failures.
7. Do not treat timestamp ordering as a substitute for the event `sequence` authority already established in v0.1.
8. Do not claim a schema field alone enforces lifecycle semantics; cross-record validator and state-machine rules must be traceable separately.

## 6. Traceability closure checklist

| Closure item | Status |
|---|---|
| ODR-01..09 mapped to existing v0.1 fields | Complete for inspected schema surfaces |
| Existing fields distinguished from proposed v0.2 fields | Complete |
| v0.1 gaps identified without claiming absent schema structures are implemented | Complete |
| Candidate field additions identified | Draft |
| Exact final field names and nesting approved by owner | OPEN |
| v0.2 JSON Schemas authored and validated | NOT STARTED / NOT AUTHORIZED |
| Validator rules mapped to stable diagnostic IDs | NEXT WORK ITEM |
| HLV/MIG/CLAV tests mapped to every proposed field/invariant | NEXT WORK ITEM |
| Normative contract reconciled with approved decisions | BLOCKED BY ODR-01..09 |

## 7. Current disposition

**Field traceability design: DRAFT COMPLETE FOR REVIEW.**

**Schema implementation: NOT AUTHORIZED.**

**HPR-02: FAIL / BLOCKED.**

This document is a read-only design artifact. It does not approve ODR decisions, alter v0.1 schemas, authorize implementation, execute tests, perform migration, access or mutate filesystems, authorize cleanup, or change any historical evidence or qualification result.
