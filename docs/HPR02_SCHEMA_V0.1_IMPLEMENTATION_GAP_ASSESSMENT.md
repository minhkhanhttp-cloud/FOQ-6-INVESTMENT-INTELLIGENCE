# HPR-02 Schema v0.1 — Implementation Gap Assessment

**Current state: schema-only T0 PASS; cross-record validator tests PASS; full evidence closure and HPR-02 qualification remain BLOCKED.**

Reference contract: \`FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md\` on the independent qualification-contract branch.

## Confirmed implementation and test evidence

- Six core JSON Schema Draft 2020-12 documents exist, with root and nested objects closed against undeclared properties.
- One supplementary checksum-manifest schema defines the supporting inventory referenced by the six core records; it is not a seventh core evidence record.
- RFC 8785 / \`rfc8785==0.1.4\` is selected and recorded in Run Manifest and Final Result harness identity.
- Seven Python distributions are pinned and wheel hashes are enforced for Ubuntu 24.04 / CPython 3.12.12.
- The read-only structural validator processes seven valid, seven missing-required-field, and 35 adversarial synthetic vectors.
- Latest successful schema-only T0 run: **49/49 vectors passed**.
- RFC 8785 selected Appendix B number samples, section 3.2.2 bytes, UTF-16 property ordering, duplicate keys, non-finite values, unsafe integers, and invalid Unicode guards passed.
- A fail-closed in-memory JSONL event parser rejects missing terminal LF, truncated records, duplicate keys, invalid UTF-8, blank lines and non-event records.
- A read-only in-memory checksum-manifest verifier checks detached raw manifest bytes, duplicate JSON keys, expected detached SHA-256, exact artifact paths, unique IDs/paths, byte lengths, artifact SHA-256 digests, raw-byte scope, and rejects self-inclusion or unlisted/missing artifacts.
- A pure in-memory cross-record validator now checks run/test identity, repository/harness/plan/subject/tier/profile consistency, fixture declarations, event ordering, assertion closure, required-test aggregation, fault proof, artifact references, sentinel pairs, immutable sentinel state, and relative path safety.
- Cross-record tests: **21 passed**, covering both an intentionally incomplete bundle (must remain BLOCKED) and a complete synthetic bundle (may PASS), plus mismatch, ordering, missing-evidence, fault, assertion, path, and sentinel adversarial cases.
- JSONL/parser and RFC 8785 tests: **19 passed** on the latest workflow.
- The cross-record validator does not read files or perform filesystem operations; tests load synthetic records and pass them in memory.
- T0 sets `PYTHONDONTWRITEBYTECODE=1` and finishes by asserting a clean Git worktree and no `__pycache__`/`.pyc` files; the latest read-only audit step passed.
- Existing \`requirements-test.txt\` remains at its original \`jsonschema>=4.23,<5\` range and is not changed by the schema PR.

## Current validation boundary

The successful 49/49 T0 run proves structural behavior of six core records plus the supplementary checksum manifest, and selected canonicalization vectors only. Latest suites: 19 parser/JCS tests, 21 checksum-manifest tests and 21 cross-record tests passed. The test-case `test_requirement` field is an implementation extension needed to reconcile required/optional test counts; it is not yet reflected in the normative contract and must be reconciled before adoption. It does not establish evidence authenticity, completeness, durable storage, updater safety, filesystem crash behavior, or HPR-02 qualification.

The in-memory cross-record validator correctly classifies the current synthetic bundle as **BLOCKED** because:
- no after-sentinel capture is present;
- the referenced checksum manifest is not present in the supplied artifact inventory;
- no \`run_finalized\` event is present;
- the synthetic assertion evidence reference is unresolved;
- the final record explicitly reports evidence validation as false;
- the required test result itself is BLOCKED.

The test suite also constructs a separate complete synthetic bundle with a supplied artifact inventory to verify that the validator can reach PASS when all modeled closure conditions are satisfied. That is a logic test, not proof of artifact authenticity or durable storage.

## Remaining gaps against the normative evidence specification

| Requirement | Current state | Required next action |
|---|---|---|
| Required/optional test designation | Implementation adds required `test_requirement` so Final Result counts can be reconciled; the normative spec does not yet define this field | Explicitly accept this extension and update the normative specification before schema adoption |
| Test ID resolves to immutable qualification-plan snapshot | Test-case digest is checked; plan-to-test ID mapping is not loaded | Add immutable plan snapshot input and mapping validation |
| Artifact/checksum manifest record model | Supplementary checksum-manifest schema and in-memory exact-byte verifier implemented; detached digest equality and artifact bytes are tested; cross-record tests consume its returned artifact inventory | Independently verify the checksum-manifest file's detached provenance and durable storage; integrate caller-side byte acquisition only after separate authorization |
| Event JSONL parser and partial final line | In-memory parser implemented; complete line, terminal LF, truncation, duplicate keys, invalid UTF-8, blank lines and record type are tested | Integrate with cross-record input loading and independently verify append-only durability; no filesystem writer is authorized |
| Full event lifecycle closure | \`run_created\` and \`run_finalized\` are checked; other transition semantics remain partial | Add transition matrix and event-type-specific sequence tests |
| Sentinel metadata coverage | Before/after identity, object set, immutable content and normalized paths are checked | Add owner-class/mutation-policy reconciliation and unsupported metadata rules |
| Secret detection/redaction | No real environment is collected; deterministic redaction scanner not yet implemented | Add synthetic-only secret-pattern policy tests before any evidence publication |
| SQLite logical verification | Not implemented | Keep out of scope until separate synthetic-only contract and tests exist |
| Profile downgrade and plan migration | Tier/profile equality and test permitted profiles are checked; downgrade history is not modeled | Add explicit profile-transition records and rejection tests |
| Filesystem race/symlink/TOCTOU resistance | Structural validator rejects symlink path components; cross-record validator only handles logical relative paths | Independent review plus separate path-resolution qualification before any filesystem fixture |
| Cross-platform JCS conformance | Linux CPython 3.12.12 tested | Add independent implementation and second-platform byte-for-byte comparison |
| Evidence authenticity and durable storage | Not established by hashes or in-memory checks | Require provenance, artifact-service identity, retention and durability evidence |

## Acceptance boundary

- Schema-only T0 is PASS for the exact tested commit and 43 vectors.
- Cross-record validator unit tests are PASS for the exact tested commit and synthetic bundle cases.
- The current synthetic evidence bundle remains BLOCKED by design.
- No real fixture has been created.
- No T1, updater, cleanup, fault injection, installer/uninstaller, or production operation is authorized.
- HPR-02 remains **FAIL / BLOCKED**.

## Next gated sequence

1. Freeze and independently review the six schemas, canonicalizer lock and 43-vector T0 evidence.
2. Complete the checksum-manifest schema and read-only artifact resolver.
3. Add plan-snapshot/test-ID mapping and full event JSONL framing validation.
4. Expand sentinel metadata, fault transition, redaction and profile-downgrade adversarial tests.
5. Independently inspect every validator path for writes, symlink traversal, unbounded reads, path escape, and false PASS conditions.
6. Only after independent acceptance may a separate authorization request consider filesystem fixture creation. T1 remains a later, separately authorized gate.

No updater, installer, cleanup, fault-injection, VM-control, TPM, or production operation is authorized by this sequence.
