#!/usr/bin/env python3
"""
Deterministically apply all strict artifact-elimination rules AND cross-lab
blind referee (Claude Opus 5.6 + GPT-6.3 Astra) revisions to produce the final
unconditional verified inventory:
  - results/verified_errors.json (19 papers, 20 unconditional error instances)
  - results/conditional_grim_sensitivity.json (2 conditional GRIM papers, 4 instances)
  - results/excluded_artifacts.json (10 excluded papers, 19 instances)
  - results/audit_summary.json (exact counts, denominators, year skew, Wilson 95% CIs)
"""

import json
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
RESULTS_DIR = BASE_DIR / "results"

EXCLUSIONS: Dict[str, str] = {
    "PMC13253424": "already_corrected_crossref (10.3389/fmed.2026.1902914) + PubPeer-flagged",
    "PMC13154384": "already_corrected_crossref (10.3389/fcvm.2026.1874587)",
    "PMC12716772": "already_corrected_crossref (10.1371/journal.pone.0342078)",
    "PMC12573834": "external_study_citation_in_discussion (not authors' primary result)",
    "PMC13852640": "external_study_citation_in_review (quotes Walkey et al. 2016; caught by cross-lab referees)",
    "PMC12575409": "mmrm_least_squares_mean_plus_se (GRIM inapplicable to adjusted LS means)",
    "PMC12882343": "mean_imputation_described_in_methods (GRIM conservative exclusion)",
    "PMC13776530": "dropout_effective_n_mismatch (79/87 completed vs n=29 header)",
    "PMC12918696": "control_arm_discontinuation_plausible_n29 (GRIM conservative exclusion)",
    "PMC12246069": "available_case_missing_data_disclosed_in_methods (caught by cross-lab referees)",
}

CONDITIONAL_GRIM: Dict[str, str] = {
    "PMC13810420": "conditional_grim_unreported_missingness_feasible_at_n19_n21 (also has Table 1 t-vs-F p-value mismatch and ARAT median outside IQR)",
    "PMC13872423": "conditional_grim_complete_case_claimed_but_double_rounding_or_truncation_sensitive",
}

# Separated mechanism & clinical-impact classification per cross-lab referee guidance
CLASSIFICATION: Dict[str, Dict[str, str]] = {
    "PMC12138801": {"category": "ci_wrong_value", "mechanism": "copied_upper_bound_from_adjacent_row", "impact": "Moderate", "note": "All-cause death VCAM-1 T3 aHR 1.42 (1.06-1.37), P=.02; implied upper bound ~1.90; significance unchanged."},
    "PMC13477359": {"category": "ci_wrong_value", "mechanism": "erroneous_point_estimate_outside_null_ci", "impact": "Moderate-High", "note": "High-bleeding-risk MI PSM-adjusted HR 0.53 (0.66-1.36), P=0.768; CI geometric center 0.95 matches null P."},
    "PMC13679212": {"category": "ci_wrong_value", "mechanism": "abstract_ci_opposite_direction_to_table2", "impact": "Moderate-High", "note": "Abstract prints AOR 1.292 (0.616-0.993); Table 2 & Results print 1.061-1.573."},
    "PMC13576611": {"category": "ci_digit_or_decimal_shift", "mechanism": "tenfold_decimal_shift_point_estimate", "impact": "Moderate", "note": "Printed OR 0.665 (0.026-0.163); raw counts 5/189 vs 97/329 yield exact OR 0.0650."},
    "PMC11631320": {"category": "ci_digit_or_decimal_shift", "mechanism": "probable_missing_leading_digit", "impact": "Moderate", "note": "Printed HR 2.40 (2.78-55.44), P=0.001; CI geometric center 12.41 matches P=0.0010."},
    "PMC13195502": {"category": "ci_digit_or_decimal_shift", "mechanism": "probable_first_digit_typo_2.01_vs_1.01", "impact": "Moderate", "note": "UK Biobank stroke BMI HR 2.01 (1.00-1.03); CI center 1.015."},
    "PMC13390230": {"category": "ci_digit_or_decimal_shift", "mechanism": "probable_digit_transposition_1.928_vs_1.298", "impact": "Low-Typo", "note": "Table 1 HR 1.928 (1.051-1.603), P=0.015; CI center 1.298 matches P=0.0154."},
    "PMC13621940": {"category": "ci_digit_or_decimal_shift", "mechanism": "probable_omitted_zero_1.66_vs_1.066", "impact": "Low-Typo", "note": "Table 3 HR 1.480 (1.66-2.055), P=0.019; implied lower bound 1.066 matches P=0.0192."},
    "PMC12313486": {"category": "ci_digit_or_decimal_shift", "mechanism": "incompatible_lower_bound_0.26_for_hr_0.23", "impact": "Low-Typo", "note": "Printed HR 0.23 (0.26-0.33); text states 77% risk reduction supporting 0.23."},
    "PMC13070555": {"category": "ci_digit_or_decimal_shift", "mechanism": "misplaced_decimal_upper_bound_0.122_vs_1.22", "impact": "Low-Typo", "note": "Printed HR 1.13 (1.05-0.122), P=.001; inverted bounds, implied upper bound 1.22."},
    "PMC12170341": {"category": "ci_missing_decimal", "mechanism": "missing_decimal_point_079_vs_0.79", "impact": "Low-Typo", "note": "EMPACT-MI RR = 079 (0.63-0.98), P=0.03; event rate ratio 8.9/11.3 = 0.788."},
    "PMC11474723": {"category": "ci_missing_decimal", "mechanism": "missing_decimal_point_159_vs_1.59", "impact": "Low-Typo", "note": "Discussion prints 159 to 1.78; Results print 1.59 to 1.78."},
    "PMC12398432": {"category": "ci_missing_decimal", "mechanism": "missing_decimal_point_043_vs_0.43", "impact": "Low-Typo", "note": "Abstract prints 043-0.90; Results print 0.43-0.90."},
    "PMC13343796": {"category": "ci_missing_decimal", "mechanism": "missing_decimal_point_1194_vs_1.194", "impact": "Low-Typo", "note": "Results print 1194-2.217; Table 4 prints 1.194-2.217."},
    "PMC13912109": {"category": "ci_missing_decimal", "mechanism": "missing_decimal_point_0737_vs_0.737", "impact": "Low-Typo", "note": "Table 5 prints 0737 (0.116-4.681) and P=0746; CI center 0.737."},
    "PMC13099228": {"category": "table_pct_misprint", "mechanism": "percentage_misprint_with_exact_counts", "impact": "Low-Typo", "note": "ARISTOTLE N=18,201: Female 6,416 (32.3%) vs exact 35.3% (11,785+6,416=18,201)."},
    "PMC13013570": {"category": "table_n_allocation_mismatch", "mechanism": "group_header_n_off_by_one_across_arms", "impact": "Low-Moderate", "note": "AHF header n=185 but Male 136 + Female 50 = 186 (percentages use 186); NAHF header n=116 sums to 115."},
    "PMC13495618": {"category": "table_pct_misprint", "mechanism": "percentage_misprint_with_exact_counts", "impact": "Low-Typo", "note": "Sham n=12: Female 5 (31.8%) vs exact 41.7% (7+5=12)."},
    "PMC13120919": {"category": "statcheck_zp_incompatibility", "mechanism": "printed_delong_z_incompatible_with_p", "impact": "Moderate", "note": "DeLong Z=0.235 (p=0.814) and Z=0.4930 (p=0.622) both printed with P<0.0001; AUC CIs suggest Z is likely misreported/mislabeled rather than effect being null."},
}


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def main() -> None:
    raw_hits: List[Dict] = json.loads((RESULTS_DIR / "raw_candidates.json").read_text(encoding="utf-8"))
    raw_summary: Dict = json.loads((RESULTS_DIR / "raw_scan_summary.json").read_text(encoding="utf-8"))
    prior_art: Dict = json.loads((RESULTS_DIR / "prior_art_status.json").read_text(encoding="utf-8"))
    corpus_meta: List[Dict] = [json.loads(l) for l in (RAW_DIR / "corpus_metadata.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    year_counts = dict(sorted(Counter(r["pub_year"] for r in corpus_meta).items()))
    stratum_counts = dict(sorted(Counter(r["stratum"] for r in corpus_meta).items()))

    verified: List[Dict] = []
    conditional: List[Dict] = []
    excluded: List[Dict] = []
    dup_dropped = 0
    seen_keys = set()

    for h in raw_hits:
        pmcid = h["pmcid"]
        doi = h.get("doi") or ""
        pa = prior_art.get(doi, {})
        rec = dict(h)
        rec["crossref_status"] = pa.get("crossref", {}).get("status")
        rec["crossref_retracted"] = bool(pa.get("crossref", {}).get("is_retracted", False))
        rec["crossref_corrected"] = bool(pa.get("crossref", {}).get("is_corrected", False))
        rec["pubpeer_status"] = pa.get("pubpeer", {}).get("status")
        rec["pubpeer_comments"] = pa.get("pubpeer", {}).get("comment_count")

        if pmcid in EXCLUSIONS:
            rec["exclusion_reason"] = EXCLUSIONS[pmcid]
            excluded.append(rec)
            continue

        if pmcid in CONDITIONAL_GRIM:
            rec["sensitivity_note"] = CONDITIONAL_GRIM[pmcid]
            conditional.append(rec)
            continue

        dedup_key = (pmcid, h["check"], h["printed"])
        if dedup_key in seen_keys:
            dup_dropped += 1
            continue
        seen_keys.add(dedup_key)

        cls = CLASSIFICATION[pmcid]
        rec["error_category"] = cls["category"]
        rec["probable_mechanism"] = cls["mechanism"]
        rec["clinical_impact"] = cls["impact"]
        rec["referee_verified_note"] = cls["note"]
        verified.append(rec)

    n_corpus = raw_summary["parsed_ok"]
    u_ver = sorted({v["pmcid"] for v in verified})
    u_cond = sorted({c["pmcid"] for c in conditional})
    u_exc = sorted({e["pmcid"] for e in excluded})

    lo19, hi19 = wilson_ci(len(u_ver), n_corpus)
    lo21, hi21 = wilson_ci(len(u_ver) + len(u_cond), n_corpus)

    summary = {
        "corpus_parsed": n_corpus,
        "corpus_year_distribution": year_counts,
        "corpus_stratum_distribution": stratum_counts,
        "denominators": raw_summary["denominators"],
        "flow_reconciliation": {
            "raw_candidate_occurrences": len(raw_hits),
            "raw_unique_papers": raw_summary["unique_papers_with_candidates"],
            "duplicate_textual_occurrences_deduped": dup_dropped,
            "excluded_occurrences": len(excluded),
            "excluded_unique_papers": len(u_exc),
            "conditional_grim_occurrences": len(conditional),
            "conditional_grim_unique_papers": len(u_cond),
            "unconditional_verified_instances": len(verified),
            "unconditional_verified_unique_papers": len(u_ver),
        },
        "headline_unconditional": {
            "papers": len(u_ver),
            "instances": len(verified),
            "rate_pct": round(100.0 * len(u_ver) / n_corpus, 3),
            "wilson95_pct": [round(100.0 * lo19, 3), round(100.0 * hi19, 3)],
            "by_check_papers": {k: len({v["pmcid"] for v in verified if v["check"] == k}) for k in sorted({v["check"] for v in verified})},
            "by_check_instances": dict(Counter(v["check"] for v in verified)),
            "by_category_papers": dict(Counter(CLASSIFICATION[p]["category"] for p in u_ver)),
            "prior_art": {
                "crossref_retracted": sum(1 for p in u_ver if any(v["pmcid"] == p and v["crossref_retracted"] for v in verified)),
                "crossref_corrected": sum(1 for p in u_ver if any(v["pmcid"] == p and v["crossref_corrected"] for v in verified)),
                "pubpeer_api_ok": sum(1 for p in u_ver if any(v["pmcid"] == p and v["pubpeer_status"] == "ok" for v in verified)),
                "pubpeer_flagged": sum(1 for p in u_ver if any(v["pmcid"] == p and (v["pubpeer_comments"] or 0) > 0 for v in verified)),
            },
        },
        "sensitivity_with_conditional_grim": {
            "papers": len(u_ver) + len(u_cond),
            "instances": len(verified) + len(conditional),
            "rate_pct": round(100.0 * (len(u_ver) + len(u_cond)) / n_corpus, 3),
            "wilson95_pct": [round(100.0 * lo21, 3), round(100.0 * hi21, 3)],
        },
        "cross_lab_referee_consensus": {
            "opus_5_6_unconditional_agreement": "19/19 papers confirmed against raw JATS XML",
            "gpt_6_3_astra_unconditional_agreement": "19/19 papers confirmed against raw JATS XML",
            "revisions_applied": "Excluded PMC12246069, PMC13852640; moved PMC13810420 & PMC13872423 to conditional GRIM sensitivity appendix; fixed PubPeer batch API (31/31 HTTP 200); disclosed 2024-2026 year distribution; separated error mechanism from clinical impact.",
        },
    }

    (RESULTS_DIR / "verified_errors.json").write_text(json.dumps(verified, indent=2, ensure_ascii=False), encoding="utf-8")
    (RESULTS_DIR / "conditional_grim_sensitivity.json").write_text(json.dumps(conditional, indent=2, ensure_ascii=False), encoding="utf-8")
    (RESULTS_DIR / "excluded_artifacts.json").write_text(json.dumps(excluded, indent=2, ensure_ascii=False), encoding="utf-8")
    (RESULTS_DIR / "audit_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
