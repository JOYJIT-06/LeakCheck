"""Work Package B & F tests: P1-P9 matched controls, BenchmarkRunner leakage output, and multi-dataset comparison."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from leakcheck.benchmark import BenchmarkRunner
from leakcheck.cli import main as cli_main
from leakcheck.controls import make_synthetic_mi_subject
from leakcheck.datasets import SubjectData
from leakcheck.leakage import LEAKAGE_REGISTRY, NotApplicable, run_mechanism_pair
from leakcheck.reporting import compare_datasets
from leakcheck.reproducibility import reconstruct


def test_p1_to_p9_mechanism_pairs_and_invariants():
    assert LEAKAGE_REGISTRY["P4"].name == "Global Feature Selection"
    assert LEAKAGE_REGISTRY["P8"].name == "Global Channel Selection"

    subj = make_synthetic_mi_subject(n_trials=48, n_channels=8, n_times=150, sfreq=150.0, n_runs=3, snr=1.5, seed=7)
    X, y, runs = subj["X"], subj["y"], subj["runs"]

    for mech in ("P1", "P3", "P4", "P5", "P6", "P7", "P8"):
        res = run_mechanism_pair(mech, X, y, runs, seed=7)
        assert res["mechanism"] == mech
        assert 0.0 <= res["clean_acc"] <= 1.0
        assert 0.0 <= res["leaky_acc"] <= 1.0

    # Specific P6 parent-trial / interval overlap invariant
    p6 = run_mechanism_pair("P6", X, y, runs, seed=7)
    assert p6["clean_parent_overlaps"] == 0
    assert p6["leaky_parent_overlaps"] > 0

    # Specific P7 test-descendant lineage invariant
    p7 = run_mechanism_pair("P7", X, y, runs, seed=7)
    assert p7["clean_test_descendants_in_train"] == 0
    assert p7["leaky_test_descendants_in_train"] > 0

    # Specific P4 feature selection vs P8 channel selection separation
    p4 = run_mechanism_pair("P4", X, y, runs, seed=7)
    p8 = run_mechanism_pair("P8", X, y, runs, seed=7)
    assert "global_selected_features" in p4
    assert "global_selected_channels" in p8

    # P2 and P9 require continuous Raw objects
    for mech in ("P2", "P9"):
        with pytest.raises(NotApplicable):
            run_mechanism_pair(mech, X, y, runs)


def test_benchmark_runner_leakage_metrics_and_multi_dataset_comparison(tmp_path, capsys):
    exp_dirs = []
    for ds_id in ("yang2025", "openbmi"):
        cfg = {
            "experiment_id": f"EXP_{ds_id}",
            "tier": "core",
            "dataset": {"id": ds_id},
            "validation": {"designs": ["D3_loro", "D1s_size_matched"], "seed": 42, "n_repeats_d1s": 2},
            "decoders": {"classical": ["csp_lda", "ts_lr"]},
            "controls": {"leakage_mechanisms": ["P1", "P3", "P4", "P5", "P6", "P7", "P8"], "n_null": 20},
        }
        subjects = []
        for sid in (1, 2, 3):
            raw_s = make_synthetic_mi_subject(n_trials=30, n_channels=6, n_times=150, sfreq=150.0, n_runs=3, snr=1.8, seed=sid + len(ds_id))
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
                    dataset_id=ds_id,
                )
            )
        out = BenchmarkRunner(cfg, tmp_path / "runs").run(subjects, resume=False)
        exp_dir = Path(out["exp_dir"])
        assert (exp_dir / "leakage_metrics.csv").exists()
        leak_df = pd.read_csv(exp_dir / "leakage_metrics.csv")
        assert set(leak_df["mechanism"].unique()) == {"P1", "P3", "P4", "P5", "P6", "P7", "P8"}
        assert reconstruct(exp_dir)["valid"] is True
        exp_dirs.append(str(exp_dir))

    # Multi-dataset comparison via Python API & CLI
    comp_dir = tmp_path / "multi_comp"
    comp_res = compare_datasets(exp_dirs, comp_dir)
    assert comp_res["n_datasets"] == 2
    assert Path(comp_res["comparison_csv"]).exists()
    assert Path(comp_res["comparison_latex"]).exists()
    assert Path(comp_res["report_html"]).exists()
    assert (comp_dir / "combined_leakage_metrics.csv").exists()

    assert cli_main(["report", "compare", "--exp-dirs", *exp_dirs, "--out", str(tmp_path / "multi_cli")]) == 0
    cli_out = json.loads(capsys.readouterr().out)
    assert cli_out["n_datasets"] == 2
