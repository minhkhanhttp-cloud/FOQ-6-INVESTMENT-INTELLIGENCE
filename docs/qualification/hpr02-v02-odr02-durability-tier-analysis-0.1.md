# HPR-02 v0.2 ODR-02 Durability Tier Analysis 0.1

- Status: **DESIGN / REVIEW ONLY — NOT NORMATIVE**
- Related PR: #77 (documentation-only)
- Owner decision: **ODR-02 OPEN**
- HPR-02 disposition: **FAIL / BLOCKED**
- Baseline: v0.1 checksum manifest and cross-record validator; no implementation changes.
- Execution: no tests, failure injection, filesystem operations, migrations, fixture operations, or cleanup actions were performed for this document.

## 1. Purpose and safety boundary

This analysis separates artifact integrity from storage durability and proposes a vocabulary for an owner decision on ODR-02. It does not select a tier, approve a storage guarantee, define a universal platform implementation, or authorize schema, validator, runtime, workflow, or test changes.

The v0.1 checksum manifest records artifact paths, byte lengths, and SHA-256 digests over raw file bytes. That can support an integrity comparison against a declared digest. It does not by itself establish that bytes were flushed, can be read back from the claimed storage boundary, survive a process or host crash, or survive power loss or device/controller failure.

The v0.1 cross-record validator also describes its scope as in-memory cross-record integrity and disclaims establishing durable storage. ODR-02 must therefore be resolved before any v0.2 PASS claim relies on a durability tier.

## 2. Durability claims are not interchangeable

The following are distinct evidence claims. A higher row is not automatically implied by a lower row.

| Claim layer | What it can establish | What it does not establish by itself |
|---|---|---|
| D0 — Byte integrity | Observed bytes match an expected length and digest at the point they were read. | That the bytes were persisted or will remain available. |
| D1 — Write completion | The relevant write API reported completion for the requested bytes. | That data or metadata reached stable storage. |
| D2 — Flush completion | A specified flush/sync operation returned success for a stated object and storage boundary. | That every layer honored the request or that power-loss durability is guaranteed. |
| D3 — Read-back verification | A subsequent read from a declared read path returned the expected length and digest. | That the read bypassed caches, reached independent media, or predicts survival after a later crash. |
| D4 — Process-crash survival | Evidence shows the artifact remained correct after a defined process termination/restart boundary. | Survival of OS crash, host reset, power loss, or device failure. |
| D5 — OS/host-crash survival | Evidence shows survival across a specifically defined OS crash or host reset model. | Survival of sudden power loss or storage-device/controller failure unless included in the tested model. |
| D6 — Power-loss survival | Evidence supports survival across a specified power interruption model and storage boundary. | Survival beyond the stated hardware, firmware, cache, topology, and fault assumptions. |
| D7 — Device/controller fault tolerance | Evidence supports the declared redundancy/recovery behavior for specified device or controller faults. | Any broader guarantee than the tested topology and fault model. |

These labels are candidate vocabulary only. The owner may choose a smaller tier set, but the selected tier must name its failure model and evidence requirements precisely.

## 3. Required failure-model declaration

A durability claim is incomplete unless it declares the boundary and failure model. At minimum, the declaration should identify:

1. **Artifact boundary:** exact artifact identity, expected byte length, digest algorithm/value, and whether the claim covers file data only or also relevant directory/metadata state.
2. **Storage boundary:** local filesystem, FUSE-backed path, virtualized disk, network filesystem, object store, CI artifact service, or another explicitly named class. Do not collapse these into one generic “disk” category.
3. **Platform identity:** operating system/kernel or runtime context, filesystem and relevant mount/options where observable, storage/provider identity, and version information needed to interpret the claim.
4. **Failure class:** process termination, OS crash, host reset, power interruption, device/controller failure, network partition, provider outage, or other explicitly bounded event.
5. **Threat/fault assumptions:** which caches, replicas, write barriers, remote acknowledgements, and recovery mechanisms are inside or outside the claim.
6. **Evidence boundary:** where the receipt and read-back evidence are stored, and whether that evidence shares the same failure domain as the artifact being qualified.

Unknown or unobservable platform/storage facts must not be silently filled with assumptions. If a requested tier depends on such facts, the tier is unsupported for that run and the result is BLOCKED.

## 4. Candidate evidence receipt

A v0.2 durability receipt may need to bind, at minimum:

- receipt ID and schema/profile version;
- run ID and exact artifact ID/path identity;
- expected byte length and digest, plus digest algorithm and encoding;
- requested tier and fully declared failure model;
- storage boundary and platform/device/provider identity;
- write operation identity and reported result;
- flush/sync operation identity, method, target, completion status, and returned error;
- read-back operation identity, source/boundary, timestamp/sequence, byte length, and independently recomputed digest;
- crash/fault-injection case identity and recovery result, where the tier requires it;
- evidence references and their integrity digests;
- explicit unsupported, skipped, failed, or inconclusive status.

The receipt must be bound to the same run and artifact. A receipt for a different run, path, artifact version, storage boundary, or scope cannot be reused. A digest string copied into a receipt is not independent read-back evidence.

This is a candidate field inventory, not an approved schema. Exact names, requiredness, canonical serialization, and signing/authentication semantics remain undecided.

## 5. Write / flush / read-back ordering

A candidate evidence sequence is:

1. Produce the artifact and close or otherwise complete the writer according to the selected API contract.
2. Record write completion and exact artifact identity.
3. Invoke the selected flush/sync operation at the declared boundary, if required by the selected tier.
4. Record its return status and errors; do not treat a successful return as a universal guarantee.
5. Perform read-back through a declared read path and independently recompute byte length and digest.
6. Where required, exercise the tier's specified crash/fault boundary.
7. Recover and read the artifact again; verify the recovered bytes against the predeclared expected length and digest.
8. Close the evidence set with a receipt that binds every operation, result, and artifact to one run.

The sequence above is a design outline. It does not assert that a particular API call, filesystem, FUSE implementation, virtual machine, network service, or CI artifact uploader provides any universal durability property.

A read immediately after a write may be served from caches or another layer that shares the same volatile failure domain. Therefore D3 read-back is a distinct verification claim, not a substitute for D4–D7 failure-boundary testing.

## 6. Outcome classification

| Condition | Candidate classification | Rationale |
|---|---|---|
| Requested tier is unsupported by the declared platform/storage boundary. | BLOCKED | Capability has not been established. |
| Required platform identity, failure model, flush receipt, read-back, or recovery evidence is absent. | BLOCKED | Required proof is incomplete. |
| Flush/read-back cannot be performed or its result is unknown. | BLOCKED | Unknown is not success. |
| Artifact read-back length or digest differs from the expected value. | FAIL | A concrete integrity contradiction is observed. |
| Receipt claims success while its referenced operation records an error or failure. | FAIL | Evidence is internally contradictory. |
| Artifact is observed lost/corrupt after a fault explicitly included in the claimed failure model. | FAIL | The claimed durability property is contradicted. |
| A fault-injection test was not run. | NOT RUN / BLOCKED for qualification | No evidence supports the tier. |
| Integrity digest matches, but no durability receipt exists. | BLOCKED for any tier above D0 | Integrity alone cannot prove persistence. |

A failed test execution must remain visible as NOT RUN or failed according to its actual result; it must not be converted into a pass by omitting the result. The overall HPR-02 status remains FAIL / BLOCKED until every applicable gate and owner decision is closed.

## 7. Candidate failure-injection matrix

The following are proposed test dimensions only. They have not been mapped case-by-case to the current HLV/MIG/CLAV catalogues and have not been executed.

| Test dimension | Fault boundary / action | Evidence to collect | Candidate expected result |
|---|---|---|---|
| Write interruption | Terminate writer before completion is reported. | Operation status, artifact presence/length/digest. | BLOCKED or FAIL according to whether an invalid artifact is claimed complete; never PASS. |
| Flush error | Make the selected flush operation report an error. | Exact operation receipt and error. | BLOCKED if tier proof is unavailable; FAIL if success is nevertheless claimed. |
| Read-back mismatch | Return altered/truncated bytes on read-back. | Expected vs observed length/digest. | FAIL. |
| Process crash | Terminate process at defined points before/after flush and before/after receipt. | Crash point, recovery state, post-restart read-back. | PASS only for a tier explicitly covering that boundary and only if all required checks succeed; otherwise BLOCKED/FAIL. |
| OS/host crash | Exercise a controlled, explicitly specified crash/reset model. | Platform identity, crash boundary, recovery and read-back evidence. | No claim beyond the tested model. |
| Power interruption | Exercise only in a controlled environment designed for this test. | Hardware/storage identity, power boundary, recovery evidence. | No D6 claim without evidence for the declared model. |
| Device/controller fault | Exercise the exact declared fault and redundancy/recovery topology. | Device/controller identity, fault activation, recovery and integrity evidence. | No D7 claim beyond the tested topology. |
| Evidence-store failure | Make receipt storage unavailable or corrupt. | Artifact and receipt failure-domain relationship. | BLOCKED; missing proof cannot be interpreted as successful persistence. |
| Duplicate/stale receipt | Supply receipt from another run/artifact or duplicate receipt. | Run/artifact binding and sequence. | FAIL for contradictory/misbound evidence; BLOCKED for missing required proof. |

Tests should cover boundaries on both sides of the selected operation: before write completion, after write completion but before flush, after flush but before read-back, after read-back but before receipt closure, and after receipt closure. Exact crash points and expected classifications must be approved before test implementation.

## 8. Platform and storage caveats

- **Local filesystems:** behavior depends on operating system, filesystem, mount configuration, API semantics, hardware, and device cache behavior. A successful call must be interpreted only within documented and tested assumptions.
- **FUSE:** userspace callback completion, kernel caching, writeback behavior, daemon lifecycle, and backing-store completion are separate boundaries. A successful callback must not automatically be equated with stable-media persistence.
- **Virtualized storage:** guest-visible completion may depend on hypervisor, virtual controller, host cache, backing storage, and provider policy. The tested boundary must state which layers are included.
- **Network filesystems/object storage:** acknowledgement, replication, consistency, and durability semantics vary by protocol and provider. Do not infer local filesystem semantics or a universal crash guarantee.
- **CI artifact services:** successful upload or workflow completion establishes only the service's reported result unless a separate, documented durability contract and test evidence support a stronger claim.
- **Unknown or changing environment:** if the platform identity or storage boundary cannot be pinned sufficiently for the selected tier, report BLOCKED rather than carrying forward a previous run's claim.

These are risk boundaries for qualification design, not claims about a named provider or implementation.

## 9. Cross-document alignment required

Before ODR-02 can be closed, align at least:

1. Decision Impact Matrix ODR-02 row and DIM-X02.
2. Validator traceability V2-DUR-01 / V2-DUR-02 so they validate only the owner-approved tier and receipt contract.
3. Normative lifecycle contract: evidence closure must not advance to READY_TO_FINALIZE while required durability evidence is missing or incomplete.
4. Test catalogues: add exact tier-specific positive, negative, and fault-boundary cases; verify their IDs and expected results against the actual catalogues.
5. Final-result semantics: distinguish integrity evidence, durability evidence, unsupported tiers, and NOT RUN tests without collapsing them into one checksum-valid boolean.

The existing HLV-14..16 / HLV-19, CLAV-12..14 / CLAV-25, and MIG-06 / MIG-14 / MIG-15 references are candidate catalogue pointers only. Exact case contents and expected outcomes have not been revalidated in this analysis.

## 10. Open owner choices

ODR-02 remains OPEN. The owner must decide:

- which durability tiers are in scope for HPR-02;
- whether one tier is mandatory or the run declares a required tier per artifact class;
- which storage boundaries/platforms are supported;
- which failure models each tier claims to cover;
- whether read-back is mandatory and what independence is required of the read path;
- what evidence receipt and identity-binding model is acceptable;
- how unsupported platforms and unexecuted fault tests affect the overall result.

No option is selected by this document. No schema fields, validator codes, lifecycle transitions, workflow steps, or tests are authorized by it.

## 11. Disposition

- ODR-02: **OPEN**.
- Durability tiers: **candidate taxonomy only; not approved**.
- Receipt contract: **not frozen**.
- Test mapping: **candidate references only; exact catalogue revalidation pending**.
- Test execution: **NOT RUN**.
- Schema / validator / runtime / workflow changes: **NOT AUTHORIZED**.
- HPR-02: **FAIL / BLOCKED**.
