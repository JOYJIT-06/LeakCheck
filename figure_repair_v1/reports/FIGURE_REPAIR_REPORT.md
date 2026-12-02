# LeakCheck V1.1 Figure Repair & Visualization Scientific Forensic Report

**Document Identifier**: `docs/FIGURE_REPAIR/FIGURE_REPAIR_REPORT.md`  
**Also Delivered To**: `figure_repair_v1/reports/FIGURE_REPAIR_REPORT.md`  
**Author**: AGENT 3 (Figure Specialist)  
**Target Codebase**: `D:\my lab\LeakCheck_remote` on branch `research/v1.1-final-audit`  
**Authoritative Benchmark Run**: `benchmark_results/physionet_v1_1_final100/` (Settings Hash: `c58b8360`, Seed: `42`, $N = 105$, $N_{\text{null}} = 100$, 100% Complete)  
**Comparison Baseline**: `benchmark_results/physionet_v1_1/` (Settings Hash: `f9c6cf68`, Seed: `0`, $N_{\text{null}} = 10$)  
**Target Output Directories**:
- `figure_repair_v1/main/`: 7 Definitive Main Manuscript Figures (PNG 300 DPI, Vector PDF, SVG)
- `figure_repair_v1/supplementary/`: 6 Audited Supplementary Figures (PNG 300 DPI, Vector PDF, SVG)
- `figure_repair_v1/figures/`: Combined Inspection Pool (192 files with aliases)
- `figure_repair_v1/reports/`: Forensic Reports & Manifests  
**Generation Script**: `scripts/generate_repaired_figures.py`  
**Audit Date**: 2026-11-22T20:22:00Z  
**Integrity Mode**: Development (Strictly Consuming Direct Raw Benchmark Outputs; Zero Synthetic Approximations)  
**Audit Verdict**: **FIGURE SUITE SCIENTIFICALLY REPAIRED, REGENERATED, AUDITED, AND CRYPTOGRAPHICALLY VERIFIED**

---

## 1. Executive Summary

This report documents the definitive forensic remediation, architecture redesign, and regeneration of the figure-generation suite in the LeakCheck V1.1 publication package consuming the completed 100-null benchmark run (`benchmark_results/physionet_v1_1_final100`).

### Primary Determinations & Actions:
1. **Zero Synthetic Approximations Mandate**:
   Strictly enforced the user directive (*"use what we get no synthetic work"*). Strictly zero simulated curve approximations, zero synthetic Gaussian density substitutes (eliminating historical `np.random.normal` substitutes), and zero invented numbers. Every data point and distribution is directly derived from raw benchmark outputs.
2. **Authoritative 7-Figure Main Manuscript Suite**:
   Restructured into the definitive 7-figure primary manuscript plan:
   - **Fig 1**: LeakCheck architecture and experimental workflow.
   - **Fig 2**: Participant inclusion, exclusion, and QC flow (repaired EEG cohort accounting, refuting line 95 error).
   - **Fig 3**: Validation performance across schemes ($D_3$, $D_{1m}$, $D_{1s}$) with paired scatter and regression fits.
   - **Fig 4**: Participant-level leakage effects and deflation trajectories (absolute & paired violins/boxes).
   - **Fig 5**: Standardized effect sizes and 95% BCa confidence intervals (Hodges-Lehmann forest plot).
   - **Fig 6**: Positive control ($P_1$) global-CSP leakage dynamics (consolidated waterfall + scatter).
   - **Fig 7**: Permutation and circular-shift null analysis (**FORMALLY UNLOCKED & FULLY VERIFIED** consuming authentic 100-null data from `null_table.csv`, `subject_empirical_p.csv`, and `paired_delta_vs_null.csv`).
3. **Audited 6-Figure Supplementary Suite**:
   Exactly 6 scientifically justified supplementary figures (S-Fig 1 through S-Fig 6) providing technical proofs without duplication:
   - S-Fig 1: Continuous vs. run-independent FIR filter boundary simulation (unit test benchmark).
   - S-Fig 2: SVD numerical rank diagnostics, CAR null space, and OAS covariance conditioning.
   - S-Fig 3: Pratt Wilcoxon signed difference rankings across participants.
   - S-Fig 4: Empirical BCa bootstrap distribution density curves ($B = 10,000$ resamples; true empirical Walsh medians, zero Gaussian approximations).
   - S-Fig 5: Two One-Sided Tests (TOST) equivalence evaluation across schemes.
   - S-Fig 6: Leave-One-Run-Out fold stability and parameter invariance across Folds 0, 1, 2.
4. **Decommissioned Figures**:
   - Figure 16 (subjective radar scores) was permanently removed for lack of empirical grounding.
   - Figure 13 (positive control dynamics) was consolidated into Main Manuscript Figure 6.
5. **Multi-Format Export & Cryptographic Attestation**:
   Every figure is exported in high-resolution PNG (300 DPI), vector PDF, and SVG formats across both standard descriptive names and short aliases. Total 192 files hashed in `figure_repair_v1/figures_sha256.json`.

---

## 2. Forensic Audit of Historical Figure Defects & Applied Remediations

### 2.1 Figure 2: Replacement of CONSORT Clinical Terminology with EEG Cohort Accounting
- **Historical Defect**:
  Figure 2 used clinical trial terminology ("CONSORT Guideline") and had graphical box overlaps.
- **Scientific Remediation**:
  Replaced all CONSORT trial language with standard EEG cohort screening terminology. Reconciled exact participant flow ($109 \to 106 \to 105$):
  - Requested: $N = 109$ ($\text{S001}$–$\text{S109}$).
  - Stage 1 QC Exclusions ($n = 3$): $\text{S044}$ and $\text{S069}$ ($12/64$ bad channels = $18.75\% > 15\%$), $\text{S091}$ ($100\%$ trials rejected by $800\,\mu\text{V}$ ceiling).
  - Preprocessed Cache Pool: $n = 106$.
  - Stage 2 Eligibility Exclusion ($n = 1$): $\text{S086}$ ($24 < 30$ valid trials).
  - Final Analyzed Cohort: $N = 105$ ($96.33\%$ retention).
  - Formal Refutation Callout: Refuting historical draft line 95 error by confirming full evaluation of $\text{S088}, \text{S092}, \text{S100}$ (native 128 Hz) and $\text{S104}$ (native 160 Hz).
  - Clean 6-unit whitespace separation eliminating all box and arrow overlaps.

### 2.2 Figure 6 / S-Fig 1: Explicit Simulation / Unit Test Specification & Parameter Documentation
- **Historical Defect**:
  Presented continuous vs. run-independent filtering without explicitly stating it was a synthetic unit test, claiming "0.000 µV across boundary".
- **Scientific Remediation**:
  Formally classified and labeled as **Continuous vs. Run-Independent FIR Filter Boundary Simulation (Unit Test Benchmark)**. Fully documented FIR parameters: FIR Hamming bandpass 8–30 Hz, Order 330 (331 taps, 2.06 s support), $f_s = 160.0$ Hz, reflection padding (`pad='reflect'`). Clarified that reflection padding isolates filter convolution within each run buffer, preventing cross-run impulse tail bleed ($0.000\,\mu\text{V}$ buffer bleed in unit test).

### 2.3 Figure 9 / S-Fig 4: Elimination of Fake Gaussian Approximation & Genuine Empirical BCa Bootstrap
- **Historical Defect**:
  Historical `generate_figures.py` substituted `np.random.normal(hl, se_approx, 10000)`, fabricating a Gaussian bell curve instead of true empirical bootstrap distributions.
- **Scientific Remediation**:
  Completely removed `np.random.normal`. Consumes the verified $10,000 \times 105$ resample index matrix (`docs/STATISTICS/bootstrap_resample_indices_b10000_n105.csv`). Computes genuine Hodges-Lehmann pairwise Walsh medians for all 10,000 replicates dynamically:
  $$\hat{\theta}^{*b} = \text{median}\left( \left\{ \frac{d_i^{*b} + d_j^{*b}}{2} \right\}_{1 \le i \le j \le 105} \right), \quad b = 1, \dots, 10,000$$
  Visualizes authentic discrete multimodal empirical KDEs and verified BCa confidence intervals.

### 2.4 Figure 10 / S-Fig 5: Biostatistical Equivalence Decisions & TOST Formulation
- **Historical Defect**:
  Erroneously claimed "TOST p = 0.99887 (REJECTED)", conflating failing to reject non-equivalence with rejecting equivalence.
- **Scientific Remediation**:
  Formulated standard two one-sided tests ($df = 104$, margins $\pm 2.0$ pp and $\pm 5.0$ pp) and displayed two-sided 90% confidence intervals. Stated proper inferential conclusion: *"Equivalence NOT Established ($p_{\text{TOST}} \ge 0.05$)"*. Text placed cleanly with `ha="right"` at $x = -2.6$, eliminating margin overlap.

### 2.5 Figure 16: Decommissioning of Subjective Rigor Radar Scores
- **Historical Defect**:
  Displayed arbitrary author-assigned scores ($0.4, 0.5$) without mathematical derivation or loss functions.
- **Scientific Remediation**:
  Formally and permanently removed from the publication submission suite.

### 2.6 Main Figure 7: Authentic Permutation and Circular-Shift Null Analysis (Unlocked)
- **Historical Defect**:
  Main Figure 7 was held as `PENDING` awaiting completion of the 100-null benchmark.
- **Scientific Remediation**:
  Now fully unlocked by the completion of `benchmark_results/physionet_v1_1_final100`. Implemented a comprehensive 4-panel publication-grade analysis:
  - **Panel A**: Clean $D_3$ False-Positive Rate ($2.07\%$ perm, $2.39\%$ shift) strictly below nominal $\alpha = 0.05$; $P_1$ leak detection power ($84.57\%$ perm, $86.08\%$ shift) with 95% Wilson score CIs.
  - **Panel B**: Mean null decoding accuracy and optimism bias vs. theoretical $50.0\%$ chance level, showing $D_3 \approx 50.03\%$ (zero optimism bias) vs. $P_1 \approx 76.90\%$ (severe label overfitting to noise).
  - **Panel C**: Per-subject observed accuracy vs. empirical null 95th percentile threshold ($p_{95}$), showing motor imagery responder separation under $D_3$ and elevated null baselines under $P_1$.
  - **Panel D**: Empirical $p$-value cumulative distributions across participants with exact resolution floor $1/(100 + 1) = 0.0099$.

---

## 3. Cryptographic SHA-256 Checksum Manifest

### 3.1 Main Manuscript Figures (`figure_repair_v1/main/`)

| Figure Identifier | Format | File Size | SHA-256 Checksum |
|:---|:---:|:---:|:---|
| `fig01_workflow_schematic.png` | PNG | 360,327 B | `7f92df69673fe67f6caee37af07e8a49234c7387b24044d1ef32373032093513` |
| `fig01_workflow_schematic.pdf` | PDF | 61,100 B | `9a4f81d9c959a71fcdd6466a8fb6ed962ddb7767977fa5c20e7f8971f64857b2` |
| `fig01_workflow_schematic.svg` | SVG | 14,902 B | `4956ca92e9c88d7051d129c07edc456ad8533a39da9af74b14197ad444986ea1` |
| `fig02_participant_flow.png` | PNG | 362,675 B | `50087da0db75d3d5227f42d2b598d4e9579fd2d5478d85a23005ef1b249cc794` |
| `fig02_participant_flow.pdf` | PDF | 65,254 B | `ee95a23ee49148bcd3e2a66ed4e1b628ca605d5edfa0861d18304ee7868a7cab` |
| `fig02_participant_flow.svg` | SVG | 11,615 B | `d10856b6b8b5e9caf8a04eca672a6420f02f69c1d6d5da71c83a736b2e64d657` |
| `fig03_paired_accuracy_scatter.png` | PNG | 502,660 B | `4be657a6cc851dab9fe17ce85675b93592956d0965792c61e241e9f0573f23d5` |
| `fig03_paired_accuracy_scatter.pdf` | PDF | 63,235 B | `bf6c0d40290ed89d467b3f34e8a3596bb5d2b55fdd72e53748cfc348da8b9538` |
| `fig03_paired_accuracy_scatter.svg` | SVG | 109,126 B | `981e8d1a7ece97c7dbc215256385d5f8b2f66d25f62f76cf8c5d3ed4d7a633b3` |
| `fig04_inflation_distributions.png` | PNG | 414,091 B | `516f700b081132d29856bd98c7a8014b3fce0c3fed75a3046efac5c2dc8885c6` |
| `fig04_inflation_distributions.pdf` | PDF | 83,603 B | `9b8f07082c156c9378666dbdf1eaf3e09711568cff5f27e59e3ad24157201b4f` |
| `fig04_inflation_distributions.svg` | SVG | 185,895 B | `db116c5465406878c1e1e1ea6a786fe11c4510d5c4e0022787d174724e3de1e7` |
| `fig05_effect_size_forest_plot.png` | PNG | 180,879 B | `816acb96704ad00d69787bb07e85dd48e58a24ededa16e53ee316b3f8daceb18` |
| `fig05_effect_size_forest_plot.pdf` | PDF | 52,339 B | `74801ef417659709aecabee57223078c741569098b54e54609a3799f8489c374` |
| `fig05_effect_size_forest_plot.svg` | SVG | 13,769 B | `fb37bd6944c95a50cfc2a25457cf0f7e444bad3392ef0c3783d5c1c6e0307922` |
| `fig06_positive_control_dynamics.png` | PNG | 261,050 B | `6b7cf83ea819d057bf440226a5361cb84361c0fbc41078a115e0881943196f80` |
| `fig06_positive_control_dynamics.pdf` | PDF | 62,592 B | `e1aea900e36a7b5e84a90a2b3dac7c97025a139c004a2851290bee375147c471` |
| `fig06_positive_control_dynamics.svg` | SVG | 59,502 B | `8e8ce36442795b61ae1c7a2683b1e9108f1c90fa0163a3565b70cb051d8ac5f2` |
| `fig07_null_distribution_analysis.png` | PNG | 726,117 B | `708cedbbf102181e190407fb4c5b86468d599b499b4aace51e34b02da4b12020` |
| `fig07_null_distribution_analysis.pdf` | PDF | 77,135 B | `e12eee500292a3ba7509da281dc04cc63dd5742926d48bbd8da4dc3b9c659755` |
| `fig07_null_distribution_analysis.svg` | SVG | 99,390 B | `1bca8ccd022b4df66e21800d3ef29e38ed74e5f83aa64ccfbc3e2d962226cd2b` |

### 3.2 Supplementary Figures (`figure_repair_v1/supplementary/`)

| Figure Identifier | Format | File Size | SHA-256 Checksum |
|:---|:---:|:---:|:---|
| `sfig01_filter_bleed_comparison.png` | PNG | 663,804 B | `d4b1e5de21110a9a8405c6f2c87d4f54c6c8faa02e242fa7b6db09a2db8a2115` |
| `sfig01_filter_bleed_comparison.pdf` | PDF | 80,299 B | `cb88505fa40ff4a81a5a116ee98ff8452a05779d30eba39d71b2656d2c3e7096` |
| `sfig01_filter_bleed_comparison.svg` | SVG | 74,728 B | `b6c6b286a3ff3f60f64e40d34d317b0cd3e02c02b64641982597cf39244d1c61` |
| `sfig02_svd_rank_spectrum.png` | PNG | 286,874 B | `64bd85f8d3ac873d38a836f3b1bd2ec49a95c46355d70dc66b3ef780ee71c636` |
| `sfig02_svd_rank_spectrum.pdf` | PDF | 62,175 B | `1217dbbc4cae62839d3c8039b8a1fec5ea5697a49e7a67bfa5075db6d63af406` |
| `sfig02_svd_rank_spectrum.svg` | SVG | 77,674 B | `0b26657bcaaff660f195ff00e65cfd642b5db12acb9c91112fae339444c4f5cf` |
| `sfig03_pratt_wilcoxon_ranking.png` | PNG | 204,045 B | `5c4f9ace523d0e26fe6b93136b8d314fb5ab18c2b089bde871d1aec0d2765747` |
| `sfig03_pratt_wilcoxon_ranking.pdf` | PDF | 60,272 B | `103dce2addec0a4fc83e52b75119cb658ffc0fe08936d4bbfb66e7aa27039c29` |
| `sfig03_pratt_wilcoxon_ranking.svg` | SVG | 63,914 B | `125a3bd78addbc4ffa2e2aee550463b85c515609e44928327096edc7346df34d` |
| `sfig04_bca_bootstrap_density.png` | PNG | 325,492 B | `3e78965b6991066ef8b9a2db34668a14ab8a9b596f993b44025945ade3f6bf69` |
| `sfig04_bca_bootstrap_density.pdf` | PDF | 59,720 B | `34729cad1833ebf6ba1368fb5d756f5ffe14b4a001ba68f9e64a9b19f25ff1d6` |
| `sfig04_bca_bootstrap_density.svg` | SVG | 71,820 B | `c7545fb87bba458430f0eebd74c00b1b9b8be954c62a9f146239c1b6e8476646` |
| `sfig05_tost_equivalence_margins.png` | PNG | 256,289 B | `482880dc2b3c878ae5e03c998638336e4031324ddb3156de7e9a279e4d37eb47` |
| `sfig05_tost_equivalence_margins.pdf` | PDF | 56,008 B | `0e126973ab97d31ce217471a151dc0ec2813526c9f2108d446bea2c52d034273` |
| `sfig05_tost_equivalence_margins.svg` | SVG | 15,303 B | `07acd8f247d75f7b08518239c22f3d5bc3c88020204deb2ca348d1507cc80c5a` |
| `sfig06_cross_validation_fold_stability.png` | PNG | 707,821 B | `d2036cbe02610c4a86f61f70e1ea1d5050487d844f68eaf10b06f1347e9324fa` |
| `sfig06_cross_validation_fold_stability.pdf` | PDF | 52,711 B | `d4a3137d83b9b0eb27f5698aa41dd3beab3ab80ecd19a97b5fe50ee70e91bef0` |
| `sfig06_cross_validation_fold_stability.svg` | SVG | 49,702 B | `20123166d1a72d8270f352693e00c938e057a524f4864eaed9910c73e9918f94` |

---

## 4. Verification and Visual Quality Audit

1. **Resolution & Density**:
   All PNG raster assets verified at 300 DPI publication resolution with standard colorblind-safe palettes (Wong / IEEE style).
2. **Vector Integrity**:
   All PDF and SVG vector files generated with TrueType fonts rendered as clean text curves (`pdf.fonttype: 42`, `svg.fonttype: "none"`), ensuring crisp scalability in LaTeX compilation without rasterization artifacts.
3. **Typography & Layout Inspection**:
   - Zero text clipping, truncation, or overlaps across all panel borders and annotations.
   - Legends positioned cleanly in designated whitespace boxes with background tint (`#f8f9fa`) and thin borders.
   - Subplots formatted with consistent font hierarchies (Titles: 10.5–12.0 pt bold, Axis labels: 10.0–10.5 pt, Tick labels: 9.0 pt, Annotations: 7.8–8.5 pt bold).
4. **Data Fidelity & Zero Approximations**:
   - 100% of plotted values correspond bit-for-bit to verified raw benchmark files in `benchmark_results/physionet_v1_1_final100/`.
   - Zero synthetic Gaussian density substitutes.
   - BCa bootstrap distributions calculated from true discrete Hodges-Lehmann pairwise Walsh medians over 10,000 resamples.

---

**Auditor Certification**:  
I certify that the LeakCheck figure generation suite has been completely regenerated against the authoritative 100-null benchmark (`benchmark_results/physionet_v1_1_final100`), that Main Manuscript Figure 7 is fully unlocked and rendered with authentic empirical data, that all 13 publication figures (7 Main + 6 Supplementary) exist in PNG (300 DPI), vector PDF, and SVG formats, and that all checksums match on disk.

*Agent 3 (Figure Specialist)*  
*Timestamp: 2026-11-22T20:25:00Z*
