# LeakCheck V2

Modular Python framework for detecting data leakage, benchmarking cross-validation strategies (`D1–D7`), and auditing EEG decoding pipelines (`P1–P9`) across multiple Motor Imagery datasets.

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
