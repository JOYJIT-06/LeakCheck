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
    "P4": LeakageMechanismSpec("P4", "Global Feature Selection", "supervised_feature", "p4_feature_select_inside"),
    "P5": LeakageMechanismSpec("P5", "Hyperparameter Snooping", "model_selection", "p5_tune_nested"),
    "P6": LeakageMechanismSpec("P6", "Sliding Window Overlap", "temporal_overlap", "p6_parent_grouped"),
    "P7": LeakageMechanismSpec("P7", "Pre-Split Augmentation", "augmentation", "p7_aug_train_only"),
    "P8": LeakageMechanismSpec("P8", "Global Channel Selection", "sensor_selection", "p8_channel_select_inside"),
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


def _fit_eval_csp_lda(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, y_te: np.ndarray, *, n_csp: int = 4) -> float:
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from leakcheck._v1_core.decoders import get_csp_factory

    csp = get_csp_factory("rank_safe")(min(n_csp, X_tr.shape[1]))
    z_tr = csp.fit_transform(X_tr, y_tr)
    z_te = csp.transform(X_te)
    clf = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(z_tr, y_tr)
    return float(np.mean(clf.predict(z_te) == y_te))


def run_p1_comparison(X: np.ndarray, y: np.ndarray, runs: np.ndarray, *, n_csp: int = 4) -> dict[str, Any]:
    """Matched P1 comparison: fold-isolated CSP vs global CSP fitted on all trials/labels."""
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from leakcheck._v1_core.decoders import get_csp_factory
    from leakcheck._v1_core.splitters import loro_splits

    folds = loro_splits(runs)[0]
    csp_all = get_csp_factory("rank_safe")(min(n_csp, X.shape[1]))
    z_all = csp_all.fit_transform(X, y)

    clean_accs, leaky_accs = [], []
    for tr, te in folds:
        clean_accs.append(_fit_eval_csp_lda(X[tr], y[tr], X[te], y[te], n_csp=n_csp))
        clf_l = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(z_all[tr], y[tr])
        leaky_accs.append(float(np.mean(clf_l.predict(z_all[te]) == y[te])))
    c_acc, l_acc = float(np.mean(clean_accs)), float(np.mean(leaky_accs))
    return {"mechanism": "P1", "clean_acc": c_acc, "leaky_acc": l_acc, "delta_pp": (l_acc - c_acc) * 100.0, "clean_global_fit": False, "leaky_global_fit": True}


def run_p3_scaling_comparison(X: np.ndarray, y: np.ndarray, runs: np.ndarray, *, n_csp: int = 4) -> dict[str, Any]:
    """Matched P3 comparison: train-only ChannelScaler vs global ChannelScaler on all trials."""
    from leakcheck._v1_core.decoders import ChannelScaler
    from leakcheck._v1_core.splitters import loro_splits

    folds = loro_splits(runs)[0]
    X_glob = ChannelScaler().fit(X).transform(X)

    clean_accs, leaky_accs = [], []
    for tr, te in folds:
        sc = ChannelScaler().fit(X[tr])
        clean_accs.append(_fit_eval_csp_lda(sc.transform(X[tr]), y[tr], sc.transform(X[te]), y[te], n_csp=n_csp))
        leaky_accs.append(_fit_eval_csp_lda(X_glob[tr], y[tr], X_glob[te], y[te], n_csp=n_csp))
    c_acc, l_acc = float(np.mean(clean_accs)), float(np.mean(leaky_accs))
    return {"mechanism": "P3", "clean_acc": c_acc, "leaky_acc": l_acc, "delta_pp": (l_acc - c_acc) * 100.0, "clean_global_fit": False, "leaky_global_fit": True}


def run_p4_feature_selection_comparison(
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    *,
    n_keep: int = 4,
    n_noise_features: int = 16,
    seed: int = 42,
) -> dict[str, Any]:
    """Matched P4 comparison: fold-isolated SelectKBest feature selection vs global selection."""
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.feature_selection import SelectKBest, f_classif
    from leakcheck._v1_core.splitters import loro_splits

    rng = np.random.default_rng(seed)
    feats = np.log(np.maximum(np.var(X, axis=2), 1e-12))
    if n_noise_features > 0:
        feats = np.concatenate([feats, rng.standard_normal((len(feats), n_noise_features))], axis=1)
    k = min(n_keep, feats.shape[1])

    sel_all = SelectKBest(f_classif, k=k).fit(feats, y)
    feats_glob = sel_all.transform(feats)
    folds = loro_splits(runs)[0]

    clean_accs, leaky_accs = [], []
    clean_selected = []
    for tr, te in folds:
        sel_tr = SelectKBest(f_classif, k=k).fit(feats[tr], y[tr])
        clean_selected.append(sel_tr.get_support(indices=True).tolist())
        clf_c = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(sel_tr.transform(feats[tr]), y[tr])
        clean_accs.append(float(np.mean(clf_c.predict(sel_tr.transform(feats[te])) == y[te])))

        clf_l = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(feats_glob[tr], y[tr])
        leaky_accs.append(float(np.mean(clf_l.predict(feats_glob[te]) == y[te])))
    c_acc, l_acc = float(np.mean(clean_accs)), float(np.mean(leaky_accs))
    return {
        "mechanism": "P4",
        "clean_acc": c_acc,
        "leaky_acc": l_acc,
        "delta_pp": (l_acc - c_acc) * 100.0,
        "clean_selected_features": clean_selected,
        "global_selected_features": sel_all.get_support(indices=True).tolist(),
    }


def run_p5_tuning_comparison(
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    *,
    C_grid: tuple[float, ...] = (0.01, 0.1, 1.0, 10.0),
    n_csp: int = 4,
    seed: int = 42,
) -> dict[str, Any]:
    """Matched P5 comparison: train-internal nested LORO tuning vs test-set hyperparameter snooping."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from leakcheck._v1_core.decoders import get_csp_factory
    from leakcheck._v1_core.splitters import loro_splits

    folds = loro_splits(runs)[0]
    csp_factory = get_csp_factory("rank_safe")

    def _make(c_val: float) -> Pipeline:
        return Pipeline([("csp", csp_factory(min(n_csp, X.shape[1]))), ("clf", LogisticRegression(C=c_val, max_iter=1000, random_state=seed))])

    clean_accs, leaky_accs = [], []
    clean_choices, leaky_choices = [], []
    for tr, te in folds:
        # Clean: inner LORO strictly inside tr
        inner = loro_splits(runs[tr])[0]
        best_c_clean = C_grid[0]
        best_inner = -1.0
        for c_val in C_grid:
            sc = float(np.mean([float(np.mean(_make(c_val).fit(X[tr][itr], y[tr][itr]).predict(X[tr][ite]) == y[tr][ite])) for itr, ite in inner]))
            if sc > best_inner:
                best_inner, best_c_clean = sc, c_val
        clean_choices.append(best_c_clean)
        clean_accs.append(float(np.mean(_make(best_c_clean).fit(X[tr], y[tr]).predict(X[te]) == y[te])))

        # Leaky P5: tune directly on held-out te
        best_c_leaky, best_te = C_grid[0], -1.0
        for c_val in C_grid:
            sc = float(np.mean(_make(c_val).fit(X[tr], y[tr]).predict(X[te]) == y[te]))
            if sc > best_te:
                best_te, best_c_leaky = sc, c_val
        leaky_choices.append(best_c_leaky)
        leaky_accs.append(best_te)

    c_acc, l_acc = float(np.mean(clean_accs)), float(np.mean(leaky_accs))
    return {
        "mechanism": "P5",
        "clean_acc": c_acc,
        "leaky_acc": l_acc,
        "delta_pp": (l_acc - c_acc) * 100.0,
        "clean_selected_C": clean_choices,
        "leaky_selected_C": leaky_choices,
    }


def run_p6_overlap_comparison(
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    *,
    win_len: int | None = None,
    step: int | None = None,
    n_csp: int = 4,
    seed: int = 42,
) -> dict[str, Any]:
    """Matched P6 comparison: parent-trial grouped splitting vs random pooled sliding windows."""
    from sklearn.model_selection import GroupKFold, StratifiedKFold

    n_trials, _, n_times = X.shape
    w = win_len or max(20, n_times // 2)
    s = step or max(5, w // 4)
    starts = list(range(0, n_times - w + 1, s))
    if len(starts) < 2:
        starts = [0, max(0, n_times - w)]

    Xw_list, yw_list, parent_list, interval_list = [], [], [], []
    for t_idx in range(n_trials):
        for st in starts:
            Xw_list.append(X[t_idx, :, st : st + w])
            yw_list.append(y[t_idx])
            parent_list.append(t_idx)
            interval_list.append((t_idx, st, st + w))

    Xw = np.stack(Xw_list, axis=0)
    yw = np.asarray(yw_list, dtype=np.int64)
    parents = np.asarray(parent_list, dtype=np.int64)

    def _overlap_count(tr_idx: np.ndarray, te_idx: np.ndarray) -> int:
        tr_p = set(parents[tr_idx].tolist())
        te_p = set(parents[te_idx].tolist())
        return len(tr_p & te_p)

    gkf = GroupKFold(n_splits=min(3, len(np.unique(parents))))
    clean_accs, clean_overlaps = [], []
    for tr, te in gkf.split(Xw, yw, groups=parents):
        clean_overlaps.append(_overlap_count(tr, te))
        clean_accs.append(_fit_eval_csp_lda(Xw[tr], yw[tr], Xw[te], yw[te], n_csp=n_csp))

    skf = StratifiedKFold(n_splits=min(3, len(np.unique(parents))), shuffle=True, random_state=seed)
    leaky_accs, leaky_overlaps = [], []
    for tr, te in skf.split(Xw, yw):
        leaky_overlaps.append(_overlap_count(tr, te))
        leaky_accs.append(_fit_eval_csp_lda(Xw[tr], yw[tr], Xw[te], yw[te], n_csp=n_csp))

    c_acc, l_acc = float(np.mean(clean_accs)), float(np.mean(leaky_accs))
    return {
        "mechanism": "P6",
        "clean_acc": c_acc,
        "leaky_acc": l_acc,
        "delta_pp": (l_acc - c_acc) * 100.0,
        "clean_parent_overlaps": int(sum(clean_overlaps)),
        "leaky_parent_overlaps": int(sum(leaky_overlaps)),
    }


def run_p7_augmentation_comparison(
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    *,
    n_aug: int = 2,
    n_csp: int = 4,
    seed: int = 42,
) -> dict[str, Any]:
    """Matched P7 comparison: train-only augmentation vs pre-split augmentation leaking test descendants."""
    from leakcheck._v1_core.splitters import loro_splits

    rng = np.random.default_rng(seed)
    folds = loro_splits(runs)[0]
    clean_accs, leaky_accs = [], []
    clean_test_descendants, leaky_test_descendants = 0, 0

    def _aug(X_src: np.ndarray, y_src: np.ndarray, parent_ids: np.ndarray, n_copies: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        xs, ys, ps = [X_src], [y_src], [parent_ids]
        sd = np.maximum(X_src.std(axis=2, keepdims=True), 1e-8)
        for _ in range(n_copies):
            xs.append(X_src + 0.05 * sd * rng.standard_normal(X_src.shape))
            ys.append(y_src)
            ps.append(parent_ids)
        return np.concatenate(xs, axis=0), np.concatenate(ys, axis=0), np.concatenate(ps, axis=0)

    for tr, te in folds:
        te_set = set(te.tolist())
        # Clean: augment strictly inside tr
        X_tr_c, y_tr_c, p_tr_c = _aug(X[tr], y[tr], tr, n_aug)
        clean_test_descendants += len(set(p_tr_c.tolist()) & te_set)
        clean_accs.append(_fit_eval_csp_lda(X_tr_c, y_tr_c, X[te], y[te], n_csp=n_csp))

        # Leaky P7: augment full dataset before splitting, so noisy copies of test trials enter train
        X_aug_all, y_aug_all, p_all = _aug(X, y, np.arange(len(X)), n_aug)
        # Keep original tr + augmented copies from all trials (including te!)
        aug_mask = np.ones(len(X_aug_all), dtype=bool)
        aug_mask[: len(X)] = np.isin(np.arange(len(X)), tr)
        p_tr_l = p_all[aug_mask]
        leaky_test_descendants += len(set(p_tr_l.tolist()) & te_set)
        leaky_accs.append(_fit_eval_csp_lda(X_aug_all[aug_mask], y_aug_all[aug_mask], X[te], y[te], n_csp=n_csp))

    c_acc, l_acc = float(np.mean(clean_accs)), float(np.mean(leaky_accs))
    return {
        "mechanism": "P7",
        "clean_acc": c_acc,
        "leaky_acc": l_acc,
        "delta_pp": (l_acc - c_acc) * 100.0,
        "clean_test_descendants_in_train": clean_test_descendants,
        "leaky_test_descendants_in_train": leaky_test_descendants,
    }


def run_p8_channel_selection_comparison(
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    *,
    n_keep_ch: int = 4,
    n_noise_ch: int = 8,
    n_csp: int = 4,
    seed: int = 42,
) -> dict[str, Any]:
    """Matched P8 comparison: fold-isolated ChannelSelector vs global ChannelSelector on all trials."""
    from leakcheck._v1_core.decoders import ChannelSelector, add_noise_channels
    from leakcheck._v1_core.splitters import loro_splits

    Xn = add_noise_channels(X, n_noise_ch, seed=seed) if n_noise_ch > 0 else X
    k_ch = min(n_keep_ch, Xn.shape[1])
    sel_all = ChannelSelector(k_ch).fit(Xn, y)
    X_glob = sel_all.transform(Xn)
    folds = loro_splits(runs)[0]

    clean_accs, leaky_accs = [], []
    clean_channels = []
    for tr, te in folds:
        sel_tr = ChannelSelector(k_ch).fit(Xn[tr], y[tr])
        clean_channels.append(sel_tr.idx_.tolist())
        clean_accs.append(_fit_eval_csp_lda(sel_tr.transform(Xn[tr]), y[tr], sel_tr.transform(Xn[te]), y[te], n_csp=n_csp))
        leaky_accs.append(_fit_eval_csp_lda(X_glob[tr], y[tr], X_glob[te], y[te], n_csp=n_csp))

    c_acc, l_acc = float(np.mean(clean_accs)), float(np.mean(leaky_accs))
    return {
        "mechanism": "P8",
        "clean_acc": c_acc,
        "leaky_acc": l_acc,
        "delta_pp": (l_acc - c_acc) * 100.0,
        "clean_selected_channels": clean_channels,
        "global_selected_channels": sel_all.idx_.tolist(),
    }


def run_mechanism_pair(
    mechanism_id: str,
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    *,
    seed: int = 42,
    **kwargs: Any,
) -> dict[str, Any]:
    """Unified dispatcher executing matched clean-vs-contaminated comparisons for P1, P3-P8."""
    key = mechanism_id.upper()
    dispatch = {
        "P1": lambda: run_p1_comparison(X, y, runs, **kwargs),
        "P3": lambda: run_p3_scaling_comparison(X, y, runs, **kwargs),
        "P4": lambda: run_p4_feature_selection_comparison(X, y, runs, seed=seed, **kwargs),
        "P5": lambda: run_p5_tuning_comparison(X, y, runs, seed=seed, **kwargs),
        "P6": lambda: run_p6_overlap_comparison(X, y, runs, seed=seed, **kwargs),
        "P7": lambda: run_p7_augmentation_comparison(X, y, runs, seed=seed, **kwargs),
        "P8": lambda: run_p8_channel_selection_comparison(X, y, runs, seed=seed, **kwargs),
    }
    if key in {"P2", "P9"}:
        raise NotApplicable(f"{key} requires continuous Raw recordings (use run_p2_ica_comparison / verify_kronecker_boundary_bleed).")
    if key not in dispatch:
        raise ValueError(f"Unknown mechanism '{mechanism_id}'. Available: {sorted(LEAKAGE_REGISTRY)}")
    return dispatch[key]()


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
    "run_mechanism_pair",
    "run_p1_comparison",
    "run_p2_ica_comparison",
    "run_p2b_qc_comparison",
    "run_p3_scaling_comparison",
    "run_p4_feature_selection_comparison",
    "run_p5_tuning_comparison",
    "run_p6_overlap_comparison",
    "run_p7_augmentation_comparison",
    "run_p8_channel_selection_comparison",
    "verify_kronecker_boundary_bleed",
]
