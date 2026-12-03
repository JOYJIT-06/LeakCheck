"""Null control engine: within-run label permutation, circular shift, and shift distance checks."""

from __future__ import annotations

from typing import Callable

import numpy as np

from leakcheck._v1_core.nulls import (
    circular_shift_within_runs,
    empirical_p,
    label_agreement,
    permute_within_runs,
)


def circular_shift_with_min_distance(
    y: np.ndarray,
    runs: np.ndarray,
    rng: np.random.Generator,
    min_shift: int = 1,
) -> tuple[np.ndarray, dict[str, int]]:
    """Circularly shift labels within each run by at least `min_shift` trials."""
    if min_shift < 1:
        raise ValueError(f"min_shift must be >= 1, got {min_shift}")
    y_arr = np.asarray(y)
    r_arr = np.asarray(runs)
    out = y_arr.copy()
    shifts: dict[str, int] = {}
    for r in np.unique(r_arr):
        idx = np.flatnonzero(r_arr == r)
        n_r = len(idx)
        if n_r <= min_shift:
            raise ValueError(f"Run {r} has {n_r} trials, cannot enforce min_shift={min_shift}")
        max_shift = n_r - min_shift if n_r > 2 * min_shift else n_r - 1
        k = int(rng.integers(min_shift, max_shift + 1))
        out[idx] = np.roll(y_arr[idx], k)
        shifts[str(r)] = k
    return out, shifts


def evaluate_null_distribution(
    X: np.ndarray,
    y: np.ndarray,
    runs: np.ndarray,
    splits: list[tuple[np.ndarray, np.ndarray]],
    decoder_factory: Callable[[], object],
    *,
    n_null: int = 20,
    mode: str = "perm",
    min_shift: int = 1,
    seed: int = 42,
) -> dict[str, object]:
    """Run full-pipeline null control iterations across CV splits."""
    if mode not in {"perm", "shift"}:
        raise ValueError(f"Null mode must be 'perm' or 'shift', got {mode!r}")
    rng = np.random.default_rng(seed)

    def _score(y_target: np.ndarray) -> float:
        correct = 0
        total = 0
        for tr, te in splits:
            clf = decoder_factory()
            clf.fit(X[tr], y_target[tr])
            preds = clf.predict(X[te])
            correct += int((preds == y_target[te]).sum())
            total += int(len(te))
        return float(correct / total) if total else 0.0

    observed = _score(y)
    null_scores: list[float] = []
    for _ in range(n_null):
        if mode == "perm":
            y_null = permute_within_runs(y, runs, rng)
        else:
            y_null, _ = circular_shift_with_min_distance(y, runs, rng, min_shift=min_shift)
        null_scores.append(_score(y_null))

    null_arr = np.asarray(null_scores, dtype=float)
    return {
        "mode": mode,
        "observed_acc": observed,
        "null_mean": float(null_arr.mean()),
        "null_std": float(null_arr.std(ddof=1)) if n_null > 1 else 0.0,
        "null_scores": null_arr,
        "empirical_p": float(empirical_p(observed, null_arr)),
    }


__all__ = [
    "circular_shift_with_min_distance",
    "circular_shift_within_runs",
    "empirical_p",
    "evaluate_null_distribution",
    "label_agreement",
    "permute_within_runs",
]
