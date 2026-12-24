# HPR-02 v5.0 Phase A.3 — Historical Artifact Recovery & Branch-Lineage Crosswalk

- Document ID: HPR02-V5-PHA3-001
- Version: 0.1.0-draft
- Status: PROPOSED / PARTIAL HISTORICAL INVENTORY
- Snapshot date: 2026-12-23
- Repository: `minhkhanhttp-cloud/FOQ-6-INVESTMENT-INTELLIGENCE`
- Parent: PR #113, Phase A and A.2

## 1. Purpose and evidence boundary

This pass expands the historical inventory to PRs #67–#82 and inspects the predecessor contract in PR #64. It records exact PR head/base identities, branch ancestry, changed-file scope and selected document-level semantic findings.

This is a read-only repository inspection. PR body statements about tests, probes or results are reported as claims made by those PRs, not independently re-executed or re-certified here. No test, workflow, probe, migration, filesystem operation, evidence collection, merge or gate transition was performed.

The inspection does not establish completeness for PRs #1–#66, deleted/unreachable refs, local worktrees, external evidence stores, or all conversation-only design material.

## 2. Historical PR manifest — #67–#82

All listed PRs were Open and Draft at the inspected snapshot. Exact head and base SHAs are recorded below. The base ref and base SHA are important: some PRs are based on another unmerged proposal branch, not on `main`.

| PR | Focus | Head SHA | Base ref | Base SHA | Changed files | Artifact class |
|---:|---|---|---|---|---:|---|
| 67 | Schema implementation v0.1 | `a141e0643a67c76a8456101be2b4d1d6266ca073` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 33 | Implementation-bearing: schemas, validators, tests, fixtures, workflow, dependency pins, docs |
| 68 | XW-01–XW-07 remediation design | `9903a5472336ae387107764aaf312f30a1483785` | `test/hpr02-schema-implementation-v0.1-clean` | `a141e0643a67c76a8456101be2b4d1d6266ca073` | 1 | Documentation-only, based on #67 branch |
| 69 | Cleanup lifecycle adversarial validation | `91b11b898ac0ef202d4f8d9c9f1b9ee780366fbd` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only |
| 70 | Contract/schema reconciliation matrix | `a68434fd9eaff6ee19cd278a9d49d957a2fe9830` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only |
| 71 | Normative decision proposal NDP-01..08 | `7440253ce186cce2572af8261af7dc4a6bf148a0` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only; owner decisions proposed |
| 72 | Cleanup lifecycle state-machine blueprint | `307eed3019fc938627f716562c4b1d3ce884487e` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only; conditional on owner decisions |
| 73 | Validator gaps and acceptance matrix | `eb6af5592b91a3e5cfd248cf076f6d42a160c6f9` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only correction and test catalogue |
| 74 | Evidence v0.2 migration specification | `0782a1eaed3621691b5dd808f5c2944cb48b1347` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only migration proposal |
| 75 | Evidence v0.2 normative contract draft | `d023939bf6314a0ccc1f650af5a248e744b05a86` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only; normative draft, not accepted |
| 76 | Owner Decision Register ODR-01..09 | `16cadf223a2759039277b673c711dc13dd4961c1` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only; all decisions OPEN |
| 77 | v0.2 Decision Impact Matrix | `eac3ffa4bf716ae280cc09cf66c8caa2724c4186` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 11 | Documentation-only multi-artifact package |
| 78 | ODR-07 adversarial finalization matrix | `9cdecf9433d09756358b6e0c4187258297cc0ef5` | `docs/hpr02-v02-decision-impact-matrix-0.1` | `eac3ffa4bf716ae280cc09cf66c8caa2724c4186` | 1 | Documentation-only, based on #77 |
| 79 | ODR-07 cross-document consistency audit | `db8b6e471bfdd4b9f04c7e60e3c4529187b3f9fa` | `docs/odr07-adversarial-finalization-matrix-0.2` | `9cdecf9433d09756358b6e0c4187258297cc0ef5` | 1 | Documentation-only, based on #78 |
| 80 | ODR-07 protocol decision worksheet | `915e7fe256afa8945caa0bcfe0cb99778698a187` | `docs/odr07-cross-document-consistency-audit-0.1` | `db8b6e471bfdd4b9f04c7e60e3c4529187b3f9fa` | 1 | Documentation-only, based on #79 |
| 81 | PR #77 review closure checklist | `203d8294ca84a526ca4082c138706c6cbe09a5de` | `docs/hpr02-v02-decision-impact-matrix-0.1` | `eac3ffa4bf716ae280cc09cf66c8caa2724c4186` | 1 | Documentation-only, based on #77 |
| 82 | NDP resolution and contract consistency review | `c201f89b020d0f7c48f56f4b196d5b66d0363884` | `main` | `54528cc62e63746c294f1ddd9631a57ecf3d7aae` | 1 | Documentation-only, read-only consistency review |

## 3. Branch lineage and integration topology

### 3.1 Verified ancestry edges

- #68 is based on the exact head commit of #67.
- #78 is based on the exact head commit of #77.
- #79 is based on the exact head commit of #78.
- #80 is based on the exact head commit of #79.
- #81 is based on the exact head commit of #77.

These edges establish Git ancestry at the recorded base commit. They do not establish approval, merge, normative acceptance or production deployment.

### 3.2 Independent proposals

PRs #69–#77 and #82 target the inspected `main` base directly. PR #67 also targets `main`. PR #68 and #78–#81 form dependent proposal branches. PRs #83–#112 from Phase A.2 were also parallel branches targeting the same recorded `main` base.

Consequences:
- The repository does not show one single serial HPR-02 history in which each version is necessarily incorporated into the next.
- A child branch may contain its parent branch's files even though neither is merged to `main`.
- A branch's changed-file count is not the total inherited content of that branch.
- Version numbering and PR number order are not normative precedence rules.

## 4. Predecessor contract and the requiredness correction

PR #64 is itself an Open/Draft proposal targeting `main`, head SHA `750a21b741cdf2dd848e896b3bca4e89680ce28a`. It adds nine documents, including:
- `docs/HPR02_INDEPENDENT_QUALIFICATION_CONTRACT_V0.1.md`
- `docs/FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md`
- lifecycle plan, harness design, rollback contract and related trust decisions.

The PR #64 evidence schema specification defines required/optional test counts and aggregation, but its Test Case record field list does not explicitly define `test_requirement`.

PR #67 adds a required top-level `test_requirement` field to the v0.1 Test Case schema and the validator consumes it. PR #67's own gap assessment correctly labels this a contract extension pending reconciliation with PR #64. PR #73 then corrects the interpretation and states that the field already exists in the PR #67 implementation, so the remaining issue is normative alignment, not a second schema-field addition. PR #75 preserves the existing v0.1 field and semantics. PR #82 confirms the safe wording.

**Reconciled finding:** do not add a duplicate field and do not silently modify historical v0.1 records. The unresolved governance action is to align/approve the normative contract text with the implemented v0.1 `test_requirement` semantics. This is technical convergence, not owner approval.

## 5. Other material historical conflicts

### HCF-01 — ODR-07 finalization vs post-finalization telemetry

- PR #69 says no event that changes finalized evidence/disposition may follow finalization, while allowing diagnostic append-only telemetry only if explicitly non-dispositive and excluded from the finalized digest.
- PR #72 blueprint states no event after FINALIZED in the same run.
- PR #75 permits explicitly separate non-dispositive telemetry outside the finalized evidence inventory.
- PR #78 explores candidate two-stage closure and telemetry boundaries.
- PR #79 explicitly identifies the blanket same-run prohibition vs separate telemetry allowance as a cross-document conflict.
- PR #80 decomposes the decision into eight open owner decision rows.

Disposition: BLOCKING CONFLICT; owner must select a single policy and align contract, state machine, receipt and tests. ODR-07 remains OPEN in PR #76 and O7-D01..08 remain OPEN in PR #80.

### HCF-02 — Decision supersession and effective-decision selection

- PR #69 allows a later separately identified decision only if explicit supersession is supported and linked.
- PR #71 proposes one effective decision per ID and an explicit supersession policy.
- PR #75 permits a superseded record only under auditable contract rules.
- PR #77 records the need to settle immutable single-decision vs explicit supersession chain.
- PR #82 confirms exact supersession semantics remain unresolved.

Disposition: owner decision required; no deterministic effective-decision policy can be assumed.

### HCF-03 — Durability semantics

- PR #67 verifies byte/digest logic in synthetic/in-memory test scope according to its PR description and gap assessment.
- PR #69/#70/#71/#75 distinguish write/close/CI upload/checksum from read-back and stronger failure-model durability.
- PR #76 leaves durability tiers and failure models OPEN.
- PR #77 says ODR-02 must define failure model before PASS language.

Disposition: no durability tier or power-loss guarantee is established by this inventory. PR descriptions' test claims have not been independently re-executed in this pass.

### HCF-04 — Evidence event vs proof object

- PR #71 says a `fixture_preserved` event is a claim, not proof by itself.
- PR #72 and PR #75 require explicit linkage to same-run/same-fixture captures, identities, inventory, digest and provenance.
- PR #76 leaves ODR-01 OPEN on whether a separate event is mandatory.
- PR #82 finds technical direction aligned but the owner decision remains open.

Disposition: technical direction is converging; normative choice is not accepted.

### HCF-05 — Zero obligations and completeness

- PR #75 requires a complete plan-bound obligation inventory and prohibits treating a missing inventory as zero obligations.
- PR #77 identifies that zero required tests and a complete zero-obligation inventory are different states.
- PR #76 leaves ODR-06 OPEN.

Disposition: preserve distinction between complete-empty and absent/incomplete inventory; owner decision remains OPEN.

## 6. Claims vs verified facts

The following must not be conflated:

| Item | What repository inspection establishes | What it does not establish |
|---|---|---|
| PR #67 says 49/49 T0 vectors passed and several suites passed | The PR description and artifact text make those claims | Independent rerun, reproducibility on current main, production qualification |
| PR #67 adds validators/schemas/tests/workflow | Changed-file metadata confirms 33 added files, including those classes | That the code is merged, deployed or authorized for production |
| PR #68 is based on #67 | Exact base SHA equals #67 head SHA | Approval of #67 or #68 |
| PR #78–#80 form a branch chain | Exact base SHA edges establish ancestry | Owner acceptance of ODR-07 or finalization policy |
| PR #76/80 list open decisions | Their content explicitly marks decisions OPEN | That any decision has been accepted elsewhere |
| PR #64 defines the predecessor contract | The PR head contains the named draft documents | That PR #64 is canonical or approved |

## 7. Conversation-to-repository crosswalk — v4.0–v4.9

The available conversation record describes v4.9 as having:
- 36 proposed test cases,
- 24 proposed normative invariants,
- 10 conflict categories,
- 20 acceptance criteria,
- a normative baseline that was not frozen,
- cross-version reconciliation not verified,
- QEL as design-only,
- independent baseline review not completed,
- implementation authorization not granted,
- production qualification unchanged.

Repository search/inspection in this pass has not identified a v4.0–v4.9 PR or an exact v4.x source artifact. Therefore:

| Conversation item | Repository artifact | Status |
|---|---|---|
| v4.0–v4.9 design sequence | No exact PR/artifact located in inspected PR range #64–#112 | UNMAPPED |
| v4.9 36 test cases | No source catalogue retrieved | NOT VERIFIED |
| v4.9 24 invariants | No source catalogue retrieved | NOT VERIFIED |
| v4.9 10 conflict categories | No source register retrieved | NOT VERIFIED |
| v4.9 20 acceptance criteria | No source register retrieved | NOT VERIFIED |
| QEL design | Conversation describes design-only state; repository source not mapped | UNMAPPED |
| v4.9 owner/approval status | Conversation context says baseline unfrozen | Not a repository approval record |

“Not located” is deliberately not stated as “does not exist”. The inspection does not cover local worktrees, private/external stores, deleted refs, or every prior conversation attachment. No v4.x content has been reconstructed from memory or relabeled as an original artifact.

## 8. Phase A.3 risk register

| Risk ID | Finding | Severity | Required treatment |
|---|---|---|---|
| PHA3-R01 | Implementation-bearing PR #67 remains a Draft branch; it is not part of inspected main | CRITICAL | Keep implementation and production claims separate from proposal status |
| PHA3-R02 | #68 inherits #67 implementation branch while remaining a Draft proposal | HIGH | Treat branch ancestry separately from authorization |
| PHA3-R03 | PR #64 predecessor contract and PR #67 schema differ on explicit test requiredness | HIGH | Owner-approved normative alignment; no duplicate field |
| PHA3-R04 | ODR-07 telemetry/finalization conflict persists through #80 | CRITICAL | Owner adjudication and complete dependent-artifact revalidation |
| PHA3-R05 | Supersession/effective decision semantics remain unresolved | HIGH | Explicit decision and deterministic rule |
| PHA3-R06 | Durability tiers/failure models are not owner-settled | CRITICAL | No durability overclaim; define evidence per failure model |
| PHA3-R07 | v4.0–v4.9 source artifacts and count claims not mapped | HIGH | Recover original source artifacts before consolidation |
| PHA3-R08 | PR ancestry and open status can be misread as approval/integration | HIGH | Manifest must retain base/head SHA, state, draft and authority status |

## 9. Required next steps

1. Inspect PRs #1–#66 for earlier source lineage, especially PR #64 and any HPR-02/qualification plan ancestors.
2. Retrieve exact source catalogues for v4.0–v4.9 from prior conversation artifacts or other repository refs; preserve source identity and distinguish conversation descriptions from original files.
3. Create a complete decision ledger mapping NDP-01..08, ODR-01..09 and O7-D01..08 to source artifacts, current state, authority evidence and downstream impact.
4. Do not canonicalize any unresolved conflict by recency, PR number, branch ancestry or recommendation.
5. Keep any implementation-bearing proposal isolated until owner approval and explicit implementation authorization.

## 10. Disposition

- PR #67–#82 metadata and branch-lineage manifest: VERIFIED at GitHub metadata level.
- PR #64 predecessor contract: LOCATED and directly inspected as a Draft proposal.
- Selected v0.1/v0.2 semantic conflicts: PARTIALLY RECONCILED.
- Owner decision acceptance: NOT ESTABLISHED.
- v4.0–v4.9 source artifact recovery: NOT COMPLETE.
- Canonical normative baseline: NOT ESTABLISHED.
- HPR-02: FAIL / BLOCKED.
- Implementation authorization: NOT GRANTED.
- Production qualification: UNCHANGED.

This document is a non-normative, documentation-only audit artifact. It does not authorize merge, code changes, workflow changes, tests, migration, evidence collection, implementation, destructive activity, or qualification transitions.
