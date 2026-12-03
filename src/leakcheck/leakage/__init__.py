"""Leakage detection engine: P1-P9 mechanisms and audit diagnostics."""

from emi.leakcheck import (
    DESIGN_FUNCS,
    PRESETS,
    REFERENCE,
    NotApplicable,
    audit_subject,
    inflation_by_subject,
    inflation_table,
    null_table,
    paired_delta_vs_null,
    resolve_designs,
    run_design,
    subject_empirical_p,
)

__all__ = [
    "DESIGN_FUNCS",
    "NotApplicable",
    "PRESETS",
    "REFERENCE",
    "audit_subject",
    "inflation_by_subject",
    "inflation_table",
    "null_table",
    "paired_delta_vs_null",
    "resolve_designs",
    "run_design",
    "subject_empirical_p",
]
