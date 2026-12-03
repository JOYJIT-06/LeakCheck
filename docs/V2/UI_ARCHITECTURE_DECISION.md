# LeakCheck V2 — UI Architecture Decision Statement

**Decision:** Adopt **Gradio** instead of Streamlit as the optional graphical interface for LeakCheck V2 (targeted for **V2.1**), keeping **V2.0** strictly CLI-first, API-driven, and self-contained HTML-reported.

## 1. Four Primary Access Components

1. **CLI (`leakcheck`):** Primary interface for dataset management, pre-flight config validation, benchmark execution, report generation, and `EvidenceLedger` verification.
2. **Python API (`leakcheck.*`):** Programmatic access to all datasets, splitters, leakage mechanisms, decoders, statistics, and reproducibility tools.
3. **Self-Contained HTML Dashboard (`report.html`):** Presents completed benchmark results, publication figures, statistical analyses, leakage warnings, and provenance hashes without requiring a running Python server.
4. **Optional Gradio Interface (`leakcheck[ui]`, V2.1):** Thin graphical layer calling the existing Python API for interactive exploration, pre-flight validation, and result viewing.

## 2. Architectural Principles

- Gradio communicates exclusively with the `leakcheck` Python API (zero duplicated scientific logic).
- The CLI and `report.html` remain 100% functional without Gradio installed.
- `gradio` is an optional dependency (`[project.optional-dependencies] ui = ["gradio>=4.0"]`), never a core requirement.
- All interfaces share identical YAML configs, `EXP*/` outputs, and `EvidenceLedger` manifests.

## 3. Implementation Priority

| Stage | Priority |
|---|---|
| **V2.0** | Complete scientific engine, real-data validation (Phase 6), reproducibility audit (Phase 7), CLI, and HTML reporting |
| **V2.1** | Introduce the optional Gradio graphical interface (`leakcheck[ui]`) |
| **Future** | Expand interactive exploration and research workflow integration if justified |
