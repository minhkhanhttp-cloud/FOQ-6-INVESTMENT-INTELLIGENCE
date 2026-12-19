"""Test-only validation for the HPR-02 provisioning-record candidate schema.

This module does not authenticate records and is not imported by production code.
A passing test means only that the candidate document is structurally coherent.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


SCHEMA_PATH = (
    Path(__file__).resolve().parents[1]
    / "schemas"
    / "hpr02_provisioning_record_v0.1.schema.json"
)
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
Draft202012Validator.check_schema(SCHEMA)
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
MAX_RECORD_BYTES = 64 * 1024


class DuplicateKeyError(ValueError):
    pass


def _reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError("duplicate JSON object key: " + key)
        result[key] = value
    return result


def _reject_non_json_constant(value):
    raise ValueError("non-JSON numeric constant: " + value)


def load_candidate_record(raw: bytes) -> dict:
    """Strictly parse and structurally check; never authenticates the record."""
    if not isinstance(raw, bytes):
        raise TypeError("record input must be bytes")
    if len(raw) > MAX_RECORD_BYTES:
        raise ValueError("record exceeds maximum size")
    decoded = raw.decode("utf-8", errors="strict")
    record = json.loads(
        decoded,
        object_pairs_hook=_reject_duplicate_keys,
        parse_constant=_reject_non_json_constant,
    )
    if not isinstance(record, dict):
        raise ValueError("record root must be an object")
    errors = sorted(VALIDATOR.iter_errors(record), key=lambda e: list(map(str, e.path)))
    if errors:
        first = errors[0]
        location = "/".join(str(part) for part in first.absolute_path)
        raise ValueError(f"schema validation failed at {location}: {first.message}")
    _validate_candidate_relationships(record)
    return record


def _validate_candidate_relationships(record: dict) -> None:
    """Checks relationships JSON Schema cannot express; test-only, not trust."""
    volume = record["volume"]
    directories = record["directories"]
    expected_parent = volume["root_file_id"]
    expected_serial = volume["file_id_info_volume_serial"]
    observed_ids = [expected_parent]
    for component in directories:
        if component["parent_file_id"] != expected_parent:
            raise ValueError("directory parent identity chain mismatch")
        if component["volume_serial"] != expected_serial:
            raise ValueError("directory volume identity mismatch")
        child_file_id = component["file_id"]
        if child_file_id in observed_ids:
            raise ValueError("directory identity chain contains a repeated file ID")
        expected_parent = child_file_id
        observed_ids.append(child_file_id)
    acl_names = [item["object_name"] for item in record["security"]["objects"]]
    if len(acl_names) != len(set(acl_names)) or set(acl_names) != {
        "volume_root", "anchor", "tenant", "data"
    }:
        raise ValueError("ACL evidence must cover each protected object exactly once")
    if any(item["assessment"] != "PASS" for item in record["security"]["objects"]):
        raise ValueError("ACL assessment is not PASS")
    if record["authentication"]["status"] != "NOT_QUALIFIED":
        raise ValueError("candidate schema cannot represent authenticated records")


def valid_candidate_record() -> dict:
    root = "A" * 32
    anchor = "B" * 32
    tenant = "C" * 32
    data = "D" * 32
    sid = "S-1-5-18"
    serial = "0123456789ABCDEF"
    common = {
        "volume_serial": serial,
        "is_directory": True,
        "is_reparse_point": False,
        "reparse_tag": "0x00000000",
        "identity_api": "GetFileInformationByHandleEx(FileIdInfo)",
    }
    return {
        "schema_version": "0.1",
        "policy_id": "hpr02.local-ntfs.v0",
        "record_id": "7b4e9d7c-8f2c-4b39-a4b1-1e4a2b1f6d10",
        "issued_at_utc": "2026-12-19T00:00:00Z",
        "provisioner": {
            "tool": "foq6-provisioner",
            "version": "0.1.0",
            "windows_build": "10.0.26100",
            "identity_api": "GetFileInformationByHandleEx(FileIdInfo)",
            "operator_sid": sid,
        },
        "volume": {
            "volume_guid_path": "\\\\?\\Volume{12345678-1234-5678-9abc-1234567890ab}\\",
            "drive_type": 3,
            "filesystem": "NTFS",
            "win32_volume_serial": "1234ABCD",
            "file_id_info_volume_serial": serial,
            "root_file_id": root,
            "identity_api": "GetFileInformationByHandleEx(FileIdInfo)",
        },
        "directories": [
            {"name": "anchor", "parent_file_id": root, "file_id": anchor, **common},
            {"name": "tenant", "parent_file_id": anchor, "file_id": tenant, **common},
            {"name": "data", "parent_file_id": tenant, "file_id": data, **common},
        ],
        "security": {
            "acl_policy_id": "foq6-protected-root.v1",
            "objects": [
                {"object_name": name, "owner_sid": sid, "assessment": "PASS",
                 "evidence_ref": "test-fixture/" + name}
                for name in ("volume_root", "anchor", "tenant", "data")
            ],
            "evaluator_version": "test-only/0.1",
            "evaluated_at_utc": "2026-12-19T00:00:00Z",
        },
        "authentication": {"status": "NOT_QUALIFIED"},
    }


class HPR02ProvisioningRecordCandidateTests(unittest.TestCase):
    def test_schema_is_valid_and_candidate_record_is_structurally_accepted(self):
        record = valid_candidate_record()
        loaded = load_candidate_record(json.dumps(record).encode("utf-8"))
        self.assertEqual(loaded["authentication"]["status"], "NOT_QUALIFIED")

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaisesRegex(DuplicateKeyError, "duplicate JSON object key"):
            load_candidate_record(b'{"schema_version":"0.1","schema_version":"0.1"}')

    def test_invalid_utf8_is_rejected(self):
        with self.assertRaises(UnicodeDecodeError):
            load_candidate_record(b'{"schema_version":"0.1"}\xff')

    def test_non_json_nan_constant_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-JSON numeric constant"):
            load_candidate_record(b'{"value":NaN}')

    def test_missing_required_field_is_rejected(self):
        record = valid_candidate_record()
        del record["volume"]["root_file_id"]
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_non_fixed_volume_is_rejected(self):
        record = valid_candidate_record()
        record["volume"]["drive_type"] = 2
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_non_ntfs_filesystem_is_rejected(self):
        record = valid_candidate_record()
        record["volume"]["filesystem"] = "ReFS"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_wrong_root_file_id_breaks_first_parent_binding(self):
        record = valid_candidate_record()
        record["volume"]["root_file_id"] = "E" * 32
        with self.assertRaisesRegex(ValueError, "parent identity chain mismatch"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_unknown_schema_version_is_rejected(self):
        record = valid_candidate_record()
        record["schema_version"] = "9.9"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_unexpected_property_is_rejected(self):
        record = valid_candidate_record()
        record["unexpected"] = "must not be ignored"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_broken_parent_identity_chain_is_rejected(self):
        record = valid_candidate_record()
        record["directories"][1]["parent_file_id"] = "E" * 32
        with self.assertRaisesRegex(ValueError, "parent identity chain mismatch"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_wrong_component_volume_serial_is_rejected(self):
        record = valid_candidate_record()
        record["directories"][2]["volume_serial"] = "F" * 16
        with self.assertRaisesRegex(ValueError, "directory volume identity mismatch"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_repeated_directory_file_id_is_rejected(self):
        record = valid_candidate_record()
        record["directories"][2]["file_id"] = record["directories"][1]["file_id"]
        with self.assertRaisesRegex(ValueError, "repeated file ID"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_duplicate_acl_object_is_rejected(self):
        record = valid_candidate_record()
        record["security"]["objects"][3]["object_name"] = "tenant"
        with self.assertRaisesRegex(ValueError, "ACL evidence must cover"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_acl_unknown_or_fail_is_rejected(self):
        record = valid_candidate_record()
        record["security"]["objects"][0]["assessment"] = "UNKNOWN"
        with self.assertRaisesRegex(ValueError, "ACL assessment is not PASS"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_authentication_cannot_be_marked_qualified_in_candidate_v01(self):
        record = valid_candidate_record()
        record["authentication"]["status"] = "AUTHENTICATED"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_oversized_record_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "maximum size"):
            load_candidate_record(b" " * (MAX_RECORD_BYTES + 1))


    def test_malformed_json_is_rejected(self):
        with self.assertRaises(json.JSONDecodeError):
            load_candidate_record(b'{"schema_version":')

    def test_non_object_json_root_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "root must be an object"):
            load_candidate_record(b'[]')

    def test_nested_duplicate_json_keys_are_rejected(self):
        raw = (
            b'{"outer":{"status":"NOT_QUALIFIED",'
            b'"status":"AUTHENTICATED"}}'
        )
        with self.assertRaisesRegex(DuplicateKeyError, "duplicate JSON object key"):
            load_candidate_record(raw)

    def test_infinity_constant_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-JSON numeric constant"):
            load_candidate_record(b'{"value":Infinity}')

    def test_non_bytes_input_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "input must be bytes"):
            load_candidate_record('{"schema_version":"0.1"}')

    def test_reparse_directory_is_rejected(self):
        record = valid_candidate_record()
        record["directories"][1]["is_reparse_point"] = True
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_wrong_directory_component_order_is_rejected(self):
        record = valid_candidate_record()
        record["directories"][0], record["directories"][1] = (
            record["directories"][1], record["directories"][0]
        )
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_acl_fail_assessment_is_rejected(self):
        record = valid_candidate_record()
        record["security"]["objects"][2]["assessment"] = "FAIL"
        with self.assertRaisesRegex(ValueError, "ACL assessment is not PASS"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_record_at_size_limit_is_not_rejected_by_size_guard(self):
        # A record larger than the schema payload can still be represented
        # within the parser's documented byte ceiling by harmless JSON space.
        raw = json.dumps(valid_candidate_record()).encode("utf-8")
        padded = raw + b" " * (MAX_RECORD_BYTES - len(raw))
        self.assertEqual(len(padded), MAX_RECORD_BYTES)
        loaded = load_candidate_record(padded)
        self.assertEqual(loaded["schema_version"], "0.1")


    def test_authentication_envelope_rejects_unapproved_key_or_signature_fields(self):
        record = valid_candidate_record()
        record["authentication"]["key_id"] = "unreviewed-key"
        record["authentication"]["signature"] = "unreviewed-signature"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_empty_acl_evidence_reference_is_rejected(self):
        record = valid_candidate_record()
        record["security"]["objects"][0]["evidence_ref"] = ""
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_unknown_acl_object_name_is_rejected(self):
        record = valid_candidate_record()
        record["security"]["objects"][0]["object_name"] = "unreviewed_parent"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            load_candidate_record(json.dumps(record).encode("utf-8"))

    def test_volume_root_identity_cannot_repeat_as_anchor_identity(self):
        record = valid_candidate_record()
        # Preserve the parent chain so the negative case reaches the
        # repeated-identity check rather than failing an earlier invariant.
        record["directories"][0]["file_id"] = record["volume"]["root_file_id"]
        record["directories"][1]["parent_file_id"] = record["directories"][0]["file_id"]
        with self.assertRaisesRegex(ValueError, "repeated file ID"):
            load_candidate_record(json.dumps(record).encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
