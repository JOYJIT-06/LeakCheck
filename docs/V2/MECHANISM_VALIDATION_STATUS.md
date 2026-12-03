# LeakCheck V2 — Mechanism Validation Status Ledger (`P1–P9`)

Every leakage mechanism is graded strictly under three states:
1. **Implemented:** Clean-vs-contaminated code and unit/synthetic positive + negative controls pass.
2. **Experimentally Validated:** Matched clean-vs-contaminated experiments executed on real EEG datasets (`Run 6C`).
3. **Independently Verified:** Phase 7 cryptographic `EvidenceLedger` `reconstruct()` + mathematical parity audit signed off.

| ID | Mechanism | Clean Comparator | Contaminated Mode | Status |
|---|---|---|---|---|
| **P1** | Global CSP Spatial Filtering | Fold-isolated CSP (`train` only) | Global CSP on pooled `X, y` | **Implemented** (V1.1 PhysioNet validated; V2 multi-dataset pending `Run 6C`) |
| **P2** | Global ICA & QC (`P2a`, `P2b`) | `FoldIsolatedPreprocessor` (`train` only) | Global concatenated ICA / global MAD QC | **Implemented** (Synthetic artifact & QC tests pass; real-raw pending `Run 6C`) |
| **P3** | Global Feature Scaling | Train-only `ChannelScaler` | Global `ChannelScaler` on pooled `X` | **Implemented** (Positive/negative tests pass; real EEG pending `Run 6C`) |
| **P4** | Global Feature Selection | Fold-isolated `SelectKBest` on features | Global `SelectKBest` on pooled features | **Implemented** (Disambiguated from `P8`; real EEG pending `Run 6C`) |
| **P5** | Hyperparameter Snooping | Inner nested LORO on `X_train` | Selecting `C` directly on `X_test` | **Implemented** (Outer test isolation tested; real EEG pending `Run 6C`) |
| **P6** | Sliding Window Overlap | Parent-trial grouped splits (`0` overlaps) | Random pooled window splits (`>0` overlaps) | **Implemented** (Parent/interval overlap check passes; real EEG pending `Run 6C`) |
| **P7** | Pre-Split Augmentation | Train-only augmentation (`0` test descendants) | Global augmentation leaking test copies | **Implemented** (Lineage test passes; real EEG pending `Run 6C`) |
| **P8** | Global Channel Selection | Fold-isolated `ChannelSelector` | Global `ChannelSelector` on pooled `X, y` | **Implemented** (Dedicated sensor-selection implementation + tests pass; real EEG pending `Run 6C`) |
| **P9** | Temporal / Run-Boundary Bleed | Isolated per-run zero-phase FIR ($\le 10^{-12}\ \mu\text{V}$) | Unbroken array concatenation across runs | **Implemented** (Kronecker impulse + negative control pass; real multi-run pending `Run 6C`) |
