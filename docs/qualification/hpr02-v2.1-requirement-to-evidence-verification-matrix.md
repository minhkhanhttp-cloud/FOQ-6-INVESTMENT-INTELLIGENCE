# HPR-02 v2.1 — Requirement-to-Evidence Verification Matrix

**Status:** Documentation-only, non-normative verification matrix for owner review  
**Baseline:** `main` at `54528cc62e63746c294f1ddd9631a57ecf3d7aae` (the reviewed HPR-02 proposal baseline)  
**Related proposal:** HPR-02 v2.0 Normative Evidence Verification Contract (PR #93; draft, open, not owner-approved)  
**Disposition:** HPR-02 FAIL / BLOCKED; ODR-01..09 OPEN; NDP-01..08 not owner-approved; implementation authorization NOT GRANTED  
**Safety:** No schema, validator, runtime, workflow, test, migration, fixture, filesystem, artifact, cleanup, installer, updater, uninstaller, dependency, signing, key, archive, or user-machine changes. No tests or qualification runs performed.

## 1. Purpose and interpretation

This matrix turns the proposed v2.0 Evidence Verification Contract (EVC) into claim-level verification rows. It identifies what each decision would need to prove, the evidence classes, the source that could be authoritative for that specific fact, reviewer acceptance predicates, current evidence limitations, and the boundary of any permissible conclusion.

This is a traceability and readiness artifact, not an approval register. It does not select the recommended ODR/NDP options, convert proposals into normative requirements, or claim that missing evidence has been collected.

The matrix uses the following dispositions:

- **PASS:** every mandatory predicate for the exact claim and scope is demonstrated.
- **FAIL:** reliable evidence demonstrates the claim is false or a required invariant was violated.
- **BLOCKED:** required evidence, authority, completeness, or conflict resolution is missing.
- **NOT ESTABLISHED:** the available audit has not established the claim; for a mandatory closure gate this maps to BLOCKED.
- **OPEN:** the owner decision itself has not been accepted.
- **NOT RUN:** no execution is claimed.

A requirement can have a partial positive observation and still remain BLOCKED overall. Evidence that supports a narrow claim MUST NOT be reused to assert a broader one.

## 2. Evidence class legend

| Code | Evidence class | Permitted proof contribution | Does not prove by itself |
|---|---|---|---|
| EX | Existence / retrieval | An identified record or artifact exists and can be retrieved | Authenticity, truth, completeness |
| IN | Integrity | Exact retrieved bytes match a declared digest | Provenance, semantic correctness, trusted digest origin |
| PR | Provenance / custody | Source, producer, revision, run and custody links are attributable | Correctness of the producer's observation |
| AU | Source authority | The source is qualified for the particular fact it directly controls or observes | Universal authority over adjacent facts |
| OB | Observation / action | A specified action or event was observed by a source with the required trust boundary | Completeness unless the observation boundary is proven |
| PV | Preservation proof | Identity-bound evidence supports a before/after preservation claim | Mutation authorization or cleanup permission |
| DU | Durability | A declared read-back/flush behavior under a defined failure model | Stronger failure models not actually tested |
| CA | Canonicalization | Exact deterministic canonical bytes under an accepted profile | Scope completeness or semantic truth |
| SC | Scope / digest | A defined scope object is serialized and its digest independently recomputed | That the selected scope contains every obligation |
| IV | Inventory completeness | The full obligation population, including an empty population, is reconciled | Test execution or passing results |
| TE | Test evidence | A specific test ran against identified inputs/environment and met its oracle | Untested cases, platforms, threat models |
| RV | Reviewer verification | A separated reviewer evaluated predicates and recorded bounded disposition | Self-authenticating provenance or independent runtime observation |

Source authority is claim-specific. GitHub Actions metadata can be authoritative for GitHub-reported run and artifact metadata, but not for the semantic truth of a FUSE callback sequence. A runner journal can establish what the runner recorded, but is not an independent witness merely because it is separately formatted or uploaded.

## 3. ODR requirement-to-evidence matrix

All rows below describe the evidence contract needed to decide or close the corresponding ODR. Recommended options from earlier decision-support documents remain recommendations only.

| ODR | Claim(s) that must be proved | Required evidence classes | Potential authoritative source(s) | Reviewer acceptance predicates | Current gap / disposition boundary |
|---|---|---|---|---|---|
| **ODR-01 — Preservation event vs proof** | For every required protected object, the exact object/fixture was preserved according to the approved before/after policy; any lifecycle event accurately references the proof. | EX, IN, PR, AU, PV, OB, RV | Exact before/after Sentinel Captures with source/provenance; proof record binding capture IDs, fixture, obligation/decision and comparison policy; independently retrievable immutable evidence bytes. A lifecycle event is only a reference/assertion source. | Verify fixture/object identity is identical across plan, captures and proof; both captures are present and retrievable; capture provenance and digests validate; comparison is performed against the approved expected-state policy; required proof cardinality is satisfied; event references the exact proof; no contradictory mutation or missing capture exists. | Event-only evidence is insufficient. Refusal or cleanup authorization is not preservation proof. No claim of preservation may be accepted until proof identity, source and completeness are established. ODR-01 remains OPEN; its proposed option A is not approved. |
| **ODR-02 — Durability tiers / failure models** | Evidence meets a named durability tier under an explicit failure model and platform/storage scope. | EX, IN, PR, AU, DU, TE, RV | Writer/flush implementation and platform documentation for operation semantics; independent read-back after writer close; platform/storage metadata; failure-model-specific test output and exact environment identity. | Name tier, supported platform/filesystem/storage, included and excluded failures; identify exact bytes, length and digest; prove required write/flush/sync/read-back steps occurred; verify read-back independently; record tool/platform identity; ensure evidence does not claim stronger guarantees than the tested failure model. | Ordinary close, upload, checksum or generic sync call does not establish host-crash or power-loss durability. Run #5 does not establish these stronger tiers. Tier D recommendation remains unapproved; no library/storage choice implied. ODR-02 OPEN. |
| **ODR-03 — Action vocabulary / independent observation** | Intent, authorization, attempt, actual observation, disposition and resulting state are distinct and correctly linked; the journal is complete for the declared observation boundary. | EX, IN, PR, AU, OB, IV, RV | Independently controlled operation observer/journal for the required trust boundary; authorization/decision record; runner journal only for runner-recorded facts; platform/OS observations only for facts those sources directly expose. | Verify typed action vocabulary; actor, obligation, decision, operation and scope identities; ordering/sequence and correlation; source trust domain; observer independence; journal start/end boundary and completeness; duplicates, gaps, refused actions and out-of-scope actions; observed action after refusal is rejected. | Existing probe, runner and inventory share the hosted-runner trust domain; runner predicates evaluate probe-produced fields. No independent external observer E5 identified. A second run/process in the same trust domain is not independent observation. ODR-03 OPEN. |
| **ODR-04 — Canonical JSON** | A named normative canonicalization profile produces deterministic bytes for the declared input domain, with ambiguous/invalid inputs rejected consistently. | CA, IN, PR, TE, RV | Accepted normative algorithm/specification; pinned conforming implementation only after approval; authoritative conformance vectors and independently executed cross-implementation results. | Identify exact spec/profile and version; define UTF-8, key ordering, duplicate-key rejection, Unicode and numeric handling, absent/null distinctions, invalid-input behavior; verify byte-for-byte outputs against vectors; record implementation/runtime/dependency identity; independent recomputation yields identical bytes. | RFC 8785 JCS is a proposal, not an owner-approved selection. Earlier schema tests reported selected JCS vectors, but do not constitute approval of a runtime/library choice or universal conformance. ODR-04 OPEN. |
| **ODR-05 — Scope serialization / digest** | The exact authorized scope is represented unambiguously, bound to its version and population, and its digest is independently reproducible. | CA, SC, IN, PR, AU, IV, TE, RV | Frozen plan/obligation inventory; accepted ODR-04 canonicalizer; independently recomputed digest over the exact structured scope bytes. | Verify scope grammar, target identities, inclusion/exclusion rules, ordering, normalization, version, domain separation and digest algorithm; reject wildcard/implicit expansion/ambiguous paths; bind authorization and observations to the same scope identity/digest; recompute from structured scope; reconcile scope population to ODR-06 inventory. | Hard dependency on ODR-04. Digest equality does not prove scope completeness. ODR-05 must remain BLOCKED until ODR-04 and the relevant inventory basis are accepted. ODR-05 OPEN. |
| **ODR-06 — Zero obligations / zero required tests** | The complete approved plan inventory contains every applicable obligation, including an explicitly justified empty set; zero obligations are distinct from zero required tests. | EX, IN, PR, AU, IV, SC, RV | Frozen approved plan and complete obligation inventory; source-of-truth requirements/fixture/operation population; independently reconciled inventory report. | Verify plan identity/version and freeze boundary; enumerate expected population and inclusion/exclusion rules; reconcile every obligation; distinguish empty obligations array from absent inventory; if empty, require explicit no-obligation declaration, rationale and approval reference; separately reconcile test_requirement required/optional counts; identify unplanned obligations. | Empty test list, absent file, zero execution count or zero required tests do not prove zero obligations. Existing `test_requirement` is already present in PR #67 v0.1 and consumed by validator; normative alignment is still open (NDP-01). ODR-06 OPEN. |
| **ODR-07 — Post-finalization telemetry / receipt boundary** | The finalized dispositive package is closed and immutable; any permitted later telemetry is separately identified and cannot change the result or evidence inventory. | EX, IN, PR, AU, OB, SC, CA, IV, RV | Pre-finalization manifest; finalization receipt binding manifest/run/boundary; Final Result referencing both; separately identified telemetry stream/package if explicitly accepted by owner. | Verify manifest freezes the complete pre-finalization inventory; receipt binds exact run, manifest digest and boundary; Final Result references exact manifest and receipt; no post-finalization dispositive record mutates or supplements the package; if telemetry is allowed, prove separate identity, sequence namespace, storage/retention, non-dispositive classification and no input path into result calculation. | Direct proposal conflict: PR #72 prohibits any same-run event after FINALIZED; PR #71 prohibits later dispositive events; PR #75 allows separate non-dispositive telemetry outside finalized inventory. ODR-07 recommendation B is not approved. Until reconciled, terminality/telemetry claims BLOCKED; ODR-07 OPEN. |
| **ODR-08 — Decision immutability / supersession** | Each obligation has an unambiguous decision history and deterministic effective decision; historical decisions are not silently overwritten. | EX, IN, PR, AU, SC, OB, IV, RV | Immutable decision records in the approved plan/run context; owner decision register with revision, rationale, approver, date and scope; linked action observations. | Verify obligation_id, decision_id, operation_id and scope identities/cardinality; detect duplicate/conflicting effective decisions; prove refusal cannot authorize action; if supersession is permitted, validate explicit predecessor/successor links and deterministic selection; if prohibited, ensure no replacement/overwrite path; preserve audit history. | Proposed ODR-08 option A prohibits supersession in v0.2.0, but is not owner-approved. ODR-02/03/06 dependencies affect identity and operation semantics. ODR-08 OPEN. |
| **ODR-09 — Immutable preservation vs mutable expected transition** | Each fixture/object is classified before execution as preserve/observe-only or explicitly mutable; any mutation is separately authorized and matches the expected post-state. | EX, IN, PR, AU, PV, OB, SC, IV, TE, RV | Frozen fixture policy and plan; exact mutation authorization and scope; before/after captures; preservation proof for immutable objects or expected-transition proof for mutable objects. | Verify class is declared before action; immutable objects have no unauthorized change and satisfy preservation proof; mutable objects have exact allowed operation, target scope and expected post-state; actual result matches policy; mutation is never labelled preserved; unplanned/out-of-policy mutation is FAIL; missing proof is BLOCKED. | Proposed ODR-09 option C separates immutable/preservation and mutable/expected-transition classes. Fixture policy and comparison semantics remain unapproved. Preservation and cleanup authorization must remain separate. ODR-09 OPEN. |

## 4. NDP crosswalk and conflict-resolution matrix

The NDP items reconcile the earlier contract/schema/lifecycle proposal chain. Their technical status is not owner approval.

| NDP | Cross-document issue | Evidence needed to close the issue | Acceptance predicate | Current status / dependency |
|---|---|---|---|---|
| **NDP-01 — Test requiredness** | Align PR #64 normative wording with existing PR #67 v0.1 `test_requirement: required|optional` field and validator semantics. | Exact v0.1 schema/validator revision; contract clause mapping; required/optional aggregation examples and compatibility review. | Contract refers to existing field and semantics; no duplicate field, v0.1 schema change or historical reinterpretation. | Technically aligned in PR #73/#82; owner acceptance OPEN. |
| **NDP-02 — Cleanup decision identity** | Distinguish `obligation_id`, `decision_id`, `operation_id`, exact scope and corresponding action observation/journal identity. | Identity/cardinality table; plan-bound examples; duplicate/mismatch adversarial cases; scope binding evidence. | Every decision/action maps unambiguously to its obligation, operation and scope; cardinality and duplicate handling are deterministic. | Partially aligned; cardinality and identity relation remain OPEN. |
| **NDP-03 — Authorization / refusal / supersession** | Refusal cannot authorize an action; conflicting effective decisions and action-after-refusal need deterministic handling; supersession semantics unresolved. | Immutable decision history examples; refusal/action correlation cases; owner-selected supersession rule; effective-decision selection proof. | Missing decision is BLOCKED; duplicate/conflicting decision, mismatched identity, action after refusal or out-of-scope action receives the accepted failure disposition; no silent overwrite. | OPEN; depends on NDP-02 and ODR-08. |
| **NDP-04 — Preservation proof** | Separate Sentinel Capture, Preservation Proof and lifecycle event; decide whether `fixture_preserved` event is mandatory. | Exact capture IDs and provenance; proof schema/semantics proposal; event-to-proof references; missing/contradictory proof cases. | Event never substitutes for proof; proof binds exact before/after captures, fixture and obligation/decision; mandatory event status explicitly decided. | Technical direction aligned; mandatory separate event decision OPEN; ODR-01/ODR-09 dependencies. |
| **NDP-05 — Cleanup disposition** | Define `preserved`, `not_applicable`, `separately_authorized` and preconditions. | Complete plan inventory; explicit disposition examples; per-disposition proof and approval evidence; unplanned obligation cases. | `preserved` requires valid proof; `not_applicable` requires complete inventory and explicit declaration/rationale/approval; `separately_authorized` requires separate exact authorization and outcome proof; missing inventory never means not applicable. | Partially aligned; vocabulary/preconditions OPEN; depends on ODR-01, ODR-06 and ODR-09. |
| **NDP-06 — Evidence flush / durability** | Distinguish write/close/upload from demonstrated durability and define failure-model-specific tiers. | Tier table; platform/storage matrix; operations and read-back evidence; failure-model-specific test plan/results; explicit exclusions. | Each tier's claim is limited to the failure model actually demonstrated; stronger unsupported durability is BLOCKED. | OPEN; maps to ODR-02. No tier or storage guarantee selected. |
| **NDP-07 — Finalization / telemetry** | Resolve PR #72 strict same-run terminality versus PR #71 no later dispositive events and PR #75 separate non-dispositive telemetry. | Explicit owner policy; package/stream identities; sequence namespace; inventory exclusion; non-dispositive proof; no result-calculation linkage; reconciled contract text. | Finalized dispositive package cannot be altered; any allowed telemetry is separate, non-dispositive and cannot supplement or alter result evidence. | BLOCKING CROSS-DOCUMENT CONFLICT; maps to ODR-07 and ODR-02/03/04/05/06/08. |
| **NDP-08 — Acyclic closure** | Preserve two-stage direction: pre-finalization manifest → receipt binding manifest → Final Result referencing both, while resolving atomicity/retry/idempotency. | Exact identities, canonical bytes/digest inputs, receipt semantics, crash-window/failure model, retry equality and idempotency decision evidence. | No circular digest dependency; exact frozen boundary; receipt binds manifest; Final Result references both; recovery/retry cannot create ambiguous or contradictory terminal states. | Design direction aligned, protocol details OPEN; maps to ODR-04/05/07/08 and ODR-02. |

## 5. Current evidence source qualification

The following is the current evidence-source assessment from the read-only audit chain, not a new retrieval or a claim that the artifacts have been re-examined in this step.

| Source / artifact class | What it may establish | What it cannot establish alone | Current qualification |
|---|---|---|---|
| GitHub Actions run metadata | GitHub-reported workflow/run identity, status, timestamps and associated artifact metadata | Actual semantic correctness of probe observations | Useful platform evidence; claim-specific |
| Workflow and probe source at exact commit | Code available at a particular revision; reviewable logic | That the identified code actually executed unless bound to run inputs; runtime event truth | Source review partial; branch-ref selection weaker than pre-approved immutable source binding |
| Runner trial records / correlation checks | What runner recorded and how its predicates evaluated probe fields | Independent truth of probe-produced event fields | Same execution trust domain as probe |
| Runner journal / manifest | Recorded trial chronology and internal file-set/hash consistency | Independent observation or completeness against all normative obligations | Structural evidence only; same hosted-runner domain |
| Inventory tool output | Re-read and structural reconciliation of files within its execution domain | External witness or complete normative inventory absent authoritative obligation source | Structural verifier, not independent semantic observer |
| GitHub artifact digest metadata | Agreement between inspected archive bytes and platform-reported digest | Producer authenticity, semantic truth, full chain of custody | Byte-integrity corroboration for inspected artifacts |
| Independent external observer | Could establish decisive events if its identity, trust boundary, coverage and custody are qualified | Anything outside its declared observation scope | No independent external observer E5 identified in reviewed material |
| Reviewer report | A reviewer’s procedure, findings and bounded disposition | Self-authenticating trust or an event the reviewer did not observe | Reviewer independence and complete reproducible package NOT ESTABLISHED |

### 5.1 Historical run boundary

| Run | Known result | Permitted claim | Not permitted |
|---|---|---|---|
| #2 | Workflow job SUCCESS; evidence manifest BLOCKED (0/9) | Workflow job reported success; evidence manifest was blocked | Probe/qualification PASS |
| #3 | Workflow job SUCCESS; evidence manifest BLOCKED (0/9) | Workflow job reported success; evidence manifest was blocked | Probe/qualification PASS |
| #4 | Nine probe outputs reported CALL-IN-FLIGHT; correlation failed due to stale pre-reply field names | Probe reported those outputs; runner correlation contract failed | Qualification PASS |
| #5 | 9/9 corrected runner correlation trials passed within synthetic hosted-Linux FUSE CALL-IN-FLIGHT scope | Bounded runner/probe contract result for those nine trials | Independent semantic observation, power-loss durability, production recovery, kernel-internal interruption, or HPR-02 PASS |

Runs #2–#5 and their original evidence artifacts remain immutable. This matrix does not retrieve, rewrite, reclassify, or upgrade them.

## 6. Cross-ODR dependency and cycle review

The currently supported logical edges are:

- ODR-04 → ODR-05: canonicalization is a hard prerequisite for canonical scope serialization/digest.
- ODR-06 → ODR-05: where scope population is defined by obligations, completeness of the inventory is needed to establish scope completeness.
- ODR-03 + ODR-08 + ODR-06 → decision/action/obligation identity and completeness claims.
- ODR-01 + ODR-09 → preservation proof and fixture outcome classification.
- ODR-02 + ODR-03 + ODR-04 + ODR-05 + ODR-06 + ODR-08 → ODR-07 receipt/finalization policy.
- ODR-07 + NDP-08 → finalization boundary, manifest, receipt and Final Result relationship.

These are logical prerequisite edges, not a certified dependency DAG. A complete graph audit still needs the accepted normative definitions for every node, edge type, cardinality, optionality and safe-defer behavior. No cycle-free conclusion is claimed from this document alone.

### 6.1 Non-substitution rules

1. A preservation event is not a Preservation Proof.
2. A cleanup refusal is not proof that protected state was preserved.
3. A runner-local journal is not an independent Action Observation.
4. A checksum match is not provenance or semantic truth.
5. Canonical JSON conformance is not scope completeness.
6. A scope digest is not proof that all obligations were inventoried.
7. Zero required tests is not zero obligations.
8. A manifest is not a finalization receipt.
9. A receipt is not proof of durability beyond its demonstrated failure model.
10. A post-finalization telemetry record cannot become dispositive evidence unless the accepted contract explicitly permits it; the current conflict remains unresolved.
11. A successful workflow is not a qualification PASS.
12. A requirement-level PASS is not ODR closure, HPR-02 PASS, release readiness or implementation authorization.

## 7. Reviewer verification record template

The following is a documentation template only. It is not a schema proposal or implementation instruction.

| Field | Reviewer must record |
|---|---|
| requirement_id / revision | Exact ODR/NDP/requirement identifier and applicable contract revision |
| claim | One atomic, falsifiable claim |
| scope | Object, platform, run, commit, environment, time window and exclusions |
| evidence_refs | Exact immutable evidence IDs/URLs/digests |
| source_identity | Producer, observer, trust domain and data path |
| authority_basis | Why source is authoritative for this fact |
| evidence_dimensions | EX/IN/PR/AU/OB/PV/DU/CA/SC/IV/TE/RV results |
| acceptance_predicates | Each predicate and observed result |
| completeness | Expected population, denominator, omissions, duplicates and reconciliation |
| conflicts | Conflicting evidence, precedence rule or unresolved status |
| reviewer_independence | Personnel, source, data, tooling, trust-domain and decision separation |
| claim_boundary | Strongest statement supported and explicit non-claims |
| disposition | PASS / FAIL / BLOCKED / NOT ESTABLISHED / NOT APPLICABLE |
| reviewer_record | Reviewer identity, authority, rationale, timestamp and applicable revision |

A record with missing mandatory fields cannot support PASS. A blank field is not an implicit NOT APPLICABLE.

## 8. Adversarial verification catalogue

These are proposed future review/test cases, not executed tests.

| ID | Adversarial condition | Required reviewer outcome |
|---|---|---|
| EV-01 | Preservation event exists but no valid before/after proof | BLOCKED |
| EV-02 | Preservation proof references different fixture/capture identity | FAIL |
| EV-03 | Cleanup refused but state was not independently captured | BLOCKED |
| EV-04 | Digest matches but trusted reference digest provenance is absent | BLOCKED |
| EV-05 | Same-host second verifier is labelled independent witness | BLOCKED |
| EV-06 | Journal omits an observed action or sequence segment | BLOCKED or FAIL per established completeness/contradiction evidence |
| EV-07 | Action occurs after refusal or outside approved scope | FAIL |
| EV-08 | Duplicate JSON keys or ambiguous numeric/Unicode input | Reject input under the accepted canonicalization profile; no PASS |
| EV-09 | Canonical bytes match but scope omits an obligation | BLOCKED / FAIL per inventory evidence; digest cannot cure omission |
| EV-10 | Empty test list is presented as proof of zero obligations | BLOCKED |
| EV-11 | Empty obligations inventory lacks completeness proof and explicit declaration | BLOCKED |
| EV-12 | Claimed durability tier exceeds the tested failure model | BLOCKED |
| EV-13 | Finalization receipt references a different manifest digest | FAIL |
| EV-14 | Post-finalization telemetry changes or supplements the dispositive result | FAIL |
| EV-15 | Post-finalization telemetry policy is ambiguous between PR #72/#71/#75 | BLOCKED |
| EV-16 | Decision history is overwritten or conflicting effective decisions exist | FAIL |
| EV-17 | Mutable fixture transition is labelled preserved | FAIL |
| EV-18 | Reviewer is sole producer/approver of decisive evidence | BLOCKED where independence is mandatory |
| EV-19 | Evidence is bound to a different commit, run, platform or policy revision | BLOCKED |
| EV-20 | Workflow SUCCESS is used to claim HPR-02 PASS despite blocked requirements | FAIL |

Expected outcomes above remain proposed until the owner approves the normative contract and the exact failure semantics.

## 9. Decision-readiness and closure status

| Item | Current status | Reason |
|---|---|---|
| ODR-01 | OPEN | Proof/event semantics and ODR-09 fixture boundary not owner-approved |
| ODR-02 | OPEN | Durability tiers/failure models and platform evidence not approved |
| ODR-03 | OPEN | Independent journal source and completeness model not established |
| ODR-04 | OPEN | RFC 8785 direction proposed; exact implementation/profile approval pending |
| ODR-05 | OPEN | Depends on ODR-04 and complete scope population |
| ODR-06 | OPEN | Complete plan inventory and empty-inventory semantics not approved |
| ODR-07 | OPEN | Terminality/telemetry cross-document conflict unresolved |
| ODR-08 | OPEN | Immutable decision/supersession policy not approved |
| ODR-09 | OPEN | Immutable versus mutable fixture policy not approved |
| NDP-01 | OPEN | Technical alignment, owner acceptance pending |
| NDP-02..03 | OPEN | Identity/cardinality and authorization/refusal/supersession unresolved |
| NDP-04..05 | OPEN | Proof/event requirement and disposition preconditions unresolved |
| NDP-06 | OPEN | Durability model unresolved |
| NDP-07 | BLOCKING / OPEN | Direct terminality/telemetry conflict |
| NDP-08 | OPEN | Two-stage direction aligned; receipt/atomicity/retry/idempotency details unresolved |
| Independent semantic observation | NOT ESTABLISHED | No external independent observer identified |
| Reproducible reviewer package | NOT ESTABLISHED | No complete independent package identified |
| Dependency graph certification | NOT DONE | Normative nodes/edges not owner-approved |
| HPR-02 | FAIL / BLOCKED | Mandatory ODR and evidence gates remain open/unverified |
| Implementation authorization | NOT GRANTED | Separate explicit authorization absent |

## 10. Conditions before v2.1 can be accepted as a verification baseline

- [ ] Owner confirms that this matrix accurately reflects the intended claims and does not silently approve any ODR/NDP option.
- [ ] Every row is reconciled against the exact applicable source PR/revision and the authoritative decision register.
- [ ] Every claim is split into atomic, falsifiable statements where necessary.
- [ ] Required versus supplementary evidence is explicitly identified.
- [ ] Source authority and independence requirements are approved per claim, not generically.
- [ ] ODR-07/NDP-07 conflict is resolved and PR #71/#72/#75 text is reconciled.
- [ ] ODR-04/05/06 prerequisites are closed before scope-digest completeness can PASS.
- [ ] ODR-01/03/09 preservation, action and fixture semantics are reconciled.
- [ ] ODR-02 durability claims are tied to explicit failure models and evidence.
- [ ] ODR-08 decision identity and immutability semantics are reconciled with NDP-02/03.
- [ ] Historical Runs #2–#5 remain interpreted within their recorded scope.
- [ ] Reviewer independence and claim boundaries are accepted.
- [ ] Separate implementation authorization is obtained before any technical work.

## 11. Explicit non-authorization and final disposition

This matrix does not authorize any implementation, test, workflow dispatch, probe, qualification, fault injection, migration, artifact retrieval or mutation, cleanup, signing, key management, archival service, schema/runtime/dependency change, fixture operation, installer/updater/uninstaller activity, or user-machine operation.

No existing PR, branch, workflow, test, schema, validator, runtime, fixture, run, or historical evidence artifact is changed by this document. Runs #2–#5 remain immutable.

**HPR-02 remains FAIL / BLOCKED. ODR-01..09 remain OPEN. NDP-01..08 remain not owner-approved. Implementation authorization remains NOT GRANTED.**

---
**End of proposed HPR-02 v2.1 Requirement-to-Evidence Verification Matrix.**
