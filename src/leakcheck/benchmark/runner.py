"""Resumable benchmark runner writing the standardized experiment output tree."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd
import yaml

from leakcheck.datasets.base import SubjectData
from leakcheck.datasets.compatibility import normalize_leakage_id
from leakcheck.decoders.classical import build_classical_decoder
from leakcheck.leakage.mechanisms import NotApplicable, run_mechanism_pair
from leakcheck.reproducibility.ledger import EvidenceLedger, sha256_bytes
from leakcheck.statistics.engine import paired_permutation_test, paired_summary
from leakcheck.validation.splitters import ValidationEngine

from .validator import validate_benchmark_config


class BenchmarkRunner:
    """Execute a validated benchmark config over subject data with checkpoint resume."""

    def __init__(self, config: dict[str, Any], output_root: str | Path) -> None:
        self.config = validate_benchmark_config(config)
        self.output_root = Path(output_root)
        self.exp_id = str(self.config.get("experiment_id", "EXP_V2"))
        self.exp_dir = self.output_root / self.exp_id
        self.ckpt_dir = self.exp_dir / "checkpoints"
        self.exp_dir.mkdir(parents=True, exist_ok=True)
        self.ckpt_dir.mkdir(parents=True, exist_ok=True)

    def _eval_subject(self, sd: SubjectData, designs: list[str], decoders: list[str], seed: int) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        val_engine = ValidationEngine()
        for design in designs:
            splits = val_engine.generate_splits(
                design,
                y=sd.y,
                runs=sd.runs,
                sessions=sd.sessions,
                seed=seed,
                repeats=int((self.config.get("validation") or {}).get("n_repeats_d1s", 3)),
            )
            diag = val_engine.audit_splits(design, splits, len(sd.y), runs=sd.runs, sessions=sd.sessions)
            if not diag.index_disjoint:
                raise RuntimeError(f"Split disjointness failed on {design} subject {sd.subject_id}")

            for dec in decoders:
                correct = 0
                total = 0
                for tr, te in splits:
                    clf = build_classical_decoder(dec, sfreq=sd.sfreq, n_csp=4, seed=seed)
                    clf.fit(sd.X[tr], sd.y[tr])
                    preds = clf.predict(sd.X[te])
                    correct += int((preds == sd.y[te]).sum())
                    total += int(len(te))
                acc = float(correct / total) if total else 0.0
                rows.append({
                    "dataset_id": sd.dataset_id,
                    "subject_id": str(sd.subject_id),
                    "design": design,
                    "decoder": dec,
                    "accuracy": acc,
                    "n_trials": int(len(sd.y)),
                    "n_folds": diag.n_folds,
                })
        return rows

    def run(
        self,
        subjects: Iterable[SubjectData],
        *,
        resume: bool = True,
        dataset_sha256_manifest: str = "",
    ) -> dict[str, Any]:
        """Run benchmark across subjects, checkpointing each subject for crash recovery."""
        designs = list((self.config.get("validation") or {}).get("designs") or [])
        decoders = list((self.config.get("decoders") or {}).get("classical") or [])
        leakages = [normalize_leakage_id(str(x)) for x in ((self.config.get("controls") or {}).get("leakage_mechanisms") or [])]
        seed = int((self.config.get("validation") or {}).get("seed", 42))

        all_rows: list[dict[str, Any]] = []
        leak_rows: list[dict[str, Any]] = []
        split_records: list[dict[str, Any]] = []

        for item in subjects:
            if isinstance(item, tuple) and len(item) == 2 and callable(item[1]):
                sid, loader = item
                ckpt_file = self.ckpt_dir / f"sub-{sid}.json"
                if resume and ckpt_file.exists():
                    cached = json.loads(ckpt_file.read_text(encoding="utf-8"))
                    all_rows.extend(cached["rows"])
                    leak_rows.extend(cached.get("leak_rows", []))
                    split_records.append(cached["split_record"])
                    continue
                sd = loader()
                if sd is None:
                    continue
            else:
                sd = item
                ckpt_file = self.ckpt_dir / f"sub-{sd.subject_id}.json"
                if resume and ckpt_file.exists():
                    cached = json.loads(ckpt_file.read_text(encoding="utf-8"))
                    all_rows.extend(cached["rows"])
                    leak_rows.extend(cached.get("leak_rows", []))
                    split_records.append(cached["split_record"])
                    continue

            rows = self._eval_subject(sd, designs, decoders, seed)
            subj_leak_rows: list[dict[str, Any]] = []
            for mech in leakages:
                try:
                    l_res = run_mechanism_pair(mech, sd.X, sd.y, sd.runs, seed=seed)
                    subj_leak_rows.append({
                        "dataset_id": sd.dataset_id,
                        "subject_id": str(sd.subject_id),
                        "mechanism": mech,
                        "status": "evaluated",
                        "clean_acc": float(l_res["clean_acc"]),
                        "leaky_acc": float(l_res["leaky_acc"]),
                        "delta_pp": float(l_res["delta_pp"]),
                    })
                except NotApplicable as exc:
                    subj_leak_rows.append({
                        "dataset_id": sd.dataset_id,
                        "subject_id": str(sd.subject_id),
                        "mechanism": mech,
                        "status": f"not_applicable: {exc}",
                        "clean_acc": np.nan,
                        "leaky_acc": np.nan,
                        "delta_pp": np.nan,
                    })

            split_rec = {
                "subject_id": str(sd.subject_id),
                "n_trials": int(len(sd.y)),
                "designs": designs,
            }
            ckpt_file.write_text(
                json.dumps({"rows": rows, "leak_rows": subj_leak_rows, "split_record": split_rec}, indent=2, default=str),
                encoding="utf-8",
            )
            all_rows.extend(rows)
            leak_rows.extend(subj_leak_rows)
            split_records.append(split_rec)

        df = pd.DataFrame(all_rows)
        per_subj_path = self.exp_dir / "per_subject_metrics.csv"
        df.to_csv(per_subj_path, index=False)

        leak_path = self.exp_dir / "leakage_metrics.csv"
        pd.DataFrame(leak_rows).to_csv(leak_path, index=False)

        # Compute summary comparisons against baseline D3_loro if present
        summary_rows: list[dict[str, Any]] = []
        stat_summary: dict[str, Any] = {"experiment_id": self.exp_id, "comparisons": []}
        ref_design = "D3_loro" if "D3_loro" in designs else designs[0]
        margin_pp = float((self.config.get("statistics") or {}).get("tost_margin_pp", 2.0))

        for dec in decoders:
            sub_dec = df[df["decoder"] == dec]
            ref_df = sub_dec[sub_dec["design"] == ref_design].sort_values("subject_id")
            for design in designs:
                if design == ref_design:
                    continue
                comp_df = sub_dec[sub_dec["design"] == design].sort_values("subject_id")
                if len(comp_df) >= 2 and len(ref_df) == len(comp_df):
                    acc_comp = comp_df["accuracy"].to_numpy() * 100.0
                    acc_ref = ref_df["accuracy"].to_numpy() * 100.0
                    ps = paired_summary(acc_comp, acc_ref, margin_pp=margin_pp, n_boot=500, seed=seed)
                    perm = paired_permutation_test(acc_comp - acc_ref, n_perm=500, seed=seed)
                    row = {
                        "decoder": dec,
                        "design": design,
                        "reference": ref_design,
                        "mean_diff_pp": perm["mean_diff"],
                        "median_diff_pp": perm["median_diff"],
                        "p_perm": perm["p_perm"],
                        "n_subjects": perm["n"],
                    }
                    summary_rows.append(row)
                    stat_summary["comparisons"].append({**row, "paired_summary": ps})

        infl_path = self.exp_dir / "inflation_summary.csv"
        pd.DataFrame(summary_rows).to_csv(infl_path, index=False)

        config_json_path = self.exp_dir / "config.json"
        config_json_path.write_text(json.dumps(self.config, indent=2), encoding="utf-8")
        config_yaml_path = self.exp_dir / "config.yaml"
        config_yaml_path.write_text(yaml.safe_dump(self.config, sort_keys=False), encoding="utf-8")

        split_manifest_path = self.exp_dir / "split_manifest.json"
        split_manifest_bytes = json.dumps(split_records, indent=2).encode("utf-8")
        split_manifest_path.write_bytes(split_manifest_bytes)

        stat_path = self.exp_dir / "statistical_summary.json"
        stat_path.write_text(json.dumps(stat_summary, indent=2, default=str), encoding="utf-8")

        warnings_path = self.exp_dir / "warnings.json"
        warnings_path.write_text(json.dumps({"warnings": []}, indent=2), encoding="utf-8")

        ledger = EvidenceLedger(
            experiment_id=self.exp_id,
            dataset_id=str(self.config["dataset"]["id"]),
            config=self.config,
            dataset_sha256_manifest=dataset_sha256_manifest,
            split_manifest_sha256=sha256_bytes(split_manifest_bytes),
        )
        for rel, path in (
            ("config.json", config_json_path),
            ("config.yaml", config_yaml_path),
            ("split_manifest.json", split_manifest_path),
            ("per_subject_metrics.csv", per_subj_path),
            ("leakage_metrics.csv", leak_path),
            ("inflation_summary.csv", infl_path),
            ("statistical_summary.json", stat_path),
            ("warnings.json", warnings_path),
        ):
            ledger.register_artifact(rel, path)
        ledger_path = ledger.write(self.exp_dir)

        return {
            "exp_dir": str(self.exp_dir),
            "n_rows": len(df),
            "evidence_manifest": str(ledger_path),
        }
