"""Unit tests for fail-closed parser guards; no fixture or host I/O."""
import json
import math
import struct
import unittest
from pathlib import Path

import rfc8785

from tools.hpr02_schema_validator import (
    DuplicateKeyError,
    _check_safe_numbers,
    _check_unicode_scalars,
    _pairs_no_duplicates,
    _reject_constant,
    run,
    parse_event_jsonl,
)


class ReadOnlySchemaValidatorGuardTests(unittest.TestCase):
    def test_t0_synthetic_schema_vectors_are_read_only_and_match_expectations(self):
        report = run(Path.cwd())
        self.assertEqual(report["vectors_total"], 49)
        self.assertEqual(report["vectors_passed"], 49, report["vectors"])
        self.assertEqual(report["classification"], "PASS")
        self.assertEqual(report["side_effects"], "read-only")

    def test_rfc8785_section_3_2_2_canonical_bytes(self):
        value = {
            "numbers": [333333333.33333329, 1e30, 4.50, 2e-3, 1e-27],
            "string": "€$\u000f\nA'B\"\\\\\"/",
            "literals": [None, True, False],
        }
        expected = (
            '{"literals":[null,true,false],'
            '"numbers":[333333333.3333333,1e+30,4.5,0.002,1e-27],'
            '"string":"€$\\u000f\\nA\'B\\\"\\\\\\\\\\\"/"}'
        ).encode("utf-8")
        self.assertEqual(rfc8785.dumps(value), expected)

    def test_rfc8785_appendix_b_number_samples(self):
        vectors = {
            "0000000000000000": "0",
            "8000000000000000": "0",
            "0000000000000001": "5e-324",
            "8000000000000001": "-5e-324",
            "7fefffffffffffff": "1.7976931348623157e+308",
            "ffefffffffffffff": "-1.7976931348623157e+308",
            "44b52d02c7e14af5": "9.999999999999997e+22",
            "44b52d02c7e14af6": "1e+23",
            "44b52d02c7e14af7": "1.0000000000000001e+23",
            "3eb0c6f7a0b5ed8c": "9.999999999999997e-7",
            "3eb0c6f7a0b5ed8d": "0.000001",
            "41b3de4355555555": "333333333.3333333",
            "becbf647612f3696": "-0.0000033333333333333333",
            "43143ff3c1cb0959": "1424953923781206.2",
        }
        for ieee_hex, expected in vectors.items():
            with self.subTest(ieee754=ieee_hex):
                number = struct.unpack(">d", bytes.fromhex(ieee_hex))[0]
                self.assertEqual(rfc8785.dumps(number).decode("ascii"), expected)

    def test_rfc8785_property_order_uses_utf16_code_units(self):
        value = {
            "€": "Euro Sign",
            "\r": "Carriage Return",
            "דּ": "Hebrew Letter Dalet With Dagesh",
            "1": "One",
            "😀": "Emoji: Grinning Face",
            "\u0080": "Control",
            "ö": "Latin Small Letter O With Diaeresis",
        }
        canonical = rfc8785.dumps(value)
        ordered = list(json.loads(canonical.decode("utf-8")).keys())
        self.assertEqual(ordered, ["\r", "1", "\u0080", "ö", "€", "😀", "דּ"])

    def test_jcs_rejects_non_finite_float(self):
        with self.assertRaises(Exception):
            rfc8785.dumps(float("inf"))

    def test_event_jsonl_accepts_complete_records(self):
        data = b'{"record_type":"event","sequence":0}\n{"record_type":"event","sequence":1}\n'
        self.assertEqual(len(parse_event_jsonl(data)), 2)

    def test_event_jsonl_rejects_missing_terminal_newline(self):
        with self.assertRaisesRegex(ValueError, "partial final event line"):
            parse_event_jsonl(b'{"record_type":"event"}')

    def test_event_jsonl_rejects_truncated_final_record(self):
        with self.assertRaises(ValueError):
            parse_event_jsonl(b'{"record_type":"event"\n')

    def test_event_jsonl_rejects_duplicate_keys(self):
        with self.assertRaises(DuplicateKeyError):
            parse_event_jsonl(b'{"record_type":"event","record_type":"event"}\n')

    def test_event_jsonl_rejects_invalid_utf8(self):
        with self.assertRaises(UnicodeDecodeError):
            parse_event_jsonl(b'{"record_type":"event","x":"\xff"}\n')

    def test_event_jsonl_rejects_blank_lines(self):
        with self.assertRaisesRegex(ValueError, "blank event JSONL line"):
            parse_event_jsonl(b'{"record_type":"event"}\n\n')

    def test_event_jsonl_rejects_non_event_records(self):
        with self.assertRaisesRegex(ValueError, "not an event object"):
            parse_event_jsonl(b'{"record_type":"result"}\n')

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
