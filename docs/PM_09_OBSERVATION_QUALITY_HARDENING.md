# PM-09 Observation Quality Hardening — implementation slice 0.1

**Status:** Draft implementation; provider-neutral and independent of live data adapters.

## Scope

Strengthens runtime validation of canonical market-observation metadata in `foq6/quality.py`.

- Validates optional event timestamps as timezone-aware ISO-8601 values.
- Validates trading/effective dates as canonical `YYYY-MM-DD` calendar dates.
- Rejects effective-date ranges where `effective_to` precedes `effective_from`.
- Validates that quality flags and lineage are lists of non-empty strings; quality flags must also be unique.
- Rejects blank string-valued observations.
- Retains existing requirements for explicit non-event time-basis flags, missing-value reasons/flags, canonical source and verification enums, currency codes and unique observation IDs within a batch.
- Returns defects without mutating, coercing, silently repairing or dropping source records.

## Non-goals and limits

- Does not determine whether a source is legally licensed, authoritative, fresh enough for a particular metric, or factually correct.
- Does not infer units, currencies, security identity, exchange or corporate-action treatment.
- Does not perform source reconciliation or replace PM-09 schema validation.
- Does not connect to SSI, Vietstock, VNDirect or any external provider.
- Schema and runtime validation are complementary: the schema defines the structural record contract; runtime checks add cross-field and semantic constraints.

## Tests

Synthetic regression tests cover valid records, duplicate/malformed flags, malformed lineage, invalid date formats, reversed effective-date ranges, blank string values, naive timestamps, non-event time-basis requirements, missing-value requirements and duplicate observation IDs.
