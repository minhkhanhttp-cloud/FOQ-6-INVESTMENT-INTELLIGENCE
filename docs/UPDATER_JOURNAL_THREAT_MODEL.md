# Updater Journal Threat Model — Draft 0.1

## Scope and status

This document governs the future updater-journal persistence prototype only. It does not authorize an updater, production provisioning, active-version switching, or automatic recovery. The journal store is currently a validation and persistence component exercised by tests.

## Assets and security properties

- Journal bytes and every pending file are recovery evidence.
- The active-version selection mechanism (if introduced) must be treated as a separate, security-critical asset.
- The lifecycle lease serializes cooperating local processes; it is not an authorization boundary against a hostile administrator or a process that can bypass the lock.
- Recovery inspection must be read-only, preserve all evidence, and never infer that the newest or checksum-valid file is authoritative.
- A committed transition must have a verifiable relationship to the active-version selection state. No active-version pointer implementation or atomic cross-file transaction is currently established by this prototype.

## Threats and current controls

| Threat | Current control | Residual risk / required qualification |
|---|---|---|
| Accidental corruption / truncated writes | Canonical JSON, SHA-256 checksum, read-back validation, schema validation | Checksum is unkeyed and does not establish authenticity. |
| Journal or pending file modified without recomputing checksum | Checksum verification rejects the changed payload | Does not stop an editor from recomputing the checksum. |
| Malformed or unsupported journal | Strict schema and state validation | Schema evolution and migration policy remain to be designed. |
| Concurrent cooperating writers | Lifecycle lease and transition sequence checks | Lease is not protection against hostile local administrators or lock bypass. |
| Crash during publication | Same-directory temporary file, file fsync, atomic replace, retained pending evidence | Process-crash tests do not prove power-loss or storage-device durability. Windows directory-entry durability remains unqualified. |
| Reparse-point path redirection | Fail-closed reparse-component checks | Path-based checks may have TOCTOU limitations; trusted handle-relative traversal remains a separate HPR-02 blocker. |
| Malicious local modification / rollback | No complete defense currently | Requires a defined trust boundary, ACL/ownership policy, anti-rollback anchor and possibly authenticated journal records. |
| Journal/pointer disagreement | No active-version pointer protocol implemented | Must be designed and tested before any switching or recovery implementation. |

## Checksum versus authenticity

journal_checksum is SHA-256 over canonical JSON with the checksum field omitted. This detects accidental corruption and payload changes that do not also update the checksum. It is not a MAC, digital signature, or proof of writer identity. An actor able to rewrite the journal can calculate a new SHA-256 checksum.

Do not describe this checksum as tamper-proof or authenticated. Do not introduce HMAC until all of the following are specified and independently reviewed:

1. Key creation and entropy source.
2. Key storage protected by an OS-backed trust boundary (for example, an appropriately configured DPAPI/CNG design), including ACLs and identity binding.
3. Which principals and processes can request MAC operations.
4. Key rotation, versioning, backup, recovery and revocation.
5. Behavior when the key is missing, inaccessible, rolled back, or replaced.
6. How old journals are migrated and how key compromise is detected.
7. Test strategy using disposable keys; no real secrets in source control, fixtures, logs or CI artifacts.

If the deployment cannot provide a trustworthy key boundary, retain checksum as corruption detection only and explicitly document the limitation.

## Active-version selection and recovery invariants

Before implementing an active-version pointer or recovery action, specify:

- The authoritative source of the active version and its filesystem identity.
- Whether the pointer is a file, registry value, directory junction, or another mechanism.
- The atomicity boundary between journal state and active-version selection.
- The exact expected state pairs at every crash boundary, including SWITCH_PENDING, pointer replacement, SWITCHED, health-check and COMMITTED.
- How pointer contents, target identity, volume identity and reparse metadata are validated.
- How conflicting, stale, missing, duplicated or checksum-valid-but-untrusted evidence is handled.
- Why recovery must stop for human or separately authorized review when evidence is ambiguous.

No candidate may be selected solely because it has the highest sequence, newest timestamp, valid schema, or valid checksum. Inspection remains read-only and selected_candidate remains null.

## Explicitly excluded claims

The current test suite does not prove:
- resistance to a malicious local administrator;
- authenticity or non-repudiation of journal writers;
- resistance to replay/rollback by an actor able to rewrite all local state;
- atomic consistency between journal and active-version selection;
- power-loss durability on Windows, NTFS, storage-controller caches, or hardware;
- correctness of production updater behavior.

## Exit criteria before implementation

1. Threat model and trust boundary reviewed and approved.
2. Active-version selection protocol and crash-state matrix specified.
3. HPR-02 trusted-anchor and handle-relative traversal independently qualified.
4. ACL, identity, reparse and anti-rollback controls tested on supported Windows versions.
5. Power-loss/durability qualification defined separately from process-crash tests.
6. Recovery policy explicitly reviewed; no automatic selection on ambiguous evidence.
7. All implementation changes isolated behind a new reviewable PR and production gate.