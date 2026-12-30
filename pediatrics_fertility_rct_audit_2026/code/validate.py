"""Check source coverage, identifiers, registry files, and offline determinism."""

import hashlib
import json
from collections import Counter
from harvest_and_scan import S, R, read, write, ET
from screening import load, txt, reference_check, mean
from crosschecks import grid
from scipy import stats
from statistics import stdev, fmean
import gzip
import reproduce_all


def check_rejection(hits):
    rejected = json.loads((R / "rejected_candidates.json").read_text())
    assert set(rejected) == {"PMC12217873"}
    pmc, spec = next(iter(rejected.items()))
    (hit,) = [h for h in hits if h["kind"] == "MEAN_TEST_REVIEW"]
    assert (hit["pmcid"], hit["label"], hit["row"][0]) == (
        pmc,
        spec["table"],
        spec["outcome"],
    )
    assert hit["reference"]["status"] == "z" and hit["reference"]["statistic"] == -2.123
    root = load(pmc)
    # Allow half a unit in both the statistic and p, each printed to three places.
    matches = Counter()
    for table in ("Table 1", "Table 2", "Table 4"):
        for r in grid(root, table):
            if not r[3].startswith("-"):
                continue
            t = abs(float(r[3].replace(" ", "")))
            p = float(r[4])
            for name, sf in [("z", stats.norm.sf), ("t", stats.t(118).sf)]:
                if (
                    2 * sf(t + 0.0005) <= p + 0.0005
                    and 2 * sf(t - 0.0005) >= p - 0.0005
                ):
                    matches[name] += 1
    assert matches == {"z": 14, "t": 3}
    # Referee's synthetic compatibility example, never used as observed data.
    a = [1.961] * 20 + [6.601] * 27 + [18.534] * 13
    b = [6.510] * 52 + [12.286] * 8
    for sample, cell in zip([a, b], hit["row"][1:3]):
        assert (round(fmean(sample), 2), round(stdev(sample), 2)) == mean(cell, True)
    test = stats.mannwhitneyu(b, a, method="asymptotic", use_continuity=False)
    z = float(stats.norm.ppf(test.pvalue / 2))
    assert round(z, 3) == hit["reference"]["statistic"] and round(
        test.pvalue, 3
    ) == float(hit["row"][4])
    return dict(
        pmcid=pmc,
        reference=hit["reference"],
        matches_with_rounding=matches,
        synthetic_example=dict(u=float(test.statistic), z=z, p=float(test.pvalue)),
    )


def main():
    corpus = read(R / "corpus_manifest.jsonl")
    ids = {x["pmcid"] for x in corpus}
    dois = {x["doi"].lower() for x in corpus}
    assert len(ids) == len(dois) == len(corpus)
    assert dois.isdisjoint((R / "excluded_dois.txt").read_text().splitlines())
    receipts = read(R / "scan_receipts.jsonl")
    assert [x["pmcid"] for x in receipts] == [x["pmcid"] for x in corpus]
    assert all(
        2018 <= x["year"] <= 2026 and "journal article" in x["pubtype"] for x in corpus
    )
    alternate_ids = []
    excluded = set((R / "excluded_dois.txt").read_text().splitlines())
    for a, r in zip(corpus, receipts):
        if r["status"] != "scanned":
            continue
        root = load(a["pmcid"])
        assert root.find("body") is not None
        assert len(root.xpath("./body//table-wrap")) == r["table_count"]
        for key in ("pmcid", "pmid", "doi"):
            value = txt(
                root.find(f'front/article-meta/article-id[@pub-id-type="{key}"]')
            )
            if value.lower() != a[key].lower():
                alternate = [
                    txt(e).lower()
                    for e in root.xpath(f'.//article-id[@pub-id-type="{key}"]')
                ]
                assert a[key].lower() in alternate
                if key == "doi":
                    assert excluded.isdisjoint(alternate)
                alternate_ids.append(
                    dict(
                        pmcid=a["pmcid"],
                        field=key,
                        xml_values=alternate,
                        matched=a[key],
                    )
                )
    hits = read(R / "screen_hits.jsonl")
    summary = json.loads((R / "screen_summary.json").read_text())
    assert Counter(h["kind"] for h in hits) == summary["hits"]
    means = [
        h for h in hits if h["kind"] in ("TABLE_MEAN_SD_T_FLIP", "MEAN_TEST_REVIEW")
    ]
    assert len(means) == 71 and all(
        h["reference"] == reference_check(h["row"], h["cols"], h["ns"]) for h in means
    )
    references = Counter(h["reference"]["status"] for h in means)
    assert references == summary["mean_reference_checks"]
    rejection = check_rejection(hits)
    registry = read(R / "registry_comparisons.jsonl")
    assert (
        len({x["nct"] for x in registry})
        == len(registry)
        == len({x["pmcid"] for x in registry})
        == 600
    )
    flagged = {x["pmcid"] for x in hits}
    for x in registry:
        assert x["pmcid"] in ids
        if x["status"] != "unavailable":
            with gzip.open(S / "registry_cache" / (x["nct"] + ".json.gz")) as f:
                cached = json.load(f)
            assert (
                cached["protocolSection"]["identificationModule"]["nctId"] == x["nct"]
            )
        if x["flag"]:
            flagged.add(x["pmcid"])
            study = json.loads((S / "ctgov" / (x["nct"] + ".json")).read_text())
            assert study["protocolSection"]["identificationModule"]["nctId"] == x["nct"]
    assert flagged <= ids
    for p in flagged:
        assert (S / (p + ".xml")).read_bytes() == ET.tostring(load(p), encoding="UTF-8")
    path = R / "verified_findings.json"
    reproduce_all.main()
    output = path.read_bytes()
    reproduce_all.main()
    assert output == path.read_bytes()
    result = json.loads(output)
    verified = result["papers"]
    assert len(verified) == 10 and result["counts"] == {"3": 6, "2": 9}
    assert result["highest_level"] == {"3": 3, "2": 7} and result[
        "papers_per_level"
    ] == {"3": 3, "2": 8}
    levels = {
        lv: {
            a["pmcid"] for a in verified if any(f["level"] == lv for f in a["findings"])
        }
        for lv in (2, 3)
    }
    assert levels[3] == {"PMC10710382", "PMC11069207", "PMC12667153"}
    assert levels[2] == {
        "PMC12667153",
        "PMC9631462",
        "PMC11183281",
        "PMC13032453",
        "PMC13663280",
        "PMC11849827",
        "PMC12487245",
        "PMC12440452",
    }
    assert all(a["integrity"]["checked"].startswith("2026-12-30") for a in verified)
    notices = [n for a in verified for n in a["integrity"]["pubmed_notices"]]
    for a in verified:
        for f in a["findings"]:
            if "rounding" in f:
                for test in ("student", "welch"):
                    assert (f["rounding"]["p"][test] > 0.05) == (f["level"] == 3)
    checks = {a["pmcid"]: a["crosschecks"] for a in verified}
    surgery = checks["PMC10710382"]
    assert (
        surgery["min_p_rounding"] > 0.14 and min(surgery["one_sided"].values()) > 0.05
    )
    milk = checks["PMC11069207"]
    assert (
        milk["min_p_printed_order"] >= 0.096
        and round(milk["min_p_either_order"], 3) == 0.096
    )
    labs = checks["PMC12667153"]
    assert all(
        max(labs[k]["p"].values()) < 0.05
        for k in ("primary_hct_change", "postoperative_hb", "postoperative_rbc")
    )
    assert len(ids) == 5351 and len({x["group"] for x in corpus}) == 6
    assert (
        all(r["status"] == "scanned" for r in receipts)
        and sum(r["table_count"] for r in receipts) == 14949
    )
    assert {x["pmcid"] for x in verified} <= flagged
    write(
        R / "validation.json",
        dict(
            corpus=len(ids),
            unique_dois=len(dois),
            doi_overlap=0,
            xml_alternate_ids=alternate_ids,
            body_scans=sum(x["status"] == "scanned" for x in receipts),
            tables=sum(x.get("table_count", 0) for x in receipts),
            group_counts=Counter(x["group"] for x in corpus),
            years=Counter(x["year"] for x in corpus),
            unique_ncts=len({n for x in receipts for n in x.get("ncts", [])}),
            saved_flagged_xml=len(flagged),
            registry_pairs=len(registry),
            registry_status=Counter(x["status"] for x in registry),
            mean_hits_checked=len(means),
            mean_reference_checks=references,
            rejected_candidate=rejection,
            verified_papers=len(verified),
            highest_level=result["highest_level"],
            papers_per_level=result["papers_per_level"],
            integrity=dict(
                checked_utc="2026-12-30",
                papers=len(verified),
                retractions=sum("retract" in str(n).lower() for n in notices),
                errata=sum("errat" in str(n).lower() for n in notices),
                pubpeer_comments=sum(len(a["integrity"]["pubpeer"]) for a in verified),
            ),
            findings=Counter(h["level"] for x in verified for h in x["findings"]),
            deterministic=True,
            sha256=hashlib.sha256(output).hexdigest(),
        ),
    )


if __name__ == "__main__":
    main()
