# HPR-02 Machine Trust Root and Anti-Rollback Decision Memo v0.1

## Status

**Decision memo for review. No production implementation is authorized.**

This memo narrows TA-01B/TA-01C from the provisioning trust model. It deliberately separates:
1. authenticity of the provisioning authority;
2. integrity of the runtime's pinned verifier configuration;
3. freshness / anti-rollback of provisioning state;
4. the adversary classes against which those properties are claimed.

HPR-02 remains **FAIL / BLOCKED**. No production lock, updater, PR #63, prior evidence artifact, or workflow configuration is changed by this memo.

## 1. Security boundary must be explicit

A machine-local trust design cannot claim protection against every actor who can control that machine.

| Adversary capability | What a local Windows trust design can reasonably claim |
|---|---|
| Ordinary unprivileged process, different security principal | Can be resisted with correctly configured ACLs, protected key access, signature verification, and handle-based identity checks |
| Runtime process compromise under its ordinary identity | Can be constrained only if runtime cannot write provisioning state or use signing authority; same-identity write access must be removed |
| Local Administrators / SYSTEM | Can generally alter local ACLs, replace files/configuration, control services, and potentially restore machine state; do not claim resistance without a separately evaluated hardware/remote root |
| Kernel / boot-chain / storage-stack compromise | Outside this application-level design unless a separately specified platform secure-boot/attestation architecture is introduced |
| Full machine image or disk snapshot rollback | Local file/registry generation values can roll back with the image; independent monotonic or remote freshness state is needed |
| Offline machine with no TPM or remote service | Cannot promise strong anti-rollback across privileged full-state restoration using only ordinary local files |

The product's intended attacker model must choose which rows are in scope. A phrase such as “tamper-proof trusted anchor” is prohibited unless the threat boundary and evidence support it.

## 2. Separate the three trust objects

### 2.1 Provisioning signing authority

Candidate: asymmetric key in a Windows CNG/KSP provider, with private-key use restricted to a dedicated machine provisioning service or installer authority. The ordinary runtime must not have private-key access.

Questions requiring qualification:
- Which provider and key storage location are supported on the exact Windows matrix?
- Is the key hardware-backed or software-backed on each target?
- Which principal can invoke signing operations?
- Can an ordinary runtime process request arbitrary signatures through an exposed service endpoint?
- How are key rotation, revocation, backup, machine replacement, and service compromise handled?

Non-exportability is a useful property, not a complete trust argument. A process allowed to invoke the key can still misuse it. The service must authorize the specific provisioning operation and validate the requested state transition.

### 2.2 Runtime verifier configuration

The runtime needs an independently trusted public key (or pinned key identity) and policy version. Storing the public key beside a replaceable provisioning record does not establish trust.

Candidate installation root:
- place verifier configuration under a machine-scoped installation directory with an explicit owner and restrictive DACL;
- install it through a trusted installer/update channel;
- prevent the ordinary runtime identity from modifying, replacing, or deleting it;
- authenticate updates to that configuration and retain an auditable key/policy transition.

The verifier must reject unknown key IDs and policy versions. It must not download or discover a replacement key from the untrusted data directory.

This local installation root protects against ordinary unprivileged processes only. A local administrator can generally replace local configuration; stronger claims require a platform/remote trust mechanism.

### 2.3 Freshness / anti-rollback state

The signed provisioning record cannot be its own anti-rollback authority. An attacker who restores an older valid record can also restore its embedded generation.

The minimum accepted generation, revoked record IDs, and key/policy transition state must live outside the rollback domain of the record.

## 3. Anti-rollback options

| Option | Protects against ordinary process | Protects against full machine-image rollback | Offline capable | Main limitations |
|---|---:|---:|---:|---|
| Generation in signed record only | No | No | Yes | Replayable; reject as insufficient |
| ACL-protected local file | Yes, if ACL is correct | No | Yes | File and ACL may be restored together |
| ACL-protected HKLM registry state | Yes, if ACL is correct | No | Yes | Registry state can roll back with machine image; administrators can alter it |
| TPM-backed monotonic NV state | Potentially | Potentially, subject to TPM/platform threat model | Yes | Hardware availability, provisioning, ownership/authorization, write endurance, reset/replacement, recovery, VM/hosted CI variability |
| Remote freshness authority | Yes, if channel and service are trusted | Yes, if service state is independent | Not fully | Network dependency, service availability, privacy/operations, offline policy |
| TPM plus remote authority | Stronger layered design | Stronger layered design | Limited | Highest complexity; must define precedence and recovery |

**Important distinction:** sealing data to a TPM or using a TPM-protected key does not automatically create a monotonic counter. A TPM-backed signing key alone does not prevent replay of an older signed record. The exact monotonic primitive and its reset/recovery semantics must be demonstrated.

## 4. Recommended profiles for product decision

Do not silently combine these profiles. Choose one as the supported security claim.

### Profile L — local integrity against unprivileged actors

- Private signing key access restricted to a dedicated provisioning service.
- Public verifier configuration installed under a protected machine-scoped directory.
- Minimum generation/revocation state stored in a protected machine-scoped location, such as a reviewed HKLM key.
- Runtime cannot modify provisioning record, verifier configuration, or generation state.
- Explicitly excludes local Administrators/SYSTEM, kernel compromise, and full machine-image rollback from the anti-rollback guarantee.
- Backup/restore that may roll back local state requires explicit re-provisioning or an operator recovery procedure; the product must not claim cryptographic detection of every privileged rollback.

This profile is the simplest candidate for initial qualification, but its claim must remain narrow.

### Profile H — stronger anti-rollback across local restoration

- All Profile L authenticity and ACL requirements.
- An independently protected monotonic source, such as a specifically qualified TPM NV counter, or a remote freshness authority.
- A tested protocol binding the provisioning record generation to the independent counter/service state.
- Explicit handling for TPM clear/replacement, motherboard replacement, VM migration, service outage, and recovery.
- If independent freshness cannot be read, runtime fails closed unless a separately approved recovery flow is invoked.

Do not claim Profile H support on hosted CI merely because a TPM interface is present. Qualification must prove the relevant hardware/virtualization behavior and lifecycle semantics on the actual deployment platform.

## 5. Candidate state-transition protocol (design only)

For an authorized provisioning or migration transition from generation g to g+1:

1. Authenticate the operator/installer and authorize the exact transition type.
2. Validate the existing record and current independent freshness state.
3. Prepare the new directory/volume identity and ACL state in a disposable or staged location.
4. Have the provisioning authority sign a canonical record binding deployment scope, generation g+1, new identities, policy version, and key ID.
5. Advance the independent freshness state using a protocol that cannot leave the counter and record permanently inconsistent without a recoverable state marker.
6. Publish the new record atomically under the protected installation trust location.
7. Verify the new record against the independently advanced state.
8. Retain an audit record and mark the prior record/key state superseded or revoked.
9. On any interrupted transition, runtime must classify the state as RECOVERY_REQUIRED and must not guess which generation is authoritative.

The exact ordering cannot be finalized until the chosen counter/service primitive and its transactional semantics are known. “Write counter, then file” and “write file, then counter” each have crash windows; a recoverable two-phase protocol and negative tests are required.

## 6. Recovery and backup/restore rules

- Restoring application data must not silently restore or replace the machine trust root.
- Restoring an old provisioning record must not lower the independently stored minimum generation.
- Restoring a full machine image is outside Profile L's anti-rollback guarantee and must be disclosed as such.
- Profile H must test counter state after disk/image rollback and define what happens when the TPM or remote authority is unavailable.
- A new machine or replaced TPM requires explicit re-enrollment by an authorized authority; copying the old record and verifier config is not sufficient.
- Never auto-regenerate a missing key, reset a counter, accept a lower generation, or enroll the first record merely because no record is present.
- Recovery must preserve evidence of old record ID, old/new generation, authorization, actor, reason, and resulting identity chain.

## 7. Required negative and crash tests

| ID | Scenario | Required result |
|---|---|---|
| ROOT-01 | Ordinary runtime attempts private-key use | Denied unless an explicitly authorized provisioning operation is active |
| ROOT-02 | Runtime modifies/deletes verifier configuration | Denied |
| ROOT-03 | Replace record with a different validly signed record from unknown key ID | Reject |
| ROOT-04 | Replace verifier config and record together as unprivileged user | Denied / reject |
| ROOT-05 | Replay older signed record while independent generation is newer | Reject |
| ROOT-06 | Restore record and local registry/file freshness state together | Profile L: outside guarantee, must require explicit recovery; Profile H: reject through independent counter/service |
| ROOT-07 | TPM unavailable or counter read ambiguous | Profile H: fail closed / recovery required |
| ROOT-08 | TPM clear/replacement or motherboard change | Explicit re-enrollment; no silent reset |
| ROOT-09 | Remote authority unavailable | Apply documented offline policy; no downgrade of anti-rollback claim |
| ROOT-10 | Crash between counter advancement and record publication | Deterministic RECOVERY_REQUIRED; no ambiguous acceptance |
| ROOT-11 | Crash after record publication but before final verification | Recoverable and auditable; never accept lower generation |
| ROOT-12 | Key rotation interrupted | Only explicitly allowed old/new transition set accepted |
| ROOT-13 | Restore backup containing old key ID/policy version | Reject unless an authorized transition explicitly permits it |
| ROOT-14 | Provisioning service endpoint abused by runtime | Request authorization prevents arbitrary signing/state transitions |
| ROOT-15 | Local Administrator replaces local files/ACLs | Documented out-of-scope behavior for Profile L; Profile H result depends on selected independent root |

Tests must record the exact Windows build, key provider, principal/token, ACL, TPM/remote availability, generation before/after, and all crash boundaries. Unit tests using fake counters do not qualify actual TPM or remote anti-rollback behavior.

## 8. Decision record

| Decision | Proposed disposition | Status |
|---|---|---|
| Provisioning authority | Dedicated machine-scoped service or trusted installer; not ordinary runtime | Proposed |
| Private key | CNG/KSP candidate, access restricted; provider not selected | Open |
| Public verifier key | Pinned in separately protected installation configuration | Proposed |
| Record authentication | Canonical signed payload; exact scheme not selected | Open |
| Anti-rollback baseline | Profile L for initial narrow qualification, if product accepts its exclusions | Requires owner approval |
| Strong anti-rollback | Profile H as separate optional deployment profile | Open |
| Full machine restore defense | Not claimed by Profile L | Proposed explicit exclusion |
| Runtime behavior on missing/ambiguous trust state | Fail closed; explicit recovery only | Proposed |
| Windows CI qualification | Does not imply TPM qualification | Confirmed boundary |

## 9. Next gates

Before production API design:
1. Product owner selects Profile L or Profile H as the minimum supported security claim.
2. If Profile H is required, select TPM or remote authority based on actual deployment constraints and qualify its lifecycle.
3. Identify exact installer/service and runtime principals and prove access separation.
4. Approve verifier-key installation/update and key-rotation policy.
5. Define crash-consistent generation transition and backup/restore recovery.
6. Only then specify record serialization and native implementation details.

**Disposition:** TA-01B and TA-01C remain OPEN. The memo provides a decision framework and a narrow baseline proposal; it does not establish a machine trust root, anti-rollback guarantee, trusted anchor, or HPR-02 PASS.
