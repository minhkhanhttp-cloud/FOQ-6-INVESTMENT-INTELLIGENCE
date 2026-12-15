"""Runtime quality checks for canonical FOQ-6 market observations."""
from datetime import datetime
import math
import re

REQUIRED = ("observation_id", "metric", "value", "unit", "frequency",
            "source_name", "source_type", "retrieved_at", "verification_status",
            "quality_flags", "lineage", "market")
SOURCE_TYPES = {"OFFICIAL", "COMPANY_FILING", "MARKET_DATA", "BROKER",
                "USER_PROVIDED", "MEDIA", "UNVERIFIED", "MODEL_DERIVED"}
VERIFICATION = {"VERIFIED", "CROSS_CHECKED", "USER_CONFIRMED", "UNVERIFIED",
                "CONFLICTED", "STALE", "REJECTED"}


def _aware_datetime(value, field):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 string") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a UTC offset")
    return parsed


def validate_observation(record):
    """Return defects without mutating or repairing source data."""
    if not isinstance(record, dict):
        return ["observation must be a mapping"]
    defects = [f"missing required field: {key}" for key in REQUIRED if key not in record]
    if defects:
        return defects
    for key in ("observation_id", "metric", "unit", "frequency", "source_name", "market"):
        if not isinstance(record[key], str) or not record[key].strip():
            defects.append(f"{key} must be a non-empty string")
    if not isinstance(record["source_type"], str) or record["source_type"] not in SOURCE_TYPES:
        defects.append("source_type is not in the canonical enum")
    if not isinstance(record["verification_status"], str) or record["verification_status"] not in VERIFICATION:
        defects.append("verification_status is not in the canonical enum")
    if not isinstance(record["quality_flags"], list):
        defects.append("quality_flags must be a list")
    if not isinstance(record["lineage"], list):
        defects.append("lineage must be a list")
    try:
        _aware_datetime(record["retrieved_at"], "retrieved_at")
    except ValueError as exc:
        defects.append(str(exc))
    for key in ("observed_at", "published_at", "source_timestamp"):
        if record.get(key) is not None:
            try:
                _aware_datetime(record[key], key)
            except ValueError as exc:
                defects.append(str(exc))
    if record.get("observed_at") is None:
        alternate_time_fields = ("trading_date", "published_at", "effective_from", "effective_to")
        if not any(record.get(key) for key in alternate_time_fields):
            defects.append("observed_at may be null only with an explicit alternate time basis")
        if isinstance(record.get("quality_flags"), list) and "TIME_BASIS_NON_EVENT" not in record["quality_flags"]:
            defects.append("null observed_at requires TIME_BASIS_NON_EVENT quality flag")
    value = record["value"]
    if value is None:
        if not isinstance(record.get("missing_reason"), str) or not record["missing_reason"].strip():
            defects.append("null value requires a non-empty missing_reason")
        if isinstance(record["quality_flags"], list) and "MISSING" not in record["quality_flags"]:
            defects.append("null value requires MISSING quality flag")
    elif isinstance(value, bool) or not isinstance(value, (int, float, str)):
        defects.append("value must be numeric, string, or null")
    elif isinstance(value, float) and not math.isfinite(value):
        defects.append("numeric value must be finite")
    if record.get("currency") is not None:
        if not isinstance(record["currency"], str) or not re.fullmatch(r"[A-Z]{3}", record["currency"]):
            defects.append("currency must be a three-letter uppercase code")
    return defects


def require_valid_observations(records):
    """Raise on the first invalid observation and return the original list."""
    if not isinstance(records, list):
        raise ValueError("observations must be a list")
    seen = set()
    for index, record in enumerate(records):
        defects = validate_observation(record)
        if defects:
            raise ValueError(f"observation[{index}]: " + "; ".join(defects))
        observation_id = record["observation_id"]
        if observation_id in seen:
            raise ValueError(f"duplicate observation_id: {observation_id}")
        seen.add(observation_id)
    return records
