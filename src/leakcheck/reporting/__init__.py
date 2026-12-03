"""Reporting and visualisation engine."""

from emi.plotting import (
    plot_erd_timecourses,
    plot_leakcheck_inflation,
    plot_leakcheck_null,
    plot_paired_accuracy,
)
from emi.tfr import compute_erd

__all__ = [
    "compute_erd",
    "plot_erd_timecourses",
    "plot_leakcheck_inflation",
    "plot_leakcheck_null",
    "plot_paired_accuracy",
]
