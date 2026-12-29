# HPR-02 Schema v0.1 — Implementation Gap Assessment

**Current state: schema-only T0 PASS on the previously tested implementation commit; cross-record validator tests PASS; full evidence closure and HPR-02 qualification remain BLOCKED.**

Reference contract: `FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md` on branch `test/hpr02-independent-qualification-contract-v0.1` (PR #64).

## Confirmed implementation and test evidence

- Six core JSON Schema Draft 2020-12 documents exist. Root records and most nested structures reject undeclared properties; exceptions and intentionally generic payloads are identified in the independent crosswalk below and must not be described as fully closed.
- One supplementary checksum-manifest schema defines the supporting inventory referenced by the six core records; it is not a seventh core evidence record.
- RFC 8785 / `rfc8785==0.1.4` is selected and recorded in Run Manifest and Final Result harness identity.
- Seven Python distributions are pinned and wheel hashes are enforced for Ubuntu 24.04 / CPython 3.12.12.
- The read-only structural validator processes seven valid, seven missing-required-field, and 35 adversarial synthetic vectors.
- Latest successful schema-only T0 run before the documentation-only follow-up: **49/49 vectors passed**.
- RFC 8785 selected Appendix B number samples, section 3.2.2 bytes, UTF-16 property ordering, duplicate keys, non-finite values, unsafe integers, and invalid Unicode guards passed.
- A fail-closed in-memory JSONL event parser rejects missing terminal LF, truncated records, duplicate keys, invalid UTF-8, blank lines and non-event records.
- A read-only in-memory checksum-manifest verifier checks detached raw manifest bytes, duplicate JSON keys, expected detached SHA-256, exact artifact paths, unique IDs/paths, byte lengths, artifact SHA-256 digests, raw-byte scope, and rejects self-inclusion or unlisted/missing artifacts.
- A pure in-memory cross-record validator checks run/test identity, repository/harness/plan/subject/tier/profile consistency, fixture declarations, event ordering, assertion closure, required-test aggregation, fault proof, artifact references, sentinel pairs, immutable sentinel state, and relative path safety.
- Cross-record tests: **21 passed**, covering both an intentionally incomplete bundle (must remain BLOCKED) and a complete synthetic bundle (may PASS), plus mismatch, ordering, missing-evidence, fault, assertion, path, and sentinel adversarial cases.
- JSONL/parser and RFC 8785 tests: **19 passed** on the latest workflow.
- The cross-record validator does not read files or perform filesystem operations; tests load synthetic records and pass them in memory.
- T0 sets `PYTHONDONTWRITEBYTECODE=1` and finishes by asserting a clean Git worktree and no `__pycache__`/`.pyc` files; the latest read-only audit step passed.
- Existing `requirements-test.txt` remains at its original `jsonschema>=4.23,<5` range and is not changed by the schema PR.

## Current validation boundary

The successful 49/49 T0 run proves structural behavior of six core records plus the supplementary checksum manifest, and selected canonicalization vectors only. Latest suites: 19 parser/JCS tests, 21 checksum-manifest tests and 21 cross-record tests passed. The Test Case `test_requirement` field is defined normatively in PR #64 §5.1 as a required `required`/`optional` classification with no default and explicit aggregation semantics. It is not a contract extension. PR #64 remains an open Draft proposal and is not thereby frozen or approved as a whole. The 49/49 T0 result does not establish evidence authenticity, completeness, durable storage, updater safety, filesystem crash behavior, or HPR-02 qualification.

The in-memory cross-record validator correctly classifies the current synthetic bundle as **BLOCKED** because:
- no after-sentinel capture is present;
- the referenced checksum manifest is not present in the supplied artifact inventory;
- no `run_finalized` event is present;
- the synthetic assertion evidence reference is unresolved;
- the final record explicitly reports evidence validation as false;
- the required test result itself is BLOCKED.

The test suite also constructs a separate complete synthetic bundle with a supplied artifact inventory to verify that the validator can reach PASS when all modeled closure conditions are satisfied. That is a logic test, not proof of artifact authenticity or durable storage.

## Independent normative crosswalk — PR #64 versus PR #67

Read-only source comparison was performed against the exact normative specification file on PR #64's branch and all six core schemas on PR #67's clean branch. No contract or schema file was modified by this audit.

| ID | Normative requirement | Observed implementation | Classification / consequence |
|---|---|---|---|
| XW-01 | Test IDs resolve to stable IDs in the immutable qualification-plan snapshot; renamed IDs need migration mapping | Test Case carries `plan_digest` and `plan_section`; validator checks digest consistency but does not load the immutable plan snapshot or resolve IDs against its test registry | **GAP — BLOCKING**. A self-consistent digest does not prove the test exists in the plan. |
| XW-02 | Test Case explicitly declares test-level `test_requirement`; Final Result reports required/optional test counts | PR #67 Test Case schema requires top-level `test_requirement`; its cross-record validator recomputes required/optional counts, enforces an exact one-to-one Test Case/Final Result test-result ID set, and applies required-test outcome closure. PR #64 §5.1 defines the same required field, enum (`required`/`optional`), no-default rule and aggregation semantics | **ALIGNED at the contract-field level.** Retain exact schema/validator conformance review against §5.1; this is not a contract extension or an owner-decision blocker. |
| XW-03 | Event `details` are restricted to the declared event-type schema | Event schema has one shared details object and event-specific `required` keys; fields permitted for one event type remain permitted for other event types | **PARTIAL / GAP**. Required-key checks are not event-type-specific closed schemas. |
| XW-04 | Sentinel metadata is limited to fields required by the specific assertion; unknown fields rejected by default | Sentinel object `metadata` is an unconstrained object; it does not set `additionalProperties:false` or select a versioned metadata schema | **GAP — BLOCKING for evidence adoption**. Metadata can carry arbitrary undeclared keys. |
| XW-05 | Test steps use typed, allow-listed operations; destructive actions cannot be arbitrary shell strings or wildcard paths | `operation` is enumerated, but `parameters` is an unconstrained object without operation-specific schemas | **PARTIAL / GAP**. The operation name is constrained, but parameter shape and unsafe command/path payloads are not constrained by schema. |
| XW-06 | An identified subject has product/build identity and package digest; schema-only T0 may declare subject not applicable | Run Manifest and Final Result require only `subject.status`; no conditional requires product, build and package digest when status is `identified` | **GAP**. Records can claim an identified subject while omitting its identity fields. |
| XW-07 | Sentinel metadata covers SQLite logical verification separately from raw-byte hashes | Sentinel schema permits SQLite object types but provides generic metadata only; it has no typed logical-verification fields or required checks | **GAP**. SQLite object labels do not prove logical integrity checks. |
| XW-08 | Final PASS requires all referenced evidence to exist, validate, and include environment identity | Final Result schema has a PASS conditional for evidence valid, no required assertion failures/inconclusives, complete sentinel comparison, and no unproven required faults. It does not itself require non-empty environment identity; that identity exists in Run Manifest and depends on cross-record validation | **PARTIAL**. PASS safety relies on the validator joining manifest and result; schema alone cannot enforce it. |
| XW-09 | Cross-record validator rejects missing plan test IDs, missing/gapped/reordered events, invalid references, and finalization before evidence closure | Some identity, sequence, assertion, sentinel and reference checks exist; plan snapshot resolution and complete event lifecycle semantics remain absent/partial | **GAP — BLOCKING** until explicit plan and event state-machine checks exist. |
| XW-10 | Six core records are defined; checksum manifest is a supporting inventory and not self-included | Six core schemas plus one supplementary checksum schema; checksum verifier checks raw bytes, closure, path uniqueness and self-inclusion | **ALIGNED in structure**, but authenticity, detached digest provenance and durable storage remain unqualified. |
| XW-11 | A suite with zero required tests is invalid unless the immutable qualification plan explicitly authorizes a schema-only run | Final Result schema restricts `required_test_count=0` to T0/`SCHEMA_ONLY`; it does not itself prove that the frozen plan explicitly authorizes schema-only intent | **PARTIAL / BLOCKING for a zero-required-test PASS.** Require an explicit, immutable plan-level `SCHEMA_ONLY` declaration/authorization; tier/profile labels alone are insufficient. |
| XW-12 | Stable reason codes and exact record/field locations accompany validation failures | Final Result reason codes are patterned; validator returns code sets, but field/record location coverage is not fully demonstrated | **PARTIAL**. Add location-level diagnostic tests before acceptance. |

### Crosswalk conclusions

1. The six schemas are a useful first executable translation, not a complete implementation of the normative contract.
2. The most important blockers are immutable plan/test-ID resolution, event-type-specific detail closure and lifecycle semantics, typed sentinel metadata (including SQLite logical checks), operation-specific step parameter schemas, and subject identity conditionals.
3. PR #64 §5.1 already defines `test_requirement`; XW-02 is not an extension mismatch. Verify PR #67's schema and aggregation implementation against that clause. PR #64 remains Draft/open, so this correction does not imply whole-contract freeze or approval. Do not edit PR #64 automatically as part of this implementation audit.
4. JSON Schema cannot by itself enforce all cross-record, provenance, ordering, storage, or runtime properties. Those require explicit validator rules and independent evidence.

## Remaining gaps against the normative evidence specification

| Requirement | Current state | Required next action |
|---|---|---|
| Required/optional test designation | PR #64 §5.1 defines required `test_requirement`, the `required`/`optional` enum, no default, and required/optional aggregation; PR #67 implements the field | Verify exact schema/validator behavior against §5.1, including count recomputation and required-result aggregation; no separate contract-extension approval is needed |
| Test ID resolves to immutable qualification-plan snapshot | Test-case digest is checked; plan-to-test ID mapping is not loaded | Add immutable plan snapshot input and mapping validation |
| Artifact/checksum manifest record model | Supplementary checksum-manifest schema and in-memory exact-byte verifier implemented; detached digest equality and artifact bytes are tested; cross-record tests consume its returned artifact inventory | Independently verify the checksum-manifest file's detached provenance and durable storage; integrate caller-side byte acquisition only after separate authorization |
| Event JSONL parser and partial final line | In-memory parser implemented; complete line, terminal LF, truncation, duplicate keys, invalid UTF-8, blank lines and record type are tested | Integrate with cross-record input loading and independently verify append-only durability; no filesystem writer is authorized |
| Full event lifecycle closure | `run_created` and `run_finalized` are checked; other transition semantics remain partial | Add transition matrix and event-type-specific sequence tests |
| Sentinel metadata coverage | Before/after identity, object set, immutable content and normalized paths are checked | Add owner-class/mutation-policy reconciliation and unsupported metadata rules |
| Secret detection/redaction | No real environment is collected; deterministic redaction scanner not yet implemented | Add synthetic-only secret-pattern policy tests before any evidence publication |
| SQLite logical verification | Not implemented | Keep out of scope until separate synthetic-only contract and tests exist |
| Profile downgrade and plan migration | Tier/profile equality and test permitted profiles are checked; downgrade history is not modeled | Add explicit profile-transition records and rejection tests |
| Filesystem race/symlink/TOCTOU resistance | Structural validator rejects symlink path components; cross-record validator only handles logical relative paths | Independent review plus separate path-resolution qualification before any filesystem fixture |
| Cross-platform JCS conformance | Linux CPython 3.12.12 tested | Add independent implementation and second-platform byte-for-byte comparison |
| Evidence authenticity and durable storage | Not established by hashes or in-memory checks | Require provenance, artifact-service identity, retention and durability evidence |

## Acceptance boundary

- Schema-only T0 is PASS for the exact tested implementation commit and **49 vectors**; the later documentation-only commit has not yet been shown to have an exact-HEAD workflow run.
- Cross-record validator unit tests are PASS for the exact tested implementation commit and synthetic bundle cases.
- The current synthetic evidence bundle remains BLOCKED by design.
- No real fixture has been created.
- No T1, updater, cleanup, fault injection, installer/uninstaller, or production operation is authorized.
- HPR-02 remains **FAIL / BLOCKED**.

## Next gated sequence

1. Keep PR #64 unchanged in this correction. Treat it as the current normative Draft source, not as a formally frozen or wholly approved contract; retain XW-02 as a conformance check rather than an extension decision.
2. Resolve XW-01 and XW-03 through XW-07 in an isolated schema/validator revision, using only synthetic in-memory vectors; verify XW-02 conformance to PR #64 §5.1 without treating it as a contract extension.
3. Add cross-record event lifecycle and PASS-aggregation tests for XW-08 through XW-12.
4. Freeze and independently review the six schemas, canonicalizer lock and **49-vector** T0 evidence.
5. Independently inspect every validator path for writes, symlink traversal, unbounded reads, path escape, and false PASS conditions.
6. Only after independent acceptance may a separate authorization request consider filesystem fixture creation. T1 remains a later, separately authorized gate.

No updater, installer, cleanup, fault-injection, VM-control, TPM, or production operation is authorized by this sequence.
