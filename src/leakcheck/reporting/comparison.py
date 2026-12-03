"""Multi-dataset comparison engine aggregating multiple EXP* directories with HKSJ meta-analysis."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from leakcheck.statistics.engine import pool_datasets_hksj

from .plots import plot_forest
from .tables import export_summary_tables, summarize_per_subject_table


def compare_datasets(
    exp_dirs: Sequence[str | Path],
    out_dir: str | Path,
    *,
    ref_design: str = "D3_loro",
) -> dict[str, Any]:
    """Aggregate multiple per-dataset EXP* folders into unified tables, HKSJ meta-analysis, and HTML report."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    metric_frames: list[pd.DataFrame] = []
    leak_frames: list[pd.DataFrame] = []
    for d in exp_dirs:
        p = Path(d)
        m_path = p / "per_subject_metrics.csv"
        if m_path.exists():
            metric_frames.append(pd.read_csv(m_path))
        l_path = p / "leakage_metrics.csv"
        if l_path.exists():
            leak_frames.append(pd.read_csv(l_path))

    if not metric_frames:
        raise FileNotFoundError("No per_subject_metrics.csv files found in provided exp_dirs")

    combined = pd.concat(metric_frames, ignore_index=True)
    combined.to_csv(out / "combined_per_subject_metrics.csv", index=False)

    summary_df = summarize_per_subject_table(combined)
    tables = export_summary_tables(combined, out)
    # Rename table_summary.* -> multi_dataset_comparison.* for clarity
    comp_csv = out / "multi_dataset_comparison.csv"
    comp_md = out / "multi_dataset_comparison.md"
    comp_tex = out / "multi_dataset_comparison.tex"
    comp_csv.write_text(tables["csv"].read_text(encoding="utf-8"), encoding="utf-8")
    comp_md.write_text(tables["markdown"].read_text(encoding="utf-8"), encoding="utf-8")
    comp_tex.write_text(tables["latex"].read_text(encoding="utf-8"), encoding="utf-8")

    # Cross-dataset HKSJ meta-analysis for each (design != ref_design, decoder)
    meta_results: list[dict[str, Any]] = []
    forest_paths: list[Path] = []
    designs = sorted(combined["design"].unique())
    decoders = sorted(combined["decoder"].unique())
    base_design = ref_design if ref_design in designs else designs[0]

    for dec in decoders:
        sub_dec = combined[combined["decoder"] == dec]
        for des in designs:
            if des == base_design:
                continue
            studies = []
            for ds_id in sorted(sub_dec["dataset_id"].unique()):
                ds_df = sub_dec[sub_dec["dataset_id"] == ds_id]
                a = ds_df[ds_df["design"] == des].sort_values("subject_id")
                b = ds_df[ds_df["design"] == base_design].sort_values("subject_id")
                merged = pd.merge(a[["subject_id", "accuracy"]], b[["subject_id", "accuracy"]], on="subject_id", suffixes=("_comp", "_ref"))
                if len(merged) >= 2:
                    diff_pp = (merged["accuracy_comp"].to_numpy() - merged["accuracy_ref"].to_numpy()) * 100.0
                    se_pp = float(diff_pp.std(ddof=1) / np.sqrt(len(diff_pp)))
                    if se_pp > 0.0:
                        studies.append({"dataset_id": str(ds_id), "mean_pp": float(diff_pp.mean()), "se_pp": se_pp})
            if len(studies) >= 2:
                meta = pool_datasets_hksj(studies)
                meta["design"] = des
                meta["reference"] = base_design
                meta["decoder"] = dec
                meta_results.append(meta)
                saved = plot_forest(
                    meta,
                    out / f"forest_{des}_vs_{base_design}_{dec}",
                    title=f"{des} vs {base_design} ({dec}) — Cross-Dataset HKSJ",
                )
                forest_paths.extend(saved)

    if leak_frames:
        pd.concat(leak_frames, ignore_index=True).to_csv(out / "combined_leakage_metrics.csv", index=False)

    meta_path = out / "multi_dataset_meta_analysis.json"
    meta_path.write_text(json.dumps(meta_results, indent=2, default=str), encoding="utf-8")

    # Build multi_dataset_report.html
    rows_html = []
    for _, r in summary_df.iterrows():
        rows_html.append(
            f"<tr><td>{html.escape(str(r['dataset_id']))}</td>"
            f"<td>{html.escape(str(r['design']))}</td>"
            f"<td>{html.escape(str(r['decoder']))}</td>"
            f"<td>{int(r['n_subjects'])}</td>"
            f"<td>{r['mean_pct']:.2f} &plusmn; {r['sd_pct']:.2f}%</td></tr>"
        )
    meta_html = "".join(
        f"<li><strong>{html.escape(m['decoder'])} ({html.escape(m['design'])} vs {html.escape(m['reference'])})</strong>: "
        f"Pooled = {m['pooled']:+.2f} pp, HKSJ 95% CI [{m['ci_low_hksj']:+.2f}, {m['ci_high_hksj']:+.2f}], "
        f"I² = {m['I2']*100:.1f}% (k={m['k']})</li>"
        for m in meta_results
    )
    html_out = out / "multi_dataset_report.html"
    html_out.write_text(
        f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>
<title>LeakCheck V2 Multi-Dataset Comparison</title>
<style>body{{font-family:sans-serif;max-width:960px;margin:2rem auto;line-height:1.5;}}
table{{border-collapse:collapse;width:100%;}}th,td{{border-bottom:1px solid #ddd;padding:6px 10px;text-align:left;}}</style>
</head><body>
<h1>LeakCheck V2 — Cross-Dataset Comparison</h1>
<h2>1. Summary Across Datasets</h2>
<table><thead><tr><th>Dataset</th><th>Design</th><th>Decoder</th><th>N</th><th>Mean &plusmn; SD</th></tr></thead>
<tbody>{"".join(rows_html)}</tbody></table>
<h2>2. HKSJ Random-Effects Meta-Analysis</h2>
<ul>{meta_html or "<li>Insufficient multi-dataset paired comparisons yet.</li>"}</ul>
</body></html>""",
        encoding="utf-8",
    )

    return {
        "out_dir": str(out),
        "n_datasets": int(combined["dataset_id"].nunique()),
        "n_meta_analyses": len(meta_results),
        "comparison_csv": str(comp_csv),
        "comparison_latex": str(comp_tex),
        "meta_json": str(meta_path),
        "report_html": str(html_out),
        "forest_plots": [str(p) for p in forest_paths],
    }
