#!/usr/bin/env python3
"""Check Crossref (retraction/correction/citations) and PubPeer (POST v3 API) for finalist DOIs."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
RES_DIR = ROOT / "results"


def check_crossref(doi: str) -> dict:
    if not doi:
        return {"status": "no_doi"}
    url = f"https://api.crossref.org/works/{doi}"
    try:
        r = requests.get(
            url,
            headers={"User-Agent": "BrainAudit2026/1.0 (mailto:open-science-audit@example.org)"},
            timeout=30,
        )
        if r.status_code != 200:
            return {"status": f"http_{r.status_code}"}
        msg = r.json().get("message", {})
        updated_by = msg.get("updated-by", [])
        title = (msg.get("title") or [""])[0]
        is_retracted = "retracted" in title.lower()
        has_correction = False
        for u in updated_by:
            utype = (u.get("type") or "").lower()
            if "retract" in utype:
                is_retracted = True
            if "correct" in utype or "errat" in utype or "corrig" in utype:
                has_correction = True
        return {
            "status": "ok",
            "title": title,
            "container_title": (msg.get("container-title") or [""])[0],
            "published_year": (msg.get("published", {}).get("date-parts", [[None]])[0][0]),
            "is_retracted": is_retracted,
            "has_correction": has_correction,
            "updated_by": updated_by,
            "is_referenced_by_count": msg.get("is-referenced-by-count", 0),
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def check_pubpeer_batch(dois: list[str]) -> tuple[dict[str, dict], dict]:
    out = {d: {"status": "unchecked", "http_status": None, "found": False, "total_comments": 0} for d in dois}
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    raw_receipt = {"endpoint": "https://pubpeer.com/v3/publications?devkey=PubPeerChrome", "method": "POST", "timestamp_utc": ts, "queried_dois": dois}
    try:
        r = requests.post(
            "https://pubpeer.com/v3/publications?devkey=PubPeerChrome",
            json={"dois": dois},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30,
        )
        raw_receipt["http_status"] = r.status_code
        if r.status_code == 200:
            data = r.json()
            raw_receipt["response_json"] = data
            feedbacks = data.get("feedbacks")
            if isinstance(feedbacks, list):
                for d in dois:
                    out[d] = {"status": "ok", "http_status": 200, "timestamp_utc": ts, "found": False, "total_comments": 0}
                for fb in feedbacks:
                    fid = (fb.get("id") or "").strip()
                    if fid in out:
                        out[fid] = {
                            "status": "ok",
                            "http_status": 200,
                            "timestamp_utc": ts,
                            "found": True,
                            "total_comments": fb.get("total_comments", 0),
                            "url": fb.get("url"),
                            "raw_title": fb.get("title"),
                        }
            else:
                for d in dois:
                    out[d] = {"status": "malformed_body", "http_status": 200, "timestamp_utc": ts, "found": False, "total_comments": 0}
        else:
            raw_receipt["response_text"] = r.text[:500]
            for d in dois:
                out[d] = {"status": f"http_{r.status_code}", "http_status": r.status_code, "timestamp_utc": ts, "found": False, "total_comments": 0}
    except Exception as e:
        raw_receipt["error"] = str(e)
        for d in dois:
            out[d] = {"status": "error", "http_status": None, "timestamp_utc": ts, "error": str(e), "found": False, "total_comments": 0}
    return out, raw_receipt


def main():
    in_path = Path(sys.argv[1])
    items = json.loads(in_path.read_text())
    dois = sorted({x.get("doi") for x in items if x.get("doi")})
    pp_map, pp_receipt = check_pubpeer_batch(dois)
    (RES_DIR / "pubpeer_raw_receipt.json").write_text(json.dumps(pp_receipt, indent=2))
    out = {}
    for i, doi in enumerate(dois, 1):
        cr = check_crossref(doi)
        pp = pp_map.get(doi, {"status": "error", "http_status": None, "found": False, "total_comments": 0})
        out[doi] = {"crossref": cr, "pubpeer": pp}
        print(
            f"[{i}/{len(dois)}] {doi} | CR={cr.get('status')} retract={cr.get('is_retracted')} corr={cr.get('has_correction')} cites={cr.get('is_referenced_by_count')} | PP={pp.get('status')} http={pp.get('http_status')} found={pp.get('found')} comments={pp.get('total_comments')}",
            flush=True,
        )
        time.sleep(0.12)
    out_path = RES_DIR / "external_verification.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path} and {RES_DIR / 'pubpeer_raw_receipt.json'}", flush=True)


if __name__ == "__main__":
    main()
