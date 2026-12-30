#!/usr/bin/env python3
"""
Verify flagged candidate DOIs against Crossref (retractions, errata, corrections)
and PubPeer (existing comments) with strict 30s per-request timeouts.
"""
import json
import sys
import time
from pathlib import Path
from urllib.parse import quote
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"


def check_crossref(session, doi):
    url = f"https://api.crossref.org/works/{quote(doi, safe='')}"
    try:
        r = session.get(url, timeout=30)
        if r.status_code != 200:
            return {"status": f"http_{r.status_code}", "retracted": False, "corrected": False, "updates": []}
        msg = r.json().get("message", {})
        updates = []
        retracted = False
        corrected = False
        for u in msg.get("updated-by", []) or []:
            utype = (u.get("type") or "").lower()
            ulabel = (u.get("label") or "").lower()
            updates.append({"type": utype, "label": ulabel, "doi": u.get("DOI")})
            if "retract" in utype or "retract" in ulabel:
                retracted = True
            if any(k in utype or k in ulabel for k in ("correct", "errat", "corrigend")):
                corrected = True
        for u in msg.get("update-to", []) or []:
            utype = (u.get("type") or "").lower()
            if "retract" in utype:
                retracted = True
        return {
            "status": "ok",
            "retracted": retracted,
            "corrected": corrected,
            "updates": updates,
            "publisher": msg.get("publisher", ""),
            "container_title": (msg.get("container-title") or [""])[0],
            "is_referenced_by_count": msg.get("is-referenced-by-count", 0),
        }
    except Exception as e:
        return {"status": f"err:{e}", "retracted": False, "corrected": False, "updates": []}


def check_pubpeer(session, doi):
    # PubPeer public search HTML/JSON check
    url = f"https://pubpeer.com/search?q={quote(doi)}"
    try:
        r = session.get(url, timeout=30)
        if r.status_code != 200:
            return {"status": f"http_{r.status_code}", "has_pubpeer": False}
        txt = r.text
        # If the DOI appears inside a publication link or comment count
        has_hit = ("/publications/" in txt) and (doi.lower() in txt.lower() or "comment" in txt.lower())
        # Distinguish "No results" page
        if "no publications found" in txt.lower() or "0 results" in txt.lower():
            has_hit = False
        return {"status": "ok", "has_pubpeer": has_hit}
    except Exception as e:
        return {"status": f"err:{e}", "has_pubpeer": False}


def main():
    in_path = Path(sys.argv[1]) if len(sys.argv) > 1 else RESULTS_DIR / "shortlist_candidates.json"
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else RESULTS_DIR / "external_checks.json"

    items = json.loads(in_path.read_text())
    dois = sorted({it["doi"] for it in items if it.get("doi")})
    print(f"[EXT] Checking {len(dois)} unique DOIs on Crossref + PubPeer...", flush=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "OpenScienceMetabolicAudit/1.0 (mailto:rpinho@users.noreply.github.com)"})

    results = {}
    for i, doi in enumerate(dois, 1):
        cr = check_crossref(session, doi)
        pp = check_pubpeer(session, doi)
        results[doi] = {"crossref": cr, "pubpeer": pp}
        time.sleep(0.2)
        if i % 10 == 0 or i == len(dois):
            print(f"[EXT] {i}/{len(dois)} checked", flush=True)

    out_path.write_text(json.dumps(results, indent=2))
    print(f"[EXT DONE] Wrote {out_path}", flush=True)


if __name__ == "__main__":
    main()
