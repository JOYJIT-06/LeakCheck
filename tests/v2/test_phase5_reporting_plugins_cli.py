"""Phase 5 (Gate G5) tests for publication plots, booktabs tables, HTML report, 8-category plugins, and CLI."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from leakcheck.cli import main as cli_main
from leakcheck.controls import make_synthetic_mi_subject
from leakcheck.datasets import SubjectData
from leakcheck.benchmark import BenchmarkRunner
from leakcheck.plugins import PLUGIN_CATEGORIES, PluginManager
from leakcheck.reporting import (
    build_html_report,
    export_summary_tables,
    plot_confusion_matrix,
    plot_forest,
    plot_learning_curves,
    plot_roc_pr_curves,
)
from leakcheck.statistics import pool_datasets_hksj


def test_publication_plots_tables_and_html_report(tmp_path):
    # 1. Forest plot from HKSJ meta-analysis
    meta = pool_datasets_hksj([
        {"dataset_id": "physionet", "mean_pp": 22.3, "se_pp": 2.1},
        {"dataset_id": "openbmi", "mean_pp": 6.25, "se_pp": 1.5},
        {"dataset_id": "yang2025", "mean_pp": 10.4, "se_pp": 1.8},
    ])
    forest_paths = plot_forest(meta, tmp_path / "figs" / "forest")
    assert all(p.exists() and p.stat().st_size > 1000 for p in forest_paths)

    # 2. ROC / PR curves & Confusion Matrix
    y_true = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    scores = {
        "csp_lda": np.array([0.1, 0.2, 0.3, 0.4, 0.7, 0.8, 0.85, 0.9]),
        "ts_lr": np.array([0.15, 0.25, 0.35, 0.45, 0.65, 0.75, 0.8, 0.95]),
    }
    roc_paths = plot_roc_pr_curves(y_true, scores, tmp_path / "figs" / "roc_pr")
    cm_paths = plot_confusion_matrix(y_true, np.array([0, 0, 0, 1, 1, 1, 1, 1]), tmp_path / "figs" / "cm")
    assert all(p.exists() and p.stat().st_size > 1000 for p in (*roc_paths, *cm_paths))

    # 3. DL learning curves
    history = [
        {"epoch": 1.0, "train_loss": 0.68, "val_loss": 0.65, "val_acc": 0.62},
        {"epoch": 2.0, "train_loss": 0.52, "val_loss": 0.55, "val_acc": 0.75},
    ]
    lc_paths = plot_learning_curves(history, tmp_path / "figs" / "dl_curves")
    assert all(p.exists() and p.stat().st_size > 1000 for p in lc_paths)

    # 4. Booktabs table + HTML report
    df = pd.DataFrame([
        {"dataset_id": "yang2025", "design": "D3_loro", "decoder": "csp_lda", "accuracy": 0.80},
        {"dataset_id": "yang2025", "design": "D3_loro", "decoder": "csp_lda", "accuracy": 0.84},
        {"dataset_id": "yang2025", "design": "D3_loro", "decoder": "ts_lr", "accuracy": 0.78},
        {"dataset_id": "yang2025", "design": "D3_loro", "decoder": "ts_lr", "accuracy": 0.80},
    ])
    exp_dir = tmp_path / "EXP_REPORT"
    exp_dir.mkdir()
    df.to_csv(exp_dir / "per_subject_metrics.csv", index=False)
    tables = export_summary_tables(df, exp_dir / "tables")
    tex_text = tables["latex"].read_text(encoding="utf-8")
    assert r"\toprule" in tex_text and r"\bottomrule" in tex_text and r"\textbf{" in tex_text

    html_path = build_html_report(exp_dir, figure_paths=[forest_paths[0], roc_paths[0]])
    html_text = html_path.read_text(encoding="utf-8")
    assert "data:image/png;base64," in html_text
    assert "LeakCheck V2 Audit Report" in html_text


def test_eight_category_plugin_sdk():
    pm = PluginManager()
    assert len(PLUGIN_CATEGORIES) == 8
    for cat in PLUGIN_CATEGORIES:
        pm.register(cat, f"custom_{cat}", object(), version="0.1.0")
        assert pm.get(cat, f"custom_{cat}").name == f"custom_{cat}"

    listed = pm.list_plugins()
    assert all(len(listed[cat]) == 1 for cat in PLUGIN_CATEGORIES)

    with pytest.raises(ValueError, match="Unknown plugin category"):
        pm.register("invalid_cat", "x", object())


def test_leakcheck_cli_integration(tmp_path, capsys):
    repo_root = Path(__file__).resolve().parents[2]
    assert cli_main(["datasets", "list"]) == 0
    out_ds = json.loads(capsys.readouterr().out)
    assert "yang2025" in out_ds["datasets"]

    assert cli_main(["datasets", "matrix", "--dataset", "physionet_eegmmidb"]) == 0
    capsys.readouterr()

    assert cli_main(["benchmark", "validate", "--config", str(repo_root / "configs" / "core_v2.yaml")]) == 0
    assert "VALID" in capsys.readouterr().out

    bad_cfg = tmp_path / "bad.yaml"
    bad_cfg.write_text("experiment_id: BAD\ndataset:\n  id: bouchard2013_ecog_mixed\nvalidation:\n  designs: [D3_loro]\ndecoders:\n  classical: [csp_lda]\n", encoding="utf-8")
    assert cli_main(["benchmark", "validate", "--config", str(bad_cfg)]) == 1
    capsys.readouterr()

    # Run synthetic benchmark then verify + build report via CLI
    cfg = {
        "experiment_id": "EXP_CLI",
        "tier": "core",
        "dataset": {"id": "yang2025"},
        "validation": {"designs": ["D3_loro"], "seed": 42},
        "decoders": {"classical": ["csp_lda"]},
    }
    subjects = []
    for sid in (1, 2):
        raw_s = make_synthetic_mi_subject(n_trials=24, n_channels=6, n_times=150, sfreq=150.0, n_runs=3, snr=2.0, seed=sid)
        subjects.append(
            SubjectData(
                subject_id=sid,
                X=raw_s["X"],
                y=raw_s["y"],
                runs=raw_s["runs"],
                sessions=raw_s["sessions"],
                sfreq=float(raw_s["sfreq"]),
                ch_names=("C3", "C4", "Cz", "Pz", "F3", "F4"),
                times=raw_s["times"],
                dataset_id="yang2025",
            )
        )
    res = BenchmarkRunner(cfg, tmp_path / "out").run(subjects)
    exp_dir = res["exp_dir"]

    assert cli_main(["verify", "--exp-dir", exp_dir]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True

    assert cli_main(["report", "build", "--exp-dir", exp_dir]) == 0
    assert (Path(exp_dir) / "report.html").exists()

    assert cli_main(["plugins", "list"]) == 0
    capsys.readouterr()
