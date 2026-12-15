"""Immutable raw-capture records; this module never performs network retrieval."""
from dataclasses import dataclass, field
from copy import deepcopy
from uuid import UUID, uuid4
from collections.abc import Mapping
from types import MappingProxyType

from .common import parse_aware_datetime, sha256_hex, validate_schema


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    return value


def _thaw(value):
    if isinstance(value, Mapping):
        return {key: _thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    return value


@dataclass(frozen=True)
class RawCaptureRecord:
    raw_capture_id: str
    source_name: str
    source_type: str
    retrieved_at: str
    retrieval_method: str
    adapter_version: str
    payload_media_type: str
    payload_encoding: str
    payload_sha256: str | None
    payload_storage_status: str
    payload_reference: str | None
    source_url: str | None = None
    retention_restriction_reason: str | None = None
    retrieval_metadata: object = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.retrieval_metadata, Mapping):
            raise TypeError("retrieval_metadata must be a mapping")
        object.__setattr__(self, "retrieval_metadata", _freeze(deepcopy(dict(self.retrieval_metadata))))

    def to_dict(self):
        return {
            "raw_capture_id": self.raw_capture_id,
            "source_name": self.source_name,
            "source_type": self.source_type,
            "retrieved_at": self.retrieved_at,
            "retrieval_method": self.retrieval_method,
            "adapter_version": self.adapter_version,
            "payload_media_type": self.payload_media_type,
            "payload_encoding": self.payload_encoding,
            "payload_sha256": self.payload_sha256,
            "payload_storage_status": self.payload_storage_status,
            "payload_reference": self.payload_reference,
            "source_url": self.source_url,
            "retention_restriction_reason": self.retention_restriction_reason,
            "retrieval_metadata": _thaw(self.retrieval_metadata),
        }


def create_raw_capture(payload, *, source_name, source_type, retrieved_at,
                       retrieval_method, adapter_version, payload_media_type,
                       payload_encoding, payload_storage_status,
                       payload_reference=None, payload_reference_reader=None,
                       retention_restriction_reason=None, source_url=None,
                       retrieval_metadata=None, raw_capture_id=None, schema_dir=None):
    """Create immutable capture metadata and hash exact bytes before parsing.

    For STORED and REFERENCE_ONLY records, payload_reference_reader must retrieve
    the referenced exact bytes. The bytes are checked against the captured payload
    before the record is accepted. The reader is caller-managed; this module does
    not provide storage or guarantee future retention.
    """
    parse_aware_datetime(retrieved_at, "retrieved_at")
    if payload_storage_status not in {"STORED", "REFERENCE_ONLY", "UNAVAILABLE"}:
        raise ValueError("unsupported payload_storage_status")
    if payload_storage_status == "UNAVAILABLE":
        digest, reference = None, None
    else:
        if not isinstance(payload, bytes):
            raise TypeError("payload must be exact bytes when it is retained or referenced")
        digest = sha256_hex(payload)
        reference = payload_reference
        if not isinstance(reference, str) or not reference.strip():
            raise ValueError("payload_reference is required when payload is STORED or REFERENCE_ONLY")
        if not callable(payload_reference_reader):
            raise ValueError("payload_reference_reader is required to verify STORED or REFERENCE_ONLY references")
        try:
            referenced_payload = payload_reference_reader(reference)
        except Exception as exc:
            raise ValueError("payload_reference could not be retrieved for verification") from exc
        if not isinstance(referenced_payload, bytes):
            raise TypeError("payload_reference_reader must return exact bytes")
        if referenced_payload != payload:
            raise ValueError("payload_reference content does not match captured payload bytes")
    if payload_storage_status == "REFERENCE_ONLY" and not (
        isinstance(retention_restriction_reason, str) and retention_restriction_reason.strip()
    ):
        raise ValueError("REFERENCE_ONLY requires retention_restriction_reason")
    capture_id = raw_capture_id or str(uuid4())
    try:
        UUID(capture_id)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("raw_capture_id must be a UUID string") from exc
    record = RawCaptureRecord(
        raw_capture_id=capture_id,
        source_name=source_name, source_type=source_type, retrieved_at=retrieved_at,
        retrieval_method=retrieval_method, adapter_version=adapter_version,
        payload_media_type=payload_media_type, payload_encoding=payload_encoding,
        payload_sha256=digest, payload_storage_status=payload_storage_status,
        payload_reference=reference, source_url=source_url,
        retention_restriction_reason=retention_restriction_reason,
        retrieval_metadata=deepcopy(retrieval_metadata or {}),
    )
    validate_schema(record.to_dict(), "raw_capture.schema.json", schema_dir)
    return record
