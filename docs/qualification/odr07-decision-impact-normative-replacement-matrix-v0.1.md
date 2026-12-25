# ODR-07 Decision Impact & Normative Replacement Matrix v0.1

- Status: **DOCUMENTATION-ONLY DECISION SUPPORT — NON-NORMATIVE / NOT APPROVED**
- Owner decision: **ODR-07 OPEN**
- Decisions: **O7-D01..O7-D08 all OPEN; no option selected**
- HPR-02: **FAIL / BLOCKED**
- Parent: ODR-07 Protocol Decision Table v0.1 (PR #80)
- Scope: decision alternatives, normative replacement candidates, affected documents/fields/rules/tests, dependencies, compatibility, and owner approval capture.
- Safety: no source document is amended; no schema, validator, runtime, workflow, test, migration, filesystem, fixture, cleanup, or qualification action is authorized or performed.

## 1. Decision-control rules

1. This matrix is a downstream impact analysis of PR #80, not an amendment to the authoritative Owner Decision Register (PR #76), the normative contract draft (PR #75), or the lifecycle blueprint (PR #72).
2. Every A/B/C alternative is preserved. Recommendations are not selections. Blank owner selection means OPEN.
3. A choice recorded here is not effective until the owner records the selected option, rationale, approver, date, and affected contract revision in the authoritative decision register.
4. No source wording is to be deleted or replaced until the relevant owner decision is accepted and the replacement wording is reviewed.
5. Where an option is deferred, the normative contract must define a safe behavior that cannot produce PASS while the unresolved behavior is material.
6. All proposed V2 rule identifiers below are design traceability labels, not implemented validator diagnostics.
7. HLV/MIG/CLAV references below are family-level candidate mappings inherited from the existing review. They are not represented as case-level verified or executed unless explicitly revalidated against the current catalogue and execution artifacts.

## 2. Source-document inventory and change-control boundary

| Source | Relevant location / concern | Current status | Treatment in this matrix |
|---|---|---|---|
| PR #72 — Lifecycle State-Machine Blueprint v0.1 | §§4, 6–8; candidate `run_finalized`, `last_pre_finalization_sequence`; blanket same-run post-FINALIZED prohibition; Stage B event-then-receipt wording | OPEN / DRAFT | Candidate replacement target only after D01–D04 and D05 decisions. |
| PR #75 — Normative Evidence Contract Draft 0.1 | §§8–9, 11, 13; two-stage closure, terminal receipt, telemetry exclusion, digest dependencies | OPEN / DRAFT | Candidate normative consolidation target after owner decisions and dependencies. |
| PR #76 — Owner Decision Register v0.1 | ODR-02..ODR-07; authoritative decision records and approval fields | OPEN / DRAFT | Must receive the final owner selections and approval metadata; do not update from recommendations. |
| PR #77 — Decision Impact Matrix | ODR-07 row; existing V2-TERM-01..03 and candidate HLV/MIG/CLAV family mapping | OPEN / DRAFT | Update only after options are selected; retain v0.1/v0.2 distinction. |
| PR #77 — Decision-to-Schema Field Traceability | Finalization Receipt, `closed_through_sequence`, telemetry stream/package candidates | OPEN / DRAFT | Candidate field-map replacement target; exact schema names remain unfrozen. |
| PR #77 — Validator Rule Traceability | ODR-07 / V2-TERM-01..03 | OPEN / DRAFT | Expand terminality, receipt, boundary, retry, telemetry and durability rule traceability after decisions. |
| PR #78 — Adversarial Finalization Matrix v0.2 | §§2–9; M/N/R/K, O7-I01..I10, O7-A01..A26 | OPEN / DRAFT | Preserve scenarios; revise expected outcomes only where selected options require it. |
| PR #79 — Cross-Document Consistency Audit v0.1 | AUD-ODR07-01..06; especially telemetry conflict, event/receipt atomicity, N, K, receipt integrity | OPEN / DRAFT | Findings remain valid until each linked conflict is closed with evidence. |
| PR #80 — Protocol Decision Table v0.1 | O7-D01..D08, invariants and traceability rows | OPEN / DRAFT | Decision alternatives are the controlling choice set for this matrix. |

The PR numbers and status above are the GitHub review surfaces inspected for this work. The documents remain separate drafts; this matrix does not imply they have been merged or made normative.

## 3. Decision-by-decision impact and replacement matrix

### O7-D01 — Top-level post-finalization policy

**Question:** Which post-finalization policy applies?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Strict terminality:** no subsequent record in the run. | The run's record stream is closed in full after finalization. Any subsequent same-run record is rejected and classified under the approved failure rule. | Retain a strict prohibition in PR #72; remove/disable any allowance for same-run post-finalization telemetry in PR #75, #77, #78 and #79. |
| B | **Dispositive terminality:** evidence is closed; separately stored, non-dispositive telemetry is allowed. | The dispositive evidence domain is permanently closed. Telemetry may exist only outside the finalized evidence package and cannot affect M, R, N or classification. | Replace PR #72's blanket same-run prohibition with a domain-specific prohibition; align PR #75, #77, #78 and #79 to the exact telemetry separation model selected in D02. |
| C | **Typed trailer:** a narrowly allow-listed non-dispositive trailer is permitted under an explicit format. | A post-finalization trailer is allowed only under a closed, versioned type/schema allow-list and explicit ordering, identity and exclusion rules. | Define trailer envelope, type allow-list, sequence/namespace and validation semantics consistently in PR #72, #75, #77 and #78. Do not treat it as unrestricted telemetry. |

**Current evidence / conflict:** PR #72 §6 says no event after FINALIZED is permitted and a later same-run event is FAIL. PR #75 §8 allows explicitly classified non-dispositive telemetry excluded from inventory/result. PR #78 O7-I08 and O7-A16..A18 model isolated telemetry. PR #79 AUD-ODR07-01 identifies the conflict. PR #80 lists A/B/C; the Owner Decision Register recommends B, but it remains OPEN.

**Affected normative locations:** PR #72 §6 and §8; PR #75 §8 and §13; PR #76 ODR-07; PR #77 ODR-07 row and V2-TERM rules; PR #78 §§4–5, 7–10; PR #79 AUD-ODR07-01 and proposed protocol skeleton; PR #80 O7-D01 and invariant 6–7.

**Candidate field/record impact:** run state; terminal receipt; evidence stream identity; telemetry/trailer stream or package identity; record type; sequence namespace; dispositive/non-dispositive classification; manifest membership. Exact field names remain OPEN.

**Candidate validator impact:** V2-TERM-01 exactly-one terminal receipt; V2-TERM-02 no dispositive records after closure; V2-TERM-03 conditional non-dispositive telemetry handling. Add a decision-dependent terminal-domain rule so option A, B or C cannot be silently conflated.

**Candidate test impact:** HLV-17..21 (especially HLV-18/19); CLAV-14..18 and CLAV-25; MIG-14/15; PR #78 O7-A14..A18 and A24..A25. These are family-level candidates, not case-level verified or executed here.

**Dependencies:** D02 is inseparable from B/C; D03 and D04 define the terminal boundary; D05 defines M membership; ODR-03 observer completeness affects whether absence of later dispositive evidence can be established.

**Compatibility:** applies only to an owner-approved v0.2 contract. Do not retroactively reinterpret v0.1 bundles or Runs #2–#5.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

### O7-D02 — Telemetry boundary

**Question:** If telemetry is permitted, where does it live and how is it identified?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Separate stream, same run identity:** same run ID, distinct telemetry stream/package ID and sequence domain. | Telemetry is run-associated but never a member of the dispositive evidence stream or M. Cross-domain references must not promote telemetry into evidence. | Define separate stream/package ID, independent sequence namespace, allow-list, storage/access boundary and forbidden evidence references in PR #72, #75, #77 and #78. |
| B | **Separate package and separate run-linked identity:** telemetry package references the run but is not a member of its evidence stream. | Telemetry is outside the run evidence stream itself; linkage is a one-way run reference, not shared membership. | Define a distinct package identity and run-link provenance; prohibit the package from satisfying evidence references or altering classification. |
| C | **No telemetry until a later separately authorized incident artifact.** | No post-finalization telemetry is accepted under the run protocol. Later observations require a separate incident artifact and explicit authorization. | Keep run terminality strict; define a separate incident artifact process and prohibit implicit same-run telemetry. |

**Current evidence / conflict:** PR #77 field traceability proposes `telemetry_stream_id` / package identity; PR #78 §§2, 4, 5 and 7 requires a separate identity/namespace; PR #79 AUD-ODR07-01 says “same run” is too imprecise when a separate stream is allowed. PR #80 leaves same-run linkage unresolved.

**Affected normative locations:** PR #72 §§6–8; PR #75 §§8, 10–11; PR #77 field traceability and V2-TERM-03; PR #78 §§2, 4, 5, 7; PR #79 AUD-ODR07-01/03/05; PR #80 O7-D02.

**Candidate field/record impact:** run ID linkage; telemetry stream/package ID; record type; sequence domain; storage namespace; provenance; allow-list; cross-reference constraints; incident record identity.

**Candidate validator impact:** V2-TERM-03 must validate the selected boundary, not merely a boolean “telemetry allowed”. Candidate additional checks: distinct namespace/sequence validation; forbidden cross-domain evidence references; telemetry type allow-list; no classification contribution.

**Candidate test impact:** PR #78 O7-A16 (late/out-of-order telemetry), A17 (evidence injection), A18 (storage degradation incident), A24 (namespace collision), A25 (clock skew); HLV-18/20/21; CLAV-16..18; MIG-14/15. Revalidate exact catalogue text before CASE-VERIFIED status.

**Dependencies:** D01; D05; ODR-03 observation-domain completeness; ODR-02 where telemetry storage claims are made.

**Compatibility:** no change to v0.1 parsing or historical event interpretation.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

### O7-D03 — Authoritative relationship among terminal event, receipt R and FINALIZED

**Question:** What is the authoritative terminal record model?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Receipt is authoritative:** `run_finalized` is an envelope/reference to R, not an independently committed terminal fact. | R is the authoritative terminal proof. Any event representation is subordinate and cannot independently establish FINALIZED. | Rewrite PR #72 §7 so the event cannot precede or independently assert success; define event-to-R identity/reference and authoritative read semantics. |
| B | **Paired records:** terminal event and R are distinct records committed atomically with FINALIZED. | Event and R are both required and must be one atomic logical outcome; neither may be observably committed alone. | Specify the paired-record atomic commit and identity relationship in PR #72, #75, #77 and #78. |
| C | **Receipt-only terminal record:** no separate dispositive `run_finalized` event. | R alone establishes terminality; no independent terminal event exists in the dispositive stream. | Remove the required terminal event from the v0.2 model and update schema/validator/traceability consistently; do not alter v0.1 semantics. |

**Current evidence / conflict:** PR #72 §7 says Stage B emits a terminal event then persists a separate receipt. PR #77 field traceability proposes `run_finalized` with `finalization_receipt_id`. PR #78 defines R as terminal receipt and requires FINALIZED + accepted R to be one logical committed outcome. PR #79 AUD-ODR07-02 identifies the missing atomic identity model.

**Affected normative locations:** PR #72 §§4, 6–8; PR #75 §§3, 8–9; PR #77 ODR-07 field and validator traceability; PR #78 §§2–4, 6–7; PR #79 AUD-ODR07-02/03/05; PR #80 O7-D03.

**Candidate field/record impact:** `finalization_id`; receipt ID; run ID; manifest ID/digest; terminal event ID if retained; terminal state; commit identity; event-to-receipt reference; receipt provenance. Field names are candidates only.

**Candidate validator impact:** V2-TERM-01 exactly-one accepted R; V2-TERM-02 terminal evidence closure; a new proposed V2-TERM-04 must validate the selected event/R/state identity model and reject observable partial terminal success. This new rule ID is a design proposal only.

**Candidate test impact:** PR #78 O7-A05..A12, A22..A23, A26; HLV-17..21; CLAV-14..18; MIG-14/15. Include crash windows, missing/duplicate R, event without R, R without required event (only under A/B), state without accepted R, and lost acknowledgement.

**Dependencies:** D04 atomicity/recovery; D05 manifest boundary; D06 retry identity; D07 receipt binding; ODR-02 durability.

**Compatibility:** new relationship applies only to v0.2. A v0.1 `run_finalized` event must not be treated as proof of v0.2 R or atomic commit.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

### O7-D04 — Commit guarantee

**Question:** What storage/transaction guarantee makes terminal state and receipt one accepted outcome?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Single atomic transaction:** terminal state, accepted R and any required terminal event commit in one transaction. | One transaction/linearization point provides all-or-nothing visibility and uniqueness. | Specify transaction scope, uniqueness constraint, isolation/consistency guarantees and failure behavior in PR #72, #75, #77 and #78. |
| B | **Recoverable transaction protocol:** staged durable writes plus an authoritative commit marker and deterministic recovery, proven to expose no partial success. | Multi-step persistence is allowed only if the commit marker defines one authoritative outcome and every crash window recovers without false success or duplicate R. | Specify states, write ordering, commit marker, recovery authority, idempotency, crash table and proof obligations; ordinary sequential writes are insufficient. |
| C | **Other:** owner specifies mechanism and proof. | No implementation may infer a guarantee. The owner-specified mechanism must be testable and at least as safe as the required single-outcome invariant. | Record mechanism, failure model, observability and acceptance criteria before normative freeze. |

**Current evidence / conflict:** PR #78 §3 explicitly says ordinary sequential writes are insufficient and calls for atomic uniqueness/CAS or an equally proven recoverable protocol. PR #79 AUD-ODR07-02 says PR #72's sequential wording could expose an intermediate state. PR #80 preserves A/B/C.

**Affected normative locations:** PR #72 §7 and §8; PR #75 §§8–9; PR #77 ODR-07 decision impact, field traceability and V2-TERM rules; PR #78 §§2–3, 5–6; PR #79 AUD-ODR07-02/04; PR #80 O7-D04.

**Candidate field/record impact:** transaction/commit identity; terminal state; accepted receipt identity; idempotency K; commit marker (if B); recovery status; durability evidence. Storage-level guarantees may be normative constraints rather than JSON fields.

**Candidate validator impact:** V2-TERM-01; proposed V2-TERM-04 for state/receipt consistency; proposed V2-TERM-05 for commit/recovery evidence and indeterminate outcomes. BLOCKED while commit status is unknown; FAIL on proven split-brain, duplicate accepted receipt or premature success.

**Candidate test impact:** PR #78 O7-A01..A10, A22..A23, A26; HLV-17..21; CLAV-14..18; MIG-14/15. Test crash before/after each durable write, lost acknowledgement, concurrent same candidate, concurrent conflicting candidates, stale worker and recovery after unknown outcome.

**Dependencies:** D03; D06; D07; ODR-02 durability; ODR-04 canonicalization if commit identity is digest-bound.

**Compatibility:** v0.2 only. No retroactive assertion that v0.1 used atomic commit.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

### O7-D05 — Closure boundary N and manifest membership

**Question:** How is the exact closed evidence set defined?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Evidence-stream sequence:** N is the greatest included sequence in the dispositive evidence stream. | M membership is defined by the approved stream and all eligible records through N; gaps, duplicates and late arrivals need deterministic rules. | Standardize `last_pre_finalization_sequence` / `closed_through_sequence` to one normative name and define the stream, completeness and boundary semantics. |
| B | **Explicit record-set boundary:** M commits to an exact inventory of evidence record IDs, with sequence retained only for ordering. | Exact membership comes from the record inventory; sequence alone cannot include or exclude a record. | Define complete record-ID inventory, uniqueness, ordering, omission detection and manifest digest over exact membership. |
| C | **Hybrid:** exact record inventory plus terminal sequence N. | M commits to the exact record set and a sequence boundary; both must agree. | Define the record-set as authoritative membership and N as a consistency/order boundary, including gap/late-record behavior. |

**Current evidence / conflict:** PR #72 uses `last_pre_finalization_sequence`; PR #77 field traceability uses `closed_through_sequence`; PR #78 defines N as the highest evidence-stream sequence included in M and R outside M; PR #79 AUD-ODR07-03 identifies inconsistent names and undefined sequence namespace.

**Affected normative locations:** PR #72 §§4, 7–8; PR #75 §§3, 8, 11; PR #77 field traceability and V2-TERM-01..03; PR #78 §§2–3, 4, 5, 7; PR #79 AUD-ODR07-03/05; PR #80 O7-D05.

**Candidate field/record impact:** evidence stream ID; record IDs; sequence; boundary N; manifest ID/digest; manifest membership inventory; terminal receipt reference; telemetry sequence domain if allowed.

**Candidate validator impact:** V2-TERM-01 receipt-to-boundary binding; V2-TERM-02 reject dispositive post-boundary evidence; proposed V2-TERM-06 verify exact M membership and completeness under selected A/B/C. Missing completeness proof => BLOCKED; proven omission/inclusion contradiction => FAIL.

**Candidate test impact:** PR #78 O7-A03..A04, A12..A15, A24..A25; HLV-17..21; CLAV-14..18 and CLAV-25; MIG-14/15. Include duplicate/gapped sequences, eligible omission at/below N, record above N, late arrival, receipt exclusion and telemetry sequence collision.

**Dependencies:** D01/D02 telemetry separation; D03 receipt model; ODR-03 observation completeness; ODR-06 complete inventory; ODR-04 canonicalization for M digest.

**Compatibility:** v0.1 sequence/event behavior remains unchanged. v0.2 boundary semantics require explicit schema versioning.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

### O7-D06 — Idempotency identity K and retry equality

**Question:** How is a finalization retry recognized as the same candidate?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Stable client-supplied key**, bound to run and candidate. | Client supplies stable request identity; server must bind it to exact run/candidate and reject key reuse with different candidate data. | Define key format, uniqueness scope, binding fields, retention and key-reuse conflict semantics. |
| B | **Deterministic server-derived key**, derived from versioned run/M/N inputs. | Identity is reproducible from approved candidate fields; canonicalization and versioned derivation are mandatory. | Define exact preimage, domain separation, version, derivation algorithm and behavior where candidates are identical. |
| C | **Composite:** stable request identity plus server-verified candidate digest. | Request identity and candidate digest are independently checked; retries must match both. | Define both identities and the exact equality predicate; prevent a matching request key from masking a changed candidate. |

**Current evidence / conflict:** PR #78 §§2–3 and O7-I06 require K and same-candidate retry to return same R; conflicting candidate must be rejected. PR #79 AUD-ODR07-04 says PR #77 field traceability does not map K, transaction/commit identity or uniqueness constraints. PR #80 preserves A/B/C.

**Affected normative locations:** PR #72 §§3, 7–8; PR #75 §§8, 11; PR #77 ODR-07 field and validator traceability; PR #78 §§2–3, 4, 5–6; PR #79 AUD-ODR07-04/05; PR #80 O7-D06.

**Candidate field/record impact:** K; request identity; candidate digest; run ID; M identity/digest; N or record-set boundary; digest profile; commit identity; accepted R identity.

**Candidate validator impact:** proposed V2-TERM-05 retry identity and equality validation; V2-TERM-01 exactly-one R. Same accepted candidate returns same R; conflicting candidate is rejected; unknown commit result remains BLOCKED. Exactly-once refers to one accepted terminal commit/receipt, not one physical request or proof that every action was observed.

**Candidate test impact:** PR #78 O7-A05..A10 and A26; HLV-17..21; CLAV-14..18; MIG-14/15. Include same-key/same-candidate, same-key/different-candidate, different-key/same-candidate, lost acknowledgement, concurrent requests and stale worker.

**Dependencies:** D03/D04; D05; D07; ODR-04 for deterministic digest derivation; ODR-05 where scope contributes to identity.

**Compatibility:** v0.2 only. Do not infer idempotency guarantees for historical v0.1 runs.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

### O7-D07 — Receipt R integrity and provenance binding

**Question:** What must R bind and what must be independently verifiable?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Minimal:** run, M digest, N and digest profile. | Small binding set; identity/provenance/commit assurance must be supplied by separately specified controls if required. | Define why omitted fields are safely derivable and how run/M/N association and authenticity are independently established. |
| B | **Extended:** A plus M identity, K, terminal commit identity, provenance and canonicalization profile. | R directly binds the candidate and commit lineage, reducing reliance on external inference. | Add explicit field semantics, digest preimage, domain separation, non-circularity, provenance verification and version pinning. |
| C | **Other:** owner defines an explicit versioned field set. | No implicit field set; owner must state every included/excluded field and verification rule. | Record exact field set and rationale, then update field traceability and validator tests. |

**Current evidence / conflict:** PR #78 §§2, 7 requires run/M/N binding, non-circular domain-separated digest, provenance and ODR-02 durability. PR #77 field traceability lists receipt ID, run ID, pre-finalization manifest digest, boundary, final result reference and receipt digest, but does not fully map K/commit/provenance. PR #79 AUD-ODR07-05 records the gap. PR #80 preserves A/B/C.

**Affected normative locations:** PR #72 §§4, 7; PR #75 §§3, 7–8, 11; PR #77 field traceability and V2-TERM-01; PR #78 §§2–3, 7; PR #79 AUD-ODR07-02/04/05; PR #80 O7-D07.

**Candidate field/record impact:** receipt ID; run ID; M ID/digest; N or record-set boundary; K; terminal commit identity; digest algorithm/profile; canonicalization profile; provenance reference; actor/signer identity only if separately approved; receipt digest; final result reference where required.

**Candidate validator impact:** V2-TERM-01 receipt uniqueness/binding; proposed V2-TERM-07 recompute non-circular, domain-separated digest and verify provenance/run/M/N/K/commit binding under the selected field set. Missing/unavailable proof => BLOCKED; proven mismatch or contradiction => FAIL.

**Candidate test impact:** PR #78 O7-A11..A13, A20..A23; HLV-17..21; CLAV-14..18 and CLAV-25; MIG-14/15. Include circular digest, wrong run, missing/unavailable provenance, altered receipt, manifest mismatch, digest collision with distinct identity and receipt unavailable after restart.

**Dependencies:** D03/D04/D05/D06; ODR-02 durability; ODR-04 canonicalization; ODR-05 if scope identity is included.

**Compatibility:** v0.2 only. A v0.1 finalization event or digest must not be relabeled as an R satisfying this field set.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

### O7-D08 — Durability tier and post-finalization incident policy

**Question:** What durability relationship applies to M and R, and how are later incidents handled?

| Option | Exact choice preserved | Normative consequence | Required replacement direction |
|---|---|---|---|
| A | **Same approved ODR-02 tier for M and R.** | M and R must each satisfy the same selected durability tier/failure model. | Reference one approved tier and prove both objects meet it; no weaker receipt guarantee. |
| B | **Independently declared tier for M and R.** | M and R may declare different tiers, each with explicit failure model, minimum requirement and validator behavior. | Define per-artifact tier declarations and prohibit a lower-than-required tier from supporting PASS. |
| C | **Other explicit tier mapping.** | Owner defines a versioned mapping by evidence class/platform/risk, with no implicit fallback. | Record the mapping, failure models, platform limits and test evidence before normative freeze. |

**Incident handling preserved across A/B/C:** preserve original M/R and append a separate incident record; any reassessment requires a new, separately authorized artifact. This incident rule is not a substitute for deciding the durability tier.

**Current evidence / conflict:** ODR-02 remains OPEN in PR #76. PR #75 §7 requires declared durability tiers and says digest/read-back alone does not establish power-loss durability. PR #78 §§6–7 and O7-A18..A23 require M/R durability evidence and preservation after incidents. PR #79 AUD-ODR07-05 identifies missing field/provenance/durability traceability. PR #80 preserves A/B/C.

**Affected normative locations:** PR #72 §7; PR #75 §§7–9, 13–14; PR #76 ODR-02 and ODR-07; PR #77 ODR-02/07 rows and V2-DUR-01/02 plus V2-TERM rules; PR #78 §§3, 6–7, 9–10; PR #79 AUD-ODR07-05; PR #80 O7-D08.

**Candidate field/record impact:** artifact ID; M/R identity; declared durability tier; failure model; platform/filesystem context; writer/tool identity; flush/sync result; read-back result; byte length/digest; retention/availability incident; incident record ID and link to original M/R.

**Candidate validator impact:** V2-DUR-01/02 from ODR-02 apply to M and R. Proposed V2-TERM-08 verifies that both objects meet the selected mapping and that incident records do not rewrite original closure. Missing or unsupported tier proof => BLOCKED; digest/length/provenance contradiction => FAIL.

**Candidate test impact:** PR #78 O7-A01..A05, A12, A18..A23; HLV-14..16 and HLV-19; CLAV-12..14 and CLAV-25; MIG-06, MIG-14/15. These remain family-level candidates; power-loss claims require platform-specific qualification and must not be inferred from CI.

**Dependencies:** ODR-02 is a hard prerequisite; D03/D04/D07; ODR-04 for digest verification; platform support and failure-model evidence.

**Compatibility:** no retroactive durability upgrade for v0.1 or Runs #2–#5. New claims apply only to versioned v0.2 artifacts and qualified platforms.

**Owner record:** Selection OPEN; rationale NOT RECORDED; approver/date NOT RECORDED; normative revision NOT SELECTED.

## 4. Cross-decision dependency and sequencing matrix

| Decision | Hard dependencies | Can be evaluated in parallel with | Must be settled before |
|---|---|---|---|
| D01 | None at option-definition stage | D03–D08 can be analyzed in parallel | D02; final terminality wording |
| D02 | D01 | D03–D08 analysis | Telemetry schema, namespace and validator policy |
| D03 | D01 policy context; D04 commit model must be coordinated | D05, D06, D07 option analysis | Terminal record/state normative model |
| D04 | D03 relationship | D05, D07 analysis | Commit and recovery implementation design |
| D05 | D01/D02 stream boundary; ODR-03 observation completeness; ODR-06 inventory completeness | D03/D04/D06/D07 option analysis | Manifest membership and closure validator |
| D06 | D03/D04; ODR-04 canonicalization; ODR-05 if scope-bound | D05/D07 analysis | Retry/concurrency implementation |
| D07 | D03/D04/D05/D06; ODR-02 durability; ODR-04 canonicalization; ODR-05 where applicable | D08 tier option analysis | Receipt schema, digest and provenance validator |
| D08 | ODR-02 durability policy; D03/D04/D07 receipt and commit model | Other decision analysis | M/R durability claims and incident closure rules |

**Recommended decision review order (not an owner-imposed order):**
1. D01, then D02.
2. D03 and D04 together.
3. D05.
4. D06 and D07 together, after ODR-04/05 dependencies are known.
5. D08 after ODR-02 is resolved.
6. Re-run the complete cross-document consistency audit before normative freeze.

A choice may be deferred, but its affected protocol path remains BLOCKED. No unresolved dependency may be replaced by an undocumented default.

## 5. Consolidated normative replacement map

This section identifies the exact replacement work that would follow owner approval. It is not permission to edit the listed source files now.

| Source artifact | Current text / gap | Required replacement after approval | Controlling decisions |
|---|---|---|---|
| PR #72 §6 | Blanket ban on any same-run event after FINALIZED. | Replace with selected terminal-domain policy; define whether no record, separate stream, package, or typed trailer is allowed. | D01, D02 |
| PR #72 §7 | Event then receipt sequence; relationship unclear. | Define authoritative R/event/state relationship and single logical commit/recovery semantics. | D03, D04 |
| PR #72 §§4, 7 | `last_pre_finalization_sequence`; M/R binding incomplete. | Adopt selected boundary model and exact manifest membership. | D05, D07 |
| PR #72 §8 | Validator algorithm refers generically to terminal event, receipt and no-post-finalization condition. | Specify decision-dependent rules, commit recovery and terminal record identity. | D01–D07 |
| PR #75 §7 | Durability tiers are not selected. | Bind M/R to selected ODR-02 tier mapping; specify BLOCKED/FAIL conditions. | D08, ODR-02 |
| PR #75 §8 | Lifecycle and telemetry allowance need alignment with D01/D02 and terminal commit. | Replace with fully selected finalization protocol; keep v0.1 frozen. | D01–D08 |
| PR #75 §§11, 13 | Canonicalization/digest dependencies and owner decisions remain open. | Add only the approved R/M digest and identity semantics; preserve unresolved ODR-04/05 gates. | D05–D07, ODR-04/05 |
| PR #76 ODR-07 | Eight choices not yet recorded in authoritative register. | Record selected options, rationale, approver, date, affected contract revision and status. | D01–D08 |
| PR #77 Decision Impact Matrix | Existing ODR-07 row is high-level. | Expand each selected option's field, state, validator, compatibility and case-level test impact. | D01–D08 |
| PR #77 Field Traceability | Candidate fields do not fully define telemetry, R/event, N, K, commit, provenance. | Freeze names/types/requiredness only after decisions; map every field to source and rule. | D01–D07 |
| PR #77 Validator Rule Traceability | V2-TERM-01..03 are insufficient for all eight choices. | Refine existing rules and add proposed rule families for terminal identity, commit/recovery, boundary, retry, receipt integrity and incident handling. | D01–D08 |
| PR #78 Adversarial Matrix | Scenarios exist, but expected behavior depends on unresolved options/dependencies. | Retain cases; mark option-conditional outcomes and add missing decision-specific negative/boundary vectors. | D01–D08 |
| PR #79 Audit | Conflicts AUD-ODR07-01..05 remain open. | Close each finding only with source-aligned replacement and re-audit evidence. | D01–D08 |
| PR #80 Decision Worksheet | Alternatives are captured but no impact-by-option matrix exists. | Keep as decision capture; link this impact matrix; do not infer approval. | D01–D08 |

## 6. Validator and schema traceability ledger

| Rule ID | Status | Proposed responsibility | Decision linkage |
|---|---|---|---|
| V2-TERM-01 | Existing proposed ID; not implemented | Exactly one accepted terminal receipt and correct run binding. | D03, D04, D07 |
| V2-TERM-02 | Existing proposed ID; not implemented | Reject dispositive evidence after the selected closure boundary. | D01, D02, D05 |
| V2-TERM-03 | Existing proposed ID; not implemented | Validate only the selected, explicitly isolated non-dispositive telemetry policy. | D01, D02 |
| V2-TERM-04 | New proposal; not implemented | Validate authoritative R/event/FINALIZED relationship and prevent observable partial terminal success. | D03, D04 |
| V2-TERM-05 | New proposal; not implemented | Validate K, candidate equality, retry, conflict, concurrency and indeterminate commit recovery. | D04, D06 |
| V2-TERM-06 | New proposal; not implemented | Validate exact manifest membership, boundary N/record-set and completeness. | D05 |
| V2-TERM-07 | New proposal; not implemented | Validate R digest preimage, domain separation, non-circularity, provenance and identity bindings. | D03, D05, D06, D07 |
| V2-TERM-08 | New proposal; not implemented | Validate M/R durability mapping and non-rewriting incident semantics. | D08, ODR-02 |
| V2-DUR-01/02 | Existing proposed ODR-02 IDs; not implemented | Validate selected tier-specific durability and bind proof to artifact/tier. | D08, ODR-02 |

The new V2-TERM-04..08 labels are proposed traceability identifiers only. They must be reconciled with the current validator-rule catalogue and stable diagnostic registry before any implementation. Do not create or imply executable diagnostics from this document.

## 7. Test traceability and evidence status

| Test family / source | Decision coverage | Status in this matrix |
|---|---|---|
| HLV-17..21 | Terminal receipt, boundary, post-finalization policy | FAMILY-MAPPED; exact cases not revalidated here |
| CLAV-14..18, CLAV-25 | Closure, telemetry, durability/incident boundaries | FAMILY-MAPPED; exact cases not revalidated here |
| MIG-14/15 | Migration/compatibility of closure and durability claims | FAMILY-MAPPED; exact cases not revalidated here |
| PR #78 O7-A01..A26 | Crash, retry, concurrency, boundary, telemetry, integrity and incident scenarios | DESIGN-DEFINED in PR #78; NOT RUN |
| Any added D01..D08 conditional vectors | Option-specific acceptance/rejection behavior | NOT YET AUTHORED |
| Case-level HLV/MIG/CLAV mapping | Exact catalogue text and expected disposition per case | NOT CASE-VERIFIED |
| Test execution | Preserved execution output and independent result review | NOT RUN |

Coverage labels:
- **FAMILY-MAPPED:** likely catalogue family identified.
- **CASE-VERIFIED:** exact case text and expected result inspected against current catalogue.
- **EXECUTED:** test actually run and result artifact preserved.

No HLV/MIG/CLAV item is marked CASE-VERIFIED or EXECUTED by this document. No qualification evidence is created.

## 8. Cross-cutting invariants that must survive every option

These are proposed safety constraints to carry into the owner-approved contract, subject to explicit review; they do not choose among A/B/C:

1. No terminal success while evidence completeness, manifest integrity, receipt persistence, required durability, or commit outcome is unknown.
2. At most one accepted terminal receipt per run under the selected identity model.
3. A same-candidate retry returns the same accepted R; a conflicting candidate cannot replace it.
4. R binds the exact run and exact closed evidence candidate under the selected field set.
5. M membership is deterministic, complete and independently verifiable.
6. No post-finalization record can change, supplement or reinterpret dispositive evidence or historical classification.
7. Any permitted telemetry/trailer is explicitly identified and cannot become classification evidence.
8. Missing or unverifiable prerequisites => BLOCKED; proven contradiction or integrity violation => FAIL.
9. v0.1 semantics and Runs #2–#5 remain unchanged and are not retroactively upgraded.
10. Incident/reassessment artifacts preserve the original M/R and require separate authorization.

## 9. Owner decision capture — intentionally blank

| ID | Owner selection | Rationale / rejected alternatives | Approver | Date | Normative revision | Status |
|---|---|---|---|---|---|---|
| O7-D01 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |
| O7-D02 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |
| O7-D03 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |
| O7-D04 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |
| O7-D05 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |
| O7-D06 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |
| O7-D07 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |
| O7-D08 | **OPEN** | NOT RECORDED | NOT RECORDED | NOT RECORDED | NOT SELECTED | OPEN |

## 10. Exit gates before normative replacement

- [ ] Owner selects, rejects, defers, or requests revision for each O7-D01..D08.
- [ ] D01/D02 telemetry and terminality rules are mutually consistent.
- [ ] D03/D04 define one authoritative terminal commit/recovery model.
- [ ] D05 defines exact M membership and closure boundary.
- [ ] D06 defines stable retry identity and equality semantics.
- [ ] D07 defines non-circular receipt digest, field set and provenance.
- [ ] D08 is aligned with an accepted ODR-02 durability tier/failure model.
- [ ] ODR-04/05/03/06/08 dependencies are resolved or have explicit safe deferrals.
- [ ] PR #72, #75, #76, #77, #78, #79 and #80 are reconciled without contradictory normative statements.
- [ ] Exact HLV/MIG/CLAV cases are revalidated; conditional expected outcomes are frozen only after owner choices.
- [ ] A new source-aligned consistency audit confirms no unresolved normative conflict.
- [ ] Separate owner approval is recorded for the normative contract revision.
- [ ] Separate implementation authorization is obtained before schema, validator, runtime, workflow or test implementation.

## 11. Current disposition

- O7-D01..D08: **OPEN**.
- ODR-02: **OPEN**.
- ODR-03/04/05/06/08 dependencies: **OPEN unless separately approved in their authoritative records**.
- Source-document replacement: **NOT PERFORMED**.
- Schema / validator / runtime / workflow / test implementation: **NOT AUTHORIZED**.
- Test execution / migration / filesystem / fixture / cleanup / qualification: **NOT PERFORMED / NOT AUTHORIZED**.
- Runs #2–#5 and historical evidence: **UNCHANGED BY THIS WORK**.
- HPR-02: **FAIL / BLOCKED**.

**Conclusion:** this matrix makes the owner choices and their downstream consequences explicit. It is a decision-support artifact only. No option is selected, no normative source is amended, and no implementation or qualification claim is made.
