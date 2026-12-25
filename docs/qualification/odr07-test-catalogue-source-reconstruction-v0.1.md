# ODR-07 Test Catalogue Source Reconstruction v0.1

- Status: **DOCUMENTATION-ONLY / NON-NORMATIVE / NOT OWNER-APPROVED**
- Parent: PR #130 — Unified Rule & Test Case Reconciliation v0.1
- HPR-02: **FAIL / BLOCKED**
- Execution: **NOT RUN**. This reconstruction inspected catalogue source text only.
- Purpose: identify the actual repository source artifacts behind HLV, CLAV and MIG identifiers, distinguish specified cases from executable tests, and reconcile their coverage against O7-A01..A26.
- Excluded: owner decisions, normative replacements, schema/validator/runtime/workflow/test changes, test execution, migration execution, filesystem/fixture/cleanup operations, qualification and changes to Runs #2–#5.

## 1. Executive finding

The prior PR #130 correctly observed that the PR #67 v0.1 implementation tree contains no HLV/MIG/CLAV catalogue files. A broader repository-source search now identifies the separate **Draft source documents**:

| Family | Source PR | Source artifact | Defined range | Source status |
|---|---:|---|---:|---|
| HLV | #73 | `docs/qualification/hpr02-validator-gap-and-acceptance-test-matrix-v0.1.md` | HLV-01..HLV-30 (30 cases) | OPEN / DRAFT |
| CLAV | #69 | `docs/qualification/cleanup-lifecycle-adversarial-validation-v0.1.md` | CLAV-01..CLAV-25 (25 cases) | OPEN / DRAFT |
| MIG | #74 | `docs/qualification/hpr02-evidence-v0.2-migration-specification-draft-1.md` | MIG-01..MIG-18 (18 cases) | OPEN / DRAFT |

This corrects the scope of the earlier reconstruction: the catalogues are **not absent from the repository**; they are absent from the PR #67 implementation baseline tree and exist as separate documentation artifacts on their own Draft PR branches.

The documents define synthetic test scenarios and expected dispositions. They do **not** establish that automated test functions exist, that those scenarios were executed, or that HPR-02 is qualified. The PR #73 source explicitly proposes adding HLV-01..30 as synthetic tests; PR #74 defines migration regression cases as specifications; PR #69 labels its section a synthetic adversarial test catalogue.

## 2. Source provenance and revision identity

| Family | PR head branch | Inspected head SHA | Inspected file blob SHA | Evidence scope |
|---|---|---|---|---|
| HLV | `audit/hpr02-validator-gap-and-test-matrix-v0.1` | `eb6af5592b91a3e5cfd248cf076f6d42a160c6f9` | `ddfaa03724225183b3b45b4e33e28c7912a9ddbf` | PR #73 source document and case table |
| CLAV | `test/cleanup-lifecycle-adversarial-validation-v0.1` | `91b11b898ac0ef202d4f8d9c9f1b9ee780366fbd` | `c2954a7bab5d14c6961a63ac41f730fc82296d3a` | PR #69 source document and case table |
| MIG | `docs/hpr02-v02-migration-specification` | `0782a1eaed3621691b5dd808f5c2944cb48b1347` | `9b7f3dca7db2f767eebb4469d9cfd07fc8c5c7f8` | PR #74 source document and case table |
| O7-A | `docs/odr07-adversarial-finalization-matrix-0.2` | `9cdecf9433d09756358b6e0c4187258297cc0ef5` | `3b2a456176d39df8931df62475f0ea421fadacc7` | PR #78 ODR-07 adversarial matrix |

All four source PRs remain Draft/open in the inspected metadata. The documents have not been established as owner-approved normative baselines.

## 3. Catalogue identity and scope

### 3.1 HLV — HPR-02 validator gap / acceptance matrix

The HLV source defines 30 synthetic cases:

- HLV-01..07: cleanup decision/action authorization and scope.
- HLV-08..13: preservation references, before/after sentinel evidence and provenance.
- HLV-14..16: flush, read-back and durability.
- HLV-17..21: finalization existence, duplication, post-finalization event, receipt/manifest binding and closure completeness.
- HLV-22..27: caller PASS claims, cleanup disposition, empty obligations and undeclared actions.
- HLV-28..30: timestamp versus sequence authority, sequence integrity and optional-test aggregation.

ODR-07-relevant exact textual cases include:
- HLV-17: no finalization event → BLOCKED.
- HLV-18: two finalization events → FAIL.
- HLV-19: evidence flush after finalization → FAIL.
- HLV-20: finalization receipt references wrong manifest digest → FAIL.
- HLV-21: finalization closure omits required artifact/decision → BLOCKED.
- HLV-28: timestamps are non-monotonic while event sequence is valid; timestamps alone do not cause failure.
- HLV-29: duplicate/gap/reordered event sequence → FAIL.

HLV-10 has an unresolved expected disposition: BLOCKED or a proof-only policy, depending on whether a `fixture_preserved` event is mandatory. The source itself records this as a normative decision dependency.

### 3.2 CLAV — Cleanup Lifecycle Adversarial Validation

The CLAV source defines 25 synthetic cases:

- CLAV-01..06: authorization/refusal and cleanup action scope.
- CLAV-07..11: sentinel completeness, integrity, provenance and run identity.
- CLAV-12..13: evidence flush and checksum.
- CLAV-14..18: finalization ordering, missing/duplicate terminal records and post-finalization dispositive events.
- CLAV-19..25: unknown enums, caller-supplied preservation/PASS claims, fixture omission, refusal/preservation distinction and durable closure.

ODR-07-relevant exact textual cases include:
- CLAV-14: finalization precedes required evidence-flush completion → FAIL.
- CLAV-15: finalization record absent → BLOCKED.
- CLAV-16: dispositive event follows finalization → FAIL.
- CLAV-17: finalization references incomplete evidence inventory → BLOCKED.
- CLAV-18: duplicate/conflicting terminal finalization records → FAIL.
- CLAV-25: finalization receipt lacks an independently verifiable durable closure mechanism → BLOCKED.

### 3.3 MIG — Evidence v0.2 migration specification

The MIG source defines 18 synthetic migration regression cases:

- MIG-01..02: preserve v0.1 source bytes and schema version.
- MIG-03..06: do not infer missing lifecycle evidence; preserve typed action and flush/read-back requirements.
- MIG-07..09: preserve historical PASS, unknown provenance and contradictory source evidence.
- MIG-10..11: deterministic provenance package and reject fabricated lifecycle fields.
- MIG-12..15: required obligations, authorization/refusal conflict, receipt binding and post-finalization dispositive events.
- MIG-16..18: version-pinned validators, unknown future versions and deterministic repeated migration.

ODR-07-relevant exact textual cases:
- MIG-14: v0.2 finalization receipt does not bind Stage A digest → FAIL.
- MIG-15: v0.2 post-finalization dispositive event exists → FAIL.
- MIG-01/02/07/09/16/17/18 support versioning and historical-preservation concerns, but are not by themselves a complete ODR-07 compatibility suite.

## 4. Reconciliation against O7-A01..A26

Labels:
- **DIRECT OVERLAP:** source case tests substantially the same stated failure condition.
- **PARTIAL / ADJACENT:** source case covers a related control, but not the full O7-A condition.
- **NO CASE FOUND:** no matching HLV/CLAV/MIG case was identified in the inspected source tables.
- These labels describe textual coverage only; none means automated test exists or was executed.

| O7-A | O7-A subject | HLV | CLAV | MIG | Coverage finding |
|---|---|---|---|---|---|
| A01 | Crash before evidence completeness validation | HLV-21 partial | CLAV-17 partial | — | PARTIAL; no crash-boundary case |
| A02 | Crash after validation, before manifest persistence | — | — | — | NO CASE FOUND |
| A03 | Partial manifest write | HLV-14/15 partial | CLAV-12/13 partial | MIG-06 partial | PARTIAL; no partial-object atomicity case |
| A04 | Recover same durable M after crash before Stage B | HLV-21 partial | CLAV-17 partial | MIG-01/07 partial | PARTIAL; no same-M/N recovery case |
| A05 | Receipt persistence interrupted; commit status unknown | HLV-20 partial | CLAV-25 partial | MIG-14 partial | PARTIAL; no unknown-commit recovery case |
| A06 | Commit succeeds, acknowledgement lost; retry same K/M | HLV-18 partial | CLAV-18 partial | — | PARTIAL only for duplicate terminal record; no idempotent retry |
| A07 | Concurrent same K and same M requests | — | — | — | NO CASE FOUND |
| A08 | Concurrent same run with different K/M | — | — | — | NO CASE FOUND |
| A09 | Duplicate same K/M request after FINALIZED | HLV-18 partial | CLAV-18 partial | — | PARTIAL; no key-based idempotency |
| A10 | New K/M request after FINALIZED | HLV-18 partial | CLAV-18 partial | — | PARTIAL; no candidate conflict semantics |
| A11 | Same digest but different receipt identity/provenance | HLV-20 partial | CLAV-25 partial | MIG-14 partial | PARTIAL; digest/provenance distinction not fully covered |
| A12 | Missing/unreadable manifest or mismatched digest | HLV-20 direct for wrong digest; HLV-21 partial | CLAV-17 partial | MIG-14 direct for Stage A binding | PARTIAL overall; unreadable/missing object not identical to digest mismatch |
| A13 | M omits eligible record at or below N | HLV-21 partial | CLAV-17/22 partial | MIG-12 partial | PARTIAL; no explicit N membership boundary |
| A14 | Record above N included in finalized package | HLV-19 partial | CLAV-16 partial | MIG-15 partial | PARTIAL; no explicit N rule |
| A15 | Dispositive event appended after terminal receipt | HLV-19 direct | CLAV-16 direct | MIG-15 direct | DIRECT OVERLAP |
| A16 | Late/out-of-order allowed operational telemetry | HLV-28 partial | — | — | PARTIAL only for sequence-vs-time distinction; telemetry policy absent |
| A17 | Telemetry claims evidentiary authority / injection into M | — | — | — | NO CASE FOUND |
| A18 | Post-finalization storage degradation incident | HLV-14..16 partial | CLAV-25 partial | MIG-06 partial | PARTIAL durability adjacency; no incident isolation/preservation rule |
| A19 | Later audit discovers omission/integrity concern | HLV-21 partial | CLAV-17 partial | MIG-01/02/07/09 partial | PARTIAL historical preservation; no incident/reassessment workflow |
| A20 | Receipt provenance absent/unverifiable/wrong run | HLV-13 partial | CLAV-10/11 partial | MIG-08 partial | PARTIAL; no exact receipt provenance chain |
| A21 | Circular receipt digest | — | — | — | NO CASE FOUND |
| A22 | FINALIZED exposed before receipt/manifest durable | HLV-14..16 partial | CLAV-12/14/25 partial | MIG-06 partial | PARTIAL; no atomic commit/visibility guarantee |
| A23 | Restart sees FINALIZED but cannot retrieve receipt | HLV-20/21 partial | CLAV-25 partial | MIG-14 partial | PARTIAL; no restart recovery/replacement rule |
| A24 | Telemetry reuses evidence sequence IDs | HLV-29 partial | — | — | PARTIAL sequence validation only; separate namespace absent |
| A25 | Clock skew backdates telemetry | HLV-28 partial | — | — | PARTIAL timestamp ordering only; telemetry not covered |
| A26 | Stale worker resumes while another commits | HLV-18 partial | CLAV-18 partial | — | PARTIAL duplicate-finalization only; no concurrency/CAS case |

### 4.1 Main uncovered areas

The existing catalogues provide useful coverage for basic terminality, finalization order, receipt-to-manifest digest binding, closure completeness, preservation of v0.1 input, and some provenance/durability conditions.

They do **not** directly specify the full ODR-07 protocol for:
1. Atomic commit/linearization of event, receipt R and FINALIZED.
2. Idempotency key K, same-candidate retry, changed-candidate conflict and concurrent contenders.
3. Exact evidence membership M and closure boundary N.
4. Telemetry allow-list, separate identity/sequence namespace, non-dispositive restriction and post-finalization incident isolation.
5. Receipt digest domain separation, non-circular preimage and full provenance binding.
6. Restart recovery when terminal state and receipt availability disagree.

O7-A01..A26 add many of these protocol-specific conditions at the scenario-design layer. They remain scenarios, not executable coverage.

## 5. Correction to PR #130's reconstruction status

PR #130 stated that HLV/MIG/CLAV catalogue files were not found in the inspected PR #67 implementation tree. That statement is accurate within that tree, but it should not be generalized to the whole repository.

Correct repository-wide status:
- HLV catalogue source document: **LOCATED** in PR #73 Draft.
- CLAV catalogue source document: **LOCATED** in PR #69 Draft.
- MIG catalogue source document: **LOCATED** in PR #74 Draft.
- Exact source case text: **INSPECTED** for all 73 entries.
- O7-A to HLV/CLAV/MIG crosswalk: **DOCUMENTED** here; overlap is not equivalent to executable test coverage.
- Automated implementation mapping: **NOT ESTABLISHED**.
- Test execution: **NOT RUN** by this work.
- Independent verification / qualification: **NOT ESTABLISHED**.

The term “catalogue source located” means the case definitions exist in repository Draft documents. It does not grant those documents normative authority or owner approval.

## 6. Required next closure work

Before claiming catalogue traceability complete:

1. Preserve the three source catalogues and their version/branch identities; do not silently rename or renumber cases.
2. Obtain owner/normative review for whether HLV, CLAV and MIG are separate suites with distinct purposes and authority.
3. Add a typed test-catalogue registry record: source PR, source revision, family, case ID, case version, scenario text, expected disposition, dependencies and approval status.
4. Reconcile overlapping cases without collapsing identities. For example HLV-19, CLAV-16 and MIG-15 all concern post-finalization dispositive evidence, but belong to different source suites and lifecycle contexts.
5. Add O7-A-to-catalogue crosswalk references only where semantically justified; retain uncovered A cases as explicit gaps.
6. Define implementation mapping separately: exact test file/function/parameter ID, validator rule, source invariant and evidence artifact.
7. Execute only after separate authorization and approved preconditions; retain exact commit, command, environment, result and independent review.

## 7. Governance and final disposition

| Item | Status |
|---|---|
| HLV source document and 30 case definitions | LOCATED / INSPECTED / SOURCE PR DRAFT |
| CLAV source document and 25 case definitions | LOCATED / INSPECTED / SOURCE PR DRAFT |
| MIG source document and 18 case definitions | LOCATED / INSPECTED / SOURCE PR DRAFT |
| O7-A01..A26 | LOCATED / INSPECTED / DESIGN SCENARIOS |
| O7-A crosswalk to legacy suites | DOCUMENTED; gaps remain |
| Automated implementation mapping | NOT ESTABLISHED |
| Test execution | NOT RUN |
| Independent qualification | NOT ESTABLISHED |
| O7-D01..D08 | OPEN / NOT SELECTED |
| AUD-ODR07-01..06 | OPEN / BLOCKED |
| Runs #2–#5 | UNCHANGED |
| HPR-02 | FAIL / BLOCKED |

**Conclusion:** HLV, CLAV and MIG are real, identifiable source catalogues in separate Draft PRs, not merely invented family labels. Their 73 case definitions are inspectable, but their execution and implementation mapping are not established. ODR-07's main protocol-specific gaps remain uncovered by those legacy suites and must be handled explicitly rather than inferred from broad family-level references.

No owner decision, normative approval, implementation authorization, test execution or qualification result is made by this document.
