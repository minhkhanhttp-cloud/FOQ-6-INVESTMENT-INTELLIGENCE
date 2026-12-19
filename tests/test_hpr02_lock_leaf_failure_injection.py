"""Failure-injection contract for the test-only HPR-02 lock-leaf adapter.

This module deliberately has no pathname/open fallback parameter. It models the
required sequencing boundary: relative create -> handle metadata validation ->
only then may a caller perform writes or byte-range locking.
It is not production code and does not qualify the Windows API contract.
"""
from __future__ import annotations

import unittest


def _nt_success(status: int) -> bool:
    """Apply NT_SUCCESS to either signed or unsigned 32-bit NTSTATUS values."""
    return (int(status) & 0x80000000) == 0


def acquire_leaf_fail_closed(create_relative, inspect_handle, close_handle):
    """Return (handle, metadata), or fail without handing out an unvalidated handle.

    There is intentionally no pathname argument or fallback callback. A caller
    can reach write/lock operations only after this function returns.
    """
    status, handle = create_relative()
    valid_handle = handle is not None and handle != 0 and handle != -1

    if not _nt_success(status):
        if valid_handle:
            close_handle(handle)
        raise OSError("relative lock-leaf creation failed: NTSTATUS=0x%08X" % (int(status) & 0xFFFFFFFF))

    if not valid_handle:
        raise OSError("relative lock-leaf creation reported success with an invalid handle")

    try:
        metadata = inspect_handle(handle)
    except BaseException:
        # Never leak a successfully created but unvalidated leaf handle.
        close_handle(handle)
        raise

    return handle, metadata


class HPR02LockLeafFailureInjectionTests(unittest.TestCase):
    def test_relative_create_failure_never_inspects_or_returns_handle(self):
        calls = []
        writes_or_locks = []
        fallback_opens = []

        def create_relative():
            calls.append("create")
            return 0xC0000034, None  # STATUS_OBJECT_NAME_NOT_FOUND

        def inspect_handle(_handle):
            calls.append("inspect")
            raise AssertionError("metadata query must not run after create failure")

        with self.assertRaisesRegex(OSError, "0xC0000034"):
            acquire_leaf_fail_closed(create_relative, inspect_handle, lambda _h: calls.append("close"))

        self.assertEqual(calls, ["create"])
        self.assertEqual(writes_or_locks, [])
        self.assertEqual(fallback_opens, [])

    def test_failed_create_with_unexpected_handle_closes_it(self):
        calls = []
        unexpected_handle = object()

        with self.assertRaisesRegex(OSError, "0xC0000034"):
            acquire_leaf_fail_closed(
                lambda: (0xC0000034, unexpected_handle),
                lambda _h: self.fail("metadata must not be queried"),
                lambda handle: calls.append(("close", handle)),
            )

        self.assertEqual(calls, [("close", unexpected_handle)])

    def test_success_status_with_invalid_handle_fails_before_metadata(self):
        for invalid_handle in (None, 0, -1):
            with self.subTest(invalid_handle=invalid_handle):
                with self.assertRaisesRegex(OSError, "invalid handle"):
                    acquire_leaf_fail_closed(
                        lambda: (0, invalid_handle),
                        lambda _h: self.fail("metadata must not be queried"),
                        lambda _h: self.fail("invalid handle must not be closed"),
                    )

    def test_metadata_query_failure_closes_handle_before_any_write_or_lock(self):
        calls = []
        writes_or_locks = []
        fallback_opens = []
        native_handle = object()

        def inspect_handle(handle):
            self.assertIs(handle, native_handle)
            calls.append("inspect")
            raise OSError("injected metadata query failure")

        def close_handle(handle):
            self.assertIs(handle, native_handle)
            calls.append("close")

        with self.assertRaisesRegex(OSError, "injected metadata query failure"):
            acquire_leaf_fail_closed(lambda: (0, native_handle), inspect_handle, close_handle)

        self.assertEqual(calls, ["inspect", "close"])
        self.assertEqual(writes_or_locks, [])
        self.assertEqual(fallback_opens, [])

    def test_close_failure_during_metadata_error_is_not_silently_ignored(self):
        native_handle = object()

        def close_handle(handle):
            self.assertIs(handle, native_handle)
            raise OSError("injected close failure")

        with self.assertRaisesRegex(OSError, "injected close failure"):
            acquire_leaf_fail_closed(
                lambda: (0, native_handle),
                lambda _h: (_ for _ in ()).throw(OSError("injected metadata query failure")),
                close_handle,
            )

    def test_success_returns_only_after_metadata_validation(self):
        calls = []
        native_handle = object()
        expected_metadata = {"file_id": "fixture-id", "is_reparse_point": False}

        result = acquire_leaf_fail_closed(
            lambda: (0, native_handle),
            lambda handle: (calls.append(("inspect", handle)) or expected_metadata),
            lambda handle: calls.append(("close", handle)),
        )

        self.assertIs(result[0], native_handle)
        self.assertIs(result[1], expected_metadata)
        self.assertEqual(calls, [("inspect", native_handle)])


if __name__ == "__main__":
    unittest.main()
