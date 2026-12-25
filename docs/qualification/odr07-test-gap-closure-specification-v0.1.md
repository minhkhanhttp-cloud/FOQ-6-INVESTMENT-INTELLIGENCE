# ODR-07 Test Gap Closure Specification v0.1

- Status: **DOCUMENTATION-ONLY / TEST-DESIGN PROPOSAL / NON-NORMATIVE / NOT OWNER-APPROVED**
- Parent: PR #132 — ODR-07 Rule-to-Test Traceability Matrix v0.1
- Baseline rule IDs: candidate V2-TERM-01..08 only; no rule is normative by this document.
- Source catalogues: HLV (PR #73), CLAV (PR #69), MIG (PR #74); O7-A scenarios (PR #78).
- HPR-02 status: **FAIL / BLOCKED**.
- Execution status: **NOT RUN**. This document defines proposed test obligations, not executable tests.
- Scope: convert traceability gaps into testable requirements, oracle conditions, prerequisites and evidence outputs.
- Excluded: implementation, test-code changes, test execution, schema/validator/runtime/workflow changes, migration, filesystem/fixture/cleanup operations, owner decisions, normative replacement and qualification.

## 1. Purpose and governing constraints

PR #132 established that existing v0.1 tests exercise useful primitives but do not directly verify the complete ODR-07 terminal protocol. This specification defines the minimum test-design obligations to close those gaps after the normative protocol is approved.

The specification MUST NOT be treated as an implementation instruction or as authority to choose an unresolved protocol option.

### 1.1 Non-negotiable test safety constraints

1. All test data MUST be synthetic, isolated and explicitly scoped to a disposable test workspace.
2. Tests MUST NOT target user directories, production evidence, real provider data, or shared machine configuration.
3. A destructive or cleanup test MUST first prove fixture ownership, scope and preservation preconditions; otherwise its expected result is BLOCKED without mutation.
4. Tests MUST retain before/after sentinel evidence and prove that out-of-scope files remain unchanged.
5. Fault injection MUST be deterministic, bounded and recoverable. No uncontrolled power interruption or production filesystem manipulation is authorized.
6. Test harnesses MUST NOT convert an unknown commit outcome into PASS. Unknown terminal state MUST remain BLOCKED until independently resolved.
7. A test result is admissible only with exact source revision, environment, command, raw output, exit code and artifact identity.

## 2. Test requirement identity and result semantics

The IDs below are proposed stable requirement identifiers, not existing test IDs or approved catalogue IDs. They MUST NOT silently replace HLV, CLAV, MIG or O7-A identifiers.

| Requirement ID | Coverage objective | Primary candidate rule(s) | Related O7-A |
|---|---|---|---|
| TG-01 | Terminal event / receipt / FINALIZED atomic relationship | TERM-01, TERM-04 | A05, A11, A22, A23 |
| TG-02 | Idempotency and same-candidate retry | TERM-01, TERM-05 | A05, A06, A09 |
| TG-03 | Concurrent contenders and stale workers | TERM-04, TERM-05 | A07, A08, A26 |
| TG-04 | Exact evidence membership M and closure boundary N | TERM-02, TERM-06 | A03, A04, A12, A13, A14 |
| TG-05 | Telemetry classification, namespace and isolation | TERM-02, TERM-03 | A16, A17, A18, A24, A25 |
| TG-06 | Receipt integrity, canonicalization and provenance | TERM-01, TERM-04, TERM-07 | A11, A20, A21, A23 |
| TG-07 | Durability and post-finalization incident isolation | TERM-08; ODR-02-owned DUR rules | A01, A02, A18, A22, A23 |
| TG-08 | Restart/recovery and historical preservation | TERM-01, TERM-04, TERM-05, TERM-08 | A01, A02, A04, A05, A19, A23 |

Result vocabulary:
- **PASS:** approved invariant is demonstrated by admissible positive evidence.
- **FAIL:** a deterministic violation of an approved invariant is observed.
- **BLOCKED:** evidence/prerequisite is missing, ambiguous, unavailable or the commit outcome cannot safely be resolved.
- **NOT RUN:** no execution was performed.
- **NOT APPLICABLE:** permitted only where the approved rule explicitly excludes the case, with rationale recorded.
- A caller-supplied status, absent record, or test harness assertion MUST NOT by itself establish PASS.

## 3. Test gap closure requirements

### TG-01 — Atomic terminal relationship

**Objective:** prove the approved relationship among terminal event, receipt R, final state FINALIZED and the selected committed outcome.

Required test shapes:
- TG-01-P01 positive: one valid run, one approved manifest M, one valid receipt R, and one committed terminal outcome; all identity and digest links resolve.
- TG-01-N01 negative: terminal event exists but receipt R is absent.
- TG-01-N02 negative: receipt exists but terminal event/final state identity conflicts.
- TG-01-N03 negative: event, receipt and final state refer to different run identities.
- TG-01-F01 fault boundary: interrupt before the approved atomic commit point; externally observable state MUST NOT represent partial success.
- TG-01-F02 fault boundary: interrupt after commit but before acknowledgement; recovery MUST resolve the same committed outcome, not create a second one.

Expected oracle: positive case PASS only when every approved identity relation and commit invariant is proven. Missing or ambiguous commit evidence is BLOCKED; contradictory identities are FAIL. The exact atomicity/visibility oracle depends on owner-approved D03/D04.

Existing overlap: HLV-17/18/20; CLAV-15/18/25; MIG-14. These are partial inputs, not substitutes for this group.

### TG-02 — Idempotency and retry

**Objective:** prove the approved semantics of idempotency key K and candidate identity.

Required test shapes:
- TG-02-P01: first request for K and candidate C commits one R.
- TG-02-P02: retry with the same K and same C returns the same accepted R without creating a second terminal outcome.
- TG-02-N01: reuse K with a different candidate C2 is rejected and cannot replace R.
- TG-02-N02: retry when prior commit outcome is unknown does not guess success or create a replacement candidate.
- TG-02-N03: a different K after finalization cannot rewrite M/R or create a second accepted terminal outcome unless the approved protocol explicitly defines another operation.

Expected oracle: same-candidate retry resolves to the identical accepted receipt; changed-candidate conflict cannot mutate the original outcome; unresolved state is BLOCKED. Exact K scope, candidate equality and conflict result depend on D04/D06.

Existing overlap: HLV-18 and CLAV-18 only cover duplicate terminal records, not idempotency semantics. O7-A05..A10 provide scenario design.

### TG-03 — Concurrency and stale workers

**Objective:** prove uniqueness and serialization under concurrent terminal requests.

Required test shapes:
- TG-03-P01: two concurrent requests with the same K/C converge to one accepted R.
- TG-03-N01: two concurrent requests for the same run with different K/C cannot both commit.
- TG-03-N02: stale worker resumes after another worker has committed and cannot append dispositive evidence or overwrite the accepted receipt.
- TG-03-F01: contender loses connection during commit; subsequent read/retry resolves the committed state without duplicate terminal outcome.
- TG-03-F02: lock/CAS contention or storage conflict is injected deterministically; no silent last-writer-wins replacement is permitted unless explicitly approved.

Expected oracle: exactly one accepted terminal outcome for the run under the approved model; losing/unknown contenders resolve as conflict or BLOCKED, never a second success. Exact lock/CAS/transaction mechanism is implementation-specific and MUST NOT be prescribed by this document.

Existing overlap: HLV-18/29 and CLAV-18 are only adjacent. No inspected legacy case proves concurrency/CAS. O7-A07, A08 and A26 are scenario sources.

### TG-04 — Exact M membership and N boundary

**Objective:** prove the exact eligible record set represented by M at the approved closure boundary N.

Required test shapes:
- TG-04-P01: all eligible records within the approved boundary are included exactly once.
- TG-04-N01: an eligible record at or below N is omitted from M.
- TG-04-N02: a record beyond N is improperly included in M.
- TG-04-N03: a record from a disallowed stream/namespace is included in M.
- TG-04-N04: duplicate record identity or ambiguous ordering makes membership indeterminate.
- TG-04-P02: approved non-evidence records are excluded from M without being misclassified as dispositive evidence.

Expected oracle: M membership is exactly the approved set under the approved boundary rule. Missing eligible evidence or unauthorized inclusion is FAIL or BLOCKED according to the approved completeness semantics; the test MUST NOT invent that distinction. Exact N definition, sequence namespace and eligible-record predicate depend on D01/D02/D05 and ODR-03/05/06.

Existing overlap: HLV-21/29, CLAV-17/22, MIG-12 are partial closure/sequence cases. O7-A12..A14 and A24/A25 are scenario sources.

### TG-05 — Telemetry classification and isolation

**Objective:** if and only if the owner approves a telemetry allowance, prove that telemetry cannot alter dispositive evidence or terminal outcome.

Required conditional test shapes:
- TG-05-P01: an explicitly allow-listed, non-dispositive telemetry record is accepted in its approved separate channel after finalization.
- TG-05-N01: telemetry attempts to assert dispositive authority or alter PASS/FAIL/BLOCKED.
- TG-05-N02: telemetry is injected into M or reuses an evidence identity/sequence namespace contrary to the approved policy.
- TG-05-N03: unknown telemetry type or missing provenance is rejected or BLOCKED as specified.
- TG-05-N04: late/out-of-order telemetry cannot backdate, reorder or rewrite the evidence stream.
- TG-05-I01: post-finalization storage degradation is recorded as a separate incident and does not mutate original M/R.

**Decision gate:** no telemetry-allowance positive test is implementable until D01/D02 and namespace/boundary decisions are approved. If strict terminality is selected, TG-05-P01 is NOT APPLICABLE only if the approved policy explicitly says so; negative attempts to mutate terminal evidence remain required.

Existing overlap: HLV-28/29 are only sequence/time-adjacency. No legacy HLV/CLAV/MIG case directly proves telemetry isolation. O7-A16..A18 and A24/A25 provide scenario design.

### TG-06 — Receipt integrity, canonicalization and provenance

**Objective:** independently verify receipt R under the approved canonicalization and digest profile.

Required test shapes:
- TG-06-P01: valid receipt binds the correct run, M identity/digest, approved N, K and commit identity as required by the final contract.
- TG-06-N01: wrong run or manifest digest.
- TG-06-N02: missing, unverifiable or substituted receipt provenance.
- TG-06-N03: circular receipt digest/preimage.
- TG-06-N04: canonicalization ambiguity, duplicate keys or unsupported digest profile.
- TG-06-N05: receipt references an unapproved or non-durable manifest identity.
- TG-06-P02: independent verifier reproduces the receipt digest from the approved preimage without relying on the producer's PASS claim.

Expected oracle: receipt identity, provenance and digest verify independently; invalid binding is FAIL, missing proof is BLOCKED. Exact preimage, domain separation and canonicalization profile depend on D03/D06/D07 and ODR-04.

Existing overlap: HLV-20, CLAV-10/11/25, MIG-14; v0.1 checksum tests are primitives only. O7-A11/A12/A20/A21/A23 are scenario sources.

### TG-07 — Durability and incident isolation

**Objective:** verify the owner-selected durability tier and ensure later degradation cannot rewrite accepted historical closure.

Required test shapes:
- TG-07-P01: write, flush/sync and read-back satisfy the approved durability tier on the declared supported platform.
- TG-07-N01: incomplete flush or failed read-back cannot be represented as durable PASS.
- TG-07-N02: corrupted or missing persisted M/R after a simulated restart is detected.
- TG-07-I01: post-finalization storage degradation creates a separately linked incident while preserving original M/R identity and bytes/metadata.
- TG-07-I02: later recovery or revalidation appends new evidence and does not rewrite the historical terminal record.

Expected oracle: the declared durability tier is met under its explicitly stated failure model. A digest match alone is not proof of flush, read-back, crash survival or power-loss durability. Platform-specific evidence and failure model are mandatory.

**Decision/dependency gate:** durability tier belongs to ODR-02/D08. No test may claim a platform guarantee until the owner selects the tier and supported platform/failure model.

Existing overlap: HLV-14..16, CLAV-12..14/25 and MIG-06 are partial. O7-A01/A02/A18/A22/A23 are scenario sources.

### TG-08 — Restart recovery and historical preservation

**Objective:** prove deterministic recovery at each approved lifecycle boundary without fabricating, replacing or erasing historical evidence.

Required test shapes:
- TG-08-P01: restart before terminal commit resumes only from the approved persisted pre-commit state.
- TG-08-P02: restart after successful commit but before acknowledgement returns the same R and final outcome.
- TG-08-N01: restart observes FINALIZED but cannot retrieve/verify R; result is BLOCKED and no replacement R is silently minted.
- TG-08-N02: migration/recovery attempts to infer missing historical lifecycle evidence from absence or caller claims; it is rejected or marked unknown.
- TG-08-I01: later audit discovers an omission/integrity concern; original M/R are preserved and a separate incident/reassessment record is appended.
- TG-08-N03: unsupported future schema/version is not silently downgraded or interpreted as a valid historical PASS.

Expected oracle: recovery preserves historical bytes/identity and returns a result consistent with the approved commit state. Unknown state remains BLOCKED. Migration behavior must preserve source-version identity and must not fabricate lifecycle evidence.

Existing overlap: MIG-01/02/07/09/16/17/18, HLV-20/21 and CLAV-25 are partial. O7-A01/A02/A04/A05/A19/A23 provide scenario design.

## 4. Cross-cutting test design requirements

Every implemented test case MUST declare:
1. Stable test ID and version; source requirement TG-01..08; source invariant and approved rule ID.
2. Catalogue lineage (HLV/CLAV/MIG/O7-A IDs) without reusing or collapsing their identities.
3. Preconditions, synthetic fixture identity, ownership/scope proof and exact initial state.
4. Action/fault injection point and deterministic trigger.
5. Expected disposition and observable oracle, including which missing evidence means BLOCKED.
6. Expected state transition and explicit no-mutation/no-overwrite assertions.
7. Positive/negative classification and dependency on D01..D08 or ODR-02/03/04/05/06.
8. Test source path/function/parameter ID and validator diagnostic or external observable.
9. Exact source commit, runtime/platform, command, dependency versions, raw output, exit code and retained artifact digests.
10. Reviewer and independent review result.

### 4.1 Required evidence bundle per execution

- Test catalogue registry snapshot and approved rule baseline hash.
- Test source revision and working-tree status.
- Fixture manifest, ownership/scope proof and before-state sentinel digests.
- Command, environment/platform details and dependency lock.
- Raw test output, exit code and per-case PASS/FAIL/BLOCKED/NOT RUN.
- After-state sentinel digests and mutation report.
- Logs for fault injection and recovery.
- Artifact manifest and digest verification.
- Independent reviewer disposition.

No result may be summarized only as a green aggregate. Per-case evidence and blocked cases must remain visible.

## 5. Owner decision and dependency gates

The following decisions are prerequisites, not defaults:

| Decision | Required to finalize | Affected test groups |
|---|---|---|
| D01 post-finalization policy | What is prohibited after terminal state | TG-04, TG-05, TG-08 |
| D02 telemetry boundary | Whether/which telemetry is allowed and isolated | TG-04, TG-05 |
| D03 event/R/FINALIZED relationship | Terminal identity and receipt relationship | TG-01, TG-06, TG-08 |
| D04 commit guarantee | Atomicity/visibility and recovery semantics | TG-01, TG-02, TG-03, TG-08 |
| D05 closure boundary N | Eligible records and exact M membership | TG-04, TG-05 |
| D06 idempotency K | Key scope, candidate equality and retry/conflict semantics | TG-02, TG-03, TG-06 |
| D07 receipt R | Fields, preimage, integrity and provenance | TG-01, TG-06 |
| D08 durability tier | Required failure model and evidence strength | TG-07, TG-08 |

ODR-02 durability decisions, ODR-03/05/06 boundary dependencies, and ODR-04 canonicalization dependencies MUST be reconciled before finalizing affected test oracles.

No option is selected by this specification. If a decision remains open, dependent test cases stay CANDIDATE/BLOCKED and MUST NOT be implemented against an assumed behavior.

## 6. Minimum closure acceptance criteria

The test-design workstream can be declared **SPECIFICATION-COMPLETE** only when:
- All TG-01..08 requirements have a stable case-level registry entry.
- Every case maps to an approved invariant/rule or is explicitly marked decision-dependent.
- Positive, negative, fault/recovery and no-mutation cases are specified where applicable.
- Expected PASS/FAIL/BLOCKED outcomes are unambiguous under the approved protocol.
- Catalogue lineage and implementation mapping are preserved without ID collisions.
- Required execution and independent-review evidence schemas are defined.
- All uncovered scenarios are explicitly retained as gaps; no family-level inference closes them.

Specification completeness does NOT mean implementation complete, test pass, HPR-02 pass or qualification.

## 7. Work authorization boundary

This document authorizes nothing beyond its own documentation proposal. Separate authorization is required before:
- adding or changing executable tests, fixtures or test harnesses;
- changing schema, validators, runtime, workflows, installer, filesystem or cleanup behavior;
- running fault injection, migration, destructive or durability tests;
- selecting D01..D08 or changing normative protocol text;
- claiming any test result, independent qualification or HPR-02 PASS.

## 8. Current disposition

| Item | Status |
|---|---|
| TG-01..TG-08 | SPECIFIED / PROPOSED |
| Candidate V2-TERM-01..08 | NOT NORMATIVE / NOT IMPLEMENTED |
| D01..D08 | OPEN / NOT SELECTED |
| HLV/CLAV/MIG | SOURCE-INSPECTED / DRAFT |
| O7-A01..A26 | SCENARIO-DESIGN |
| Executable ODR-07 tests | NOT ESTABLISHED |
| Test execution for this work | NOT RUN |
| Independent qualification | NOT ESTABLISHED |
| AUD-ODR07-01..06 | OPEN / BLOCKED |
| Runs #2–#5 | UNCHANGED |
| HPR-02 | FAIL / BLOCKED |

**Conclusion:** this specification converts the traceability gaps into eight bounded test requirement groups, including positive, negative, concurrency, fault/recovery, telemetry, receipt and durability obligations. It does not resolve the normative choices needed to define their final oracles. The next safe gate is owner/normative decision closure and independent review of the test specification—not immediate test implementation.

No owner decision is made, no test code is changed, no test is run, and no qualification result is claimed.
