"""Positive control generators and leakage inflation sanity checks."""

from __future__ import annotations

import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

from leakcheck._v1_core.decoders import get_csp_factory
from leakcheck._v1_core.splitters import loro_splits


def make_synthetic_mi_subject(
    *,
    n_trials: int = 60,
    n_channels: int = 8,
    n_times: int = 250,
    sfreq: float = 250.0,
    n_runs: int = 3,
    snr: float = 1.8,
    seed: int = 42,
) -> dict[str, object]:
    """Generate synthetic 2-class Motor Imagery EEG epochs with spatial mu/beta asymmetry."""
    rng = np.random.default_rng(seed)
    t = np.arange(n_times, dtype=np.float64) / sfreq
    X = rng.normal(0.0, 1e-5, size=(n_trials, n_channels, n_times))
    y = np.array([0, 1] * (n_trials // 2) + ([0] if n_trials % 2 else []), dtype=np.int64)
    runs = np.repeat(np.arange(1, n_runs + 1, dtype=np.int64), n_trials // n_runs)
    if len(runs) < n_trials:
        runs = np.concatenate([runs, np.full(n_trials - len(runs), n_runs, dtype=np.int64)])
    sessions = np.ones(n_trials, dtype=np.int64)

    mu_wave = np.sin(2.0 * np.pi * 10.5 * t) + 0.5 * np.sin(2.0 * np.pi * 20.0 * t)
    for i in range(n_trials):
        phase = rng.uniform(0.0, 2.0 * np.pi)
        wave = np.sin(2.0 * np.pi * 10.5 * t + phase) * 1e-5 * snr
        if y[i] == 0:
            X[i, 0] += wave
        else:
            X[i, 1] += wave
        # Add shared nuisance oscillation across channels 2..n_channels-1
        if n_channels > 2:
            X[i, 2] += 0.2 * mu_wave * 1e-5

    return {
        "X": X,
        "y": y,
        "runs": runs,
        "sessions": sessions,
        "sfreq": sfreq,
        "times": t,
    }


def run_p1_positive_control(
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    *,
    n_csp: int = 4,
) -> dict[str, float]:
    """Compare clean D3 LORO vs leaky P1 (global CSP fitted on all data)."""
    folds = loro_splits(runs)[0]
    csp_factory = get_csp_factory("rank_safe")

    clean_correct = 0
    leaky_correct = 0
    total = 0

    # Leaky P1: fit CSP on pooled train+test data before CV
    csp_all = csp_factory(n_csp)
    Z_all = csp_all.fit_transform(X, y)

    for tr, te in folds:
        # Clean D3: fit CSP strictly on train fold
        csp_tr = csp_factory(n_csp)
        Z_tr = csp_tr.fit_transform(X[tr], y[tr])
        Z_te = csp_tr.transform(X[te])
        clf_clean = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
        clf_clean.fit(Z_tr, y[tr])
        clean_correct += int((clf_clean.predict(Z_te) == y[te]).sum())

        # Leaky P1 classifier on globally-fitted CSP features
        clf_leaky = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
        clf_leaky.fit(Z_all[tr], y[tr])
        leaky_correct += int((clf_leaky.predict(Z_all[te]) == y[te]).sum())

        total += int(len(te))

    clean_acc = float(clean_correct / total) if total else 0.0
    leaky_acc = float(leaky_correct / total) if total else 0.0
    return {
        "clean_acc": clean_acc,
        "leaky_acc": leaky_acc,
        "inflation_pp": (leaky_acc - clean_acc) * 100.0,
    }


__all__ = ["make_synthetic_mi_subject", "run_p1_positive_control"]
