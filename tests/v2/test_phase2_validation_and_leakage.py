"""Phase 2 (Gate G2) tests for D1-D7 validation, P1-P9 leakage, P2/P9 controls, and warnings."""

from __future__ import annotations

import mne
import numpy as np

from leakcheck.leakage import (
    LEAKAGE_REGISTRY,
    LeakageWarningEngine,
    run_p2_ica_comparison,
    run_p2b_qc_comparison,
    verify_kronecker_boundary_bleed,
)
from leakcheck.preprocessing import FitScope, PreprocessingConfig, PreprocessingProvenanceGraph
from leakcheck.validation import ValidationEngine, verify_split_disjointness


def _make_raw(seed: int, sfreq: float = 250.0, n_ch: int = 8, n_sec: float = 6.0) -> mne.io.BaseRaw:
    rng = np.random.default_rng(seed)
    t = np.arange(int(sfreq * n_sec)) / sfreq
    data = rng.normal(0.0, 5e-6, size=(n_ch, t.size))
    # Inject a synthetic frontal blink-like pulse in ch0 ("Fp1")
    data[0] += 5e-5 * np.sin(2.0 * np.pi * 1.5 * t)
    ch_names = ["Fp1", "Fp2", "C3", "Cz", "C4", "P3", "Pz", "P4"][:n_ch]
    info = mne.create_info(ch_names, sfreq=sfreq, ch_types="eeg")
    raw = mne.io.RawArray(data, info, verbose="ERROR")
    raw.set_montage(mne.channels.make_standard_montage("standard_1020"), on_missing="ignore")
    return raw


def test_validation_d1_to_d7_disjointness_proofs():
    n = 60
    y = np.array([0, 1] * (n // 2))
    runs = np.repeat([1, 2, 3], n // 3)
    sessions = np.repeat([1, 2], n // 2)
    subjects = np.repeat([1, 2, 3], n // 3)

    engine = ValidationEngine()
    for design_id in engine.SUPPORTED_DESIGNS:
        splits = engine.generate_splits(
            design_id,
            y=y,
            runs=runs,
            sessions=sessions,
            subjects=subjects,
            seed=42,
            n_splits=3,
            repeats=1,
            gap=2,
        )
        diag = engine.audit_splits(design_id, splits, n, runs=runs, sessions=sessions, subjects=subjects)
        assert diag.index_disjoint is True, f"{design_id} failed index disjointness"
        if design_id in {"D3", "D6", "D7"}:
            assert diag.group_disjoint is True, f"{design_id} failed group disjointness"


def test_p9_kronecker_boundary_bleed_and_harmless_negative_control():
    res = verify_kronecker_boundary_bleed(sfreq=250.0, n_sec_per_run=4.0, l_freq=8.0, h_freq=30.0, tol_uv=1e-12)
    assert res["passed_isolated_tolerance"] is True
    assert res["isolated_bleed_uv"] <= 1e-12
    assert res["bleed_detected_on_concat"] is True
    assert res["concat_bleed_uv"] > 1e-12

    warn_engine = LeakageWarningEngine()
    # Harmless isolated filtering emits zero warnings
    assert warn_engine.audit_boundary_bleed(res["isolated_bleed_uv"], tol_uv=res["tol_uv"]) == []
    # Contaminated cross-boundary filtering emits P9 warning
    bleed_warnings = warn_engine.audit_boundary_bleed(res["concat_bleed_uv"], tol_uv=res["tol_uv"])
    assert len(bleed_warnings) == 1
    assert bleed_warnings[0].code == "TEMPORAL_BOUNDARY_FILTER_BLEED"
    assert bleed_warnings[0].mechanism == "P9"


def test_p2_ica_and_qc_leakage_modes():
    tr_raws = [_make_raw(seed=10), _make_raw(seed=11)]
    te_raws = [_make_raw(seed=12)]
    cfg = PreprocessingConfig(use_ica=True, n_ica=5, bad_channel_z=10.0, bad_channel_corr_z=10.0, seed=42)
    p2a = run_p2_ica_comparison(tr_raws, te_raws, config=cfg)
    assert p2a["isolated_has_global_fit"] is False
    assert p2a["global_has_global_fit"] is True
    assert p2a["isolated_test_runs"] == 1

    # P2b adaptive QC threshold shifts when test set contains large artifact
    rng = np.random.default_rng(7)
    tr_ep = rng.normal(0.0, 20e-6, size=(20, 4, 100))
    te_ep = rng.normal(0.0, 200e-6, size=(20, 4, 100))
    p2b = run_p2b_qc_comparison(tr_ep, te_ep, reject_k=3.0, floor_uv=50.0, cap_uv=500.0)
    assert p2b["threshold_shift_uv"] > 0.0


def test_leakage_registry_and_warning_engine():
    assert list(LEAKAGE_REGISTRY.keys()) == [f"P{i}" for i in range(1, 10)]

    warn_engine = LeakageWarningEngine()
    # Clean provenance -> zero warnings
    clean_prov = PreprocessingProvenanceGraph()
    clean_prov.record("bandpass", FitScope.STATELESS)
    clean_prov.record("ica", FitScope.FOLD_ISOLATED)
    assert warn_engine.audit_provenance(clean_prov) == []

    # Global provenance -> HIGH severity warning
    leaky_prov = PreprocessingProvenanceGraph()
    leaky_prov.record("ica", FitScope.ENTIRE_DATASET)
    prov_warnings = warn_engine.audit_provenance(leaky_prov)
    assert len(prov_warnings) == 1
    assert prov_warnings[0].severity == "HIGH"
    assert prov_warnings[0].code == "GLOBAL_PREPROCESSING_FIT"

    # Overlapping split -> index & group overlap warnings
    groups = np.array([1, 1, 2, 2, 3, 3])
    bad_splits = [(np.array([0, 1, 2, 3]), np.array([3, 4, 5]))]
    bad_diag = verify_split_disjointness(bad_splits, 6, groups=groups, design_id="bad_split")
    split_warnings = warn_engine.audit_splits(bad_diag)
    codes = {w.code for w in split_warnings}
    assert codes == {"TRAIN_TEST_INDEX_OVERLAP", "GROUP_BOUNDARY_BLEED"}
