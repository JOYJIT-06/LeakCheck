"""Phase 4 (Gate G4) tests for HKSJ meta-analysis, pre-flight validator, EXP_SYNTH, and EvidenceLedger."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from leakcheck.benchmark import (
    BenchmarkRunner,
    ConfigValidationError,
    load_benchmark_config,
    validate_benchmark_config,
)
from leakcheck.controls import make_synthetic_mi_subject
from leakcheck.datasets import SubjectData
from leakcheck.reproducibility import reconstruct
from leakcheck.statistics import paired_permutation_test, pool_datasets_hksj


def test_hksj_meta_analysis_and_paired_permutation():
    studies = [
        {"dataset_id": "physionet", "mean_pp": 22.3, "se_pp": 2.1},
        {"dataset_id": "openbmi", "mean_pp": 6.25, "se_pp": 1.5},
        {"dataset_id": "yang2025", "mean_pp": 10.4, "se_pp": 1.8},
    ]
    res = pool_datasets_hksj(studies)
    assert res["k"] == 3
    assert res["ci_low_hksj"] <= res["pooled"] <= res["ci_high_hksj"]
    assert (res["ci_high_hksj"] - res["ci_low_hksj"]) >= (res["ci_high"] - res["ci_low"]) - 1e-12
    assert res["I2"] >= 0.0 and res["tau2"] >= 0.0

    pos = paired_permutation_test([8.0, 10.0, 12.0, 9.5, 11.0, 7.5], n_perm=2000, seed=42)
    assert pos["p_perm"] < 0.05
    zero = paired_permutation_test([-1.0, 1.0, -0.5, 0.5, -0.2, 0.2], n_perm=2000, seed=42)
    assert zero["p_perm"] > 0.2


def test_preflight_benchmark_validator_rejections():
    repo_root = Path(__file__).resolve().parents[2]
    core_cfg = load_benchmark_config(repo_root / "configs" / "core_v2.yaml")
    assert validate_benchmark_config(core_cfg)["experiment_id"] == "EXP001_CORE_CLASSICAL"

    # Reject D6 on single-session PhysioNet
    bad_d6 = {
        "experiment_id": "BAD_D6",
        "tier": "core",
        "dataset": {"id": "physionet_eegmmidb"},
        "validation": {"designs": ["D6_loso_session"]},
        "decoders": {"classical": ["csp_lda"]},
    }
    with pytest.raises(ConfigValidationError, match="Single-session"):
        validate_benchmark_config(bad_d6)

    # Reject quarantined dataset
    bad_q = {
        "experiment_id": "BAD_Q",
        "tier": "core",
        "dataset": {"id": "bouchard2013_ecog_mixed"},
        "validation": {"designs": ["D3_loro"]},
        "decoders": {"classical": ["csp_lda"]},
    }
    with pytest.raises(ConfigValidationError, match="QUARANTINED"):
        validate_benchmark_config(bad_q)

    # Reject P1 when only ts_lr is configured
    bad_p1 = {
        "experiment_id": "BAD_P1",
        "tier": "core",
        "dataset": {"id": "yang2025"},
        "validation": {"designs": ["D3_loro"]},
        "decoders": {"classical": ["ts_lr"]},
        "controls": {"leakage_mechanisms": ["P1"]},
    }
    with pytest.raises(ConfigValidationError, match="spatial-filter"):
        validate_benchmark_config(bad_p1)

    # Reject n_null < 20 when per_subject_alpha_test is enabled
    bad_null = {
        "experiment_id": "BAD_NULL",
        "tier": "core",
        "dataset": {"id": "yang2025"},
        "validation": {"designs": ["D3_loro"]},
        "decoders": {"classical": ["csp_lda"]},
        "controls": {"n_null": 10, "per_subject_alpha_test": True},
        "statistics": {"alpha": 0.05},
    }
    with pytest.raises(ConfigValidationError, match="n_null >= 20"):
        validate_benchmark_config(bad_null)

    # Reject DL decoders under tier='core'
    bad_tier = {
        "experiment_id": "BAD_TIER",
        "tier": "core",
        "dataset": {"id": "yang2025"},
        "validation": {"designs": ["D3_loro"]},
        "decoders": {"classical": ["csp_lda"], "deep_learning": ["eegnet"]},
    }
    with pytest.raises(ConfigValidationError, match="tier='core'"):
        validate_benchmark_config(bad_tier)


def test_exp_synth_benchmark_runner_and_reconstruct(tmp_path):
    cfg = {
        "experiment_id": "EXP_SYNTH",
        "tier": "core",
        "dataset": {"id": "yang2025"},
        "validation": {"designs": ["D3_loro", "D1s_size_matched"], "seed": 42, "n_repeats_d1s": 2},
        "decoders": {"classical": ["csp_lda", "ts_lr"]},
        "controls": {"leakage_mechanisms": ["P1"], "n_null": 20, "per_subject_alpha_test": True},
        "statistics": {"tost_margin_pp": 2.0, "alpha": 0.05},
    }
    subjects = []
    for sid in (1, 2, 3):
        raw_s = make_synthetic_mi_subject(n_trials=36, n_channels=6, n_times=150, sfreq=150.0, n_runs=3, snr=2.0, seed=sid)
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

    runner = BenchmarkRunner(cfg, tmp_path / "results")
    out = runner.run(subjects, resume=False)
    exp_dir = Path(out["exp_dir"])
    assert out["n_rows"] == 3 * 2 * 2  # 3 subjects * 2 designs * 2 decoders

    expected_files = [
        "config.json",
        "config.yaml",
        "split_manifest.json",
        "per_subject_metrics.csv",
        "inflation_summary.csv",
        "statistical_summary.json",
        "warnings.json",
        "evidence_manifest.json",
    ]
    for fname in expected_files:
        assert (exp_dir / fname).exists(), f"Missing {fname}"

    rec = reconstruct(exp_dir)
    assert rec["valid"] is True
    assert rec["mismatches"] == []

    # Resume uses checkpoints cleanly
    out_resumed = runner.run(subjects, resume=True)
    assert out_resumed["n_rows"] == out["n_rows"]

    # Tampering detection
    metrics_file = exp_dir / "per_subject_metrics.csv"
    metrics_file.write_text(metrics_file.read_text(encoding="utf-8") + "\n# tampered\n", encoding="utf-8")
    rec_tampered = reconstruct(exp_dir)
    assert rec_tampered["valid"] is False
    assert rec_tampered["mismatches"][0]["reason"] == "sha256_mismatch"
