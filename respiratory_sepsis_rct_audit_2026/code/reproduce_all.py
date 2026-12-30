"""Offline verification of the adjudicated reports, in printed column order."""

import collections
import json
import math
import re
from xml.etree import ElementTree as ET

from audit_ctgov import classify, readrows
from detectors import CI, compare, count, headers
from harvest_and_scan import (
    BAN,
    OUT,
    PRIOR,
    RAW,
    abstract,
    doi,
    pmc,
    titleof,
    txt,
    writejson,
    xmlid,
)


def load(p):
    a = ET.parse(RAW / (p + ".xml")).getroot()
    assert pmc(a) == p and not BAN.search(" ".join(a.itertext()))
    assert not BAN.search(txt(a)) and not BAN.search(abstract(a)) and not BAN.search(titleof(a))
    assert not a.findall('./front//related-article[@related-article-type="corrected-article"]')
    return a


def citation(a, x):
    meta = a.find("./front/article-meta")
    year = x["pubYear"]
    assert year in [txt(v) for v in meta.findall("pub-date/year")]
    assert doi(xmlid(a, "doi")) == x["doi"] and x["doi"] not in PRIOR
    assert xmlid(a, "pmid") == x["pmid"]
    authors = []
    contacts = []
    for node in meta.findall('contrib-group/contrib[@contrib-type="author"]'):
        name = " ".join(txt(node.find("name/" + tag)) for tag in ["given-names", "surname"]).strip()
        if name:
            authors.append(name)
        if node.get("corresp") == "yes":
            emails = [txt(e) for e in node.iter("email")]
            if emails:
                contacts.append(dict(name=name, emails=emails))
    corresp = [txt(e) for e in meta.iter("corresp")]
    return dict(
        title=titleof(a),
        journal=txt(a.find("./front/journal-meta/journal-title-group/journal-title")),
        authors=authors,
        year=int(year),
        doi=xmlid(a, "doi"),
        pmid=xmlid(a, "pmid"),
        pmcid=pmc(a),
        correspondence=contacts,
        corresp_text=corresp,
        source="https://pmc.ncbi.nlm.nih.gov/articles/" + pmc(a) + "/",
    )


def quote(a, phrase, part="body"):
    nodes = a.findall("./body//p") if part == "body" else a.findall("./front/article-meta/abstract//p")
    s = next(txt(e) for e in nodes if phrase in txt(e))
    s = re.split(r"(?<=\.)Fig\. \d+Flowchart", s)[0]
    i = s.index(phrase)
    stops = [m.start() for m in re.finditer(r"(?<!vs)\. (?=[A-Z])", s)]
    l = max((k for k in stops if k < i), default=-1)
    r = min((k for k in stops if k >= i + len(phrase)), default=-1)
    return s[0 if l < 0 else l + 2 : len(s) if r < 0 else r + 1]


def table(a, num):
    (w,) = [t for t in a.iter("table-wrap") if txt(t.find("label")).strip(".").lower() == f"table {num}"]
    return w


def rawrow(w, start):
    rows = [[txt(c) for c in tr] for tr in w.iter("tr")]
    (cells,) = [r for r in rows if r and r[0].startswith(start)]
    return cells


def verify_stats(k):
    a, n, b, m = k
    s = compare(*k)
    # Independent enumeration, including ties, with the combinatorial denominator.
    event = a + b
    weights = [
        math.comb(n, i) * math.comb(m, event - i) for i in range(max(0, event - m), min(event, n) + 1)
    ]
    observed = math.comb(n, a) * math.comb(m, b)
    assert math.isclose(
        s["fisher"], sum(w for w in weights if w <= observed) / math.comb(n + m, event), abs_tol=1e-14
    )
    expected = [t * f / (n + m) for t in [n, m] for f in [event, n + m - event]]
    for shift, test in [(0, "pearson"), (0.5, "yates")]:
        q = sum(max(0, abs(o - e) - shift) ** 2 / e for o, e in zip([a, n - a, b, m - b], expected))
        assert math.isclose(q, s[test + "_chi2"], abs_tol=1e-12)
        assert math.isclose(1 - math.erf(math.sqrt(q / 2)), s[test], abs_tol=1e-12)
    assert s["OR_Wald95"][0] < s["OR"] < s["OR_Wald95"][1]
    return s


def binary(a, num, label, expected, p, chi=None, reversal=True):
    w = table(a, num)
    hdr = headers(w.find(".//table"))
    cells = rawrow(w, label)
    n, m = [int(re.search(r"\bn\s*=\s*(\d+)", s, re.I)[1]) for s in hdr[1:3]]
    k = count(cells[1], n), n, count(cells[2], m), m
    assert k == expected and cells[-1] == p, (k, cells)
    if chi:
        assert cells[3].endswith(chi)
    s = verify_stats(k)
    if reversal:
        assert (
            float(re.search(r"[0-9]+\.[0-9]+", p)[0]) < 0.05
            and min(s[v] for v in ["pearson", "fisher", "yates"]) > 0.05
        )
    return dict(
        table=txt(w.find("label")),
        xml_id=w.get("id"),
        headers=hdr,
        cells=cells,
        counts=k,
        printed_p=cells[-1],
        printed_chi2=cells[3] if chi else None,
        percentages=[100 * k[0] / n, 100 * k[2] / m],
        statistics=s,
    )


def report(p, a):
    if p == "PMC11827159":
        row = binary(a, 6, "Total efficiency", (15, 21, 20, 24), "0.000", "12.016")
        w = table(a, 6)
        grades = [rawrow(w, x) for x in ["Cured", "Effective", "Ineffective"]]
        for i, n in [(1, 21), (2, 24)]:
            vals = [count(r[i], n) for r in grades]
            assert sum(vals) == n and sum(vals[:2]) == count(row["cells"][i], n)
        return dict(
            level=3,
            scope="Headline clinical efficacy. No formal primary designation identified.",
            evidence=[
                quote(a, "improvement in clinical efficacy", "abstract"),
                quote(a, "Clinical effective rate ="),
                quote(a, "was analyzed using the χ2 test"),
            ],
            comparisons=[row],
            component_rows=grades,
            context="The binary total is explicitly defined. Separate grade rows were not counted. The first arm is control. The point estimate favors combination therapy. Other reported symptom, gas exchange and lung function outcomes may still favor it. The printed 0.000 is a display value.",
        )
    if p == "PMC12435606":
        outcomes = [
            ("28‐day mortality", (12, 62, 20, 62), "0.042", "4.128"),
            ("VAP incidence", (9, 62, 16, 62), "0.038", "4.324"),
            ("Weaning success", (53, 62, 46, 62), "0.032", "4.623"),
            ("First weaning failure", (12, 62, 18, 62), "0.042", "4.126"),
            ("Tracheotomy rate", (15, 62, 21, 62), "0.048", "3.924"),
        ]
        rows = [binary(a, 7, *z) for z in outcomes]
        headline = quote(a, "32.26% and p = 0.042", "abstract")
        for row in rows[:2]:
            assert row["printed_p"] in headline and all(f"{v:.2f}%" in headline for v in row["percentages"])
        for i, row in enumerate(rows):
            row.update(
                level=3 if i < 2 else 2, selection="scanner" if i >= 3 else "manual review of same table"
            )
        return dict(
            level=3,
            scope="Abstract-highlighted secondary clinical outcomes. PaO2/FiO2 is the designated primary outcome.",
            evidence=[
                headline,
                quote(a, "our primary endpoint"),
                quote(a, "chi‐squared test was used for intergroup comparison"),
            ],
            comparisons=rows,
            context="EPM-guided ventilation is first. The mortality regression uses driving pressure as a predictor and does not supply the categorical arm tests. The reported oxygenation, ventilation duration and ICU stay results still favor the intervention. The three weaning and tracheotomy comparisons are secondary context.",
        )
    if p == "PMC12905838":
        w = table(a, 3)
        assert "c Chi-square test" in txt(w.find("table-wrap-foot"))
        return dict(
            level=2,
            scope="Secondary discharge survival",
            comparisons=[binary(a, 3, "Survival on hospital", (19, 20, 20, 20), "< 0.01c")],
            evidence=[txt(w.find("table-wrap-foot"))],
            context="A single unrelated death. The safety result is unaffected. Fisher is preferable for the sparse cells. A half-count is used only for the odds ratio and its interval.",
        )
    if p == "PMC5896871":
        return dict(
            level=2,
            scope="Secondary anastomotic leak",
            comparisons=[binary(a, 3, "Anastamotic leak", (2, 40, 1, 40), "0.0002")],
            evidence=[quote(a, "proportions were analyzed using the Chi-square")],
            context="The same printed p appears on the adjacent antibiotic-duration row. The surgical-site infection outcome is separate.",
        )
    if p == "PMC9422661":
        week1 = binary(a, 5, "Resolution after 1st", (21, 28, 9, 20), "0.007", reversal=False)
        week2 = binary(a, 5, "Additional patients", (5, 28, 7, 20), "0.009")
        x, n, y, m = week1["counts"]
        a2, _, b2, _ = week2["counts"]
        alternatives = []
        for k in [(x + a2, n, y + b2, m), (a2, n - x, b2, m - y)]:
            s = verify_stats(k)
            assert min(s["fisher"], s["pearson"], s["yates"]) > 0.05
            alternatives.append(dict(counts=k, statistics=s))
        assert week1["statistics"]["pearson"] < 0.05 < week1["statistics"]["fisher"]
        return dict(
            level=2,
            scope="Additional resolutions in week two",
            comparisons=[week2],
            week_one=week1,
            sensitivity_cumulative_then_unresolved=alternatives,
            evidence=[quote(a, "analysis of categorical variables using Chi square")],
            context="Neither cumulative resolution nor restricting to those unresolved after week one reproduces the second-week claim. Week one is the abstract comparison and remains significant by uncorrected Pearson.",
        )
    if p == "PMC7221055":
        r = binary(a, 2, "BPD", (29, 151, 38, 147), "0.170", reversal=False)
        q = quote(a, "29/151 vs. 138/147")
        a1, n, a2, m = map(int, re.search(r"(\d+)/(\d+) vs. (\d+)/(\d+)", q).groups())
        assert (
            a2 != r["counts"][2]
            and round(100 * r["counts"][2] / m, 1) == 25.9
            and round(r["statistics"]["pearson"], 3) == 0.170
        )
        return dict(
            level=2,
            scope="Bronchopulmonary dysplasia numerator conflict",
            comparisons=[r],
            evidence=[q],
            prose_percent=100 * a2 / m,
            context="The printed percentage and test agree with Table 2. The text numerator is inconsistent. No reversal using the table.",
        )
    if p == "PMC8671727":
        w = table(a, 3)
        (row,) = [[txt(c) for c in r] for r in w.iter("tr") if "0·315" in txt(r)]
        q = quote(a, "aOR:1·7; 95% CI: 0·9—1·6", "abstract")
        point, lo, hi = map(float, re.findall(r"\d+\.\d+", row[-2].replace("·", ".")))
        assert point > hi + 0.015 and row[-2] == "1·7 (0·9—1·6)" and row[-1] in q
        return dict(
            level=2,
            scope="Trichuris combined follow-up adjusted estimate",
            table=txt(w.find("label")),
            cells=row,
            evidence=[q],
            printed=[point, lo, hi],
            context="The abstract and adjusted model table agree with each other. The point estimate exceeds its upper bound. The reported test and interval are both nonsignificant.",
        )
    if p == "PMC12952351":
        r = binary(a, 2, "Diarrhea", (6, 44, 18, 44), "0.006", reversal=False)
        estimate, lo, hi = map(float, re.findall(r"\d+\.\d+", r["cells"][3]))
        assert estimate < lo < hi and round(r["statistics"]["OR"], 2) == estimate
        return dict(
            level=2,
            scope="Diarrhea odds ratio outside its interval",
            comparisons=[r],
            printed=[estimate, lo, hi],
            context="The count-based OR supports the reported direction. The lower interval bound excludes its own estimate.",
        )
    if p in ("PMC7902679", "PMC8628312"):
        w = table(a, 2)
        hdr = headers(w.find(".//table"))
        assert "RR" in hdr[3]
        n, m = [int(re.search(r"\bn\s*=\s*(\d+)", h, re.I)[1]) for h in hdr[1:3]]
        if p == "PMC7902679":
            cells = rawrow(w, "Beta-lactams")
            scope = "Beta-lactam resistance prevalence"
            context = "The crude risk ratio is compatible with the interval. The printed estimate lies above the interval. Household randomization precludes a simple test of independent individuals."
        else:
            rows = [[txt(c) for c in tr] for tr in w.iter("tr")]
            idx = next(i for i, r in enumerate(rows) if r[0] == "Urine retention")
            cells = rows[idx + 2]
            assert cells[0] == "2. No"
            scope = "Absence of urinary retention"
            context = "The interval contains the risk ratio for absence of retention. The point estimate may reflect a different metric. No inference about the bacteriuria result."
        k1, k2 = [int(float(re.match(r"\d+(?:\.0+)?", v)[0])) for v in cells[1:3]]
        point, lo, hi = map(float, re.findall(r"[0-9]+\.[0-9]+", cells[3]))
        rr = (k1 / n) / (k2 / m)
        assert not lo <= point <= hi and lo < rr < hi and abs(point - rr) > 0.015
        return dict(
            level=2,
            scope=scope,
            cells=cells,
            headers=hdr,
            table=txt(w.find("label")),
            printed=[point, lo, hi],
            counts=[k1, n, k2, m],
            crude_RR=rr,
            context=context,
        )
    # Check published estimates and bounds only. Models cannot be refitted from summaries.
    key, phrase, where, other, comment = CI_CASES[p]
    q = quote(a, phrase, where)
    match = next(m for m in CI.finditer(q) if m[0] == phrase)
    point, l, h = (float(match[j]) for j in ["est", "lo", "hi"])
    assert min(abs(point - l), abs(point - h)) > 0.015 and not l <= point <= h
    data = dict(level=2, scope=key, evidence=[q], printed=[point, l, h], context=comment)
    if other:
        num, fragment = other
        w = table(a, num)
        cells = next([txt(c) for c in row] for row in w.iter("tr") if fragment in txt(row))
        data.update(cells=cells, table=txt(w.find("label")))
    return data


CI_CASES = {
    "PMC9162964": (
        "Condom negotiation at six months",
        "AOR = 12.06; 95% CI 0.53–11.01",
        "body",
        (3, "12.06 (0.53, 11.01)"),
        "The adjusted estimate lies above its reported interval. The interval includes unity despite the printed significance claim. The correct adjusted result cannot be inferred.",
    ),
    "PMC8186162": (
        "Malaria subgroup interval",
        "OR 0.12, 95% CI 0.2–0.58",
        "body",
        (4, "0.12 (0.02, 0.58)"),
        "Table 4 gives a lower bound of 0.02. This subgroup is distinct from the primary endpoint.",
    ),
    "PMC7556373": (
        "Equipment sharing estimate",
        "OR 0.06, 95% CI 0.55-0.65",
        "abstract",
        (2, "0.60 (0.55-0.65)"),
        "The table gives 0.60 inside the same interval. Both favor the intervention.",
    ),
    "PMC9631300": (
        "Adjusted surgical-site infection risk",
        "adjusted relative risk 0.62, 95% confidence interval 0.44 to 0.46",
        "body",
        None,
        "The adjusted interval is internally inconsistent. The main unadjusted result still favors prophylaxis.",
    ),
    "PMC9802606": (
        "Emergency cesarean wound infection subgroup",
        "RR 0.23, 95% CI 0.51–1.02",
        "body",
        (5, "0.23 (0.05–1.02)"),
        "The table reports a different lower bound and the same upper bound above unity.",
    ),
    "PMC7494145": (
        "Clarithromycin resistance association",
        "odds ratio, 0.48; 95% confidence interval: 0.007–0.346",
        "body",
        (3, "0.48 (0.007–0.346)"),
        "The narrative and model table repeat the inconsistency. This is a prognostic association. It does not test the randomized contrast.",
    ),
}
CASES = [
    "PMC11827159",
    "PMC12435606",
    "PMC12905838",
    "PMC5896871",
    "PMC9422661",
    "PMC7221055",
    "PMC12952351",
    "PMC7902679",
    "PMC8671727",
    "PMC8628312",
    *CI_CASES,
]


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    corpus = readrows("corpus_manifest.jsonl")
    byid = {x["pmcid"]: x for x in corpus}
    s = json.loads((OUT / "scan_summary.json").read_text())
    assert len(byid) == len(corpus) == len({x["doi"] for x in corpus}) == s["scanned"]
    assert not PRIOR.intersection(x["doi"] for x in corpus)
    assert s["screened"] == s["scanned"] + sum(s["excluded"].values())
    checks = {x["pmcid"]: x for x in json.loads((OUT / "integrity.json").read_text())}
    scanner = readrows("scanner_hits.jsonl")
    candidates = readrows("ctgov_hits.jsonl")
    assert set(checks) == {x["pmcid"] for x in scanner + candidates}
    medline = ET.parse(RAW / "integrity" / "pubmed_links_0.xml")
    ids = {x.findtext("PMID") for x in medline.iter("MedlineCitation")}
    for p, check in checks.items():
        assert not check["errors"] and check["pmid"] in ids

        def source(label):
            return json.loads((RAW / "integrity" / f"{p}_{label}.json").read_bytes())

        assert doi(source("crossref")["message"]["DOI"]) == check["doi"] == byid[p]["doi"]
        assert source("updates")["message"]["total-results"] == check["updates"]
        assert source("pubmed")["result"][check["pmid"]]["uid"] == byid[p]["pmid"]
        assert len(source("pubpeer")["feedbacks"]) == check["pubpeer_records"]
    assert dict(collections.Counter(h["detector"] for h in scanner)) == s["hits"]
    assert len({x["pmcid"] for x in scanner}) == s["papers_flagged"]
    assert {x["pmcid"] for x in readrows("screening.jsonl") if x["status"] == "scanned"} == set(byid)
    assert all((RAW / (p + ".xml")).exists() for p in set(checks))
    ct = json.loads((OUT / "ctgov_summary.json").read_text())
    assert len(readrows("ctgov_selected.jsonl")) == ct["selected"] == min(1500, s["with_1_to_3"])
    assert len(readrows("ctgov_studies.jsonl")) == ct["unique_studies"] == sum(ct["by_study"].values())
    assert ct["candidate_links"] == len(candidates)
    reports = []
    for p in CASES:
        assert not checks[p]["errors"] and not checks[p]["alerts"] and checks[p]["doi"] == byid[p]["doi"]
        a = load(p)
        result = dict(citation=citation(a, byid[p]), **report(p, a))
        if result["level"] == 3:
            assert result["citation"]["correspondence"]
            for author in result["citation"]["correspondence"]:
                assert author["name"] and all("@" in e for e in author["emails"])
                if result["citation"]["corresp_text"]:
                    assert all(e in " ".join(result["citation"]["corresp_text"]) for e in author["emails"])
        reports.append(result)
    for r in readrows("ctgov_hits.jsonl"):
        study = json.loads((RAW / (r["nct"] + ".json")).read_bytes())
        assert study["protocolSection"]["identificationModule"]["nctId"] == r["nct"]
        assert classify(study) == ("all_ge_0.10", r["primary"])
        assert r["nct"] in byid[r["pmcid"]]["nct_ids"]
        load(r["pmcid"])
    from adjudications import adjudicate

    decision = adjudicate(reports)
    ct.update(decision)
    writejson(OUT / "ctgov_summary.json", ct)
    result = dict(
        **decision,
        method="Two-sided Fisher by probability ordering, Pearson and continuity-corrected chi-square with one degree of freedom. Odds ratios follow printed arm order with log-Wald intervals. Only OR calculations use 0.5 in all cells for a zero cell. XML text whitespace normalized.",
        reports=reports,
    )
    writejson(OUT / "verified_findings.json", result)
    print("Verified papers by highest level", dict(collections.Counter(r["level"] for r in reports)))


if __name__ == "__main__":
    main()
