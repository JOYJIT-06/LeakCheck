"""Modular EEG preprocessing engine with explicit fit-scope provenance."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import mne
import numpy as np

from leakcheck._v1_core.config import Config
from leakcheck._v1_core.preprocess import FoldIsolatedPreprocessor, clean_raw

from .provenance import FitScope, PreprocessingProvenanceGraph


@dataclass
class PreprocessingConfig:
    """Configuration for LeakCheck V2 preprocessing operations."""

    bandpass_hz: tuple[float, float] = (8.0, 30.0)
    notch_hz: tuple[float, ...] = ()
    resample_hz: float | None = None
    reference: str | None = "average"
    baseline: tuple[float | None, float | None] | None = None
    use_ica: bool = True
    n_ica: int = 15
    bad_channel_z: float = 4.0
    bad_channel_corr_z: float = 3.0
    reject_mode: str = "adaptive"
    reject_uv: float = 150.0
    seed: int = 42


class PreprocessingEngine:
    """Stateless and stateful EEG preprocessing operations with provenance tracking."""

    def __init__(self, config: PreprocessingConfig | None = None) -> None:
        self.config = config or PreprocessingConfig()
        self.provenance = PreprocessingProvenanceGraph()

    def apply_notch(self, raw: mne.io.BaseRaw, freqs: tuple[float, ...] | None = None) -> mne.io.BaseRaw:
        target = freqs if freqs is not None else self.config.notch_hz
        out = raw.copy()
        if target:
            out.notch_filter(freqs=list(target), verbose="ERROR")
        self.provenance.record("notch_filter", FitScope.STATELESS, {"freqs": list(target)})
        return out

    def apply_bandpass(
        self,
        raw: mne.io.BaseRaw,
        l_freq: float | None = None,
        h_freq: float | None = None,
        *,
        scope: FitScope = FitScope.STATELESS,
    ) -> mne.io.BaseRaw:
        lf = self.config.bandpass_hz[0] if l_freq is None else l_freq
        hf = self.config.bandpass_hz[1] if h_freq is None else h_freq
        out = raw.copy().filter(l_freq=lf, h_freq=hf, verbose="ERROR")
        self.provenance.record("bandpass_filter", scope, {"l_freq": lf, "h_freq": hf})
        return out

    def apply_resample(self, raw: mne.io.BaseRaw, sfreq: float | None = None) -> mne.io.BaseRaw:
        target = sfreq if sfreq is not None else self.config.resample_hz
        out = raw.copy()
        if target is not None and float(out.info["sfreq"]) != float(target):
            out.resample(float(target), verbose="ERROR")
        self.provenance.record("resample", FitScope.STATELESS, {"target_sfreq": target})
        return out

    def apply_reference(self, raw: mne.io.BaseRaw, ref_type: str | None = None) -> mne.io.BaseRaw:
        target = self.config.reference if ref_type is None else ref_type
        out = raw.copy()
        if target is not None:
            out.set_eeg_reference(target, projection=False, verbose="ERROR")
        self.provenance.record("re_reference", FitScope.STATELESS, {"reference": target})
        return out

    def apply_baseline(
        self,
        epochs_data: np.ndarray,
        times: np.ndarray,
        baseline: tuple[float | None, float | None] | None = None,
    ) -> np.ndarray:
        """Subtract per-trial baseline mean over [tmin, tmax] from (n_trials, n_ch, n_times)."""
        win = self.config.baseline if baseline is None else baseline
        arr = np.asarray(epochs_data, dtype=np.float64).copy()
        if win is None:
            self.provenance.record("baseline_correction", FitScope.STATELESS, {"baseline": None})
            return arr
        t0 = times[0] if win[0] is None else float(win[0])
        t1 = times[-1] if win[1] is None else float(win[1])
        mask = (times >= t0 - 1e-9) & (times <= t1 + 1e-9)
        if not mask.any():
            raise ValueError(f"Baseline window {win} contains no samples in [{times[0]}, {times[-1]}]")
        arr -= arr[:, :, mask].mean(axis=2, keepdims=True)
        self.provenance.record("baseline_correction", FitScope.STATELESS, {"baseline": [t0, t1]})
        return arr

    def _to_emi_config(self) -> Config:
        return Config(
            use_ica=self.config.use_ica,
            n_ica=self.config.n_ica,
            bad_channel_z=self.config.bad_channel_z,
            bad_channel_corr_z=self.config.bad_channel_corr_z,
            reject_mode=self.config.reject_mode,
            reject_uv=self.config.reject_uv,
            seed=self.config.seed,
        )

    def fit_transform_fold_isolated(
        self,
        train_raws: list[mne.io.BaseRaw],
        test_raws: list[mne.io.BaseRaw],
    ) -> tuple[list[mne.io.BaseRaw], list[mne.io.BaseRaw], dict[str, Any]]:
        """Fit bad-channel interpolation & ICA strictly on train_raws, then transform test_raws."""
        cfg = self._to_emi_config()
        prep = FoldIsolatedPreprocessor(cfg)
        prep.fit(train_raws)
        clean_train = [prep.transform(r) for r in train_raws]
        clean_test = [prep.transform(r) for r in test_raws]
        info = dict(getattr(prep, "fit_info_", {}))
        self.provenance.record(
            "fold_isolated_ica_and_bad_channels",
            FitScope.FOLD_ISOLATED,
            {"use_ica": self.config.use_ica, "n_ica": self.config.n_ica},
            fitted_state={"bad_channels": info.get("bad_channels", []), "ica_excluded": info.get("ica_excluded", [])},
        )
        return clean_train, clean_test, info

    def fit_transform_global(self, raw_concat: mne.io.BaseRaw) -> tuple[mne.io.BaseRaw, dict[str, Any]]:
        """Apply whole-recording preprocessing (recorded as ENTIRE_DATASET fit-scope)."""
        cfg = self._to_emi_config()
        cleaned, info = clean_raw(raw_concat, cfg)
        self.provenance.record(
            "global_ica_and_bad_channels",
            FitScope.ENTIRE_DATASET,
            {"use_ica": self.config.use_ica, "n_ica": self.config.n_ica},
            fitted_state={"bad_channels": info.get("bad_channels", []), "ica_excluded": info.get("ica_excluded", [])},
        )
        return cleaned, info
