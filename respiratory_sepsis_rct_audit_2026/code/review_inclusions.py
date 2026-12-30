"""Apply the reviewed allocation evidence to the initial eligibility ledger.

These reports include explicitly randomized brief reports, trials that state allocation
only in the methods, and cases where a topic or design exclusion was incidental.
The DOI, source, date, identity, and text exclusions cannot be overridden.
"""

import collections
import json
from pathlib import Path


def apply():
    from harvest_and_scan import (
        BAN,
        ET,
        OUT,
        PRIOR,
        abstract,
        cached,
        detect,
        doi,
        line,
        ncts,
        pmc,
        save,
        size,
        titleof,
        txt,
        writejson,
        xmlid,
    )
    from scope import REVIEWED

    inc = json.loads(Path(__file__).with_name("reviewed_inclusions.json").read_text())
    summary = json.loads((OUT / "scan_summary.json").read_text())
    manifest = OUT / "corpus_manifest.jsonl"
    original = list(map(json.loads, manifest.read_text().splitlines()))
    seen = {v["pmcid"] for v in original}
    dois = {v["doi"] for v in original}
    ledger = OUT / "screening.jsonl"
    log = list(map(json.loads, ledger.read_text().splitlines()))
    tests = collections.Counter(summary["tests"])
    hits = collections.Counter(summary["hits"])
    audited = []
    with (
        manifest.open("a") as out,
        (OUT / "scanner_hits.jsonl").open("a") as screen,
        (OUT / "nct_links.jsonl").open("a") as links,
    ):
        for entry in log:
            p = entry["pmcid"]
            if p not in inc or p in seen or summary["scanned"] >= summary["target"]:
                continue
            z = inc[p]
            x = z["record"]
            d = doi(x["doi"])
            data = cached(p)
            a = ET.fromstring(data)
            assert p not in REVIEWED and entry["status"] == z["decision"]
            assert entry["status"] in {
                "no_direct_allocation",
                "no_allocation",
                "scope_or_design",
                "study_design",
                "nontrial_or_protocol",
                "article_type_or_missing",
                "topic",
            }
            assert (
                a.get("article-type") in ["research-article", "brief-report"]
                and abstract(a)
                and a.find("body") is not None
            )
            assert int(x["pubYear"]) in range(2018, 2027)
            assert pmc(a) == p == x["pmcid"] and xmlid(a, "pmid") == x["pmid"] and doi(xmlid(a, "doi")) == d
            assert d and d not in PRIOR and d not in dois
            assert all(
                not BAN.search(s)
                for s in [x["title"], titleof(a), abstract(a), " ".join(a.itertext()), txt(a)]
            )
            assert z["allocation"] and z["allocation"] in abstract(a) + " " + txt(a.find("body"))
            ids = ncts(a)
            out.write(line(dict(**x, nct_ids=ids, abstract_size_estimate=size(abstract(a)), reviewed=True)))
            links.write(line(dict(pmcid=p, doi=d, nct_ids=ids)))
            if ids:
                summary["with_nct"] += 1
                summary["nct_links"] += len(ids)
                if len(ids) <= 3:
                    summary["with_1_to_3"] += 1
            findings = list(detect(a, tests))
            for h in findings:
                hits[h["detector"]] += 1
                screen.write(line(dict(pmcid=p, doi=d, **h)))
            if findings:
                summary["papers_flagged"] += 1
            if findings or ids:
                save(p, data)
            summary["scanned"] += 1
            summary["excluded"][entry["status"]] -= 1
            entry.update(initial_status=entry["status"], status="scanned")
            audited.append(p)
            seen.add(p)
            dois.add(d)
    summary.update(tests=tests, hits=hits, reviewed_inclusions=sum("initial_status" in r for r in log))
    assert summary["scanned"] == len(seen) == len(dois)
    assert summary["screened"] == summary["scanned"] + sum(summary["excluded"].values())
    assert summary["search"]["queued"] == len(log) == summary["screened"] + summary["unretrieved"]
    ledger.write_text("".join(map(line, log)))
    writejson(OUT / "scan_summary.json", summary)
    print("Reviewed inclusions", len(audited), "total", summary["scanned"])


if __name__ == "__main__":
    apply()
