"""Cache the response for each record and distinguish missing evidence from a negative search."""

import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.parse import quote, urlencode

from harvest_and_scan import R, S, doi, ids, meta, ncbi, request, save, txt

I = S / "integrity"
I.mkdir(exist_ok=True)


def retrieve(key, fn):
    path = I / key
    if not path.exists():
        path.write_bytes(fn())
    return path.read_bytes()


def lookup(k):
    a = meta(ET.parse(S / (k + ".xml")).getroot())
    d = a["doi"]
    p = a["pmid"]
    out = dict(doi=d, pmid=p, checked_utc=datetime.now(timezone.utc).isoformat())
    pattern = r"retract|errat|correct|corrigend|expression.of.concern|withdraw|republish|update"
    for what, fun in [
        ("crossref", lambda: request("https://api.crossref.org/works/" + quote(d, safe="/"))),
        (
            "updates",
            lambda: request(
                "https://api.crossref.org/works?" + urlencode({"filter": "updates:" + d, "rows": 20})
            ),
        ),
        ("pubmed", lambda: ncbi("efetch", db="pubmed", id=p, retmode="xml")),
        ("summary", lambda: ncbi("esummary", db="pubmed", id=p, retmode="json")),
        (
            "pubpeer_api",
            lambda: request("https://pubpeer.com/api/search?" + urlencode({"q": d}), attempts=2),
        ),
        (
            "pubpeer_search",
            lambda: request("https://pubpeer.com/search?" + urlencode({"q": d}), attempts=2),
        ),
    ]:
        try:
            raw = retrieve(k + "." + what, fun)
            if what == "crossref":
                y = json.loads(raw)["message"]
                assert doi(y["DOI"]) == d
                out[what] = dict(
                    title=y["title"],
                    relations=y.get("relation", {}),
                    updates=y.get("update-to", []),
                    updated_by=y.get("updated-by", []),
                    subtype=y.get("subtype"),
                )
            elif what == "updates":
                y = json.loads(raw)["message"]
                out[what] = dict(
                    total=y["total-results"],
                    records=[(v["DOI"], v.get("title"), v.get("update-to")) for v in y["items"]],
                )
            elif what == "pubmed":
                x = ET.fromstring(raw)
                assert txt(x.find(".//MedlineCitation/PMID")) == p and d in [
                    doi(txt(t)) for t in x.findall('.//ArticleId[@IdType="doi"]')
                ]
                types = [txt(t) for t in x.findall(".//PublicationType")]
                links = [
                    (t.get("RefType"), txt(t.find("PMID"))) for t in x.findall(".//CommentsCorrections")
                ]
                out[what] = dict(
                    types=types,
                    links=links,
                    signals=[v for v in types + [t[0] for t in links] if re.search(pattern, v, re.I)],
                )
            elif what == "summary":
                y = json.loads(raw)["result"][p]
                assert y["uid"] == p
                out[what] = dict(
                    types=y["pubtype"],
                    references=y.get("references", []),
                    signals=[v for v in y["pubtype"] if re.search(pattern, v, re.I)],
                )
            elif what == "pubpeer_search":
                s = raw.decode()
                m = re.search(r'<script[^>]+data-page="app"[^>]*>(.*?)</script>', s, re.S)
                prop = json.loads(m[1])["props"] if m else {}
                out[what] = dict(
                    status="challenge"
                    if prop.get("challengeRequired")
                    else "complete"
                    if doi(prop.get("query", "")) == d
                    else "unresolved",
                    total=prop.get("total") if doi(prop.get("query", "")) == d else None,
                )
            else:
                out[what] = json.loads(raw)
        except Exception as e:
            out[what] = {"error": repr(e)}
    out["notice_checks_clear"] = (
        out["updates"].get("total") == 0
        and out["pubmed"].get("signals") == []
        and out["summary"].get("signals") == []
        and out["crossref"].get("updates") == []
        and not out["crossref"]["updated_by"]
        and not re.search(pattern, str(out["crossref"]["relations"]), re.I)
    )
    out["pubpeer_resolved"] = out["pubpeer_search"].get("status") == "complete"
    out["indexed_notice_counts"] = {}
    if out["notice_checks_clear"]:
        out["indexed_notice_counts"] = {
            "retractions": 0,
            "expressions_of_concern": 0,
            "errata_or_corrections": 0,
        }
    return out


if __name__ == "__main__":
    from review import source

    report = {}
    ids = sys.argv[1:] or [p.stem for p in sorted(S.glob("PMC*.xml"))]
    for k in ids:
        xml = S / (k + ".xml")
        if not xml.exists():
            xml.write_bytes(source(k))
        report[k] = lookup(k)
        report[k]["checked_utc"] = datetime.fromtimestamp(
            max(z.stat().st_mtime for z in I.glob(k + ".*")), timezone.utc
        ).isoformat()
        print(k, report[k], flush=True)
        save(R / "integrity_check.json", report)
