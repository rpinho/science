"""Fetch publisher update metadata, PubMed relationships and PubPeer discussions."""

import datetime
import json
import re
import time

from harvest_and_scan import OUT, RAW, doi, request, url, writejson

CROSS = "https://api.crossref.org/works"
MED = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
PEER = "https://pubpeer.com/v3/publications?devkey=PubPeerExtension"
DEST = RAW / "integrity"
DEST.mkdir(exist_ok=True)


def get(p, label, address, params=None, post=False):
    path = DEST / f"{p}_{label}.json"
    if path.exists():
        return json.loads(path.read_text())
    data = json.loads(request(address, params, post))
    writejson(path, data)
    return data


def check(x):
    p, d, u = x["pmcid"], x["doi"], x["pmid"]
    out = dict(pmcid=p, doi=d, pmid=u, alerts=[], errors={})
    flags = out["alerts"]
    try:
        w = get(p, "crossref", CROSS + "/" + url.quote(d, safe="/"))["message"]
        assert doi(w["DOI"]) == d
        out["type"] = w["type"]
        out["relation"] = w.get("relation", {})
        if (
            w.get("update-to")
            or w.get("updated-by")
            or re.search("correct|retract|erratum|concern", str(list(out["relation"])), re.I)
        ):
            flags.append("Crossref relation")
        if re.search(
            r"^(?:retracted|retraction|correction|erratum|corrigendum|expression of concern)",
            w["title"][0],
            re.I,
        ):
            flags.append("Crossref title")
    except Exception as exc:
        out["errors"]["crossref"] = repr(exc)
    try:
        q = get(p, "updates", CROSS, dict(filter="updates:" + d))["message"]
        out["updates"] = q["total-results"]
        if out["updates"]:
            flags.append("Crossref updates")
    except Exception as exc:
        out["errors"]["updates"] = repr(exc)
    try:
        if not (DEST / f"{p}_pubmed.json").exists():
            time.sleep(0.35)
        m = get(p, "pubmed", MED, dict(db="pubmed", id=u, retmode="json"))["result"][u]
        assert m["uid"] == u and any(doi(v["value"]) == d for v in m["articleids"] if v["idtype"] == "doi")
        out["pubtypes"] = m["pubtype"]
        out["pubmed_links"] = m.get("commentscorrections", [])
        if re.search(
            "retract|erratum|corrigendum|expression of concern|corrected|correction",
            str([m["title"], m["pubtype"], out["pubmed_links"]]),
            re.I,
        ):
            flags.append("PubMed update")
    except Exception as exc:
        out["errors"]["pubmed"] = repr(exc)
    try:
        r = get(p, "pubpeer", PEER, {"dois[]": [d]}, True)
        assert r["status"] == "good"
        out["pubpeer_records"] = len(r["feedbacks"])
        if r["feedbacks"]:
            flags.append("PubPeer review needed")
    except Exception as exc:
        out["errors"]["pubpeer"] = repr(exc)
    out["file_dates_utc"] = {
        z.stem.split("_", 1)[-1]: datetime.datetime.fromtimestamp(
            z.stat().st_mtime, datetime.timezone.utc
        ).isoformat()
        for z in DEST.glob(p + "_*.json")
    }
    return out


def main():
    ids = set()
    for f in ["scanner_hits.jsonl", "ctgov_hits.jsonl"]:
        if (OUT / f).exists():
            ids.update(json.loads(s)["pmcid"] for s in (OUT / f).read_text().splitlines())
    rows = [
        x
        for x in map(json.loads, (OUT / "corpus_manifest.jsonl").read_text().splitlines())
        if x["pmcid"] in ids
    ]
    assert len(rows) == len(ids)
    checks = []
    # PubMed ESummary may omit comments and corrections. Check the MEDLINE relations too.
    from xml.etree import ElementTree as ET

    rels = {}
    for j in range(0, len(rows), 100):
        pmids = [x["pmid"] for x in rows[j : j + 100]]
        path = DEST / f"pubmed_links_{j}.xml"
        time.sleep(0.35)
        payload = request(
            MED.replace("esummary", "efetch"), dict(db="pubmed", id=",".join(pmids), retmode="xml"), True
        )
        path.write_bytes(payload)
        for citation in ET.fromstring(payload).iter("MedlineCitation"):
            rels[citation.findtext("PMID")] = [
                dict(type=z.get("RefType"), pmid=z.findtext("PMID"))
                for z in citation.findall("./CommentsCorrectionsList/CommentsCorrections")
            ]

    for x in rows:
        r = check(x)
        if x["pmid"] not in rels:
            r["errors"]["pubmed_relations"] = "No MEDLINE citation"
        r["medline_relations"] = rels.get(x["pmid"], [])
        if any(
            re.search(r"(?i)erratum|retract|expressionofconcern|corrected|republished|updatein", z["type"])
            for z in r["medline_relations"]
        ):
            r["alerts"].append("MEDLINE update")
        checks.append(r)
        print(x["pmcid"], r["alerts"], r["errors"], flush=True)
        writejson(OUT / "integrity.json", checks)


if __name__ == "__main__":
    main()
