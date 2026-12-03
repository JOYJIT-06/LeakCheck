"""Phase 1 (Gate G1) tests for datasets, compatibility matrix, caching, and preprocessing."""

from __future__ import annotations

import numpy as np
import pytest
from scipy.io import savemat

from leakcheck.datasets import (
    DEFAULT_REGISTRY,
    BaseEEGDataset,
    BNCI2014_001Dataset,
    CacheManager,
    Cho2017Dataset,
    CompatibilityError,
    DatasetMetadata,
    DatasetRegistry,
    HighGammaDataset,
    OpenBMIDataset,
    QuarantinedDatasetError,
    SubjectData,
    Yang2025Dataset,
    assert_dataset_eligible,
    compute_config_fingerprint,
    get_compatibility_matrix,
    get_compatibility_matrix_hash,
    is_validation_supported,
    load_mat,
    load_raw_file,
)
from leakcheck.preprocessing import FitScope, PreprocessingConfig, PreprocessingEngine


def _make_raw(sfreq: float = 250.0, n_ch: int = 8, n_sec: float = 2.0):
    import mne

    rng = np.random.default_rng(0)
    data = rng.normal(0.0, 1e-5, size=(n_ch, int(sfreq * n_sec)))
    info = mne.create_info([f"EEG{i + 1:03d}" for i in range(n_ch)], sfreq=sfreq, ch_types="eeg")
    return mne.io.RawArray(data, info, verbose="ERROR")


def test_compatibility_matrix_and_quarantine_guards():
    matrix = get_compatibility_matrix()
    assert len(get_compatibility_matrix_hash()) == 64
    assert "physionet_eegmmidb" in matrix["datasets"]

    # Single-session datasets reject D6
    ok_physio, reason_physio = is_validation_supported("physionet_eegmmidb", "D6_loso_session")
    assert not ok_physio and "Single-session" in reason_physio
    ok_cho, _ = is_validation_supported("cho2017", "D6")
    assert not ok_cho

    # Multi-session datasets support D6
    for ds_id in ("yang2025", "openbmi", "bnci2014_001", "bnci2014_004"):
        ok, _ = is_validation_supported(ds_id, "D6_loso_session")
        assert ok, f"Expected D6 supported on {ds_id}"

    # Quarantined & non-MI datasets are blocked
    with pytest.raises(QuarantinedDatasetError):
        assert_dataset_eligible("bouchard2013_ecog_mixed")
    with pytest.raises(QuarantinedDatasetError):
        assert_dataset_eligible("castillos2023_cvep", benchmark_type="mi")
    with pytest.raises(CompatibilityError):
        assert_dataset_eligible("nonexistent_dataset")


def test_registry_and_extension_registration():
    listed = DEFAULT_REGISTRY.list_datasets()
    assert listed == [
        "bnci2014_001",
        "bnci2014_004",
        "cho2017",
        "high_gamma",
        "openbmi",
        "physionet_eegmmidb",
        "yang2025",
    ]
    with pytest.raises(QuarantinedDatasetError):
        DEFAULT_REGISTRY.get("bouchard2013_ecog_mixed")

    class CustomDataset(BaseEEGDataset):
        metadata = DatasetMetadata(
            dataset_id="custom_mi",
            display_name="Custom MI",
            doi="10.0000/custom",
            license="MIT",
            paradigm="2C_left_right",
            n_subjects=2,
            n_sessions=1,
            n_channels=4,
            sfreq=100.0,
            classes=("left", "right"),
            montage="standard_1020",
            file_formats=(".fif",),
        )

        def available_subjects(self):
            return [1, 2]

        def load_raw_runs(self, subject_id: int, **kwargs):
            return [_make_raw(100.0, 4, 1.0)]

    reg = DatasetRegistry()
    reg.register("custom_mi", CustomDataset)
    ds = reg.get("custom_mi", allow_ineligible=True)
    info = ds.inspect_compatibility(subject_id=1)
    assert info["n_runs_loaded"] == 1
    assert info["sfreqs_observed"] == [100.0]


def test_synthetic_loaders_and_adapters(tmp_path):
    # Test FIF + MAT synthetic fixtures across adapters
    raw = _make_raw(sfreq=250.0, n_ch=8, n_sec=2.0)

    # Yang2025 synthetic BIDS-like FIF
    yang_sub = tmp_path / "yang" / "sub-01"
    yang_sub.mkdir(parents=True)
    raw.save(str(yang_sub / "sub-01_task-MI_raw.fif"), overwrite=True, verbose="ERROR")
    yang_ds = Yang2025Dataset(data_root=tmp_path / "yang", cohort="2C")
    assert yang_ds.available_subjects() == [1]
    assert len(yang_ds.load_raw_runs(1)) == 1

    # OpenBMI synthetic MAT
    bmi_dir = tmp_path / "openbmi" / "s01"
    bmi_dir.mkdir(parents=True)
    savemat(str(bmi_dir / "sess01_subj01_EEG_MI.mat"), {"data": raw.get_data(), "fs": 250.0})
    assert len(OpenBMIDataset(tmp_path / "openbmi").load_raw_runs(1, sessions=(1,))) == 1

    # Cho2017 synthetic MAT
    cho_dir = tmp_path / "cho2017"
    cho_dir.mkdir()
    savemat(str(cho_dir / "s01.mat"), {"data": raw.get_data(), "sfreq": 250.0})
    assert len(Cho2017Dataset(cho_dir).load_raw_runs(1)) == 1
    assert "data" in load_mat(cho_dir / "s01.mat")

    # BNCI2014_001 & HighGamma synthetic FIF
    bnci_dir = tmp_path / "bnci" / "sub-01"
    bnci_dir.mkdir(parents=True)
    raw.save(str(bnci_dir / "A01T_raw.fif"), overwrite=True, verbose="ERROR")
    assert len(BNCI2014_001Dataset(tmp_path / "bnci").load_raw_runs(1)) == 1

    hg_dir = tmp_path / "hg" / "sub-01"
    hg_dir.mkdir(parents=True)
    raw.save(str(hg_dir / "sub-01_raw.fif"), overwrite=True, verbose="ERROR")
    assert len(HighGammaDataset(tmp_path / "hg").load_raw_runs(1)) == 1

    # Unsupported extension raises
    bad_file = tmp_path / "unknown.xyz"
    bad_file.write_text("bad", encoding="utf-8")
    with pytest.raises(ValueError):
        load_raw_file(bad_file)


def test_subject_data_qc_and_cache_fingerprint_invalidation(tmp_path):
    rng = np.random.default_rng(1)
    X = rng.normal(0.0, 1e-6, size=(10, 4, 100))
    y = np.array([0, 1] * 5)
    runs = np.array([1] * 5 + [2] * 5)
    sessions = np.ones(10, dtype=int)
    times = np.arange(100) / 100.0

    sd = SubjectData(
        subject_id=1,
        X=X,
        y=y,
        runs=runs,
        sessions=sessions,
        sfreq=100.0,
        ch_names=("C3", "Cz", "C4", "Pz"),
        times=times,
        dataset_id="yang2025",
    )
    qc = Yang2025Dataset().quality_control(sd)
    assert qc["passed"] is True
    assert qc["imbalance_ratio"] == 1.0

    fp1 = compute_config_fingerprint({"bandpass": [8, 30], "sfreq": 160})
    fp2 = compute_config_fingerprint({"bandpass": [4, 40], "sfreq": 160})
    cm = CacheManager(tmp_path / "cache", "yang2025")
    cm.save(
        1,
        X=X,
        y=y,
        runs=runs,
        times=times,
        sfreq=100.0,
        ch_names=("C3", "Cz", "C4", "Pz"),
        sessions=sessions,
        config_fingerprint=fp1,
    )
    assert cm.is_valid(1, expected_config_fingerprint=fp1) is True
    assert cm.is_valid(1, expected_config_fingerprint=fp2) is False
    with pytest.raises(ValueError, match="fingerprint mismatch"):
        cm.load(1, expected_config_fingerprint=fp2)
    assert cm.invalidate(1) == 1
    assert cm.is_valid(1) is False


def test_preprocessing_engine_and_fit_scope_provenance():
    raw = _make_raw(sfreq=250.0, n_ch=4, n_sec=4.0)
    engine = PreprocessingEngine(PreprocessingConfig(bandpass_hz=(8.0, 30.0), notch_hz=(50.0,), reference="average"))
    r1 = engine.apply_notch(raw)
    r2 = engine.apply_bandpass(r1, scope=FitScope.STATELESS)
    r3 = engine.apply_reference(r2)
    r4 = engine.apply_resample(r3, sfreq=125.0)
    assert float(r4.info["sfreq"]) == 125.0

    times = np.linspace(-0.5, 1.0, 151)
    epochs = np.ones((4, 4, 151)) * 5.0
    baselined = engine.apply_baseline(epochs, times, baseline=(-0.5, 0.0))
    assert np.allclose(baselined, 0.0)

    assert engine.provenance.has_global_fit() is False
    assert len(engine.provenance.fingerprint()) == 64

    # Recording a global step triggers has_global_fit()
    engine.apply_bandpass(raw, scope=FitScope.ENTIRE_DATASET)
    assert engine.provenance.has_global_fit() is True
    assert len(engine.provenance.global_fit_steps()) == 1
