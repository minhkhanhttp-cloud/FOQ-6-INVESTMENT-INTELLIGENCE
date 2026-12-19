import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from foq6.storage import (
    SQLiteObservationStore, StorageBudgetError, StorageIntegrityError, StoragePolicy,
)


def observation(identifier="OBS-1", ticker="VIB", date="2026-12-18", value=13000):
    return {
        "observation_id": identifier, "ticker": ticker, "metric": "close",
        "trading_date": date, "source_id": "SYNTHETIC_ONLY",
        "retrieved_at": "2026-12-18T10:00:00+07:00",
        "verification_status": "UNVERIFIED", "value": value,
    }


class StorageTests(unittest.TestCase):
    def test_insert_and_indexed_ticker_date_query(self):
        with tempfile.TemporaryDirectory() as folder:
            store = SQLiteObservationStore(Path(folder) / "market.sqlite3")
            store.insert_observations([
                observation(), observation("OBS-2", "DPM", "2026-12-17", 19300),
                observation("OBS-3", "VIB", "2026-12-17", 12900),
            ])
            result = store.query("vib", "2026-12-17", "2026-12-18")
            self.assertEqual([x["observation_id"] for x in result], ["OBS-3", "OBS-1"])
            self.assertEqual(result[0]["value"], 12900)

    def test_database_budget_blocks_write_without_deleting_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "market.sqlite3"
            store = SQLiteObservationStore(path, StoragePolicy(
                max_database_bytes=1, min_free_disk_bytes=0
            ))
            with self.assertRaises(StorageBudgetError):
                store.insert_observations([observation()])
            self.assertEqual(store.query("VIB", "2020-01-01", "2030-01-01"), [])

    def test_page_allocation_over_budget_rolls_back_transaction(self):
        import json
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "market.sqlite3"
            initial = SQLiteObservationStore(path, StoragePolicy(
                max_database_bytes=1024 * 1024, min_free_disk_bytes=0
            ))
            current_size = initial.database_bytes()
            records = [
                observation(f"OBS-{index}", value="x" * 1000)
                for index in range(100)
            ]
            estimated_incoming = 0
            for record in records:
                fields = (
                    str(record["observation_id"]), str(record["ticker"]).upper(),
                    str(record["metric"]), str(record["trading_date"]),
                    str(record["source_id"]), str(record["retrieved_at"]),
                    str(record["verification_status"]),
                    json.dumps(record.get("value"), ensure_ascii=False,
                               sort_keys=True, separators=(",", ":")),
                )
                estimated_incoming += sum(len(value.encode("utf-8")) for value in fields)
            tight_policy = StoragePolicy(
                max_database_bytes=current_size + estimated_incoming + 256,
                min_free_disk_bytes=0,
            )
            store = SQLiteObservationStore(path, tight_policy)
            with self.assertRaises(StorageBudgetError):
                store.insert_observations(records)
            self.assertEqual(store.query("VIB", "2020-01-01", "2030-01-01"), [])

    def test_backup_and_restore_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = SQLiteObservationStore(root / "live.sqlite3")
            store.insert_observations([observation()])
            report = store.backup(root / "backup.sqlite3")
            self.assertEqual(report["integrity"], "ok")
            restored = SQLiteObservationStore.restore(
                root / "backup.sqlite3", root / "restored.sqlite3"
            )
            self.assertEqual(restored.query("VIB", "2026-12-18", "2026-12-18")[0]["value"], 13000)

    def test_backup_includes_committed_wal_pages_without_touching_live_database(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            live_path = root / "live-wal.sqlite3"
            store = SQLiteObservationStore(
                live_path, StoragePolicy(min_free_disk_bytes=0)
            )
            writer = sqlite3.connect(live_path)
            try:
                mode = writer.execute("PRAGMA journal_mode=WAL").fetchone()[0]
                self.assertEqual(mode.lower(), "wal")
                writer.execute(
                    "INSERT INTO observations VALUES (?,?,?,?,?,?,?,?)",
                    ("WAL-1", "VIB", "close", "2026-12-18", "SYNTHETIC_ONLY",
                     "2026-12-18T10:00:00+07:00", "UNVERIFIED", "13000"),
                )
                writer.commit()
                wal_path = Path(str(live_path) + "-wal")
                self.assertTrue(wal_path.exists())
                self.assertGreater(wal_path.stat().st_size, 0)

                backup_path = root / "wal-backup.sqlite3"
                report = store.backup(backup_path)
                self.assertEqual(report["integrity"], "ok")
                restored = SQLiteObservationStore.restore(
                    backup_path, root / "wal-restored.sqlite3",
                    StoragePolicy(min_free_disk_bytes=0),
                )
                self.assertEqual(
                    restored.query("VIB", "2026-12-18", "2026-12-18")[0]["value"],
                    13000,
                )
                reopened = SQLiteObservationStore(
                    live_path, StoragePolicy(min_free_disk_bytes=0)
                )
                self.assertEqual(
                    reopened.query("VIB", "2026-12-18", "2026-12-18")[0]["value"],
                    13000,
                )
            finally:
                writer.close()

    def test_restore_rejects_corrupt_backup(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            corrupt = root / "bad.sqlite3"
            corrupt.write_bytes(b"not a sqlite database")
            with self.assertRaises(Exception):
                SQLiteObservationStore.restore(corrupt, root / "restored.sqlite3")

    def test_startup_rejects_zero_byte_database_without_initializing_over_it(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty.sqlite3"
            path.write_bytes(b"")
            with self.assertRaises(StorageIntegrityError):
                SQLiteObservationStore(path)
            self.assertEqual(path.read_bytes(), b"")

    def test_backup_refuses_to_overwrite_existing_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = SQLiteObservationStore(root / "live.sqlite3")
            store.insert_observations([observation()])
            previous = root / "existing-backup.sqlite3"
            previous.write_bytes(b"preserve this backup")
            with self.assertRaises(FileExistsError):
                store.backup(previous)
            self.assertEqual(previous.read_bytes(), b"preserve this backup")

    def test_restore_refuses_to_overwrite_existing_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = SQLiteObservationStore(root / "live.sqlite3")
            store.insert_observations([observation()])
            backup = root / "backup.sqlite3"
            store.backup(backup)
            destination = root / "existing.sqlite3"
            destination.write_bytes(b"preserve existing destination")
            with self.assertRaises(FileExistsError):
                SQLiteObservationStore.restore(backup, destination)
            self.assertEqual(destination.read_bytes(), b"preserve existing destination")

    def test_startup_rejects_valid_non_foq_sqlite_without_modifying_it(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "unrelated.sqlite3"
            connection = sqlite3.connect(path)
            try:
                connection.execute("CREATE TABLE unrelated (id INTEGER PRIMARY KEY)")
                connection.execute("INSERT INTO unrelated DEFAULT VALUES")
            finally:
                connection.close()
            original = path.read_bytes()
            with self.assertRaises(StorageIntegrityError):
                SQLiteObservationStore(path)
            self.assertEqual(path.read_bytes(), original)

    def test_restore_rejects_valid_non_foq_sqlite_backup_before_publishing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "unrelated.sqlite3"
            connection = sqlite3.connect(source)
            try:
                connection.execute("CREATE TABLE unrelated (id INTEGER PRIMARY KEY)")
                connection.execute("INSERT INTO unrelated DEFAULT VALUES")
            finally:
                connection.close()
            original = source.read_bytes()
            destination = root / "restored.sqlite3"
            with self.assertRaises(StorageIntegrityError):
                SQLiteObservationStore.restore(
                    source, destination, StoragePolicy(min_free_disk_bytes=0)
                )
            self.assertEqual(source.read_bytes(), original)
            self.assertFalse(destination.exists())

    def test_startup_rejects_corrupt_existing_database_without_overwriting_it(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "damaged.sqlite3"
            path.write_bytes(b"corrupt sqlite bytes")
            original = path.read_bytes()
            with self.assertRaises(Exception):
                SQLiteObservationStore(path)
            self.assertEqual(path.read_bytes(), original)

    def test_restore_failure_preserves_existing_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "live.sqlite3"
            live = SQLiteObservationStore(target)
            live.insert_observations([observation()])
            before = live.query("VIB", "2026-12-18", "2026-12-18")
            corrupt = root / "corrupt-backup.sqlite3"
            corrupt.write_bytes(b"invalid backup")
            with self.assertRaises(Exception):
                SQLiteObservationStore.restore(corrupt, target)
            reopened = SQLiteObservationStore(target)
            self.assertEqual(reopened.query("VIB", "2026-12-18", "2026-12-18"), before)

    def test_backup_failure_does_not_replace_previous_backup(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            live_path = root / "live.sqlite3"
            store = SQLiteObservationStore(live_path)
            store.insert_observations([observation()])
            previous_backup = root / "backup.sqlite3"
            previous_backup.write_bytes(b"previous verified backup")
            live_path.write_bytes(b"corrupted after store initialization")
            with self.assertRaises(Exception):
                store.backup(previous_backup)
            self.assertEqual(previous_backup.read_bytes(), b"previous verified backup")

    def test_restore_publication_failure_leaves_destination_absent_and_cleans_temp(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = SQLiteObservationStore(root / "live.sqlite3")
            store.insert_observations([observation()])
            backup = root / "backup.sqlite3"
            store.backup(backup)
            destination = root / "restored.sqlite3"
            with patch("foq6.storage.os.link", side_effect=OSError("simulated filesystem link failure")):
                with self.assertRaises(OSError):
                    SQLiteObservationStore.restore(backup, destination)
            self.assertFalse(destination.exists())
            self.assertEqual(list(root.glob(".restored.sqlite3.*.restore")), [])

    def test_backup_publication_failure_leaves_destination_absent_and_cleans_temp(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = SQLiteObservationStore(root / "live.sqlite3")
            store.insert_observations([observation()])
            destination = root / "backup.sqlite3"
            with patch("foq6.storage.os.link", side_effect=OSError("simulated filesystem link failure")):
                with self.assertRaises(OSError):
                    store.backup(destination)
            self.assertFalse(destination.exists())
            self.assertEqual(list(root.glob(".backup.sqlite3.*.tmp")), [])
            self.assertEqual(store.query("VIB", "2026-12-18", "2026-12-18")[0]["value"], 13000)

    def test_process_termination_mid_transaction_recovers_on_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "crash.sqlite3"
            store = SQLiteObservationStore(path, StoragePolicy(min_free_disk_bytes=0))
            code = (
                "import os, sqlite3, sys; "
                "c=sqlite3.connect(sys.argv[1]); "
                "c.execute('BEGIN IMMEDIATE'); "
                "c.executemany('INSERT INTO observations VALUES (?,?,?,?,?,?,?,?)', "
                "[(f'CRASH-{i}', 'VIB', 'close', '2026-12-18', 'SYNTHETIC_ONLY', "
                "'2026-12-18T10:00:00+07:00', 'UNVERIFIED', '13000') for i in range(500)]); "
                "os._exit(23)"
            )
            child = subprocess.run([sys.executable, "-c", code, str(path)], check=False)
            self.assertEqual(child.returncode, 23)
            recovered = SQLiteObservationStore(path, StoragePolicy(min_free_disk_bytes=0))
            self.assertEqual(recovered.verify_integrity()["integrity"], "ok")
            self.assertEqual(recovered.query("VIB", "2026-12-18", "2026-12-18"), [])

    def test_process_termination_during_backup_publication_keeps_live_database_valid(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            live_path = root / "live.sqlite3"
            live = SQLiteObservationStore(live_path, StoragePolicy(min_free_disk_bytes=0))
            live.insert_observations([observation()])
            destination = root / "backup.sqlite3"
            code = (
                "import os, sys; "
                "from pathlib import Path; "
                "from foq6.storage import SQLiteObservationStore, StoragePolicy; "
                "SQLiteObservationStore._publish_new_file = staticmethod(lambda temp, target: os._exit(31)); "
                "SQLiteObservationStore(sys.argv[1], StoragePolicy(min_free_disk_bytes=0)).backup(sys.argv[2])"
            )
            child = subprocess.run([sys.executable, "-c", code, str(live_path), str(destination)], check=False)
            self.assertEqual(child.returncode, 31)
            self.assertFalse(destination.exists())
            reopened = SQLiteObservationStore(live_path, StoragePolicy(min_free_disk_bytes=0))
            self.assertEqual(reopened.verify_integrity()["integrity"], "ok")
            self.assertEqual(reopened.query("VIB", "2026-12-18", "2026-12-18")[0]["value"], 13000)
            self.assertEqual(len(list(root.glob(".backup.sqlite3.*.tmp"))), 1)

    def test_process_termination_during_restore_publication_keeps_backup_valid(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            live = SQLiteObservationStore(root / "live.sqlite3", StoragePolicy(min_free_disk_bytes=0))
            live.insert_observations([observation()])
            backup = root / "backup.sqlite3"
            live.backup(backup)
            destination = root / "restored.sqlite3"
            code = (
                "import os, sys; "
                "from foq6.storage import SQLiteObservationStore, StoragePolicy; "
                "SQLiteObservationStore._publish_new_file = staticmethod(lambda temp, target: os._exit(32)); "
                "SQLiteObservationStore.restore(sys.argv[1], sys.argv[2], StoragePolicy(min_free_disk_bytes=0))"
            )
            child = subprocess.run([sys.executable, "-c", code, str(backup), str(destination)], check=False)
            self.assertEqual(child.returncode, 32)
            self.assertFalse(destination.exists())
            SQLiteObservationStore._integrity_check(backup)
            self.assertEqual(len(list(root.glob(".restored.sqlite3.*.restore"))), 1)

    def test_empty_batch_is_noop(self):
        with tempfile.TemporaryDirectory() as folder:
            store = SQLiteObservationStore(Path(folder) / "market.sqlite3")
            self.assertEqual(store.insert_observations([])["inserted"], 0)


    def _create_windows_junction(self, alias: Path, target: Path) -> None:
        if os.name != "nt":
            self.skipTest("Windows junction qualification runs only on Windows")
        result = subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(alias), str(target)],
            capture_output=True, text=True, check=False,
        )
        if result.returncode != 0:
            raise AssertionError(
                "Windows runner must support junction creation for this qualification: "
                + (result.stderr or result.stdout).strip()
            )

    def test_backup_rejects_junction_alias_to_live_database(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            live_dir = root / "live"
            alias = root / "live-junction"
            live_dir.mkdir()
            store = SQLiteObservationStore(live_dir / "live.sqlite3")
            self._create_windows_junction(alias, live_dir)
            try:
                with self.assertRaisesRegex(ValueError, "differ"):
                    store.backup(alias / "live.sqlite3")
                self.assertEqual(
                    store.verify_integrity()["integrity"], "ok"
                )
            finally:
                alias.rmdir()

    def test_restore_rejects_junction_alias_to_restore_source(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source_dir = root / "source"
            alias = root / "source-junction"
            source_dir.mkdir()
            source = source_dir / "backup.sqlite3"
            SQLiteObservationStore(source)
            self._create_windows_junction(alias, source_dir)
            try:
                with self.assertRaisesRegex(ValueError, "differ"):
                    SQLiteObservationStore.restore(
                        source, alias / "backup.sqlite3",
                        StoragePolicy(min_free_disk_bytes=0),
                    )
                self.assertTrue(source.is_file())
                SQLiteObservationStore._integrity_check(source)
            finally:
                alias.rmdir()



if __name__ == "__main__":
    unittest.main()
