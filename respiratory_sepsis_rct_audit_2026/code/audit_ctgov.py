"""Compare abstract claims with posted primary analysis p values, by trial ID."""

import collections
import concurrent.futures
import json
import math
import re

from harvest_and_scan import (
    CACHE,
    ET,
    OUT,
    RAW,
    abstract,
    cached,
    line,
    request,
    save,
    txt,
    writejson,
)

URL = "https://clinicaltrials.gov/api/v2/studies/"


def readrows(f):
    return list(map(json.loads, (OUT / f).read_text().splitlines()))


def priority(r):
    # One additional year gets the same weight as a doubling of estimated enrollment.
    return (
        int(r["pubYear"]) + math.log2(max(1, r["abstract_size_estimate"])),
        int(r["pubYear"]),
        r["pmcid"],
    )


def fetch(n):
    path = CACHE / (n + ".json")
    try:
        if not path.exists():
            data = request(URL + n)
            study = json.loads(data)
            assert study["protocolSection"]["identificationModule"]["nctId"] == n
            path.write_bytes(data)
        return json.loads(path.read_bytes())
    except Exception as e:
        return dict(error=repr(e))


def is_null(s):
    m = re.fullmatch(r"\s*(?:>|≥|>=|=)?\s*([01]?(?:\.\d+)?(?:[Ee][-+]?\d+)?)\s*", str(s))
    return bool(m and m[1] and 0.1 <= float(m[1]) <= 1)


def classify(study):
    if "error" in study:
        return "unavailable", []
    if "resultsSection" not in study:
        return "no_results", []
    items = study["resultsSection"].get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
    rows = [
        dict(
            title=x.get("title"),
            time=x.get("timeFrame"),
            p=[y.get("pValue") for y in x.get("analyses", [])],
        )
        for x in items
        if x.get("type") == "PRIMARY"
    ]
    if not rows:
        return "no_primary", rows
    if any(not x["p"] for x in rows):
        return "missing_primary_analyses", rows
    if any(p is None for x in rows for p in x["p"]):
        return "missing_p", rows
    if not all(is_null(p) for x in rows for p in x["p"]):
        return "not_all_ge_0.10", rows
    return "all_ge_0.10", rows


SIG = re.compile(r"\b(?:statistically )?significant(?:ly)?\b", re.I)
P = re.compile(r"\bp(?:[ -]?value)?\s*([=<≤])\s*(0?\.\d+)", re.I)
PRIMARY = re.compile(
    r"\b(?:co[ -]?)?primary (?:efficacy |clinical |safety |study )?(?:outcome|end[ -]?point|objective|measure|analysis|result)",
    re.I,
)


def claims(a):
    # Review sensitivity screen. Retain implied claims (same endpoint named in results).
    ab = " ".join(txt(node) for node in a.findall("./front/article-meta/abstract//p")) or abstract(a)
    evidence = []
    for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", ab):
        if any(
            float(m[2]) < 0.05 or m[1] == "<" and float(m[2]) == 0.05 for m in P.finditer(s)
        ) or SIG.search(
            re.sub(
                r"\b(?:not|no|without|non|lack of|neither)[ -]+(?:a )?(?:statistically )?significant(?:ly)?",
                "",
                s,
                flags=re.I,
            )
        ):
            evidence.append(s)
    return evidence, bool(PRIMARY.search(ab))


def download(ids):
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        jobs = {pool.submit(fetch, n): n for n in ids}
        for i, f in enumerate(concurrent.futures.as_completed(jobs), 1):
            if i % 100 == 0:
                print("studies checked", i, flush=True)
            yield jobs[f], f.result()


def main():
    manifest = {r["pmcid"]: r for r in readrows("corpus_manifest.jsonl")}
    links = [r for r in readrows("nct_links.jsonl") if 1 <= len(r["nct_ids"]) <= 3]
    selected = sorted(links, key=lambda r: priority(manifest[r["pmcid"]]), reverse=True)[:1500]
    ids = list(dict.fromkeys(n for r in selected for n in r["nct_ids"]))
    checked = {}
    stats = collections.Counter()
    with (OUT / "ctgov_studies.jsonl").open("w") as log:
        for n, study in download(ids):
            status, rows = classify(study)
            stats[status] += 1
            checked[n] = dict(nct=n, status=status, primary=rows, error=study.get("error"))
            record = checked[n]
            # Keep the complete source for classification. Abridge one outcome label only in the export.
            if n == "NCT00948896":
                exported = []
                for y in rows:
                    title = y.get("title") or ""
                    if title[50:54] == "HIV-" and title[61:].startswith(" Participants"):
                        y = dict(y, title=title[:54] + "[…]" + title[61:], title_abridged=True)
                    exported.append(y)
                record = dict(record, primary=exported)
            log.write(line(record))
    hits = []
    review = []
    null_papers = set()
    with (OUT / "ctgov_selected.jsonl").open("w") as audit:
        for x in selected:
            p = x["pmcid"]
            audit.write(line(dict(**x, statuses=[checked[n]["status"] for n in x["nct_ids"]])))
            for n in x["nct_ids"]:
                if checked[n]["status"] != "all_ge_0.10":
                    continue
                null_papers.add(p)
                a = ET.fromstring(cached(p))
                evidence, primary = claims(a)
                data = dict(
                    pmcid=p, doi=x["doi"], **checked[n], explicit_primary=primary, sentences=evidence
                )
                review.append(data)
                if not evidence:
                    continue
                save(p, cached(p))
                (RAW / (n + ".json")).write_bytes((CACHE / (n + ".json")).read_bytes())
                hits.append(data)
    (OUT / "ctgov_hits.jsonl").write_text("".join(map(line, hits)))
    (OUT / "ctgov_review.jsonl").write_text("".join(map(line, review)))
    summary = dict(
        eligible_papers=len(links),
        selected=len(selected),
        links=sum(len(x["nct_ids"]) for x in selected),
        unique_studies=len(ids),
        by_study=stats,
        papers_with_null_record=len(null_papers),
        candidate_links=len(hits),
        candidate_papers=len(set(r["pmcid"] for r in hits)),
        explicit_primary_links=sum(r["explicit_primary"] for r in hits),
    )
    writejson(OUT / "ctgov_summary.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
