"""Measure local SQLite footprint using synthetic metadata only.

No provider data, credentials, network calls or persistent user files are used.
"""
import argparse
import json
import sqlite3
import tempfile
import tracemalloc
from pathlib import Path


def synthetic_row(index):
    return {
        "observation_id": f"SYN-{index:09d}",
        "ticker": f"SYN{index % 100:03d}",
        "metric": "close" if index % 2 == 0 else "volume",
        "trading_date": f"2026-{(index % 12) + 1:02d}-{(index % 27) + 1:02d}",
        "value": 10000 + (index % 5000),
        "unit": "VND/share" if index % 2 == 0 else "shares",
        "source_id": "SYNTHETIC_ONLY",
        "retrieved_at": "2026-12-18T10:00:00+07:00",
        "verification_status": "UNVERIFIED",
        "payload_sha256": None,
    }


def benchmark(row_count, batch_size):
    if row_count < 1 or batch_size < 1:
        raise ValueError("row_count and batch_size must be positive")
    tracemalloc.start()
    with tempfile.TemporaryDirectory(prefix="foq6-storage-benchmark-") as temp_dir:
        db_path = Path(temp_dir) / "synthetic.sqlite3"
        connection = sqlite3.connect(db_path)
        try:
            connection.execute("PRAGMA journal_mode=DELETE")
            connection.execute("PRAGMA synchronous=NORMAL")
            connection.execute("""
                CREATE TABLE observations (
                    observation_id TEXT PRIMARY KEY,
                    ticker TEXT NOT NULL,
                    metric TEXT NOT NULL,
                    trading_date TEXT NOT NULL,
                    record_json TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE INDEX idx_observation_lookup
                ON observations(ticker, metric, trading_date)
            """)
            for start in range(0, row_count, batch_size):
                rows = []
                for index in range(start, min(start + batch_size, row_count)):
                    record = synthetic_row(index)
                    rows.append((
                        record["observation_id"], record["ticker"],
                        record["metric"], record["trading_date"],
                        json.dumps(record, sort_keys=True, separators=(",", ":")),
                    ))
                connection.executemany(
                    "INSERT INTO observations VALUES (?, ?, ?, ?, ?)", rows
                )
                connection.commit()
            connection.execute("PRAGMA optimize")
            db_bytes = db_path.stat().st_size
            sample_bytes = len(json.dumps(
                synthetic_row(0), sort_keys=True, separators=(",", ":")
            ).encode("utf-8"))
            current_bytes, peak_bytes = tracemalloc.get_traced_memory()
            count = connection.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
            result = {
                "dataset": "SYNTHETIC_ONLY",
                "rows": count,
                "batch_size": batch_size,
                "serialized_sample_bytes": sample_bytes,
                "database_bytes_including_indexes": db_bytes,
                "database_bytes_per_row": round(db_bytes / count, 2),
                "tracemalloc_current_bytes": current_bytes,
                "tracemalloc_peak_bytes": peak_bytes,
                "storage_mode": "SQLite metadata-only prototype; no raw payloads",
            }
            return result
        finally:
            connection.close()
            tracemalloc.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=10000)
    parser.add_argument("--batch-size", type=int, default=500)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.rows, args.batch_size), indent=2))


if __name__ == "__main__":
    main()
