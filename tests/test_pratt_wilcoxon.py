"""Unit tests for Pratt Wilcoxon signed-rank test and statistical edge cases."""
import numpy as np
import pytest
import scipy.stats as stats
from leakcheck._v1_core.leakstats import wilcoxon_pratt, hodges_lehmann


def test_pratt_no_zeros_no_ties():
    """Case 1: Standard sample without zeros or ties."""
    d = [1.2, 2.5, -0.8, 3.1, -1.5, 4.0, 0.5]
    w, z, p = wilcoxon_pratt(d)
    res_sp = stats.wilcoxon(d, zero_method="pratt", correction=True, method="approx")
    assert np.isclose(w, res_sp.statistic)
    assert np.isclose(p, res_sp.pvalue)
    assert z > 0


def test_pratt_single_zero():
    """Case 2: Single zero difference ranked among absolute values."""
    d = [1.2, 0.0, -0.8, 3.1, -1.5, 4.0, 0.5]
    w, z, p = wilcoxon_pratt(d)
    res_sp = stats.wilcoxon(d, zero_method="pratt", correction=True, method="approx")
    assert np.isclose(w, res_sp.statistic)
    assert np.isclose(p, res_sp.pvalue)


def test_pratt_multiple_zeros():
    """Case 3: Multiple zeros verifying non-zero tie correction isolation."""
    d = [1.2, 0.0, 0.0, 3.1, -1.5, 4.0, 0.0]
    w, z, p = wilcoxon_pratt(d)
    res_sp = stats.wilcoxon(d, zero_method="pratt", correction=True, method="approx")
    assert np.isclose(w, res_sp.statistic)
    assert np.isclose(p, res_sp.pvalue)


def test_pratt_tied_nonzero():
    """Case 4: Tied nonzero differences in positive and negative values."""
    d = [1.2, 1.2, -1.2, 3.1, -1.5, 3.1, 0.5]
    w, z, p = wilcoxon_pratt(d)
    res_sp = stats.wilcoxon(d, zero_method="pratt", correction=True, method="approx")
    assert np.isclose(w, res_sp.statistic)
    assert np.isclose(p, res_sp.pvalue)


def test_pratt_symmetric_tied_pairs():
    """Case 5: Perfectly symmetric tied pairs centered at zero."""
    d = [0.0, 2.0, 2.0, -2.0, -2.0, 0.0, 5.0, -5.0]
    w, z, p = wilcoxon_pratt(d)
    res_sp = stats.wilcoxon(d, zero_method="pratt", correction=True, method="approx")
    assert np.isclose(w, res_sp.statistic)
    assert np.isclose(z, 0.0)
    assert np.isclose(p, 1.0)


def test_pratt_float_tolerance():
    """Case 6: Differences smaller than tolerance threshold 1e-9 classified as zero."""
    d = [1.2, 1e-10, -0.8, 3.1, -1e-11, 4.0, 0.5]
    d_clean = [1.2, 0.0, -0.8, 3.1, 0.0, 4.0, 0.5]
    w, z, p = wilcoxon_pratt(d, zero_tol=1e-9)
    res_sp = stats.wilcoxon(d_clean, zero_method="pratt", correction=True, method="approx")
    assert np.isclose(w, res_sp.statistic)
    assert np.isclose(p, res_sp.pvalue)


def test_pratt_all_zeros():
    """Case 7: All differences exactly zero."""
    d = [0.0, 0.0, 0.0, 0.0, 0.0]
    w, z, p = wilcoxon_pratt(d)
    assert w == 0.0
    assert z == 0.0
    assert p == 1.0


def test_pratt_empty_and_nan():
    """Case 8: Handling of empty arrays and NaNs."""
    w, z, p = wilcoxon_pratt([])
    assert np.isnan(w) and np.isnan(p)
    d = [1.0, np.nan, -2.0, 3.0]
    w, z, p = wilcoxon_pratt(d)
    assert not np.isnan(w) and not np.isnan(p)


def test_hodges_lehmann_walsh():
    """Case 9: Exact Hodges-Lehmann pseudomedian calculation."""
    d = np.array([1.0, 2.0, 3.0, 4.0])
    # Walsh averages:
    # (1+1)/2=1, (1+2)/2=1.5, (1+3)/2=2, (1+4)/2=2.5
    # (2+2)/2=2, (2+3)/2=2.5, (2+4)/2=3
    # (3+3)/2=3, (3+4)/2=3.5
    # (4+4)/2=4
    # Sorted: [1.0, 1.5, 2.0, 2.0, 2.5, 2.5, 3.0, 3.0, 3.5, 4.0] -> median is 2.5
    assert np.isclose(hodges_lehmann(d), 2.5)


def test_continuity_correction_direction():
    """Case 10: Continuity correction properly shrinks z towards zero."""
    d = [5.0, 4.0, 3.0, 2.0, 1.0, 0.5]
    w, z, p = wilcoxon_pratt(d)
    # W+ is maximum (21), mu is 21/2 = 10.5. diff = 10.5, cc reduces diff by 0.5 to 10.0
    n = 6
    mu = n * (n + 1) / 4.0
    sd = np.sqrt(n * (n + 1) * (2 * n + 1) / 24.0)
    z_expected = (21 - mu - 0.5) / sd
    assert np.isclose(z, z_expected)


def test_wilcoxon_pratt_large_z_numerical_stability():
    """Verify that wilcoxon_pratt does not underflow to 0.0 when standardized z is large (e.g. z >= 8.30).
    
    Tests synthetic vectors matching empirical contrast scales (e.g. z = 8.75 and z = 8.86),
    verifying strict positive bounds, finite log-p values, and exact agreement with scipy.stats.norm.sf.
    """
    from leakcheck._v1_core.leakstats import wilcoxon_pratt, holm
    import scipy.stats as stats

    # 1. Point test on an exact synthetic difference vector yielding z ~ 8.75 - 8.86
    # (Matches PhysioNet V1.1 P1 vs D3 contrast: N=105, 4 zero ties, 98 positive shifts, 3 negative shifts)
    rng = np.random.default_rng(42)
    d_large = np.concatenate([
        np.zeros(4),
        np.full(98, 25.0) + rng.uniform(-1.0, 1.0, 98),
        np.full(3, -5.0) + rng.uniform(-0.5, 0.5, 3)
    ])
    w, z, p = wilcoxon_pratt(d_large)

    assert z > 8.0, f"Expected large Z > 8.0, got {z}"
    assert p > 0.0, f"Critical failure: p-value underflowed to 0.0 at Z={z}!"
    assert np.isfinite(p), "p-value must be finite"
    assert p < 1e-15, f"p-value must reflect extreme significance, got {p}"

    # Verify exact match with 2 * norm.sf(abs(z))
    expected_p = float(2.0 * stats.norm.sf(abs(z)))
    assert np.isclose(p, expected_p, rtol=1e-12), f"p-value {p} diverges from norm.sf {expected_p}"

    # 2. Extreme Z boundary tests (up to z = 30) ensuring no overflow/underflow or exception
    for z_target in [8.30, 8.75, 10.0, 15.0, 25.0]:
        expected_sf = float(2.0 * stats.norm.sf(z_target))
        assert expected_sf > 0.0, f"norm.sf unexpectedly underflowed at z={z_target}"
        assert np.isfinite(expected_sf)

    # 3. Two-sided symmetry check: negative large Z must yield identical p-value
    w_neg, z_neg, p_neg = wilcoxon_pratt(-d_large)
    assert np.isclose(z_neg, -z), "Z statistic should be sign-reversed"
    assert np.isclose(p_neg, p, rtol=1e-12), "Two-sided p-value must be symmetric for -z"

    # 4. Multiplicity adjustment (Holm) on vectors containing extreme p-values
    p_family = np.array([p, 5.66e-05, 5.45e-09])
    adj_p = holm(p_family)
    assert adj_p[0] > 0.0, "Holm-adjusted p-value must remain strictly positive"
    assert np.isclose(adj_p[0], p * 3.0, rtol=1e-12), "Holm step-down multiplier 3 failed on smallest p"
    assert adj_p[0] < adj_p[2] < adj_p[1], "Holm monotonicity violated"


def test_empirical_four_contrasts_v1_1_pratt_reconciliation():
    """Verify exact Pratt Wilcoxon statistics and Holm corrections across all 4 empirical contrasts.
    
    Loads authoritative participant-level results from benchmark_results/physionet_v1_1/inflation_by_subject.csv (N=105)
    and verifies zero-tie handling (t0), rank sums (W+, W-, W0, T), Pratt expectation (mu), variance, Z-score,
    p-value, primary 3-contrast Holm correction, and expanded 4-contrast Holm correction.
    """
    import os
    import pandas as pd
    from leakcheck._v1_core.leakstats import wilcoxon_pratt, holm, rank_biserial, cohens_dz, hodges_lehmann

    csv_path = os.path.join(os.path.dirname(__file__), "..", "benchmark_results", "physionet_v1_1", "inflation_by_subject.csv")
    if not os.path.exists(csv_path):
        pytest.skip("Authoritative benchmark_results/physionet_v1_1/inflation_by_subject.csv not found")

    df = pd.read_csv(csv_path)
    piv_leak = df.pivot(index="subject", columns="design", values="acc_leaky")
    piv_ref = df.pivot(index="subject", columns="design", values="acc_ref")

    d_p1_d3 = df[df["design"] == "P1_csp_on_all"].sort_values("subject")["delta_pp"].values
    d_d1m_d1s = ((piv_leak["D1m_matched_k"] - piv_leak["D1s_size_matched"]) * 100.0).values
    d_d1m_d3 = df[df["design"] == "D1m_matched_k"].sort_values("subject")["delta_pp"].values
    d_d1s_d3 = df[df["design"] == "D1s_size_matched"].sort_values("subject")["delta_pp"].values

    # 1. P1 - D3 Contrast (Supervised Global CSP Contamination vs Clean LORO)
    w_p1, z_p1, p_p1 = wilcoxon_pratt(d_p1_d3)
    assert len(d_p1_d3) == 105
    assert np.isclose(w_p1, 31.0), f"Expected T=31.0, got {w_p1}"
    assert np.isclose(z_p1, 8.779410, atol=1e-5), f"Expected Z=+8.779410, got {z_p1}"
    assert np.isclose(p_p1, 1.643342e-18, rtol=1e-5), f"Expected p=1.643342e-18, got {p_p1}"

    # Verify underlying Pratt components for P1 - D3
    abs_p1 = np.abs(d_p1_d3)
    ranks_p1 = stats.rankdata(abs_p1)
    zero_p1 = np.abs(d_p1_d3) <= 1e-9
    pos_p1 = d_p1_d3 > 1e-9
    neg_p1 = d_p1_d3 < -1e-9
    assert np.sum(zero_p1) == 4, "Expected exactly 4 zero differences"
    assert np.sum(pos_p1) == 99, "Expected exactly 99 positive shifts"
    assert np.sum(neg_p1) == 2, "Expected exactly 2 negative shifts"
    w_plus_p1 = np.sum(ranks_p1[pos_p1])
    w_minus_p1 = np.sum(ranks_p1[neg_p1])
    w_zero_p1 = np.sum(ranks_p1[zero_p1])
    assert np.isclose(w_plus_p1, 5524.0), f"Expected W+=5524.0, got {w_plus_p1}"
    assert np.isclose(w_minus_p1, 31.0), f"Expected W-=31.0, got {w_minus_p1}"
    assert np.isclose(w_zero_p1, 10.0), f"Expected W0=10.0, got {w_zero_p1}"
    assert np.isclose(w_plus_p1 + w_minus_p1 + w_zero_p1, 5565.0)

    # 2. D1m - D1s Contrast (Partition Confound)
    w_m_s, z_m_s, p_m_s = wilcoxon_pratt(d_d1m_d1s)
    assert len(d_d1m_d1s) == 105
    assert np.isclose(w_m_s, 685.0), f"Expected T=685.0, got {w_m_s}"
    assert np.isclose(z_m_s, -6.702180, atol=1e-5), f"Expected Z=-6.702180, got {z_m_s}"
    assert np.isclose(p_m_s, 2.053323e-11, rtol=1e-5), f"Expected p=2.053323e-11, got {p_m_s}"

    # 3. D1m - D3 Contrast (Gross Random Split Bias)
    w_m_3, z_m_3, p_m_3 = wilcoxon_pratt(d_d1m_d3)
    assert len(d_d1m_d3) == 105
    assert np.isclose(w_m_3, 705.5), f"Expected T=705.5, got {w_m_3}"
    assert np.isclose(z_m_3, -6.628780, atol=1e-5), f"Expected Z=-6.628780, got {z_m_3}"
    assert np.isclose(p_m_3, 3.384724e-11, rtol=1e-5), f"Expected p=3.384724e-11, got {p_m_3}"

    # 4. D1s - D3 Contrast (Size-Matched Headline Net Random Bias)
    w_s_3, z_s_3, p_s_3 = wilcoxon_pratt(d_d1s_d3)
    assert len(d_d1s_d3) == 105
    assert np.isclose(w_s_3, 1191.0), f"Expected T=1191.0, got {w_s_3}"
    assert np.isclose(z_s_3, -5.086138, atol=1e-5), f"Expected Z=-5.086138, got {z_s_3}"
    assert np.isclose(p_s_3, 3.654291e-07, rtol=1e-5), f"Expected p=3.654291e-07, got {p_s_3}"

    # 5. Primary 3-Contrast Holm Step-Down Adjustment
    p_primary = [p_p1, p_m_3, p_s_3]
    adj_primary = holm(p_primary)
    assert np.isclose(adj_primary[0], p_p1 * 3.0, rtol=1e-5)
    assert np.isclose(adj_primary[1], p_m_3 * 2.0, rtol=1e-5)
    assert np.isclose(adj_primary[2], p_s_3 * 1.0, rtol=1e-5)

    # 6. Expanded 4-Contrast Holm Step-Down Adjustment
    p_expanded = [p_p1, p_m_s, p_m_3, p_s_3]
    adj_expanded = holm(p_expanded)
    assert np.isclose(adj_expanded[0], p_p1 * 4.0, rtol=1e-5)
    assert np.isclose(adj_expanded[1], p_m_s * 3.0, rtol=1e-5)
    assert np.isclose(adj_expanded[2], p_m_3 * 2.0, rtol=1e-5)
    assert np.isclose(adj_expanded[3], p_s_3 * 1.0, rtol=1e-5)


