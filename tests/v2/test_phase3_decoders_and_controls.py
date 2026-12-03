"""Phase 3 (Gate G3) tests for 7/7 classical decoders, OAS+AIRM, controls, and optional [dl]."""

from __future__ import annotations

import builtins
import numpy as np
import pytest

from leakcheck.controls import (
    circular_shift_with_min_distance,
    evaluate_null_distribution,
    make_synthetic_mi_subject,
    run_p1_positive_control,
)
from leakcheck.decoders import (
    CLASSICAL_DECODERS,
    AIRMTangentSpaceTransformer,
    OASCovarianceTransformer,
    build_classical_decoder,
)
from leakcheck.decoders.deep_learning import (
    DL_DECODERS,
    TorchEEGClassifier,
    is_torch_available,
    require_torch,
)
from leakcheck.validation import ValidationEngine


def test_all_seven_classical_decoders_separability():
    subj = make_synthetic_mi_subject(n_trials=72, n_channels=8, n_times=250, sfreq=250.0, n_runs=3, snr=2.5, seed=42)
    X, y, runs = subj["X"], subj["y"], subj["runs"]
    splits = ValidationEngine().generate_splits("D3_loro", y=y, runs=runs)

    assert len(CLASSICAL_DECODERS) == 7
    for name in CLASSICAL_DECODERS:
        correct = 0
        total = 0
        for tr, te in splits:
            clf = build_classical_decoder(name, sfreq=250.0, n_csp=4, seed=42)
            clf.fit(X[tr], y[tr])
            preds = clf.predict(X[te])
            probs = clf.predict_proba(X[te])
            assert probs.shape == (len(te), 2)
            assert np.allclose(probs.sum(axis=1), 1.0, atol=1e-5)
            correct += int((preds == y[te]).sum())
            total += int(len(te))
        acc = correct / total
        assert acc >= 0.75, f"Decoder {name} achieved only {acc:.3f} on planted synthetic MI"


def test_oas_airm_riemannian_spd_properties():
    subj = make_synthetic_mi_subject(n_trials=24, n_channels=6, n_times=200, sfreq=250.0, n_runs=2, snr=2.0, seed=7)
    covs = OASCovarianceTransformer().fit_transform(subj["X"])
    assert covs.shape == (24, 6, 6)
    for c in covs:
        assert np.allclose(c, c.T, atol=1e-10)
        assert np.all(np.linalg.eigvalsh(c) > 0.0)

    ts = AIRMTangentSpaceTransformer().fit(covs[:16])
    assert np.allclose(ts.ref_, ts.ref_.T, atol=1e-10)
    assert np.all(np.linalg.eigvalsh(ts.ref_) > 0.0)
    vecs = ts.transform(covs[16:])
    assert vecs.shape == (8, 6 * 7 // 2)
    assert np.all(np.isfinite(vecs))


def test_null_and_positive_controls():
    subj = make_synthetic_mi_subject(n_trials=60, n_channels=8, n_times=250, sfreq=250.0, n_runs=3, snr=2.2, seed=9)
    X, y, runs = subj["X"], subj["y"], subj["runs"]
    splits = ValidationEngine().generate_splits("D3_loro", y=y, runs=runs)

    rng = np.random.default_rng(123)
    y_shift, shifts = circular_shift_with_min_distance(y, runs, rng, min_shift=2)
    assert all(k >= 2 for k in shifts.values())
    assert len(y_shift) == len(y)

    for mode in ("perm", "shift"):
        res = evaluate_null_distribution(
            X,
            y,
            runs,
            splits,
            lambda: build_classical_decoder("csp_lda", sfreq=250.0, n_csp=4),
            n_null=10,
            mode=mode,
            min_shift=2,
            seed=42,
        )
        assert res["observed_acc"] >= 0.75
        assert 0.25 <= res["null_mean"] <= 0.75

    p1_res = run_p1_positive_control(X, y, runs, n_csp=4)
    assert 0.0 <= p1_res["clean_acc"] <= 1.0
    assert 0.0 <= p1_res["leaky_acc"] <= 1.0


def test_optional_dl_import_guard_without_torch(monkeypatch):
    real_import = builtins.__import__

    def _block_torch(name, *args, **kwargs):
        if name == "torch" or name.startswith("torch."):
            raise ImportError("No module named 'torch'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _block_torch)
    with pytest.raises(ImportError, match="leakcheck\\[dl\\]"):
        require_torch()


def test_dl_four_architectures_2_epoch_cpu_smoke():
    if not is_torch_available():
        pytest.skip("PyTorch not installed in base environment (optional [dl] extra)")
    subj = make_synthetic_mi_subject(n_trials=32, n_channels=6, n_times=160, sfreq=160.0, n_runs=2, snr=2.0, seed=11)
    X, y = subj["X"], subj["y"]
    X_tr, y_tr, X_te = X[:24], y[:24], X[24:]
    for model_name in DL_DECODERS:
        clf = TorchEEGClassifier(model_name=model_name, epochs=2, batch_size=8, val_frac=0.25, seed=42, device="cpu")
        clf.fit(X_tr, y_tr)
        assert len(clf.history_) == 2
        probs = clf.predict_proba(X_te)
        preds = clf.predict(X_te)
        assert probs.shape == (8, 2)
        assert np.allclose(probs.sum(axis=1), 1.0, atol=1e-5)
        assert preds.shape == (8,)
