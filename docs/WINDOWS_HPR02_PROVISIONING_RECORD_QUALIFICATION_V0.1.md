# HPR-02 Provisioning Record Qualification Contract v0.1

## Status

**Design-only qualification contract. Not an implementation specification for production code.**

HPR-02 remains **FAIL / BLOCKED**. PR #54 remains Draft. This document does not authorize changes to `foq6/process_lock.py`, does not define a trusted cryptographic key-management system, and does not turn runner-volume inventory into trusted provenance.

The purpose is to define the minimum record structure and negative-test matrix before any record parser, provisioner, or runtime consumer is implemented.

## 1. Trust boundary

A provisioning record is an assertion created during an explicit provisioning operation. It is not trusted merely because it is valid JSON, resides under an application directory, or contains a checksum.

A record can become an input to a trusted-anchor decision only after all of the following are separately qualified:

1. Its bytes are protected against unauthorized replacement, deletion, rollback, and partial publication.
2. Its authenticity is verified using a separately reviewed trust/key-management design.
3. Its schema and policy version are supported exactly.
4. Its volume and directory identities match identities freshly observed from retained handles.
5. Its owner/DACL evidence meets the deployment policy.
6. Its freshness and provisioning provenance pass policy checks.

Until the authentication and storage-protection design is approved, every record is **UNTRUSTED**, regardless of schema validity.

## 2. Proposed logical envelope (v0.1)

The following is a field contract, not yet a JSON Schema or a wire-format commitment. Names and encodings must be reviewed before code is written.

### 2.1 Top-level fields

| Field | Required | Contract |
|---|---:|---|
| `schema_version` | yes | Exact supported string, initially `0.1`; unknown versions hard-fail. |
| `policy_id` | yes | Stable identifier for the trusted-volume and ACL policy used at provisioning. |
| `record_id` | yes | Unique record identifier; duplicate records must not be silently merged. |
| `issued_at_utc` | yes | UTC timestamp with explicit timezone; malformed or future-dated values hard-fail. |
| `provisioner` | yes | Provisioning tool name/version, Windows build, API/method identifiers, and operator/service SID. |
| `volume` | yes | Independently observed volume identity (section 2.2). |
| `directories` | yes | Exact ordered identities for `anchor`, `tenant`, and `data` (section 2.3). |
| `security` | yes | Owner SID, ACL policy identifier, ACL assessment result and evidence reference (section 2.4). |
| `authentication` | yes | Authentication envelope; no algorithm or key scheme is approved by this document (section 2.5). |

Reject duplicate JSON object keys, invalid UTF-8, non-finite numbers, unexpected nulls, wrong primitive types, and values outside explicit length/format bounds. Do not coerce strings to numbers, normalize malformed identifiers, or silently ignore duplicate fields.

### 2.2 Volume identity

The volume section must bind, at minimum:

- canonical volume GUID path in one canonical representation;
- drive type, which must equal the qualified fixed-local value;
- filesystem name, which must equal the qualified filesystem allowlist entry;
- Win32 volume serial as a fixed-width hexadecimal string;
- FileIdInfo volume serial as a fixed-width hexadecimal string;
- volume-root directory FileIdInfo file ID in its full fixed-width representation;
- identity API/method and Windows build used to collect these values.

The two serial representations are distinct fields. Do not compare a 32-bit Win32 serial to the 64-bit FileIdInfo serial as if they were the same representation. Any cross-check must compare values from the same API representation and document the conversion, if one is formally supported.

A GUID path, serial, or root file ID observed only from the current runner is not an independently trusted expected value. Expected values must come from the authenticated provisioning record; actual values must be re-queried from opened handles at use time.

### 2.3 Directory chain

The directory list must contain exactly three ordered protected components:

1. `anchor`
2. `tenant`
3. `data`

Each entry binds:

- exact expected single-component name;
- parent directory FileIdInfo file ID;
- child directory FileIdInfo file ID;
- FileIdInfo volume serial;
- directory/non-directory classification;
- reparse attribute and tag assessment;
- identity API/method used.

The parent ID of each entry must equal the preceding trusted chain node's ID. The first entry's parent must be the provisioned volume-root ID. All entries must belong to the recorded volume. Component names must be single names, not paths; reject separators, dot components, alternate-stream syntax, empty strings, and unexpected Unicode normalization or aliases.

The record does not authorize path-based reopening. Runtime checks must compare the record against the actual handles obtained by the qualified parent-relative traversal.

### 2.4 Security / ACL evidence

The security section must include:

- owner SID observed for the protected root and every required ancestor;
- the exact ACL policy identifier/version evaluated;
- per-object assessment status;
- evidence identifying the evaluated DACL and relevant inherited/protected state;
- evaluator/tool version and timestamp.

A boolean such as `acl_ok: true` without evidence and policy identity is insufficient. An ACL fingerprint alone is also insufficient unless the canonicalization, inheritance handling, access-check semantics, and collision/security properties are reviewed.

ACL qualification is not complete merely because a GitHub runner's temporary directory has a permissive or stable ACL. The target deployment identity and actual protected directory chain must be qualified separately.

### 2.5 Authentication envelope — deliberately unresolved

The envelope must eventually bind the complete canonical record bytes and prevent undetected modification and rollback. However, this document does **not** select HMAC, public-key signatures, DPAPI, CNG, certificate stores, or any key-storage arrangement.

Before choosing an algorithm, a separate design review must specify:

- who/what is authorized to issue a record;
- where verification keys or secrets reside and their ACLs;
- whether verification is possible without granting runtime write authority;
- key rotation, revocation, recovery, and machine migration;
- canonical byte serialization and domain separation;
- anti-rollback strategy (including backup/restore and stale-record replay);
- failure behavior when key material is unavailable or corrupted.

Until that review and adversarial tests are complete, authentication status is **NOT QUALIFIED** and the record must not authorize a trusted anchor.


## 2A. Candidate schema and parser probe (test-only; not trusted)

A non-frozen JSON Schema Draft 2020-12 candidate now exists at `schemas/hpr02_provisioning_record_v0.1.schema.json`. It uses the repository's already-declared `jsonschema>=4.23,<5` dependency; no new dependency was added.

A test-only validator exists at `tests/test_hpr02_provisioning_record_schema.py`. It is deliberately outside the production package and is not imported by `foq6/process_lock.py`. The probe is designed to exercise:
- strict UTF-8 decoding and a 64 KiB input bound;
- duplicate JSON-key rejection and rejection of non-JSON constants such as NaN;
- Draft 2020-12 schema validation with format checking;
- exact schema/policy envelope and no unknown properties;
- parent-to-child FileIdInfo identity-chain consistency and same-volume serial consistency;
- unique directory identities and exactly one ACL evidence entry for each named object;
- rejection of ACL assessments other than PASS;
- an explicit `authentication.status = NOT_QUALIFIED` state only.

**Interpretation boundary:** these are candidate-format and parser tests only. They do not verify an actual Windows volume, authenticate record bytes, protect record storage, prevent rollback, prove ACLs, or establish a trusted anchor. JSON Schema cannot express all cross-field identity relationships; the test-only relationship checks are not a security boundary and must be independently reviewed before any production parser exists.

The schema and fixture are intentionally marked as candidate v0.1. In particular, the volume GUID representation, ACL object set, policy identifier rules, timestamp/freshness semantics, and authentication envelope remain subject to review. A passing schema test must never be reported as provisioning-record authentication PASS.

## 3. Freshness and replacement rules

A record must not be silently rewritten during normal lock acquisition. Provisioning and re-provisioning are explicit administrative operations.

The policy must define a maximum age or another freshness mechanism before implementation. A timestamp by itself does not prevent rollback. Re-provisioning must produce an auditable new record identity and must not overwrite evidence in a way that hides the previous state.

Reject a record when it is missing, unreadable, malformed, unsupported-version, future-dated, stale under the approved policy, duplicated, rolled back, unauthenticated, or inconsistent with current handle observations.

No automatic fallback to a path-derived trust decision is permitted.

## 4. Required negative-test matrix

All tests must use unique disposable fixtures and must assert both the machine-readable rejection reason and absence of protected side effects. Tests must not point at or mutate real user data.

| Case | Mutation / fault | Required result |
|---|---|---|
| Missing record | Remove record before acquisition | Reject before lease or lock-leaf mutation |
| Unreadable record | Deny read / simulate access denied | Reject; no fallback |
| Invalid encoding | Invalid UTF-8 or truncated bytes | Reject |
| Duplicate keys | Duplicate a required JSON key | Reject as ambiguous |
| Wrong root type | Array/string/null instead of object | Reject |
| Missing required field | Remove each required field in turn | Reject |
| Wrong primitive type | Number for SID, bool for serial, etc. | Reject without coercion |
| Unknown schema version | Unsupported version string | Reject |
| Unknown policy ID | Policy not installed/allowed | Reject |
| Invalid GUID path | Malformed or non-canonical path | Reject |
| Wrong drive type | Removable/network/unknown | Reject |
| Wrong filesystem | Non-allowlisted filesystem | Reject |
| Wrong Win32 volume serial | Change only 32-bit serial | Reject |
| Wrong FileIdInfo volume serial | Change only 64-bit serial | Reject |
| Wrong root file ID | Change volume-root identity | Reject |
| Wrong component name/order | Reorder or rename anchor/tenant/data | Reject |
| Wrong parent identity | Break parent-child identity chain | Reject |
| Wrong child identity | Change anchor, tenant, or data file ID | Reject |
| Cross-volume component | Child identity reports another volume | Reject |
| Reparse component | Record or actual handle reports reparse | Reject |
| Missing identity API | Required handle query unavailable | Reject as unsupported |
| ACL mismatch | Owner/DACL violates policy | Reject |
| Stale record | Exceed approved freshness rule | Reject |
| Future timestamp | Timestamp beyond allowed clock skew | Reject |
| Authentication missing | Remove authentication envelope | Reject as untrusted |
| Authentication tampered | Change any bound field or byte | Reject |
| Authentication wrong key | Unknown/revoked key ID | Reject |
| Replay/rollback | Restore an older validly authenticated record | Reject under anti-rollback policy |
| Partial publication | Interrupt write/replace at each boundary | Preserve prior valid state or reject; never accept partial state |

For every rejection, verify:
- no runtime lease was acquired;
- no lock leaf was created, truncated, rewritten, or deleted;
- no external target received a lock leaf or metadata;
- sentinel content and hashes remain unchanged;
- all handles are closed;
- the failure reason is stable and machine-readable;
- evidence is retained on failure.

## 5. Qualification sequencing

Do not combine all tests into one broad PASS. Report separate gates:

1. **Parser/schema qualification** — malformed and unsupported records rejected deterministically.
2. **Identity-binding qualification** — wrong volume serial, root ID, and each component ID rejected using handle-derived observations.
3. **ACL qualification** — owner/DACL policy verified on supported target configurations.
4. **Authentication/storage qualification** — tampering, key failure, rollback, partial publication and recovery tested.
5. **Runtime integration qualification** — only after gates 1–4, integrate the record consumer with retained-handle traversal and lock-leaf handling.
6. **Production HPR-02 qualification** — the existing parent-junction production race and all regression suites must pass.

A pass in one gate does not imply a pass in another. A CI runner inventory probe is not a provisioning record and does not satisfy any of gates 1–4.

## 6. Current decision

- Record format: **PROPOSED / NOT FROZEN**.
- Candidate schema/parser test module: **17 negative/positive test cases authored; no CI run or local runtime result yet**.
- Candidate schema and test-only strict parser probe: **IMPLEMENTED; CI/runtime verification PENDING**.
- Synthetic wrong-volume and changed-identity record mutations: **PARTIALLY COVERED by test-only checks; CI/runtime verification PENDING**.
- ACL policy qualification: **OPEN**.
- Authentication and anti-rollback design: **OPEN**.
- Production runtime integration: **NOT AUTHORIZED**.
- HPR-02: **FAIL / BLOCKED**.

Next permitted work is independent review of the candidate wire format and test-only parser, followed by CI execution and review of the negative-test results. The format remains unfrozen; no production parser, provisioner, authentication mechanism, or lock-code integration is authorized.


## 2B. Additional negative cases added after Windows Smoke Test #361

The test-only parser suite now includes explicit rejection cases for:
- authentication envelopes that attempt to introduce unapproved `key_id` or `signature` fields;
- empty ACL evidence references;
- unknown ACL object names;
- a directory identity that repeats the volume-root file ID.

These cases intentionally do not implement signature verification, freshness, or anti-rollback. In particular, accepting only `NOT_QUALIFIED` is a schema guard, not a cryptographic authentication result. The candidate wire format remains unfrozen.
