# HPR-02 v0.2 ODR-03 Action Vocabulary and Observation Completeness Analysis 0.1

- Status: **DESIGN ANALYSIS — NON-NORMATIVE**
- Related PR: #77 (documentation-only)
- Decision: ODR-03 — action vocabulary, discovery, and observation completeness
- Owner decision: **OPEN — no mechanism selected**
- HPR-02: **FAIL / BLOCKED**
- Implementation, tests, filesystem access, fixture operations and cleanup: **NOT PERFORMED**

## 1. Purpose

ODR-03 addresses a foundational false-PASS risk: a validator cannot conclude that no cleanup or preservation-affecting action occurred merely because no corresponding event appears in the evidence stream.

This analysis separates three questions which must not be collapsed:

1. **Vocabulary:** what action classes are possible, permitted, prohibited, or unknown?
2. **Discovery/inventory:** how is the complete set of in-scope obligations, operations, targets and action sources established?
3. **Observation:** how does evidence demonstrate what actually occurred over the relevant interval, including actions not emitted as application events?

No owner-approved vocabulary, discovery mechanism, or observer architecture is selected here.

## 2. Baseline limitations

The reviewed v0.1 event model records typed events, sequence, test identity, details and artifact references. The inspected cross-record validator checks event structure/order and selected references. The reviewed v0.1 model does not establish a general action vocabulary registry, a complete operation/obligation inventory, or observer coverage proving that all relevant actions would be detected.

Consequently:

- an absent event is not evidence that an action did not occur;
- an event stream cannot establish completeness of its own event-emission mechanism;
- an empty test list or empty event list cannot substitute for an explicit complete-empty obligation inventory;
- a declared cleanup refusal cannot prove that no independent or out-of-band action occurred;
- a digest over an incomplete observation package proves integrity of that package, not completeness of the observation domain.

These are limitations of the reviewed baseline, not claims that a particular external action occurred.

## 3. Candidate conceptual model

The following layers should remain separately represented until ODR-03 is decided.

### 3.1 Action vocabulary

A versioned vocabulary should define, at minimum:

- stable action-class identifier and vocabulary version;
- whether the class is in scope for the run/test/fixture;
- whether the action is permitted, prohibited, or conditionally permitted;
- target and effect dimensions (create, write, rename, truncate, unlink, metadata change, mount/unmount, permission/ownership change, process-mediated or delegated operation, etc.);
- whether the class can be initiated by the harness, test process, helper process, operating system, storage layer, or external actor;
- required observation channels and expected evidence;
- unknown/unclassified action handling.

The examples above are candidate categories, not a final exhaustive vocabulary. Unknown action classes must never be silently treated as permitted or irrelevant.

### 3.2 Obligation and operation discovery

Before execution, the plan should establish the scope from which the obligation and operation inventory is derived. Candidate information includes:

- run, test, fixture and policy identities;
- operation/obligation IDs and their authority/decision references;
- target roots and object identities;
- explicit included and excluded target classes;
- permitted effect envelope and prohibited effects;
- discovery method, version, completeness result and inventory digest;
- explicit complete-empty declaration where the inventory is intentionally empty.

Discovery must be independently checkable. A list generated only from the events later being checked is circular: it cannot reveal operations that produced no event.

### 3.3 Observation coverage

For each in-scope action class, the evidence should identify:

- observer/channel identity and implementation/version;
- monitored boundary and target scope;
- start/end boundary tied to the run's authoritative sequence or other approved clock/boundary;
- coverage status and known blind spots;
- loss, overflow, dropped-record and observer-failure indicators;
- evidence artifact references and integrity metadata;
- independent completeness check or reconciliation against another source where required.

An observer's statement “no action observed” is meaningful only within its declared and validated coverage. If the observer was not active, lost records, did not cover a target, or cannot establish its boundary, the correct outcome is BLOCKED.

## 4. Candidate evidence closure states

| Evidence condition | Candidate disposition | Reason |
|---|---|---|
| Vocabulary version absent or unresolved | BLOCKED | Cannot determine applicable action semantics. |
| Unknown action class observed | BLOCKED pending classification; FAIL if proven prohibited | Do not silently discard unknown actions. |
| Operation/obligation inventory absent or incomplete | BLOCKED | Domain of required actions is not established. |
| Explicit complete-empty inventory with valid provenance | Continue evaluation | Empty is meaningful only when completeness is proven. |
| Observer missing for an in-scope action class | BLOCKED | No coverage evidence for that action class. |
| Observer reports loss/overflow or incomplete interval | BLOCKED | Absence of records is inconclusive. |
| Complete observer evidence proves prohibited action | FAIL | Proven invariant violation. |
| Independent channels contradict each other | BLOCKED if unresolved; FAIL if contradiction proves violation | Do not select the convenient channel. |
| Complete inventory and coverage, no prohibited action detected | Eligible for further gates only | Not sufficient by itself for HPR-02 PASS. |

This table is a proposed classification model, not a frozen diagnostic contract.

## 5. Observation architecture options for owner review

These options are alternatives to assess, not recommendations or selected designs.

### Option A — single authoritative observer

One designated observer provides the authoritative action record for the declared boundary.

- Advantages: simpler reconciliation and clearer authority.
- Risks: single point of failure, hidden blind spots, observer compromise or loss.
- Minimum safeguard: independently verifiable observer health, coverage, loss counters, and scope binding.

### Option B — multiple independent observers

Two or more channels observe overlapping action domains, with explicit reconciliation rules.

- Advantages: can detect omissions or inconsistencies across channels.
- Risks: complexity, correlated blind spots, ordering differences, duplicate records, and unresolved disagreement.
- Minimum safeguard: define independence, overlap, authority, reconciliation and conflict disposition; merely having two logs does not prove independence.

### Option C — observer plus authoritative operation mediation

Actions are routed through a controlled mediation layer, while an independent observer verifies the mediation record against actual effects.

- Advantages: operation IDs and authorization can be bound at the point of action.
- Risks: bypass paths, delegated processes, kernel/storage side effects, and mediation gaps.
- Minimum safeguard: prove that all in-scope action paths are mediated or independently observed; any unmediated path leaves coverage incomplete.

No option can be accepted without a declared threat/failure model and evidence that its coverage boundary matches the claimed scope.

## 6. Anti-circularity and anti-false-PASS requirements

A future validator design should reject the following reasoning patterns:

1. “No cleanup event exists, therefore cleanup did not happen.”
2. “The application emitted no operation event, therefore no operation occurred.”
3. “The inventory is empty because no events were found.”
4. “The observer reports zero events, therefore it observed the entire target scope.”
5. “The observer artifact has a valid digest, therefore the observer did not miss records.”
6. “A refusal event exists, therefore all other action paths were inactive.”
7. “All known action classes were observed, therefore unknown action classes are impossible.”

A candidate PASS gate should require positive evidence for vocabulary applicability, inventory completeness, observer coverage, and evidence integrity. “No violation found” is not equivalent to “all relevant violations would have been found.”

## 7. Interaction with other owner decisions

| Decision | Dependency / interaction |
|---|---|
| ODR-01 | Preservation proof must not infer no action from absent `fixture_preserved` or cleanup events. |
| ODR-05 | Observation and operation evidence must bind to a deterministic, versioned scope; digest semantics depend on ODR-04. |
| ODR-06 | Explicit complete-empty obligation inventory is distinct from zero required tests and zero observed events. |
| ODR-07 | Observation interval must have an unambiguous closure boundary; post-finalization telemetry cannot retroactively change dispositive evidence unless the owner explicitly defines a separate policy. |
| ODR-08 | Decisions authorizing operations must be immutable or follow the owner-approved supersession rules; observations must bind to the effective decision. |
| ODR-09 | Expected mutable changes require a predeclared policy and must be distinguished from prohibited or unobserved effects. |

## 8. Candidate test themes — not case-verified

The following are candidate scenarios only. Exact HLV/MIG/CLAV catalogue case IDs and expected outcomes have not been independently revalidated in this analysis; no tests were run.

- O3-A: complete inventory, all observers healthy, no action observed.
- O3-B: event absent but independent observer detects an action.
- O3-C: event absent and observer coverage missing.
- O3-D: observer loss/overflow during the relevant interval.
- O3-E: action class unknown to the selected vocabulary.
- O3-F: observed action targets an object omitted from the declared inventory.
- O3-G: two observers disagree on action occurrence or target identity.
- O3-H: complete-empty inventory conflicts with an observed operation.
- O3-I: refusal event exists but an independent channel detects an operation.
- O3-J: observer evidence is intact by digest but its own coverage declaration is incomplete.
- O3-K: delegated/helper process performs an action outside the declared observation boundary.
- O3-L: action occurs outside the declared interval but within an unresolved lifecycle boundary.

Candidate outcomes: missing/incomplete coverage generally BLOCKED; proven prohibited or unauthorized action FAIL; unresolved observer conflict BLOCKED; complete evidence remains only eligible for other gates, not automatic PASS.

## 9. Owner decision record required

ODR-03 should explicitly decide:

1. authoritative action vocabulary and versioning;
2. discovery mechanism and proof of inventory completeness;
3. whether empty inventories are allowed and how completeness is attested;
4. authoritative observer architecture and independence requirements;
5. action classes, targets, actors and delegated paths covered;
6. observation interval and lifecycle boundary;
7. loss, overflow, observer failure and unknown-action handling;
8. reconciliation rules for conflicting channels;
9. binding to run, test, fixture, operation, decision and scope identities;
10. BLOCKED versus FAIL criteria and diagnostic stability.

Until these points are accepted, proposed V2-OBS-* rule identifiers remain design labels only.

## 10. Safety and non-authorization

This is documentation-only analysis. It does not approve ODR-03, change v0.1 schemas or validator behavior, create or modify fixtures, run tests, access or mutate filesystems, migrate data, perform cleanup, authorize T1, or change historical evidence. Existing artifacts and Runs #2–#5 remain immutable. HPR-02 remains **FAIL / BLOCKED**.
