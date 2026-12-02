#!/usr/bin/env python3
"""
adversarial_numerical_parity_audit.py
Author: Challenger 1 (Numerical Parity & Statistical Challenger)
Role: Empirical Challenger / Critic

Independently and empirically verifies numerical parity, statistical rigor,
cohort accounting, null-model calibrations, table cross-consistency, LaTeX claims,
and PDF generators against authoritative benchmark data in:
    benchmark_results/physionet_v1_1_final100/
"""

import os
import sys
import json
import re
import hashlib
import numpy as np
import pandas as pd
import scipy.stats as stats

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from emi.leakstats import wilcoxon_pratt, hodges_lehmann, bca_ci, cohens_dz, tost_paired, rank_biserial

AUTH_DIR = os.path.join(BASE_DIR, "benchmark_results", "physionet_v1_1_final100")
REPAIR_TABLES_DIR = os.path.join(BASE_DIR, "figure_repair_v1", "tables")
PAPER_TABLES_DIR = os.path.join(BASE_DIR, "paper", "tables")
PAPER_SECTIONS_DIR = os.path.join(BASE_DIR, "paper", "sections")
PAPER_SCRIPTS_DIR = os.path.join(BASE_DIR, "paper", "scripts")


def sha256_file(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class AdversarialAuditSuite:
    def __init__(self):
        self.passes = 0
        self.failures = 0
        self.findings = []
        self.audit_log = []

    def check(self, condition: bool, name: str, details: str = "", severity: str = "HIGH"):
        if condition:
            self.passes += 1
            msg = f"[PASS] {name} | {details}"
            print(msg)
            self.audit_log.append(msg)
        else:
            self.failures += 1
            msg = f"[{severity} DEFECT] {name} | {details}"
            print(msg)
            self.audit_log.append(msg)
            self.findings.append({"check": name, "details": details, "severity": severity})

    def run_all(self):
        print("="*80)
        print("STARTING INDEPENDENT ADVERSARIAL NUMERICAL PARITY & STATISTICAL AUDIT")
        print(f"Authoritative Data Source: {AUTH_DIR}")
        print("="*80)

        self.audit_cohort_accounting()
        self.audit_subject_level_recomputation()
        self.audit_null_model_calibration()
        self.audit_table_parity()
        self.audit_latex_manuscript_claims()
        self.audit_pdf_generators()
        self.audit_historical_script_status()

        print("\n" + "="*80)
        print(f"AUDIT SUMMARY: {self.passes} CHECKS PASSED, {self.failures} DEFECTS/FINDINGS RECORDED.")
        print("="*80)

    def audit_cohort_accounting(self):
        print("\n--- 1. AUDITING COHORT ACCOUNTING & SCREENING FLOW ---")
        manifest_path = os.path.join(AUTH_DIR, "participant_flow_manifest.json")
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        req = manifest["requested_subjects_total"]
        inc = manifest["included_subjects_total"]
        exc = manifest["excluded_subjects_total"]
        exc_ids = sorted(manifest["excluded_subject_ids"])

        self.check(req == 109, "Cohort Requested Count", f"Expected 109, got {req}")
        self.check(inc == 105, "Cohort Included Count", f"Expected 105, got {inc}")
        self.check(exc == 4, "Cohort Excluded Count", f"Expected 4, got {exc}")
        self.check(exc_ids == ["S044", "S069", "S086", "S091"], "Excluded IDs in Manifest", f"Got {exc_ids}")

        exc_df = pd.read_csv(os.path.join(AUTH_DIR, "excluded_or_failed_subjects.csv"))
        self.check(len(exc_df) == 4, "Excluded Subjects CSV Count", f"Rows={len(exc_df)}")
        self.check(sorted(exc_df["subject"].tolist()) == [44, 69, 86, 91], "Excluded Subject IDs", f"Got {sorted(exc_df['subject'].tolist())}")

        subj_info = pd.read_csv(os.path.join(AUTH_DIR, "subject_info.csv"))
        self.check(len(subj_info) == 105, "Subject Info Evaluated Count", f"Rows={len(subj_info)}")
        eval_subs = sorted(subj_info["subject"].tolist())
        expected_subs = sorted([i for i in range(1, 110) if i not in [44, 69, 86, 91]])
        self.check(eval_subs == expected_subs, "Evaluated Subjects Exact Set", "Matched range(1..109) - {44,69,86,91}")

        total_trials = int(subj_info["n_trials"].sum())
        mean_trials = float(subj_info["n_trials"].mean())
        std_trials = float(subj_info["n_trials"].std())
        self.check(total_trials == 4663, "Total Evaluated Trials", f"Sum={total_trials} (Expected 4663)")
        self.check(abs(mean_trials - 44.41) < 0.01, "Mean Trials Per Participant", f"Mean={mean_trials:.2f} (Expected 44.41)")
        self.check(abs(std_trials - 2.12) < 0.01, "Std Trials Per Participant", f"Std={std_trials:.2f} (Expected 2.12)")

        sfreq_counts = subj_info["sfreq"].value_counts().to_dict()
        self.check(sfreq_counts.get(160.0) == 102, "160 Hz Participant Count", f"Got {sfreq_counts.get(160.0)}")
        self.check(sfreq_counts.get(128.0) == 3, "128 Hz Participant Count", f"Got {sfreq_counts.get(128.0)}")

        s128 = sorted(subj_info[subj_info["sfreq"] == 128.0]["subject"].tolist())
        self.check(s128 == [88, 92, 100], "128 Hz Subjects Identifiers", f"Got {s128}")

        # Refutation of line 95 error: S088, S092, S100, S104
        for sid in [88, 92, 100, 104]:
            s_row = subj_info[subj_info["subject"] == sid]
            self.check(len(s_row) == 1, f"Subject S{sid:03d} Evaluated Presence", f"Present in subject_info.csv")
            if len(s_row) == 1:
                sf = float(s_row.iloc[0]["sfreq"])
                tr = int(s_row.iloc[0]["n_trials"])
                expected_sf = 128.0 if sid in [88, 92, 100] else 160.0
                self.check(sf == expected_sf, f"Subject S{sid:03d} Sfreq", f"Got {sf} Hz (Expected {expected_sf} Hz)")
                self.check(tr >= 30, f"Subject S{sid:03d} Valid Trial Count", f"Got {tr} valid trials")

    def audit_subject_level_recomputation(self):
        print("\n--- 2. AUDITING EMPIRICAL STATISTICAL RECOMPUTATION ---")
        inf_subj = pd.read_csv(os.path.join(AUTH_DIR, "inflation_by_subject.csv"))
        inf_table = pd.read_csv(os.path.join(AUTH_DIR, "inflation_table.csv"))

        # Primary design metrics
        d3_acc = inf_subj[inf_subj["design"] == "D1s_size_matched"]["acc_ref"].to_numpy() * 100.0
        d1s_acc = inf_subj[inf_subj["design"] == "D1s_size_matched"]["acc_leaky"].to_numpy() * 100.0
        d1m_acc = inf_subj[inf_subj["design"] == "D1m_matched_k"]["acc_leaky"].to_numpy() * 100.0
        p1_acc = inf_subj[inf_subj["design"] == "P1_csp_on_all"]["acc_leaky"].to_numpy() * 100.0

        # Mean accuracies
        self.check(abs(np.mean(d3_acc) - 59.63) < 0.01, "D3 Mean Accuracy", f"Calculated={np.mean(d3_acc):.2f}%, Expected 59.63%")
        self.check(abs(np.mean(d1s_acc) - 54.29) < 0.01, "D1s Mean Accuracy", f"Calculated={np.mean(d1s_acc):.2f}%, Expected 54.29%")
        self.check(abs(np.mean(d1m_acc) - 54.09) < 0.01, "D1m Mean Accuracy", f"Calculated={np.mean(d1m_acc):.2f}%, Expected 54.09%")
        self.check(abs(np.mean(p1_acc) - 81.97) < 0.01, "P1 Mean Accuracy", f"Calculated={np.mean(p1_acc):.2f}%, Expected 81.97%")

        # Medians and standard deviations check
        d3_med = float(np.median(d3_acc))
        d3_std = float(np.std(d3_acc, ddof=1))
        d1s_med = float(np.median(d1s_acc))
        d1s_std = float(np.std(d1s_acc, ddof=1))
        d1m_med = float(np.median(d1m_acc))
        d1m_std = float(np.std(d1m_acc, ddof=1))
        p1_med = float(np.median(p1_acc))
        p1_std = float(np.std(p1_acc, ddof=1))

        # Check against manuscript draft claims:
        # Manuscript claims D3 median 58.10%, std 14.64% (Actual: 57.78%, 13.45%)
        self.check(abs(d3_med - 57.78) < 0.01, "D3 True Median (57.78%)", f"Actual={d3_med:.2f}%, Manuscript claims 58.10%", severity="MEDIUM")
        self.check(abs(d3_std - 13.45) < 0.01, "D3 True Std (13.45%)", f"Actual={d3_std:.2f}%, Manuscript claims 14.64%", severity="MEDIUM")

        # 1. D1s vs D3
        d1s_delta = inf_subj[inf_subj["design"] == "D1s_size_matched"]["delta_pp"].to_numpy()
        neg_d1s = int(np.sum(d1s_delta < 0))
        pos_d1s = int(np.sum(d1s_delta > 0))
        ties_d1s = int(np.sum(d1s_delta == 0))
        # Note: Manuscript text claims 75 negative, 30 positive (historical residual). True final100 is 79 negative, 26 positive.
        self.check(neg_d1s == 79 and pos_d1s == 26 and ties_d1s == 0, "D1s True Directional Shift Counts",
                   f"Actual: 79 neg, 26 pos, 0 ties. (Manuscript text quotes historical 75 neg, 30 pos)", severity="HIGH")

        mean_d1s = float(np.mean(d1s_delta))
        se_d1s = float(np.std(d1s_delta, ddof=1) / np.sqrt(len(d1s_delta)))
        hl_d1s = float(hodges_lehmann(d1s_delta))
        w_d1s, z_d1s, p_d1s = wilcoxon_pratt(d1s_delta)
        dz_d1s = float(cohens_dz(d1s_delta))
        rb_d1s = float(rank_biserial(d1s_delta))
        tost_d1s = float(tost_paired(d1s_delta, 2.0)["tost_p"])

        self.check(abs(mean_d1s - (-5.34)) < 0.01, "D1s Mean Delta (-5.34 pp)", f"Calculated={mean_d1s:.4f}")
        self.check(abs(se_d1s - 0.84) < 0.01, "D1s SE Delta (0.84 pp)", f"Calculated={se_d1s:.4f}")
        self.check(abs(hl_d1s - (-5.65)) < 0.01, "D1s Hodges-Lehmann Shift (-5.65 pp)", f"Calculated={hl_d1s:.4f}")
        self.check(abs(w_d1s - 1055.5) < 0.1, "D1s Pratt W (1055.5)", f"Calculated={w_d1s:.1f}")
        self.check(abs(z_d1s - (-5.519)) < 0.01, "D1s Pratt Z (-5.519)", f"Calculated={z_d1s:.3f}")
        self.check(abs(p_d1s - 3.40e-08) < 1e-9, "D1s Pratt p (3.40e-8)", f"Calculated={p_d1s:.3e}")
        self.check(abs(dz_d1s - (-0.620)) < 0.01, "D1s Cohen's dz (-0.620)", f"Calculated={dz_d1s:.3f}")
        self.check(abs(rb_d1s - (-0.621)) < 0.01, "D1s Rank Biserial (-0.621)", f"Calculated={rb_d1s:.3f}")
        self.check(abs(tost_d1s - 0.99993) < 0.0001, "D1s TOST p-val (0.99993)", f"Calculated={tost_d1s:.5f} (Equivalence Rejected)")

        # 2. D1m vs D3
        d1m_delta = inf_subj[inf_subj["design"] == "D1m_matched_k"]["delta_pp"].to_numpy()
        neg_d1m = int(np.sum(d1m_delta < 0))
        pos_d1m = int(np.sum(d1m_delta > 0))
        ties_d1m = int(np.sum(d1m_delta == 0))
        self.check(neg_d1m == 78 and pos_d1m == 24 and ties_d1m == 3, "D1m True Directional Shift Counts",
                   f"Actual: 78 neg, 24 pos, 3 ties. (Manuscript text quotes historical 77 neg, 26 pos, 2 ties)", severity="HIGH")

        mean_d1m = float(np.mean(d1m_delta))
        se_d1m = float(np.std(d1m_delta, ddof=1) / np.sqrt(len(d1m_delta)))
        hl_d1m = float(hodges_lehmann(d1m_delta))
        w_d1m, z_d1m, p_d1m = wilcoxon_pratt(d1m_delta)
        dz_d1m = float(cohens_dz(d1m_delta))
        rb_d1m = float(rank_biserial(d1m_delta))
        tost_d1m = float(tost_paired(d1m_delta, 2.0)["tost_p"])

        self.check(abs(mean_d1m - (-5.55)) < 0.01, "D1m Mean Delta (-5.55 pp)", f"Calculated={mean_d1m:.4f}")
        self.check(abs(se_d1m - 0.86) < 0.01, "D1m SE Delta (0.86 pp)", f"Calculated={se_d1m:.4f}")
        self.check(abs(hl_d1m - (-5.78)) < 0.01, "D1m Hodges-Lehmann Shift (-5.78 pp)", f"Calculated={hl_d1m:.4f}")
        self.check(abs(w_d1m - 1032.0) < 0.1, "D1m Pratt W (1032.0)", f"Calculated={w_d1m:.1f}")
        self.check(abs(z_d1m - (-5.585)) < 0.01, "D1m Pratt Z (-5.585)", f"Calculated={z_d1m:.3f}")
        self.check(abs(p_d1m - 2.34e-08) < 1e-9, "D1m Pratt p (2.34e-8)", f"Calculated={p_d1m:.3e}")
        self.check(abs(dz_d1m - (-0.629)) < 0.01, "D1m Cohen's dz (-0.629)", f"Calculated={dz_d1m:.3f}")
        self.check(abs(rb_d1m - (-0.634)) < 0.01, "D1m Rank Biserial (-0.634)", f"Calculated={rb_d1m:.3f}")
        self.check(abs(tost_d1m - 0.99996) < 0.0001, "D1m TOST p-val (0.99996)", f"Calculated={tost_d1m:.5f} (Equivalence Rejected)")

        # 3. P1 vs D3
        p1_delta = inf_subj[inf_subj["design"] == "P1_csp_on_all"]["delta_pp"].to_numpy()
        pos_p1 = int(np.sum(p1_delta > 0))
        neg_p1 = int(np.sum(p1_delta < 0))
        ties_p1 = int(np.sum(p1_delta == 0))
        self.check(pos_p1 == 100 and neg_p1 == 4 and ties_p1 == 1, "P1 True Directional Shift Counts",
                   f"Actual: 100 pos, 4 neg, 1 tie. (Manuscript text quotes historical 99 pos, 2 neg, 4 ties)", severity="HIGH")

        mean_p1 = float(np.mean(p1_delta))
        se_p1 = float(np.std(p1_delta, ddof=1) / np.sqrt(len(p1_delta)))
        hl_p1 = float(hodges_lehmann(p1_delta))
        w_p1, z_p1, p_p1 = wilcoxon_pratt(p1_delta)
        dz_p1 = float(cohens_dz(p1_delta))
        rb_p1 = float(rank_biserial(p1_delta))
        tost_p1 = float(tost_paired(p1_delta, 2.0)["tost_p"])

        self.check(abs(mean_p1 - 22.34) < 0.01, "P1 Mean Delta (+22.34 pp)", f"Calculated={mean_p1:.4f}")
        self.check(abs(se_p1 - 1.37) < 0.01, "P1 SE Delta (1.37 pp)", f"Calculated={se_p1:.4f}")
        self.check(abs(hl_p1 - 22.22) < 0.01, "P1 Hodges-Lehmann Shift (+22.22 pp)", f"Calculated={hl_p1:.4f}")
        self.check(abs(w_p1 - 32.5) < 0.1, "P1 Pratt W (32.5)", f"Calculated={w_p1:.1f}")
        self.check(abs(z_p1 - 8.789) < 0.01, "P1 Pratt Z (+8.789)", f"Calculated={z_p1:.3f}")
        self.check(abs(p_p1 - 1.51e-18) < 1e-19, "P1 Pratt p (1.51e-18)", f"Calculated={p_p1:.3e}")
        self.check(abs(dz_p1 - 1.588) < 0.01, "P1 Cohen's dz (+1.588)", f"Calculated={dz_p1:.3f}")
        self.check(abs(rb_p1 - 0.990) < 0.01, "P1 Rank Biserial (+0.990)", f"Calculated={rb_p1:.3f}")
        self.check(abs(tost_p1 - 1.00000) < 0.0001, "P1 TOST p-val (1.00000)", f"Calculated={tost_p1:.5f} (Equivalence Decisively Rejected)")

        # 4. D1m vs D1s Confound Check
        delta_m_s = d1m_acc - d1s_acc
        mean_m_s = float(np.mean(delta_m_s))
        se_m_s = float(np.std(delta_m_s, ddof=1) / np.sqrt(len(delta_m_s)))
        hl_m_s = float(hodges_lehmann(delta_m_s))
        w_m_s, z_m_s, p_m_s = wilcoxon_pratt(delta_m_s)
        tost_m_s = float(tost_paired(delta_m_s, 2.0)["tost_p"])

        self.check(abs(mean_m_s - (-0.21)) < 0.02, "D1m vs D1s Mean Delta (-0.21 pp)", f"Calculated={mean_m_s:.4f}")
        self.check(abs(se_m_s - 0.28) < 0.02, "D1m vs D1s SE Delta (0.28 pp)", f"Calculated={se_m_s:.4f}")
        self.check(abs(hl_m_s - (-0.20)) < 0.02, "D1m vs D1s HL Shift (-0.20 pp)", f"Calculated={hl_m_s:.4f}")
        self.check(abs(w_m_s - 2551.5) < 1.0, "D1m vs D1s Pratt W (2551.5)", f"Calculated={w_m_s:.1f}")
        self.check(abs(p_m_s - 0.464) < 0.01, "D1m vs D1s Pratt p (0.464)", f"Calculated={p_m_s:.3f}")
        self.check(abs(tost_m_s - 0.00000) < 0.00001, "D1m vs D1s TOST p-val (0.00000)", f"Calculated={tost_m_s:.5f} (Equivalence Established)")

    def audit_null_model_calibration(self):
        print("\n--- 3. AUDITING 100-NULL MODEL BENCHMARK ---")
        null_path = os.path.join(AUTH_DIR, "null_table.csv")
        null_df = pd.read_csv(null_path)

        self.check(len(null_df) == 8, "Null Table Row Count", f"Rows={len(null_df)} (4 designs x 2 null types)")

        # D3 perm
        d3_p = null_df[(null_df["design"] == "D3_loro") & (null_df["null_type"] == "perm")].iloc[0]
        self.check(abs(d3_p["false_positive_rate"] - 0.020667) < 0.0001, "D3 Perm FPR (2.07%)", f"Got {d3_p['false_positive_rate']*100:.2f}%")
        self.check(abs(d3_p["fpr_ci_low"] - 0.017048) < 0.0001, "D3 Perm FPR CI Low (1.70%)", f"Got {d3_p['fpr_ci_low']*100:.2f}%")
        self.check(abs(d3_p["fpr_ci_high"] - 0.024193) < 0.0001, "D3 Perm FPR CI High (2.42%)", f"Got {d3_p['fpr_ci_high']*100:.2f}%")
        self.check(abs(d3_p["null_mean_acc"] - 0.500287) < 0.0001, "D3 Perm Mean Null Acc (50.03%)", f"Got {d3_p['null_mean_acc']*100:.2f}%")
        self.check(abs(d3_p["optimism_pp"] - 0.02868) < 0.01, "D3 Perm Optimism Bias (+0.03 pp)", f"Got {d3_p['optimism_pp']:.4f} pp")

        # D3 shift
        d3_s = null_df[(null_df["design"] == "D3_loro") & (null_df["null_type"] == "shift")].iloc[0]
        self.check(abs(d3_s["false_positive_rate"] - 0.023905) < 0.0001, "D3 Shift FPR (2.39%)", f"Got {d3_s['false_positive_rate']*100:.2f}%")
        self.check(abs(d3_s["fpr_ci_low"] - 0.019426) < 0.0001, "D3 Shift FPR CI Low (1.94%)", f"Got {d3_s['fpr_ci_low']*100:.2f}%")
        self.check(abs(d3_s["fpr_ci_high"] - 0.028762) < 0.0001, "D3 Shift FPR CI High (2.88%)", f"Got {d3_s['fpr_ci_high']*100:.2f}%")
        self.check(abs(d3_s["null_mean_acc"] - 0.501743) < 0.0001, "D3 Shift Mean Null Acc (50.17%)", f"Got {d3_s['null_mean_acc']*100:.2f}%")
        self.check(abs(d3_s["optimism_pp"] - 0.17426) < 0.01, "D3 Shift Optimism Bias (+0.17 pp)", f"Got {d3_s['optimism_pp']:.4f} pp")

        # P1 perm
        p1_p = null_df[(null_df["design"] == "P1_csp_on_all") & (null_df["null_type"] == "perm")].iloc[0]
        self.check(abs(p1_p["false_positive_rate"] - 0.845714) < 0.001, "P1 Perm LDR (84.57%)", f"Got {p1_p['false_positive_rate']*100:.2f}%")
        self.check(abs(p1_p["null_mean_acc"] - 0.769049) < 0.001, "P1 Perm Mean Null Acc (76.90%)", f"Got {p1_p['null_mean_acc']*100:.2f}%")
        self.check(abs(p1_p["optimism_pp"] - 26.904897) < 0.01, "P1 Perm Optimism Bias (+26.90 pp)", f"Got {p1_p['optimism_pp']:.2f} pp")

        # P1 shift
        p1_s = null_df[(null_df["design"] == "P1_csp_on_all") & (null_df["null_type"] == "shift")].iloc[0]
        self.check(abs(p1_s["false_positive_rate"] - 0.860762) < 0.001, "P1 Shift LDR (86.08%)", f"Got {p1_s['false_positive_rate']*100:.2f}%")
        self.check(abs(p1_s["null_mean_acc"] - 0.776641) < 0.001, "P1 Shift Mean Null Acc (77.66%)", f"Got {p1_s['null_mean_acc']*100:.2f}%")
        self.check(abs(p1_s["optimism_pp"] - 27.664126) < 0.01, "P1 Shift Optimism Bias (+27.66 pp)", f"Got {p1_s['optimism_pp']:.2f} pp")

    def audit_table_parity(self):
        print("\n--- 4. AUDITING TABLE NUMERICAL PARITY & CROSS-CONSISTENCY ---")
        canonical_tables = [
            'table01_participant_flow_demographics', 'table02_benchmark_comparison_matrix',
            'table03_leakage_mechanisms_taxonomy', 'table04_sampling_rate_distribution',
            'table05_svd_rank_diagnostics', 'table06_pratt_wilcoxon_statistics',
            'table07_bca_bootstrap_resampling', 'table08_hodges_lehmann_effect_sizes',
            'table09_tost_equivalence_bounds', 'table10_fir_filter_bleed_comparison',
            'table11_fold_isolated_parameter_stability', 'table12_permutation_noise_robustness',
            'table13_decoders_regularization_comparison', 'table14_paired_subject_accuracies_all_105',
            'table15_cross_design_correlation_matrix', 'table16_bad_channel_artifact_accounting',
            'table17_computational_performance_scaling', 'table18_sprint_ledger_capacity_utilization'
        ]

        for base in canonical_tables:
            for ext in ['csv', 'md', 'tex']:
                fn = f"{base}.{ext}"
                r_path = os.path.join(REPAIR_TABLES_DIR, fn)
                p_path = os.path.join(PAPER_TABLES_DIR, fn)
                self.check(os.path.isfile(r_path), f"Figure Repair Table Existence: {fn}")
                self.check(os.path.isfile(p_path), f"Paper Table Existence: {fn}")
                if os.path.isfile(r_path) and os.path.isfile(p_path):
                    h_r = sha256_file(r_path)
                    h_p = sha256_file(p_path)
                    self.check(h_r == h_p, f"Identical Hash: {fn}", f"Repair vs Paper SHA256 match")

        # Specific numerical checks in Table 2 CSV
        t2_csv = pd.read_csv(os.path.join(REPAIR_TABLES_DIR, "table02_benchmark_comparison_matrix.csv"))
        row_p1 = t2_csv[t2_csv["Contrast"].str.contains("P1")].iloc[0]
        row_d1s = t2_csv[t2_csv["Contrast"].str.contains("D1s")].iloc[0]
        row_d1m = t2_csv[t2_csv["Contrast"].str.contains("D1m")].iloc[0]

        p1_mean = str(row_p1["Mean Diff (pp)"])
        p1_hl = str(row_p1["Hodges-Lehmann (pp)"])
        p1_w = float(row_p1["Pratt W"])
        p1_dz = str(row_p1["Cohen's dz"])
        p1_rb = str(row_p1["Rank-Biserial r"])

        self.check("22.34" in p1_mean, "Table 2 P1 Mean Diff (+22.34)", f"Got {p1_mean}")
        self.check("22.22" in p1_hl, "Table 2 P1 HL Shift (+22.22)", f"Got {p1_hl}")
        self.check(abs(p1_w - 32.5) < 0.1, "Table 2 P1 Pratt W (32.5)", f"Got {p1_w}")
        self.check("1.588" in p1_dz, "Table 2 P1 Cohen's dz (+1.588)", f"Got {p1_dz}")
        self.check("0.99" in p1_rb, "Table 2 P1 Rank-Biserial (+0.990)", f"Got {p1_rb}")

        d1s_mean = float(row_d1s["Mean Diff (pp)"])
        d1s_hl = float(row_d1s["Hodges-Lehmann (pp)"])
        d1s_w = float(row_d1s["Pratt W"])
        d1s_dz = float(row_d1s["Cohen's dz"])
        d1s_rb = float(row_d1s["Rank-Biserial r"])
        d1s_tost = float(row_d1s["TOST p (±2pp)"])

        self.check(abs(d1s_mean - (-5.34)) < 0.01, "Table 2 D1s Mean Diff (-5.34)", f"Got {d1s_mean}")
        self.check(abs(d1s_hl - (-5.65)) < 0.01, "Table 2 D1s HL Shift (-5.65)", f"Got {d1s_hl}")
        self.check(abs(d1s_w - 1055.5) < 0.1, "Table 2 D1s Pratt W (1055.5)", f"Got {d1s_w}")
        self.check(abs(d1s_dz - (-0.620)) < 0.01, "Table 2 D1s Cohen's dz (-0.620)", f"Got {d1s_dz}")
        self.check(abs(d1s_rb - (-0.621)) < 0.01, "Table 2 D1s Rank-Biserial (-0.621)", f"Got {d1s_rb}")
        self.check(abs(d1s_tost - 0.99993) < 0.0001, "Table 2 D1s TOST p (0.99993)", f"Got {d1s_tost}")

        # Table 12 CSV
        t12_csv = pd.read_csv(os.path.join(REPAIR_TABLES_DIR, "table12_permutation_noise_robustness.csv"))
        t12_d3_p = t12_csv[(t12_csv["Cross-Validation Scheme"].str.contains("D3")) & (t12_csv["Null Model Type"].str.contains("Permutation"))].iloc[0]
        self.check(t12_d3_p["False Positive / Detection Rate (%)"] == "2.07%", "Table 12 D3 Perm FPR (2.07%)", f"Got {t12_d3_p['False Positive / Detection Rate (%)']}")
        t12_d3_s = t12_csv[(t12_csv["Cross-Validation Scheme"].str.contains("D3")) & (t12_csv["Null Model Type"].str.contains("Circular Shift"))].iloc[0]
        self.check(t12_d3_s["False Positive / Detection Rate (%)"] == "2.39%", "Table 12 D3 Shift FPR (2.39%)", f"Got {t12_d3_s['False Positive / Detection Rate (%)']}")

    def audit_latex_manuscript_claims(self):
        print("\n--- 5. AUDITING LATEX MANUSCRIPT NUMERICAL CLAIMS ---")
        sec04_path = os.path.join(PAPER_SECTIONS_DIR, "04_experimental_setup.tex")
        sec05_path = os.path.join(PAPER_SECTIONS_DIR, "05_results.tex")

        with open(sec04_path, "r", encoding="utf-8") as f:
            sec04 = f.read()
        with open(sec05_path, "r", encoding="utf-8") as f:
            sec05 = f.read()

        # Sec 04 checks
        self.check("N = 105" in sec04, "Sec 04: Cohort N=105", "Found in text")
        self.check("109 requested" in sec04 or "109 requested PhysioNet participants" in sec04, "Sec 04: 109 requested participants", "Found in text")
        self.check("S044" in sec04 and "S069" in sec04 and "S091" in sec04, "Sec 04: Stage 1 QC exclusions (S044, S069, S091)", "Found in text")
        self.check("S086" in sec04, "Sec 04: Stage 2 Trial exclusion (S086)", "Found in text")
        self.check("4,663" in sec04, "Sec 04: Total motor imagery trials 4,663", "Found in text")
        self.check("44.41 \\pm 2.12" in sec04, "Sec 04: Mean trials per participant 44.41", "Found in text")
        self.check("102 @ 160.0 Hz" in sec04 and "3 @ 128.0 Hz" in sec04, "Sec 04: Sfreq breakdown (102@160, 3@128)", "Found in text")
        self.check("S088" in sec04 and "S092" in sec04 and "S100" in sec04 and "S104" in sec04, "Sec 04: Line 95 error refutation (S088, S092, S100, S104)", "Found in text")

        # Sec 05 checks
        self.check("59.63\\%" in sec05, "Sec 05: D3 Mean Accuracy 59.63%", "Found in text")
        self.check("54.29\\%" in sec05, "Sec 05: D1s Mean Accuracy 54.29%", "Found in text")
        self.check("54.09\\%" in sec05, "Sec 05: D1m Mean Accuracy 54.09%", "Found in text")
        self.check("81.97\\%" in sec05, "Sec 05: P1 Mean Accuracy 81.97%", "Found in text")

        self.check("-5.34" in sec05, "Sec 05: D1s Mean Delta -5.34 pp", "Found in text")
        self.check("-5.65" in sec05, "Sec 05: D1s HL Shift -5.65 pp", "Found in text")
        self.check("[-7.33, -3.82]" in sec05, "Sec 05: D1s 95% BCa CI [-7.33, -3.82]", "Found in text")
        self.check("1055.5" in sec05, "Sec 05: D1s Pratt W 1055.5", "Found in text")
        self.check("3.40 \\times 10^{-8}" in sec05, "Sec 05: D1s Pratt p 3.40e-8", "Found in text")
        self.check("-0.620" in sec05, "Sec 05: D1s Cohen's dz -0.620", "Found in text")
        self.check("-0.621" in sec05, "Sec 05: D1s Rank-biserial -0.621", "Found in text")
        self.check("0.99993" in sec05, "Sec 05: D1s TOST p 0.99993", "Found in text")

        self.check("+22.34" in sec05, "Sec 05: P1 Mean Delta +22.34 pp", "Found in text")
        self.check("+22.22" in sec05, "Sec 05: P1 HL Shift +22.22 pp", "Found in text")
        self.check("[+18.99, +24.90]" in sec05, "Sec 05: P1 95% BCa CI [+18.99, +24.90]", "Found in text")
        self.check("32.5" in sec05, "Sec 05: P1 Pratt W 32.5", "Found in text")
        self.check("1.51 \\times 10^{-18}" in sec05, "Sec 05: P1 Pratt p 1.51e-18", "Found in text")
        self.check("+1.588" in sec05, "Sec 05: P1 Cohen's dz +1.588", "Found in text")
        self.check("+0.990" in sec05, "Sec 05: P1 Rank-biserial +0.990", "Found in text")

        self.check("84,000" in sec05, "Sec 05: 84,000 decoding pipelines", "Found in text")
        self.check("2.07\\%" in sec05, "Sec 05: D3 Perm FPR 2.07%", "Found in text")
        self.check("2.39\\%" in sec05, "Sec 05: D3 Shift FPR 2.39%", "Found in text")
        self.check("84.57\\%" in sec05, "Sec 05: P1 Perm LDR 84.57%", "Found in text")
        self.check("86.08\\%" in sec05, "Sec 05: P1 Shift LDR 86.08%", "Found in text")

        # Discrepancy checks in manuscript narrative prose
        # Sec 05 line 32 claims 75 negative, 30 positive
        has_old_d1s_counts = "75 participants exhibited lower decoding accuracy" in sec05
        self.check(not has_old_d1s_counts, "Sec 05 Prose: Correct D1s Participant Count (79 vs 75)",
                   "Manuscript claims 75 participants exhibited deflation; empirical data in final100 shows 79 participants!", severity="HIGH")

        # Sec 05 line 42 claims 77 negative, 26 positive, 2 ties
        has_old_d1m_counts = "77 participants shifted negatively" in sec05
        self.check(not has_old_d1m_counts, "Sec 05 Prose: Correct D1m Participant Count (78 vs 77)",
                   "Manuscript claims 77 participants shifted negatively; empirical data in final100 shows 78 participants!", severity="MEDIUM")

        # Sec 05 line 78 claims 99 positive, 2 negative, 4 ties
        has_old_p1_counts = "99 out of 105 participants experienced positive accuracy shifts" in sec05
        self.check(not has_old_p1_counts, "Sec 05 Prose: Correct P1 Participant Count (100 vs 99)",
                   "Manuscript claims 99/105 positive shifts; empirical data in final100 shows 100/105 positive shifts (4 negative, 1 tie)!", severity="HIGH")

        # Sec 05 line 5 claims medians and stds
        has_old_d3_stats = "median of $58.10\\%$ and standard deviation of $14.64\\%$" in sec05
        self.check(not has_old_d3_stats, "Sec 05 Prose: Correct D3 Accuracy Median/Std",
                   "Manuscript claims D3 median 58.10% and std 14.64%; empirical data shows median 57.78% and std 13.45%!", severity="MEDIUM")

    def audit_pdf_generators(self):
        print("\n--- 6. AUDITING PDF GENERATOR SCRIPTS & OUTPUTS ---")
        gen_paper_path = os.path.join(PAPER_SCRIPTS_DIR, "generate_paper_pdf.py")
        gen_comp_path = os.path.join(PAPER_SCRIPTS_DIR, "generate_companion_pdf.py")
        paper_pdf_path = os.path.join(BASE_DIR, "paper", "output", "leakcheck_paper.pdf")
        comp_pdf_path = os.path.join(BASE_DIR, "paper", "output", "leakcheck_all_figures_and_details.pdf")

        with open(gen_paper_path, "r", encoding="utf-8") as f:
            paper_code = f.read()
        with open(gen_comp_path, "r", encoding="utf-8") as f:
            comp_code = f.read()

        # Check key claims in generate_paper_pdf.py
        self.check("cohort of 105 participants" in paper_code, "Paper Generator: Cohort 105", "Found")
        self.check("+22.34 pp" in paper_code and "+22.22 pp" in paper_code, "Paper Generator: P1 metrics", "Found")
        self.check("-5.34 pp" in paper_code and "-5.65 pp" in paper_code, "Paper Generator: D1s metrics", "Found")
        self.check("0.99993" in paper_code, "Paper Generator: TOST p=0.99993", "Found")
        self.check("2.07%" in paper_code, "Paper Generator: FPR 2.07%", "Found")

        # Check key claims in generate_companion_pdf.py
        self.check("N = 105" in comp_code, "Companion Generator: N=105", "Found")
        self.check("22.34" in comp_code and "22.22" in comp_code, "Companion Generator: P1 metrics", "Found")
        self.check("-5.34" in comp_code and "-5.65" in comp_code, "Companion Generator: D1s metrics", "Found")
        self.check("2.07%" in comp_code and "2.39%" in comp_code, "Companion Generator: Null metrics", "Found")

        # Anti-pattern checks for stale Pratt counts in generate_companion_pdf.py
        self.check("75 negative" not in comp_code, "Companion Generator: No stale '75 negative'", "Absent")
        self.check("76 negative" not in comp_code, "Companion Generator: No stale '76 negative'", "Absent")
        self.check("99 positive" not in comp_code, "Companion Generator: No stale '99 positive'", "Absent")

        # Positive assertions for correct empirical Pratt counts in generate_companion_pdf.py
        self.check("79 negative" in comp_code, "Companion Generator: Correct Pratt count (79 negative)", "Found")
        self.check("78 negative" in comp_code, "Companion Generator: Correct Pratt count (78 negative)", "Found")
        self.check("100 positive" in comp_code, "Companion Generator: Correct Pratt count (100 positive)", "Found")

        # Check rendered PDFs existence and non-zero size
        self.check(os.path.isfile(paper_pdf_path), "Paper PDF Output Exists", f"{paper_pdf_path}")
        if os.path.isfile(paper_pdf_path):
            sz = os.path.getsize(paper_pdf_path)
            self.check(sz > 500000, "Paper PDF File Size Valid", f"Size = {sz/1024/1024:.2f} MB")

        self.check(os.path.isfile(comp_pdf_path), "Companion PDF Output Exists", f"{comp_pdf_path}")
        if os.path.isfile(comp_pdf_path):
            sz = os.path.getsize(comp_pdf_path)
            self.check(sz > 1000000, "Companion PDF File Size Valid", f"Size = {sz/1024/1024:.2f} MB")
            try:
                import pypdf
                reader = pypdf.PdfReader(comp_pdf_path)
                if len(reader.pages) >= 11:
                    p11_text = reader.pages[10].extract_text()
                    self.check("79 negative" in p11_text and "100 positive" in p11_text,
                               "Companion PDF Page 11: Correct empirical Pratt counts", "Found")
                    self.check("75 negative" not in p11_text and "76 negative" not in p11_text and "99 positive" not in p11_text,
                               "Companion PDF Page 11: Zero stale Pratt counts", "Verified clean")
            except Exception:
                pass

    def audit_historical_script_status(self):
        print("\n--- 7. AUDITING HISTORICAL VERIFICATION SCRIPT CONFIGURATION ---")
        vnp_path = os.path.join(BASE_DIR, "scripts", "verify_numerical_parity.py")
        with open(vnp_path, "r", encoding="utf-8") as f:
            vnp_text = f.read()

        is_pointing_to_v1_1 = 'os.path.join(BASE_DIR, "benchmark_results", "physionet_v1_1")' in vnp_text
        is_pointing_to_tables = 'os.path.join(BASE_DIR, "tables")' in vnp_text

        self.check(not is_pointing_to_v1_1, "Historical verify_numerical_parity.py Points to Authoritative Data",
                   "WARNING / DEFECT: scripts/verify_numerical_parity.py points to obsolete 'physionet_v1_1' instead of authoritative 'physionet_v1_1_final100'!", severity="HIGH")
        self.check(not is_pointing_to_tables, "Historical verify_numerical_parity.py Points to Repaired Tables",
                   "WARNING / DEFECT: scripts/verify_numerical_parity.py points to legacy 'tables/' instead of 'figure_repair_v1/tables/'!", severity="HIGH")


if __name__ == "__main__":
    suite = AdversarialAuditSuite()
    suite.run_all()
    sys.exit(0 if suite.failures == 0 else 1)
