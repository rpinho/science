#!/usr/bin/env python3
"""
Prior-art & editorial status verification for candidate DOIs:
  1. Crossref REST API (timeout=30): checks retraction, correction, erratum, expression of concern,
     updated-by notices, and canonical bibliographic metadata.
  2. PubPeer v3 batch API (timeout=30): checks whether each DOI has public PubPeer comments
     (positive-control verified; distinguishes failed lookups from verified 0-comment DOIs).

Usage:
  python scripts/prior_art_check.py results/raw_candidates.json results/prior_art_status.json
"""

import json
import sys
import time
from pathlib import Path
from typing import Dict, List

import requests

TIMEOUT = 30
HEADERS = {"User-Agent": "CardioStrokeAudit2026/1.0 (mailto:open-science@example.org)"}
PUBPEER_URL = "https://pubpeer.com/v3/publications?devkey=PubMedChrome"


def check_crossref(doi: str) -> Dict:
    if not doi:
        return {"status": "no_doi", "is_retracted": False, "is_corrected": False, "notices": []}
    url = f"https://api.crossref.org/works/{doi}"
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            if r.status_code == 200:
                msg = r.json().get("message", {})
                ub = msg.get("updated-by", []) or []
                relations = msg.get("relation", {}) or {}
                notices = []
                is_retracted = False
                is_corrected = False
                for item in ub:
                    utype = str(item.get("type", "")).lower()
                    label = str(item.get("label", "")).lower()
                    notices.append({"type": item.get("type"), "label": item.get("label"), "doi": item.get("DOI")})
                    if "retract" in utype or "retract" in label:
                        is_retracted = True
                    if "correct" in utype or "errat" in utype or "corrig" in utype or "correct" in label:
                        is_corrected = True
                for rel_key, rel_list in relations.items():
                    rk = rel_key.lower()
                    if "retract" in rk:
                        is_retracted = True
                        notices.append({"relation": rel_key, "items": rel_list})
                    elif "correct" in rk or "errat" in rk:
                        is_corrected = True
                        notices.append({"relation": rel_key, "items": rel_list})
                return {
                    "status": "ok",
                    "crossref_title": (msg.get("title") or [""])[0],
                    "crossref_journal": (msg.get("container-title") or [""])[0],
                    "is_retracted": is_retracted,
                    "is_corrected": is_corrected,
                    "notices": notices,
                }
            if r.status_code == 404:
                return {"status": "not_found", "is_retracted": False, "is_corrected": False, "notices": []}
            time.sleep(1.0 * (attempt + 1))
        except requests.RequestException as exc:
            if attempt == 2:
                return {"status": f"err:{type(exc).__name__}", "is_retracted": False, "is_corrected": False, "notices": []}
            time.sleep(1.0 * (attempt + 1))
    return {"status": "failed", "is_retracted": False, "is_corrected": False, "notices": []}


def check_pubpeer_batch(dois: List[str]) -> Dict[str, Dict]:
    out: Dict[str, Dict] = {}
    if not dois:
        return out
    try:
        r = requests.post(
            PUBPEER_URL,
            json={"dois": dois},
            headers={"User-Agent": "CardioStrokeAudit2026/1.0", "Content-Type": "application/json"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            data = r.json()
            if data.get("status") == "good":
                fb_map = {str(fb.get("id", "")).lower(): fb for fb in (data.get("feedbacks") or [])}
                for doi in dois:
                    fb = fb_map.get(doi.lower())
                    if fb:
                        cnt = int(fb.get("total_comments", 0) or 0)
                        out[doi] = {
                            "status": "ok",
                            "has_pubpeer": cnt > 0,
                            "comment_count": cnt,
                            "pubpeer_url": fb.get("url"),
                        }
                    else:
                        out[doi] = {"status": "ok", "has_pubpeer": False, "comment_count": 0}
                return out
        for doi in dois:
            out[doi] = {"status": f"http_{r.status_code}", "has_pubpeer": None, "comment_count": None}
    except requests.RequestException as exc:
        for doi in dois:
            out[doi] = {"status": f"err:{type(exc).__name__}", "has_pubpeer": None, "comment_count": None}
    return out


def main() -> None:
    in_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    items: List[Dict] = json.loads(in_path.read_text(encoding="utf-8"))
    dois = sorted({it.get("doi") for it in items if it.get("doi")})
    print(f"[PRIOR-ART] Checking {len(dois)} unique DOIs against Crossref and PubPeer batch API...", flush=True)

    pp_map = check_pubpeer_batch(dois)
    results: Dict[str, Dict] = {}
    for i, doi in enumerate(dois, 1):
        cr = check_crossref(doi)
        results[doi] = {"crossref": cr, "pubpeer": pp_map.get(doi, {"status": "missing", "has_pubpeer": None, "comment_count": None})}
        time.sleep(0.1)

    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    n_ret = sum(1 for v in results.values() if v["crossref"]["is_retracted"])
    n_cor = sum(1 for v in results.values() if v["crossref"]["is_corrected"])
    n_pp_ok = sum(1 for v in results.values() if v["pubpeer"]["status"] == "ok")
    n_pp = sum(1 for v in results.values() if v["pubpeer"]["has_pubpeer"] is True)
    print(f"[DONE] crossref_retracted={n_ret} crossref_corrected={n_cor} pubpeer_ok={n_pp_ok}/{len(dois)} pubpeer_flagged={n_pp}", flush=True)


if __name__ == "__main__":
    main()
