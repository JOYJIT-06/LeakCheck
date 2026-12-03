"""Self-contained HTML audit report builder for LeakCheck V2 experiments."""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path
from typing import Any

import pandas as pd

from .tables import export_summary_tables, summarize_per_subject_table


def _embed_png_b64(png_path: Path) -> str:
    data = base64.b64encode(png_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def build_html_report(exp_dir: str | Path, *, figure_paths: list[Path] | None = None) -> Path:
    """Generate a self-contained HTML audit report in `exp_dir/report.html`."""
    root = Path(exp_dir)
    metrics_path = root / "per_subject_metrics.csv"
    if not metrics_path.exists():
        raise FileNotFoundError(f"Missing per_subject_metrics.csv in {root}")

    df = pd.read_csv(metrics_path)
    summary_df = summarize_per_subject_table(df)
    export_summary_tables(df, root / "tables")

    manifest_path = root / "evidence_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    warnings_path = root / "warnings.json"
    warnings_data = json.loads(warnings_path.read_text(encoding="utf-8")) if warnings_path.exists() else {"warnings": []}

    exp_id = html.escape(str(manifest.get("experiment_id", root.name)))
    ds_id = html.escape(str(manifest.get("dataset_id", "unknown")))
    cfg_hash = html.escape(str(manifest.get("experiment_config_hash", "")))[:16]

    table_rows = []
    for _, r in summary_df.iterrows():
        table_rows.append(
            "<tr>"
            f"<td>{html.escape(str(r['dataset_id']))}</td>"
            f"<td>{html.escape(str(r['design']))}</td>"
            f"<td>{html.escape(str(r['decoder']))}</td>"
            f"<td>{int(r['n_subjects'])}</td>"
            f"<td>{r['mean_pct']:.2f} &plusmn; {r['sd_pct']:.2f}%</td>"
            f"<td>{r['median_pct']:.2f} ({r['iqr_pct']:.2f})%</td>"
            "</tr>"
        )

    fig_blocks = []
    for fp in figure_paths or []:
        p = Path(fp)
        if p.exists() and p.suffix.lower() == ".png":
            fig_blocks.append(
                f"<div class='figure'><h3>{html.escape(p.stem)}</h3>"
                f"<img src='{_embed_png_b64(p)}' alt='{html.escape(p.stem)}'/></div>"
            )

    warn_items = warnings_data.get("warnings", [])
    warn_html = (
        "<p class='ok'>Zero leakage warnings recorded.</p>"
        if not warn_items
        else "<ul>" + "".join(f"<li>{html.escape(str(w))}</li>" for w in warn_items) + "</ul>"
    )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>LeakCheck V2 Audit Report — {exp_id}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 2rem auto; max-width: 980px; color: #1f2937; line-height: 1.5; }}
  h1, h2 {{ color: #111827; border-bottom: 1px solid #e5e7eb; padding-bottom: 0.3rem; }}
  .meta {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 1rem; margin-bottom: 1.5rem; }}
  table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; font-size: 0.92rem; }}
  th, td {{ border-bottom: 1px solid #e5e7eb; padding: 0.5rem 0.75rem; text-align: left; }}
  th {{ background: #f1f5f9; font-weight: 600; }}
  .ok {{ color: #047857; font-weight: 600; }}
  .figure img {{ max-width: 100%; border: 1px solid #e5e7eb; border-radius: 4px; }}
</style>
</head>
<body>
  <h1>LeakCheck V2 Audit Report: {exp_id}</h1>
  <div class="meta">
    <strong>Dataset:</strong> {ds_id} &nbsp;|&nbsp;
    <strong>Config SHA-256:</strong> <code>{cfg_hash}...</code> &nbsp;|&nbsp;
    <strong>Total Rows:</strong> {len(df)}
  </div>
  <h2>1. Summary Results</h2>
  <table>
    <thead><tr><th>Dataset</th><th>Design</th><th>Decoder</th><th>N</th><th>Mean &plusmn; SD</th><th>Median (IQR)</th></tr></thead>
    <tbody>{"".join(table_rows)}</tbody>
  </table>
  <h2>2. Leakage &amp; Provenance Warnings</h2>
  {warn_html}
  <h2>3. Figures</h2>
  {"".join(fig_blocks) if fig_blocks else "<p>No figures attached.</p>"}
</body>
</html>
"""
    out_html = root / "report.html"
    out_html.write_text(doc, encoding="utf-8")
    return out_html
