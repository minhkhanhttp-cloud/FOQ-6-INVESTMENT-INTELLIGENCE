# Source Verification Gate Contract (Draft v0.1)

## 1. Purpose

Define a provider-neutral gate between observation provenance/verification and SI, MRD, CIE, and other downstream calculations. Freshness is not proof of source authenticity: a recent observation from an unverified source must not become a clean PASS.

This document is a design contract only. It does not authorize provider access, data retention, adapters, or live acquisition.

## 2. Separation of dimensions

Keep these dimensions distinct:

- **Source verification:** whether the source identity, acquisition path, and evidence have been verified under an approved source policy.
- **Freshness:** whether the observation is recent enough for the exact provider/product/channel/data-family/use-case policy.
- **Integrity/completeness:** whether required fields, sequence continuity, timestamps, and payload integrity are adequate.
- **Reconciliation:** whether comparable observations from multiple sources agree or have an approved resolution.
- **Module execution:** whether a particular SI/MRD/CIE calculation can safely execute from its dependencies.

No dimension may silently substitute for another. In particular, a freshness PASS cannot promote source verification UNKNOWN/UNVERIFIED to PASS.

## 3. Verification decision mapping

The canonical observation must carry an explicit verification decision and evidence reference. The vocabulary must be aligned with the existing observation schema before implementation; do not add a second competing enum if the repository already defines one.

| Source verification condition | Verification gate | Downstream effect |
|---|---|---|
| Source and acquisition path verified under an active approved policy; evidence reference present | PASS | Continue evaluating freshness, integrity and reconciliation independently |
| Source identity or acquisition path not yet verified; verification field absent; evidence insufficient | UNKNOWN | Suppress decision-grade output; do not label data verified |
| Source is explicitly disallowed, approval revoked, or evidence establishes an invalid acquisition path | BLOCKED | Block dependent outputs |
| Source evidence is internally contradictory or source identity cannot be reconciled | BLOCKED or UNKNOWN according to the approved conflict policy; never PASS | Preserve conflict diagnostics and source lineage |
| A field/source is genuinely outside the declared use case | NOT_APPLICABLE only with explicit applicability evidence | Exclude only that dependency; do not use N/A to hide missing required data |

A generic boolean such as `verified=true` is insufficient unless its provenance, policy version, scope and evidence are also recorded.

For `VERIFIED` and `CROSS_CHECKED`, the canonical observation must include all five fields: `verification_evidence_ref`, `verification_policy_id`, `verification_policy_version`, `verification_scope`, and timezone-aware `verification_evaluated_at`. Missing or malformed evidence yields `UNKNOWN`, never PASS. Evidence references are pointers only; this contract does not authorize copying or retaining restricted source payloads.
A PASS additionally requires an application-controlled trusted policy registry supplied to the evaluator. The registry entry must exist, be ACTIVE, match the policy version, and explicitly include the observation's scope. Missing registry/entry or version/scope mismatch yields UNKNOWN; REVOKED/DISALLOWED policy yields BLOCKED. A registry must be loaded from version-controlled, reviewed configuration—not from the observation payload or an untrusted provider response.

## 4. Aggregation and precedence

For required dependencies, aggregate gates conservatively:

1. Any critical BLOCKED dependency => module BLOCKED.
2. Otherwise any critical UNKNOWN dependency => module UNKNOWN.
3. Otherwise any permitted warning => PASS_WITH_WARNING.
4. PASS only when every required gate passes and all required evidence is present.
5. NOT_APPLICABLE is ignored only for a dependency explicitly declared non-applicable by the module/use-case contract. If every dependency is N/A, the module result is NOT_APPLICABLE, not PASS.

Do not treat an empty dependency list as PASS. Reject it or return UNKNOWN according to the module contract.

## 5. Required diagnostics

Every non-PASS verification result must preserve:

- verification status and reason code;
- source/provider identity and acquisition method;
- verification policy ID/version and effective period;
- evidence reference or explicit missing-evidence reason;
- evaluated-at timestamp;
- affected observation IDs and downstream dependency IDs.

Never replace missing evidence with a fabricated source identity or current timestamp.

## 6. Required regression tests

Add deterministic offline tests proving:

1. VERIFIED source + fresh observation + complete required fields can proceed to later gates.
2. UNVERIFIED source + otherwise fresh observation cannot produce module PASS.
3. Missing verification status/evidence is UNKNOWN, not PASS.
4. Conflicted or revoked source approval blocks affected dependent outputs.
5. Freshness PASS cannot promote verification UNKNOWN/BLOCKED.
6. Verification PASS cannot promote freshness UNKNOWN/BLOCKED.
7. Verification PASS and freshness PASS cannot hide a critical reconciliation conflict.
8. PASS_WITH_WARNING remains visible in module output and run manifest.
9. NOT_APPLICABLE requires explicit field/use-case applicability and cannot hide missing required inputs.
10. A truly non-applicable optional dependency does not block an otherwise valid result.
11. Every test runs only against synthetic fixtures; no provider network calls or credentials.

## 7. Acceptance gates

- Reuse and validate the repository's existing verification vocabulary and observation schema before implementation.
- Add schema validation for evidence references and policy scope.
- Add integration tests at ingestion and SI/MRD/CIE module boundaries.
- Demonstrate fail-closed behavior across combined verification, freshness, integrity and reconciliation states.
- Keep provider-specific qualification separate. No source is marked approved because this contract exists.
- Keep implementation in a Draft PR until user review; do not merge without explicit approval.

## 8. Explicit non-goals

This contract does not approve SSI MCP, SSI FastConnect, DNSE, Vietstock, FiinGroup or any other provider. It does not establish legal rights to store, cache, backtest, redistribute or process provider data. It does not create a live adapter or authorize trading.
