#!/usr/bin/env python3
"""
Fast NCBI PMC Batch E-utilities Harvester + Forensic Table Scanner.
1) Searches NCBI PMC Open Access subset for 3,500-4,500 metabolic/GLP-1/diabetes/obesity/fasting/diet RCTs & meta-analyses.
2) Fetches full-text JATS XML in batches of 25 via efetch.fcgi (0.5-1.5s/batch!).
3) Audits every <table-wrap> for:
   - Check A: 2x2 Binary Outcome Table exact Fisher/chi2/Yates significance flips & impossible percentages
   - Check B: Continuous Mean +/- SD Outcome Table Student/Welch t-test significance flips (with SE-mislabel guard)
   - Check C: Carlisle-Stouffer Baseline Table 1 randomization failure (p < 1e-6, with SE-mislabel guard)
   - Check D: Full-text NCT extraction
Saves flagged article XMLs to raw_sources/xml/{PMCID}.xml.
"""
import json
import math
import re
import sys
import time
from pathlib import Path
from lxml import etree
import numpy as np
import requests
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"
XML_DIR = BASE_DIR / "raw_sources" / "xml"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
XML_DIR.mkdir(parents=True, exist_ok=True)

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

QUERIES = [
    (
        "glp1_rct_ma",
        '("semaglutide"[tiab] OR "tirzepatide"[tiab] OR "liraglutide"[tiab] OR "dulaglutide"[tiab] OR "exenatide"[tiab] OR "glp-1"[tiab] OR "ozempic"[tiab] OR "wegovy"[tiab] OR "mounjaro"[tiab]) '
        'AND ("randomized"[ti] OR "randomised"[ti] OR "meta-analysis"[ti] OR "randomized controlled trial"[pt] OR "clinical trial"[pt]) '
        'AND "open access"[filter] AND 2016:2026[pdat] NOT ("protocol"[ti] OR "retracted"[ti] OR "erratum"[ti] OR "corrigendum"[ti])',
        1600,
    ),
    (
        "sglt2_metformin_rct_ma",
        '("empagliflozin"[tiab] OR "dapagliflozin"[tiab] OR "canagliflozin"[tiab] OR "sglt2"[tiab] OR "metformin"[tiab]) '
        'AND ("randomized"[ti] OR "randomised"[ti] OR "meta-analysis"[ti] OR "randomized controlled trial"[pt]) '
        'AND "open access"[filter] AND 2018:2026[pdat] NOT ("protocol"[ti] OR "retracted"[ti] OR "erratum"[ti] OR "corrigendum"[ti])',
        1400,
    ),
    (
        "obesity_fasting_diet_metabolic_rct",
        '("obesity"[ti] OR "weight loss"[ti] OR "overweight"[ti] OR "intermittent fasting"[tiab] OR "time-restricted eating"[tiab] OR "ketogenic"[tiab] OR "type 2 diabetes"[ti] OR "metabolic syndrome"[ti] OR "longevity"[tiab]) '
        'AND ("randomized"[ti] OR "randomised"[ti]) '
        'AND "open access"[filter] AND 2019:2026[pdat] NOT ("protocol"[ti] OR "retracted"[ti] OR "erratum"[ti] OR "corrigendum"[ti])',
        1600,
    ),
]

NCT_RE = re.compile(r"\bNCT\d{8}\b")
N_HEADER_RE = re.compile(r"(?:\b[nN]\s*=\s*|\(\s*[nN]\s*=\s*)(\d{2,5})\b")
COUNT_PCT_RE = re.compile(r"^\s*(\d{1,5})\s*\(\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*\)\s*$")
MEAN_SD_RE = re.compile(r"^\s*([−\-+]?\d+(?:\.\d+)?)\s*(?:±|\+/-|\+\/-)\s*(\d+(?:\.\d+)?)\s*$")


def clean_text(el):
    if el is None:
        return ""
    txt = " ".join("".join(el.itertext()).split())
    return txt.replace("\u2212", "-").replace("\u2013", "-").replace("\u00a0", " ").strip()


def parse_pvalue(s):
    s = s.strip().replace(" ", "")
    if not s:
        return None
    if s.upper() in ("NS", "N.S.", "N.S"):
        return ("gt", 0.05, s)
    m = re.match(r"^([<>≤≥]=?)?(0?\.\d+|1(?:\.0+)?)(?:[eE]([+-]?\d+))?[\*†‡§a-z]?$", s)
    if not m:
        return None
    op, num, exp = m.group(1) or "=", m.group(2), m.group(3)
    val = float(num + (f"e{exp}" if exp else ""))
    if val > 1.0 or val < 0.0:
        return None
    if "<" in op or "≤" in op:
        return ("lt", val, s)
    if ">" in op or "≥" in op:
        return ("gt", val, s)
    return ("eq", val, s)


def extract_table_grid(table_el):
    rows = []
    for section in ("thead", "tbody"):
        sec = table_el.find(section)
        if sec is None:
            continue
        for tr in sec.findall("tr"):
            row = []
            for cell in tr:
                if cell.tag not in ("th", "td"):
                    continue
                txt = clean_text(cell)
                cs = int(cell.get("colspan", "1") or "1")
                row.append(txt)
                for _ in range(cs - 1):
                    row.append("")
            if row:
                rows.append((section, row))
    return rows


def analyze_table(meta, tw_el):
    label = clean_text(tw_el.find("label"))
    caption = clean_text(tw_el.find("caption"))
    cap_lower = (label + " " + caption).lower()
    is_baseline = any(k in cap_lower for k in ("baseline", "demographic", "table 1", "characteristics of", "patient characteristics", "participant characteristics"))

    table_el = tw_el.find(".//table")
    if table_el is None:
        return []

    grid = extract_table_grid(table_el)
    if len(grid) < 3:
        return []

    header_rows = [r for s, r in grid if s == "thead"]
    body_rows = [r for s, r in grid if s == "tbody"]
    if not header_rows:
        header_rows = [grid[0][1]]
        body_rows = [r for _, r in grid[1:]]
    if not body_rows:
        return []

    ncols = max(len(r) for _, r in grid)
    col_headers = [""] * ncols
    for hr in header_rows:
        for i, cell in enumerate(hr):
            if cell:
                col_headers[i] = (col_headers[i] + " " + cell).strip()

    p_cols = [
        i for i, h in enumerate(col_headers)
        if re.search(r"\bp[\s\-]*(?:value|val)?\b", h.lower())
        and not any(bad in h.lower() for bad in ("per", "placebo", "pre", "post", "group", "phase", "patient"))
    ]

    arm_cols = []
    for i, h in enumerate(col_headers):
        if i in p_cols or i == 0:
            continue
        m = N_HEADER_RE.search(h)
        if m:
            n_val = int(m.group(1))
            if 8 <= n_val <= 50000:
                arm_cols.append((i, n_val, h))

    if len(arm_cols) < 2 and body_rows:
        for br in body_rows[:2]:
            if br and re.match(r"^(n|total|no\.?\s*of\s*(patients|subjects|participants)|sample size)\b", br[0].lower()):
                cand = []
                for i in range(1, len(br)):
                    if i in p_cols:
                        continue
                    m = re.match(r"^\s*(\d{2,5})\s*$", br[i])
                    if m:
                        cand.append((i, int(m.group(1)), col_headers[i] if i < len(col_headers) else f"Col{i}"))
                if len(cand) >= 2:
                    arm_cols = cand
                    break

    arm_cols = [a for a in arm_cols if not re.search(r"\b(total|overall|all\s+patients|all\s+participants)\b", a[2].lower())]
    if len(arm_cols) != 2:
        return []

    (c1, n1, h1), (c2, n2, h2) = arm_cols[0], arm_cols[1]
    p_col = p_cols[-1] if p_cols else None

    findings = []
    carlisle_rows = []

    for row in body_rows:
        if len(row) <= max(c1, c2):
            continue
        var_name = row[0]
        v1 = row[c1]
        v2 = row[c2]
        p_parsed = parse_pvalue(row[p_col]) if (p_col is not None and p_col < len(row)) else None

        # --- CHECK A: 2x2 Binary Events ---
        m1 = COUNT_PCT_RE.match(v1)
        m2 = COUNT_PCT_RE.match(v2)
        if m1 and m2:
            k1, pct1 = int(m1.group(1)), float(m1.group(2))
            k2, pct2 = int(m2.group(1)), float(m2.group(2))
            if 0 <= k1 <= n1 and 0 <= k2 <= n2 and n1 >= 10 and n2 >= 10:
                exp_pct1 = 100.0 * k1 / n1
                exp_pct2 = 100.0 * k2 / n2
                diff1 = abs(pct1 - exp_pct1)
                diff2 = abs(pct2 - exp_pct2)
                if diff1 <= 3.0 and diff2 <= 3.0 and p_parsed is not None:
                    op, p_rep, p_raw = p_parsed
                    table_2x2 = [[k1, n1 - k1], [k2, n2 - k2]]
                    try:
                        _, p_fisher = stats.fisher_exact(table_2x2)
                    except Exception:
                        p_fisher = 1.0
                    try:
                        _, p_chi2, _, _ = stats.chi2_contingency(table_2x2, correction=False)
                        _, p_yates, _, _ = stats.chi2_contingency(table_2x2, correction=True)
                    except Exception:
                        p_chi2, p_yates = p_fisher, p_fisher

                    min_p = min(p_fisher, p_chi2, p_yates)
                    max_p = max(p_fisher, p_chi2, p_yates)

                    flip_type = None
                    if ((op == "lt" and p_rep <= 0.05) or (op == "eq" and p_rep < 0.05)) and min_p >= 0.06:
                        flip_type = "FALSE_POSITIVE_FLIP"
                    elif ((op == "gt" and p_rep >= 0.05) or (op == "eq" and p_rep >= 0.05)) and max_p <= 0.025:
                        flip_type = "FALSE_NEGATIVE_FLIP"

                    if flip_type and not is_baseline:
                        findings.append({
                            **meta,
                            "type": "binary_2x2_flip",
                            "flip_type": flip_type,
                            "table_label": label,
                            "table_caption": caption[:250],
                            "is_baseline": is_baseline,
                            "variable": var_name,
                            "arm1": {"header": h1, "k": k1, "n": n1, "pct": pct1},
                            "arm2": {"header": h2, "k": k2, "n": n2, "pct": pct2},
                            "reported_p_raw": p_raw,
                            "reported_p_val": p_rep,
                            "p_fisher": round(float(p_fisher), 6),
                            "p_chi2": round(float(p_chi2), 6),
                            "p_yates": round(float(p_yates), 6),
                        })

        # --- CHECK B & C: Continuous Mean ± SD ---
        ms1 = MEAN_SD_RE.match(v1)
        ms2 = MEAN_SD_RE.match(v2)
        if ms1 and ms2:
            mean1, sd1 = float(ms1.group(1)), float(ms1.group(2))
            mean2, sd2 = float(ms2.group(1)), float(ms2.group(2))
            if sd1 > 0 and sd2 > 0 and n1 >= 8 and n2 >= 8:
                try:
                    _, p_stud = stats.ttest_ind_from_stats(mean1, sd1, n1, mean2, sd2, n2, equal_var=True)
                    _, p_welch = stats.ttest_ind_from_stats(mean1, sd1, n1, mean2, sd2, n2, equal_var=False)
                    _, p_se_as_sd = stats.ttest_ind_from_stats(
                        mean1, sd1 * math.sqrt(n1), n1, mean2, sd2 * math.sqrt(n2), n2, equal_var=False
                    )
                except Exception:
                    continue

                if math.isnan(p_stud) or math.isnan(p_welch):
                    continue

                if is_baseline:
                    carlisle_rows.append({
                        "variable": var_name,
                        "m1": mean1, "sd1": sd1, "n1": n1,
                        "m2": mean2, "sd2": sd2, "n2": n2,
                        "p_stud": float(p_stud),
                        "p_se": float(p_se_as_sd),
                    })
                elif p_parsed is not None:
                    op, p_rep, p_raw = p_parsed
                    min_p = min(p_stud, p_welch)
                    max_p = max(p_stud, p_welch)
                    flip_type = None
                    if ((op == "lt" and p_rep <= 0.05) or (op == "eq" and p_rep < 0.05)) and min_p >= 0.15 and p_se_as_sd >= 0.15:
                        flip_type = "CONT_FALSE_POSITIVE_FLIP"
                    elif ((op == "gt" and p_rep >= 0.05) or (op == "eq" and p_rep >= 0.10)) and max_p <= 0.005 and p_se_as_sd <= 0.05:
                        flip_type = "CONT_FALSE_NEGATIVE_FLIP"

                    if flip_type:
                        findings.append({
                            **meta,
                            "type": "continuous_t_flip",
                            "flip_type": flip_type,
                            "table_label": label,
                            "table_caption": caption[:250],
                            "is_baseline": is_baseline,
                            "variable": var_name,
                            "arm1": {"header": h1, "mean": mean1, "sd": sd1, "n": n1},
                            "arm2": {"header": h2, "mean": mean2, "sd": sd2, "n": n2},
                            "reported_p_raw": p_raw,
                            "reported_p_val": p_rep,
                            "p_student": round(float(p_stud), 6),
                            "p_welch": round(float(p_welch), 6),
                            "p_if_se": round(float(p_se_as_sd), 6),
                        })

    # --- CHECK C: Carlisle-Stouffer Table 1 Baseline ---
    if is_baseline and len(carlisle_rows) >= 6:
        zs = [stats.norm.ppf(1.0 - min(max(r["p_stud"], 1e-15), 1.0 - 1e-15)) for r in carlisle_rows]
        zs_se = [stats.norm.ppf(1.0 - min(max(r["p_se"], 1e-15), 1.0 - 1e-15)) for r in carlisle_rows]
        z_comb = float(np.sum(zs) / math.sqrt(len(zs)))
        p_carlisle_two = float(2.0 * min(stats.norm.cdf(z_comb), 1.0 - stats.norm.cdf(z_comb)))
        z_comb_se = float(np.sum(zs_se) / math.sqrt(len(zs_se)))
        p_carlisle_se = float(2.0 * min(stats.norm.cdf(z_comb_se), 1.0 - stats.norm.cdf(z_comb_se)))

        if p_carlisle_two < 1e-6:
            likely_se = (z_comb > 0 and p_carlisle_se > 1e-3)
            if not likely_se:
                findings.append({
                    **meta,
                    "type": "carlisle_stouffer_t1",
                    "direction": "TOO_DIFFERENT" if z_comb > 0 else "TOO_SIMILAR",
                    "table_label": label,
                    "table_caption": caption[:250],
                    "n_vars": len(carlisle_rows),
                    "arm1": {"header": h1, "n": n1},
                    "arm2": {"header": h2, "n": n2},
                    "z_stouffer": round(z_comb, 4),
                    "p_carlisle": p_carlisle_two,
                    "p_carlisle_if_se": p_carlisle_se,
                    "rows": carlisle_rows[:25],
                })

    return findings


def extract_meta(art_el):
    pmcid = None
    pmid = None
    doi = None
    for aid in art_el.findall(".//article-meta/article-id"):
        t = aid.get("pub-id-type")
        txt = clean_text(aid)
        if t == "pmc":
            pmcid = txt if txt.startswith("PMC") else f"PMC{txt}"
        elif t == "pmid":
            pmid = txt
        elif t == "doi":
            doi = txt
    title = clean_text(art_el.find(".//article-meta/title-group/article-title"))
    journal = clean_text(art_el.find(".//journal-meta//journal-title"))
    year = clean_text(art_el.find(".//article-meta/pub-date/year"))
    return {"pmcid": pmcid, "pmid": pmid, "doi": doi, "title": title, "journal": journal, "pubYear": year}


def main():
    session = requests.Session()
    session.headers.update({"User-Agent": "OpenScienceAudit/1.0 (metabolic-rct-audit)"})

    # Step 1: Collect unique PMC IDs from NCBI esearch
    seen_ids = {}
    for track, term, retmax in QUERIES:
        r = session.get(
            ESEARCH_URL,
            params={"db": "pmc", "term": term, "retmax": retmax, "retmode": "json", "sort": "relevance"},
            timeout=30,
        )
        r.raise_for_status()
        idlist = r.json().get("esearchresult", {}).get("idlist") or []
        added = 0
        for num_id in idlist:
            if num_id not in seen_ids:
                seen_ids[num_id] = track
                added += 1
        print(f"[{track}] esearch returned {len(idlist)} IDs ({added} new, total={len(seen_ids)})", flush=True)
        time.sleep(0.4)

    all_ids = list(seen_ids.keys())
    print(f"Total unique open-access PMC RCT/MA IDs to scan: {len(all_ids)}", flush=True)

    # Step 2: Batch efetch 25 at a time
    batch_size = 25
    t0 = time.time()
    scanned = 0
    all_findings = []
    nct_records = []

    out_findings = RESULTS_DIR / "ncbi_xml_findings.jsonl"
    out_ncts = RESULTS_DIR / "ncbi_extracted_ncts.jsonl"
    out_summary = RESULTS_DIR / "ncbi_scan_summary.json"

    parser = etree.XMLParser(recover=True, huge_tree=True)

    with out_findings.open("w", encoding="utf-8") as ff, out_ncts.open("w", encoding="utf-8") as fn:
        for i in range(0, len(all_ids), batch_size):
            batch = all_ids[i:i + batch_size]
            ids_str = ",".join(batch)
            xml_bytes = None
            for attempt in range(3):
                try:
                    r = session.get(
                        EFETCH_URL,
                        params={"db": "pmc", "id": ids_str, "retmode": "xml"},
                        timeout=30,
                    )
                    if r.status_code == 200 and r.content:
                        xml_bytes = r.content
                        break
                    time.sleep(1.5 * (attempt + 1))
                except Exception:
                    time.sleep(1.5 * (attempt + 1))

            if not xml_bytes:
                continue

            try:
                root = etree.fromstring(xml_bytes, parser=parser)
            except Exception:
                continue

            articles = root.findall(".//article")
            for art in articles:
                scanned += 1
                meta = extract_meta(art)
                pmcid = meta.get("pmcid") or f"PMC_UNK_{scanned}"
                # Extract NCTs
                art_txt = " ".join(art.itertext())
                ncts = sorted(set(NCT_RE.findall(art_txt)))
                if ncts:
                    nct_rec = {**meta, "ncts": ncts}
                    nct_records.append(nct_rec)
                    fn.write(json.dumps(nct_rec, ensure_ascii=False) + "\n")

                art_findings = []
                for tw in art.findall(".//table-wrap"):
                    art_findings.extend(analyze_table(meta, tw))

                if art_findings:
                    # Save raw XML of this article
                    xml_path = XML_DIR / f"{pmcid}.xml"
                    if not xml_path.exists():
                        xml_path.write_bytes(etree.tostring(art, encoding="utf-8", xml_declaration=True))
                    for item in art_findings:
                        all_findings.append(item)
                        ff.write(json.dumps(item, ensure_ascii=False) + "\n")
                    ff.flush()

            if (i // batch_size + 1) % 10 == 0 or i + batch_size >= len(all_ids):
                elapsed = time.time() - t0
                by_type = {}
                for x in all_findings:
                    by_type[x["type"]] = by_type.get(x["type"], 0) + 1
                print(
                    f"[batch {i//batch_size + 1}/{(len(all_ids)+batch_size-1)//batch_size}] "
                    f"scanned={scanned} elapsed={elapsed:.1f}s findings={len(all_findings)} ({by_type}) nct_articles={len(nct_records)}",
                    flush=True,
                )
            time.sleep(0.35)

    summary = {
        "total_queried_ids": len(all_ids),
        "articles_scanned": scanned,
        "total_findings": len(all_findings),
        "by_type": {t: sum(1 for x in all_findings if x["type"] == t) for t in set(x["type"] for x in all_findings)},
        "unique_flagged_pmcids": len(set(x["pmcid"] for x in all_findings)),
        "articles_with_nct": len(nct_records),
        "unique_ncts": len(set(n for r in nct_records for n in r["ncts"])),
        "elapsed_sec": round(time.time() - t0, 1),
    }
    out_summary.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("NCBI SCAN SUMMARY:", json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
