#!/usr/bin/env python3
"""XML-driven verification of 6 table and statistical reporting errors from primary PMC XMLs.

Dependencies: scipy, requests (standard library xml/json/re/math).
"""
import json
import math
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
import requests
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
XML_DIR = ROOT / "raw_sources" / "pmc_xml"
OUT_JSON = ROOT / "results" / "verified_level3_findings.json"
OUT_AUDIT = ROOT / "results" / "crossref_update_audit.json"


def txt(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def load_xml(pmcid: str) -> ET.Element:
    p = XML_DIR / f"{pmcid}.xml"
    if not p.exists():
        raise FileNotFoundError(f"Missing primary XML: {p}")
    return ET.fromstring(p.read_text(encoding="utf-8", errors="replace"))


def get_meta(root: ET.Element, pmcid: str) -> dict:
    doi = next((txt(a) for a in root.findall(".//article-id") if a.attrib.get("pub-id-type") == "doi"), "")
    pmid = next((txt(a) for a in root.findall(".//article-id") if a.attrib.get("pub-id-type") == "pmid"), "")
    journal = txt(root.find(".//journal-title"))
    title = txt(root.find(".//article-title"))
    year = int(txt(root.find(".//pub-date/year")) or "0")
    first_c = root.find(".//contrib[@contrib-type='author']")
    if first_c is None:
        first_c = root.find(".//contrib-group/contrib")
    first_author = txt(first_c.find(".//surname")) if first_c is not None else ""
    raw_xml = (XML_DIR / f"{pmcid}.xml").read_text(encoding="utf-8", errors="replace")
    xml_emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw_xml)))
    return {
        "doi": doi,
        "pmid": pmid,
        "journal": journal,
        "title": title,
        "year": year,
        "first_author": first_author,
        "xml_emails": xml_emails,
    }


def get_table(root: ET.Element, table_id: str) -> list[list[str]]:
    for tw in root.findall(".//table-wrap"):
        if tw.attrib.get("id") == table_id:
            return [[txt(c) for c in tr.findall("./th") + tr.findall("./td")] for tr in tw.findall(".//tr")]
    raise ValueError(f"Table id {table_id} not found")


def parse_n(header_cell: str) -> int:
    m = re.search(r"[nN]\s*=\s*(\d+)", header_cell)
    if not m:
        raise ValueError(f"Cannot parse N from header: {header_cell!r}")
    return int(m.group(1))


def parse_mean_sd(cell: str) -> tuple[float, float]:
    s = cell.replace("−", "-").replace("–", "-")
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:±|\+/-)\s*(\d+(?:\.\d+)?)", s)
    if not m:
        raise ValueError(f"Cannot parse mean +/- SD from cell: {cell!r}")
    return float(m.group(1)), float(m.group(2))


def parse_float(cell: str) -> float:
    s = cell.replace("−", "-").replace("–", "-").replace("*", "").strip()
    m = re.search(r"-?\d*(?:\.\d+)?", s)
    if not m or m.group(0) in ("", "-", "."):
        raise ValueError(f"Cannot parse float from cell: {cell!r}")
    return float(m.group(0))


def two_sample_t(m1: float, sd1: float, n1: int, m2: float, sd2: float, n2: int) -> dict:
    df_s = n1 + n2 - 2
    sp2 = ((n1 - 1) * sd1**2 + (n2 - 1) * sd2**2) / df_s
    se_s = math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
    t_s = (m1 - m2) / se_s
    p_s = float(2.0 * stats.t.sf(abs(t_s), df_s))
    v1, v2 = sd1**2 / n1, sd2**2 / n2
    se_w = math.sqrt(v1 + v2)
    t_w = (m1 - m2) / se_w
    df_w = (v1 + v2) ** 2 / ((v1**2) / (n1 - 1) + (v2**2) / (n2 - 1))
    p_w = float(2.0 * stats.t.sf(abs(t_w), df_w))
    return {
        "student_t": round(t_s, 4),
        "student_df": df_s,
        "student_p": p_s,
        "welch_t": round(t_w, 4),
        "welch_df": round(df_w, 2),
        "welch_p": p_w,
    }


def two_by_two(a: int, n1: int, b: int, n2: int) -> dict:
    table = [[a, n1 - a], [b, n2 - b]]
    chi2_p, p_pearson, _, _ = stats.chi2_contingency(table, correction=False)
    chi2_y, p_yates, _, _ = stats.chi2_contingency(table, correction=True)
    or_val, p_fisher = stats.fisher_exact(table, alternative="two-sided")
    return {
        "table_2x2": table,
        "pearson_chi2": round(float(chi2_p), 4),
        "pearson_p": float(p_pearson),
        "yates_chi2": round(float(chi2_y), 4),
        "yates_p": float(p_yates),
        "fisher_p": float(p_fisher),
        "odds_ratio": round(float(or_val), 4),
    }


def verify_all() -> list[dict]:
    findings = []

    # 1. PMC11069131 (BMC Pediatrics 2024)
    r1 = load_xml("PMC11069131")
    m1 = get_meta(r1, "PMC11069131")
    t3 = get_table(r1, "Tab3")
    n1_a, n1_b = parse_n(t3[0][1]), parse_n(t3[0][2])
    row_wake = next(r for r in t3 if "Night awakening" in r[0] and "2" in r[0])
    c1_a = int(re.match(r"(\d+)", row_wake[1]).group(1))
    c1_b = int(re.match(r"(\d+)", row_wake[2]).group(1))
    rep_p1 = parse_float(row_wake[3])
    res1 = two_by_two(c1_a, n1_a, c1_b, n1_b)
    assert rep_p1 < 0.05 and res1["pearson_p"] > 0.05 and res1["yates_p"] > 0.05 and res1["fisher_p"] > 0.05
    findings.append({
        "rank": 1,
        "pmcid": "PMC11069131",
        **{k: v for k, v in m1.items() if k != "xml_emails"},
        "domain": "Sleep (Infant RCT)",
        "error_class": "Unadjusted 2x2 significance threshold discrepancy in outcome table",
        "corresponding_author": "Dussadee Ngernlangtawee",
        "corresponding_email": "; ".join(m1["xml_emails"]),
        "email_source": "PMC XML",
        "raw_table": "Table 3 (Tab3)",
        "arm_n": [n1_a, n1_b],
        "raw_row": row_wake,
        "reported_p": rep_p1,
        "recomputed": res1,
        "summary": (
            f"Night awakening <= 2 times ({c1_a}/{n1_a} vs {c1_b}/{n1_b}) is printed as P = {rep_p1} in Table 3, "
            f"whereas recomputed unadjusted tests give Pearson chi2 = {res1['pearson_chi2']:.4f} (p = {res1['pearson_p']:.4f}), "
            f"Yates chi2 = {res1['yates_chi2']:.4f} (p = {res1['yates_p']:.4f}), and Fisher exact p = {res1['fisher_p']:.4f}."
        ),
    })

    # 2. PMC12255002 (BMC Anesthesiology 2025)
    r2 = load_xml("PMC12255002")
    m2 = get_meta(r2, "PMC12255002")
    t2 = get_table(r2, "Tab2")
    n2_a, n2_b = parse_n(t2[0][1]), parse_n(t2[0][2])
    row_flush = next(r for r in t2 if "Flushed face" in r[0])
    c2_a = int(re.match(r"(\d+)", row_flush[1]).group(1))
    c2_b = int(re.match(r"(\d+)", row_flush[2]).group(1))
    rep_p2 = parse_float(row_flush[3])
    res2 = two_by_two(c2_a, n2_a, c2_b, n2_b)
    assert rep_p2 > 0.05 and res2["pearson_p"] < 0.05 and res2["yates_p"] < 0.05 and res2["fisher_p"] < 0.05
    findings.append({
        "rank": 2,
        "pmcid": "PMC12255002",
        **{k: v for k, v in m2.items() if k != "xml_emails"},
        "domain": "Esketamine (Double-Blind RCT)",
        "error_class": "Secondary adverse-reaction 2x2 table discrepancy conflicting with abstract",
        "corresponding_author": "Guangfen Zhang; Yue Tian",
        "corresponding_email": "; ".join(sorted(m2["xml_emails"], reverse=True)),
        "email_source": "PMC XML",
        "raw_table": "Table 2 (Tab2)",
        "arm_n": [n2_a, n2_b],
        "raw_row": row_flush,
        "reported_p": rep_p2,
        "recomputed": res2,
        "summary": (
            f"Flushed face ({c2_a}/{n2_a} vs {c2_b}/{n2_b}) is printed as P = {rep_p2} in Table 2, "
            f"whereas recomputed tests give Pearson chi2 = {res2['pearson_chi2']:.4f} (p = {res2['pearson_p']:.4f}), "
            f"Yates chi2 = {res2['yates_chi2']:.4f} (p = {res2['yates_p']:.4f}), and Fisher exact p = {res2['fisher_p']:.4f}."
        ),
    })

    # 3. PMC13311215 (Clinical Interventions in Aging 2026)
    r3 = load_xml("PMC13311215")
    m3 = get_meta(r3, "PMC13311215")
    t5 = get_table(r3, "t0005")
    n3_a, n3_b = parse_n(t5[0][1]), parse_n(t5[0][2])
    checks3 = {}
    current_var = ""
    target_rows = {
        "SBP_3_months_after_post-discharge",
        "SBP_6_months_after_post-discharge",
        "TC_Baseline",
        "TC_3_months_after_post-discharge",
        "HDL_3_months_after_post-discharge",
        "LDL_Baseline",
        "LDL_3_months_after_post-discharge",
        "LVEF_Baseline",
    }
    for row in t5[1:]:
        if len(row) == 6:
            if row[0]:
                current_var = row[0]
            key = f"{current_var}_{row[1]}".replace(" ", "_")
            if key in target_rows:
                ma, sda = parse_mean_sd(row[2])
                mb, sdb = parse_mean_sd(row[3])
                rep_t = parse_float(row[4])
                rep_p = parse_float(row[5])
                res = two_sample_t(ma, sda, n3_a, mb, sdb, n3_b)
                assert rep_p > 0.05 and res["student_p"] < 0.05 and res["welch_p"] < 0.05
                # Assert worst-case 1-decimal rounding robustness (means 0.05 closer, SDs 0.05 wider)
                eps = 0.05
                m_hi, m_lo = (ma - eps, mb + eps) if ma > mb else (ma + eps, mb - eps)
                res_wc = two_sample_t(m_hi, sda + eps, n3_a, m_lo, sdb + eps, n3_b)
                assert res_wc["student_p"] < 0.05 and res_wc["welch_p"] < 0.05
                checks3[key] = {"raw_row": row, "reported_t": rep_t, "reported_p": rep_p, "worst_case_rounding_p": res_wc["welch_p"], **res}
        elif current_var == "SBP" and any("F=" in c for c in row):
            eff_lbl = next((c for c in row if "effects" in c.lower()), "")
            f_cell = next(c for c in row if "F=" in c)
            fm = re.search(r"F\s*=\s*([\d.]+).*?P\s*=\s*([\d.]+)", f_cell)
            if fm:
                f_val, p_rep = float(fm.group(1)), float(fm.group(2))
                df1, df2 = (1, n3_a + n3_b - 2) if "group" in eff_lbl.lower() else (2, 2 * (n3_a + n3_b - 2))
                p_ass = float(stats.f.sf(f_val, df1, df2))
                p_lb = float(stats.f.sf(f_val, 1, n3_a + n3_b - 2))
                assert p_rep > 0.05 and p_ass < 0.05 and p_lb < 0.05
                checks3[f"SBP_{eff_lbl.replace(' ', '_')}"] = {
                    "raw_cell": f_cell,
                    "reported_F": f_val,
                    "reported_p": p_rep,
                    "assumed_df": [df1, df2],
                    "exact_p_assumed_df": p_ass,
                    "exact_p_lower_bound_df1_238": p_lb,
                }
    assert len(checks3) == 11, f"Expected 11 parsed checks for PMC13311215, got {len(checks3)}"
    sg = checks3["SBP_Group_main_effects"]
    st = checks3["SBP_Time_main_effects"]
    si = checks3["SBP_Interaction_effects"]
    t_crossings = sum(1 for k in checks3 if not k.startswith("SBP_") or "effects" not in k)
    findings.append({
        "rank": 3,
        "pmcid": "PMC13311215",
        **{k: v for k, v in m3.items() if k != "xml_emails"},
        "domain": f"Anxiety & CHD (RCT completer analysis, N={n3_a + n3_b} of 309 randomized)",
        "error_class": f"Incompatible ANOVA F/P pairings (under assumed df) and {t_crossings} rounding-robust summary-stat crossings",
        "corresponding_author": "Qing Wu; Yuan Xue",
        "corresponding_email": "; ".join(m3["xml_emails"]),
        "email_source": "PMC XML",
        "raw_table": "Table 5 (t0005)",
        "arm_n": [n3_a, n3_b],
        "recomputed": checks3,
        "summary": (
            f"In Table 5 (n={n3_a} vs n={n3_b} completers), three SBP ANOVA F/P pairings are incompatible under assumed df "
            f"and lower-bound df=(1, {n3_a + n3_b - 2}): Group F={sg['reported_F']} (printed P={sg['reported_p']} vs p={sg['exact_p_assumed_df']:.2e}), "
            f"Time F={st['reported_F']} (printed P={st['reported_p']} vs p={st['exact_p_assumed_df']:.2e}, lower-bound p={st['exact_p_lower_bound_df1_238']:.2e}), "
            f"Interaction F={si['reported_F']} (printed P={si['reported_p']} vs p={si['exact_p_assumed_df']:.2e}, lower-bound p={si['exact_p_lower_bound_df1_238']:.2e}); "
            f"{t_crossings} rounding-robust summary-stat t-test rows also cross p=0.05."
        ),
    })

    # 4. PMC12459471 (Medicine 2025)
    r4 = load_xml("PMC12459471")
    m4 = get_meta(r4, "PMC12459471")
    t1_4 = get_table(r4, "T1")
    t2_4 = get_table(r4, "T2")
    n4_a, n4_b = parse_n(t1_4[0][1]), parse_n(t1_4[0][2])
    df4 = n4_a + n4_b - 2
    checks4 = {}
    for label_key, row in [
        ("Age", next(r for r in t1_4 if "Age" in r[0])),
        ("Course_of_disease", next(r for r in t1_4 if "Course" in r[0])),
    ]:
        ma, sda = parse_mean_sd(row[1])
        mb, sdb = parse_mean_sd(row[2])
        rep_t = parse_float(row[3])
        rep_p = parse_float(row[4])
        p_printed = float(2.0 * stats.t.sf(abs(rep_t), df4))
        res = two_sample_t(ma, sda, n4_a, mb, sdb, n4_b)
        assert rep_p > 0.05 and p_printed < 0.05 and res["student_p"] < 0.05
        checks4[label_key] = {"raw_row": row, "reported_t": rep_t, "reported_p": rep_p, "p_from_printed_t_df95": p_printed, **res}
    row_int = next(r for r in t2_4 if r and "Intervention group" in r[0])
    row_ctl = next(r for r in t2_4 if r and "Control group" in r[0])
    row_t = next(r for r in t2_4 if r and "t-values" in r[0].lower())
    row_p = next(r for r in t2_4 if r and "p-value" in r[0].lower())
    ma, sda = parse_mean_sd(row_int[2])
    mb, sdb = parse_mean_sd(row_ctl[2])
    rep_t_mmse = parse_float(row_t[2])
    rep_p_mmse = parse_float(row_p[2])
    p_printed_mmse = float(2.0 * stats.t.sf(abs(rep_t_mmse), df4))
    res_mmse = two_sample_t(ma, sda, n4_a, mb, sdb, n4_b)
    assert rep_p_mmse > 0.05 and p_printed_mmse < 0.05 and res_mmse["student_p"] < 0.05
    checks4["Baseline_MMSE_Table2"] = {
        "raw_cells": {"intervention": row_int[2], "control": row_ctl[2], "t": row_t[2], "p": row_p[2]},
        "reported_t": rep_t_mmse,
        "reported_p": rep_p_mmse,
        "p_from_printed_t_df95": p_printed_mmse,
        **res_mmse,
    }
    corresp_email_4 = next((e for e in m4["xml_emails"] if "chenghl" in e.lower()), m4["xml_emails"][0])
    findings.append({
        "rank": 4,
        "pmcid": "PMC12459471",
        **{k: v for k, v in m4.items() if k != "xml_emails"},
        "domain": "Vascular Cognitive Impairment (RCT, N=97)",
        "error_class": "Printed t-statistics incompatible with reported non-significant P-values across Table 1 and Table 2",
        "corresponding_author": "Hong-Liang Cheng",
        "corresponding_email": corresp_email_4,
        "email_source": "PMC XML",
        "raw_table": "Table 1 (T1) & Table 2 (T2)",
        "arm_n": [n4_a, n4_b],
        "recomputed": checks4,
        "summary": (
            f"In Tables 1 and 2 (n={n4_a} vs n={n4_b}, df={df4}), printed t-statistics match displayed means/SDs closely "
            f"but are paired with incompatible non-significant P-values: Baseline MMSE (Table 2: t={rep_t_mmse}, printed P={rep_p_mmse} vs exact p={p_printed_mmse:.6f}), "
            f"Age (Table 1: t={checks4['Age']['reported_t']}, printed P={checks4['Age']['reported_p']} vs exact p={checks4['Age']['p_from_printed_t_df95']:.6f}), "
            f"and Course of disease (Table 1: t={checks4['Course_of_disease']['reported_t']}, printed P={checks4['Course_of_disease']['reported_p']} vs exact p={checks4['Course_of_disease']['p_from_printed_t_df95']:.5f})."
        ),
    })

    # 5. PMC13440496 (Alzheimer's & Dementia 2026)
    r5 = load_xml("PMC13440496")
    m5 = get_meta(r5, "PMC13440496")
    t2_5 = get_table(r5, "alz71707-tbl-0002")
    dup_outcomes, non_dup_outcomes = [], []
    body_rows = t2_5[3:]
    for i in range(0, len(body_rows) - 1, 2):
        r_est, r_se = body_rows[i], body_rows[i + 1]
        if len(r_est) >= 10 and len(r_se) >= 9:
            est_t1, est_t2 = r_est[6], r_est[7]
            se_t1, se_t2 = r_se[5], r_se[6]
            entry = {
                "outcome": r_est[0],
                "INT_t1_t0_est": est_t1,
                "INT_t2_t0_est": est_t2,
                "INT_t1_t0_se": se_t1,
                "INT_t2_t0_se": se_t2,
                "d_t1_t0": r_est[8],
                "d_t2_t0": r_est[9],
            }
            if est_t1 == est_t2 and se_t1 == se_t2:
                dup_outcomes.append(entry)
            else:
                non_dup_outcomes.append(entry)
    full_text_5 = txt(r5.find(".//body"))
    prose_match = re.search(r"Delta\s*t\s*2[^=]{0,20}=\s*(\d+\.\d+),\s*SE\s*=\s*(\d+\.\d+)", full_text_5)
    prose_t2_est = prose_match.group(1) if prose_match else ""
    prose_t2_se = prose_match.group(2) if prose_match else ""
    assert len(dup_outcomes) == 12 and len(non_dup_outcomes) == 1 and prose_t2_est and not math.isclose(float(prose_t2_est), float(dup_outcomes[0]["INT_t2_t0_est"]), abs_tol=1e-9)
    findings.append({
        "rank": 5,
        "pmcid": "PMC13440496",
        **{k: v for k, v in m5.items() if k != "xml_emails"},
        "domain": "iRBD Cognitive Training (RCT, N=82)",
        "error_class": "Identical 6-month and 6-week intervention column across 12 of 13 outcomes (24 identical cells)",
        "corresponding_author": "Anja Ophey; Elke Kalbe",
        "corresponding_email": "; ".join(m5["xml_emails"]),
        "email_source": "PMC XML",
        "raw_table": "Table 2 (alz71707-tbl-0002)",
        "recomputed": {
            "total_outcomes": len(dup_outcomes) + len(non_dup_outcomes),
            "duplicated_outcomes": len(dup_outcomes),
            "duplicated_cells": len(dup_outcomes) * 2,
            "non_duplicated_outcome": non_dup_outcomes[0]["outcome"],
            "prose_t2_primary_est": prose_t2_est,
            "prose_t2_primary_se": prose_t2_se,
            "table_t2_primary_est": dup_outcomes[0]["INT_t2_t0_est"],
            "table_t2_primary_se": dup_outcomes[0]["INT_t2_t0_se"],
            "duplicated_rows": dup_outcomes,
        },
        "summary": (
            f"In Table 2, {len(dup_outcomes)} of {len(dup_outcomes) + len(non_dup_outcomes)} outcomes "
            f"({len(dup_outcomes) * 2} numeric cells: EMMs and SEs; only {non_dup_outcomes[0]['outcome']} differs) have identical "
            f"Intervention t2-t0 and t1-t0 values. Results prose reports six-month primary executive-functions change "
            f"{prose_t2_est} (SE {prose_t2_se}), contradicting Table 2's printed {dup_outcomes[0]['INT_t2_t0_est']} {dup_outcomes[0]['INT_t2_t0_se']}."
        ),
    })

    # 6. PMC12535106 (BMC Complementary Medicine and Therapies 2025)
    r6 = load_xml("PMC12535106")
    m6 = get_meta(r6, "PMC12535106")
    t3_6 = get_table(r6, "Tab3")
    tst_rows = t3_6[3:6]
    sl_rows = t3_6[6:9]
    exact_match_cells = sum(1 for a, b in zip(tst_rows, sl_rows) for ca, cb in zip(a[-8:], b[-8:]) if ca == cb)
    assert exact_match_cells == 24
    findings.append({
        "rank": 6,
        "pmcid": "PMC12535106",
        **{k: v for k, v in m6.items() if k != "xml_emails"},
        "domain": "Insomnia with Depressive Symptoms (Double-Blind RCT, N=59)",
        "error_class": "Identical 24-cell PSG outcome blocks (TST and SL) contradicting full-sample narrative",
        "corresponding_author": "Bin Zhang",
        "corresponding_email": "[redacted - see original publication]",
        "email_source": "Southern Medical University directory (absent from PMC XML)",
        "raw_table": "Table 3 (Tab3)",
        "recomputed": {"exact_duplicated_cells": exact_match_cells, "TST_rows": tst_rows, "SL_rows": sl_rows},
        "summary": (
            f"In Table 3 (secondary objective PSG outcomes), all 3 rows ({exact_match_cells} numeric cells across Week 4 and Week 8) "
            f"of Total Sleep Time (TST, min) are verbatim identical to Sleep Latency (SL, min)."
        ),
    })

    OUT_JSON.write_text(json.dumps(findings, indent=2))

    # Crossref REST API update/retraction audit persisted to disk
    audit = {
        "checked_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Crossref REST API (/works/{doi}); PubPeer not queried by this script",
        "records": [],
    }
    for f in findings:
        doi = f["doi"]
        rec = {"pmcid": f["pmcid"], "doi": doi, "pmid": f["pmid"], "status": "ok", "updated_by": [], "update_to": []}
        try:
            resp = requests.get(f"https://api.crossref.org/works/{doi}", timeout=30)
            if resp.ok:
                msg = resp.json().get("message", {})
                rec["updated_by"] = msg.get("updated-by", [])
                rec["update_to"] = msg.get("update-to", [])
            else:
                rec["status"] = f"http_{resp.status_code}"
        except Exception as exc:
            rec["status"] = f"error:{exc}"
        audit["records"].append(rec)
    OUT_AUDIT.write_text(json.dumps(audit, indent=2))

    print(f"VERIFIED_ALL_6_FROM_XML -> {OUT_JSON}")
    for f in findings:
        print(f"  #{f['rank']} {f['pmcid']} | PMID={f['pmid']} | {f['first_author']} et al. | {f['corresponding_email']}")
    return findings


if __name__ == "__main__":
    verify_all()
