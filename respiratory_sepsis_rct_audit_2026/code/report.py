"""Render the audit summary from the verified records."""

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "results"


def read(name):
    return json.loads((OUT / (name + ".json")).read_text())


def link(c):
    return f"[{c['doi']}](https://doi.org/{c['doi']})"


def main():
    s = read("scan_summary")
    c = read("ctgov_summary")
    v = read("validation")
    r = read("verified_findings")["reports"]
    checks = read("integrity")
    assert s["scanned"] == v["papers"] and v["replayed_hits"] == sum(s["hits"].values())
    assert not any(x["errors"] or x["alerts"] for x in checks)
    assert len(r) == 16 and sum(x["level"] == 3 for x in r) == 2
    assert c["verified_registry_discrepancies"] == 0
    a = s["search"]
    b = c["by_study"]
    t = s["tests"]
    out = [
        f"""# Respiratory, sepsis and infectious disease trial audit
Factory 101 · Wave 2 · Lane 7 · Publication years 2018–2026

Three abstract-highlighted comparisons in two papers change from significant to nonsignificant at 0.05 under all three unadjusted tests. None was established as a formally designated primary endpoint. The checks concern the consistency of the reported numbers. Patient-level data were unavailable. These results do not establish which source value should change or whether the treatments differ.

## Screening and coverage

| Stage | Count |
|---|---:|
| Europe PMC rows across {len(read("queries"))} searches, including duplicates | {a["retrieved"]:,} |
| Unique PMC records requested | {a["queued"]:,} |
| JATS records screened | {s["screened"]:,} |
| Excluded after XML retrieval | {sum(s["excluded"].values()):,} |
| Unique reports scanned | {s["scanned"]:,} |
| Indexed as randomized controlled trials | {v["indexed_as_rct"]:,} |
| Tables inspected / two-arm tables | {t["tables"]:,} / {t["two_arm_tables"]:,} |
| Table contrasts / prose contrasts / intervals | {t["table_comparisons"]:,} / {t["inline_comparisons"]:,} / {t["ci_checked"]:,} |
| Table flags / prose flags / interval flags | {s["hits"]["TABLE_2X2_FLIP"]} / {s["hits"]["INLINE_2X2_FLIP"]} / {s["hits"]["CI_OUTSIDE"]} |
| Reports flagged by numerical screens | {s["papers_flagged"]} |
| Reports with an NCT identifier / article–study links | {s["with_nct"]:,} / {s["nct_links"]:,} |
| Reports with 1–3 identifiers / selected reports | {s["with_1_to_3"]:,} / {c["selected"]:,} |

The final corpus is {s["target"] - s["scanned"]} below the midpoint and within the requested 4,200–4,800 range. PMC7617818 could not be retrieved. XML exclusions included {s["excluded"]["abstract"]} abstract matches, {s["excluded"]["full_text"]:,} full-text matches and {s["excluded"]["additional_immunization_terms"]} additional immunization-related exclusions. The metadata screen separately excluded {a["title_exclusion"]} title matches and {a["prior"]} prior DOI matches. All accepted records passed the text exclusions and had no overlap with the {s["prior_dois"]:,} prior DOIs.

The unit is a publication. Several publications can describe one trial. Selection used Europe PMC journal metadata, JATS article type, subject terms and trial indexing or allocation evidence. The review restored {s["reviewed_inclusions"]} records with [specific allocation passages](../code/reviewed_inclusions.json). The scope includes randomized comparisons of mechanical ventilation settings during surgery. Peer review and eligibility were inferred from metadata and text across the corpus. Some ancillary analyses or classification errors may remain. Only machine-readable text and tables were scanned. The counts cannot estimate prevalence across all trials.

## Level 3 · abstract-highlighted results

Odds ratios use the first arm divided by the second. Intervals use the log-Wald method. Fisher tests use two-sided probability ordering. Both chi-square tests use one degree of freedom. Values in the tables are rounded. [Full precision, source rows and quotations](verified_findings.json) are available for each finding.
"""
    ]
    for x in r[:2]:
        z = x["citation"]
        contacts = ", ".join(u["name"] + " (" + ", ".join(u["emails"]) + ")" for u in z["correspondence"])
        title_clean = z["title"].replace("\u2014", " - ")
        out.append(f"""### {title_clean}

{", ".join(z["authors"])}. *{z["journal"]}* ({z["year"]}). {link(z)} · [PMID {z["pmid"]}](https://pubmed.ncbi.nlm.nih.gov/{z["pmid"]}/) · [{z["pmcid"]}]({z["source"]}) · [Local XML](../raw_sources/{z["pmcid"]}.xml)

Correspondence: {contacts}

{x["scope"]} {x["context"]}
""")
        if x.get("component_rows"):
            out.append(
                "Table 6 combines cured and effective cases. The totals are 4 + 11 in the control group and 11 + 9 in the observation group.\n"
            )
        else:
            out.append(
                "First weaning failure and tracheotomy triggered the screen. The same table also contained two abstract results and weaning success. Those three met the 0.05 reversal criterion on review. Their Pearson p values fell below the automated 0.12 threshold. VAP denotes ventilator-associated pneumonia.\n"
            )
        rows = x["comparisons"]
        hdr = rows[0]["headers"]
        out.extend(
            [
                f"| {rows[0]['table']} | Level | {hdr[1]} | {hdr[2]} | Printed χ² / p | Fisher p | Pearson χ² / p | Yates χ² / p | OR (95% CI) |",
                "|---|---:|---|---|---|---:|---|---|---|",
            ]
        )
        for d in rows:
            w = d["statistics"]
            lo, hi = w["OR_Wald95"]
            out.append(
                f"| {' | '.join([d['cells'][0], str(d.get('level', 3)), *d['cells'][1:3]])} | {d['printed_chi2'].split()[-1]} / {d['printed_p']} | {w['fisher']:.6f} | {w['pearson_chi2']:.6f} / {w['pearson']:.6f} | {w['yates_chi2']:.6f} / {w['yates']:.6f} | {w['OR']:.4f} ({lo:.4f}–{hi:.4f}) |"
            )
        out.append("")
    out.extend(
        [
            "## Level 2 · fourteen additional reports",
            "",
            "The first three rows report secondary significance changes. One further report has conflicting numerators. The remaining ten contain estimates outside their stated intervals. An adjusted model cannot be recovered from its reported bounds alone.",
            "",
            "| DOI | Comparison | Reported and recalculated values | Interpretation |",
            "|---|---|---|---|",
        ]
    )
    for x in r[2:]:
        if "printed" in x:
            pt, lo, hi = x["printed"]
            number = f"{pt:g} ({lo:g}–{hi:g})"
            if "crude_RR" in x:
                number += f". Crude RR {x['crude_RR']:.4f}"
        elif "prose_percent" in x:
            number = f"Prose prints 138/147 with 25.9% (138/147 would be {x['prose_percent']:.2f}%). Table 38/147 (25.9%). Pearson p = 0.170"
        else:
            y = x["comparisons"][0]
            k, n, j, m = y["counts"]
            q = y["statistics"]
            number = f"{k}/{n} vs {j}/{m}. Printed p {y['printed_p'].rstrip('c')}. Fisher {q['fisher']:.5f}, Pearson {q['pearson']:.5f}, Yates {q['yates']:.5f}"
        out.append(f"| {link(x['citation'])} | {x['scope']} | {number} | {x['context']} |")
    out.append(f"""
## Registry review and publication status

The selection score adds publication year and the base-two logarithm of the estimated sample size from the abstract. Among {c["links"]:,} selected links, {c["unique_studies"]:,} distinct records were requested. {b["unavailable"]} returned HTTP 404. Of the remainder, {b["no_results"]:,} had no posted results, {b["missing_primary_analyses"]} lacked one or more primary analyses, {b["missing_p"]} lacked a p value and {b["not_all_ge_0.10"]} failed the threshold. All posted primary p values met or exceeded 0.10 for {b["all_ge_0.10"]} studies linked to {c["papers_with_null_record"]} papers. The abstract screen identified {c["candidate_links"]} candidates including {c["explicit_primary_links"]} with explicit primary wording. No significant primary claim was verified for the same randomized contrast, endpoint, population and time point. An identifier can refer to another trial. Missing results remain unassessed.

Crossref work and update lookups, PubMed summaries and linked notices, and PubPeer returned no alerts for the {len(checks)} reviewed papers at retrieval. Later updates and unindexed notices remain possible. [Status records](integrity.json) include retrieval timestamps. [Review decisions](adjudications.json) explain candidate exclusions.

## Reproduction

From the project root run `python3 code/reproduce_all.py` to parse the retained primary sources and rebuild the findings offline. Run `python3 code/test_audit.py` for detector tests. The separate `code/validate_corpus.py` replays the corpus against the full cache. SciPy accelerates large contingency tables. The original exclusion list lives in the parent directory. The XML files are individual JATS article elements serialized from the batched responses. To follow the naming restriction, eight titles and one registry outcome label in derived files use […] and carry an abridgement flag. The source records retain their original scientific wording. Run `python3 code/report.py` after verification to regenerate this report.

The original workflow runs `code/harvest_and_scan.py`, `code/audit_ctgov.py`, then `code/check_integrity.py`. These reuse cached responses when available. See [queries](queries.json), [screening ledger](screening.jsonl), [manifest](corpus_manifest.jsonl), [numerical flags](scanner_hits.jsonl), [registry screening](ctgov_summary.json), and [validation](validation.json).
""")
    (OUT / "audit_report.md").write_text("\n".join(out))


if __name__ == "__main__":
    main()
