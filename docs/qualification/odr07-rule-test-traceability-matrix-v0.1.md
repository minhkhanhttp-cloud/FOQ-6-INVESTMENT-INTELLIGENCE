# ODR-07 Rule-to-Test Traceability Matrix v0.1

- Status: **DOCUMENTATION-ONLY / NON-NORMATIVE / NOT OWNER-APPROVED**
- Parent: PR #131 — ODR-07 Test Catalogue Source Reconstruction v0.1
- Source rule catalogue: PR #77 and PR #126; all V2-TERM identifiers remain design-only.
- Source scenarios: PR #78 O7-A01..A26.
- Source test catalogues: PR #73 HLV-01..30; PR #69 CLAV-01..25; PR #74 MIG-01..18.
- Implementation baseline: PR #67 branch `test/hpr02-schema-implementation-v0.1-clean`, inspected at `a141e0643a67c76a8456101be2b4d1d6266ca073`.
- HPR-02: **FAIL / BLOCKED**. No tests executed in this work.
- Scope: trace source invariant → candidate rule → candidate fields → catalogue case → O7-A scenario → source-inspected executable test → evidence status.
- Excluded: selecting O7-D01..D08, normative replacement, schema/validator/runtime/workflow/test changes, test execution, migration, filesystem/fixture/cleanup actions and qualification.

## 1. Interpretation and evidence labels

This matrix is a traceability proposal, not a new normative contract.

| Label | Meaning |
|---|---|
| EXACT | Source case tests substantially the same stated condition; textual overlap only. |
| PARTIAL | Related control exists, but does not establish the complete invariant. |
| CANDIDATE | Mapping is plausible but depends on an unresolved owner decision or normative definition. |
| NOT FOUND | No corresponding source case or executable test was identified in the inspected scope. |
| SOURCE-INSPECTED | Test function/code exists at the cited baseline; execution is not implied. |
| NOT RUN | No execution result was produced by this work. |
| BLOCKED | Required definition, approval, evidence or prerequisite is absent/ambiguous. |

Important distinctions:
- A catalogue case is not an executable test.
- An executable test is not an execution record.
- A passing unit test is not independent qualification or HPR-02 PASS.
- Existing v0.1 diagnostics are not V2-TERM diagnostics.
- Field names in PR #77/#126 are candidates unless the source explicitly identifies an existing v0.1 field.
- A mapping marked EXACT is exact only at the scenario-text layer, not proof of implementation or execution.

## 2. Authoritative source and revision inventory

| Layer | Source | Inspected revision | Authority/status |
|---|---|---|---|
| Lifecycle invariants and conflicts | PR #72, #75, #79 | Current Draft PR source branches | Draft; normative conflicts remain open |
| Rule catalogue | PR #77 and PR #126 | PR #77 head `eac3ffa4bf716ae280cc09cf66c8caa2724c4186`; PR #126 head `28782913fa9527d77fc67906ca597c22dc95efd9` | Design identifiers only |
| Adversarial scenarios | PR #78 | `9cdecf9433d09756358b6e0c4187258297cc0ef5` | Scenario design, not tests |
| HLV cases | PR #73 | `eb6af5592b91a3e5cfd248cf076f6d42a160c6f9` | Draft catalogue |
| CLAV cases | PR #69 | `91b11b898ac0ef202d4f8d9c9f1b9ee780366fbd` | Draft catalogue |
| MIG cases | PR #74 | `0782a1eaed3621691b5dd808f5c2944cb48b1347` | Draft migration catalogue |
| v0.1 implementation/tests | PR #67 | `a141e0643a67c76a8456101be2b4d1d6266ca073` | Existing synthetic implementation baseline |

All catalogue and design PRs above were inspected as Draft/open at the time of this reconstruction. No owner-approved normative baseline is established here.

## 3. Unified rule-to-test traceability

### 3.1 V2-TERM-01 — Exactly one accepted terminal receipt and correct run binding

- Source invariant: one run can have one accepted terminal outcome; terminal proof must bind to that run.
- Source conflict/finding: AUD-ODR07-02 (event/R/FINALIZED identity and commit model); AUD-ODR07-04 (idempotency/atomicity traceability); AUD-ODR07-05 (receipt integrity/provenance).
- Candidate fields/relationships: `receipt_id`, `run_id`, `finalization_id`, `finalization_receipt_id`, receipt reference in terminal event/final state. Exact schema representation depends on D03/D04/D07.
- Catalogue mapping:
  - HLV-17 (no finalization) **PARTIAL**; HLV-18 (two finalization events) **EXACT** for duplicate terminal event, not receipt identity.
  - CLAV-15 (finalization absent) **PARTIAL**; CLAV-18 (duplicate/conflicting terminal records) **EXACT** for duplicate terminal records.
  - MIG-14 (receipt does not bind Stage A digest) **PARTIAL** for receipt binding.
- O7-A mapping: A05, A06, A07, A08, A09, A10, A11, A12, A22, A23, A26 — primarily **PARTIAL** until receipt identity and commit model are defined.
- Existing v0.1 tests: `test_complete_synthetic_bundle_can_pass` adds one `run_finalized` event; `test_synthetic_open_bundle_is_blocked_without_mutation` checks missing finalization; `test_duplicate_event_id_fails` and sequence tests check event integrity. These do not enforce exactly one accepted R or run-bound receipt.
- Implementation status: candidate V2 rule **NOT IMPLEMENTED**; direct ODR-07 automated test **NOT FOUND**; execution **NOT RUN**.

### 3.2 V2-TERM-02 — Reject dispositive evidence after selected closure

- Source invariant: after the selected terminal boundary, no dispositive evidence may be appended or accepted; historical M/R must not be silently changed.
- Source conflict/finding: AUD-ODR07-01 (blanket post-FINALIZED prohibition vs telemetry allowance); AUD-ODR07-03 (boundary/sequence namespace); AUD-ODR07-04.
- Candidate fields/relationships: evidence stream ID, event ID/type, sequence, terminal receipt reference, closure boundary N, dispositive/non-dispositive classification. Exact names and event-domain rules depend on D01/D02/D05.
- Catalogue mapping:
  - HLV-19 **EXACT** for evidence flush after finalization.
  - CLAV-16 **EXACT** for dispositive event after finalization.
  - MIG-15 **EXACT** for v0.2 post-finalization dispositive event.
- O7-A mapping: A14 and A15 **EXACT** at scenario level; A17 **CANDIDATE** for evidence injection; A19 partial for later audit/history handling.
- Existing v0.1 tests: `test_complete_synthetic_bundle_can_pass` creates one terminal event, but no source-inspected test asserts that a later dispositive event is rejected. Sequence duplicate/gap/reorder tests only validate sequence integrity.
- Implementation status: v0.1 validator checks at least one `run_finalized` event but does not enforce this post-terminal rule; V2 rule **NOT IMPLEMENTED**; direct automated test **NOT FOUND**; execution **NOT RUN**.

### 3.3 V2-TERM-03 — Enforce selected isolated non-dispositive telemetry policy

- Source invariant: if owner permits post-finalization telemetry, it must be explicitly typed, non-dispositive, separately identified/ordered, excluded from M and unable to alter classification.
- Source conflict/finding: AUD-ODR07-01 and AUD-ODR07-03; O7-D01/D02 remain open.
- Candidate fields/relationships: telemetry stream/package ID, record type, sequence namespace, provenance, allow-list, non-dispositive classification, evidence-reference prohibition and incident identity. All remain candidate fields.
- Catalogue mapping:
  - HLV-28 **PARTIAL** for sequence authority over timestamps; HLV-29 **PARTIAL** for sequence integrity.
  - No direct CLAV or MIG telemetry isolation case identified.
- O7-A mapping: A16, A17, A18, A24, A25. These are scenario designs, not legacy catalogue tests.
- Existing v0.1 tests: `test_duplicate_event_sequence_fails` and `test_event_sequence_gap_fails` validate one event sequence; no test covers a separate telemetry namespace, allow-list, M exclusion or non-dispositive constraint.
- Implementation status: **NOT IMPLEMENTED / NOT FOUND / NOT RUN**. The rule must remain conditional on D01/D02; no telemetry option is selected here.

### 3.4 V2-TERM-04 — Validate authoritative R/event/FINALIZED relationship and prevent partial terminal success

- Source invariant: event, receipt R and FINALIZED must have one explicitly defined authoritative identity/relationship and no observable partial-success state.
- Source conflict/finding: AUD-ODR07-02; O7-D03 and D04.
- Candidate fields/relationships: `finalization_id`, terminal event ID (if retained), receipt ID, run ID, manifest ID/digest, commit identity, final state and provenance.
- Catalogue mapping:
  - HLV-17/18/20 **PARTIAL** (missing/duplicate terminal event and receipt digest mismatch).
  - CLAV-15/18/25 **PARTIAL** (missing/duplicate terminal record and durable closure).
  - MIG-14 **PARTIAL** (receipt-to-Stage-A binding).
- O7-A mapping: A05, A06, A11, A12, A22, A23, A26 — **PARTIAL**; no legacy case fully defines the event/R/state atomic identity model.
- Existing v0.1 tests: `test_complete_synthetic_bundle_can_pass` and `test_synthetic_open_bundle_is_blocked_without_mutation` exercise event presence only. No receipt record or atomic terminal relationship is tested.
- Implementation status: **NOT IMPLEMENTED / NOT FOUND / NOT RUN**.

### 3.5 V2-TERM-05 — Validate K, candidate equality, retry, conflict, concurrency and indeterminate commit recovery

- Source invariant: one accepted candidate has one stable idempotency identity K and one R; same candidate retries return the same R; conflicting candidates cannot replace it; unknown commit state remains BLOCKED.
- Source conflict/finding: AUD-ODR07-02/04; O7-D04 and D06.
- Candidate fields/relationships: K, request identity, candidate digest, run ID, M identity/digest, N or exact record-set boundary, digest profile, commit identity and accepted R.
- Catalogue mapping:
  - HLV-18 and CLAV-18 **PARTIAL** for duplicate terminal records only.
  - MIG-14/15 **NOT DIRECT** for K/retry semantics.
- O7-A mapping: A05–A10 and A26. These define retry, concurrent requests, conflicting candidates and stale workers; no equivalent complete legacy catalogue case found.
- Existing v0.1 tests: event ID/sequence duplicate tests do not test idempotency keys, candidate equality, concurrency, CAS or unknown commit recovery.
- Implementation status: **NOT IMPLEMENTED / NOT FOUND / NOT RUN**.

### 3.6 V2-TERM-06 — Verify exact M membership, N/record-set boundary and completeness

- Source invariant: the finalized manifest M must contain exactly the eligible evidence set under the selected boundary model; omissions and unauthorized inclusions must be detected.
- Source conflict/finding: AUD-ODR07-03; dependencies ODR-03/05/06; O7-D05.
- Candidate fields/relationships: evidence stream ID, record IDs, sequence, N, M ID/digest, membership inventory, terminal receipt reference, and telemetry sequence domain if applicable.
- Catalogue mapping:
  - HLV-21 **PARTIAL** (required artifact/decision omitted from closure); HLV-29 **PARTIAL** (sequence validity).
  - CLAV-17/22 **PARTIAL** (incomplete evidence inventory/required fixture omitted).
  - MIG-12 **PARTIAL** (required obligation missing).
- O7-A mapping: A03, A04, A12, A13, A14, A24, A25 — **PARTIAL**; no legacy catalogue defines exact membership through N.
- Existing v0.1 tests: `test_duplicate_event_sequence_fails`, `test_event_sequence_gap_fails`, `test_missing_artifact_reference_is_blocked` and `test_required_test_blocked_prevents_pass` cover local integrity/closure checks, not exact ODR-07 M/N semantics.
- Implementation status: **NOT IMPLEMENTED / NOT FOUND / NOT RUN**.

### 3.7 V2-TERM-07 — Verify R digest preimage, domain separation, non-circularity, provenance and identity bindings

- Source invariant: R must be independently verifiable, non-circular and bound to the correct run, M, N, K and accepted commit identity under an approved canonicalization/digest profile.
- Source conflict/finding: AUD-ODR07-05 and AUD-ODR07-02; O7-D03/D05/D06/D07; ODR-04 dependency.
- Candidate fields/relationships: receipt ID, run ID, M ID/digest, N or record-set boundary, K, commit identity, digest algorithm/profile, canonicalization profile, provenance reference, receipt digest and final-result reference as approved.
- Catalogue mapping:
  - HLV-20 **PARTIAL** for wrong manifest digest; HLV-13 **PARTIAL** for capture provenance, not receipt provenance.
  - CLAV-10/11 **PARTIAL** for fixture provenance/run identity; CLAV-25 **PARTIAL** for durable closure.
  - MIG-14 **PARTIAL** for Stage-A digest binding.
- O7-A mapping: A11, A12, A20, A21, A23 — mostly **PARTIAL**; A21 (circular digest) has **NO legacy catalogue case found**.
- Existing v0.1 tests: `test_valid_manifest_and_exact_bytes_pass`, `test_artifact_digest_mismatch_fails`, `test_detached_manifest_digest_mismatch_fails`, `test_duplicate_manifest_json_keys_fail` and `test_rfc8785_section_3_2_2_canonical_bytes` exercise checksum-manifest bytes/canonicalization. They do not validate a finalization receipt R, its non-circular preimage, domain separation or provenance chain.
- Implementation status: checksum/canonicalization primitives exist in v0.1 tests, but ODR-07 receipt rule **NOT IMPLEMENTED / NOT FOUND / NOT RUN**.

### 3.8 V2-TERM-08 — Validate M/R durability mapping and non-rewriting incident semantics

- Source invariant: M and R meet the owner-selected durability tier; later storage degradation creates a separate incident and cannot rewrite original closure.
- Source conflict/finding: AUD-ODR07-05; dependency ODR-02; O7-D08.
- Candidate fields/relationships: artifact ID, M/R identity, declared durability tier, failure model, platform/filesystem context, writer/tool identity, flush/sync result, read-back result, byte length/digest, incident record ID and link to original M/R.
- Catalogue mapping:
  - HLV-14..16 **PARTIAL** for flush/read-back/durability; HLV-19 for post-finalization flush ordering.
  - CLAV-12..14 and CLAV-25 **PARTIAL** for flush/checksum/closure.
  - MIG-06 **PARTIAL** for checksum without read-back; MIG-14/15 only adjacent to receipt/terminality.
- O7-A mapping: A01–A05, A12, A18–A23. A18 (post-finalization storage degradation and incident isolation) has **NO exact legacy case**; A22/A23 have only partial durability/recovery overlap.
- Existing v0.1 tests: `test_valid_manifest_and_exact_bytes_pass`, `test_missing_artifact_bytes_are_blocked`, `test_artifact_digest_mismatch_fails` and `test_detached_manifest_digest_mismatch_fails` validate bytes/digests. They do not prove flush/sync, read-back after crash, power-loss survival, or post-finalization incident isolation.
- Implementation status: checksum integrity is source-inspected; durability tier and incident rule **NOT IMPLEMENTED / NOT FOUND / NOT RUN**. V2-DUR-01/02 remain owned by ODR-02 and must not be duplicated as new TERM rules.

## 4. Existing v0.1 executable test inventory — relevance only

The following test functions were source-inspected in PR #67's `tests/hpr02_cross_record_validator_test.py`:

| Existing test function | Actual tested behavior | ODR-07 relationship |
|---|---|---|
| `test_synthetic_open_bundle_is_blocked_without_mutation` | Missing proof, checksum manifest and finalization event block; input not mutated | PARTIAL for missing terminal event only |
| `test_complete_synthetic_bundle_can_pass` | Synthetic complete bundle with one run_finalized event passes in-memory checks | PARTIAL; does not prove R/atomic commit |
| `test_duplicate_event_sequence_fails` | Duplicate event sequence rejected | PARTIAL for sequence integrity |
| `test_event_sequence_gap_fails` | Sequence gap rejected | PARTIAL for sequence integrity |
| `test_duplicate_event_id_fails` | Duplicate event ID rejected | PARTIAL for event identity only |
| `test_missing_artifact_reference_is_blocked` | Missing artifact reference blocks | PARTIAL for referenced evidence closure |
| `test_pass_claim_with_incomplete_evidence_is_downgraded` | Caller PASS downgraded when evidence incomplete | PARTIAL anti-false-PASS |
| `test_required_test_blocked_prevents_pass` | Required test not PASS prevents aggregate PASS | ADJACENT, not terminal protocol |
| `test_valid_manifest_and_exact_bytes_pass` | Checksum manifest and exact artifact bytes validate | PARTIAL integrity only |
| `test_missing_artifact_bytes_are_blocked` | Missing artifact bytes block | PARTIAL availability only |
| `test_artifact_digest_mismatch_fails` | Raw artifact digest mismatch fails | PARTIAL integrity only |
| `test_manifest_cannot_include_itself` | Self-inclusion in checksum manifest rejected | ADJACENT to non-circularity; not receipt R |
| `test_duplicate_manifest_json_keys_fail` | Duplicate JSON keys rejected | ADJACENT canonicalization input hygiene |
| `test_detached_manifest_digest_mismatch_fails` | Detached manifest digest mismatch fails | PARTIAL manifest integrity |
| `test_event_jsonl_rejects_truncated_final_record` | Truncated final JSONL record rejected | ADJACENT record integrity |
| `test_event_jsonl_rejects_duplicate_keys` | Duplicate keys in event JSONL rejected | ADJACENT canonicalization input hygiene |
| `test_rfc8785_section_3_2_2_canonical_bytes` | RFC8785 canonical byte vector | ADJACENT digest profile primitive |

**Finding:** no source-inspected v0.1 test function directly tests the complete V2-TERM-01..08 contract. Some low-level primitives are reusable evidence inputs, but they do not close ODR-07.

## 5. Source invariant / finding crosswalk

| Source invariant / audit finding | Candidate rule(s) | Required catalogue coverage | Current disposition |
|---|---|---|---|
| Exactly one accepted terminal outcome; R/run identity | TERM-01, TERM-04 | Missing/duplicate R; event/R/state mismatch | PARTIAL; no direct executable test |
| No dispositive evidence after closure | TERM-02 | HLV-19, CLAV-16, MIG-15; O7-A14/15 | Catalogue EXACT; executable test NOT FOUND |
| Telemetry separate and non-dispositive | TERM-03 | O7-A16/17/18/24/25 | Legacy catalogue gaps |
| Atomic relationship/commit and crash recovery | TERM-04, TERM-05 | O7-A05..A10/A22/A23/A26 | Legacy catalogue gaps |
| Exact M membership and N completeness | TERM-06 | O7-A03/04/12/13/14 | Partial legacy closure/sequence cases |
| Receipt digest/provenance/non-circularity | TERM-07 | O7-A11/12/20/21/23 | Partial; circular digest absent |
| M/R durability and incident isolation | TERM-08 + DUR-01/02 | HLV-14..16; CLAV-12..14/25; O7-A18/22/23 | Partial integrity/durability catalogue only |

## 6. Traceability gaps and required evidence

Before any implementation or qualification claim, the following artifacts are required:

1. **Normative rule baseline:** approved source clause for each TERM rule, including selected D01..D08 options and dependencies. Until then, rules remain candidate labels.
2. **Typed catalogue registry:** suite ID, source PR/revision, case ID/version, scenario, expected disposition, required/optional status, owner approval and rule/invariant references.
3. **Case-level test implementation map:** exact test path, function or parameter ID, test data/fixture identity, validator diagnostic or observable result, and source revision.
4. **Positive and negative tests:** at least one valid terminal commit path and adversarial negative/blocked paths for each approved invariant; tests must not infer success from missing records.
5. **Execution evidence:** exact commit, command, runtime/platform, dependency lock, environment, raw result, exit code and retained artifacts.
6. **Independent review:** reviewer identity, reviewed artifact hashes, scope, findings and disposition.
7. **Durability evidence:** platform-specific proof for the selected ODR-02/D08 failure model; CI digest checks are not power-loss qualification.

No tests were run or changed as part of this matrix.

## 7. Governance status

| Item | Status |
|---|---|
| V2-TERM-01..08 | CANDIDATE / NOT IMPLEMENTED |
| V2-DUR-01/02 | ODR-02-owned / NOT IMPLEMENTED |
| O7-D01..D08 | OPEN / NOT SELECTED |
| HLV/CLAV/MIG catalogues | SOURCE-INSPECTED / DRAFT |
| O7-A01..A26 | SCENARIO-DESIGN / NOT EXECUTABLE EVIDENCE |
| v0.1 unit tests | SOURCE-INSPECTED / NOT RUN BY THIS WORK |
| ODR-07 direct automated test coverage | NOT ESTABLISHED |
| AUD-ODR07-01..06 | OPEN / BLOCKED |
| Runs #2–#5 | UNCHANGED |
| HPR-02 | FAIL / BLOCKED |

**Conclusion:** this matrix now connects all eight proposed ODR-07 rule IDs to source invariants, candidate fields, exact legacy catalogue cases where justified, O7-A scenarios and the existing v0.1 test functions. It also exposes the critical gap: no inspected executable test directly validates the full ODR-07 terminal protocol. Catalogue overlap and low-level checksum/sequence tests must not be promoted into a claim of ODR-07 coverage.

No owner option is selected. No normative text is replaced. No implementation, test execution, migration, qualification or HPR-02 PASS is authorized or claimed.
