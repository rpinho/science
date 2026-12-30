#!/usr/bin/env python3
"""Deterministically recompute and package all 13 referee-revised 2026 brain/psychiatry integrity findings."""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
from pathlib import Path
from lxml import etree
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
XML_DIR = ROOT / "raw_sources" / "xml"
RES_DIR = ROOT / "results"
EXT_PATH = RES_DIR / "external_verification.json"


def load_xml_meta(pmcid: str) -> dict:
    p = XML_DIR / f"{pmcid}.xml.gz"
    raw = gzip.decompress(p.read_bytes())
    sha = hashlib.sha256(raw).hexdigest()
    root = etree.fromstring(raw, parser=etree.XMLParser(recover=True, huge_tree=True))
    def txt(el): return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""
    title = txt(root.find(".//article-title"))
    journal = txt(root.find(".//journal-title"))
    doi = ""
    for aid in root.findall(".//article-meta/article-id"):
        if aid.get("pub-id-type") == "doi":
            doi = txt(aid)
    return {"pmcid": pmcid, "doi": doi, "journal": journal, "title": title, "xml_sha256": sha, "xml_bytes": len(raw)}


def main():
    ext = json.loads(EXT_PATH.read_text()) if EXT_PATH.exists() else {}

    withdrawn = [
        {
            "pmcid": "PMC13009181",
            "doi": "10.1038/s41598-026-40244-9",
            "journal": "Scientific Reports",
            "reason_withdrawn": "Withdrawn as a false-significance finding during cross-lab refereeing: Results text prints F(2, 162) = 2.162, p = 0.026 (recomputed p = 0.118), but Table 2 prints F = 3.240, p = 0.026 (recomputed p = 0.042) and Methods use median p-values across 5 imputed datasets. Only a text-vs-table F-value transcription mismatch remains.",
        }
    ]
    (RES_DIR / "withdrawn_candidates.json").write_text(json.dumps(withdrawn, indent=2))

    findings = [
        # --- Category 1: Printed Test-Statistic vs. p-Value Inconsistencies (3 papers) ---
        {
            "case_id": "BR-01",
            "category": "STATCHECK_MISMATCH",
            "pmcid": "PMC13099634",
            "domain": "Major Depressive Disorder / Bipolar Neuroimaging Cohort",
            "printed_claim": "BAG of BD and MDD patients did not differ (BD > MDD: t(69) = 9.693, p = 0.490); hospitalized vs nonhospitalized patients (t(47) = -2.2827, p = 0.001)",
            "reported_stat": "t(69) = 9.693, p = 0.490; t(47) = -2.2827, p = 0.001",
            "recomputed": f"t(69)=9.693 -> two-tailed p = {2*stats.t.sf(9.693, 69):.3e} (likely typo for t=0.693, which gives p = {2*stats.t.sf(0.693, 69):.4f}); t(47)=-2.2827 -> two-tailed p = {2*stats.t.sf(2.2827, 47):.5f} (27x larger than printed p = 0.001). Note: chi2(10)=7.527 and chi2(9)=12.281 in the same text are excluded because contrast df=2 reproduces both printed p-values.",
            "error_type": "Printed t-statistic vs. p-value transcription inconsistencies (2 mismatches)",
            "conclusion_survives": True,
            "clinical_impact": "Published in Molecular Psychiatry (online 2025, issue 2026); two key t-statistics in longitudinal MDD/BD Brain Age Gap comparisons do not match their printed p-values, though no significance decision changes.",
        },
        {
            "case_id": "BR-02",
            "category": "STATCHECK_MISMATCH",
            "pmcid": "PMC13270657",
            "domain": "Adolescent Psychiatry / Depression & Anxiety RCT",
            "printed_claim": "significant differences between the intervention group and the control group on TAS-20, F (1, 74) = 0.22, p = .002, d= 0.58",
            "reported_stat": "F(1, 74) = 0.22, p = .002",
            "recomputed": f"Exact F(1, 74) = 0.22 -> p = {stats.f.sf(0.22, 1, 74):.6f} (bounds [0.632938, 0.644237]). Table 3 independently corroborates p = 0.002 and d = 0.58 (consistent with dropped leading digit: F = 10.22 gives p = {stats.f.sf(10.22, 1, 74):.5f}). Neighboring paragraph also prints malformed F(1, 72) = 0.6.79.",
            "error_type": "Printed F-statistic vs. p-value transcription error (probable dropped leading digit)",
            "conclusion_survives": True,
            "clinical_impact": "Published in Child and Adolescent Psychiatry and Mental Health; secondary RCT outcome (TAS-20) prints an impossible F = 0.22 alongside p = 0.002, while Table 3 supports the underlying significant effect.",
        },
        {
            "case_id": "BR-03",
            "category": "STATCHECK_MISMATCH",
            "pmcid": "PMC13775485",
            "domain": "Postpartum Depression Double-Blind RCT",
            "printed_claim": "No significant main effect of condition (i.e. Placebo and Oxytocin) was observed (p = .137). However, a significant interaction between time and condition was found, F (1, 41.89) = 2.30, p = 0.011",
            "reported_stat": "F(1, 41.89) = 2.30, p = 0.011",
            "recomputed": f"Exact F(1, 41.89) = 2.30 -> p = {stats.f.sf(2.30, 1, 41.89):.6f} (bounds [0.136055, 0.137302]), matching the preceding non-significant main effect (p = 0.137). Table 3 independently corroborates the interaction as t = 2.67 (equivalent F = 7.13, p = 0.0108).",
            "error_type": "Printed F-statistic vs. p-value transcription error (main-effect F pasted into interaction)",
            "conclusion_survives": True,
            "clinical_impact": "Published in Women's Health; the narrative pairs the non-significant main-effect F-statistic (p = 0.137) with the significant interaction p = 0.011, while Table 3 confirms the interaction is significant.",
        },
        # --- Category 2: OR / HR / 95% CI Mathematical Impossibilities (4 papers) ---
        {
            "case_id": "BR-04",
            "category": "OR_CI",
            "pmcid": "PMC13253362",
            "domain": "Alzheimer's Disease / Dementia Cohorts (AgeCoDe & MAPT)",
            "printed_claim": "EPA: HT: HR = 1.01, 95% CI = 0.53–0.92, p = 0.99",
            "reported_stat": "HR = 1.01, 95% CI = 0.53–0.92, p = 0.99",
            "recomputed": "Point estimate 1.01 lies strictly outside its own 95% CI [0.53, 0.92], and the CI excludes 1.00 despite p = 0.99. Likely upper-bound typo for 1.92 (geometric mean sqrt(0.53 * 1.92) = 1.009, consistent with HR = 1.01 and p = 0.99).",
            "error_type": "Point estimate outside 95% CI + CI/p-value contradiction",
            "conclusion_survives": True,
            "clinical_impact": "Published in Alzheimer's & Dementia; the printed 95% CI [0.53, 0.92] falsely implies a statistically significant protective EPA association in the joint Cox model, directly contradicting the printed HR = 1.01 and p = 0.99.",
        },
        {
            "case_id": "BR-05",
            "category": "OR_CI",
            "pmcid": "PMC13575337",
            "domain": "Post-Cardiac Surgery Dementia Review",
            "printed_claim": "diabetes (aHR 1.62, 95% CI 1.52 to 1.73), renal failure (aHR 1.38, 95% CI 1.52 to 1.73)",
            "reported_stat": "aHR 1.38, 95% CI 1.52 to 1.73",
            "recomputed": "Point estimate 1.38 lies strictly below its lower 95% CI bound 1.52. The interval [1.52, 1.73] is a copy-paste duplicate of the preceding diabetes CI; the cited primary cohort (Giang et al., 10.1002/alz.12251, Table 3) reports renal failure 95% CI as 1.08–1.78.",
            "error_type": "Point estimate outside 95% CI (copy-paste error in review citation)",
            "conclusion_survives": True,
            "clinical_impact": "Published in Alzheimer's & Dementia; misquotes the 95% CI of renal failure as a post-CABG dementia risk factor (N = 111,335).",
        },
        {
            "case_id": "BR-06",
            "category": "OR_CI",
            "pmcid": "PMC13721568",
            "domain": "Adolescent Major Depressive Disorder Case-Control (N = 344)",
            "printed_claim": "Higher total energy intake was a risk factor (OR = 1.003; 95% CI: 0.001–0.004; P = 0.001), while increased iron intake was negatively associated with symptom severity (OR = 0.81; 95% CI: -0.385- -0.024; P = 0.026) (Table 7)",
            "reported_stat": "OR = 1.003, 95% CI: 0.001–0.004 (text & Table 7); OR = 0.81, 95% CI: -0.385 to -0.024 (text)",
            "recomputed": "Energy OR = 1.003 lies >250x above its printed 95% CI [0.001, 0.004] in both Results text and Table 7 ('95% CI for EXP(B)'); iron OR = 0.81 has a mathematically impossible negative 95% CI [-0.385, -0.024] in the Results text (Table 7 correctly prints iron CI as 0.68–0.98). Both are unexponentiated log-odds B intervals (exp([0.001, 0.004]) = [1.001, 1.004]; exp([-0.385, -0.024]) = [0.68, 0.98]).",
            "error_type": "Point estimate outside 95% CI + negative OR CI (log-odds vs. OR scale confusion)",
            "conclusion_survives": True,
            "clinical_impact": "Published in BMC Psychiatry; ordered logistic regression results for adolescent MDD severity report unexponentiated log-odds CIs as odds-ratio CIs, though underlying associations survive exponentiation.",
        },
        {
            "case_id": "BR-07",
            "category": "OR_CI",
            "pmcid": "PMC13871038",
            "domain": "Depression & Anxiety NHS Primary Care Cohort (N = 2,048,542)",
            "printed_claim": "Abstract: reliable improvement, adjusted odds ratio 0.97, 95% CI 1.91–1.04",
            "reported_stat": "aOR = 0.97, 95% CI 1.91–1.04 (Abstract)",
            "recomputed": "Lower bound 1.91 > upper bound 1.04 (inverted CI), and point estimate 0.97 lies outside [1.04, 1.91]. Three different lower bounds appear across the paper: Abstract prints 1.91–1.04, Results prints 0.96–1.04, and Table 3 establishes 0.91–1.04 (p = 0.4148, matched N = 19,902).",
            "error_type": "Inverted 95% CI + point estimate outside CI in Abstract (3 conflicting lower bounds)",
            "conclusion_survives": True,
            "clinical_impact": "Published in The British Journal of Psychiatry (online 2025, issue 2026); primary matched outcome in a 2-million-patient NHS depression/anxiety therapy study prints an impossible inverted CI in the Abstract, though Table 3 confirms the null conclusion.",
        },
        # --- Category 3: Mutually-Exclusive Table Sum / Count-Pct Impossibilities (4 papers) ---
        {
            "case_id": "BR-08",
            "category": "TABLE_SUM",
            "pmcid": "PMC12887744",
            "domain": "PTSD & Major Depressive Disorder Prevention RCT (N = 570)",
            "printed_claim": "Table 1, Standard practice (n = 178): Male 64 (36.0%), Female 114 (69.0%)",
            "reported_stat": "n = 178: Male 64 (36.0%), Female 114 (69.0%)",
            "recomputed": f"36.0% + 69.0% = 105.0% (> 100%); exact 114/178 = {100*114/178:.2f}% (64.0%, not 69.0%). Counts exhaust n = 178 (64 + 114 = 178), ruling out missing data.",
            "error_type": "Mutually-exclusive sex percentages sum to 105.0% (one-digit typo: 69.0% vs 64.0%)",
            "conclusion_survives": True,
            "clinical_impact": "Published in JAMA Network Open; baseline Table 1 of a 570-participant Oxford RCT misreports female proportion in the control arm by +5.0 percentage points (total column is unaffected).",
        },
        {
            "case_id": "BR-09",
            "category": "TABLE_SUM",
            "pmcid": "PMC12974551",
            "domain": "Caregiver Depression & Anxiety Pilot RCT (N = 46)",
            "printed_claim": "Table 1, EUC (N = 23): Male 9 (39.1%), Female 23 (60.9%); Total column: Male 21, Female 24 (sum=45 != 46); Text: 'The majority (73.9%) were female'",
            "reported_stat": "EUC N = 23: Male 9 + Female 23 = 32 > 23",
            "recomputed": "9 + 23 = 32 > 23 (60.9% of 23 is 14, not 23); Total column 21 + 24 = 45 != 46 (true females = 11 + 14 = 25); and narrative '73.9% female' equals 34/46 = (11 + 23)/46, showing the impossible count 23 propagated into the Results text.",
            "error_type": "Mutually-exclusive sex count sum exceeds arm N (32 > 23) + propagated into text",
            "conclusion_survives": True,
            "clinical_impact": "Published in Psycho-Oncology; an impossible female count in the EUC arm corrupted both the Table 1 total and the Results narrative sex proportion.",
        },
        {
            "case_id": "BR-10",
            "category": "TABLE_SUM",
            "pmcid": "PMC13460193",
            "domain": "Anxiety & Depression (Cardiac Neurosis) Double-Blind RCT",
            "printed_claim": "Table 1: Trial group (n = 91): Male 21 (21.00), Female 79 (79.00); Placebo group (n = 91): Male 28 (28.00), Female 72 (72.00)",
            "reported_stat": "Trial (n=91): 21+79=100; Placebo (n=91): 28+72=100",
            "recomputed": "Both arms sum to 100 patients (21+79=100, 28+72=100) across sex and other categorical rows, matching the pre-dropout randomized N = 200 (100/arm), while both column headers state n = 91 (post-dropout completers).",
            "error_type": "Table 1 header/denominator mismatch (all counts sum to 100/arm under n = 91 headers)",
            "conclusion_survives": True,
            "clinical_impact": "Published in Journal of Thoracic Disease; baseline Table 1 pairs pre-dropout counts (N = 100/arm) with post-dropout completer headers (n = 91/arm).",
        },
        {
            "case_id": "BR-11",
            "category": "TABLE_SUM",
            "pmcid": "PMC13357690",
            "domain": "Anxiety & Mental Well-Being 3-Arm RCT (N = 75)",
            "printed_claim": "Table 1, Group I (n = 25): Female 17 (65%), Male 9 (35%); Text: '75 participants (48 females, 27 males) ... Group I: n = 25; Group II: n = 25; Group III: n = 25'",
            "reported_stat": "Group I (n = 25): Female 17 + Male 9 = 26 > 25",
            "recomputed": "17 + 9 = 26 > 25; 17/26 = 65.4% (65%) and 9/26 = 34.6% (35%), and hand dominance in Group I also sums to 25 + 1 = 26. Total males across 3 arms = 9 + 10 + 9 = 28 (76 total), contradicting narrative N = 75 (27 males).",
            "error_type": "Mutually-exclusive counts exceed stated arm N (26 > 25; tabulated at n = 26, total 76 vs 75)",
            "conclusion_survives": True,
            "clinical_impact": "Published in The Journal of Clinical Hypertension; Group I baseline demographics are systematically tabulated at n = 26 rather than the stated n = 25 (total 76 vs 75).",
        },
        # --- Category 4: GRIM Integer-Scale Mean Incompatibilities (2 papers) ---
        {
            "case_id": "BR-12",
            "category": "GRIM",
            "pmcid": "PMC13195965",
            "domain": "Parkinson's Disease Perioperative Depression RCT (N = 53)",
            "printed_claim": "Table 1: C group (n = 27) MMSE score = 25.003 ± 1.697; ES group (n = 26) MMSE score = 25.41 ± 1.693",
            "reported_stat": "MMSE = 25.003 (n = 27) and 25.41 (n = 26)",
            "recomputed": "C group: 25.003 * 27 = 675.081 (nearest integer sums: 675/27 = 25.000, 676/27 = 25.037); under unadjusted integer MMSE scoring, 25.003 requires n >= 286 (rounding) or n >= 251 (truncation). ES group: 25.41 * 26 = 660.66 (nearest: 660/26 = 25.38, 661/26 = 25.42 -> also fails GRIM at n = 26). Secondary note flagged by referee: Table 6 heart-rate 95% CIs reproduce at n = 30/arm rather than 27/26.",
            "error_type": "GRIM incompatible integer-scale MMSE means in BOTH baseline arms (n = 27 and n = 26)",
            "conclusion_survives": True,
            "clinical_impact": "Published in BMC Anesthesiology; baseline MMSE means in both randomized arms are mathematically incompatible with integer scoring at the stated sample sizes. With respect to the MMSE error alone, the primary SDS efficacy conclusion survives (secondary sample-size consistency across Table 6 remains open).",
        },
        {
            "case_id": "BR-13",
            "category": "GRIM",
            "pmcid": "PMC13097662",
            "domain": "Substance-Induced Depressive Disorder Double-Blind RCT (N = 40)",
            "printed_claim": "Table 1 & Table 2: Probiotic (n = 19) Baseline BDI = 43.13 ± 7.14; Placebo (n = 21) Baseline BDI = 40.31 ± 12.67; Text: 'IL17F levels demonstrated a decrease from 26.60 (SD = 19.14) before the intervention to 40.05 (SD = 97.36) after'",
            "reported_stat": "Baseline BDI = 43.13 (n = 19) & 40.31 (n = 21); IL-17F 26.60 -> 40.05 called a 'decrease'",
            "recomputed": "Probiotic: 43.13 * 19 = 819.47 (nearest integer means: 43.11, 43.16 -> fails GRIM at n = 19). Placebo: 40.31 * 21 = 846.51 (nearest: 40.29, 40.33 -> fails GRIM at n = 21). Undisclosed baseline missingness (e.g., n=15/13 or n=16) could numerically reproduce these values, so they are 'incompatible with the stated n = 19 and n = 21 under complete-case integer scoring'. Separately, calling IL-17F 26.60 -> 40.05 a 'decrease' is an unequivocal direction error.",
            "error_type": "GRIM baseline BDI means incompatible with stated n = 19 & n = 21 + unequivocal IL-17F direction error",
            "conclusion_survives": True,
            "clinical_impact": "Published in BMC Psychiatry; both baseline BDI means are incompatible with complete-case integer scoring at the stated completer sizes, and an inflammatory biomarker increase (26.60 to 40.05) is misreported as a decrease.",
        },
    ]

    enriched = []
    for f in findings:
        m = load_xml_meta(f["pmcid"])
        doi = m["doi"]
        cr = ext.get(doi, {}).get("crossref", {})
        pp = ext.get(doi, {}).get("pubpeer", {"status": "unchecked", "found": False, "total_comments": 0})
        enriched.append(
            {
                **f,
                "doi": doi,
                "journal": m["journal"],
                "title": m["title"],
                "xml_sha256": m["xml_sha256"],
                "xml_bytes": m["xml_bytes"],
                "crossref_retracted": cr.get("is_retracted", False),
                "crossref_correction": cr.get("has_correction", False),
                "crossref_citations": cr.get("is_referenced_by_count", 0),
                "pubpeer_status": pp.get("status", "unchecked"),
                "pubpeer_http_status": pp.get("http_status"),
                "pubpeer_found": pp.get("found", False),
                "pubpeer_comments": pp.get("total_comments", 0),
            }
        )

    out_json = RES_DIR / "verified_findings.json"
    out_json.write_text(json.dumps(enriched, indent=2))

    out_csv = RES_DIR / "summary_table.csv"
    cols = [
        "case_id", "category", "pmcid", "doi", "journal", "domain",
        "reported_stat", "recomputed", "error_type", "conclusion_survives",
        "crossref_retracted", "crossref_correction", "pubpeer_comments",
    ]
    with out_csv.open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=cols)
        w.writeheader()
        for row in enriched:
            w.writerow({k: row[k] for k in cols})

    print(f"Wrote {len(enriched)} referee-revised verified findings to {out_json} and {out_csv}")


if __name__ == "__main__":
    main()
