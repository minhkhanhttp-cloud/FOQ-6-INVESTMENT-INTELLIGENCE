# ODR-07 Source-to-Evidence Traceability Audit v0.1

- Status: **DOCUMENTATION-ONLY TRACEABILITY AUDIT — NON-NORMATIVE / NOT APPROVED**
- Parent: PR #128 — ODR-07 Evidence Closure & Audit Finding Resolution Matrix v0.1
- Audit sources: PR #72, #75, #76, #77, #78, #79, #80, #126, #127, #128
- HPR-02: **FAIL / BLOCKED**
- Execution: **NOT RUN**; no test or qualification evidence is created by this audit.
- Scope: bidirectional traceability from AUD-ODR07-01..06 through source sections, candidate fields, proposed validator rules and candidate test references.
- Excluded: owner decisions, normative source changes, schema/validator/runtime/workflow/test changes, migration, filesystem/fixture/cleanup activity and qualification.

## 1. Audit method and evidence labels

This audit inspected the current PR heads and read the relevant documents, including the PR #77 field-traceability, validator-rule-traceability and cross-matrix review artifacts, the PR #78 adversarial matrix, the PR #79 audit, and PR #128 closure matrix.

Traceability labels:

- **DIRECT:** the source explicitly names the same requirement, field, rule or case.
- **PARTIAL:** a related field/rule/case exists but does not prove the full criterion.
- **CANDIDATE:** proposed design identifier or test family; not implemented or executed.
- **GAP:** no sufficiently specific source-to-proof link was found in the inspected documents.
- **NOT RUN:** execution evidence does not exist in the inspected audit record.

Important distinctions:
- A source section is a statement of intent, not proof of runtime behavior.
- A proposed field or V2 rule is not an implemented validator.
- A test family or adversarial scenario is not an exact test-case mapping unless the expected result and claim are explicitly tied.
- A defined test is not an executed test; PR #79 records execution NOT RUN and PR #78 marks its adversarial cases NOT RUN.
- The audit is based on the listed PR heads; it does not claim to have audited unlisted branches or uncommitted local work.

## 2. Source inventory and revision baseline

| PR | Artifact | Inspected head | Traceability role |
|---|---|---|---|
| #72 | `hpr02-cleanup-lifecycle-state-machine-blueprint-v0.1.md` | `307eed3019fc938627f716562c4b1d3ce884487e` | Lifecycle transitions and terminality wording. |
| #75 | `hpr02-evidence-v0.2-normative-contract-draft-0.1.md` | `d023939bf6314a0ccc1f650af5a248e744b05a86` | Proposed evidence/receipt contract. |
| #76 | `hpr02-owner-decision-register-v0.1.md` | `16cadf223a2759039277b673c711dc13dd4961c1` | Owner choices and OPEN status. |
| #77 | `hpr02-v02-decision-to-schema-field-traceability-0.1.md`; `hpr02-v02-validator-rule-traceability-0.1.md`; `hpr02-v02-decision-impact-matrix-0.1.md`; `hpr02-v02-cross-matrix-consistency-review-0.1.md` | `eac3ffa4bf716ae280cc09cf66c8caa2724c4186` | Candidate field/rule/test-family crosswalks and known gaps. |
| #78 | `odr07-adversarial-finalization-matrix-0.2.md` | `9cdecf9433d09756358b6e0c4187258297cc0ef5` | O7-A01..A26 expected adversarial outcomes. |
| #79 | `odr07-cross-document-consistency-audit-0.1.md` | `db8b6e471bfdd4b9f04c7e60e3c4529187b3f9fa` | AUD-ODR07-01..06 findings; execution NOT RUN. |
| #80 | `odr07-protocol-decision-table-0.1.md` | `915e7fe256afa8945caa0bcfe0cb99778698a187` | O7-D01..D08 alternatives; OPEN / NOT SELECTED. |
| #126 | `odr07-decision-impact-normative-replacement-matrix-v0.1.md` | `28782913fa9527d77fc67906ca597c22dc95efd9` | Candidate impact and extended proposed rule IDs. |
| #127 | `odr07-decision-consistency-option-feasibility-review-v0.1.md` | `2af30d6e1a9a4e743eb0d169f5affe5288f2d259` | Feasibility and dependency analysis. |
| #128 | `odr07-evidence-closure-audit-finding-resolution-matrix-v0.1.md` | `60db4a15b3e249270df2e82d8dce8ee72cbac4ef` | Closure evidence criteria. |

All listed PRs were OPEN/DRAFT at the time of this audit. Their mergeable state does not imply approval or normative authority.

## 3. Bidirectional finding traceability

### AUD-ODR07-01 — Telemetry allowance versus terminality

| Layer | Existing reference | Trace result |
|---|---|---|
| Source requirement | PR #72 §6; PR #75 terminality/telemetry clauses; PR #76 ODR-07; PR #78 definitions and O7-I05/I08, O7-A14..A18/A24/A25; PR #79 finding 01 | **DIRECT but conflicting** — strict same-run prohibition and isolated telemetry proposals coexist. |
| Candidate fields | PR #77 field traceability §ODR-07: Event `sequence`, `event_type=run_finalized`; proposed `finalization_receipt_id`, `closed_through_sequence`; proposed `telemetry_stream_id` / package identity | **PARTIAL** — no final selected stream/package schema, namespace contract or allow-list. |
| Candidate validator rules | PR #77 validator traceability §ODR-07: V2-TERM-01..03 | **PARTIAL** — rule 03 allows typed non-dispositive telemetry, but no complete identity/namespace/exclusion rule is specified there. PR #126 later proposes V2-TERM-04 and V2-TERM-06; those additions are not yet reconciled into the PR #77 validator catalogue. |
| Candidate tests | PR #77 decision impact ODR-07: HLV-17..21, especially HLV-18/19; CLAV-14..18, especially CLAV-16/18; MIG-14/15. PR #78: O7-A14..A18, A24, A25 | **PARTIAL** — scenario coverage exists, but no one-to-one mapping from each acceptance criterion to exact case ID, input, oracle and artifact. |
| Evidence status | PR #79 execution NOT RUN; PR #78 cases NOT RUN | **NOT RUN**. |

**Trace gap:** the chosen telemetry policy, stream identity, sequence namespace, membership exclusion and unknown-type rejection must be one contract. A label saying “telemetry” is not a mechanical boundary.

### AUD-ODR07-02 — Atomic terminal identity and commit

| Layer | Existing reference | Trace result |
|---|---|---|
| Source requirement | PR #72 Stage B event-then-receipt description; PR #75 receipt/terminal outcome clauses; PR #78 Stage B and O7-I01..I04/O7-A01..A12/A22/A23/A26; PR #79 finding 02 | **DIRECT but inconsistent/incomplete** — sequential description conflicts with one logical committed outcome unless a transaction/recovery model is added. |
| Candidate fields | PR #77 field traceability §ODR-07: proposed receipt `receipt_id`, `run_id`, `pre_finalization_manifest_digest`, `closed_through_sequence`, `final_result_ref`, `receipt_digest` | **PARTIAL** — receipt fields do not themselves define atomic visibility, commit marker, fencing or recovery state. |
| Candidate validator rules | PR #77 V2-TERM-01..03; PR #126 proposed V2-TERM-04 (terminal identity/partial success) and V2-TERM-05 (K/retry/conflict/concurrency/recovery) | **GAP / CROSS-DOCUMENT DRIFT** — PR #77 validator rule catalogue does not yet contain the later TERM-04/05 proposals as reconciled, versioned entries. No implementation is claimed. |
| Candidate tests | PR #78 O7-A01..A12, A22, A23, A26; PR #77 HLV-17..21 / CLAV-14..18 / MIG-14/15 family references | **PARTIAL** — adversarial scenarios cover many windows, but exact crash point, storage operation, expected observer result and evidence artifact are not linked one-to-one. |
| Evidence status | PR #78/79 explicitly NOT RUN | **NOT RUN**. |

**Trace gap:** there is no inspected evidence naming the actual storage substrate and proving atomic uniqueness/CAS or a recoverable commit protocol. A logical design statement is not storage proof.

### AUD-ODR07-03 — Closure boundary N and M membership

| Layer | Existing reference | Trace result |
|---|---|---|
| Source requirement | PR #72 `last_pre_finalization_sequence`; PR #77 `closed_through_sequence`; PR #78 N definition and O7-A12..A15/A24; PR #79 finding 03 | **DIRECT terminology conflict / PARTIAL semantics**. |
| Candidate fields | PR #77 proposed `closed_through_sequence`, pre-finalization manifest digest, receipt fields; PR #126 candidate field impact | **PARTIAL** — no selected stream identity, exact membership predicate, gap/late-record semantics or authoritative inventory field. |
| Candidate validator rules | PR #77 V2-TERM-02/03; PR #126 V2-TERM-06 (M membership/N) | **GAP / CROSS-DOCUMENT DRIFT** — extended rule is candidate-only and not integrated into PR #77's rule catalogue. |
| Candidate tests | PR #78 O7-A12..A15, A24/A25; PR #77 HLV-17..21 and CLAV-14..18 family mapping | **PARTIAL** — no explicit exact case matrix for N−1/N/N+1, missing/duplicate sequence, out-of-order record, late eligible record, empty inventory and sequence/inventory mismatch. |
| Evidence status | PR #79 NOT RUN | **NOT RUN**. |

**Trace gap:** the evidence stream cannot prove its own completeness. The exact membership contract must cross-reference ODR-03 observation coverage and ODR-06 inventory completeness.

### AUD-ODR07-04 — Idempotency K and uniqueness

| Layer | Existing reference | Trace result |
|---|---|---|
| Source requirement | PR #78 definitions of K and “exactly once” scope; O7-A05..A10/A26; PR #79 finding 04 | **DIRECT at design level**. |
| Candidate fields | PR #77 field traceability does not establish a fully specified K, candidate equality predicate, key scope and accepted-commit identity; PR #126 proposes K-related field impact | **GAP / PARTIAL**. |
| Candidate validator rules | PR #77 V2-TERM-01..03 do not establish key uniqueness, same-key/same-candidate equality, conflict or concurrency; PR #126 V2-TERM-05 is proposed | **GAP / CROSS-DOCUMENT DRIFT**. |
| Candidate tests | PR #78 O7-A05..A10/A26; PR #77 HLV-17..21 family only | **PARTIAL** — same K retry, same K changed candidate, different K same candidate, concurrent same/different candidate and lost acknowledgement need exact expected-result rows. |
| Evidence status | PR #78/79 NOT RUN | **NOT RUN**. |

**Trace gap:** “exactly once” must be limited to one accepted terminal commit/receipt. The repository does not establish exactly-once physical request delivery or execution.

### AUD-ODR07-05 — Receipt integrity, provenance and durability

| Layer | Existing reference | Trace result |
|---|---|---|
| Source requirement | PR #75 receipt proposal; PR #77 ODR-02/04/05/07 analysis; PR #78 O7-A11/A12/A20..A23; PR #79 finding 05 | **DIRECT but incomplete**. |
| Candidate fields | PR #77 proposed receipt fields and flush receipt fields; digest objects include algorithm/encoding/value/scope; PR #126 extends candidate receipt identity/provenance/profile impacts | **PARTIAL** — exact digest preimage, domain separation, non-circular field exclusions, provenance/authenticity and M/R tier binding are not all frozen. |
| Candidate validator rules | PR #77 V2-DUR-01/02 and V2-CAN-01/02, V2-SCP-01..03; PR #126 V2-TERM-07 and V2-TERM-08 | **PARTIAL / CROSS-DOCUMENT DRIFT** — rules are design identifiers; later TERM-07/08 are not reconciled into the PR #77 catalogue. |
| Candidate tests | PR #78 O7-A11/A12/A20..A23; PR #77 HLV-14..16, HLV-19; CLAV-12..14, CLAV-25; MIG-06, MIG-14/15 for durability; canonicalization and scope vectors listed in PR #77 ODR-04/05 | **PARTIAL** — exact receipt preimage, cross-implementation vectors, provenance failure and tier-specific storage survival tests are not mapped as one closure bundle. |
| Evidence status | No durability or provenance execution evidence is cited in PR #79; PR #78 NOT RUN | **NOT RUN**. |

**Trace gap:** digest equality, provenance/authenticity, artifact retrieval and durability are distinct claims. A checksum test cannot close a crash/power-loss durability requirement.

### AUD-ODR07-06 — v0.1/v0.2 compatibility boundary

| Layer | Existing reference | Trace result |
|---|---|---|
| Source requirement | PR #72 v0.1 lifecycle; PR #75 v0.2 draft; PR #77 validator traceability notes that existing validator only checks at least one `run_finalized`; PR #78 historical preservation O7-A19; PR #79 finding 06 | **DIRECT principle / PARTIAL implementation boundary**. |
| Candidate fields | Existing v0.1 `run_id`, `run_finalized`, Final Result and checksum references; proposed v0.2 receipt and boundary fields | **PARTIAL** — no single explicit version-dispatch field/contract crosswalk and unknown-version disposition is identified in the inspected ODR-07 trace. |
| Candidate validator rules | PR #77 V2-TERM-01..03 are explicitly proposed, not implemented; PR #126 V2-TERM-04..08 also proposed | **PARTIAL** — version-specific validator entry points and regression guarantees are not traced to exact code/test IDs here. |
| Candidate tests | PR #78 O7-A19; PR #77 HLV/MIG/CLAV family references; Runs #2–#5 preservation constraints | **GAP / PARTIAL** — no exact before/after immutable identity comparison or explicit v0.1-pass-does-not-imply-v0.2-pass test mapping is cited. |
| Evidence status | Historical artifacts stated unchanged; no new compatibility test execution | **NOT RUN**. |

**Trace gap:** historical preservation is a governance constraint, not proof of compatibility. v0.1 PASS must never be reinterpreted as satisfying v0.2 guarantees.

## 4. Cross-document traceability defects

| ID | Defect | Evidence in inspected sources | Required correction before closure |
|---|---|---|---|
| TR-01 | Validator rule catalogue drift | PR #77 validator traceability lists ODR-07 V2-TERM-01..03. PR #126 introduces V2-TERM-04..08 as additional proposed rules. | Reconcile all candidate rules into one versioned catalogue, define rule ownership, prerequisites, inputs, expected BLOCKED/FAIL/PASS and implementation status. |
| TR-02 | Field contract does not fully cover commit protocol | PR #77 receipt fields describe a record, not atomic state visibility, commit marker, fencing or recovery. | Add a design-only commit/transaction record and map each field to storage semantics only after D03/D04 owner decisions. |
| TR-03 | K/candidate equality not fully field-traced | PR #78 defines retry invariants; PR #77 field map does not close key scope/equality/uniqueness. | Add exact K, candidate digest/equality predicate, uniqueness scope and conflict result to field crosswalk after D06 selection. |
| TR-04 | Boundary/inventory trace incomplete | N terminology differs; ODR-03 and ODR-06 are unresolved. | Map exact sequence domain, N, M inventory identity, completeness proof, late-record handling and empty-inventory semantics. |
| TR-05 | Test family references are not case-level closure evidence | PR #77 cites HLV/CLAV/MIG ranges; PR #78 has O7-A01..A26; PR #79 says NOT RUN. | Build exact case-to-claim matrix with input, preconditions, expected result, source revision, test implementation and retained execution artifact. |
| TR-06 | Durability evidence not tied to actual platform/store | PR #77 V2-DUR rules are proposals; ODR-02 remains OPEN; PR #78 A22/A23 cover premature success and missing receipt after restart. | Name actual storage boundary and failure model; map each claimed tier to a reproducible test/proof. |
| TR-07 | Receipt digest/provenance rule not fully integrated | PR #77 V2-CAN/V2-SCP exist; PR #126 TERM-07/08 are later proposals. | Define versioned non-circular digest preimage, domain separation, provenance verification and M/R tier binding; reconcile rule IDs. |
| TR-08 | Compatibility proof is not case-mapped | O7-A19 protects history, but no exact v0.1/v0.2 dispatch/regression case is identified in the inspected trace. | Define version selection, unknown-version behavior, v0.1 regression and historical identity comparison cases. |
| TR-09 | ODR-07 owner decision authority remains open | PR #76 ODR-07 recommends Option B for review; PR #80 keeps D01..D08 open; PR #79 explicitly says not approved. | Preserve OPEN until explicit owner decision record with approver/date/rationale/revision exists. |

## 5. Exact test-case mapping required before evidence collection

The following is a minimum mapping request, not a claim that these cases already exist or have run.

| Finding | Candidate adversarial cases | Candidate catalogue families | Additional case-level oracle still required |
|---|---|---|---|
| 01 | O7-A14..A18, A24, A25 | HLV-17..21; CLAV-14..18; MIG-14/15 | Each telemetry type: accepted only in selected isolated domain; injection into M/classification rejected; namespace/identity collision rejected; unknown type disposition. |
| 02 | O7-A01..A12, A22, A23, A26 | HLV-17..21; CLAV-14..18; MIG-14/15 | Every crash window and concurrent observer must state whether no success, same R, conflict, or BLOCKED is expected. |
| 03 | O7-A12..A15, A24, A25 | HLV-17..21; CLAV-14..18 | N−1/N/N+1; gap/duplicate/reorder/late eligible evidence; inventory mismatch; complete-empty. |
| 04 | O7-A05..A10, A26 | HLV-17..21 | Same key/same candidate; same key/changed candidate; different key/same candidate; concurrent conflict; lost acknowledgement/restart; exactly one accepted R. |
| 05 | O7-A11/A12/A20..A23 | HLV-14..16, HLV-19; CLAV-12..14/25; MIG-06/14/15 | Receipt preimage recomputation; circularity; provenance missing/wrong-run; digest mismatch; storage tier survival/retrieval. |
| 06 | O7-A19 plus versioned regression cases to be specified | HLV/MIG/CLAV only as applicable after catalogue validation | v0.1 legacy behavior; v0.2 strict behavior; unknown version; no silent upgrade; immutable identity comparison for Runs #2–#5. |

Catalogue ranges above are inherited candidate references from PR #77, not proof that every listed case has been revalidated or that the O7-A cases are already implemented as HLV/MIG/CLAV tests.

## 6. Required reconciliation outputs

Before any finding can become a closure candidate, the following documentation-only outputs are required:

1. **Single validator rule catalogue:** merge PR #77 V2-TERM-01..03 with any owner-approved later rule IDs; remove duplicate/overlapping semantics; specify rule inputs, precedence, outcomes and version.
2. **Single field-to-rule matrix:** each normative field maps to one or more validator rules and each rule maps back to exact source clauses; mark fields that are only proposed.
3. **Exact test case crosswalk:** each acceptance criterion maps to exact test ID, setup, input mutation, expected result, implementation path and evidence artifact identity.
4. **Commit proof map:** D03/D04 decisions map to storage mechanism, linearization point, crash windows, recovery and concurrent-reader evidence.
5. **Closure-set proof map:** D05 maps to ODR-03 observer coverage, ODR-06 inventory completeness, N/M membership and independent recomputation.
6. **Receipt proof map:** D07/D08 map to canonicalization, scope, digest preimage, provenance, storage tier and retrieval.
7. **Compatibility proof map:** v0.1/v0.2 version selection, unknown version, legacy regression and immutable historical identity.
8. **Owner decision linkage:** each mapping states which O7-D decision it depends on and remains conditional while that decision is OPEN.

## 7. Current traceability disposition

| Item | Status |
|---|---|
| AUD-ODR07-01..06 | OPEN / BLOCKED; traceability audit does not close findings. |
| Source clause inventory | PARTIAL; conflicts and incomplete details remain. |
| Candidate field mapping | PARTIAL; fields are proposed, not approved or implemented. |
| Validator mapping | PARTIAL; V2-TERM-04..08 are not yet reconciled into PR #77's V2-TERM-01..03 catalogue. |
| Test mapping | PARTIAL / CANDIDATE; family ranges and O7-A scenarios exist, but exact case-to-claim mapping is incomplete. |
| Test execution | NOT RUN. |
| Independent evidence review | NOT RECORDED. |
| O7-D01..D08 | OPEN / NOT SELECTED. |
| ODR-02..06 and ODR-08 | OPEN. |
| Normative source replacement | NOT PERFORMED. |
| Schema / validator / runtime / workflow / test changes | NOT AUTHORIZED / NOT PERFORMED. |
| Runs #2–#5 | UNCHANGED. |
| HPR-02 | FAIL / BLOCKED. |

**Conclusion:** the repository contains meaningful candidate source, field, rule and adversarial-test references, but it does not yet contain a complete, version-consistent, case-level source-to-evidence chain for any of the six findings. The most concrete cross-document defect is the split between PR #77's V2-TERM-01..03 and PR #126's later V2-TERM-04..08 proposals. The next step is to reconcile the candidate catalogue and exact case-level crosswalk after the relevant owner decisions—not to implement or claim closure.
