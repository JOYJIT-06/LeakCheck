"""Validation engine: partitioning designs D1-D7 and split integrity checks."""

from emi.splitters import (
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

__all__ = [
    "GappedChronologicalSplit",
    "SizeMatchedRandomSplit",
    "chrono_holdout",
    "forward_chain",
    "kfold_repeats",
    "loro_splits",
    "session_splits",
    "size_matched_random_repeats",
    "validate_splits",
]
