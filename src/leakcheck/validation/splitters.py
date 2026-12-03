"""Validation splitters (D1-D7), disjointness proofs, and overlap diagnostics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from leakcheck._v1_core.splitters import (
    GappedChronologicalSplit,
    SizeMatchedRandomSplit,
    chrono_holdout,
    forward_chain,
    kfold_repeats,
    loro_splits,
    session_splits,
    size_matched_random_repeats,
    validate_splits,
)
from leakcheck.datasets.compatibility import normalize_design_id


def loso_subject_splits(subjects: np.ndarray | list[int] | list[str]) -> list[tuple[np.ndarray, np.ndarray]]:
    """Leave-One-Subject-Out (D7) cross-subject splits.

    Each fold holds out all trials from one unique subject and trains on all remaining subjects.
    """
    subj_arr = np.asarray(subjects)
    if subj_arr.ndim != 1 or subj_arr.size == 0:
        raise ValueError("subjects must be a non-empty 1D array")
    unique_subjects = np.unique(subj_arr)
    if unique_subjects.size < 2:
        raise ValueError("D7 Leave-One-Subject-Out requires at least 2 distinct subjects")
    splits: list[tuple[np.ndarray, np.ndarray]] = []
    for s in unique_subjects:
        te = np.flatnonzero(subj_arr == s)
        tr = np.flatnonzero(subj_arr != s)
        splits.append((tr, te))
    return splits


@dataclass(frozen=True)
class SplitDiagnostics:
    """Overlap and disjointness audit summary for a set of CV folds."""

    design_id: str
    n_folds: int
    n_samples: int
    index_disjoint: bool
    group_disjoint: bool | None
    group_overlap_folds: list[int]
    fold_sizes: list[tuple[int, int]]


def verify_split_disjointness(
    splits: list[tuple[np.ndarray, np.ndarray]],
    n_samples: int,
    groups: np.ndarray | None = None,
    *,
    design_id: str = "custom",
) -> SplitDiagnostics:
    """Mathematically verify train/test index disjointness and optional group disjointness."""
    if not splits:
        raise ValueError("splits must be non-empty")
    index_disjoint = True
    group_overlap_folds: list[int] = []
    fold_sizes: list[tuple[int, int]] = []

    for fold_idx, (tr, te) in enumerate(splits):
        tr_arr = np.asarray(tr, dtype=np.int64)
        te_arr = np.asarray(te, dtype=np.int64)
        if tr_arr.size == 0 or te_arr.size == 0:
            raise ValueError(f"Fold {fold_idx} has empty train or test split")
        if tr_arr.min() < 0 or te_arr.min() < 0 or tr_arr.max() >= n_samples or te_arr.max() >= n_samples:
            raise IndexError(f"Fold {fold_idx} contains out-of-range indices for n_samples={n_samples}")
        if np.intersect1d(tr_arr, te_arr).size > 0:
            index_disjoint = False
        if groups is not None:
            tr_groups = set(np.asarray(groups)[tr_arr].tolist())
            te_groups = set(np.asarray(groups)[te_arr].tolist())
            if tr_groups & te_groups:
                group_overlap_folds.append(fold_idx)
        fold_sizes.append((int(tr_arr.size), int(te_arr.size)))

    group_disjoint = (len(group_overlap_folds) == 0) if groups is not None else None
    return SplitDiagnostics(
        design_id=design_id,
        n_folds=len(splits),
        n_samples=n_samples,
        index_disjoint=index_disjoint,
        group_disjoint=group_disjoint,
        group_overlap_folds=group_overlap_folds,
        fold_sizes=fold_sizes,
    )


def _flatten_splits(splits: Any) -> list[tuple[np.ndarray, np.ndarray]]:
    """Normalize [(tr, te), ...] and nested repeat lists [[(tr, te), ...], ...] into flat folds."""
    items = list(splits)
    if items and isinstance(items[0], list):
        return [fold for rep in items for fold in rep]
    return items


class ValidationEngine:
    """Unified dispatcher for LeakCheck V2 validation designs D1-D7."""

    SUPPORTED_DESIGNS = ("D1", "D2", "D1m", "D1s", "D3", "D4", "D4b", "D5", "D6", "D7")

    def generate_splits(
        self,
        design_id: str,
        *,
        y: np.ndarray,
        runs: np.ndarray | None = None,
        sessions: np.ndarray | None = None,
        subjects: np.ndarray | None = None,
        order: np.ndarray | None = None,
        seed: int = 42,
        n_splits: int = 3,
        repeats: int = 1,
        gap: int = 0,
        test_frac: float = 1.0 / 3.0,
    ) -> list[tuple[np.ndarray, np.ndarray]]:
        canon = normalize_design_id(design_id)
        n = len(y)
        if canon == "D1":
            return _flatten_splits(kfold_repeats(y, k=n_splits, stratified=False, repeats=repeats, seed=seed))
        if canon == "D2":
            return _flatten_splits(kfold_repeats(y, k=n_splits, stratified=True, repeats=repeats, seed=seed))
        if canon == "D1m":
            if runs is None:
                raise ValueError("D1m requires runs")
            k = int(np.unique(runs).size)
            return _flatten_splits(kfold_repeats(y, k=k, stratified=True, repeats=repeats, seed=seed))
        if canon == "D1s":
            if runs is None:
                raise ValueError("D1s requires runs")
            return _flatten_splits(size_matched_random_repeats(y, runs, repeats=repeats, seed=seed))
        if canon == "D3":
            if runs is None:
                raise ValueError("D3 Leave-One-Run-Out requires runs")
            return _flatten_splits(loro_splits(runs))
        if canon == "D4":
            return _flatten_splits(chrono_holdout(n, test_frac=test_frac, gap=0, order=order))
        if canon == "D4b":
            return _flatten_splits(forward_chain(n, n_splits=n_splits, gap=0, order=order))
        if canon == "D5":
            eff_gap = gap if gap > 0 else 1
            return _flatten_splits(chrono_holdout(n, test_frac=test_frac, gap=eff_gap, order=order))
        if canon == "D6":
            if sessions is None:
                raise ValueError("D6 Leave-One-Session-Out requires sessions")
            return _flatten_splits(session_splits(sessions))
        if canon == "D7":
            if subjects is None:
                raise ValueError("D7 Leave-One-Subject-Out requires subjects")
            return _flatten_splits(loso_subject_splits(subjects))
        raise ValueError(f"Unsupported validation design '{design_id}'. Supported: {self.SUPPORTED_DESIGNS}")

    def audit_splits(
        self,
        design_id: str,
        splits: list[tuple[np.ndarray, np.ndarray]],
        n_samples: int,
        *,
        runs: np.ndarray | None = None,
        sessions: np.ndarray | None = None,
        subjects: np.ndarray | None = None,
    ) -> SplitDiagnostics:
        canon = normalize_design_id(design_id)
        groups = None
        if canon == "D3":
            groups = runs
        elif canon == "D6":
            groups = sessions
        elif canon == "D7":
            groups = subjects
        return verify_split_disjointness(splits, n_samples, groups=groups, design_id=canon)


__all__ = [
    "GappedChronologicalSplit",
    "SizeMatchedRandomSplit",
    "SplitDiagnostics",
    "ValidationEngine",
    "chrono_holdout",
    "forward_chain",
    "kfold_repeats",
    "loro_splits",
    "loso_subject_splits",
    "session_splits",
    "size_matched_random_repeats",
    "validate_splits",
    "verify_split_disjointness",
]
