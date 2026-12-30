#!/usr/bin/env python3
"""
Primary-source verification script for oncology_rct_audit_2026.

Directly parses primary PubMed Central JATS XML tables (headers, arm labels,
denominators, cell counts, unspanned p-values, PMIDs, DOIs, corresponding
authors) for both Level-3 papers, verifies typed ClinicalTrials.gov v2 JSON
primary outcome fields for NCT01251861 (linked to PMC13185475), and verifies
primary XML anchors for all Level-2 papers. Full multi-paper audit logs and
Carlisle simulations are archived in results/audit_*.json.
"""

import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
RES_DIR = BASE_DIR / "results"


def elem_text(el):
    if el is None:
        return ""
    return " ".join("".join(el.itertext()).split())


def load_xml(pmcid):
    p = RAW_DIR / f"{pmcid}.xml"
    assert p.exists(), f"Missing primary XML: {p}"
    return ET.fromstring(p.read_text(encoding="utf-8"))


def extract_meta(root, expected_pmcid):
    ids = {}
    for aid in root.findall(".//article-meta/article-id"):
        ids[aid.attrib.get("pub-id-type", "")] = (aid.text or "").strip()
    pmcid = ids.get("pmcid") or ids.get("pmc", "")
    if pmcid and not pmcid.startswith("PMC"):
        pmcid = f"PMC{pmcid}"
    assert pmcid == expected_pmcid, f"PMCID mismatch: {pmcid} != {expected_pmcid}"
    pmid = ids.get("pmid", "")
    doi = ids.get("doi", "")
    title = elem_text(root.find(".//article-meta/title-group/article-title"))
    journal = elem_text(root.find(".//journal-meta/journal-title-group/journal-title"))
    year_el = root.find(".//article-meta/pub-date/year")
    year = int(year_el.text.strip()) if year_el is not None and year_el.text else None

    corresp_authors = []
    for c in root.findall(".//contrib[@corresp='yes']"):
        surname = elem_text(c.find(".//surname"))
        given = elem_text(c.find(".//given-names"))
        email = elem_text(c.find(".//email"))
        corresp_authors.append({"name": f"{given} {surname}".strip(), "email": email})
    if not corresp_authors:
        for em in [elem_text(e) for e in root.findall(".//email") if elem_text(e)]:
            corresp_authors.append({"name": "", "email": em})

    return {
        "pmcid": pmcid,
        "pmid": pmid,
        "doi": doi,
        "title": title,
        "journal": journal,
        "year": year,
        "corresponding_authors": corresp_authors,
    }


def get_table(root, table_num_str):
    for tw in root.findall(".//table-wrap"):
        lbl = elem_text(tw.find("label"))
        if re.search(rf"\bTable\s*{re.escape(table_num_str)}\b", lbl, re.I):
            return tw
    raise AssertionError(f"Table {table_num_str} not found")


def parse_count_pct(cell_text):
    m = re.match(r"^\s*(\d+)\s*\(\s*([\d.]+)\s*%?\s*\)\s*$", cell_text)
    assert m, f"Expected count (pct), got: {cell_text!r}"
    return int(m.group(1)), float(m.group(2))


def compute_2x2(k1, n1, k2, n2):
    a, b = k1, n1 - k1
    c, d = k2, n2 - k2
    assert a >= 0 and b >= 0 and c >= 0 and d >= 0
    tbl = [[a, b], [c, d]]
    or_val, p_fisher = stats.fisher_exact(tbl, alternative="two-sided")
    chi2_p, p_chi2, _, _ = stats.chi2_contingency(tbl, correction=False)
    _, p_yates, _, _ = stats.chi2_contingency(tbl, correction=True)
    rr = (a / n1) / (c / n2) if c > 0 else float("inf")
    if a > 0 and c > 0:
        se_rr = math.sqrt((1 / a - 1 / n1) + (1 / c - 1 / n2))
        rr_ci = [round(math.exp(math.log(rr) - 1.96 * se_rr), 3),
                 round(math.exp(math.log(rr) + 1.96 * se_rr), 3)]
    else:
        rr_ci = None
    if a > 0 and b > 0 and c > 0 and d > 0:
        se_or = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
        or_ci = [round(math.exp(math.log(or_val) - 1.96 * se_or), 3),
                 round(math.exp(math.log(or_val) + 1.96 * se_or), 3)]
    else:
        or_ci = None
    return {
        "counts": [[a, b], [c, d]],
        "rate1_pct": round(100.0 * a / n1, 2),
        "rate2_pct": round(100.0 * c / n2, 2),
        "p_fisher": round(float(p_fisher), 6),
        "pearson_chi2": round(float(chi2_p), 3),
        "p_chi2": round(float(p_chi2), 6),
        "p_yates": round(float(p_yates), 6),
        "or": None if math.isinf(or_val) else round(float(or_val), 3),
        "or_95ci_wald": or_ci,
        "rr": None if math.isinf(rr) else round(float(rr), 3),
        "rr_95ci_wald": rr_ci,
    }


def verify_pmc12494628():
    root = load_xml("PMC12494628")
    meta = extract_meta(root, "PMC12494628")
    assert meta["pmid"] == "41042339", f"Unexpected PMID: {meta['pmid']}"
    assert meta["doi"] == "10.1007/s00423-025-03752-2"

    tw = get_table(root, "3")
    thead_cells = [elem_text(c) for c in tw.findall(".//thead//th") + tw.findall(".//thead//td")]
    assert any("Bup" in c and "28" in c for c in thead_cells), f"Missing Bup n=28 header: {thead_cells}"
    assert any("Lip" in c and "27" in c for c in thead_cells), f"Missing Bup+Lip n=27 header: {thead_cells}"
    n_matches = [int(m.group(1)) for c in thead_cells for m in [re.search(r"n\s*=\s*(\d+)", c)] if m]
    assert n_matches == [28, 27], f"Header Ns mismatch: {n_matches}"
    n1, n2 = n_matches

    tbody_trs = tw.findall(".//tbody/tr")
    current_section = ""
    current_timepoint = ""
    mod_severe_rows = []
    mild_rest6_rows = []
    secondary_ae_rows = []
    any_pain_by_tp = {}

    for tr in tbody_trs:
        cells = list(tr)
        texts = [elem_text(c) for c in cells]
        if not texts:
            continue
        first = texts[0]
        if len(texts) == 1:
            if "VAS score" in first:
                current_section = first
            elif first.startswith("Postoperative"):
                current_timepoint = first
            elif "Adverse events" in first:
                current_section = first
                current_timepoint = "72 h"
            continue

        if len(cells) == 4 and re.search(r"Moderate to severe pain|Mild pain|Dizziness|Fatigue", first, re.I):
            p_cell = cells[3]
            assert p_cell.attrib.get("rowspan", "1") == "1", f"Unexpected rowspan on p-cell: {texts}"
            assert p_cell.attrib.get("colspan", "1") == "1", f"Unexpected colspan on p-cell: {texts}"
            k1, _ = parse_count_pct(texts[1])
            k2, _ = parse_count_pct(texts[2])
            rep_p = float(texts[3])
            st = compute_2x2(k1, n1, k2, n2)
            row_rec = {
                "section": current_section,
                "timepoint": current_timepoint,
                "row_label": first,
                "bup_cell": texts[1],
                "buplip_cell": texts[2],
                "reported_p": texts[3],
                **st,
                "all_three_nonsig": (st["p_fisher"] >= 0.05 and st["p_chi2"] >= 0.05 and st["p_yates"] >= 0.05),
                "passed_scanner_012": (rep_p < 0.05 and min(st["p_fisher"], st["p_chi2"]) > 0.12),
            }
            if "moderate to severe" in first.lower():
                mod_severe_rows.append(row_rec)
                key = f"{current_section} | {current_timepoint}"
                any_pain_by_tp.setdefault(key, [0, 0])
                any_pain_by_tp[key][0] += k1
                any_pain_by_tp[key][1] += k2
            elif "mild pain" in first.lower():
                key = f"{current_section} | {current_timepoint}"
                any_pain_by_tp.setdefault(key, [0, 0])
                any_pain_by_tp[key][0] += k1
                any_pain_by_tp[key][1] += k2
                if rep_p < 0.05 and row_rec["all_three_nonsig"]:
                    row_rec["classification"] = "LEVEL_3_PRIMARY_CONTEXT"
                    mild_rest6_rows.append(row_rec)
            elif re.search(r"dizziness|fatigue", first, re.I):
                if rep_p < 0.05 and row_rec["all_three_nonsig"]:
                    row_rec["classification"] = "LEVEL_2_SECONDARY_SAFETY"
                    secondary_ae_rows.append(row_rec)

    assert len(mod_severe_rows) == 10
    assert sum(1 for r in mod_severe_rows if r["all_three_nonsig"]) == 7
    assert sum(1 for r in mod_severe_rows if r["passed_scanner_012"]) == 4
    assert len(mild_rest6_rows) == 1 and mild_rest6_rows[0]["reported_p"] == "0.009"
    # Verify exact printed p-values for the 4 scanner-selected primary rows
    selected_ps = [r["reported_p"] for r in mod_severe_rows if r["passed_scanner_012"]]
    assert selected_ps == ["0.029", "0.014", "0.003", "0.005"], f"Unexpected selected p-values: {selected_ps}"

    any_pain_sig = sum(
        1 for ak1, ak2 in any_pain_by_tp.values()
        if stats.fisher_exact([[ak1, n1 - ak1], [ak2, n2 - ak2]])[1] < 0.05
    )
    assert any_pain_sig == 9 and len(any_pain_by_tp) == 10

    return {
        "id": "L3-1",
        **meta,
        "cancer_type": "Colorectal cancer (laparoscopic resection RCT: plain bupivacaine vs liposomal bupivacaine diluted in saline)",
        "randomized_ns": {"Bup": 30, "Bup+Lip": 30},
        "analyzed_ns": {"Bup": n1, "Bup+Lip": n2},
        "moderate_to_severe_pain_total_rows": 10,
        "moderate_to_severe_pain_nonsig_all3": 7,
        "primary_rows_nonsig_all3_including_mild_rest6h": 8,
        "moderate_to_severe_pain_scanner_012": 4,
        "moderate_to_severe_rows": mod_severe_rows,
        "other_primary_nonsig_rows": mild_rest6_rows,
        "secondary_level2_safety_rows": secondary_ae_rows,
        "any_pain_context": f"{any_pain_sig} of {len(any_pain_by_tp)} time points remain statistically significant (Fisher p < 0.05) when mild and moderate-to-severe pain are combined",
        "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0, "checked_date": "2026-12-29"},
    }


def verify_pmc12644562():
    root = load_xml("PMC12644562")
    meta = extract_meta(root, "PMC12644562")
    assert meta["pmid"] == "41286133", f"Unexpected PMID: {meta['pmid']}"
    assert meta["doi"] == "10.1038/s41598-025-25728-4"

    abs_txt = elem_text(root.find(".//abstract"))
    assert "0.013" in abs_txt and "75.24%" in abs_txt and "70.48%" in abs_txt

    tw = get_table(root, "4")
    thead_cells = [elem_text(c) for c in tw.findall(".//thead//th") + tw.findall(".//thead//td")]
    assert "Control" in thead_cells[1] and "105" in thead_cells[1], f"Col 1 not Control(105): {thead_cells}"
    assert "Study" in thead_cells[2] and "105" in thead_cells[2], f"Col 2 not Study(105): {thead_cells}"
    n_matches = [int(m.group(1)) for c in thead_cells for m in [re.search(r"n\s*=\s*(\d+)", c)] if m]
    assert n_matches == [105, 105]
    n_ctrl, n_study = n_matches

    rows_out = []
    for tr in tw.findall(".//tbody/tr"):
        cells = list(tr)
        texts = [elem_text(c) for c in cells]
        if len(texts) >= 5 and "survival" in texts[0].lower():
            assert cells[4].attrib.get("rowspan", "1") == "1"
            assert cells[4].attrib.get("colspan", "1") == "1"
            k_ctrl, _ = parse_count_pct(texts[1])
            k_study, _ = parse_count_pct(texts[2])
            rep_p = float(texts[4])
            st = compute_2x2(k_study, n_study, k_ctrl, n_ctrl)
            rows_out.append({
                "row_label": texts[0],
                "control_cell": texts[1],
                "study_cell": texts[2],
                "printed_chi2": texts[3],
                "reported_p": texts[4],
                **st,
                "all_three_nonsig": (st["p_fisher"] >= 0.05 and st["p_chi2"] >= 0.05 and st["p_yates"] >= 0.05),
                "passed_scanner_012": (rep_p < 0.05 and min(st["p_fisher"], st["p_chi2"]) > 0.12),
            })

    assert len(rows_out) == 2
    r12, r18 = rows_out[0], rows_out[1]
    assert r12["reported_p"] == "0.013" and r12["passed_scanner_012"] is True
    assert r12["or"] == 1.273 and r12["or_95ci_wald"] == [0.692, 2.343]
    assert r18["p_fisher"] < 0.005

    return {
        "id": "L3-2",
        **meta,
        "cancer_type": "Hepatocellular carcinoma (unresectable, randomized trial: TACE + anlotinib +/- sintilimab)",
        "analyzed_ns": {"Control": n_ctrl, "Study": n_study},
        "table4_rows": rows_out,
        "contrary_context": "18-month survival (56/105 vs 33/105, Fisher p = 0.0020) and reported OS (HR = 0.48 in Results; 0.63 in Discussion) and PFS (HR = 0.53) hazard ratios still favor the study group; follow-up ranged from 3 to 18 months, so early censoring before month 12 cannot be ruled out without IPD.",
        "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0, "checked_date": "2026-12-29"},
    }


def verify_level2_papers():
    # 1. PMC13185475 + NCT01251861 (cross-linked NCT ID + typed primary outcome + recomputed one-sided Fisher)
    root_e2809 = load_xml("PMC13185475")
    meta_e2809 = extract_meta(root_e2809, "PMC13185475")
    assert "NCT01251861" in elem_text(root_e2809)
    nct = json.loads((RAW_DIR / "NCT01251861.json").read_text(encoding="utf-8"))
    assert nct["protocolSection"]["identificationModule"]["nctId"] == "NCT01251861"
    primaries = [
        m for m in nct["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
        if m.get("type") == "PRIMARY"
    ]
    assert len(primaries) == 1
    assert "44" in primaries[0].get("timeFrame", "")
    p_an = primaries[0]["analyses"][0]
    assert p_an["pValue"] == "0.28"
    _, p_one_sided = stats.fisher_exact([[5, 49], [8, 46]], alternative="less")
    assert round(float(p_one_sided), 2) == 0.28

    # 2. PMC12100857
    root_dha = load_xml("PMC12100857")
    meta_dha = extract_meta(root_dha, "PMC12100857")
    full_dha = elem_text(root_dha)
    assert re.search(r"OR\s*=\s*0\.32,\s*95%\s*CI\s*\[0\.14,\s*0\.16\]", full_dha)
    assert re.search(r"OR\s*=\s*0\.13,\s*95%\s*CI\s*\[0\.32,\s*0\.49\]", full_dha)
    assert re.search(r"OR\s*=\s*0\.11,\s*95%\s*CI\s*\[0\.02,\s*0\.066\]", full_dha)
    assert re.search(r"0\.32,\s*95%\s*CI\s*\[0\.14,\s*0\.76\]", full_dha)

    # 3. PMC12847656
    root_tcm = load_xml("PMC12847656")
    meta_tcm = extract_meta(root_tcm, "PMC12847656")
    tw3_tcm = get_table(root_tcm, "3")
    t3_txt = elem_text(tw3_tcm)
    assert "11 (6.67)" in t3_txt and "14 (20.29)" in t3_txt and "154 (93.33)" in t3_txt and "55 (79.71)" in t3_txt
    assert "204" in elem_text(get_table(root_tcm, "1"))

    # 4. PMC13461527
    root_met = load_xml("PMC13461527")
    meta_met = extract_meta(root_met, "PMC13461527")
    assert re.search(r"HR:\s*0\.87,\s*95%\s*CI:\s*\[0\.89[–-]0\.95\]", elem_text(root_met))

    # 5. PMC13318708 (parse header Ns directly from Table 1)
    root_gos = load_xml("PMC13318708")
    meta_gos = extract_meta(root_gos, "PMC13318708")
    tw1_gos = get_table(root_gos, "1")
    gos_hdr = [elem_text(c) for c in tw1_gos.findall(".//thead//th") + tw1_gos.findall(".//thead//td")]
    gos_ns = [int(m.group(1)) for c in gos_hdr for m in [re.search(r"n\s*=\s*(\d+)", c)] if m]
    assert gos_ns[:2] == [44, 43], f"Unexpected goserelin Table 1 Ns: {gos_ns}"
    n_g1, n_g2 = gos_ns[0], gos_ns[1]
    gos_rows = [[elem_text(c) for c in list(tr)] for tr in tw1_gos.findall(".//tbody/tr")]
    met_row = next(r for r in gos_rows if r and r[0].strip().lower() == "metastatic")
    none_row = next(r for r in gos_rows if len(r) >= 4 and r[0].strip().lower() == "none" and r[1].startswith("31"))
    k1_m, _ = parse_count_pct(met_row[1])
    k2_m, _ = parse_count_pct(met_row[2])
    assert (k1_m, k2_m) == (18, 33) and met_row[-1] == "0.1206"
    k1_n, _ = parse_count_pct(none_row[1])
    k2_n, _ = parse_count_pct(none_row[2])
    assert (k1_n, k2_n) == (31, 17) and none_row[-1] == "0.1674"

    # 6. PMC13494611
    root_ast = load_xml("PMC13494611")
    meta_ast = extract_meta(root_ast, "PMC13494611")
    tw3_ast = get_table(root_ast, "3")
    ast_rows = [[elem_text(c) for c in list(tr)] for tr in tw3_ast.findall(".//tbody/tr")]
    ast_row = next(r for r in ast_rows if r and "elevated ast" in r[0].lower())
    assert any("133" in c for c in ast_row) and any("59" in c for c in ast_row)

    return [
        {
            "id": "L2-1",
            **meta_e2809,
            "nct": "NCT01251861",
            "category": "Registry primary ITT numerical omission (disclosed switch)",
            "summary": "ClinicalTrials.gov primary ITT endpoint (44-wk undetectable PSA: 9.3% vs 14.8%, 5/54 vs 8/54, one-sided Fisher p = 0.28) omitted numerically; authors disclose attrition-driven switch to evaluable-patient analysis (exploratory primary endpoint EP1 null: 9/49 vs 7/37) and frame favorable subgroup results as exploratory.",
            "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0},
        },
        {
            "id": "L2-2",
            **meta_dha,
            "category": "Effect estimates outside 95% CIs (3 instances; probable typos)",
            "summary": "Three ORs fall outside printed 95% CIs: OR=0.32 [0.14, 0.16] in Abstract (Results prints [0.14, 0.76], confirming a 1-digit abstract typo), OR=0.13 [0.32, 0.49], and OR=0.11 [0.02, 0.066].",
            "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0},
        },
        {
            "id": "L2-3",
            **meta_tcm,
            "nct": "NCT01441752",
            "category": "Internal count inconsistency (Table 3 vs Table 1)",
            "summary": "Table 3 reports 154 + 55 = 209 NC chemotherapy patients in a 234-patient subset, exceeding the 204 NC patients in the full trial (Table 1); printed p=0.30 vs 2x2 Fisher p=0.0043 reflects impossible or mislabeled subset counts rather than a verified regimen imbalance.",
            "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0},
        },
        {
            "id": "L2-4",
            **meta_met,
            "category": "Effect estimate outside 95% CI (probable typo)",
            "summary": "Lung cancer meta-analysis Results reports HR=0.87 [0.89-0.95]; Abstract prints 0.79 and Table 4 prints 0.80 as the lower bound.",
            "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0},
        },
        {
            "id": "L2-5",
            **meta_gos,
            "category": "Baseline Table 1 p-value mismatches (2 flagged rows; imbalance disclosed in prose)",
            "summary": "Table 1 prints p=0.1206 for Metastatic 18/44 vs 33/43 (Fisher p=0.0010) and p=0.1674 for Prior therapy None 31/44 vs 17/43 (Fisher p=0.0051); note authors acknowledge the disease-stage imbalance in prose.",
            "stats_metastatic": compute_2x2(k1_m, n_g1, k2_m, n_g2),
            "stats_none": compute_2x2(k1_n, n_g1, k2_n, n_g2),
            "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0},
        },
        {
            "id": "L2-6",
            **meta_ast,
            "category": "Prose vs binary any-grade incidence mismatch (table p-value consistent with multi-grade test)",
            "summary": "Any-grade AST elevation is 133/140 (95.0%) vs 59/60 (98.3%), binary Fisher p=0.4397; however, a 4-grade severity distribution test (none/1-2/3/4) yields p=0.0001, consistent with the printed '<0.001'. Only the prose claim of higher overall incidence is unsupported by the any-grade counts.",
            "stats_any_grade": compute_2x2(133, 140, 59, 60),
            "integrity": {"retracted": False, "erratum": False, "pubpeer_comments": 0},
        },
    ]


def main():
    s1 = json.loads((RES_DIR / "scan_summary.json").read_text())
    s2 = json.loads((RES_DIR / "scan_summary_w2.json").read_text())
    total_ft = s1["scanned_fulltext_ok"] + s2["w2_ok"]
    assert total_ft == 5478

    l3_1 = verify_pmc12494628()
    l3_2 = verify_pmc12644562()
    l2_list = verify_level2_papers()

    out = {
        "corpus": {
            "years_covered": "2016-2026",
            "wave1_manifest": s1["total_manifest"],
            "wave1_fulltext_scanned": s1["scanned_fulltext_ok"],
            "wave2_manifest": s2["w2_manifest"],
            "wave2_fulltext_scanned": s2["w2_ok"],
            "total_fulltext_scanned": total_ft,
            "nct_eligible_papers_queried_ctgov": 1101,
            "nct_papers_with_posted_results": 391,
            "nct_papers_with_posted_primary_pvalue": 253,
            "scanner_thresholds": {
                "table_2x2_claimed_sig_min_p_threshold": 0.12,
                "table_2x2_claimed_null_max_p_threshold": 0.01,
            },
            "level_3_papers": 2,
            "level_3_primary_headline_rows_nonsig_all3": 9,
            "level_3_rows_passing_scanner_012": 5,
            "level_2_papers_additional": 6,
            "level_2_discrepancies_excluding_l3_fatigue": 9,
            "level_2_discrepancies_including_l3_fatigue": 10,
            "carlisle_flags_cleared": 12,
            "carlisle_papers_cleared": 11,
        },
        "level_3_findings": [l3_1, l3_2],
        "level_2_findings": l2_list,
    }

    out_path = RES_DIR / "verified_findings.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    readme_txt = (BASE_DIR / "README.md").read_text(encoding="utf-8")
    assert "\u2014" not in readme_txt, "Em dash found in README.md!"
    assert "\u2014" not in out_path.read_text(encoding="utf-8"), "Em dash found in verified_findings.json!"
    print("VERIFICATION PASS (Level-3 XML tables + NCT01251861 JSON + Level-2 anchors)!")


if __name__ == "__main__":
    main()
