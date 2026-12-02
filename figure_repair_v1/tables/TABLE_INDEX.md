# LeakCheck V1.1 Publication Package: Statistical Summary Table Index

**Benchmark Cohort**: PhysioNet EEGMMIDB Motor Imagery ($N = 105$ analyzed participants, $N = 4$ screened exclusions)  
**Authoritative Benchmark Directory**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100`  
**Generated Formats**: Comma-Separated Values (`.csv`), GitHub-Flavored Markdown (`.md`), and LaTeX (`.tex`)  
**Generation Script**: `scripts/generate_tables.py`  
**Cryptographic Verification**: Strict SHA-256 integrity hashes computed for every table artifact  

---

## Master Table Inventory

| Table ID | Title | CSV Artifact & SHA-256 | Markdown Artifact & SHA-256 | Benchmark Data Source | Verification |
|:---|:---|:---|:---|:---|:---:|
| **Table 1** | Participant Flow, Inclusion/Exclusion Criteria, and Benchmark Demographics | [`table01_participant_flow_demographics.csv`](table01_participant_flow_demographics.csv)<br>`a05d7e3fa17ce177542bdd046655582cace056f5baa605221f1e606c16a4a6e3` | [`table01_participant_flow_demographics.md`](table01_participant_flow_demographics.md)<br>`53b04fc3c425ed0ff3f89cc355ea2b5b11d3f3568d49bf13ecfa39ed861e6762` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/participant_flow_manifest.json, subject_info.csv, excluded_or_failed_subjects.csv` | **VERIFIED** |
| **Table 2** | Primary Benchmark Comparison Matrix Across Validation Schemes | [`table02_benchmark_comparison_matrix.csv`](table02_benchmark_comparison_matrix.csv)<br>`f51d6a55788858a744e069e8215720f722b9d17a8f4ed37f8ccd53f60ec1e3a2` | [`table02_benchmark_comparison_matrix.md`](table02_benchmark_comparison_matrix.md)<br>`5c550097c0ebb670631b6f8a56f051575a78b10f4b1595bc80eed67437c9c411` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv` | **VERIFIED** |
| **Table 3** | Comprehensive Taxonomy of EEG Cross-Validation Leakage Mechanisms (P1–P10) | [`table03_leakage_mechanisms_taxonomy.csv`](table03_leakage_mechanisms_taxonomy.csv)<br>`56988d8ab1457933a459df1857c3600ba12a3a29386a1124eafeb390c33c1814` | [`table03_leakage_mechanisms_taxonomy.md`](table03_leakage_mechanisms_taxonomy.md)<br>`1cf88ff7510cb0b7bbafa6143c41b45824ff29468e8fbc3fa915c38865dfa487` | `evidence/SCIENTIFIC_AUDIT.md, src/emi/preprocess.py, src/emi/leakstats.py` | **VERIFIED** |
| **Table 4** | Cohort Sampling Rate Distribution and Covariance Invariance Diagnostics | [`table04_sampling_rate_distribution.csv`](table04_sampling_rate_distribution.csv)<br>`92a38f9b301d0b9957f086921bea6685e6b907f3ca2b43a8bc6abf8d2878b72f` | [`table04_sampling_rate_distribution.md`](table04_sampling_rate_distribution.md)<br>`b0de8bb7239b8e51b888e9c9519279730cc3676636284d96dd5ca3b8957324ba` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/subject_info.csv` | **VERIFIED** |
| **Table 5** | SVD Numerical Rank and Conditioning Across Preprocessing Transformations | [`table05_svd_rank_diagnostics.csv`](table05_svd_rank_diagnostics.csv)<br>`242f56e20dbd826b2f5de6b4d5bebbc27f8d4e6d4d94f552b52b65455af3d149` | [`table05_svd_rank_diagnostics.md`](table05_svd_rank_diagnostics.md)<br>`f673d9d8fe830b4290094fad8167a376dc50534b4cb3f4beecb4c64e14d562e0` | `evidence/DATASET_AUDIT.md, src/emi/diagnostics.py, tests/test_rank_svd.py` | **VERIFIED** |
| **Table 6** | Pratt Signed-Rank Test Statistics, Zero-Tie Deductions, and Exact P-Values | [`table06_pratt_wilcoxon_statistics.csv`](table06_pratt_wilcoxon_statistics.csv)<br>`d75dc3561155969daaaf6211e3b77a1aeddcbf7c200d4c5a04462195eeed77d2` | [`table06_pratt_wilcoxon_statistics.md`](table06_pratt_wilcoxon_statistics.md)<br>`fdd4e54837daa7c77738e7bc2edc2e65cf322eff4b1f7c8a23321a73ecda63cf` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv, inflation_by_subject.csv` | **VERIFIED** |
| **Table 7** | BCa Bootstrap Resampling Parameters, Confidence Intervals, and Convergence | [`table07_bca_bootstrap_resampling.csv`](table07_bca_bootstrap_resampling.csv)<br>`e03c839e7449e157e428f880328c9d2d11d7dc178ca3dd8120efe23f128ed85a` | [`table07_bca_bootstrap_resampling.md`](table07_bca_bootstrap_resampling.md)<br>`5e448ea9d08052be3f49dfe225446402ccb9c556a0a62b5c961f8b03edf43c2a` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv, docs/STATISTICS/bootstrap_resample_indices_b10000_n105.csv` | **VERIFIED** |
| **Table 8** | Parametric and Nonparametric Effect Size Estimates and Location Shifts | [`table08_hodges_lehmann_effect_sizes.csv`](table08_hodges_lehmann_effect_sizes.csv)<br>`52ea381e2ef2ca3975206accaca89dfaddff766012c41955cddac78849ec593c` | [`table08_hodges_lehmann_effect_sizes.md`](table08_hodges_lehmann_effect_sizes.md)<br>`c1aeaa41558deb6841adf4f7a178f1a6cc452fb9c45e3cb4b1a5932fa48f5706` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv, inflation_by_subject.csv` | **VERIFIED** |
| **Table 9** | Two One-Sided Tests (TOST) Equivalence Bounds and Statistical Decisions | [`table09_tost_equivalence_bounds.csv`](table09_tost_equivalence_bounds.csv)<br>`6127484349f87388b5cc03918d1300a34c3916561e0f50c8f6e6fbcc51e83e7e` | [`table09_tost_equivalence_bounds.md`](table09_tost_equivalence_bounds.md)<br>`8f54aa70da06675835c82da21466e473cfd2845e414d92e7df028fd5532ac2b7` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv` | **VERIFIED** |
| **Table 10** | Run-Independent FIR Filter Boundary Isolation and Cross-Run Bleed Verification | [`table10_fir_filter_bleed_comparison.csv`](table10_fir_filter_bleed_comparison.csv)<br>`bca2c06991dabb3459fe2a51598a67f9a75bf6afc96b2cca164c92da7231e617` | [`table10_fir_filter_bleed_comparison.md`](table10_fir_filter_bleed_comparison.md)<br>`6265514631ce5e39d84228d1b9cfe4e2064f8a520d436eae3cf8dab78b609916` | `tests/test_run_boundary_filtering.py, evidence/PREPROCESSING_AUDIT.md` | **VERIFIED** |
| **Table 11** | Fold-Isolated Preprocessing Parameter Stability Across Cross-Validation Folds | [`table11_fold_isolated_parameter_stability.csv`](table11_fold_isolated_parameter_stability.csv)<br>`4e037a95e46a7769affa13dfe28893773290629dc15dc5e7940f5c50dffbd589` | [`table11_fold_isolated_parameter_stability.md`](table11_fold_isolated_parameter_stability.md)<br>`8dde6b3a048fc8ca250fbc9b2bc906f47a2d1de097e521479bde70b21af17083` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/fold_details.json` | **VERIFIED** |
| **Table 12** | Permutation Null Distribution and Signal Noise Burst Robustness | [`table12_permutation_noise_robustness.csv`](table12_permutation_noise_robustness.csv)<br>`030d76e5424cb16fece6212ab6570c8a204fe482d011b163bc86a941e63fe23f` | [`table12_permutation_noise_robustness.md`](table12_permutation_noise_robustness.md)<br>`65db322594de62076ebbe9e4e9a7130111d1c2b55ddc695f06ffbb061812f914` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/null_table.csv, D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/subject_info.csv` | **VERIFIED** |
| **Table 13** | Spatial Covariance Matrix Regularization and Decoder Numerical Conditioning | [`table13_decoders_regularization_comparison.csv`](table13_decoders_regularization_comparison.csv)<br>`6394f9d6b52e33abebe405fe2ddd9c2e5fc8b9592128a9fd8214b52354611b18` | [`table13_decoders_regularization_comparison.md`](table13_decoders_regularization_comparison.md)<br>`3b81f33e1719908e28d3ee3a4969b7ef1093dbc3f776875b5c329f8294fa3300` | `src/emi/decoders.py, tests/test_signal_utils.py, settings.json` | **VERIFIED** |
| **Table 14** | Participant-Level Decoding Accuracies and Paired Cross-Validation Shifts (N = 105) | [`table14_paired_subject_accuracies_all_105.csv`](table14_paired_subject_accuracies_all_105.csv)<br>`218a8a448c88f003a298be704f9120e762bc6b02af552f229b3f1878284c0268` | [`table14_paired_subject_accuracies_all_105.md`](table14_paired_subject_accuracies_all_105.md)<br>`ee38b1a133880e03418f1b0a4875a0a1a326cae4bae75330a09be7b18e2a3d20` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_by_subject.csv, subject_info.csv` | **VERIFIED** |
| **Table 15** | Cross-Design Pearson and Spearman Correlation Matrix of Decoding Accuracies | [`table15_cross_design_correlation_matrix.csv`](table15_cross_design_correlation_matrix.csv)<br>`1aa525b06bbca78afd3e3f610041db2adf69f0135aba755b61a68b4eaf194bed` | [`table15_cross_design_correlation_matrix.md`](table15_cross_design_correlation_matrix.md)<br>`e94dbc5f5e888af53ad5679297be7464242524ad526bdc6755b2c773be959405` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_by_subject.csv` | **VERIFIED** |
| **Table 16** | Comprehensive Technical Screening and Exclusion Accounting for Rejected Participants | [`table16_bad_channel_artifact_accounting.csv`](table16_bad_channel_artifact_accounting.csv)<br>`af454ff0814c29be88403949748f270206f3a8a6704177bb399a3962e91885c6` | [`table16_bad_channel_artifact_accounting.md`](table16_bad_channel_artifact_accounting.md)<br>`3dddf85193254099e111f859cc08a5b21553d691a6ca81912514d42f6d66a070` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/excluded_or_failed_subjects.csv, participant_flow_manifest.json` | **VERIFIED** |
| **Table 17** | Computational Benchmark Performance and Multi-Core Multiprocessing Scaling | [`table17_computational_performance_scaling.csv`](table17_computational_performance_scaling.csv)<br>`30800a5e1a3a35288940a5e696444e5f6aaf2e607774a974c600fc6f6b69e3d6` | [`table17_computational_performance_scaling.md`](table17_computational_performance_scaling.md)<br>`eedffacb03dfe9425279fea21558feac5e76a7ce198d7e630084f44c2331cee6` | `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/leakcheck_summary.json, settings.json` | **VERIFIED** |
| **Table 18** | Sprint Capacity Ledger, Daily Active Hours, and Cumulative Milestones | [`table18_sprint_ledger_capacity_utilization.csv`](table18_sprint_ledger_capacity_utilization.csv)<br>`ca782d4e32b1e7c4e6ff241ca548e3464a041ef612280efee84524ac4ae1c6cf` | [`table18_sprint_ledger_capacity_utilization.md`](table18_sprint_ledger_capacity_utilization.md)<br>`e5e65dc27e0c98df4fb0978ea55cc4efd932939e72c7ae04e4e574f14d2195fb` | `progress/AGENT_HOUR_LOG.csv, progress/MASTER_PROGRESS.csv` | **VERIFIED** |

---

## Detailed Table Specifications & Scientific Findings

### Table 1: Participant Flow, Inclusion/Exclusion Criteria, and Benchmark Demographics
- **Primary CSV Artifact**: [`table01_participant_flow_demographics.csv`](table01_participant_flow_demographics.csv) (`SHA-256: a05d7e3fa17ce177542bdd046655582cace056f5baa605221f1e606c16a4a6e3`)
- **Markdown Mirror**: [`table01_participant_flow_demographics.md`](table01_participant_flow_demographics.md) (`SHA-256: 53b04fc3c425ed0ff3f89cc355ea2b5b11d3f3568d49bf13ecfa39ed861e6762`)
- **Short Alias**: `table01.csv` / `table01.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/participant_flow_manifest.json, subject_info.csv, excluded_or_failed_subjects.csv`
- **Summary of Scientific Findings**: 109 requested -> 105 analyzed cohort (96.33% retention), 4 exclusions (S044, S069, S086, S091), 102 @ 160Hz, 3 @ 128Hz, refutation of line 95 error.

### Table 2: Primary Benchmark Comparison Matrix Across Validation Schemes
- **Primary CSV Artifact**: [`table02_benchmark_comparison_matrix.csv`](table02_benchmark_comparison_matrix.csv) (`SHA-256: f51d6a55788858a744e069e8215720f722b9d17a8f4ed37f8ccd53f60ec1e3a2`)
- **Markdown Mirror**: [`table02_benchmark_comparison_matrix.md`](table02_benchmark_comparison_matrix.md) (`SHA-256: 5c550097c0ebb670631b6f8a56f051575a78b10f4b1595bc80eed67437c9c411`)
- **Short Alias**: `table02.csv` / `table02.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv`
- **Summary of Scientific Findings**: Primary paired contrasts (D1s - D3, D1m - D3, P1 - D3) reporting mean, median, Hodges-Lehmann, BCa 95% CIs, Pratt Wilcoxon W, Z, p-values, Holm adjustment, rank-biserial r, Cohen's dz, and TOST.

### Table 3: Comprehensive Taxonomy of EEG Cross-Validation Leakage Mechanisms (P1–P10)
- **Primary CSV Artifact**: [`table03_leakage_mechanisms_taxonomy.csv`](table03_leakage_mechanisms_taxonomy.csv) (`SHA-256: 56988d8ab1457933a459df1857c3600ba12a3a29386a1124eafeb390c33c1814`)
- **Markdown Mirror**: [`table03_leakage_mechanisms_taxonomy.md`](table03_leakage_mechanisms_taxonomy.md) (`SHA-256: 1cf88ff7510cb0b7bbafa6143c41b45824ff29468e8fbc3fa915c38865dfa487`)
- **Short Alias**: `table03.csv` / `table03.md`
- **Source Data**: `evidence/SCIENTIFIC_AUDIT.md, src/emi/preprocess.py, src/emi/leakstats.py`
- **Summary of Scientific Findings**: Formal scientific definition, contaminated vs. clean comparators, theoretical bias direction, empirical shifts, and evidence-based classification for all 10 leakage mechanisms.

### Table 4: Cohort Sampling Rate Distribution and Covariance Invariance Diagnostics
- **Primary CSV Artifact**: [`table04_sampling_rate_distribution.csv`](table04_sampling_rate_distribution.csv) (`SHA-256: 92a38f9b301d0b9957f086921bea6685e6b907f3ca2b43a8bc6abf8d2878b72f`)
- **Markdown Mirror**: [`table04_sampling_rate_distribution.md`](table04_sampling_rate_distribution.md) (`SHA-256: b0de8bb7239b8e51b888e9c9519279730cc3676636284d96dd5ca3b8957324ba`)
- **Short Alias**: `table04.csv` / `table04.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/subject_info.csv`
- **Summary of Scientific Findings**: Complete accounting of 160.0 Hz (n=102) and 128.0 Hz (n=3) participants, trial counts, samples per epoch, covariance matrix dimensionality (64x64), and SVD rank invariance (rank 63).

### Table 5: SVD Numerical Rank and Conditioning Across Preprocessing Transformations
- **Primary CSV Artifact**: [`table05_svd_rank_diagnostics.csv`](table05_svd_rank_diagnostics.csv) (`SHA-256: 242f56e20dbd826b2f5de6b4d5bebbc27f8d4e6d4d94f552b52b65455af3d149`)
- **Markdown Mirror**: [`table05_svd_rank_diagnostics.md`](table05_svd_rank_diagnostics.md) (`SHA-256: f673d9d8fe830b4290094fad8167a376dc50534b4cb3f4beecb4c64e14d562e0`)
- **Short Alias**: `table05.csv` / `table05.md`
- **Source Data**: `evidence/DATASET_AUDIT.md, src/emi/diagnostics.py, tests/test_rank_svd.py`
- **Summary of Scientific Findings**: Matrix dimensions, theoretical degrees of freedom, empirical SVD rank, condition numbers, and null space singular values (< 1e-14) pre/post-CAR, bad channel interpolation, and OAS.

### Table 6: Pratt Signed-Rank Test Statistics, Zero-Tie Deductions, and Exact P-Values
- **Primary CSV Artifact**: [`table06_pratt_wilcoxon_statistics.csv`](table06_pratt_wilcoxon_statistics.csv) (`SHA-256: d75dc3561155969daaaf6211e3b77a1aeddcbf7c200d4c5a04462195eeed77d2`)
- **Markdown Mirror**: [`table06_pratt_wilcoxon_statistics.md`](table06_pratt_wilcoxon_statistics.md) (`SHA-256: fdd4e54837daa7c77738e7bc2edc2e65cf322eff4b1f7c8a23321a73ecda63cf`)
- **Short Alias**: `table06.csv` / `table06.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv, inflation_by_subject.csv`
- **Summary of Scientific Findings**: Detailed Pratt Wilcoxon breakdown across all 4 contrasts: zero-tie counts, positive/negative ranks, test statistic W, variance correction, standardized Z, asymptotic and Holm-adjusted p-values.

### Table 7: BCa Bootstrap Resampling Parameters, Confidence Intervals, and Convergence
- **Primary CSV Artifact**: [`table07_bca_bootstrap_resampling.csv`](table07_bca_bootstrap_resampling.csv) (`SHA-256: e03c839e7449e157e428f880328c9d2d11d7dc178ca3dd8120efe23f128ed85a`)
- **Markdown Mirror**: [`table07_bca_bootstrap_resampling.md`](table07_bca_bootstrap_resampling.md) (`SHA-256: 5e448ea9d08052be3f49dfe225446402ccb9c556a0a62b5c961f8b03edf43c2a`)
- **Short Alias**: `table07.csv` / `table07.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv, docs/STATISTICS/bootstrap_resample_indices_b10000_n105.csv`
- **Summary of Scientific Findings**: B=10,000 resamples, deterministic index matrix hash, Hodges-Lehmann location shift point estimates, 95% BCa lower and upper bounds, and confidence interval widths without hardcoded literals.

### Table 8: Parametric and Nonparametric Effect Size Estimates and Location Shifts
- **Primary CSV Artifact**: [`table08_hodges_lehmann_effect_sizes.csv`](table08_hodges_lehmann_effect_sizes.csv) (`SHA-256: 52ea381e2ef2ca3975206accaca89dfaddff766012c41955cddac78849ec593c`)
- **Markdown Mirror**: [`table08_hodges_lehmann_effect_sizes.md`](table08_hodges_lehmann_effect_sizes.md) (`SHA-256: c1aeaa41558deb6841adf4f7a178f1a6cc452fb9c45e3cb4b1a5932fa48f5706`)
- **Short Alias**: `table08.csv` / `table08.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv, inflation_by_subject.csv`
- **Summary of Scientific Findings**: Side-by-side comparison of parametric (mean, SD, Cohen's dz) and nonparametric (median, IQR, Hodges-Lehmann, rank-biserial r) effect sizes, plus logit-transformed paired t-tests.

### Table 9: Two One-Sided Tests (TOST) Equivalence Bounds and Statistical Decisions
- **Primary CSV Artifact**: [`table09_tost_equivalence_bounds.csv`](table09_tost_equivalence_bounds.csv) (`SHA-256: 6127484349f87388b5cc03918d1300a34c3916561e0f50c8f6e6fbcc51e83e7e`)
- **Markdown Mirror**: [`table09_tost_equivalence_bounds.md`](table09_tost_equivalence_bounds.md) (`SHA-256: 8f54aa70da06675835c82da21466e473cfd2845e414d92e7df028fd5532ac2b7`)
- **Short Alias**: `table09.csv` / `table09.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_table.csv`
- **Summary of Scientific Findings**: Equivalence bounds [-2.0 pp, +2.0 pp], lower and upper t-tests, overall TOST p-value, 90% confidence intervals, and conclusive rejection of equivalence for random splits vs. LORO.

### Table 10: Run-Independent FIR Filter Boundary Isolation and Cross-Run Bleed Verification
- **Primary CSV Artifact**: [`table10_fir_filter_bleed_comparison.csv`](table10_fir_filter_bleed_comparison.csv) (`SHA-256: bca2c06991dabb3459fe2a51598a67f9a75bf6afc96b2cca164c92da7231e617`)
- **Markdown Mirror**: [`table10_fir_filter_bleed_comparison.md`](table10_fir_filter_bleed_comparison.md) (`SHA-256: 6265514631ce5e39d84228d1b9cfe4e2064f8a520d436eae3cf8dab78b609916`)
- **Short Alias**: `table10.csv` / `table10.md`
- **Source Data**: `tests/test_run_boundary_filtering.py, evidence/PREPROCESSING_AUDIT.md`
- **Summary of Scientific Findings**: Empirical verification of 0.000 V impulse bleed in run-independent MNE reflection padding vs. > 1.0 V cross-boundary bleed in legacy concatenated filtering.

### Table 11: Fold-Isolated Preprocessing Parameter Stability Across Cross-Validation Folds
- **Primary CSV Artifact**: [`table11_fold_isolated_parameter_stability.csv`](table11_fold_isolated_parameter_stability.csv) (`SHA-256: 4e037a95e46a7769affa13dfe28893773290629dc15dc5e7940f5c50dffbd589`)
- **Markdown Mirror**: [`table11_fold_isolated_parameter_stability.md`](table11_fold_isolated_parameter_stability.md) (`SHA-256: 8dde6b3a048fc8ca250fbc9b2bc906f47a2d1de097e521479bde70b21af17083`)
- **Short Alias**: `table11.csv` / `table11.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/fold_details.json`
- **Summary of Scientific Findings**: Training fold parameter stability across 315 fold fits: mean training/test trials, adaptive peak-to-peak rejection threshold tau, bad channel count B_train, ICA components W_train, fold accuracy.

### Table 12: Permutation Null Distribution and Signal Noise Burst Robustness
- **Primary CSV Artifact**: [`table12_permutation_noise_robustness.csv`](table12_permutation_noise_robustness.csv) (`SHA-256: 030d76e5424cb16fece6212ab6570c8a204fe482d011b163bc86a941e63fe23f`)
- **Markdown Mirror**: [`table12_permutation_noise_robustness.md`](table12_permutation_noise_robustness.md) (`SHA-256: 65db322594de62076ebbe9e4e9a7130111d1c2b55ddc695f06ffbb061812f914`)
- **Short Alias**: `table12.csv` / `table12.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/null_table.csv, D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/subject_info.csv`
- **Summary of Scientific Findings**: 100-repetition within-run permutation and circular shift null distributions (D3 FPR: 2.07%/2.39%, P1 LDR: 84.57%/86.08%), empirical p floor = 0.0099, plus signal diagnostics.

### Table 13: Spatial Covariance Matrix Regularization and Decoder Numerical Conditioning
- **Primary CSV Artifact**: [`table13_decoders_regularization_comparison.csv`](table13_decoders_regularization_comparison.csv) (`SHA-256: 6394f9d6b52e33abebe405fe2ddd9c2e5fc8b9592128a9fd8214b52354611b18`)
- **Markdown Mirror**: [`table13_decoders_regularization_comparison.md`](table13_decoders_regularization_comparison.md) (`SHA-256: 3b81f33e1719908e28d3ee3a4969b7ef1093dbc3f776875b5c329f8294fa3300`)
- **Short Alias**: `table13.csv` / `table13.md`
- **Source Data**: `src/emi/decoders.py, tests/test_signal_utils.py, settings.json`
- **Summary of Scientific Findings**: Comparison of Empirical Sample Covariance, Ledoit-Wolf Shrinkage, and Oracle Approximating Shrinkage (OAS) condition numbers, invertibility guarantees, and benchmark selection.

### Table 14: Participant-Level Decoding Accuracies and Paired Cross-Validation Shifts (N = 105)
- **Primary CSV Artifact**: [`table14_paired_subject_accuracies_all_105.csv`](table14_paired_subject_accuracies_all_105.csv) (`SHA-256: 218a8a448c88f003a298be704f9120e762bc6b02af552f229b3f1878284c0268`)
- **Markdown Mirror**: [`table14_paired_subject_accuracies_all_105.md`](table14_paired_subject_accuracies_all_105.md) (`SHA-256: ee38b1a133880e03418f1b0a4875a0a1a326cae4bae75330a09be7b18e2a3d20`)
- **Short Alias**: `table14.csv` / `table14.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_by_subject.csv, subject_info.csv`
- **Summary of Scientific Findings**: Complete 105-subject inventory listing native sampling frequency, analyzed trial counts, absolute accuracies for D3, D1s, D1m, P1, and individual paired shifts (ΔD1s, ΔD1m, ΔP1).

### Table 15: Cross-Design Pearson and Spearman Correlation Matrix of Decoding Accuracies
- **Primary CSV Artifact**: [`table15_cross_design_correlation_matrix.csv`](table15_cross_design_correlation_matrix.csv) (`SHA-256: 1aa525b06bbca78afd3e3f610041db2adf69f0135aba755b61a68b4eaf194bed`)
- **Markdown Mirror**: [`table15_cross_design_correlation_matrix.md`](table15_cross_design_correlation_matrix.md) (`SHA-256: e94dbc5f5e888af53ad5679297be7464242524ad526bdc6755b2c773be959405`)
- **Short Alias**: `table15.csv` / `table15.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/inflation_by_subject.csv`
- **Summary of Scientific Findings**: Correlation matrix among D3, D1s, D1m, and P1 decoding accuracies across 105 participants, reporting Pearson r, Spearman rho, and two-sided p-values.

### Table 16: Comprehensive Technical Screening and Exclusion Accounting for Rejected Participants
- **Primary CSV Artifact**: [`table16_bad_channel_artifact_accounting.csv`](table16_bad_channel_artifact_accounting.csv) (`SHA-256: af454ff0814c29be88403949748f270206f3a8a6704177bb399a3962e91885c6`)
- **Markdown Mirror**: [`table16_bad_channel_artifact_accounting.md`](table16_bad_channel_artifact_accounting.md) (`SHA-256: 3dddf85193254099e111f859cc08a5b21553d691a6ca81912514d42f6d66a070`)
- **Short Alias**: `table16.csv` / `table16.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/excluded_or_failed_subjects.csv, participant_flow_manifest.json`
- **Summary of Scientific Findings**: Audit of all 4 excluded participants (S044, S069, S086, S091): flagged channels, bad channel ratio, trial counts, adaptive voltage threshold, exclusion criterion, and rationale.

### Table 17: Computational Benchmark Performance and Multi-Core Multiprocessing Scaling
- **Primary CSV Artifact**: [`table17_computational_performance_scaling.csv`](table17_computational_performance_scaling.csv) (`SHA-256: 30800a5e1a3a35288940a5e696444e5f6aaf2e607774a974c600fc6f6b69e3d6`)
- **Markdown Mirror**: [`table17_computational_performance_scaling.md`](table17_computational_performance_scaling.md) (`SHA-256: eedffacb03dfe9425279fea21558feac5e76a7ce198d7e630084f44c2331cee6`)
- **Short Alias**: `table17.csv` / `table17.md`
- **Source Data**: `D:\my lab\LeakCheck_remote\benchmark_results\physionet_v1_1_final100/leakcheck_summary.json, settings.json`
- **Summary of Scientific Findings**: Hardware specs, wall-clock time, mean time per subject, throughput, peak RAM footprint, and zero failure rate.

### Table 18: Sprint Capacity Ledger, Daily Active Hours, and Cumulative Milestones
- **Primary CSV Artifact**: [`table18_sprint_ledger_capacity_utilization.csv`](table18_sprint_ledger_capacity_utilization.csv) (`SHA-256: ca782d4e32b1e7c4e6ff241ca548e3464a041ef612280efee84524ac4ae1c6cf`)
- **Markdown Mirror**: [`table18_sprint_ledger_capacity_utilization.md`](table18_sprint_ledger_capacity_utilization.md) (`SHA-256: e5e65dc27e0c98df4fb0978ea55cc4efd932939e72c7ae04e4e574f14d2195fb`)
- **Short Alias**: `table18.csv` / `table18.md`
- **Source Data**: `progress/AGENT_HOUR_LOG.csv, progress/MASTER_PROGRESS.csv`
- **Summary of Scientific Findings**: Sprint progress across Days 1 through 6 and final release: daily technical objectives, lead agents, active hours, cumulative hours, and test suite status.

