# HPR-02 v0.2 ODR-04 Canonical JSON and Dependency Analysis 0.1

- Status: **DESIGN / REVIEW ONLY — NOT NORMATIVE**
- Related PR: #77 (documentation-only)
- Owner decision: **ODR-04 OPEN**
- Dependency: ODR-04 must be resolved before ODR-05 scope serialization/digest is frozen.
- HPR-02 disposition: **FAIL / BLOCKED**
- Baseline inspected: `test/hpr02-schema-implementation-v0.1-clean`
- Execution: no tests, builds, installations, dependency upgrades, migrations, fixture operations, or qualification actions were performed for this document.

## 1. Purpose and key finding

ODR-04 asks which canonical JSON algorithm/profile and implementation/version are authoritative for v0.2 digest-bearing records.

A significant baseline fact is already verified: the inspected v0.1 HPR-02 implementation pins **RFC 8785 / JSON Canonicalization Scheme (JCS)** and the Python package **`rfc8785==0.1.4`**. The hash-locked requirements file also pins the transitive dependency set and SHA-256 wheel hashes. The Run Manifest and Final Result schemas constrain the recorded canonicalization tuple to `RFC8785`, `rfc8785`, `0.1.4`.

The read-only v0.1 schema validator checks exact dependency versions, rejects duplicate JSON object members, rejects non-finite constants and unpaired surrogate code points, applies a safe-integer guard, and calls `rfc8785.dumps()` before calculating SHA-256 over the canonical bytes. Its tests include RFC 8785 section 3.2.2 and Appendix B number samples, UTF-16 property ordering, duplicate-key rejection, invalid UTF-8, non-finite values, unsafe integers, and unpaired surrogates. The synthetic schema-vector test asserts 49 vectors.

**This baseline evidence is not an owner decision for v0.2.** It establishes what the inspected v0.1 branch currently does, not that the v0.2 algorithm, library, runtime matrix, or compatibility policy has been approved.

## 2. Verified v0.1 baseline

| Surface | Verified baseline fact | Boundary / limitation |
|---|---|---|
| Algorithm | Run Manifest and Final Result schemas constrain algorithm to `RFC8785`. | Does not settle v0.2 owner approval. |
| Python implementation | Schema requires implementation `rfc8785`, version `0.1.4`. | One implementation pin is not cross-implementation proof. |
| Direct requirements | `jsonschema==4.26.0`, `rfc8785==0.1.4`. | Human-readable direct pins are not the complete environment lock. |
| Hash lock | `requirements-hpr02-schema.lock` pins transitive packages and wheel SHA-256 hashes for CPython 3.12 / ubuntu-24.04 / x86_64. | The declared target is not automatically every supported platform. |
| Runtime guard | Validator compares installed package versions with a fixed expected-version map. | Version equality does not prove package provenance or runtime equivalence by itself. |
| Input parsing | Duplicate keys, invalid UTF-8, non-finite constants, unpaired surrogates and unsafe integers are rejected before canonicalization. | These are input-admission guards, not a complete proof of every parser/interoperability edge case. |
| Canonical output | Validator calls `rfc8785.dumps(record)` and calculates SHA-256 over the returned bytes. | It reports canonical byte length/digest; it does not prove that every producer uses the same profile. |
| Tests | Tests contain RFC 8785 reference vectors and parser-guard cases; synthetic vector test expects 49/49. | The test source is inspected; this analysis did not execute the tests or independently verify the historical run. |

The v0.1 implementation should remain unchanged under this documentation-only task.

## 3. JCS semantic requirements to make explicit

If the owner chooses RFC 8785 for v0.2, the normative contract should identify the exact RFC and the input model rather than saying only “canonical JSON”.

At minimum, the contract should explicitly address:

1. **Input domain:** JSON values admitted by the profile, including restrictions on numeric representation and Unicode scalar validity.
2. **Duplicate object names:** reject before conversion to a map/dictionary. Once a parser has collapsed duplicate keys, the original ambiguity cannot reliably be recovered.
3. **Numbers:** use the RFC's ECMAScript-compatible IEEE-754 binary64 serialization behavior. Integer values outside the interoperable safe-integer range require an explicit policy; do not silently serialize arbitrary-precision integers as though they were universally interoperable.
4. **Non-finite values:** reject NaN and positive/negative Infinity; they are not valid JSON numbers under the selected profile.
5. **Strings and Unicode:** use the RFC-defined escaping and UTF-8 output behavior. Do not apply Unicode normalization (NFC/NFD) as an undocumented preprocessing step.
6. **Property ordering:** use JCS ordering rules (UTF-16 code-unit ordering), not the host language's default dictionary order or locale collation.
7. **Whitespace and encoding:** canonical output bytes must be exact; digest the UTF-8 canonical byte sequence, not a re-serialized display string or platform-default encoding.
8. **Failure behavior:** unsupported values or invalid input must fail closed; no fallback serializer or best-effort encoding is permitted.

The exact requirements must be checked against the selected RFC and implementation documentation during owner review. This list is a review checklist, not a replacement specification.

## 4. Digest construction and domain separation

Canonicalization and hashing are separate steps. A v0.2 digest definition should state both:

- canonicalization profile and version;
- exact input record and schema version;
- output encoding (UTF-8 canonical bytes);
- digest algorithm and output encoding (for example, SHA-256 / lowercase hexadecimal);
- whether the digest covers only the canonical record bytes or a domain-separated envelope;
- treatment of omitted properties versus explicit `null`;
- treatment of arrays (order remains significant);
- whether external referenced artifacts are included or represented only by stable identities/digests.

For decision and scope digests, a bare hash of an untyped JSON object risks cross-context reuse. A candidate construction may prefix or envelope the canonical bytes with a fixed domain identifier and version, for example a conceptual domain such as `FOQ6:HPR02:DECISION:v0.2`. This is a design option only; exact bytes, encoding, separators, and versioning must be specified before use. Do not invent an implicit prefix at implementation time.

ODR-05 depends on this decision: a scope digest is reproducible only if the exact structured scope, canonicalization profile, domain separation and schema version are fixed.

## 5. Candidate decision branches

| Branch | Description | Benefits | Risks / work required |
|---|---|---|---|
| A — Carry forward v0.1 profile | Adopt RFC 8785/JCS and the same pinned Python implementation/version for v0.2, subject to owner approval. | Lowest migration ambiguity; existing v0.1 vectors and code provide a starting point. | Must explicitly approve v0.2 semantics, runtime/platform scope, package provenance, cross-implementation vectors and upgrade policy. |
| B — RFC 8785 with a new implementation/version | Keep the algorithm but select another implementation or version. | May address maintenance, platform or security requirements. | Requires equivalence vectors, pinned artifacts, regression evidence and a compatibility/migration policy; version drift cannot be silent. |
| C — Different canonicalization profile | Select another fully specified profile. | May meet a newly identified interoperability requirement. | Highest compatibility cost; all digest-bearing contracts, vectors, tools and scope-digest dependencies need a deliberate version boundary. |

No branch is selected here. The fact that Branch A resembles v0.1 must not be interpreted as implicit approval.

## 6. Dependency and supply-chain controls

If a Python implementation remains in scope, a candidate lock policy should require:

- exact direct and transitive versions;
- cryptographic hashes for every permitted distribution artifact;
- explicit supported Python/platform/architecture matrix;
- deterministic install instructions that fail on unpinned or unhashed dependencies;
- package provenance/source and release identity recorded for review;
- no runtime fallback to another JSON serializer;
- controlled dependency updates through a separate reviewed change;
- complete regression vectors before an implementation/version change is accepted.

A pinned version alone is insufficient if the installed artifact is not the reviewed artifact. A hash-locked wheel alone is insufficient if the platform matrix is unclear or a different code path is used in production.

Do not broaden the current v0.1 lock's target platform by assumption. Any additional OS, architecture, Python version, or wheel/source-build path needs explicit qualification.

## 7. Candidate conformance and adversarial vectors

The following matrix is a proposed v0.2 coverage plan. Existing v0.1 test source already covers several items; this table does not claim that every case is missing or that any test was run.

| Area | Positive vector | Negative / adversarial vector | Required evidence |
|---|---|---|---|
| RFC reference behavior | RFC 8785 section 3.2.2 sample and Appendix B numeric samples. | Any output byte mismatch. | Exact expected canonical UTF-8 bytes. |
| Property ordering | ASCII, BMP, supplementary-plane keys exercising UTF-16 ordering. | Host-language/locale ordering substituted. | Exact canonical bytes. |
| Duplicate names | Unique keys at every nesting level. | Duplicate names at root and nested objects, including escaped-equivalent names. | Parser rejects before map collapse. |
| Unicode | Valid scalar strings and required escaping. | Invalid UTF-8, unpaired surrogates, unsupported normalization assumptions. | Explicit accept/reject behavior and exact bytes. |
| Numbers | Boundary and representative binary64 values. | NaN, infinities, unsafe integer policy violations, overflow/underflow edge cases. | Exact bytes or deterministic rejection. |
| JSON distinctions | Omitted property and explicit null tested as different records. | Accidental default insertion or null elision. | Distinct canonical bytes/digests. |
| Arrays | Stable order preserved. | Producer reorders semantically assumed “sets”. | Digest changes when order changes. |
| Cross-implementation | At least two independently maintained implementations consume the same corpus. | One implementation silently differs. | Identical bytes and digest for all accepted vectors. |
| Dependency lock | Install exact pinned artifacts in each supported matrix cell. | Missing hash, unexpected version, unsupported platform. | Fail-closed install/version report. |
| Domain separation | Same logical bytes under the same declared domain. | Same bytes reused across decision/scope/artifact domains. | Different domain-bound digest inputs and expected outputs. |
| Schema/profile evolution | Explicit versioned profile transition. | Unknown profile/version or downgrade attempt. | BLOCKED or FAIL according to whether unsupported or contradictory. |

A case-level mapping to HLV/MIG/CLAV identifiers must be verified against the actual catalogues before marking coverage closed.

## 8. Candidate validator behavior and classifications

| Condition | Candidate result | Reason |
|---|---|---|
| Owner has not approved the v0.2 profile. | BLOCKED | No authoritative profile exists for v0.2. |
| Record declares an unsupported algorithm, profile, library or version. | BLOCKED when merely unsupported; FAIL if it contradicts the run's declared approved profile. | Separate lack of capability from a proven declaration mismatch. |
| Duplicate JSON member or invalid input outside the selected profile. | FAIL for a submitted evidence record. | The record cannot be unambiguously interpreted under the profile. |
| Canonical bytes differ across required independent implementations. | FAIL | Determinism/interoperability requirement is contradicted. |
| Digest differs from recomputation over the approved canonical bytes. | FAIL | Concrete integrity mismatch. |
| Dependency version/hash/provenance cannot be established. | BLOCKED | Implementation identity is unproven. |
| A required conformance vector was not run. | NOT RUN; qualification remains BLOCKED | No evidence for that vector. |
| Profile version changes without an explicit version boundary and migration policy. | FAIL or BLOCKED depending on whether a contradiction or missing decision is established. | No silent digest reinterpretation. |

The validator must not accept a digest merely because it is syntactically 64 hexadecimal characters. It must reconstruct the exact approved canonical input and recompute the digest.

## 9. Relationship to ODR-05 and migration

ODR-05 must remain downstream of ODR-04. Before scope serialization is frozen, ODR-04 must define:

1. exact canonicalization algorithm/profile and version;
2. exact implementation/runtime and supported platform matrix, if implementation-specific;
3. accepted JSON value domain and parser rules;
4. canonical byte encoding;
5. digest algorithm and encoding;
6. domain-separation envelope, if selected;
7. compatibility and version-transition rules.

A v0.1 digest must never be reinterpreted as a v0.2 digest merely because both display as SHA-256 hex strings. A migration must preserve original bytes, algorithm/profile metadata, implementation identity and original digest; any recomputation must be a separately identified result with explicit provenance. This document does not authorize migration.

## 10. Open owner choices

ODR-04 remains OPEN. The owner must decide:

- whether v0.2 carries forward RFC 8785/JCS or adopts another fully specified profile;
- whether `rfc8785==0.1.4` remains the selected implementation or is replaced;
- supported runtime/platform/architecture matrix;
- dependency provenance and hash-lock policy;
- accepted numeric/Unicode/parser constraints;
- required independent implementation count and conformance corpus;
- domain separation rules for decision, scope and artifact digests;
- compatibility and migration policy across schema/profile versions.

No branch is selected. No package is installed or upgraded. No schema, validator, runtime, workflow, test, or migration change is authorized.

## 11. Disposition

- ODR-04: **OPEN**.
- v0.1 baseline: **RFC 8785 / `rfc8785==0.1.4` with hash-locked dependencies, verified by source inspection**.
- v0.2 profile: **NOT APPROVED**.
- Cross-implementation conformance: **NOT ESTABLISHED by this analysis**.
- Exact HLV/MIG/CLAV case mapping: **PENDING CATALOGUE REVALIDATION**.
- Test execution for this document: **NOT RUN**.
- ODR-05: **MUST REMAIN OPEN / downstream of ODR-04**.
- Schema / validator / runtime / workflow / migration changes: **NOT AUTHORIZED**.
- HPR-02: **FAIL / BLOCKED**.
