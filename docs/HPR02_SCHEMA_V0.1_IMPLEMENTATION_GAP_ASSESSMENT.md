# HPR-02 Schema v0.1 — Implementation Gap Assessment

**Status: T0 schema-only structural test passes for the current 12 vectors. Full evidence-validator acceptance remains BLOCKED.**

Reference contract: \`FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md\` on the independent qualification-contract branch.

## Confirmed implementation

- Six Draft 2020-12 schema files exist.
- RFC 8785 / \`rfc8785==0.1.4\` is selected and recorded in run/final harness identity.
- Seven Python distributions are pinned and wheel hashes are enforced for Ubuntu 24.04 / CPython 3.12.12.
- A read-only structural validator validates six valid and six invalid synthetic records.
- The first successful T0 run reported 12/12 expected outcomes.
- The existing FOQ-6 quality/regression workflow passed on the clean schema PR revision.
- Existing \`requirements-test.txt\` was restored to its original range and is not part of the schema PR diff.

## Gaps against the normative evidence specification

| Requirement | Current state | Required next action |
|---|---|---|
| Opaque run IDs | Schema initially constrained identifier characters; pattern removed in current revision | Re-run T0 and verify no consumer parses IDs |
| Canonicalizer recorded in harness identity | Added to Run Manifest and Final Result schemas and synthetic vectors | Verify matching identity across records |
| Positive/negative schema vectors | 6 positive + 6 missing-required-field negatives | Expand to unknown fields, unsupported versions, malformed UTC, digest, path traversal and parser truncation |
| Event sequence uniqueness/order | Not checked across multiple events | Implement cross-record validator |
| Run/test/fixture/object/assertion ID uniqueness | Not checked across records | Implement cross-record validator |
| Artifact reference closure | Not checked; no checksum-manifest record model yet | Define artifact/checksum manifest contract and resolver |
| Repository/harness/plan/subject/tier/profile consistency | Not checked between Run Manifest and Final Result | Implement cross-record identity equality checks |
| PASS aggregation | Schema now blocks several unsafe PASS states; counts and evidence closure remain cross-record concerns | Implement aggregation and adversarial PASS rejection tests |
| Sentinel before/after invariants | Individual records only; no comparison engine | Implement read-only comparison over synthetic manifests |
| Fault activation proof | Not verified | Implement required-fault declared/activated/unproven reconciliation |
| Redaction and secret detection | Not implemented | Add bounded, deterministic secret-pattern policy tests; do not collect real environment data |
| SQLite logical verification | Not implemented | Keep out of scope until separate synthetic-only contract and tests exist |
| Truncated JSON / partial event line | Parser fails closed for malformed JSON, but explicit file-vector coverage is incomplete | Add truncated and partial-line tests |
| Zero required tests | Final-result schema now restricts zero required tests to T0/SCHEMA_ONLY | Add positive/negative vectors and cross-check run profile |

## Acceptance boundary

The successful 12/12 run proves only that the current structural schemas accept the six positive vectors and reject six records missing \`schema_version\`, while the pinned JCS package passes the current selected RFC vectors.

It does **not** prove cross-record integrity, artifact authenticity/completeness, event ordering, sentinel comparison, result aggregation, redaction, durability, updater behavior, filesystem safety, or HPR-02 qualification.

No fixture creation, T1, updater, cleanup, or fault injection is authorized by this assessment.

## Next gated sequence

1. Re-run schema-only T0 after the latest schema changes.
2. Expand schema-level adversarial vectors and test parser truncation.
3. Implement a separate read-only cross-record validator using in-memory/synthetic records only.
4. Add negative tests for each cross-record invariant and unsafe PASS claim.
5. Independently inspect the validator's filesystem access boundary and prove it has no write-capable code path.
6. Keep fixture creation and T1 blocked until review explicitly accepts all preceding evidence.

HPR-02 remains **FAIL / BLOCKED**.
