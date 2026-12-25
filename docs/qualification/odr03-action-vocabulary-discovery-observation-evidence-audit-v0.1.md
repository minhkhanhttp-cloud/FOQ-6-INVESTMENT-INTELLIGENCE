# ODR-03 Action Vocabulary, Discovery and Observation Evidence Audit v0.1

- Status: **DOCUMENTATION-ONLY EVIDENCE AUDIT — NON-NORMATIVE / NOT APPROVED**
- Parent: PR #135 — ODR-07 Decision Evidence Sufficiency Audit v0.1
- Source decision: PR #76 — ODR-03, “Action vocabulary and action discovery” (OPEN)
- Supporting analysis: PR #77 — HPR-02 v0.2 ODR-03 Action Vocabulary and Observation Completeness Analysis 0.1
- HPR-02: **FAIL / BLOCKED**
- Owner decision: **OPEN — no mechanism selected**
- Execution: **NOT RUN**
- Scope: assess evidence sufficiency for an informed owner decision on ODR-03; reconcile decision wording, candidate architecture, fields, rules and test references.
- Excluded: selecting A/B/C, approving an observation architecture, changing normative sources, schema/validator/runtime/workflow/test changes, instrumentation, filesystem access, fixture operations, cleanup, migration, qualification or changing historical evidence.

## 1. Identity correction and scope

ODR-03 is the upstream HPR-02 owner decision **“Action vocabulary and action discovery”**. Its question is how protected cleanup/preservation-affecting actions are represented and detected, including how the validator can detect an action without a valid decision binding.

The phrase **“observation completeness”** describes a critical part of ODR-03; it is not the complete decision title or scope. ODR-03 has three coupled dimensions:

1. **Vocabulary:** which action classes exist, their stable identifiers, semantics, policy status and unknown-type treatment.
2. **Discovery/inventory:** how the complete set of obligations, operations, targets and relevant action sources is established before evaluation.
3. **Observation:** how actual actions over the relevant interval are observed, with coverage, provenance, loss detection and independent completeness evidence.

This audit is not O7-D03 from the ODR-07 decision worksheet. The two identifiers belong to different decision namespaces and must not be conflated.

## 2. Source baseline actually inspected

| Source | Revision | What it establishes | Limitation |
|---|---|---|---|
| PR #76 Owner Decision Register | head `16cadf223a2759039277b673c711dc13dd4961c1` | ODR-03 question, owner options A/B/C, trade-offs, acceptance criteria and OPEN status. | Decision is not selected. |
| PR #77 ODR-03 Action Vocabulary and Observation Completeness Analysis | head `eac3ffa4bf716ae280cc09cf66c8caa2724c4186`; file blob `072911d7d7bb09d77dd0beca7e40b8d2c23db760` | Three conceptual dimensions; candidate inventory and coverage model; three observation architecture alternatives; anti-circularity conditions; candidate scenarios. | Non-normative; no architecture accepted; test IDs not case-verified; no tests run. |
| PR #77 Decision-to-Schema Field Traceability | file blob `adda731e1cffedcfe72e18d2a6abc5bf290aec32` | Candidate Action Observation and decision fields; required validation relationships. | Proposed v0.2 fields only; no approved schema. |
| PR #77 Decision Impact Matrix | file blob `dfd11523a3219720a4c3a4720e590d96ee3e6158` | HLV/CLAV/MIG candidate test-family references and conflict DIM-X03. | Family references are not exact case-level verification or execution. |
| PR #77 Validator Rule Traceability | file blob `6a5292d997b72c06f2a361844aca6d866f538703` | Candidate V2-OBS-01..03 rule concepts. | Proposed rule labels, not frozen diagnostics or implemented rules. |
| PR #80 ODR-07 worksheet and PRs #126–#129 | Revisions enumerated in PR #129 | Downstream O7-D01..D08 references to ODR-03 as a dependency, especially completeness and telemetry boundaries. | These downstream documents do not decide ODR-03 or add authority to its proposals. |

The PR #77 file is named `hpr02-v02-odr03-observation-completeness-analysis-0.1.md`, but its actual title and body cover action vocabulary, discovery and observation completeness. Its filename must not be treated as a narrower definition of the owner decision.

## 3. Owner decision as written in PR #76

**Question:** What typed action vocabulary is authoritative, and how can the validator detect a cleanup action that lacks a decision binding?

| Option | Register definition | Main trade-off |
|---|---|---|
| A | Closed typed event vocabulary; every protected operation is represented by a versioned allow-listed Action Observation; instrumentation is responsible for observing all protected operations. | Simplest model, but completeness rests on trustworthy instrumentation. |
| B | Typed event plus independent operation journal; Action Observations are cross-checked against a separate operation journal or trusted execution trace. | Stronger cross-check, but adds a second evidence source and reconciliation burden. |
| C | Adapter-specific observation contracts; each executor/provider supplies a declared observation adapter and completeness statement, and the validator checks its signed/identified output. | Extensible, but creates provider-specific qualification burden. |

PR #76 recommends B for high-assurance cleanup qualification and says A may be acceptable for synthetic in-memory validator tests only. This is **a recommendation for review, not owner approval**.

### 3.1 Acceptance criteria from the owner register

1. Every action type has stable ID, schema, scope semantics and version.
2. Unknown action types cannot be treated as success.
3. An observed action without obligation/decision binding or outside authorized scope is FAIL.
4. The contract states what establishes observation completeness; absence of an event alone cannot prove no action occurred.
5. Refusal plus attributed action is FAIL.

These criteria do not themselves prove that any option can satisfy them on the actual execution platform.

## 4. Evidence sufficiency by dimension

### 4.1 Vocabulary

**Present:** PR #77 proposes a versioned vocabulary with stable action-class ID/version, in-scope applicability, permitted/prohibited/conditional status, target/effect dimensions, possible initiating actors, required observation channels and unknown-action handling.

**Missing:** a frozen exhaustive-or-explicitly-extensible taxonomy; ownership and change control; mapping from real executor/provider operations and delegated processes to action classes; semantics for compound operations and side effects; unknown/new-version compatibility behavior.

**Risk:** an allow-list is only meaningful if the operation universe and unknown-type behavior are explicit. A validator cannot safely interpret an unrecognized operation as irrelevant.

**Sufficiency:** **S1 — FRAMED; NOT DECISION-READY.**

### 4.2 Discovery and inventory completeness

**Present:** PR #77 proposes a pre-execution inventory tied to run/test/fixture/policy identity, operation and obligation IDs, authority/decision references, target roots/object identities, include/exclude classes, allowed/prohibited effects, discovery method/version, completeness result and inventory digest, including explicit complete-empty semantics.

**Missing:** authoritative source of inventory; reproducible discovery algorithm and version; evidence that discovery covers hidden/delegated/helper-process and out-of-band paths; independent completeness check; treatment of dynamic targets and scope changes; proof that an empty inventory is genuinely complete rather than merely absent.

**Risk:** deriving the inventory from the same action events being validated is circular. An event-derived inventory cannot reveal an operation that emitted no event.

**Sufficiency:** **S1 — FRAMED; NOT DECISION-READY.**

### 4.3 Observation coverage and provenance

**Present:** PR #77 proposes observer/channel identity and version, monitored boundary and target scope, start/end interval, coverage and blind spots, loss/overflow/drop/observer-failure indicators, evidence references and integrity metadata, plus independent completeness checks or reconciliation.

**Missing:** selected observer architecture; actual instrumentation/provider implementation; declared threat/failure model; coverage evidence for every action class and target boundary; observer health and loss proof; interval binding to authoritative lifecycle; independent evidence of channel independence; reconciliation rules for disagreement.

**Risk:** “zero actions observed” has no evidentiary force outside a positively demonstrated coverage boundary. A valid digest proves integrity of captured observer output, not that the observer captured everything.

**Sufficiency:** **S1 — FRAMED; NOT DECISION-READY.**

## 5. Observation architecture: choice and proof burden

PR #77 analysis describes three observation architectures, which are not identical to the A/B/C action-representation options in PR #76. Keep these two option sets separate.

| Architecture in PR #77 analysis | Benefit | Principal unresolved proof |
|---|---|---|
| Single authoritative observer | Clear authority and simpler reconciliation. | Independently verifiable health, coverage, loss counters, scope binding; single point of failure and blind spots. |
| Multiple independent observers | Overlapping channels can expose omissions or inconsistencies. | Demonstrate genuine independence, overlap, reconciliation, ordering, duplicate handling and conflict disposition; two logs do not automatically mean independent evidence. |
| Observer plus authoritative operation mediation | Can bind operation ID and authorization at action time. | Prove all paths are mediated or independently observed; address bypasses, delegated processes, kernel/storage side effects and unmediated paths. |

No architecture can be accepted without a declared threat/failure model and evidence that its coverage boundary matches the claimed scope.

## 6. Candidate data and validator traceability

### 6.1 Candidate fields

PR #77 field traceability proposes, among other fields:

- Decision: `decision_id`, `obligation_id`, `operation_id`, `decision`, `scope_ref`, `policy_version`, `actor_ref`.
- Action Observation: `action_id`, `run_id`, `obligation_id`, `decision_id`, `operation_id`, `action_type`, `scope_digest`, `observed_outcome`, `evidence_refs`, `observer_id`, `observation_sequence`.

These are **PROPOSED-v0.2**, not approved fields. The candidate model also needs a separately specified inventory and observer-coverage/provenance representation; the listed Action Observation fields alone do not prove completeness.

### 6.2 Candidate validator rules

PR #77 validator traceability proposes:

- **V2-OBS-01:** validate approved action vocabulary and version.
- **V2-OBS-02:** require declared observation channels and coverage interval for each in-scope action class.
- **V2-OBS-03:** treat unobserved/unknown action as BLOCKED, never as “no action”.

These are candidate rule concepts only. Exact diagnostic IDs, precedence, schema binding, failure classification and case-level oracles are not frozen.

### 6.3 Candidate test-family references

PR #77 Decision Impact Matrix cites HLV-01..07, HLV-24, HLV-27; CLAV-03..06, CLAV-23; MIG-04, MIG-13. It also lists candidate O3-A..O3-L scenarios in the analysis.

**Status:** FAMILY-MAPPED / CANDIDATE only. The analysis expressly says exact HLV/MIG/CLAV case IDs and expected outcomes were not independently revalidated and no tests were run. Do not describe these references as CASE-VERIFIED or EXECUTED.

## 7. Anti-circularity and false-PASS conditions

The evidence model must not accept any of these inferences:

1. No cleanup event exists, therefore cleanup did not happen.
2. The application emitted no operation event, therefore no operation occurred.
3. Inventory is empty because no events were found.
4. Observer reports zero events, therefore it covered the entire target scope.
5. Observer artifact digest is valid, therefore the observer did not miss records.
6. Refusal event exists, therefore all other action paths were inactive.
7. All known action classes were observed, therefore unknown action classes are impossible.

Candidate dispositions in PR #77 are directionally appropriate but not frozen:

- Missing vocabulary, inventory or observer coverage: BLOCKED.
- Unknown action class: BLOCKED pending classification; FAIL if proven prohibited.
- Observer loss/overflow or incomplete interval: BLOCKED.
- Proven prohibited or unauthorized action: FAIL.
- Unresolved channel contradiction: BLOCKED; proven violation: FAIL.
- Complete evidence with no prohibited action detected: eligible for other gates only, not automatic HPR-02 PASS.

## 8. Dependencies and boundaries

| Related decision | Exact interaction | What must not be conflated |
|---|---|---|
| ODR-01 | Preservation proof must not infer absence of action from missing events. | Event/proof policy does not establish action-observer coverage. |
| ODR-05 | Action/operation evidence binds to deterministic versioned scope; ODR-04 governs canonical bytes. | A scope digest does not prove the action inventory is complete. |
| ODR-06 | Complete-empty obligation inventory is distinct from zero tests or zero observed events. | Empty inventory cannot be inferred from an empty event stream. |
| ODR-07 | Observation interval needs an unambiguous lifecycle boundary; post-finalization telemetry cannot silently alter dispositive evidence. | ODR-07 terminality does not supply the ODR-03 observer architecture. |
| ODR-08 | Observations bind to the effective decision under the approved supersession policy. | A decision ID alone does not prove the decision was effective or authorized. |
| ODR-09 | Expected mutable effects need predeclared policy and must be distinguished from prohibited/unobserved effects. | A declared mutable target does not make an observed action authorized. |
| ODR-02 | Durability claims for observer artifacts require the approved failure model. | Digest integrity is not storage durability. |

ODR-03 cannot be fully closed without resolving the inventory/coverage semantics and its interactions with ODR-05/06/08. ODR-04 is a prerequisite to freezing ODR-05 scope digest semantics.

## 9. Evidence retrieval package required before owner selection

The following items remain necessary. They are requests for evidence, not claims that the mechanisms already exist.

| ID | Required evidence | Purpose | Current status |
|---|---|---|---|
| E03-01 | Current executor/provider operation catalogue and versioned action taxonomy, including delegated/helper operations and unknown-type policy. | Establish vocabulary completeness and semantics. | MISSING / CANDIDATE |
| E03-02 | Authoritative plan/obligation/operation/target inventory source and discovery algorithm/version. | Establish what must be observed before execution. | MISSING |
| E03-03 | Positive complete-empty inventory proof and independent reconstruction procedure. | Distinguish intentional empty from absent/incomplete inventory. | MISSING |
| E03-04 | Actual observer/operation-journal/mediation architecture and implementation identity, if present. | Determine whether A/B/C and architecture alternatives are technically available. | NOT IDENTIFIED in inspected sources |
| E03-05 | Per-action-class coverage matrix: target boundary, actors/processes, observation channel, blind spots and lifecycle interval. | Establish claimed observation domain. | CANDIDATE / INCOMPLETE |
| E03-06 | Observer health, loss/overflow/drop counters, startup/shutdown and failure artifacts. | Detect silent coverage gaps. | MISSING |
| E03-07 | Independent reconciliation evidence and independence rationale for any second channel. | Avoid circular self-attestation and correlated blind spots. | MISSING |
| E03-08 | Scope binding and canonical reconstruction evidence, aligned with ODR-04/05. | Ensure plan, decision, operation and observation refer to the same scope. | DEPENDENCY-BLOCKED |
| E03-09 | Exact case-level test crosswalk for O3-A..O3-L to current HLV/MIG/CLAV cases, input, oracle and artifact path. | Convert family references into reviewable acceptance evidence. | PARTIAL / NOT CASE-VERIFIED |
| E03-10 | Threat/failure model and explicit BLOCKED/FAIL precedence for unknown, missing, conflicting or out-of-interval observations. | Bound what a PASS claim can mean. | MISSING |

## 10. Sufficiency result and safe disposition

| Dimension | Documentary framing | Technical evidence | Case-level verification | Result |
|---|---|---|---|---|
| Vocabulary | PRESENT / PARTIAL | MISSING actual catalogue/adapter mapping | PARTIAL | S1 |
| Discovery/inventory | PRESENT / CANDIDATE | MISSING authoritative discovery and completeness proof | PARTIAL | S1 |
| Observation | PRESENT / CANDIDATE | MISSING selected/identified observer and coverage proof | PARTIAL | S1 |
| Architecture | OPTIONS documented | NOT ESTABLISHED on actual execution platform | NOT RUN | S1 |

**Overall ODR-03 sufficiency: S1 — FRAMED; NOT DECISION-READY.** The register and analysis provide a useful conceptual framework, but do not establish the real operation universe, authoritative inventory, observer implementation, coverage completeness or independent reconciliation needed for a high-assurance owner choice.

**No option A/B/C is selected or endorsed by this audit.** PR #76's recommendation to review B remains a recommendation only. A future owner decision may choose a direction or explicitly defer it, but must not be recorded as a proven technical capability.

## 11. Governance and execution status

| Control | Status |
|---|---|
| ODR-03 | OPEN / NO MECHANISM SELECTED |
| PR #77 ODR-03 analysis | NON-NORMATIVE / NOT APPROVED |
| V2-OBS-01..03 | CANDIDATE RULE LABELS ONLY |
| HLV/MIG/CLAV references | FAMILY-MAPPED / NOT CASE-VERIFIED |
| Tests / instrumentation / qualification | NOT RUN |
| Schema / validator / runtime / workflow changes | NOT PERFORMED |
| Filesystem / fixture / cleanup operations | NOT PERFORMED |
| Runs #2–#5 | PRESERVED / UNCHANGED |
| HPR-02 | FAIL / BLOCKED |
| Phase A / Phase B | NOT APPROVED / NOT AUTHORIZED |
| Production | NOT AUTHORIZED |

This audit is non-normative decision support only. It does not select, approve, close, qualify, authorize, implement or execute ODR-03.
