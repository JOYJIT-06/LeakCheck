"""Benchmark execution engine, diagnostics, and configuration validation."""

from emi.diagnostics import (
    label_sequence_stats,
    lag1_label_autocorr,
    numerical_rank_svd,
    run_decodability,
    runs_test_p,
    trial_dependence,
)
from emi.pipeline import cfg_no_perm, evaluate_loro_fold_isolated, run_subject

__all__ = [
    "cfg_no_perm",
    "evaluate_loro_fold_isolated",
    "label_sequence_stats",
    "lag1_label_autocorr",
    "numerical_rank_svd",
    "run_decodability",
    "run_subject",
    "runs_test_p",
    "trial_dependence",
]
