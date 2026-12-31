"""Offline verification of the retained publication-level observations."""

if not __debug__:
    raise RuntimeError("Run without optimization so that assertions are enabled")
import collections
import gzip
import hashlib
import math
import re
import xml.etree.ElementTree as ET

from audit_ctgov import C, primary
from check_integrity import I
from harvest_and_scan import (
    B,
    R,
    S,
    articles,
    doi,
    excluded,
    joined,
    lines,
    meta,
    ncts,
    read,
    save,
    searches,
    txt,
)
from statistics_checks import binary, continuous, scan, stats, tables

# Published identifiers and byte hashes from the reviewed EFetch snapshots.
papers = {
    "PMC10386671": (
        3,
        "37516871",
        "10.1186/s12891-023-06735-w",
        "d3ac9026ce0fadf3ebd186f810b9b3997c6a313c26f853c79469abba02093a55",
    ),
    "PMC11490515": (
        3,
        "39243289",
        "10.1007/s00264-024-06289-z",
        "59c4c957e0a399eceee0b442f832973614b0f315333c4f792c14f971bbf80bd3",
    ),
    "PMC10334586": (
        2,
        "37434138",
        "10.1186/s12871-023-02190-1",
        "9c5da0b9fd5675aef4870228394ccb50c1e46d36f6a2528230bc29388119b260",
    ),
    "PMC12921040": (
        2,
        "41634213",
        "10.1038/s41598-026-36056-6",
        "a6e286b2e7bbc4caa355e773f0a94aad225c08226ebe6500e5e9acaebbb7cb0d",
    ),
    "PMC13746650": (
        2,
        "43004260",
        "10.1186/s12877-026-08081-7",
        "f22e4b354c2684bf3e1f54a8b26f050a1be184f1382ceb572ca4ee9a033c2ad5",
    ),
    "PMC12182778": (
        2,
        "40414494",
        "10.1016/j.bjane.2025.844643",
        "7961f74ae3bfd077918ab928edd23af888c6f388068573cc19b76ef0332b5f92",
    ),
    "PMC12287057": (
        2,
        "40709052",
        "10.3389/fpain.2025.1612572",
        "10bf05bf7c0dafa4ab385df96e046507ef21519c1a57e9cc218daee5a456f283",
    ),
    "PMC8247421": (
        2,
        "33377611",
        "10.1111/aos.14588",
        "e3c63c7e762b5406d12640f1f7bf8ab50a251b5458e6de9b98d98b08d331d36f",
    ),
}


def author(x, name, email, institute):
    (c,) = x.findall('front/article-meta/contrib-group/contrib[@corresp="yes"]')
    actual = txt(c.find("name/given-names")) + " " + txt(c.find("name/surname"))
    rid = c.find('xref[@ref-type="aff"]').get("rid")
    aff = x.find('front/article-meta//aff[@id="' + rid + '"]')
    wrap = aff.find("institution-wrap")
    affiliation = "".join(i.text for i in wrap.findall("institution")) + (wrap.tail or "")
    assert actual == name and txt(c.find(".//email")) == email and institute in affiliation
    return dict(name=actual, affiliation=affiliation.strip(), email=email)


def check_t(n, m, s):
    rec = continuous(n, m, s)
    for equal, key in [(True, "student"), (False, "welch")]:
        z = stats.ttest_ind_from_stats(m[0], s[0], n[0], m[1], s[1], n[1], equal_var=equal)
        assert math.isclose(z.pvalue, rec[key], rel_tol=1e-10)
    return rec


def check_counts(n, k):
    rec = binary(n, k)
    table = [[v, t - v] for t, v in zip(n, k)]
    for key in ["pearson", "yates"]:
        assert math.isclose(
            rec[key], stats.chi2_contingency(table, correction=key == "yates").pvalue, rel_tol=1e-9
        )
    return rec


def sensitivity(h, unit, small):
    # Conservative two-sided bounds for rounding to nearest unit. Both df <= n1+n2-2,
    # and Welch df >= min(n1,n2)-1. Both SEs increase monotonically in each SD.
    n, m, s = h["n"], h["means"], h["sd"]
    delta = abs(m[0] - m[1])
    sign = -1 if small else 1
    test = check_t(n, [max(0, delta + sign * unit), 0], [v - sign * unit / 2 for v in s])
    t = (min if small else max)(abs(test["t"]), abs(test["welch_t"]))
    df = min(n) - 1 if small else sum(n) - 2
    bound = float(2 * stats.t.sf(t, df))
    assert bound < 0.005 if small else bound > 0.05
    return {"rounding_unit": unit, ("upper_p" if small else "lower_p"): bound}


def verify_notices(k, p, d):
    row = read(R / "integrity_check.json")[k]
    assert row["pmid"] == p and row["doi"] == d and row["notice_checks_clear"]
    cross = read(I / (k + ".crossref"))["message"]
    assert doi(cross["DOI"]) == d and not cross.get("update-to") and not cross.get("updated-by")
    assert read(I / (k + ".updates"))["message"]["total-results"] == 0
    pub = ET.parse(I / (k + ".pubmed")).getroot()
    assert txt(pub.find(".//MedlineCitation/PMID")) == p
    assert d in [doi(txt(t)) for t in pub.findall('.//ArticleId[@IdType="doi"]')]
    summ = read(I / (k + ".summary"))["result"][p]
    assert summ["uid"] == p and summ["pubtype"] == row["summary"]["types"]
    signals = (
        [z.get("RefType") for z in pub.findall(".//CommentsCorrections")]
        + [txt(z) for z in pub.findall(".//PublicationType")]
        + summ["pubtype"]
    )
    assert not re.search(
        "retract|errat|corrig|correct|expression.of.concern|withdraw|republish|update",
        str(signals),
        re.I,
    )
    return dict(pubmed_crossref="No indexed notice identified", pubpeer=row["pubpeer_search"])


def registry(n):
    a = read(S / (n + ".json"))
    assert a == read(C / (n + ".json")) and a["protocolSection"]["identificationModule"]["nctId"] == n
    return a


def review(k, entry, flags):
    level, p, d, sha = papers[k]
    raw = (S / (k + ".xml")).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha
    assert raw in articles(gzip.open(B / entry["batch"]).read())
    x = ET.fromstring(raw)
    a = meta(x)
    assert (a["pmcid"], a["pmid"], a["doi"]) == (k, p, d) and d not in excluded()
    assert all(a[z] == entry[z] for z in a) and any(2018 <= j <= 2026 for j in a["years"])
    ab = joined(x, "front/article-meta/abstract")
    body = txt(x.find("body"))
    assert re.search("randomi[sz]ed|randomly", ab, re.I)
    ts = list(tables(x))
    hits = list(scan(x))
    assert hits and [dict(pmcid=k, **h) for h in hits] == flags
    out = dict(a, level=level, sha256=sha, integrity=verify_notices(k, p, d), observations=[])
    if entry["nct"]:
        assert ncts(txt(x)) == entry["nct"]
        (n,) = entry["nct"]
        y = registry(n)
        out.update(nct=n, posted_primary_count=len(primary(y)))

    def check_table(i, headers):
        tab = ts[i]
        wrap = x.findall("body//table-wrap")[tab["table_index"]]
        assert tab["headers"] == headers and tab["caption"] and wrap.find(".//tbody") is not None
        if k == "PMC12287057":
            assert wrap.find(".//thead") is None and len(wrap.findall(".//tbody/tr[2]/th")) == 4
        else:
            assert wrap.find(".//thead") is not None
        out.update(
            table=tab["label"],
            caption=tab["caption"],
            headers=headers,
            footnote=tab["foot"],
            xml_table_id=wrap.get("id"),
        )
        return tab["rows"]

    def means(i, expected, ns, unit, small):
        assert [h["row_index"] for h in hits] == list(expected)
        for h in hits:
            j = h["row_index"]
            assert h["n"] == ns and h["arm_columns"] == [1, 2] and h["p_column"] == len(h["row"]) - 1
            assert h["row"] == ts[i]["rows"][j] and h["p_printed"] == expected[j]
            assert h["statistics"] == check_t(ns, h["means"], h["sd"])
            out["observations"].append(dict(h, rounding=sensitivity(h, unit, small)))

    if k == "PMC10386671":
        out["corresponding_author"] = author(
            x, "Arezoo Abasi", "[redacted - see original publication]", "Tarbiat Modares University"
        )
        rows = check_table(
            1, ["", "Wii Group (n = 10)Mean ± SD", "CL Group (n = 10)Mean ± SD", "P-value"]
        )
        assert (
            "The main outcomes" in ab and "independent sample t-test) post-intervention" in ts[1]["foot"]
        )
        assert "Between-group differences were analyzed using an independent sample t-test" in body
        means(1, {26: "0.005a", 30: "0.012a", 38: "0. 017a", 42: "0.024a"}, [10, 10], 0.01, False)
        for o, label, j in zip(
            out["observations"], ["MSEBT Anterior", "MSEBT Posteromedial", "SLHD", "SLHT"], [6, 7, 9, 10]
        ):
            assert rows[o["row_index"] - 2][0].startswith(label) and o["row"][0] == "Post-intervention"
            o["endpoint"] = rows[o["row_index"] - 2][0]
            o["separate_progression_row"] = ts[2]["rows"][j]
        assert "Progression rate" in ts[2]["caption"]
        out["scope"] = (
            "Table 2 post-treatment contrasts only. Table 3 separately reports progression. Other measures and within-arm results are distinct."
        )
    elif k == "PMC11490515":
        out["corresponding_author"] = author(
            x, "Michael Axenhus", "[redacted - see original publication]", "Karolinska Institutet"
        )
        rows = check_table(
            1,
            [
                "Outcome",
                "Standard porous coated titanium shell (n = 20)",
                "3D porous titanium acetabular implant (n = 18)",
                "Difference in % (95% CI)",
                "p-value",
            ],
        )
        assert (
            "Primary endpoint" in ts[1]["caption"]
            and "unpaired Student t-test" in body
            and "four specific periacetabular zones" in ab
        )
        assert n == "NCT01319227" and not primary(y)
        assert "2 years" in y["protocolSection"]["outcomesModule"]["primaryOutcomes"][1]["timeFrame"]
        means(1, {6: "0.615", 15: "0.187"}, [20, 18], 0.1, True)
        for o, j, diff in zip(out["observations"], [4, 12], [-0.1, -5.8]):
            assert rows[j][0] in ["Change in BMD Zone 2", "Change in BMD Zone 4"]
            m = o["means"]
            assert abs(abs(m[1] - m[0]) - abs(diff)) > 0.15 and float(o["row"][3].split()[0]) == diff
            o.update(
                endpoint=rows[j][0],
                second_minus_first=m[1] - m[0],
                printed_difference=diff,
                if_second_mean_negative=check_t(o["n"], [m[0], -m[1]], o["sd"]),
            )
        assert rows[19][3].startswith("12.0") and rows[19][4] == "< 0.001"
        out["scope"] = (
            "Zone-level arithmetic is inconsistent as printed. P reconstructions assume SD. Possible omitted minus signs and unclear dispersion prevent inference about underlying significance. Combined ten-year result favors the porous construct."
        )
    elif k == "PMC10334586":
        rows = check_table(3, ["", "PENG group, n = 29", "FICB group, n = 28", "P value"])
        assert (
            "mean ± SD" in ts[3]["foot"]
            and "independent samples t-test" in body
            and "Repeated-measures ANOVA" in body
        )
        assert "Affected side 48 h" in rows[3][0] and "quadriceps strength" in ab
        means(3, {3: "< 0.001"}, [29, 28], 0.1, False)
        out["scope"] = (
            "Secondary quadriceps strength at 48 h. Independent-arm result only. Repeated-measures ANOVA also mentioned. Pain was primary."
        )
    elif k == "PMC12921040":
        rows = check_table(2, ["Variable", "PIL Group (n = 39)", "TF Group (n = 40)", "P-value"])
        assert (
            rows[6][0] == "Quality of life"
            and "mean ± standard deviation" in ts[2]["foot"]
            and "independent samples t-test" in body
        )
        means(2, {7: "0.533", 8: "0.265"}, [39, 40], 0.01, True)
        for o in out["observations"]:
            o["if_sd_in_fractions"] = check_t(o["n"], o["means"], [v * 100 for v in o["sd"]])
        out["scope"] = (
            "Quality of life only. A fraction versus percentage scale mismatch could account for the discrepancy."
        )
    elif k == "PMC13746650":
        rows = check_table(3, ["Variables", "OBA (n = 30)", "OFA (n = 30)", "aMD (95%CI)", "P"])
        assert rows[0] == [
            "NK (POD3), %",
            "26.25 ± 9.12",
            "23.81 ± 9.85",
            "-2.44 (-7.28, 2.41)",
            "0.031",
        ]
        assert "considered exploratory" in body and "2.44% higher" in body
        assert -7.28 < 0 < 2.41 and float(rows[0][-1]) < 0.05
        assert ts[2]["rows"][0][1:3] == ["-10.12 ± 5.39", "-5.51 ± 4.89"]
        out["observations"] = [
            dict(
                row=rows[0],
                change_row=ts[2]["rows"][0],
                unadjusted_change=check_t([30, 30], [-10.12, -5.51], [5.39, 4.89]),
            )
        ]
        out["scope"] = (
            "Exploratory ANCOVA CI includes zero despite p below .05 under matching two-sided inference. No ANCOVA reconstruction. The primary change contrast is separate."
        )
    elif k == "PMC12182778":
        rows = check_table(
            1,
            [
                "Postoperative",
                "",
                "AQLB (n = 40) n",
                "AQLB (n = 40) %",
                "PENG (n = 40) n",
                "PENG (n = 40) %",
                "p-value",
            ],
        )
        assert n == "NCT05654519" and rows[0] == [
            "Quadriceps Weakness",
            "6th Hours",
            "6",
            "15",
            "0",
            "0.0",
            "0.026a",
        ]
        assert hits[0]["estimate"] == 0.06 and hits[0]["low"] == 0.3 and hits[0]["high"] == 1.1
        test = check_counts([40, 40], [6, 0])
        assert round(test["fisher"], 3) == 0.026
        out["observations"] = [dict(hits[0], row=rows[0], statistics=test)]
        out["scope"] = (
            "Secondary six-hour weakness OR outside interval. The count-based Fisher p agrees."
        )
    elif k == "PMC12287057":
        rows = check_table(
            1,
            ["Panel A. Opioid prescribing and MME use among enrolled opioid-naïve subjects (n = 78)"]
            * 4,
        )
        out["panel_headers"] = rows[0]
        assert n == "NCT04491175" and rows[0] == [
            "Metric",
            "M-Stim (n = 43)",
            "TENS (n = 35)",
            "p-value",
        ]
        assert rows[1][1:] == ["0 (0%)", "3 (8.6%)", "p = 0.086"]
        assert "39 (38.2%)" in rows[8] and "0.028–0.44" in rows[8][3] and "38/102" in ab and "2/47" in ab
        assert {h["section"] for h in hits} == {"abstract", "body"} and all(
            h["estimate"] == 0.11 and h["low"] == 0.28 and h["high"] == 0.44 for h in hits
        )
        test = check_counts([43, 35], [0, 3])
        assert round(test["fisher"], 3) == 0.086
        out["observations"] = [
            dict(
                hits[0],
                row=rows[8],
                primary=rows[1],
                primary_statistics=test,
                diary_rr=(2 / 47) / (38 / 102),
            )
        ]
        out["scope"] = (
            "Secondary diary-entry RR and counts. Table 2 uses a different lower bound and numerator. Repeated days cannot be treated as independent people."
        )
    elif k == "PMC8247421":
        rows = check_table(
            1, ["Parameter", "", "Ranibizumab 0.5 mg monthly N = 167", "Ranibizumab 0.5 mg PRN N = 166"]
        )
        assert (
            n == "NCT01775124"
            and rows[8][0] == "Comparison of PRN versus monthly"
            and rows[8][-1] == "-1.6"
            and rows[9][-1] == "(-2.95, -0.20)"
        )
        assert hits[0]["estimate"] == 1.6 and hits[0]["high"] == -0.20
        m = primary(y)[0]
        z = m["analyses"][0]
        assert [float(z[key]) for key in ["paramValue", "ciLowerLimit", "ciUpperLimit"]] == [
            -1.6,
            -2.95,
            -0.2,
        ]
        values = m["classes"][0]["categories"][0]["measurements"]
        assert [v["value"] + " (" + v["spread"] + ")" for v in values] == rows[5][2:]
        assert rows[4][2:] == ["162", "159"]
        out["observations"] = [
            dict(hits[0], arm_means=rows[5], comparison=rows[8:10], registry_analysis=z)
        ]
        out["scope"] = (
            "Abstract reports a positive difference with the negative interval. Table 2 and registry agree on the signed estimate."
        )
    assert out["observations"]
    return out


def main():
    summary = read(R / "scan_summary.json")
    corpus = lines(R / "corpus_manifest.jsonl")
    log = lines(R / "screening.jsonl")
    assert len(log) == summary["total_xmls_parsed"] == summary["total_pmcids_queried"]
    assert {a["pmcid"] for a in log} == {"PMC" + i for ids in searches().values() for i in ids}
    assert collections.Counter(a["status"] for a in log) == summary["screening"]
    idx = {a["pmcid"]: a for a in corpus}
    assert len(corpus) == len(idx) == len({a["doi"] for a in corpus}) == summary["corpus"]
    assert not excluded().intersection(a["doi"] for a in corpus)
    assert {a["pmcid"] for a in log if a["status"] == "eligible"} == idx.keys()
    assert collections.Counter(a["domain"] for a in corpus) == summary["domain_breakdown"]
    assert sum(bool(a["nct"]) for a in corpus) == summary["nct_linked_papers"]
    assert len({n for a in corpus for n in a["nct"]}) == summary["unique_nct"]
    raw = lines(R / "detector_flags.jsonl")
    assert collections.Counter(h["detector"] for h in raw) == summary["raw_detector_flags"]
    assert len({h["pmcid"] for h in raw}) == summary["raw_flagged_papers"]
    comparisons = lines(R / "registry_comparisons.jsonl")
    regs = {a["nct"] for a in comparisons}
    reg = summary["registry"]
    assert set(read(R / "registry_selection.json")) == regs | set(read(R / "registry_errors.json"))
    assert (
        len(regs) == reg["retrieved"]
        and len(regs) + len(read(R / "registry_errors.json")) == reg["queried"]
    )
    assert all(a["nct"] in idx[a["pmcid"]]["nct"] for a in comparisons)
    nprim = [len(primary(read(C / (n + ".json")))) for n in regs]
    assert (
        sum(nprim) == reg["posted_primary_measures"]
        and sum(bool(i) for i in nprim) == reg["with_posted_primary"]
    )
    assert (
        sum(h["opposite_threshold_lead"] for a in comparisons for h in a["comparisons"])
        == reg["opposite_threshold_leads"]
    )
    findings = [review(k, idx[k], [v for v in raw if v["pmcid"] == k]) for k in papers]
    save(
        R / "verified_findings.json",
        dict(
            verified_scope="Published arithmetic and reporting only. PubPeer unresolved.",
            papers=findings,
        ),
    )
    print(
        len(corpus),
        "papers,",
        len(regs),
        "registry responses,",
        len(findings),
        "retained papers. Offline checks passed.",
    )


if __name__ == "__main__":
    main()
