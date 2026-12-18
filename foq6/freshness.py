"""Deterministic, provider-neutral freshness evaluation.

The evaluator never reads the system clock, opens a network connection, or mutates
input records. Callers must supply an explicit timezone-aware evaluation time and
a policy qualified for the exact provider/product/channel/use case.
"""
from datetime import datetime
import math


def _parse_time(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a UTC offset")
    return parsed


def _seconds(later, earlier):
    return (later - earlier).total_seconds()


def evaluate_freshness(observation, policy, evaluated_at):
    """Return reproducible freshness diagnostics without mutating source data."""
    if not isinstance(observation, dict) or not isinstance(policy, dict):
        raise ValueError("observation and policy must be mappings")
    now = _parse_time(evaluated_at, "evaluated_at")
    basis = policy.get("freshness_basis")
    if basis not in {"EVENT_TIME", "SOURCE_AS_OF"}:
        raise ValueError("unsupported freshness_basis")
    max_age = policy.get("max_age_seconds")
    max_skew = policy.get("max_clock_skew_seconds")
    min_complete = policy.get("minimum_completeness_ratio")
    max_transport = policy.get("max_transport_latency_seconds")
    max_heartbeat = policy.get("max_heartbeat_gap_seconds")

    def valid_nonnegative(value):
        return (not isinstance(value, bool) and isinstance(value, (int, float))
                and math.isfinite(value) and value >= 0)

    if (not valid_nonnegative(max_age) or not valid_nonnegative(max_skew)
            or isinstance(min_complete, bool) or not isinstance(min_complete, (int, float))
            or not math.isfinite(min_complete) or not 0 <= min_complete <= 1
            or (max_transport is not None and not valid_nonnegative(max_transport))
            or (max_heartbeat is not None and not valid_nonnegative(max_heartbeat))):
        raise ValueError("policy thresholds are invalid")
    for key in ("allow_delayed", "allow_cache", "require_final", "require_sequence_integrity"):
        if not isinstance(policy.get(key), bool):
            raise ValueError(f"{key} must be boolean")

    for key in ("is_delayed", "is_cached", "is_final", "sequence_gap"):
        if key in observation and not isinstance(observation[key], bool):
            raise ValueError(f"observation {key} must be boolean when provided")

    flags, metrics, statuses = [], {}, []
    time_field = "event_time" if basis == "EVENT_TIME" else "source_as_of"
    raw_time = observation.get(time_field)
    if raw_time is None:
        statuses.append("UNKNOWN")
        flags.append("FRESHNESS_TIME_MISSING")
    else:
        age = _seconds(now, _parse_time(raw_time, time_field))
        metrics["age_seconds"] = age
        if age < -max_skew:
            statuses.append("BLOCKED")
            flags.append("SOURCE_TIMESTAMP_IN_FUTURE")
        elif age > max_age:
            statuses.append("BLOCKED")
            flags.append("OBSERVATION_STALE")

    if max_transport is not None:
        received, published = observation.get("received_at"), observation.get("source_publish_time")
        if received is None or published is None:
            statuses.append("UNKNOWN")
            flags.append("TRANSPORT_TIMESTAMPS_MISSING")
        else:
            latency = _seconds(_parse_time(received, "received_at"),
                               _parse_time(published, "source_publish_time"))
            metrics["transport_latency_seconds"] = latency
            if latency < -max_skew:
                statuses.append("BLOCKED")
                flags.append("TRANSPORT_CLOCK_CONFLICT")
            elif latency > max_transport:
                statuses.append("BLOCKED")
                flags.append("TRANSPORT_LATENCY_EXCEEDED")

    if max_heartbeat is not None:
        heartbeat = observation.get("heartbeat_at")
        if heartbeat is None:
            statuses.append("UNKNOWN")
            flags.append("HEARTBEAT_MISSING")
        else:
            gap = _seconds(now, _parse_time(heartbeat, "heartbeat_at"))
            metrics["heartbeat_gap_seconds"] = gap
            if gap < -max_skew:
                statuses.append("BLOCKED")
                flags.append("HEARTBEAT_TIMESTAMP_IN_FUTURE")
            elif gap > max_heartbeat:
                statuses.append("BLOCKED")
                flags.append("FEED_HEARTBEAT_STALE")

    required, present = policy.get("required_fields", []), observation.get("present_fields", [])
    if (not isinstance(required, list) or not isinstance(present, list)
            or any(not isinstance(item, str) or not item.strip() for item in required + present)):
        raise ValueError("required_fields and present_fields must be lists of non-empty strings")
    if len(set(required)) != len(required):
        raise ValueError("required_fields must not contain duplicates")
    missing = sorted(set(required) - set(present))
    completeness = 1.0 if not required else (len(required) - len(missing)) / len(required)
    metrics["completeness_ratio"] = completeness
    if missing:
        metrics["missing_fields"] = missing
    if completeness < min_complete:
        statuses.append("BLOCKED")
        flags.append("COMPLETENESS_BELOW_POLICY")
    elif missing:
        statuses.append("PASS_WITH_WARNING")
        flags.append("NONCRITICAL_FIELDS_MISSING")

    if observation.get("is_delayed") is True:
        if policy.get("allow_delayed") is not True:
            statuses.append("BLOCKED")
            flags.append("DELAYED_DATA_NOT_ALLOWED")
        else:
            statuses.append("PASS_WITH_WARNING")
            flags.append("DELAYED_DATA_DISCLOSED")
    if observation.get("is_cached") is True:
        if policy.get("allow_cache") is not True:
            statuses.append("BLOCKED")
            flags.append("CACHE_NOT_ALLOWED")
        else:
            statuses.append("PASS_WITH_WARNING")
            flags.append("CACHE_FALLBACK_DISCLOSED")
    if policy.get("require_final") is True and observation.get("is_final") is not True:
        statuses.append("BLOCKED")
        flags.append("FINALITY_REQUIRED_BUT_UNCONFIRMED")
    if observation.get("sequence_gap") is True:
        statuses.append("BLOCKED")
        flags.append("SEQUENCE_GAP_DETECTED")
    elif policy.get("require_sequence_integrity") is True and "sequence_gap" not in observation:
        statuses.append("UNKNOWN")
        flags.append("SEQUENCE_INTEGRITY_UNAVAILABLE")

    precedence = {"BLOCKED":0,"UNKNOWN":1,"PASS_WITH_WARNING":2,"PASS":3}
    status = min(statuses, key=lambda item: precedence[item]) if statuses else "PASS"
    return {
        "status": status, "freshness_basis": basis, "evaluated_at": now.isoformat(),
        "policy_id": policy.get("policy_id"), "policy_version": policy.get("policy_version"),
        "metrics": metrics, "quality_flags": sorted(set(flags))
    }
