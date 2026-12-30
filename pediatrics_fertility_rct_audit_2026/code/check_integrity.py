"""Check Crossref in both directions, PubMed notices, and PubPeer responses."""

from harvest_and_scan import S, R, read, write, request, json, re, ET, sys
from datetime import datetime, timezone
from urllib.parse import quote

D = S / "integrity"
D.mkdir(exist_ok=True)


def check(papers):
    out = {}
    for a in papers:
        p = a["pmcid"]
        doi = a["doi"]
        path = D / (p + ".json")
        if path.exists() and "--refresh" not in sys.argv:
            out[p] = json.loads(path.read_text())
            continue
        m = request("https://api.crossref.org/works/" + quote(doi, safe="/")).json()[
            "message"
        ]
        assert m["DOI"].lower() == doi
        inv = request(
            "https://api.crossref.org/works",
            params={"filter": "updates:" + doi, "rows": 20},
        ).json()["message"]
        flags = {
            k: m[k]
            for k in ["updated-by", "update-to", "update-policy-relation"]
            if m.get(k)
        }
        if inv["total-results"]:
            flags["inverse"] = [
                (x.get("DOI"), x.get("title"), x.get("update-to")) for x in inv["items"]
            ]
        for k, v in m.get("relation", {}).items():
            if re.search("correct|retract|errat|update|concern", k, re.I):
                flags[k] = v
        out[p] = dict(
            doi=doi,
            pmid=a["pmid"],
            crossref_updates=flags,
            relations=m.get("relation"),
            checked=datetime.now(timezone.utc).isoformat(),
        )
        write(path, out[p])
        print(p, flags, flush=True)
    pm = request(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
        True,
        data=dict(db="pubmed", retmode="xml", id=",".join(a["pmid"] for a in papers)),
    ).content
    pubpeer = request(
        "https://pubpeer.com/v3/publications?devkey=PubPeerChrome",
        True,
        json={"dois": [a["doi"] for a in papers]},
        headers={"User-Agent": "Mozilla/5.0"},
    ).json()
    assert pubpeer["status"] == "good" and isinstance(pubpeer["feedbacks"], list)
    write(D / "pubpeer.json", dict(dois=[a["doi"] for a in papers], response=pubpeer))
    root = ET.fromstring(pm)
    (D / "pubmed.xml").write_bytes(pm)
    for p, x in out.items():
        article = root.xpath("PubmedArticle[MedlineCitation/PMID=$id]", id=x["pmid"])[0]
        types = article.xpath(".//PublicationType/text()")
        refs = [
            (e.get("RefType"), e.findtext("PMID"), e.findtext("RefSource"))
            for e in article.xpath(".//CommentsCorrections")
        ]
        pattern = "correct|errat|retract|update|concern|republish|corrig"
        issues = [v for v in types if re.search(pattern, v, re.I)] + [
            r for r in refs if re.search(pattern, r[0], re.I)
        ]
        feedback = [f for f in pubpeer["feedbacks"] if f["id"].lower() == x["doi"]]
        x.update(
            pubmed_types=types,
            pubmed_links=refs,
            pubmed_notices=issues,
            pubpeer=feedback,
            clear=not bool(issues or x["crossref_updates"]),
        )
        print(p, issues, "PubPeer", len(feedback))
    write(R / "integrity.json", out)


if __name__ == "__main__":
    wanted = set(
        [p for p in sys.argv[1:] if p != "--refresh"]
        or json.loads((R / "review_selection.json").read_text())
    )
    records = [a for a in read(R / "corpus_manifest.jsonl") if a["pmcid"] in wanted]
    assert len(records) == len(wanted)
    check(records)
