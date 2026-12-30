#!/usr/bin/env python3
"""
Check candidate DOIs against Crossref (retractions/corrections/errata),
PubMed E-utilities (retraction/erratum publication types & comments),
and PubPeer (existing comments).
"""
import json
import sys
import requests


def check_doi(doi, pmid=None):
    res = {"doi": doi, "pmid": pmid, "crossref_status": "unknown", "retracted_or_corrected": False, "flags": [], "pubpeer_comments": None}
    if doi:
        try:
            r = requests.get(f"https://api.crossref.org/works/{doi}", timeout=30, headers={"User-Agent": "OpenScienceAudit/1.0"})
            if r.status_code == 200:
                msg = r.json().get("message", {})
                res["crossref_status"] = "ok"
                for u in msg.get("update-by") or []:
                    lbl = (u.get("label") or u.get("type") or "").lower()
                    res["flags"].append(f"crossref_update_by:{lbl}")
                    if any(k in lbl for k in ("retract", "withdraw", "correct", "errat", "corrigend")):
                        res["retracted_or_corrected"] = True
                rel = msg.get("relation") or {}
                for k in rel:
                    if any(x in k.lower() for x in ("retract", "correct", "errat", "update")):
                        res["flags"].append(f"crossref_rel:{k}")
                        res["retracted_or_corrected"] = True
        except Exception as e:
            res["flags"].append(f"crossref_err:{type(e).__name__}")

        # PubPeer check via Europe PMC / PubPeer search endpoint
        try:
            r = requests.get(f"https://pubpeer.com/search?q={doi}", timeout=30, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200:
                txt = r.text
                if doi.lower() in txt.lower() and ("comment" in txt.lower() or "publications/" in txt.lower()):
                    res["pubpeer_comments"] = "possible_hit_check_manually"
                else:
                    res["pubpeer_comments"] = 0
        except Exception as e:
            res["pubpeer_comments"] = f"err:{type(e).__name__}"

    if pmid:
        try:
            r = requests.get(
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                params={"db": "pubmed", "id": str(pmid), "retmode": "json"},
                timeout=30,
            )
            if r.status_code == 200:
                doc = r.json().get("result", {}).get(str(pmid), {})
                ptypes = [p.lower() for p in (doc.get("pubtype") or [])]
                for p in ptypes:
                    if any(k in p for k in ("retract", "errat", "correct", "withdraw")):
                        res["flags"].append(f"pubmed_pubtype:{p}")
                        res["retracted_or_corrected"] = True
                for ref in (doc.get("references") or []):
                    rt = (ref.get("reftype") or "").lower()
                    if any(k in rt for k in ("retraction in", "erratum in", "corrected and republished")):
                        res["flags"].append(f"pubmed_ref:{rt}")
                        res["retracted_or_corrected"] = True
        except Exception as e:
            res["flags"].append(f"pubmed_err:{type(e).__name__}")

    return res


if __name__ == "__main__":
    dois = sys.argv[1:]
    for d in dois:
        print(json.dumps(check_doi(d), indent=2))
