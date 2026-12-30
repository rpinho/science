"""Offline reconstruction. The review file contains locators and judgments only."""

import re
import json
import hashlib
from decimal import Decimal
from collections import Counter
from harvest_and_scan import ET, R, S, read, write
from screening import txt, tables, cis, ci_patterns, tablegrid, count, mean
from scipy import stats
from crosschecks import crosschecks, lab_row, rounding


def authors(root):
    result = []
    for contrib in root.xpath(
        'front//contrib[@corresp="yes" or xref[@ref-type="corresp"]]'
    ):
        name = " ".join(
            txt(contrib.find("name/" + tag)) for tag in ["given-names", "surname"]
        )
        emails = contrib.xpath(".//email")
        for ref in contrib.xpath("xref/@rid"):
            for corr in root.xpath("front//corresp[@id=$ref]", ref=ref):
                nodes = corr.xpath(".//email")
                if len(nodes) == 1:
                    emails += nodes
                else:
                    for e in nodes:
                        prefix = (
                            e.getprevious().tail
                            if e.getprevious() is not None
                            else corr.text
                        )
                        if name in (prefix or ""):
                            emails.append(e)
        assert emails and name.strip(), name
        for email in emails:
            assert "@" in txt(email)
            result.append(
                dict(
                    name=name,
                    email=txt(email),
                    source=root.getroottree().getpath(email),
                )
            )
    assert result
    return result


def row_check(h):
    u, v, j = h["cols"]
    n, m = h["ns"]
    r = h["row"]
    result = dict(
        kind=h["kind"],
        table=h["label"],
        caption=h["caption"],
        header=h["header"],
        row=r,
        footnote=h["foot"],
        arm_sizes=[n, m],
        printed=[r[u], r[v]],
        reported_p=r[j],
        reported_test=r[j - 1],
    )
    if h["kind"] == "TABLE_MEAN_SD_T_FLIP":
        a, b = mean(r[u], True), mean(r[v], True)
        result["statistics"] = {
            k: float(
                stats.ttest_ind_from_stats(
                    *a, n, *b, m, equal_var=k == "student"
                ).statistic
            )
            for k in ("student", "welch")
        }
        result["p"] = h["tests"]
        result["rounding"] = rounding(h, maximize_t=h["label"] == "Table 5")
    else:
        a, b = count(r[u]), count(r[v])
        result.update(counts=[a[0], b[0]], percentages=[100 * a[0] / n, 100 * b[0] / m])
        if h["kind"] == "TABLE_2X2_FLIP":
            assert (
                max(abs(x - y[1]) for x, y in zip(result["percentages"], [a, b])) <= 1.5
            )
            t = [[a[0], n - a[0]], [b[0], m - b[0]]]
            result["statistics"] = dict(
                pearson=float(stats.chi2_contingency(t, correction=False).statistic)
            )
            result["p"] = h["tests"]
        else:
            assert h["kind"] == "COUNT_EXCEEDS_DENOMINATOR" and (a[0] > n or b[0] > m)
            result["count_minus_n"] = [a[0] - n, b[0] - m]
    return result


def verify(meta, spec, checks):
    pmc = meta["pmcid"]
    raw = (S / (pmc + ".xml")).read_bytes()
    root = ET.fromstring(raw, ET.XMLParser(resolve_entities=False))
    for k in ("doi", "pmid", "pmcid"):
        assert (
            txt(root.find(f'front/article-meta/article-id[@pub-id-type="{k}"]')).lower()
            == meta[k].lower()
        )
    assert (
        checks["clear"]
        and not checks["pubpeer"]
        and checks["pmid"] == meta["pmid"]
        and checks["doi"] == meta["doi"]
        and not checks["pubmed_notices"]
        and not checks["crossref_updates"]
    )
    assert not any(
        re.search("retract|correct|errat", x, re.I)
        for x in root.xpath("front//related-article/@related-article-type")
    )
    abstract = txt(root.find("front/article-meta/abstract"))
    (section,) = [
        e for e in root.xpath("body//sec") if txt(e.find("title")) == spec["methods"]
    ]
    methods = " ".join(txt(e) for e in section.xpath("./p"))
    assert methods
    out = []
    for lv, table, label, key in spec.get("rows", []):
        if pmc == "PMC12667153":
            h = lab_row(root, table, label)
        else:
            (h,) = [
                h for h in tables(root) if h["label"] == table and h["row"][0] == label
            ]
        assert lv != 3 or (key and key.lower() in abstract.lower())
        out.append(dict(level=lv, outcome=label, abstract_anchor=key, **row_check(h)))
    if "ci" in spec:
        lv, where, key, label = spec["ci"]
        (h,) = [
            h
            for h in cis(root)
            if "/" + where + "/" in h["path"] and key.lower() in h["context"].lower()
        ]
        m = next(
            p.fullmatch(h["match"]) for p in ci_patterns if p.fullmatch(h["match"])
        )
        x, lower, b = map(Decimal, m.groups())
        assert lower <= b and (x < lower or x > b)
        nearest = lower if x < lower else b
        gap = abs(x - nearest) - sum(
            Decimal("0.5").scaleb(z.as_tuple().exponent) for z in (x, nearest)
        )
        assert gap > 0
        item = dict(
            minimum_gap_after_rounding=str(gap),
            level=lv,
            kind=h["kind"],
            outcome=label,
            source=h["path"],
            printed=h["match"],
            estimate=str(x),
            interval=[str(lower), str(b)],
            side="below" if x < lower else "above",
            distance=str(max(lower - x, x - b)),
            opposite_sides_of_one=(x < 1 < lower or b < 1 < x),
        )
        if "miscarriage" in label:
            (tab,) = [
                t
                for t in root.xpath("body//table-wrap")
                if "different ages" in txt(t.find("caption"))
            ]
            grid = tablegrid(tab.find(".//table"))
            (i,) = [
                i
                for i, row in enumerate(grid)
                if "miscarriage" in row[0]
                and any(v.startswith(str(x) + "(") for v in row)
            ]
            item.update(
                comparison_table=txt(tab.find("label")),
                subgroup=next(
                    row[0] for row in reversed(grid[:i]) if row[0].startswith("Aged")
                ),
                table_row=grid[i],
            )
        out.append(item)
    contacts = authors(root) if any(x["level"] == 3 for x in out) else []
    return dict(
        **meta,
        xml_sha256=hashlib.sha256(raw).hexdigest(),
        correspondence=contacts,
        review=spec["note"],
        methods_heading=spec["methods"],
        methods=methods,
        integrity=checks,
        findings=out,
        crosschecks=crosschecks(pmc, root, out),
    )


def main():
    selected = json.loads((R / "review_selection.json").read_text())
    manifest = {a["pmcid"]: a for a in read(R / "corpus_manifest.jsonl")}
    integrity = json.loads((R / "integrity.json").read_text())
    papers = [verify(manifest[p], spec, integrity[p]) for p, spec in selected.items()]
    result = dict(
        papers=papers,
        highest_level=Counter(max(x["level"] for x in a["findings"]) for a in papers),
        papers_per_level=Counter(
            level
            for a in papers
            for level in sorted({x["level"] for x in a["findings"]})
        ),
        counts=Counter(x["level"] for a in papers for x in a["findings"]),
    )
    write(R / "verified_findings.json", result)
    print(len(papers), "papers", result["counts"])


if __name__ == "__main__":
    main()
