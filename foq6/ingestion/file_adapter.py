"""Offline, user-supplied CSV/JSON adapter for Phase 0.2B-0."""
from dataclasses import dataclass, field
import csv
import io
import json
from pathlib import Path
from typing import Any

from ..quality import validate_observation
from .common import parse_aware_datetime, sha256_hex
from .normalization import normalize_observation
from .raw_capture import create_raw_capture


ACQUISITION_STATES = {"SUCCESS", "PARTIAL", "FAILED", "BLOCKED", "UNSUPPORTED"}
REQUIRED_MAPPED_FIELDS = {"observation_id", "metric", "value", "unit", "frequency", "market"}
ALLOWED_MAPPED_FIELDS = {
    "observation_id", "instrument_id", "ticker", "issuer_name", "exchange", "market",
    "observed_at", "trading_date", "published_at", "effective_from", "effective_to",
    "metric", "value", "unit", "currency", "price_basis", "adjustment_method",
    "frequency", "interval_start", "interval_end", "source_timestamp", "missing_reason",
    "conflict_group_id",
}


@dataclass(frozen=True)
class FileAdapterConfig:
    """Explicit parser and canonical-field mapping configuration."""
    mapping: dict[str, str]
    encoding: str
    delimiter: str | None = None
    records_key: str | None = None
    ignored_columns: tuple[str, ...] = ()
    max_age_seconds: int | None = None
    parser_version: str = "file-parser-0.1.0"
    mapping_version: str = "canonical-map-0.1.0"

    def validate(self, file_format: str) -> list[str]:
        errors = []
        if not isinstance(self.mapping, dict) or not self.mapping:
            errors.append("mapping must be a non-empty canonical-field to source-column mapping")
        else:
            keys = set(self.mapping)
            missing = sorted(REQUIRED_MAPPED_FIELDS - keys)
            if missing:
                errors.append("mapping missing required canonical fields: " + ", ".join(missing))
            unknown = sorted(keys - ALLOWED_MAPPED_FIELDS)
            if unknown:
                errors.append("mapping contains unsupported or controlled fields: " + ", ".join(unknown))
            valid_mapping_strings = all(
                isinstance(k, str) and isinstance(v, str) and bool(v.strip())
                for k, v in self.mapping.items()
            )
            if not valid_mapping_strings:
                errors.append("mapping keys and source column names must be non-empty strings")
            elif len(set(self.mapping.values())) != len(self.mapping):
                errors.append("one source column cannot map to multiple canonical fields")
        if not isinstance(self.encoding, str) or not self.encoding.strip():
            errors.append("encoding must be explicit")
        if file_format == "csv" and (not isinstance(self.delimiter, str) or len(self.delimiter) != 1):
            errors.append("CSV delimiter must be explicitly configured as one character")
        if not isinstance(self.ignored_columns, (tuple, list)) or any(
            not isinstance(x, str) or not x.strip() for x in self.ignored_columns
        ):
            errors.append("ignored_columns must contain only non-empty source column names")
        elif isinstance(self.mapping, dict) and all(isinstance(v, str) for v in self.mapping.values()):
            if set(self.mapping.values()) & set(self.ignored_columns):
                errors.append("a mapped source column cannot also be ignored")
        if self.max_age_seconds is not None and (
            isinstance(self.max_age_seconds, bool)
            or not isinstance(self.max_age_seconds, int)
            or self.max_age_seconds < 0
        ):
            errors.append("max_age_seconds must be a non-negative integer when supplied")
        if file_format == "json" and self.records_key is not None and (
            not isinstance(self.records_key, str) or not self.records_key.strip()
        ):
            errors.append("records_key must be a non-empty string when supplied")
        return errors


@dataclass(frozen=True)
class QuarantinedRow:
    source_row_number: int
    source_record: Any
    reasons: tuple[str, ...]

    def to_dict(self):
        return {"source_row_number": self.source_row_number,
                "source_record": self.source_record, "reasons": list(self.reasons)}


@dataclass(frozen=True)
class AcquisitionResult:
    adapter_id: str
    adapter_version: str
    source_name: str
    source_type: str
    acquisition_mode: str
    status: str
    started_at: str
    retrieved_at: str
    source_reference: str | None
    raw_capture: dict | None
    raw_capture_id: str | None
    payload_sha256: str | None
    parser_version: str
    mapping_version: str
    records_received: int
    records_accepted: int
    records_quarantined: int
    records_rejected: int
    observations: tuple[dict, ...] = field(default_factory=tuple)
    quarantined_rows: tuple[QuarantinedRow, ...] = field(default_factory=tuple)
    warnings: tuple[str, ...] = field(default_factory=tuple)
    errors: tuple[str, ...] = field(default_factory=tuple)
    retryable: bool = False
    coverage: dict | None = None

    def __post_init__(self):
        if self.status not in ACQUISITION_STATES:
            raise ValueError("unsupported acquisition status")
        if self.records_accepted != len(self.observations):
            raise ValueError("accepted count must equal emitted observations")
        if self.records_quarantined != len(self.quarantined_rows):
            raise ValueError("quarantined count must equal quarantined rows")
        if self.records_received != self.records_accepted + self.records_quarantined:
            raise ValueError("received count must equal accepted plus quarantined")

    def to_dict(self):
        return {
            "adapter_id": self.adapter_id, "adapter_version": self.adapter_version,
            "source_name": self.source_name, "source_type": self.source_type,
            "acquisition_mode": self.acquisition_mode, "status": self.status,
            "started_at": self.started_at, "retrieved_at": self.retrieved_at,
            "source_reference": self.source_reference, "raw_capture": self.raw_capture,
            "raw_capture_id": self.raw_capture_id, "payload_sha256": self.payload_sha256,
            "parser_version": self.parser_version, "mapping_version": self.mapping_version,
            "records_received": self.records_received, "records_accepted": self.records_accepted,
            "records_quarantined": self.records_quarantined, "records_rejected": self.records_rejected,
            "observations": list(self.observations),
            "quarantined_rows": [row.to_dict() for row in self.quarantined_rows],
            "warnings": list(self.warnings), "errors": list(self.errors),
            "retryable": self.retryable, "coverage": self.coverage,
        }


class UserFileAdapter:
    """Read one user-supplied CSV/JSON file and normalize mapped rows offline."""
    adapter_id = "foq6.user-file"
    adapter_version = "0.1.0"

    def __init__(self, config: FileAdapterConfig):
        self.config = config

    def acquire(self, file_path, *, source_name: str, started_at: str,
                retrieved_at: str, schema_dir=None) -> AcquisitionResult:
        path = Path(file_path)
        file_format = path.suffix.lower().lstrip(".")
        if file_format not in {"csv", "json"}:
            return self._empty(source_name, started_at, retrieved_at, "UNSUPPORTED",
                               [f"unsupported file format: .{file_format or '(none)'}"])
        errors = self.config.validate(file_format)
        if errors:
            return self._empty(source_name, started_at, retrieved_at, "BLOCKED", errors)
        if not isinstance(source_name, str) or not source_name.strip():
            return self._empty(source_name, started_at, retrieved_at, "BLOCKED",
                               ["source_name must be a non-empty string"])
        try:
            started = parse_aware_datetime(started_at, "started_at")
            retrieved = parse_aware_datetime(retrieved_at, "retrieved_at")
            if retrieved < started:
                raise ValueError("retrieved_at must not precede started_at")
        except ValueError as exc:
            return self._empty(source_name, started_at, retrieved_at, "BLOCKED", [str(exc)])
        try:
            payload = path.read_bytes()
        except OSError as exc:
            return self._empty(source_name, started_at, retrieved_at, "FAILED",
                               [f"file missing or unreadable: {exc.__class__.__name__}"])

        digest = sha256_hex(payload)
        try:
            capture = create_raw_capture(
                payload, source_name=source_name, source_type="USER_PROVIDED",
            retrieved_at=retrieved_at, retrieval_method="USER_SUPPLIED_FILE",
            adapter_version=self.adapter_version,
            payload_media_type="text/csv" if file_format == "csv" else "application/json",
            payload_encoding="CSV" if file_format == "csv" else "JSON",
            payload_storage_status="STORED",
            payload_reference=f"urn:foq6:raw:sha256:{digest}",
            payload_reference_reader=lambda reference, source_path=path: source_path.read_bytes(),
            retrieval_metadata={
                "file_name": path.name, "payload_size_bytes": len(payload),
                "adapter_id": self.adapter_id, "parser_version": self.config.parser_version,
                "mapping_version": self.config.mapping_version, "mapping": dict(self.config.mapping),
                "encoding": self.config.encoding,
                "delimiter": self.config.delimiter if file_format == "csv" else None,
                "records_key": self.config.records_key if file_format == "json" else None,
                "ignored_columns": list(self.config.ignored_columns),
                "max_age_seconds": self.config.max_age_seconds,
            }, schema_dir=schema_dir,
            )
        except (OSError, ValueError, TypeError) as exc:
            return self._empty(source_name, started_at, retrieved_at, "FAILED",
                               [f"raw capture verification failed: {exc.__class__.__name__}"])
        try:
            decoded = payload.decode(self.config.encoding, errors="strict")
            rows = self._parse_csv(decoded) if file_format == "csv" else self._parse_json(decoded)
        except (UnicodeError, csv.Error, json.JSONDecodeError, ValueError) as exc:
            return self._result(source_name, started_at, retrieved_at, path.name, capture,
                                "FAILED", 0, [], [], [f"file parse failed: {exc.__class__.__name__}: {exc}"])

        observations, quarantined, seen_ids = [], [], set()
        expected_columns = set(self.config.mapping.values()) | set(self.config.ignored_columns)
        for row_number, source_row in rows:
            if not isinstance(source_row, dict):
                quarantined.append(QuarantinedRow(row_number, source_row, ("source row must be an object",)))
                continue
            reasons = []
            missing = sorted(column for column in self.config.mapping.values() if column not in source_row)
            unexpected = sorted(str(column) for column in source_row if column not in expected_columns)
            if None in source_row:
                unexpected.append("<extra CSV values>")
            if missing:
                reasons.append("missing mapped source columns: " + ", ".join(missing))
            if unexpected:
                reasons.append("unmapped source columns require explicit mapping or ignore declaration: "
                               + ", ".join(unexpected))
            if reasons:
                quarantined.append(QuarantinedRow(row_number, source_row, tuple(reasons)))
                continue

            canonical = {field: source_row[column] for field, column in self.config.mapping.items()}
            canonical.update({
                "source_name": source_name, "source_type": "USER_PROVIDED",
                "retrieved_at": retrieved_at, "verification_status": "UNVERIFIED",
                "quality_flags": ["MISSING"] if canonical.get("value") is None else [],
                "lineage": [],
            })
            if self.config.max_age_seconds is not None and canonical.get("observed_at") is not None:
                try:
                    observed = parse_aware_datetime(canonical["observed_at"], "observed_at")
                    retrieved = parse_aware_datetime(retrieved_at, "retrieved_at")
                    if (retrieved - observed).total_seconds() > self.config.max_age_seconds:
                        canonical["verification_status"] = "STALE"
                        canonical["quality_flags"] = list(dict.fromkeys(canonical["quality_flags"] + ["STALE"]))
                except ValueError as exc:
                    quarantined.append(QuarantinedRow(row_number, source_row, (str(exc),)))
                    continue
            observation_id = canonical.get("observation_id")
            if observation_id in seen_ids:
                quarantined.append(QuarantinedRow(
                    row_number, source_row,
                    (f"duplicate observation_id {observation_id!r}; evidence retained in raw capture",),
                ))
                continue
            try:
                observation = normalize_observation(
                    canonical, capture, source_event_id=f"source-row:{row_number}", schema_dir=schema_dir)
                defects = validate_observation(observation)
                if defects:
                    raise ValueError("; ".join(defects))
            except (ValueError, TypeError) as exc:
                quarantined.append(QuarantinedRow(row_number, source_row, (str(exc),)))
                continue
            seen_ids.add(observation_id)
            observations.append(observation)

        received = len(rows)
        quarantined_count = len(quarantined)
        status = ("PARTIAL" if observations and quarantined else
                  "FAILED" if quarantined else "SUCCESS")
        warnings = ([f"{quarantined_count} row(s) quarantined; original bytes remain captured."]
                    if quarantined_count else [])
        return self._result(source_name, started_at, retrieved_at, path.name, capture,
                            status, received, observations, quarantined, [], warnings)

    def _parse_csv(self, text):
        reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=self.config.delimiter)
        if reader.fieldnames is None:
            raise ValueError("CSV header row is required")
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("duplicate CSV headers are ambiguous")
        return [(number, row) for number, row in enumerate(reader, start=2)]

    def _parse_json(self, text):
        document = json.loads(text)
        if isinstance(document, list):
            records = document
        elif isinstance(document, dict) and self.config.records_key:
            records = document.get(self.config.records_key)
        else:
            raise ValueError("JSON must be a top-level array or specify records_key for an object")
        if not isinstance(records, list):
            raise ValueError("configured JSON records_key must resolve to an array")
        return [(number, row) for number, row in enumerate(records, start=1)]

    def _empty(self, source_name, started_at, retrieved_at, status, errors):
        return self._result(source_name, started_at, retrieved_at, None, None,
                            status, 0, [], [], errors)

    def _result(self, source_name, started_at, retrieved_at, source_reference, capture,
                status, received, observations, quarantined, errors, warnings=()):
        capture_dict = capture.to_dict() if capture is not None else None
        return AcquisitionResult(
            adapter_id=self.adapter_id, adapter_version=self.adapter_version,
            source_name=source_name, source_type="USER_PROVIDED", acquisition_mode="USER_FILE",
            status=status, started_at=started_at, retrieved_at=retrieved_at,
            source_reference=source_reference, raw_capture=capture_dict,
            raw_capture_id=(capture_dict or {}).get("raw_capture_id"),
            payload_sha256=(capture_dict or {}).get("payload_sha256"),
            parser_version=self.config.parser_version, mapping_version=self.config.mapping_version,
            records_received=received, records_accepted=len(observations),
            records_quarantined=len(quarantined), records_rejected=len(quarantined),
            observations=tuple(observations), quarantined_rows=tuple(quarantined),
            warnings=tuple(warnings), errors=tuple(errors), retryable=False,
        )
