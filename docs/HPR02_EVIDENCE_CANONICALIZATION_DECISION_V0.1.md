# HPR-02 Evidence Canonicalization Decision v0.1

## Status

**Proposed implementation pin for isolated schema-validation tooling only.** This decision does not authorize updater, fixture creation, cleanup, fault injection, production changes, or a qualification PASS.

Parent specification: `docs/FOQ6_QUALIFICATION_EVIDENCE_SCHEMA_SPECIFICATION_V0.1.md` at parent PR #64 head `750a21b741cdf2dd848e896b3bca4e89680ce28a`.

## Decision

- Canonicalization algorithm: **RFC 8785 — JSON Canonicalization Scheme (JCS)**.
- Canonical bytes: UTF-8 bytes returned by the pinned implementation; no BOM, no trailing newline, no indentation.
- Digest: SHA-256 over those exact canonical bytes; lowercase hexadecimal; digest scope recorded as `canonical_json_bytes`.
- Python JCS implementation: **`rfc8785==0.1.4`**.
- JSON Schema validator used by this isolated test tool: **`jsonschema==4.26.0`**, Draft 2020-12 validator explicitly selected.
- These are isolated qualification-tool pins; they are not application/runtime dependencies and must not be added to production install requirements.

## Why RFC 8785

The evidence specification needs deterministic bytes for hashing across machines and runtimes. RFC 8785 defines deterministic JSON serialization, including recursive property ordering and ECMAScript-compatible number serialization. Ordinary sorted-key JSON or pretty-printed JSON is not an adequate substitute.

The Python `rfc8785` package is pure Python, has no runtime dependencies, emits UTF-8 bytes, and supports Python >=3.8. PyPI lists 0.1.4 as its latest release (2024-09-27), Apache-2.0 licensed, but classifies the project as Beta and reports no PyPI provenance for the wheel. This is a supply-chain and maintenance limitation, not a claim that the implementation is independently certified.

The validator pin `jsonschema==4.26.0` supports Draft 2020-12. The repository's existing `requirements-test.txt` currently declares the broader range `jsonschema>=4.23,<5`; this schema tool uses its own exact pin rather than changing the existing test dependency policy.

## Exact artifact pins

```text
rfc8785==0.1.4 \
    --hash=sha256:520d690b448ecf0703691c76e1a34a24ddcd4fc5bc41d589cb7c58ec651bcd48
jsonschema==4.26.0 \
    --hash=sha256:d489f15263b8d200f8387e64b4c3a75f06629559fb73deb8fdfb525f2dab50ce
```

The hashes above identify the PyPI wheel artifacts observed during this decision. Installation, dependency resolution, and execution are not part of this documentation commit. Before any validator run, CI must install with hash-checking enabled and record Python version, platform, wheel hashes, and resolved transitive dependencies. The jsonschema wheel's transitive dependencies must also be fully hash-pinned in the lock file before execution; the two-line excerpt above is not a complete install lock.

## Mandatory parser and canonicalization preconditions

The validator must reject input before canonicalization if any of the following applies:

1. Duplicate object member names occur at any nesting depth.
2. The JSON contains NaN, Infinity, or -Infinity.
3. The input is not valid UTF-8 or contains invalid Unicode scalar data.
4. A numeric value cannot be represented under RFC 8785 / I-JSON IEEE-754 constraints without loss.
5. The JSON top-level value or record type violates the selected record contract.

Do not silently coerce non-string object keys, normalize Unicode strings, round numbers, or replace invalid characters. JCS does not perform Unicode normalization; distinct Unicode code-point sequences remain distinct values.

Evidence identifiers that may exceed the exact interoperable IEEE-754 integer range must be represented as strings. Numeric sequence values remain integers only within the interoperable safe range (absolute value <= 9007199254740991).

## Required conformance gates before acceptance

The pin remains a candidate until the implementation passes all of the following in an isolated test:

- RFC 8785 Appendix B vectors, byte-for-byte.
- Property ordering, nested objects, array-order preservation, escaping, Unicode, and numeric edge cases.
- Duplicate-key, non-finite-number, invalid UTF-8, invalid surrogate, and unsafe-integer rejection tests.
- Same logical object produces identical canonical bytes and SHA-256 across every supported CI operating system and supported Python version.
- Independent cross-check of selected vectors against a second RFC 8785 implementation or the RFC's published vectors.
- Dependency installation uses exact hashes and does not modify application/runtime dependency files.

Any mismatch blocks adoption; do not update expected outputs to make a failing implementation pass.

## Safety boundary

- This branch is based on PR #64 head; PR #64 and its artifacts remain unchanged.
- This decision is documentation and isolated tooling metadata only.
- No production source, updater, installer, uninstaller, workflow enablement, fixture, cleanup, fault injection, or personal-computer data is touched.
- HPR-02 remains **FAIL / BLOCKED**.
