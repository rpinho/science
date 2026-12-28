#!/usr/bin/env python3
"""
High-speed, zero-false-positive JATS XML forensic scanner using NCBI PMC efetch batching (30 papers/req).
Fixes applied from pilot audit:
  - Handles thousands commas in test statistics (e.g. F(1,518) = 1,917 -> 1917.0)
  - Negative lookahead on decimal p-values so scientific notation (2.7 × 10^-6 or 2.2e-16) is NEVER truncated
  - Handles Unicode superscripts (10⁻⁵) and <sup> scientific notation
  - Filters out synonymous table column pairs (TPR/Recall, Sensitivity/TPR)
  - Saves exact primary article XML to raw_sources/{pmcid}.xml for EVERY high-severity flagged paper
"""
import concurrent.futures
import json
import math
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
META_PATH = BASE / "results" / "corpus_metadata.json"
RAW_DIR = BASE / "raw_sources"
RAW_DIR.mkdir(parents=True, exist_ok=True)

ADJ_KEYWORDS = re.compile(
    r"\b(bonferroni|fdr|holm|tukey|dunn|benjamini|hochberg|adjust\w*|correct\w*|"
    r"padj|p_adj|p-adj|q-val\w*|sidak|scheffe|games-howell|permut\w*|bootstrap\w*|"
    r"satterthwaite|kenward|geisser|huynh|feldt|welch|mixed[- ]effect|lmer|glmer|lmm)\b",
    re.I,
)
ONE_TAIL_KW = re.compile(r"\b(one[- ]tail\w*|one[- ]sid\w*|directional)\b", re.I)

SUP_MAP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
RE_UNI_SUP = re.compile(r"([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)")

SYNONYM_HEADERS = {
    frozenset(("tpr", "recall")),
    frozenset(("tpr", "sensitivity")),
    frozenset(("recall", "sensitivity")),
    frozenset(("ppv", "precision")),
    frozenset(("tnr", "specificity")),
}

def normalize_text(s: str) -> str:
    s = s.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace("\xa0", " ").replace("\u2009", " ").replace("\u202f", " ").replace("\u200b", "")
    def repl_sup(m):
        return f"^{m.group(1).translate(SUP_MAP)}"
    s = RE_UNI_SUP.sub(repl_sup, s)
    s = re.sub(r"\s+", " ", s)
    return s

def elem_to_text(elem) -> str:
    parts = []
    def walk(node):
        tag = node.tag.split("}")[-1] if isinstance(node.tag, str) else ""
        if tag in ("ref-list", "back", "table-wrap-foot", "tex-math", "mml:math", "math"):
            return
        if tag == "sup":
            inner = "".join(node.itertext()).strip()
            inner_norm = inner.replace("\u2212", "-").replace("\u2013", "-").strip()
            prev = "".join(parts[-2:]) if parts else ""
            if re.search(r"10\s*$", prev):
                parts.append(f"^{inner_norm}")
            elif inner_norm == "2" and re.search(r"[χΧXx]\s*$", prev):
                parts.append("2")
            else:
                parts.append(f"^{inner_norm}")
            if node.tail:
                parts.append(node.tail)
            return
        if tag == "sub":
            inner = "".join(node.itertext()).strip()
            prev = "".join(parts[-2:]) if parts else ""
            if re.search(r"(?:\b[tFrz]|χ2|X2)\s*$", prev) and re.match(r"^\d+(\.\d+)?(\s*,\s*\d+(\.\d+)?)?$", inner):
                parts.append(f"({inner})")
            else:
                parts.append(f"_{inner}")
            if node.tail:
                parts.append(node.tail)
            return
        if node.text:
            parts.append(node.text)
        for child in node:
            walk(child)
        if tag in ("p", "sec", "title", "caption", "tr", "td", "th", "abstract"):
            parts.append(" ")
        if node.tail:
            parts.append(node.tail)
    walk(elem)
    return normalize_text("".join(parts))

def parse_num(num_str: str) -> float:
    return float(num_str.replace(",", "").strip())

def count_decimals(num_str: str) -> int:
    s = num_str.replace(",", "").strip()
    return len(s.split(".")[1]) if "." in s else 0

def parse_p_value(p_str: str):
    s = p_str.strip()
    m = re.match(r"^(\d+(?:\.\d+)?)\s*[×xX\*]\s*10\^([+-]?\d+)$", s)
    if m:
        val = float(m.group(1)) * (10.0 ** int(m.group(2)))
        dec = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
        return val, max(6, abs(int(m.group(2))) + dec)
    m = re.match(r"^10\^([+-]?\d+)$", s)
    if m:
        exp = int(m.group(1))
        return 10.0 ** exp, max(6, abs(exp))
    m = re.match(r"^(\d+(?:\.\d+)?)[eE]([+-]?\d+)$", s)
    if m:
        return float(s), max(6, abs(int(m.group(2))) + 2)
    m = re.match(r"^(\d*\.?\d+)$", s)
    if m:
        val = float(s)
        dec = len(s.split(".")[1]) if "." in s else 0
        return val, dec
    return None, 0

# Stat value supporting thousands commas (e.g., 1,917 or 1,917.4)
STAT_NUM = r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
DF_NUM = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
# P-value with negative lookahead so scientific notation is NEVER truncated
P_NUM = (
    r"(?:"
    r"\d+(?:\.\d+)?\s*[×xX\*]\s*10\^[+-]?\d+"
    r"|10\^[+-]?\d+"
    r"|\d+(?:\.\d+)?[eE][+-]?\d+"
    r"|(?:0?\.\d+|\d+\.\d+)(?!\s*[×xX\*]\s*10|\s*[eE][+-]?\d)"
    r")"
)
SEP_TO_P = rf"[,;]\s*(?:[^,;()\.]{{1,30}}[,;]\s*)?[pP]\s*([=<>≤≥])\s*({P_NUM})"

RE_T = re.compile(
    rf"(?<![A-Za-z0-9_])t\s*\(\s*({DF_NUM})\s*\)\s*=\s*({STAT_NUM})\s*{SEP_TO_P}"
)
RE_T_DF = re.compile(
    rf"(?<![A-Za-z0-9_])t\s*=\s*({STAT_NUM})\s*[,;]\s*d\.?f\.?\s*=\s*({DF_NUM})\s*[,;]\s*[pP]\s*([=<>≤≥])\s*({P_NUM})"
)
RE_F = re.compile(
    rf"(?<![A-Za-z0-9_])F\s*\(\s*({DF_NUM})\s*,\s*({DF_NUM})\s*\)\s*=\s*({STAT_NUM})\s*{SEP_TO_P}"
)
RE_CHI2 = re.compile(
    rf"(?<![A-Za-z0-9_])(?:χ2|Χ2|chi2|χ\^2|Χ\^2|X2|X\^2)\s*\(\s*({DF_NUM})(?:\s*,\s*[Nn]\s*=\s*\d+)?\s*\)\s*=\s*({STAT_NUM})\s*{SEP_TO_P}"
)
RE_CHI2_DF = re.compile(
    rf"(?<![A-Za-z0-9_])(?:χ2|Χ2|chi2|χ\^2|Χ\^2|X2|X\^2)\s*=\s*({STAT_NUM})\s*[,;]\s*d\.?f\.?\s*=\s*({DF_NUM})\s*[,;]\s*[pP]\s*([=<>≤≥])\s*({P_NUM})"
)
RE_R = re.compile(
    rf"(?<![A-Za-z0-9_])r\s*\(\s*({DF_NUM})\s*\)\s*=\s*([+-]?\d*\.?\d+)\s*{SEP_TO_P}"
)
RE_Z = re.compile(
    rf"(?<![A-Za-z0-9_])[zZ]\s*=\s*([+-]?\d+\.\d+)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*({P_NUM})"
)

RE_PCT = re.compile(
    r"(?<![A-Za-z0-9/\.\-])(\d{1,5})\s*(?:/|of|out of)\s*(\d{1,5})\s*\(\s*(\d{1,3}(?:\.\d{1,2})?)\s*%\s*\)"
)

def calc_p_bounds(stat_type, df1, df2, val, dec):
    eps = 0.5 * (10.0 ** (-dec))
    lo = val - eps
    hi = val + eps
    if stat_type == "t":
        p_ex = float(2.0 * stats.t.sf(abs(val), df1))
        max_abs = max(abs(lo), abs(hi))
        min_abs = 0.0 if (lo <= 0 <= hi) else min(abs(lo), abs(hi))
        p_min = float(2.0 * stats.t.sf(max_abs, df1))
        p_max = float(2.0 * stats.t.sf(min_abs, df1))
        return p_ex, p_min, p_max, p_min / 2.0, p_max / 2.0
    elif stat_type == "F":
        if val < 0:
            return None, None, None, None, None
        p_ex = float(stats.f.sf(val, df1, df2))
        p_min = float(stats.f.sf(max(0.0, hi), df1, df2))
        p_max = float(stats.f.sf(max(0.0, lo), df1, df2))
        return p_ex, p_min, p_max, p_min, p_max
    elif stat_type == "chi2":
        if val < 0:
            return None, None, None, None, None
        p_ex = float(stats.chi2.sf(val, df1))
        p_min = float(stats.chi2.sf(max(0.0, hi), df1))
        p_max = float(stats.chi2.sf(max(0.0, lo), df1))
        return p_ex, p_min, p_max, p_min, p_max
    elif stat_type == "r":
        if abs(val) > 1.0 or df1 < 1:
            return None, None, None, None, None
        def r_to_p(rv):
            rv = max(-0.999999999, min(0.999999999, rv))
            tval = abs(rv) * math.sqrt(df1 / (1.0 - rv * rv))
            return float(2.0 * stats.t.sf(tval, df1))
        p_ex = r_to_p(val)
        max_abs = min(0.999999999, max(abs(lo), abs(hi)))
        min_abs = 0.0 if (lo <= 0 <= hi) else min(abs(lo), abs(hi))
        p_min = r_to_p(max_abs)
        p_max = r_to_p(min_abs)
        return p_ex, p_min, p_max, p_min / 2.0, p_max / 2.0
    elif stat_type == "z":
        p_ex = float(2.0 * stats.norm.sf(abs(val)))
        max_abs = max(abs(lo), abs(hi))
        min_abs = 0.0 if (lo <= 0 <= hi) else min(abs(lo), abs(hi))
        p_min = float(2.0 * stats.norm.sf(max_abs))
        p_max = float(2.0 * stats.norm.sf(min_abs))
        return p_ex, p_min, p_max, p_min / 2.0, p_max / 2.0
    return None, None, None, None, None

def scan_statcheck(text: str):
    findings = []
    total_tests = 0
    seen_spans = set()

    def eval_match(stat_type, df1, df2, val_s, p_op, p_s, match_obj):
        nonlocal total_tests
        span = (match_obj.start(), match_obj.end())
        if span in seen_spans:
            return
        seen_spans.add(span)

        val = parse_num(val_s)
        dec = count_decimals(val_s)
        rep_p, p_dec = parse_p_value(p_s)
        if rep_p is None:
            return
        if df1 is not None and df1 <= 0:
            return
        if df2 is not None and df2 <= 0:
            return

        # Double-check trailing characters after match for unparsed scientific notation (e.g., " × 10")
        tail_after = text[match_obj.end() : match_obj.end() + 12]
        if re.match(r"^\s*(?:[×xX\*]\s*10|[eE][+-]?\d)", tail_after):
            return

        start = max(0, match_obj.start() - 180)
        end = min(len(text), match_obj.end() + 180)
        ctx = text[start:end]

        if stat_type == "z":
            pre = text[max(0, match_obj.start() - 40):match_obj.start()]
            if re.search(r"\b[xy]\s*=", pre, re.I) or re.search(r"redshift|mni|talairach|coord|altitude|depth", ctx, re.I):
                return

        total_tests += 1

        if rep_p > 1.0 or rep_p < 0.0:
            findings.append({
                "check": "IMPOSSIBLE_STAT",
                "stat_type": stat_type,
                "df1": df1, "df2": df2, "stat_val": val,
                "p_op": p_op, "rep_p": rep_p, "recalc_p_2t": None,
                "raw_match": match_obj.group(0), "context": ctx,
                "reason": f"Reported p-value {rep_p} outside [0, 1]",
            })
            return
        if stat_type == "r" and abs(val) > 1.0:
            findings.append({
                "check": "IMPOSSIBLE_STAT",
                "stat_type": stat_type,
                "df1": df1, "df2": df2, "stat_val": val,
                "p_op": p_op, "rep_p": rep_p, "recalc_p_2t": None,
                "raw_match": match_obj.group(0), "context": ctx,
                "reason": f"Reported Pearson |r| = {abs(val)} > 1.0",
            })
            return
        if stat_type in ("F", "chi2") and val < 0:
            findings.append({
                "check": "IMPOSSIBLE_STAT",
                "stat_type": stat_type,
                "df1": df1, "df2": df2, "stat_val": val,
                "p_op": p_op, "rep_p": rep_p, "recalc_p_2t": None,
                "raw_match": match_obj.group(0), "context": ctx,
                "reason": f"Negative {stat_type} statistic ({val})",
            })
            return

        p_ex, p_2t_min, p_2t_max, p_1t_min, p_1t_max = calc_p_bounds(stat_type, df1, df2, val, dec)
        if p_ex is None or math.isnan(p_ex):
            return

        rep_sig = (p_op in ("=", "<", "≤") and rep_p < 0.05) or (p_op == "<" and rep_p == 0.05)
        rep_nonsig = (p_op in ("=", ">", "≥") and rep_p > 0.05) or (p_op == ">" and rep_p == 0.05)

        if rep_sig and p_2t_min >= 0.05 and (p_ex - rep_p) >= 0.015:
            one_tail_explains = (p_1t_min < 0.05) and (stat_type in ("t", "r", "z"))
            mentions_one_tail = bool(ONE_TAIL_KW.search(ctx))
            if one_tail_explains and mentions_one_tail:
                return
            findings.append({
                "check": "GROSS_SIG_TO_NONSIG",
                "stat_type": stat_type,
                "df1": df1, "df2": df2, "stat_val": val,
                "p_op": p_op, "rep_p": rep_p,
                "recalc_p_2t": round(p_ex, 6),
                "recalc_p_2t_min": round(p_2t_min, 6),
                "recalc_p_1t_min": round(p_1t_min, 6),
                "even_one_tailed_nonsig": bool(p_1t_min >= 0.05),
                "raw_match": match_obj.group(0),
                "context": ctx,
            })
        elif rep_nonsig and p_2t_max < 0.05 and (rep_p - p_ex) >= 0.015:
            if ADJ_KEYWORDS.search(ctx):
                return
            findings.append({
                "check": "GROSS_NONSIG_TO_SIG",
                "stat_type": stat_type,
                "df1": df1, "df2": df2, "stat_val": val,
                "p_op": p_op, "rep_p": rep_p,
                "recalc_p_2t": round(p_ex, 6),
                "recalc_p_2t_max": round(p_2t_max, 6),
                "raw_match": match_obj.group(0),
                "context": ctx,
            })

    for m in RE_T.finditer(text):
        eval_match("t", parse_num(m.group(1)), None, m.group(2), m.group(3), m.group(4), m)
    for m in RE_T_DF.finditer(text):
        eval_match("t", parse_num(m.group(2)), None, m.group(1), m.group(3), m.group(4), m)
    for m in RE_F.finditer(text):
        eval_match("F", parse_num(m.group(1)), parse_num(m.group(2)), m.group(3), m.group(4), m.group(5), m)
    for m in RE_CHI2.finditer(text):
        eval_match("chi2", parse_num(m.group(1)), None, m.group(2), m.group(3), m.group(4), m)
    for m in RE_CHI2_DF.finditer(text):
        eval_match("chi2", parse_num(m.group(2)), None, m.group(1), m.group(3), m.group(4), m)
    for m in RE_R.finditer(text):
        eval_match("r", parse_num(m.group(1)), None, m.group(2), m.group(3), m.group(4), m)
    for m in RE_Z.finditer(text):
        eval_match("z", None, None, m.group(1), m.group(2), m.group(3), m)

    return total_tests, findings

def scan_percentages(text: str):
    findings = []
    for m in RE_PCT.finditer(text):
        k = int(m.group(1))
        n = int(m.group(2))
        pct = float(m.group(3))
        if n < 5 or k == 0 or k > n:
            continue
        if 1900 <= n <= 2030 and k <= 31:
            continue
        start = max(0, m.start() - 120)
        end = min(len(text), m.end() + 120)
        ctx = text[start:end]
        if re.search(r"\b(v/v|w/v|w/w|ratio|dilution|mg/ml|mM|µM|bp|kb|Mb|aa|exon|intron|chr\d)\b", ctx, re.I):
            continue
        expected = 100.0 * k / n
        diff = abs(expected - pct)
        if diff >= 2.0:
            findings.append({
                "check": "IMPOSSIBLE_PERCENTAGE",
                "k": k, "n": n, "reported_pct": pct,
                "expected_pct": round(expected, 2),
                "abs_diff_pp": round(diff, 2),
                "raw_match": m.group(0),
                "context": ctx,
            })
    return findings

def scan_tables(root):
    findings = []
    num_re = re.compile(r"^[+-]?\d+\.\d+$")
    for tw in root.iter():
        tag = tw.tag.split("}")[-1] if isinstance(tw.tag, str) else ""
        if tag != "table-wrap":
            continue
        tid = tw.attrib.get("id", "table")
        rows = []
        for tr in tw.iter():
            t = tr.tag.split("}")[-1] if isinstance(tr.tag, str) else ""
            if t == "tr":
                cells = []
                for cell in tr:
                    ct = cell.tag.split("}")[-1] if isinstance(cell.tag, str) else ""
                    if ct in ("td", "th"):
                        cells.append(normalize_text("".join(cell.itertext())).strip())
                if cells:
                    rows.append(cells)
        if len(rows) < 7:
            continue
        ncols = max(len(r) for r in rows)
        if ncols < 3:
            continue
        cols = []
        for c in range(ncols):
            col_vals = [r[c] if c < len(r) else "" for r in rows[1:]]
            dec_vals = [v for v in col_vals if num_re.match(v)]
            cols.append((rows[0][c] if c < len(rows[0]) else f"col_{c}", col_vals, dec_vals))
        for i in range(ncols):
            h1, vals1, dec1 = cols[i]
            if len(dec1) < 6 or len(set(dec1)) < 4:
                continue
            for j in range(i + 1, ncols):
                h2, vals2, dec2 = cols[j]
                if len(dec2) < 6:
                    continue
                if frozenset((h1.lower().strip(), h2.lower().strip())) in SYNONYM_HEADERS:
                    continue
                if vals1 == vals2:
                    findings.append({
                        "check": "DUPLICATED_TABLE_COLUMN",
                        "table_id": tid,
                        "col_i": i, "col_j": j,
                        "header_i": h1, "header_j": h2,
                        "n_numeric_cells": len(dec1),
                        "sample_values": dec1[:6],
                    })
                    break
    return findings

def extract_pmcid_from_article(art):
    for aid in art.findall(".//article-meta/article-id"):
        tp = aid.attrib.get("pub-id-type", "")
        if tp in ("pmc", "pmcid"):
            val = (aid.text or "").strip()
            if val and not val.startswith("PMC"):
                val = "PMC" + val
            return val
    return None

def analyze_article_elem(art, rec):
    pmcid = rec["pmcid"]
    text_chunks = []
    for node in art.iter():
        tag = node.tag.split("}")[-1] if isinstance(node.tag, str) else ""
        if tag in ("abstract", "body"):
            text_chunks.append(elem_to_text(node))
    full_text = " ".join(text_chunks)
    if len(full_text) < 500:
        return {"pmcid": pmcid, "journal": rec["journal"], "status": "NO_BODY_TEXT"}

    n_tests, stat_findings = scan_statcheck(full_text)
    pct_findings = scan_percentages(full_text)
    tbl_findings = scan_tables(art)

    all_findings = stat_findings + pct_findings + tbl_findings
    high_sev = [
        f for f in all_findings
        if (f["check"] == "GROSS_SIG_TO_NONSIG" and f.get("even_one_tailed_nonsig"))
        or f["check"] in ("IMPOSSIBLE_STAT", "DUPLICATED_TABLE_COLUMN")
        or (f["check"] == "IMPOSSIBLE_PERCENTAGE" and f["abs_diff_pp"] >= 5.0)
    ]
    if high_sev:
        (RAW_DIR / f"{pmcid}.xml").write_bytes(ET.tostring(art, encoding="utf-8"))

    return {
        "pmcid": pmcid,
        "doi": rec["doi"],
        "journal": rec["journal"],
        "pub_year": rec["pub_year"],
        "pub_date": rec["pub_date"],
        "title": rec["title"],
        "cited_by": rec["cited_by"],
        "status": "OK",
        "n_stat_tests": n_tests,
        "findings": all_findings,
    }

def process_batch(batch_recs):
    rec_by_pmc = {r["pmcid"]: r for r in batch_recs}
    ids = ",".join(r["pmcid"].replace("PMC", "") for r in batch_recs)
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={ids}&retmode=xml"
    xml_bytes = None
    for attempt in range(4):
        try:
            r = requests.get(
                url,
                headers={"User-Agent": "JournalForensicsAudit/1.0", "Accept-Encoding": "gzip, deflate"},
                timeout=45,
            )
            if r.status_code == 200 and r.content:
                xml_bytes = r.content
                break
            elif r.status_code == 429:
                time.sleep(2.5 * (attempt + 1))
            else:
                time.sleep(1.5 * (attempt + 1))
        except Exception:
            time.sleep(2.0 * (attempt + 1))
    if not xml_bytes:
        return [{"pmcid": r["pmcid"], "journal": r["journal"], "status": "FETCH_FAIL"} for r in batch_recs]
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return [{"pmcid": r["pmcid"], "journal": r["journal"], "status": "XML_PARSE_FAIL"} for r in batch_recs]

    out = []
    seen = set()
    for art in root.findall(".//article"):
        pmcid = extract_pmcid_from_article(art)
        if pmcid and pmcid in rec_by_pmc:
            seen.add(pmcid)
            out.append(analyze_article_elem(art, rec_by_pmc[pmcid]))
    for pmcid, rec in rec_by_pmc.items():
        if pmcid not in seen:
            out.append({"pmcid": pmcid, "journal": rec["journal"], "status": "MISSING_IN_BATCH"})
    return out

def main():
    meta = json.loads(META_PATH.read_text())
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else len(meta)
    meta = meta[:limit]
    BATCH = 30
    batches = [meta[i : i + BATCH] for i in range(0, len(meta), BATCH)]
    print(f"Scanning {len(meta)} papers in {len(batches)} NCBI efetch batches (batch={BATCH}, workers=3)...", flush=True)
    t0 = time.time()
    results = []
    ok_count = 0
    tot_tests = 0
    strict_sig2nonsig = 0
    any_flag = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(process_batch, b) for b in batches]
        for b_idx, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            batch_res = fut.result()
            results.extend(batch_res)
            for res in batch_res:
                if res.get("status") == "OK":
                    ok_count += 1
                    tot_tests += res.get("n_stat_tests", 0)
                    flds = res.get("findings", [])
                    if flds:
                        any_flag += 1
                    if any(f["check"] == "GROSS_SIG_TO_NONSIG" and f.get("even_one_tailed_nonsig") for f in flds):
                        strict_sig2nonsig += 1
            if b_idx % 20 == 0 or b_idx == len(batches):
                elapsed = time.time() - t0
                rate = len(results) / max(0.1, elapsed)
                print(
                    f"  [batch {b_idx:3d}/{len(batches)} | {len(results):5d}/{len(meta)}] "
                    f"ok={ok_count} tests={tot_tests} strict_sig2nonsig_papers={strict_sig2nonsig} "
                    f"any_flag={any_flag} ({elapsed:.1f}s, {rate:.1f} p/s)",
                    flush=True,
                )

    out_path = BASE / "results" / "raw_scan_results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"DONE in {time.time() - t0:.1f}s -> {out_path}", flush=True)

if __name__ == "__main__":
    main()
