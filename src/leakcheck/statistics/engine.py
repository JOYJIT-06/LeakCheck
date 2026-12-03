"""Unified statistical engine: BCa, Pratt-Wilcoxon, TOST, paired permutation, and DL/HKSJ meta-analysis."""

from __future__ import annotations

from typing import Any

import numpy as np

from leakcheck._v1_core.leakstats import (
    bca_ci,
    cohens_dz,
    hodges_lehmann,
    holm,
    paired_summary,
    random_effects_meta,
    rank_biserial,
    ranking_reversal,
    ranking_reversal_bootstrap,
    required_subjects,
    tost_paired,
    wilcoxon_pratt,
)
from leakcheck._v1_core.summary import binomial_threshold, summarize_group


def paired_permutation_test(
    d: np.ndarray | list[float],
    *,
    n_perm: int = 10000,
    seed: int = 0,
) -> dict[str, float]:
    """Two-sided sign-flip paired permutation test on paired differences `d`."""
    arr = np.asarray(d, dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        raise ValueError("Input differences `d` must contain at least one finite value")
    obs = float(np.abs(arr.mean()))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n_perm, arr.size))
    null_means = np.abs((signs * arr[None, :]).mean(axis=1))
    p_val = float((np.sum(null_means >= obs - 1e-12) + 1.0) / (n_perm + 1.0))
    return {
        "n": int(arr.size),
        "mean_diff": float(arr.mean()),
        "median_diff": float(np.median(arr)),
        "iqr_diff": float(np.percentile(arr, 75) - np.percentile(arr, 25)),
        "p_perm": p_val,
    }


def pool_datasets_hksj(dataset_summaries: list[dict[str, Any]]) -> dict[str, Any]:
    """Pool per-dataset effect summaries using DerSimonian-Laird + HKSJ random-effects meta-analysis."""
    if len(dataset_summaries) < 2:
        raise ValueError("Cross-dataset meta-analysis requires at least 2 datasets")
    effects = [float(s["mean_pp"]) for s in dataset_summaries]
    variances = [float(s["se_pp"]) ** 2 for s in dataset_summaries]
    pooled = random_effects_meta(effects, variances, hksj=True)
    pooled["studies"] = [
        {
            "dataset_id": str(s["dataset_id"]),
            "mean_pp": float(s["mean_pp"]),
            "se_pp": float(s["se_pp"]),
        }
        for s in dataset_summaries
    ]
    return pooled


__all__ = [
    "bca_ci",
    "binomial_threshold",
    "cohens_dz",
    "hodges_lehmann",
    "holm",
    "paired_permutation_test",
    "paired_summary",
    "pool_datasets_hksj",
    "random_effects_meta",
    "rank_biserial",
    "ranking_reversal",
    "ranking_reversal_bootstrap",
    "required_subjects",
    "summarize_group",
    "tost_paired",
    "wilcoxon_pratt",
]
