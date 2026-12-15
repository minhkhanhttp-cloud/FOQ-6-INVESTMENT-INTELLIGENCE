# FOQ-6 Phase 0.2A — Deterministic Ingestion and Output Integration

**Status:** Implemented on feature branch; pending PR review and CI.  
**Scope:** Synthetic and user-supplied fixtures only.  
**No live adapters, credentials, network retrieval, scheduled jobs, persistent production store or trading automation.**

## Implemented components

- `foq6.ingestion.raw_capture`: frozen raw-capture record model, unique UUID per retrieval, SHA-256 over exact payload bytes, STORED / REFERENCE_ONLY / UNAVAILABLE handling, schema validation. STORED and REFERENCE_ONLY require an explicit caller-supplied reader that retrieves the referenced bytes; capture creation rejects unavailable or mismatched references.
- `foq6.ingestion.normalization`: deterministic identity-copy normalization, exact raw-capture/source-event lineage, no inferred market/unit/timezone and no unit conversion; alternate event-time basis is explicit.
- `foq6.ingestion.normalization.identify_conflict_groups`: deterministic conflict grouping that marks all competing records and preserves each original observation rather than averaging or dropping evidence.
- `foq6.ingestion.reference_data`: effective-dated identity, calendar and constituent lookups with half-open intervals and explicit UNKNOWN / STALE / CONFLICTED outcomes. No forward-fill for gaps.
- `foq6.ingestion.run_manifest`: deterministic input-snapshot hashes, canonical parameter hash, output hash and schema-validated run manifests.
- `foq6.ingestion.output_envelope`: SI/MRD/CIE envelope builders, schema validation and conservative status aggregation. A module schema that cannot express missing critical payload fields does not receive fabricated zeros or placeholder tickers; the execution is represented as run-level BLOCKED with no module output.
- `foq6.ingestion.pipeline`: offline end-to-end synthetic ingestion path.

## Quality and safety invariants

- Market is required; null `observed_at` requires an alternate time basis and `TIME_BASIS_NON_EVENT`.
- The normalizer does not infer units, currency, timezone, instrument identity, price basis or market.
- Raw and adjusted prices remain distinct; matched and negotiated volume are not combined.
- Stale and conflicted observations are retained with their status; conflicts are not silently reconciled.
- Security identity and exchange calendar lookups are point-in-time; gaps and overlaps do not get silently repaired.
- An empty input snapshot is represented by its own deterministic ID, not a fake observation ID.
- Execution status precedence is conservative: BLOCKED and UNKNOWN cannot be promoted to PASS by aggregation.

## Known schema limitation

The current MRD output schema requires numeric breadth/Ex-Vingroup values and non-null OMO metadata even when all inputs are unavailable. The CIE output schema requires a non-empty ticker. Until a separately reviewed schema version permits nullable target/dependency fields, a fully blocked MRD or CIE run is recorded at run level with `module_output: null`. This is intentional and prevents fabricated values or identities.

## Synthetic coverage

`tests/fixtures/phase_0_2a_scenarios.synthetic.json` covers symbol changes, overlapping identity intervals, stale reference data, calendar gaps, conflicting observations, stale observations, and RAW/ADJUSTED corporate-action price bases. Unit tests also cover raw byte hashes, capture UUIDs, missing units/market, alternate time basis, snapshots, manifests, module output schema validation and status aggregation.

## Validation

Run from repository root:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

The repository CI additionally validates every JSON Schema and the existing synthetic output/observation fixtures. A passing run establishes only deterministic behavior for the tested synthetic cases; it does not validate live data accuracy or predictive performance.
