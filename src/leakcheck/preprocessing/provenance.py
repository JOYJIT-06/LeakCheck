"""Fit-scope provenance tracking for EEG preprocessing pipelines."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class FitScope(str, Enum):
    """Data partition scope used to fit a preprocessing operation."""

    STATELESS = "stateless"
    TRAIN_ONLY = "train_only"
    FOLD_ISOLATED = "fold_isolated"
    ENTIRE_DATASET = "entire_dataset"
    TEST_ONLY = "test_only"


@dataclass(frozen=True)
class PreprocessingStepRecord:
    """Immutable provenance record for a single preprocessing operation."""

    step_name: str
    fit_scope: FitScope
    parameters: dict[str, Any] = field(default_factory=dict)
    fitted_state: dict[str, Any] = field(default_factory=dict)
    timestamp_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def is_leaky_scope(self) -> bool:
        return self.fit_scope in {FitScope.ENTIRE_DATASET, FitScope.TEST_ONLY}


class PreprocessingProvenanceGraph:
    """Ordered audit trail of preprocessing steps and their fit-scope."""

    def __init__(self) -> None:
        self._steps: list[PreprocessingStepRecord] = []

    def record(
        self,
        step_name: str,
        fit_scope: FitScope | str,
        parameters: dict[str, Any] | None = None,
        fitted_state: dict[str, Any] | None = None,
    ) -> PreprocessingStepRecord:
        scope = fit_scope if isinstance(fit_scope, FitScope) else FitScope(fit_scope)
        rec = PreprocessingStepRecord(
            step_name=step_name,
            fit_scope=scope,
            parameters=dict(parameters or {}),
            fitted_state=dict(fitted_state or {}),
        )
        self._steps.append(rec)
        return rec

    @property
    def steps(self) -> list[PreprocessingStepRecord]:
        return list(self._steps)

    def has_global_fit(self) -> bool:
        return any(s.is_leaky_scope for s in self._steps)

    def global_fit_steps(self) -> list[PreprocessingStepRecord]:
        return [s for s in self._steps if s.is_leaky_scope]

    def to_list(self) -> list[dict[str, Any]]:
        out = []
        for s in self._steps:
            d = asdict(s)
            d["fit_scope"] = s.fit_scope.value
            out.append(d)
        return out

    def fingerprint(self) -> str:
        """Compute deterministic hash of step names, fit scopes, and parameters."""
        payload = [
            {"step_name": s.step_name, "fit_scope": s.fit_scope.value, "parameters": s.parameters}
            for s in self._steps
        ]
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
