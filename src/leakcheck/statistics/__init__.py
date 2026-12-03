"""Statistical engine: nonparametric inference, CIs, TOST, and meta-analysis."""

from emi.leakstats import (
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
from emi.summary import binomial_threshold, summarize_group

__all__ = [
    "bca_ci",
    "binomial_threshold",
    "cohens_dz",
    "hodges_lehmann",
    "holm",
    "paired_summary",
    "random_effects_meta",
    "rank_biserial",
    "ranking_reversal",
    "ranking_reversal_bootstrap",
    "required_subjects",
    "summarize_group",
    "tost_paired",
    "wilcoxon_pratt",
]
