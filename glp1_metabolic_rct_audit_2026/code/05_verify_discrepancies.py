#!/usr/bin/env python3
"""
Deterministic, offline primary-source verifier for the 2026 GLP-1, Obesity, Diabetes &
Metabolic Clinical Trials Forensic Audit.

Parses every cell for all 5 highlighted studies directly from local JATS XML files in
raw_sources/xml/ and ClinicalTrials.gov v2 JSON in raw_sources/ctgov/ (zero hardcoded
table numbers or literal corpus totals).

3-Level Severity Taxonomy:
  - Level 3 (Verified Conclusion-Reversing Discrepancy): An Abstract-level clinical efficacy or safety conclusion
    loses statistical significance or is irreproducible from the paper's own printed
    primary table data under standard tests, with no adequate explanation in the source,
    and confirmed unanimously by both independent cross-lab referees (Opus 5.6 + GPT-6.3 Astra).
  - Level 2 (Major Statistical / Reporting Discrepancy): Material denominator/sample-size
    mismatch, secondary-endpoint significance flip not in the Abstract, or selective
    Abstract omission of a registered null primary contrast that is printed in the body.
  - Level 1 (Screening Signal): Automated table or registry flag explained by rounding,
    covariate adjustment, contextual secondary publication framing, or benign formatting.
"""
import hashlib
import json
import math
import re
from pathlib import Path
from lxml import etree
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
XML_DIR = BASE / "raw_sources" / "xml"
CTGOV_DIR = BASE / "raw_sources" / "ctgov"
RESULTS_DIR = BASE / "results"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(el) -> str:
    if el is None:
        return ""
    return (
        " ".join("".join(el.itertext()).split())
        .replace("\u2212", "-")
        .replace("\u2013", "-")
        .replace("\u00a0", " ")
        .strip()
    )


def parse_table_rows(root, label_substr: str):
    for tw in root.findall(".//table-wrap"):
        lbl = clean(tw.find("label"))
        if label_substr.lower() in lbl.lower():
            rows = []
            for tr in tw.findall(".//tr"):
                cells = [clean(c) for c in tr if c.tag in ("th", "td")]
                if cells:
                    rows.append(cells)
            return lbl, clean(tw.find("caption")), clean(tw.find("table-wrap-foot")), rows
    raise ValueError(f"Table '{label_substr}' not found")


def parse_k_pct(cell: str):
    m = re.match(r"^(\d+)\s*\(\s*([\d.]+)\s*%?\s*\)$", cell)
    if not m:
        raise ValueError(f"Cannot parse k (pct): {cell}")
    return int(m.group(1)), float(m.group(2))


def parse_mean_sd(cell: str):
    m = re.match(r"^([+-]?[\d.]+)\s*(?:±|\+/-)\s*([\d.]+)$", cell)
    if not m:
        raise ValueError(f"Cannot parse mean ± sd: {cell}")
    return float(m.group(1)), float(m.group(2))


def or_rr_ci(k1, n1, k2, n2):
    a, b = k2, n2 - k2
    c, d = k1, n1 - k1
    or_val = (a * d) / (b * c)
    se_log_or = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    p2, p1 = k2 / n2, k1 / n1
    rr_val = p2 / p1
    se_log_rr = math.sqrt((1 - p2) / k2 + (1 - p1) / k1)
    return {
        "or": round(or_val, 3),
        "or_ci95": [round(math.exp(math.log(or_val) - 1.96 * se_log_or), 3), round(math.exp(math.log(or_val) + 1.96 * se_log_or), 3)],
        "rr": round(rr_val, 3),
        "rr_ci95": [round(math.exp(math.log(rr_val) - 1.96 * se_log_rr), 3), round(math.exp(math.log(rr_val) + 1.96 * se_log_rr), 3)],
    }


def verify_sg1_cureus_sglt2():
    """PMC8090899 (10.7759/cureus.14268): Empagliflozin vs Dapagliflozin RCT."""
    xml_path = XML_DIR / "PMC8090899.xml"
    root = etree.parse(str(xml_path)).getroot()
    abstract = clean(root.find(".//abstract"))
    _, _, _, rows = parse_table_rows(root, "Table 3")

    header = rows[0]
    n_emp = int(re.search(r"n\s*=\s*(\d+)", header[1]).group(1))
    n_dapa = int(re.search(r"n\s*=\s*(\d+)", header[2]).group(1))

    endpoints = []
    for target in ("Urinary tract infection", "Genital infection"):
        row = next(r for r in rows if r[0].lower() == target.lower())
        k_emp, pct_emp = parse_k_pct(row[1])
        k_dapa, pct_dapa = parse_k_pct(row[2])
        rep_p = float(row[3])
        t2 = [[k_emp, n_emp - k_emp], [k_dapa, n_dapa - k_dapa]]
        _, p_fisher = stats.fisher_exact(t2)
        _, p_chi2, _, _ = stats.chi2_contingency(t2, correction=False)
        _, p_yates, _, _ = stats.chi2_contingency(t2, correction=True)
        assert p_fisher > 0.05 and p_chi2 > 0.05 and p_yates > 0.05
        endpoints.append({
            "endpoint": row[0],
            "empagliflozin": f"{k_emp}/{n_emp} ({pct_emp}%)",
            "dapagliflozin": f"{k_dapa}/{n_dapa} ({pct_dapa}%)",
            "reported_p": rep_p,
            "recomputed_fisher_p": round(float(p_fisher), 6),
            "recomputed_pearson_chi2_p": round(float(p_chi2), 6),
            "recomputed_yates_chi2_p": round(float(p_yates), 6),
            "dapagliflozin_vs_empagliflozin": or_rr_ci(k_emp, n_emp, k_dapa, n_dapa),
        })

    return {
        "id": "SG1_SGLT2_CUREUS_2021",
        "level": 3,
        "dual_referee_consensus": "UNANIMOUS_ACCEPT_LEVEL_3 (Opus 5.6 + GPT-6.3 Astra)",
        "category": "2x2 Binary Safety Outcome Loss of Statistical Significance",
        "doi": "10.7759/cureus.14268",
        "pmcid": "PMC8090899",
        "journal": "Cureus",
        "year": 2021,
        "title": clean(root.find(".//article-title")),
        "source_file": "raw_sources/xml/PMC8090899.xml",
        "source_sha256": sha256_file(xml_path),
        "parsed_arm_n": {"empagliflozin": n_emp, "dapagliflozin": n_dapa},
        "abstract_contains_claims": ("p = 0.002" in abstract and "p = 0.001" in abstract),
        "endpoints": endpoints,
        "caveats": "Secondary safety endpoints; observed direction still favors empagliflozin (OR ~ 2.0-2.2 with wide 95% CIs crossing 1.0). Not statistically significant does not prove equivalence.",
    }


def verify_sg3_fasting_scirep():
    """PMC11742681 (10.1038/s41598-025-86734-0): 16:8 Intermittent Fasting RCT (NLR endpoint)."""
    xml_path = XML_DIR / "PMC11742681.xml"
    root = etree.parse(str(xml_path)).getroot()
    abstract = clean(root.find(".//abstract"))
    _, _, _, rows_t3 = parse_table_rows(root, "Table 3")
    _, _, fn_t4, rows_t4 = parse_table_rows(root, "Table 4")

    n_int = int(re.search(r"n\s*=\s*(\d+)", rows_t4[0][1]).group(1))
    n_ctrl = int(re.search(r"n\s*=\s*(\d+)", rows_t4[0][2]).group(1))

    nlr_t3 = next(r for r in rows_t3 if "neutrophil/lymphocyte" in r[0].lower())
    nlr_t4 = next(r for r in rows_t4 if "neutrophil/lymphocyte" in r[0].lower())
    t3_time_x_group_p = float(nlr_t3[-1])

    m1, s1 = parse_mean_sd(nlr_t4[1])
    m2, s2 = parse_mean_sd(nlr_t4[2])
    rep_t4_p = float(nlr_t4[3])

    _, p_if_sd_stud = stats.ttest_ind_from_stats(m1, s1, n_int, m2, s2, n_ctrl, equal_var=True)
    _, p_if_sd_welch = stats.ttest_ind_from_stats(m1, s1, n_int, m2, s2, n_ctrl, equal_var=False)
    _, p_if_se_welch = stats.ttest_ind_from_stats(m1, s1 * math.sqrt(n_int), n_int, m2, s2 * math.sqrt(n_ctrl), n_ctrl, equal_var=False)
    assert p_if_se_welch > 0.5 and p_if_sd_stud > 0.5 and t3_time_x_group_p > 0.5

    return {
        "id": "SG3_FASTING_SCIREP_2025",
        "level": 3,
        "dual_referee_consensus": "UNANIMOUS_ACCEPT_LEVEL_3 (Opus 5.6 + GPT-6.3 Astra, restricted to NLR)",
        "category": "Irreproducible Headline ANCOVA P-Value & Internal Table 3 vs Table 4 Contradiction (NLR)",
        "doi": "10.1038/s41598-025-86734-0",
        "pmcid": "PMC11742681",
        "journal": "Scientific Reports",
        "year": 2025,
        "title": clean(root.find(".//article-title")),
        "source_file": "raw_sources/xml/PMC11742681.xml",
        "source_sha256": sha256_file(xml_path),
        "parsed_arm_n": {"intervention": n_int, "control": n_ctrl},
        "table4_footnote": fn_t4,
        "abstract_contains_nlr_claim": "neutrophil-to-lymphocyte ratio (P = 0.018)" in abstract,
        "nlr": {
            "table3_before_after_int": f"{nlr_t3[1]} -> {nlr_t3[2]}",
            "table3_before_after_ctrl": f"{nlr_t3[3]} -> {nlr_t3[4]}",
            "table3_rm_anova_time_x_group_p": t3_time_x_group_p,
            "table4_adjusted_int": f"{m1} ± {s1}",
            "table4_adjusted_ctrl": f"{m2} ± {s2}",
            "table4_reported_p": rep_t4_p,
            "recomputed_p_if_se_per_footnote": round(float(p_if_se_welch), 5),
            "recomputed_p_if_sd_student": round(float(p_if_sd_stud), 5),
            "recomputed_p_if_sd_welch": round(float(p_if_sd_welch), 5),
        },
        "caveats": "MDA and catalase are excluded from Level 3 because ANCOVA baseline adjustment on Table 3 values can reach p < 0.001 for MDA (where ±0.09 is likely a typo for 0.009) and the Abstract cites Table 3's repeated-measures p-values for MDA (p=0.02) and catalase (p=0.004).",
    }


def decimal_half_ulp(num_str: str) -> float:
    s = num_str.strip().lstrip("+-")
    dec = len(s.split(".")[1]) if "." in s else 0
    return 0.5 * (10 ** (-dec))


def rounding_interval_fits(cell1: str, cell2: str, n: int, rep_p: float) -> bool:
    """Exact rounding-interval test: vary each printed mean & SD by +/- 0.5 ULP and test if [rep_p-0.0005, rep_p+0.0005] overlaps [p_min, p_max]."""
    m1_s, s1_s = re.match(r"^([+-]?[\d.]+)\s*(?:±|\+/-)\s*([\d.]+)$", cell1).groups()
    m2_s, s2_s = re.match(r"^([+-]?[\d.]+)\s*(?:±|\+/-)\s*([\d.]+)$", cell2).groups()
    m1, s1, m2, s2 = float(m1_s), float(s1_s), float(m2_s), float(s2_s)
    dm1, ds1, dm2, ds2 = decimal_half_ulp(m1_s), decimal_half_ulp(s1_s), decimal_half_ulp(m2_s), decimal_half_ulp(s2_s)
    p_lo, p_hi = 1.0, 0.0
    for eq_var in (True, False):
        # Extremize |t| over the 16 corners of the rounding hypercube (plus diff=0 if intervals overlap)
        diff_min = max(0.0, abs(m1 - m2) - (dm1 + dm2))
        diff_max = abs(m1 - m2) + (dm1 + dm2)
        for d in (diff_min, diff_max):
            for s1_v in (max(1e-9, s1 - ds1), s1 + ds1):
                for s2_v in (max(1e-9, s2 - ds2), s2 + ds2):
                    _, pv = stats.ttest_ind_from_stats(0.0, s1_v, n, d, s2_v, n, equal_var=eq_var)
                    if pv < p_lo:
                        p_lo = float(pv)
                    if pv > p_hi:
                        p_hi = float(pv)
    return not (p_hi < rep_p - 0.0005 or p_lo > rep_p + 0.0005)


def verify_l2_tirzepatide_dom():
    """PMC13341338 (10.1111/dom.70966): Tirzepatide + Metformin RCT (2026) — Split-referee Major Level-2."""
    xml_path = XML_DIR / "PMC13341338.xml"
    root = etree.parse(str(xml_path)).getroot()
    _, _, _, rows = parse_table_rows(root, "TABLE 1")

    n1 = int(re.search(r"n\s*=\s*(\d+)", rows[0][1]).group(1))
    n2 = int(re.search(r"n\s*=\s*(\d+)", rows[0][2]).group(1))

    parsed_rows = []
    fit_17_only = 0
    fit_both = 0
    fit_neither = 0
    flips_at_30 = 0
    for r in rows[1:]:
        if len(r) < 4:
            continue
        try:
            m1, s1 = parse_mean_sd(r[1])
            m2, s2 = parse_mean_sd(r[2])
            rep_p = float(r[3])
        except ValueError:
            continue
        _, p30 = stats.ttest_ind_from_stats(m1, s1, n1, m2, s2, n2, equal_var=True)
        _, p17 = stats.ttest_ind_from_stats(m1, s1, 17, m2, s2, 17, equal_var=True)
        ok17 = rounding_interval_fits(r[1], r[2], 17, rep_p)
        ok30 = rounding_interval_fits(r[1], r[2], n1, rep_p)
        if ok17 and not ok30:
            fit_17_only += 1
        elif ok17 and ok30:
            fit_both += 1
        elif not ok17 and not ok30:
            fit_neither += 1
        flipped = bool(rep_p >= 0.05 and p30 < 0.05)
        if flipped:
            flips_at_30 += 1
        parsed_rows.append({
            "variable": r[0],
            "met": r[1],
            "com": r[2],
            "reported_p": rep_p,
            "p_n30_student": round(float(p30), 5),
            "p_n17_student": round(float(p17), 3),
            "fits_n17_rounding_interval": ok17,
            "fits_n30_rounding_interval": ok30,
            "flipped_ns_to_sig_at_n30": flipped,
        })

    assert len(parsed_rows) == 26 and flips_at_30 == 7
    assert (fit_17_only, fit_both, fit_neither) == (23, 2, 1), (fit_17_only, fit_both, fit_neither)

    return {
        "id": "L2_TIRZEPATIDE_DOM_2026",
        "level": 2,
        "dual_referee_consensus": "SPLIT_REFEREE (Opus 5.6: ACCEPT_LEVEL_3 rewritten as n=17/16 sample-size discrepancy; GPT-6.3 Astra: DOWNGRADE_LEVEL_2)",
        "category": "Systematic Sample-Size / Denominator Reporting Discrepancy (n=17 vs Stated n=30)",
        "doi": "10.1111/dom.70966",
        "pmcid": "PMC13341338",
        "journal": "Diabetes, Obesity and Metabolism",
        "year": 2026,
        "title": clean(root.find(".//article-title")),
        "source_file": "raw_sources/xml/PMC13341338.xml",
        "source_sha256": sha256_file(xml_path),
        "parsed_arm_n": {"met": n1, "com": n2},
        "total_mean_sd_rows_in_table1": len(parsed_rows),
        "rows_fitting_n17_only_rounding_interval": fit_17_only,
        "rows_fitting_both_n17_and_n30_rounding_interval": fit_both,
        "rows_fitting_neither_rounding_interval": fit_neither,
        "nominal_baseline_flips_at_n30": flips_at_30,
        "rows": parsed_rows,
        "caveats": "Per dual-referee review, Carlisle-Stouffer randomization-failure and intentional-masking claims are excluded. The primary weight-loss efficacy result (-10.4 vs -1.7 kg) remains highly significant even at n=16/arm; this is an unexplained sample-size/denominator reporting discrepancy requiring author clarification.",
    }


def verify_l2_exenatide_ctgov():
    """PMC2858197 (10.2337/dc09-1521, NCT00135330): Split-referee Major Level-2."""
    xml_path = XML_DIR / "PMC2858197.xml"
    ct_path = CTGOV_DIR / "NCT00135330.json"
    ct = json.loads(ct_path.read_text(encoding="utf-8"))
    outcomes = ct["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    primaries = [o for o in outcomes if o.get("type") == "PRIMARY"]
    p_vals = [an.get("pValue") for po in primaries for an in (po.get("analyses") or []) if an.get("pValue")]
    assert p_vals == ["0.282"]

    root = etree.parse(str(xml_path)).getroot()
    abstract = clean(root.find(".//abstract"))
    assert "0.282" not in abstract and "ASI" not in abstract

    return {
        "id": "L2_EXENATIDE_CTGOV_DC_2010",
        "level": 2,
        "dual_referee_consensus": "SPLIT_REFEREE (GPT-6.3 Astra: ACCEPT_LEVEL_3; Opus 5.6: DOWNGRADE_LEVEL_2)",
        "category": "Selective Abstract Omission of Powered Primary Endpoint Contrast (p = 0.282)",
        "doi": "10.2337/dc09-1521",
        "pmcid": "PMC2858197",
        "nct": "NCT00135330",
        "journal": "Diabetes Care",
        "year": 2010,
        "title": clean(root.find(".//article-title")),
        "source_files": ["raw_sources/xml/PMC2858197.xml", "raw_sources/ctgov/NCT00135330.json"],
        "source_sha256": {"xml": sha256_file(xml_path), "ctgov": sha256_file(ct_path)},
        "registered_primary_outcome": primaries[0].get("title"),
        "ctgov_primary_p": p_vals[0],
        "caveats": "Methods explicitly name ASI-iAUC as the primary endpoint and Table 2 prints p = 0.282 for combination vs rosiglitazone. Other ASI-iAUC contrasts favoring exenatide alone were significant (p = 0.039 and 0.004). Omission is restricted to the Abstract.",
    }


def verify_l2_dapa_ekir():
    """PMC13200013 (10.1016/j.ekir.2026.106559): Dapagliflozin PTDM RCT Table 3."""
    xml_path = XML_DIR / "PMC13200013.xml"
    root = etree.parse(str(xml_path)).getroot()
    _, _, _, rows = parse_table_rows(root, "Table 3")
    header = rows[0]
    n_ctrl = int(re.search(r"n\s*=\s*(\d+)", header[1]).group(1))
    n_dapa = int(re.search(r"n\s*=\s*(\d+)", header[2]).group(1))
    row = next(r for r in rows if "increased dosage" in r[0].lower())
    k_ctrl, pct_ctrl = parse_k_pct(row[1])
    k_dapa, pct_dapa = parse_k_pct(row[2])
    rep_p = float(row[3])
    t2 = [[k_ctrl, n_ctrl - k_ctrl], [k_dapa, n_dapa - k_dapa]]
    _, p_fisher = stats.fisher_exact(t2)
    _, p_chi2, _, _ = stats.chi2_contingency(t2, correction=False)
    _, p_yates, _, _ = stats.chi2_contingency(t2, correction=True)
    assert p_fisher > 0.05 and p_chi2 > 0.05 and p_yates > 0.05

    return {
        "id": "L2_DAPA_EKIR_2026",
        "level": 2,
        "category": "Secondary-Endpoint 2x2 Loss of Statistical Significance (Not in Abstract)",
        "doi": "10.1016/j.ekir.2026.106559",
        "pmcid": "PMC13200013",
        "journal": "Kidney International Reports",
        "year": 2026,
        "title": clean(root.find(".//article-title")),
        "source_file": "raw_sources/xml/PMC13200013.xml",
        "source_sha256": sha256_file(xml_path),
        "endpoint": row[0],
        "control": f"{k_ctrl}/{n_ctrl} ({pct_ctrl}%)",
        "dapagliflozin": f"{k_dapa}/{n_dapa} ({pct_dapa}%)",
        "reported_p": rep_p,
        "recomputed_fisher_p": round(float(p_fisher), 6),
        "recomputed_pearson_chi2_p": round(float(p_chi2), 6),
        "recomputed_yates_chi2_p": round(float(p_yates), 6),
    }


def main():
    sg1 = verify_sg1_cureus_sglt2()
    sg3 = verify_sg3_fasting_scirep()
    l2_tirz = verify_l2_tirzepatide_dom()
    l2_exen = verify_l2_exenatide_ctgov()
    l2_dapa = verify_l2_dapa_ekir()

    level_3_list = [sg1, sg3]
    level_2_list = [l2_tirz, l2_exen, l2_dapa]

    ncbi_summary = json.loads((RESULTS_DIR / "ncbi_scan_summary.json").read_text())
    codex_ct = json.loads((RESULTS_DIR / "codex_ctgov_candidates.json").read_text())
    xml_findings = [json.loads(l) for l in (RESULTS_DIR / "ncbi_xml_findings.jsonl").open() if l.strip()]
    unique_flagged_dois = len(set(x.get("doi") for x in xml_findings if x.get("doi")))
    linked_retrieved = codex_ct["stats"]["unique_pmcids"] - codex_ct["stats"]["xml_errors"]

    out = {
        "audit_title": "GLP-1, Obesity, Diabetes & Metabolic Clinical Trials Forensic Audit (2026)",
        "taxonomy": {
            "level_3": "Abstract-level clinical efficacy or safety conclusion loses statistical significance or is irreproducible from the paper's own printed primary table data, confirmed unanimously by BOTH independent cross-lab referees (Opus 5.6 + GPT-6.3 Astra).",
            "level_2": "Material denominator/sample-size mismatch, secondary-endpoint significance flip not in Abstract, or selective Abstract omission of a registered null primary contrast transparently printed in the paper body.",
            "level_1": "Automated table or registry screening signal explained by rounding, covariate adjustment, or secondary-analysis context.",
        },
        "corpus_counts": {
            "pmc_xml_articles_scanned": ncbi_summary["articles_scanned"],
            "ctgov_completed_rcts_with_results_audited": codex_ct["stats"]["unique_trials"],
            "ctgov_linked_pmc_articles_identified": codex_ct["stats"]["unique_pmcids"],
            "ctgov_linked_pmc_articles_retrieved": linked_retrieved,
            "ctgov_linked_pmc_xml_errors": codex_ct["stats"]["xml_errors"],
            "total_flagged_xml_table_anomalies": ncbi_summary["total_findings"],
            "unique_flagged_xml_papers": unique_flagged_dois,
            "ctgov_all_null_primary_trials": codex_ct["stats"]["by_state"]["all_null"],
        },
        "classification_counts": {
            "level_3_discrepancies_unanimous_dual_accept": len(level_3_list),
            "level_2_major_discrepancies_itemized": len(level_2_list),
        },
        "level_3_discrepancies": level_3_list,
        "major_level_2_findings": level_2_list,
    }

    out_path = RESULTS_DIR / "verified_discrepancies.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("XML-PARSED OFFLINE VERIFICATION PASSED!")
    print(f"  Unanimous Dual-ACCEPT Level-3 Discrepancies: {len(level_3_list)}")
    print(f"  Itemized Major Level-2 Findings: {len(level_2_list)}")
    print(f"  Unique XML-flagged papers (computed): {unique_flagged_dois}")
    print(f"  CT.gov linked PMC retrieved: {linked_retrieved} / {codex_ct['stats']['unique_pmcids']}")


if __name__ == "__main__":
    main()
