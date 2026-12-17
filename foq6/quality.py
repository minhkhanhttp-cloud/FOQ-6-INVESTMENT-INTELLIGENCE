"""Runtime quality checks for canonical FOQ-6 market observations."""
from datetime import date, datetime
import math
import re

REQUIRED = ("observation_id", "metric", "value", "unit", "frequency",
            "source_name", "source_type", "retrieved_at", "verification_status",
            "quality_flags", "lineage", "market")
SOURCE_TYPES = {"OFFICIAL", "COMPANY_FILING", "MARKET_DATA", "BROKER",
                "USER_PROVIDED", "MEDIA", "UNVERIFIED", "MODEL_DERIVED"}
VERIFICATION = {"VERIFIED", "CROSS_CHECKED", "USER_CONFIRMED", "UNVERIFIED",
                "CONFLICTED", "STALE", "REJECTED"}
TIMESTAMP_FIELDS = ("observed_at", "published_at", "source_timestamp")
DATE_FIELDS = ("trading_date", "effective_from", "effective_to")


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


def _iso_date(value, field):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 date") from exc
    if parsed.isoformat() != value:
        raise ValueError(f"{field} must use YYYY-MM-DD format")
    return parsed


def _validate_string_list(value, field, require_unique=False):
    if not isinstance(value, list):
        return [f"{field} must be a list"]
    defects = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            defects.append(f"{field}[{index}] must be a non-empty string")
    if require_unique and all(isinstance(item, str) for item in value) and len(value) != len(set(value)):
        defects.append(f"{field} must contain unique values")
    return defects


def validate_observation(record):
    """Return defects without mutating, repairing, or coercing source data."""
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

    defects.extend(_validate_string_list(record["quality_flags"], "quality_flags", require_unique=True))
    defects.extend(_validate_string_list(record["lineage"], "lineage"))

    try:
        _aware_datetime(record["retrieved_at"], "retrieved_at")
    except ValueError as exc:
        defects.append(str(exc))
    for key in TIMESTAMP_FIELDS:
        if record.get(key) is not None:
            try:
                _aware_datetime(record[key], key)
            except ValueError as exc:
                defects.append(str(exc))
    parsed_dates = {}
    for key in DATE_FIELDS:
        if record.get(key) is not None:
            try:
                parsed_dates[key] = _iso_date(record[key], key)
            except ValueError as exc:
                defects.append(str(exc))
    if ("effective_from" in parsed_dates and "effective_to" in parsed_dates
            and parsed_dates["effective_to"] < parsed_dates["effective_from"]):
        defects.append("effective_to must not precede effective_from")

    if record.get("observed_at") is None:
        alternate_time_fields = ("trading_date", "published_at", "effective_from", "effective_to")
        if not any(record.get(key) for key in alternate_time_fields):
            defects.append("observed_at may be null only with an explicit alternate time basis")
        flags = record["quality_flags"]
        if isinstance(flags, list) and "TIME_BASIS_NON_EVENT" not in flags:
            defects.append("null observed_at requires TIME_BASIS_NON_EVENT quality flag")

    value = record["value"]
    if value is None:
        if not isinstance(record.get("missing_reason"), str) or not record["missing_reason"].strip():
            defects.append("null value requires a non-empty missing_reason")
        flags = record["quality_flags"]
        if isinstance(flags, list) and "MISSING" not in flags:
            defects.append("null value requires MISSING quality flag")
    elif isinstance(value, bool) or not isinstance(value, (int, float, str)):
        defects.append("value must be numeric, string, or null")
    elif isinstance(value, float) and not math.isfinite(value):
        defects.append("numeric value must be finite")
    elif isinstance(value, str) and not value.strip():
        defects.append("string value must be non-empty")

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
