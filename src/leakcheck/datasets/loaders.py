"""Format-level EEG file loaders (EDF, BDF, GDF, BrainVision, MAT, FIF)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import mne
from scipy.io import loadmat


def load_edf(path: str | Path, preload: bool = True, verbose: str = "ERROR") -> mne.io.BaseRaw:
    return mne.io.read_raw_edf(str(path), preload=preload, verbose=verbose)


def load_bdf(path: str | Path, preload: bool = True, verbose: str = "ERROR") -> mne.io.BaseRaw:
    return mne.io.read_raw_bdf(str(path), preload=preload, verbose=verbose)


def load_gdf(path: str | Path, preload: bool = True, verbose: str = "ERROR") -> mne.io.BaseRaw:
    return mne.io.read_raw_gdf(str(path), preload=preload, verbose=verbose)


def load_brainvision(vhdr_path: str | Path, preload: bool = True, verbose: str = "ERROR") -> mne.io.BaseRaw:
    return mne.io.read_raw_brainvision(str(vhdr_path), preload=preload, verbose=verbose)


def load_fif(path: str | Path, preload: bool = True, verbose: str = "ERROR") -> mne.io.BaseRaw:
    return mne.io.read_raw_fif(str(path), preload=preload, verbose=verbose)


def load_mat(path: str | Path) -> dict[str, Any]:
    """Load a MATLAB .mat file with squeezed arrays and simplified structs."""
    return loadmat(str(path), squeeze_me=True, struct_as_record=False)


def load_raw_file(path: str | Path, preload: bool = True, verbose: str = "ERROR") -> mne.io.BaseRaw:
    """Auto-dispatch raw EEG file loading by extension."""
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".edf":
        return load_edf(p, preload=preload, verbose=verbose)
    if ext == ".bdf":
        return load_bdf(p, preload=preload, verbose=verbose)
    if ext == ".gdf":
        return load_gdf(p, preload=preload, verbose=verbose)
    if ext == ".vhdr":
        return load_brainvision(p, preload=preload, verbose=verbose)
    if ext == ".fif":
        return load_fif(p, preload=preload, verbose=verbose)
    raise ValueError(f"Unsupported continuous EEG file format '{ext}' for {p}")
