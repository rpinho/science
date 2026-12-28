#!/usr/bin/env python3
"""
Compile the final Arbiter-adjudicated results/verified_discrepancies.json.
Honors all Blind Arbiter conditions:
  - Removes min 1-tailed p for F and chi2 tests (uses exact upper-tail p)
  - Counts S06's repeated sentence once
  - Includes exact PMCID, DOI, verbatim XML quote, recalculated math, PubPeer=0, Crossref=False,
    and all 3 court model verdicts (Blue Opus, Red GPT-6.3 Astra, Blind Arbiter Sonnet).
"""
import json, re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
dossier = json.loads((BASE / "court" / "evidence_dossier.json").read_text())
summary = json.loads((BASE / "results" / "corpus_summary.json").read_text())
pre_excl = json.loads((BASE / "court" / "pretriage_exclusions.json").read_text())

def extract_json_block(md_path):
    txt = md_path.read_text()
    m = re.findall(r"```json\s*(\{.*?\})\s*```", txt, re.S)
    return json.loads(m[-1])

blue = extract_json_block(BASE / "court" / "blue_defense_opus.md")
red = extract_json_block(BASE / "court" / "red_verifier_astra.md")
arbiter = extract_json_block(BASE / "court" / "arbiter_verdict.md")

verified_cases = []
for entry in dossier:
    cid = entry["case_id"]
    arb = arbiter["cases"][cid]
    b = blue[cid]
    r = red[cid]

    # Clean items per arbiter conditions (deduplicate S06 repeated sentence, clean F/chi2 fields)
    clean_items = []
    seen_matches = set()
    for it in entry["items"]:
        key = (it.get("raw_match"), it.get("check"))
        if cid == "S06" and key in seen_matches:
            continue
        seen_matches.add(key)
        c_it = dict(it)
        if c_it.get("stat_type") in ("F", "chi2"):
            c_it.pop("recalc_p_1t_min", None)
            c_it["recalc_p_exact"] = c_it.pop("recalc_p_2t", None)
            c_it["tail_type"] = "upper_tail"
        elif c_it.get("check") == "GROSS_SIG_TO_NONSIG":
            c_it["recalc_p_exact_2t"] = c_it.pop("recalc_p_2t", None)
            c_it["tail_type"] = "two_tailed"
        clean_items.append(c_it)

    verified_cases.append({
        "case_id": cid,
        "pmcid": entry["pmcid"],
        "doi": entry["doi"],
        "journal": entry["journal"],
        "pub_year": entry["pub_year"],
        "title": entry["title"],
        "pubpeer_comments": entry["pubpeer_comments"],
        "crossref_correction_or_retraction": entry["crossref_has_update"],
        "unreported_status": (entry["pubpeer_comments"] == 0 and not entry["crossref_has_update"]),
        "arbiter_verdict": arb["verdict"],
        "arbiter_rationale": arb["rationale"],
        "blue_defense_verdict": b["verdict"],
        "red_verifier_verdict": r["verdict"],
        "discrepancies": clean_items,
    })

by_verdict = Counter(c["arbiter_verdict"] for c in verified_cases)
by_journal = Counter(c["journal"] for c in verified_cases)
by_year = Counter(c["pub_year"] for c in verified_cases)
unreported_n = sum(1 for c in verified_cases if c["unreported_status"])

out = {
    "study": "Top-Journal Statistical Forensics Census (2024-2026)",
    "corpus": {
        "total_papers_audited": summary["total_ok_xml"],
        "by_journal": summary["by_journal"],
        "by_year": summary["by_year"],
        "papers_with_nhst_stats": summary["papers_with_nhst"],
        "total_nhst_tests_recalculated": summary["total_nhst_tests"],
        "pretriage_syntax_exclusions": len(pre_excl),
    },
    "court_summary": {
        "overall_verdict": arbiter["overall_verdict"],
        "models": ["Blue: Claude Opus (claude -p)", "Red: GPT-6.3 Astra (codex exec)", "Blind Arbiter: Claude Sonnet (claude -p)"],
        "total_verified_discrepancy_papers": len(verified_cases),
        "by_verdict": dict(by_verdict),
        "by_journal": dict(by_journal),
        "by_year": dict(sorted(by_year.items())),
        "pubpeer_overlap_count": len(verified_cases) - unreported_n,
        "crossref_correction_retraction_count": 0,
        "unreported_count": unreported_n,
        "unreported_pct": round(100.0 * unreported_n / len(verified_cases), 1),
        "top_5_case_ids": arbiter["top_5_case_ids"],
    },
    "cases": verified_cases,
}

out_path = BASE / "results" / "verified_discrepancies.json"
out_path.write_text(json.dumps(out, indent=2))
print(f"Wrote {out_path}")
print("Summary:", json.dumps(out["court_summary"], indent=2))
