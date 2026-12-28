
# HPR-02 v1.2 — Decision Dependency & Approval Closure Matrix

**Status:** Non-normative owner-review artifact; no owner decision is accepted here.  
**Overall disposition:** HPR-02 remains **FAIL / BLOCKED**. Implementation authorization: **NOT GRANTED**.  
**Mode:** Documentation-only decision-readiness audit.  
**Baseline:** main at 54528cc62e63746c294f1ddd9631a57ecf3d7aae; review inputs include HPR-02 PRs #64–#84.  
**Preservation boundary:** This correction is confined to this matrix on its dedicated Draft PR branch. Do not modify other existing PRs or branches, Runs #2–#5, qualification evidence, or historical artifacts.

## 1. Purpose and decision authority

This matrix determines whether each ODR is sufficiently specified for an informed owner decision, which decisions can be accepted independently, what evidence must accompany approval, and how stale or unapproved proposals are prevented from becoming normative.

This is not an approval register and does not select options on the owner's behalf. All ODR-01..09 and NDP-01..08 remain **OPEN** unless the owner explicitly records a decision in the authoritative register. Recommendations in PR #84 remain recommendations only.

A PR being opened, reviewed, merged, or marked ready is not by itself an owner decision. A passing documentation check is not contract approval. Approval is not implementation authorization. Implementation authorization is not production qualification.

## 2. Decision-readiness scale

| Level | Meaning | Permitted interpretation |
|---|---|---|
| R0 — Unspecified | Material alternatives, semantics or impacts are unknown | Do not decide; clarify |
| R1 — Partially specified | Options exist, but a material technical question or evidence requirement remains open | Conditional discussion only |
| R2 — Decision-ready | Options, consequences, dependencies, compatibility impact and verification evidence are stated sufficiently for owner choice | Owner may ACCEPT / REJECT / DEFER |
| R3 — Accepted | Explicit owner decision is recorded against an immutable revision with rationale, approver and scope | Normative only within recorded scope |
| R4 — Implementable | Accepted decisions are reconciled into a versioned contract, schema/rule/test mapping and implementation plan | Separate implementation authorization still required |

R2 does not mean the recommended option is correct; it means the decision can be made with disclosed consequences. Any material change to a decision package after approval creates a new revision and invalidates the previous approval for the changed scope.

## 3. ODR decision-readiness matrix

The ratings assess the current proposal package, not implementation status.

| ODR | Decision subject | Readiness | Can owner decide now? | Hard prerequisite / closure condition | Approval evidence required |
|---|---|---:|---|---|---|
| ODR-01 | Preservation event vs proof | R2 | Yes; coordinate with ODR-09 | Define proof inputs, event semantics, missing-proof behavior and per-obligation cardinality | Accepted option; proof/event wording; capture identity/provenance examples; adversarial cases |
| ODR-02 | Durability tiers and failure models | R1 | Not yet, except a deliberately narrow tier with explicit exclusions | Name supported platform/storage matrix, failure model, excluded failures, verifier and required test evidence | Tier table; failure-model statement; read-back procedure; test evidence plan; explicit exclusions |
| ODR-03 | Action vocabulary and independent observation | R1 | Not yet | Identify trusted journal source, completeness boundary, correlation rules, missing/duplicate observation behavior and independence from action source | Source/trust model; typed event examples; ordering/completeness rules; threat cases |
| ODR-04 | Canonical JSON profile | R1 | Not yet | Pin candidate implementation/runtime; define duplicate-key, Unicode, numeric, absent/null and cross-implementation conformance criteria | Profile selection; dependency/version review; conformance vectors/results; compatibility statement |
| ODR-05 | Structured scope and digest | R1 — gated | No, until ODR-04 accepted | Define scope grammar, path normalization, domain separation, versioning, wildcard prohibition and recomputation semantics | ODR-04 approval; scope schema; digest vectors; ambiguity/path traversal tests |
| ODR-06 | Complete-empty obligations vs zero required tests / schema-only plan | R2 | Yes, for the policy distinction only | Freeze a complete, authoritative inventory; distinguish (a) zero cleanup obligations with a proven complete-empty inventory, (b) zero required tests, and (c) an absent/incomplete inventory. A zero-required-test suite is not valid merely because its tier/profile is T0/SCHEMA_ONLY; the immutable qualification plan must explicitly declare and authorize schema-only intent. Unplanned obligations must be discoverable and cannot be silently omitted. | Approved examples for complete-empty obligations and plan-authorized SCHEMA_ONLY; inventory completeness fields/proof; required/optional aggregation conformance to PR #64 §5.1; adversarial vectors for absent inventory, zero required tests without plan authorization, and unplanned obligations |
| ODR-07 | Post-finalization telemetry and receipt boundary | R1 — strongly gated | No; defer until prerequisites close | ODR-02/03/04/05/06/08; resolve #71/#72/#75 conflict; specify package/stream identity, boundary, storage, non-dispositive isolation, crash/retry/idempotency | All prerequisite approvals; finalization protocol; sequence/boundary examples; crash-window and injection tests |
| ODR-08 | Decision immutability and supersession | R2 | Yes | Define refusal/cancel safe path sufficiently to prevent action under a rejected/stale decision; no implementation until separately specified | Immutable decision examples; revision binding; refusal/cancel state table; stale/mismatch adversarial cases |
| ODR-09 | Mutable fixture expected transition | R2, if narrowly scoped | Yes; coordinate with ODR-01 | Define immutable vs mutable object classes, exact operation allow-list, expected post-state and evidence distinguishing preservation from expected mutation | Fixture classification table; before/after examples; expected-state proof; out-of-policy mutation tests |

### 3.1 Readiness qualifications

- ODR-01, ODR-06 and ODR-08 have enough disclosed semantics for the owner to choose a policy direction, but acceptance would not close all dependent contract details.
- ODR-09 is decision-ready only if approval requires exact expected post-state and mutation authorization. A blanket “mutable fixtures allowed” decision is not decision-ready.
- ODR-02, ODR-03 and ODR-04 need the technical evidence listed above before an informed choice. A narrow decision is possible only if exclusions are explicit.
- ODR-05 cannot be finalized before ODR-04.
- ODR-07 is last in the dependency chain and must not be accepted by copying a recommendation while boundary, durability, identity and recovery inputs remain unresolved.

## 4. Dependency closure and safe decision order

### 4.1 Proposed partial order

~~~text
ODR-04 ───────► ODR-05 ───────────────┐
                                      │
ODR-02 ───────────────────────────────┤
ODR-03 ───────────────────────────────┤
ODR-06 ───────────────────────────────┼──► ODR-07
ODR-08 ───────────────────────────────┤
                                      │
ODR-01 ───────┐                       │
              ├──► Preservation / fixture contract
ODR-09 ───────┘

ODR-01..09 accepted or safely deferred
              └──► normative v0.2 contract freeze
~~~

This is a proposed dependency view, not a certified DAG. A machine-readable typed graph, dangling-edge check and cycle detection remain mandatory before claiming graph closure.

### 4.2 Decision batches

| Batch | Decisions | Independence | Safe sequencing |
|---|---|---|---|
| A — policy foundations | ODR-01, ODR-06, ODR-08, ODR-09 | Can be decided separately; ODR-01/09 should be reviewed together | Owner may decide after reviewing R2 examples; record cross-references |
| B — technical foundations | ODR-02, ODR-03, ODR-04 | Semantically independent, but each needs its own technical qualification package | Complete missing evidence before approval; no implied platform/library selection |
| C — dependent serialization | ODR-05 | Not independent | Wait for ODR-04 acceptance and conformance closure |
| D — finalization | ODR-07 | Not independent | Wait for ODR-02/03/04/05/06/08; reconcile NDP-07/NDP-08 and adversarial matrix |
| E — contract freeze | NDP-01..08 and ODR-01..09 | Conjunctive | Every decision is ACCEPTED or explicitly DEFERRED with a safe fail-closed rule; then reconcile contract/test traceability |

A decision may be REJECTED. Rejection is a completed owner decision, not permission to silently use the recommended option. The contract must be revised to implement the rejected alternative or remain blocked. A DEFERRED decision is not resolved; it is safe only when affected behavior is disabled or classified BLOCKED and cannot contribute to PASS.

### 4.3 Dependency rules

1. A dependent decision cannot become R3 while any required prerequisite is R0/R1/R2.
2. Acceptance of a prerequisite does not automatically accept its dependents.
3. A decision with multiple prerequisites requires all of them accepted at the exact referenced revisions.
4. If a prerequisite revision changes, dependent approvals become stale and must be re-evaluated.
5. A rejected prerequisite blocks dependents until an alternative is explicitly selected and reconciled.
6. A deferred prerequisite blocks any path that would rely on its unresolved behavior.
7. No edge may point from an implementation artifact or test catalogue to an unaccepted proposal while labelling it normative.

## 5. Owner approval and revision matrix

The authoritative register should contain one immutable row per decision revision. Blank fields mean **OPEN**, not default acceptance.

| Field | Requirement |
|---|---|
| decision_id | Stable ODR/NDP identifier |
| decision_revision | Monotonically increasing revision; never overwrite an approved revision |
| decision_package_ref | Exact PR/document path and immutable commit SHA |
| package_digest | Digest of the exact decision package or canonical content |
| selected_disposition | ACCEPTED, REJECTED, or DEFERRED; no implicit default |
| selected_option | Exact option and wording, or explicit alternative |
| rationale | Owner's reason, including rejected alternatives |
| affected_scope | Contract version, clauses, schema fields, validator rules, evidence and tests |
| prerequisites | Exact decision IDs, revisions and approval references |
| approver_identity | Authenticated owner/authorized approver identity |
| approval_timestamp | UTC timestamp from the authoritative record |
| compatibility_impact | Existing v0.1, migration, historical evidence and runtime impact |
| safe_fallback | Required for DEFERRED or unresolved behavior; must fail closed |
| status | OPEN, STALE, ACCEPTED, REJECTED, DEFERRED, or REVOKED |
| supersedes_record | Prior record reference only; never mutate prior history |
| verification_evidence | Evidence references establishing decision-readiness, not implementation pass |

### 5.1 Decision approval state machine

~~~text
OPEN
  ├── insufficient information ──► CLARIFICATION_REQUIRED
  └── decision package reaches R2
          ├── owner accepts ──────► ACCEPTED
          ├── owner rejects ──────► REJECTED
          └── owner defers ───────► DEFERRED

ACCEPTED ── referenced package/prerequisite changes ──► STALE
ACCEPTED ── explicit owner revocation ────────────────► REVOKED
STALE ── re-review exact new revision ───────────────► OPEN
~~~

The transition to ACCEPTED must be an explicit owner action. A maintainer merge, automated status, reviewer comment, generated recommendation or model response cannot make that transition. STALE and REVOKED records remain in history and cannot authorize implementation.

## 6. Approval-to-contract traceability requirements

Each accepted decision must be traceable in both directions.

| Trace direction | Required proof |
|---|---|
| Decision → contract | Exact normative clause IDs and versioned text |
| Contract → schema | Exact fields, types, constraints and compatibility rules |
| Schema → validator | Rule IDs, deterministic outcome and failure classification |
| Validator → evidence | Required artifact/event IDs, identity, provenance and durability |
| Evidence → adversarial test | Named test IDs, expected result and threat addressed |
| Test → execution | Authorized run ID, commit SHA, environment, result and retained evidence |
| Finalization → cleanup | Verified receipt, preservation closure and separate cleanup authorization |

A document reference alone does not close a trace. Proposed test IDs are not execution evidence. No test may be marked passed unless a real run, exact commit, environment and retained result are linked.

## 7. Decision acceptance checklist

A decision may be submitted for owner approval only when all applicable checks pass:

- [ ] Exact decision question and scope are unambiguous.
- [ ] Alternatives, including reject/defer, are stated.
- [ ] Material trade-offs and excluded guarantees are disclosed.
- [ ] Hard prerequisites are accepted at exact revisions.
- [ ] Compatibility and migration impacts are stated.
- [ ] Required evidence and adversarial tests are identified.
- [ ] Safe behavior for missing, stale, conflicting or unknown data is specified.
- [ ] The decision package is immutable and digest/reference-bound.
- [ ] The owner explicitly records option, rationale, approver and timestamp.
- [ ] Dependent decisions are marked stale if any prerequisite changes.

An unchecked item prevents R3 acceptance unless the owner explicitly narrows scope and records the exclusion and safe fallback.

## 8. Current closure result

| Gate | Result | Reason |
|---|---|---|
| ODR decision readiness | PARTIAL | ODR-01/06/08 and constrained ODR-09 are R2; ODR-02/03/04/05/07 need further evidence or prerequisites |
| Dependency closure | NOT PROVEN | Proposed partial order only; no machine-checked typed DAG |
| Owner approvals | OPEN | No explicit owner acceptance records are supplied by this audit |
| Normative contract freeze | BLOCKED | No complete accepted decision set and reconciled contract |
| Implementation authorization | NOT GRANTED | Separate authorization required after contract freeze |
| Qualification / production readiness | NOT ESTABLISHED | No implementation or production-path qualification is authorized by this document |

**Overall HPR-02 disposition: FAIL / BLOCKED.** Documentation progress must not be used to infer implementation readiness, cleanup permission, or approval to touch user data.

## 9. Scope and preservation statement

This correction changes only this Markdown decision matrix on its dedicated Draft PR branch. It does not alter main, other existing PRs or branches, schemas, validators, runtime, workflows, tests, migrations, fixtures, filesystem behavior, installers, uninstallers, cleanup logic, or evidence artifacts. Runs #2–#5 remain immutable. No qualification tests are run or claimed.

## 10. Recommended next step

Complete the missing R1 evidence packages for ODR-02, ODR-03 and ODR-04; then record explicit owner decisions for the independent R2 decisions. Only after ODR-04 is accepted and conformance evidence is available should ODR-05 be closed. ODR-07 remains last. Then perform a machine-checkable dependency graph audit and final contract-to-schema-to-validator-to-evidence-to-test reconciliation.
