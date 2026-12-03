"""Machine-readable dataset compatibility matrix and quarantine guards (REQ-NEW-1)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

_MATRIX_PATH = Path(__file__).with_name("compatibility_matrix.json")

_DESIGN_ALIAS = {
    "D1_random": "D1",
    "D2_stratified": "D2",
    "D1m_matched_k": "D1m",
    "D1s_size_matched": "D1s",
    "D3_loro": "D3",
    "D4_chrono": "D4",
    "D4b_forward_chain": "D4b",
    "D5_gapped_chrono": "D5",
    "D6_loso_session": "D6",
    "D7_loso_subject": "D7",
}

_LEAKAGE_ALIAS = {
    "P1_csp_on_all": "P1",
    "P2a_ica_global": "P2",
    "P2b_qc_global": "P2",
    "P3_global_filter": "P3",
    "P4_window_snooping": "P4",
    "P5_global_norm": "P5",
    "P6_hyperparam_snooping": "P6",
    "P7_global_feat_sel": "P7",
    "P8_window_overlap": "P8",
    "P9_concat_filter_bleed": "P9",
}


class QuarantinedDatasetError(ValueError):
    """Raised when a quarantined or paradigm-ineligible dataset is requested."""


class CompatibilityError(ValueError):
    """Raised when a validation design or leakage mechanism is incompatible with a dataset."""


def normalize_design_id(design_id: str) -> str:
    return _DESIGN_ALIAS.get(design_id, design_id)


def normalize_leakage_id(leakage_id: str) -> str:
    return _LEAKAGE_ALIAS.get(leakage_id, leakage_id)


def get_compatibility_matrix() -> dict[str, Any]:
    """Load the canonical dataset compatibility matrix."""
    return json.loads(_MATRIX_PATH.read_text(encoding="utf-8"))


def get_compatibility_matrix_hash() -> str:
    """Return SHA-256 hash of compatibility_matrix.json for EvidenceLedger tracking."""
    return hashlib.sha256(_MATRIX_PATH.read_bytes()).hexdigest()


def assert_dataset_eligible(dataset_id: str, benchmark_type: str = "mi") -> dict[str, Any]:
    """Verify dataset exists, is not quarantined, and is eligible for the requested benchmark."""
    matrix = get_compatibility_matrix()["datasets"]
    if dataset_id not in matrix:
        raise CompatibilityError(f"Unknown dataset '{dataset_id}'. Available: {sorted(matrix)}")
    entry = matrix[dataset_id]
    if entry.get("quarantined", False):
        raise QuarantinedDatasetError(
            f"Dataset '{dataset_id}' is QUARANTINED and blocked from execution: {entry.get('notes', '')}"
        )
    if benchmark_type.lower() == "mi" and not entry.get("eligible_for_mi", False):
        raise QuarantinedDatasetError(
            f"Dataset '{dataset_id}' is not eligible for Motor Imagery benchmarks: {entry.get('notes', '')}"
        )
    return entry


def is_validation_supported(dataset_id: str, design_id: str) -> tuple[bool, str]:
    """Check whether validation design_id is supported on dataset_id."""
    entry = assert_dataset_eligible(dataset_id)
    canon = normalize_design_id(design_id)
    if canon in entry.get("supported_validations", []):
        return True, "supported"
    reason = entry.get("unsupported_validations", {}).get(
        canon, f"Validation '{design_id}' is not in supported_validations for '{dataset_id}'."
    )
    return False, reason


def is_leakage_supported(dataset_id: str, leakage_id: str) -> tuple[bool, str]:
    """Check whether leakage mechanism leakage_id is supported on dataset_id."""
    entry = assert_dataset_eligible(dataset_id)
    canon = normalize_leakage_id(leakage_id)
    if canon in entry.get("supported_leakages", []):
        return True, "supported"
    return False, f"Leakage '{leakage_id}' is not supported for '{dataset_id}'."
