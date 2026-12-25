# ODR-07 Owner Decision Readiness Package v0.1

- Status: **OWNER DECISION SUPPORT / NON-NORMATIVE / NOT APPROVED**
- Parent: PR #133 — ODR-07 Test Gap Closure Specification v0.1
- Decision set: O7-D01..D08 — **OPEN / NO OPTION SELECTED**
- Authoritative decision record: PR #76 Owner Decision Register v0.1 (draft; must be updated only after explicit owner decision and required governance recording).
- Decision worksheet: PR #80; impact matrix: PR #126; feasibility review: PR #127; evidence closure matrix: PR #128; source-to-evidence audit: PR #129; unified rule/test reconciliation: PR #130; test catalogue and traceability: PR #131/#132; test gap specification: PR #133.
- HPR-02: **FAIL / BLOCKED**.
- Scope: organize existing evidence and dependencies so the owner can make informed, explicit decisions.
- Excluded: making any owner decision, selecting an option, normative replacement, schema/validator/runtime/workflow/test implementation, test execution, migration, filesystem/fixture/cleanup operations, and qualification.

## 1. Executive status

Eight protocol decisions remain unresolved. The current draft set contains conflicting or incomplete descriptions of post-finalization records, telemetry, terminal receipt identity, commit atomicity/recovery, closure boundary, idempotency, receipt integrity and durability.

This package does not recommend a default option and does not treat draft recommendations as owner approval. Its purpose is to make each choice and its consequences explicit.

**No decision can safely be inferred from** a prior assistant recommendation, a draft's preferred wording, a test scenario, a CI result, or a statement that an option is technically feasible.

### 1.1 Current evidence posture

| Evidence layer | Current posture | What it does not establish |
|---|---|---|
| PR #72 / #75 lifecycle and evidence drafts | Conflicting draft descriptions | Approved protocol semantics |
| PR #78 O7-A01..A26 | Adversarial scenario design | Executable tests or execution |
| PR #79 AUD-ODR07-01..06 | Six unresolved findings | Finding closure |
| PR #80 D01..D08 | Alternatives documented | Owner selections |
| PR #126 / #127 | Impact and feasibility analysis | Normative readiness or implementation proof |
| PR #128 / #129 | Evidence closure and source traceability | Evidence closure or qualification |
| PR #130..#133 | Candidate rules, source catalogue, traceability and test requirements | Implemented/validated tests |
| HPR-02 v0.1 test baseline | Existing tests cover adjacent primitives | Complete ODR-07 terminal protocol |
| Runs #2–#5 | Existing LSI artifacts retained | HPR-02 PASS |

## 2. Decision protocol — how owner choices become effective

For each O7-D decision, the owner may select one listed option, request a revision/new option, defer the decision, or reject the decision framing. A blank or ambiguous response remains OPEN.

A decision becomes effective only after all of the following are recorded in the authoritative decision register:
1. Exact decision ID and revision.
2. Exact selected option or explicit defer/reject/revise disposition.
3. Owner rationale and accepted trade-offs.
4. Approver identity and approval date.
5. Affected normative contract revision and exact replacement scope.
6. Dependencies and any decisions intentionally left OPEN.
7. Separate implementation authorization, if implementation is later requested.

Conversational approval to prepare this package is not an ODR-07 option selection. A decision selection is also not automatically implementation authorization.

## 3. Decision cards

### O7-D01 — Top-level post-finalization policy

**Question:** What is permitted after a run reaches FINALIZED?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Strict terminality | No subsequent record in the run. | Simplest terminal boundary; all post-finalization same-run records prohibited. Any operational telemetry must be outside that run's record domain. | Operational diagnostics may be harder to correlate; the contract must define how later incidents are recorded without modifying the run. |
| B — Dispositive terminality | Dispositive evidence is closed; separately stored non-dispositive telemetry is permitted. | Requires a strict separation between evidence and telemetry, with no telemetry effect on M, R, N or result classification. | “Same run” alone is insufficient. D02 must define identity, namespace, linkage and storage boundary. |
| C — Typed trailer | A narrow, explicit allow-list of non-dispositive post-finalization records is permitted. | Requires a versioned trailer grammar, closed type allow-list and exact exclusion/ordering rules. | Greater schema and validator complexity; any ambiguity in classification can undermine terminality. |

**Source conflict:** PR #72 §6 prohibits all post-FINALIZED events; PR #75 §8 allows explicitly classified non-dispositive telemetry excluded from the evidence inventory/result; PR #78 models isolated telemetry; PR #79 AUD-ODR07-01 records the conflict.

**Dependencies:** D02, D03, D05; ODR-02 for later incident durability; ODR-03/06 for event observation and completeness.

**Minimum evidence before selection:** a complete post-finalization state diagram; examples of allowed and prohibited records under each option; proof that a later incident cannot rewrite M/R; explicit treatment of unknown record types.

**If deferred:** prohibit any ambiguous post-finalization record from producing PASS; retain historical evidence; keep telemetry-related tests conditional/BLOCKED. Do not silently assume B from an ODR Register recommendation.

**Affected candidate rules/tests:** V2-TERM-02/03; TG-04/05/08; AUD-ODR07-01 and -03.

### O7-D02 — Telemetry boundary

**Question:** If telemetry is permitted, where does it live and how is it linked to the finalized run?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Separate stream, same run identity | Same run ID, but distinct telemetry stream/package ID and sequence domain. | Strong correlation while maintaining separate stream identity. | Must prove sequence non-collision, no membership in M, no dispositive authority and no mutation path into R/result. |
| B — Separate package, separate run-linked identity | Telemetry package has its own identity and references the finalized run. | Stronger domain separation; telemetry is not part of the evidence stream. | Requires explicit link integrity, retention, authorization and independent lifecycle. |
| C — No telemetry until separately authorized incident artifact | No post-finalization telemetry channel; later observations use a separate incident artifact. | Strongest separation and simplest terminality interpretation. | Less immediate diagnostic convenience; incident artifact process and linkage must be defined. |

**Dependencies:** D01 is logically prior; D05 defines M/N; ODR-03/06 affect event observation and inventory completeness; ODR-02 affects retention/durability.

**Minimum evidence before selection:** identity graph; namespace and sequence examples; proof of M exclusion; authorization and retention model; unknown telemetry type behavior.

**If deferred:** do not accept telemetry as an implicitly permitted same-run record. Keep positive telemetry allowance tests NOT APPLICABLE/BLOCKED until explicit approval; retain negative isolation requirements.

**Affected candidate rules/tests:** V2-TERM-02/03/06; TG-04/05; AUD-ODR07-01/-03.

### O7-D03 — Authoritative relationship among terminal event, receipt R and FINALIZED

**Question:** Which record or committed relationship is authoritative for terminal success?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Receipt authoritative | run_finalized is an envelope/reference to R, not an independently committed terminal fact. | Receipt becomes the authoritative terminal proof; event is descriptive/reference material. | Must prove receipt availability, uniqueness and exact final-state binding. |
| B — Paired records | Terminal event and R are distinct records committed atomically with FINALIZED. | Retains both event and receipt as a single logical committed outcome. | Requires a genuine atomic/recoverable commit model and a single externally observable success point. |
| C — Receipt-only terminal record | No separate dispositive run_finalized event. | Removes duplicate terminal representation; R is the terminal record. | Requires all consumers and validators to derive terminal state consistently from R. |

**Source conflict:** PR #72 Stage B describes terminal event then separately persisted receipt; PR #75 treats receipt as a distinct terminal record; PR #78 requires FINALIZED and accepted R to be one committed outcome; AUD-ODR07-02 identifies the identity/atomicity gap.

**Dependencies:** D04 is inseparable; D06 controls retry identity; D07 defines R; D08/ODR-02 influence durable receipt proof.

**Minimum evidence before selection:** one authoritative state-transition model; crash points before/after commit; read semantics; how FINALIZED without retrievable R is handled; event/R identity examples.

**If deferred:** terminal PASS cannot be exposed when event/R/FINALIZED linkage is incomplete or ambiguous. Keep TG-01/TG-06/TG-08 blocked.

**Affected candidate rules/tests:** V2-TERM-01/04/05/07; TG-01/02/03/06/08; AUD-ODR07-02/-04/-05.

### O7-D04 — Terminal commit guarantee

**Question:** What guarantee must ensure no observable partial terminal success?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Single atomic transaction | Terminal state, accepted R and any required terminal event commit in one transaction. | Clear single commit point when supported by the selected storage system. | Requires demonstrated transactional guarantees for the actual storage and supported platforms. |
| B — Recoverable transaction protocol | Staged durable writes plus an authoritative commit marker and deterministic recovery. | Can support storage without a multi-record transaction if recovery semantics are rigorously proven. | Higher proof burden: ordering, crash consistency, idempotent recovery, partial-write handling and durability. |
| C — Other | Owner defines another explicit mechanism and proof obligations. | Allows a mechanism not captured by A/B. | Cannot be evaluated until mechanism, failure model and acceptance proof are specified. |

**Current evidence:** PR #78 says ordinary sequential writes are insufficient and requires atomic uniqueness/CAS or an equally proven recoverable protocol. PR #127 marks D03/D04/D06 as the highest complexity/proof burden. No storage mechanism is selected or qualified.

**Dependencies:** D03, D06, D07, D08/ODR-02; TG-01/02/03/06/07/08.

**Minimum evidence before selection:** storage transaction semantics for each supported platform; linearization/commit point; crash-recovery state table; concurrent request model; proof that lost acknowledgement cannot create duplicate R; independent fault-injection plan.

**If deferred:** no claim of terminal PASS when the commit outcome is unknown; unresolved recovery state remains BLOCKED. No implementation mechanism may be inferred.

**Affected candidate rules/tests:** V2-TERM-01/04/05/07/08; TG-01/02/03/06/07/08; AUD-ODR07-02/-04/-05.

### O7-D05 — Closure boundary N and exact manifest membership M

**Question:** What precisely defines the evidence closed by M and the boundary represented by N?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Evidence-stream sequence | N is the greatest included sequence in the dispositive evidence stream. | Sequence is the principal boundary. | Requires a complete, authoritative sequence domain and proof against gaps, late events and unobserved records. |
| B — Explicit record-set boundary | M commits to an exact inventory of evidence record IDs; sequence is ordering metadata only. | Membership is explicit and not inferred solely from the maximum sequence. | Requires a trustworthy complete inventory source and proof that no eligible record is omitted. |
| C — Hybrid | Exact record inventory plus terminal sequence N. | Combines membership and ordering/boundary evidence. | More fields and cross-checks; must define precedence when inventory and sequence disagree. |

**Source conflict:** PR #72 uses last_pre_finalization_sequence; PR #77 proposes closed_through_sequence; PR #78 describes N as highest included evidence sequence and R outside M; PR #79 AUD-ODR07-03 identifies boundary/namespace ambiguity.

**Dependencies:** D01/D02 for record domains; ODR-03 for observability/completeness; ODR-06 for exact inventories; D07 for R binding.

**Minimum evidence before selection:** authoritative evidence-source inventory; exact inclusion/exclusion examples; handling of duplicate, gap, late, missing and unknown records; proof that the inventory is complete independently of the stream being checked.

**If deferred:** M/N completeness cannot be presumed. Missing source-of-truth or ambiguous membership remains BLOCKED; no PASS from a self-referential event stream alone.

**Affected candidate rules/tests:** V2-TERM-02/06/07; TG-04/05/06; AUD-ODR07-03/-05.

### O7-D06 — Idempotency key K and retry equality

**Question:** How is a terminal request uniquely identified and how is a retry judged to be the same candidate?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Stable client-supplied key | Stable K supplied by caller and bound to run/candidate. | Caller can retry using the same request identity. | Caller key quality, uniqueness, scope and replay behavior must be controlled. |
| B — Deterministic server-derived key | K derived from versioned run/M/N inputs. | Less dependence on caller behavior. | Derivation inputs, canonicalization and version changes must be stable and collision-safe. |
| C — Composite identity | Stable request identity plus server-verified candidate digest. | Separates request identity from candidate content. | More complex identity contract; both components and equality rules must be explicit. |

**Required invariant in every option:** same accepted K + same candidate returns the same R; same K + different candidate cannot replace R; concurrent contenders cannot create two accepted terminal outcomes; unknown commit outcome remains BLOCKED.

**Dependencies:** D03/D04; D05 and D07 for candidate equality inputs; ODR-04/05 for canonicalization and scope digest.

**Minimum evidence before selection:** K scope/lifetime; candidate equality definition; conflict semantics; concurrent request model; retry after lost acknowledgement; behavior after restart and schema version changes.

**If deferred:** no retry may be assumed idempotent unless identity and candidate equality can be proven. Unknown state remains BLOCKED; no new candidate may overwrite an accepted outcome.

**Affected candidate rules/tests:** V2-TERM-01/04/05/07; TG-01/02/03/06/08; AUD-ODR07-04/-05.

### O7-D07 — Receipt R fields, integrity and provenance

**Question:** Which fields and cryptographic/integrity bindings must the accepted receipt carry?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Minimal | Run, M digest, N and digest profile. | Smaller receipt contract. | May not directly bind receipt to K, terminal commit identity or full provenance unless those are derivable and independently proven. |
| B — Extended | A plus M identity, K, terminal commit identity, provenance and canonicalization profile. | More explicit audit/recovery binding. | Larger contract and dependency surface; each field's source and non-circular preimage must be defined. |
| C — Other | Owner specifies an explicit versioned field set. | Supports a tailored contract. | Cannot be assessed until exact fields, derivation, digest preimage and verifier behavior are documented. |

**Dependencies:** D03/D04/D05/D06; ODR-04 canonicalization; ODR-05 scope digest; ODR-02 durability/provenance evidence.

**Minimum evidence before selection:** field-by-field source and authority; canonical serialization profile; domain-separated preimage; non-circularity demonstration; independent verifier procedure; provenance chain; versioning and compatibility plan.

**If deferred:** receipt may not be treated as independently verified terminal proof; missing binding/provenance remains BLOCKED. Existing byte checksum tests are not sufficient evidence.

**Affected candidate rules/tests:** V2-TERM-01/04/07; TG-01/06/08; AUD-ODR07-02/-05.

### O7-D08 — Durability tier and post-finalization incident policy

**Question:** Which durability tier applies to M and R, and how are later incidents handled?

| Option | Meaning | Consequences | Main risks / proof burden |
|---|---|---|---|
| A — Same approved ODR-02 tier | M and R use the same approved durability tier. | Consistent durability claim. | May impose a higher cost on one artifact type; exact ODR-02 tier and failure model must be approved. |
| B — Independently declared tiers | M and R may have separate explicitly declared tiers. | Allows artifact-specific guarantees. | Must prevent receipt from claiming stronger assurance than its dependencies; cross-tier recovery semantics required. |
| C — Other explicit mapping | Owner defines another tier mapping. | Allows a tailored model. | Requires complete artifact-to-tier map and evidence contract. |

**Incident handling to decide alongside the tier:** preserve original M/R; record degradation as a separate linked incident; define whether reassessment is allowed and require a separately authorized artifact for any reassessment. This incident principle is a proposal in the current drafts, not a completed ODR-02 decision.

**Dependencies:** ODR-02 is controlling; D03/D04/D07 for receipt/commit; TG-07/TG-08.

**Minimum evidence before selection:** supported platform list; declared failure model (process crash, OS crash, host crash, power loss, device/controller failure); flush/sync/read-back requirements; independent verification; recovery and incident-preservation semantics.

**If deferred:** do not claim durability beyond verified byte/digest integrity. Flush, sync, read-back, crash survival and power-loss survival remain distinct unproven claims. TG-07 remains BLOCKED.

**Affected candidate rules/tests:** V2-TERM-08 and ODR-02-owned V2-DUR-01/02; TG-07/08; AUD-ODR07-05/-06.

## 4. Cross-decision dependency graph

The choices are not eight independent checkboxes.

```text
D01 ──> D02 ──> D05 ──> D07
 │        │       │       │
 └────────┴───────┘       │
                         v
D03 ──> D04 ──> D06 ───> D07
          │               │
          └───────────────┴──> D08 / ODR-02
```

Interpretation:
- D01 determines whether any post-finalization record class can exist.
- D02 gives the permitted telemetry class a real identity and namespace, if permitted.
- D05 defines what belongs to M and how N is represented; D07 must bind the approved closure model.
- D03 defines the authoritative terminal relationship; D04 defines how that relationship commits and recovers.
- D06 depends on the commit model and exact candidate identity; D07 may need to bind K.
- D08 depends on which artifacts constitute the terminal outcome and on ODR-02's durability model.
- ODR-03/06 are prerequisites to claiming inventory/observation completeness; ODR-04/05 are prerequisites to digest/canonicalization claims.

The diagram is a dependency aid, not an approval sequence that forces a particular option.

## 5. Decision readiness matrix

| Decision | Can the owner choose from current alternatives? | Missing before normative freeze | Test groups held |
|---|---|---|---|
| D01 | Choice framing available; implications documented | Reconciled post-finalization state model and incident boundary | TG-04/05/08 |
| D02 | Conditional on D01 | Identity/namespace, M exclusion, allow-list and linkage | TG-04/05 |
| D03 | Choice framing available; high consequence | One authoritative terminal relationship and crash-state table | TG-01/06/08 |
| D04 | Not technically ready for final guarantee without storage/failure evidence | Storage mechanism, commit point, recovery and concurrency proof | TG-01/02/03/08 |
| D05 | Choice framing available; completeness proof missing | Authoritative inventory/observer and exact membership source | TG-04/06 |
| D06 | Conditional on D03/D04/D05 | K scope, equality, collision/retry and concurrency semantics | TG-02/03/06 |
| D07 | Conditional on D03/D05/D06 and ODR-04/05 | Exact fields, preimage, canonicalization, provenance verifier | TG-01/06 |
| D08 | Not ready without ODR-02 | Tier, platform and explicit failure model | TG-07/08 |

“Can choose” means only that alternatives are intelligible enough for owner discussion. It does not mean the selected choice can immediately be implemented or qualified.

## 6. Audit finding closure mapping

| Audit finding | Decision(s) required | Closure evidence expected | Current status |
|---|---|---|---|
| AUD-ODR07-01 telemetry vs blanket prohibition | D01, D02 | Reconciled normative policy, record taxonomy, namespace/M exclusion, negative/positive tests as applicable | OPEN / BLOCKED |
| AUD-ODR07-02 terminal event, R and FINALIZED atomic identity | D03, D04, D07 | Authoritative state/identity model, commit/recovery proof, receipt binding | OPEN / BLOCKED |
| AUD-ODR07-03 boundary N and sequence namespace | D01, D02, D05; ODR-03/06 | Exact boundary/inventory semantics and independent completeness evidence | OPEN / BLOCKED |
| AUD-ODR07-04 exactly-once/idempotency | D03, D04, D06 | K/candidate equality, retry/conflict/concurrency semantics and tests | OPEN / BLOCKED |
| AUD-ODR07-05 receipt integrity/provenance/durability | D04, D05, D06, D07, D08; ODR-02/04/05 | Receipt schema/profile, independent verifier, provenance and durability evidence | OPEN / BLOCKED |
| AUD-ODR07-06 v0.1/v0.2 compatibility | D01..D08 plus version policy | Explicit compatibility matrix, migration/non-downgrade and historical preservation proof | OPEN / BLOCKED |

No audit finding is closed by this mapping. A decision alone does not close a finding; the specified normative changes and admissible evidence are also required.

## 7. Compatibility and historical preservation gates

Before normative freeze, the owner decision record must require a versioned compatibility plan that answers:
1. Which v0.1 bundles remain valid and under what exact interpretation?
2. How is v0.2 identified and how are v0.1 and v0.2 validators prevented from silently interpreting each other's semantics?
3. What happens when an older receipt lacks newly selected fields?
4. Are historical artifacts preserved byte-for-byte, with any new assessment appended separately?
5. What is the behavior for unsupported versions, ambiguous migration state and missing historical evidence?
6. How are rollback and downgrade prevented from turning an unknown or previously blocked state into PASS?

No migration behavior is authorized by this package. Any compatibility implementation or migration requires separate review and authorization.

## 8. Owner decision capture sheet — intentionally blank

No option has been preselected. Use one record per decision; do not copy recommendations into the selection field.

| Field | Owner entry |
|---|---|
| Decision ID / revision | |
| Selected option (A/B/C) or DEFER / REVISE / REJECT | |
| Exact interpretation / scope | |
| Rationale and accepted trade-offs | |
| Dependencies resolved / intentionally open | |
| Required normative documents and sections | |
| Required proof and acceptance evidence | |
| Compatibility impact accepted | |
| Approver | |
| Approval date | |
| Authoritative ODR register revision | |
| Separate implementation authorization? (YES/NO; scope) | |

A partial response is allowed. Unanswered decisions remain OPEN. Selecting an option for one decision does not imply selection of any dependent decision.

## 9. Safe deferral policy

If one or more decisions are deferred:
- Keep the affected behavior explicitly UNKNOWN/UNRESOLVED.
- Do not infer a default from draft recommendations or current implementation behavior.
- Do not expose PASS where the unresolved choice changes evidence completeness, terminal identity, telemetry classification, receipt integrity or durability.
- Preserve historical M/R and existing artifacts.
- Keep dependent TG requirements conditional/BLOCKED.
- Continue only with source inspection, documentation reconciliation and evidence collection that does not assume the unresolved option.
- Reopen the decision when the named evidence gap is resolved.

## 10. Approval boundary and next gate

This package is ready for owner review as a decision aid only. It does not request blanket approval of all eight decisions.

The next gate is:
1. Owner reviews the decision cards and records selections, deferrals or requested revisions for the individual D01..D08 items.
2. Dependencies and ODR-02/03/04/05/06 cross-decisions are reconciled.
3. The authoritative Owner Decision Register is updated only with explicit owner-approved records.
4. Normative replacement text is prepared as a separate review artifact and checked against all selected decisions.
5. Test specifications TG-01..08 are updated to reflect the selected semantics.
6. Only after normative approval may a separate implementation/test authorization be requested.

No implementation, test execution or qualification follows automatically from the above steps.

## 11. Current disposition

| Item | Status |
|---|---|
| O7-D01..D08 | OPEN / NOT SELECTED |
| ODR-02/03/04/05/06 dependencies | OPEN / NOT CLOSED |
| AUD-ODR07-01..06 | OPEN / BLOCKED |
| Normative replacement | NOT AUTHORIZED |
| Executable ODR-07 tests | NOT ESTABLISHED |
| Test execution | NOT RUN |
| Compatibility/migration implementation | NOT AUTHORIZED |
| HPR-02 | FAIL / BLOCKED |
| Phase A | NOT APPROVED |
| Phase B | NOT AUTHORIZED |
| Runs #2–#5 | UNCHANGED |

**Conclusion:** the eight choices are now presented with their alternatives, consequences, proof burdens, dependencies, safe deferral behavior and audit/test impact. The owner retains every selection. No protocol option is selected by this document, and no implementation or qualification claim is made.
