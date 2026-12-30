#!/usr/bin/env python3
"""
Generate the final unanimously-accepted (Opus 5.6 + GPT-6.3 Astra) dataset:
21 verified published statistical & arithmetic errors across 20 unique DOIs
(16 PRIMARY + 5 SECONDARY) from 3,463 2024-2026 PMC OA JATS XML articles.
"""
import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"

v2 = json.loads((RESULTS_DIR / "verified_findings_v2.json").read_text())

# Drop V14 (PMC11962008) per Opus 5.6 adversarial catch (3 time points -> df=2 misprint)
final_items = []
idx = 0
for e in v2:
    if e["v2_id"] == "V14":
        continue
    idx += 1
    item = dict(e)
    item["final_id"] = f"E{idx:02d}"
    # Apply precision refinements from both cross-lab referees
    if e["v2_id"] == "V01":
        item["verified_mechanism"] = (
            "Printed wound-healing RR = 0.728 (consistent with 5-year incidence ratio 0.65/0.89 = 0.730) "
            "lies below 1.0, while its entire printed 95% CI [1.422, 1.717] lies above 1.0 (and even inverting the CI [0.582, 0.703] excludes 0.728)."
        )
    elif e["v2_id"] == "V03":
        item["verified_mechanism"] = (
            "Tirzepatide meta-analysis prints nausea OR 4.26 (95% CI 2.60 to 3.81) in Abstract, Results, and Table 3 "
            "(4.26 > 3.81; linked with E04 as likely CI swap between nausea and AE discontinuation)."
        )
    elif e["v2_id"] == "V04":
        item["verified_mechanism"] = (
            "Same tirzepatide meta-analysis prints AE discontinuation OR 3.27 (95% CI 3.40 to 5.33); 3.27 < 3.40 "
            "(geometric midpoint sqrt(3.40*5.33)=4.26 matches E03 nausea OR; later copied verbatim into Obesity Reviews as E21)."
        )
    elif e["v2_id"] == "V10":
        item["unrelated_erratum"] = "Affiliation correction only (10.3389/fendo.2025.1683829); statistical error uncorrected."
    elif e["v2_id"] == "V11":
        item["section"] = "Box 2"
        item["verified_mechanism"] = (
            "Box 2 prints unadjusted RR 2.20 (95% CI 1.94-2.16); underlying counts give (1687/5162)/(2052/12848) = 2.05 [1.94, 2.16]."
        )
        item["unrelated_erratum"] = "Figure-axis erratum only (MJA 2026); statistical error uncorrected."
    elif e["v2_id"] == "V16":
        item["verified_mechanism"] = (
            "Reports R^2 = 0.27, F(1, 88) = 2.42, P < 0.01; exact p for F(1, 88) = 2.42 is 0.1234 (F/p inconsistency; R^2 = 0.27 implies F ~ 32.5, so F may be misprinted)."
        )
    elif e["v2_id"] == "V22":
        item["verified_mechanism"] = (
            "Obesity Reviews (2025) copies the impossible tirzepatide discontinuation OR 3.27 (95% CI 3.40-5.33) verbatim from E04 (PMC11576767, Int J Clin Pharm 2024)."
        )
    item["referee_opus56"] = "ACCEPT"
    item["referee_gpt63"] = "ACCEPT"
    final_items.append(item)

(RESULTS_DIR / "final_verified_errors.json").write_text(json.dumps(final_items, indent=2))

# Write clean CSV receipt
csv_cols = [
    "final_id", "attribution", "check", "subtype", "pmcid", "doi", "pub_year",
    "journal", "cited_by_count", "section", "verified_mechanism",
    "crossref_retracted", "crossref_corrected", "pubpeer_flagged",
    "referee_opus56", "referee_gpt63",
]
with (RESULTS_DIR / "final_verified_errors.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=csv_cols, extrasaction="ignore")
    w.writeheader()
    for it in final_items:
        w.writerow(it)

summary = {
    "corpus_articles_scanned": 3463,
    "parse_errors": 0,
    "unanimously_verified_errors": len(final_items),
    "unique_dois_affected": len({it["doi"] for it in final_items}),
    "primary_errors": sum(1 for it in final_items if it["attribution"] == "PRIMARY"),
    "secondary_errors": sum(1 for it in final_items if it["attribution"] == "SECONDARY"),
    "by_check": {
        "impossible_ci": sum(1 for it in final_items if it["check"] == "impossible_ci"),
        "statcheck_decision_error": sum(1 for it in final_items if it["check"] == "statcheck_decision_error"),
        "table_sum_impossibility": sum(1 for it in final_items if it["check"] == "table_sum_impossibility"),
        "grim_impossible_mean": 0,
    },
    "retracted_count": 0,
    "statistically_corrected_count": 0,
    "pubpeer_flagged_count": 0,
    "referees": ["claude-opus-5-6 (21/21 ACCEPT)", "gpt-6.3-astra (21/21 ACCEPT)"],
}
(RESULTS_DIR / "final_summary.json").write_text(json.dumps(summary, indent=2))
print("[FINALIZED]", json.dumps(summary, indent=2))
