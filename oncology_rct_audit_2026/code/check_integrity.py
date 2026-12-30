#!/usr/bin/env python3
"""
Checks Crossref (update-to / retraction / erratum), PubMed (retraction/erratum links),
and PubPeer status for a list of DOIs/PMIDs.
"""

import json
import sys
import requests

HTTP_TIMEOUT = 30


def check_doi(doi, pmid=""):
    res = {
        "doi": doi,
        "pmid": pmid,
        "crossref_retracted": False,
        "crossref_updated_by": [],
        "pubmed_pub_types": [],
        "pubmed_comments_corrections": [],
        "pubpeer_comments": None,
    }
    if doi:
        try:
            r = requests.get(
                f"https://api.crossref.org/works/{doi}",
                timeout=HTTP_TIMEOUT,
                headers={"User-Agent": "OncologyRCTAudit/1.0 (mailto:open-science@example.org)"},
            )
            if r.status_code == 200:
                msg = r.json().get("message", {})
                upd = msg.get("update-to", [])
                for u in msg.get("relation", {}).get("is-retracted-by", []):
                    res["crossref_retracted"] = True
                    res["crossref_updated_by"].append(u)
                # Also check Crossref updated-by via reverse filter
                r2 = requests.get(
                    "https://api.crossref.org/works",
                    params={"filter": f"updates:{doi}", "rows": 5},
                    timeout=HTTP_TIMEOUT,
                    headers={"User-Agent": "OncologyRCTAudit/1.0"},
                )
                if r2.status_code == 200:
                    for item in r2.json().get("message", {}).get("items", []):
                        t = " ".join(item.get("title", []))
                        res["crossref_updated_by"].append({
                            "doi": item.get("DOI"),
                            "type": item.get("type"),
                            "title": t[:150],
                        })
                        if "retract" in t.lower():
                            res["crossref_retracted"] = True
        except Exception as e:
            res["crossref_err"] = str(e)

        try:
            r = requests.post(
                "https://pubpeer.com/v3/publications?devkey=PubPeerExtension",
                json={"dois": [doi]},
                timeout=HTTP_TIMEOUT,
                headers={"User-Agent": "OncologyRCTAudit/1.0"},
            )
            if r.status_code == 200:
                data = r.json()
                pubs = data.get("feedbacks", []) or data.get("publications", [])
                if pubs:
                    res["pubpeer_comments"] = pubs[0].get("total_comments", len(pubs))
                else:
                    res["pubpeer_comments"] = 0
        except Exception as e:
            res["pubpeer_err"] = str(e)

    if pmid:
        try:
            r = requests.get(
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                params={"db": "pubmed", "id": pmid, "retmode": "json"},
                timeout=HTTP_TIMEOUT,
            )
            if r.status_code == 200:
                doc = r.json().get("result", {}).get(str(pmid), {})
                res["pubmed_pub_types"] = doc.get("pubtype", [])
                for ref in doc.get("references", []):
                    rt = ref.get("reftype", "")
                    if any(k in rt.lower() for k in ("retract", "errat", "correct", "comment", "express")):
                        res["pubmed_comments_corrections"].append(ref)
        except Exception as e:
            res["pubmed_err"] = str(e)

    return res


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        parts = arg.split("|")
        doi = parts[0]
        pmid = parts[1] if len(parts) > 1 else ""
        print(json.dumps(check_doi(doi, pmid), indent=2))
