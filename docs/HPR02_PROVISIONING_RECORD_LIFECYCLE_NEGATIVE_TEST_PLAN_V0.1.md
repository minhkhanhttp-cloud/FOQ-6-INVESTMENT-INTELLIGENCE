# HPR-02 Provisioning Record Lifecycle — Negative Test Plan v0.1

## Status and safety boundary

**Test-plan only. No test implementation, provisioning consumer, issuer, verifier, key management, filesystem mutation, ACL change, or production runtime integration is authorized by this document.**

HPR-02 remains **FAIL / BLOCKED**. The current candidate schema is structural-only and fixes `authentication.status` to `NOT_QUALIFIED`. A schema-valid record is not trusted, and this plan does not change that rule.

The deployment-scope decision record v0.1 is still a proposal pending product/security-owner approval. Therefore, tests that require an issuer identity, monotonic generation, rollback authority, or authenticated current-record pointer are specified as **BLOCKED_ON_POLICY**, not implemented or reported as PASS.

## 1. Current verified baseline

The current repository contains:

- `schemas/hpr02_provisioning_record_v0.1.schema.json`: candidate JSON Schema with a fixed `NOT_QUALIFIED` authentication state.
- `tests/test_hpr02_provisioning_record_schema.py`: test-only strict JSON parsing, duplicate-key rejection, schema validation and selected identity-chain relationships.
- A loader explicitly documented as structural validation only; it is not imported by production code and does not authenticate records.

Existing structural tests cover malformed UTF-8/JSON, duplicate keys, non-JSON constants, oversize input, unexpected properties, invalid schema fields, broken parent identity chains, volume mismatch, repeated file IDs, ACL evidence coverage, and refusal to represent an authenticated state in v0.1.

These tests do not exercise a persistent record store, atomic publication, concurrent writers, stale-record replay, authenticated issuer verification, or recovery authority.

## 2. Threat model and fixture isolation

All executable lifecycle tests, if separately approved, must use a unique disposable temporary directory created by the test harness. They must never resolve to or mutate:

- the real `%LOCALAPPDATA%\\FOQ-6\\data` directory;
- the user's profile, registry, credential store, DPAPI material or real ACLs;
- a real provisioning record or any production anchor;
- a real updater journal, backup, restore destination or runtime lock.

The fixture must record its canonical temporary root and prove that every target remains beneath that root before each mutation. A path escape, reparse point, unexpected volume, cleanup failure or inability to prove fixture identity means FAIL/UNKNOWN and preservation of evidence; do not attempt a broad cleanup outside the fixture.

No test may request elevation, create a Windows service, create users, change owner/DACL/inheritance, or persist keys/credentials.

## 3. Test classes and expected outcomes

### A. Storage-integrity mechanics — policy-independent, test-only

These cases can be implemented against a disposable byte store without claiming record authenticity.

| ID | Operation | Required assertion |
|---|---|---|
| SR-01 | Write a valid structural candidate to a fresh temporary record path | Exact bytes/hash can be read back; authentication remains NOT_QUALIFIED |
| SR-02 | Truncate the record during a simulated interrupted write | Reader rejects incomplete JSON; no fallback to an older or default trusted record |
| SR-03 | Replace the record with malformed UTF-8/JSON | Reader reports invalid data; no record is treated as trusted |
| SR-04 | Duplicate a JSON key at root and nested levels | Strict parser rejects the record |
| SR-05 | Add an unknown property or unsupported schema version | Structural validator rejects the record |
| SR-06 | Replace bytes between read and subsequent identity/hash check in a controlled seam | Mismatch is detected; result UNKNOWN/REJECTED, never trusted |
| SR-07 | Two test writers attempt publication concurrently | No torn final file; collision is explicit; no silent last-writer-wins trust decision |
| SR-08 | Simulate failure before publication completion | Final record is either the complete prior fixture bytes or complete new fixture bytes; no partial record is accepted |
| SR-09 | Simulate cleanup failure | Test reports failure and preserves fixture location/evidence; no unbounded deletion |
| SR-10 | Confirm test isolation | Before/after snapshots prove no file, ACL, owner, or directory entry outside the fixture changed |

These are filesystem/storage-mechanics tests only. They do not prove that a writer is authorized or that a complete record is current.

### B. Issuer authenticity — BLOCKED_ON_POLICY

| ID | Attack / condition | Required decision/evidence |
|---|---|---|
| AU-01 | Modify a signed/authenticated field while retaining the old authentication envelope | Must reject only after an approved signature/MAC and canonical-byte contract exists |
| AU-02 | Replace the issuer/key identifier with an unknown value | Must reject or remain UNKNOWN according to the approved key registry |
| AU-03 | Substitute a self-generated key and self-issued record | Must not create trust merely because self-verification succeeds |
| AU-04 | Use a revoked/retired issuer key | Requires an approved revocation and offline behavior policy |
| AU-05 | Rotate issuer keys while old records remain | Requires overlap, cutover, recovery and revocation rules |
| AU-06 | Corrupt/truncate authentication envelope | Must reject; exact error and no trusted fallback must be recorded |

Do not implement these cases with a guessed cryptographic algorithm or a key generated by the runtime. The product/security owner must first approve issuer identity, verifier bootstrap, algorithm, canonical encoding, key protection, rotation and revocation semantics.

### C. Replay and rollback — BLOCKED_ON_POLICY

| ID | Attack / condition | Why policy is required |
|---|---|---|
| RB-01 | Replay a previously valid but superseded record | Requires a trusted current-generation source or equivalent monotonic state |
| RB-02 | Restore an older record from backup | Requires an explicit recovery/rollback authority and expected behavior |
| RB-03 | Restore both record and local generation counter from the same old backup | A counter stored beside the record is not independent anti-rollback state |
| RB-04 | Copy a valid record to another volume with a matching-looking path | Must bind to observed volume and directory identities and authenticated policy |
| RB-05 | Replace volume, volume GUID mapping, serial or root file ID | Requires approved mismatch behavior and re-enrollment authority |
| RB-06 | Change Windows user SID/profile or migrate to another machine | Requires an approved identity/migration/reprovisioning rule |
| RB-07 | Present two different records with the same generation | Requires a defined uniqueness/conflict policy |
| RB-08 | Present a future-dated record or manipulate system clock | Requires a trusted time/expiry policy; local wall clock alone is not anti-rollback proof |

A record's `issued_at_utc`, UUID, file ID chain, hash, or local timestamp does not independently prevent replay. Do not add a generation counter and call it anti-rollback unless its authority and protection are independent of the attacker-controlled backup domain.

### D. Concurrent lifecycle and crash recovery — BLOCKED_ON_PUBLICATION_DESIGN

These cases require an approved storage/publication design before executable tests can assert a single expected result:

- two first-run provisioners race to enroll the same profile;
- process terminates before, during and after record publication;
- record is renamed/replaced while another process reads it;
- backup/restore overlaps enrollment;
- stale temporary files remain after crash;
- a reader observes a new record while metadata/ACL evidence still belongs to the previous record.

The design must state whether enrollment is single-writer, how the writer is serialized, how complete publication is detected, how file and directory durability is handled, and how recovery chooses between records. Do not infer atomicity or durability from `os.replace` alone on an unqualified Windows path.

## 4. Parser and record invariants

Any future test-only reader must preserve these invariants:

1. Bounded input size before decoding/parsing.
2. Strict UTF-8; duplicate JSON keys rejected at every nesting level.
3. Non-JSON constants rejected.
4. Exact supported schema version and no unknown properties.
5. Relationship checks for volume serial, parent/file identity chain, unique file IDs and complete ACL object coverage.
6. Authentication state remains NOT_QUALIFIED unless a separately approved future schema defines an authenticated state and its verifier contract.
7. No parser exception, missing file, malformed record or API error may silently fall back to a default trusted anchor.
8. Parsing and validation do not mutate the record, its parent directory, ACLs, owner, or neighboring artifacts.

## 5. Evidence format

For each disposable fixture, preserve only non-secret evidence:

- test ID and status: PASS / FAIL / UNKNOWN / NOT_RUN / BLOCKED_ON_POLICY;
- schema version and policy ID;
- fixture-relative object names;
- before/after byte length and SHA-256;
- file identity and volume identity where available;
- operation phase and injected failure point;
- exact API/OS error where applicable;
- cleanup status and proof of fixture containment.

Never persist access tokens, credentials, private keys, DPAPI blobs, real usernames, or sensitive profile paths in CI artifacts. Synthetic SIDs and disposable identities may be used only where the fixture semantics are genuine and explicitly documented.

## 6. Approval gates before implementation

Before executable lifecycle tests beyond existing parser tests are added, the owner must approve:

1. Deployment profile: single-user per-user v0.1 or a separately specified service/multi-user profile.
2. Threat boundary: whether malicious code under the same user SID is in scope.
3. Issuer and verifier trust bootstrap; whether a separate authority exists.
4. Authentication envelope and canonical-byte contract.
5. Key lifecycle, revocation, rotation and offline behavior.
6. Anti-rollback state and whether it is independent of ordinary backup/restore.
7. Recovery, migration, re-enrollment and clock/expiry policy.
8. Publication, concurrency, crash consistency and durability contract.

Until approval, keep the corresponding cases BLOCKED_ON_POLICY. Do not create a fake issuer, fake security boundary or local counter that overstates assurance.

## 7. HPR-02 release gates remain unchanged

- Production parent-junction race must pass with the adversarial regression unchanged.
- No external lock leaf may be created through a substituted parent.
- Trusted-anchor provenance and authentication must be separately qualified.
- Effective ACL evaluation must be complete for the approved deployment and actual runtime token.
- Handle-chain, leaf, share-mode, updater-journal, backup and recovery behavior must pass the declared support matrix.
- Exact-head Windows CI and independent security review are required.

**Decision:** HPR-02 remains **FAIL / BLOCKED**. This plan grants no production authority, makes no claim that record replay is currently prevented, and does not authorize changes to `foq6/process_lock.py`, the updater, ACLs or provisioning runtime.
