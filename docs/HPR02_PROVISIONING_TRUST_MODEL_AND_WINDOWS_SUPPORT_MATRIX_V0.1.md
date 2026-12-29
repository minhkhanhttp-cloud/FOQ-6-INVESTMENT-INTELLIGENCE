# HPR-02 Provisioning Trust Model and Windows Support Matrix v0.1

## Status and authority

**Status: design proposal for review only. Not a production implementation specification.**

- HPR-02 production remains **FAIL / BLOCKED**.
- This document proposes a deployment trust model and an initial qualification boundary; it does not approve a cryptographic algorithm, Windows API, share mask, production API, or rollout.
- No changes to `foq6/process_lock.py`, production lock behavior, PR #63, or prior CI artifacts are authorized.
- The historical PR #58 lineage and its prototypes remain research evidence, not the current-main production target.

## 1. Security principals and authority model

Separate three roles. A single process must not implicitly acquire all three roles merely because it can write the data directory.

### 1.1 Provisioning authority

A machine-scoped installer or dedicated provisioning service, invoked through an authenticated and authorized installation/administrative operation, is the only role allowed to create or replace the trusted provisioning state.

Responsibilities:

- Select an explicitly supported local volume and application data location.
- Establish the protected directory chain and apply the approved owner/DACL policy.
- Query volume and directory identities from opened handles.
- Issue a new authenticated provisioning record.
- Record an auditable generation transition for initial provisioning or explicit migration/recovery.

Candidate key custody for review: a machine-scoped asymmetric signing key held by Windows CNG/KSP, non-exportable where supported, with access restricted to the provisioning service/SYSTEM. Runtime receives only the corresponding verification public key through a separately trusted, installer-protected configuration channel. The key provider, ACL, recovery, rotation, revocation, and service-compromise behavior remain unapproved.

The signing key must not be stored beside the data record in a location writable by the runtime identity. A signature is useful only if the verifier's public-key trust is itself established independently.

### 1.2 Runtime identity

The ordinary FOQ-6 runtime is a verifier and consumer, not a provisioning authority.

It may:

- Read the record and pinned verification configuration.
- Verify the authenticated payload, schema/policy version, freshness state, and identity chain.
- Re-open the provisioned chain using the approved handle-relative protocol.
- Compare actual handle-derived volume, file, reparse, owner, and DACL observations with the authenticated policy.

It must not:

- Create, rewrite, repair, or silently re-enroll a missing or mismatched record.
- Choose a replacement volume or directory after a verification failure.
- Treat a checksum, JSON schema success, volume GUID, serial, or file ID as proof of issuer authority.
- Fall back to mutable pathname traversal or open.

### 1.3 Recovery and migration authority

Volume replacement, backup restore, application relocation, owner/DACL repair, key rotation, and re-enrollment require an explicit authorized operation.

A recovery operation must create a new record identity and generation, preserve an audit trail of the previous record, and state which old identities are revoked. Ordinary runtime startup must never perform these transitions automatically.

## 2. Provisioning record and authentication proposal

The record remains untrusted until all gates below are approved.

Candidate authenticated envelope:

- Exact schema version and policy ID.
- Unique record ID and machine/deployment scope.
- Provisioning generation and issuance metadata.
- Provisioning authority identity and key ID.
- Canonical volume identity and filesystem policy.
- Ordered parent/child directory identities for anchor, tenant, and data.
- Owner SID and versioned ACL policy/evidence references.
- Canonical payload digest and digital signature over a domain-separated representation of the complete payload.

The exact serialization, signature algorithm, certificate/key identity model, and verification-key distribution are OPEN. Do not select an algorithm solely because a library is available.

### 2.1 Anti-rollback

A signed old record remains cryptographically valid. Timestamp and generation fields inside that same record do not independently prevent replay.

The verifier therefore needs a separately protected minimum accepted generation / revocation state, or another independently trusted freshness mechanism. A candidate local implementation could keep machine-scoped state under a restrictive OS ACL, but that alone may not survive all system-image, backup, or privileged restore scenarios. TPM-backed monotonic state or a managed external authority may be evaluated where deployment requirements justify it; neither is assumed universally available.

Until the chosen mechanism has a documented threat model and restore/replay tests, anti-rollback is **OPEN / NOT QUALIFIED**. If freshness cannot be established, runtime must fail closed.

### 2.2 Record storage and publication

The record and verifier configuration must be protected against unauthorized write, delete, replacement, and partial publication. The storage location, owner, DACL, inheritance, atomic update protocol, backup/restore behavior, and recovery procedure require separate qualification.

A record stored under the directory whose trust it is intended to establish cannot bootstrap its own trust. The verifier key and minimum accepted generation must be rooted in a separately protected installation/machine trust location.

## 3. Initial Windows/filesystem qualification boundary

Proposed first qualification envelope:

| Target | Initial disposition | Required evidence |
|---|---|---|
| GitHub Actions `windows-2022` + fixed local NTFS | Qualification target | Exact build, architecture, Python version, volume identity, API and full test evidence |
| GitHub Actions `windows-latest` + fixed local NTFS | Qualification target | Resolve and record actual build on every run; do not treat the label as a fixed OS release |
| Windows 11 deployment | Not yet supported by this evidence | Separate supported-build and deployment qualification |
| ReFS | Reject by default | Separate qualification required before any support claim |
| FAT/exFAT | Reject | No current qualification |
| SMB/UNC, mapped/network drives, WebDAV | Reject | No current qualification |
| Removable/hot-plug/transient media | Reject | No current qualification |
| OneDrive or synchronized/virtualized storage | Reject by default | Separate qualification required |
| Any protected-chain reparse point or mount-point substitution | Reject | Fail closed |

This is a proposed allowlist, not a production support declaration. A PASS on the two hosted runners qualifies only the exact tested configuration and commit. It does not establish support for all Windows Server 2022 or Windows 11 installations.

The implementation must record the resolved Windows build, architecture, Python runtime, filesystem, volume GUID/serial representations, and relevant API behavior. Unknown or unqueryable values mean BLOCKED, not best-effort support.

## 4. Trust establishment and runtime verification sequence

The design must preserve this order:

1. Verify the installer/provisioning authority and independently pinned verifier configuration.
2. Read and authenticate the provisioning record without trusting its data-directory location as the source of the verification key.
3. Verify schema, policy version, deployment scope, generation/freshness, and revocation state.
4. Open the approved volume root using a separately reviewed and supported Windows user-mode contract.
5. Query actual volume identity from the opened handle and compare it to authenticated expected identity.
6. Traverse each exact single path component relative to the immediately retained parent handle; reject reparses and unexpected mount points.
7. Query every child identity, volume, attributes, owner, and required security information from the opened handle.
8. Compare the complete observed chain with the authenticated record.
9. Only then open and validate the lock leaf relative to the retained final directory handle, before any write/truncate/PID metadata.
10. Acquire and use the OS lock on that same validated leaf handle.

Any unavailable API, ambiguous status, unknown identity, policy mismatch, invalid signature, rollback, ACL uncertainty, or partial traversal must fail closed. No pathname fallback is permitted.

This sequence is a design requirement, not evidence that the required combined native API contract is currently qualified.

## 5. Required provisioning and trust negative tests

| ID | Test | Required disposition |
|---|---|---|
| TA-P01 | Missing, unreadable, truncated, invalid UTF-8 record | Reject before lease or mutation |
| TA-P02 | Duplicate JSON keys, unknown fields/version, invalid types | Reject as ambiguous/unsupported |
| TA-P03 | Invalid signature, unknown/revoked key ID, modified payload | Reject |
| TA-P04 | Valid old signed record replayed after newer generation | Reject using independent freshness state |
| TA-P05 | Record copied to another machine/deployment scope | Reject |
| TA-P06 | Record replaced, deleted, or partially published by runtime identity | Access denied; original trusted state unchanged |
| TA-P07 | Provisioning key unavailable, corrupted, or ACL widened | Fail closed; no automatic key regeneration |
| TA-P08 | Unauthorized issuer attempts provisioning/re-enrollment | Reject and preserve audit evidence |
| TA-P09 | Authorized migration/restore creates new generation | Require explicit authorization and auditable transition |
| TA-P10 | Runtime identity attempts to rewrite record or trust configuration | Deny |
| TA-P11 | Wrong volume GUID, serial, filesystem, or root File ID | Reject before lock creation |
| TA-P12 | Changed anchor/tenant/data identity or parent-child relation | Reject before lock creation |
| TA-P13 | Owner/DACL mismatch, inherited broad write, deny ACE, unknown SID | Reject or BLOCKED according to reviewed evaluator policy |
| TA-P14 | Key rotation/revocation with old and new records | Only approved transition accepted |
| TA-P15 | Backup restore rolls back record but not independent generation state | Reject stale record |

All cases require unique disposable fixtures, machine-readable reason codes, no protected side effects, and preserved evidence. Synthetic ACL fixtures and parser tests do not qualify actual deployment ACLs or issuer authentication.

## 6. Windows API, traversal, and share-mode gates remain separate

This document does not approve `NtCreateFile + RootDirectory + OBJ_DONT_REPARSE`, native rename, or any other user-mode API combination. The current documentation reconciliation identifies an unresolved combined supportability contract. A successful hosted-runner probe is empirical evidence, not a cross-version support guarantee.

Likewise, candidate directory-chain share modes and lock-leaf share modes must remain separate. Qualification must cover:

- Independent-process byte-range lock contention and release.
- Directory-chain rename/reparse races at every boundary.
- SQLite WAL and rollback-journal workflows.
- Handle-relative atomic publication and updater-journal recovery.
- Backup/restore, process termination, and handle cleanup.
- Exact desired-access/share-access pairs and failure semantics.

A path-based `os.replace` success while a directory handle is retained is not evidence of handle-relative publication.

## 7. Decision gates before production API design

| Gate | Required decision/evidence | Current status |
|---|---|---|
| TA-01A Authority | Installer/service identity and authorization model | OPEN |
| TA-01B Key custody | Signing key, verifier-key pinning, rotation/revocation/recovery | OPEN |
| TA-01C Anti-rollback | Independent freshness state and restore/replay threat model | OPEN |
| TA-01D Record storage | Protected location, ACL, atomic update and recovery | OPEN |
| TA-01E Deployment ACL | Owner/DACL and effective-access evaluation for actual runtime token | OPEN |
| TA-01F Volume policy | Approved volume identity and fixed-local NTFS boundary | PROPOSAL ONLY |
| HC-01A Root acquisition | Supported root-handle acquisition and provenance | OPEN |
| HC-01B Relative traversal | Supported no-reparse parent-relative API contract | OPEN |
| HC-01C Share policy | Separate directory and lock-leaf access/share masks | OPEN |
| HC-01D Storage consumers | SQLite, journal, publication, backup and recovery compatibility | PARTIAL PROTOTYPE EVIDENCE |
| HPR-02 | Exact production candidate and independent production-path race PASS | FAIL / BLOCKED |

No production API should be finalized until the authority, key lifecycle, anti-rollback, protected storage, volume policy, ACL evaluator, and Windows API contract have explicit reviewed decisions.

## 8. Immediate next work

1. Review and accept/reject the three-role authority model and initial fixed-local-NTFS qualification boundary.
2. Produce a threat-model decision for the local machine trust root and anti-rollback source, including backup/restore and privileged-administrator boundaries.
3. Define actual installer/service and runtime identities for the supported deployment layout.
4. Add only design-level negative cases and evidence requirements until those decisions are accepted.
5. Keep the independent HPR-02 production probe BLOCKED until the exact production target and supported API contract are identified.

**Final disposition:** this proposal narrows the decisions required for TA-01 and HC-01. It does not qualify a trusted anchor, authorize a production API, resolve the existing redirected-acquisition vulnerability, or change HPR-02's FAIL / BLOCKED status.
