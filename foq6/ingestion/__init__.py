"""Deterministic, offline FOQ-6 ingestion contracts and orchestration."""

from .normalization import normalize_observation, identify_conflict_groups
from .raw_capture import RawCaptureRecord, create_raw_capture
from .reference_data import EffectiveDatedReferenceData
from .run_manifest import build_input_snapshot, build_run_manifest
from .file_adapter import FileAdapterConfig, AcquisitionResult, UserFileAdapter

__all__ = [
    "RawCaptureRecord", "create_raw_capture", "normalize_observation", "identify_conflict_groups",
    "EffectiveDatedReferenceData", "build_input_snapshot", "build_run_manifest",
    "FileAdapterConfig", "AcquisitionResult", "UserFileAdapter",
]
