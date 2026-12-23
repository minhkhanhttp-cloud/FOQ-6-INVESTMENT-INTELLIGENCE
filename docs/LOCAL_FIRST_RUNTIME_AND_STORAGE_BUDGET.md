# Local-First Runtime and Storage Budget (Draft v0.1)

**Goal:** run FOQ-6 on a normal personal computer without requiring a cloud server, Docker, a database server, or heavyweight data-science packages.

## 1. Runtime baseline

- Target runtime: CPython 3.12 (same major/minor version used by CI).
- Runtime dependency: `jsonschema>=4.23,<5` only, for Draft 2020-12 contract validation.
- Core deterministic calculations, hashing, timestamps, CSV/JSON handling, compression, and SQLite access should use the Python standard library.
- Do not add NumPy, pandas, SciPy, PyArrow, a browser automation stack, Redis, PostgreSQL, or a message broker to the default installation.
- Any optional dependency must have a documented benefit, measured memory/disk cost, and a standard-library fallback or a clear optional feature boundary.

The repository currently has deterministic Python modules and tests; this document defines the local deployment target. It does not claim a packaged desktop application or a production database has already been implemented.

## 2. Minimal installation

From the repository root on Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p "test_*.py" -v
```

On macOS/Linux:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py' -v
```

No Docker, server process, cloud account, GPU, or background scheduler is required for the offline test/calculation slice.

Run the local machine preflight before using local data storage:

```powershell
python scripts/check_local_environment.py --data-directory data/local --minimum-free-mb 512
```

This standard-library check reports Python, SQLite, the required schema package and available disk space. It performs no network access and retrieves no provider data. It creates the selected local data directory if absent. The default free-space threshold is a conservative startup guard, not a forecast of FOQ-6's eventual storage needs.

## 3. Storage tiers

### Tier A — default local research mode

- Keep source metadata, timestamps, verification state, hashes, lineage, run manifests, and derived outputs.
- Store small user-authorized inputs only when their license/retention status permits it.
- Do not store provider raw response bodies by default.
- Store references and SHA-256 hashes where the source terms permit reference metadata; a hash is not a substitute for legal permission.
- Keep synthetic fixtures in Git; never commit real market data, personal holdings, account data, credentials, or local databases.

### Tier B — optional licensed historical archive

Enable only after the provider's written terms permit the exact intended retention and use.

- Use SQLite (Python standard library) as the initial single-user store; no database server.
- Keep observations append-only and indexed by instrument, metric, trading date, source, and retrieval time.
- Store matched and negotiated activity separately; RAW and ADJUSTED price series separately.
- Avoid duplicating raw payloads across observations. If raw retention is permitted, keep one content-addressed copy and reference it by hash.
- Define retention and deletion by provider/data family. A global retention period must not override stricter source terms.
- Add export/backup and integrity-check commands before relying on the archive.

Tier B is an architecture target, not permission to retain SSI/Vietstock or any provider data. It is not yet implemented as a production storage service.

## 4. Storage minimization rules

1. **No duplicate payloads:** content hash identifies a payload; observations/manifests reference it.
2. **No unbounded logs:** rotate local diagnostic logs; exclude payload bodies, tokens, cookies and account identifiers.
3. **No silent cache:** every cache needs a TTL, source/data-family policy, invalidation rule and storage-rights approval.
4. **No derived-data assumption:** transformed/derived data retention rights must be checked separately from raw-data rights.
5. **No automatic history expansion:** collect only the fields, symbols, frequencies and history window needed by an approved analysis.
6. **No cloud dependency by default:** local files and SQLite are sufficient for a single-user workflow.
7. **No heavy columnar engine by default:** use SQLite/JSONL first; reconsider Parquet/PyArrow only if measured query/space requirements justify the additional dependency.
8. **Bound each job:** process one symbol/date range or bounded batches; avoid loading an entire multi-year market history into memory.
9. **Reproducible rebuild:** derived outputs should be rebuildable from permitted inputs, versioned parameters and run manifests.
10. **Safe backup:** local data folders are ignored by Git; encrypt backups at the operating-system/user level where sensitive personal research is present.

## 5. Initial disk and memory budget policy

No fixed byte estimate is claimed before measuring actual canonical row sizes and realistic pilot volumes.

Before enabling a persistent archive, run a synthetic benchmark and report:
- database size before/after N observations;
- average and p95 serialized observation size;
- index overhead;
- peak resident memory for a bounded batch;
- query time for a symbol/date range;
- backup size and restore/check duration.

Use the measured average row size and index overhead to project storage for 1, 3 and 5 years. Keep a configurable warning threshold and stop ingestion visibly when the configured storage budget is reached. Do not silently delete history or discard source lineage to save space.

A standard-library synthetic benchmark is provided at `scripts/benchmark_local_storage.py`:

```bash
python scripts/benchmark_local_storage.py --rows 10000 --batch-size 500
```

It creates a temporary SQLite file, stores metadata-only synthetic rows, measures database/index bytes per row and Python peak traced memory, then removes the temporary file. It does not benchmark provider payload retention or production throughput; rerun on the target computer before setting a disk budget.

The benchmark is covered by `tests/test_local_storage_benchmark.py`; the local machine preflight is covered by `tests/test_local_environment_preflight.py`.

## 6. Local directory layout

```text
FOQ-6/
  foq6/                 # source code
  schemas/              # small versioned contracts
  tests/fixtures/       # synthetic fixtures only
  docs/                 # specifications and operating notes
  data/local/           # ignored; machine-local permitted data only
  runtime/              # ignored; logs, temporary exports and checkpoints
```

## 7. Release gates before personal-machine deployment

- Full schema and regression suite passes on Python 3.12.
- Clean installation succeeds in a fresh virtual environment using only `requirements.txt`.
- No test requires network access or real provider credentials.
- No secrets or real data appear in Git status, test fixtures, logs or CI artifacts.
- A small synthetic benchmark records disk/memory use and confirms bounded processing.
- Any provider-specific persistence remains disabled until rights are confirmed.
- A one-command launcher and backup/restore procedure are separate deliverables; do not advertise them as implemented until tested on Windows.

## 8. Explicit non-goals

This lightweight profile does not add live SSI MCP connectivity, FastConnect, unattended polling, order execution, a web server, a cloud database, or durable provider-data retention. Those require separate qualification and user approval.
