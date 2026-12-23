# ODR-07 Cross-Document Protocol Consistency Audit v0.1

- Status: **DOCUMENTATION-ONLY AUDIT — NON-NORMATIVE**
- Owner decision ODR-07: **OPEN**
- HPR-02: **FAIL / BLOCKED**
- Audit scope: owner decision register, Decision Impact Matrix, decision-to-schema field traceability, validator-rule traceability, lifecycle state-machine blueprint, and ODR-07 adversarial finalization matrix.
- Execution: **NOT RUN**. No test or qualification evidence is created by this audit.
- Safety: no schema, validator, runtime, workflow, test, migration, fixture, filesystem, cleanup, or historical-evidence changes.

## 1. Executive result

The six artifacts agree on the high-level design direction: a pre-finalization evidence manifest is closed, a separately verifiable terminal receipt refers to that manifest, dispositive evidence must not alter the closed result, and any permitted telemetry must be non-dispositive.

They are **not yet protocol-consistent enough for normative freeze**. The material conflict is between the lifecycle blueprint's blanket prohibition on any same-run event after FINALIZED and ODR-07 Option B's allowance for separately stored post-finalization operational telemetry. In addition, the receipt/event relationship, boundary naming and sequence namespace, atomic exactly-once commit, and receipt integrity/provenance fields are not consistently specified across the artifacts.

This audit does not resolve those questions on the owner's behalf. ODR-07 remains OPEN; Option B remains a recommendation only.

## 2. Artifacts inspected

| Artifact | Source / review surface | Audit use |
|---|---|---|
| Owner Decision Register | PR #76, `docs/qualification/hpr02-owner-decision-register-v0.1.md` | ODR-07 options, recommendation and acceptance criteria |
| Decision Impact Matrix | PR #77, `docs/qualification/hpr02-v02-decision-impact-matrix-0.1.md` | Existing gaps, state-machine and test crosswalk |
| Decision-to-Schema Field Traceability | PR #77, `docs/qualification/hpr02-v02-decision-to-schema-field-traceability-0.1.md` | Candidate receipt/event/telemetry fields |
| Validator Rule Traceability | PR #77, `docs/qualification/hpr02-v02-validator-rule-traceability-0.1.md` | Candidate V2 terminality rules and current v0.1 limitations |
| Lifecycle State-Machine Blueprint | PR #72, `docs/qualification/hpr02-cleanup-lifecycle-state-machine-blueprint-v0.1.md` | Run-level FINALIZED behavior and two-stage closure |
| Adversarial Finalization Matrix | PR #78, `docs/qualification/odr07-adversarial-finalization-matrix-0.2.md` | Candidate M/N/R/K protocol, invariants and 26 adversarial scenarios |

The source PRs remain draft documentation artifacts. This audit is not a review approval or merge authorization.

## 3. Findings

### AUD-ODR07-01 — Telemetry allowance conflicts with blanket post-FINALIZED event prohibition

**Severity: BLOCKING — normative state-machine conflict.**

- Owner Decision Register ODR-07 Option B allows separately stored operational telemetry outside the finalized evidence package; its recommendation is Option B.
- Decision Impact Matrix ODR-07 describes FINALIZED as terminal for dispositive evidence and calls for out-of-band telemetry with a separate identity/package.
- Field Traceability proposes a separate `telemetry_stream_id` / package identity and says telemetry cannot alter or supplement finalized evidence.
- Lifecycle Blueprint §6 says: “No event after FINALIZED is permitted”; any later event “in the same run is FAIL.”
- Adversarial Matrix O7-I08/O7-A16..A18 allows a separate telemetry stream, including late/out-of-order telemetry, provided it is isolated and non-dispositive.

**Why it matters:** these rules produce different validator outcomes for an otherwise permitted telemetry observation. A separate telemetry stream may still be associated with the same run, so “same run” is not a sufficiently precise boundary for the blanket prohibition.

**Required owner-level resolution:** choose ODR-07 A/B/C. If B is selected, revise the state-machine rule so terminality prohibits additions or mutations in the *dispositive evidence domain*, while a separately identified telemetry domain may receive only an allow-listed, non-dispositive record set. Specify whether telemetry shares the run ID but uses a distinct stream/package ID, and prohibit cross-domain references that could make it classification evidence. If A is selected, remove the telemetry allowance consistently from the other artifacts. Do not silently treat B as accepted.

### AUD-ODR07-02 — Terminal event, receipt and terminal state do not yet have one explicit atomic identity model

**Severity: BLOCKING — commit semantics incomplete.**

- Field Traceability proposes a `run_finalized` event carrying `finalization_receipt_id`, plus a separate Finalization Receipt record.
- Lifecycle Blueprint §7 says Stage B emits the single terminal event referencing the Stage A manifest, then persists a separately verifiable receipt.
- Decision Impact Matrix proposes exactly one terminal receipt and no dispositive event after it.
- Adversarial Matrix defines R as the terminal receipt, requires FINALIZED and accepted R to be one logical committed outcome, and identifies an atomic uniqueness/CAS prerequisite across terminal state and receipt.

**Gap:** the documents do not say whether the terminal event is (a) the receipt's event-envelope representation, (b) a distinct record committed atomically with R, or (c) an event emitted before/after R. The blueprint's sequential wording could be read as permitting an observable intermediate state that the adversarial protocol expressly forbids.

**Required resolution:** define one authoritative commit point and the complete atomic outcome. Specify the relationship and identity links among run state FINALIZED, terminal event, R, and M. No observer may see a successful FINALIZED state without its accepted receipt and required manifest proof. If the storage layer cannot provide a single atomic transaction, specify a recoverable protocol with an equally strong externally observable commit rule and crash-state table; do not assume two sequential writes are atomic.

### AUD-ODR07-03 — Closure boundary terminology and sequence namespace are underspecified

**Severity: HIGH — deterministic membership ambiguity.**

- Lifecycle Blueprint uses `last_pre_finalization_sequence`.
- Field Traceability uses `closed_through_sequence`.
- Adversarial Matrix defines N as the highest evidence-stream sequence included in M, and states that R is outside M.
- The artifacts do not consistently identify the stream whose sequence is being bounded, nor define whether non-dispositive records can consume evidence-stream sequence numbers.

**Required resolution:** choose one normative name and define N as the final included sequence in a named dispositive evidence stream. State that M contains exactly the eligible records in that stream through N, and that R is in a separate terminal/control identity domain, not a member of M. If telemetry has its own stream, it must have its own sequence/ordering domain; wall-clock timestamps must not move telemetry into or out of M. Define treatment of gaps, duplicate sequence numbers, and late-arriving evidence records at or below N.

### AUD-ODR07-04 — Exactly-once/idempotency requirements are not traced into candidate schema and validator fields

**Severity: HIGH — implementation traceability gap.**

- Adversarial Matrix defines K as a stable idempotency identity and requires same-K/same-candidate retries to return the same R; a conflicting candidate must be rejected.
- It also requires at most one accepted terminal receipt per run and explicitly warns that a sequential write pair is insufficient.
- Field Traceability's candidate Finalization Receipt fields do not include a clearly identified idempotency key, transaction/commit identity, or explicit uniqueness constraint.
- The Decision Impact Matrix and Validator Rule Traceability call for exactly-one terminal receipt, but a rule-family label alone does not define how a retry is recognized or how concurrent conflicting candidates are distinguished.

**Required resolution:** after owner approval, map the retry identity and commit uniqueness semantics to explicit normative fields/constraints or to a documented storage-level invariant. Define equality inputs for a retry (run identity, K, M identity/digest, N, digest profile and any required provenance). Specify same-candidate retry, conflicting retry, concurrent same-candidate requests, concurrent different candidates, lost acknowledgement, and indeterminate commit recovery. Do not claim exactly-once physical request execution; the claim is one accepted terminal commit/receipt per run.

### AUD-ODR07-05 — Receipt integrity, provenance and durability are not fully field-traced

**Severity: HIGH — receipt-verification gap.**

- Field Traceability proposes `receipt_digest`, `pre_finalization_manifest_digest`, and `closed_through_sequence`.
- Lifecycle Blueprint requires a separately verifiable receipt and says its retention/durability guarantee must match the achieved qualification tier.
- Adversarial Matrix identifies unresolved digest domain separation/non-circularity, provenance, and ODR-02 durability dependencies.

**Required resolution:** define receipt digest input with domain separation and explicit exclusion of derived digest/signature fields; bind the receipt to the exact run, M identity/digest, N, digest/canonicalization profile and terminal commit identity. Define authenticity/provenance evidence without assuming an unapproved signature scheme. Map M and R to the ODR-02 durability tier and failure model. Missing or unavailable proof must be BLOCKED; a proven digest, identity or provenance contradiction must be FAIL.

### AUD-ODR07-06 — Existing v0.1 behavior must remain distinct from proposed v0.2 terminality

**Severity: HIGH — compatibility guard.**

Decision Impact Matrix and Validator Rule Traceability correctly describe current v0.1 behavior as checking for at least one `run_finalized` event, without enforcing exactly one receipt, a closed sequence boundary, or post-finalization telemetry separation. The Lifecycle Blueprint and ODR-07 matrices describe proposed v0.2 semantics.

**Required resolution:** keep the v0.1 behavior and historical classifications unchanged. Apply the new terminal receipt, exact-one, boundary, atomicity and telemetry rules only under an explicitly versioned and owner-approved v0.2 contract. A v0.1 bundle must not be retroactively represented as having proven v0.2 receipt or atomic-commit properties.

## 4. Cross-document alignment matrix

| Topic | Owner register | DIM / field / validator traceability | Lifecycle blueprint | Adversarial matrix | Result |
|---|---|---|---|---|---|
| Option B telemetry | Recommended, OPEN | Separate telemetry identity proposed | Blanket same-run event prohibition | Separate non-dispositive stream allowed | **CONFLICT** |
| Manifest and receipt separation | Receipt binds pre-finalization manifest | Separate receipt candidate | Stage A manifest; Stage B event and receipt | R outside M | **PARTIAL ALIGNMENT** |
| Receipt/event relationship | Not fully defined | Event references receipt ID | Event then receipt wording | R is accepted terminal commit | **OPEN GAP** |
| Exactly-one receipt | Implied by acceptance criteria | Proposed validator gate | Exactly one terminal event and receipt | At most one accepted R | **ALIGNED IN INTENT; COMMIT GAP** |
| Retry/concurrency | Not specified in register | Not fully field-mapped | Not fully specified | K, same-R retry, conflict and CAS | **TRACEABILITY GAP** |
| Boundary N | Receipt binds closure boundary | `closed_through_sequence` | `last_pre_finalization_sequence` | N = highest evidence sequence | **TERMINOLOGY GAP** |
| Receipt digest/provenance | Not detailed | Digest field proposed | Verifiable receipt | Non-circular/domain-separated digest and provenance remain OPEN | **INCOMPLETE** |
| v0.1 compatibility | Historical semantics protected | Existing v0.1 gap recorded | Versioned update required | No retroactive rewrite | **ALIGNED** |

## 5. Proposed normative protocol skeleton — NOT APPROVED

This skeleton is a consolidation aid only. It does not select ODR-07 or authorize implementation.

1. **Freeze evidence domain:** establish completeness of all required inventories and observation domains before closure.
2. **Select boundary N:** identify the dispositive evidence stream and its final included sequence.
3. **Build M:** M commits to exactly the eligible dispositive evidence records through N; verify its canonical bytes, digest and required ODR-02 durability evidence.
4. **Prepare terminal candidate:** bind run identity, M identity/digest, N, approved digest profile, provenance and stable idempotency identity K.
5. **Commit once:** atomically enforce one accepted terminal receipt R and FINALIZED state (and the defined terminal-event representation) as one logical committed outcome.
6. **Retry safely:** identical retry returns the same accepted R; a different candidate conflicts; an unknown commit outcome remains BLOCKED until authoritative recovery.
7. **Keep telemetry separate:** only if owner selects an option allowing telemetry, accept allow-listed observations in a distinct non-dispositive stream/package that cannot be referenced by the classification or alter M/R.
8. **Preserve history:** post-finalization incidents append separate incident/telemetry records; they do not rewrite M, R, N or historical classification. Any reassessment is a separately authorized artifact.

## 6. Closure checklist

- [ ] Owner explicitly selects ODR-07 A, B or C; recommendation is not approval.
- [ ] The same-run telemetry conflict is resolved in the lifecycle state machine and all crosswalks.
- [ ] Terminal event, receipt R and FINALIZED state have one explicit atomic identity/commit model.
- [ ] One canonical name and stream scope for N are defined.
- [ ] M membership and R exclusion from M are normative and deterministic.
- [ ] K, uniqueness constraints, retry equality and concurrent conflict behavior are field-/storage-traced.
- [ ] Receipt digest inputs are non-circular and domain-separated.
- [ ] Receipt provenance/authenticity and ODR-02 durability requirements are explicit.
- [ ] v0.1 behavior and Runs #2–#5 remain unchanged; v0.2 semantics are version-gated.
- [ ] HLV/MIG/CLAV exact case-level mappings and expected outcomes are revalidated after protocol decisions.
- [ ] Deterministic synthetic crash/retry/concurrency tests are separately designed and later separately authorized for execution.

## 7. Recommended next step

After owner review, prepare a **documentation-only ODR-07 Protocol Decision Table v0.1** that records each unresolved choice, selected option, exact normative wording, affected documents/fields/rules/tests, and explicit owner approval state. Do not update authoritative source documents until the owner has selected the relevant options. Do not begin schema, validator, runtime, workflow, or test implementation.

## 8. Non-authorization and safety

This audit does not approve ODR-07, change ODR-06, change HPR-02 classification, amend v0.1 semantics, authorize implementation, run tests, perform qualification, migrate data, access or mutate filesystems/fixtures, perform cleanup, or alter historical evidence. Existing PRs and Runs #2–#5 remain untouched. All proposed adversarial cases remain **NOT RUN**.

**Current disposition:** ODR-06 **OPEN**; ODR-07 **OPEN**; HPR-02 **FAIL / BLOCKED**.
