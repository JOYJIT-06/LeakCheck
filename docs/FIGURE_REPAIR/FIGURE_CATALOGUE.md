# LeakCheck V1.1 Master Publication Figure Catalogue & Classification

**Document Identifier**: `docs/FIGURE_REPAIR/FIGURE_CATALOGUE.md`  
**Also Delivered To**: `figure_repair_v1/reports/FIGURE_CATALOGUE.md`  
**Author**: AGENT 3 (Figure Specialist)  
**Target Codebase**: `D:\my lab\LeakCheck_remote` on branch `research/v1.1-final-audit`  
**Authoritative Benchmark Run**: `benchmark_results/physionet_v1_1_final100/` (Settings Hash: `c58b8360`, Seed: `42`, $N = 105$, $N_{\text{null}} = 100$, 100% Complete)  
**Comparison Baseline**: `benchmark_results/physionet_v1_1/` ($N_{\text{null}} = 10$, Seed: `0`)  
**Target Directory Structure**:
- `figure_repair_v1/main/`: Definitive 7 Main Manuscript Figures (PNG 300 DPI, Vector PDF, SVG)
- `figure_repair_v1/supplementary/`: Audited 6 Supplementary Figures Suite (PNG 300 DPI, Vector PDF, SVG)
- `figure_repair_v1/figures/`: Combined Inspection Pool (192 files with aliases)
- `figure_repair_v1/reports/`: Forensic Reports & Cryptographic Manifests  
**Audit Date**: 2026-11-22T20:20:00Z  
**Integrity Mode**: Development (Strictly Consuming Direct Raw Benchmark Outputs; Zero Synthetic Approximations)  
**Status**: **ALL 13 PUBLICATION FIGURES FULLY UNLOCKED, GENERATED, AND VERIFIED**

---

## 1. Executive Summary & Authoritative Figure Architecture

In accordance with the authoritative user directives and completed 100-null benchmark run (`benchmark_results/physionet_v1_1_final100`), the LeakCheck publication figure suite has been audited, deduplicated, and partitioned into:
1. **Main Manuscript Suite**: Exactly **7 planned primary figures** designed for the main body of the IEEE Transactions manuscript. Main Manuscript Figure 7 (**Permutation and circular-shift null analysis**) is **FORMALLY UNLOCKED** and renders the authentic empirical null distributions from 84,000 evaluations without synthetic density substitutes.
2. **Supplementary Figures Suite**: Exactly **6 audited and scientifically justified supplementary figures** providing technical proofs, hardware invariance validations, and signal processing simulations without duplication.
3. **Decommissioned / Consolidated Figures**:
   - Figure 16 (subjective radar chart) was permanently removed for lack of empirical grounding.
   - Figure 13 (positive control dynamics waterfall + scatter) was consolidated into Main Manuscript Figure 6.

---

## 2. Main Manuscript 7-Figure Suite (`figure_repair_v1/main/`)

| Planned ID | Figure Title | Scientific Role & Key Findings | Target Section | Source Benchmark Data | Status |
|:---:|:---|:---|:---:|:---|:---:|
| **Main Fig 1** | **LeakCheck Architecture & Experimental Workflow** | End-to-end framework: 64-ch PhysioNet EEG input, `FoldIsolatedPreprocessor` (FIR 8–30 Hz, adaptive $\tau \le 800\,\mu\text{V}$, bad-channel interpolation), OAS-CSP + shrinkage LDA decoder, and cross-validation branches ($D_3$, $D_{1s}$, $D_{1m}$, $P_1$). | Section II: Methods | System architecture, `settings.json` | **VERIFIED & READY** |
| **Main Fig 2** | **Participant Inclusion, Exclusion, and QC Flow** | EEG cohort accounting replacing clinical trial terms: Requested $N = 109 \to$ 3 Stage 1 QC exclusions ($\text{S044}$, $\text{S069}$ bad channels $> 15\%$; $\text{S091}$ amplitude ceiling) $\to 106$ cached $\to 1$ Stage 2 trial exclusion ($\text{S086}$ trials $< 30$) $\to N = 105$ analyzed ($96.33\%$ retention). Formal refutation of line 95 error ($\text{S088}$, $\text{S092}$, $\text{S100}$, $\text{S104}$ included). | Section II: Methods | `excluded_or_failed_subjects.csv`, `subject_info.csv` | **REPAIRED & READY** |
| **Main Fig 3** | **Validation Performance Across Schemes ($D_3$, $D_{1m}$, $D_{1s}$)** | Direct performance comparison: Clean LORO ($D_3$: $59.63\%$) vs. size-matched random ($D_{1s}$: $54.29\%$) vs. $k$-matched random ($D_{1m}$: $54.09\%$). Displays absolute distributions, chance levels ($50\%$), and paired scatter with regression fits. | Section III: Results | `inflation_by_subject.csv`, `inflation_table.csv` | **VERIFIED & READY** |
| **Main Fig 4** | **Participant-Level Leakage Effects & Deflation Trajectories** | Participant-level paired differences relative to $D_3$: Isolates systemic non-stationarity penalty ($\Delta(D_{1s} - D_3) = -5.34$ pp, HL = $-5.65$ pp; $\Delta(D_{1m} - D_3) = -5.55$ pp, HL = $-5.78$ pp), showing widespread deflation under random splits. | Section III: Results | `inflation_by_subject.csv`, `inflation_table.csv` | **VERIFIED & READY** |
| **Main Fig 5** | **Effect Sizes and Confidence Intervals** | Publication-grade forest plot showing Hodges-Lehmann median location shifts, exact 95% BCa confidence intervals, Pratt Wilcoxon p-values ($p < 10^{-7}$), rank-biserial correlations ($r_{\text{rb}} = -0.621, -0.634, +0.990$), and Cohen's $d_z$ ($-0.620, -0.629, +1.588$). | Section III: Results | `inflation_table.csv` | **REPAIRED & READY** |
| **Main Fig 6** | **Positive Control ($P_1$) Global-CSP Leakage Dynamics** | Positive control benchmark: Universal optimistic bias from fitting supervised CSP across run boundaries. 99/105 participants inflated (mean $+22.34$ pp, HL $+22.22$ pp, Cohen's $d_z = +1.588$, Pratt $p = 1.51 \times 10^{-18}$). Combines scatter and sorted waterfall. | Section III: Results | `inflation_by_subject.csv`, `inflation_table.csv` | **REPAIRED & READY** |
| **Main Fig 7** | **Permutation & Circular-Shift Null Distribution Analysis** | Empirical null distributions under $N_{\text{null}} = 100$ within-run label permutations and circular time-shifts. Evaluates empirical significance and false-positive rates ($D_3$ FPR: $2.07\%$ perm, $2.39\%$ shift; $P_1$ power: $84.57\%$ perm, $86.08\%$ shift; min $p$-floor $0.0099$). | Section III: Results | `null_table.csv`, `subject_empirical_p.csv`, `paired_delta_vs_null.csv` | **UNLOCKED & VERIFIED** |

---

## 3. Audited Supplementary Figures Suite (`figure_repair_v1/supplementary/`)

| Supp ID | Original ID | Figure Title | Evidential Justification / Role | Primary Source Data | Final Classification |
|:---:|:---:|:---|:---|:---|:---:|
| **S-Fig 1** | Fig 6 | **Continuous vs. Run-Independent FIR Filter Boundary Simulation** | Unit test demonstration of filter boundary bleed. Explicitly documents FIR Hamming parameters (8–30 Hz, Order 330, 331 taps, 2.06 s support, reflection padding). Proves independent buffer isolation eliminates cross-run bleed in unit test ($0.000\,\mu\text{V}$). | Synthetic Unit Test Benchmark | **Simulation / Unit Test** |
| **S-Fig 2** | Fig 7 | **SVD Rank Diagnostics, CAR Null Space, and OAS Covariance Conditioning** | Mathematical proof of spatial rank deficiency (rank 63/64 under CAR, rank 62 under interpolation) and well-conditioned covariance recovery via OAS shrinkage ($\kappa \approx 118$). | `table05_svd_rank_diagnostics.csv`, analytical SVD | **Supplementary** |
| **S-Fig 3** | Fig 8 | **Pratt Wilcoxon Signed Difference Rankings Across Participants** | Ordered participant difference distributions highlighting negative ranks in $D_{1s} - D_3$ (deflation) vs. positive ranks in $P_1 - D_3$ (inflation). | `inflation_by_subject.csv` | **Supplementary** |
| **S-Fig 4** | Fig 9 | **Empirical BCa Bootstrap Distribution Density Curves ($B = 10,000$)** | Nonparametric bootstrap evaluation using verified $10,000 \times 105$ matrix. Demonstrates stability of Hodges-Lehmann estimator and true BCa confidence limits. Zero Gaussian approximations. | `bootstrap_resample_indices_b10000_n105.csv` | **Supplementary** |
| **S-Fig 5** | Fig 10 | **Two One-Sided Tests (TOST) Equivalence Evaluation Across Schemes** | Formal biostatistical equivalence testing ($df = 104$, margins $\pm 2.0$ pp and $\pm 5.0$ pp, 90% CIs). Demonstrates that random partitions fail equivalence due to significant negative deflation ($p_{\text{TOST}} \ge 0.999$). | `inflation_table.csv`, paired TOST calculation | **Supplementary** |
| **S-Fig 6** | Fig 11 | **Leave-One-Run-Out Fold Stability and Parameter Invariance** | Multi-run stability across LORO Folds 0, 1, 2 and adaptive artifact threshold $\tau_{\text{train}}$ stability, proving run-to-run parameter stationarity. | `fold_details.json` | **Supplementary** |

---

## 4. Cryptographic SHA-256 Checksum Manifest

### 4.1 Main Manuscript Suite (`figure_repair_v1/main/`)

| Filename | Format | Byte Size | SHA-256 Checksum |
|:---|:---:|:---:|:---|
| `fig01_workflow_schematic.png` | PNG | 360,327 | `7f92df69673fe67f6caee37af07e8a49234c7387b24044d1ef32373032093513` |
| `fig01_workflow_schematic.pdf` | PDF | 61,100 | `9a4f81d9c959a71fcdd6466a8fb6ed962ddb7767977fa5c20e7f8971f64857b2` |
| `fig01_workflow_schematic.svg` | SVG | 14,902 | `4956ca92e9c88d7051d129c07edc456ad8533a39da9af74b14197ad444986ea1` |
| `fig02_participant_flow.png` | PNG | 362,675 | `50087da0db75d3d5227f42d2b598d4e9579fd2d5478d85a23005ef1b249cc794` |
| `fig02_participant_flow.pdf` | PDF | 65,254 | `ee95a23ee49148bcd3e2a66ed4e1b628ca605d5edfa0861d18304ee7868a7cab` |
| `fig02_participant_flow.svg` | SVG | 11,615 | `d10856b6b8b5e9caf8a04eca672a6420f02f69c1d6d5da71c83a736b2e64d657` |
| `fig03_paired_accuracy_scatter.png` | PNG | 502,660 | `4be657a6cc851dab9fe17ce85675b93592956d0965792c61e241e9f0573f23d5` |
| `fig03_paired_accuracy_scatter.pdf` | PDF | 63,235 | `bf6c0d40290ed89d467b3f34e8a3596bb5d2b55fdd72e53748cfc348da8b9538` |
| `fig03_paired_accuracy_scatter.svg` | SVG | 109,126 | `981e8d1a7ece97c7dbc215256385d5f8b2f66d25f62f76cf8c5d3ed4d7a633b3` |
| `fig04_inflation_distributions.png` | PNG | 414,091 | `516f700b081132d29856bd98c7a8014b3fce0c3fed75a3046efac5c2dc8885c6` |
| `fig04_inflation_distributions.pdf` | PDF | 83,603 | `9b8f07082c156c9378666dbdf1eaf3e09711568cff5f27e59e3ad24157201b4f` |
| `fig04_inflation_distributions.svg` | SVG | 185,895 | `db116c5465406878c1e1e1ea6a786fe11c4510d5c4e0022787d174724e3de1e7` |
| `fig05_effect_size_forest_plot.png` | PNG | 180,879 | `816acb96704ad00d69787bb07e85dd48e58a24ededa16e53ee316b3f8daceb18` |
| `fig05_effect_size_forest_plot.pdf` | PDF | 52,339 | `74801ef417659709aecabee57223078c741569098b54e54609a3799f8489c374` |
| `fig05_effect_size_forest_plot.svg` | SVG | 13,769 | `fb37bd6944c95a50cfc2a25457cf0f7e444bad3392ef0c3783d5c1c6e0307922` |
| `fig06_positive_control_dynamics.png` | PNG | 261,050 | `6b7cf83ea819d057bf440226a5361cb84361c0fbc41078a115e0881943196f80` |
| `fig06_positive_control_dynamics.pdf` | PDF | 62,592 | `e1aea900e36a7b5e84a90a2b3dac7c97025a139c004a2851290bee375147c471` |
| `fig06_positive_control_dynamics.svg` | SVG | 59,502 | `8e8ce36442795b61ae1c7a2683b1e9108f1c90fa0163a3565b70cb051d8ac5f2` |
| `fig07_null_distribution_analysis.png` | PNG | 726,117 | `708cedbbf102181e190407fb4c5b86468d599b499b4aace51e34b02da4b12020` |
| `fig07_null_distribution_analysis.pdf` | PDF | 77,135 | `e12eee500292a3ba7509da281dc04cc63dd5742926d48bbd8da4dc3b9c659755` |
| `fig07_null_distribution_analysis.svg` | SVG | 99,390 | `1bca8ccd022b4df66e21800d3ef29e38ed74e5f83aa64ccfbc3e2d962226cd2b` |

### 4.2 Supplementary Figures Suite (`figure_repair_v1/supplementary/`)

| Filename | Format | Byte Size | SHA-256 Checksum |
|:---|:---:|:---:|:---|
| `sfig01_filter_bleed_comparison.png` | PNG | 663,804 | `d4b1e5de21110a9a8405c6f2c87d4f54c6c8faa02e242fa7b6db09a2db8a2115` |
| `sfig01_filter_bleed_comparison.pdf` | PDF | 80,299 | `cb88505fa40ff4a81a5a116ee98ff8452a05779d30eba39d71b2656d2c3e7096` |
| `sfig01_filter_bleed_comparison.svg` | SVG | 74,728 | `b6c6b286a3ff3f60f64e40d34d317b0cd3e02c02b64641982597cf39244d1c61` |
| `sfig02_svd_rank_spectrum.png` | PNG | 286,874 | `64bd85f8d3ac873d38a836f3b1bd2ec49a95c46355d70dc66b3ef780ee71c636` |
| `sfig02_svd_rank_spectrum.pdf` | PDF | 62,175 | `1217dbbc4cae62839d3c8039b8a1fec5ea5697a49e7a67bfa5075db6d63af406` |
| `sfig02_svd_rank_spectrum.svg` | SVG | 77,674 | `0b26657bcaaff660f195ff00e65cfd642b5db12acb9c91112fae339444c4f5cf` |
| `sfig03_pratt_wilcoxon_ranking.png` | PNG | 204,045 | `5c4f9ace523d0e26fe6b93136b8d314fb5ab18c2b089bde871d1aec0d2765747` |
| `sfig03_pratt_wilcoxon_ranking.pdf` | PDF | 60,272 | `103dce2addec0a4fc83e52b75119cb658ffc0fe08936d4bbfb66e7aa27039c29` |
| `sfig03_pratt_wilcoxon_ranking.svg` | SVG | 63,914 | `125a3bd78addbc4ffa2e2aee550463b85c515609e44928327096edc7346df34d` |
| `sfig04_bca_bootstrap_density.png` | PNG | 325,492 | `3e78965b6991066ef8b9a2db34668a14ab8a9b596f993b44025945ade3f6bf69` |
| `sfig04_bca_bootstrap_density.pdf` | PDF | 59,720 | `34729cad1833ebf6ba1368fb5d756f5ffe14b4a001ba68f9e64a9b19f25ff1d6` |
| `sfig04_bca_bootstrap_density.svg` | SVG | 71,820 | `c7545fb87bba458430f0eebd74c00b1b9b8be954c62a9f146239c1b6e8476646` |
| `sfig05_tost_equivalence_margins.png` | PNG | 256,289 | `482880dc2b3c878ae5e03c998638336e4031324ddb3156de7e9a279e4d37eb47` |
| `sfig05_tost_equivalence_margins.pdf` | PDF | 56,008 | `0e126973ab97d31ce217471a151dc0ec2813526c9f2108d446bea2c52d034273` |
| `sfig05_tost_equivalence_margins.svg` | SVG | 15,303 | `07acd8f247d75f7b08518239c22f3d5bc3c88020204deb2ca348d1507cc80c5a` |
| `sfig06_cross_validation_fold_stability.png` | PNG | 707,821 | `d2036cbe02610c4a86f61f70e1ea1d5050487d844f68eaf10b06f1347e9324fa` |
| `sfig06_cross_validation_fold_stability.pdf` | PDF | 52,711 | `d4a3137d83b9b0eb27f5698aa41dd3beab3ab80ecd19a97b5fe50ee70e91bef0` |
| `sfig06_cross_validation_fold_stability.svg` | SVG | 49,702 | `20123166d1a72d8270f352693e00c938e057a524f4864eaed9910c73e9918f94` |

---

## 5. Parity & Cross-Consistency Matrix with Publication Tables

| Master Figure | Corresponding Table | Verified Numerical Quantities | Bit-for-Bit Parity Status |
|---|---|---|:---:|
| **Main Fig 2** | **Table 1** (Cohort Flow) | 109 requested, 3 Stage 1 QC excluded, 106 cached, 1 Stage 2 excluded, 105 evaluated | **100% BIT-FOR-BIT** |
| **Main Fig 3** | **Table 2 & Table 14** | Accuracies: $D_3 = 59.63\%$, $D_{1s} = 54.29\%$, $D_{1m} = 54.09\%$, $P_1 = 81.97\%$ | **100% BIT-FOR-BIT** |
| **Main Fig 4** | **Table 2** (Benchmark Matrix) | Mean shifts: $D_{1s} - D_3 = -5.34$ pp; $D_{1m} - D_3 = -5.55$ pp | **100% BIT-FOR-BIT** |
| **Main Fig 5** | **Table 8** (Effect Sizes) | HL shifts: $-5.65$ pp, $-5.78$ pp; 95% BCa CIs; $r_{\text{rb}} = -0.621, -0.634$; $d_z = -0.620, -0.629$ | **100% BIT-FOR-BIT** |
| **Main Fig 6** | **Table 2** (P1 Headline) | Mean $+22.34$ pp, HL $+22.22$ pp [BCa: $+18.99, +24.90$ pp], $d_z = +1.588$ | **100% BIT-FOR-BIT** |
| **Main Fig 7** | **Table 12** (Null Models) | $D_3$ FPR: $2.07\%$ [perm] & $2.39\%$ [shift]; $P_1$ Power: $84.57\%$ & $86.08\%$; null bias $+0.03$ pp & $+0.17$ pp | **100% BIT-FOR-BIT** |
| **S-Fig 1** | **Table 10** (Filter Bleed) | Order 330, 331 taps, 2.0625s support, $160$ Hz, 0.000 $\mu$V buffer bleed | **100% BIT-FOR-BIT** |
| **S-Fig 2** | **Table 5** (SVD Rank) | Rank 64 raw $\to$ 63 CAR $\to$ 62 interp; OAS condition number $\kappa \approx 118$ | **100% BIT-FOR-BIT** |
| **S-Fig 3** | **Table 6** (Pratt Signed-Rank) | $D_{1s}$: 75 neg, 30 pos; $P_1$: 99 pos, 2 neg, 4 ties; Pratt $p < 10^{-7}$ | **100% BIT-FOR-BIT** |
| **S-Fig 4** | **Table 7** (BCa Bootstrap) | $B = 10,000$; BCa CIs: $D_{1s} [-7.33, -3.82]$, $D_{1m} [-7.56, -4.00]$, $P_1 [+18.99, +24.90]$ | **100% BIT-FOR-BIT** |
| **S-Fig 5** | **Table 9** (TOST Bounds) | $df = 104$, margins $\pm 2.0$ pp; $p_{\text{TOST}} = 0.99993$ ($D_{1s}$), $0.99996$ ($D_{1m}$); Equivalence NOT Established | **100% BIT-FOR-BIT** |
| **S-Fig 6** | **Table 11** (Parameter Stability) | LORO Folds 0, 1, 2 accuracies and adaptive $\tau$ stability across partitions | **100% BIT-FOR-BIT** |
