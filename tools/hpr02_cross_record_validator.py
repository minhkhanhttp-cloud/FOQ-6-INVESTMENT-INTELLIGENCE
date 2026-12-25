"""Pure, read-only cross-record validator for in-memory HPR-02 evidence bundles.

This module performs no filesystem, process, network, fixture, cleanup, or updater
operations. Inputs must already have passed their individual JSON Schemas.
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Iterable
from pathlib import PurePosixPath


def validate_bundle(
    records: dict[str, Any],
    *,
    artifact_ids: Iterable[str] = (),
    artifact_paths: Iterable[str] = (),
) -> dict[str, Any]:
    """Validate identities, references, ordering, assertions, sentinels and result closure."""
    failures: set[str] = set()
    blocked: set[str] = set()

    if type(records) is not dict or type(artifact_ids) not in (list, tuple) or type(artifact_paths) not in (list, tuple):
        return _malformed()

    def fail(code: str) -> None:
        failures.add(code)

    def block(code: str) -> None:
        blocked.add(code)

    def safe_relative_path(value: Any) -> bool:
        if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
            return False
        path = PurePosixPath(value)
        return (
            not path.is_absolute()
            and ".." not in path.parts
            and "." not in path.parts
            and ":" not in value
            and path.as_posix() == value
        )

    try:
        run_manifest = records["run_manifest"]
        test_cases = records["test_cases"]
        events = records["events"]
        sentinels = records["sentinel_manifests"]
        assertion_results = records["assertion_results"]
        final_result = records["final_result"]

        if not all(type(x) is dict for x in [run_manifest, final_result]):
            return _malformed()
        if not all(type(x) is list for x in [test_cases, events, sentinels, assertion_results]):
            return _malformed()
        if not test_cases:
            block("TEST_CASES_MISSING")

        run_id = run_manifest.get("run_id")
        if not isinstance(run_id, str) or not run_id:
            fail("RUN_ID_INVALID")

        all_records = [*test_cases, *events, *sentinels, *assertion_results, final_result]
        for record in all_records:
            if type(record) is not dict or record.get("run_id") != run_id:
                fail("RUN_ID_MISMATCH")

        test_ids = [x.get("test_id") for x in test_cases]
        if any(not isinstance(x, str) or not x for x in test_ids):
            fail("TEST_ID_INVALID")
        if len(set(test_ids)) != len(test_ids):
            fail("TEST_ID_DUPLICATE")
        test_id_set = set(test_ids)

        for record in [*sentinels, *assertion_results]:
            if record.get("test_id") not in test_id_set:
                fail("TEST_ID_UNRESOLVED")
        for event in events:
            if event.get("test_id") is not None and event.get("test_id") not in test_id_set:
                fail("EVENT_TEST_ID_UNRESOLVED")

        # Immutable run identity must match between the opening manifest and final result.
        if run_manifest.get("repository") != final_result.get("repository"):
            fail("REPOSITORY_IDENTITY_MISMATCH")
        if run_manifest.get("harness") != final_result.get("harness"):
            fail("HARNESS_IDENTITY_MISMATCH")
        manifest_plan = run_manifest.get("plan", {})
        result_plan = final_result.get("plan", {})
        if manifest_plan.get("version") != result_plan.get("version") or manifest_plan.get("content_digest") != result_plan.get("content_digest"):
            fail("PLAN_IDENTITY_MISMATCH")
        if run_manifest.get("subject") != final_result.get("subject"):
            fail("SUBJECT_IDENTITY_MISMATCH")
        execution = run_manifest.get("execution", {})
        if execution.get("tier") != final_result.get("tier") or execution.get("profile") != final_result.get("profile"):
            fail("EXECUTION_PROFILE_MISMATCH")

        for case in test_cases:
            if case.get("plan_digest") != manifest_plan.get("content_digest"):
                fail("TEST_PLAN_DIGEST_MISMATCH")
            if execution.get("tier") not in case.get("permitted_tiers", []):
                fail("TEST_TIER_NOT_PERMITTED")
            if execution.get("profile") not in case.get("permitted_profiles", []):
                fail("TEST_PROFILE_NOT_PERMITTED")

        # The manifest's declared fixtures must match the immutable test-case snapshots.
        declared_fixtures = run_manifest.get("fixture_ids", [])
        case_fixtures: list[str] = []
        for case in test_cases:
            case_fixtures.extend(case.get("fixture_specification", {}).get("fixture_ids", []))
        if len(set(declared_fixtures)) != len(declared_fixtures) or len(set(case_fixtures)) != len(case_fixtures):
            fail("FIXTURE_ID_DUPLICATE")
        if set(declared_fixtures) != set(case_fixtures):
            fail("FIXTURE_ID_SET_MISMATCH")
        fixture_set = set(declared_fixtures)

        # Event order is determined by integer sequence, never by timestamps.
        event_ids = [event.get("event_id") for event in events]
        if len(set(event_ids)) != len(event_ids):
            fail("EVENT_ID_DUPLICATE")
        sequences = [event.get("sequence") for event in events]
        if any(not isinstance(x, int) or isinstance(x, bool) or x < 0 for x in sequences):
            fail("EVENT_SEQUENCE_INVALID")
        if len(set(sequences)) != len(sequences):
            fail("EVENT_SEQUENCE_DUPLICATE")
        if sequences != sorted(sequences):
            fail("EVENT_SEQUENCE_REORDERED")
        if sequences and sequences != list(range(sequences[0], sequences[0] + len(sequences))):
            fail("EVENT_SEQUENCE_GAP")
        if events and events[0].get("event_type") != "run_created":
            block("RUN_CREATED_EVENT_MISSING")
        if not any(event.get("event_type") == "run_finalized" for event in events):
            block("RUN_FINALIZED_EVENT_MISSING")

        # Artifact references must resolve inside this run's already verified artifact inventory.
        artifact_id_list = list(artifact_ids)
        artifact_path_list = list(artifact_paths)
        if len(set(artifact_id_list)) != len(artifact_id_list):
            fail("ARTIFACT_ID_DUPLICATE")
        if len(set(artifact_path_list)) != len(artifact_path_list):
            fail("ARTIFACT_PATH_DUPLICATE")
        known_artifact_ids = set(artifact_id_list)
        known_artifact_paths = set(artifact_path_list)
        for artifact_path in artifact_path_list:
            if not safe_relative_path(artifact_path):
                fail("ARTIFACT_PATH_UNSAFE")
        for event in events:
            for ref in event.get("artifact_refs", []):
                if ref not in known_artifact_ids:
                    block("ARTIFACT_REFERENCE_MISSING")
        for assertion in assertion_results:
            for ref in assertion.get("evidence_refs", []):
                if ref not in known_artifact_ids:
                    block("ASSERTION_EVIDENCE_REFERENCE_MISSING")
        checksum_ref = final_result.get("checksum_manifest_ref")
        if not safe_relative_path(checksum_ref):
            fail("CHECKSUM_MANIFEST_PATH_UNSAFE")
        if not isinstance(checksum_ref, str) or checksum_ref not in known_artifact_paths:
            block("CHECKSUM_MANIFEST_MISSING")

        # Sentinel inventory identity and before/after closure.
        sentinel_keys: set[tuple[str, str]] = set()
        sentinel_by_fixture: dict[str, dict[str, dict[str, Any]]] = {}
        for sentinel in sentinels:
            fixture_id = sentinel.get("fixture_id")
            phase = sentinel.get("capture_phase")
            if fixture_id not in fixture_set:
                fail("SENTINEL_FIXTURE_UNDECLARED")
            if phase not in {"before", "after"}:
                fail("SENTINEL_PHASE_INVALID")
            key = (fixture_id, phase)
            if key in sentinel_keys:
                fail("SENTINEL_CAPTURE_DUPLICATE")
            sentinel_keys.add(key)
            sentinel_by_fixture.setdefault(fixture_id, {})[phase] = sentinel
            if sentinel.get("capture_complete") is not True:
                block("SENTINEL_CAPTURE_INCOMPLETE")
            objects = sentinel.get("objects", [])
            object_ids = [obj.get("object_id") for obj in objects]
            paths = [obj.get("relative_path") for obj in objects]
            normalized_paths = []
            for object_path in paths:
                if not safe_relative_path(object_path):
                    fail("SENTINEL_PATH_UNSAFE")
                    continue
                normalized_paths.append(PurePosixPath(object_path).as_posix())
            if any(PurePosixPath(p).as_posix() != p for p in paths if isinstance(p, str)):
                fail("SENTINEL_PATH_NOT_NORMALIZED")
            if len(set(normalized_paths)) != len(normalized_paths):
                fail("SENTINEL_PATH_NORMALIZATION_COLLISION")
            if len(set(object_ids)) != len(object_ids):
                fail("SENTINEL_OBJECT_ID_DUPLICATE")
            if len(set(paths)) != len(paths):
                fail("SENTINEL_PATH_DUPLICATE")

        sentinel_violations = 0
        for fixture_id in fixture_set:
            pair = sentinel_by_fixture.get(fixture_id, {})
            before = pair.get("before")
            after = pair.get("after")
            if before is None or after is None:
                block("SENTINEL_BEFORE_AFTER_PAIR_MISSING")
                continue
            if before.get("volume_identity") != after.get("volume_identity") or before.get("fixture_root_identity") != after.get("fixture_root_identity"):
                fail("SENTINEL_ROOT_IDENTITY_MISMATCH")
            if before.get("sequence", -1) >= after.get("sequence", -1):
                fail("SENTINEL_CAPTURE_SEQUENCE_INVALID")
            before_objects = {obj["object_id"]: obj for obj in before.get("objects", [])}
            after_objects = {obj["object_id"]: obj for obj in after.get("objects", [])}
            if set(before_objects) != set(after_objects):
                sentinel_violations += 1
                fail("SENTINEL_OBJECT_SET_CHANGED")
                continue
            for object_id, before_obj in before_objects.items():
                after_obj = after_objects[object_id]
                if before_obj.get("mutation_policy") in {"immutable", "observe_only"}:
                    immutable_fields = ("relative_path", "object_type", "content_length", "digest", "metadata")
                    if any(before_obj.get(field) != after_obj.get(field) for field in immutable_fields):
                        sentinel_violations += 1
                        fail("IMMUTABLE_SENTINEL_CHANGED")

        sentinel_summary = final_result.get("sentinel_comparison_summary", {})
        if sentinel_summary.get("violations") != sentinel_violations:
            fail("SENTINEL_VIOLATION_COUNT_MISMATCH")
        complete_pairs = all(
            "before" in sentinel_by_fixture.get(fixture_id, {})
            and "after" in sentinel_by_fixture.get(fixture_id, {})
            for fixture_id in fixture_set
        )
        if sentinel_summary.get("complete") is True and not complete_pairs:
            fail("SENTINEL_COMPLETENESS_CLAIM_MISMATCH")

        # Assertions are resolved to the immutable test-case definition.
        definitions: dict[tuple[str, str], dict[str, Any]] = {}
        for case in test_cases:
            for definition in case.get("assertions", []):
                key = (case["test_id"], definition["assertion_id"])
                if key in definitions:
                    fail("ASSERTION_DEFINITION_DUPLICATE")
                definitions[key] = definition

        seen_assertions: set[tuple[str, str]] = set()
        required_counts = Counter()
        for result in assertion_results:
            key = (result.get("test_id"), result.get("assertion_id"))
            if key in seen_assertions:
                fail("ASSERTION_RESULT_DUPLICATE")
            seen_assertions.add(key)
            definition = definitions.get(key)
            if definition is None:
                fail("ASSERTION_DEFINITION_UNRESOLVED")
                continue
            if result.get("required") != definition.get("required"):
                fail("ASSERTION_REQUIRED_FLAG_MISMATCH")
            if result.get("operator") != definition.get("operator"):
                fail("ASSERTION_OPERATOR_MISMATCH")
            if result.get("expected") != definition.get("expected"):
                fail("ASSERTION_EXPECTED_VALUE_MISMATCH")
            if result.get("status") == "failed" and result.get("required"):
                fail("REQUIRED_ASSERTION_FAILED")
            elif result.get("status") == "inconclusive" and result.get("required"):
                block("REQUIRED_ASSERTION_INCONCLUSIVE")
            if result.get("required"):
                required_counts[result.get("status")] += 1

        for key, definition in definitions.items():
            if definition.get("required") and key not in seen_assertions:
                block("REQUIRED_ASSERTION_MISSING")

        expected_assertion_summary = {
            "required_total": sum(1 for definition in definitions.values() if definition.get("required")),
            "required_passed": required_counts["passed"],
            "required_failed": required_counts["failed"],
            "required_inconclusive": required_counts["inconclusive"],
        }
        if final_result.get("assertion_summary") != expected_assertion_summary:
            fail("ASSERTION_SUMMARY_MISMATCH")

        # Test requirement counts and test-level result closure.
        required_cases = [case for case in test_cases if case.get("test_requirement") == "required"]
        optional_cases = [case for case in test_cases if case.get("test_requirement") == "optional"]
        if len(required_cases) + len(optional_cases) != len(test_cases):
            fail("TEST_REQUIREMENT_INVALID")
        if final_result.get("required_test_count") != len(required_cases):
            fail("REQUIRED_TEST_COUNT_MISMATCH")
        if final_result.get("optional_test_count") != len(optional_cases):
            fail("OPTIONAL_TEST_COUNT_MISMATCH")

        test_results = final_result.get("test_results", [])
        result_ids = [item.get("test_id") for item in test_results]
        if len(set(result_ids)) != len(result_ids):
            fail("TEST_RESULT_DUPLICATE")
        if set(result_ids) != test_id_set:
            fail("TEST_RESULT_SET_MISMATCH")
        result_by_id = {item.get("test_id"): item for item in test_results}
        for case in test_cases:
            result = result_by_id.get(case.get("test_id"), {})
            if result.get("classification") not in {"PASS", "FAIL", "BLOCKED", "NOT RUN"}:
                fail("TEST_RESULT_CLASSIFICATION_INVALID")

        for case in required_cases:
            result = result_by_id.get(case.get("test_id"), {})
            if result.get("classification") == "FAIL":
                fail("REQUIRED_TEST_FAILED")
            elif result.get("classification") in {"BLOCKED", "NOT RUN"}:
                block("REQUIRED_TEST_NOT_PASS")
            elif result.get("classification") != "PASS":
                fail("REQUIRED_TEST_CLASSIFICATION_INVALID")

        # Required fault declarations need observable activation proof.
        required_faults: set[tuple[str, str]] = set()
        for case in test_cases:
            for fault in case.get("faults", []):
                if fault.get("required"):
                    required_faults.add((case["test_id"], fault["fault_id"]))
        activated = {
            (event.get("test_id"), event.get("fault_id"))
            for event in events if event.get("event_type") == "fault_activated"
        }
        unproven = {
            (event.get("test_id"), event.get("fault_id"))
            for event in events if event.get("event_type") == "fault_activation_unproven"
        }
        if required_faults - activated:
            block("REQUIRED_FAULT_ACTIVATION_MISSING")
        if required_faults & unproven:
            block("REQUIRED_FAULT_ACTIVATION_UNPROVEN")
        fault_summary = final_result.get("fault_activation_summary", {})
        if fault_summary.get("required_total") != len(required_faults):
            fail("FAULT_REQUIRED_COUNT_MISMATCH")
        if fault_summary.get("proven") != len(required_faults & activated):
            fail("FAULT_PROVEN_COUNT_MISMATCH")
        if fault_summary.get("unproven") != len(required_faults & unproven):
            fail("FAULT_UNPROVEN_COUNT_MISMATCH")

        if final_result.get("evidence_validation", {}).get("valid") is not True:
            block("EVIDENCE_VALIDATION_NOT_TRUE")

        if failures:
            classification = "FAIL"
        elif blocked:
            classification = "BLOCKED"
        else:
            classification = final_result.get("classification", "BLOCKED")

        if final_result.get("classification") == "PASS" and classification != "PASS":
            block("PASS_CLAIM_WITH_INCOMPLETE_EVIDENCE")
            classification = "BLOCKED" if not failures else "FAIL"

        return {
            "validator": "hpr02-cross-record-validator",
            "validator_version": "0.1.0",
            "scope": "in-memory-cross-record-integrity-only",
            "side_effects": "none",
            "classification": classification,
            "failures": sorted(failures),
            "blocked_reasons": sorted(blocked),
            "records_checked": {
                "test_cases": len(test_cases),
                "events": len(events),
                "sentinel_manifests": len(sentinels),
                "assertion_results": len(assertion_results),
            },
            "limitations": [
                "inputs must first pass their individual JSON Schemas",
                "artifact authenticity and durable storage are not established",
                "this validator does not read files or create fixtures",
                "this result is not an HPR-02 qualification result",
            ],
        }
    except (KeyError, TypeError, ValueError, AttributeError):
        return _malformed()


def _malformed() -> dict[str, Any]:
    return {
        "validator": "hpr02-cross-record-validator",
        "validator_version": "0.1.0",
        "scope": "in-memory-cross-record-integrity-only",
        "side_effects": "none",
        "classification": "BLOCKED",
        "failures": [],
        "blocked_reasons": ["MALFORMED_BUNDLE"],
        "records_checked": {},
        "limitations": ["bundle shape could not be safely evaluated"],
    }
