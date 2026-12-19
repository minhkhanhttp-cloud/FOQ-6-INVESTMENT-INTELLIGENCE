"""Storage-mechanics-only tests for the disposable HPR-02 byte-store harness.

These tests do not qualify provisioning trust, ACLs, authentication, anti-rollback,
Windows handle-relative opens, or the production RuntimeProcessLock.
"""
from __future__ import annotations

import inspect
import tempfile
import unittest
from pathlib import Path

from hpr02_test_record_store import TestOnlyRecordStore


class HPR02TestOnlyRecordStoreTests(unittest.TestCase):
    def test_constructor_accepts_no_external_path(self):
        parameters = inspect.signature(TestOnlyRecordStore).parameters
        self.assertEqual(parameters, {})
        with TestOnlyRecordStore() as store:
            self.assertTrue(store.fixture_root.is_dir())
            self.assertEqual(store.record_path.parent, store.fixture_root)
            self.assertTrue(str(store.fixture_root).startswith(tempfile.gettempdir()))

    def test_write_then_read_preserves_exact_opaque_bytes(self):
        payload = b'{"synthetic":true,"opaque":[1,2,3]}\x00\xff'
        with TestOnlyRecordStore() as store:
            target = store.write(payload)
            self.assertEqual(target, store.record_path)
            self.assertEqual(store.read(), payload)
            self.assertEqual(store.pending_files(), ())

    def test_non_bytes_payload_is_rejected_without_creating_a_record(self):
        with TestOnlyRecordStore() as store:
            with self.assertRaisesRegex(TypeError, "MUST_BE_BYTES"):
                store.write("not bytes")
            self.assertFalse(store.record_path.exists())
            self.assertEqual(store.pending_files(), ())

    def test_missing_record_is_reported(self):
        with TestOnlyRecordStore() as store:
            with self.assertRaisesRegex(FileNotFoundError, "NOT_FOUND"):
                store.read()

    def test_replace_failure_preserves_old_record_and_pending_evidence(self):
        with TestOnlyRecordStore() as store:
            store.write(b"old-complete-record")
            original_replace = store._replace

            def fail_replace(_source, _target):
                raise OSError("injected replace failure")

            store._replace = fail_replace
            with self.assertRaisesRegex(OSError, "injected replace failure"):
                store.write(b"new-candidate-record")
            store._replace = original_replace

            self.assertEqual(store.read(), b"old-complete-record")
            pending = store.pending_files()
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0].read_bytes(), b"new-candidate-record")

    def test_malformed_or_truncated_bytes_are_preserved_as_opaque_data(self):
        payload = b'{"schema_version":'
        with TestOnlyRecordStore() as store:
            store.write(payload)
            self.assertEqual(store.read(), payload)
        # Parsing and schema acceptance are intentionally outside this adapter.

    def test_symlink_record_target_is_rejected_without_touching_target(self):
        with tempfile.TemporaryDirectory() as external:
            outside = Path(external) / "outside.bin"
            outside.write_bytes(b"preserve")
            with TestOnlyRecordStore() as store:
                try:
                    store.record_path.symlink_to(outside)
                except (OSError, NotImplementedError):
                    self.skipTest("Symlink creation unavailable in this environment")
                with self.assertRaisesRegex(ValueError, "REPARSE_REJECTED"):
                    store.read()
                with self.assertRaisesRegex(ValueError, "REPARSE_REJECTED"):
                    store.write(b"must-not-follow")
                self.assertEqual(outside.read_bytes(), b"preserve")

    def test_operations_after_close_are_rejected(self):
        store = TestOnlyRecordStore()
        root = store.fixture_root
        store.close()
        with self.assertRaisesRegex(RuntimeError, "FIXTURE_CLOSED"):
            store.read()
        with self.assertRaisesRegex(RuntimeError, "FIXTURE_CLOSED"):
            store.write(b"x")
        self.assertFalse(root.exists())

    def test_context_exit_removes_only_its_owned_fixture(self):
        with tempfile.TemporaryDirectory() as external:
            sentinel = Path(external) / "preserve.txt"
            sentinel.write_bytes(b"outside-fixture")
            store = TestOnlyRecordStore()
            owned_root = store.fixture_root
            store.write(b"synthetic")
            store.close()
            self.assertFalse(owned_root.exists())
            self.assertEqual(sentinel.read_bytes(), b"outside-fixture")


if __name__ == "__main__":
    unittest.main(verbosity=2)
