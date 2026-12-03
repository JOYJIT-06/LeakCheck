"""Publication-grade dataset-agnostic summary tables (CSV, Markdown, LaTeX booktabs)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


def summarize_per_subject_table(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate per-subject metrics into mean, SD, median, and IQR by (dataset_id, design, decoder)."""
    required = {"dataset_id", "design", "decoder", "accuracy"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in per_subject_metrics: {sorted(missing)}")

    rows: list[dict[str, Any]] = []
    for (ds, des, dec), grp in df.groupby(["dataset_id", "design", "decoder"], sort=True):
        vals = grp["accuracy"].to_numpy(dtype=float) * 100.0
        rows.append({
            "dataset_id": str(ds),
            "design": str(des),
            "decoder": str(dec),
            "n_subjects": int(len(vals)),
            "mean_pct": float(vals.mean()),
            "sd_pct": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
            "median_pct": float(pd.Series(vals).median()),
            "iqr_pct": float(pd.Series(vals).quantile(0.75) - pd.Series(vals).quantile(0.25)),
        })
    return pd.DataFrame(rows)


def to_latex_booktabs(
    summary_df: pd.DataFrame,
    *,
    caption: str = "LeakCheck V2 cross-validation and leakage comparison.",
    label: str = "tab:leakcheck_v2_results",
    bold_best: bool = True,
) -> str:
    """Render a summary DataFrame as a publication-ready LaTeX booktabs table."""
    if summary_df.empty:
        raise ValueError("Cannot render LaTeX table from empty DataFrame")

    best_mean = float(summary_df["mean_pct"].max()) if bold_best else float("inf")
    lines = [
        r"\begin{table}[htbp]",
        r"\centering",
        f"\\caption{{{caption}}}",
        f"\\label{{{label}}}",
        r"\begin{tabular}{lllrrr}",
        r"\toprule",
        r"Dataset & Design & Decoder & $N$ & Mean $\pm$ SD (\%) & Median (IQR) (\%) \\",
        r"\midrule",
    ]
    for _, r in summary_df.iterrows():
        mean_str = f"{r['mean_pct']:.2f} $\\pm$ {r['sd_pct']:.2f}"
        if bold_best and abs(float(r["mean_pct"]) - best_mean) < 1e-9:
            mean_str = f"\\textbf{{{mean_str}}}"
        med_str = f"{r['median_pct']:.2f} ({r['iqr_pct']:.2f})"
        ds = str(r["dataset_id"]).replace("_", r"\_")
        des = str(r["design"]).replace("_", r"\_")
        dec = str(r["decoder"]).replace("_", r"\_")
        lines.append(f"{ds} & {des} & {dec} & {int(r['n_subjects'])} & {mean_str} & {med_str} \\\\")

    lines.extend([
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
    ])
    return "\n".join(lines)


def export_summary_tables(df: pd.DataFrame, out_dir: str | Path) -> dict[str, Path]:
    """Write CSV, Markdown, and LaTeX booktabs summary tables to `out_dir`."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    summary_df = summarize_per_subject_table(df)

    csv_path = out / "table_summary.csv"
    md_path = out / "table_summary.md"
    tex_path = out / "table_summary.tex"

    summary_df.to_csv(csv_path, index=False)
    md_lines = [
        "| Dataset | Design | Decoder | N | Mean ± SD (%) | Median (IQR) (%) |",
        "|---|---|---|---:|---:|---:|",
    ]
    for _, r in summary_df.iterrows():
        md_lines.append(
            f"| `{r['dataset_id']}` | `{r['design']}` | `{r['decoder']}` | {int(r['n_subjects'])} | "
            f"{r['mean_pct']:.2f} ± {r['sd_pct']:.2f} | {r['median_pct']:.2f} ({r['iqr_pct']:.2f}) |"
        )
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    tex_path.write_text(to_latex_booktabs(summary_df), encoding="utf-8")
    return {"csv": csv_path, "markdown": md_path, "latex": tex_path}
