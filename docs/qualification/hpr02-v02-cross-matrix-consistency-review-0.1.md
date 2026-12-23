# HPR-02 v0.2 Cross-Matrix Consistency Review 0.1

- Status: **DOCUMENTATION REVIEW — NON-NORMATIVE**
- Related PR: #77
- Review scope: three documentation artifacts on `docs/hpr02-v02-decision-impact-matrix-0.1`
- Owner decisions ODR-01..ODR-09: **OPEN**
- HPR-02: **FAIL / BLOCKED**
- No tests, qualification runs, migrations, fixture operations, filesystem operations, or cleanup actions were performed.

## 1. Reviewed artifacts

1. `docs/qualification/hpr02-v02-decision-impact-matrix-0.1.md`
2. `docs/qualification/hpr02-v02-decision-to-schema-field-traceability-0.1.md`
3. `docs/qualification/hpr02-v02-validator-rule-traceability-0.1.md`

The review compared their stated decision options, candidate field semantics, validator gates, test crosswalks, status labels, and implementation boundaries. This review does not modify or supersede any of the three source artifacts.

## 2. Findings

### XR-01 — ODR-01 proof-only option conflicts with unconditional event-to-proof gate

**Severity: HIGH — requires resolution before normative freeze.**

- Decision Impact Matrix §2 says ODR-01 may select event-plus-proof or proof-only policy. It explicitly says that under proof-only policy the validator should validate proof without requiring an event.
- Decision-to-Schema Field Traceability §3 ODR-01 describes `details.preservation_proof_id` conditionally: “If owner selects event+proof”.
- Validator Rule Traceability §4 ODR-01 currently states V2-CLN-01 as an unconditional complete authorization-to-operation-to-observation-to-proof chain, and V2-CLN-02 binds the proof to run/fixture/target/operation/scope. It does not explicitly preserve the event-optional branch.

**Risk:** the validator matrix could silently turn one unresolved ODR option into a mandatory event requirement.

**Required correction before implementation:** make the ODR-01 validator rule explicitly conditional:
- Under event+proof: require exactly the owner-approved event/proof linkage and reject dangling or mismatched references.
- Under proof-only: do not require a `fixture_preserved` event; still require the complete independently verifiable proof and all authorization/operation/observation constraints selected by the owner.
- Under either option: an event by itself is never preservation proof; absence of an event is not evidence that no action occurred.

No option is selected by this review.

### XR-02 — Field Traceability closure checklist is stale after the third artifact was added

**Severity: MEDIUM — documentation status inconsistency.**

Decision-to-Schema Field Traceability §6 still lists:
- “Validator rules mapped to stable diagnostic IDs” — NEXT WORK ITEM
- “HLV/MIG/CLAV tests mapped to every proposed field/invariant” — NEXT WORK ITEM

The Validator Rule Traceability document now exists, but it defines proposed V2 rule IDs rather than frozen diagnostic IDs and explicitly limits HLV/MIG/CLAV references to candidate coverage families, not fully verified case-by-case mappings.

**Required correction:** update the checklist status to distinguish:
- validator rule-family traceability: DRAFT COMPLETE FOR REVIEW;
- stable diagnostic codes: NOT FROZEN / DEPENDENT ON ODR APPROVAL;
- case-level test-to-field mapping: PARTIAL / NEEDS CATALOGUE REVALIDATION;
- execution status: NOT RUN.

Do not claim full closure merely because a traceability document exists.

### XR-03 — Test coverage claims need a strict distinction between family-level mapping and case-level verification

**Severity: MEDIUM — evidence precision.**

Decision Impact Matrix §6 says HLV-01..30, MIG-01..18 and CLAV-01..25 are mapped where applicable. Validator Rule Traceability §1 cautions that its catalogue-family references are candidate references and that every case ID was not independently revalidated against the current catalogue.

These statements can coexist only if “mapped” is understood as family-level/candidate crosswalk, not verified one-to-one case coverage.

**Required correction:** use explicit coverage labels:
- FAMILY-MAPPED: candidate test family identified;
- CASE-VERIFIED: exact case text and expected outcome inspected against the current catalogue;
- EXECUTED: test actually run with preserved result artifact.

At this review stage, no case should be marked EXECUTED. Exact case-level verification remains outstanding.

### XR-04 — ODR-07 terminal receipt semantics need a single agreed boundary definition

**Severity: MEDIUM — specification dependency.**

Field Traceability proposes a finalization receipt with `closed_through_sequence` and a pre-finalization manifest digest. Validator Traceability proposes exactly one terminal receipt and separate post-finalization telemetry. Decision Impact Matrix also describes a closed pre-finalization manifest and terminal receipt.

These are directionally aligned, but the documents do not yet settle whether the terminal receipt itself is included in the closed manifest, how its own digest is calculated without circularity, and whether its sequence is inside or outside `closed_through_sequence`.

**Required correction:** before schema freeze, specify a deterministic two-stage or equivalent closure protocol, including:
- exact sequence boundary;
- which records are committed by the pre-finalization manifest;
- whether the terminal receipt is outside that manifest;
- receipt digest input and domain;
- how permitted telemetry is identified and kept non-dispositive.

Do not infer this protocol from candidate field names.

### XR-05 — ODR-06 empty inventory must remain independent of test-case count

**Severity: HIGH — false-PASS risk.**

All three matrices correctly state that zero required tests is not the same as zero cleanup obligations. The validator matrix also correctly identifies that current v0.1 logic blocks an empty test-case list but has no complete cleanup-obligation inventory semantics.

**Required invariant:** PASS must require an explicit complete obligation inventory, including a deliberately declared empty inventory when the owner-approved plan contains no obligations. Missing inventory, unreadable inventory, or incomplete discovery is BLOCKED; contradiction between inventory and observed action is FAIL. The test count cannot substitute for inventory completeness.

This finding confirms alignment; no source change is needed to the current matrices beyond preserving the distinction in any later normative text.

### XR-06 — ODR-09 expected mutation must be isolated from preservation classification

**Severity: HIGH — false-PASS / semantic conflation risk.**

The field and validator matrices agree that `declared_mutable` is not itself authorization and that v0.1 does not compare mutable objects against a complete expected post-state vector.

**Required invariant:** an authorized expected mutation must produce a distinct mutation outcome, never `PRESERVATION_PROVEN` or an unqualified “preserved” result. Missing expected state/policy is BLOCKED; actual state outside the approved expected state is FAIL.

This finding confirms alignment; implementation remains unauthorized.

## 3. Consolidated status

| Review dimension | Status | Meaning |
|---|---|---|
| ODR coverage | 9/9 family-level | All nine decisions have matrix rows; this is not owner approval. |
| Existing v0.1 validator inventory | Source-inspected | Diagnostic families were read from the implementation; no tests were run. |
| Proposed v0.2 validator gates | Draft | V2 identifiers are design labels, not implemented diagnostic codes. |
| ODR-01 cross-matrix consistency | OPEN / CONFLICT | Proof-only branch must be preserved explicitly. |
| ODR-07 closure protocol | OPEN / NEEDS DETAIL | Receipt boundary and digest construction are not frozen. |
| ODR-06 / ODR-09 safety semantics | ALIGNED AT DESIGN LEVEL | Must remain explicit in normative contract and tests. |
| Catalogue case-level mapping | PARTIAL / NOT REVALIDATED | Family references are not case-level evidence. |
| Test execution | NOT RUN | No execution evidence is claimed. |
| Implementation authorization | NOT GRANTED | Documentation review only. |
| HPR-02 | FAIL / BLOCKED | No qualification status change. |

## 4. Recommended next actions

1. Record XR-01 as a blocking cross-matrix conflict; preserve both ODR-01 options until the owner decides.
2. Correct the stale checklist in a later separately reviewed documentation commit; do not rewrite history or silently alter an approved artifact.
3. Revalidate exact HLV/MIG/CLAV case descriptions and expected outcomes before claiming case-level traceability.
4. Resolve the ODR-07 terminal receipt boundary and digest protocol before schema design is frozen.
5. Keep ODR-06 complete-empty inventory and ODR-09 expected-mutation semantics as mandatory anti-false-PASS gates.
6. Only after explicit owner decisions and a separate authorization may schema/validator/test implementation begin.

## 5. Safety and non-authorization

This report is a documentation-only consistency review. It does not approve any ODR, change HPR-02 classification, authorize implementation, execute tests, access or mutate filesystems, modify fixtures, migrate data, perform cleanup, or alter existing evidence. Existing artifacts and Runs #2–#5 remain immutable. HPR-02 remains **FAIL / BLOCKED**.
