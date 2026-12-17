"""Sentiment Intelligence descriptive aggregation."""
from datetime import datetime
import math


def _timestamp(value, field):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a UTC offset")
    return parsed


def calculate_sentiment(items, published_at_by_id, as_of, half_life_days,
                        rubric_version, coverage_thresholds=None):
    """Calculate the -100..+100 weighted index using the approved SI formula.

    Publication timestamps are passed separately so strict schema annotations
    remain separate from source-event metadata. Coverage is UNKNOWN unless
    explicit, versioned sample thresholds are supplied.
    """
    if not isinstance(items, list) or not isinstance(published_at_by_id, dict):
        raise ValueError("items must be a list and publication timestamps a mapping")
    if (isinstance(half_life_days, bool) or not isinstance(half_life_days, (int, float))
            or not math.isfinite(half_life_days) or half_life_days <= 0):
        raise ValueError("half_life_days must be finite and positive")
    if not isinstance(rubric_version, str) or not rubric_version.strip():
        raise ValueError("rubric_version is required")
    now = _timestamp(as_of, "as_of")
    ids = [item.get("item_id") for item in items if isinstance(item, dict)]
    if len(ids) != len(items) or any(not isinstance(x, str) or not x for x in ids):
        raise ValueError("every item must have a non-empty item_id")
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate item_id is not allowed")

    eligible, author_counts, family_counts = [], {}, {}
    aggregate_key = None
    for item in items:
        if not isinstance(item.get("target"), str) or not item.get("target"):
            raise ValueError("every item requires a target")
        key = (item["target"], item.get("topic"))
        if aggregate_key is None:
            aggregate_key = key
        elif key != aggregate_key:
            raise ValueError("one calculation may contain only one target/topic cluster")
        if not isinstance(item.get("eligible"), bool):
            raise ValueError("eligible must be boolean")
        for cluster_key in ("author_cluster_id", "source_family_cluster_id"):
            cluster_value = item.get(cluster_key)
            if cluster_value is not None and (not isinstance(cluster_value, str) or not cluster_value):
                raise ValueError(f"{cluster_key} must be a non-empty string or null")
        polarity = item.get("polarity")
        if polarity != "UNSCORABLE" and (
            isinstance(polarity, bool) or not isinstance(polarity, int) or not -2 <= polarity <= 2
        ):
            raise ValueError(f"invalid polarity for {item['item_id']}")
        factors = []
        for key in ("relevance", "annotation_confidence", "content_integrity"):
            value = item.get(key)
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or not 0 <= value <= 1):
                raise ValueError(f"{key} must be in [0,1] for {item['item_id']}")
            factors.append(value)
        q = math.prod(factors)
        supplied_q = item.get("q_weight")
        if (isinstance(supplied_q, bool) or not isinstance(supplied_q, (int, float))
                or not math.isfinite(supplied_q) or abs(supplied_q - q) > 1e-12):
            raise ValueError(f"q_weight does not reconcile for {item['item_id']}")
        if item.get("rubric_version") != rubric_version:
            raise ValueError(f"rubric version mismatch for {item['item_id']}")
        if item.get("eligible") is not True or polarity == "UNSCORABLE" or q == 0:
            continue
        if item["item_id"] not in published_at_by_id:
            raise ValueError(f"missing publication timestamp for {item['item_id']}")
        published = _timestamp(published_at_by_id[item["item_id"]], "published_at")
        age_days = (now - published).total_seconds() / 86400
        if age_days < 0:
            raise ValueError(f"future publication timestamp for {item['item_id']}")
        author, family = item.get("author_cluster_id"), item.get("source_family_cluster_id")
        if author:
            author_counts[author] = author_counts.get(author, 0) + 1
        if family:
            family_counts[family] = family_counts.get(family, 0) + 1
        eligible.append((item, q, age_days, author, family))

    numerator, denominator = 0.0, 0.0
    shares = {"positive": 0.0, "neutral": 0.0, "negative": 0.0}
    for item, q, age_days, author, family in eligible:
        recency = 2 ** (-age_days / half_life_days)
        author_n = author_counts.get(author, 1) if author else 1
        family_n = family_counts.get(family, 1) if family else 1
        independence = 1.0 / max(1, author_n, family_n)
        weight = q * recency * independence
        polarity = item["polarity"]
        numerator += polarity * weight
        denominator += weight
        bucket = "positive" if polarity > 0 else "negative" if polarity < 0 else "neutral"
        shares[bucket] += weight

    index = 100.0 * numerator / (2.0 * denominator) if denominator > 0 else None
    share_total = sum(shares.values())
    shares = ({key: value / share_total for key, value in shares.items()}
              if share_total else {key: None for key in shares})
    coverage = "UNKNOWN"
    if coverage_thresholds is not None:
        high, medium = coverage_thresholds.get("high"), coverage_thresholds.get("medium")
        if (isinstance(high, bool) or isinstance(medium, bool)
                or not isinstance(high, int) or not isinstance(medium, int)
                or high < medium or medium < 1):
            raise ValueError("coverage thresholds require integer high >= medium >= 1")
        count = len(eligible)
        coverage = "HIGH" if count >= high else "MEDIUM" if count >= medium else "LOW"

    # A numeric index is descriptive, not decision-grade, while its sample
    # coverage is unknown or below the explicitly configured medium threshold.
    status = "UNKNOWN" if index is None else (
        "PASS" if coverage in {"HIGH", "MEDIUM"} else "PASS_WITH_WARNING"
    )
    flags = []
    if index is None:
        flags.append("NO_ELIGIBLE_WEIGHTED_ITEMS")
    if coverage == "UNKNOWN":
        flags.append("SAMPLE_COVERAGE_UNVERIFIED")
    elif coverage == "LOW":
        flags.append("SAMPLE_COVERAGE_LOW")

    return {
        "status": status,
        "sentiment_index": index,
        "eligible_item_count": len(eligible),
        "positive_share": shares["positive"],
        "neutral_share": shares["neutral"],
        "negative_share": shares["negative"],
        "coverage": coverage,
        "half_life_days": float(half_life_days),
        "rubric_version": rubric_version,
        "as_of": now.isoformat(),
        "data_lineage": [item["item_id"] for item, _, _, _, _ in eligible],
        "quality_flags": flags,
        "interpretation": "DESCRIPTIVE_NOT_CALIBRATED",
    }
