# ODR-07 Protocol Decision Table v0.1

- Status: **OWNER DECISION WORKSHEET — NON-NORMATIVE / NOT APPROVED**
- Owner decision: **ODR-07 OPEN**
- HPR-02: **FAIL / BLOCKED**
- Parent audit: ODR-07 Cross-Document Protocol Consistency Audit v0.1 (PR #79)
- Purpose: expose each unresolved protocol choice, its alternatives, affected artifacts, and the evidence required before normative freeze.
- No option is preselected. Recommendations elsewhere are not approvals.

## 1. Decision control

This worksheet is a decision-capture aid, not an amendment to the Owner Decision Register or any normative contract. The owner must explicitly select, reject, defer, or request revision for each row. Blank selection means OPEN. A selected option is not effective until the owner records approver, date, rationale, and affected contract revision in the authoritative decision register.

| Field | Owner entry |
|---|---|
| Decision ID / revision | ODR-07 / v0.1 |
| Overall status | OPEN |
| Approver | NOT RECORDED |
| Approval date | NOT RECORDED |
| Normative contract revision | NOT SELECTED |
| Implementation authorization | NOT GRANTED |

## 2. Protocol decision table

| ID | Decision question | Alternatives for owner selection | Existing recommendation / current evidence | Selection |
|---|---|---|---|---|
| O7-D01 | Which post-finalization policy applies? | **A — Strict terminality:** no subsequent record in the run. **B — Dispositive terminality:** evidence is closed; separately stored, non-dispositive telemetry is allowed. **C — Typed trailer:** a narrowly allow-listed non-dispositive trailer is permitted under an explicit format. | ODR Register recommends B. Lifecycle Blueprint currently reads as strict same-run terminality. PR #78 models a separate telemetry stream. | **OPEN — owner selection required** |
| O7-D02 | What is the telemetry boundary if telemetry is permitted? | **A — Separate stream, same run identity:** same run ID, distinct telemetry stream/package ID and sequence domain. **B — Separate package and separate run-linked identity:** telemetry package references the run but is not a member of its evidence stream. **C — No telemetry until a later separately authorized incident artifact.** | Field Traceability proposes telemetry_stream_id / package identity; PR #78 requires separate identity and namespace. Exact same-run linkage and cross-reference rules are not frozen. | **OPEN — owner selection required** |
| O7-D03 | What is the authoritative relationship between terminal event, receipt R and FINALIZED? | **A — Receipt is authoritative:** run_finalized is an envelope/reference to R, not an independently committed terminal fact. **B — Paired records:** terminal event and R are distinct records committed atomically with FINALIZED. **C — Receipt-only terminal record:** no separate dispositive run_finalized event. | Field Traceability proposes an event referencing finalization_receipt_id; Lifecycle Blueprint says event then receipt; PR #78 requires one logical atomic outcome. | **OPEN — owner selection required** |
| O7-D04 | What commit guarantee is required? | **A — Single atomic transaction:** terminal state, accepted R and any required terminal event commit in one transaction. **B — Recoverable transaction protocol:** staged durable writes plus an authoritative commit marker and deterministic recovery, proven to expose no partial success. **C — Other:** owner specifies mechanism and proof. | PR #78 says ordinary sequential writes are insufficient and requires atomic uniqueness/CAS or an equally proven recoverable protocol. No storage mechanism has been selected or qualified. | **OPEN — owner selection required** |
| O7-D05 | How is the closure boundary N defined? | **A — Evidence-stream sequence:** N is the greatest included sequence in the dispositive evidence stream. **B — Explicit record-set boundary:** M commits to an exact inventory of evidence record IDs, with sequence retained only for ordering. **C — Hybrid:** exact record inventory plus terminal sequence N. | PR #78 uses N as the highest included evidence-stream sequence and R outside M. Lifecycle Blueprint uses last_pre_finalization_sequence; Field Traceability uses closed_through_sequence. | **OPEN — owner selection required** |
| O7-D06 | What is the idempotency identity K and retry equality rule? | **A — Stable client-supplied key**, bound to run and candidate. **B — Deterministic server-derived key**, derived from versioned run/M/N inputs. **C — Composite:** stable request identity plus server-verified candidate digest. | PR #78 requires K and same-candidate retries to return the same R; conflicting candidate must be rejected. Exact fields and serialization remain unresolved. | **OPEN — owner selection required** |
| O7-D07 | What does R cryptographically/integrity-wise bind? | **A — Minimal:** run, M digest, N and digest profile. **B — Extended:** A plus M identity, K, terminal commit identity, provenance and canonicalization profile. **C — Other:** owner defines an explicit versioned field set. | PR #78 requires non-circular, domain-separated digest inputs and provenance. Field Traceability currently lists receipt ID, run ID, pre-finalization manifest digest, boundary, final result ref and receipt digest; additional fields are not mapped. | **OPEN — owner selection required** |
| O7-D08 | Which durability and post-finalization incident rules apply? | **A — Same approved ODR-02 tier for M and R. B — Independently declared tier for M and R. C — Other explicit tier mapping.** For incidents: preserve original M/R and append a separate incident record; any reassessment requires a new, separately authorized artifact. | ODR-02 remains OPEN. PR #78 requires M/R durability evidence and preservation of historical receipt/manifest after incidents. | **OPEN — owner selection required** |

## 3. Required invariants independent of the selected options

The following are proposed safety invariants. They still require incorporation into an owner-approved normative contract and test plan.

1. No terminal success may be exposed while evidence completeness, manifest integrity, receipt persistence, or commit outcome is unknown.
2. At most one accepted terminal receipt exists per run under the approved identity model.
3. A retry for the same accepted candidate returns the same receipt; a conflicting candidate cannot replace it.
4. The receipt binds the exact run and exact closed evidence candidate.
5. M and R are non-circular, independently verifiable, and protected under declared durability requirements.
6. No post-finalization record can change, supplement, or reinterpret dispositive evidence or historical classification.
7. If telemetry is allowed, it is isolated by explicit identity/namespace and cannot be used as classification evidence.
8. Missing or unverifiable prerequisites yield BLOCKED; proven contradictions or integrity violations yield FAIL.
9. Historical v0.1 bundles and Runs #2–#5 are not retroactively upgraded or rewritten.

## 4. Required field and rule traceability after owner selection

| Protocol concern | Candidate schema / record mapping | Candidate validator rule mapping | Required test families |
|---|---|---|---|
| Terminal receipt identity and state | Finalization Receipt; Run terminal state; optional terminal event | Exactly-one accepted R; atomic state/receipt consistency | Missing, duplicate, dangling, mismatched receipt |
| Manifest boundary | Manifest identity, digest, profile, evidence stream identity and N | Exact M membership; reject eligible omissions and post-boundary dispositive records | Boundary omission, late record, duplicate/gapped sequence |
| Idempotency and concurrency | K, candidate identity, commit identity | Same-candidate retry returns same R; conflicting candidate rejected | Lost acknowledgement, same-key retry, concurrent same/different candidate, stale worker |
| Receipt integrity/provenance | Receipt digest profile/domain, provenance reference, signer/actor only if approved | Recompute digest; verify provenance and run/M/N binding | Circular digest, wrong run, altered receipt, unavailable provenance |
| Telemetry | Telemetry stream/package ID, type allow-list, sequence namespace | Enforce separation and non-dispositive references | Late/out-of-order telemetry, evidence injection, namespace collision |
| Durability and incident | M/R durability receipts; incident record linked to original closure | Enforce ODR-02 tier; preserve original M/R/classification | Partial write, crash windows, receipt unavailable, later integrity concern |

Candidate names above are not frozen schema fields. The field map must be reconciled with the approved v0.2 contract before schema work begins.

## 5. Decision dependencies and freeze gates

- ODR-04 canonicalization profile must be resolved before digest serialization is frozen.
- ODR-05 scope serialization must be resolved where run/scope identity contributes to K or R.
- ODR-02 durability tier must be resolved before making persistence claims for M or R.
- ODR-03 observation completeness and ODR-06 complete inventory semantics are prerequisites to declaring evidence closure complete.
- ODR-08 decision immutability/effective-decision semantics must be resolved before final classification is frozen.
- ODR-07 choices must be reflected consistently in the Owner Decision Register, Decision Impact Matrix, field traceability, validator-rule traceability, lifecycle state machine, and adversarial test catalogue.
- Exact HLV/MIG/CLAV case-level mappings must be revalidated after the protocol is selected.

## 6. Owner response record

For each O7-D01..O7-D08, record:
- selected alternative or explicit DEFERRED / REJECTED;
- rationale and rejected alternatives;
- exact normative wording;
- affected contract sections, schema records, validator rules and tests;
- compatibility/migration impact;
- approver and approval date.

Until those entries are recorded, all eight decisions remain OPEN. No implementation can infer a selection from this worksheet.

## 7. Safety and non-authorization

This worksheet does not select ODR-07, change ODR-06, change HPR-02 classification, amend v0.1 semantics, authorize schema/validator/runtime/workflow/test implementation, run tests, perform qualification, migrate data, access or mutate filesystems/fixtures, perform cleanup, or alter historical evidence. Existing artifacts and Runs #2–#5 remain untouched.

**Current disposition:** ODR-06 **OPEN**; ODR-07 **OPEN**; HPR-02 **FAIL / BLOCKED**; implementation authorization **NOT GRANTED**.
