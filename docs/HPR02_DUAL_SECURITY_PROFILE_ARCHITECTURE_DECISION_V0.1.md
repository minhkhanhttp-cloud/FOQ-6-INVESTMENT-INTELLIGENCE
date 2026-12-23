# HPR-02 Dual Security Profile Architecture Decision v0.1

## Status

**Owner decision recorded: design both Profile L and Profile H. Profile L is the baseline; Profile H is an optional enhanced profile.**

This is a documentation-only architecture decision. It does not authorize production implementation, production lock changes, workflow changes, PR merges, or a security/qualification PASS.

HPR-02 remains **FAIL / BLOCKED** until the exact production candidate passes the independent production-path qualification.

## 1. Decision

The product architecture SHALL support two explicitly named security profiles over one common HPR-02 trust and lock foundation:

- **Profile L — Local Integrity Baseline.** Protects against ordinary unprivileged actors through authenticated provisioning, independently pinned verifier configuration, restrictive ACLs, handle-derived identity checks, and local freshness state. It does not claim detection of full machine-image rollback or resistance to a hostile local Administrator/SYSTEM.
- **Profile H — Enhanced Anti-Rollback.** Includes every Profile L requirement and adds an independently protected freshness authority, initially evaluated as either a specifically qualified TPM monotonic primitive or a remote freshness authority. It is intended to detect replay after local data/image rollback, within the explicitly qualified TPM/remote threat model.

Profile H is additive. It MUST NOT weaken, bypass, or replace any Profile L check.

## 2. Shared architecture

Both profiles use the same logical components and record semantics:

1. Provisioning authority: authenticated installer or dedicated machine-scoped provisioning service.
2. Runtime verifier: ordinary FOQ-6 runtime, read/verify only; no self-enrollment or silent repair.
3. Recovery/migration authority: separately authorized operation for re-enrollment, restore, volume migration, and key/policy transitions.
4. Pinned verifier configuration: installed through a separately trusted channel, not discovered from the mutable data directory.
5. Authenticated provisioning record: canonical payload binding deployment scope, policy/schema, record ID, generation, key ID, volume and directory identity chain, and approved security policy.
6. Local protected state: ACL-protected local minimum generation and revocation/transition state.
7. Storage identity layer: exact handle-derived volume, directory-chain, owner/DACL and lock-leaf validation.
8. Audit/evidence layer: reason-coded decisions and immutable qualification artifacts.

The implementation SHALL expose one profile-aware verification pipeline rather than two unrelated lock implementations. Profile selection is explicit and policy-bound; it is not inferred from whether an optional service happens to be reachable.

## 3. Profile requirements

### 3.1 Profile L

Required:
- Provisioning signing authority is separate from ordinary runtime identity.
- Runtime cannot use the signing key or modify provisioning state, pinned verifier configuration, or local freshness state.
- Verification key and policy are pinned outside the replaceable application data directory.
- Provisioning record signature, schema, key ID, deployment scope, policy version, identity chain, owner/DACL and volume policy are checked.
- Local minimum generation/revocation state is protected by reviewed machine-scoped ACLs.
- Missing, malformed, invalid, mismatched, or ambiguous trust state fails closed.
- Restore/re-enrollment requires explicit authorized recovery; runtime must not regenerate or reset trust state.

Explicit exclusions:
- No guarantee against a privileged local Administrator/SYSTEM who can replace local trust configuration or restore local state.
- No cryptographic guarantee against full machine-image/disk rollback when all local state is restored together.
- No claim against kernel, boot-chain, or storage-stack compromise.

### 3.2 Profile H

All Profile L requirements apply, plus:
- Freshness is checked against a source independent of the local disk rollback domain.
- Candidate source is either a specifically qualified TPM monotonic primitive or a remote freshness authority. A TPM-backed signing key or sealed blob alone is not a monotonic anti-rollback mechanism.
- The authenticated record generation and independent freshness state are bound by a crash-consistent transition protocol.
- TPM clear/replacement, motherboard replacement, VM migration, remote outage, lost credentials, and recovery are explicitly specified and tested.
- If independent freshness is unavailable, ambiguous, reset, or inconsistent, Profile H fails closed with a reason-coded RECOVERY_REQUIRED/BLOCKED result.
- Profile H MUST NOT silently downgrade to Profile L. A change of profile requires an explicit authorized policy transition, audit record, and operator-visible status.

Profile H claims must name the selected primitive and the exact platform/configuration qualified. “TPM present” or “remote endpoint reachable” alone is insufficient evidence.

## 4. Profile selection and downgrade rules

The selected profile is part of the authenticated deployment policy and provisioning record.

Allowed transitions:
- Initial provisioning into L or H by the authorized provisioning authority.
- Explicit L-to-H upgrade after the independent freshness source is provisioned and validated.
- Explicit H-to-L downgrade only through a separately authorized, audited security-policy transition that clearly records the reduced guarantee. Product policy may prohibit this transition.

Forbidden:
- Automatic H-to-L fallback on TPM errors, network outage, timeout, missing state, parse failure, or counter mismatch.
- Replacing a missing/invalid H freshness source with a local file or registry value while retaining an H label.
- Accepting a lower generation because the newer record is unavailable.
- Re-enrolling merely because the machine, TPM, or remote service identity changed.

A runtime unable to establish the selected profile MUST stop protected operations and report the exact reason. It may expose a read-only diagnostic/recovery mode only if that mode cannot mutate protected state.

## 5. Evidence and test partition

Tests are separated so that evidence for one profile cannot be misrepresented as evidence for the other.

| Test family | Profile L evidence | Additional Profile H evidence |
|---|---|---|
| Issuer/key authorization | Required | Required |
| Pinned verifier configuration | Required | Required |
| Record signature/schema/scope | Required | Required |
| ACL and runtime/provisioner separation | Required | Required |
| Handle-derived volume and directory identity | Required | Required |
| Local generation/revocation checks | Required | Required |
| Replay older signed record | Reject if local freshness state remains newer | Reject even after local disk/image rollback, using independent freshness |
| Restore record + local state together | Explicitly outside rollback guarantee; require recovery where detected | Must reject stale generation using independent source |
| TPM reset/replacement | Not applicable to baseline claim | Must enter explicit recovery; never reset silently |
| Remote authority outage | Not applicable unless used by deployment | Enforce declared availability/offline policy; never downgrade |
| Crash between freshness advance and record publication | Local recovery behavior tested | Independent-source transition must be crash-consistent and deterministic |
| Profile downgrade | Explicit authorized policy transition only | Explicit authorized policy transition only |

Each run must record profile, policy version, exact commit SHA, Windows build, filesystem/volume, runtime and provisioning principals, key provider, ACL observations, freshness source and identity, before/after generation, test fixture identity, reason codes, and artifact hashes.

A simulated counter can validate protocol logic but does not qualify a real TPM. A mocked remote service does not qualify remote availability, authentication, consistency, or rollback behavior. Hosted Windows CI does not qualify physical TPM lifecycle behavior unless the runner exposes and proves the relevant hardware semantics.

## 6. Required reason-code classes

At minimum, implementation and tests must distinguish:
- TRUST_CONFIG_MISSING / TRUST_CONFIG_INVALID
- RECORD_MISSING / RECORD_INVALID / RECORD_SIGNATURE_INVALID
- UNKNOWN_KEY / REVOKED_KEY / POLICY_VERSION_UNSUPPORTED
- DEPLOYMENT_SCOPE_MISMATCH / IDENTITY_CHAIN_MISMATCH
- ACL_POLICY_MISMATCH / VOLUME_POLICY_UNSUPPORTED
- LOCAL_FRESHNESS_MISSING / LOCAL_ROLLBACK_DETECTED
- INDEPENDENT_FRESHNESS_UNAVAILABLE / INDEPENDENT_ROLLBACK_DETECTED
- FRESHNESS_TRANSITION_INCOMPLETE / RECOVERY_REQUIRED
- PROFILE_MISMATCH / DOWNGRADE_NOT_AUTHORIZED

Exact names may be refined before implementation, but outcomes must remain distinguishable and machine-readable.

## 7. Open decisions not resolved by this owner choice

This decision selects the two-profile product architecture. It does NOT select:
- Profile H mechanism: TPM monotonic primitive, remote authority, or layered combination.
- Exact TPM NV index/authorization/reset semantics or supported hardware matrix.
- Remote authority protocol, service operator, availability target, authentication, privacy and offline policy.
- Cryptographic signature scheme, serialization/canonicalization, key provider, key rotation and revocation.
- Exact installer/provisioning service identity and endpoint authorization.
- Crash-consistent two-phase generation transition.
- Windows native API contract for handle-relative no-reparse traversal and publication.
- Actual supported Windows deployment builds and filesystem matrix.

These remain explicit gates. Do not fill them with implementation guesses.

## 8. Next qualification sequence

1. Freeze this dual-profile architecture decision for review.
2. Define deployment principals and provisioning-service authorization common to L/H.
3. Specify Profile L local state, ACL evaluator, backup/restore behavior, and negative tests.
4. Independently evaluate TPM and remote freshness options against the actual deployment environment; choose Profile H mechanism only after lifecycle and recovery requirements are known.
5. Specify and fault-inject the generation transition protocol.
6. Qualify the shared Windows handle/lock/storage path independently of profile-specific freshness.
7. Implement only after the relevant design gates are approved; then bind every CI claim to the exact commit SHA and actual workflow run.

## 9. Safety disposition

- PR #64 remains Draft; this document does not authorize merge.
- PR #63 and its artifacts remain untouched.
- Production lock remains untouched.
- Prior Run #2–#5 artifacts remain untouched.
- Documentation progress is not implementation evidence.
- No workflow run is implied by this document or its commit.
- HPR-02 production status remains **FAIL / BLOCKED**.

**Decision summary:** Build one HPR-02 architecture with two explicit security profiles. Profile L is the baseline. Profile H is additive, independently freshness-anchored, and never silently downgraded. Keep all unselected mechanisms and production qualification gates open.
