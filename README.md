# LeakCheck V2

LeakCheck V2 is a modular Python framework built to detect data leakage, test cross-validation strategies, and benchmark EEG decoding pipelines across multiple public Motor Imagery datasets. In brain–computer interface (BCI) research, everyday shortcuts such as fitting spatial filters, ICA unmixing matrices, scaling, or hyperparameter selection across pooled trials before train/test splitting can artificially inflate classification accuracy. Conversely, random trial shuffling across non-stationary recording blocks alters the generalization target and produces misleading reliability estimates.

To separate true neural decoding performance from methodological bias, LeakCheck V2 pairs clean reference validation schemes (`D1–D7`, including Leave-One-Run-Out, Leave-One-Session-Out, and Leave-One-Subject-Out) against controlled leakage modes (`P1–P9`), within-run null controls, and fold-isolated preprocessing provenance. It supports both classical spatial/Riemannian pipelines (`CSP`, `FBCSP`, `OAS+AIRM` Tangent Space) and optional PyTorch deep learning models (`EEGNet`, `ShallowConvNet`, `DeepConvNet`, `FBCNet`), alongside DerSimonian–Laird and HKSJ cross-dataset meta-analysis, publication-ready reporting, and cryptographic `EvidenceLedger` reproducibility checks.

## Installation

Requires **Python >= 3.10**.

```bash
git clone -b v2 https://github.com/JOYJIT-06/LeakCheck.git
cd LeakCheck
pip install -e .
```

Optional extras:

```bash
pip install -e ".[dl]"   # PyTorch deep learning decoders
pip install -e ".[dev]"  # Pytest suite
```

## Quick Start

```bash
leakcheck datasets list
leakcheck benchmark validate --config configs/core_v2.yaml
pytest tests/ -q
```
