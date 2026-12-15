"""Point-in-time reference-data lookups with explicit UNKNOWN states."""
from copy import deepcopy
from datetime import date, datetime
import math

from .common import validate_schema


class EffectiveDatedReferenceData:
    def __init__(self, records, *, schema_dir=None):
        if not isinstance(records, list):
            raise ValueError("reference records must be a list")
        self._records = []
        self.schema_dir = schema_dir
        ids = set()
        for index, record in enumerate(records):
            validate_schema(record, "reference_data_record.schema.json", schema_dir)
            if record["reference_record_id"] in ids:
                raise ValueError("duplicate reference_record_id")
            ids.add(record["reference_record_id"])
            start = date.fromisoformat(record["valid_from"])
            end = date.fromisoformat(record["valid_to"]) if record["valid_to"] else None
            if end is not None and end <= start:
                raise ValueError(f"invalid half-open interval at reference record {index}")
            self._validate_attributes(record, index)
            self._records.append(deepcopy(record))

    @staticmethod
    def _validate_attributes(record, index):
        attrs = record["attributes"]
        kind = record["reference_type"]
        if kind == "SECURITY_IDENTITY":
            for key in ("instrument_id", "ticker", "exchange", "issuer_id"):
                if not isinstance(attrs.get(key), str) or not attrs[key].strip():
                    raise ValueError(f"reference record {index}: {key} must be a non-empty string")
            if attrs["exchange"] not in {"HOSE", "HNX", "UPCOM", "OTHER", "UNKNOWN"}:
                raise ValueError(f"reference record {index}: unsupported exchange")
        elif kind == "EXCHANGE_CALENDAR_SESSION":
            for key in ("exchange", "session_date", "session_open", "session_close", "session_status"):
                if not isinstance(attrs.get(key), str) or not attrs[key].strip():
                    raise ValueError(f"reference record {index}: {key} must be a non-empty string")
            session_date = date.fromisoformat(attrs["session_date"])
            if session_date.isoformat() != record["valid_from"]:
                raise ValueError(f"reference record {index}: session_date must equal valid_from")
            try:
                opened = datetime.fromisoformat(f"{attrs['session_date']}T{attrs['session_open']}")
                closed = datetime.fromisoformat(f"{attrs['session_date']}T{attrs['session_close']}")
            except ValueError as exc:
                raise ValueError(f"reference record {index}: invalid session boundary") from exc
            if opened.utcoffset() is None or closed.utcoffset() is None or closed <= opened:
                raise ValueError(f"reference record {index}: session boundaries need offsets and close after open")
        elif kind == "INDEX_CONSTITUENT_WEIGHT":
            for key in ("index_id", "instrument_id"):
                if not isinstance(attrs.get(key), str) or not attrs[key].strip():
                    raise ValueError(f"reference record {index}: {key} must be a non-empty string")
            weight = attrs.get("weight")
            if isinstance(weight, bool) or not isinstance(weight, (int, float)) or not math.isfinite(weight) or not 0 <= weight <= 1:
                raise ValueError(f"reference record {index}: weight must be finite and in [0,1]")

    @staticmethod
    def _valid_on(record, on_date):
        start = date.fromisoformat(record["valid_from"])
        end = date.fromisoformat(record["valid_to"]) if record["valid_to"] else None
        return start <= on_date and (end is None or on_date < end)

    @staticmethod
    def _result(status, record=None, reason=None):
        return {"status": status, "record": deepcopy(record) if record else None,
                "dataset_version": record.get("dataset_version") if record else None,
                "reason": reason}

    def lookup(self, reference_type, entity_key, on_date):
        target = date.fromisoformat(on_date) if isinstance(on_date, str) else on_date
        if type(target) is not date:
            raise ValueError("on_date must be an ISO date or date object, not a timestamp")
        rows = [r for r in self._records if r["reference_type"] == reference_type
                and r["entity_key"] == entity_key and self._valid_on(r, target)]
        if not rows:
            return self._result("UNKNOWN", reason="NO_EFFECTIVE_REFERENCE_RECORD")
        if len(rows) != 1:
            return self._result("UNKNOWN", reason="OVERLAPPING_VALID_TIME_INTERVALS")
        row = rows[0]
        state = row["quality_status"]
        if state != "VALIDATED":
            mapped = "CONFLICTED" if state == "CONFLICTED" else "STALE" if state == "STALE" else "UNKNOWN"
            return self._result(mapped, row, f"REFERENCE_QUALITY_{state}")
        return self._result("PASS", row)

    def lookup_by_attributes(self, reference_type, attributes, on_date):
        target = date.fromisoformat(on_date) if isinstance(on_date, str) else on_date
        if type(target) is not date:
            raise ValueError("on_date must be an ISO date or date object, not a timestamp")
        matches = [r for r in self._records if r["reference_type"] == reference_type
                   and self._valid_on(r, target)
                   and all(r["attributes"].get(k) == v for k, v in attributes.items())]
        if not matches:
            return self._result("UNKNOWN", reason="NO_EFFECTIVE_REFERENCE_RECORD")
        if len(matches) != 1:
            return self._result("UNKNOWN", reason="AMBIGUOUS_REFERENCE_MATCH")
        return self.lookup(reference_type, matches[0]["entity_key"], target)

    def resolve_security_identity(self, ticker, exchange, on_date):
        return self.lookup_by_attributes("SECURITY_IDENTITY",
                                         {"ticker": ticker, "exchange": exchange}, on_date)

    def resolve_calendar_session(self, exchange, session_date):
        return self.lookup_by_attributes("EXCHANGE_CALENDAR_SESSION",
                                         {"exchange": exchange, "session_date": session_date}, session_date)

    def resolve_constituent(self, index_id, instrument_id, on_date):
        return self.lookup_by_attributes("INDEX_CONSTITUENT_WEIGHT",
                                         {"index_id": index_id, "instrument_id": instrument_id}, on_date)
