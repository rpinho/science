#!/usr/bin/env python3
"""
Expanded deterministic CI scanner for 2024-2026 Metabolic Audit:
Catches comma/semicolon/bracket prose CIs and separate-column table CIs.
"""
import concurrent.futures
import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from scan_audit import BASE_DIR, XML_DIR, RESULTS_DIR, clean_text, parse_table_grid, col_headers_from_thead, check_ci_impossibility

# Prose: HR/OR/RR with comma, semicolon, or brackets before 95% CI
PROSE_CI_EXPANDED = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(aHR|HR|aOR|OR|aRR|RR|IRR|PR|hazard ratio|odds ratio|risk ratio|relative risk)"
    r"\s*(?:=|of|:|,)?\s*"
    r"(\d+\.\d+)\s*[,;( \[]+\s*(?:95%\s*)?(?:CI|confidence interval)\s*[:=,]?\s*"
    r"(\d+\.\d+)\s*(?:to|-|,)\s*(\d+\.\d+)"
)

EST_ONLY_HDR = re.compile(r"^\s*(?:a?HR|a?OR|a?RR|IRR|PR|hazard ratio|odds ratio|risk ratio|relative risk)\s*$", re.IGNORECASE)
CI_ONLY_HDR = re.compile(r"^\s*(?:95%\s*CI|CI\s*\(?95%\)?|95%\s*confidence interval)\s*$", re.IGNORECASE)
NUM_ONLY = re.compile(r"^\s*(\d+\.\d+)\s*$")
CI_PAIR = re.compile(r"^\s*[\(\[]?\s*(\d+\.\d+)\s*(?:to|-|,)\s*(\d+\.\d+)\s*[\)\]]?\s*$")


def scan_one(rec):
    pmcid = rec["pmcid"]
    p = XML_DIR / f"{pmcid}.xml"
    if not p.exists():
        return []
    try:
        root = ET.parse(p).getroot()
    except Exception:
        return []

    hits = []
    # Prose
    paragraphs = []
    for ab in root.findall(".//article-meta/abstract"):
        for pel in ab.findall(".//p"):
            txt = clean_text(pel)
            if txt:
                paragraphs.append(("Abstract", txt))
    body = root.find(".//body")
    if body is not None:
        for sec in body.iter("sec"):
            t_el = sec.find("./title")
            st = clean_text(t_el) if t_el is not None else "Body"
            for pel in sec.findall("./p"):
                txt = clean_text(pel)
                if txt:
                    paragraphs.append((st, txt))

    for st, txt in paragraphs:
        for m in PROSE_CI_EXPANDED.finditer(txt):
            metric, est_s, lo_s, hi_s = m.groups()
            err = check_ci_impossibility(metric, est_s, lo_s, hi_s)
            if err:
                s0 = max(0, m.start() - 120)
                s1 = min(len(txt), m.end() + 120)
                hits.append({
                    "check": "impossible_ci",
                    "subtype": f"prose_exp_{err}",
                    "metric": metric,
                    "estimate": float(est_s),
                    "ci_low": float(lo_s),
                    "ci_high": float(hi_s),
                    "matched_text": m.group(0),
                    "section": st,
                    "context": txt[s0:s1],
                    "pmcid": pmcid,
                    "doi": rec["doi"],
                    "title": rec["title"],
                    "journal": rec["journal"],
                    "pub_year": rec["pub_year"],
                    "cited_by_count": rec["cited_by_count"],
                    "cohort": rec["cohort"],
                    "already_in_prior_list": rec.get("already_in_prior_list", False),
                })

    # Tables with adjacent EST and 95% CI columns
    for tw in root.findall(".//table-wrap"):
        label = clean_text(tw.find("./label")) if tw.find("./label") is not None else ""
        caption = clean_text(tw.find("./caption")) if tw.find("./caption") is not None else ""
        te = tw.find(".//table")
        if te is None:
            continue
        thead, tbody = parse_table_grid(te)
        if not tbody:
            continue
        ncols = max((len(r) for r in thead + tbody), default=0)
        if ncols < 3:
            continue
        hdrs = col_headers_from_thead(thead, ncols)
        for c in range(1, ncols - 1):
            h1 = hdrs[c].split("|")[-1].strip()
            h2 = hdrs[c + 1].split("|")[-1].strip()
            if EST_ONLY_HDR.match(h1) and CI_ONLY_HDR.match(h2):
                for r in tbody:
                    if c + 1 >= len(r):
                        continue
                    m1 = NUM_ONLY.match(r[c])
                    m2 = CI_PAIR.match(r[c + 1])
                    if not (m1 and m2):
                        continue
                    est_s = m1.group(1)
                    lo_s, hi_s = m2.group(1), m2.group(2)
                    err = check_ci_impossibility(h1, est_s, lo_s, hi_s)
                    if err:
                        hits.append({
                            "check": "impossible_ci",
                            "subtype": f"table_adj_{err}",
                            "metric": hdrs[c],
                            "estimate": float(est_s),
                            "ci_low": float(lo_s),
                            "ci_high": float(hi_s),
                            "matched_text": f"{r[0]} | {hdrs[c]}={r[c]} | {hdrs[c+1]}={r[c+1]}",
                            "section": f"{label}: {caption[:120]}",
                            "context": f"Row='{r[0]}' | Est='{r[c]}' | CI='{r[c+1]}'",
                            "pmcid": pmcid,
                            "doi": rec["doi"],
                            "title": rec["title"],
                            "journal": rec["journal"],
                            "pub_year": rec["pub_year"],
                            "cited_by_count": rec["cited_by_count"],
                            "cohort": rec["cohort"],
                            "already_in_prior_list": rec.get("already_in_prior_list", False),
                        })
    return hits


def main():
    records = [json.loads(l) for l in (RESULTS_DIR / "corpus_manifest.jsonl").read_text().splitlines() if l.strip()]
    downloaded = [r for r in records if r.get("xml_downloaded")]
    t0 = time.time()
    all_hits = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as ex:
        for res in ex.map(scan_one, downloaded, chunksize=25):
            all_hits.extend(res)
    out = RESULTS_DIR / "expanded_ci_candidates.jsonl"
    with out.open("w") as f:
        for h in all_hits:
            f.write(json.dumps(h) + "\n")
    print(f"[EXP CI] Found {len(all_hits)} hits across {len({h['pmcid'] for h in all_hits})} papers in {time.time()-t0:.1f}s")
    for h in all_hits:
        print(f"  [{h['pmcid']} | {h['doi']} | {h['pub_year']} | {h['journal']} | cit={h['cited_by_count']}] {h['subtype']}")
        print(f"    {h['context'][:220]}")


if __name__ == "__main__":
    main()
