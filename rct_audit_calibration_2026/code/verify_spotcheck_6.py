#!/usr/bin/env python3
"""Zero-AI offline verification script for the Top 6 Level-3 RCT findings.

Runs with Python 3 standard library only (zero external packages) on the exact
printed counts/summary statistics from the primary PMC JATS XMLs.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scanner


def main():
    print("=== HUMAN SPOT-CHECK VERIFIER: TOP 6 LEVEL-3 RCT FINDINGS ===\n")

    # 1. Acute STEMI PCI (10.1186/s13019-024-02699-7, PMC10996115)
    r1 = scanner.exact_2x2(70, 90, 61, 89)
    print("1. Acute STEMI PCI (10.1186/s13019-024-02699-7 | Table 4, TMPG 3)")
    print("   Printed: 70 (77.8) of n=90 vs 61 (68.5) of n=89, P = 0.013")
    print(f"   Recomputed: Pearson p = {r1['pearson']:.6f}, Fisher p = {r1['fisher']:.6f} -> NOT SUPPORTED BY DISPLAYED COUNTS\n")
    assert r1["pearson"] > 0.15 and r1["fisher"] > 0.15

    # 2. ICU ARDS Mortality (10.1002/wjs.12676, PMC12435606)
    r2 = scanner.exact_2x2(12, 62, 20, 62)
    r2_vap = scanner.exact_2x2(9, 62, 16, 62)
    print("2. ICU ARDS Mortality (10.1002/wjs.12676 | Table 7, 28-day mortality & VAP)")
    print("   Printed mortality: 12 (19.35) of n=62 vs 20 (32.26) of n=62, chi2 = 4.128, p = 0.042")
    print(f"   Recomputed mortality: Pearson p = {r2['pearson']:.6f}, Fisher p = {r2['fisher']:.6f}")
    print(f"   Recomputed VAP (9/62 vs 16/62, printed p = 0.038): Pearson p = {r2_vap['pearson']:.6f}, Fisher p = {r2_vap['fisher']:.6f} -> NOT SUPPORTED BY DISPLAYED COUNTS\n")
    assert r2["pearson"] > 0.10 and r2["fisher"] > 0.15 and r2_vap["pearson"] > 0.11

    # 3. Breastfeeding EENC (10.1186/s13006-024-00635-y, PMC11069207)
    best_p = min(
        scanner.exact_2x2(a, 130, b, 128)["pearson"]
        for a in range(131)
        for b in range(129)
        if round(100 * a / 130) == 88 and round(100 * b / 128) == 81
    )
    print("3. Breastfeeding EENC (10.1186/s13006-024-00635-y | Table 2, Exclusive breastfeeding)")
    print("   Printed: 226(88) of n=130 vs 210(81) of n=128, stat header t = 5.556, P = 0.018")
    print(f"   Impossible counts (226 > 130, 210 > 128); lowest rounding-compatible Pearson p for printed n = {best_p:.6f} -> IMPOSSIBLE COUNTS\n")
    assert 226 > 130 and 210 > 128 and best_p > 0.10

    # 4. Chronic Lung Failure (10.1186/s40001-025-02341-9, PMC11827159)
    r4 = scanner.exact_2x2(15, 21, 20, 24)
    print("4. Chronic Lung Failure (10.1186/s40001-025-02341-9 | Table 6, Total efficiency)")
    print("   Printed: 15 (71.42) of n=21 vs 20 (83.33) of n=24, chi2 = 12.016, P = 0.000")
    print(f"   Recomputed: Pearson p = {r4['pearson']:.6f}, Fisher p = {r4['fisher']:.6f} -> NOT SUPPORTED BY DISPLAYED COUNTS\n")
    assert r4["pearson"] > 0.30 and r4["fisher"] > 0.45

    # 5. SGLT2i Diabetes Safety (10.7759/cureus.14268, PMC8090899)
    r5_uti = scanner.exact_2x2(7, 155, 14, 150)
    r5_gen = scanner.exact_2x2(6, 155, 11, 150)
    print("5. SGLT2i Diabetes Safety (10.7759/cureus.14268 | UTI & Genital infection)")
    print(f"   Printed UTI: 7 (4.5%) of n=155 vs 14 (9.3%) of n=150, p = 0.002 -> Pearson p = {r5_uti['pearson']:.6f}, Fisher p = {r5_uti['fisher']:.6f}")
    print(f"   Printed Genital: 6 (3.8%) of n=155 vs 11 (7.3%) of n=150, p = 0.001 -> Pearson p = {r5_gen['pearson']:.6f}, Fisher p = {r5_gen['fisher']:.6f}")
    print("   Verdict: NOT SUPPORTED BY DISPLAYED COUNTS\n")
    assert r5_uti["pearson"] > 0.09 and r5_gen["pearson"] > 0.18

    # 6. 16:8 Intermittent Fasting (10.1038/s41598-025-86734-0, PMC11742681)
    t_se = (-0.11 - 0.008) / math.sqrt(0.21**2 + 0.83**2)
    p_se = scanner.t_probability(t_se, 42)
    r6_sd = scanner.means_2arm(-0.11, 0.21, 22, 0.008, 0.83, 22)
    print("6. 16:8 Fasting NLR (10.1038/s41598-025-86734-0 | Table 4, NLR ANCOVA)")
    print("   Printed: -0.11 +/- 0.21 vs 0.008 +/- 0.83 (n = 22 vs 22, mean +/- SE), p = 0.018 (Table 3 RM-ANOVA p = 0.51)")
    print(f"   Recomputed: p (independent SE, df=42) = {p_se:.6f}; p (if SD, Welch df={r6_sd['welch_df']:.2f}) = {r6_sd['welch']:.6f} -> INTERNALLY INCONSISTENT\n")
    assert p_se > 0.85 and r6_sd["welch"] > 0.50

    print("ALL 6 VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
