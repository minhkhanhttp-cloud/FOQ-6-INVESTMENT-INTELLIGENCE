# HPR-02 Provisioning Record — Structural Test Gap Audit v0.1

## Status

Read-only audit of the candidate schema and its test-only parser at commit `66345c22679f7e1a89e3b02ee7245bca916ba1a6`.

**No source, schema, workflow or production code changed by this audit.** No test execution is claimed. HPR-02 remains **FAIL / BLOCKED**; the provisioning record remains unauthenticated and is not a production authorization input.

## 1. Inspected implementation

- `schemas/hpr02_provisioning_record_v0.1.schema.json`
- `tests/test_hpr02_provisioning_record_schema.py`
- `docs/WINDOWS_HPR02_PROVISIONING_RECORD_QUALIFICATION_V0.1.md`
- `docs/HPR02_ACCESSCHECK_V02_TOKEN_FIXTURE_SPEC.md`
- `docs/HPR02_DEPLOYMENT_SCOPE_DECISION_RECORD_V0.1.md`
- `docs/HPR02_PROVISIONING_RECORD_LIFECYCLE_NEGATIVE_TEST_PLAN_V0.1.md`

The parser is a pure bytes-to-dictionary structural validator. It does not open, publish, replace, delete, recover, lock or otherwise manage a record file. It is not imported by production code.

## 2. What the current tests establish

The test module covers strict UTF-8 and JSON parsing, duplicate-key rejection (including nested objects), rejection of non-JSON constants, non-object roots, a 64 KiB input ceiling, JSON Schema validation, and selected cross-field relationships:

- ordered anchor → tenant → data parent/file identity chain;
- directory volume serial consistency;
- non-repeated file IDs including volume root;
- exactly one ACL evidence entry for each expected object name;
- ACL assessment labels must be PASS in a structurally accepted fixture;
- authentication must remain NOT_QUALIFIED.

This is useful parser/contract coverage. It does not demonstrate that any filesystem object has the identity, owner, ACL, volume or reparse attributes asserted by the input document.

## 3. Important semantic boundary: ACL evidence is declarative, not verified

The candidate schema requires each ACL object to contain `owner_sid`, `assessment` and `evidence_ref`. The parser currently verifies only:

- owner SID string shape;
- assessment enum and, in the relationship helper, that the value equals PASS;
- evidence reference is a non-empty bounded string;
- the four object names are present exactly once.

It does **not** dereference or validate `evidence_ref`, inspect a security descriptor, compare the owner SID to a live handle, decode effective token groups/restricted SIDs/privileges, or call a qualified AccessCheck/Authz evaluator.

Consequently, a synthetic fixture can contain `assessment: PASS` and a placeholder reference such as `test-fixture/data` and still be structurally accepted. That is expected for a schema fixture, but must never be described as an ACL PASS or provisioning qualification.

## 4. Other representation limits

The schema currently has no fields or verification contract for:

- authenticated issuer identity, signature/MAC, canonical serialization or verifier bootstrap;
- issuer key identifier, key rotation, revocation or trust-store provenance;
- monotonic generation, independent anti-rollback state or replay detection;
- record-store object identity, protected parent identity, publication state or atomic commit marker;
- backup lineage, recovery authority or restore authorization;
- evidence content hashes, evidence schema/version or binding between evidence and exact observed object handles;
- policy approval provenance or an owner-approved deployment profile.

Some of these are deliberately absent because v0.1 fixes authentication to NOT_QUALIFIED and the deployment decision remains open. Do not add guessed fields and imply that the missing security semantics have been solved.

## 5. Test cases not present in the current parser suite

The current test module does not contain persistent-storage lifecycle tests. In particular, it does not exercise:

- writing or reading a record file from a temporary directory;
- interrupted writes, atomic publication or directory durability;
- concurrent readers/writers or provisioning serialization;
- record replacement between validation and use;
- crash recovery, stale temporary-file handling or cleanup failure;
- replaying an old valid-looking record or restoring an old backup;
- authentication envelope tampering or issuer/key lifecycle.

The previous lifecycle negative-test plan correctly marks issuer authenticity, replay/rollback and publication/recovery tests as policy/design gated. Storage mechanics may be considered separately, but require an approved test-only implementation proposal and fixture-isolation contract first.

## 6. Recommended next safe slice

Before adding executable storage tests:

1. Keep the existing parser and schema unchanged.
2. Review the test harness conventions for temporary-directory containment, cleanup and artifact retention.
3. Propose a test-only byte-store adapter whose root is created by the test and whose API cannot accept a production data path.
4. Add only deterministic storage-mechanics tests after review: complete write/read, truncated bytes rejected, replacement mismatch detected, concurrent publication conflict, and cleanup failure reporting.
5. Ensure all results are labelled storage-mechanics-only; never convert them into issuer, ACL, anti-rollback or HPR-02 PASS.

No test may touch the real user profile, FOQ-6 data directory, ACLs, registry, credentials, DPAPI, updater journal or runtime lock.

## 7. CI and repository state

The audit was prepared against commit `66345c22679f7e1a89e3b02ee7245bca916ba1a6`. GitHub Actions lookup for that exact SHA returned no push-triggered or pull_request-triggered workflow runs at the time of inspection. Therefore, this audit and the preceding lifecycle plan are documentation commits without exact-head CI validation.

PR #56 was rechecked and remained Open / Draft / unmerged. No production implementation or HPR-02 release gate is changed by this audit.

## Decision

The parser is structurally useful and deliberately non-authorizing. The main gap is not a missing cryptographic field alone: the candidate currently has no evidence-verification or record-store lifecycle implementation. Keep ACL assessment labels and evidence references explicitly declarative until a separately qualified evaluator binds them to observed handles and a real token. Keep authentication NOT_QUALIFIED and HPR-02 FAIL / BLOCKED.
