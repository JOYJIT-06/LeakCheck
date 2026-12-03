# LeakCheck V2 — Repository Asset & Reproducibility Policy

## Rule: Code, Configs & Notebooks Only (No Generated Images or Tables in Git)

1. **Keep the `v2` Git Repository Clean:**
   - Commit only reproducible source code (`src/`), tests (`tests/`), configurations (`configs/`), cloud notebooks (`notebooks/`), and documentation (`docs/`).
   - **Do NOT commit** generated figures (`.png`, `.svg`, `.pdf`), result tables (`tables/`, `*.tex`), or raw/derived experiment outputs (`results/`, `archive/`, `benchmark_results/`).
2. **Self-Generation by Users:**
   - Anyone cloning `v2` can reproduce every figure and table locally or on Colab/Kaggle using:
     - `leakcheck report build --exp-dir <exp_dir>`
     - `leakcheck report compare --exp-dirs <dirs...> --out <out_dir>`
     - `notebooks/LeakCheck_V2_Kaggle_Run6*.ipynb`
3. **Cloud Storage for Empirical Bundles:**
   - Verified Phase 6/7 result CSVs, `evidence_manifest.json` ledgers, and publication figures are archived in **Google Drive (`My Drive/LeakCheck_V2_Data/results/`)** and **Dropbox (`/LeakCheck_Cloud/`)**, keeping the Git repository lightweight.
4. **V1 Note:**
   - On `v2`, all V1.1 figures and tables have already been removed. On `v1` / `main`, static V1.1 figures remain frozen unless explicitly stripped later to scripts-only.
