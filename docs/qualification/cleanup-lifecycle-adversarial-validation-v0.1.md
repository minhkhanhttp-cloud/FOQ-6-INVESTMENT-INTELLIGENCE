# Cleanup Lifecycle Adversarial Validation v0.1

## Status

- Scope: documentation-only qualification contract and synthetic test design.
- Base: `main` (independent branch; not stacked on HPR-02 PR #64 or schema PR #67).
- Production runtime, updater, installer, uninstaller, cleanup implementation and existing evidence are out of scope.
- No real fixture creation, deletion, mutation, or filesystem cleanup is authorized by this document.
- This document does not authorize T1, production qualification, or a PASS disposition for HPR-02.

## 1. Objective

Define fail-closed cross-record rules for the relationship among:

- `cleanup_authorized`
- `cleanup_refused`
- `fixture_preserved`
- `evidence_flush_completed`
- `run_finalized`

The central safety property is:

> A Final Result MUST NOT be PASS when required fixture-preservation evidence is absent, invalid, contradictory, or not durably closed.

A cleanup outcome is not a proxy for fixture preservation. In particular, refusal to clean up does not prove that the fixture remained intact.

## 2. State semantics

Each event MUST be scoped to one immutable `run_id`, one `fixture_id` where applicable, and one decision/operation identity. Event references MUST resolve to records in the same run. Cross-run references are invalid.

### 2.1 Cleanup decision

For one cleanup decision identity:

- Exactly one of `cleanup_authorized` or `cleanup_refused` may be the effective decision.
- Both effective outcomes for the same decision are a conflict and MUST FAIL.
- Neither outcome means the decision is unresolved and MUST BLOCK finalization if cleanup disposition is required.
- Authorization is limited to the declared target set, operation, reason, and policy version. It is not blanket permission for unrelated paths or fixtures.
- A refused decision MUST NOT be followed by an action attributed to that decision. Evidence of such an action MUST FAIL.

A later, separately identified decision may supersede an earlier decision only when the contract explicitly supports re-authorization and records the supersession link. It MUST NOT rewrite the earlier event.

### 2.2 Fixture preservation

A `fixture_preserved` claim is valid only when backed by independently verifiable evidence that covers every protected fixture in scope.

Minimum evidence fields:

- fixture identity and declared protected scope;
- baseline capture reference, timestamp, byte length and cryptographic digest;
- after-operation capture reference, timestamp, byte length and cryptographic digest;
- capture method/version and evidence provenance;
- explicit comparison result;
- inventory of protected names/objects, including evidence of absence/presence where relevant;
- a reference to the cleanup decision and any attempted operation.

Required comparisons:

- baseline and after-operation byte lengths match;
- baseline and after-operation cryptographic digests match;
- protected object identity/inventory checks pass where the platform exposes them;
- no protected fixture is missing, replaced, truncated, or unexpectedly modified.

Missing baseline or after-operation capture is UNKNOWN, not preserved. A matching digest without trustworthy capture provenance is insufficient. A cleanup refusal alone is insufficient. A successful cleanup of an authorized temporary target does not establish preservation of protected fixtures.

### 2.3 Evidence flush completion

`evidence_flush_completed` MUST mean more than a successful write call.

The evidence closure record MUST identify:

- the complete evidence set and manifest version;
- exact artifact paths/identities, byte lengths and digests;
- the flush/sync operation and its result;
- read-back or equivalent verification and its result;
- checksum-manifest verification result;
- the evidence writer/tool version and relevant platform context.

If the platform cannot establish the required durability property, record UNKNOWN/BLOCKED. Do not infer power-loss durability from hosted CI or process-level tests.

### 2.4 Run finalization

`run_finalized` is a terminal event. It MUST reference:

- the resolved cleanup decision(s);
- valid fixture-preservation evidence for every required fixture;
- completed evidence flush and manifest verification;
- the final result and its reason codes;
- the exact evidence bundle/manifest identity;
- the preceding event-chain or sequence boundary.

No event that changes the finalized evidence set or run disposition may appear after finalization. A post-finalization mutation, conflicting event, or additional lifecycle action MUST invalidate closure and FAIL the run. Diagnostic append-only telemetry may be permitted only if explicitly classified as non-dispositive and excluded from the finalized evidence-set digest.

The finalization record itself MUST be included in a durable closure mechanism. Avoid a circular requirement in which the finalization event must already be inside a manifest whose digest it contains. Use a defined two-stage closure protocol (pre-finalization evidence manifest, then separately verifiable finalization receipt/commit record) or an equivalent acyclic construction.

## 3. Cross-record invariants

| ID | Invariant | Violation disposition |
|---|---|---|
| CLI-INV-01 | One effective authorized/refused decision per decision ID | FAIL on both; BLOCKED on neither |
| CLI-INV-02 | Refused decision has no attributed cleanup action | FAIL |
| CLI-INV-03 | Authorized action is within exact declared scope | FAIL if out of scope |
| CLI-INV-04 | Every required fixture has valid before/after evidence | BLOCKED if missing/unknown; FAIL if mismatch |
| CLI-INV-05 | Preservation claim is supported by provenance and digest verification | BLOCKED if unverifiable; FAIL if contradictory |
| CLI-INV-06 | Evidence flush and manifest verification complete before finalization | BLOCKED if incomplete; FAIL if ordering is violated |
| CLI-INV-07 | Finalization references the complete, internally consistent evidence set | BLOCKED if absent/incomplete; FAIL if conflicting |
| CLI-INV-08 | No dispositive lifecycle mutation follows finalization | FAIL |
| CLI-INV-09 | All records share run identity and valid causal references | FAIL on cross-run or dangling references |
| CLI-INV-10 | Unknown, omitted, malformed, or unrecognized safety-critical values never default to PASS | BLOCKED or FAIL according to whether absence or contradiction is observed |

## 4. Final Result decision table

| Cleanup decision | Fixture evidence | Evidence closure | Finalization | Maximum allowed result |
|---|---|---|---|---|
| Authorized | Valid and preserved | Complete | Valid | PASS may be considered |
| Refused, no action | Valid and preserved | Complete | Valid | PASS may be considered if cleanup was optional |
| Authorized | Missing/unknown | Complete | Any | BLOCKED |
| Refused | Missing/unknown | Complete | Any | BLOCKED |
| Any | Digest/length mismatch or fixture missing | Any | Any | FAIL |
| Refused | Attributed cleanup action exists | Any | Any | FAIL |
| Any | Valid | Incomplete/unknown | Any | BLOCKED |
| Any | Valid | Complete | Missing | BLOCKED |
| Any | Valid | Complete | Contradictory or invalid | FAIL |
| Any | Valid | Complete | Valid, followed by dispositive mutation | FAIL |

PASS is only eligible when every required invariant passes. Optional cleanup refusal can be compatible with PASS; a missing preservation proof cannot.

## 5. Synthetic adversarial test catalogue

All tests MUST operate on in-memory records and synthetic byte strings. They MUST NOT create or mutate filesystem fixtures.

| Test ID | Adversarial input | Expected |
|---|---|---|
| CLAV-01 | Authorized decision; valid matching before/after fixture evidence; complete closure | PASS eligible |
| CLAV-02 | Refused decision; no action; valid fixture evidence; cleanup optional | PASS eligible |
| CLAV-03 | Both authorized and refused for same decision ID | FAIL |
| CLAV-04 | Neither decision present when cleanup disposition is required | BLOCKED |
| CLAV-05 | Refused decision followed by attributed cleanup action | FAIL |
| CLAV-06 | Authorized action targets an undeclared protected fixture | FAIL |
| CLAV-07 | Fixture-preserved event present but after-sentinel capture absent | BLOCKED |
| CLAV-08 | Before/after digest differs | FAIL |
| CLAV-09 | Before/after byte length differs | FAIL |
| CLAV-10 | Digest matches but capture provenance is absent/unverifiable | BLOCKED |
| CLAV-11 | Fixture evidence references a different run ID | FAIL |
| CLAV-12 | Evidence write recorded but flush completion absent | BLOCKED |
| CLAV-13 | Flush marked complete but manifest checksum verification fails | FAIL |
| CLAV-14 | Finalization precedes required evidence-flush completion | FAIL |
| CLAV-15 | Finalization record absent | BLOCKED |
| CLAV-16 | Dispositive event follows finalization | FAIL |
| CLAV-17 | Finalization references incomplete evidence inventory | BLOCKED |
| CLAV-18 | Duplicate/conflicting terminal finalization records | FAIL |
| CLAV-19 | Unknown safety-critical enum value supplied | BLOCKED |
| CLAV-20 | Empty/null preservation evidence coerced to true by caller | FAIL |
| CLAV-21 | A PASS result is supplied by caller while fixture evidence is missing | BLOCKED; caller result cannot override validator |
| CLAV-22 | Valid evidence for one fixture but another required fixture omitted | BLOCKED |
| CLAV-23 | Authorized cleanup of temporary target plus mutation of protected fixture | FAIL |
| CLAV-24 | Refusal is incorrectly treated as proof of preservation | BLOCKED |
| CLAV-25 | Finalization receipt is not covered by any independently verifiable durable closure mechanism | BLOCKED |

## 6. Required validator properties

The future implementation test suite MUST prove:

1. **Fail-closed aggregation:** caller-supplied PASS cannot override any BLOCKED/FAIL invariant.
2. **No truthiness coercion:** missing, null, empty, malformed, and unknown values are not treated as true.
3. **Determinism:** identical ordered inputs and policy version produce identical disposition and reason codes.
4. **Order sensitivity:** causal ordering violations are detected; sorting malformed input into a passing order is prohibited.
5. **Identity binding:** run, fixture, decision, operation, artifact, and manifest references cannot be substituted across scopes.
6. **No side effects:** validator is pure/read-only and does not create, delete, rename, rewrite, or clean up any fixture.
7. **Diagnostic completeness:** every non-PASS disposition identifies the exact invariant and missing/conflicting evidence.
8. **No false PASS:** property-based/adversarial generation MUST assert that no input lacking valid required fixture evidence can produce PASS.

## 7. Scope boundary and exit criteria

This contract is not an implementation and does not prove that PR #67 currently enforces these rules.

Before any validator implementation is proposed:

- reconcile these semantics with the normative HPR-02 contract on PR #64;
- reconcile field names and cross-record references with the schemas on PR #67;
- resolve the documented `test_requirement` normative mismatch;
- obtain independent review of the event-ordering and two-stage finalization model;
- obtain explicit authorization for a separate synthetic-only implementation/test PR.

No production cleanup, updater, installer/uninstaller, filesystem race, power-loss, or personal-computer qualification is authorized by this workstream.

## 8. Current disposition

**Cleanup lifecycle qualification: NOT YET QUALIFIED.**

**HPR-02: FAIL / BLOCKED.**

The contract deliberately prevents a PASS when fixture-preservation evidence is missing, regardless of whether cleanup was authorized or refused.
