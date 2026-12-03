"""LeakCheck V2 publication-grade reporting, tables, plots, and HTML report."""

from .comparison import compare_datasets
from .html_report import build_html_report
from .plots import (
    OKABE_ITO,
    apply_publication_style,
    plot_confusion_matrix,
    plot_forest,
    plot_learning_curves,
    plot_roc_pr_curves,
)
from .tables import export_summary_tables, summarize_per_subject_table, to_latex_booktabs

__all__ = [
    "OKABE_ITO",
    "apply_publication_style",
    "build_html_report",
    "compare_datasets",
    "export_summary_tables",
    "plot_confusion_matrix",
    "plot_forest",
    "plot_learning_curves",
    "plot_roc_pr_curves",
    "summarize_per_subject_table",
    "to_latex_booktabs",
]
