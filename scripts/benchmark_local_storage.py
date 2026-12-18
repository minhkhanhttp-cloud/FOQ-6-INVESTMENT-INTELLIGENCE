"""Benchmark the actual FOQ-6 SQLite observation schema with synthetic data only."""
import argparse
import json
from contextlib import closing
import tempfile
import time
import tracemalloc
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from foq6.storage import SQLiteObservationStore, StoragePolicy


def synthetic_observation(index):
    return {
        "observation_id": f"SYN-{index:09d}",
        "ticker": f"SYN{index % 100:03d}",
        "metric": "close" if index % 2 == 0 else "volume",
        "trading_date": f"2026-{(index % 12) + 1:02d}-{(index % 27) + 1:02d}",
        "source_id": "SYNTHETIC_ONLY",
        "retrieved_at": "2026-12-18T10:00:00+07:00",
        "verification_status": "UNVERIFIED",
        "value": 10000 + (index % 5000),
    }


def benchmark(row_count, batch_size):
    if row_count < 1 or batch_size < 1:
        raise ValueError("row_count and batch_size must be positive")
    tracemalloc.start()
    try:
        with tempfile.TemporaryDirectory(prefix="foq6-storage-benchmark-") as temp_dir:
            db_path = Path(temp_dir) / "synthetic.sqlite3"
            store = SQLiteObservationStore(
                db_path,
                StoragePolicy(max_database_bytes=512 * 1024 * 1024,
                              min_free_disk_bytes=0),
            )
            started = time.perf_counter()
            for start in range(0, row_count, batch_size):
                batch = [
                    synthetic_observation(index)
                    for index in range(start, min(start + batch_size, row_count))
                ]
                store.insert_observations(batch)
            insert_seconds = time.perf_counter() - started

            query_ticker = "SYN042"
            query_started = time.perf_counter()
            result = store.query(query_ticker, "2026-01-01", "2026-12-31", limit=100000)
            query_seconds = time.perf_counter() - query_started

            with closing(store.connect()) as connection:
                plan = connection.execute("""
                    EXPLAIN QUERY PLAN
                    SELECT observation_id FROM observations
                    WHERE ticker = ? AND trading_date >= ? AND trading_date <= ?
                    ORDER BY trading_date, metric, observation_id LIMIT 5000
                """, (query_ticker, "2026-01-01", "2026-12-31")).fetchall()
                plan_text = " | ".join(row["detail"] for row in plan)

            current_bytes, peak_bytes = tracemalloc.get_traced_memory()
            db_bytes = store.database_bytes()
            return {
                "dataset": "SYNTHETIC_ONLY",
                "rows": row_count,
                "batch_size": batch_size,
                "database_bytes_including_indexes": db_bytes,
                "database_bytes_per_row": round(db_bytes / row_count, 2),
                "insert_seconds": round(insert_seconds, 4),
                "insert_rows_per_second": round(row_count / insert_seconds, 2)
                    if insert_seconds else None,
                "query_ticker": query_ticker,
                "query_rows": len(result),
                "query_seconds": round(query_seconds, 6),
                "query_plan": plan_text,
                "query_uses_index": "idx_observations_ticker_date" in plan_text,
                "tracemalloc_current_bytes": current_bytes,
                "tracemalloc_peak_bytes": peak_bytes,
                "storage_mode": "FOQ-6 production SQLite schema; synthetic normalized observations only; no raw payloads",
            }
    finally:
        tracemalloc.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=25000)
    parser.add_argument("--batch-size", type=int, default=500)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.rows, args.batch_size), indent=2))


if __name__ == "__main__":
    main()
