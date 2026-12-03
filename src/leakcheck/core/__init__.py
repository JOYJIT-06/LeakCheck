"""Core configuration, numeric signal helpers, and evaluation metrics."""

from leakcheck._v1_core.config import ANNOT_TO_ID, EVENT_ID, RUN_TAG, RUNS_LEFT_RIGHT, Config
from leakcheck._v1_core.metrics import METRIC_KEYS, evaluate_repeats, metrics_from_predictions
from leakcheck._v1_core.signal_utils import (
    adaptive_reject_mask,
    band_timecourse,
    detect_bad_channels,
    parse_run_lengths,
    percent_change,
    ptp_reject_indices,
    trial_artifact_statistic,
    trial_run_ids,
)

__all__ = [
    "ANNOT_TO_ID",
    "Config",
    "EVENT_ID",
    "METRIC_KEYS",
    "RUNS_LEFT_RIGHT",
    "RUN_TAG",
    "adaptive_reject_mask",
    "band_timecourse",
    "detect_bad_channels",
    "evaluate_repeats",
    "metrics_from_predictions",
    "parse_run_lengths",
    "percent_change",
    "ptp_reject_indices",
    "trial_artifact_statistic",
    "trial_run_ids",
]
