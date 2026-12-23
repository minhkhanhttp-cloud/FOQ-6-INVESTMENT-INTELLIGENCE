# HPR-02 Reconciliation Matrix v0.1
## PR #64 normative contract ↔ PR #67 schema/validator ↔ PR #69 cleanup lifecycle

**Status:** documentation-only audit; not an implementation approval.
**Qualification disposition:** HPR-02 remains FAIL / BLOCKED.
**Safety boundary:** this document adds no runtime, updater, installer, uninstaller, cleanup, filesystem, workflow, or fixture-mutating behavior. It does not authorize destructive testing, T1 execution, or use of a personal computer. Existing qualification artifacts and prior workflow runs must remain unchanged.

## 1. Reviewed source set

The matrix was prepared by inspecting the following files on their respective PR heads:

- PR #64:
  - \`docs/FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md\`
  - \`docs/FOQ6_UPDATE_QUALIFICATION_HARNESS_DESIGN_V0.1.md\`
  - \`docs/HPR02_INDEPENDENT_QUALIFICATION_CONTRACT_V0.1.md\`
- PR #67:
  - \`schemas/hpr02/evidence/v0.1/event.schema.json\`
  - \`schemas/hpr02/evidence/v0.1/final-result.schema.json\`
  - \`schemas/hpr02/evidence/v0.1/test-case.schema.json\`
  - \`tools/hpr02_cross_record_validator.py\`
  - \`docs/HPR02_SCHEMA_V0.1_IMPLEMENTATION_GAP_ASSESSMENT.md\`
- PR #69:
  - \`docs/qualification/cleanup-lifecycle-adversarial-validation-v0.1.md\`

This is a source inspection, not a new test execution. Historical test counts recorded in PR #67's gap assessment are not re-certified by this document.

## 2. Reconciliation matrix

| ID | Concern | PR #64 normative requirement | PR #67 observed state | PR #69 target | Disposition |
|---|---|---|---|---|---|
| RM-01 | Event vocabulary | Defines all five cleanup/evidence event types and strict sequence ordering | Event enum contains all five; event-specific required details are minimal | Bind each event to a decision, fixture, artifact, or finalization identity | PARTIAL; schema vocabulary is not lifecycle enforcement |
| RM-02 | Authorization vs refusal | Cleanup is constrained, fixture-only, and fail-closed | No cross-record mutual-exclusion or supersession check observed | Exactly one effective decision per decision ID; explicit supersession only | GAP; BLOCKING |
| RM-03 | Refused cleanup | Unsafe/uncertain cleanup is refused and fixture retained | Refusal event requires reason code, but no action-after-refusal invariant observed | Refusal must bind to operation/scope and prohibit attributed action | GAP; BLOCKING |
| RM-04 | Authorized cleanup scope | Only previously verified, allow-listed fixture targets may be acted on | Authorization event requires fixture ID; no exact target/scope enforcement observed | Bind authorization to exact operation, fixture/object identity, and scope | GAP; BLOCKING |
| RM-05 | Fixture preservation proof | Sentinel manifests capture before/after state; undeclared changes fail | Existing sentinel validator checks declared before/after object sets and immutable sentinel digests; it is not shown to require a valid \`fixture_preserved\` event for every required cleanup decision | Require baseline + after capture, identity, length, digest, provenance, inventory and decision linkage | PARTIAL; explicit closure gap |
| RM-06 | Preservation event semantics | A record failing validation cannot establish PASS | \`fixture_preserved\` currently requires only \`fixture_id\` at event-schema level | Event is a claim only when backed by validated before/after evidence | GAP; BLOCKING |
| RM-07 | Evidence flush | Evidence writer must append and flush as required; missing durability blocks PASS | \`evidence_flush_completed\` requires only \`artifact_id\`; validator does not establish sync/read-back semantics | Require artifact/manifest identity, flush result, read-back, digest verification and provenance | GAP; BLOCKING |
| RM-08 | Finalization ordering | Final result follows event closure and evidence validation; final result cannot predate required closure | Validator checks that a \`run_finalized\` event exists, but inspected logic does not enforce that flush, validation, fixture proof and all required events precede it | Enforce terminal finalization, closure references and no later dispositive mutation | GAP; BLOCKING |
| RM-09 | Finalization durability | Checksum manifest and evidence closure are required; checksum alone does not prove authenticity or durability | Final result schema requires checksum reference and has PASS conditionals, but no separate durable finalization receipt is established by inspected logic | Use acyclic closure: pre-finalization manifest plus separately verifiable finalization receipt | GAP; BLOCKING |
| RM-10 | PASS requires complete evidence | Missing/mismatched/invalid required evidence prevents PASS | PASS schema checks evidence_valid, assertion counts, sentinel summary and fault summary; validator joins some records but does not join cleanup decision/preservation/flush lifecycle | Any required fixture lacking validated preservation evidence prevents PASS | GAP; BLOCKING |
| RM-11 | Required vs optional tests | PR #64 describes required/optional test counts and aggregation, but Test Case does not define the test-level designation | PR #67 adds top-level \`test_requirement\`; gap assessment calls this an implementation extension | Owner must explicitly accept or reject extension and update normative contract consistently | CONTRACT DECISION REQUIRED |
| RM-12 | Result aggregation | Any required FAIL => suite FAIL; otherwise required BLOCKED/NOT RUN => BLOCKED; all required PASS with complete evidence => PASS | Validator implements required/optional counts and classification aggregation, but relies on extension in RM-11 | Keep fail-closed aggregation and include cleanup/evidence lifecycle blockers | PARTIAL; dependent on RM-11 and RM-10 |
| RM-13 | Event identity and ordering | Same run identity, unique strictly increasing sequence, no gaps/reordering | Run identity and event sequence checks exist | Extend identity binding to decision IDs, fixture IDs, artifact IDs and closure refs | PARTIAL |
| RM-14 | Diagnostics | Stable reason codes and exact record/field location | Validator returns stable code sets; gap assessment says location-level diagnostics are partial | Every violation points to event ID, sequence, record type and field path | PARTIAL |
| RM-15 | Unknown/malformed safety values | No silent coercion; unknown values cannot establish PASS | Existing validator catches malformed bundle shape as BLOCKED; full lifecycle-specific enum and state-machine coverage not demonstrated | Unknown/missing state is BLOCKED; contradictory observed behavior is FAIL | PARTIAL; adversarial tests required |

## 3. Required semantic decisions before implementation

These decisions must be settled in the normative contract before schema or validator changes are adopted:

1. **Decision identity:** define a stable \`decision_id\` and whether it is unique per fixture, operation, or cleanup attempt.
2. **Supersession:** define how a later authorization may supersede an earlier refusal, including an explicit reference to the superseded decision. Without that reference, conflicting decisions for one operation are FAIL.
3. **Action identity:** define an \`action_id\` and require every cleanup action to resolve to exactly one effective authorization with matching fixture, object, operation and scope.
4. **Preservation semantics:** define whether every fixture must be preserved, or whether a separately authorized fixture-only teardown is allowed after evidence closure. A refusal is never proof of preservation.
5. **Evidence durability:** define the supported meaning of flush completion for each qualification tier. A successful write call or hosted CI artifact upload must not be described as power-loss durability.
6. **Finalization:** define the event/receipt boundary and prevent events that change the result after finalization.
7. **Test requiredness:** explicitly accept or reject PR #67's \`test_requirement\` field and align PR #64, schema, examples and tests.

## 4. Minimum lifecycle invariants

The following invariants are proposed for normative adoption:

- **INV-01 — Decision uniqueness:** exactly one effective authorization/refusal per decision ID; conflicting effective decisions are FAIL; missing required decision is BLOCKED.
- **INV-02 — Refusal safety:** no cleanup action may be attributed to a refused decision; observed action is FAIL.
- **INV-03 — Authorization scope:** every action must match the authorized fixture/object/operation/scope exactly; mismatch is FAIL.
- **INV-04 — Fixture closure:** every required fixture has valid before and after captures, matching identity and inventory, with equal required preservation digests; missing proof is BLOCKED, contradictory proof is FAIL.
- **INV-05 — Provenance:** preservation evidence must be linked to the same run and fixture and have verifiable capture provenance; unverifiable provenance is BLOCKED.
- **INV-06 — Flush closure:** required evidence artifacts are flushed, read back and validated before finalization; incomplete evidence durability is BLOCKED.
- **INV-07 — Finalization closure:** finalization references the complete evidence inventory and all required lifecycle decisions; missing closure is BLOCKED.
- **INV-08 — Terminality:** no dispositive event may follow finalization; a post-finalization mutation is FAIL.
- **INV-09 — Run binding:** all event, decision, fixture, artifact and receipt references resolve within the same run; cross-run or dangling references are FAIL.
- **INV-10 — Fail closed:** absent, null, unknown or malformed safety state never defaults to PASS.

## 5. PASS / FAIL / BLOCKED decision table

| Observed condition | Required classification |
|---|---|
| Required fixture has complete, valid, provenance-bound preservation proof; all other required checks pass | Eligible for PASS |
| Cleanup refused, no action occurred, and fixture preservation is independently proven; cleanup was optional | Eligible for PASS |
| Cleanup refused but an action occurred | FAIL |
| Authorization and refusal conflict for the same effective decision | FAIL |
| Cleanup action exceeds authorized scope | FAIL |
| Required before/after fixture evidence is missing | BLOCKED |
| Fixture digest, length, identity or inventory contradicts preservation claim | FAIL |
| Preservation claim has no trustworthy provenance | BLOCKED |
| Required evidence flush/read-back/manifest validation is incomplete | BLOCKED |
| Finalization occurs before required evidence closure | FAIL |
| Finalization receipt or required finalization record is missing | BLOCKED |
| Dispositive event occurs after finalization | FAIL |
| Final Result claims PASS while any required fixture proof is missing | BLOCKED (or FAIL if an observed invariant violation exists) |

**Answer to the core question:** Final Result must not declare PASS when required fixture-preservation evidence is missing. A caller-supplied PASS label cannot override this rule.

## 6. Minimum adversarial test groups

The following are test requirements for a future separately authorized synthetic-only implementation; this document does not run or authorize them:

- **Decision conflicts:** authorized + refused for same decision; neither decision present; explicit and missing supersession links.
- **Action authorization:** refused decision followed by action; action with no decision; wrong fixture; wrong object; widened scope; duplicate action identity.
- **Preservation:** no before capture; no after capture; digest mismatch; length mismatch; object-set mismatch; fixture identity mismatch; cross-run capture; missing provenance; multiple fixtures with one missing proof.
- **Evidence durability:** flush absent; flush event before artifact creation; missing read-back; checksum mismatch; manifest inventory incomplete; flush event references unknown artifact.
- **Finalization:** missing finalization; duplicate finalization; finalization before flush; missing receipt; post-finalization mutation; final result claims PASS while lifecycle evidence is incomplete.
- **Malformed values:** null/unknown enum; boolean masquerading as integer sequence; duplicate IDs; dangling references; truthiness coercion.
- **Determinism:** identical input produces identical classification and reason codes; event ordering changes classification where causal order matters.

## 7. Implementation boundary and acceptance gates

No implementation should begin until all gates below are satisfied:

- [ ] Owner decision on \`test_requirement\` is recorded in the normative contract.
- [ ] PR #64 defines decision/action identity and cleanup supersession semantics.
- [ ] PR #64 defines preservation and evidence-durability semantics for the supported tier.
- [ ] PR #64 defines finalization closure and terminality.
- [ ] PR #67 schema represents the agreed fields and references without ambiguous defaults.
- [ ] Cross-record validator implements the agreed state machine and PASS aggregation.
- [ ] Synthetic adversarial tests cover every invariant and all PASS downgrades.
- [ ] Independent review confirms no filesystem writes or fixture mutation in the validator/test harness.
- [ ] A separate explicit authorization is obtained before any implementation or execution phase.

This matrix does not approve merging PR #64, #67 or #69. It does not qualify HPR-02, the updater, cleanup behavior, filesystem crash behavior, or storage durability.

**Current disposition: reconciliation required; HPR-02 remains FAIL / BLOCKED.**
