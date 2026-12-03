# LeakCheck V2

**EEG Leakage Auditing, Cross-Validation Integrity, and Reproducible Benchmarking Framework**

> [!NOTE]
> You are viewing the **`v2-blueprint`** development branch for **LeakCheck V2** (`2.0.0.dev0`).  
> The verified **V1.1** baseline remains frozen and untouched on `main`, tag `v1.1.0`, and `research/v1.1-final-audit`.

---

## 1. Overview & Architecture

LeakCheck V2 (`src/leakcheck/`) extends the verified V1.1 statistical core (`src/emi/`) into a modular, multi-dataset EEG leakage auditing framework:

- **Datasets & Compatibility (`leakcheck.datasets`):** `BaseEEGDataset`, `DatasetRegistry`, format loaders (`.edf`, `.bdf`, `.gdf`, `.vhdr`, `.fif`, `.mat`), schema-v2 `CacheManager` with SHA-256 fingerprints, and machine-readable `compatibility_matrix.json` (`REQ-NEW-1`) with quarantine enforcement.
- **Preprocessing & Provenance (`leakcheck.preprocessing`):** Notch, bandpass, resampling, re-referencing, baseline correction, and `PreprocessingProvenanceGraph` tracking `FitScope` (`stateless`, `fold_isolated`, `entire_dataset`, etc.).
- **Validation Engine (`leakcheck.validation`):** `D1`, `D2`, `D1m`, `D1s`, `D3` (LORO), `D4`, `D4b`, `D5`, `D6` (LOSO-Session), and `D7` (LOSO-Subject) with mathematical index/group disjointness proofs.
- **Leakage & Warning Engine (`leakcheck.leakage`):** `P1–P9` taxonomy, including `P2a_ica_global` vs. `D3_ica_fold_isolated`, `P2b_qc_global`, `P9` Kronecker impulse boundary-bleed verification ($\le 10^{-12}\ \mu\text{V}$), and `LeakageWarningEngine`.
- **Decoders & Controls (`leakcheck.decoders`, `leakcheck.controls`):**
  - **Pass 1 (Classical):** `csp_lda`, `csp_lr`, `csp_svm`, `fbcsp` (fold-fitted MIBIF), OAS+AIRM `ts_lr` & `ts_lda`, and `logreg`.
  - **Pass 2 (Optional `[dl]`):** `EEGNet`, `ShallowConvNet`, `DeepConvNet`, and `FBCNet` with strict train-only normalization and internal validation early stopping.
  - **Controls:** Within-run label permutation (`perm`), circular time-shift (`shift` with `min_shift_distance`), and synthetic `P1` positive controls.
- **Statistics, Benchmark & Reproducibility (`leakcheck.statistics`, `benchmark`, `reproducibility`):**
  - BCa bootstrap, Hodges–Lehmann, Pratt–Wilcoxon, TOST, paired permutation, and DerSimonian–Laird + HKSJ cross-dataset meta-analysis.
  - Pre-flight config validator (`REQ-NEW-2`), resumable `BenchmarkRunner`, and `EvidenceLedger` (`REQ-NEW-3`) with cryptographic `reconstruct()`.
- **Reporting, Plugins & CLI (`leakcheck.reporting`, `plugins`, `cli`):**
  - Colorblind-safe Okabe-Ito publication figures (Forest plot, ROC/PR, confusion matrix, DL learning curves), LaTeX `booktabs` tables, self-contained `report.html`, 8-category `PluginManager`, and `leakcheck` CLI.
  - Optional Gradio UI (`leakcheck[ui]`) planned for **V2.1** (see [UI_ARCHITECTURE_DECISION.md](docs/V2/UI_ARCHITECTURE_DECISION.md)).

---

## 2. Installation

Requires **Python >= 3.10**.

```bash
# Core classical auditing + CLI + HTML reporting
pip install -e .

# Optional PyTorch deep learning decoders (Pass 2 / GPU)
pip install -e ".[dl]"

# Development & test suite
pip install -e ".[dev]"
```

---

## 3. Quick CLI Usage

```bash
# List eligible Motor Imagery datasets
leakcheck datasets list

# Inspect dataset compatibility matrix (D1-D7, P1-P9)
leakcheck datasets matrix --dataset yang2025

# Pre-flight validate an experiment config (REQ-NEW-2)
leakcheck benchmark validate --config configs/core_v2.yaml

# Verify EvidenceLedger SHA-256 hashes for an experiment
leakcheck verify --exp-dir results/EXP001_CORE_CLASSICAL

# Build publication summary tables and report.html
leakcheck report build --exp-dir results/EXP001_CORE_CLASSICAL
```

---

## 4. Running Tests

```bash
# V2 modular test suite (Phases 1-5)
pytest tests/v2 -v

# Preserved V1.1 mathematical & statistical regression suite (261 tests)
pytest tests/ --ignore=tests/v2 -q
```

---

## 5. Documentation & Notebooks

- V2 Documentation Hub: [docs/V2/README.md](docs/V2/README.md)
- Cloud Execution & Storage: [docs/V2/CLOUD_EXECUTION_AND_STORAGE.md](docs/V2/CLOUD_EXECUTION_AND_STORAGE.md)
- UI Architecture Decision: [docs/V2/UI_ARCHITECTURE_DECISION.md](docs/V2/UI_ARCHITECTURE_DECISION.md)
- Cloud Notebooks: `notebooks/` (Dataset Acquisition, Run 6A Core Classical, Run 6B Colab & Kaggle GPU)
