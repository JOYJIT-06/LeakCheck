# LeakCheck V1.1 Reproducibility Guide & Execution Blueprint

**Document Identifier**: `docs/FIGURE_REPAIR/REPRODUCIBILITY.md`  
**Also Delivered To**: `figure_repair_v1/reports/REPRODUCIBILITY.md`  
**Author**: AGENT 4 (Table and Documentation Specialist)  
**Target Codebase**: `D:\my lab\LeakCheck_remote` on branch `research/v1.1-final-audit`  
**Base Commit**: `e9d3405e0f1aed2699623748189dfb818e9b8fea`  
**Authoritative Benchmark**: `benchmark_results/physionet_v1_1_final100/` (Settings Hash: `c58b8360`, Seed: `42`, $N = 105$, $N_{\text{null}} = 100$)  
**Target Publication Venues**: IEEE Transactions on Biomedical Engineering / IEEE Transactions on Neural Systems and Rehabilitation Engineering  
**Date**: 2026-11-23  

---

## 1. Overview & Computational Principles

This document provides a deterministic, step-by-step engineering guide to replicate all figures, tables, statistical derivations, and validation checks comprising the LeakCheck V1.1 publication release.

### Core Guarantees:
1. **Zero Synthetic Generation**: No synthetic curves, Gaussian approximations (`np.random.normal`), or interpolated points are generated. All outputs consume directly logged raw outputs from benchmark runs ("use what we get").
2. **Computational Guardrails**: Designed to run entirely on a standard workstation with **8 GB RAM** without requiring a GPU or re-downloading PhysioNet recordings. Peak memory consumption during table and figure generation remains below 1.5 GB.
3. **Immutability of Historical Records**: Original benchmark runs (`benchmark_results/physionet_v1_1/`), historical tables (`tables/`), and baseline figures (`figures/`) are preserved untouched. All repaired artifacts are generated into the dedicated release directory `figure_repair_v1/`.

---

## 2. System Requirements & Environment Setup

### 2.1 Hardware and OS
- **Operating System**: Windows 10/11 64-bit (or POSIX Linux / macOS)
- **Processor**: x86_64 architecture (AMD64 or Intel 64-bit)
- **RAM**: Minimum 8 GB (peak usage < 2.0 GB)
- **Storage**: ~500 MB free disk space for figures, tables, and reports

### 2.2 Python Virtual Environment Setup
Ensure Python 3.10+ (tested on Python 3.11.x) is installed. From the repository root (`D:\my lab\LeakCheck_remote`):

```powershell
# 1. Activate the dedicated virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Verify Python binary and version
python --version
# Expected: Python 3.11.x (or 3.10+)

# 3. Verify key dependencies
python -c "import numpy, scipy, pandas, matplotlib, seaborn, mne, pytest; print('All core dependencies present.')"
```

### 2.3 Environmental Variables
Set the Python path to include the repository root so that modules under `src/` are discoverable:

```powershell
$env:PYTHONPATH = "D:\my lab\LeakCheck_remote;D:\my lab\LeakCheck_remote\src"
```

---

## 3. Authoritative Benchmark Data Provenance

The entire publication package relies upon the completed 100-null benchmark run:
- **Location**: `benchmark_results/physionet_v1_1_final100/`
- **Settings Hash**: `c58b8360`
- **Random Seed**: `42`
- **Participant Cohort**: $N = 105$ analyzed participants
- **Null Repetitions**: $N_{\text{null}} = 100$ repetitions ($84,000$ cross-validation evaluations across permutation and circular-shift models)
- **Total Compute Time**: `2,316.77` seconds
- **Key Provenance Files**:
  * `settings.json`: Configuration defining designs (`D1m_matched_k`, `D1s_size_matched`, `D3_loro`, `P1_csp_on_all`), seed, and null parameters.
  * `leakcheck_summary.json`: Execution summary with timestamps and compute seconds.
  * `excluded_or_failed_subjects.csv`: Verified exclusion ledger (S044, S069, S091 for Stage 1 QC; S086 for Stage 2 trial count).
  * `subject_info.csv`: 105-participant hardware sampling rates (128 Hz vs. 160 Hz) and trial tallies.
  * `inflation_by_subject.csv`: Participant-level cross-validation decoding accuracies across all four schemes.
  * `inflation_table.csv`: Paired accuracy shifts, Pratt Wilcoxon statistics, and Hodges-Lehmann estimates.
  * `null_table.csv`: 100-null false positive rates ($D_3$) and leakage detection rates ($P_1$).
- **Bootstrap Index Matrix**: `docs/STATISTICS/bootstrap_resample_indices_b10000_n105.csv` (SHA-256: `2aeb5c4176b5ef7e65447489b4a5bc86f0959be3d9d4106125ce155aea811ce7`).

---

## 4. End-to-End Reproduction Workflow

Execute the following sequential commands from the repository root:

### Step 1: Run Numerical Parity Verification
Verify that all mathematical formulations, Pratt Wilcoxon tests, and tabular columns match the authoritative dataset without KeyError:

```powershell
python scripts/verify_numerical_parity.py
```
*Expected Output*:
```
[Check 1] Recomputing paired statistics from raw subject CSVs... PASS
[Check 2] Recomputing HL shifts and Pratt tests from inflation_by_subject.csv... PASS
[Check 3] Comparing inflation_table.csv against table02, table06, table07, table08, table09... PASS
[Check 4] Checking figure file existence and SHA256 against FIGURE_INDEX.md... PASS
ALL CHECKS PASSED: Verified complete numerical parity across raw data, tables, and figures.
```

### Step 2: Regenerate All 18 Publication Tables
Execute the repaired table generation script, passing the authoritative dataset and destination output path:

```powershell
python scripts/generate_tables.py --results-dir benchmark_results/physionet_v1_1_final100 --output-dir figure_repair_v1/tables
```
*Expected Output*:
- All 18 publication tables generated simultaneously in CSV (`.csv`), Markdown (`.md`), and LaTeX (`.tex`) in `figure_repair_v1/tables/`.
- Dynamic computation of 95% BCa confidence intervals using the verified resample matrix (no hardcoded fallbacks).
- Cohort accounting in Table 1 derived dynamically from run metadata.

### Step 3: Verify Publication Figures Suite
Verify that all 7 Main Manuscript figures and 6 Supplementary figures are present across PNG (300 DPI), vector PDF, and SVG:

```powershell
# Verify Main figures (21 files: 7 PNG, 7 PDF, 7 SVG)
Get-ChildItem -Path "figure_repair_v1/main" | Measure-Object | Select-Object -ExpandProperty Count
# Expected: 21

# Verify Supplementary figures (18 files: 6 PNG, 6 PDF, 6 SVG)
Get-ChildItem -Path "figure_repair_v1/supplementary" | Measure-Object | Select-Object -ExpandProperty Count
# Expected: 18
```

### Step 4: Execute 5-Pillar Automated Validation Engine
Run the comprehensive scientific validation suite:

```powershell
python scripts/validate_publication_outputs.py --results-dir benchmark_results/physionet_v1_1_final100 --figures-dir figure_repair_v1 --tables-dir figure_repair_v1/tables
```
*Expected Output*:
- Data Integrity: PASS
- Statistical Integrity: PASS
- Figure Integrity: PASS
- Table Integrity: PASS
- Regression Testing: PASS (261 passed)
- Overall Result: `ALL 5 PILLARS PASSED (100%)`
- Written report: `figure_repair_v1/reports/validation_report.json`

### Step 5: Run Full Unit & Integration Test Suite
Execute pytest across the entire test codebase:

```powershell
pytest tests/
```
*Expected Output*:
```
======================== 261 passed, 5 warnings in ~54s ========================
```

---

## 5. Numerical Grounding & Verification Checkpoints

When reproducing the figures and tables, compare intermediate and final values against these canonical checkpoints:

### 5.1 Cohort Flow Checkpoints (Main Fig 2 & Table 1)
- **Requested Cohort**: Exactly $109$ participants ($\text{S001}$–$\text{S109}$).
- **Stage 1 QC Exclusions**: Exactly $3$ participants:
  * $\text{S044}$: $12/64$ bad channels ($18.75\% > 15\%$).
  * $\text{S069}$: $12/64$ bad channels ($18.75\% > 15\%$).
  * $\text{S091}$: $45/45$ epochs ($100\%$) exceed $800\,\mu\text{V}$ ceiling.
- **Stage 2 Trial-Count Exclusion**: Exactly $1$ participant:
  * $\text{S086}$: Only $24$ valid trials retained ($< 30$ minimum threshold).
- **Analyzed Cohort**: Exactly $N = 105$ participants ($96.33\%$ retention rate).
- **Sampling Rate Invariance**: $\text{S088}$, $\text{S092}$, $\text{S100}$ (128 Hz) and $\text{S104}$ (160 Hz) are $100\%$ present and evaluated without data loss.

### 5.2 Primary Effect Size Checkpoints (Table 2 & Main Figs 3, 4, 5)
- **$D_{1s} - D_3$ (Size-Matched Random vs. Clean LORO)**:
  * Paired Mean Difference: $-5.34$ pp
  * Hodges-Lehmann Median Shift: $-5.65$ pp
  * 95% BCa Confidence Interval: $[-7.33, -3.82]$ pp
  * Pratt Wilcoxon Signed-Rank Test: $W = 1055.5$, $p = 3.40 \times 10^{-8}$
  * Standardized Effect Size: Cohen's $d_z = -0.620$
  * Two One-Sided Tests (TOST, $\pm 2.0$ pp): $p_{\text{TOST}} = 0.99993$ (non-equivalent; deflation)
- **$D_{1m} - D_3$ ($k$-Matched Random vs. Clean LORO)**:
  * Paired Mean Difference: $-5.55$ pp
  * Hodges-Lehmann Median Shift: $-5.78$ pp
  * 95% BCa Confidence Interval: $[-7.56, -4.00]$ pp
  * Pratt Wilcoxon Signed-Rank Test: $W = 1032.0$, $p = 2.34 \times 10^{-8}$
  * Standardized Effect Size: Cohen's $d_z = -0.629$
  * Two One-Sided Tests (TOST, $\pm 2.0$ pp): $p_{\text{TOST}} = 0.99996$
- **$P_1 - D_3$ (Supervised Global CSP vs. Clean LORO)**:
  * Paired Mean Difference: $+22.34$ pp
  * Hodges-Lehmann Median Shift: $+22.22$ pp
  * 95% BCa Confidence Interval: $[+18.99, +24.90]$ pp
  * Pratt Wilcoxon Signed-Rank Test: $W = 32.5$, $p = 1.51 \times 10^{-18}$
  * Standardized Effect Size: Cohen's $d_z = +1.588$
  * Subjects Inflated: $99 / 105$ ($94.29\%$)
- **$D_{1m} - D_{1s}$ (Partition Confound Contrast)**:
  * Paired Mean Difference: $-0.21$ pp
  * Hodges-Lehmann Median Shift: $-0.20$ pp
  * 95% BCa Confidence Interval: $[-0.73, +0.33]$ pp
  * Pratt Wilcoxon Signed-Rank Test: $W = 2551.5$, $p = 0.464$
  * Two One-Sided Tests (TOST, $\pm 2.0$ pp): $p_{\text{TOST}} = 4.13 \times 10^{-9}$ (equivalent within $\pm 2$ pp)

### 5.3 100-Null Model Checkpoints (Main Fig 7 & Table 12)
- **Empirical Resolution Floor**: $p_{\min} = 1/(100+1) = 0.009901$
- **$D_3$ Clean LORO False Positive Rates ($\alpha = 0.05$)**:
  * Within-run trial permutation: $2.07\%$
  * Circular time-shift: $2.39\%$
- **$P_1$ Positive Control Leak Detection Rates ($\alpha = 0.05$)**:
  * Within-run trial permutation: $84.57\%$
  * Circular time-shift: $86.08\%$

---

## 6. Directory Layout of Repaired Artifacts

The final publication package is organized under `figure_repair_v1/`:

```
figure_repair_v1/
├── main/                                # 7 Definitive Main Manuscript Figures
│   ├── main_fig01_pipeline_architecture.{png,pdf,svg}
│   ├── main_fig02_consort_flow.{png,pdf,svg}
│   ├── main_fig03_performance_comparison.{png,pdf,svg}
│   ├── main_fig04_leakage_effect_distributions.{png,pdf,svg}
│   ├── main_fig05_effect_sizes_and_cis.{png,pdf,svg}
│   ├── main_fig06_positive_control_csp.{png,pdf,svg}
│   └── main_fig07_null_distributions.{png,pdf,svg}
├── supplementary/                       # 6 Audited Supplementary Figures Suite
│   ├── supp_fig01_filtering_boundary_simulation.{png,pdf,svg}
│   ├── supp_fig02_svd_rank_diagnostics.{png,pdf,svg}
│   ├── supp_fig03_pratt_wilcoxon_ranks.{png,pdf,svg}
│   ├── supp_fig04_bootstrap_distributions.{png,pdf,svg}
│   ├── supp_fig05_tost_equivalence.{png,pdf,svg}
│   └── supp_fig06_fold_stability.{png,pdf,svg}
├── tables/                              # 18 Publication Tables (CSV, MD, TeX)
│   ├── table01_cohort_and_benchmark_parameters.{csv,md,tex}
│   ├── table02_benchmark_comparison_matrix.{csv,md,tex}
│   ├── ... (tables 03 through 17)
│   └── table18_publication_metric_parity_matrix.{csv,md,tex}
├── reports/                             # Forensic Audits & Validation Reports
│   ├── RUN_PROVENANCE_AUDIT.md
│   ├── STATISTICAL_VALIDATION_REPORT.md
│   ├── FIGURE_CATALOGUE.md
│   ├── FIGURE_REPAIR_REPORT.md
│   ├── TABLE_REPAIR_REPORT.md
│   ├── PUBLICATION_READINESS_REPORT.md
│   ├── REPRODUCIBILITY.md
│   └── validation_report.json
└── publication_manifest.json            # Master Cryptographic Checksum Manifest
```

---

## 7. Cryptographic Integrity Verification

To verify that all generated files match the authoritative release without corruption:

```powershell
# Run cryptographic hash verification against publication_manifest.json
python -c "
import json, hashlib, pathlib
manifest = json.load(open('figure_repair_v1/publication_manifest.json'))
passed = 0
for rel_path, entry in manifest['artifacts'].items():
    p = pathlib.Path('figure_repair_v1') / rel_path
    if not p.exists():
        print(f'MISSING: {rel_path}')
        continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h == entry['sha256']:
        passed += 1
    else:
        print(f'MISMATCH: {rel_path}')
print(f'Verified {passed}/{len(manifest[\"artifacts\"])} artifacts matched cryptographic hashes.')
"
```
