# HPR-02 v2.2 — Evidence Source Qualification & Authority Registry

**Status:** Documentation-only proposal for owner review; not normative and not an evidence qualification result.  
**Baseline:** main at 54528cc62e63746c294f1ddd9631a57ecf3d7aae (observed 2026-12-23).  
**Related proposals:** HPR-02 v2.0 (PR #93) and v2.1 (PR #94), both observed draft/open/unmerged when this work began.  
**Disposition:** HPR-02 FAIL / BLOCKED; ODR-01..09 OPEN; NDP-01..08 not owner-approved; implementation authorization NOT GRANTED.

## 1. Purpose and boundary

This registry qualifies evidence sources for specific claim types, not evidence items in the abstract. It records what a source directly controls or observes, what it may corroborate, what it cannot prove, its trust-domain boundary, and the evidence still missing.

This document does not claim that sources or artifacts were freshly retrieved, independently re-examined, or newly qualified in this step. Assessments are bounded by the prior read-only audit record and v2.1 matrix. Where exact source identifiers, artifact bytes, run IDs, revisions, or independent attestations were not established there, they are marked NOT IDENTIFIED or NOT ESTABLISHED.

A source is not authoritative merely because it is hosted by GitHub, uploaded as an artifact, hashed, or repeated in multiple files.

## 2. Qualification vocabulary

| Status | Meaning |
|---|---|
| AUTHORITATIVE — BOUNDED | Directly controls or observes the exact fact named; conclusion limited to that fact and native scope. |
| CORROBORATING | Supports consistency or context but is insufficient as primary proof. |
| SELF-REPORTED | Records what its producer says happened; independent observation is not established. |
| UNQUALIFIED | Identity, authority basis, provenance, or required trust boundary is not established. |
| NOT IDENTIFIED | No concrete source satisfying the required role has been identified in reviewed evidence. |
| NOT APPLICABLE | Does not bear on the claim; rationale required. |

Qualification dimensions remain separate: source identity; producer/controller; trust domain; direct observation/control; provenance; integrity; completeness boundary; independence; temporal/revision binding; retention/retrievability. A PASS on one dimension cannot compensate for failure or unknown status on another.

## 3. Source registry

| ID | Source class | Bounded authoritative fact, if any | Cannot establish alone | Trust-domain / independence assessment | Current qualification |
|---|---|---|---|---|---|
| SRC-01 | GitHub Actions run metadata | GitHub-reported workflow/run identity, event, status, timestamps and platform metadata | Semantic truth of probe events; correctness of runner assertions; durability or recovery behavior | GitHub is authoritative for its own records, not an independent observer of workload semantics | AUTHORITATIVE — BOUNDED for GitHub-reported metadata |
| SRC-02 | Workflow/source code at exact commit | Exact source contents and revision available in repository | That source executed in a particular run; runtime behavior matched source intent | Repository authority for content; execution linkage needs run-to-commit/input binding | AUTHORITATIVE — BOUNDED for source contents; execution linkage UNESTABLISHED |
| SRC-03 | Runner-produced trial records / correlation output | What runner recorded and how its predicates evaluated supplied fields | Independent truth of probe-produced fields; events outside runner boundary | Same hosted-runner trust domain as probe in reviewed Runs #2–#5 | SELF-REPORTED |
| SRC-04 | Probe output / probe journal | Values and events reported by probe process | External confirmation that reported event occurred; platform truth beyond probe capability | Same hosted-runner trust domain; runner predicates consume probe fields | SELF-REPORTED |
| SRC-05 | Runner manifest / inventory tool output | Records enumerated by tool under configured input and traversal boundary | Completeness of normative obligation population without authoritative population and reconciliation | Runner-local tool/input boundary; may share producer/control domain | SELF-REPORTED for its inventory; normative completeness UNESTABLISHED |
| SRC-06 | GitHub artifact service metadata | GitHub-reported artifact existence, identity, size, timestamps, expiry and run association where exposed | Semantic correctness, producer truth, complete custody, or durability beyond platform guarantees | Platform metadata authority for hosted artifact record; content needs separate checks | AUTHORITATIVE — BOUNDED for platform-reported artifact metadata |
| SRC-07 | Recomputed digest over retrieved artifact bytes | Byte equality of exact retrieved bytes to independently recomputed/compared digest | Who created bytes, trustworthiness of digest origin, semantic validity, completeness, or truth | Integrity can be independently repeated; input provenance remains separate | AUTHORITATIVE — BOUNDED for byte-integrity claim only, when exact bytes and method are retained |
| SRC-08 | Reviewer report / audit summary | What named reviewer says they examined and concluded within recorded scope | Independence without identity/control separation; omitted raw facts; reproducibility without exact references | Reviewer separation and reproducible package not established in reviewed record | UNQUALIFIED for independent-review claims; potentially corroborating for review-process history |
| SRC-09 | Independent external observer (E5) | Would need to directly observe relevant action/event outside subject runner/probe trust domain | Cannot be replaced by another process/job/file in same trust domain | No qualifying external observer identified in reviewed evidence | NOT IDENTIFIED |
| SRC-10 | Before/after preservation captures and proof chain | Would bind protected-object identity, capture provenance, comparison policy and before/after state | Lifecycle event, cleanup decision, or generic run success is not preservation proof | No complete identity-bound independently reviewable chain established | NOT ESTABLISHED |
| SRC-11 | Platform/storage durability evidence | Would establish operation semantics and read-back under named failure model/platform | Stronger failures than tested; generic close/upload/checksum does not prove power-loss durability | Exact storage stack, failure model and independent read-back source not established | NOT ESTABLISHED |
| SRC-12 | Approved canonicalization profile and conformance evidence | Would establish deterministic byte representation for exact input domain once owner-approved and conformantly tested | Scope completeness, semantic truth, or approval inferred from selected test vectors | RFC 8785 JCS remains a proposal, not owner-approved | UNQUALIFIED as normative profile |
| SRC-13 | Authoritative obligation population / frozen plan | Would establish denominator and expected obligation population if authority, freeze boundary and reconciliation are proven | Test execution, passing tests, or completeness inferred from empty test list | No complete authoritative population plus independent reconciliation identified | NOT ESTABLISHED |
| SRC-14 | Finalization manifest, receipt and Final Result | Would establish frozen evidence boundary and acyclic linkage if identities, canonical bytes and protocol are defined | Telemetry policy, atomicity, retry/idempotency, or terminality by naming alone | ODR-07 conflict unresolved; protocol details and owner decision absent | UNQUALIFIED pending ODR-07/NDP-07/NDP-08 |
| SRC-15 | Immutable decision register / authorization records | Would establish decision history, approver, scope, refusal and effective-decision semantics if immutable and complete | Actual action observation; silent supersession detection without complete identity/history | ODR-08 and NDP-02/03 semantics not owner-approved | NOT ESTABLISHED |
| SRC-16 | Fixture policy and expected-transition evidence | Would establish predeclared immutable/mutable classification and exact allowed post-state | Preservation of mutable objects or authorization inferred from observed state | ODR-09/NDP-04/05 policy and proof semantics unresolved | NOT ESTABLISHED |

## 4. Trust-domain map and independence rules

For reviewed Runs #2–#5, runner, probe, and inventory/correlation tooling operate within the hosted-runner trust domain. Runner predicates evaluate fields produced by the probe. Their outputs can be mutually consistent while sharing a common failure, manipulation, or blind spot.

Therefore:
- Multiple files from one run are not multiple independent witnesses.
- A second process, job, workflow run, or artifact upload in the same controlling trust domain does not by itself establish independence.
- Hashing runner output protects byte identity after retrieval; it does not make the underlying observation independent.
- GitHub run/artifact metadata is authoritative for platform-reported metadata, not semantic truth of workload events.

For any claim requiring an independent observer, the reviewer MUST document:
1. Observer identity and controlling principal.
2. Execution host/platform and administrative control.
3. Whether the observer consumes the subject's assertion or observes through a separate channel.
4. Data path, credentials and ability to alter subject evidence.
5. Time synchronization and event-correlation method.
6. Completeness boundary and failure modes.
7. Evidence custody and independently reproducible retrieval.

If any mandatory element is unknown, independence is NOT ESTABLISHED and the claim remains BLOCKED. This document does not select or authorize a new external witness service or trust infrastructure.

## 5. Claim-to-source authority matrix

| Claim | Primary source required | Permitted corroboration | Insufficient substitutes | Current status |
|---|---|---|---|---|
| GitHub workflow completed with reported status X | SRC-01 | SRC-06, exact run-linked source revision | Runner paraphrase of workflow status | Bounded platform claim only |
| Exact code revision contains implementation X | SRC-02 at immutable commit | Review diff, commit metadata | Branch name or unpinned URL | Source contents verifiable; execution linkage separate |
| Probe observed event X | Probe output plus defined observation contract | Runner chronology/correlation | Green status, duplicate runner logs | Self-reported; independent truth not established |
| Action X actually occurred outside runner assertion | Independent observer appropriate to action | Runner/probe records | Same-domain second job/process | BLOCKED; SRC-09 not identified |
| Artifact bytes are unchanged | Exact retrieved bytes plus recomputed digest | GitHub artifact metadata | Filename, size, displayed digest without recomputation | No specific artifact requalified in this step |
| All obligations are inventoried | Approved authoritative population plus independent reconciliation | Inventory tool output | Empty test list, file count, runner-generated inventory alone | BLOCKED |
| Protected fixture was preserved | Identity-bound before/after captures plus accepted proof policy | Lifecycle event referencing proof | Preservation event alone; cleanup refusal | BLOCKED |
| Durability tier D was met | Defined storage/platform evidence plus failure-model-specific read-back/test | Platform documentation and run metadata | Close, upload, checksum, generic success | BLOCKED |
| Canonical bytes conform | Owner-approved exact profile plus authoritative vectors and independent recomputation | Existing selected test vectors | Proposal text or single implementation test | BLOCKED |
| Scope digest represents complete approved scope | ODR-04 canonical bytes plus frozen authoritative population and independent digest recomputation | Manifest and plan metadata | Digest equality alone | BLOCKED |
| Finalization boundary is immutable and telemetry policy respected | Owner-approved ODR-07/NDP-07/NDP-08 protocol plus manifest/receipt/result linkage | Platform metadata | Filename conventions or post-hoc summary | BLOCKED |
| Decision history is immutable and effective decision unambiguous | Approved decision register and complete identity/correlation model | Reviewer report | Latest-record-wins assumption | BLOCKED |

## 6. Evidence Gap Register

These gaps do not assert that evidence is impossible to obtain. NOT IDENTIFIED means no qualifying source was established in reviewed material; feasibility requires separate authorized investigation.

| Gap ID | Required evidence / decision | Related ODR / NDP | Current state | Closure evidence required | Consequence while open |
|---|---|---|---|---|---|
| GAP-01 | Independent external observer beyond runner/probe trust domain | ODR-03; NDP-02/03 | NOT IDENTIFIED | Observer architecture, trust-boundary analysis, direct event evidence, correlation and independent review | Independent action claims BLOCKED |
| GAP-02 | Complete preservation proof chain | ODR-01/09; NDP-04/05 | NOT ESTABLISHED | Protected-object identity; before/after captures; provenance/integrity; approved comparison policy; proof-to-event linkage | Preservation and cleanup disposition claims BLOCKED |
| GAP-03 | Durability evidence under named failure models | ODR-02; NDP-06/08 | NOT ESTABLISHED | Tier definition; platform/storage scope; operation semantics; independent read-back; failure-model-specific results and exclusions | Durability claims beyond bounded observed behavior BLOCKED |
| GAP-04 | Authoritative complete obligation inventory, including justified empty inventory | ODR-06; ODR-05; NDP-01/05 | NOT ESTABLISHED | Approved source population, version/freeze boundary, inclusion/exclusion rules, independent reconciliation and zero-obligation rationale/approval | Scope completeness and zero-obligation claims BLOCKED |
| GAP-05 | Owner-approved canonicalization profile and full conformance basis | ODR-04; ODR-05; NDP-08 | NOT ESTABLISHED | Exact algorithm/version/input domain/rejection rules; owner decision; authoritative vectors; independent cross-implementation results | Canonical scope/digest claims BLOCKED |
| GAP-06 | Exact scope grammar and digest inputs | ODR-05; ODR-06; NDP-02/08 | NOT ESTABLISHED | Scope grammar, identities, exclusions, version/domain separation, exact canonical bytes and independently recomputed digest | Digest cannot prove scope completeness |
| GAP-07 | Finalization receipt boundary and post-finalization telemetry policy | ODR-07; NDP-07/08 | BLOCKING CONFLICT | Explicit owner resolution of PR #71/#72/#75 conflict; manifest/receipt/result identities; telemetry namespace and non-dispositive proof; atomicity/retry/idempotency rules | Finalization and telemetry claims BLOCKED |
| GAP-08 | Decision immutability, refusal and supersession semantics | ODR-08; NDP-02/03 | NOT ESTABLISHED | Owner-approved identity/cardinality model; immutable decision history; refusal/action adversarial cases; deterministic effective-decision rule | Authorization and action correlation claims BLOCKED |
| GAP-09 | Immutable fixture vs mutable expected-transition policy | ODR-09; NDP-04/05 | NOT ESTABLISHED | Pre-action fixture classification; exact mutation authorization; expected post-state; preservation or transition proof as applicable | Fixture lifecycle claims BLOCKED |
| GAP-10 | Reviewer independence and reproducible reviewer package | EVC v2.0; ODR-01..09 | NOT ESTABLISHED | Reviewer identity/separation basis; exact evidence references; retrieval instructions; digest list; predicate-by-predicate record; conflict disclosure | Independent closure review BLOCKED |
| GAP-11 | Evidence retention and durable retrieval period | ODR-02/07; EVC v2.0 | NOT ESTABLISHED | Owner-approved retention period, storage/failure model, retrieval verification and expiry/renewal policy | Long-term auditability claim BLOCKED |

## 7. Evidence qualification record template

Every source used for a mandatory closure claim SHOULD have a record with at least:

| Field | Required content |
|---|---|
| source_id / source_version | Stable identifier and revision |
| source_kind | Platform metadata, source code, runner record, probe output, external observer, capture, inventory, receipt, etc. |
| exact_reference | Immutable URL/ID/path plus run, commit, artifact or object identity |
| producer / controller | Actor or service that created and controls the source |
| trust_domain | Host, platform, account, process and administrative boundary |
| direct_fact | Exact fact the source directly controls or observes |
| authority_basis | Why it is authoritative for this fact |
| evidence_dimensions | Existence, integrity, provenance, authority, independence, semantic validity, completeness, consistency, freshness, retention |
| observation_boundary | What the source can and cannot observe |
| integrity_method | Exact digest/verification procedure, if applicable |
| completeness_rule | Expected population and how omissions/duplicates are detected |
| corroborating_sources | Other sources and whether they share a trust domain |
| conflicts | Contradictory/adverse evidence and disposition |
| reviewer | Identity, separation basis, timestamp and bounded conclusion |
| qualification | AUTHORITATIVE-BOUNDED / CORROBORATING / SELF-REPORTED / UNQUALIFIED / NOT IDENTIFIED |

A source record MUST NOT be marked qualified solely because its file exists, its digest matches, or its producer labels it authoritative.

## 8. Historical run boundary

The historical interpretation remains unchanged:
- Runs #2 and #3: workflow jobs reported SUCCESS while evidence manifests were BLOCKED (0/9).
- Run #4: nine probe outputs reported CALL-IN-FLIGHT, but correlation checks failed due to stale pre-reply field names.
- Run #5: nine of nine trials passed the corrected, bounded CALL-IN-FLIGHT correlation contract.
- Run #5 does not establish power-loss durability, production recovery, kernel-internal interruption, independent external observation, or HPR-02 qualification.

This v2.2 document does not retrieve, modify, reclassify, or upgrade Runs #2–#5 or their artifacts.

## 9. Closure and decision rules

1. Source qualification is claim-specific and version-bound.
2. Missing source, unknown authority, unproven independence, incomplete population, stale revision, or unresolved material conflict yields BLOCKED for a mandatory claim.
3. A source can be authoritative for one fact and self-reported or irrelevant for another.
4. Integrity is not provenance; provenance is not authority; authority is not independence; independence is not completeness.
5. A source registry does not close the ODR that requires the evidence.
6. Owner decisions must resolve normative conflicts before evidence can be evaluated against a stable contract.
7. Future evidence collection, external service use, new trust infrastructure, test execution, artifact retrieval or mutation requires separate scope and authorization where applicable.

## 10. Explicit non-authorization and safety constraints

This proposal does not authorize schema, validator, runtime, workflow, test, fixture, dependency, filesystem, artifact, cleanup, installer, updater, uninstaller, signing, key, archive, or user-machine changes. It does not authorize workflow dispatch, probes, fault injection, destructive scenarios, historical artifact retrieval/mutation/deletion/expiry/replacement, external witness procurement, or merging this or related draft PRs.

Runs #2–#5 remain immutable. PR #93 and PR #94 remain independent draft proposals. No owner decision is inferred from continued drafting.

## 11. Acceptance checklist

- [ ] Owner accepts or rejects the source-qualification vocabulary and required record fields.
- [ ] Each mandatory claim has an identified primary source and explicit authority basis.
- [ ] Trust domains and independence requirements are accepted.
- [ ] GAP-01..11 have an owner-approved disposition, including explicit accepted residual risks where applicable.
- [ ] ODR-01..09 and NDP-01..08 are reconciled; no proposal is silently promoted to normative.
- [ ] ODR-07/NDP-07 conflict is explicitly resolved.
- [ ] Reviewer independence and reproducible package requirements are accepted.
- [ ] Separate implementation authorization is granted before any technical implementation.

Until these conditions are met, v2.2 remains a proposal, source gaps remain open, and HPR-02 remains FAIL / BLOCKED.

---
**End of proposed HPR-02 v2.2 registry.**
