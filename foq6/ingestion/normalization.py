"""Deterministic canonical-observation normalization without unit inference."""
from copy import deepcopy

from ..quality import validate_observation
from .common import validate_schema


def normalize_observation(source_record, raw_capture, *, source_event_id=None, schema_dir=None):
    """Normalize a supplied record while retaining raw bytes through its capture lineage.

    Phase 0.2A performs no unit/currency/timezone conversion. Source values and units
    are copied unchanged; any conversion requires a separately versioned future rule.
    """
    if not isinstance(source_record, dict):
        raise ValueError("source_record must be a mapping")
    capture = raw_capture.to_dict() if hasattr(raw_capture, "to_dict") else deepcopy(raw_capture)
    validate_schema(capture, "raw_capture.schema.json", schema_dir)
    if capture["payload_storage_status"] == "UNAVAILABLE":
        raise ValueError("an UNAVAILABLE raw capture cannot support a normalized observation")
    observation = deepcopy(source_record)
    observation["source_name"] = capture["source_name"]
    observation["source_type"] = capture["source_type"]
    observation["retrieved_at"] = capture["retrieved_at"]
    if not observation.get("market"):
        raise ValueError("market is required; normalization will not infer it")
    lineage = list(observation.get("lineage") or [])
    lineage.append(f"raw_capture:{capture['raw_capture_id']}")
    if source_event_id:
        lineage.append(f"source_event:{source_event_id}")
    observation["lineage"] = list(dict.fromkeys(lineage))
    if observation.get("observed_at") is None:
        alternatives = ("trading_date", "published_at", "effective_from", "effective_to")
        if not any(observation.get(key) for key in alternatives):
            raise ValueError("observed_at may be null only with an explicit alternate time basis")
        flags = list(observation.get("quality_flags") or [])
        if "TIME_BASIS_NON_EVENT" not in flags:
            flags.append("TIME_BASIS_NON_EVENT")
        observation["quality_flags"] = flags
    defects = validate_observation(observation)
    if defects:
        raise ValueError("invalid canonical observation: " + "; ".join(defects))
    validate_schema(observation, "market_observation.schema.json", schema_dir)
    return observation
