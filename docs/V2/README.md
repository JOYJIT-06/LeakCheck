# LeakCheck V2: Multi-Dataset EEG Leakage Auditing Framework (Development Milestone)

> [!IMPORTANT]
> **V2 Development Status Notice**  
> This directory documents **LeakCheck V2 (`2.0.0.dev0`)**, an ongoing research and development framework for multi-dataset EEG leakage auditing. V2 is maintained on the `v2-blueprint` development line and is **strictly separate** from the stabilized **LeakCheck v1.1.0** release.

---

## 1. V2 Research Identity & Objectives

While LeakCheck V1.1 established the baseline single-dataset benchmark on PhysioNet EEGMMIDB ($N=105$), V2 extends the framework to:
1. **Multi-Dataset Polymorphism**: Standardize neuroimaging ingestion across distinct recording montages, sampling rates, and trial paradigms via the `BaseEEGDataset` interface.
2. **Cross-Cohort Validation**: Benchmark multi-session cohorts (`Yang2025` $N=51$, `OpenBMI` $N=54$, `BNCI2014-001` $N=9$, `Cho2017` $N=52$).
3. **Riemannian Geometry Decoders**: Evaluate the resilience of covariance-based tangent space decoders (`ts_lr`, `ts_lda`) against classical spatial filtering (CSP-LDA).
4. **Leakage Mechanism Expansion (P1–P9)**: Formalize nine distinct leakage pathways in the EEG Benchmark Registry.
5. **Open Benchmark Registry**: Establish machine-readable JSON schemas (`registry/schemas/`) for open meta-analyses.

---

## 2. Dataset Validation Status Matrix

Per strict scientific reporting guidelines, dataset capabilities are classified according to empirical evidence:

| Dataset | Cohort | Montage | Sampling Rate | Paradigm | Evidence Level | Validation Record |
|---|---|---|---|---|:---:|---|
| **PhysioNet EEGMMIDB** | $N=105$ analyzed | 64 EEG | 160 Hz | Left vs Right Fist MI | **Full-Cohort Validated** | `benchmark_results/physionet_v1_1/` |
| **BNCI2014-001 (BCI IV-2a)** | $N=9$ | 22 EEG | 250 Hz | 4-class Motor Imagery | **Implemented & Unit-Tested** | `tests/test_datasets_adapters.py` |
| **Cho et al. (2017)** | $N=52$ | 64 EEG | 512 Hz | Left vs Right Hand MI | **Implemented & Unit-Tested** | `tests/test_datasets_adapters.py` |

*Note: Adapters and unit tests demonstrate software operability, but are not claimed as full-cohort scientific validation until complete cohort runs are logged.*

---

## 3. Archived OpenBMI Session-1 Pilot Results ($N = 34$)

The Session-1 pilot benchmark (`archive/v2/benchmark_results/openbmi_v2/`) was executed across 34 intact participants (Run 0: offline calibration, Run 1: online feedback), comparing Shrinkage CSP-LDA (`n_csp=6`) and Log-Euclidean Tangent Space Logistic Regression (`ts_lr`). *(Note: `ts_lr` used `CovarianceTransformer` + `TangentSpaceTransformer` Log-Euclidean fallback, not OAS + AIRM; full Sessions 1+2 $N=54$ benchmark will be re-run in Phase 6.)*

### 3.1 Summary Table
Source: `archive/v2/benchmark_results/openbmi_v2/design_comparisons.csv`

| Decoder | Contrast | Contrast Meaning | Hodges-Lehmann ($\Delta_{\text{HL}}$) | 95% BCa Bootstrap CI | Wilcoxon $p_{\text{raw}}$ | Wilcoxon $p_{\text{Holm}}$ | Cohen's $d_z$ |
|---|---|---|---:|---:|---:|---:|---:|
| **CSP-LDA** | **P1 vs D3** | Supervised Spatial Contamination | **$+6.25$ pp** | $[+3.25, +8.23]$ pp | $1.47 \times 10^{-4}$ | $1.87 \times 10^{-4}$ | $+0.745$ |
| **CSP-LDA** | **D1s vs D3** | Size-Matched Random Partition | **$+2.84$ pp** | $[+1.46, +4.98]$ pp | $9.38 \times 10^{-5}$ | $1.87 \times 10^{-4}$ | $+0.751$ |
| **TS-LR** | **P1 vs D3** | Supervised Spatial Contamination | **$+0.75$ pp** | $[+0.25, +1.50]$ pp | $0.0203$ | $0.0203$ | $+0.417$ |
| **TS-LR** | **D1s vs D3** | Size-Matched Random Partition | **$+2.94$ pp** | $[+1.66, +4.51]$ pp | $9.68 \times 10^{-5}$ | $1.94 \times 10^{-4}$ | $+0.771$ |

### 3.2 Key Scientific Insights from OpenBMI Session 1
1. **Regime-Dependent Partition Directionality**: On OpenBMI Session 1, $D_{1s}$ produces an **inflation of $+2.84$ pp** (CSP-LDA) and **$+2.94$ pp** (TS-LR), contrasting with the $-5.34$ pp mean / $-5.65$ pp HL deflation observed on PhysioNet ($N=105$). On OpenBMI Session 1, Run 0 (offline calibration) and Run 1 (online feedback) represent distinct operational regimes; random trial pooling allows decoders to interpolate between regimes rather than extrapolating from offline calibration to online feedback.
2. **Investigation of the TS-LR $+0.75$ pp P1 Effect**: In `archive/v2/scripts/run_openbmi_benchmark.py` (`run_p1_csp_on_all_for_subject`), the Log-Euclidean tangent space reference covariance matrix $\mathbf{C}_{\text{ref}}$ and `StandardScaler` were fitted across all 200 trials. Even without using labels, incorporating test covariance matrices into $\mathbf{C}_{\text{ref}}$ shifts the tangent space origin toward the test distribution, creating a $+0.75$ pp HL effect ($p = 0.0203$).

### 3.3 Sealed Artifact Hashes
All output files in `archive/v2/benchmark_results/openbmi_v2/` have been cryptographically sealed:
- `participant_eligibility.csv`: `a14ff1fe8b632d2852af86931d374b273375a43f5575865a3e56c9427e0bdf0a`
- `fold_metrics.csv`: `b374086c29ae871de3a9b9d5620b35b94abe81b1360885a9940087c59dc928c6`
- `participant_metrics.csv`: `47eae3f4435b56568cff6583dfd479d8e445e6d21d7aa70f94e23a84365706b0`
- `design_comparisons.csv`: `52d878029c5bd59b424272b89278fffa6290c0e5a78a81d809cf39e002f4017b`

---

## 4. Leakage Mechanisms (P1–P9) Blueprint Matrix

| Key | Mechanism | Description | Status |
|---|---|---|---|
| **P1** | Global Spatial Filtering (CSP) | CSP spatial filters fitted on pooled train+test data before cross-validation. | **V1.1 Validated** (`src/emi/leakcheck.py`) |
| **P2** | Global ICA Unmixing | Ocular/artifact ICA unmixing matrix fitted across concatenated runs/folds vs. fold-isolated ICA. | **Design Specified** (`docs/V2/P2_SCIENTIFIC_DESIGN.md`) |
| **P3** | Global Temporal Filtering | Continuous bandpass filter applied across fold boundaries. | **Planned (Phase 2)** |
| **P4** | Temporal Window Snooping | Post-cue time window selected by optimizing on test accuracy. | **Planned (Phase 2)** |
| **P5** | Global Feature Normalization | Z-score scaling parameters computed using test feature distributions. | **Planned (Phase 2)** |
| **P6** | Hyperparameter Snooping | Regularization $C$ or component count selected on test folds. | **Planned (Phase 2)** |
| **P7** | Global Feature Selection | Supervised channel/frequency selection computed across pooled data. | **Planned (Phase 2)** |
| **P8** | Sliding Window Overlap | Overlapping temporal sub-epochs cross train/test splits. | **Planned (Phase 2)** |
| **P9** | Temporal / Run-Boundary Bleed | Edge-padding, boundary artifact, or cross-run bleed injected across contiguous split boundaries. | **Planned (Phase 2)** |

---

## 5. Decoders Validation Matrix

| Decoder | Family | Feature Transform | Classification Engine | Status |
|---|---|---|---|---|
| **`csp_lda`** | Classical Spatial | OAS Shrinkage CSP | Linear Discriminant Analysis | **V1.1 Validated** |
| **`csp_lr`** | Classical Spatial | OAS Shrinkage CSP | $L_2$-regularized Logistic Regression | **V1.1 Operational** |
| **`ts_lr`** | Riemannian Manifold | Covariance $\to$ Tangent Space | $L_2$-regularized Logistic Regression | **V1.1 Validated** |
| **`csp_svm`** | Classical Spatial | OAS Shrinkage CSP | Linear Support Vector Classifier | **Planned (Phase 3)** |
| **`fbcsp`** | Classical Spatial | Filter-Bank CSP + Mutual Info | LDA / Logistic Regression | **Planned (Phase 3)** |
| **`ts_lda`** | Riemannian Manifold | Covariance $\to$ Tangent Space | Shrinkage LDA | **Planned (Phase 3)** |
| **DL (`eegnet`, `shallow`, `deep`, `fbcnet`)** | Deep Learning (`[dl]`) | End-to-end Temporal/Spatial Conv | PyTorch Neural Decoders | **Planned (Phase 3, Optional)** |

---

## 6. How to Run Tests & Benchmarks

Run the verified V1.1 unit and statistical integrity suite:
```bash
pytest tests/ -q
# 261 passed
```

V2 multi-dataset CLI benchmarks (`leakcheck benchmark ...`) will be enabled in Phases 1–4.
