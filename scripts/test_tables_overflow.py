#!/usr/bin/env python3
"""
test_tables_overflow.py — Measure cell text overflow and clipping across all companion tables.
"""

import os
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "paper"))
sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))
from generate_companion_pdf import create_page, render_table_grid, TABLE_DIR

def run_overflow_audit():
    print("=== EMPIRICAL TABLE CELL OVERFLOW AUDIT ===")
    
    # 1. Page 18
    fig, ax = create_page()
    df1 = pd.read_csv(os.path.join(TABLE_DIR, "table01.csv"))
    t1 = render_table_grid(ax, df1, [0.08, 0.58, 0.84, 0.38], col_widths=[0.36, 0.14, 0.14, 0.36], font_size=5.8)
    df4 = pd.read_csv(os.path.join(TABLE_DIR, "table04.csv"))
    df4_sub = df4[['Native Sampling Rate (Hz)', 'Participant Count', 'Percentage of Cohort', 'Total Epochs Analyzed', 'Samples per 4.0s Epoch', 'Channel Count', 'Spatial Covariance Dimension', 'SVD Rank Post-CAR']]
    t4 = render_table_grid(ax, df4_sub, [0.08, 0.40, 0.84, 0.14], font_size=6.2)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    
    def check_table(t, name):
        ov = 0
        samples = []
        for (r, c), cell in t.get_celld().items():
            txt = cell.get_text().get_text()
            if not txt: continue
            cb = cell.get_window_extent(renderer)
            tb = cell.get_text().get_window_extent(renderer)
            if tb.width > cb.width * 1.05:
                ov += 1
                if len(samples) < 2:
                    samples.append(f'"{txt[:28]}" ({tb.width:.1f} > {cb.width:.1f})')
        print(f"  {name:20s}: {ov:2d} overflows / {len(t.get_celld()):3d} cells. Examples: {samples}")
        return ov

    ov_t1 = check_table(t1, "Table 1 (Page 18)")
    ov_t4 = check_table(t4, "Table 4 (Page 18)")
    plt.close(fig)

    # 2. Page 19
    fig, ax = create_page()
    df2 = pd.read_csv(os.path.join(TABLE_DIR, "table02.csv"))
    pA_cols = ['Contrast', 'Comparison Role', 'N', 'Mean Diff (pp)', 'Median Diff (pp)', 'Hodges-Lehmann (pp)', '95% BCa CI (pp)']
    pB_cols = ['Contrast', 'Pratt W', 'Pratt Z', 'Pratt p-val', 'Holm Adj p', 'Rank-Biserial r', "Cohen's dz", 'TOST p (±2pp)', 'Equivalent']
    df15 = pd.read_csv(os.path.join(TABLE_DIR, "table15.csv"))
    t2a = render_table_grid(ax, df2[pA_cols], [0.08, 0.81, 0.84, 0.12], font_size=5.8)
    t2b = render_table_grid(ax, df2[pB_cols], [0.08, 0.66, 0.84, 0.12], font_size=5.5)
    t15 = render_table_grid(ax, df15, [0.08, 0.47, 0.84, 0.15], font_size=6.2)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t2a = check_table(t2a, "Table 2A (Page 19)")
    ov_t2b = check_table(t2b, "Table 2B (Page 19)")
    ov_t15 = check_table(t15, "Table 15 (Page 19)")
    plt.close(fig)

    # 3. Page 20 (Table 3)
    fig, ax = create_page()
    df3 = pd.read_csv(os.path.join(TABLE_DIR, "table03.csv"))
    t3 = render_table_grid(ax, df3, [0.05, 0.50, 0.90, 0.46],
                           col_widths=[0.05, 0.18, 0.20, 0.18, 0.11, 0.13, 0.15], font_size=5.2)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t3 = check_table(t3, "Table 3 (Page 20)")
    plt.close(fig)

    # 4. Page 21 (Table 6 & 8)
    fig, ax = create_page()
    df6 = pd.read_csv(os.path.join(TABLE_DIR, "table06.csv"))
    cols6 = ['Contrast', 'Total Pairs N', 'Zero Diff t0', 'Pos Shifts (d>0)', 'Neg Shifts (d<0)', 'Pratt W (Statistic T)', 'Pratt Standardized Z', 'Pratt p-value', 'Primary 3-Contrast Holm p', 'Matched-Pairs Rank-Biserial r']
    df8 = pd.read_csv(os.path.join(TABLE_DIR, "table08.csv"))
    t6 = render_table_grid(ax, df6[cols6], [0.06, 0.76, 0.88, 0.19], font_size=5.4)
    t8 = render_table_grid(ax, df8, [0.06, 0.51, 0.88, 0.19], font_size=5.5)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t6 = check_table(t6, "Table 6 (Page 21)")
    ov_t8 = check_table(t8, "Table 8 (Page 21)")
    plt.close(fig)

    # 5. Page 22 (Table 7 & 9)
    fig, ax = create_page()
    df7 = pd.read_csv(os.path.join(TABLE_DIR, "table07.csv"))
    cols7 = ['Contrast', 'Bootstrap Resamples B', 'Estimator Type', 'Point Estimate (pp)', '95% BCa Lower Bound (pp)', '95% BCa Upper Bound (pp)', 'Confidence Margin Width (pp)', 'CI Method', 'Deterministic Seed']
    df9 = pd.read_csv(os.path.join(TABLE_DIR, "table09.csv"))
    cols9 = ['Contrast', 'Equivalence Margin Delta_E (pp)', 'Observed Mean Diff (pp)', 'Standard Error SE (pp)', 'Lower Bound t (Delta > -2.0)', 'Lower Bound p', 'Upper Bound t (Delta < +2.0)', 'Overall TOST p-value', '90% CI for Mean Diff (pp)', 'Equivalence Decision']
    t7 = render_table_grid(ax, df7[cols7], [0.06, 0.76, 0.88, 0.19], font_size=5.5)
    t9 = render_table_grid(ax, df9[cols9], [0.05, 0.51, 0.90, 0.19], font_size=5.2)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t7 = check_table(t7, "Table 7 (Page 22)")
    ov_t9 = check_table(t9, "Table 9 (Page 22)")
    plt.close(fig)

    # 6. Page 23 (Tables 10, 11, 13)
    fig, ax = create_page()
    df10 = pd.read_csv(os.path.join(TABLE_DIR, "table10.csv"))
    df11 = pd.read_csv(os.path.join(TABLE_DIR, "table11.csv"))
    df13 = pd.read_csv(os.path.join(TABLE_DIR, "table13.csv"))
    t10 = render_table_grid(ax, df10, [0.06, 0.84, 0.88, 0.11], font_size=5.6)
    t11 = render_table_grid(ax, df11, [0.06, 0.61, 0.88, 0.17], font_size=5.5)
    t13 = render_table_grid(ax, df13, [0.06, 0.44, 0.88, 0.12], font_size=5.6)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t10 = check_table(t10, "Table 10 (Page 23)")
    ov_t11 = check_table(t11, "Table 11 (Page 23)")
    ov_t13 = check_table(t13, "Table 13 (Page 23)")
    plt.close(fig)

    # 7. Page 24 (Table 12A & 12B)
    fig, ax = create_page()
    df12 = pd.read_csv(os.path.join(TABLE_DIR, "table12.csv"))
    cols12 = ['Null Model Type', 'Cross-Validation Scheme', 'Mean Null Acc (%)', 'Net Optimism Bias (pp)', '95% Bootstrap CI (pp)', 'False Positive / Detection Rate (%)', '95% Wilson Score CI (%)', 'Evaluation Role & Interpretation']
    t12 = render_table_grid(ax, df12[cols12], [0.05, 0.62, 0.90, 0.33], font_size=5.4)
    pB_data = [
        ["Diagnostic Test", "Observed Metric", "Theoretical Benchmark", "Inferential Finding & Status"],
        ["Wald-Wolfowitz Runs Test", "49.5% Bernoulli sequence", "50.0% random expectation", "Trial label sequence is stationary within runs (p = 0.88)"],
        ["Run Decodability (Run Classification)", "84.50% multi-class accuracy", "33.33% chance level (3 runs)", "Extreme inter-run distribution shift; non-stationarity confirmed"],
        ["Lag-1 Autocorrelation r(1)", "r(1) = 0.103 ± 0.041", "r(1) = 0.000 (independent)", "Weak temporal autocorrelation within trials"],
        ["Noise Burst Invariance (50 µV burst)", "Accuracy change: -0.12 pp", "0.00 pp threshold", "OAS-CSP decoder is invariant to physiological noise bursts"],
        ["Extreme Noise Transient (200 µV burst)", "Accuracy change: -0.45 pp", "0.00 pp threshold", "Adaptive thresholding (τ <= 800 µV) eliminates high-voltage transients"]
    ]
    df_pB = pd.DataFrame(pB_data[1:], columns=pB_data[0])
    t12b = render_table_grid(ax, df_pB, [0.05, 0.35, 0.90, 0.22], font_size=5.5)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t12 = check_table(t12, "Table 12A (Page 24)")
    ov_t12b = check_table(t12b, "Table 12B (Page 24)")
    plt.close(fig)

    # 8. Page 25 (Tables 16, 17, 18)
    fig, ax = create_page()
    df16 = pd.read_csv(os.path.join(TABLE_DIR, "table16.csv"))
    df17 = pd.read_csv(os.path.join(TABLE_DIR, "table17.csv"))
    df18 = pd.read_csv(os.path.join(TABLE_DIR, "table18.csv"))
    cols18 = ['Sprint Day', 'Calendar Date', 'Primary Technical Objective', 'Lead Agent', 'Active Hours', 'QA Test Status']
    t16 = render_table_grid(ax, df16, [0.05, 0.78, 0.90, 0.17], font_size=5.4)
    t17 = render_table_grid(ax, df17, [0.08, 0.53, 0.84, 0.20], font_size=5.8)
    t18 = render_table_grid(ax, df18[cols18], [0.06, 0.24, 0.88, 0.24], font_size=5.4)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t16 = check_table(t16, "Table 16 (Page 25)")
    ov_t17 = check_table(t17, "Table 17 (Page 25)")
    ov_t18 = check_table(t18, "Table 18 (Page 25)")
    plt.close(fig)

    # 9. Page 26 & 27 (Table 14)
    df14 = pd.read_csv(os.path.join(TABLE_DIR, "table14.csv"))
    cols14 = ['Subject', 'Sampling Rate (Hz)', 'Trials (N)', 'D3 LORO (%)', 'D1s Size-Matched (%)', 'P1 Global CSP (%)', 'Δ(D1s - D3) (pp)', 'Δ(P1 - D3) (pp)']
    df14_sub = df14[cols14].copy()
    part1_df = df14_sub.iloc[:53].reset_index(drop=True)
    part2_df = df14_sub.iloc[53:].reset_index(drop=True)

    fig, ax = create_page()
    t14_l1 = render_table_grid(ax, part1_df.iloc[:27], [0.05, 0.12, 0.43, 0.84], font_size=5.2)
    t14_r1 = render_table_grid(ax, part1_df.iloc[27:], [0.52, 0.12, 0.43, 0.84], font_size=5.2)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t14_1 = check_table(t14_l1, "Table 14-L1 (Page 26)") + check_table(t14_r1, "Table 14-R1 (Page 26)")
    plt.close(fig)

    fig, ax = create_page()
    t14_l2 = render_table_grid(ax, part2_df.iloc[:26], [0.05, 0.14, 0.43, 0.82], font_size=5.2)
    t14_r2 = render_table_grid(ax, part2_df.iloc[26:], [0.52, 0.14, 0.43, 0.82], font_size=5.2)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    ov_t14_2 = check_table(t14_l2, "Table 14-L2 (Page 27)") + check_table(t14_r2, "Table 14-R2 (Page 27)")
    plt.close(fig)

    total_overflows = (ov_t1 + ov_t4 + ov_t2a + ov_t2b + ov_t15 + ov_t3 + ov_t6 + ov_t8 + ov_t7 + ov_t9 +
                       ov_t10 + ov_t11 + ov_t13 + ov_t12 + ov_t12b + ov_t16 + ov_t17 + ov_t18 + ov_t14_1 + ov_t14_2)
    print(f"\nTOTAL CELL OVERFLOWS DETECTED: {total_overflows}")

if __name__ == "__main__":
    run_overflow_audit()
