#!/usr/bin/env python3
"""Deterministic stdlib-only verifier for all Level-3 and Level-2 findings from the v2 retroactive resweep."""
import gzip
import json
import math
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scanner

BASE = Path(__file__).resolve().parents[1]


def chi2_cdf_upper(x, df):
    """Upper-tail p-value of chi-square distribution using regularized upper incomplete gamma."""
    # For even df=2m, exact finite sum: exp(-x/2) * sum_{k=0}^{m-1} (x/2)^k / k!
    if df % 2 == 0:
        m = df // 2
        z = x / 2.0
        s = 0.0
        term = 1.0
        for k in range(m):
            if k > 0:
                term *= z / k
            s += term
        return math.exp(-z) * s
    raise ValueError("even df expected")


def pearson_chi2_2xk(events, totals):
    """Exact Pearson chi-square for 2 x k contingency table."""
    n_tot = sum(totals)
    e_tot = sum(events)
    p_pool = e_tot / n_tot
    stat = 0.0
    for e, n in zip(events, totals):
        exp_e = n * p_pool
        exp_ne = n * (1.0 - p_pool)
        stat += (e - exp_e) ** 2 / exp_e + ((n - e) - exp_ne) ** 2 / exp_ne
    df = len(totals) - 1
    return stat, df, chi2_cdf_upper(stat, df)


def main():
    out = {"level3_candidates": [], "level2_verified": []}

    # --- LEVEL-3 CANDIDATE 1: PMC11924782 (BMC Pediatrics 2025) ---
    p1_rows = {
        "Weight Before": [(2138.3, 412.07, 33), (2312.6, 341.6, 33), (2240.0, 378.6, 32)],
        "Weight After (PRIMARY)": [(3199.8, 618.12, 33), (3179.3, 473.6, 33), (3054.9, 441.4, 32)],
        "Head Circ After": [(36.48, 2.02, 33), (37.12, 1.99, 33), (36.01, 1.78, 32)],
        "Chest Circ After": [(34.6, 2.74, 33), (35.18, 2.44, 33), (34.26, 2.18, 32)],
        "Height After": [(50.81, 4.25, 33), (51.66, 3.67, 33), (50.26, 4.03, 32)],
    }
    p1_printed = {"Weight Before": 0.159, "Weight After (PRIMARY)": 0.006, "Head Circ After": 0.076, "Chest Circ After": 0.313, "Height After": 0.366}
    p1_res = {}
    for k, grps in p1_rows.items():
        an = scanner.anova_from_summary(grps)
        p1_res[k] = {"printed_p": p1_printed[k], "f_stat": round(an["f_stat"], 4), "df": [an["df1"], an["df2"]], "anova_p": round(an["anova_p"], 6)}
    out["level3_candidates"].append({
        "pmcid": "PMC11924782",
        "doi": "10.1186/s12887-024-05355-0",
        "pmid": "40108542",
        "journal": "BMC Pediatrics",
        "year": 2025,
        "detector": "TABLE_ANOVA_FLIP",
        "v1_flags": 0,
        "recomputations": p1_res,
    })

    # --- LEVEL-3 CANDIDATE 2: PMC7840267 (BioMed Research International 2021) ---
    ttc_all = [
        (19.50, 5.84, 11), (17.75, 6.02, 34), (21.40, 16.73, 10),
        (17.86, 5.91, 14), (13.83, 7.21, 33), (19.84, 15.90, 19),
        (12.67, 4.40, 13), (16.62, 4.70, 8), (21.83, 18.75, 12),
    ]
    ttc_preg = [
        (19.50, 5.84, 4), (17.75, 6.02, 17), (21.40, 16.73, 7),
        (17.86, 5.91, 6), (13.83, 7.21, 17), (19.84, 15.90, 8),
        (12.67, 4.40, 9), (16.62, 4.70, 6), (21.83, 18.75, 8),
    ]
    an_all = scanner.anova_from_summary(ttc_all)
    an_preg = scanner.anova_from_summary(ttc_preg)
    chi2_stat, chi2_df, chi2_p = pearson_chi2_2xk([4, 17, 7, 6, 17, 8, 9, 6, 8], [11, 34, 10, 14, 33, 19, 13, 8, 12])
    out["level3_candidates"].append({
        "pmcid": "PMC7840267",
        "doi": "10.1155/2021/8862282",
        "pmid": "33542928",
        "journal": "BioMed Research International",
        "year": 2021,
        "detector": "TABLE_ANOVA_FLIP",
        "v1_flags": 0,
        "recomputations": {
            "Time to conception (N=154)": {"printed_F": 39.876, "printed_p": "<0.0001", "f_stat": round(an_all["f_stat"], 4), "df": [an_all["df1"], an_all["df2"]], "anova_p": round(an_all["anova_p"], 6)},
            "Time to conception (pregnant n=76 sensitivity)": {"f_stat": round(an_preg["f_stat"], 4), "df": [an_preg["df1"], an_preg["df2"]], "anova_p": round(an_preg["anova_p"], 6)},
            "Pregnancy rate (9-arm chi2)": {"printed_chi2": 8.405, "printed_p": 0.015, "recomp_chi2": round(chi2_stat, 4), "df": chi2_df, "recomp_p": round(chi2_p, 6)},
        },
    })

    # --- LEVEL-3 CANDIDATE 3: PMC10163645 (Heliyon 2023) ---
    lac = scanner.means_2arm(1.31, 0.06, 33, 1.86, 0.14, 34)
    pao2 = scanner.means_2arm(18.40, 1.14, 33, 19.42, 1.37, 34)
    paco2 = scanner.means_2arm(6.58, 0.54, 33, 5.92, 0.34, 34)
    out["level3_candidates"].append({
        "pmcid": "PMC10163645",
        "doi": "10.1016/j.heliyon.2023.e15741",
        "pmid": "37159704",
        "journal": "Heliyon",
        "year": 2023,
        "detector": "TABLE_MEAN_SD_FLIP",
        "v1_flags": 0,
        "recomputations": {
            "Lac (mmol/L)": {"printed_p": 0.189, "student_t": round(lac["student_t"], 4), "student_p": lac["student"], "welch_p": lac["welch"]},
            "PaO2 (kPa)": {"printed_p": 0.681, "student_t": round(pao2["student_t"], 4), "student_p": round(pao2["student"], 6), "welch_p": round(pao2["welch"], 6)},
            "PaCO2 (kPa)": {"printed_p": 0.347, "student_t": round(paco2["student_t"], 4), "student_p": paco2["student"], "welch_p": paco2["welch"]},
        },
    })

    # --- LEVEL-2 VERIFIED (8 clean v1=0 -> v2-caught findings) ---
    l2_specs = [
        ("PMC9301980", "10.1097/wnf.0000000000000507", "Clinical Neuropharmacology", 2022, "TABLE_ANOVA_FLIP", "Table 2 UPDRS-III (4 arms)", "F=5.84, p=0.039", scanner.anova_from_summary([(20.52,6.23,29),(21.58,6.10,29),(19.21,6.76,31),(19.60,5.89,29)])),
        ("PMC12855477", "10.3389/fmed.2025.1695970", "Frontiers in Medicine", 2026, "TABLE_ANOVA_FLIP", "Table 5 GI- VT (mL/kg) (3 arms)", "p<0.001", scanner.anova_from_summary([(7.49,0.90,50),(7.61,1.48,50),(7.48,0.74,52)])),
        ("PMC12391534", "10.7759/cureus.91147", "Cureus", 2025, "TABLE_ANOVA_FLIP", "Table 10 Patient satisfaction Mean±SD (3 arms)", "p=0.415", scanner.anova_from_summary([(2.58,0.50,40),(1.93,0.57,40),(2.65,0.48,40)])),
        ("PMC11193267", "10.1186/s12871-024-02596-5", "BMC Anesthesiology", 2024, "TABLE_ANOVA_FLIP", "Table 2 Pneumoperitoneum (3 arms)", "p=0.871", scanner.anova_from_summary([(43,5,17),(48,3,17),(42,4,17)])),
        ("PMC13447328", "10.1007/s10151-026-03362-0", "Techniques in Coloproctology", 2026, "TABLE_MEAN_SD_FLIP", "Table 2 SMIS mean±SD (2 arms)", "p=0.86", scanner.means_2arm(1.6,0.2,18,2.1,0.3,20)),
        ("PMC10154604", "10.3389/fendo.2023.1148832", "Frontiers in Endocrinology", 2023, "TABLE_MEAN_SD_FLIP", "Table 6 OSAS Vascularity 6m (2 arms)", "p=0.923", scanner.means_2arm(1.65,0.69,49,1.23,0.43,48)),
        ("PMC12217417", "10.1002/nur.22472", "Research in Nursing & Health", 2025, "TABLE_MEAN_SD_FLIP", "Table 3 NIPS Before/after change (2 arms)", "z=-0.811, p=0.724", scanner.means_2arm(-0.28,0.55,40,2.13,0.91,40)),
        ("PMC13602066", "10.1093/bjsopen/zrag043", "BJS Open", 2026, "IMPOSSIBLE_COUNTS_PCT_DUP:pct_gt_100", "Table 1 Baseline Stage I,II", "70 (851%) of n=82", {"exact_pct": round(70*100/82, 2), "printed_pct": 851.0}),
    ]
    for pmc, doi, jrnl, yr, det, loc, pr, rec in l2_specs:
        out["level2_verified"].append({"pmcid": pmc, "doi": doi, "journal": jrnl, "year": yr, "detector": det, "v1_flags": 0, "location": loc, "printed": pr, "recomputed": rec})

    out_path = BASE / "results" / "verified_recomputations.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
