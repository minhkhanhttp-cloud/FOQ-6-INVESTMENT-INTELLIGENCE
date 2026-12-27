# HPR-02 Evidence v0.2.0 — Normative Contract Draft 0.1

**Status:** proposal for owner review; not an approved implementation contract.  
**Applies to:** a future, separately versioned HPR-02 evidence format v0.2.0.  
**Does not alter:** v0.1.0, historical runs, existing evidence artifacts, or Runs #2–#5.

## 1. Purpose and safety boundary

This document consolidates the lifecycle and evidence requirements proposed in the HPR-02 cleanup lifecycle, validator-gap, acceptance-matrix, and migration work. It is intended to make later schema and validator work deterministic.

This is documentation only. It does not authorize schema/code implementation, test execution, filesystem access, fixture mutation, cleanup, T1, updater/installer/uninstaller activity, migration execution, or a qualification claim. Existing artifacts MUST remain immutable; any future derived artifact MUST be written separately and retain source identity and provenance.

The words **MUST**, **MUST NOT**, **SHOULD**, and **MAY** are normative only after owner approval of this contract.

## 2. Versioning and compatibility

1. v0.1.0 MUST be treated as a frozen historical contract. Its schema and validator semantics MUST NOT be silently changed by v0.2 work.
2. v0.2.0 MUST have distinct schema identifiers and validator behavior. A v0.1 record MUST NOT be relabeled v0.2 merely because it passes a newer validator.
3. A v0.1 assessment, a derived/migrated evidence package, and a native v0.2 run MUST be distinguishable.
4. Migration MUST preserve source artifacts byte-for-byte. Derived records MUST identify source artifact IDs, byte lengths, digests, transformation tool/version, transformation time, and mapping outcome.
5. A fact absent from v0.1 MUST NOT be invented during migration. If a required v0.2 fact cannot be established, the migrated result is BLOCKED; contradictory evidence is FAIL.
6. Existing `test_requirement` semantics (required/optional) MUST be retained. It already exists in the v0.1 Test Case schema and validator; this contract does not introduce a duplicate field.

## 3. Record model

A conforming v0.2 package is expected to contain the following logical records. Exact JSON property names and canonical encodings remain subject to the owner-pinned schema decision.

| Record | Required purpose |
|---|---|
| Run Manifest | Identifies run, contract/schema version, plan, environment, and evidence inventory. |
| Test Case | Identifies each test and whether it is required or optional. |
| Cleanup Obligation | Enumerates each plan-required cleanup decision, fixture, operation class, and exact permitted scope. |
| Cleanup Decision | Records one authorization or refusal for one obligation. |
| Action Observation | Records a typed, observed operation and the decision/scope to which it is attributable. |
| Sentinel Capture | Records before/after fixture state, identity, inventory, and capture provenance. |
| Preservation Proof | Binds a cleanup decision to its required before/after captures and comparison outcome. |
| Artifact Flush Record | Records artifact identity, writer, flush/sync outcome, read-back, and declared durability tier. |
| Pre-finalization Manifest | Freezes the evidence inventory and closure boundary before finalization. |
| Finalization Receipt | Separately records terminal closure and binds the pre-finalization manifest digest. |
| Assertion/Fault Evidence | Records required assertion outcomes and fault activation/observation evidence. |
| Final Result | Contains independently recomputed required/optional counts and aggregate disposition. |

A record MUST carry stable identifiers and enough run/test/fixture/obligation linkage to prevent accidental cross-run or cross-fixture substitution. References MUST resolve within the same run unless a record type explicitly identifies an immutable external policy artifact.

## 4. Required and optional tests; obligation completeness

1. Every Test Case MUST declare `test_requirement` as `required` or `optional`.
2. The plan MUST declare the complete cleanup-obligation inventory before execution. An empty inventory is valid only when the approved plan explicitly declares that no cleanup obligation applies.
3. A missing obligation inventory MUST NOT be interpreted as zero obligations.
4. Each Cleanup Obligation MUST have a stable `obligation_id`, run/test/fixture identity, operation class, exact scope definition, and required evidence profile.
5. Optional tests and optional obligations MUST remain visible in results. Their failures/blockers MUST be reported separately and MUST NOT be silently dropped. They do not change required aggregation unless the approved plan explicitly promotes them to required.

## 5. Cleanup decision and action semantics

For each obligation, the evidence MUST contain exactly one effective decision:
- **AUTHORIZED**: explicit approval for the exact operation and scope; or
- **REFUSED**: explicit denial of the operation.

A decision MUST bind `decision_id`, `obligation_id`, run/test/fixture identity, operation class, and a deterministic scope digest. Authorization MUST NOT be inferred from user intent, test execution, a broad permission, or an unrelated decision.

The following conditions are normative:
1. Both an effective authorization and refusal for the same obligation => FAIL.
2. No decision for a required obligation => BLOCKED.
3. Duplicate or conflicting effective decisions => FAIL unless the contract defines a non-effective superseded record with an auditable reason.
4. A REFUSED obligation MUST have no attributable action. An observed action after refusal, or an action linked to a refused obligation, => FAIL.
5. An action MUST be represented by a typed Action Observation, not inferred from a generic `step_completed` event.
6. An action outside the authorized scope, without a valid decision, or with an unresolved obligation/fixture binding => FAIL when the observation establishes that the protected action occurred.
7. The action vocabulary MUST be a closed, versioned allow-list. Unknown action types MUST NOT be treated as harmless success.

## 6. Preservation evidence

Where the plan requires fixture preservation, a PASS-eligible decision MUST have a Preservation Proof that:
- references the exact same-run, same-test, same-fixture before and after Sentinel Capture IDs;
- verifies volume/root identity and capture completeness;
- compares the complete plan-defined object inventory, including object type, logical role, owner class, content length, digest, and mutation policy where applicable;
- records capture tool/method/version, timestamps or sequence positions, provenance, and comparison result;
- identifies the decision and any attributable action being evaluated.

A missing before or after capture, incomplete inventory, unverifiable provenance, or missing decision linkage => BLOCKED. A proven identity/inventory/content contradiction against an immutable or observe-only fixture => FAIL. A digest match alone proves byte equality for the compared bytes; it does not prove origin, completeness, authenticity, or durable storage.

A REFUSED decision is not, by itself, proof of preservation. If preservation is required, independent before/after evidence is still required and MUST demonstrate that no prohibited action occurred.

The final schema MUST encode the owner decision on whether a distinct `fixture_preserved` event is mandatory. If adopted, that event MUST reference the exact Preservation Proof; the event alone MUST NOT constitute proof.

## 7. Artifact flush, read-back, and durability

A write, close, CI upload, or checksum calculation MUST NOT by itself be described as durable evidence.

For each required artifact, the flush record MUST identify:
- artifact ID/path, byte length, digest algorithm and digest;
- writer identity and tool/version;
- platform/filesystem context relevant to the claim;
- flush/sync operation and result;
- independent read-back operation and result, including recomputed byte length/digest;
- declared durability tier and its failure model.

The contract MUST define durability tiers before implementation. A power-loss durability claim MUST NOT be made unless the tier's failure model and platform-specific evidence establish it. If the required tier cannot be verified, classify BLOCKED; a digest/read-back contradiction is FAIL.

## 8. Run state machine and finalization

The run lifecycle is:

`OPEN -> EVIDENCE_CLOSING -> READY_TO_FINALIZE -> FINALIZED`

Terminal alternatives are `BLOCKED` and `FAILED`. No terminal state may transition back to OPEN.

- **OPEN:** plan, obligations, tests, decisions, actions, and captures may be recorded.
- **EVIDENCE_CLOSING:** execution is closed; required evidence is being checked and flushed.
- **READY_TO_FINALIZE:** all required records are present and validated; aggregate disposition is independently computed.
- **FINALIZED:** one terminal finalization receipt is accepted and binds the pre-finalization manifest.
- **BLOCKED/FAILED:** terminal aggregate outcomes; they MUST still retain diagnostic closure evidence.

Finalization MUST use an acyclic two-stage design:
1. Freeze a Pre-finalization Manifest containing the complete evidence inventory, sequence/closure boundary, and digest.
2. Emit one Finalization Receipt that references that manifest and establishes the terminal boundary.

There MUST be exactly one effective finalization receipt. A finalization record MUST be terminal for dispositive evidence: later records MUST NOT alter decisions, captures, flush results, assertions, or aggregate result. Any permitted non-dispositive telemetry after closure must be explicitly classified and excluded from the evidence inventory and result calculation.

The final result MUST be recomputed from the validated records; a caller-supplied PASS label MUST NOT override missing, contradictory, or incomplete evidence.

## 9. Aggregate classification and precedence

Classification is deterministic and uses this precedence:

1. **FAIL** if any required invariant is contradicted or a prohibited action/decision/state transition is proven.
2. Otherwise **BLOCKED** if any required obligation, decision, capture, preservation proof, flush/read-back, assertion, fault evidence, or closure element is missing, unknown, incomplete, or unverifiable.
3. **PASS** only if every required test and obligation passes, every required evidence link resolves, all required artifacts meet their declared durability tier, and finalization is complete and valid.

Required FAIL takes precedence over required BLOCKED. Optional outcomes MUST be reported separately and MUST NOT be used to conceal required evidence gaps. A package with zero required tests is not automatically PASS; the approved plan and obligation inventory must establish that the run is valid and has no omitted required work.

## 10. Stable diagnostic reason codes

The v0.2 schema MUST define a versioned registry. Each code MUST have a stable identifier, severity/classification, triggering predicate, and required diagnostic context. The following are proposed minimum codes; final identifiers remain subject to registry review.

| Proposed code | Classification | Trigger |
|---|---|---|
| HPR-D001 | BLOCKED | Required cleanup obligation has no decision. |
| HPR-D002 | FAIL | Conflicting authorization and refusal for one obligation. |
| HPR-D003 | FAIL | Action observed after refusal. |
| HPR-D004 | FAIL | Action is outside authorized scope. |
| HPR-D005 | FAIL | Action lacks a valid obligation/decision binding. |
| HPR-D006 | BLOCKED | Required before/after sentinel capture is missing. |
| HPR-D007 | BLOCKED | Preservation provenance or inventory is incomplete/unverifiable. |
| HPR-D008 | FAIL | Sentinel comparison proves prohibited fixture mutation. |
| HPR-D009 | BLOCKED | Required artifact flush or read-back evidence is missing. |
| HPR-D010 | FAIL | Artifact digest/length differs on read-back. |
| HPR-D011 | BLOCKED | Declared durability tier is not established. |
| HPR-D012 | FAIL | More than one effective finalization receipt or post-finalization dispositive mutation. |
| HPR-D013 | BLOCKED | Pre-finalization manifest or closure reference is missing. |
| HPR-D014 | FAIL | Caller result claims PASS contrary to recomputed evidence. |
| HPR-D015 | BLOCKED | Required plan/obligation inventory is absent or incomplete. |
| HPR-D016 | FAIL | Unknown or malformed action is proven to have occurred in protected scope. |

A diagnostic MUST identify affected run/test/fixture/obligation/artifact IDs where known. A code MUST NOT imply a stronger fact than the evidence establishes.

## 11. Canonical identity and digest inputs

The implementation MUST pin, before schema/validator release:
- canonical JSON algorithm and exact specification/version;
- canonicalization library and pinned version;
- Unicode, number, key ordering, and duplicate-key handling;
- scope-digest serialization and included fields;
- digest algorithm and domain-separation/version prefix;
- treatment of absent, null, and empty values.

No particular library or algorithm is selected by this draft. Implementations MUST NOT independently choose incompatible canonicalization behavior. A digest MUST be calculated over the contract-defined canonical bytes, not an ad hoc serialization.

## 12. Acceptance and migration traceability

The implementation acceptance suite MUST map each normative invariant to positive, negative, boundary, and malformed-input tests. At minimum it MUST trace to:
- HLV-01..HLV-30 (validator gap and lifecycle acceptance matrix);
- MIG-01..MIG-18 (v0.1-to-v0.2 migration cases);
- CLAV-01..CLAV-25 (cleanup lifecycle adversarial cases).

The test suite MUST include required/optional aggregation, zero-obligation declaration, duplicate/conflicting decisions, refused-action violations, out-of-scope and unbound actions, capture linkage/provenance, mutable versus immutable fixture policy, flush/read-back/durability, finalization uniqueness/terminality, and caller-PASS override attempts.

Tests MUST be synthetic and in-memory until a separate, explicit authorization approves any filesystem or fixture qualification. No test may modify Runs #2–#5.

## 13. Owner decisions required before implementation

The following decisions remain OPEN and MUST be resolved in an approved contract revision before schema/validator implementation:
1. Whether a distinct `fixture_preserved` event is mandatory in addition to a linked Preservation Proof.
2. Exact durability tiers, their failure models, and supported platform guarantees.
3. Final event/action vocabulary and the rule for detecting operations that lack a decision ID.
4. Canonical JSON algorithm, library/version, and scope-digest serialization.
5. Exact representation of a valid zero-obligation plan and zero-required-test run.
6. Which post-finalization telemetry, if any, is permitted and how it is excluded from dispositive evidence.
7. Whether a decision may be superseded; if so, how supersession remains auditable without creating two effective decisions.
8. Exact semantics for expected mutations to explicitly mutable fixtures and how those differ from preservation requirements.

Until these decisions are approved, the normative contract remains a draft and implementation MUST remain gated.

## 14. Current qualification disposition

This document does not establish a qualification result. HPR-02 remains **FAIL / BLOCKED** pending an approved normative contract, implemented validator coverage, verified acceptance tests, and separately authorized qualification. No evidence artifact or historical run is upgraded by this proposal.
