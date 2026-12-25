# HPR-02 v4.9 — NDP-07 / NDP-08 Joint Protocol Reconstruction v0.1

**Artifact class:** DOCUMENT-ONLY / ANALYTICAL RECONSTRUCTION  
**Status:** PROPOSAL — NOT OWNER-APPROVED — NOT NORMATIVE  
**Related work:** PR #71 (NDP proposals), #72 (lifecycle blueprint), #75 (v0.2 contract draft), #82 (NDP consistency review), #98 (cross-decision conflict audit), #99 (dependency graph/cycle analysis), and PR #124 (v4.9 baseline reconstruction).  
**Implementation authorization:** NOT GRANTED  
**HPR-02:** FAIL / BLOCKED — unchanged

> This document reconstructs a joint protocol proposal for NDP-07 and NDP-08. It does not record an Owner decision, resolve ODR-07/ODR-08, amend a schema or validator, authorize implementation, or establish qualification.

## 1. Executive finding

NDP-07 and NDP-08 are a coupled decision set, not independent items.

- NDP-07 determines the finalization boundary, same-run event admissibility, and treatment of late telemetry.
- NDP-08 determines how the evidence inventory, finalization receipt, and Final Result are bound without circularity, and how interrupted publication is recovered.
- ODR-03 is defined in the authoritative owner-decision register as action vocabulary and action discovery: typed Action Observations, binding to obligation/decision/operation/fixture/scope, and an explicit observation-completeness model. A separate operation journal is one candidate option, not an already accepted authority model.
- ODR-07 governs finalization and lifecycle closure.
- ODR-08 governs decision immutability, supersession, and the effect of later adverse information.
- NDP-02/NDP-03 supply obligation/decision identity and refusal/retry semantics.

The current proposal set contains a material conflict: PR #72 says no event may follow FINALIZED in the same run; PR #71 prohibits later dispositive events; PR #75 allows explicitly non-dispositive telemetry outside the finalized evidence inventory. The latter is not safe or precise until the identity and lifecycle of that telemetry are defined.

**Disposition:** retain the conflict as BLOCKING. The protocol below is a candidate resolution for Owner review only.

## 2. Source reconciliation

| Source | Relevant statement | Reconciliation finding |
|---|---|---|
| PR #71, NDP-07 | One terminal `run_finalized` event binds a closed event-sequence boundary and complete pre-finalization inventory; no later dispositive event. | Establishes terminality for dispositive evidence, but does not fully define a separate telemetry identity domain. |
| PR #72, run state machine | A later event in the same run after FINALIZED is FAIL; terminal receipt binds the closed evidence set. | Strict same-run terminality. |
| PR #75, v0.2 draft | Later non-dispositive telemetry may be permitted if explicitly classified and excluded from inventory/result calculation. | Potentially compatible only if telemetry is not a same-run event and cannot alter the finalized evidence or result. |
| PR #82, NDP consistency review | Direct conflict among #71/#72/#75; owner must choose and define event/run identity, stream, sequence, exclusion and adverse-event handling. | Conflict remains OPEN. |
| PR #98, C-01/C-02/C-14 | Finalization/telemetry, receipt atomicity, and adverse telemetry/supersession are coupled blockers. | Must be resolved jointly with ODR-03/07/08. |
| PR #99, G9/G10 and CY-02/CY-03 | NDP-07 and NDP-08 are CO-DECISION; one authoritative finalization transition is required; adverse telemetry needs a linked new lifecycle. | Supports joint protocol treatment; graph remains proposed, not certified. |

## 3. Candidate NDP-07 policy: strict run closure with a separate follow-up stream

### 3.1 Same-run terminality

Candidate invariant:

1. A run has one authoritative ordered event journal.
2. The accepted finalization receipt closes that journal at an explicit sequence boundary.
3. No event may be appended to that run after the boundary.
4. A duplicate or conflicting terminal receipt is FAIL.
5. Missing, unverifiable, or incomplete closure evidence is BLOCKED.
6. No post-boundary record may modify or supplement the run's manifest, assertions, decisions, captures, flush results, evidence inventory, aggregate classification, or Final Result.

This adopts the stricter interpretation in PR #72 and avoids interpreting “non-dispositive” as permission to append to a closed run.

### 3.2 Late telemetry identity

If late telemetry is required, it is recorded outside the finalized run in a distinct follow-up record/stream. Minimum proposed identity fields:

- `followup_id`: immutable identity of the follow-up record;
- `source_stream_id`: identity of the independent telemetry stream;
- `source_event_id`: identity assigned by the source;
- `related_run_id`: correlation to the finalized run;
- `observed_at` and `received_at`: separate observation and receipt times;
- `source/provenance`: producer, method/version, trust domain and integrity metadata;
- `classification`: informational, review-triggering, or confirmed adverse;
- `payload_digest`: integrity binding for the retained payload;
- `review_case_id`: required when review is opened.

These records are not events in the original run, are not assigned a sequence in its journal, and are excluded from its pre-finalization manifest and original Final Result.

### 3.3 Dispositive classification is effect-based

A record is dispositive in substance if it changes, invalidates, reinterprets, or replaces any accepted decision, evidence item, qualification predicate, aggregate result, or qualification status. A label such as `telemetry`, `informational`, or `non-dispositive` cannot override its actual effect.

Candidate handling:

- Informational telemetry: retain in the follow-up stream; no change to the finalized run.
- Potentially adverse telemetry: open a linked review case; do not silently change the old verdict.
- Confirmed adverse evidence: require an authorized new review/requalification lifecycle under ODR-08; preserve the original run and verdict unchanged.
- If no authorized review decision exists, status of the new review remains OPEN/BLOCKED; the old record remains historically immutable.

A follow-up record may trigger review. It cannot itself grant authority, supersede a decision, or rewrite the original qualification result.

## 4. Candidate NDP-08 protocol: manifest first, receipt as the commit point

### 4.1 Objects and digest boundaries

**Pre-finalization Manifest (PFM)**

The PFM freezes the complete evidence inventory up to the proposed closure boundary. It includes the run identity, protocol/schema versions, last included event sequence, inventory revision, canonicalization profile, and references/digests for all required evidence.

The PFM MUST NOT include its own digest, the finalization receipt, or the Final Result. Its canonical bytes and digest are calculated after the inventory is frozen.

**Finalization Receipt (FR)**

The FR binds at least:

- run identity and finalization identity;
- PFM identity and digest;
- last included event sequence / closure boundary;
- protocol and canonicalization versions;
- computed aggregate classification and its derivation reference;
- receipt identity, issuer/provenance, and integrity metadata.

The FR is the single authoritative commit record that makes finalization effective. It is not a prerequisite that can only be created after an already-effective FINALIZED state.

**Final Result**

The Final Result is a deterministic projection derived from the validated PFM and FR. It references both by stable identity and digest. It is not an input to the PFM digest and is not required to create the FR.

### 4.2 Proposed state transition

`OPEN → EVIDENCE_CLOSING → READY_TO_FINALIZE → FINALIZED`

- `OPEN`: run journal and evidence may be recorded.
- `EVIDENCE_CLOSING`: execution is closed; required evidence is checked and flushed.
- `READY_TO_FINALIZE`: inventory, references, required checks, and aggregate classification validate; PFM is frozen and its digest is verified.
- `FINALIZED`: exactly one valid FR is durably accepted and binds the PFM.

`BLOCKED` and `FAILED` are terminal aggregate outcomes with diagnostic closure records. They must not be silently reopened as the same run.

**Commit-point rule:** before a valid FR exists, the run is not FINALIZED. Acceptance of the unique valid FR is the finalization commit point. This resolves the circularity in which the receipt would otherwise be both prerequisite and consequence of FINALIZED.

### 4.3 Partial publication and recovery

| Observed state | Classification / permitted recovery |
|---|---|
| No PFM | Not finalized; remain in closing or BLOCKED according to missing evidence. |
| PFM written but digest/read-back cannot be verified | BLOCKED; do not issue FR. |
| Valid PFM exists, no FR | Not finalized. A deterministic retry may re-verify the same PFM; it must not invent a different closure boundary. |
| Valid FR exists, Final Result absent | Finalization is committed. Recompute/re-publish the Final Result deterministically from the PFM and FR; do not append a new run event or issue a second effective FR. |
| Retry produces a different PFM digest or closure boundary for the same finalization identity | FAIL or conflict requiring explicit adjudication; never silently replace the original PFM. |
| Multiple different FRs claim the same run/finalization identity | FAIL. |
| FR references missing, mismatched, or unverifiable PFM | BLOCKED if absent/unverifiable; FAIL if contradictory identity/digest evidence is proven. |

This is a logical recovery contract, not a claim that any storage backend currently provides atomic or durable writes.

### 4.4 Idempotency and atomicity requirements still open

Before normative acceptance, specify:

1. Exact idempotency key and uniqueness scope.
2. Canonical serialization, digest algorithm/domain separation, and excluded fields.
3. How PFM and FR writes achieve the declared durability tier.
4. Whether FR creation uses an atomic create-if-absent primitive or an equivalent verifiable mechanism.
5. Crash points before, during, and after FR publication.
6. Recovery authority and handling of ambiguous write outcomes.
7. Retention and independent read-back requirements for PFM and FR.
8. Whether a valid FR can be independently verified without relying on the producer's in-memory state.

No atomicity, crash-safety, or durability guarantee may be inferred from a successful API call, process close, checksum, or hosted-CI artifact upload alone.

## 5. Joint invariant set proposed for Owner review

| ID | Candidate invariant | Failure consequence |
|---|---|---|
| JF-01 | One run has one ordered event journal and one immutable closure boundary. | Contradictory ordering/identity: FAIL; missing boundary: BLOCKED. |
| JF-02 | No same-run event is admissible after finalization. | Proven post-finalization append: FAIL. |
| JF-03 | Follow-up telemetry has a distinct identity/stream and explicit correlation to the closed run. | Missing/unverifiable provenance: BLOCKED; identity collision/forgery: FAIL. |
| JF-04 | Follow-up telemetry cannot mutate original evidence, PFM, FR, or Final Result. | Proven mutation: FAIL. |
| JF-05 | Dispositive effect is determined by semantic impact, not producer-supplied label. | Misclassification that changes a result: FAIL. |
| JF-06 | Adverse follow-up information triggers a linked review/requalification path; it does not rewrite history. | Missing required review: BLOCKED; unauthorized supersession/edit: FAIL. |
| JF-07 | PFM is frozen and verified before FR issuance. | Missing/unverifiable PFM: BLOCKED; digest contradiction: FAIL. |
| JF-08 | Exactly one valid FR is the finalization commit point. | Missing FR: BLOCKED; conflicting FRs: FAIL. |
| JF-09 | Final Result is derived from and references the PFM and FR; it is not included in the PFM digest. | Missing link: BLOCKED; contradictory digest/result: FAIL. |
| JF-10 | Retries are idempotent and cannot change the closure boundary or replace historical evidence. | Ambiguous outcome: BLOCKED; conflicting replacement: FAIL. |

These are proposed invariants only. They must not be added to an active normative baseline without verified authority and approval.

## 6. Dependency closure

| Decision / register | Required joint treatment |
|---|---|
| ODR-03 | Typed action vocabulary/discovery, Action Observation identity and binding, and completeness of action observation. A separate operation journal is one candidate option; source authority/observer independence require explicit specification. |
| ODR-04 / ODR-05 | Canonicalization, scope grammar, digest inputs, inventory identity and revision binding. |
| ODR-06 / NDP-02 | Complete obligation population and stable identity/cardinality before the PFM can claim completeness. |
| NDP-03 / ODR-08 | Refusal, retry, immutable decisions, supersession authority, effective-decision resolution. |
| ODR-07 / NDP-07 | Run terminality, late telemetry, follow-up stream, adverse-event trigger and retention. |
| NDP-08 | PFM/FR/Final Result protocol, commit point, idempotency, partial publication and recovery. |
| PR #124 v4.9 | Conflict register, source/authority/effective-time traceability, QEL completeness and baseline change control. |

PR #99's G9 → G10 CO-DECISION relationship remains appropriate as a proposal. It must not be converted to a certified dependency edge until the joint decision is accepted and all active dependencies are reconciled.

## 7. Adversarial acceptance matrix — specification only

| Case | Input condition | Expected result |
|---|---|---|
| A01 | Same-run event appended after valid FR | FAIL |
| A02 | Follow-up telemetry references unknown run | BLOCKED |
| A03 | Follow-up telemetry attempts to alter PFM/FR/result | FAIL |
| A04 | Telemetry labelled non-dispositive but changes qualification status | Treat as dispositive; require authorized review path |
| A05 | Adverse follow-up record exists but no review authority/decision | Review BLOCKED; original run unchanged |
| A06 | PFM missing or digest cannot be verified | BLOCKED |
| A07 | FR absent after PFM publication | Not FINALIZED; deterministic retry only |
| A08 | FR exists but Final Result projection is missing | Recompute projection; no second FR |
| A09 | Two conflicting FRs | FAIL |
| A10 | Retry changes PFM digest or closure boundary | FAIL / conflict adjudication |
| A11 | Final Result digest/reference disagrees with PFM or FR | FAIL |
| A12 | FR claims durability unsupported by its declared failure model | BLOCKED |
| A13 | Historical verdict is edited instead of creating a linked new review | FAIL |
| A14 | Valid informational follow-up record with no adverse effect | Retain separately; original result unchanged |

These cases are proposed test requirements; no tests were executed by this document.

## 8. Unresolved Owner decisions

The following decisions are still required and are not inferred from this reconstruction:

1. Select strict same-run terminality and approve or reject the separate follow-up stream model.
2. Define the authoritative source and trust model for follow-up telemetry.
3. Define the adverse-event review trigger and who may authorize requalification/supersession.
4. Select the finalization commit-point semantics: FR acceptance as commit point, or an alternative fully specified protocol.
5. Approve the PFM/FR/Final Result identity and digest boundaries.
6. Define atomicity, idempotency, crash recovery, durability tier and independent verification requirements.
7. Define the relationship between the historical run verdict and any later qualification-status notice.

Each decision requires exact scope, rationale, effective boundary, authority basis, approval record and residual risks.

## 9. Explicit non-actions and gate disposition

- No ODR or NDP item is marked ACCEPTED by this document.
- No normative conflict is marked RESOLVED.
- No dependency graph is certified.
- No schema, validator, runtime, workflow, fixture, filesystem, cleanup, or migration change is made.
- No test, T1, production operation, or qualification run is executed.
- Runs #2–#5 and their evidence remain untouched.
- HPR-02 remains **FAIL / BLOCKED**.
- T1 / production qualification remains **NOT AUTHORIZED**.

**Review outcome:** NDP-07/NDP-08 remain a coupled BLOCKING decision package. The candidate protocol is ready for Owner review only after ODR-03/07/08 and the relevant digest/obligation dependencies are reconciled.


## 10. Cross-protocol adversarial reconciliation — source-grounded review

This section tests the 14 proposed cases against the coupled source findings in PR #98 (C-01/C-02/C-14), PR #99 (G8/G9/G10 and CY-02/CY-03), and PR #82. It is an analytical review of test-specification completeness, not execution evidence.

| Case | Source dependency / attack surface | Required oracle detail missing from the current case | Reconciliation result |
|---|---|---|---|
| A01 | ODR-03/G8 + ODR-07/G9; same-run journal after FR | Define what constitutes an append (journal record, durable bytes, accepted API operation); bind run ID, journal ID and sequence boundary. | Direction consistent with PR #72; exact event-journal authority remains OPEN. |
| A02 | ODR-03/G8; follow-up correlation and source trust | Distinguish unknown run from unavailable run registry, malformed correlation, and forged run identity; define source trust lookup. | BLOCKED is plausible for unverifiable reference; forged/contradictory identity needs FAIL. |
| A03 | ODR-07/G9 + ODR-08; mutation of frozen package | Specify byte-level and semantic mutation detection for PFM, FR, evidence objects and projection; define retained baseline digest. | FAIL direction consistent with immutability; independent detection mechanism remains OPEN. |
| A04 | PR #98 C-14; semantic rather than label-based classification | Provide a deterministic effect oracle: which decision, predicate, verdict or qualification-status field changes, and who classifies it. | Correctly identifies relabelling attack; classification authority and predicate registry OPEN. |
| A05 | ODR-08 + governance G0; adverse information without authority | Distinguish receipt of adverse signal, opening review, confirming adverse evidence, and authorizing requalification. | Review may be OPEN/BLOCKED; original verdict must remain unchanged. Authority source not established. |
| A06 | ODR-04/05 + ODR-06; manifest completeness and digest | Define canonical bytes, digest algorithm/domain, inventory revision, obligation population, missing-vs-corrupt distinction. | BLOCKED for absent/unverifiable; FAIL only for proven contradictory digest/identity. |
| A07 | PR #98 C-02; PFM exists, FR absent | Specify whether retry reuses exact PFM bytes and finalization identity; ambiguous write acknowledgment handling. | Not finalized is consistent; retry permission and authority are not yet sufficiently specified. |
| A08 | PR #99 CY-02; FR committed, projection absent | Define deterministic projection version, publication idempotency, and how to distinguish absent from inaccessible/corrupt projection. | Recompute only after verified FR; missing projection is recoverable, mismatch is FAIL/BLOCKED by evidence. |
| A09 | ODR-07/G10; duplicate/conflicting FR | Define uniqueness key, authoritative issuer, concurrency race oracle, and exact duplicate vs semantically conflicting receipt. | FAIL for two distinct effective receipts; exact duplicate delivery may be idempotent, not a second receipt. |
| A10 | ODR-04/05/07; changed digest or boundary on retry | Define idempotency-key scope and whether same key/different request is conflict; preserve first durable candidate. | Conflict must not replace history; FAIL vs BLOCKED depends on whether contradiction is proven or outcome ambiguous. |
| A11 | ODR-04/05; result projection mismatch | Define canonical result schema/version and whether mismatch is derivation error, missing source, or corruption. | Contradictory verified output is FAIL; missing inputs/verification is BLOCKED. |
| A12 | PR #71 NDP-06 + PR #98 C-02; durability claim | Bind claimed tier to explicit failure model, storage semantics, sync/read-back evidence and independent verifier. | BLOCKED when durability is unsupported; successful API response alone is insufficient. |
| A13 | ODR-08 + PR #99 CY-03; historical decision mutation | Define immutable record storage/version chain and evidence proving old verdict was not overwritten. | FAIL for proven historical rewrite; a linked new lifecycle is required but its authority remains OPEN. |
| A14 | PR #75 + PR #82; permitted informational follow-up | Define source trust, payload retention, sequence/replay policy, classification oracle, and proof no result predicate is affected. | Separate stream is only a candidate resolution; this case cannot pass until Owner accepts stream identity and trust model. |

### 10.1 Test-oracle completeness finding

The current A01–A14 table gives expected high-level dispositions, but it is not yet executable or independently adjudicable. Each case needs a fixed input fixture, identity graph, event/receipt bytes, trust assumptions, injected fault point, expected state transition, evidence retained, and a deterministic oracle. In particular:

- A02/A05/A14 depend on ODR-03 source authority and observer independence, not merely schema validity.
- A04/A05/A13 depend on ODR-08 decision immutability and supersession authority.
- A06/A10/A11 depend on ODR-04/05 canonicalization, digest domain and inventory identity.
- A07/A08/A09/A10/A12 depend on ODR-07/G10 commit, durability, retry and recovery semantics.
- A01/A03/A04/A14 depend on an accepted post-finalization event policy.

No A-case can be marked PASS from a document-only review.

## 11. NDP-08 crash-window and retry matrix

The following windows are mandatory design coverage because PR #98 C-02 identifies partial publication and PR #99 CY-02 identifies the receipt/finalization circularity. These are logical fault-injection requirements only; no fault injection or filesystem operation is authorized here.

| Window | Crash / ambiguous outcome | Safe observable state | Required recovery rule | Current status |
|---|---|---|---|---|
| W01 | PFM bytes created, before durable flush | PFM durability UNKNOWN | Do not issue FR; verify exact bytes and tier-specific durability or classify BLOCKED. | OPEN: storage/failure model unspecified. |
| W02 | PFM flush returns, before independent read-back | Write acknowledgment only | Independent read-back and digest verification required before FR. | OPEN: verifier and read-back contract unspecified. |
| W03 | PFM verified, before FR request | PFM exists; run not finalized | Retry may reuse the exact frozen PFM and boundary; no regenerated inventory under same finalization identity. | Partly described; idempotency key OPEN. |
| W04 | FR create-if-absent sent; response lost | Commit outcome ambiguous | Query authoritative receipt store by uniqueness key; never blindly issue a new identity or overwrite. | OPEN: authoritative store/query and atomic primitive unspecified. |
| W05 | FR durable, acknowledgment lost | Possibly FINALIZED, but caller uncertain | Independently retrieve and verify the same FR; if valid, treat as committed; do not issue a second effective FR. | OPEN: independent verification contract unspecified. |
| W06 | FR valid, Final Result not projected | FINALIZED; projection absent | Recompute deterministic projection from immutable PFM+FR; do not reopen journal or create another FR. | Direction present; projection version/idempotency OPEN. |
| W07 | Projection published, read-back unavailable | FR committed; projection visibility UNKNOWN | Retry read-back/publication idempotently; do not mutate FR/PFM. | OPEN: publication semantics unspecified. |
| W08 | Projection digest conflicts with recomputation | Integrity/derivation contradiction | Preserve artifacts; classify FAIL if contradiction is proven, BLOCKED if source bytes/verifier unavailable. | Oracle needs specification. |
| W09 | Two concurrent finalization requests with same key and same PFM | Race to one commit | Exactly one FR wins; loser retrieves/verifies winner; no duplicate effective receipt. | OPEN: atomic uniqueness mechanism unspecified. |
| W10 | Same idempotency key, different PFM digest/boundary | Conflicting request under same identity | Reject conflict; never replace accepted PFM/FR; retain conflict evidence. | Candidate FAIL, but key semantics OPEN. |
| W11 | Exact duplicate FR delivery/replay | Same receipt bytes and identity observed twice | Idempotent read/acknowledgment, not a second issuance; detect replay by receipt identity. | OPEN: replay/receipt identity profile unspecified. |
| W12 | Two distinct FRs for same run/finalization identity | Competing commit records | FAIL; preserve both and block qualification pending authorized investigation. | Consistent with A09; authoritative uniqueness boundary OPEN. |

### 11.1 Minimum protocol decisions before any implementation

The crash matrix exposes unresolved choices that cannot be solved by the current candidate prose:

1. **Authoritative receipt store:** identify the system of record, issuer, access-control boundary, and independent read path.
2. **Atomic uniqueness:** define a verifiable create-if-absent or equivalent transaction primitive, including concurrent writers.
3. **Idempotency:** define key construction, uniqueness scope, request-equivalence rules, retention period and same-key/different-payload response.
4. **Canonicalization:** define serialization version, field ordering, encoding, null/omission semantics, digest algorithm and domain separation for PFM, FR and Final Result.
5. **Durability:** define supported storage tier and failure model; distinguish write acknowledgment, flush, read-back, replication and power-loss guarantees.
6. **Recovery authority:** define who/what may resolve ambiguous commit outcomes and what evidence is retained.
7. **Projection publication:** define whether Final Result is a materialized view, immutable artifact or authoritative record, and its versioned deterministic derivation.
8. **Independent verification:** define verifier identity, trust anchor, independence criteria and reproducible verification inputs.

These are decision requirements, not recommendations that can be silently implemented by the project contributor.

## 12. Cross-document consistency checks

| Check | PR #71 | PR #72 | PR #75 | PR #82 | PR #98 | PR #99 | Finding |
|---|---|---|---|---|---|---|---|
| Same-run post-finalization event | No later dispositive event | No event after FINALIZED | Permits non-dispositive telemetry outside inventory | Explicit conflict | C-01/C-14 blocker | G9/CY-03 co-decision | Not reconciled; candidate separate follow-up stream remains unapproved. |
| Finalization/receipt relationship | Terminal event then receipt/result | Event and receipt bind closure | Receipt acceptance marks FINALIZED | Exact identity/atomicity open | C-02 blocker | CY-02 requires one authoritative transition | Candidate FR commit point is coherent but not yet a proven atomic protocol. |
| Adverse telemetry | Not fully defined | Same-run post-event prohibited | Telemetry label excluded if non-dispositive | Requires Owner choice | C-14 says effect-based | CY-03 separate requalification | New linked lifecycle is a candidate; authority and trigger remain OPEN. |
| Event provenance/observer | Sequence is ordering authority | In-memory validator assumptions | Contract-level evidence provenance | Needs stream/source identity | ODR-03 dependency | G8 precedes G9/G10 | No verified ODR-03 source record located in the inspected default-branch search; do not infer it is absent from repository. |
| Digest and obligation scope | Inventory and digest boundary | PFM then receipt | PFM/FR | ODR-07-linked details open | C-02 dependencies | G1/G2/G8 prerequisites | Canonicalization and obligation-population proof remain prerequisites. |

**Repository retrieval limitation:** targeted GitHub code searches for ODR-03, ODR-04/05, ODR-06, ODR-07 and ODR-08 returned no matches on the default branch. This does not establish that no such records exist on PR branches or in other files. The register source must be located and read before claiming its exact normative wording or closure status.

## 13. Updated disposition and Owner approval boundary

### Work completed in this revision
- Cross-checked all 14 proposed cases against the exact conflict/dependency statements in PR #82, #98 and #99.
- Identified where the expected disposition is too coarse to be a deterministic oracle.
- Added 12 crash/retry windows covering PFM, FR, projection, ambiguous acknowledgments, concurrency and replay.
- Recorded cross-document consistency results without changing any source proposal or normative artifact.

### Still unresolved
- NDP-07 terminality/telemetry policy and follow-up trust model.
- NDP-08 authoritative receipt store, atomic uniqueness, canonicalization, idempotency, durability, crash recovery and projection semantics.
- ODR-03/04/05/06/07/08 source wording and competent authority.
- C-01/C-02/C-14 and CY-02/CY-03 remain unresolved.
- A01–A14 and W01–W12 remain specifications only; none has been executed.

**Owner approval required before normative adoption:** decisions listed in Section 8 remain unapproved. This continuation does not request or imply acceptance of the candidate protocol. No implementation, schema, validator, workflow, filesystem or T1 action is authorized by this document.

**Gate remains unchanged: HPR-02 FAIL / BLOCKED; T1 / Production NOT AUTHORIZED.**


## 14. ODR-03..ODR-08 source recovery — exact register semantics

### 14.1 Source artifacts recovered

The previous retrieval attempt reported no ODR source matches on the default branch. That was a search-scope limitation, not evidence that the source records were absent. The exact source documents were located on their Draft PR branches and read directly:

| Source | Branch / PR | Recovered artifact | Source identity |
|---|---|---|---|
| Authoritative-for-proposal Owner Decision Register v0.1 | PR #76, `docs/hpr02-owner-decision-register-v0.1` | `docs/qualification/hpr02-owner-decision-register-v0.1.md` | blob `0a598cd91526776318bca8faae3a77c409b5bb2f` |
| Decision Impact Matrix | PR #77, `docs/hpr02-v02-decision-impact-matrix-0.1` | `docs/qualification/hpr02-v02-decision-impact-matrix-0.1.md` | blob `dfd11523a3219720a4c3a4720e590d96ee3e6158` |
| ODR-07 adversarial matrix | PR #78, `docs/odr07-adversarial-finalization-matrix-0.2` | `docs/qualification/odr07-adversarial-finalization-matrix-0.2.md` | blob `3b2a456176d39df8931df62475f0ea421fadacc7` |
| ODR-07 cross-document audit | PR #79, `docs/odr07-cross-document-consistency-audit-0.1` | `docs/qualification/odr07-cross-document-consistency-audit-0.1.md` | source read on PR branch |
| ODR-07 decision worksheet | PR #80, `docs/odr07-protocol-decision-table-0.1.md` | `docs/qualification/odr07-protocol-decision-table-0.1.md` | blob `8ecd97809dcbe2891f58dc09406f4574304a3571` |

All are Draft / non-normative / owner-review artifacts. PR #76 explicitly says all ODR-01..09 remain OPEN; a recommendation or listing order is not approval. The term “authoritative-for-proposal” above means the register is the designated decision register in this proposal chain, not that its decisions are already normative or approved.

### 14.2 Exact ODR definitions and option space

| ODR | Exact decision subject in PR #76 | Options / recommendation recorded in source | Reconciliation implication |
|---|---|---|---|
| ODR-03 | **Action vocabulary and action discovery.** How cleanup actions are represented and detected, including how an action lacking a decision binding is detected. | A: closed typed Action Observation vocabulary, with instrumentation responsible for complete observation. B: typed event plus independent operation journal/trusted execution trace. C: adapter-specific observation contracts with declared completeness and identified/signed output. Register recommends B for high-assurance cleanup qualification; A may suit synthetic in-memory tests only. | This is not simply a generic event identity or timestamp-ordering decision. The core issue is completeness and trustworthy attribution of observed protected actions. |
| ODR-04 | **Canonical JSON and canonicalization library.** Which formal specification and implementation version determine exact bytes for record/manifest digests. | A: RFC 8785 JCS with pinned conforming implementation. B: fully specified/versioned repository profile. C: another formal standard with interoperability evidence. Register recommends A subject to compatibility/conformance review. | Must settle duplicate-key rejection, Unicode/numeric behavior, null/absent semantics, pinned runtime/library and cross-implementation vectors before digest-dependent implementation. |
| ODR-05 | **Scope digest serialization.** Exact fields and serialization/hash rules preventing widened or ambiguous authorization scope. | A: canonical structured scope object. B: explicit normalized scope string. C: structured scope plus recomputed canonical digest. Register recommends C; scope exact, wildcards/implicit recursion prohibited unless a bounded typed policy is approved. | ODR-04 is a hard prerequisite. Authorization and Action Observation must bind the same recomputed scope digest; scope includes operation, fixture/root, target set, allowed effects, exclusions and policy reference. |
| ODR-06 | **Zero-obligation / zero-required-test representation.** How to prove no cleanup obligations exist rather than omit the inventory. | A: complete empty inventory plus plan identity/digest. B: typed no-cleanup-obligations declaration, rationale and approval. C: both. Register recommends C for high assurance. | Must distinguish absent/incomplete inventory from a complete empty inventory. Zero required tests is a separate fact; it does not bypass evidence closure or other required checks. |
| ODR-07 | **Post-finalization telemetry policy.** Whether finalization prohibits every subsequent record or only dispositive evidence mutation. | A: strict terminality, no record after receipt in the run evidence stream. B: dispositive terminality; separate telemetry outside finalized package. C: explicit allow-listed non-dispositive trailer. Register recommends B, not selected. | The separate telemetry model is the leading proposal, not a decision. PR #80 further decomposes it into eight independent sub-decisions O7-D01..D08. |
| ODR-08 | **Decision supersession policy.** Whether an authorization/refusal may be replaced before protected action and how one effective decision is preserved. | A: immutable decision/no supersession; a mistake requires new obligation/run or separately specified cancellation. B: explicit supersession chain, acyclic/scope-consistent, forbidden after action begins. C: explicit revocation followed by a new decision. Register recommends A for v0.2.0 initial release, not selected. | This is not yet a generic “new review lifecycle” rule alone. The exact choice affects one-effective-decision cardinality, refusal semantics, retry behavior, and effective-decision resolution. |

### 14.3 Material semantic correction: ODR-03 and PR #99 G8

A previous draft description treated ODR-03 as if its registered subject were event identity, ordering, provenance and observer independence. That description was too broad and is corrected in Sections 1 and 6 above.

The recovered register defines ODR-03 as **action vocabulary and action discovery**. It explicitly offers three observation architectures (closed typed instrumentation; typed event plus independent operation journal; adapter-specific observation contract) and requires an explicit completeness model because absence of an event alone cannot prove absence of an action.

PR #99's G8 dependency group describes ODR-03 more broadly as event/operation journal, source authority, observer independence, correlation and ordering. This is a dependency-graph interpretation/expansion, not the literal ODR-03 question in PR #76. The graph may identify necessary prerequisites, but it cannot silently redefine the decision. Before graph certification, map each G8 concern to:
- the ODR-03 decision choice and acceptance criteria, where it concerns action-observation completeness;
- ODR-01/02 or the relevant evidence-source/authority decisions, where it concerns preservation, durability or source trust;
- explicit cross-cutting protocol requirements, where it concerns event identity/order and observer independence.

Do not treat “independent journal” as selected: it is ODR-03 Option B, recommended only, and remains OPEN.

### 14.4 ODR-07 sub-decision decomposition recovered from PR #80

The earlier joint reconstruction summarized the ODR-07 policy but did not fully expose the eight independent decisions in its dedicated worksheet. The source requires separate Owner selections for:

| Worksheet ID | Decision area | Options / unresolved detail |
|---|---|---|
| O7-D01 | Top-level post-finalization policy | A strict terminality; B dispositive terminality with out-of-package telemetry; C typed trailer. |
| O7-D02 | Telemetry identity boundary | A separate stream under same run ID; B separate package/run-linked identity; C defer telemetry to a separately authorized incident artifact. |
| O7-D03 | Terminal event / receipt / FINALIZED relationship | A receipt authoritative and event references it; B paired records committed atomically; C receipt-only terminal record. |
| O7-D04 | Commit guarantee | A one atomic transaction; B recoverable transaction protocol with authoritative commit marker and proven no-partial-success behavior; C other specified mechanism. |
| O7-D05 | Closure boundary N | A highest included evidence-stream sequence; B exact record-set boundary; C hybrid. |
| O7-D06 | Idempotency identity K | A stable client key; B deterministic server-derived key; C composite request identity plus server-verified candidate digest. |
| O7-D07 | Receipt R integrity binding | A minimal run/M digest/N/digest profile; B extended binding including M identity, K, terminal commit identity, provenance and canonicalization profile; C other versioned field set. |
| O7-D08 | Durability and incidents | A same ODR-02 tier for M/R; B independently declared tiers; C other explicit mapping. Preserve M/R after incident; reassessment requires separately authorized artifact. |

All O7-D01..D08 are explicitly OPEN in PR #80. The worksheet itself is not the authoritative decision register and does not amend the normative contract.

### 14.5 Corrected dependency interpretation

| Concern | Primary decision | Related dependencies | What must not be conflated |
|---|---|---|---|
| Action type vocabulary, binding and observation completeness | ODR-03 | NDP-02/NDP-03, ODR-05, source authority/observer policy | Action observation is not equivalent to finalization event ordering. |
| Canonical bytes and digest profile | ODR-04 | ODR-05, NDP-08 | Existing v0.1 JCS choice does not automatically approve the v0.2 implementation pin. |
| Authorization scope serialization/digest | ODR-05 | ODR-04, ODR-03, NDP-02 | Scope digest is not an event sequence or receipt idempotency key by itself. |
| Complete obligation inventory / empty plan | ODR-06 | NDP-02, ODR-03, NDP-08 | Zero required tests is not zero obligations and neither proves closure. |
| Post-finalization telemetry and receipt boundary | ODR-07 | ODR-02/03/04/05/06/08; NDP-07/NDP-08 | Telemetry classification cannot be inferred from its label; O7-D01..D08 remain separately open. |
| Effective decision and supersession | ODR-08 | NDP-02/NDP-03, ODR-03, ODR-07 | “New lifecycle” is a possible containment pattern, not an accepted supersession policy. |

### 14.6 Source-recovery findings

1. The exact ODR-03..08 question texts and alternatives are now recovered from PR #76, not inferred from later graph summaries.
2. ODR-03's earlier interpretation in this document was materially over-broad; the correction is explicit and retained in the audit trail.
3. ODR-04 → ODR-05 is an explicit dependency in the register.
4. ODR-03 observation completeness and ODR-06 inventory completeness are prerequisites to evidence-closure claims.
5. ODR-07 cannot be decided as a single telemetry label choice; PR #80 separates eight protocol decisions, and PR #78 adds the commit/retry/crash adversarial model.
6. ODR-08 source recommendation is immutable decision/no supersession for v0.2.0, but remains OPEN; it must not be replaced by the more permissive linked-new-lifecycle candidate without an Owner decision.
7. No source artifact was modified by this recovery. Only this v4.9 analytical reconstruction is being extended.

**Updated disposition:** source recovery for the exact ODR-03..08 decision subjects is COMPLETE for the located PR #76/#77/#78/#80 artifacts. Normative authority, Owner approval, complete dependency closure and implementation readiness remain NOT ESTABLISHED. ODR-01..09 remain OPEN; HPR-02 remains FAIL / BLOCKED; implementation and T1/Production remain NOT AUTHORIZED.


## 15. ODR-03/04/05/06 dependency reconciliation — source-grounded

### 15.1 Sources and authority boundary

This reconciliation reads the actual proposal artifacts on their PR branches:

| Source | Artifact | Source branch / PR | Relevance |
|---|---|---|---|
| NDP proposal | `docs/qualification/hpr02-normative-decision-proposal-v0.1.md` | PR #71, `docs/hpr02-normative-decision-proposal-v0.1` | NDP-02 stable decision identity; NDP-03 authorization/refusal |
| v0.2 draft contract | `docs/qualification/hpr02-evidence-v0.2-normative-contract-draft-0.1.md` | PR #75, `docs/hpr02-v02-normative-contract-draft-0.1` | obligation inventory, decision/action binding, digest inputs |
| Owner decision register | `docs/qualification/hpr02-owner-decision-register-v0.1.md` | PR #76, `docs/hpr02-owner-decision-register-v0.1` | exact ODR-03..06 questions and alternatives |
| Decision impact matrix | `docs/qualification/hpr02-v02-decision-impact-matrix-0.1.md` | PR #77, `docs/hpr02-v02-decision-impact-matrix-0.1` | current v0.1 gaps, acceptance predicates, dependencies |
| Requirement-to-evidence matrix | `docs/qualification/hpr02-v2.1-requirement-to-evidence-verification-matrix.md` | PR #94, `docs/hpr02-v2.1-requirement-evidence-verification-matrix` | claim/evidence boundary and dependency cross-check |

All listed sources are open Draft proposals. Their presence and technical content do not establish normative authority, Owner acceptance, or implementation authorization. This section records source-grounded reconciliation only.

### 15.2 Dependency matrix

| Edge | Source-grounded basis | Classification | Consequence if unresolved |
|---|---|---|---|
| NDP-02 → ODR-03 | NDP-02 requires stable `decision_id` bound to run, test, fixture, operation and exact allow-listed scope. ODR-03 requires typed action observations bound to obligation/decision/operation/fixture/scope and an explicit completeness model. | HARD semantic prerequisite for attributable action observation | An observed action cannot be reliably classified as authorized, refused, unbound or out-of-scope. No absence-of-action claim may be inferred. |
| ODR-06 → NDP-02 | PR #75 requires a complete pre-execution obligation inventory and stable `obligation_id`; NDP-02 binds decisions to the cleanup lifecycle. | HARD when decisions are obligation-scoped | The system cannot prove every applicable obligation has a decision or that an apparently empty plan omitted no obligations. |
| ODR-06 → ODR-03 | PR #77 requires rejecting unplanned observed actions and distinguishing complete-empty from absent/incomplete inventory. | HARD for completeness claims; independent action observation remains separately necessary | A complete journal cannot prove the planned obligation population was complete; a complete inventory cannot prove all actual actions were observed. Both are required for a bounded no-unplanned-action claim. |
| ODR-04 → ODR-05 | PR #76 §ODR-04/05 and PR #77 explicitly state canonicalization is a prerequisite to scope serialization/digest. | HARD | Scope digest is not reproducible or interoperable until the canonical byte profile and implementation behavior are fixed. |
| ODR-06 → ODR-05 | PR #94 states inventory completeness is needed where scope population is defined by obligations; scope digest equality does not prove scope completeness. | CONDITIONAL-HARD: applies whenever scope is derived from obligation population | A correctly recomputed digest can still bind an incomplete target/obligation set. |
| ODR-05 → ODR-03 | ODR-05 requires authorization and Action Observation to bind the same recomputed scope digest; ODR-03 requires observation to be attributable to exact operation/scope. | HARD for exact-scope authorization/action matching | Action observation may be genuine but cannot be shown to match the authorized scope. |
| NDP-03 → ODR-03 | NDP-03 says refusal must have no corresponding cleanup action; ODR-03 supplies the action vocabulary and observation-completeness mechanism needed to test that assertion. | HARD | A refusal record alone cannot prove that no action followed. Missing observation completeness leaves refusal enforcement BLOCKED. |
| NDP-03 → ODR-08 | PR #94 crosswalk explicitly leaves decision immutability/supersession unresolved and maps NDP-03 to ODR-08. | CO-DECISION / HARD for effective-decision resolution | Cannot determine which decision is effective if duplicates, revisions or supersession are permitted without an accepted rule. |
| ODR-04/05/06 + NDP-02/03 → NDP-08 | PR #75 requires canonical profile, scope digest inputs, stable identities and complete inventory; NDP-08 binds finalization receipt and result to frozen manifest/boundary. | HARD input prerequisites where these fields enter the frozen package | Manifest/receipt/result binding cannot be fully specified without stable identities, reproducible digests and a complete obligation population. |

### 15.3 ODR-03 — action observation completeness is not generic event ordering

The literal ODR-03 question in PR #76 is action vocabulary and action discovery, including detection of actions without decision binding. Its options are:
- A: closed typed Action Observation vocabulary, with instrumentation responsible for complete observation;
- B: typed event plus independent operation journal/trusted execution trace;
- C: adapter-specific observation contracts with declared completeness and identified/signed output.

The register recommends B for high-assurance cleanup qualification, but B is not selected. PR #77 expressly warns that absence of an event cannot prove absence of an action. PR #94 adds claim-level criteria for source trust, observer independence, journal boundary/completeness, duplicates, gaps, refusal and out-of-scope actions.

Reconciliation:
1. NDP-02 supplies identity binding; it does not itself prove an action was observed.
2. NDP-03 supplies refusal/action prohibition; it does not itself supply the observation channel.
3. ODR-03 must define what was observable, by whom, over which boundary, and how completeness is established.
4. Event ordering, provenance, source authority and observer independence are necessary supporting concerns where they determine completeness/trust, but they must not silently replace the literal ODR-03 decision subject.
5. A runner's own event stream cannot be called independent merely because it is a separate process or file if it shares the same trust domain.

**Disposition:** retain ODR-03 OPEN. Candidate direction: evaluate Option B against an explicit trust-boundary and completeness contract; do not select it in this reconciliation.

### 15.4 ODR-04 / ODR-05 — canonical bytes versus authorized scope

ODR-04 asks for the formal canonical JSON specification/profile and exact pinned implementation. PR #67 reports selected RFC 8785/JCS vectors and a pinned dependency in the v0.1 schema-only workstream. That is evidence about the tested v0.1 branch and its stated test scope; it is not approval of a v0.2 profile, runtime/library pin, or universal conformance. PR #75 v0.2 draft explicitly leaves the algorithm/library choice open. PR #94 likewise treats RFC 8785 as a proposal pending approval.

ODR-05 concerns a different object: a versioned structured authorization scope, including operation, fixture/root identity, target set, allowed effects, exclusions and policy reference. The scope digest must be recomputed from that structured object, then compared across plan, authorization and action observation.

Important non-equivalences:
- Canonical JSON conformance does not establish scope completeness.
- Scope digest equality does not prove every applicable obligation was inventoried.
- A scope digest is not an event sequence number, decision ID, idempotency key, manifest digest or finalization receipt.
- A digest string without reconstructible structured inputs is insufficient to verify scope semantics.

**Disposition:** ODR-04 remains OPEN; ODR-05 remains OPEN and BLOCKED on ODR-04. Where scope population comes from the obligation inventory, ODR-05 also remains BLOCKED on ODR-06 completeness. No algorithm/library or digest grammar is selected here.

### 15.5 ODR-06 — complete-empty obligations versus zero tests

PR #75 proposes a complete pre-execution cleanup-obligation inventory; missing inventory must not mean zero obligations. PR #76 offers three alternatives: (A) complete empty inventory plus plan identity/digest; (B) typed no-cleanup-obligations declaration with rationale and approval; (C) both. The register recommends C, not selected.

PR #77 and PR #94 distinguish cleanup-obligation count from required-test count. The existing v0.1 `test_requirement` field is already present and consumed by the validator; ODR-06 is not authority to add a duplicate field. It concerns a separate plan-bound cleanup-obligation inventory and the proof that its population is complete.

A valid zero-obligation claim therefore needs, at minimum, a frozen plan identity/version, a defined source population and inclusion/exclusion rules, a reconciled complete inventory, and an explicit empty-state declaration/rationale/approval reference if the selected policy requires it. It does not bypass evidence closure, required tests, action observation, or finalization predicates.

**Disposition:** ODR-06 remains OPEN. Candidate direction C is recorded as the register's recommendation only. No empty-plan representation is approved.

### 15.6 Consolidated gap register

| Gap ID | Missing or unsettled item | Affected decisions | Required closure evidence | Current disposition |
|---|---|---|---|---|
| DEP-0301 | Accepted observation vocabulary and action-to-decision identity/cardinality | ODR-03, NDP-02 | Typed positive/negative examples; stable identity map; duplicate/unbound/mismatch cases | OPEN |
| DEP-0302 | Trust boundary, observation source authority, completeness start/end boundary, gap handling | ODR-03, NDP-03 | Source-specific completeness contract and independent evidence for the claimed trust level | BLOCKED |
| DEP-0401 | Owner-approved canonicalization profile and exact v0.2 implementation/runtime pin | ODR-04 | Formal profile, pinned artifact identity, duplicate-key/Unicode/numeric/absent-null vectors and independent cross-implementation results | OPEN |
| DEP-0501 | Versioned structured scope grammar, normalization, domain separation and digest algorithm | ODR-05 | Reconstructible scope object and independent recomputation | BLOCKED on ODR-04 |
| DEP-0502 | Proof that scope population includes every applicable obligation | ODR-05, ODR-06 | Frozen complete obligation inventory and source-population reconciliation | BLOCKED on ODR-06 |
| DEP-0601 | Complete obligation source population and empty-inventory proof | ODR-06 | Approved plan identity, population rules, reconciliation report, explicit empty declaration where applicable | OPEN |
| DEP-0203 | Effective decision cardinality and immutable/supersession rule | NDP-02, NDP-03, ODR-08 | Owner-selected decision history model and adversarial duplicate/refusal/retry cases | OPEN |
| DEP-0801 | Stable identity/digest inputs carried into manifest, receipt and final result without circularity | ODR-04/05/06, NDP-08 | Cross-record identity/digest map plus crash/retry/idempotency proof | BLOCKED pending upstream decisions |

### 15.7 Safe dependency order and non-circularity

The evidence-supported partial order is:

1. Define the approved plan identity, obligation population and completeness boundary (ODR-06).
2. Define stable obligation/decision/operation identity and effective-decision cardinality (NDP-02/NDP-03, coordinated with ODR-08).
3. Establish action vocabulary, trust boundary and observation completeness (ODR-03).
4. Approve canonicalization profile and implementation (ODR-04).
5. Define and independently recompute structured scope digests (ODR-05), using ODR-06 population and ODR-03 action linkage.
6. Only then finalize downstream manifest/receipt/result bindings under NDP-08, while separately resolving ODR-07 terminality/telemetry and ODR-02 durability.

This is a preparation order, not a certified DAG or an assertion that all nodes must be decided in that exact serial order. Work on source discovery and examples may proceed in parallel; no downstream PASS/closure claim may be made before its hard prerequisites are satisfied.

### 15.8 Owner-review questions reserved

The following remain decisions for the Owner and are not answered by this document:
- ODR-03: select A/B/C and approve the required observation trust/completeness boundary.
- ODR-04: select the canonicalization profile and exact implementation/version for v0.2.
- ODR-05: approve scope fields, normalization, domain separation and digest algorithm.
- ODR-06: select A/B/C for complete-empty representation and approve the population authority.
- NDP-02/NDP-03/ODR-08: approve identity/cardinality and immutable-decision/supersession semantics.

**Updated disposition:** this reconciliation is documentation-only and non-normative. ODR-01..09 remain OPEN; NDP-01..08 remain unapproved; the dependency graph remains proposed and uncertified; HPR-02 remains FAIL / BLOCKED; implementation and T1/Production remain NOT AUTHORIZED. No schema, validator, runtime, workflow, fixture, filesystem, evidence artifact or historical run was changed.


## 16. ODR-01/02/09 dependency reconciliation — source-grounded

### 16.1 Recovered source artifacts and status

The following exact proposal artifacts were inspected on their PR branches:

| Source | Artifact | PR / branch | Relevant content |
|---|---|---|---|
| Owner decision register | `hpr02-owner-decision-register-v0.1.md` | #76 / `docs/hpr02-owner-decision-register-v0.1` | Exact ODR-01, ODR-02, ODR-09 options and acceptance criteria |
| ODR-01 branch analysis | `hpr02-v02-odr01-decision-branch-analysis-0.1.md` | #77 / `docs/hpr02-v02-decision-impact-matrix-0.1` | Event-plus-proof versus proof-only; common preservation invariants |
| ODR-02 durability analysis | `hpr02-v02-odr02-durability-tier-analysis-0.1.md` | #77 / same branch | D0–D7 candidate taxonomy, failure-model declaration, receipt and fault boundaries |
| v2.0 normative evidence contract | `hpr02-v2.0-normative-evidence-verification-contract.md` | #93 / `docs/hpr02-v2.0-normative-evidence-verification-contract` | ODR-01/03/04/05/06 claim boundaries and logical prerequisites |
| v2.1 verification matrix | `hpr02-v2.1-requirement-to-evidence-verification-matrix.md` | #94 / `docs/hpr02-v2.1-requirement-evidence-verification-matrix` | ODR/NDP crosswalk, evidence classes, failure dispositions |
| v2.4 decision readiness audit | `hpr02-v2.4-owner-decision-package-readiness-audit.md` | #97 / `docs/hpr02-v2.4-owner-decision-readiness-audit` | Coupled Owner choices, deferral safety and dependencies |
| v2.5 conflict audit | `hpr02-v2.5-decision-conflict-cross-decision-consistency-audit.md` | #98 / `docs/hpr02-v2.5-decision-conflict-consistency-audit` | C-07 through C-10 preservation/mutation/durability conflicts |

All are open Draft proposal artifacts. Their content is source evidence for this reconciliation, not approved normative policy. In particular, wording in a later draft contract that sounds mandatory must not silently override an OPEN ODR decision.

### 16.2 Decision semantics recovered

**ODR-01 — Preservation event versus proof**
- A: event-plus-proof; a designated `fixture_preserved` lifecycle receipt is required in addition to independently verifiable proof.
- B: proof-only; no mandatory `fixture_preserved` event, but the proof bundle still binds authorization, operation, scope, observation coverage and before/after state.
- C: sentinel comparison alone; the register lists this as an option, but it does not by itself settle proof provenance, applicability or independent verification.
- The PR #77 branch analysis explicitly says an event alone is never proof and absence of an event is never proof that no action occurred.
- No branch is selected. The lifecycle state machine must not hard-code a mandatory preservation event while ODR-01 remains OPEN.

**ODR-02 — Durability tiers and failure models**
The PR #77 analysis distinguishes candidate evidence layers:
- D0 byte integrity;
- D1 write completion;
- D2 flush completion;
- D3 read-back verification;
- D4 process-crash survival;
- D5 OS/host-crash survival;
- D6 power-loss survival;
- D7 device/controller fault tolerance.

These are candidate labels, not approved tiers. A higher tier is not implied by a lower one. Each claim needs a declared artifact and storage boundary, platform identity, failure class, assumptions, evidence boundary, and appropriately scoped operation/read-back/recovery evidence. A checksum alone supports only a bounded byte-integrity statement; it does not establish persistence. A successful flush call, process close, CI upload, or immediate cached read-back does not independently prove power-loss durability.

**ODR-09 — Mutable fixture expected-change semantics**
- A: preservation-only; required-preservation fixtures remain byte-identical and mutable fixtures are outside preservation claims.
- B: policy-aware expected-state comparison; the plan declares allowed mutation and expected post-state.
- C: separate fixture classes; immutable fixtures require preservation proof, while mutable fixtures require mutation authorization and expected-outcome proof with separate result semantics.
- The register recommends C, but it remains unselected.
- Classification must be declared before execution and bound to fixture identity. An authorized expected mutation must never be labelled “preserved”; missing policy/proof is BLOCKED and observed out-of-policy mutation is FAIL.

### 16.3 Dependency and conflict matrix

| Relationship | Source-grounded basis | Classification | Required consequence |
|---|---|---|---|
| ODR-09 → ODR-01 | The required proof differs for immutable versus mutable objects; PR #98 C-07/C-08 and PR #97 D-05/D-06 couple classification and proof. | HARD | Preservation proof cannot be interpreted until the protected-object class and boundary are known. |
| ODR-01 → NDP-04 | NDP-04 separates Sentinel Capture, Preservation Proof and lifecycle event; ODR-01 decides whether the event is mandatory. | HARD / co-decision | The event may reference proof but never substitute for it. The mandatory-event predicate remains conditional on ODR-01. |
| ODR-09 → NDP-04 | Proof semantics must distinguish unchanged immutable objects from authorized expected transitions. | HARD | A mutable transition cannot be passed through the preservation-proof path. |
| ODR-09 → NDP-05 | Cleanup dispositions depend on protected-object classification, authorization and proof obligations. | HARD | `preserved`, `not_applicable` and `separately_authorized` require distinct preconditions; one cannot be inferred from another. |
| ODR-01 + ODR-03 → preservation claim | ODR-01 proves state/outcome; ODR-03 establishes action/observation coverage and source trust. | COMPLEMENTARY, not substitutable | Sentinel proof cannot prove no unobserved action occurred; an action journal cannot prove the protected state remained unchanged. |
| ODR-02 → ODR-01 | PR #98 C-10 says preservation claims across process/host/power boundaries are bounded by the durability failure model. | CONDITIONAL-HARD | State-preservation claims must state their observation and failure boundary; no higher durability property may be inferred. |
| ODR-02 → NDP-06 | NDP-06 requires durability tiers and evidence to match the selected failure model. | HARD | Flush/read-back/durability semantics cannot be frozen until ODR-02 is decided. |
| ODR-02 + ODR-03 → durability evidence | Durability receipts need trustworthy operation records and source/observer evidence for the claimed boundary. | HARD for claims above directly observed API completion | A self-reported runner event alone cannot prove a stronger storage guarantee. |
| ODR-01/02/03/09 → NDP-08 | Manifest/receipt/result closure depends on preservation, durability, action provenance and fixture outcome being correctly classified. | UPSTREAM GATE | A finalization receipt cannot upgrade missing or unsupported upstream evidence. |
| ODR-08 + NDP-03 + NDP-05 | Cleanup and mutation authorization require an unambiguous effective decision and immutable history. | CO-DECISION | No cleanup or mutation authorization may be inferred while effective-decision/supersession semantics remain open. |

### 16.4 ODR-01 — common invariants across both branches

Whichever branch the Owner eventually selects, the PR #77 analysis identifies common proof requirements:
1. The protected object and fixture identity must be bound to the approved plan and the exact run.
2. Each relevant operation has a stable operation identity, actor/authority, target and declared intent.
3. Proof binds the exact fixture, target/object inventory and scope version; it cannot be reused across runs, fixtures, operations or scopes.
4. Before/after captures have verifiable provenance, sequence/boundary and integrity; the comparison follows the approved expected-state policy.
5. Observation coverage and source trust are explicit; missing coverage is BLOCKED, not presumed no-action.
6. Outcome classification separates proven preservation, authorized expected mutation, prohibited mutation and unknown/unobserved outcome.
7. A supplied but malformed, dangling or contradictory `fixture_preserved` event cannot be ignored merely because another proof exists; its contradiction must be resolved according to evidence strength.

**Unresolved branch-specific item:** whether a distinct `fixture_preserved` event is a mandatory lifecycle receipt. No global state transition requiring it may be asserted until Owner selects ODR-01 A or B (or resolves option C's proof semantics).

### 16.5 ODR-02 — durability is not preservation

The candidate D0–D7 taxonomy is useful only if each selected tier is bound to a specific artifact, platform/storage boundary and failure model. The analysis explicitly distinguishes:
- integrity of bytes observed now;
- completion reported by a write API;
- flush/sync completion at a declared boundary;
- read-back through a declared path;
- survival after process termination;
- survival after OS/host crash;
- survival after power interruption;
- resilience to specified device/controller faults.

These claims must not collapse into one “durable/preserved” boolean. A file can be byte-identical at a read point without evidence that it survived a later host crash. Conversely, evidence of persistence for one artifact does not prove unrelated protected objects were unchanged.

The proposed durability receipt would bind run/artifact identity, length/digest, tier/failure model, storage/platform identity, write and flush operations, read-back operation and independently recomputed digest, plus crash/fault case and recovery result where required. This remains a candidate inventory, not a frozen schema.

**Disposition:** ODR-02 remains OPEN; D0–D7 are not approved tiers. Run #5's bounded synthetic hosted-Linux FUSE CALL-IN-FLIGHT correlation result cannot be widened into D5/D6/D7 or production durability evidence. Exact tier-specific catalogue mapping and failure-injection cases have not been revalidated or executed.

### 16.6 ODR-09 — fixture classes and cleanup are separate axes

The source material exposes three distinct dimensions that must not be conflated:
1. **Fixture classification:** immutable/observe-only versus explicitly mutable, decided before execution and bound to identity.
2. **Outcome proof:** preservation proof for immutable objects versus expected-transition proof for mutable objects.
3. **Cleanup disposition/authority:** whether an object is preserved, not applicable under an approved complete plan, or separately authorized for cleanup.

A mutable fixture does not become disposable merely because mutation is expected. A separately authorized cleanup operation does not waive preservation obligations for unrelated protected objects. “Not applicable” cannot be inferred from missing proof or absent inventory. The original fixture and generated transition output should have distinct identities so that expected output does not overwrite or erase the baseline evidence.

PR #97 presents immutable-by-default with explicit exceptions as one candidate policy shape; PR #76 recommends separate fixture classes (ODR-09 C). These are proposals, not Owner selections.

**Disposition:** ODR-09 remains OPEN. No fixture mutation, cleanup, restoration or mutating qualification action is authorized by this reconciliation.

### 16.7 Consolidated gap register

| Gap ID | Unresolved item | Decisions | Required closure evidence | Current disposition |
|---|---|---|---|---|
| DEP-0101 | Owner-selected ODR-01 branch and proof/event cardinality | ODR-01, NDP-04 | Decision record plus branch-specific positive/negative/dangling/contradictory receipt cases | OPEN |
| DEP-0102 | Authoritative protected-object population, baseline and proof applicability | ODR-01, ODR-06, ODR-09 | Reconciled plan population, object identities, baseline authority and applicability rationale | BLOCKED |
| DEP-0201 | Selected durability tier(s), named failure models and supported storage/platform boundary | ODR-02, NDP-06 | Owner decision, tier-to-claim map, platform matrix and explicit exclusions | OPEN |
| DEP-0202 | Durability receipt semantics and evidence independence | ODR-02, ODR-03, NDP-06 | Run/artifact-bound receipt, operation identities, independent read-back and required recovery evidence | BLOCKED |
| DEP-0203 | Exact fault-boundary catalogue mapping and acceptance oracle | ODR-02 | Revalidated HLV/CLAV/MIG case contents, tier-specific expected outcomes, separately authorized execution plan | OPEN |
| DEP-0901 | Fixture classification authority, timing and identity binding | ODR-09 | Pre-execution classification policy and adversarial reclassification cases | OPEN |
| DEP-0902 | Immutable input versus mutable output identity and expected-state proof | ODR-09, ODR-01 | Separate object identities, exact allowed operation/scope, expected post-state and comparison evidence | BLOCKED |
| DEP-0903 | Cleanup disposition preconditions and recovery/rollback boundary | ODR-09, NDP-05, NDP-03, ODR-08 | Approved disposition state machine, effective authorization, proof obligations and rollback/recovery model | OPEN |
| DEP-0103 | Preservation and durability claims across different failure domains | ODR-01, ODR-02, ODR-03 | Claim-by-claim failure boundary and evidence-source map; no conflated boolean | OPEN |

### 16.8 Safe dependency order

A safe preparation order for these decisions is:

1. Establish authoritative plan/obligation and protected-object populations (ODR-06, with ODR-09 classification inputs).
2. Decide fixture classes and pre-action classification authority (ODR-09).
3. Decide preservation proof applicability and event-versus-proof branch (ODR-01), coordinated with NDP-04.
4. Establish action/observer completeness and source trust for the claims being made (ODR-03).
5. Select durability tier(s), storage boundary and failure models (ODR-02), coordinated with NDP-06.
6. Reconcile cleanup dispositions, effective authorization and recovery/rollback semantics (NDP-05, NDP-03, ODR-08).
7. Only after these upstream choices, specify any finalization manifest/receipt/result claims (NDP-08), without widening the evidence beyond the accepted failure models.

This is a safe preparation sequence, not a certified DAG. Some source discovery and design examples can proceed in parallel. No implementation, test, mutation or qualification gate may be treated as closed merely because this document records the dependency.

### 16.9 Owner decisions explicitly reserved

No approval is requested or presumed in this documentation-only update. The following choices remain for the Owner:
- ODR-01: select event-plus-proof, proof-only, or resolve the sentinel-only option with sufficient provenance and completeness semantics.
- ODR-02: select the durability tier(s), failure models, supported platform/storage boundaries and read-back/independence requirements.
- ODR-09: select preservation-only, policy-aware expected-state comparison, or separate fixture classes; define classification authority/timing and output identity.
- NDP-04/05/06: align event/proof, cleanup disposition and durability language with those ODR decisions.
- ODR-08/NDP-03: define immutable decision history and effective authorization before any mutation/cleanup authorization can be accepted.

**Updated disposition:** documentation-only and non-normative. ODR-01..09 remain OPEN; NDP-01..08 remain unapproved; dependency graph remains proposed and uncertified; HPR-02 remains FAIL / BLOCKED; implementation and T1/Production remain NOT AUTHORIZED. No schema, validator, runtime, workflow, test, fixture, filesystem, evidence artifact, cleanup operation or historical run was changed.


## 17. Cross-ODR Global Consistency Audit — ODR-01..ODR-09

**Status:** Documentation-only analytical reconciliation; non-normative; not a certified dependency graph.  
**Sources inspected:** PR #71 (NDP proposal); #76 (Owner Decision Register); #77 (Decision Impact Matrix and ODR-01..06 analyses); #78–#80 (ODR-07 adversarial matrix, consistency audit and decision worksheet); #93 (v2.0 EVC); #94 (v2.1 evidence matrix); #97 (v2.4 decision readiness); #98 (v2.5 conflict audit); #99 (v2.6 dependency graph). These are proposal branches, not merged normative authority.

### 17.1 Classification method

- **HARD:** downstream decision/claim cannot be relied upon until the upstream semantics are settled.
- **CONDITIONAL:** applies only when the downstream claim uses the relevant scope, feature or failure model.
- **CO-DECISION:** choices jointly define one guarantee and must be reconciled together.
- **EVIDENCE:** decision may be accepted, but the dependent claim remains BLOCKED until evidence is qualified.
- **TRACEABILITY:** records/identities must link; this alone is not a semantic prerequisite.
- **INFERRED:** integration relationship derived from proposal sources, not expressly stated as a normative dependency.
- **INDEPENDENT:** no material dependency demonstrated for the stated claim.

These labels describe proposal-level relationships, not approved rules. PR #99 edges are not promoted to normative requirements by this audit.

### 17.2 Consolidated ODR dependency matrix

| Source | Target | Type | Rationale and gate consequence |
|---|---|---|---|
| ODR-04 | ODR-05 | HARD | v2.0 expressly requires accepted canonical bytes/profile before canonical scope serialization and digest. ODR-05 remains BLOCKED until ODR-04 is settled. |
| ODR-06 | ODR-05 | CONDITIONAL HARD | Required when scope population is defined by obligations. A digest cannot prove the inventory complete. |
| ODR-09 | ODR-01 | HARD | PR #99 G5→G6: pre-action fixture classification determines whether preservation or expected-transition proof applies. |
| ODR-01 ↔ ODR-02 | Shared preservation/failure guarantee | CO-DECISION | PR #99 CY-06/G6↔G7: preservation language must be bounded by the selected failure model. Not a universal HARD dependency for every narrow byte-level claim. |
| ODR-03 | ODR-01 | HARD for action-dependent claims; otherwise EVIDENCE/CONDITIONAL | v2.0 says preservation proof and action-observation completeness are not substitutes. |
| ODR-01 | ODR-03 | INDEPENDENT; TRACEABILITY where correlated | A preservation proof does not define the observer or establish journal completeness. Correlate identities where the claim requires it. |
| ODR-03 | ODR-07 | HARD | ODR-07 terminality/telemetry claims require a complete dispositive action/evidence domain; absence of an event alone proves no absence of action. |
| ODR-04 | ODR-07 | HARD for digest-bound manifest/receipt | Manifest and receipt digest bytes need an accepted canonicalization profile. |
| ODR-05 | ODR-07 | CONDITIONAL HARD | Applies where scope/run identity contributes to K, manifest or receipt binding. |
| ODR-06 | ODR-07 | HARD for completeness claims | Finalized evidence cannot claim complete inventory without a complete obligation/evidence population, including explicit complete-empty semantics where relevant. |
| ODR-08 ↔ ODR-07 | Finalization and later telemetry | CO-DECISION | Adverse telemetry and effective-decision/supersession semantics interact; historical decisions/results cannot be silently rewritten. |
| ODR-07 ↔ NDP-08 | Receipt/final-result closure | CO-DECISION | PR #99 G9↔G10 and PR #78–#80 require joint definition of finalization boundary, receipt protocol, atomicity, retry and recovery. |
| ODR-08 ↔ NDP-03 | Effective decision/refusal | CO-DECISION | Immutable history, refusal, retry and supersession must be resolved together. |
| ODR-03 + ODR-08 | Action/refusal lineage | CO-DECISION for action claims | Decision history does not prove what action occurred; observation must distinguish intent, authorization, attempt, actual operation and outcome. |
| ODR-06 | NDP-01 | HARD | Obligation population must be defined independently of the test inventory. Required/optional test counts do not establish obligation completeness. |
| ODR-06 | NDP-05 | HARD for empty/not-applicable disposition | A not_applicable or zero-obligation claim requires complete inventory and explicit declaration/rationale/approval. |
| ODR-04 | ODR-06 | INDEPENDENT | Canonicalization determines bytes, not which obligations exist. |
| ODR-02 + ODR-03 | Combined durability/action claim | EVIDENCE interaction; otherwise INDEPENDENT | Durable journal storage does not prove observation completeness; complete observation does not prove durable retention. |
| ODR-05 | ODR-09 | INFERRED / TRACEABILITY | If authorized scope includes mutable targets, scope identity should bind the preclassified fixture and expected transition. Not a universal prerequisite. |
| ODR-06 | ODR-09 | CONDITIONAL / INFERRED | Complete population may be needed to prove every fixture classified; exact population authority remains for Owner definition. |

**Key distinction:** a decision dependency is not the same as an evidence dependency. For example, ODR-03 may gate a claim that no unauthorized action occurred, while ODR-02 separately gates durability claims. Neither substitutes for the other.

### 17.3 NDP crosswalk and conflict concentration

| NDP | ODR coupling | Reconciliation finding | Safe state while unresolved |
|---|---|---|---|
| NDP-01 | ODR-06 | Keep test requiredness distinct from obligation completeness and zero-obligation proof. Existing v0.1 test_requirement is not a new field proposal. | No all-obligations-covered claim from test counts alone. |
| NDP-02 | ODR-05/06/08 | Separate obligation, decision, operation and scope identities/cardinality. | Identity-dependent claims BLOCKED. |
| NDP-03 | ODR-08/03 | Effective decision and actual action require separate evidence and correlation. | No action inferred from refusal, missing decision or ambiguous supersession. |
| NDP-04 | ODR-01/09/03; ODR-02 for durability | Event is an assertion; proof is substantive evidence; classification precedes proof selection. | Event-only preservation cannot PASS. |
| NDP-05 | ODR-01/06/09/08/03 | preserved, not_applicable and separately_authorized have distinct preconditions. | Missing inventory/proof/authorization BLOCKED; no cleanup authorized. |
| NDP-06 | ODR-02/03 | Durability tier and operation/observer provenance are separate dimensions. | No stronger persistence claim than demonstrated. |
| NDP-07 | ODR-07/03/08 | Same-run terminality versus separate non-dispositive telemetry remains unresolved. | No terminality/telemetry PASS. |
| NDP-08 | ODR-04/05/06/07/08/02/03 | Manifest, receipt and result need one accepted atomic/recoverable protocol and exact digest/inventory semantics. | No receipt completeness, atomicity or final-result PASS. |

### 17.4 Cycle audit

PR #99 describes CY-01..CY-06 as logical cycle risks, not proven implementation cycles. This audit refines their classification:

| Cycle | Proposed break / finding | Current classification |
|---|---|---|
| CY-01 Obligation population ↔ test mapping | Define obligation population independently, then map zero or more tests to each obligation. | Proposed one-way ODR-06 → NDP-01; not a cycle after separation. |
| CY-02 Manifest/Receipt/Final Result | No accepted commit point, intermediate-state, retry and recovery protocol exists yet. | UNRESOLVED protocol cycle risk; no certified edge between ODR-07 and NDP-08. |
| CY-03 Telemetry ↔ supersession | Keep historical finalized records immutable; later reassessment uses a linked new lifecycle and accepted ODR-08 semantics. | CO-DECISION, not a proven HARD-edge cycle. |
| CY-04 Fixture classification ↔ proof | Classify before action; keep original fixture and expected-transition output identities distinct. | Proposed one-way ODR-09 → ODR-01. |
| CY-05 Observer independence ↔ evidence authority | Evaluate claim-specific authority, observer trust-domain independence and reviewer independence separately. | No decision cycle demonstrated; distinct evidence/governance predicates. |
| CY-06 Durability tier ↔ preservation proof | Select failure model and target guarantee; assess evidence against that boundary without inflating the claim. | CO-DECISION for shared claims, not two HARD edges. |

**Cycle conclusion:** CY-02 is the remaining unresolved protocol circularity preventing a finalization commit graph. CY-03 and CY-06 are joint-decision clusters, not proven mathematical cycles. CY-01 and CY-04 have proposed one-way breaks. CY-05 is an authority/independence separation issue. No certified DAG is claimed.

### 17.5 Deferral safety and BLOCKED propagation

Deferral is safe only if the affected claim is excluded explicitly or remains BLOCKED/NOT RUN. It must not become a default, optional status or PASS.

| Deferred ODR | Claims that remain BLOCKED | Work that may continue safely |
|---|---|---|
| ODR-01 | Preservation, protected-state and cleanup-preservation claims. | Non-mutating proof-design comparison. |
| ODR-02 | Durability claims beyond a separately accepted narrow read-back boundary. | Describe byte integrity without calling it durable. |
| ODR-03 | Action completeness, no-action, refusal enforcement and lifecycle traceability. | Static vocabulary/source inventory only. |
| ODR-04 | Canonical digest and reproducible manifest/receipt claims; ODR-05 canonical-byte claims. | Semantic inventory and candidate vectors. |
| ODR-05 | Scope integrity, authorization binding and digest-bound receipt claims. | Provisional scope grammar comparison only. |
| ODR-06 | Complete-obligation, zero-obligation, coverage and not_applicable claims. | Test inventory analysis without claiming obligation completeness. |
| ODR-07 | Terminality, telemetry, receipt and final-result closure. | Static conflict analysis only. |
| ODR-08 | Effective decision, supersession, refusal/retry and reassessment claims. | Preserve append-only historical records; do not infer effective decision. |
| ODR-09 | Fixture classification, expected-state, preservation applicability and cleanup claims. | Non-mutating fixture inventory only. |

### 17.6 Proposed Owner review sequence

1. Verify decision authority, approval channel and durable decision record.
2. Resolve ODR-06 with NDP-02: authoritative obligation/protected-object population and identity/cardinality.
3. Resolve ODR-09 with ODR-01 and NDP-04/05: pre-action fixture class, expected-state policy and proof applicability.
4. Resolve ODR-03 with ODR-08 and NDP-02/03: observation completeness, authority, refusal, retry and supersession.
5. Resolve ODR-04 before ODR-05: canonicalization, then scope grammar/digest using ODR-06 population where applicable.
6. Resolve ODR-02 jointly with ODR-01 for claims spanning preservation and failure models.
7. Resolve ODR-07 jointly with NDP-07/08 and ODR-08; settle CY-02 before terminality/receipt claims.
8. Reconcile accepted decisions, typed edges, scope predicates and residual evidence blockers before proposing graph certification.

This is a review order only, not implementation or execution authorization. Independent source discovery and non-normative analysis may proceed in parallel.

### 17.7 Owner decision register — no implied selections

| Decision | Owner choice / confirmation required | Status |
|---|---|---|
| ODR-01 | Event-plus-proof, proof-only or separately specified sentinel-only model; event cardinality and proof applicability. | OPEN |
| ODR-02 | Durability tier(s), failure models, supported platform/storage boundary and read-back requirements. | OPEN |
| ODR-03 | Action vocabulary, authoritative observer(s), completeness boundary and trust/independence model. | OPEN |
| ODR-04 | Canonicalization standard/profile, pinned implementation and conformance basis. | OPEN |
| ODR-05 | Scope grammar, fields, canonical serialization, domain separation and recomputation. | OPEN |
| ODR-06 | Authoritative obligation population, completeness/empty-set declaration and distinction from test requiredness. | OPEN |
| ODR-07 | Telemetry policy, dispositive boundary, sequence namespace and terminal receipt semantics. | OPEN |
| ODR-08 | Immutable history, supersession, effective time/scope and refusal/retry interaction. | OPEN |
| ODR-09 | Fixture classes, classification authority/timing, output identity and cleanup boundary. | OPEN |

No approval is requested or presumed. Recommendations in PRs #71 and #76–#99 remain proposals. No ODR/NDP is marked ACCEPTED, REJECTED or DEFERRED by this section.

### 17.8 Final disposition and scope control

- ODR-01..ODR-09: OPEN.
- NDP-01..NDP-08: not Owner-approved.
- Dependency model: proposed, not certified.
- CY-02 finalization protocol cycle risk: UNRESOLVED.
- HPR-02: FAIL / BLOCKED.
- Phase A: NOT APPROVED; Phase B: NOT AUTHORIZED.
- T1 / Production qualification: NOT AUTHORIZED.
- No schema, validator, runtime, workflow, test, fixture, filesystem, evidence artifact, historical run, cleanup, installer, updater or uninstaller was changed or executed.


## 18. Evidence-to-Dependency Traceability Audit — ODR / NDP against v4.0–v4.9

**Status:** Documentation-only evidence mapping. This section does not certify source authenticity beyond the recorded lineage checks, does not approve a dependency, and does not establish normative continuity or semantic equivalence.  
**Repository sources inspected:** reconstruction PRs #114–#119 and #121–#124; master lineage audit PR #120; current v4.9 baseline reconstruction in PR #124. The exact source files and branch refs were fetched from GitHub. All PRs #114–#124 were OPEN / DRAFT / UNMERGED at inspection. Their commits are new reconstruction artifacts, not historical original commits. PR #120 records bounded comparisons to recovered Library source material and explicitly withholds full-document semantic equivalence, approval, freeze and execution conclusions.

### 18.1 Evidence grading

| Grade | Meaning | Permitted use |
|---|---|---|
| E1 — Direct source statement | The cited v4.x reconstruction/source comparison states the relevant rule or boundary explicitly. | Supports that the design concept is present in the cited proposal; does not prove approval or execution. |
| E2 — Corroborative control family | The version contains a related invariant/control family, but the exact ODR/NDP semantic rule is not stated. | Supports a conceptual relationship only; dependency classification remains proposal/inferred. |
| E3 — Gap / limitation | The lineage audit identifies missing source detail, undefined test slots, incomplete reconstruction or unverified equivalence. | Must be recorded as UNKNOWN / NOT ESTABLISHED; cannot support PASS or closure. |
| E0 — No evidence located | The inspected source set does not establish the claimed rule. | No inference; dependency remains unresolved. |

A family name or matching identifier is not a semantic mapping. A source-defined requirement, a reconstructed proposal, an approved normative rule, and an executed test are four different evidence states.

### 18.2 Version evidence map

| Version | Directly relevant source-defined controls found | Dependency relevance | Evidence limit that must travel with every citation |
|---|---|---|---|
| v4.0 / PR #114 | FT-01..03; RT-01..03; AC-01..05; APC-01..05; EPC-01..04; ES-01..05; CP-01..10; PCI-01..06. Explicitly separates traceability from evidence sufficiency and requires dependency closure / independent closure proof. | Broad foundation for ODR-01/03/06/08 and NDP-01..08 traceability, authority and closure concepts. | PR #120 §9.2 marks reconstruction PARTIAL: historical runtime-status inheritance and illustrative object chain are omitted. No dedicated numbered adversarial test matrix in source v4.0 section. |
| v4.1 / PR #115 | RI-01..16; VR-01..07; GI-01..08; CT-01..15. Canonical identity, relationship registry, bidirectional validation, temporal validity, graph integrity and no invalid dependency cycle. | Strong conceptual support for identity, completeness, relationship integrity and dependency graph claims (ODR-05/06; NDP-02/08). | v4.1 RI-01..16 collides with v4.7 RI-01..16. The collision is source-verified, but canonical namespace ownership and pairwise semantic mapping remain OPEN / UNKNOWN. |
| v4.2 / PR #116 | GAI-01..24; MUT-01..10; CC-01..07; CCI-01..05; VI-01..06; IP-01..08; RP-01..08; CF-01..08; 56 proposed test specifications. Includes independent input reconciliation, common-mode failure, dependency impact propagation and closure anti-forgery. | Corroborates ODR-03/08, evidence authority/independence and downstream impact propagation; supports EVIDENCE gates rather than substituting one ODR for another. | PR #120 records MATCH for checked identifier/structure inventory only; tests are not executed. CC/CCI identifiers collide with v4.4 families. |
| v4.3 / PR #117 | CR-01..08; EB-01..07; OI-01..08; CMI-01..05; NCI-01..05; AO-01..20; AC-01..10. Normative Audit Oracle, PASS/FAIL/BLOCKED/UNKNOWN, evidence-to-test binding and independent reproduction. | Strong conceptual support for ODR-03, ODR-07, NDP-01/07/08 and verdict/evidence separation. | PR #120 §9.2 marks PARTIAL: source reconciliation example RI-06 / VR-04 / GAI-03 omitted. CIR approval, registry registration and complete cross-version reconciliation are NOT ESTABLISHED. |
| v4.4 / PR #118 | EPI-01..08; CCI-01..10; TI-01..10; ETB-01..08; VPI-01..10; PAI-01..10; GCI-01..20; 28 planned test slots. Covers provenance, custody, transfer, transformation, test binding, verdict provenance and post-audit impact. | Corroborates ODR-01/03/08 and NDP-04/05/06/07 evidence-custody and verdict-lineage concerns. | Source defines only 16 concrete scenarios; 12 planned IDs lack scenario definitions. CCI/CC identifier collisions with v4.2 are source-verified; semantic relationship for same-numbered CCI pairs remains UNKNOWN. |
| v4.5 / PR #119 | EAI-01..12, ACI, ASI-01..12, TVI, EXI, CEI, DRI, XRI-01..08 and GAI-451..474; authority continuity, admissibility, approval scope and temporal validity. | Corroborates ODR-03/08 and NDP-02/03/04/07 authority, evidence admissibility and temporal reliance boundaries. | PR #120 §10.11 records an initial source-fidelity omission corrected by commit 1ccfbc1. Source has 32 planned test slots but only 18 specified scenarios; 14 remain undefined. |
| v4.6 / PR #121 | CEI-01..08; RGI-01..12; IMI-01..10; RSI-01..12; CSI-01..12; ATI-01..18; GSM-01..28. Change-event registration, reliance graph, impact classification, authority gates and closure revalidation. | Strong conceptual support for ODR-03/08, NDP-02/03/07/08, downstream impact and authority revalidation. | 40 planned test slots, only 20 individually specified. CE-01/02 are reused across event-category and test-case object types; RC-04/05 undefined. PR #120 does not certify sentence-level equivalence. |
| v4.7 / PR #122 | RF-01..12; HC family; RI-01..24 Global Recovery Invariants; RP artifacts; transition journal, checkpoints, historical reconciliation, no exactly-once assumption and recovery authority. | Corroborates ODR-02/03/08/09 and NDP-03/05/06/08 recovery, durability-boundary, action-history and cleanup/recovery concerns. | 48 proposed tests are specifications, not execution evidence. RI-01..16 collides with v4.1. Exact state-diagram edge equivalence is NOT VERIFIED by PR #120. |
| v4.8 / PR #123 | FD/FI, CI, ID, VI, CSA and RAI-01..20; fault domains, recovery coverage, containment, independence, cross-version resilience and closure survival. | Corroborates ODR-02/03/08 and NDP-06/07/08 resilience, evidence independence, durability/failure-domain and closure-survival concerns. | Source stage is proposed A0/A1, not A2/A3 qualification. The 16 representative FI rows do not replace v4.7's 48 tests; 32 additional V48 test IDs are separate. Execution and independent qualification NOT VERIFIED. |
| v4.9 / PR #124 | N49-01..36; NBI-01..24; NC-01..10; SR-01..10; QEL, baseline registry, conflict register, supersession audit, freeze manifest and qualification block predicate. | Direct conceptual bridge to ODR-04..08 and NDP-07/08: baseline identity, dependencies, conflict resolution, evidence completeness, authority and supersession. | Proposal only. No canonical baseline, approval, freeze manifest, QEL completion, execution report or full v4.0–v4.8 semantic reconciliation is established. |

### 18.3 Edge-by-edge evidence trace

| ODR / NDP edge under review | Best located v4.0–v4.9 evidence | Grade | Audit disposition |
|---|---|---|---|
| ODR-04 → ODR-05 (canonicalization before scope digest) | v4.1 identity/relationship registry and v4.9 baseline identity/dependency fields are related, but the inspected v4.x sources do not directly select RFC 8785/JCS, a pinned canonical JSON implementation, or the exact ODR-05 digest input grammar. | E2 + E0 | The HARD edge is supported by the ODR/EVC proposal sources, not independently proven by v4.x. Do not cite v4.1/v4.9 as proof that canonical JSON was selected. |
| ODR-06 → ODR-05 (complete obligation population for obligation-defined scope) | v4.0 FT/RT and CP-07; v4.1 GI-05 and relationship registry; v4.9 QEL evidence completeness and NBI inventory concepts. | E2 | Corroborates completeness/traceability concern. No exact v4.x rule establishes the ODR-06 authoritative obligation population or its empty-set semantics. Retain conditional HARD only where scope is obligation-defined. |
| ODR-09 → ODR-01 (pre-action fixture classification before proof choice) | v4.0 PCI post-closure integrity; v4.4 custody/provenance; v4.7 recovery object and checkpoint history; v4.8 containment and recovery coverage. | E2 + E0 | The inspected v4.x set does not explicitly define ODR-09 immutable-vs-mutable fixture classes or expected-transition policy. Keep this as an ODR-level HARD proposal; v4.x is corroborative, not direct proof. |
| ODR-01 ↔ ODR-02 (preservation proof and durability/failure model) | v4.4 provenance/custody; v4.7 checkpoint, digest limitations and recovery failure domains; v4.8 failure-domain and fault-injection coverage. | E2 | Supports separate evidence, custody and failure-domain predicates. Does not define the ODR-02 D0–D7 tier selection or prove power-loss durability. CO-DECISION remains scoped to shared preservation claims. |
| ODR-03 → ODR-01 (action observation for action-dependent preservation claims) | v4.0 EPC/ES/CP; v4.2 independent input/reproduction; v4.4 event/custody/provenance; v4.6 CE event registration and reliance graph; v4.7 transition journal. | E2 | Related controls exist, but no exact v4.x contract proves complete action vocabulary or observer completeness. ODR-01 and ODR-03 remain distinct; do not infer “no action” from missing event. |
| ODR-03 → ODR-07 (complete action/evidence domain before terminality/telemetry claims) | v4.3 Oracle verdict rules and evidence-to-test binding; v4.4 verdict provenance and post-audit impact; v4.6 change-event registration; v4.7 journal/recovery history; v4.9 QEL. | E2 | Strong conceptual support, but no located v4.x source proves the precise ODR-03 event-completeness contract or ODR-07 terminal telemetry policy. Keep proposed HARD edge for claims relying on complete action observation. |
| ODR-08 ↔ ODR-07 (decision supersession and post-finalization telemetry) | v4.0 EPC-03 and PCI lifecycle; v4.1 VR-07; v4.3 invariant lifecycle; v4.6 CE-10 Invariant Superseded and change-event impact; v4.9 SR-01..10 and partial supersession outcomes. | E1 for immutability/supersession safeguards; E2 for joint policy | The source set directly supports that newer evidence/rules do not silently supersede history and that supersession needs authority, approval, scope and impact review. The exact ODR-07/08 co-decision remains a proposal-level integration requirement. |
| ODR-07 ↔ NDP-08 (finalization boundary and receipt/result protocol) | v4.0 CP-07; v4.6 closure lifecycle; v4.7 interrupted-transition states and commit markers; v4.8 closure survival; v4.9 QEL and freeze manifest. | E2 + E0 | These support lifecycle, recovery and evidence binding. No inspected v4.x source defines the exact atomic Manifest/Receipt/Final Result commit protocol or resolves CY-02. Keep UNRESOLVED. |
| ODR-06 → NDP-01 (obligation population independent of test inventory) | v4.0 traceability/closure proof; v4.3 EB evidence-to-test binding; v4.9 QEL completeness and N49 test inventory. | E2 + E0 | No exact v4.x source establishes the NDP-01 test_requirement semantics or says test inventory is independent of obligation population. Preserve the distinction; source proof remains ODR/NDP-specific. |
| ODR-06 → NDP-05 (complete-empty/not-applicable disposition) | v4.0 CP closure eligibility; v4.3 verdict contract; v4.9 QEL completeness and qualification block predicate. | E2 | Supports fail-closed treatment of missing prerequisites, but does not define the ODR-06 complete-empty declaration/rationale/approval format. |
| ODR-02 + ODR-03 (durability and observation are separate evidence predicates) | v4.2 independent source/reproduction; v4.4 custody; v4.7 digest/checkpoint limits; v4.8 independence and failure domains. | E1 for non-substitution principle at design level; E2 for exact ODR relation | v4.x repeatedly separates integrity, provenance, completeness, authority and independence. It does not prove a durable journal observed every operation. Keep separate gates. |
| ODR-05 → ODR-09 (scope binds mutable targets/expected transitions) | v4.1 canonical object/relationship identity; v4.6 reliance scope and conditions; v4.7 recovery object/checkpoint identity. | E2 + E0 | Useful conceptual traceability, but no direct source rule defines the ODR-05 digest binding of ODR-09 fixture classes. Keep INFERRED / TRACEABILITY only. |

### 18.4 Source-to-reconstruction fidelity and evidence gaps affecting this audit

The master lineage register PR #120 imposes limits that must not be dropped from the dependency record:

1. **v4.0 PARTIAL:** source-defined runtime-status inheritance and illustrative object chain omitted in reconstruction.
2. **v4.1 MATCH only for checked identifier inventory:** RI-01..16 collision with v4.7 is source-verified; canonical namespace resolution remains OPEN / UNKNOWN.
3. **v4.2 MATCH for checked identifiers/structure:** 56 tests remain specifications, not execution evidence; CC/CCI identifier collisions exist with v4.4.
4. **v4.3 PARTIAL:** core inventory matched, but source reconciliation example RI-06 / VR-04 / GAI-03 omitted; CIR approval not established.
5. **v4.4 test gap:** 28 planned slots, only 16 concrete scenarios; 12 undefined.
6. **v4.5 test gap:** 32 planned slots, only 18 specified scenarios; 14 undefined. A prior reconstruction omission was corrected, but that correction is itself a new reconstruction commit.
7. **v4.6 test gap:** 40 planned slots, only 20 specified; CE-01/02 cross-type reuse and RC-04/05 undefined.
8. **v4.7:** 48 proposed tests not executed; RI collision with v4.1; exact state-diagram edge equivalence not verified.
9. **v4.8:** source assurance stage A0/A1 only; no A2 execution or A3 independent qualification evidence.
10. **v4.9:** 36 proposed tests and 24 proposed invariants; baseline, QEL, authority, supersession and freeze are not approved or complete.

Therefore the v4.x corpus can corroborate design concerns and expose gaps, but it cannot be treated as an approved normative source or as execution evidence for the ODR edges.

### 18.5 Evidence-backed dependency disposition

| Dependency group | Result | What is actually established |
|---|---|---|
| Canonicalization / scope / obligation population (ODR-04/05/06) | PARTIALLY CORROBORATED | v4.x contains identity, relationship, inventory and QEL completeness controls. It does not choose the canonical JSON profile or ODR-06 authority semantics. |
| Fixture classification / preservation / durability (ODR-01/02/09) | PARTIALLY CORROBORATED | v4.x contains custody, recovery, checkpoints and failure-domain controls. It does not define mutable fixture policy or prove durability tiers. |
| Action observation / authority / supersession (ODR-03/08) | CORROBORATED AT DESIGN LEVEL | v4.x contains event registration, provenance, authority continuity, temporal validity and supersession safeguards. Exact observer completeness and action vocabulary remain unresolved. |
| Finalization / telemetry / receipt (ODR-07, NDP-07/08) | GAP REMAINS | v4.x supports lifecycle and evidence binding, but does not resolve the atomic finalization protocol or CY-02. |
| Test-to-obligation completeness (ODR-06/NDP-01) | GAP REMAINS | v4.x supports test/evidence traceability but does not establish that the test inventory defines or exhausts the authoritative obligation population. |

### 18.6 Required next evidence before any dependency can be promoted

For each edge proposed for normative adoption, require a trace record with:
- exact source artifact ID, source file path, source version and immutable commit/blob;
- exact source section, invariant/control/test ID and verbatim proposition being relied upon;
- source provenance class (original recovered source, reconstruction, or secondary audit);
- six-attribute semantic comparison where identifiers or obligations are being mapped: Subject, Predicate, Scope, Time, Authority and Consequence;
- explicit distinction between direct source statement, corroborative concept, inferred relationship and missing evidence;
- exact target ODR/NDP decision and proposed edge type/direction;
- conflicting or superseded sources, with no implicit precedence;
- evidence of approval/authority if the relationship is to become normative;
- independent review and any execution evidence required by the downstream claim.

No source-to-reconstruction match, PR commit, test specification, or source-family resemblance may be promoted into approval, execution PASS, supersession or normative freeze.

### 18.7 Disposition

- Cross-ODR edges: remain proposed; edge-level source support is graded, not certified.
- v4.0–v4.9: reconstruction and bounded lineage evidence only; full semantic equivalence is NOT ESTABLISHED.
- Canonical invariant registry and historical approval/authority lineage: NOT ESTABLISHED.
- ODR-01..ODR-09: OPEN.
- NDP-01..NDP-08: not Owner-approved.
- CY-02: UNRESOLVED.
- HPR-02: FAIL / BLOCKED.
- Phase A: NOT APPROVED; Phase B: NOT AUTHORIZED.
- T1 / Production qualification: NOT AUTHORIZED.
- Documentation-only: no schema, validator, runtime, workflow, tests, fixtures, filesystem, evidence artifact, historical run, cleanup, installer, updater or uninstaller was changed or executed.


## 19. Normative Dependency Evidence Gap Closure Audit — six-attribute reconstruction

**Status:** Documentation-only, source-grounded gap analysis. This section does not accept an option, approve an edge, close an ODR, certify a dependency graph, or authorize implementation or qualification.
**Sources inspected:** PR #71 NDP proposal; PR #76 Owner Decision Register; PR #77 decision-impact and ODR analysis set; PRs #78–#80 ODR-07 adversarial, cross-document and decision-table artifacts; PR #93 EVC v2.0; PR #94 requirement-to-evidence matrix v2.1; PR #97 readiness audit v2.4; PR #98 conflict audit v2.5; PR #99 proposed dependency graph v2.6; PR #120 v4.0–v4.9 master lineage register; and Sections 15–18 of this PR. The cited proposal PRs were checked as OPEN / DRAFT / UNMERGED at this audit snapshot. Proposal status is not authority for normative selection.

### 19.1 Method and gap taxonomy

Each proposed dependency is compared across six attributes. A match on only one or two attributes is not semantic equivalence.

| Attribute | Required question |
|---|---|
| **Subject** | Which exact record, object, actor, obligation, event, decision or artifact is governed? |
| **Predicate** | What exact condition, relation, action or invariant must hold? |
| **Scope** | Which run, fixture, target, obligation population, stream, platform, evidence class and exclusions are covered? |
| **Time** | At what lifecycle point, sequence boundary, effective time and/or observation interval must it hold? |
| **Authority** | Which source is authoritative for this claim, who may decide it, and what approval/provenance proves that authority? |
| **Consequence** | What exact PASS / FAIL / BLOCKED / UNKNOWN or lifecycle consequence follows, and what evidence distinguishes those outcomes? |

Gap classes used below:

- **DOCUMENT_MISSING:** the required source artifact or source section has not been recovered or identified.
- **DEFINITION_MISSING:** one or more of the six attributes is too vague to produce a deterministic rule.
- **AUTHORITY_MISSING:** an authoritative source, decision-maker, approval record or effective version is not established.
- **EXECUTION_EVIDENCE_MISSING:** the design is stated, but the required test/observation/recovery evidence has not been executed or independently verified.
- **CONFLICT_UNRESOLVED:** competing source proposals cannot yet be reconciled without an explicit decision.
- **SOURCE_EQUIVALENCE_UNKNOWN:** a related source family exists, but exact semantic correspondence to the target decision is not established.

Gap classes may coexist. Missing execution evidence must not be disguised as a missing definition, and a complete proposal must not be described as approved.

### 19.2 Edge-by-edge six-attribute gap register

| Edge / proposed relation | Subject | Predicate | Scope | Time | Authority | Consequence | Gap classification / minimum closure evidence |
|---|---|---|---|---|---|---|---|
| **EDGE-04-05 — ODR-04 → ODR-05** | Canonical JSON bytes and structured authorization-scope object/digest. | Scope digest must use one deterministic accepted serialization profile; digest inputs and domain separation must be explicit. | Exact scope fields, exclusions, normalization, null/absent treatment, algorithm and implementation/runtime versions. | Before scope comparison, authorization binding or digest-dependent validation. | PR #76 defines alternatives; PR #77 analyses and PR #93 EVC support the dependency. No option, profile or pinned implementation is approved. | Ambiguous or unverifiable serialization cannot support a scope match: BLOCKED. Proven digest contradiction under the accepted profile may be FAIL. | **DEFINITION_MISSING + AUTHORITY_MISSING + EXECUTION_EVIDENCE_MISSING.** Require accepted ODR-04 profile, complete ODR-05 grammar/input list, pinned implementation, conformance vectors and independent recomputation evidence. |
| **EDGE-06-05 — ODR-06 → ODR-05** | Authoritative obligation population and any scope whose completeness is defined by obligations. | Every in-scope obligation must be enumerated or explicitly represented as an approved empty population before an obligation-derived scope can be called complete. | Distinguish obligation inventory from test inventory, required tests, optional tests and test execution; define source population and exclusions. | At plan/baseline creation and before scope digest or completeness is accepted. | PR #76 ODR-06, PR #77 ODR-06 analysis, PR #94 and PR #99 describe the distinction. The authoritative population source and empty-set authority remain unselected. | Missing/unverifiable population: BLOCKED. An approved empty population is not equivalent to missing data or zero tests. | **DEFINITION_MISSING + AUTHORITY_MISSING.** Require authoritative obligation source, stable IDs/cardinality, reconciliation rule, explicit zero-obligation representation with rationale/approval, and separate test-inventory crosswalk. |
| **EDGE-09-01 — ODR-09 → ODR-01** | Fixture/object classification and preservation proof for each protected or mutable object. | Classification must precede expected-state comparison; immutable objects require preservation, while mutable objects require an authorized expected transition and proof of that outcome. | Object classes, identity, fixture root, target set, permitted effects, exclusions and expected post-state. | Classification before action; baseline before operation; after-state comparison after operation and before finalization. | PR #76 ODR-09 and ODR-01 give alternatives; PR #71 NDP-04/05 supplies a proposal. v4.x is corroborative, not a direct ODR-09 policy. No classification authority or option is approved. | Missing classification/policy/proof: BLOCKED. Proven out-of-policy mutation or unauthorized change: FAIL. An authorized expected transition must not be labelled preserved. | **DEFINITION_MISSING + AUTHORITY_MISSING + SOURCE_EQUIVALENCE_UNKNOWN.** Require object taxonomy, classification authority/timing, per-class comparison oracle, authorization linkage and explicit consequence table. |
| **EDGE-01-02 — ODR-01 ↔ ODR-02** | Preservation claim/proof and durability level of evidence supporting it. | A preservation assertion must be bounded by durability actually established; proof completeness and storage durability remain separate predicates. | Exact evidence objects, storage/provider/platform, declared failure model and protected fixture set. | At capture, flush, read-back and any declared restart/failure boundary. | PR #76 ODR-01/02 and PR #77 analyses define alternatives; v4.4/v4.7/v4.8 corroborate custody/failure-domain concepts only. D0–D7 candidates are not approved. | Missing proof or durability tier: BLOCKED for the affected claim. A byte match cannot be promoted into a stronger crash/power-loss guarantee. | **DEFINITION_MISSING + AUTHORITY_MISSING + EXECUTION_EVIDENCE_MISSING.** Require separate accepted ODR-01 and ODR-02 semantics, evidence-to-tier mapping, named failure model and tier-specific test/read-back evidence. Co-decision applies only to shared preservation claims. |
| **EDGE-03-01 — ODR-03 → ODR-01** | Protected operations/actions and any preservation claim that depends on whether an action occurred. | An action-dependent preservation claim requires an adequate observation boundary; absence of an event alone cannot prove absence of action. | Typed action vocabulary, executor/provider, fixture and target scope, observer trust domain and operation classes. | Observation must cover the full relevant action interval, including refusal/action ordering and pre/post captures. | PR #76 ODR-03 offers A/B/C; PR #77 distinguishes event evidence from observation completeness. Option B is a recommendation only. v4.x corroborates traceability/provenance, not a complete observer contract. | Observed unbound/out-of-scope action or action after refusal: FAIL. Incomplete/untrusted observation: BLOCKED; no-action cannot be inferred from a missing event. | **DEFINITION_MISSING + AUTHORITY_MISSING + EXECUTION_EVIDENCE_MISSING.** Require selected observation model, typed vocabulary, source trust/independence, completeness boundary, coverage evidence and negative/adversarial tests. |
| **EDGE-03-07 — ODR-03 → ODR-07** | Action/evidence domain observed before a run is finalized and later telemetry related to it. | Finalization can claim completeness only over a defined, sufficiently observed event/action domain; later information needs a separately defined identity and effect. | Run journal, action sources, telemetry streams, source IDs, related-run correlation and exclusions. | Observation interval through closure sequence; explicit treatment of records received after closure boundary. | PR #76 ODR-03/07, PRs #78–#80 and PR #98 C-01/C-14 identify the issue. No authoritative observer or telemetry namespace is approved. | Incomplete action coverage or ambiguous post-finalization record: BLOCKED. Proven post-terminal same-run append or unauthorized mutation may be FAIL under the eventual accepted rule. | **CONFLICT_UNRESOLVED + DEFINITION_MISSING + AUTHORITY_MISSING.** Require selected ODR-03 observer model, ODR-07 stream/identity/sequence policy, dispositive-effect oracle and source-authority contract. |
| **EDGE-08-07 — ODR-08 ↔ ODR-07** | Effective decision history, supersession records and post-finalization/adverse telemetry. | Later evidence must not silently rewrite a finalized decision; policy must define whether/how a new authorized decision supersedes or reopens a prior status. | Decision identity, affected scope, linked run/review, supersession chain and status projection. | Original decision time, effective time, evidence-observed time, review time and supersession time must be distinguishable. | PR #76 ODR-08; PRs #78–#80; PR #98 C-14; PR #99 proposed CO-DECISION edge. v4.6/v4.9 support design-level safeguards, not exact joint policy. | Unauthorized historical rewrite: FAIL. Adverse signal without review authority/decision: OPEN/BLOCKED; original record remains unchanged. | **DEFINITION_MISSING + AUTHORITY_MISSING + CONFLICT_UNRESOLVED.** Require immutable-history rule, effective-decision resolver, supersession authority/scope/approval, adverse-review trigger and time semantics. |
| **EDGE-07-NDP08 — ODR-07 ↔ NDP-08** | Run closure boundary, pre-finalization manifest (PFM), finalization receipt (FR), Final Result and follow-up telemetry. | A unique verifiable commit point must bind a frozen evidence inventory to the result without circularity; retries/recovery must not change the historical boundary. | Run identity, journal/sequence namespace, PFM/FR/result digests, publication store, idempotency key and follow-up stream. | Freeze before receipt; receipt acceptance is a candidate commit point; crash/retry/recovery timing remains open. | PR #71 NDP-07/08, PR #72 state-machine proposal, PR #75 v0.2 draft, PRs #78–#80, PR #98 C-01/C-02/C-14 and PR #99 CY-02. These are conflicting/proposed inputs; none selects the authoritative protocol. | Missing/unverifiable closure: BLOCKED; contradictory identities/digests or multiple conflicting effective receipts may be FAIL once the oracle is accepted. Recovery cannot silently issue a second effective receipt. | **CONFLICT_UNRESOLVED + DEFINITION_MISSING + AUTHORITY_MISSING + EXECUTION_EVIDENCE_MISSING.** Require one joint ODR-07/NDP-08 decision, exact object/digest grammar, commit/atomicity/idempotency/recovery model, crash-point matrix and independent recovery evidence. **CY-02 remains unresolved.** |
| **EDGE-06-NDP01 — ODR-06 → NDP-01** | Authoritative obligation inventory and test-case requiredness. | Test requiredness is a property of a test case; it must not substitute for defining the full obligation population. | Obligation IDs/population versus test IDs, required/optional designation, coverage relation and untested obligations. | At plan/baseline freeze and before aggregation or completeness claims. | PR #71 recommends test_requirement; PR #76 ODR-06 concerns zero obligations/zero required tests; PR #77 and #94 distinguish the populations. Neither proposal is approved. | Zero required tests does not prove zero obligations. Unmapped obligations or missing inventory: BLOCKED. | **DEFINITION_MISSING + AUTHORITY_MISSING.** Require separate schemas/semantics for obligation inventory and test requiredness, bidirectional coverage relation, and explicit empty-population authority. |
| **EDGE-06-NDP05 — ODR-06 → NDP-05** | Obligation/preservation inventory and cleanup disposition (preserved, not_applicable, separately_authorized). | not_applicable is valid only when the approved plan establishes no applicable obligation; an empty/incomplete inventory cannot silently waive preservation. | Protected fixtures, cleanup obligations, expected changes and separately authorized scope. | Before cleanup disposition is selected and before finalization. | PR #71 NDP-05 and PR #76 ODR-06 provide proposal semantics; PR #94 describes empty-set distinction. Approval authority and exact declaration format remain unresolved. | Missing/incomplete obligation declaration: BLOCKED. Proven unauthorized cleanup or disposition inconsistent with approved scope: FAIL. | **DEFINITION_MISSING + AUTHORITY_MISSING.** Require authoritative obligation population, complete-empty declaration, rationale/approval, and exact mapping from obligations to disposition and proof. |
| **EDGE-02-03 — ODR-02 + ODR-03 non-substitution** | Durable operation journal/evidence and completeness of action observation. | Durability of a journal does not prove every action was observed; complete observation does not prove journal persistence under a failure model. | Journal source, observer boundary, storage medium, failure model and covered operation set. | Both predicates must hold over the same relevant action interval, but are verified independently. | PR #76 ODR-02/03, PR #77 impact analysis, PR #93 EVC and PR #94 matrix. v4.x supports separation of integrity/provenance/completeness at design level. | Each predicate has its own result; one cannot compensate for the other's absence. Either missing required predicate blocks the broader claim. | **DEFINITION_MISSING + EXECUTION_EVIDENCE_MISSING.** Require independent acceptance predicates, no-substitution rule, journal durability evidence and separate observer completeness evidence. |
| **EDGE-05-09 — ODR-05 → ODR-09 (inferred/traceability only)** | Hashed authorization scope and fixture classification/expected mutation targets. | A scope digest may bind target identity only if ODR-05 grammar explicitly includes ODR-09 object class and expected transition; this relation is not yet a proven hard dependency. | Exact target identities, object class, expected-state specification, allowed effects and exclusions. | Scope must be frozen before authorization/action; classification must precede operation. | PR #76 defines both topics; PR #99 classifies this relation as inferred/traceability. v4.x offers related identity controls but no direct rule. | Do not promote to HARD. If scope claims to cover an object it does not encode, that claim is unsupported/BLOCKED; no independent FAIL oracle exists yet. | **SOURCE_EQUIVALENCE_UNKNOWN + DEFINITION_MISSING.** Require explicit scope-field crosswalk and proof that ODR-09 classification/expected transition is represented in accepted ODR-05 grammar. Retain INFERRED / TRACEABILITY only. |

### 19.3 Source authority and evidence lineage rules

The following classifies what inspected artifacts can prove; it is not a new project-wide authority policy:

1. **PR #76 Owner Decision Register:** direct evidence that ODR-01..09 were enumerated and marked OPEN in that register. It is not evidence that any option was accepted.
2. **PR #71 NDP proposal:** direct evidence of recommended NDP-01..08 proposal language and lifecycle concepts. It is explicitly proposal-only.
3. **PR #77 ODR analyses / impact matrices:** direct evidence of documented option conflicts, field/validator impacts and candidate traceability. They do not settle the options.
4. **PRs #78–#80:** direct evidence that ODR-07 finalization/telemetry alternatives and conflicts were documented and left for Owner choice. They do not establish a selected telemetry policy.
5. **PRs #93–#99:** verification, readiness, conflict and dependency analyses. They are secondary analytical proposals; their status labels and edges do not replace source approval.
6. **PR #120 and v4.0–v4.9 reconstructions:** bounded lineage and corroborative design evidence only. The master lineage audit records reconstruction gaps, identifier collisions, undefined test slots and absence of approval/execution proof.
7. **PR #124 Sections 15–19:** current reconstruction/audit analysis. It cannot bootstrap its own conclusions into authoritative approval or independent evidence.

Every future closure record must retain repository, PR, branch, immutable commit SHA, exact file path, blob SHA, section/table/ID, source class (recovered original / reconstruction / proposal / secondary audit), exact proposition, six-attribute comparison, competing source and unresolved discrepancy. A mutable branch name alone is insufficient lineage.

### 19.4 Owner decision readiness — conservative classification

This is a readiness assessment of the evidence package, not a request that the Owner approve the recommendations.

| Decision | Current readiness | Why it is / is not ready | Minimum dossier before Owner selection |
|---|---|---|---|
| **ODR-01** | **NOT READY** | Event-plus-proof, proof-only and sentinel-only alternatives have different downstream semantics; ODR-03 and ODR-09 affect proof applicability. | Reconciled proof subject/scope, event cardinality, action-observation dependency, fixture classes and deterministic consequences. |
| **ODR-02** | **NOT READY** | D0–D7 are candidate labels, not an approved tier model; failure model and platform/storage boundary are not fully pinned. | Tier-to-failure-model table, required operations/observations, unsupported-tier handling and evidence plan. |
| **ODR-03** | **NOT READY** | A/B/C observer alternatives are described, but observer authority, independence and completeness are unresolved. | Typed action vocabulary, source/trust model, completeness boundary, refusal interaction and independent coverage oracle. |
| **ODR-04** | **NOT READY** | JCS is a recommendation, not a selection; compatibility and pinned implementation evidence are absent. | Exact profile/version, implementation/runtime pin, constraints, test vectors and interoperability evidence. |
| **ODR-05** | **NOT READY** | Scope object/grammar and digest boundary are not fully settled; it depends on ODR-04 and sometimes ODR-06. | Exact field grammar, canonical bytes, domain separation, recomputation rule and obligation-population dependency. |
| **ODR-06** | **NOT READY** | Authoritative obligation source, completeness, empty-set semantics and distinction from zero required tests remain unresolved. | Source-of-truth inventory, population reconciliation, stable identity/cardinality and approved empty-set representation. |
| **ODR-07** | **NOT READY — BLOCKING CONFLICT** | PR #72 strict same-run terminality, PR #71 no later dispositive event and PR #75 later non-dispositive telemetry are not reconciled; identity/stream/effect semantics remain incomplete. | Joint source comparison, stream/sequence namespace, dispositive-effect oracle, telemetry trust, review trigger and consequences. |
| **ODR-08** | **NOT READY** | Immutable history, effective time/scope, supersession authority and adverse-information interaction require a unified rule. | Decision identity, immutable chain, authorized supersession record, temporal resolver and refusal/retry interaction. |
| **ODR-09** | **NOT READY** | Fixture classes, classification authority, expected transitions and preservation consequences are not selected. | Object taxonomy, classification time/authority, per-class oracle and linkage to authorization and scope. |

**Readiness conclusion:** none of ODR-01..09 is promoted to READY FOR OWNER by this audit. The project should not ask the Owner to select an option while its minimum semantic dossier is still missing. This is not a claim that the Owner lacks decision authority; it is a finding that the evidence package is not yet decision-complete.

### 19.5 Minimum closure package by gap class

| Gap class | Minimum closure evidence | Closure test |
|---|---|---|
| DOCUMENT_MISSING | Recover exact source artifact/record defining the proposition; preserve immutable source identity and provenance. | Reviewer can retrieve source and verify proposition/context. |
| DEFINITION_MISSING | Complete Subject, Predicate, Scope, Time, Authority and Consequence, including boundary cases and UNKNOWN handling. | Two independent reviewers derive the same expected result for positive, negative, missing and contradictory inputs. |
| AUTHORITY_MISSING | Identify decision-maker/source authority, authority basis, approval channel, exact selected option, rationale, affected versions and effective date. | Approval is attributable and scope/version-specific; silence, PR review, merge or recommendation is not substituted for approval. |
| EXECUTION_EVIDENCE_MISSING | Define test/observation/recovery method, environment, input identity, oracle, retained output and independent review appropriate to the claim. | Evidence demonstrates only the declared claim and failure model; no extrapolation to untested platforms or stronger guarantees. |
| CONFLICT_UNRESOLVED | Record competing propositions, source authority, scope/time overlap, incompatibility and explicit resolution or bounded coexistence rule. | No same-scope/same-time contradiction remains hidden behind labels or inferred precedence. |
| SOURCE_EQUIVALENCE_UNKNOWN | Produce pairwise six-attribute mapping and source-fidelity evidence; preserve UNKNOWN for unsupported attributes. | No identifier/name/family resemblance is used as a substitute for semantic equivalence. |

### 19.6 Strict promotion gate

A dependency edge MUST NOT be promoted from proposed/inferred to normative, and an ODR MUST NOT be marked closed, unless all applicable conditions are satisfied:

1. Exact source artifact, immutable commit/blob and source section are recoverable.
2. All six semantic attributes are explicit; unsupported attributes remain UNKNOWN rather than guessed.
3. Source class and authority are stated; reconstruction and secondary audit material are not mislabeled as original normative authority.
4. All competing and superseded propositions are reconciled for the same scope and effective time.
5. Dependency direction/type and activation condition are justified, including HARD, CONDITIONAL, CO-DECISION, EVIDENCE, TRACEABILITY or INFERRED.
6. Required Owner approval is recorded with selected option, rationale, scope, effective version/date and attributable authority.
7. Downstream predicates and PASS / FAIL / BLOCKED / UNKNOWN consequences are explicit.
8. Required execution, recovery, durability or independent-observation evidence is present for the claim; design documents and test specifications are not execution evidence.
9. Residual uncertainty is bounded and propagated to dependent claims; no unresolved mandatory prerequisite is silently treated as satisfied.

A documentation audit can close a traceability task only. It cannot by itself close a normative decision, execution evidence gap, HPR-02 or an authorization gate.

### 19.7 Disposition and next controlled work

- ODR-01..ODR-09 remain **OPEN**.
- NDP-01..NDP-08 remain **PROPOSED / NOT OWNER-APPROVED**.
- All dependency edges in §19.2 remain **PROPOSED**; EDGE-05-09 remains **INFERRED / TRACEABILITY ONLY**.
- ODR-07 / NDP-07 / NDP-08 remain a **BLOCKING CONFLICT**; CY-02 remains **UNRESOLVED**.
- No ODR is classified READY FOR OWNER by this audit.
- HPR-02 remains **FAIL / BLOCKED**.
- Phase A remains **NOT APPROVED**; Phase B remains **NOT AUTHORIZED**.
- T1 / Production qualification remains **NOT AUTHORIZED**.
- Documentation only: no schema, validator, runtime, workflow, test, fixture, filesystem, evidence artifact, historical run, cleanup, installer, updater or uninstaller was changed or executed.

**Next controlled work item:** build source-complete decision dossiers for the dependency clusters, beginning with ODR-07 / NDP-07 / NDP-08 because their direct conflict and CY-02 block terminality and final-result closure. Do not request a final Owner selection until competing source propositions, six attributes, protocol boundary and consequences are presented in one internally consistent dossier.


## 20. ODR-07 / NDP-07 / NDP-08 Source-Complete Decision Dossier v0.1

**Status:** Documentation-only source reconciliation and decision-preparation dossier. It does not select ODR-07 options, accept NDP-07/NDP-08, approve a protocol, close CY-02, authorize implementation, or authorize qualification.  
**Decision authority:** the repository Owner remains the decision-maker. This dossier is not an approval record.  
**Scope:** post-finalization admissibility, telemetry identity, terminal event/receipt/state relationship, atomic commit, manifest boundary, idempotency/retry, receipt integrity/provenance, durability, incident handling, and version compatibility.

### 20.1 Immutable source set and provenance snapshot

The following source artifacts were retrieved from their PR head commits and read by exact repository path. Blob SHA values identify the retrieved file content; head SHA identifies the PR snapshot. The PRs were OPEN / DRAFT / UNMERGED at the metadata check in this audit session.

| Source | PR head SHA | Source file blob SHA | Role and evidentiary limit |
|---|---|---|---|
| PR #71 — NDP proposal | `7440253ce186cce2572af8261af7dc4a6bf148a0` | `10a65c6508132ad20832a90e679baa739bd975fe` | Proposal-only source for NDP-07 and NDP-08; no Owner acceptance. |
| PR #76 — Owner Decision Register | Branch `docs/hpr02-owner-decision-register-v0.1` | `0a598cd91526776318bca8faae3a77c409b5bb2f` | Direct evidence that ODR-07 is OPEN and its A/B/C alternatives and recommendation are recorded; not evidence of selection. |
| PR #77 — Decision Impact Matrix | Branch `docs/hpr02-v02-decision-impact-matrix-0.1` | `dfd11523a3219720a4c3a4720e590d96ee3e6158` | Crosswalk of proposed impacts, v0.1 gaps and test catalogue references; not execution evidence. |
| PR #72 — Lifecycle State-Machine Blueprint | `307eed3019fc938627f716562c4b1d3ce884487e` | `9ac55cbf8a3ac62260ff63bbb27460b9951d014d` | Proposed run-state transitions and Stage A/Stage B closure; not approved. |
| PR #75 — v0.2 Normative Contract Draft | `d023939bf6314a0ccc1f650af5a248e744b05a86` | `0f6bd1226c3dedf2289814146d95cb39de86ccda` | Consolidated proposed contract; expressly says MUST/MUST NOT are normative only after Owner approval. |
| PR #78 — Adversarial Finalization Matrix | `9cdecf9433d09756358b6e0c4187258297cc0ef5` | `3b2a456176d39df8931df62475f0ea421fadacc7` | Candidate M/N/R/K protocol and 26 adversarial scenarios; NOT RUN. |
| PR #79 — Cross-Document Consistency Audit | `db8b6e471bfdd4b9f04c7e60e3c4529187b3f9fa` | `3676860dfd5b5fd42062eea4f631f7f49e3a31d6` | Directly records six cross-document ODR-07 findings; non-normative. |
| PR #80 — ODR-07 Protocol Decision Table | `915e7fe256afa8945caa0bcfe0cb99778698a187` | `8ecd97809dcbe2891f58dc09406f4574304a3571` | Eight explicit Owner decision rows O7-D01..D08; all selections OPEN. |
| PR #98 — v2.5 Conflict Audit | `a51dd45d601f8f74d3ef965ba3af98194a304567` | `c1126a9b39277dbc7e1ed5b4cd03e4180f0e96c9` | C-01/C-02/C-14 cross-decision conflict analysis; non-normative. |
| PR #99 — v2.6 Dependency Graph | `5343f9977611a104e5be4af0e469cdcba3d4919c` | `f392ee82af7ed06c1d9ba868d6d3bf1ecb5abc83` | Proposed G8→G9 HARD and G9↔G10 CO-DECISION; CY-02 unresolved; not a certified DAG. |

PR #79's source inventory explicitly includes PR #76, PR #77, PR #72 and PR #78. PR #80 is a worksheet, not an approval record. PR #98 and #99 independently repeat the blocking nature of the post-finalization conflict and finalization circularity. No source in this set proves an Owner selection or implementation behavior.

### 20.2 Source propositions — exact agreement and disagreement

| Topic | Source proposition | Reconciliation result |
|---|---|---|
| NDP-07 terminal event | PR #71 proposes one terminal `run_finalized` event after required decisions, captures, validations and evidence flush; no later dispositive event. | Dispositive terminality is proposed, but does not by itself define whether later telemetry is same-run or out-of-band. |
| NDP-08 acyclic closure | PR #71 proposes pre-finalization manifest, separately verifiable receipt binding the manifest digest and finalization event, and Final Result referencing both. | Resolves the hash-cycle at a conceptual level, but not the atomicity/commit point or the receipt/event ordering. |
| Lifecycle state | PR #72 §6 prohibits any event after FINALIZED and says a later same-run event is FAIL. | Directly conflicts with the separately stored post-finalization telemetry allowance in ODR-07 Option B and PR #78. |
| v0.2 contract | PR #75 §8 permits explicitly classified non-dispositive telemetry after closure, outside evidence inventory/result calculation; receipt is terminal closure. | Supports telemetry separation, but does not itself settle the same-run identity boundary or atomic receipt commit. |
| Candidate protocol | PR #78 defines M (manifest), N (included evidence boundary), R (terminal receipt), K (idempotency identity), and a single logical commit point. | Strong candidate detail, but its own §7 and §8 leave critical choices OPEN; it is not an approved protocol. |
| Cross-document audit | PR #79 AUD-ODR07-01..06 identifies telemetry conflict, event/receipt atomicity, boundary namespace, idempotency field traceability, receipt provenance/durability, and v0.1 compatibility. | Confirms six distinct closure gaps; the audit does not resolve them. |
| Owner worksheet | PR #80 O7-D01..D08 supplies alternatives for policy, telemetry boundary, terminal event/receipt, commit, N, K, R binding and durability/incident handling. | The authoritative decision capture surface remains blank/OPEN; no alternative is selected. |
| Cross-decision graph | PR #98 C-01/C-02/C-14; PR #99 G8→G9 and G9↔G10 / CY-02. | ODR-03 observation completeness and ODR-08 supersession interact with ODR-07; ODR-07/NDP-08 cannot be treated as independent decisions. |

### 20.3 Conflict register and required resolution

| ID | Conflict / gap | Exact incompatible or incomplete propositions | Required closure evidence |
|---|---|---|---|
| **D07-C01** | Post-finalization record admissibility | PR #72 forbids any same-run event after FINALIZED; PR #71 forbids later dispositive events; PR #75 and PR #78 permit separate non-dispositive telemetry. | Owner selection O7-D01 plus O7-D02; define dispositive evidence domain, telemetry domain, identity linkage, allow-list and prohibited cross-references. |
| **D07-C02** | Terminal event, receipt R and FINALIZED atomicity | PR #72 says emit terminal event then persist receipt; PR #79 says that wording can expose an intermediate state; PR #78 requires FINALIZED and accepted R as one logical committed outcome. | Owner selection O7-D03/D04; exact state transition, authoritative commit point, atomicity or equivalent recoverable transaction, externally observable partial-state rules and crash-window table. |
| **D07-C03** | Manifest boundary and sequence namespace | PR #72 uses `last_pre_finalization_sequence`; PR #77 field traceability uses `closed_through_sequence`; PR #78 defines N as highest included evidence-stream sequence and R outside M. | Owner selection O7-D05; one stream name, exact M membership, N semantics, gap/duplicate/late-arrival rules, and a separate receipt/control namespace. |
| **D07-C04** | Idempotency and concurrency | PR #78 requires K and same-candidate retry to return the same R; PR #79 finds K, commit identity and uniqueness constraints not fully traced into fields/validator rules. | Owner selection O7-D06; exact K inputs and equality predicate, uniqueness scope, concurrent same/different candidate behavior, lost-ack and indeterminate-commit recovery. |
| **D07-C05** | Receipt integrity, provenance and digest | PR #78 requires non-circular/domain-separated receipt digest and provenance; PR #79 finds field mapping incomplete; ODR-04/05 are upstream. | Owner selection O7-D07; exact versioned R field set, canonical bytes, domain separation, derived-field exclusions, provenance/authenticity rule, recomputation and failure outcomes. |
| **D07-C06** | Durability and incident/reassessment | PR #78 depends on ODR-02 for M/R durability and requires historical M/R immutability; ODR-02 remains OPEN. | Owner selection O7-D08 plus ODR-02 resolution; tier/failure model per M and R, retention/retrievability, incident linkage and separately authorized reassessment. |
| **D07-C07** | v0.1/v0.2 compatibility | PR #77/79 state v0.1 checks at least one `run_finalized` event and does not establish exact-one receipt, closed boundary or telemetry separation. | Versioned contract/schema/validator boundary and migration rule; no retroactive upgrade of historical runs or evidence. |
| **D07-C08** | Observer completeness and effective decisions | PR #78 says exactly-once physical action observation depends on ODR-03; PR #98 C-14 couples telemetry to supersession under ODR-08. | Resolve ODR-03 observation domain and ODR-08 immutable/supersession semantics; telemetry labels cannot override its actual dispositive effect. |

### 20.4 O7-D01..D08 decision dossier — alternatives remain unselected

The following table consolidates PR #80 with the exact technical implications and minimum evidence needed to make each choice safely reviewable. “Candidate” means a question for Owner consideration, not a recommendation or selected default.

| ID | Owner question and options | Minimum semantic fields / proof required | Downstream dependencies and affected artifacts |
|---|---|---|---|
| **O7-D01** | **Post-finalization policy:** A strict no-later-record policy; B dispositive evidence terminality with separately stored non-dispositive telemetry; C typed non-dispositive trailer. | Define what counts as a record, dispositive evidence, telemetry, trailer, incident and classification input; whether any later item can trigger review/reassessment; exact terminal boundary. | ODR-03, ODR-08; PRs #71/#72/#75/#78/#79; v0.2 state machine, event model, validator and HLV/CLAV tests. |
| **O7-D02** | **Telemetry identity boundary:** A same run ID with separate stream/package and sequence domain; B separate package/run-linked identity; C no telemetry until a separately authorized incident artifact. | Run linkage, stream/package identity, sequence namespace, storage boundary, type allow-list, provenance, cross-reference prohibition, retention and retrieval. | O7-D01, ODR-03, ODR-08; PR #77 field traceability, #78, #79, #80. |
| **O7-D03** | **Terminal event / R / FINALIZED relation:** A receipt authoritative and event only an envelope/reference; B distinct paired records committed atomically; C receipt-only terminal record without separate dispositive `run_finalized` event. | Identity and reference graph for M, terminal event, R and run state; one source of truth; no observable success without accepted R and required M proof. | NDP-07/NDP-08; O7-D04; PR #71/#72/#75/#78/#79. |
| **O7-D04** | **Commit guarantee:** A single atomic transaction; B a recoverable staged protocol with authoritative commit marker and deterministic recovery; C another explicitly specified mechanism. | Linearization point, uniqueness/CAS guarantee, partial-state visibility, commit outcome query, abort/recovery, concurrency and crash matrix. | O7-D03, ODR-02, ODR-03; PR #78 adversarial cases O7-A01..A10/O7-A22..A26; PR #79. |
| **O7-D05** | **Boundary N:** A highest sequence in dispositive evidence stream; B exact record-ID set with sequence only for ordering; C hybrid exact set plus N. | Stream identity, ordering, eligible record predicate, membership algorithm, sequence gap/duplicate/late record behavior, R exclusion from M. | O7-D01/D02/D03, ODR-03/06; PR #72/#77/#78/#79/#80. |
| **O7-D06** | **Idempotency K and retry equality:** A stable client-supplied key; B deterministic server-derived key; C composite request identity plus server-verified candidate digest. | K scope, versioned serialization, equality over run/K/M identity+digest/N/profile/provenance, uniqueness constraint, lost acknowledgement and stale-worker behavior. | O7-D03/D04/D05; ODR-04/05; PR #78/#79/#80. |
| **O7-D07** | **Receipt R binding:** A minimal run/M digest/N/profile; B extended binding including M identity, K, commit identity, provenance and canonicalization profile; C another exact versioned field set. | Exact fields, digest preimage, domain/version prefix, exclusion of derived digest/signature fields, provenance source and verification, canonicalization and scope profile. | ODR-04/05/03, O7-D05/D06; PR #75/#78/#79/#80. |
| **O7-D08** | **Durability and incident policy:** A same approved ODR-02 tier for M/R; B independently declared tiers for M and R; C another explicit mapping. Incident handling must state whether original M/R remain immutable and how a later reassessment is separately recorded. | Named failure model per object, operations/observations, retrieval/retention, incident identity, linkage, authority to reassess, and prohibition on historical rewrite. | ODR-02, ODR-08, O7-D03/D04/D07; PR #78/#79/#80, PR #98 C-01/C-14. |

### 20.5 Minimum coherent protocol skeleton — not a selection

The sources support a set of safety constraints that can be recorded without selecting the unresolved options:

1. A result must not be exposed as successfully finalized while required inventory completeness, observation coverage, manifest integrity, receipt persistence or commit outcome is unknown.
2. The finalized dispositive evidence set must have an exact, reproducible membership boundary. The source candidate is M plus N; its final naming and representation remain OPEN.
3. The accepted terminal outcome must have one authoritative identity and one commit point. No externally visible partial state may be misrepresented as successful finalization.
4. A retry of the same accepted closure candidate must not create a second effective terminal outcome. A conflicting candidate must not replace an accepted outcome.
5. The receipt must bind the exact run and exact closed evidence candidate, and its digest must be non-circular and independently recomputable.
6. Any post-finalization telemetry permitted by the eventual Owner decision must be unable to enter the dispositive evidence set or alter historical classification. Its identity, stream and storage boundary must be explicit.
7. Later incidents must preserve the original closure artifacts and historical result. Any reassessment must be a new, linked and separately authorized artifact.
8. ODR-03 observation completeness, ODR-02 durability, ODR-04/05 digest semantics, ODR-06 inventory completeness and ODR-08 effective-decision semantics must propagate BLOCKED into every closure claim that depends on them.
9. v0.1 schemas, validator behavior, historical runs and Runs #2–#5 must not be retroactively upgraded or rewritten by v0.2 proposal language.

These are dossier-level safety constraints for review. They do not certify that the current implementation satisfies them.

### 20.6 Evidence and test readiness

PR #78 proposes 26 adversarial cases, O7-A01..A26, covering incomplete preparation, partial manifest writes, crash windows, lost acknowledgement, retries, concurrency, duplicate receipts, boundary omissions, late evidence, telemetry injection, clock skew, receipt provenance, circular digest, receipt unavailability and stale workers. They are test designs only; execution status is NOT RUN.

PR #77 maps ODR-07 to HLV-17..21, especially HLV-18/19; CLAV-14..18 and CLAV-25; MIG-14 and MIG-15. The matrix also says exact expected outcomes and catalogue-level mappings require revalidation after the protocol is selected. The current source set does not provide execution evidence for any O7-A case.

Minimum later evidence, after normative selection and separate authorization, must include:
- a requirement-to-test mapping from each accepted O7 invariant to positive, negative, boundary, malformed, crash, retry, concurrency and recovery cases;
- explicit expected outcomes distinguishing missing/unverifiable proof (BLOCKED) from proven contradiction (FAIL);
- proof that the same candidate retry returns the same receipt and a conflicting candidate cannot replace it;
- proof that no partial state is externally reported as successful finalization;
- proof that telemetry cannot be used to alter or supplement the finalized dispositive package;
- proof that original M/R and historical result remain unchanged after incident/reassessment;
- independent review of the evidence and its declared platform/failure-model scope.

No such tests are authorized or executed by this dossier.

### 20.7 Decision readiness and Owner action boundary

**Readiness: NOT READY FOR FINAL OWNER SELECTION.** This is an evidence-package readiness finding, not a limitation on the Owner's authority.

Reasons:
- O7-D01 is blocked by a direct contradiction between PR #72 and the telemetry-permitting PR #75/#78 proposals.
- O7-D03/D04 lack a single agreed atomic identity/commit model.
- O7-D05 lacks a single authoritative boundary/namespace definition.
- O7-D06/D07 lack complete field-level mapping and depend on ODR-04/05.
- O7-D08 depends on unresolved ODR-02 durability and ODR-08 incident/supersession semantics.
- ODR-03 observation completeness is a prerequisite to asserting that the evidence domain is closed.
- PR #80 explicitly leaves all O7-D01..D08 selections OPEN; no approval date, approver or normative contract revision is recorded.

**No Owner selection is requested at this stage.** The next safe action is a source-aligned redline package that resolves the wording conflicts across PR #72, #75, #78 and #79 without changing their authoritative status or implementing any protocol. After that redline and the upstream dependency dossiers are complete, the Owner can review a coherent decision package and explicitly ACCEPT, REJECT or DEFER each applicable item.

### 20.8 Current disposition and non-authorization

- ODR-07 remains **OPEN**.
- NDP-07 and NDP-08 remain **PROPOSED / NOT OWNER-APPROVED**.
- O7-D01..O7-D08 remain **OPEN / UNSELECTED**.
- CY-02 remains **UNRESOLVED**.
- ODR-02, ODR-03, ODR-04, ODR-05, ODR-06 and ODR-08 remain upstream dependencies where their claims apply; none is closed by this dossier.
- HPR-02 remains **FAIL / BLOCKED**.
- Phase A remains **NOT APPROVED**; Phase B remains **NOT AUTHORIZED**.
- T1 / Production qualification remains **NOT AUTHORIZED**.
- Documentation only: no schema, validator, runtime, workflow, test, fixture, filesystem, evidence artifact, historical run, cleanup, installer, updater or uninstaller was changed or executed.
