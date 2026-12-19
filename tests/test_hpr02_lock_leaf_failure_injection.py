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


def acquire_and_use_leaf_fail_closed(
    create_relative, inspect_handle, close_handle, use_validated_handle
):
    """Exercise the post-validation operation boundary with injected callbacks.

    The only handle passed to use_validated_handle is the exact handle returned
    by relative creation and inspected by inspect_handle. Any create/metadata
    failure prevents the callback from running. If the callback itself fails,
    the still-owned handle is closed before the error escapes.

    This remains an abstract contract harness: callers supply the native API
    adapters. It does not prove that a production caller has no other fallback.
    """
    handle, metadata = acquire_leaf_fail_closed(
        create_relative, inspect_handle, close_handle
    )
    try:
        result = use_validated_handle(handle, metadata)
    except BaseException:
        close_handle(handle)
        raise
    return handle, metadata, result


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


    def test_use_callback_runs_only_after_native_handle_metadata_validation(self):
        events = []
        native_handle = object()
        metadata = {"file_id": "validated-id", "link_count": 1}

        result = acquire_and_use_leaf_fail_closed(
            lambda: (events.append("relative-create") or (0, native_handle)),
            lambda handle: (events.append(("inspect", handle)) or metadata),
            lambda handle: events.append(("close", handle)),
            lambda handle, info: (
                events.append(("use", handle, info)) or "byte-range-lock-acquired"
            ),
        )

        self.assertIs(result[0], native_handle)
        self.assertIs(result[1], metadata)
        self.assertEqual(result[2], "byte-range-lock-acquired")
        self.assertEqual(
            events,
            [
                "relative-create",
                ("inspect", native_handle),
                ("use", native_handle, metadata),
            ],
        )

    def test_create_failure_never_reaches_write_or_lock_callback(self):
        events = []

        with self.assertRaisesRegex(OSError, "0xC0000034"):
            acquire_and_use_leaf_fail_closed(
                lambda: (events.append("relative-create") or (0xC0000034, None)),
                lambda _handle: self.fail("metadata must not be queried"),
                lambda _handle: events.append("close"),
                lambda _handle, _metadata: events.append("write-or-lock"),
            )

        self.assertEqual(events, ["relative-create"])

    def test_metadata_failure_closes_handle_before_write_or_lock_callback(self):
        events = []
        native_handle = object()

        def inspect(_handle):
            events.append("inspect")
            raise OSError("injected native metadata failure")

        with self.assertRaisesRegex(OSError, "injected native metadata failure"):
            acquire_and_use_leaf_fail_closed(
                lambda: (events.append("relative-create") or (0, native_handle)),
                inspect,
                lambda handle: events.append(("close", handle)),
                lambda _handle, _metadata: events.append("write-or-lock"),
            )

        self.assertEqual(
            events, ["relative-create", "inspect", ("close", native_handle)]
        )

    def test_use_callback_failure_closes_the_validated_handle(self):
        events = []
        native_handle = object()

        def use(handle, _metadata):
            self.assertIs(handle, native_handle)
            events.append("use")
            raise OSError("injected byte-range lock failure")

        with self.assertRaisesRegex(OSError, "injected byte-range lock failure"):
            acquire_and_use_leaf_fail_closed(
                lambda: (0, native_handle),
                lambda _handle: (events.append("inspect") or {"file_id": "id"}),
                lambda handle: events.append(("close", handle)),
                use,
            )

        self.assertEqual(events, ["inspect", "use", ("close", native_handle)])


if __name__ == "__main__":
    unittest.main()
