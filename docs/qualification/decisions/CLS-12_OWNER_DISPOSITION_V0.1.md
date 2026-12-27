# CLS-12 Owner Disposition — Option B

- Project: FOQ-6 / HPR-02 cleanup lifecycle review
- Decision date: 2026-12-27
- Clause: CLS-12 — Independent result classification and test aggregation
- Owner disposition: **Option B — ACCEPT WITH CLARIFICATION**
- Acceptance level: semantic clause only

## Accepted clarification

1. The required/optional classification MUST be taken from the applicable approved, immutable plan/schema contract. At the inspected source revisions, PR #64 Section 5.1 and PR #67 Test Case schema both require `test_requirement` with exactly `required` or `optional`; no default or inference is permitted.
2. A positively failed required test yields FAIL. A required test or required evidence item that is missing, NOT RUN, BLOCKED, or unverifiable yields BLOCKED.
3. Optional-test outcomes MUST be reported separately and MUST NOT conceal, downgrade, or override a required FAIL or BLOCKED result. Caller-supplied PASS, labels, CI status, and summary counts do not override independently established required-test results.
4. Required/optional counts and result aggregation must be derived from the applicable Test Case records and checked against the final result; caller-declared summaries are not authoritative.
5. A zero-required-test suite may be treated as schema-only only where the immutable plan explicitly declares schema-only validation intent, consistent with PR #64 Section 9 and the PR #67 schema's T0 / SCHEMA_ONLY constraint. A schema constraint by itself does not prove that the plan declared that intent.
6. Until ODR-06 resolves zero-required-test / zero-obligation representation and aggregation, an absent, ambiguous, or unverifiable plan declaration is BLOCKED. No default, inferred schema-only intent, or automatic PASS is permitted.

## Source and evidence boundary

- PR #64 contract source inspected at `e29653930b2f9740bdf746e7f38db4ff33fe8f08`, including Sections 5.1 and 9.
- PR #67 schema/validator source inspected at `a141e0643a67c76a8456101be2b4d1d6266ca073`.
- Source-field alignment does not independently qualify PR #67's validator.
- Existing test coverage identified in the review does not specifically establish optional-FAIL neutrality or the zero-required/schema-only plan-intent case. No tests were rerun as part of this disposition.

## Limits

- ODR-06 remains OPEN; ODR-01..09 remain OPEN.
- No schema, validator, test, runtime, workflow, filesystem, fixture, cleanup, production, Phase A/B, release, or qualification authority is granted.
- CLS-12 is not normatively adopted; separate adoption gates and implementation authorization remain required.
- HPR-02 remains FAIL / BLOCKED; Phase A NOT APPROVED; Phase B NOT AUTHORIZED.
- PR #144 remains Draft and unmerged.
