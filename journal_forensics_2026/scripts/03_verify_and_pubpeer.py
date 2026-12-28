#!/usr/bin/env python3
"""
Step 3: Independent primary-XML verification + Track B (PubPeer v3 API + Crossref correction/retraction check).
Prepares the bulletproof candidate dossier for the 3-Model Adversarial Court.
"""
import json
import math
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
RAW_SCAN = BASE / "results" / "raw_scan_results.json"
RAW_DIR = BASE / "raw_sources"

def query_pubpeer_batch(dois):
    """Query PubPeer v3 API in batches of 50 DOIs. Returns dict doi_lower -> feedback dict."""
    out = {}
    clean = [d.strip().lower() for d in dois if d and d.strip()]
    for i in range(0, len(clean), 50):
        batch = clean[i : i + 50]
        req = urllib.request.Request(
            "https://pubpeer.com/v3/publications?devkey=PubMedChrome",
            data=json.dumps({"dois": batch}).encode(),
            headers={"Content-Type": "application/json", "User-Agent": "JournalForensicsAudit/1.0"},
            method="POST",
        )
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    data = json.load(r)
                for fb in data.get("feedbacks", []):
                    fid = (fb.get("id") or "").strip().lower()
                    if fid:
                        out[fid] = {
                            "total_comments": int(fb.get("total_comments") or 0),
                            "url": fb.get("url") or "",
                            "last_commented_at": fb.get("last_commented_at"),
                        }
                break
            except Exception as e:
                if attempt == 2:
                    print(f"WARN PubPeer batch error: {e}")
                else:
                    time.sleep(2)
        time.sleep(0.3)
    return out

def query_crossref_updates(doi):
    """Check Crossref for corrections, errata, or retractions."""
    if not doi:
        return {"has_update": False, "updates": []}
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "JournalForensicsAudit/1.0 (mailto:research@example.org)"})
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.load(r)
            msg = data.get("message", {})
            updates = []
            REAL_UPDATE_TYPES = ("retract", "correct", "errat", "corrigend", "concern", "withdraw")
            for ub in msg.get("updated-by", []) or []:
                utype = (ub.get("type") or "").lower()
                ulabel = (ub.get("label") or "").lower()
                if any(k in utype or k in ulabel for k in REAL_UPDATE_TYPES):
                    updates.append({
                        "type": ub.get("type"),
                        "label": ub.get("label"),
                        "doi": ub.get("DOI"),
                    })
            # Also check relation
            rel = msg.get("relation", {}) or {}
            for k in ("is-retracted-by", "is-corrected-by", "has-erratum"):
                if k in rel:
                    updates.append({"type": k, "label": k, "doi": str(rel[k])})
            return {"has_update": len(updates) > 0, "updates": updates}
        except Exception:
            time.sleep(1)
    return {"has_update": False, "updates": []}

def extract_raw_xml_snippet(pmcid, raw_match):
    """Find the verbatim raw XML paragraph containing the match to verify zero parsing artifacts."""
    xml_path = RAW_DIR / f"{pmcid}.xml"
    if not xml_path.exists():
        return None
    xml_text = xml_path.read_text(errors="ignore")
    # Search for a distinctive numeric token from raw_match
    nums = re.findall(r"\d+\.\d+", raw_match)
    if not nums:
        nums = re.findall(r"\d+", raw_match)
    if not nums:
        return None
    # Try longest decimal number first
    nums.sort(key=len, reverse=True)
    for tok in nums[:2]:
        idx = xml_text.find(tok)
        if idx != -1:
            # Find enclosing <p> or <td
            p_start = xml_text.rfind("<p", 0, idx)
            p_end = xml_text.find("</p>", idx)
            if p_start != -1 and p_end != -1 and (p_end - p_start) < 4000:
                snippet = xml_text[p_start : p_end + 4]
                if len(snippet) > 900:
                    s0 = max(p_start, idx - 350)
                    s1 = min(p_end + 4, idx + 350)
                    snippet = xml_text[s0:s1]
                return snippet
            return xml_text[max(0, idx - 250) : min(len(xml_text), idx + 250)]
    return None

def main():
    raw = json.loads(RAW_SCAN.read_text())
    ok_papers = [r for r in raw if r.get("status") == "OK"]
    print(f"Total records: {len(raw)} | OK full-text XML: {len(ok_papers)}")

    by_journal = Counter(r["journal"] for r in ok_papers)
    by_year = Counter(r["pub_year"] for r in ok_papers)
    total_tests = sum(r.get("n_stat_tests", 0) for r in ok_papers)
    papers_with_tests = sum(1 for r in ok_papers if r.get("n_stat_tests", 0) > 0)

    check_counts = Counter()
    papers_by_check = defaultdict(set)
    for r in ok_papers:
        for f in r.get("findings", []):
            check_counts[f["check"]] += 1
            papers_by_check[f["check"]].add(r["pmcid"])

    print("\n=== CORPUS SUMMARY ===")
    print("By journal:", dict(by_journal))
    print("By year:", dict(sorted(by_year.items())))
    print(f"Papers with >=1 NHST stat: {papers_with_tests} / {len(ok_papers)} ({100*papers_with_tests/max(1,len(ok_papers)):.1f}%)")
    print(f"Total NHST tests extracted: {total_tests}")
    print("\n=== RAW FINDINGS ===")
    for k, v in check_counts.most_common():
        print(f"  {k:28s}: {v:5d} findings across {len(papers_by_check[k]):4d} papers")

    # Collect high-priority candidates for primary-XML verification & PubPeer check
    candidates = []
    for r in ok_papers:
        high = []
        for f in r.get("findings", []):
            if f["check"] in ("GROSS_SIG_TO_NONSIG", "IMPOSSIBLE_STAT", "DUPLICATED_TABLE_COLUMN"):
                high.append(f)
            elif f["check"] == "IMPOSSIBLE_PERCENTAGE" and f.get("abs_diff_pp", 0) >= 5.0:
                high.append(f)
        if high:
            # Attach raw XML snippets for each finding
            enriched = []
            for f in high:
                f2 = dict(f)
                if "raw_match" in f2:
                    f2["raw_xml_snippet"] = extract_raw_xml_snippet(r["pmcid"], f2["raw_match"])
                enriched.append(f2)
            candidates.append({
                "pmcid": r["pmcid"],
                "doi": r["doi"],
                "journal": r["journal"],
                "pub_year": r["pub_year"],
                "pub_date": r["pub_date"],
                "title": r["title"],
                "cited_by": r["cited_by"],
                "n_stat_tests": r["n_stat_tests"],
                "findings": enriched,
            })

    print(f"\nHigh-priority candidate papers: {len(candidates)}")
    # Query PubPeer for ALL high-priority candidate DOIs
    dois = [c["doi"] for c in candidates if c["doi"]]
    print(f"Querying PubPeer v3 API for {len(dois)} DOIs...")
    pp_map = query_pubpeer_batch(dois)
    print(f"PubPeer hits: {len(pp_map)}")

    # Query Crossref for GROSS_SIG_TO_NONSIG and IMPOSSIBLE_STAT candidates
    for c in candidates:
        doi = (c["doi"] or "").lower()
        pp = pp_map.get(doi)
        c["pubpeer_comments"] = pp["total_comments"] if pp else 0
        c["pubpeer_url"] = pp["url"] if pp else ""
        if any(f["check"] in ("GROSS_SIG_TO_NONSIG", "IMPOSSIBLE_STAT") for f in c["findings"]):
            cr = query_crossref_updates(doi)
            c["crossref_has_update"] = cr["has_update"]
            c["crossref_updates"] = cr["updates"]
        else:
            c["crossref_has_update"] = False
            c["crossref_updates"] = []
        c["unreported"] = (c["pubpeer_comments"] == 0) and (not c["crossref_has_update"])

    summary = {
        "total_harvested": len(raw),
        "total_ok_xml": len(ok_papers),
        "by_journal": dict(by_journal),
        "by_year": dict(sorted(by_year.items())),
        "papers_with_nhst": papers_with_tests,
        "total_nhst_tests": total_tests,
        "raw_finding_counts": dict(check_counts),
        "raw_paper_counts": {k: len(v) for k, v in papers_by_check.items()},
        "candidate_papers_count": len(candidates),
        "pubpeer_hits_among_candidates": len(pp_map),
    }

    (BASE / "results" / "corpus_summary.json").write_text(json.dumps(summary, indent=2))
    (BASE / "results" / "candidates_for_court.json").write_text(json.dumps(candidates, indent=2))

    # Print all GROSS_SIG_TO_NONSIG and IMPOSSIBLE_STAT for immediate inspection
    sig_cands = [c for c in candidates if any(f["check"] == "GROSS_SIG_TO_NONSIG" for f in c["findings"])]
    print(f"\n=== GROSS_SIG_TO_NONSIG CANDIDATE PAPERS: {len(sig_cands)} ===")
    unrep = sum(1 for c in sig_cands if c["unreported"])
    print(f"  Unreported (0 PubPeer, 0 Crossref update): {unrep} / {len(sig_cands)}")
    for idx, c in enumerate(sig_cands[:35], 1):
        sf = [f for f in c["findings"] if f["check"] == "GROSS_SIG_TO_NONSIG"][0]
        print(
            f"  [{idx:2d}] {c['pmcid']} | {c['journal']:16s} ({c['pub_year']}) | "
            f"PP={c['pubpeer_comments']} CR={c['crossref_has_update']} | "
            f"{sf['raw_match']} -> recalc p_2t={sf['recalc_p_2t']} (1t_nonsig={sf['even_one_tailed_nonsig']})"
        )

if __name__ == "__main__":
    main()
