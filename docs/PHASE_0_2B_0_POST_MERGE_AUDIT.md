# Phase 0.2B-0 Post-Merge Acceptance Audit

**Date:** 2026-12-15  
**Base commit:** `fd64ca8ad7faf9e5bd299ff47e0dba84a57f147c`  
**Scope:** Repository state on `main` after PR #7; documentation, adapter contract, raw-capture semantics, tests and release status.  
**Disposition:** Phase 0.2B-0 merge and CI are verified. The adapter is suitable as an offline ingestion slice, with the limitations below explicitly retained. This audit does not approve an external provider or production deployment.

## 1. Verification summary

| Check | Result | Evidence |
|---|---|---|
| PR #7 merged | PASS | Merge commit `fd64ca8ad7faf9e5bd299ff47e0dba84a57f147c` is the `main` HEAD |
| Post-merge GitHub Actions | PASS | `Schema and regression tests`, run 49564725125 |
| CSV/JSON adapter present | PASS | `foq6/ingestion/file_adapter.py` |
| Explicit mapping / parser configuration | PASS | Required mapping, encoding, CSV delimiter and JSON records key |
| Raw-byte SHA-256 / source-row lineage | PASS WITH LIMITATION | Hash and lineage are generated; durable payload retention is not implemented |
| Quarantine and conflict preservation | PASS | Invalid/unmapped/duplicate rows are quarantined; distinct observations are preserved for conflict grouping |
| External access / broker / automation boundaries | PASS | No network provider, broker connector, credentials, scheduled refresh or order execution added |

## 2. Findings

### AUD-0B0-01 — Raw-capture durability semantics

**Severity:** P1 — resolve before a decision-grade external provider feed.

The file adapter calls the raw-capture contract with `payload_storage_status=STORED` and a content-addressed URN. Verification currently uses a process-local reader closure that re-reads the source file. The implementation documentation correctly says this does not provide a durable retention service, but the capture record does not itself provide a cross-process retrieval mechanism or durable storage location.

**Risk:** A later run cannot rely on the capture ID/URN alone to retrieve the exact bytes. The SHA-256 proves the bytes observed at capture time; it does not prove future availability.

**Required resolution before external provider implementation:** define and version the meaning of `STORED`, `REFERENCE_ONLY` and `UNAVAILABLE` for actual storage backends; require a durable retrievable reference or explicitly classify the payload as non-durable/unavailable for future replay. Add a restart/new-process retrieval test. Do not claim durable retention until that test passes.

### AUD-0B0-02 — Future-dated observation handling

**Severity:** P2 — harden before provider-specific parsing.

The optional `max_age_seconds` policy marks observations stale when retrieval time minus observation time exceeds the configured threshold. A future `observed_at` currently produces a negative age and is not separately flagged by this threshold.

**Required resolution:** add a separately explicit future-skew policy (or quarantine future event timestamps) with timezone-aware tests. Do not silently clamp timestamps or rewrite source values. Effective dates and planned future records must remain distinguishable from event-time observations.

### AUD-0B0-03 — Repository status drift

**Severity:** P2 — documentation correction.

The merged repository still contains status text saying Phase 0.2A/0.2B-0 are pending PR review/CI, the Phase 0.2B-0 implementation page says pending review, and the approval register still says implementation pending. The README also describes the SI/MRD/CIE calculation slice as still under feature-branch implementation despite the current merged implementation status.

**Resolution in this PR:** synchronize status records with the verified `main` state and link this audit. Do not change module approval states merely because code is merged.

## 3. Architecture acceptance

Phase 0.2B-0 correctly remains a local, user-supplied file adapter. The adapter is separated from calculation engines and requires explicit field mapping. Source values are not silently converted. Acquisition status is separate from observation/module status. The implementation does not claim provider-wide data accuracy, legal permission, investment performance or production readiness.

The broader architecture continues to require:
- PM-09 validation before decision-grade consumption;
- effective-dated identity, exchange/calendar and point-in-time universe data;
- distinct RAW/ADJUSTED price and matched/negotiated volume series;
- conflict preservation and explicit stale/unknown states;
- offline fixture tests for any future provider parser;
- a manual, read-only, user-triggered acquisition path as the initial provider boundary.

## 4. Release decision

**Phase 0.2B-0:** accepted as merged offline implementation, with AUD-0B0-01 and AUD-0B0-02 recorded as explicit limitations/hardening items.

**Phase 0.2B-1:** not approved for implementation by this audit. Provider, data family, permitted access method, terms, retention and reconciliation authority remain user decisions. The companion provider-onboarding specification is a proposal only.

**No authorization is granted for:** Vietstock scraping or undocumented endpoints, VNDIRECT/broker access, credentials implementation, scheduled jobs, production database/storage, automated refresh, or trading automation.
