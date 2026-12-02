# LeakCheck (v1.1)

A reproducible benchmarking and audit toolkit for detecting data leakage and evaluating cross-validation integrity in electroencephalography (EEG) brain-computer interfaces.

---

## What LeakCheck Investigates

In machine learning workflows for EEG decoding, two distinct phenomena are often conflated under the label of validation bias:

1. **Supervised Feature Extraction Leakage**: Fitting supervised spatial filters such as Common Spatial Patterns (CSP) across an entire dataset before cross-validation splitting. This leaks held-out trial labels directly into the feature space, producing artificial accuracy inflation.
2. **Partitioning in Non-Stationary Recordings**: Choosing between run-held-out validation (holding out independent recording blocks) and random trial shuffling across pooled runs. Because sensor impedance drifts, cognitive fatigue, and spatial non-stationarities evolve across recording blocks, randomly pooling trials alters the operational generalization target, introducing systematic performance discrepancies.

LeakCheck provides an auditing framework to dissociate supervised filter contamination from cross-validation partitioning effects.

---

## Validation Schemes Evaluated

LeakCheck benchmarks four cross-validation schemes on multi-run motor imagery datasets:

* **`D3_loro` (Leave-One-Run-Out)**: The operational reference. Completely isolates physical recording blocks (such as Runs 4, 8, and 12 in the PhysioNet motor imagery protocol), testing the model on independent runs recorded at later time points.
* **`D1s_size_matched` (Size- and Class-Matched Random Partition)**: 20-repeat random trial partition that pools all runs but constrains every fold to match the exact training and testing sample counts and class balance of `D3_loro`. This isolates partitioning structure from training set size effects.
* **`D1m_matched_k` (Matched-$k$ Random Partition)**: 5-repeat 3-fold stratified random trial split across pooled runs, matching the fold count ($k=3$) of Leave-One-Run-Out.
* **`P1_csp_on_all` (Supervised Contamination Positive Control)**: Supervised CSP filters fitted globally across all runs and labels prior to cross-validation splitting. This establishes an empirical ceiling for leakage-induced performance inflation.

---

## Benchmark Findings on the PhysioNet Cohort

Evaluated across an audited cohort of 105 participants from the PhysioNet Motor Movement/Imagery Database (4,663 evaluated trials):

* **Severe Optimistic Inflation from Supervised Leakage ($P_1$)**: Fitting CSP globally inflates decoding accuracy by **+22.34 percentage points** ($59.63\%$ to $81.97\%$), with a Hodges-Lehmann location shift of **+22.22 percentage points** ($p = 1.51 \times 10^{-18}$, paired Cohen's $d_z = +1.588$).
* **Paradoxical Deflation from Random Trial Splitting ($D_{1s}$)**: Conventional random trial shuffling does not inflate performance. In within-subject run-structured motor imagery, random pooling causes systematic performance deflation of **-5.34 percentage points**, with a Hodges-Lehmann shift of **-5.65 percentage points** ($p = 3.40 \times 10^{-8}$, paired Cohen's $d_z = -0.620$). Randomly shuffling trials scatters inter-run non-stationarities across folds, corrupting covariance estimation.
* **Failure of Equivalence**: Two One-Sided Tests (TOST) against practical equivalence bounds of $\pm 2.0$ percentage points decisively reject equivalence ($p_{\text{TOST}} = 0.99993$). Random splitting is not an interchangeable substitute for run-held-out evaluation.
* **Null Model Benchmark**: Across an authentic 100-repetition null model benchmark (84,000 decoding runs), Leave-One-Run-Out validation controls false positive rates at **2.07%** under label permutation and **2.39%** under circular time-shifting. In contrast, leaky pipelines flag spurious signals in **84.57%** of null runs.

---

## Installation

LeakCheck requires **Python >= 3.10**.

Clone the repository and install in editable mode:

```bash
git clone https://github.com/JOYJIT-06/LeakCheck.git
cd LeakCheck
git checkout research/v1.1-final-audit
python -m pip install -e .
```

To install development and testing dependencies:

```bash
python -m pip install -e ".[dev]"
```

Or install dependencies directly from `requirements.txt`:

```bash
python -m pip install -r requirements.txt
```

---

## Quickstart Demonstration

Run a self-contained demonstration on synthetic 3-run motor imagery data with zero dataset downloads required:

```bash
python scripts/quickstart_demo.py
```

This generates synthetic multi-channel EEG signals across three recording runs, applies fold-isolated preprocessing, and compares `D3_loro`, `D1s_size_matched`, and `P1_csp_on_all` across both Shrinkage CSP-LDA and Riemannian Tangent Space Logistic Regression.

---

## Running the Benchmark Runner

Execute the benchmark runner across participants from the PhysioNet EEGMMIDB dataset:

```bash
python scripts/run_benchmark.py --dataset physionet --subjects 1-109 --designs D3_loro,D1s_size_matched,D1m_matched_k,P1_csp_on_all
```

To regenerate publication figures and statistical tables from existing benchmark outputs:

```bash
python scripts/generate_repaired_figures.py --results-dir benchmark_results/physionet_v1_1_final100
python scripts/generate_tables.py --results-dir benchmark_results/physionet_v1_1_final100
```

---

## Running Tests

Execute the full automated test suite (261 unit, integration, and statistical regression tests):

```bash
pytest tests/ -v
```

To run the adversarial numerical parity audit validating all statistical summaries against authoritative benchmark records:

```bash
python scripts/adversarial_numerical_parity_audit.py
```

To run the automated scientific validation suite across all five publication integrity pillars:

```bash
python scripts/validate_publication_outputs.py --results-dir benchmark_results/physionet_v1_1_final100 --figures-dir figure_repair_v1 --tables-dir figure_repair_v1/tables
```

---

## License

This project is licensed under the [Apache License 2.0](LICENSE).
