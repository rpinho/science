"""Registry linkage and screening. Numerical matches are leads only."""

import collections
import concurrent.futures
import json
import re
import sys

from harvest_and_scan import R, S, emit, lines, read, request, save

C = S / "registry"
C.mkdir(exist_ok=True)


def get(n):
    p = C / (n + ".json")
    if p.exists():
        return
    try:
        raw = request("https://clinicaltrials.gov/api/v2/studies/" + n)
        assert json.loads(raw)["protocolSection"]["identificationModule"]["nctId"] == n
        p.write_bytes(raw)
    except Exception as e:
        return str(e)


def download(ns):
    errors = {}
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        for i, (n, error) in enumerate(zip(ns, ex.map(get, ns))):
            if error:
                errors[n] = error
            if i % 100 == 0:
                print(i, len(errors), flush=True)
    save(R / "registry_errors.json", errors)


def primary(y):
    measures = y.get("resultsSection", {}).get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
    return [m for m in measures if m.get("type") == "PRIMARY" and m.get("reportingStatus") == "POSTED"]


def numbers(s):
    return re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?!\w)", s)


def concordance(measure, ab):
    title = measure["title"]
    terms = set(re.findall("[a-z]{4,}", title.lower())) - set(
        "with from week baseline after study time patients participants number percentage proportion group change between mean".split()
    )
    sentences = re.split(r"(?<=[.!?])\s+|(?=Results|Conclusion)", ab)

    def overlap(s):
        return len(terms.intersection(re.findall("[a-z]{4,}", s.lower())))

    results = [
        s for s in sentences if re.search(r"\d", s) and (overlap(s) or re.search("primary", s, re.I))
    ]
    claim = max(results, key=lambda s: (overlap(s), bool(re.search(r"[pP]\s*[=<>]|%", s))), default="")
    values = [
        dict(category=h.get("title"), group=m.get("groupId"), value=m.get("value"))
        for c in measure.get("classes", [])
        for h in c.get("categories", [])
        for m in h.get("measurements", [])
    ]

    def contains(v, s):
        try:
            return float(v) in map(float, numbers(s))
        except (ValueError, TypeError):
            return False

    for q in values:
        q.update(in_abstract=contains(q["value"], ab), in_sentence=contains(q["value"], claim))
    published = re.findall(r"\bp\s*([=<>≤≥]\s*(?:\d*\.\d+|1|0))", claim, re.I)
    reported = [v["pValue"] for v in measure.get("analyses", []) if v.get("pValue")]

    def sig(s):
        z = re.search(r"\d*\.\d+|\d+", s)
        if not z:
            return None
        if float(z[0]) < 0.05 and not re.search("[>≥]", s) or float(z[0]) == 0.05 and "<" in s:
            return True
        if float(z[0]) >= 0.05 and not re.search("[<≤]", s):
            return False

    def direction(vals):
        return {sig(v) for v in vals} - {None}

    a, b = direction(published), direction(reported)
    return dict(
        title=title,
        time=measure.get("timeFrame"),
        units=measure.get("unitOfMeasure"),
        groups=measure.get("groups"),
        values=values,
        possible_claim=claim,
        overlap=overlap(claim),
        abstract_p=published,
        registry_p=reported,
        opposite_threshold_lead=bool(a and b and a.isdisjoint(b)),
    )


def audit():
    rows = lines(R / "corpus_manifest.jsonl")
    by = collections.defaultdict(list)
    for r in rows:
        for n in r["nct"]:
            by[n].append(r)
    important = [n for r in rows if (S / (r["pmcid"] + ".xml")).exists() for n in r["nct"]]
    order = list(
        dict.fromkeys(
            important
            + [n for r in rows for n in r["abstract_nct"]]
            + [n for r in rows if len(r["nct"]) == 1 for n in r["nct"]]
            + list(by)
        )
    )[:1200]
    save(R / "registry_selection.json", order)
    download(order)
    count = collections.Counter(queried=len(order))
    with (R / "registry_comparisons.jsonl").open("w") as f:
        for n in order:
            p = C / (n + ".json")
            if not p.exists():
                continue
            y = read(p)
            assert y["protocolSection"]["identificationModule"]["nctId"] == n
            if n in important:
                (S / p.name).write_bytes(p.read_bytes())
            count["retrieved"] += 1
            prim = primary(y)
            count["with_posted_primary"] += bool(prim)
            count["posted_primary_measures"] += len(prim)
            for r in by[n]:
                summ = [concordance(m, r["abstract"]) for m in prim]
                count["links"] += 1
                count["links_with_primary"] += bool(prim)
                for v in summ:
                    count["with_p_both"] += bool(v["abstract_p"] and v["registry_p"])
                    count["opposite_threshold_leads"] += v["opposite_threshold_lead"]
                    count["two_or_more_values_in_abstract"] += (
                        len(set(q["value"] for q in v["values"] if q["in_abstract"])) >= 2
                    )
                emit(
                    f,
                    dict(
                        nct=n,
                        pmcid=r["pmcid"],
                        in_abstract=n in r["abstract_nct"],
                        study=y["protocolSection"]["identificationModule"]["briefTitle"],
                        comparisons=summ,
                    ),
                )
    count["all_cached_records_including_preliminary"] = len(list(C.glob("NCT*.json")))
    save(R / "registry_summary.json", count)
    summary = read(R / "scan_summary.json")
    summary["registry"] = count
    save(R / "scan_summary.json", summary)
    print(count)


if __name__ == "__main__" and not sys.argv[1:]:
    audit()
