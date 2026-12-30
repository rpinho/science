#!/usr/bin/env python3
"""
Fast Batched Open-Access Oncology RCT & Meta-Analysis Scanner.
Uses existing 4,000-paper manifest (results/corpus_manifest.jsonl) and fetches
full-text JATS XML in batches of 40 via NCBI PMC efetch (POST).

Detectors:
  1. CI_OUTSIDE: Reported HR/OR/RR outside its own 95% CI (or crossing 1.0 mismatch).
  2. TABLE_2X2_FLIP: Raw 2x2 counts (verified by % consistency) vs reported p-value flip across 0.05.
  3. CARLISLE_BASELINE: Table 1 continuous mean +/- SD Carlisle-Stouffer p < 1e-6 or > 1-1e-6.
  4. NCT_EXTRACT: Collects all NCT numbers for ClinicalTrials.gov v2 primary-endpoint/results audit.
"""

import json
import math
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
RES_DIR = BASE_DIR / "results"
RAW_DIR.mkdir(parents=True, exist_ok=True)
RES_DIR.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "40"))
HTTP_TIMEOUT = 45

RE_EFFECT_CI = re.compile(
    r"\b(HR|OR|RR|aHR|aOR|aRR|hazard ratio|odds ratio|risk ratio|relative risk)\b"
    r"[^0-9\n]{0,20}?"
    r"([0-9]+\.[0-9]+)\s*"
    r"(?:,?\s*95%?\s*(?:CI|confidence interval)[:\s=]*)?"
    r"[\(\[]\s*(?:95%?\s*CI[:\s=]*)?([0-9]+\.[0-9]+)\s*(?:[-–—~]|to|,)\s*([0-9]+\.[0-9]+)\s*[\)\]]",
    re.I,
)
RE_N_IN_HEADER = re.compile(r"(?:n\s*=\s*|N\s*=\s*|\(\s*n\s*=\s*)(\d{2,5})\b")
RE_COUNT_PCT = re.compile(r"^\s*(\d{1,5})\s*\(\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*\)\s*$")
RE_PVAL = re.compile(r"^\s*([<>≤≥]?)\s*(0?\.\d+)\s*\*?\s*$")
RE_MEAN_SD = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*(?:±|\+/-|\+-)\s*(\d+(?:\.\d+)?)\s*$")
RE_NCT = re.compile(r"\bNCT\d{8}\b")


def elem_text(el):
    if el is None:
        return ""
    return " ".join("".join(el.itertext()).split())


def parse_p_val(txt):
    t = txt.strip().replace(" ", "")
    if not t:
        return None
    m = RE_PVAL.match(t)
    if not m:
        return None
    op, num = m.group(1), m.group(2)
    try:
        v = float(num)
    except ValueError:
        return None
    if v < 0 or v > 1.0:
        return None
    return (op, v)


def check_ci_outside(full_text):
    hits = []
    for m in RE_EFFECT_CI.finditer(full_text):
        metric = m.group(1)
        try:
            est = float(m.group(2))
            lo = float(m.group(3))
            hi = float(m.group(4))
        except ValueError:
            continue
        if lo <= 0 or hi <= 0 or est <= 0 or lo >= hi:
            continue
        if est > 50 or hi > 200 or lo > 50:
            continue
        if est < lo - 0.015 or est > hi + 0.015:
            crosses_one = (est < 1.0 < lo) or (hi < 1.0 < est)
            ctx_start = max(0, m.start() - 120)
            ctx_end = min(len(full_text), m.end() + 120)
            hits.append({
                "detector": "CI_OUTSIDE",
                "metric": metric,
                "est": est,
                "lo": lo,
                "hi": hi,
                "crosses_one": crosses_one,
                "snippet": full_text[ctx_start:ctx_end],
            })
    return hits


def parse_table_matrix(table_el):
    rows = []
    for tr in table_el.findall(".//tr"):
        cells = []
        for c in list(tr):
            if c.tag not in ("th", "td"):
                continue
            txt = elem_text(c)
            try:
                cs = int(c.attrib.get("colspan", "1"))
            except ValueError:
                cs = 1
            cells.append(txt)
            for _ in range(max(0, cs - 1)):
                cells.append("")
        if cells:
            rows.append(cells)
    return rows


def check_tables(root, is_rct):
    hits_2x2 = []
    hits_carlisle = []

    for tw in root.findall(".//table-wrap"):
        label = elem_text(tw.find("label"))
        caption = elem_text(tw.find("caption"))
        foot = elem_text(tw.find("table-wrap-foot"))
        table_el = tw.find(".//table")
        if table_el is None:
            continue
        rows = parse_table_matrix(table_el)
        if len(rows) < 3:
            continue

        arm_ns = {}
        p_col = None
        for r in rows[:3]:
            for ci, cell in enumerate(r):
                if ci not in arm_ns:
                    mn = RE_N_IN_HEADER.search(cell)
                    if mn:
                        n_val = int(mn.group(1))
                        if 10 <= n_val <= 20000:
                            arm_ns[ci] = n_val
                if re.search(r"^\s*p[\s\-]*(?:value)?\s*$", cell, re.I):
                    p_col = ci

        arm_cols = []
        for ci in sorted(arm_ns.keys()):
            hdr_txt = " ".join(r[ci] for r in rows[:3] if ci < len(r)).lower()
            if "total" in hdr_txt or "overall" in hdr_txt or "all " in hdr_txt:
                continue
            arm_cols.append((ci, arm_ns[ci]))

        if len(arm_cols) != 2:
            continue

        (c1, n1), (c2, n2) = arm_cols

        # --- Detector 2: 2x2 Table Flip ---
        if p_col is not None:
            for r in rows[1:]:
                if max(c1, c2, p_col) >= len(r):
                    continue
                m1 = RE_COUNT_PCT.match(r[c1])
                m2 = RE_COUNT_PCT.match(r[c2])
                pv = parse_p_val(r[p_col])
                if not (m1 and m2 and pv):
                    continue
                k1, pct1 = int(m1.group(1)), float(m1.group(2))
                k2, pct2 = int(m2.group(1)), float(m2.group(2))
                if k1 > n1 or k2 > n2:
                    continue
                exp_pct1 = 100.0 * k1 / n1
                exp_pct2 = 100.0 * k2 / n2
                if abs(exp_pct1 - pct1) > 1.5 or abs(exp_pct2 - pct2) > 1.5:
                    continue

                table2x2 = [[k1, n1 - k1], [k2, n2 - k2]]
                try:
                    _, p_fisher = stats.fisher_exact(table2x2)
                    _, p_chi2, _, _ = stats.chi2_contingency(table2x2, correction=False)
                    _, p_yates, _, _ = stats.chi2_contingency(table2x2, correction=True)
                except Exception:
                    continue

                op, rep_p = pv
                min_p = min(p_fisher, p_chi2)
                max_p = max(p_fisher, p_chi2, p_yates)

                flip_type = None
                if (op in ("", "<", "≤") and rep_p < 0.05) and min_p > 0.12:
                    flip_type = "CLAIMED_SIG_ACTUALLY_NULL"
                elif (op in ("", ">", "≥") and rep_p > 0.12) and max_p < 0.01:
                    flip_type = "CLAIMED_NULL_ACTUALLY_SIG"

                if flip_type:
                    hits_2x2.append({
                        "detector": "TABLE_2X2_FLIP",
                        "flip_type": flip_type,
                        "table_label": label,
                        "caption": caption[:200],
                        "row_label": r[0][:120],
                        "k1": k1, "n1": n1, "pct1": pct1,
                        "k2": k2, "n2": n2, "pct2": pct2,
                        "reported_p": f"{op}{rep_p}",
                        "p_fisher": round(float(p_fisher), 6),
                        "p_chi2": round(float(p_chi2), 6),
                        "p_yates": round(float(p_yates), 6),
                    })

        # --- Detector 3: Carlisle-Stouffer Baseline Table ---
        if is_rct and re.search(r"baseline|characteristic|demographic|table\s*1\b", (label + " " + caption), re.I):
            all_meta = (caption + " " + foot + " " + " ".join(" ".join(r) for r in rows[:2])).lower()
            if re.search(r"\bsem\b|standard error|±\s*se\b", all_meta):
                continue
            p_vals = []
            var_rows = []
            for r in rows[1:]:
                if max(c1, c2) >= len(r):
                    continue
                if re.search(r"\b(sem|se|iqr|median|range)\b", r[0], re.I):
                    continue
                m1 = RE_MEAN_SD.match(r[c1])
                m2 = RE_MEAN_SD.match(r[c2])
                if not (m1 and m2):
                    continue
                mu1, sd1 = float(m1.group(1)), float(m1.group(2))
                mu2, sd2 = float(m2.group(1)), float(m2.group(2))
                if sd1 <= 0 or sd2 <= 0:
                    continue
                se = math.sqrt((sd1 * sd1) / n1 + (sd2 * sd2) / n2)
                if se <= 0:
                    continue
                t_stat = abs(mu1 - mu2) / se
                df = n1 + n2 - 2
                p_two = float(2.0 * stats.t.sf(t_stat, df))
                p_two = min(max(p_two, 1e-15), 1.0 - 1e-15)
                p_vals.append(p_two)
                var_rows.append({
                    "var": r[0][:80],
                    "mu1": mu1, "sd1": sd1, "n1": n1,
                    "mu2": mu2, "sd2": sd2, "n2": n2,
                    "p": round(p_two, 6),
                })

            if len(p_vals) >= 4:
                zs = [stats.norm.ppf(p) for p in p_vals]
                z_comb = float(sum(zs) / math.sqrt(len(zs)))
                p_carlisle = float(stats.norm.cdf(z_comb))
                if p_carlisle < 1e-6 or p_carlisle > (1.0 - 1e-6):
                    hits_carlisle.append({
                        "detector": "CARLISLE_BASELINE",
                        "table_label": label,
                        "caption": caption[:200],
                        "k_vars": len(p_vals),
                        "z_stouffer": round(z_comb, 4),
                        "p_carlisle": p_carlisle,
                        "direction": "EXTREME_IMBALANCE" if p_carlisle < 1e-6 else "EXTREME_SIMILARITY",
                        "vars": var_rows,
                    })

    return hits_2x2, hits_carlisle


def analyze_article(art_el, rec_map):
    pmcid = None
    for aid in art_el.findall(".//article-meta/article-id"):
        if aid.attrib.get("pub-id-type") in ("pmc", "pmcid"):
            val = (aid.text or "").strip()
            if val:
                pmcid = val if val.startswith("PMC") else f"PMC{val}"
                break
    if not pmcid or pmcid not in rec_map:
        return None
    rec = rec_map[pmcid]

    abs_el = art_el.find(".//abstract")
    body_el = art_el.find(".//body")
    if body_el is None:
        return None  # Publisher restricted full-text XML in PMC

    abs_txt = elem_text(abs_el)
    body_txt = elem_text(body_el)
    full_text = abs_txt + "\n" + body_txt

    is_rct = bool(
        re.search(r"\brandomi[sz]ed\b", rec["title"] + " " + abs_txt, re.I)
        and not re.search(r"\bmeta-analysis\b", rec["title"], re.I)
    )

    xml_str = ET.tostring(art_el, encoding="unicode")
    ncts = sorted(set(RE_NCT.findall(xml_str)))

    ci_hits = check_ci_outside(full_text)
    t2x2_hits, carlisle_hits = check_tables(art_el, is_rct)
    all_hits = ci_hits + t2x2_hits + carlisle_hits

    if all_hits:
        (RAW_DIR / f"{pmcid}.xml").write_text(xml_str, encoding="utf-8")

    return {
        "pmcid": pmcid,
        "doi": rec["doi"],
        "pmid": rec["pmid"],
        "title": rec["title"],
        "journal": rec["journal"],
        "year": rec["year"],
        "is_rct": is_rct,
        "ncts": ncts,
        "hits": all_hits,
    }


def main():
    t0 = time.time()
    manifest_path = RES_DIR / "corpus_manifest.jsonl"
    records = [json.loads(line) for line in manifest_path.read_text().splitlines() if line.strip()]
    rec_map = {r["pmcid"]: r for r in records}
    pmcids = [r["pmcid"] for r in records]
    print(f"[batch-scan] Loaded {len(pmcids)} PMCIDs from manifest", flush=True)

    hits_path = RES_DIR / "scanner_hits.jsonl"
    nct_path = RES_DIR / "nct_links.jsonl"
    summary_path = RES_DIR / "scan_summary.json"

    session = requests.Session()
    session.headers["User-Agent"] = "OncologyRCTAudit/1.0 (open-science)"

    ok_count = 0
    no_body = 0
    batch_errs = 0
    ci_count = 0
    t2x2_count = 0
    carlisle_count = 0
    nct_papers = 0

    with hits_path.open("w") as hf, nct_path.open("w") as nf:
        for start in range(0, len(pmcids), BATCH_SIZE):
            chunk = pmcids[start : start + BATCH_SIZE]
            ids_str = ",".join(chunk)
            xml_bytes = None
            for attempt in range(3):
                try:
                    r = session.post(
                        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
                        data={"db": "pmc", "retmode": "xml", "id": ids_str},
                        timeout=HTTP_TIMEOUT,
                    )
                    if r.status_code == 200 and r.content.strip().startswith(b"<"):
                        xml_bytes = r.content
                        break
                    time.sleep(1.5 * (attempt + 1))
                except Exception as e:
                    print(f"[batch {start}] attempt {attempt} err: {e}", flush=True)
                    time.sleep(2 * (attempt + 1))

            if not xml_bytes:
                batch_errs += 1
                continue

            try:
                root = ET.fromstring(xml_bytes)
            except Exception as e:
                print(f"[batch {start}] XML parse err: {e}", flush=True)
                batch_errs += 1
                continue

            articles = root.findall(".//article")
            for art in articles:
                res = analyze_article(art, rec_map)
                if res is None:
                    no_body += 1
                    continue
                ok_count += 1
                if res["ncts"]:
                    nct_papers += 1
                    nf.write(json.dumps({
                        "pmcid": res["pmcid"],
                        "doi": res["doi"],
                        "pmid": res["pmid"],
                        "title": res["title"],
                        "journal": res["journal"],
                        "year": res["year"],
                        "is_rct": res["is_rct"],
                        "ncts": res["ncts"],
                    }) + "\n")
                if res["hits"]:
                    for h in res["hits"]:
                        if h["detector"] == "CI_OUTSIDE":
                            ci_count += 1
                        elif h["detector"] == "TABLE_2X2_FLIP":
                            t2x2_count += 1
                        elif h["detector"] == "CARLISLE_BASELINE":
                            carlisle_count += 1
                    hf.write(json.dumps(res) + "\n")
            hf.flush()
            nf.flush()

            done = min(start + BATCH_SIZE, len(pmcids))
            if done % 200 == 0 or done == len(pmcids):
                print(
                    f"[scan] {done}/{len(pmcids)} ({time.time()-t0:.1f}s) "
                    f"ok_ft={ok_count} no_body={no_body} CI={ci_count} "
                    f"2x2={t2x2_count} Carlisle={carlisle_count} NCT={nct_papers}",
                    flush=True,
                )
            time.sleep(0.35)  # Polite NCBI rate limit

    summary = {
        "total_manifest": len(pmcids),
        "scanned_fulltext_ok": ok_count,
        "no_fulltext_body": no_body,
        "batch_errors": batch_errs,
        "ci_outside_hits": ci_count,
        "table_2x2_flip_hits": t2x2_count,
        "carlisle_hits": carlisle_count,
        "papers_with_nct": nct_papers,
        "elapsed_sec": round(time.time() - t0, 1),
    }
    summary_path.write_text(json.dumps(summary, indent=2))
    print(f"[done] {json.dumps(summary)}", flush=True)


if __name__ == "__main__":
    main()
