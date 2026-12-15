# FOQ-6 Phase 0.2B-0 — Offline User File Adapter

**Status:** Merged to `main` via PR #7; post-merge GitHub Actions PASS.  
**Scope:** User-supplied CSV/JSON files only.  
**Acquisition:** Manually invoked, local-file read, no network.

## Implemented

- `foq6.ingestion.file_adapter.FileAdapterConfig` requires an explicit canonical-field mapping and encoding; CSV additionally requires an explicit one-character delimiter. JSON arrays are supported directly; JSON objects require an explicit `records_key`.
- `UserFileAdapter` reads exact file bytes, creates a Phase 0.2A raw-capture record with SHA-256, and verifies the in-memory byte reference before parsing.
- Adapter-owned provenance is explicit: source type `USER_PROVIDED`, verification state `UNVERIFIED`, retrieval method `USER_SUPPLIED_FILE`, capture lineage and source-row lineage.
- CSV source values remain strings; JSON scalar types remain as supplied. No numeric/date/unit/currency/timezone conversion is performed.
- Rows with missing mapped columns, invalid canonical values, malformed shape or duplicate observation IDs are quarantined with row numbers and reasons. Original bytes remain in the raw capture; no row is silently deleted from evidence.
- Acquisition states are independent of observation verification/calculation states: `SUCCESS`, `PARTIAL`, `FAILED`, `BLOCKED`, `UNSUPPORTED`.
- Result contract records adapter/version, source/mode, timestamps, capture ID/hash, parser/mapping versions, row counts, errors/warnings/retryability and coverage slot.

## Safety and limitations

- Offline only: no HTTP, external provider, broker, credential, cookie, scheduled refresh, database, cache or trading interface.
- No inference of ticker identity, exchange, market, price basis, units, currency, date formats or timezone.
- CSV number values are strings by design; a separately reviewed explicit parser extension is required before type conversion.
- The adapter does not choose a winner among conflicting sources or calculate corporate-action adjustments.
- A duplicate observation ID is quarantined rather than overwritten; both source rows remain recoverable from the exact captured bytes.
- Raw capture uses a process-local byte reader to prove the hash/reference contract at capture time. This is not durable storage or a production retention service.

## Test coverage

Contract/regression tests cover CSV and JSON, explicit mapping, raw-byte SHA-256 and lineage, deterministic canonical replay (with a new UUID capture ID for each acquisition), partial rows, malformed JSON, duplicate headers/IDs, stale thresholds, conflict preservation, unmapped columns, missing files, unsupported formats and blocked ambiguous configuration.

Run:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

Passing tests establish only deterministic behavior for covered fixtures; they do not establish source accuracy, provider permission, investment performance or production readiness.


## Post-merge acceptance

See [PHASE_0_2B_0_POST_MERGE_AUDIT.md](PHASE_0_2B_0_POST_MERGE_AUDIT.md) for verified merge/CI evidence and limitations AUD-0B0-01 through AUD-0B0-03.