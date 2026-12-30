#!/usr/bin/env python3
"""
Build the high-confidence candidate shortlist from raw_candidates.jsonl + expanded_ci_candidates.jsonl,
deduplicate, attach verbatim XML excerpts, and run Crossref + PubPeer verification.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan_audit import BASE_DIR, XML_DIR, RESULTS_DIR, clean_text
from verify_external import check_crossref, check_pubpeer
import requests, time

raw = [json.loads(l) for l in (RESULTS_DIR / "raw_candidates.jsonl").read_text().splitlines() if l.strip()]
exp = [json.loads(l) for l in (RESULTS_DIR / "expanded_ci_candidates.jsonl").read_text().splitlines() if l.strip()]

candidates = []
seen = set()

def add_cand(h):
    # Exclude known false-positive patterns we already identified
    if h["pmcid"] == "PMC13915932" and h["check"] == "statcheck_decision_error":
        return  # BMI Z-score, not z-test
    if h["pmcid"] == "PMC11858396" and h["check"] == "table_sum_impossibility":
        return  # pct (n) swapped display format
    if h["pmcid"] == "PMC11665081":
        return  # row percentages
    if h["pmcid"] == "PMC13341371":
        return  # PAID score is multiplied by 1.25

    key = (h["pmcid"], h["check"], h.get("matched_text") or h.get("context", "")[:80])
    if key in seen:
        return
    seen.add(key)
    candidates.append(h)

for h in raw:
    c, s = h["check"], h["subtype"]
    if c == "statcheck_decision_error":
        add_cand(h)
    elif c == "impossible_ci" and s != "table_negative_ratio_ci":
        add_cand(h)
    elif c == "table_sum_impossibility" and s == "sex_sum_exceeds_N":
        add_cand(h)
    elif c == "grim_impossible_mean" and h["pmcid"] in ("PMC11140277", "PMC11342549", "PMC12220626"):
        add_cand(h)

for h in exp:
    add_cand(h)

# Deduplicate PMC12673463 sex_sum hits to 2 representative table hits (Table 1 and Table 2)
deduped = []
seen_dom = set()
for h in candidates:
    if h["pmcid"] == "PMC12673463":
        tbl = h["section"].split(":")[0]
        if tbl in seen_dom:
            continue
        seen_dom.add(tbl)
    deduped.append(h)

# Sort by cited_by_count desc, then pub_year desc
deduped.sort(key=lambda x: (-x.get("cited_by_count", 0), -x.get("pub_year", 0), x["pmcid"]))

print(f"[SHORTLIST] {len(deduped)} candidates across {len({h['doi'] for h in deduped})} unique DOIs", flush=True)

# Run Crossref + PubPeer checks
session = requests.Session()
session.headers.update({"User-Agent": "OpenScienceMetabolicAudit/1.0 (mailto:rpinho@users.noreply.github.com)"})
dois = sorted({h["doi"] for h in deduped})
ext = {}
for i, doi in enumerate(dois, 1):
    cr = check_crossref(session, doi)
    pp = check_pubpeer(session, doi)
    ext[doi] = {"crossref": cr, "pubpeer": pp}
    time.sleep(0.15)

for h in deduped:
    e = ext[h["doi"]]
    h["crossref_retracted"] = e["crossref"]["retracted"]
    h["crossref_corrected"] = e["crossref"]["corrected"]
    h["crossref_updates"] = e["crossref"]["updates"]
    h["pubpeer_flagged"] = e["pubpeer"]["has_pubpeer"]

(RESULTS_DIR / "shortlist_candidates.json").write_text(json.dumps(deduped, indent=2))
(RESULTS_DIR / "external_checks.json").write_text(json.dumps(ext, indent=2))

for idx, h in enumerate(deduped, 1):
    flags = []
    if h["crossref_retracted"]: flags.append("RETRACTED")
    if h["crossref_corrected"]: flags.append("CORRECTED")
    if h["pubpeer_flagged"]: flags.append("PUBPEER")
    fstr = ",".join(flags) if flags else "CLEAN_UNREPORTED"
    print(f"{idx:2d}. [{h['pmcid']} | {h['doi']} | {h['pub_year']} | {h['journal']} | cit={h['cited_by_count']} | {fstr}]")
    print(f"    {h['check']}:{h['subtype']} | {h['context'][:180]}")
