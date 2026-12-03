"""Concrete EEG dataset adapters for LeakCheck V2."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import mne
import numpy as np

from .base import BaseEEGDataset, DatasetMetadata
from .loaders import load_mat, load_raw_file
from .registry import DatasetRegistry


def _sorted_subject_files(root: Path, subject_id: int, exts: tuple[str, ...]) -> list[Path]:
    """Find files for subject_id under common BIDS / MOABB / sub-XXX directory layouts."""
    if not root.exists():
        return []
    patterns = [
        f"sub-{subject_id:03d}",
        f"sub-{subject_id:02d}",
        f"sub-{subject_id}",
        f"S{subject_id:03d}",
        f"S{subject_id:02d}",
        f"s{subject_id:02d}",
        f"s{subject_id}",
        f"A{subject_id:02d}",
        f"B{subject_id:02d}",
        f"subj{subject_id:02d}",
    ]
    matched: list[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        rel = p.relative_to(root).as_posix()
        if any(pat in rel for pat in patterns):
            matched.append(p)
    return matched


def _raw_from_matrix(
    data_ch_by_t: np.ndarray,
    sfreq: float,
    ch_names: list[str] | None = None,
    ch_types: str | list[str] = "eeg",
) -> mne.io.RawArray:
    """Create an MNE RawArray from a (n_channels, n_times) matrix (in Volts)."""
    arr = np.asarray(data_ch_by_t, dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D array (n_channels, n_times), got {arr.shape}")
    n_ch = arr.shape[0]
    names = ch_names if ch_names is not None else [f"EEG{i + 1:03d}" for i in range(n_ch)]
    info = mne.create_info(ch_names=names, sfreq=float(sfreq), ch_types=ch_types)
    return mne.io.RawArray(arr, info, verbose="ERROR")


class PhysioNetDataset(BaseEEGDataset):
    """PhysioNet EEG Motor Movement/Imagery Dataset (N=109, 64 ch, 160 Hz)."""

    metadata = DatasetMetadata(
        dataset_id="physionet_eegmmidb",
        display_name="PhysioNet EEG Motor Movement/Imagery Dataset",
        doi="10.13026/C28G6P",
        license="ODC-By-1.0",
        paradigm="2C_left_right",
        n_subjects=109,
        n_sessions=1,
        n_channels=64,
        sfreq=160.0,
        classes=("left_hand", "right_hand"),
        montage="standard_1005",
        file_formats=(".edf",),
        notes="V1.1 primary baseline; runs 4, 8, 12 for L/R MI.",
    )

    def available_subjects(self) -> list[int]:
        return list(range(1, 110))

    def load_raw_runs(self, subject_id: int, runs: tuple[int, ...] = (4, 8, 12), **kwargs: Any) -> list[mne.io.BaseRaw]:
        if self.data_root is not None:
            local_files = _sorted_subject_files(self.data_root, subject_id, (".edf",))
            if local_files:
                run_tags = {f"R{r:02d}" for r in runs}
                selected = [p for p in local_files if any(tag in p.name for tag in run_tags)] or local_files
                montage = mne.channels.make_standard_montage("standard_1005")
                raws = []
                for p in selected:
                    raw = load_raw_file(p)
                    mne.datasets.eegbci.standardize(raw)
                    raw.set_montage(montage, match_case=False, on_missing="ignore")
                    raws.append(raw)
                return raws

        from leakcheck._v1_core.config import Config
        from leakcheck._v1_core.data import load_raw_runs as emi_load_raw_runs

        cfg = Config(runs=runs, data_path=str(self.data_root) if self.data_root else None)
        return emi_load_raw_runs(subject_id, cfg)


class Yang2025Dataset(BaseEEGDataset):
    """Yang et al. 2025 Longitudinal MI Dataset (WBCIC-SHU, N=51 2C / N=11 3C, 59 ch, 3 sessions)."""

    metadata = DatasetMetadata(
        dataset_id="yang2025",
        display_name="Yang et al. 2025 Longitudinal MI Dataset (WBCIC-SHU)",
        doi="10.1038/s41597-025-04826-y",
        license="CC-BY-4.0",
        paradigm="2C_left_right",
        n_subjects=51,
        n_sessions=3,
        n_channels=59,
        sfreq=1000.0,
        classes=("left_hand", "right_hand"),
        montage="standard_1020",
        file_formats=(".bdf", ".edf", ".mat", ".fif"),
        notes="Strictly separates 2C cohort (N=51) from 3C cohort (N=11).",
    )

    def __init__(self, data_root: str | Path | None = None, cohort: str = "2C") -> None:
        super().__init__(data_root=data_root)
        if cohort not in {"2C", "3C"}:
            raise ValueError(f"Yang2025 cohort must be '2C' or '3C', got {cohort!r}")
        self.cohort = cohort

    def available_subjects(self) -> list[int]:
        if self.data_root is not None and self.data_root.exists():
            found = []
            for d in sorted(self.data_root.iterdir()):
                if d.is_dir() and d.name.startswith("sub-"):
                    try:
                        found.append(int(d.name.split("-")[1]))
                    except (IndexError, ValueError):
                        continue
            if found:
                return found
        return list(range(1, 52)) if self.cohort == "2C" else list(range(1, 12))

    def load_raw_runs(self, subject_id: int, **kwargs: Any) -> list[mne.io.BaseRaw]:
        if self.data_root is None:
            raise FileNotFoundError("Yang2025Dataset requires data_root pointing to local/Drive yang2025 folder.")
        files = _sorted_subject_files(self.data_root, subject_id, (".bdf", ".edf", ".fif", ".vhdr", ".mat"))
        if not files:
            raise FileNotFoundError(f"No Yang2025 files found for subject {subject_id} in {self.data_root}")
        raws: list[mne.io.BaseRaw] = []
        for p in files:
            if p.suffix.lower() == ".mat":
                mat = load_mat(p)
                if "data" not in mat:
                    raise ValueError(f"MAT file {p} missing 'data' key")
                sfreq = float(mat.get("sfreq", mat.get("fs", self.metadata.sfreq)))
                raws.append(_raw_from_matrix(np.asarray(mat["data"]), sfreq=sfreq))
            else:
                raws.append(load_raw_file(p))
        return raws


class OpenBMIDataset(BaseEEGDataset):
    """OpenBMI / Lee2019_MI Dataset (N=54, 2 sessions, 62 EEG ch, 1000 Hz)."""

    metadata = DatasetMetadata(
        dataset_id="openbmi",
        display_name="OpenBMI / Lee et al. 2019 MI Dataset",
        doi="10.5524/100542",
        license="CC0-1.0",
        paradigm="2C_left_right",
        n_subjects=54,
        n_sessions=2,
        n_channels=62,
        sfreq=1000.0,
        classes=("left_hand", "right_hand"),
        montage="standard_1020",
        file_formats=(".mat", ".edf", ".fif"),
        notes="Supports Sessions 1 & 2 for cross-session D6 evaluation.",
    )

    def available_subjects(self) -> list[int]:
        return list(range(1, 55))

    def load_raw_runs(self, subject_id: int, sessions: tuple[int, ...] = (1, 2), **kwargs: Any) -> list[mne.io.BaseRaw]:
        if self.data_root is None:
            raise FileNotFoundError("OpenBMIDataset requires data_root.")
        files = _sorted_subject_files(self.data_root, subject_id, (".mat", ".edf", ".fif"))
        sess_tags = {f"sess{s:02d}" for s in sessions} | {f"session{s}" for s in sessions}
        selected = [p for p in files if any(tag in p.as_posix().lower() for tag in sess_tags)] or files
        if not selected:
            raise FileNotFoundError(f"No OpenBMI files found for subject {subject_id} in {self.data_root}")
        raws: list[mne.io.BaseRaw] = []
        for p in selected:
            if p.suffix.lower() == ".mat":
                mat = load_mat(p)
                if "data" in mat:
                    raws.append(_raw_from_matrix(np.asarray(mat["data"]), sfreq=float(mat.get("fs", 1000.0))))
                elif "EEG_MI_train" in mat or "EEG_MI_test" in mat:
                    for key in ("EEG_MI_train", "EEG_MI_test"):
                        if key in mat:
                            block = mat[key]
                            x = np.asarray(block.x).T
                            fs = float(getattr(block, "fs", 1000.0))
                            ch = list(getattr(block, "chan", [])) or None
                            raws.append(_raw_from_matrix(x * 1e-6, sfreq=fs, ch_names=ch))
                else:
                    raise ValueError(f"Unrecognized OpenBMI MAT layout in {p}")
            else:
                raws.append(load_raw_file(p))
        return raws


class BNCI2014_001Dataset(BaseEEGDataset):
    """BNCI2014-001 (BCI Competition IV 2a, N=9, 2 sessions, 22 EEG + 3 EOG ch, 250 Hz)."""

    metadata = DatasetMetadata(
        dataset_id="bnci2014_001",
        display_name="BNCI2014-001 (BCI Competition IV 2a)",
        doi="10.3389/fnins.2012.00055",
        license="CC-BY-4.0",
        paradigm="2C_left_right",
        n_subjects=9,
        n_sessions=2,
        n_channels=22,
        sfreq=250.0,
        classes=("left_hand", "right_hand", "feet", "tongue"),
        montage="standard_1020",
        file_formats=(".gdf", ".mat", ".fif"),
        notes="Supports binary (L vs R) or 4-class filtering.",
    )

    def available_subjects(self) -> list[int]:
        return list(range(1, 10))

    def load_raw_runs(self, subject_id: int, **kwargs: Any) -> list[mne.io.BaseRaw]:
        if self.data_root is None:
            raise FileNotFoundError("BNCI2014_001Dataset requires data_root.")
        files = _sorted_subject_files(self.data_root, subject_id, (".gdf", ".fif", ".mat"))
        if not files:
            raise FileNotFoundError(f"No BNCI2014-001 files found for subject {subject_id} in {self.data_root}")
        raws = []
        for p in files:
            if p.suffix.lower() == ".mat":
                mat = load_mat(p)
                raws.append(_raw_from_matrix(np.asarray(mat["data"]), sfreq=float(mat.get("sfreq", 250.0))))
            else:
                raws.append(load_raw_file(p))
        return raws


class BNCI2014_004Dataset(BaseEEGDataset):
    """BNCI2014-004 (BCI Competition IV 2b, N=9, 5 sessions, 3 EEG + 3 EOG ch, 250 Hz)."""

    metadata = DatasetMetadata(
        dataset_id="bnci2014_004",
        display_name="BNCI2014-004 (BCI Competition IV 2b)",
        doi="10.1109/TNSRE.2007.906956",
        license="CC-BY-4.0",
        paradigm="2C_left_right",
        n_subjects=9,
        n_sessions=5,
        n_channels=3,
        sfreq=250.0,
        classes=("left_hand", "right_hand"),
        montage="standard_1020",
        file_formats=(".gdf", ".mat", ".fif"),
    )

    def available_subjects(self) -> list[int]:
        return list(range(1, 10))

    def load_raw_runs(self, subject_id: int, **kwargs: Any) -> list[mne.io.BaseRaw]:
        if self.data_root is None:
            raise FileNotFoundError("BNCI2014_004Dataset requires data_root.")
        files = _sorted_subject_files(self.data_root, subject_id, (".gdf", ".fif", ".mat"))
        if not files:
            raise FileNotFoundError(f"No BNCI2014-004 files found for subject {subject_id} in {self.data_root}")
        raws = []
        for p in files:
            if p.suffix.lower() == ".mat":
                mat = load_mat(p)
                raws.append(_raw_from_matrix(np.asarray(mat["data"]), sfreq=float(mat.get("sfreq", 250.0))))
            else:
                raws.append(load_raw_file(p))
        return raws


class Cho2017Dataset(BaseEEGDataset):
    """Cho et al. 2017 Motor Imagery Dataset (N=52, 1 session, 64 ch, 512 Hz)."""

    metadata = DatasetMetadata(
        dataset_id="cho2017",
        display_name="Cho et al. 2017 Motor Imagery Dataset",
        doi="10.5524/100295",
        license="CC0-1.0",
        paradigm="2C_left_right",
        n_subjects=52,
        n_sessions=1,
        n_channels=64,
        sfreq=512.0,
        classes=("left_hand", "right_hand"),
        montage="biosemi64",
        file_formats=(".mat", ".edf", ".fif"),
    )

    def available_subjects(self) -> list[int]:
        return list(range(1, 53))

    def load_raw_runs(self, subject_id: int, **kwargs: Any) -> list[mne.io.BaseRaw]:
        if self.data_root is None:
            raise FileNotFoundError("Cho2017Dataset requires data_root.")
        files = _sorted_subject_files(self.data_root, subject_id, (".mat", ".edf", ".fif"))
        if not files:
            raise FileNotFoundError(f"No Cho2017 files found for subject {subject_id} in {self.data_root}")
        raws = []
        for p in files:
            if p.suffix.lower() == ".mat":
                mat = load_mat(p)
                if "eeg" in mat:
                    eeg = mat["eeg"]
                    fs = float(getattr(eeg, "srate", 512.0))
                    left = np.asarray(eeg.imagery_left)[:64]
                    right = np.asarray(eeg.imagery_right)[:64]
                    raws.append(_raw_from_matrix(left * 1e-6, sfreq=fs))
                    raws.append(_raw_from_matrix(right * 1e-6, sfreq=fs))
                elif "data" in mat:
                    raws.append(_raw_from_matrix(np.asarray(mat["data"]), sfreq=float(mat.get("sfreq", 512.0))))
                else:
                    raise ValueError(f"Unrecognized Cho2017 MAT structure in {p}")
            else:
                raws.append(load_raw_file(p))
        return raws


class HighGammaDataset(BaseEEGDataset):
    """High-Gamma Dataset (Schirrmeister et al. 2017, N=14, 128 ch, 500 Hz)."""

    metadata = DatasetMetadata(
        dataset_id="high_gamma",
        display_name="High-Gamma Dataset (Schirrmeister et al. 2017)",
        doi="10.1002/hbm.23730",
        license="CC-BY-4.0",
        paradigm="4C_motor_imagery",
        n_subjects=14,
        n_sessions=1,
        n_channels=128,
        sfreq=500.0,
        classes=("left_hand", "right_hand", "feet", "rest"),
        montage="standard_1005",
        file_formats=(".edf", ".fif", ".mat"),
    )

    def available_subjects(self) -> list[int]:
        return list(range(1, 15))

    def load_raw_runs(self, subject_id: int, **kwargs: Any) -> list[mne.io.BaseRaw]:
        if self.data_root is None:
            raise FileNotFoundError("HighGammaDataset requires data_root.")
        files = _sorted_subject_files(self.data_root, subject_id, (".edf", ".fif", ".mat"))
        if not files:
            raise FileNotFoundError(f"No HighGamma files found for subject {subject_id} in {self.data_root}")
        raws = []
        for p in files:
            if p.suffix.lower() == ".mat":
                mat = load_mat(p)
                raws.append(_raw_from_matrix(np.asarray(mat["data"]), sfreq=float(mat.get("sfreq", 500.0))))
            else:
                raws.append(load_raw_file(p))
        return raws


DEFAULT_REGISTRY = DatasetRegistry()
for _cls in (
    PhysioNetDataset,
    Yang2025Dataset,
    OpenBMIDataset,
    BNCI2014_001Dataset,
    BNCI2014_004Dataset,
    Cho2017Dataset,
    HighGammaDataset,
):
    DEFAULT_REGISTRY.register(_cls.metadata.dataset_id, _cls)
