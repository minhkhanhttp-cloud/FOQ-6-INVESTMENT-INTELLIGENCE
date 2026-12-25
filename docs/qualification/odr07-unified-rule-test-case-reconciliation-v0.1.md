# ODR-07 Unified Rule & Test Case Reconciliation v0.1

- Status: **DOCUMENTATION-ONLY / NON-NORMATIVE / NOT OWNER-APPROVED**
- Parent: PR #129 — Source-to-Evidence Traceability Audit v0.1
- HPR-02: **FAIL / BLOCKED**
- Execution: **NOT RUN**. This reconciliation did not execute tests or qualification.
- Scope: reconcile proposed ODR-07 validator rule IDs and map each finding to source-inspected v0.1 tests, candidate HLV/MIG/CLAV families, and O7-A adversarial scenarios.
- Excluded: owner decisions, normative replacements, schema/validator/runtime/workflow/test changes, migration, filesystem/fixture/cleanup operations, qualification, and changes to Runs #2–#5.

## 1. Executive result

The current documents can be reconciled into a **candidate eight-rule ODR-07 catalogue**, but not into an implemented validator:

- PR #77 defines V2-TERM-01..03 as proposed v0.2 gates.
- PR #126 extends that proposal with V2-TERM-04..08 and explicitly says they are not implemented.
- PR #77 also defines V2-DUR-01/02 under ODR-02; PR #126 links those rules to O7-D08.
- The HLV/MIG/CLAV identifiers are candidate test-family references in review documents. The inspected PR #67 baseline tree contains no HLV/MIG/CLAV catalogue files. They must not be reported as existing executable test IDs.
- The inspected PR #67 baseline does contain actual Python test functions in `tests/hpr02_cross_record_validator_test.py`, `tests/hpr02_checksum_manifest_validator_test.py`, and `tests/hpr02_schema_validator_test.py`. These are v0.1 implementation tests, not ODR-07 v0.2 acceptance tests.
- O7-A01..A26 are adversarial scenario IDs in PR #78, not evidence that matching automated tests exist or have run.

**No ODR-07 rule is implemented or qualified by this document. No finding is closed.**

## 2. Inspected source baseline

### 2.1 PR and document revisions

| Source | Ref / head | Inspected artifact |
|---|---|---|
| PR #67 | `a141e0643a67c76a8456101be2b4d1d6266ca073` | HPR-02 v0.1 schema/validator/test implementation baseline. |
| PR #72 | `307eed3019fc938627f716562c4b1d3ce884487e` | Lifecycle State-Machine Blueprint v0.1. |
| PR #75 | `d023939bf6314a0ccc1f650af5a248e744b05a86` | Normative Evidence Contract Draft v0.1. |
| PR #76 | `16cadf223a2759039277b673c711dc13dd4961c1` | Owner Decision Register v0.1. |
| PR #77 | `eac3ffa4bf716ae280cc09cf66c8caa2724c4186` | Field Traceability, Validator Rule Traceability, Decision Impact and consistency artifacts. |
| PR #78 | `9cdecf9433d09756358b6e0c4187258297cc0ef5` | O7-A01..A26 adversarial scenarios. |
| PR #79 | `db8b6e471bfdd4b9f04c7e60e3c4529187b3f9fa` | AUD-ODR07-01..06 cross-document findings. |
| PR #80 | `915e7fe256afa8945caa0bcfe0cb99778698a187` | O7-D01..D08 decision alternatives. |
| PR #126 | `28782913fa9527d77fc67906ca597c22dc95efd9` | Proposed normative replacement and V2-TERM-04..08 expansion. |
| PR #127 | `2af30d6e1a9a4e743eb0d169f5affe5288f2d259` | Decision feasibility review. |
| PR #128 | `60db4a15b3e249270df2e82d8dce8ee72cbac4ef` | Evidence closure matrix. |
| PR #129 | `eb6f11071832a7f240f829ade13b743685ac10fc` | Source-to-evidence traceability audit. |

### 2.2 Baseline source files verified

PR #67 branch tree contains:
- `schemas/hpr02/evidence/v0.1/event.schema.json`
- `schemas/hpr02/evidence/v0.1/final-result.schema.json`
- `tests/hpr02_cross_record_validator_test.py`
- `tests/hpr02_checksum_manifest_validator_test.py`
- `tests/hpr02_schema_validator_test.py`
- `tools/hpr02_cross_record_validator.py`
- `tools/hpr02_checksum_manifest_validator.py`

The inspected tree did **not** contain HLV/MIG/CLAV catalogue files. The PR #77 review document itself cautions that HLV/MIG/CLAV references are candidate catalogue families and are not asserted to have been executed or independently revalidated.

## 3. Reconciled candidate rule catalogue

This table is the proposed single ODR-07 rule namespace for review. It preserves the original PR #77 identifiers and adds PR #126's proposed extensions without representing any of them as implemented.

| Rule ID | Origin/status | Consolidated responsibility | Inputs / required proof | Decision dependencies |
|---|---|---|---|---|
| V2-TERM-01 | PR #77 proposed; not implemented | Exactly one accepted terminal receipt, correct run binding and receipt uniqueness. | Run identity; accepted R identity; authoritative terminal state/commit reference. | D03, D04, D07 |
| V2-TERM-02 | PR #77 proposed; not implemented | Reject dispositive evidence after the selected closure boundary. | Selected evidence domain; closure boundary N / M membership; record classification. | D01, D02, D05 |
| V2-TERM-03 | PR #77 proposed; not implemented | Validate only the owner-selected isolated, non-dispositive telemetry policy. | Telemetry/package identity; stream/sequence namespace; type allow-list; exclusion from M and classification. | D01, D02 |
| V2-TERM-04 | PR #126 new proposal; not implemented | Validate authoritative R/event/FINALIZED identity relationship and prevent observable partial terminal success. | Terminal event identity if retained; receipt identity; final state; commit/linearization proof. | D03, D04 |
| V2-TERM-05 | PR #126 new proposal; not implemented | Validate idempotency K, candidate equality, retry, conflict, concurrency and indeterminate commit recovery. | K; run; M identity/digest; N or record-set identity; commit status; accepted R. | D04, D06 |
| V2-TERM-06 | PR #126 new proposal; not implemented | Validate exact manifest membership, boundary N/record-set and completeness. | Evidence stream identity; record IDs; M inventory/digest; N; observer and inventory completeness proof. | D05; ODR-03; ODR-06 |
| V2-TERM-07 | PR #126 new proposal; not implemented | Validate R digest preimage, domain separation, non-circularity, provenance and identity bindings. | Versioned digest profile; explicit included/excluded fields; run/M/N/K/commit references as selected; provenance evidence. | D03, D05, D06, D07; ODR-04; ODR-05 |
| V2-TERM-08 | PR #126 new proposal; not implemented | Validate selected M/R durability mapping and ensure incident handling does not rewrite historical closure. | M/R artifact identities; approved tier/failure model; durability receipts; incident linkage; immutable original M/R. | D08; ODR-02 |
| V2-DUR-01/02 | PR #77 proposed ODR-02 rules; not implemented | Enforce selected tier-specific durability and bind proof to artifact identity, storage boundary and tier. | Flush operation/result; read-back; platform/tool; failure model; artifact length/digest; approved tier. | ODR-02; D08 |

### 3.1 Rule boundaries and no-double-counting

1. **TERM-01 versus TERM-04:** TERM-01 checks uniqueness and binding of accepted R. TERM-04 checks the authoritative relationship between receipt, terminal event, final state and commit point. A receipt record can be unique while the state/receipt pair is still observably inconsistent.
2. **TERM-02 versus TERM-06:** TERM-02 rejects post-boundary dispositive activity. TERM-06 establishes what is inside M and whether the set through N is complete. A post-boundary rejection rule cannot prove that M omitted no eligible record.
3. **TERM-03 versus TERM-02:** TERM-03 validates the selected telemetry exception boundary; TERM-02 protects dispositive closure. Telemetry cannot be accepted merely because its event type is unfamiliar or marked non-dispositive.
4. **TERM-05 versus TERM-01:** TERM-05 resolves retries/conflicts and the accepted candidate identity; TERM-01 enforces one accepted terminal receipt. Neither alone proves atomic storage behavior.
5. **TERM-07 versus TERM-05:** TERM-05 compares retry candidate identity; TERM-07 proves the selected receipt digest/provenance binding. Digest equality is not a substitute for provenance.
6. **TERM-08 versus V2-DUR-01/02:** TERM-08 applies the approved M/R durability mapping and incident immutability policy; DUR-01/02 establish the tier-specific artifact proof. Do not duplicate durability checks under two rule owners.
7. **Unknown commit state:** must remain BLOCKED; never infer success or mint a replacement receipt automatically.
8. **Owner decisions:** until D01..D08 are selected, conditional behavior remains unresolved. No option is selected by this reconciliation.

## 4. Field-to-rule reconciliation

All fields below are candidate names from PR #77/PR #126. None is a frozen v0.2 schema field.

| Rule | Existing v0.1 input surface | Candidate v0.2 fields / relationships | Missing contract detail |
|---|---|---|---|
| TERM-01 | Event `run_id`, `event_id`, `sequence`, `event_type=run_finalized`; Final Result `run_id`, `classification` | Receipt `receipt_id`, `run_id`, `pre_finalization_manifest_digest`, `closed_through_sequence`, `final_result_ref`, `receipt_digest` | Accepted receipt identity, uniqueness scope, exact relationship to terminal event/state. |
| TERM-02 | Event `sequence`, `event_type`; ordered event list | Evidence stream ID; record type/disposition; N; M membership inventory | Dispositive classification source, late-arrival behavior, stream identity and ordering. |
| TERM-03 | Event envelope and `event_type` | `telemetry_stream_id` or telemetry package identity; separate sequence domain; allow-list | D01/D02 choice, namespace, cross-domain references, package/run linkage and storage boundary. |
| TERM-04 | Existing Final Result and `run_finalized` event | `finalization_id`; terminal event ID; receipt ID; commit identity/marker; authoritative terminal state | Linearization point, all-or-nothing visibility, recoverable protocol if no single transaction. |
| TERM-05 | No v0.1 K/commit identity contract | K; request identity; candidate digest; M ID/digest; N; commit identity; accepted R | Key uniqueness scope, equality predicate, retention, key reuse, concurrency and stale-worker semantics. |
| TERM-06 | Event `sequence`; Checksum Manifest artifact inventory | Evidence stream ID; record IDs; N; M ID/digest; membership inventory and completeness proof | Exact membership predicate, observer completeness, inventory completeness, gaps/duplicates/late eligible records. |
| TERM-07 | Existing checksum digest envelope is raw-file SHA-256; v0.1 canonicalization pin | Receipt digest algorithm/profile; canonicalization profile; explicit digest preimage; provenance reference; M/K/commit bindings | Domain separation, non-circular field exclusion, signature/authenticity if selected, canonical bytes and version pin. |
| TERM-08 | Checksum Manifest identity/digest; no receipt tier proof in v0.1 | M/R durability tier, failure model, flush/read-back proof, platform/tool identity; incident ID/link | Whether M/R share tier, retention/availability requirements, incident policy and immutable historical identity. |

## 5. Test inventory: what actually exists versus what is proposed

### 5.1 Source-inspected v0.1 Python tests

The following test function names were read from PR #67 branch `test/hpr02-schema-implementation-v0.1-clean`. They are **source-inspected**, not newly executed by this reconciliation.

| Existing test function | Verified relevance | ODR-07 coverage limit |
|---|---|---|
| `test_synthetic_open_bundle_is_blocked_without_mutation` | Missing finalization event is BLOCKED. | Does not test duplicate terminal event or receipt. |
| `test_complete_synthetic_bundle_can_pass` | One synthetic `run_finalized` event can be part of a passing v0.1 bundle. | Does not prove receipt, atomic commit or v0.2 finality. |
| `test_duplicate_event_sequence_fails` | Duplicate event sequence rejected. | Does not define evidence/telemetry sequence namespaces or N. |
| `test_event_sequence_gap_fails` | Event sequence gap rejected. | Does not prove M completeness or eligible-record inclusion. |
| `test_duplicate_event_id_fails` | Duplicate event identity rejected. | Does not prove terminal receipt uniqueness. |
| `test_missing_artifact_reference_is_blocked` | Missing artifact reference blocks. | Does not validate M/R receipt binding. |
| `test_pass_claim_with_incomplete_evidence_is_downgraded` | Incomplete evidence cannot retain caller PASS. | Does not prove terminal commit or receipt integrity. |
| `test_required_test_blocked_prevents_pass` | Required test blocker prevents PASS. | Not a finalization protocol test. |
| `test_valid_manifest_and_exact_bytes_pass` | Checksum manifest and exact raw bytes validate. | Digest integrity only; no flush/crash/power-loss durability. |
| `test_missing_artifact_bytes_are_blocked` | Missing artifact bytes are BLOCKED. | Does not prove receipt retrieval/recovery. |
| `test_artifact_digest_mismatch_fails` | Raw artifact digest mismatch fails. | Does not validate receipt digest or provenance. |
| `test_manifest_cannot_include_itself` | Checksum manifest self-inclusion is rejected. | Not a receipt non-circularity/domain-separation proof. |
| `test_duplicate_manifest_json_keys_fail` | Duplicate JSON object keys rejected in checksum input. | Does not establish approved v0.2 canonicalization profile for R. |
| `test_detached_manifest_digest_mismatch_fails` | Detached checksum-manifest digest mismatch fails. | Not an M/R terminal commit proof. |
| `test_event_jsonl_rejects_truncated_final_record` | Truncated JSONL final record rejected. | Not a crash-safe atomic finalization test. |
| `test_event_jsonl_rejects_duplicate_keys` | Duplicate event JSON keys rejected. | Not telemetry injection/namespace validation. |
| `test_rfc8785_section_3_2_2_canonical_bytes` | v0.1 canonicalization vector. | Does not approve v0.2 receipt canonicalization or library pin. |

### 5.2 Existing diagnostic coverage observed in v0.1

The inspected cross-record validator currently checks:
- Event ID uniqueness.
- Event sequence integer validity, duplicate sequence, ordering and gaps.
- Presence of at least one `run_finalized` event.
- Same-run/artifact reference and checksum-manifest references.
- It does **not** require exactly one `run_finalized` event.
- It does **not** reject dispositive records after the finalization event as a terminality rule.
- It does **not** validate a finalization receipt, K, commit identity, M boundary, telemetry stream or receipt provenance.

The checksum-manifest validator verifies raw-byte digest/length, manifest identity, supported digest envelope, path constraints and detached manifest digest. Its source explicitly distinguishes byte identity from artifact provenance. It does not prove flush/sync, read-back under an approved durability tier, crash survival or power-loss survival.

### 5.3 Candidate test families and scenario IDs

| Identifier group | Where verified | Status |
|---|---|---|
| HLV-17..21; HLV-14..16; HLV-19 | References in PR #77/PR #126 analysis | Candidate catalogue family references only; exact catalogue files not found in inspected PR #67 tree. |
| CLAV-14..18; CLAV-25 | References in PR #77/PR #126 analysis | Candidate catalogue family references only; exact catalogue files not found in inspected PR #67 tree. |
| MIG-14/15 | References in PR #77/PR #126 analysis | Candidate migration-family references only; exact catalogue files not found in inspected PR #67 tree. |
| O7-A01..A26 | PR #78 adversarial matrix | Scenario IDs with expected safe behavior; not proof of automated implementation or execution. |

**Naming rule:** do not assign an O7-A case an HLV/MIG/CLAV ID until the authoritative catalogue is located or separately approved. Do not create a synthetic crosswalk that implies a one-to-one mapping that the sources do not establish.

## 6. Finding-by-finding acceptance oracle

| Finding | Candidate rules | O7-A scenario references | Existing v0.1 tests that provide only partial support | Missing case-level tests / proof |
|---|---|---|---|---|
| AUD-ODR07-01 telemetry policy | TERM-02, TERM-03 | A14..A18, A24, A25 | Sequence gap/duplicate tests only establish one ordered event stream. | Selected A/B/C telemetry policy; isolated namespace; allow-list; evidence injection rejection; collision and clock-skew tests. |
| AUD-ODR07-02 atomic terminal identity | TERM-01, TERM-04, TERM-05, TERM-08 | A01..A12, A22, A23, A26 | Missing final event BLOCKED; one final event can be accepted in a synthetic v0.1 bundle. | Duplicate R; event/R/state partial visibility; crash at each write; commit unknown; concurrent winner/loser; recovery and lost acknowledgement. |
| AUD-ODR07-03 boundary N/M membership | TERM-02, TERM-06 | A03..A04, A12..A15, A24..A25 | Sequence duplicate/gap/reorder checks; artifact inventory tests. | N−1/N/N+1; exact membership; omission at/below N; late eligible record; record above N; observer/inventory completeness. |
| AUD-ODR07-04 idempotency K | TERM-01, TERM-05 | A05..A10, A26 | No direct v0.1 K test identified. | Same K/same candidate; same K/changed candidate; different K/same candidate; concurrency; stale worker; exactly one accepted R. |
| AUD-ODR07-05 receipt integrity/provenance/durability | TERM-01, TERM-07, TERM-08, DUR-01/02 | A11..A13, A20..A23 | Raw checksum exact-byte, digest mismatch, manifest self-inclusion, duplicate-key and detached-digest tests. | Receipt digest preimage; domain separation; non-circularity; wrong-run provenance; M/R durability tiers; crash/restart retrieval. |
| AUD-ODR07-06 v0.1/v0.2 compatibility | TERM-01..08 with versioned dispatch | A19 plus future versioned regression cases | v0.1 schema/canonicalization tests provide a baseline only. | v0.1 immutable regression; v0.2 strict behavior; unknown-version disposition; no silent reinterpretation; Runs #2–#5 identity comparison. |

### 6.1 Required oracle convention

For each future executable case, the test record must state:
- exact source invariant and selected O7-D decision;
- rule ID and rule version;
- schema/record version;
- exact input records and mutation;
- preconditions and observation boundary;
- expected disposition (**PASS**, **FAIL**, or **BLOCKED**) and why;
- exact test function/case ID and implementation revision;
- retained result/log/artifact identity and independent reviewer.

Expected outcome guidance:
- Missing or unavailable proof / unknown commit state / incomplete observer coverage → **BLOCKED**.
- Proven invariant violation, contradictory identity, unauthorized inclusion or mutation → **FAIL**.
- **PASS** only when the selected invariant is fully proved; a passing individual rule/test is not HPR-02 qualification PASS.

## 7. Required catalogue reconciliation changes — documentation only

Before implementation authorization, the following documents should be reconciled in one controlled update:

1. PR #77 Validator Rule Traceability: retain TERM-01..03 and add the exact approved responsibilities of TERM-04..08; keep V2-DUR-01/02 owned by ODR-02.
2. PR #77 Field Traceability: map each candidate field to one rule, one source clause and an explicit status (EXISTS-v0.1 / REUSE-v0.1 / PROPOSED-v0.2).
3. PR #126 Rule Catalogue: retain the eight proposed TERM IDs, resolve overlap with DUR-01/02, and define input/output/outcome boundaries.
4. PR #78 Adversarial Matrix: retain O7-A01..A26 as scenario IDs; add exact test function mapping only after authoritative catalogue/test cases exist.
5. HLV/MIG/CLAV source: locate or formally create/approve the actual catalogue documents in a separately scoped documentation step; until then mark all such references CANDIDATE / NOT LOCATED.
6. Test evidence register: separate source-inspected test existence from execution result and qualification artifact.

No source file, schema, validator, workflow or test file was changed by this PR.

## 8. Owner decisions still required

No owner choice is made here. The following remain OPEN / NOT SELECTED:
- D01 post-finalization policy.
- D02 telemetry boundary.
- D03 event/R/FINALIZED identity model.
- D04 atomic commit guarantee.
- D05 N and M membership.
- D06 idempotency K.
- D07 receipt R field/integrity/provenance model.
- D08 M/R durability and incident policy.
- Dependencies ODR-02..06 and ODR-08 remain governed by their own decision records.

Owner approval is required before normative choices are frozen. Approval of this documentation-only reconciliation would not authorize implementation or test execution.

## 9. Final disposition

| Item | Status |
|---|---|
| Candidate unified ODR-07 rule namespace | DOCUMENTED; NOT APPROVED |
| V2-TERM-01..03 | Proposed in PR #77; not implemented |
| V2-TERM-04..08 | Proposed in PR #126; not implemented |
| V2-DUR-01/02 | Proposed under ODR-02; not implemented |
| Existing v0.1 test functions | Source-inspected on PR #67 branch; no tests run by this work |
| HLV/MIG/CLAV exact catalogues | NOT LOCATED in inspected PR #67 tree; candidate references only |
| O7-A01..A26 | Scenario matrix only; not evidence of automated tests |
| AUD-ODR07-01..06 | OPEN / BLOCKED |
| O7-D01..D08 | OPEN / NOT SELECTED |
| Test execution / qualification | NOT RUN |
| Runs #2–#5 | UNCHANGED |
| HPR-02 | FAIL / BLOCKED |

**Conclusion:** the eight-rule candidate catalogue is now structurally reconcilable, but the test layer is not yet case-complete. The next safe step is to locate/establish the authoritative HLV/MIG/CLAV catalogues and build a precise case-to-rule mapping, while keeping all owner choices open. No implementation or qualification claim follows from this document.
