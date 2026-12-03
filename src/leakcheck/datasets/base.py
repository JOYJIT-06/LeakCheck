"""Core dataset contracts and quality-control interfaces for LeakCheck V2."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import mne
import numpy as np


@dataclass(frozen=True)
class DatasetMetadata:
    """Immutable provenance and structural metadata for an EEG dataset."""

    dataset_id: str
    display_name: str
    doi: str
    license: str
    paradigm: str
    n_subjects: int
    n_sessions: int
    n_channels: int
    sfreq: float
    classes: tuple[str, ...]
    montage: str
    file_formats: tuple[str, ...]
    eligible_for_mi: bool = True
    quarantined: bool = False
    quarantine_reason: str = ""
    notes: str = ""


@dataclass
class SubjectData:
    """Standardized epoch-level container for one subject."""

    subject_id: int | str
    X: np.ndarray
    y: np.ndarray
    runs: np.ndarray
    sessions: np.ndarray
    sfreq: float
    ch_names: tuple[str, ...]
    times: np.ndarray
    dataset_id: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.X.ndim != 3:
            raise ValueError(f"X must be 3D (n_trials, n_channels, n_times), got shape {self.X.shape}")
        n_trials = self.X.shape[0]
        if len(self.y) != n_trials or len(self.runs) != n_trials or len(self.sessions) != n_trials:
            raise ValueError("X, y, runs, and sessions must have matching trial counts")


class BaseEEGDataset(ABC):
    """Abstract base class for all LeakCheck V2 EEG dataset adapters."""

    metadata: DatasetMetadata

    def __init__(self, data_root: str | Path | None = None) -> None:
        self.data_root = Path(data_root) if data_root is not None else None

    @abstractmethod
    def available_subjects(self) -> list[int]:
        """Return sorted list of subject IDs available (or expected) in the dataset."""

    @abstractmethod
    def load_raw_runs(self, subject_id: int, **kwargs: Any) -> list[mne.io.BaseRaw]:
        """Load continuous runs for one subject as separate MNE BaseRaw objects."""

    def inspect_compatibility(self, subject_id: int | None = None) -> dict[str, Any]:
        """Inspect structural compatibility parameters for the dataset or one subject."""
        info: dict[str, Any] = {
            "dataset_id": self.metadata.dataset_id,
            "n_subjects_expected": self.metadata.n_subjects,
            "n_sessions": self.metadata.n_sessions,
            "n_channels": self.metadata.n_channels,
            "sfreq": self.metadata.sfreq,
            "classes": list(self.metadata.classes),
            "montage": self.metadata.montage,
            "eligible_for_mi": self.metadata.eligible_for_mi,
            "quarantined": self.metadata.quarantined,
        }
        if subject_id is not None:
            raws = self.load_raw_runs(subject_id)
            info["subject_id"] = subject_id
            info["n_runs_loaded"] = len(raws)
            info["sfreqs_observed"] = sorted({float(r.info["sfreq"]) for r in raws})
            info["n_channels_observed"] = sorted({len(r.ch_names) for r in raws})
            info["durations_sec"] = [round(r.n_times / float(r.info["sfreq"]), 3) for r in raws]
        return info

    def quality_control(self, subject_data: SubjectData) -> dict[str, Any]:
        """Compute basic trial, class-balance, and missing-data QC metrics."""
        unique, counts = np.unique(subject_data.y, return_counts=True)
        class_counts = {str(int(k)): int(v) for k, v in zip(unique, counts)}
        min_count = int(counts.min()) if counts.size else 0
        max_count = int(counts.max()) if counts.size else 0
        imbalance_ratio = float(max_count / min_count) if min_count > 0 else float("inf")
        has_nan = bool(np.isnan(subject_data.X).any())
        has_inf = bool(np.isinf(subject_data.X).any())
        return {
            "dataset_id": subject_data.dataset_id,
            "subject_id": subject_data.subject_id,
            "n_trials": int(subject_data.X.shape[0]),
            "n_channels": int(subject_data.X.shape[1]),
            "n_times": int(subject_data.X.shape[2]),
            "n_runs": int(len(np.unique(subject_data.runs))),
            "n_sessions": int(len(np.unique(subject_data.sessions))),
            "class_counts": class_counts,
            "imbalance_ratio": round(imbalance_ratio, 4),
            "has_nan": has_nan,
            "has_inf": has_inf,
            "passed": not (has_nan or has_inf or subject_data.X.shape[0] == 0),
        }
