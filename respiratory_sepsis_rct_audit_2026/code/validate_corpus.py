"""Replay the paper-level checks and detectors against the full local cache."""

import collections
import json
from pathlib import Path

from audit_ctgov import classify, priority, readrows
from harvest_and_scan import (
    BAN,
    CACHE,
    ET,
    LIST,
    OUT,
    PRIOR,
    RAW,
    abstract,
    cached,
    detect,
    doi,
    eligibility,
    ncts,
    pmc,
    titleof,
    txt,
    writejson,
    xmlid,
)


def main():
    summary = json.loads((OUT / "scan_summary.json").read_text())
    papers = readrows("corpus_manifest.jsonl")
    ledger = readrows("screening.jsonl")
    selected = readrows("ctgov_selected.jsonl")
    assert len(ledger) == summary["search"]["queued"] == len(set(x["pmcid"] for x in ledger))
    assert set(x["pmcid"] for x in ledger if x["status"] == "scanned") == {x["pmcid"] for x in papers}
    assert (
        collections.Counter(x["status"] for x in ledger if x["status"] not in ["scanned", "unretrieved"])
        == summary["excluded"]
    )
    assert (
        len(papers)
        == len(set(x["doi"] for x in papers))
        == len(set(x["pmid"] for x in papers))
        == summary["scanned"]
    )
    assert len(set(x["pmcid"] for x in papers)) == len(papers)
    assert {doi(s) for s in LIST.read_text().splitlines() if s.strip()} == PRIOR
    assert not PRIOR.intersection(x["doi"] for x in papers)
    restored = json.loads(Path(__file__).with_name("reviewed_inclusions.json").read_text())
    allhits = []
    tests = collections.Counter()
    replayed = 0
    links = []
    sources = 0
    for x in papers:
        p = x["pmcid"]
        data = cached(p)
        a = ET.fromstring(data)
        assert xmlid(a, "pmid") == x["pmid"] and pmc(a) == p and doi(xmlid(a, "doi")) == x["doi"]
        assert 2018 <= int(x["pubYear"]) <= 2026
        assert all(
            not BAN.search(s) for s in [x["title"], titleof(a), abstract(a), " ".join(a.itertext()), txt(a)]
        )
        reason = eligibility(x, a, " ".join(a.itertext()))
        if x.get("reviewed"):
            assert reason == restored[p]["decision"]
            assert restored[p]["allocation"] in abstract(a) + " " + txt(a.find("body"))
            replayed += 1
        else:
            assert reason is None, (p, reason)
        ids = ncts(a)
        assert x["nct_ids"] == ids
        links.append(dict(pmcid=p, doi=x["doi"], nct_ids=ids))
        found = list(detect(a, tests))
        if ids or found:
            assert data == (RAW / (p + ".xml")).read_bytes()
            sources += 1
        allhits.extend(dict(pmcid=p, doi=x["doi"], **h) for h in found)
    assert tests == summary["tests"]
    assert json.loads(json.dumps(allhits)) == readrows("scanner_hits.jsonl")
    assert links == readrows("nct_links.jsonl")
    assert [r["pmcid"] for r in selected] == [
        r["pmcid"]
        for r in sorted([r for r in papers if 1 <= len(r["nct_ids"]) <= 3], key=priority, reverse=True)[
            :1500
        ]
    ]
    assert replayed == summary["reviewed_inclusions"]
    registry = readrows("ctgov_studies.jsonl")
    ct = json.loads((OUT / "ctgov_summary.json").read_text())
    assert {r["nct"] for r in registry} == {n for x in selected for n in x["nct_ids"]}
    assert collections.Counter(r["status"] for r in registry) == ct["by_study"]
    verified = 0
    for row in registry:
        if row["status"] == "unavailable":
            assert row["error"]
            continue
        payload = json.loads((CACHE / (row["nct"] + ".json")).read_bytes())
        assert payload["protocolSection"]["identificationModule"]["nctId"] == row["nct"]
        category, primary = classify(payload)
        assert category == row["status"]
        assert [r["p"] for r in primary] == [r["p"] for r in row["primary"]]
        verified += 1
    report = dict(
        registry_records_verified=verified,
        papers=len(papers),
        replayed_hits=len(allhits),
        raw_xml_verified=sources,
        reviewed_inclusions=replayed,
        prior_overlap=0,
        excluded_text_matches=0,
        by_year=collections.Counter(x["pubYear"] for x in papers),
        indexed_as_rct=sum("randomized controlled trial" in x["pubType"].lower() for x in papers),
    )
    writejson(OUT / "validation.json", report)
    print(report)


if __name__ == "__main__":
    main()
