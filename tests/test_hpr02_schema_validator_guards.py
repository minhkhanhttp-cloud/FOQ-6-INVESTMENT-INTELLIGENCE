"""Unit tests for fail-closed parser guards; no fixture or host I/O."""
import math
import unittest
from pathlib import Path

from tools.hpr02_schema_validator import (
    DuplicateKeyError,
    _check_safe_numbers,
    _check_unicode_scalars,
    _pairs_no_duplicates,
    _reject_constant,
    run,
)


class ReadOnlySchemaValidatorGuardTests(unittest.TestCase):
    def test_t0_synthetic_schema_vectors_are_read_only_and_match_expectations(self):
        report = run(Path.cwd())
        self.assertEqual(report["vectors_total"], 12)
        self.assertEqual(report["vectors_passed"], 12)
        self.assertEqual(report["classification"], "PASS")
        self.assertEqual(report["side_effects"], "read-only")

    def test_duplicate_object_members_rejected(self):
        with self.assertRaises(DuplicateKeyError):
            _pairs_no_duplicates([("x", 1), ("x", 2)])

    def test_unique_object_members_preserved(self):
        self.assertEqual(_pairs_no_duplicates([("a", 1), ("b", 2)]), {"a": 1, "b": 2})

    def test_non_finite_constants_rejected(self):
        for value in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _reject_constant(value)

    def test_unsafe_integer_rejected(self):
        with self.assertRaises(ValueError):
            _check_safe_numbers({"sequence": 9007199254740992})

    def test_safe_integer_accepted(self):
        _check_safe_numbers({"sequence": 9007199254740991})

    def test_unpaired_surrogate_rejected(self):
        with self.assertRaises(ValueError):
            _check_unicode_scalars({"value": "\ud800"})

    def test_nested_non_finite_float_rejected(self):
        with self.assertRaises(ValueError):
            _check_safe_numbers({"nested": [math.inf]})


if __name__ == "__main__":
    unittest.main()
