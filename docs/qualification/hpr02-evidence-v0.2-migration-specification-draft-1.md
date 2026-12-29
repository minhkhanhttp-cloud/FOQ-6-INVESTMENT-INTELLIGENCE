# HPR-02 Evidence v0.2 Migration Specification (Proposal)

**Version:** Proposal v0.2-draft.1  
**Status:** Design only; requires owner approval before normative adoption.  
**Scope:** Evidence record evolution from v0.1 to a separately versioned v0.2 contract.

## 1. Non-negotiable migration principles

1. **v0.1 is immutable.** Do not edit, rewrite, normalize in place, re-hash under new semantics, or retroactively reinterpret an existing v0.1 record.
2. **No silent upgrade.** A v0.1 bundle remains a v0.1 bundle. A v0.2 validator must not infer missing lifecycle facts from timestamps, generic step events, checksums, CI upload status, or caller-supplied PASS.
3. **Derived records are separate artifacts.** Any migration assessment or derived v0.2 record must identify its source v0.1 artifacts by immutable IDs, byte lengths and digests, and must be stored separately.
4. **Unknown is not preserved.** Absence of a required v0.2 fact is BLOCKED, not PASS. Absence alone is not evidence of mutation and therefore is not automatically FAIL.
5. **Contradiction is FAIL.** An observed out-of-scope action, action after refusal, protected-object mutation, identity mismatch, digest mismatch, duplicate terminal event, or post-finalization dispositive event is FAIL.
6. **Preserve Runs #2–#5.** Their artifacts and all previously retained evidence are read-only inputs. This proposal does not authorize inspection through destructive means, relocation, cleanup, rewriting, or re-upload.
7. **No runtime or filesystem authorization.** This document authorizes no code, schema, workflow, T1, fixture, cleanup, updater, installer, or uninstaller activity.

## 2. Versioning model

Use a distinct schema bundle version `0.2.0` for the proposed lifecycle-complete contract. The existing `0.1.0` schemas and validator remain available as a frozen historical contract.

A v0.2.0 bundle MUST:
- pin `schema_version: 0.2.0` per record;
- pin the normative contract version and digest;
- pin the validator version and digest;
- pin canonicalization algorithm, implementation and version;
- identify the migration/creation mode (`native_v0_2` or `derived_from_v0_1`);
- include a provenance manifest for every derived artifact.

A v0.1.0 bundle MUST continue to be validated only under explicitly selected v0.1.0 rules. The v0.2 validator may perform a compatibility assessment, but it must not relabel a v0.1 bundle as v0.2.

## 3. Record-by-record migration matrix

| v0.1 record | Existing facts retained | Proposed v0.2 additions | Migration rule |
|---|---|---|---|
| Run Manifest | Run, repository, harness, plan, subject, execution tier/profile, fixtures | Contract digest, validator pin, evidence mode, cleanup obligation inventory reference, migration provenance | Copy only into a new derived record; preserve original bytes and digest |
| Test Case | Test identity, plan digest, permitted tier/profile, fixture specification, cleanup policy, required/optional designation | Explicit cleanup obligations, fixture preservation obligations, typed allowed-operation catalog and scope digests | Existing `test_requirement` is retained; do not invent missing obligations |
| Event | Event identity, sequence, type, details, refs | decision_id, operation_id, scope_digest, typed action observation, capture refs, finalization ID/boundary | Old generic events cannot be promoted to typed actions without independent source evidence |
| Sentinel Manifest | Fixture identity, phase, sequence, root identity, object inventory, object hashes, mutation policy | capture_id, capture method/version, provenance, coverage limits, approved expected post-state for mutable objects | Missing provenance or incomplete inventory remains unknown; do not infer |
| Checksum Manifest | Artifact path, byte length, digest | Writer/tool/platform identity, flush receipt, read-back receipt, durability tier and failure model | A digest is byte identity only; cannot synthesize flush or durability proof |
| Assertion Result | Assertion identity, expected/observed, operator, status, evidence refs | Lifecycle obligation references where relevant | Retain source assertion and add explicit derived linkage only if independently supported |
| Final Result | Classification, counts, sentinel/fault summaries, cleanup disposition, checksum reference | Decision closure map, obligation closure, flush/read-back summary, finalization receipt, pre-finalization manifest digest and boundary | Recompute from v0.2 evidence; never carry forward v0.1 PASS as v0.2 PASS |

## 4. Proposed v0.2 lifecycle data model

### 4.1 Cleanup obligation inventory

Each planned obligation is immutable and bound to the approved test plan:

- `decision_id`: stable unique identity within the run;
- `test_id`, `fixture_id`;
- `operation_id`: stable typed operation identifier;
- `operation_type`: closed allow-list, never arbitrary shell text;
- `scope_digest`: digest of canonical exact-scope declaration;
- `required`: whether closure is required;
- `policy`: `preserve` or an explicitly approved, separately authorized policy.

No obligation means no cleanup decision is expected only when the approved plan explicitly says so. Missing inventory is not equivalent to an empty inventory.

### 4.2 Decision and action linkage

A cleanup decision has exactly one effective outcome per `decision_id`:
- `authorized`: exact operation and scope match the plan;
- `refused`: no action may be attributed to this decision.

An action-observation record is independent evidence of an action, and MUST be correlated against the entire plan and fixture inventory, even when the action record omits or falsifies `decision_id`. An action cannot become authorized merely because an event references an authorization ID.

### 4.3 Preservation proof

A preservation claim MUST reference:
- the same run, test and fixture;
- one exact before capture and one exact after capture;
- stable volume/root identity;
- complete enumerated inventory and coverage;
- capture method/version and provenance;
- comparison result;
- the decision/action identity it closes.

For `immutable` and `observe_only` objects, prohibited changes are FAIL. For `declared_mutable` objects, only a plan-approved expected post-state is acceptable; a blanket exemption is not.

A refused cleanup decision is not itself proof of preservation. The fixture still requires independently validated preservation evidence when the plan requires it.

### 4.4 Evidence flush and durability

Every required evidence artifact must bind artifact ID, byte length, digest, writer/tool/platform identity, flush method/result, read-back result and declared durability tier.

Durability tiers must be defined by an explicit failure model. A write/close/read-back may prove byte-level read-back at that moment; it does not prove power-loss or device-failure durability. Stronger claims require platform-specific sync semantics and a separately authorized failure test. Hosted CI artifact upload is not, by itself, power-loss durability evidence.

### 4.5 Finalization

Use two-stage, acyclic closure:

**Stage A — Pre-finalization manifest**
- inventory of all required records/artifacts;
- all cleanup obligations and their decision outcomes;
- all preservation captures and comparisons;
- all flush/read-back receipts;
- final sequence boundary and digest of the closed pre-finalization set.

**Stage B — Terminal finalization receipt**
- one unique finalization ID;
- reference to Stage A digest and sequence boundary;
- final closure status;
- no later dispositive event.

The Final Result references both stages. The manifest must not hash itself recursively. A post-finalization event that changes disposition or adds/changes required evidence is FAIL. A missing terminal receipt or incomplete closure is BLOCKED.

## 5. Compatibility and classification matrix

| Input situation | v0.1 assessment | v0.2 lifecycle assessment |
|---|---|---|
| Valid v0.1 bundle with no decision IDs or typed action events | May pass v0.1 rules if all v0.1 requirements pass | BLOCKED if lifecycle obligations apply; no inferred decision/action facts |
| v0.1 bundle with before/after sentinel pair but no capture provenance | Assess only under v0.1 rules | BLOCKED where v0.2 requires provenance |
| v0.1 checksum manifest with matching digests but no read-back receipt | Digest integrity may pass | BLOCKED for read-back/durability claims |
| v0.1 contains observed protected mutation | FAIL if existing checks detect it | FAIL; preserve original evidence and report the contradiction |
| v0.1 PASS but lacks v0.2 lifecycle records | v0.1 PASS remains a historical v0.1 result only | BLOCKED, never v0.2 PASS |
| Native v0.2 complete evidence | Not applicable | Eligible for v0.2 evaluation |
| Derived v0.2 record with independently sourced, complete provenance | Original v0.1 assessment unchanged | Eligible only for facts actually supported by retained source evidence; unsupported lifecycle fields BLOCKED |

**Important:** A v0.1 historical PASS is not revoked merely because v0.2 later introduces stronger requirements. Equally, it is not evidence that the stronger v0.2 requirements were met.

## 6. Migration modes

### Mode A — Historical compatibility assessment

- Read v0.1 artifacts without modification.
- Validate only against the pinned v0.1 contract/validator.
- Emit a separate assessment stating the exact v0.1 result and limitations.
- Do not issue a v0.2 qualification PASS.

### Mode B — Derived evidence package

- Preserve each source artifact byte-for-byte.
- Create new derived records in a separate namespace/package.
- Record source artifact ID, source digest, transformation tool/version/digest, transformation time and derivation rationale.
- Populate only facts directly supported by source evidence.
- Mark unsupported lifecycle fields absent/unknown and classify required claims BLOCKED.
- Never fabricate a cleanup decision, action observation, capture provenance, flush receipt, read-back result or finalization receipt.

### Mode C — Native v0.2 run

- Only after v0.2 contract/schema/validator are approved and independently tested.
- Start a new run with a v0.2 plan and obligation inventory.
- Do not mutate or reuse existing evidence Runs #2–#5 as fixtures.
- Separate authorization is required before any filesystem, fixture or fault-injection activity.

## 7. Deterministic migration procedure

1. Identify the source bundle and pin all v0.1 record/schema/validator versions.
2. Verify source artifact IDs, byte lengths and digests using a read-only procedure.
3. Produce a source inventory; do not repair or rewrite malformed source files.
4. Run the v0.1 validator only if separately authorized and available in a non-destructive environment.
5. Emit a separate compatibility assessment with v0.1 classification and reason codes.
6. Compare source facts with the v0.2 field mapping.
7. Copy only directly supported facts into a new derived package.
8. Add derivation provenance and source references.
9. Mark unsupported required v0.2 fields as unknown; classify the v0.2 assessment BLOCKED.
10. Independently validate the derived package; retain both source and derived artifacts.
11. Never replace the original source package or claim migration has upgraded its qualification status.

## 8. Required migration regression tests

All migration tests must use synthetic in-memory records and immutable byte fixtures created solely for unit tests. They must not access user files or existing evidence directories.

| ID | Test | Expected |
|---|---|---|
| MIG-01 | v0.1 input is not rewritten | Source bytes/digest unchanged |
| MIG-02 | v0.1 schema version is not relabeled | v0.1 remains v0.1 |
| MIG-03 | Missing decision_id is not inferred from timestamp | v0.2 BLOCKED if required |
| MIG-04 | Generic step_completed is not promoted to cleanup action | v0.2 BLOCKED absent typed evidence |
| MIG-05 | Refusal event does not imply preservation | BLOCKED absent sentinel proof |
| MIG-06 | Matching checksum without read-back is not flush proof | BLOCKED |
| MIG-07 | Historical v0.1 PASS is preserved as historical result | No automatic v0.2 PASS |
| MIG-08 | Unsupported provenance remains unknown | BLOCKED |
| MIG-09 | Contradictory source evidence is retained and reported | FAIL; no source rewrite |
| MIG-10 | Derived package identifies all source digests and transformer identity | PASS for provenance check |
| MIG-11 | Derived package contains fabricated lifecycle field | FAIL |
| MIG-12 | v0.2 native package missing required obligation | BLOCKED |
| MIG-13 | v0.2 package has conflicting authorization/refusal | FAIL |
| MIG-14 | v0.2 finalization receipt does not bind Stage A digest | FAIL |
| MIG-15 | v0.2 post-finalization dispositive event exists | FAIL |
| MIG-16 | v0.1 and v0.2 validators are explicitly version-pinned | PASS for version-selection check |
| MIG-17 | Unknown future schema version is supplied | BLOCKED |
| MIG-18 | Repeated migration produces identical canonical derived records when inputs/tool/version are identical | PASS for determinism |

## 9. Approval gates

No implementation begins until the owner explicitly approves:

1. v0.2.0 as the new schema bundle version and the no-silent-upgrade rule.
2. Cleanup obligation inventory and no-obligation semantics.
3. Typed action-observation record and scope correlation.
4. Preservation evidence and mutable-object expected-state rules.
5. Flush/read-back/durability tier definitions.
6. Two-stage finalization and post-finalization event semantics.
7. Compatibility assessment and derived-package provenance rules.
8. Synthetic-only migration test suite and acceptance criteria.

After approval, implementation should be split into separate reviewable changes: normative contract, JSON Schemas, pure in-memory validator, synthetic regression tests, then a separate qualification authorization decision. No merge or destructive test is implied by this proposal.

## 10. Current disposition

**HPR-02 remains FAIL / BLOCKED.** This migration proposal is not a schema release, implementation, migration execution, qualification result, cleanup authorization, filesystem permission, or merge approval. Existing v0.1 evidence and Runs #2–#5 remain immutable.
