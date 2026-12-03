"""Pre-flight benchmark configuration validator (REQ-NEW-2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from leakcheck.datasets.compatibility import (
    CompatibilityError,
    assert_dataset_eligible,
    is_leakage_supported,
    is_validation_supported,
    normalize_design_id,
    normalize_leakage_id,
)
from leakcheck.decoders.classical import CLASSICAL_DECODERS
from leakcheck.decoders.deep_learning import DL_DECODERS

_SPATIAL_FILTER_DECODERS = {"csp_lda", "csp_lr", "csp_svm", "fbcsp"}


class ConfigValidationError(ValueError):
    """Raised when a benchmark configuration fails pre-flight compatibility or statistical checks."""


def load_benchmark_config(path: str | Path) -> dict[str, Any]:
    """Load a YAML benchmark configuration file."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Benchmark config not found: {p}")
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ConfigValidationError(f"Config at {p} must be a YAML mapping")
    return data


def validate_benchmark_config(cfg: dict[str, Any]) -> dict[str, Any]:
    """Fail-fast pre-flight validation of dataset, splits, decoders, leakage, and statistical power."""
    if not isinstance(cfg, dict):
        raise ConfigValidationError("Benchmark config must be a dict")

    tier = str(cfg.get("tier", "core")).lower()
    if tier not in {"core", "extended"}:
        raise ConfigValidationError(f"tier must be 'core' or 'extended', got {tier!r}")

    ds_cfg = cfg.get("dataset") or {}
    dataset_id = ds_cfg.get("id")
    if not dataset_id:
        raise ConfigValidationError("dataset.id is required")

    try:
        assert_dataset_eligible(str(dataset_id), benchmark_type="mi")
    except Exception as exc:
        raise ConfigValidationError(str(exc)) from exc

    val_cfg = cfg.get("validation") or {}
    designs = list(val_cfg.get("designs") or [])
    if not designs:
        raise ConfigValidationError("validation.designs must be non-empty")

    for d in designs:
        ok, reason = is_validation_supported(str(dataset_id), str(d))
        if not ok:
            raise ConfigValidationError(f"Incompatible validation '{d}' on '{dataset_id}': {reason}")
        if normalize_design_id(str(d)) == "D7":
            if val_cfg.get("channel_harmonization") is False:
                raise ConfigValidationError("D7_loso_subject requires channel_harmonization != false")

    dec_cfg = cfg.get("decoders") or {}
    classical = list(dec_cfg.get("classical") or [])
    dl = list(dec_cfg.get("deep_learning") or [])
    if not classical and not dl:
        raise ConfigValidationError("At least one classical or deep_learning decoder must be specified")
    for name in classical:
        if name not in CLASSICAL_DECODERS:
            raise ConfigValidationError(f"Unknown classical decoder '{name}'. Available: {CLASSICAL_DECODERS}")
    for name in dl:
        if name not in DL_DECODERS:
            raise ConfigValidationError(f"Unknown deep_learning decoder '{name}'. Available: {DL_DECODERS}")
    if tier == "core" and dl:
        raise ConfigValidationError("tier='core' only runs classical decoders; use tier='extended' for deep_learning")

    ctrl_cfg = cfg.get("controls") or {}
    leakages = list(ctrl_cfg.get("leakage_mechanisms") or [])
    for leak in leakages:
        ok, reason = is_leakage_supported(str(dataset_id), str(leak))
        if not ok:
            raise ConfigValidationError(f"Incompatible leakage '{leak}' on '{dataset_id}': {reason}")
        if normalize_leakage_id(str(leak)) == "P1":
            if not any(d in _SPATIAL_FILTER_DECODERS for d in classical):
                raise ConfigValidationError(
                    "P1 (Global CSP) requires at least one spatial-filter decoder (csp_lda, csp_lr, csp_svm, fbcsp)"
                )

    n_null = int(ctrl_cfg.get("n_null", 0))
    per_subject_test = bool(ctrl_cfg.get("per_subject_alpha_test", False))
    alpha = float((cfg.get("statistics") or {}).get("alpha", 0.05))
    if per_subject_test and alpha <= 0.05 and n_null < 20:
        raise ConfigValidationError(
            f"per_subject_alpha_test with alpha={alpha} requires n_null >= 20, got {n_null}"
        )

    return cfg
