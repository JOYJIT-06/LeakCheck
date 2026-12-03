"""Leakage mechanism registry (P1-P9), P2 ICA/QC modes, and P9 boundary-bleed verification."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import mne
import numpy as np

from leakcheck._v1_core.leakcheck import (
    Ctx,
    NotApplicable,
    audit_subject,
    p1_csp_on_all,
    p3_scale_inside,
    p3_scale_on_all,
    p4_select_inside,
    p4_select_on_all,
    p5_tune_nested,
    p5_tune_on_test,
    p6_overlap_loro,
    p6_overlap_random,
    p7_aug_all_random,
    p7_aug_train_only,
)
from leakcheck._v1_core.signal_utils import adaptive_reject_mask, trial_artifact_statistic
from leakcheck.preprocessing import PreprocessingConfig, PreprocessingEngine


@dataclass(frozen=True)
class LeakageMechanismSpec:
    """Metadata describing a canonical leakage mechanism P1-P9."""

    mechanism_id: str
    name: str
    category: str
    clean_comparator: str
    requires_continuous_raw: bool = False
    requires_spatial_filter: bool = False


LEAKAGE_REGISTRY: dict[str, LeakageMechanismSpec] = {
    "P1": LeakageMechanismSpec("P1", "Global Spatial Filtering (CSP)", "supervised_feature", "D3_loro", requires_spatial_filter=True),
    "P2": LeakageMechanismSpec("P2", "Global ICA / QC Preprocessing", "continuous_preprocessing", "D3_ica_fold_isolated", requires_continuous_raw=True),
    "P3": LeakageMechanismSpec("P3", "Global Feature Normalization", "unsupervised_feature", "p3_scale_inside"),
    "P4": LeakageMechanismSpec("P4", "Global Feature Selection", "supervised_feature", "p4_select_inside"),
    "P5": LeakageMechanismSpec("P5", "Hyperparameter Snooping", "model_selection", "p5_tune_nested"),
    "P6": LeakageMechanismSpec("P6", "Sliding Window Overlap", "temporal_overlap", "p6_overlap_loro"),
    "P7": LeakageMechanismSpec("P7", "Pre-Split Augmentation", "augmentation", "p7_aug_train_only"),
    "P8": LeakageMechanismSpec("P8", "Subject / Session Identity Bleed", "split_identity", "D7_loso_subject"),
    "P9": LeakageMechanismSpec("P9", "Temporal / Run-Boundary Convolution Bleed", "boundary_bleed", "filter_run_independent", requires_continuous_raw=True),
}


def run_p2_ica_comparison(
    train_raws: list[mne.io.BaseRaw],
    test_raws: list[mne.io.BaseRaw],
    *,
    config: PreprocessingConfig | None = None,
) -> dict[str, Any]:
    """Compare P2a global ICA unmixing across concatenated runs vs D3 fold-isolated ICA."""
    cfg = config or PreprocessingConfig(use_ica=True, n_ica=min(10, len(train_raws[0].ch_names) - 1))

    isolated_engine = PreprocessingEngine(cfg)
    iso_tr, iso_te, iso_info = isolated_engine.fit_transform_fold_isolated(train_raws, test_raws)

    global_engine = PreprocessingEngine(cfg)
    concat_raw = mne.concatenate_raws([r.copy() for r in (*train_raws, *test_raws)])
    glob_clean, glob_info = global_engine.fit_transform_global(concat_raw)

    n_tr_samples = sum(r.n_times for r in train_raws)
    iso_tr_data = np.concatenate([r.get_data() for r in iso_tr], axis=1)
    glob_tr_data = glob_clean.get_data()[:, :n_tr_samples]
    max_diff_uv = float(np.max(np.abs(iso_tr_data - glob_tr_data)) * 1e6)

    return {
        "mechanism": "P2a_ica_global",
        "isolated_has_global_fit": isolated_engine.provenance.has_global_fit(),
        "global_has_global_fit": global_engine.provenance.has_global_fit(),
        "isolated_ica_excluded": iso_info.get("ica_excluded", []),
        "global_ica_excluded": glob_info.get("ica_excluded", []),
        "max_train_diff_uv": max_diff_uv,
        "isolated_test_runs": len(iso_te),
    }


def run_p2b_qc_comparison(
    train_epochs: np.ndarray,
    test_epochs: np.ndarray,
    *,
    reject_k: float = 3.5,
    floor_uv: float = 100.0,
    cap_uv: float = 300.0,
) -> dict[str, Any]:
    """Compare P2b global adaptive rejection threshold vs train-only threshold."""
    tr_stat = trial_artifact_statistic(train_epochs * 1e6)
    te_stat = trial_artifact_statistic(test_epochs * 1e6)
    all_stat = np.concatenate([tr_stat, te_stat])

    keep_tr, thresh_tr = adaptive_reject_mask(tr_stat, reject_k, floor_uv, cap_uv)
    keep_all, thresh_all = adaptive_reject_mask(all_stat, reject_k, floor_uv, cap_uv)
    return {
        "mechanism": "P2b_qc_global",
        "threshold_train_only_uv": float(thresh_tr),
        "threshold_global_uv": float(thresh_all),
        "threshold_shift_uv": float(abs(thresh_all - thresh_tr)),
        "train_kept_isolated": int(keep_tr.sum()),
        "all_kept_global": int(keep_all.sum()),
    }


def filter_runs_isolated(
    train_raw: mne.io.BaseRaw,
    test_raw: mne.io.BaseRaw,
    *,
    l_freq: float = 8.0,
    h_freq: float = 30.0,
) -> tuple[mne.io.BaseRaw, mne.io.BaseRaw]:
    """Clean P9 comparator: zero-phase FIR bandpass applied inside isolated per-run buffers."""
    tr_f = train_raw.copy().filter(l_freq=l_freq, h_freq=h_freq, phase="zero", pad="reflect_limited", verbose="ERROR")
    te_f = test_raw.copy().filter(l_freq=l_freq, h_freq=h_freq, phase="zero", pad="reflect_limited", verbose="ERROR")
    return tr_f, te_f


def inject_boundary_filter_bleed(
    train_raw: mne.io.BaseRaw,
    test_raw: mne.io.BaseRaw,
    *,
    l_freq: float = 8.0,
    h_freq: float = 30.0,
    gap_sec: float = 0.0,
) -> tuple[mne.io.BaseRaw, mne.io.BaseRaw]:
    """P9 contamination: filter unbroken array concatenation [train, gap, test] across boundary."""
    sfreq = float(train_raw.info["sfreq"])
    n_tr = train_raw.n_times
    gap_samples = int(round(gap_sec * sfreq))

    arrays = [train_raw.get_data()]
    if gap_samples > 0:
        arrays.append(np.zeros((len(train_raw.ch_names), gap_samples), dtype=np.float64))
    arrays.append(test_raw.get_data())

    concat = mne.io.RawArray(np.concatenate(arrays, axis=1), train_raw.info.copy(), verbose="ERROR")
    concat.filter(l_freq=l_freq, h_freq=h_freq, phase="zero", pad="reflect_limited", verbose="ERROR")

    tr_bleed = mne.io.RawArray(concat.get_data()[:, :n_tr], train_raw.info.copy(), verbose="ERROR")
    te_start = n_tr + gap_samples
    te_bleed = mne.io.RawArray(concat.get_data()[:, te_start:], test_raw.info.copy(), verbose="ERROR")
    return tr_bleed, te_bleed


def verify_kronecker_boundary_bleed(
    *,
    sfreq: float = 250.0,
    n_sec_per_run: float = 4.0,
    l_freq: float = 8.0,
    h_freq: float = 30.0,
    tol_uv: float = 1e-12,
) -> dict[str, Any]:
    """Mathematical P9 Kronecker impulse test in float64.

    Places delta[n_test_start] = 1e-4 V (100 uV) at sample 0 of test_raw while train_raw is zero.
    Verifies:
    1) Isolated filtering has zero bleed into train_raw (||x_train||_inf <= tol_uv).
    2) Un-guarded concatenated filtering (gap=0.0 s) bleeds nonzero energy into train_raw (> tol_uv).
    """
    n_samp = int(round(sfreq * n_sec_per_run))
    info = mne.create_info(["C3"], sfreq=sfreq, ch_types="eeg")
    tr_zero = mne.io.RawArray(np.zeros((1, n_samp), dtype=np.float64), info, verbose="ERROR")
    te_imp_data = np.zeros((1, n_samp), dtype=np.float64)
    te_imp_data[0, 0] = 1e-4  # 100 uV Kronecker impulse at boundary
    te_imp = mne.io.RawArray(te_imp_data, info.copy(), verbose="ERROR")

    tr_iso, _ = filter_runs_isolated(tr_zero, te_imp, l_freq=l_freq, h_freq=h_freq)
    tr_cat, _ = inject_boundary_filter_bleed(tr_zero, te_imp, l_freq=l_freq, h_freq=h_freq, gap_sec=0.0)

    iso_bleed_uv = float(np.max(np.abs(tr_iso.get_data())) * 1e6)
    cat_bleed_uv = float(np.max(np.abs(tr_cat.get_data() - tr_iso.get_data())) * 1e6)

    return {
        "tol_uv": tol_uv,
        "isolated_bleed_uv": iso_bleed_uv,
        "concat_bleed_uv": cat_bleed_uv,
        "passed_isolated_tolerance": iso_bleed_uv <= tol_uv,
        "bleed_detected_on_concat": cat_bleed_uv > tol_uv,
    }


__all__ = [
    "Ctx",
    "LEAKAGE_REGISTRY",
    "LeakageMechanismSpec",
    "NotApplicable",
    "audit_subject",
    "filter_runs_isolated",
    "inject_boundary_filter_bleed",
    "p1_csp_on_all",
    "p3_scale_inside",
    "p3_scale_on_all",
    "p4_select_inside",
    "p4_select_on_all",
    "p5_tune_nested",
    "p5_tune_on_test",
    "p6_overlap_loro",
    "p6_overlap_random",
    "p7_aug_all_random",
    "p7_aug_train_only",
    "run_p2_ica_comparison",
    "run_p2b_qc_comparison",
    "verify_kronecker_boundary_bleed",
]
