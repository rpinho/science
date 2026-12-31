#!/usr/bin/env python3
"""
Standalone primary-XML verification for cardio_autoimmune_rct_audit_2026.
Directly parses raw JATS XML tables from raw_sources/xml/ (zero hand-typed
table inputs) and recomputes all test statistics independently.
"""
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
XML_DIR = BASE / "raw_sources" / "xml"
OUT_JSON = BASE / "results" / "verified_audit_report.json"


def norm(el) -> str:
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


def parse_table_rows(root, label_substr: str):
    for tw in root.findall(".//table-wrap"):
        lbl = norm(tw.find("label"))
        if label_substr.lower() in lbl.lower():
            rows = []
            for tr in tw.findall(".//tr"):
                cells = [norm(c) for c in tr.findall("./*")]
                if cells:
                    rows.append(cells)
            return lbl, norm(tw.find("caption")), rows
    raise ValueError(f"Table {label_substr} not found")


def find_row(rows, *needles):
    for r in rows:
        joined = " | ".join(r).lower()
        if all(n.lower() in joined for n in needles):
            return r
    raise ValueError(f"Row matching {needles} not found")


def parse_count(cell: str) -> int:
    m = re.match(r"^\s*(\d+)", cell)
    if not m:
        raise ValueError(f"Cannot parse count from {cell!r}")
    return int(m.group(1))


def parse_mean_sd(cell: str):
    m = re.search(r"([+-]?\d+(?:\.\d+)?)\s*[±\u00b1]\s*(\d+(?:\.\d+)?)", cell)
    if not m:
        raise ValueError(f"Cannot parse mean+/-SD from {cell!r}")
    return float(m.group(1)), float(m.group(2))


def parse_arm_n(header_cell: str) -> int:
    m = re.search(r"n\s*=\s*(\d+)", header_cell, re.I)
    if not m:
        raise ValueError(f"Cannot parse n from {header_cell!r}")
    return int(m.group(1))


def binary_stats(k1: int, n1: int, k2: int, n2: int):
    table = [[k1, n1 - k1], [k2, n2 - k2]]
    _, fisher_p = stats.fisher_exact(table, alternative="two-sided")
    chi2_res = stats.chi2_contingency(table, correction=False)
    yates_res = stats.chi2_contingency(table, correction=True)
    p1, p2 = k1 / n1, k2 / n2
    rr = (p1 / p2) if p2 > 0 else float("inf")
    se_log_rr = math.sqrt((1 / k1 - 1 / n1) + (1 / k2 - 1 / n2))
    rr_ci = [math.exp(math.log(rr) - 1.96 * se_log_rr), math.exp(math.log(rr) + 1.96 * se_log_rr)]
    rd = p1 - p2
    se_rd = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    rd_ci = [rd - 1.96 * se_rd, rd + 1.96 * se_rd]
    return {
        "counts": f"{k1}/{n1} ({100*p1:.2f}%) vs {k2}/{n2} ({100*p2:.2f}%)",
        "pearson_chi2": round(float(chi2_res.statistic), 5),
        "pearson_p": round(float(chi2_res.pvalue), 6),
        "yates_p": round(float(yates_res.pvalue), 6),
        "fisher_p": round(float(fisher_p), 6),
        "rr": round(float(rr), 4),
        "rr_95ci": [round(rr_ci[0], 4), round(rr_ci[1], 4)],
        "risk_diff_pct": round(100 * rd, 2),
        "risk_diff_95ci_pct": [round(100 * rd_ci[0], 2), round(100 * rd_ci[1], 2)],
    }


def continuous_stats(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int):
    t_eq, p_eq = stats.ttest_ind_from_stats(m1, s1, n1, m2, s2, n2, equal_var=True)
    t_w, p_w = stats.ttest_ind_from_stats(m1, s1, n1, m2, s2, n2, equal_var=False)
    return {
        "summary": f"{m1} +/- {s1} (n={n1}) vs {m2} +/- {s2} (n={n2})",
        "student_t": round(float(t_eq), 4),
        "student_p": float(f"{p_eq:.4e}"),
        "welch_t": round(float(t_w), 4),
        "welch_p": float(f"{p_w:.4e}"),
    }


def get_meta(root):
    pmid = norm(root.find(".//article-id[@pub-id-type='pmid']"))
    doi = norm(root.find(".//article-id[@pub-id-type='doi']"))
    pmcid = norm(root.find(".//article-id[@pub-id-type='pmcid']"))
    title = norm(root.find(".//article-title"))
    journal = norm(root.find(".//journal-title"))
    corresp = []
    for c in root.findall(".//contrib[@contrib-type='author']"):
        sn = norm(c.find(".//surname"))
        gn = norm(c.find(".//given-names"))
        full = f"{gn} {sn}".strip()
        email_el = c.find(".//email")
        email = norm(email_el) if email_el is not None else None
        has_corresp = (
            c.attrib.get("corresp") == "yes"
            or email is not None
            or any("crsp" in (x.attrib.get("rid", "")).lower() or "cor" in (x.attrib.get("rid", "")).lower() for x in c.findall(".//xref"))
        )
        if has_corresp:
            corresp.append({"name": full, "email": email})
    return {"pmcid": pmcid, "doi": doi, "pmid": pmid, "title": title, "journal": journal, "corresponding_authors": corresp}


def main():
    # --- 1. PMC10996115 (LEVEL-3 DUAL ACCEPT) ---
    r1 = ET.parse(XML_DIR / "PMC10996115.xml").getroot()
    m1 = get_meta(r1)
    _, _, t4 = parse_table_rows(r1, "Table 4")
    n_icp = parse_arm_n(t4[0][1])
    n_icppd = parse_arm_n(t4[0][2])
    assert (n_icp, n_icppd) == (89, 90)

    def t4_bin(label, *needles):
        row = find_row(t4, *needles)
        k_icp = parse_count(row[1])
        k_icppd = parse_count(row[2])
        return {"endpoint": label, "table": "Table 4", "reported_p": row[3], **binary_stats(k_icppd, n_icppd, k_icp, n_icp)}

    # Locate exact rows in Table 4 by section order
    def find_after(rows, section_needle, row_needle):
        seen = False
        for r in rows:
            txt = " | ".join(r).lower()
            if section_needle.lower() in txt:
                seen = True
                continue
            if seen and row_needle.lower() in r[0].lower():
                return r
        raise ValueError(f"{section_needle} -> {row_needle} not found")

    def t4_sec_bin(label, sec_needle, row_needle):
        row = find_after(t4, sec_needle, row_needle)
        k_icp = parse_count(row[1])
        k_icppd = parse_count(row[2])
        return {"endpoint": label, "table": "Table 4", "reported_p": row[3], **binary_stats(k_icppd, n_icppd, k_icp, n_icp)}

    # Also check Table 6 (12-month MACE & Heart Failure)
    _, _, t6 = parse_table_rows(r1, "Table 6")
    def t6_bin(label, needle):
        row = find_row(t6, needle)
        k_icp = parse_count(row[2])
        k_icppd = parse_count(row[3])
        return {"endpoint": label, "table": "Table 6", "reported_p": row[4], **binary_stats(k_icppd, n_icppd, k_icp, n_icp)}

    # 90-min STR 3x2 omnibus check (required referee disclosure)
    str90_c = find_after(t4, "90 min after pci", "complete")
    str90_p = find_after(t4, "90 min after pci", "partial")
    str90_n = find_after(t4, "90 min after pci", "none")
    str90_mat = [[parse_count(str90_c[2]), parse_count(str90_c[1])],
                 [parse_count(str90_p[2]), parse_count(str90_p[1])],
                 [parse_count(str90_n[2]), parse_count(str90_n[1])]]
    str90_chi2_p = round(float(stats.chi2_contingency(str90_mat, correction=False).pvalue), 6)

    f1 = {
        **m1,
        "year": 2024,
        "domain": "Heart Disease (Acute Anterior STEMI PCI RCT)",
        "randomized_analyzed": "90 / 89 -> 90 / 89 (total n = 179)",
        "level": 3,
        "dual_referee_verdict": "LEVEL-3 ACCEPT (Claude Opus 5.6 + GPT-6.3 Astra)",
        "pubpeer_comments": 0,
        "crossref_updates": None,
        "summary": (
            "Primary-outcome statistical support fails across all four components of the defined primary "
            "reperfusion composite (TMPG 3, STR >= 70% at 30 min, STR >= 70% at 90 min, and TIMI 3): every "
            "component is printed with P < 0.05 (0.013 to 0.047) yet recomputes as non-significant (Pearson "
            "P = 0.152 to 0.278; Fisher P = 0.168 to 0.332). The joint primary composite (26.2% vs 14.8%) "
            "has no reported P-value and neither percentage is mathematically achievable from n = 90 or n = 89. "
            "Twelve-month MACE (printed P = 0.036 vs Pearson P = 0.132) and heart failure (printed P = 0.039 vs "
            "Pearson P = 0.158) also fail. Disclosures: the full 3x2 distribution for 90-min STR is significant "
            "(Pearson P = 0.031324, driven by fewer STR < 30% patients), and continuous LVEF/CTFC differences "
            "recompute as significant."
        ),
        "str90_3x2_omnibus_pearson_p": str90_chi2_p,
        "recomputed_endpoints": [
            t4_sec_bin("TMPG 3 after PCI (Primary Component, Abstract)", "tmpg flow after pci", "3"),
            t4_sec_bin("STR >= 70% at 30 min (Primary Component, Abstract)", "30 min after pci", "complete"),
            t4_sec_bin("STR >= 70% at 90 min (Primary Component, Abstract)", "90 min after pci", "complete"),
            t4_sec_bin("TIMI 3 after PTCA (Primary Component)", "timi flow grade after conventional ptca", "3 (normal flow)"),
            t6_bin("12-month MACE / Combined clinical outcome (Table 6)", "combined clinical outcome"),
            t6_bin("12-month Heart failure (Table 6)", "heart failure"),
            t4_sec_bin("TIMI 0 (no flow) after PTCA", "timi flow grade after conventional ptca", "0 (no flow)"),
            t4_sec_bin("Reperfusion syndrome (Total)", "reperfusion syndrome", "total"),
            t4_sec_bin("Premature ventricular contraction", "reperfusion syndrome", "premature ventricular"),
            t4_sec_bin("TMPG 1 after PCI", "tmpg flow after pci", "1"),
        ],
    }

    # --- 2. PMC12870050 (LEVEL-2 DUAL VERIFIED) ---
    r2 = ET.parse(XML_DIR / "PMC12870050.xml").getroot()
    m2 = get_meta(r2)
    email_map = {"Zong-ming Jiang": "[redacted - see original publication]", "Shuyun Liu": "[redacted - see original publication]"}
    for a in m2["corresponding_authors"]:
        if not a["email"] and a["name"] in email_map:
            a["email"] = email_map[a["name"]]
    _, _, t3_2 = parse_table_rows(r2, "Table 3")
    _, _, t4_2 = parse_table_rows(r2, "Table 4")
    n2_ind = parse_arm_n(t4_2[0][1])
    n2_usu = parse_arm_n(t4_2[0][2])
    assert (n2_ind, n2_usu) == (74, 70)

    aki_row = find_row(t4_2, "incidence of aki")
    ucs_row = find_row(t4_2, "ucs < 3.5")
    pneu_row = find_row(t4_2, "pneumonia")
    phent_row = find_after(t3_2, "phentolamine", "patients")

    f2 = {
        **m2,
        "year": 2026,
        "domain": "Hypertension (Intraoperative Blood Pressure Control RCT)",
        "randomized_analyzed": "82 / 84 -> 74 / 70 (analyzed n = 144)",
        "level": 2,
        "dual_referee_verdict": "LEVEL-2 VERIFIED (Claude Opus 5.6 + GPT-6.3 Astra)",
        "pubpeer_comments": 0,
        "crossref_updates": None,
        "summary": (
            "The primary outcome (creatinine-defined AKI: 10/74 vs 10/70, printed RR 0.95, P = 0.893) "
            "reproduces cleanly as null. However, secondary table outcomes contain severe arithmetic errors: "
            "UCS < 3.5 (57/148 vs 40/140 pooled measurements) prints unadjusted RR 0.45 (0.34-0.56), P < 0.01 "
            "vs crude RR 1.3480 (0.9674-1.8782), Pearson P = 0.074376 (independence check; pairing raises P) "
            "and contradicts the text's own individualized-arm medians (2.3 and 3.3, requiring >= 74 values < 3.5). "
            "Pneumonia (7/74 vs 12/70) prints RR 0.33 (0.15-0.87), P < 0.01 vs crude RR 0.5518 (0.2305-1.3211), "
            "Pearson P = 0.173306; Table 3 phentolamine (13/74 vs 7/70) prints P < 0.01 vs Pearson P = 0.189375. "
            "Reclassified to Level 2 because the primary AKI conclusion holds and the abstract's continuous UCS "
            "claim (Fig. 3) cannot be adjudicated without patient-level data."
        ),
        "recomputed_endpoints": [
            {"endpoint": "Primary outcome: AKI (Reproduces)", "table": "Table 4", "reported_p": aki_row[5], "reported_rr": aki_row[4], **binary_stats(parse_count(aki_row[1]), n2_ind, parse_count(aki_row[2]), n2_usu)},
            {"endpoint": "Secondary table row: UCS < 3.5 (pooled measurements, 2/pt)", "table": "Table 4", "reported_p": ucs_row[5], "reported_rr": ucs_row[4], **binary_stats(parse_count(ucs_row[1]), 2 * n2_ind, parse_count(ucs_row[2]), 2 * n2_usu)},
            {"endpoint": "Secondary outcome: Pneumonia", "table": "Table 4", "reported_p": pneu_row[5], "reported_rr": pneu_row[4], **binary_stats(parse_count(pneu_row[1]), n2_ind, parse_count(pneu_row[2]), n2_usu)},
            {"endpoint": "Intraoperative phentolamine use", "table": "Table 3", "reported_p": phent_row[3], **binary_stats(parse_count(phent_row[1]), n2_ind, parse_count(phent_row[2]), n2_usu)},
        ],
    }

    # --- 3. PMC11520686 (LEVEL-2 DUAL VERIFIED) ---
    r3 = ET.parse(XML_DIR / "PMC11520686.xml").getroot()
    m3 = get_meta(r3)
    assert m3["pmid"] == "39472848"
    _, _, t4_3 = parse_table_rows(r3, "Table 4")
    n3_a = parse_arm_n(t4_3[0][2])
    n3_b = parse_arm_n(t4_3[0][3])
    assert (n3_a, n3_b) == (36, 36)

    crp_pre_row = find_row(t4_3, "crp", "preoperative")
    idx_crp = t4_3.index(crp_pre_row)
    crp_post_row = t4_3[idx_crp + 1]
    wbc_pre_row = find_row(t4_3, "wbc", "preoperative")

    f3 = {
        **m3,
        "year": 2024,
        "domain": "Hypertension (Elderly Colorectal Cancer Surgery Anesthesia RCT)",
        "randomized_analyzed": "40 / 40 -> 36 / 36 (analyzed n = 72)",
        "level": 2,
        "dual_referee_verdict": "LEVEL-2 VERIFIED (Claude Opus 5.6 + GPT-6.3 Astra)",
        "pubpeer_comments": 0,
        "crossref_updates": None,
        "summary": (
            "Table 4 CRP test statistics fail recomputation: preoperative CRP (28.58 +/- 13.85 vs 60.62 +/- 16.76, "
            "n = 36 per arm) prints t = -0.633, P = 0.529 yet recomputes to t = -8.8418, Student P = 5.1578e-13 "
            "(Welch P = 6.8370e-13); postoperative CRP (30.56 +/- 12.57 vs 77.25 +/- 24.51) prints t = -3.361 vs "
            "recomputed t = -10.1701, Student P = 1.9724e-15. Preoperative WBC prints P = -3.377 while postoperative "
            "WBC prints t = 0.169, consistent with a diagonal t/P cell swap. Reclassified to Level 2 because "
            "postoperative CRP remains significant and the principal intestinal-recovery conclusions reproduce."
        ),
        "recomputed_endpoints": [
            {"endpoint": "Preoperative CRP (mg/L)", "table": "Table 4", "reported_t": crp_pre_row[4], "reported_p": crp_pre_row[5], **continuous_stats(*parse_mean_sd(crp_pre_row[2]), n3_a, *parse_mean_sd(crp_pre_row[3]), n3_b)},
            {"endpoint": "Postoperative CRP (mg/L)", "table": "Table 4", "reported_t": crp_post_row[3], "reported_p": crp_post_row[4], **continuous_stats(*parse_mean_sd(crp_post_row[1]), n3_a, *parse_mean_sd(crp_post_row[2]), n3_b)},
            {"endpoint": "Preoperative WBC (likely t/P cell swap)", "table": "Table 4", "reported_t": wbc_pre_row[4], "reported_p": wbc_pre_row[5], **continuous_stats(*parse_mean_sd(wbc_pre_row[2]), n3_a, *parse_mean_sd(wbc_pre_row[3]), n3_b)},
        ],
    }

    report = {
        "audit_id": "cardio-autoimmune-rct-audit-2026",
        "corpus_indexed": 4500,
        "xml_scanned": 4496,
        "outcome_tables_broad_pass2": 2364,
        "ctgov_checked": 750,
        "level_counts": {
            "level3_confirmed_papers": 1,
            "level2_deep_verified_papers": 2,
            "level3_screening_candidates_pass2": 14,
            "level2_screening_papers_pass1": 61,
            "level1_screening_papers_pass1": 22,
        },
        "dual_referee_status": "DUAL ACCEPT (Claude Opus 5.6 + GPT-6.3 Astra) after applying all required revisions",
        "confirmed_level3": [f1],
        "verified_level2": [f2, f3],
    }
    OUT_JSON.write_text(json.dumps(report, indent=2))
    print(f"Wrote {OUT_JSON} cleanly. All XML assertions passed.")


if __name__ == "__main__":
    main()
