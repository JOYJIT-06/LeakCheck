# LeakCheck V1.1 Repository & Benchmark Provenance Forensic Audit

**Document Identifier**: `docs/FIGURE_REPAIR/RUN_PROVENANCE_AUDIT.md`  
**Also Delivered To**: `figure_repair_v1/reports/RUN_PROVENANCE_AUDIT.md`  
**Auditor**: AGENT 1 (Repository and Benchmark Provenance Auditor)  
**Target Repository**: `D:\my lab\LeakCheck_remote`  
**Branch**: `research/v1.1-final-audit`  
**Base Commit**: `e9d3405e0f1aed2699623748189dfb818e9b8fea`  
**Audit Timestamp**: 2026-11-22T11:40:00Z  
**Integrity Mode**: Development (per `ORIGINAL_REQUEST.md`)  
**Audit Verdict**: **VERIFIED WITH DOCUMENTED DEFECTS & NOT-READY FLAGS**  

---

## 1. Executive Summary

This forensic audit evaluates the provenance, reproducibility, cohort accounting, null-model evidence, and statistical parity of all benchmark execution directories and artifacts in `D:\my lab\LeakCheck_remote`.

### Core Determinations:
1. **Single Authoritative Benchmark Run**:
   - **`benchmark_results/physionet_v1_1/`** (Run Settings Hash: **`f9c6cf68`**, Seed: **`0`**, Execution Timestamp: `2026-11-19T21:03:46Z`, Total Compute: `3,388.32` s) is the **single authoritative benchmark run** supported by complete, committed repository evidence.
   - It is tracked in Git commit `e9d3405`, possesses all 105 subject-level CSVs and fold JSONs in `per_subject/f9c6cf68/`, and matches the primary results in `tables/table02_benchmark_comparison_matrix.csv` (D1m: $-7.33$ pp, D1s: $-4.66$ pp, P1: $+22.31$ pp).
2. **Status of Other Candidate Benchmark Directories**:
   - **`benchmark_results/physionet_v1_1_full_run/`** (Run Settings Hash: **`f8479ad5`**, Seed: **`42`**, Execution Timestamp: `2026-11-21T05:13:46Z`, Total Compute: `11,849.53` s): **UNTRACKED REPLICATION RUN**. It is a clean full-cohort execution under seed=42 that independently confirms effect directions (D1m: $-5.52$ pp, D1s: $-5.36$ pp, P1: $+22.38$ pp), but is not consumed by the main tables/figures.
   - **`benchmark_results/physionet_v1_1_final100/`**: **INCOMPLETE / NOT READY**. Contains only `settings.json` specifying `n_null: 100`, with empty directories. Zero execution occurred.
   - **`benchmark_results/physionet_v1/`**: **HISTORICAL BASELINE (V1.0)**. 199 null iterations, seed=42, 3 designs (lacks D1s size-matched headline). Retained as immutable historical record.
   - **`archive/historical_benchmarks/`**: Cleanly stores superseded runs `physionet_v1_1_final` (hash `e4a2b05c`) and `physionet_v1_1_repaired` (hash `a0fe2e34`).
3. **Cohort Screening & Participant Flow Reconciliation**:
   - **Requested**: Exactly **109** participants ($\text{S001}$–$\text{S109}$). All 109 raw EDF recording folders exist locally on disk.
   - **Stage 1 QC Exclusions**: Exactly **3** participants:
     * $\text{S044}$: 12/64 bad channels ($18.75\% > 15\%$ maximum tolerance in `clean_raw`).
     * $\text{S069}$: 12/64 bad channels ($18.75\% > 15\%$ maximum tolerance in `clean_raw`).
     * $\text{S091}$: $100\%$ ($45/45$) epochs rejected by adaptive peak-to-peak amplitude ceiling ($800\,\mu\text{V}$).
   - **Stage 2 Sample-Size Exclusions**: Exactly **1** participant:
     * $\text{S086}$: Retained only 24 valid trials ($13$ class 0, $11$ class 1; run distribution: $5, 4, 15$). Fails benchmark eligibility criteria (`min_trials >= 30`, `min_per_run >= 8`).
   - **Final Analyzed Cohort**: Exactly **$N = 105$** participants ($96.33\%$ retention).
   - **Historical Draft Line 95 Refutation**: Formally confirmed. Subjects $\text{S088}$, $\text{S092}$, $\text{S100}$, and $\text{S104}$ are **fully present and analyzed** in the benchmark ledger. Native $128$ Hz hardware sampling rates in $\text{S088}$, $\text{S092}$, $\text{S100}$ were dynamically handled without data loss or covariance rank degeneration.
4. **Null-Model & Bootstrap Forensic Status**:
   - **Null Models**: Both `f9c6cf68` and `f8479ad5` executed with **$n_{\text{null}} = 10$ repetitions only**. Because $N_{\text{null}} = 10$, the minimum possible empirical p-value is $1/(10+1) = 0.0909$, rendering individual-subject significance testing at $\alpha=0.05$ mathematically impossible. Any claim of completed 100- or 1000-repetition null testing for V1.1 is **NOT READY**.
   - **Bootstrap Resampling**: Verified authentic. `docs/STATISTICS/bootstrap_resample_indices_b10000_n105.csv` contains a complete $10,000 \times 105$ resample matrix with SHA-256 `2aeb5c4176b5ef7e...`. Primary BCa confidence intervals match the matrix.
5. **Numerical Parity Defect Detected**:
   - `scripts/verify_numerical_parity.py` fails at Check 3 with `KeyError: 'Pratt W Statistic'` due to uncommitted column renaming (`Pratt W (Statistic T)`) and row addition in `tables/table06_pratt_wilcoxon_statistics.csv`.

---

## 2. Benchmark Result Directories Forensic Inventory

The table below catalogs all benchmark result directories discovered in `D:\my lab\LeakCheck_remote`:

| Directory Path | Git Tracking | Settings Hash | Random Seed | Designs Evaluated | $N_{\text{subj}}$ | $N_{\text{null}}$ | Status / Role |
|---|---|---|---|---|---|---|---|
| `benchmark_results/physionet_v1_1/` | **Tracked** (commit `e9d3405`) | `f9c6cf68` | `0` | D3, D1m, D1s, P1 | 105 | 10 | **AUTHORITATIVE BENCHMARK RUN** (consumed by tables, figures, tests) |
| `benchmark_results/physionet_v1_1/runs/f9c6cf68/` | **Tracked** (commit `e9d3405`) | `f9c6cf68` | `0` | D3, D1m, D1s, P1 | 105 | 10 | Run archive mirror for `physionet_v1_1` |
| `benchmark_results/physionet_v1_1_full_run/` | **Untracked** | `f8479ad5` | `42` | D1m, D1s, D3, P1 | 105 | 10 | Independent replication run (seed=42) |
| `benchmark_results/physionet_v1_1_full_run/runs/f8479ad5/` | **Untracked** | `f8479ad5` | `42` | D1m, D1s, D3, P1 | 105 | 10 | Run archive mirror for `physionet_v1_1_full_run` |
| `benchmark_results/physionet_v1_1_final100/` | **Untracked** | N/A | `42` | D1m, D1s, D3, P1 | 0 | 100 (spec) | **INCOMPLETE / NOT READY** (only settings.json exists) |
| `benchmark_results/physionet_v1/` | **Tracked** | N/A | `42` | D3, D1m, P1 | 105 | 199 | Historical V1.0 baseline (lacks D1s) |
| `archive/historical_benchmarks/physionet_v1_1_final/` | **Tracked** | `e4a2b05c` | `0` | D3, D1m, D1s, P1 | 105 | 0 | Archived historical sprint run |
| `archive/historical_benchmarks/physionet_v1_1_repaired/` | **Tracked** | `a0fe2e34` | `42` | D3, D1m, D1s, P1 | 105 | 0 | Archived historical sprint run |
| `archive/historical_benchmarks/physionet_v1_1_repaired/pilot/` | **Tracked** | `a0fe2e34` | `42` | D3, D1m, D1s, P1 | 3 (+4 exc) | 0 | Archived Gate 3 pilot run (S001, S002, S088) |

### Empirical Comparison Between the Two Completed 105-Subject Runs

Both `f9c6cf68` and `f8479ad5` evaluated all 105 valid participants across the same four designs using `CSP(n_components=4, reg='oas') + LDA`. The slight numerical differences stem exclusively from the pseudo-random generator seed governing random fold allocation in $D_{1m}$ and $D_{1s}$:

| Metric / Parameter | Authoritative: `physionet_v1_1` (`f9c6cf68`) | Replication: `physionet_v1_1_full_run` (`f8479ad5`) | Parity Status |
|---|---|---|---|
| **Random Seed** | `0` | `42` | Expected difference |
| **Execution Date** | 2026-11-19 21:03:46 | 2026-11-21 05:13:46 | Replication executed post-release |
| **Total Wall-Clock Time** | 3,388.32 s (~56.5 min) | 11,849.53 s (~3.29 hr) | Difference due to parallel job settings |
| **Evaluated Participants ($N$)** | 105 | 105 | **Exact match (100%)** |
| **Excluded Participants** | S044, S069, S086, S091 | S044, S069, S086, S091 | **Exact match (100%)** |
| **$D_{1m}$ vs $D_3$ Mean Diff** | **$-7.33\,\text{pp}$** | **$-5.52\,\text{pp}$** | Consistent negative bias (deflation) |
| **$D_{1s}$ vs $D_3$ Mean Diff** | **$-4.66\,\text{pp}$** | **$-5.36\,\text{pp}$** | Consistent negative bias (deflation) |
| **$P_1$ vs $D_3$ Mean Diff** | **$+22.31\,\text{pp}$** | **$+22.38\,\text{pp}$** | **Nearly identical optimistic inflation** |
| **$D_{1m}$ Cohen's $d_z$** | $-0.813$ | $-0.626$ | Large negative effect |
| **$D_{1s}$ Cohen's $d_z$** | $-0.535$ | $-0.623$ | Moderate-to-large negative effect |
| **$P_1$ Cohen's $d_z$** | $+1.653$ | $+1.593$ | Very large positive effect |
| **Consumed by Repo Scripts** | **YES** (`generate_tables.py`, `generate_figures.py`) | **NO** | `f9c6cf68` is authoritative |

---

## 3. Participant Flow and Cohort Reconciliation

### 3.1 Exhaustive Cohort Accounting

Every participant from the PhysioNet EEG Motor Movement/Imagery Database (EEGMMIDB; Goldberger et al., 2000) is accounted for empirically:

```
[Requested PhysioNet Cohort: N = 109 subjects (S001 - S109)]
                       │
                       ▼
    [Local Raw EDF Check: 109 / 109 present on disk]
    (327 EDF files: Runs 4, 8, 12 across all 109 subjects)
                       │
                       ▼
    [Stage 1: Preprocessing & Channel Quality Control]
    (clean_raw & build_epochs_full with max_bad_fraction = 0.15)
                       ├── S044 Excluded (12/64 bad channels = 18.75% > 15%)
                       ├── S069 Excluded (12/64 bad channels = 18.75% > 15%)
                       └── S091 Excluded (100% of trials dropped by 800 µV ceiling)
                       │
                       ▼
    [Preprocessed Cache Pool: N = 106 subjects cached in LeakCheck_Cache/physionet/]
                       │
                       ▼
    [Stage 2: Sample Size & Benchmark Eligibility Filtering]
    (min_trials = 30, min_per_run = 8, min_per_class = 10)
                       └── S086 Excluded (Retained 24 trials < 30; runs: 5, 4, 15)
                       │
                       ▼
    [Final Analyzed Benchmark Cohort: N = 105 participants (96.33% retention)]
    (Evaluated across D3_loro, D1m_matched_k, D1s_size_matched, P1_csp_on_all)
```

### 3.2 Forensic Audit of Excluded Participants

The file `excluded_or_failed_subjects.csv` in `benchmark_results/physionet_v1_1/` records the exact four exclusions:

```csv
dataset,subject,reason
physionet,44,Quality-control channel rejection >15% bad channels (12/64)
physionet,69,Quality-control channel rejection >15% bad channels (12/64)
physionet,86,Sample size threshold violation: 24 trials < min_trials 30
physionet,91,100% trials rejected by adaptive peak-to-peak amplitude ceiling (800 uV)
```

1. **Subject $\text{S044}$**:
   - Source Files: `S044R04.edf`, `S044R08.edf`, `S044R12.edf` ($2,555,616$ bytes each, 160.0 Hz).
   - Root Cause: `detect_bad_channels` in `src/emi/signal_utils.py` flagged 12 channels where variance/correlation z-scores exceeded 4.0. Because $12/64 = 18.75\% > 15\%$, processing halted to prevent invalid spherical spline interpolation.
2. **Subject $\text{S069}$**:
   - Source Files: `S069R04.edf`, `S069R08.edf`, `S069R12.edf` ($2,555,616$ bytes each, 160.0 Hz).
   - Root Cause: Identical to $\text{S044}$, 12 of 64 channels exceeded bad channel bounds ($18.75\% > 15\%$).
3. **Subject $\text{S091}$**:
   - Source Files: `S091R04.edf`, `S091R08.edf`, `S091R12.edf` ($2,555,616$ bytes each, 160.0 Hz).
   - Root Cause: Extreme movement/voltage artifacts ($> 800\,\mu\text{V}$) across all 45 epochs caused adaptive amplitude rejection to drop all trials ($0$ trials retained).
4. **Subject $\text{S086}$**:
   - Source Files: `S086R04.edf`, `S086R08.edf`, `S086R12.edf` ($2,555,616$ bytes each, 160.0 Hz).
   - Cache File: `D:\my lab\LeakCheck_Cache\physionet\sub-086_epochs.npz` (successfully generated).
   - Root Cause: Preprocessing retained 24 trials (13 left fist, 11 right fist). Breakdown: Run 4 = 5 trials, Run 8 = 4 trials, Run 12 = 15 trials. Benchmark runner rejects subjects with $< 30$ trials or $< 8$ trials per run because 3-fold leave-one-run-out cannot be reliably estimated.

### 3.3 Formal Refutation of Historical Draft Line 95 Claim

An uncorrected historical draft (`manuscript/V1_PhysioNet/manuscript.md`, line 95) erroneously claimed:
> *"Eligibility Exclusions: Exactly 4 participants were excluded strictly on documented technical grounds (missing run annotations in S088, corrupted sampling rate in S092, hardware synchronization failure in S100, and incomplete recording blocks in S104), leaving N = 105 intact participants."*

**Forensic Refutation**:
Empirical inspection of `subject_info.csv` and `inflation_by_subject.csv` in `benchmark_results/physionet_v1_1/` proves this historical text is completely false:

| Participant ID | Historical Claim | Empirical Status | Trials ($N$) | Sampling Rate ($f_s$) | $D_3$ Accuracy | $D_{1s}$ Accuracy | $P_1$ Accuracy | Net $P_1 - D_3$ Delta |
|---|---|---|---|---|---|---|---|---|
| **$\text{S088}$** | "missing run annotations" | **INCLUDED** | 56 | **128.0 Hz** | $51.79\%$ | $45.98\%$ | $64.29\%$ | $+12.50\,\text{pp}$ |
| **$\text{S092}$** | "corrupted sampling rate" | **INCLUDED** | 57 | **128.0 Hz** | $61.40\%$ | $64.74\%$ | $85.96\%$ | $+24.56\,\text{pp}$ |
| **$\text{S100}$** | "hardware sync failure" | **INCLUDED** | 36 | **128.0 Hz** | $61.11\%$ | $66.53\%$ | $86.11\%$ | $+25.00\,\text{pp}$ |
| **$\text{S104}$** | "incomplete blocks" | **INCLUDED** | 42 | **160.0 Hz** | $54.76\%$ | $57.50\%$ | $95.24\%$ | $+40.48\,\text{pp}$ |

All four participants were successfully analyzed and included in the headline $N = 105$ results. The sampling rate variation ($128$ Hz vs. $160$ Hz) was handled seamlessly by timepoint indexing ($t \times f_s$).

---

## 4. Null-Model and Bootstrap Evidence Forensic Audit

### 4.1 Null-Model Evidence Audit (Inventory: `Null_Evidence_Inventory.csv`)

The file `D:\my lab\LeakCheck_Audit_Exports\Null_Evidence_Inventory.csv` lists 30 files across `physionet_v1_1` (run `f9c6cf68`) and `physionet_v1_1_full_run` (run `f8479ad5`). Forensic inspection of these files reveals:

1. **Number of Null Repetitions ($N_{\text{null}}$)**:
   - In both runs, `settings.json` explicitly specifies:
     ```json
     "n_null": 10,
     "null_types": "perm,shift",
     "seed": 0
     ```
   - Each subject underwent exactly **10 within-run permutations** and **10 within-run circular shifts**.
2. **Empirical P-Value Resolution Defect**:
   - The unbiased empirical p-value estimator is:
     $$p_{\text{emp}} = \frac{\sum_{b=1}^{B} \mathbb{I}(s_{\text{null}, b} \ge s_{\text{observed}}) + 1}{B + 1}$$
   - With $B = 10$ resamples, the minimum possible p-value (when zero null draws exceed the observed score) is:
     $$p_{\min} = \frac{0 + 1}{10 + 1} = \frac{1}{11} \approx 0.090909$$
   - **Critical Integrity Implication**: It is mathematically impossible for any participant to achieve statistical significance at the standard $\alpha = 0.05$ threshold under $B=10$.
   - Any claim in manuscripts, tables, or figures asserting that individual subjects achieved $p < 0.05$ significance under V1.1 permutation or shift testing is unsupported by data.
3. **Audit Status of Null Analysis**:
   - The directory `benchmark_results/physionet_v1_1_final100/` was configured for $B=100$ null repetitions, but was never executed.
   - **FLAG**: Benchmark null-distribution testing at scale ($B \ge 100$) is **NOT READY**. Figures or tables reporting null-model p-values must either report the actual $B=10$ empirical values with their $p_{\min} \approx 0.0909$ bound or clearly state that large-sample null permutation testing remains to be performed.

### 4.2 Bootstrap Resampling Evidence Audit

1. **Matrix Storage & Provenance**:
   - File Path: `docs/STATISTICS/bootstrap_resample_indices_b10000_n105.csv`
   - File Size: $3,110,276$ bytes.
   - Cryptographic Checksum: `2aeb5c4176b5ef7e65447489b4a5bc86f0959be3d9d4106125ce155aea811ce7`.
   - The checksum exactly matches `docs/STATISTICS/bootstrap_resample_indices_b10000_n105.sha256`.
2. **Matrix Dimensions & Validity**:
   - Matrix shape: Exactly **10,000 rows** $\times$ **105 columns** (`header=None`).
   - Resampling indices: Minimum index = $0$, Maximum index = $104$.
   - Random Generator: Generated with deterministic seed = $42$.
3. **Table 7 Cross-Verification**:
   - Table 7 reports BCa bootstrap intervals for four contrasts:
     * $D_{1s} - D_3$: HL = $-4.78$ pp, 95% BCa CI: $[-6.44, -3.06]$ pp.
     * $D_{1m} - D_3$: HL = $-7.59$ pp, 95% BCa CI: $[-9.24, -5.79]$ pp.
     * $P_1 - D_3$: HL = $+22.22$ pp, 95% BCa CI: $[+19.65, +25.00]$ pp.
     * $D_{1m} - D_{1s}$: HL = $-2.76$ pp, 95% BCa CI: $[-3.39, -2.11]$ pp.
   - Independent verification using `src/emi/leakstats.py:bca_ci` on the 105 paired differences yields:
     * $D_{1m} - D_{1s}$: HL = $-2.7579$ pp, 95% BCa CI: $[-3.3889, -2.1111]$ pp, method = `BCa`.
   - **Code Debt Finding**: In `scripts/generate_tables.py` (lines 25540–25545), the CI for $D_{1m} - D_{1s}$ was hardcoded as `ci_l, ci_h = -3.39, -2.11` in an `else` branch rather than being looked up from an empirical table or computed dynamically. While the hardcoded numbers match the true BCa computation, hardcoding in table generation scripts is an integrity violation that should be replaced with dynamic computation.

---

## 5. Verification Script & Parity Audit

### 5.1 Verification Script Execution

The verification script `scripts/verify_numerical_parity.py` was executed directly against `benchmark_results/physionet_v1_1/`:

```powershell
& "D:\my lab\LeakCheck_remote\.venv\Scripts\python.exe" scripts/verify_numerical_parity.py
```

**Results by Check**:
- **CHECK 1 (Cohort Accounting)**: **PASSED**.
  * Requested = 109, Included = 105, Excluded = 4 (`S044`, `S069`, `S086`, `S091`).
  * Native sampling rates: 102 subjects @ 160.0 Hz, 3 subjects @ 128.0 Hz (`S088`, `S092`, `S100`).
- **CHECK 2 (Primary Statistical Recomputation)**: **PASSED**.
  * All mean differences, medians, Hodges-Lehmann shifts, Pratt Wilcoxon W/Z/p, Cohen's $d_z$, and TOST equivalence statistics match `inflation_table.csv` to within $10^{-4}$ tolerance.
- **CHECK 3 (Numerical Parity Across Tables)**: **FAILED (EXCEPTION)**.
  * Table 2: 100% bit-for-bit parity verified.
  * Table 4: 100% bit-for-bit parity verified.
  * Table 6: **CRASH** with `KeyError: 'Pratt W Statistic'`.

### 5.2 Root-Cause Analysis of Check 3 Failure

1. In Git commit `e9d3405`, `tables/table06_pratt_wilcoxon_statistics.csv` had 3 rows and column header `Pratt W Statistic`.
2. Unstaged edits in the working tree modified `scripts/generate_tables.py` to produce a 4-row table with expanded statistical headers: `Pratt W (Statistic T)`, `W+ (Pos Rank Sum)`, `W- (Neg Rank Sum)`, etc.
3. The parity verification script `scripts/verify_numerical_parity.py` was not updated to reflect this column header change, resulting in a `KeyError`.
4. Furthermore, line 230 of `verify_numerical_parity.py` uses:
   ```python
   d_key = "D1m_matched_k" if "D1m" in contrast else ("D1s_size_matched" if "D1s" in contrast else "P1_csp_on_all")
   ```
   This logic cannot handle the new contrast row `D1m vs. D1s (Trial Partition Confound)`, which contains both "D1m" and "D1s" and does not contrast against D3.

---

## 6. Audit Action Items & Recommendations

To maintain scientific integrity for the publication package:

1. **Shared Authoritative Benchmark Path**:
   - All figure scripts (`figures/scripts/generate_figures.py`, `scripts/generate_figures.py`) and table scripts (`scripts/generate_tables.py`) must point exclusively to `benchmark_results/physionet_v1_1/`.
   - `benchmark_results/physionet_v1_1_full_run/` should be documented as an independent validation artifact and never mixed into the primary results.
2. **Classification of Incomplete Analyses (NOT READY)**:
   - **$B=100$ or $B=1000$ Null Permutations**: Classify as **NOT READY**. Do not generate synthetic null p-values. In Table 12 and Figure 13, report only verified diagnostics and actual $B=10$ empirical null summaries.
   - **Figure 16 Radar Methodology Scores**: Classify as **REMOVE** per `ORIGINAL_REQUEST.md` (unsupported subjective scores).
3. **Cohort Accounting Standards**:
   - Figure 2 and Table 1 must report the verified empirical flow: 109 requested $\to$ 3 Stage 1 QC exclusions (`S044`, `S069`, `S091`) $\to$ 106 cached $\to$ 1 Stage 2 trial count exclusion (`S086`) $\to$ 105 evaluated.
   - Never use clinical CONSORT terminology (e.g., "allocated to intervention", "randomized") for observational BCI database processing.
4. **Repair `verify_numerical_parity.py` & `generate_tables.py`**:
   - Eliminate hardcoded `ci_l, ci_h = -3.39, -2.11` in `generate_tables.py`.
   - Update `verify_numerical_parity.py` to match the exact column names in the repaired tables.
