"""Paired text screen of posted primary results. No inference from missing matches."""

from collections import Counter
from harvest_and_scan import read, request, write, lines, R, S, ET, re
from screening import load, txt, ncts
import requests
import json
import gzip

cache = S / "registry_cache"
cache.mkdir(exist_ok=True)
out = S / "ctgov"
out.mkdir(exist_ok=True)


def ids(rows):
    used = set()
    seen = set()
    for a in sorted(rows, key=lambda a: (not bool(a["abstract_ncts"]), len(a["ncts"]))):
        if not a["trial"]:
            continue
        p = a["pmcid"]
        for n in a["abstract_ncts"] + a["ncts"]:
            if n in used or p in seen:
                continue
            root = load(p)
            if n not in ncts(
                " ".join(root.find("body").itertext()) + " " + txt(root.find("front"))
            ):
                continue
            used.add(n)
            seen.add(p)
            yield n, p
            if len(used) >= 600:
                return


def records(pairs):
    pending = [n for n, p in pairs if not (cache / (n + ".json.gz")).exists()]
    for i in range(0, len(pending), 12):
        try:
            batch = request(
                "https://clinicaltrials.gov/api/v2/studies",
                params={"filter.ids": "|".join(pending[i : i + 12]), "pageSize": 12},
            ).json()
            for rec in batch["studies"]:
                n = rec["protocolSection"]["identificationModule"]["nctId"]
                (cache / (n + ".json.gz")).write_bytes(
                    gzip.compress(json.dumps(rec).encode())
                )
        except Exception as e:
            print(i, e)
        if i % 120 == 0:
            print("retrieved batch", i, flush=True)


def words(t):
    return set(re.findall("[a-z]{3,}", t.lower())) - set(
        "and the from for with primary change baseline number participants study group trial outcome between treatment proportion mean percentage patients after compared randomization measure rate weeks months days during time difference score total".split()
    )


def pvals(t):
    return [
        (op, float(s))
        for op, s in re.findall(r"\bp\s*([<>=≤≥])\s*(0?\.\d+|1\.0+)\b", t, re.I)
    ]


def sig(op, x):
    if (op in ("=", "<", "≤") and x < 0.05) or (op == "<" and x == 0.05):
        return True
    if op in ("=", ">", "≥") and x >= 0.05:
        return False


def audit(n, p):
    path = cache / (n + ".json.gz")
    row = dict(nct=n, pmcid=p, status="unavailable", primary=[], flag=False)
    if not path.exists():
        response = requests.get(
            "https://clinicaltrials.gov/api/v2/studies/" + n, timeout=30
        )
        row["http_status"] = response.status_code
        if not response.ok:
            row["response"] = response.text[:180]
            return row
        path.write_bytes(gzip.compress(response.content))
    study = json.loads(gzip.decompress(path.read_bytes()))
    posted = (
        study.get("resultsSection", {})
        .get("outcomeMeasuresModule", {})
        .get("outcomeMeasures", [])
    )
    primary = [o for o in posted if o.get("type") == "PRIMARY"]
    row["study"] = study["protocolSection"]["identificationModule"]["briefTitle"]
    row["status"] = (
        "primary_results"
        if primary
        else "no_primary_results"
        if study.get("hasResults")
        else "no_posted_results"
    )
    if not primary:
        return row
    root = load(p)
    parts = [
        ("abstract", txt(el)) for el in root.xpath("front/article-meta/abstract//p")
    ] + [
        ("body", txt(el))
        for el in root.xpath("body//p[not(ancestor::table-wrap)]|body//table-wrap//tr")
    ]
    sentences = [
        (section, s)
        for section, t in parts
        for s in re.split(r"(?<=[.?!])\s+(?=[A-Z])", t)
        if s
    ]
    for o in primary:
        title = o["title"]
        terms = words(title)
        analyses = o.get("analyses", [])
        ps = [str(a["pValue"]) for a in analyses if "pValue" in a]
        values = [
            str(v["value"])
            for cl in o.get("classes", [])
            for cat in cl.get("categories", [])
            for v in cat.get("measurements", [])
            if v.get("value") is not None
        ]
        matches = []
        for section, s in sentences:
            common = terms & words(s)
            if (
                not common
                or len(common) < min(2, len(terms))
                or len(common) / len(terms) < 0.4
            ):
                continue
            shared = sorted(set(values) & set(re.findall(r"\b\d+(?:\.\d+)?\b", s)))
            pv = pvals(s)
            matches.append(
                dict(
                    section=section,
                    excerpt=s[:1200],
                    overlap=len(common) / len(terms),
                    shared_values=shared,
                    paper_p=pv,
                )
            )
        matches.sort(
            key=lambda x: (
                bool(x["paper_p"]),
                x["section"] == "abstract",
                len(x["shared_values"]),
                x["overlap"],
            ),
            reverse=True,
        )
        flags = []
        for rp in ps:
            m = re.fullmatch(r"\s*([<>≤≥=]?)\s*(\d*\.?\d+)\s*", rp)
            if not m:
                continue
            rr = sig(m[1] or "=", float(m[2]))
            for mat in matches[:5]:
                if rr is not None and any(
                    sig(op, t) == (not rr) for op, t in mat["paper_p"]
                ):
                    flags.append(dict(registry_p=rp, match=mat))
        row["primary"].append(
            dict(
                title=title,
                time=o.get("timeFrame"),
                unit=o.get("units"),
                values=values,
                p_values=ps,
                matches=matches[:5],
                review=flags,
            )
        )
        if flags:
            row["flag"] = True
    if row["flag"]:
        write(out / (n + ".json"), study)
        (S / (p + ".xml")).write_bytes(ET.tostring(root, encoding="UTF-8"))
    return row


if __name__ == "__main__":
    pairs = list(ids(read(R / "nct_extract.jsonl")))
    records(pairs)
    rows = [audit(n, p) for n, p in pairs]
    lines(R / "registry_comparisons.jsonl", rows)
    summary = dict(
        pairs=len(rows),
        status=Counter(x["status"] for x in rows),
        with_p=sum(any(o["p_values"] for o in x["primary"]) for x in rows),
        with_text=sum(any(o["matches"] for o in x["primary"]) for x in rows),
        with_matched_p=sum(
            any(
                o["p_values"] and any(m["paper_p"] for m in o["matches"])
                for o in x["primary"]
            )
            for x in rows
        ),
        flagged=sum(x["flag"] for x in rows),
    )
    print(summary)
    write(R / "registry_summary.json", summary)
