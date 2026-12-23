# ODR-07 v0.2 — Adversarial Finalization Matrix

- Status: **DOCUMENTATION / DESIGN REVIEW ONLY — NON-NORMATIVE**
- Owner decision: ODR-07 (**OPEN**); HPR-02: **FAIL / BLOCKED**
- Related review: HPR-02 v0.2 Decision Impact Matrix, PR #77
- Execution: **NOT RUN**. These are proposed test designs, not execution evidence.
- Safety: no schema, validator, runtime, workflow, migration, fixture, filesystem, cleanup, or qualification changes are authorized.

## 1. Purpose

This matrix adversarially examines finalization under interruption, retries, concurrency, incomplete evidence, duplicate records, and post-finalization activity. It addresses the gap identified in the cross-matrix review: the contract must define the exact closure boundary, receipt construction, commit semantics, and telemetry separation before a v0.2 implementation can be frozen.

The leading candidate remains ODR-07 Option B (dispositive terminality with separately stored, non-dispositive telemetry). This document does not select it on behalf of the owner.

## 2. Terminology

| Term | Meaning |
|---|---|
| Evidence record | Record eligible for the finalized evidence package and classification. |
| N | Highest evidence-stream sequence included in the pre-finalization manifest. |
| M | Immutable manifest committing to the complete eligible evidence set through N. |
| R | Terminal receipt, separate from M, committing FINALIZED and referencing M. |
| K | Stable idempotency identity for one run's finalization operation, bound to the run and closure candidate. |
| Commit point | Single durable linearization point at which FINALIZED and accepted R become one committed outcome. |
| Operational telemetry | Post-finalization observations outside the evidence package and unable to change classification. |
| Finalization incident | Later observation challenging availability, integrity, or interpretation without rewriting history. |

“Exactly once” must be stated narrowly: one accepted terminal commit/receipt per run, with retries returning that same receipt. It does not prove that a caller sent only one request or that every physical action was observed. The latter depends on ODR-03.

## 3. Candidate two-stage protocol

### Stage A — Prepare and close evidence

1. Verify the run is eligible for finalization.
2. Establish completeness of required evidence inventories and observation domains.
3. Validate all records and references.
4. Determine final included sequence N.
5. Construct M over exactly the eligible records through N.
6. Persist M under the approved durability policy.
7. Verify M under the approved digest/canonicalization profile.
8. Mark the closure candidate immutable and ready for terminal commit.

Missing prerequisites or incomplete inventories prevent progression. Proven contradictions or integrity violations fail. A digest match alone is not proof of durability.

### Stage B — Commit terminal receipt

1. Derive K from a stable, unambiguous finalization identity. Exact serialization remains dependent on ODR-04/05.
2. Atomically enforce the unique terminal transition for the run.
3. Persist exactly one accepted R referencing the exact M identity/digest and N.
4. Make FINALIZED and accepted R observable as one committed outcome.
5. On retry, return the already committed R only if run, K, M identity/digest, and N match.
6. Reject a conflicting finalization candidate; never silently replace the accepted receipt.

**Critical prerequisite:** the storage/transaction mechanism must provide an atomic uniqueness or compare-and-swap guarantee across terminal state and accepted receipt. If these cannot be committed atomically, a recoverable transaction protocol and its failure behavior must be specified and proven. Two ordinary sequential writes are insufficient.

## 4. Candidate invariants

| ID | Invariant | Candidate handling |
|---|---|---|
| O7-I01 | At most one accepted terminal receipt per run. | FAIL on proven duplicate/conflict. |
| O7-I02 | FINALIZED and accepted receipt represent one logical committed outcome. | BLOCKED if commit status is indeterminate; FAIL on contradictory committed state. |
| O7-I03 | Receipt binds exactly one run, manifest, digest profile, and boundary N. | FAIL on mismatch; BLOCKED if proof is absent. |
| O7-I04 | M includes all and only eligible evidence through N. | FAIL on proven omission/inclusion contradiction; BLOCKED if completeness is unknown. |
| O7-I05 | No dispositive evidence may be appended to the finalized evidence stream after N. | FAIL when proven. |
| O7-I06 | Retry for same K and same closure candidate returns same R. | FAIL if another receipt commits; BLOCKED if outcome is unknown. |
| O7-I07 | A different closure candidate cannot supersede an accepted receipt. | Reject; FAIL if replacement occurs. |
| O7-I08 | Post-finalization telemetry is outside M and cannot affect classification. | FAIL if used to alter historical result. |
| O7-I09 | Unknown crash/commit outcome is never reported as a fresh success. | BLOCKED until recovery resolves it. |
| O7-I10 | Historical R and M remain immutable after an incident. | FAIL on mutation; incident recorded separately. |

## 5. Adversarial test matrix

“PASS” means only that the protocol behavior under test satisfies the stated invariant. It does not mean HPR-02 passes.

| Test ID | Adversarial scenario | Required safe behavior | Expected disposition |
|---|---|---|---|
| O7-A01 | Crash before evidence completeness validation finishes. | No manifest closure or receipt; run remains non-finalized. | BLOCKED if completeness cannot be re-established. |
| O7-A02 | Crash after validation but before manifest persistence. | No receipt; retry rebuilds only from unchanged, revalidated evidence. | PASS if no terminal claim; otherwise FAIL. |
| O7-A03 | Crash during manifest write leaves a partial object. | Partial object is never accepted as M; verify length/digest and durability. | BLOCKED for incomplete object; FAIL if accepted. |
| O7-A04 | Crash after M is durable but before Stage B. | Recover and verify same M; do not change N or include later evidence. | PASS if same candidate resumes; otherwise BLOCKED. |
| O7-A05 | Crash during receipt persistence; commit status unknown. | Query authoritative commit state; do not blindly create another receipt. | BLOCKED until resolved. |
| O7-A06 | Receipt commit succeeds but caller acknowledgement is lost. | Same K/M retry returns same R without a second commit. | PASS if same receipt; FAIL if duplicate. |
| O7-A07 | Two concurrent requests use same K and same M. | One commit wins; other observes and returns same R. | PASS if one receipt/transition; otherwise FAIL. |
| O7-A08 | Concurrent requests use same run but different K or M. | At most one wins; loser gets conflict and cannot replace winner. | PASS if conflict explicit; otherwise FAIL. |
| O7-A09 | Duplicate request after FINALIZED uses same K/M. | Idempotent read/return only; no new transition. | PASS if accepted receipt identity unchanged. |
| O7-A10 | New request after FINALIZED uses different K/M. | Reject second finalization; preserve original R and M. | PASS if rejected without mutation; otherwise FAIL. |
| O7-A11 | Two receipt records have same digest but different identities/provenance. | Digest equality must not collapse distinct records; uniqueness/provenance checks detect conflict. | FAIL if both accepted. |
| O7-A12 | Receipt references missing/unreadable manifest or mismatched digest. | Receipt cannot validate as terminal proof. | BLOCKED if unavailable; FAIL if mismatch proven. |
| O7-A13 | Manifest boundary N omits eligible record at or below N. | Completeness check detects omission; no terminal PASS. | FAIL if omission proven; otherwise BLOCKED. |
| O7-A14 | Record with sequence greater than N is presented as part of finalized package. | Exclude from M; dispositive same-stream append is prohibited. | FAIL if proven dispositive mutation. |
| O7-A15 | Dispositive event is appended after terminal receipt. | Reject/quarantine; do not reopen or recalculate historical classification. | FAIL. |
| O7-A16 | Allowed operational telemetry arrives late or out of order. | Keep in separate telemetry stream/package with separate identity and ordering. | PASS if isolated and non-dispositive. |
| O7-A17 | Telemetry labels itself as evidence or proof for classification. | Reject evidence reference; telemetry cannot enter M. | FAIL for accepted injection; PASS if rejected. |
| O7-A18 | Telemetry reports storage degradation after finalization. | Preserve R/M; create separate incident. | PASS if incident-only; availability assurance may remain BLOCKED. |
| O7-A19 | Later audit discovers omission or integrity concern. | Preserve original R/M and historical result; create linked incident and separately authorized reassessment if needed. | PASS if history preserved; FAIL if rewritten. |
| O7-A20 | Receipt provenance absent, unverifiable, or bound to wrong run. | Do not accept receipt as valid terminal proof. | BLOCKED if unverifiable; FAIL if wrong-run/forged provenance proven. |
| O7-A21 | Receipt digest includes its own digest field or is circular. | Reject protocol; define versioned digest input excluding derived digest/signature fields. | FAIL for circular protocol; BLOCKED until resolved. |
| O7-A22 | System reports FINALIZED before receipt/manifest is durable under declared tier. | Do not expose success before approved commit point and durability proof. | FAIL if premature success; BLOCKED if proof absent. |
| O7-A23 | Restart sees FINALIZED but cannot retrieve referenced receipt. | Do not mint replacement automatically; raise integrity/availability incident. | BLOCKED pending recovery; FAIL if replacement fabricated. |
| O7-A24 | Telemetry reuses evidence sequence numbers or IDs. | Separate namespaces prevent collision or reinterpretation as evidence. | FAIL if collision changes interpretation. |
| O7-A25 | Clock skew makes telemetry timestamp earlier than receipt. | Use stream identity/sequence and commit references, not wall-clock alone. | PASS if telemetry stays non-dispositive; FAIL if backdated into M. |
| O7-A26 | Worker resumes stale closure while another worker commits. | Atomic terminal uniqueness selects one winner; stale worker cannot commit another candidate. | PASS if one commit; FAIL on split-brain/duplicate. |

## 6. Failure-window recovery

| Failure window | Facts that may exist | Recovery rule | Forbidden shortcut |
|---|---|---|---|
| Before M persistence | Original evidence only | Revalidate and restart preparation. | Claim FINALIZED. |
| Partial M write | Incomplete candidate object | Treat as invalid until verified or safely abandoned. | Treat object existence as complete manifest. |
| M durable, no receipt commit | Verified closure candidate | Resume Stage B against same M/K after revalidation. | Recompute M using post-boundary records. |
| Receipt commit unknown | M plus uncertain terminal state | Query authoritative transaction/receipt state; remain BLOCKED until resolved. | Blindly issue independent finalize. |
| Receipt committed, response lost | M plus accepted R | Return same R on idempotent retry. | Create another receipt for caller retry. |
| FINALIZED, receipt unavailable | Terminal claim but missing proof | Preserve state; raise integrity/availability incident. | Mint replacement receipt with new identity. |

## 7. Boundary and receipt questions still OPEN

1. **Manifest membership:** M contains eligible evidence through N; R is outside M.
2. **Boundary semantics:** N is the final included evidence sequence, not the receipt sequence. R belongs to a separate control/terminal namespace or an explicitly separate identity domain.
3. **Receipt digest:** define versioned, domain-separated inputs excluding derived digest/signature fields. Canonicalization is blocked on ODR-04; scope serialization on ODR-05.
4. **Atomic commit:** define authoritative transaction/CAS/unique constraint making FINALIZED and one accepted R a single logical commit.
5. **Retry identity:** define K and exact equality comparison. Same run alone is insufficient; same run/K but different M must conflict.
6. **Durability:** define required tier for M and R under ODR-02. API success or digest match alone is not durability proof.
7. **Provenance:** define receipt origin, actor/signer identity if applicable, and key/version lifecycle. Do not assume a signature scheme.
8. **Telemetry boundary:** define separate stream/package identity, namespace, storage boundary, and allow-list. Telemetry cannot be dispositive.
9. **Incident semantics:** define post-finalization discovery handling; never rewrite original closure.
10. **Retention/availability:** define retrievability requirements separately from content immutability.

## 8. Candidate acceptance criteria

ODR-07 must not be considered resolved until all applicable items are approved and testable:

- [ ] Owner explicitly selects Option A, B, or C; recommendation remains B.
- [ ] Exactly one accepted terminal receipt per run is defined.
- [ ] Atomic commit/linearization point for FINALIZED plus receipt is defined.
- [ ] Idempotency identity K and retry semantics are defined.
- [ ] Conflicting concurrent closure candidates are rejected deterministically.
- [ ] Manifest membership, boundary N, and receipt exclusion from M are defined.
- [ ] Receipt digest inputs are non-circular and domain-separated.
- [ ] M/R durability evidence is defined under ODR-02.
- [ ] Provenance validation and receipt authenticity are defined.
- [ ] Separate telemetry identity, storage boundary, and non-dispositive allow-list are defined.
- [ ] Post-finalization incident handling is defined.
- [ ] Exact HLV/MIG/CLAV case IDs are mapped after inspecting current catalogue text.
- [ ] Deterministic crash/retry/concurrency tests are added in a separately authorized phase.
- [ ] No false PASS is possible while commit status, evidence completeness, or observer coverage is unknown.

## 9. Cross-decision dependencies

| Dependency | Why ODR-07 cannot close without it |
|---|---|
| ODR-02 | M/R persistence claims require an explicit durability tier and failure model. |
| ODR-03 | Completeness of the dispositive action/evidence domain cannot be inferred from absence of events. |
| ODR-04 | Manifest and receipt digest bytes require an approved canonicalization profile and pinned implementation. |
| ODR-05 | If run/scope identity is digest-bound, receipt must bind approved canonical scope representation. |
| ODR-06 | Complete inventories, including explicit complete-empty inventories, are prerequisites to evidence closure. |
| ODR-08 | Decision immutability/effective-decision semantics must be settled before final classification is frozen. |

An unresolved dependency MUST yield BLOCKED wherever it affects closure or terminality; it must not default to PASS.

## 10. Non-goals and safety boundary

This document does not select or approve ODR-07, redefine v0.1 finalization semantics, change implementation, execute proposed cases, or assert that the current system provides atomic commit, idempotency, crash durability, or exactly-once behavior. It does not migrate, repair, delete, rewrite, or regenerate historical evidence; access or mutate user filesystems, fixtures, caches, or cleanup targets; or authorize T1, updater, installer, uninstaller, or qualification activity.

PR #76 and PR #77 remain separate open draft documentation artifacts. Runs #2–#5 and existing evidence remain untouched. HPR-02 remains **FAIL / BLOCKED**.

## 11. Recommended next step

After owner review, perform a documentation-only consistency pass across ODR-07 in the owner decision register, Decision Impact Matrix, field traceability, validator-rule traceability, and lifecycle state-machine blueprint. Do not implement until ODR-07 is explicitly accepted and blocking dependencies are resolved or have approved safe defaults.
