# HPR-02 v1.8 — Evidence Authenticity & Chain-of-Custody Audit

**Status:** Read-only design audit; authenticity and end-to-end custody NOT ESTABLISHED  
**Inspection date:** 2026-12-23  
**Base commit:** `54528cc62e63746c294f1ddd9631a57ecf3d7aae`  
**Evidence scope:** Historical Linux FUSE qualification Runs #2–#5; workflow definition and probe/inventory source reviewed  
**Related audits:** HPR-02 v1.4–v1.7

## 1. Purpose and safety boundary

This audit examines whether evidence can be attributed to an authorized producer and immutable execution, whether its bytes remain verifiable across custody transitions, and whether a reviewer can independently validate the resulting claims.

This is a documentation-only, read-only audit. It does not dispatch workflows, run tests or probes, download or rewrite historical artifacts, change runtime code, workflows, schemas, fixtures, dependencies, or evidence, and does not access or modify user-machine data. No cryptographic scheme, signing service, key store, or implementation is selected or authorized here.

## 2. Executive finding

**End-to-end evidence authenticity and chain of custody: NOT ESTABLISHED.**

The reviewed material provides useful byte-integrity and internal-consistency mechanisms:
- the probe runner computes SHA-256 digests for evidence files and writes a manifest last;
- the read-only inventory recomputes file hashes and reconciles the file set against that manifest;
- historical downloaded ZIP digests matched the digest reported by GitHub artifact metadata;
- workflow/run/source identities can be reconstructed from repository and Actions metadata.

These controls do not establish a cryptographically authenticated producer, an authorized immutable run request, a signed binding between source/input/output identities, an independently witnessed event, or uninterrupted custody from capture through reviewer verification. No producer signature, signed provenance attestation, independently controlled witness record, or explicit custody receipt chain was identified in the reviewed workflow, runner, inventory implementation, or v1.4–v1.7 audit evidence.

Absence in the reviewed scope is recorded as **NOT IDENTIFIED / NOT ESTABLISHED**, not proof that no such facility exists elsewhere in the repository or GitHub organization.

## 3. Terminology: claims that must not be conflated

| Property | Question answered | What it does not answer |
|---|---|---|
| Byte integrity | Are these bytes unchanged relative to a trusted digest? | Who produced them, whether they are true, or whether the set is complete |
| Authenticity | Can the producer or signer be identified and authenticated under a defined trust policy? | Whether the signed statement is semantically true |
| Semantic truth | Did the asserted event actually occur as described? | Whether every required event was captured |
| Completeness | Are all required evidence items and event classes present? | Whether their contents are authentic |
| Chain of custody | Can each transfer, storage, access, and verification transition be accounted for? | Whether the original observation was correct |
| Provenance | Which source, builder, inputs, environment, and process produced an output? | Independent witnessing or semantic correctness by itself |

### 3.1 Digest, signature, attestation, and witness

- **Digest:** a content fingerprint. It detects a mismatch only when the comparison digest is itself trusted. A digest is not a producer identity or authorization.
- **Digital signature:** authenticates a signed payload under a key and verification policy. It does not prove the signed statement is true, complete, or independently observed.
- **Attestation:** a structured claim about an execution or artifact, ideally binding builder identity, source, inputs, environment, and outputs. Its trust depends on the attester, signing identity, policy, and verifier.
- **Independent witness:** an observer whose evidence production and trust domain are sufficiently separate from the probe/runner to corroborate selected events. A signed self-report remains a self-report; signing does not create independence.

## 4. Reviewed implementation and evidence

### 4.1 Workflow source and execution identity

The workflow `.github/workflows/linux-fuse-qualification.yml` on the audited base:
- accepts `source_ref` as a string input;
- validates branch-name syntax and checks that the remote branch exists;
- checks out the supplied ref;
- runs on `ubuntu-24.04`;
- installs FUSE prerequisites and `fusepy` at runtime;
- creates an evidence archive and inventory report;
- uploads them using `actions/upload-artifact@v4` with `retention-days: 30`.

The workflow does not itself require the operator to supply an approved immutable probe commit SHA or verify a signed run-authorization object before execution. The historical audit records the checked-out probe source SHAs separately from the workflow-definition head SHA. That distinction must be preserved: the workflow-definition commit is not the probe-source commit.

The workflow uses action major-version tags rather than immutable action commit SHAs. This is a reproducibility and supply-chain boundary, not evidence of malicious action behavior. Runtime package installation is also not shown to be locked to a complete immutable dependency set in the reviewed workflow.

### 4.2 Probe runner and manifest

The reviewed runner:
- refuses to reuse an existing evidence directory;
- creates files exclusively for its evidence run;
- appends trial-started and trial-finished records to a local JSONL journal;
- hashes regular evidence files with SHA-256;
- writes `manifest.json` last using sorted-key JSON serialization;
- prints a manifest digest in its final summary.

This supports local file inventory and detects some later byte mismatches. It does not provide a signed capture-time receipt, authenticated producer identity, trusted timestamp, external witness, or independently protected journal. The manifest is produced by the same runner and execution environment whose outputs it describes.

The use of `json.dumps(..., sort_keys=True)` is not evidence of RFC 8785/JCS conformance. No canonicalization conformance evidence or pinned canonicalization implementation was identified in the reviewed runner. A stable-looking JSON serialization must not be treated as a normative canonical byte representation.

### 4.3 Read-only inventory

The reviewed inventory tool reads regular files, computes SHA-256, checks file identity during reads, validates manifest paths and hash/size fields, and checks journal structure and references. It writes its report to stdout and declares that it does not mutate the evidence directory.

These are valuable structural and byte-consistency checks at inventory time. The inventory is generated on the same hosted runner after the evidence producer has run. It cannot independently establish that evidence was not changed before inventory, that the producer observed every relevant event, or that the manifest and journal are truthful.

### 4.4 Artifact transfer and platform custody

The historical recovery audit reports that the downloaded ZIP SHA-256 values for Runs #2–#5 matched the digests exposed by GitHub artifact metadata. This supports byte identity relative to the platform-reported digest for the inspected downloads.

The workflow's upload step and 30-day retention setting establish a configured platform storage path and bounded retention setting. They do not, on their own, establish:
- a producer-signed artifact receipt;
- an authenticated chain from capture-time bytes to uploaded bytes;
- durable archival after artifact expiry;
- independent control over artifact deletion or replacement;
- a complete access/export/transfer history;
- semantic truth or completeness of the artifact contents.

A platform digest is not interchangeable with a producer signature. The trust and scope of the platform digest must be stated explicitly.

## 5. Chain-of-custody stage assessment

| Stage | Evidence currently identified | Required assurance question | Current status |
|---|---|---|---|
| 1. Source selection and approval | Workflow input, branch existence check, recovered source SHAs | Was this exact source commit approved before execution and immutably bound to the run? | NOT ESTABLISHED |
| 2. Run authorization and identity | GitHub run ID/attempt, workflow head SHA, input/ref metadata | Is there a tamper-evident authorization binding operator, purpose, source, workflow, inputs, and policy? | NOT ESTABLISHED |
| 3. Capture-time evidence | Probe output files, local JSONL journal | Is each record bound to a trusted producer identity and capture context at creation time? | NOT ESTABLISHED |
| 4. Manifest construction | Runner-generated SHA-256 file list and JSON manifest | Is the serialization normative, complete, domain-bound, and authenticated? | NOT ESTABLISHED |
| 5. Signing / attestation | No signature or attestation identified in reviewed paths | What identity signed what exact payload, under which policy and trust root? | NOT IDENTIFIED |
| 6. Transfer and upload | GitHub Actions artifact upload; later platform digest comparison | Can every transfer be verified against the prior custody receipt, not just a final platform digest? | PARTIAL BYTE-INTEGRITY ONLY |
| 7. Storage and retention | GitHub artifact storage configured for 30 days | Is there durable, access-controlled, independently recoverable archival with deletion/expiry evidence? | NOT ESTABLISHED |
| 8. Retrieval and verification | Historical download and ZIP digest comparison | Can a reviewer validate producer identity, signatures, source binding, custody continuity, and completeness? | PARTIAL BYTE-INTEGRITY ONLY |
| 9. Review and decision | Audit documents and PR review history | Is the decision record linked to immutable evidence digests and independently verified claims? | NOT ESTABLISHED |

## 6. Trust-boundary and adversarial scenarios

These are design risks, not claims that an attack or tampering event occurred.

1. **Mutable source ref:** a branch can move between approval and checkout. The reviewed workflow checks branch existence but does not bind a pre-approved immutable source SHA in a signed authorization.
2. **Pre-manifest alteration:** a file modified before the runner hashes it can be faithfully represented by the manifest. Hash consistency does not prove original capture integrity.
3. **Producer/runner collusion or compromise:** probe, runner, journal, manifest, and inventory share the hosted-runner trust domain. Multiple files generated in that domain are not independent witnesses.
4. **Manifest substitution:** an attacker able to replace both evidence and an unsigned manifest before upload can produce an internally consistent package. The inventory's successful reconciliation does not prevent this.
5. **Transfer ambiguity:** a final artifact digest can show that retrieved bytes match a platform-reported digest, but without a trusted capture receipt and transfer receipts it does not prove continuity from the original observation.
6. **Signer ambiguity:** if signing is later introduced without key ownership, identity binding, rotation, revocation, and policy definitions, a valid signature may still be unverifiable or misinterpreted.
7. **Completeness gap:** a complete manifest lists files known to the producer. It cannot establish that the producer captured every required event class.
8. **Retention and deletion:** 30-day retention is not a durable archive guarantee. Evidence may become unavailable even if its digest remains recorded.
9. **Platform concentration:** repository, workflow, run metadata, artifact storage, and review may share provider/account administrative boundaries. Platform metadata is useful corroboration but should not be overstated as independent external witnessing.
10. **Time ambiguity:** timestamps emitted by a runner are not automatically trusted timestamps. Clock source, synchronization, precision, and authentication must be specified before using time as proof of ordering or authorization.

## 7. Minimum assurance requirements for a future design

The following are proposed acceptance requirements only. They are not owner-approved decisions or implementation instructions.

### 7.1 Immutable run identity

Define a run identity that binds, at minimum:
- workflow-definition commit SHA;
- exact probe-source commit SHA;
- immutable action implementation identities;
- dependency lock/resolution identities;
- all effective input parameters and relevant environment identifiers;
- operator or authorized initiator identity;
- policy/qualification-plan revision;
- unique run ID and attempt.

The run must fail closed if the checked-out source or effective inputs differ from the approved identity. Preserve workflow SHA and probe SHA as distinct fields.

### 7.2 Capture-time evidence receipt

Define a receipt that binds each raw evidence item to:
- run identity;
- producer identity and version;
- evidence path/type and byte length;
- digest algorithm and digest;
- capture sequence and timestamp semantics;
- relevant scenario/trial identity.

The receipt must be generated at the defined trust boundary and protected against silent replacement. A receipt created only after untrusted files are already mutable does not establish capture-time authenticity.

### 7.3 Manifest and canonicalization

Specify exact payload semantics, schema version, encoding, canonicalization, digest domain separation, duplicate/path handling, and ordering. Do not assume sorted-key JSON is JCS. If RFC 8785 is selected in a future owner decision, require a pinned conforming implementation and published conformance vectors before relying on it.

The manifest must bind the complete evidence set and distinguish raw evidence, derived records, inventory reports, attestations, and witness records. Missing or unknown entries must not be silently treated as complete.

### 7.4 Signature and attestation policy

Before any signing implementation is considered, owner decisions must define:
- the claims that are signed and their exact byte representation;
- signer identity and authorization scope;
- trust roots and verifier distribution;
- key custody and separation from the workload being attested;
- key rotation, expiry, compromise response, and revocation;
- timestamp and transparency requirements, if any;
- signature verification failure behavior.

A signature authenticates a statement under a key; it does not certify semantic truth. The design must state which claims are producer assertions, platform assertions, and independently witnessed observations.

### 7.5 Independent witness and completeness

Specify the event classes requiring independent corroboration and the witness's trust boundary, identity, capture method, correlation rules, retention, and failure behavior. The witness must not merely re-read the probe's output or share all relevant compromise paths.

Define completeness against a normative event inventory. Detect missing, duplicated, reordered, uncorrelated, or late records. A valid signature over an incomplete set remains incomplete.

### 7.6 Custody receipts and durable archive

For every custody transition, define source and destination identity, object digest, transfer time semantics, actor, authorization, receipt, and verification result. Preserve the original bytes and receipts without silent overwrite. Define retention, archival, access control, backup, recovery, legal/operational hold, expiry, and deletion evidence.

GitHub artifact retention may remain a transport/staging layer, but it must not be described as durable archival unless a separately approved archive policy establishes that property.

### 7.7 Independent reviewer verification

Provide a reproducible verification procedure that checks:
1. approved run identity and exact source/input binding;
2. capture receipts and manifest integrity;
3. signatures/attestations and trust policy;
4. custody continuity and retrieved byte digests;
5. required evidence-set completeness;
6. witness corroboration and semantic scope;
7. decision record linkage to verified evidence.

Verification output must distinguish PASS, FAIL, BLOCKED, and NOT ESTABLISHED. Unknown signer, missing receipt, unverifiable source identity, broken custody link, or incomplete evidence must not be converted into PASS.

## 8. Decision dependencies and ODR impact

| ODR | Relevance to authenticity/custody | Status |
|---|---|---|
| ODR-01 — preservation event vs proof | Define what is a claim, what is proof, and what needs independent authentication | OPEN |
| ODR-02 — durability tiers | Authenticity of a receipt does not expand the durability tier; scope remains bounded | OPEN |
| ODR-03 — Action Observation / independent journal | Define producer versus independent observer, journal authority, completeness, and custody | OPEN |
| ODR-04 — canonical JSON | Normative serialization is a prerequisite for reproducible digest/signature payloads | OPEN |
| ODR-05 — scope serialization/digest | Bind the exact requirement scope and domain to the evidence identity | OPEN |
| ODR-06 — zero obligations | Completeness needs an explicit, reviewable obligation inventory | OPEN |
| ODR-07 — post-finalization telemetry | Keep post-finalization telemetry separate from immutable finalized evidence and its custody chain | OPEN |
| ODR-08 — decision supersession | Decision identity, approval, revision, and supersession must be auditable without rewriting history | OPEN |
| ODR-09 — mutable fixture | Distinguish fixture transitions from preservation claims; authenticate the evidence class and scope | OPEN |

Dependencies are not certified by this audit. In particular, no signing design should be implemented before the relevant owner decisions on canonicalization, scope binding, observation authority, completeness, and decision provenance are resolved.

## 9. Evidence classification

| Existing evidence | Supports | Does not support |
|---|---|---|
| Runner SHA-256 manifest | Local byte inventory at manifest creation | Authenticated producer, capture-time immutability, completeness |
| Inventory report | Structural and hash consistency at inventory time | Independent truth, authenticity, pre-inventory tamper resistance |
| GitHub artifact digest match | Retrieved ZIP matches platform-reported digest | Producer signature, semantic truth, full custody history |
| Workflow/job metadata | Workflow execution and platform-reported run metadata | Independent observation of FUSE semantics |
| Historical source SHA recovery | Identification of source revisions used | Proof that source was approved before execution |
| Run #5 9/9 probe result | Bounded synthetic CALL-IN-FLIGHT runner predicates | Independent witness, host crash, power-loss durability, production recovery, HPR-02 closure |

## 10. Final disposition

**Evidence authenticity:** NOT ESTABLISHED.  
**End-to-end chain of custody:** NOT ESTABLISHED.  
**Byte-integrity controls:** PARTIAL; useful local SHA-256 inventory and historical platform digest matches are present.  
**Independent semantic witness:** NOT IDENTIFIED in reviewed evidence.  
**Canonical signed payload:** NOT ESTABLISHED.  
**Durable archival policy:** NOT ESTABLISHED; workflow artifact retention is 30 days.  
**HPR-02:** FAIL / BLOCKED.  
**ODR-01..09:** OPEN.  
**Implementation authorization:** NOT GRANTED.

This audit is a design and evidence assessment, not approval to add signatures, attestations, key management, new workflow permissions, witness infrastructure, or archival services. Any future implementation requires explicit owner decisions, a threat model, compatibility and recovery analysis, and separate authorization.

## 11. Scope and non-actions

Only repository documents and source files were inspected. No workflow dispatch, test, probe, qualification, artifact mutation, cleanup, schema/runtime/fixture/dependency change, signing operation, key creation, or user-machine operation was performed. Historical artifacts and prior PRs were not modified.
