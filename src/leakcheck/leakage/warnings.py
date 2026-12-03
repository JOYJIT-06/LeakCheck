"""Evidence-based leakage warning engine with zero-false-positive negative controls."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from leakcheck.preprocessing.provenance import PreprocessingProvenanceGraph
from leakcheck.validation.splitters import SplitDiagnostics


@dataclass(frozen=True)
class LeakageWarning:
    """Structured leakage warning emitted from provenance, split, or boundary audits."""

    code: str
    severity: str  # "HIGH" | "MEDIUM" | "INFO"
    mechanism: str
    message: str
    evidence: dict[str, Any] = field(default_factory=dict)


class LeakageWarningEngine:
    """Inspect provenance graphs, split diagnostics, and P9 measurements to emit warnings."""

    def audit_provenance(self, provenance: PreprocessingProvenanceGraph) -> list[LeakageWarning]:
        warnings: list[LeakageWarning] = []
        for step in provenance.global_fit_steps():
            warnings.append(
                LeakageWarning(
                    code="GLOBAL_PREPROCESSING_FIT",
                    severity="HIGH",
                    mechanism="P2/P3",
                    message=f"Step '{step.step_name}' was fitted with leaky scope '{step.fit_scope.value}'.",
                    evidence={"step_name": step.step_name, "fit_scope": step.fit_scope.value},
                )
            )
        return warnings

    def audit_splits(self, diag: SplitDiagnostics) -> list[LeakageWarning]:
        warnings: list[LeakageWarning] = []
        if not diag.index_disjoint:
            warnings.append(
                LeakageWarning(
                    code="TRAIN_TEST_INDEX_OVERLAP",
                    severity="HIGH",
                    mechanism="P6/P8",
                    message=f"Validation '{diag.design_id}' has overlapping train/test trial indices.",
                    evidence={"design_id": diag.design_id, "n_folds": diag.n_folds},
                )
            )
        if diag.group_disjoint is False:
            warnings.append(
                LeakageWarning(
                    code="GROUP_BOUNDARY_BLEED",
                    severity="HIGH",
                    mechanism="P8",
                    message=f"Validation '{diag.design_id}' leaked group identities across folds {diag.group_overlap_folds}.",
                    evidence={"design_id": diag.design_id, "group_overlap_folds": diag.group_overlap_folds},
                )
            )
        return warnings

    def audit_boundary_bleed(self, bleed_uv: float, tol_uv: float = 1e-12) -> list[LeakageWarning]:
        if bleed_uv > tol_uv:
            return [
                LeakageWarning(
                    code="TEMPORAL_BOUNDARY_FILTER_BLEED",
                    severity="HIGH",
                    mechanism="P9",
                    message=f"Cross-boundary filter bleed ({bleed_uv:.3e} uV) exceeds tolerance ({tol_uv:.3e} uV).",
                    evidence={"bleed_uv": bleed_uv, "tol_uv": tol_uv},
                )
            ]
        return []
