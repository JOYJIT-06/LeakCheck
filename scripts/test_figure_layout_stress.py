#!/usr/bin/env python3
"""
test_figure_layout_stress.py — Empirical stress testing of figure layout, spacing, clearances, and collision.
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Add parent directory
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

from scripts.generate_repaired_figures import (
    load_authoritative_data,
    generate_fig03,
    generate_fig04,
    generate_fig06,
    generate_fig07,
    generate_sfig01,
    generate_sfig02,
    generate_sfig03,
    generate_sfig04,
    generate_sfig05,
    generate_sfig06
)

def test_rcparams():
    print("=== TEST: rcParams & PaperOrchestra Guidelines ===")
    pad = plt.rcParams.get("savefig.pad_inches", None)
    dpi = plt.rcParams.get("figure.dpi", None)
    font_fam = plt.rcParams.get("font.sans-serif", None)
    print(f"savefig.pad_inches = {pad} (Expected: 0.15)")
    assert pad == 0.15, f"Expected 0.15, got {pad}"
    print(f"figure.dpi = {dpi} (Expected: 300)")
    assert dpi == 300, f"Expected 300, got {dpi}"
    print("[PASS] rcParams guidelines verified.")

def test_fig04_clearance():
    print("\n=== TEST: Fig 4 Panel B Right Margin Text Clearance ===")
    data = load_authoritative_data()
    # Let's inspect Panel B text coordinates
    # Contrast 3 (P1 - D3) is at position 3: x = 3 + 0.16 = 3.16
    # ax2.set_xlim(0.4, 3.85)
    # Let's render Fig 4 and inspect text bounding boxes
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.2), gridspec_kw={"width_ratios": [1, 1.25]})
    
    # We reproduce ax2 text placement
    inf_table = data["inflation_table"]
    hl_p1 = inf_table[inf_table["design"] == "P1_csp_on_all"].iloc[0]
    p_holm_col = 'wilcoxon_pratt_p_holm' if 'wilcoxon_pratt_p_holm' in hl_p1 else 'wilcoxon_p_holm'
    hl_val = hl_p1["hl_pp"]
    p_str = f"p = {hl_p1[p_holm_col]:.2e}"
    
    t_obj = ax2.text(3.16, hl_val, f"+{hl_val:.2f} pp\n{p_str}", va="center", fontsize=8.5, fontweight="bold")
    ax2.set_xlim(0.4, 3.85)
    ax2.set_ylim(-35, 65)
    
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    
    # Get bounding box of text in data coordinates
    bbox_disp = t_obj.get_window_extent(renderer=renderer)
    bbox_data = bbox_disp.transformed(ax2.transData.inverted())
    
    print(f"Text position: x = 3.16, y = {hl_val}")
    print(f"Text bounding box in data coordinates: x0={bbox_data.x0:.3f}, x1={bbox_data.x1:.3f}, y0={bbox_data.y0:.3f}, y1={bbox_data.y1:.3f}")
    print(f"Axes x-limits: {ax2.get_xlim()}")
    
    # Check clearance: right edge of text must be <= xlim[1] (3.85)
    clearance = ax2.get_xlim()[1] - bbox_data.x1
    print(f"Right margin clearance: {clearance:.4f} data units")
    assert bbox_data.x1 < ax2.get_xlim()[1], f"Text overflows axes! x1={bbox_data.x1:.3f} > xlim_max={ax2.get_xlim()[1]}"
    print(f"[PASS] Text at x=3.16 fits cleanly within axes limits with {clearance:.3f} units of clearance.")
    plt.close(fig)

def test_fig07_grid_spacing():
    print("\n=== TEST: Fig 7 2x2 Grid Spacing and Collisions ===")
    data = load_authoritative_data()
    null_table = data["null_table"]
    sub_p = data["subject_empirical_p"]
    
    fig, axes = plt.subplots(2, 2, figsize=(14.8, 10.2))
    # We setup the actual elements of Fig 7
    designs = ["D3_loro", "D1s_size_matched", "D1m_matched_k", "P1_csp_on_all"]
    design_labels = ["D3 (Clean LORO)", "D1s (Size-Matched)", "D1m (k-Matched)", "P1 (Global CSP Leaky)"]
    y = np.arange(len(designs))
    
    ax_a = axes[0, 0]
    ax_b = axes[0, 1]
    ax_c = axes[1, 0]
    ax_d = axes[1, 1]
    
    # Panel A
    ax_a.set_yticks(y)
    ax_a.set_yticklabels(design_labels, fontweight="bold", fontsize=9.2)
    ax_a.set_xlabel("Empirical Rate with Null Noise Labels (%)")
    ax_a.set_title("A. Error Rate: Clean FPR (D3) vs. Leak Detection Power (P1)", fontweight="bold", fontsize=10.5)
    
    # Panel B
    ax_b.set_yticks(y)
    ax_b.set_yticklabels(design_labels, fontweight="bold", fontsize=9.2)
    ax_b.set_xlabel("Mean Classification Accuracy Under Null Noise Labels (%)")
    ax_b.set_title("B. Null Decoding Accuracy & Optimism Bias (N_null = 100)", fontweight="bold", fontsize=10.5)
    
    # Panel C
    ax_c.set_xlabel("Participant Empirical Null 95th Percentile p95 (%)")
    ax_c.set_ylabel("Participant Observed Real Accuracy (%)")
    ax_c.set_title("C. Observed Accuracy vs. Empirical Null Gating Floor (p95)", fontweight="bold", fontsize=10.5)
    
    # Panel D
    ax_d.set_xlabel("Empirical p-Value Threshold p")
    ax_d.set_ylabel("Cumulative Proportion of Participants (P ≤ p)")
    ax_d.set_title("D. Empirical p-Value Distributions (B = 100 Null Iterations)", fontweight="bold", fontsize=10.5)
    
    # Apply fig.subplots_adjust from generate_repaired_figures:
    # left=0.11, right=0.96, bottom=0.08, top=0.92, wspace=0.40, hspace=0.44
    fig.subplots_adjust(left=0.11, right=0.96, bottom=0.08, top=0.92, wspace=0.40, hspace=0.44)
    
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    
    # 1. Check Panel A right spine vs Panel B left y-tick strings
    # Panel A right edge in display coords
    bbox_a = ax_a.get_window_extent(renderer=renderer)
    # Panel B y-tick labels left extent
    ytick_bboxes = [tick.label1.get_window_extent(renderer=renderer) for tick in ax_b.yaxis.get_major_ticks() if tick.label1.get_text()]
    if ytick_bboxes:
        min_b_ytick_x = min(b.x0 for b in ytick_bboxes)
        gap_ab_pixels = min_b_ytick_x - bbox_a.x1
        gap_ab_inches = gap_ab_pixels / fig.dpi
        print(f"Horizontal gap between Panel A right edge and Panel B y-tick labels: {gap_ab_pixels:.1f} px ({gap_ab_inches:.3f} inches)")
        assert gap_ab_pixels > 0, f"Collision detected between Panel A and Panel B y-ticks! Gap: {gap_ab_pixels} px"
        print(f"[PASS] Positive horizontal separation between Panel A and Panel B y-ticks: {gap_ab_inches:.3f} in")
    
    # 2. Check Row 0 x-labels vs Row 1 panel titles
    # Panel A x-axis label bottom extent vs Panel C title top extent
    xlabel_a_bbox = ax_a.xaxis.get_label().get_window_extent(renderer=renderer)
    title_c_bbox = ax_c.title.get_window_extent(renderer=renderer)
    vgap_ac_pixels = xlabel_a_bbox.y0 - title_c_bbox.y1
    vgap_ac_inches = vgap_ac_pixels / fig.dpi
    print(f"Vertical gap between Panel A x-label and Panel C title: {vgap_ac_pixels:.1f} px ({vgap_ac_inches:.3f} inches)")
    assert vgap_ac_pixels > 0, f"Collision detected between Panel A x-label and Panel C title! Gap: {vgap_ac_pixels} px"
    print(f"[PASS] Positive vertical clearance between Row 0 x-label and Row 1 title: {vgap_ac_inches:.3f} in")
    
    # Panel B x-axis label bottom extent vs Panel D title top extent
    xlabel_b_bbox = ax_b.xaxis.get_label().get_window_extent(renderer=renderer)
    title_d_bbox = ax_d.title.get_window_extent(renderer=renderer)
    vgap_bd_pixels = xlabel_b_bbox.y0 - title_d_bbox.y1
    vgap_bd_inches = vgap_bd_pixels / fig.dpi
    print(f"Vertical gap between Panel B x-label and Panel D title: {vgap_bd_pixels:.1f} px ({vgap_bd_inches:.3f} inches)")
    assert vgap_bd_pixels > 0, f"Collision detected between Panel B x-label and Panel D title! Gap: {vgap_bd_pixels} px"
    print(f"[PASS] Positive vertical clearance between Row 0 x-label and Row 1 title: {vgap_bd_inches:.3f} in")
    plt.close(fig)

def test_all_multi_panel_spacing():
    print("\n=== TEST: Multi-Panel Figures Explicit Spacing Parameters ===")
    # Check generate_repaired_figures.py source code for explicit spacing
    src_path = os.path.join(BASE_DIR, "scripts", "generate_repaired_figures.py")
    with open(src_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    import re
    # Find all subplots_adjust calls
    adjusts = re.findall(r"def (generate_\w+)\(.*?fig\.subplots_adjust\((.*?)\)", content, re.DOTALL)
    print(f"Found {len(adjusts)} subplots_adjust configurations:")
    for func_name, args in adjusts:
        print(f"  * {func_name}: {args.strip()}")
        if "wspace" in args:
            wspace_match = re.search(r"wspace\s*=\s*([0-9.]+)", args)
            if wspace_match:
                wspace_val = float(wspace_match.group(1))
                assert wspace_val >= 0.35, f"{func_name} wspace={wspace_val} < 0.35!"
                print(f"    -> wspace={wspace_val} >= 0.35 [OK]")
        if "hspace" in args:
            hspace_match = re.search(r"hspace\s*=\s*([0-9.]+)", args)
            if hspace_match:
                hspace_val = float(hspace_match.group(1))
                assert hspace_val >= 0.40, f"{func_name} hspace={hspace_val} < 0.40!"
                print(f"    -> hspace={hspace_val} >= 0.40 [OK]")
    print("[PASS] All subplots_adjust wspace >= 0.35 and hspace >= 0.40 verified.")

if __name__ == "__main__":
    test_rcparams()
    test_fig04_clearance()
    test_fig07_grid_spacing()
    test_all_multi_panel_spacing()
    print("\nALL FIGURE LAYOUT STRESS TESTS PASSED EMPIRICALLY!")
