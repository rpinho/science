#!/usr/bin/env python3
"""
Deterministic 2024-2026 Cancer & Oncology Publication Integrity Audit Scanner (v2).
Improvements over v1:
  - True 2D rowspan/colspan occupancy grid for JATS <thead> and <tbody> (eliminates header-shift false positives)
  - Supports (), [], semicolon, comma, 'to', en-dash, hyphen for HR/OR/RR/IRR/SHR 95% CIs
  - Adds CI-vs-P-value contradiction check (both text & tables)
  - Broadens statcheck to handle both 't(df) = x, p = y' and 't = x, df = d, p = y', plus chi2/F/r/z
  - Adds mutually exclusive Sex (Male + Female) sum check against column N and 100%
  - Scans 2,000 top-journal 2024-2026 oncology OA articles via NCBI batch efetch (timeout=30s)
"""

import json
import math
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from lxml import etree
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
RESULTS_DIR = BASE_DIR / "results"
RAW_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

TARGET_JOURNALS = [
    "Nature",
    "Nat Med",
    "Lancet",
    "Lancet Oncol",
    "JAMA",
    "JAMA Oncol",
    "BMJ",
    "Cell",
    "Cancer Cell",
    "Proc Natl Acad Sci U S A",
    "eLife",
    "PLoS Med",
    "Sci Adv",
    "J Clin Oncol",
    "Ann Oncol",
    "Nat Cancer",
]


def fetch_article_list(max_articles: int = 2000) -> List[Dict[str, Any]]:
    j_clause = " OR ".join([f'JOURNAL:"{j}"' for j in TARGET_JOURNALS])
    topic = '("breast cancer" OR "lung cancer" OR "colorectal cancer" OR "prostate cancer" OR oncology)'
    query = (
        f"OPEN_ACCESS:Y AND FIRST_PDATE:[2024-01-01 TO 2026-12-31] "
        f"AND ({j_clause}) AND {topic} "
        f'NOT (PUB_TYPE:"Published Erratum" OR PUB_TYPE:"Retraction of Publication" OR PUB_TYPE:"Editorial" OR PUB_TYPE:"Letter" OR PUB_TYPE:"Comment")'
    )
    articles: List[Dict[str, Any]] = []
    seen = set()
    cursor = "*"
    while len(articles) < max_articles:
        r = requests.get(
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            params={
                "query": query,
                "format": "json",
                "pageSize": 500,
                "cursorMark": cursor,
                "resultType": "lite",
                "sort": "CITED desc",
            },
            headers={"User-Agent": "OpenScienceAudit/2.0"},
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
        results = data.get("resultList", {}).get("result", [])
        if not results:
            break
        for item in results:
            pmcid = item.get("pmcid")
            if not pmcid or pmcid in seen:
                continue
            seen.add(pmcid)
            articles.append(
                {
                    "pmcid": pmcid,
                    "pmid": item.get("pmid"),
                    "doi": item.get("doi"),
                    "title": item.get("title", ""),
                    "journal": item.get("journalTitle", ""),
                    "pubYear": item.get("pubYear"),
                    "firstPublicationDate": item.get("firstPublicationDate"),
                    "citedByCount": item.get("citedByCount", 0),
                }
            )
            if len(articles) >= max_articles:
                break
        next_cursor = data.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
    return articles


def clean_text(s: str) -> str:
    if not s:
        return ""
    s = (
        s.replace("\u2212", "-")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2010", "-")
        .replace("\u00a0", " ")
        .replace("\u2009", " ")
        .replace("\u202f", " ")
    )
    return re.sub(r"\s+", " ", s).strip()


def elem_text(el: Optional[etree._Element]) -> str:
    if el is None:
        return ""
    return clean_text("".join(el.itertext()))


# ---------------------------------------------------------------------------
# CHECK 1: statcheck exact p-value recomputation
# ---------------------------------------------------------------------------
RE_P = r"[pP]\s*(?P<pop>=|<|>|<=|>=|≤|≥)\s*(?P<pval>0?\.\d+(?:[eE][+-]?\d+)?|\d+(?:\.\d+)?\s*[×xX]\s*10\s*\^?\s*-?\d+)"

STAT_PATTERNS = [
    ("t", re.compile(r"(?<![A-Za-z0-9_])t\s*\(\s*(?P<df>\d+(?:\.\d+)?)\s*\)\s*=\s*(?P<val>-?\d+(?:\.\d+)?)\s*[,;]\s*" + RE_P)),
    ("t", re.compile(r"(?<![A-Za-z0-9_])t\s*=\s*(?P<val>-?\d+(?:\.\d+)?)\s*[,;]\s*df\s*=\s*(?P<df>\d+(?:\.\d+)?)\s*[,;]\s*" + RE_P, re.I)),
    ("F", re.compile(r"(?<![A-Za-z0-9_])F\s*\(\s*(?P<df1>\d+(?:\.\d+)?)\s*,\s*(?P<df2>\d+(?:\.\d+)?)\s*\)\s*=\s*(?P<val>\d+(?:\.\d+)?)\s*[,;]\s*" + RE_P)),
    ("r", re.compile(r"(?<![A-Za-z0-9_])r\s*\(\s*(?P<df>\d+)\s*\)\s*=\s*(?P<val>-?0?\.\d+)\s*[,;]\s*" + RE_P)),
    ("chi2", re.compile(r"(?:χ2|chi2|chi-square|χ\s*2)\s*\(\s*(?:df\s*=\s*)?(?P<df>\d+(?:\.\d+)?)(?:\s*,\s*[nN]\s*=\s*\d+)?\s*\)\s*=\s*(?P<val>\d+(?:\.\d+)?)\s*[,;]\s*" + RE_P, re.I)),
    ("chi2", re.compile(r"(?:χ2|chi2|χ\s*2)\s*=\s*(?P<val>\d+(?:\.\d+)?)\s*[,;]\s*df\s*=\s*(?P<df>\d+(?:\.\d+)?)\s*[,;]\s*" + RE_P, re.I)),
    ("z", re.compile(r"(?<![A-Za-z0-9_])[zZ]\s*=\s*(?P<val>-?\d+(?:\.\d+)?)\s*[,;]\s*" + RE_P)),
]


def parse_pval(s: str) -> Optional[float]:
    s = s.strip().replace(" ", "")
    m = re.match(r"^(\d+(?:\.\d+)?)[×xX]10\^?(-?\d+)$", s)
    if m:
        return float(m.group(1)) * (10.0 ** int(m.group(2)))
    try:
        return float(s)
    except ValueError:
        return None


def check_statcheck(text: str) -> List[Dict[str, Any]]:
    findings = []
    seen = set()
    for stype, pat in STAT_PATTERNS:
        for m in pat.finditer(text):
            key = (m.start(), m.end())
            if key in seen:
                continue
            seen.add(key)
            pop = m.group("pop")
            pval = parse_pval(m.group("pval"))
            if pval is None or pval < 0 or pval > 1:
                continue
            try:
                if stype == "t":
                    df = float(m.group("df"))
                    val = float(m.group("val"))
                    if df <= 0:
                        continue
                    p_calc = float(2.0 * stats.t.sf(abs(val), df))
                elif stype == "F":
                    df1, df2, val = float(m.group("df1")), float(m.group("df2")), float(m.group("val"))
                    if df1 <= 0 or df2 <= 0 or val < 0:
                        continue
                    p_calc = float(stats.f.sf(val, df1, df2))
                elif stype == "r":
                    df, val = float(m.group("df")), float(m.group("val"))
                    if df <= 0 or abs(val) >= 1.0:
                        continue
                    t_val = val * math.sqrt(df / (1.0 - val * val))
                    p_calc = float(2.0 * stats.t.sf(abs(t_val), df))
                elif stype == "chi2":
                    df, val = float(m.group("df")), float(m.group("val"))
                    if df <= 0 or val < 0:
                        continue
                    p_calc = float(stats.chi2.sf(val, df))
                elif stype == "z":
                    val = float(m.group("val"))
                    p_calc = float(2.0 * stats.norm.sf(abs(val)))
                else:
                    continue
            except Exception:
                continue

            if math.isnan(p_calc):
                continue

            rep_sig = (pop in ("<", "<=", "≤") and pval <= 0.05) or (pop == "=" and pval < 0.05)
            rep_nonsig = (pop in (">", ">=", "≥") and pval >= 0.05) or (pop == "=" and pval > 0.05)

            decision_error = False
            one_tailed_explains = False
            p_1t = p_calc / 2.0

            if rep_sig and p_calc > 0.055:
                ratio = p_calc / max(pval, 1e-12)
                if ratio >= 2.0 or (p_calc > 0.06 and pval < 0.045):
                    decision_error = True
                    if (pop == "=" and abs(p_1t - pval) < 0.005) or (pop in ("<", "<=", "≤") and p_1t < pval):
                        one_tailed_explains = True
            elif rep_nonsig and p_calc < 0.045:
                ratio = pval / max(p_calc, 1e-12)
                if ratio >= 2.0 or (pval > 0.06 and p_calc < 0.04):
                    decision_error = True

            gross_num = False
            if pop == "=" and abs(p_calc - pval) >= 0.05 and max(p_calc, pval) / max(min(p_calc, pval), 1e-12) >= 5.0:
                if abs(p_1t - pval) >= 0.03:
                    gross_num = True

            if (decision_error and not one_tailed_explains) or gross_num:
                start = max(0, m.start() - 140)
                end = min(len(text), m.end() + 140)
                findings.append(
                    {
                        "check": "statcheck",
                        "subtype": "decision_error" if decision_error else "gross_p_mismatch",
                        "stat_type": stype,
                        "matched": m.group(0),
                        "reported_op": pop,
                        "reported_p": pval,
                        "computed_p_2tailed": round(p_calc, 6),
                        "computed_p_1tailed": round(p_1t, 6),
                        "decision_error": decision_error,
                        "context": text[start:end],
                    }
                )
    return findings


# ---------------------------------------------------------------------------
# CHECK 2: Impossible Hazard Ratio / Odds Ratio / Relative Risk 95% CIs
# ---------------------------------------------------------------------------
# Handles: HR = 0.72 (95% CI 0.55-0.94), HR, 0.72; 95% CI, 0.55-0.94, HR 0.72 [0.55, 0.94], etc.
RE_RATIO_CI = re.compile(
    r"\b(?P<metric>aHR|HR|aOR|OR|aRR|RR|IRR|SHR|hazard ratio|odds ratio|relative risk)\b"
    r"\s*(?:=|:|,|of)?\s*(?P<est>\d+\.\d+)\s*"
    r"(?:[,;]?\s*[\(\[]\s*(?:95%\s*CI\s*[:,=]?\s*)?|[,;]\s*95%\s*CI\s*[:,=]?\s*)"
    r"(?P<lo>\d+\.\d+)\s*(?:-|to|,)\s*(?P<hi>\d+\.\d+)\s*[\)\]]?"
    r"(?:\s*[,;]\s*[pP]\s*(?P<pop>=|<|>|<=|>=|≤|≥)\s*(?P<pval>0?\.\d+))?",
    re.IGNORECASE,
)

RE_CELL_CI = re.compile(
    r"^(?P<est>\d+\.\d+)\s*[\(\[]\s*(?P<lo>\d+\.\d+)\s*(?:-|to|,)\s*(?P<hi>\d+\.\d+)\s*[\)\]]$"
)


def evaluate_ratio_ci(
    metric: str,
    est: float,
    lo: float,
    hi: float,
    matched: str,
    context: str,
    source: str,
    pop: Optional[str] = None,
    pval: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    if est <= 0 or lo < 0 or hi <= 0:
        return None
    if est > 500 or hi > 1000 or lo > 500:
        return None
    # Inverted bounds
    if lo > hi + 0.015:
        return {
            "check": "impossible_ci",
            "subtype": "inverted_ci_bounds",
            "metric": metric,
            "est": est,
            "lo": lo,
            "hi": hi,
            "matched": matched,
            "source": source,
            "context": context,
        }
    # Point estimate strictly outside its own 95% CI
    if est < lo - 0.015 or est > hi + 0.015:
        return {
            "check": "impossible_ci",
            "subtype": "point_outside_ci",
            "metric": metric,
            "est": est,
            "lo": lo,
            "hi": hi,
            "matched": matched,
            "source": source,
            "context": context,
        }
    # CI vs P-value contradiction (only when pval is explicitly reported right alongside 95% CI)
    if pval is not None and lo > 0 and hi > lo:
        # Check if 1.0 is clearly excluded by 95% CI yet p > 0.08
        excludes_one = (lo >= 1.05) or (hi <= 0.95)
        includes_one_widely = (lo <= 0.90) and (hi >= 1.10)
        if excludes_one and ((pop == "=" and pval >= 0.08) or (pop in (">", ">=", "≥") and pval >= 0.05)):
            return {
                "check": "impossible_ci",
                "subtype": "ci_excludes_1_but_p_nonsig",
                "metric": metric,
                "est": est,
                "lo": lo,
                "hi": hi,
                "reported_p": f"{pop}{pval}",
                "matched": matched,
                "source": source,
                "context": context,
            }
        if includes_one_widely and ((pop == "=" and pval <= 0.01) or (pop in ("<", "<=", "≤") and pval <= 0.01)):
            return {
                "check": "impossible_ci",
                "subtype": "ci_includes_1_but_p_sig",
                "metric": metric,
                "est": est,
                "lo": lo,
                "hi": hi,
                "reported_p": f"{pop}{pval}",
                "matched": matched,
                "source": source,
                "context": context,
            }
    return None


def check_ratio_cis_text(text: str) -> List[Dict[str, Any]]:
    findings = []
    for m in RE_RATIO_CI.finditer(text):
        try:
            est = float(m.group("est"))
            lo = float(m.group("lo"))
            hi = float(m.group("hi"))
            pop = m.group("pop")
            pval = float(m.group("pval")) if m.group("pval") else None
        except ValueError:
            continue
        start = max(0, m.start() - 140)
        end = min(len(text), m.end() + 140)
        res = evaluate_ratio_ci(m.group("metric"), est, lo, hi, m.group(0), text[start:end], "body_text", pop, pval)
        if res:
            findings.append(res)
    return findings


# ---------------------------------------------------------------------------
# CHECK 3 & 2b & 4: True 2D JATS Table Grid Parser
# ---------------------------------------------------------------------------
RE_HEADER_N = re.compile(r"(?:\b[nN]\s*=\s*|\bTotal\s*=\s*)(\d[\d,]*)")
RE_COUNT_PCT = re.compile(r"^(\d[\d,]*)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)$")
RE_MEAN_SD = re.compile(r"^(\d+\.\d{2})\s*(?:±|\+/-)\s*(\d+\.\d+)$")


def parse_section_grid(rows: List[etree._Element]) -> List[List[str]]:
    """Build an accurate 2D grid resolving rowspan and colspan."""
    grid: Dict[Tuple[int, int], str] = {}
    max_col = 0
    for r_idx, tr in enumerate(rows):
        c_idx = 0
        for cell in tr:
            if cell.tag not in ("th", "td"):
                continue
            while (r_idx, c_idx) in grid:
                c_idx += 1
            rspan = max(1, int(cell.get("rowspan", "1") or "1"))
            cspan = max(1, int(cell.get("colspan", "1") or "1"))
            txt = elem_text(cell)
            for dr in range(rspan):
                for dc in range(cspan):
                    grid[(r_idx + dr, c_idx + dc)] = txt
            c_idx += cspan
            if c_idx > max_col:
                max_col = c_idx
    out = []
    for r_idx in range(len(rows)):
        out.append([grid.get((r_idx, c), "") for c in range(max_col)])
    return out


def parse_int_num(s: str) -> int:
    return int(s.replace(",", ""))


def grim_possible(mean: float, n: int, decimals: int = 2) -> bool:
    if n <= 0:
        return True
    tol = 0.5 * (10 ** (-decimals)) + 1e-9
    return math.ceil((mean - tol) * n) <= math.floor((mean + tol) * n)


def check_tables(root: etree._Element) -> List[Dict[str, Any]]:
    findings = []
    for tw in root.xpath(".//table-wrap"):
        tid = tw.get("id", "")
        label = elem_text(tw.find("label")) or tid
        caption = elem_text(tw.find("caption"))
        table = tw.find(".//table")
        if table is None:
            continue
        thead = table.find("thead")
        tbody = table.find("tbody")
        if tbody is None:
            continue

        h_rows = thead.findall("tr") if thead is not None else []
        b_rows = tbody.findall("tr")
        if not b_rows:
            continue

        h_grid = parse_section_grid(h_rows) if h_rows else []
        b_grid = parse_section_grid(b_rows)
        if not b_grid:
            continue
        n_cols = max(len(h_grid[0]) if h_grid else 0, len(b_grid[0]))

        # Combine header cells per column (deduplicating repeated spanned text)
        col_headers: Dict[int, str] = {}
        col_leaf: Dict[int, str] = {}
        for c in range(n_cols):
            parts = []
            for r in range(len(h_grid)):
                val = h_grid[r][c] if c < len(h_grid[r]) else ""
                if val and (not parts or parts[-1] != val):
                    parts.append(val)
            col_headers[c] = " | ".join(parts)
            col_leaf[c] = parts[-1] if parts else ""

        # Identify column N (ONLY from leaf header, and reject if multiple N= or if number has spaces like '66 912')
        col_n: Dict[int, int] = {}
        col_is_ratio: Dict[int, str] = {}
        for c in range(1, n_cols):
            leaf = col_leaf.get(c, "")
            full_h = col_headers.get(c, "")
            # Reject space-separated thousands like "n = 66 912"
            if re.search(r"[nN]\s*=\s*\d+\s+\d+", leaf):
                continue
            ns = RE_HEADER_N.findall(leaf)
            if len(ns) == 1:
                try:
                    n_val = parse_int_num(ns[0])
                    if n_val >= 5:
                        col_n[c] = n_val
                except ValueError:
                    pass
            if re.search(r"\b(HR|aHR|OR|aOR|RR|aRR|IRR|SHR|hazard ratio|odds ratio|relative risk)\b", full_h, re.I) and re.search(
                r"95%\s*CI|CI", full_h, re.I
            ):
                col_is_ratio[c] = full_h

        # Also track Male/Female rows for mutually exclusive sex sum check
        sex_rows: Dict[str, List[str]] = {}

        for r_idx, row in enumerate(b_grid):
            if len(row) < 2:
                continue
            row_label = row[0]
            rl_low = row_label.lower().strip()
            if rl_low in ("male", "male, n (%)", "male, no. (%)", "men", "men, n (%)", "men, no. (%)"):
                sex_rows["male"] = row
            elif rl_low in ("female", "female, n (%)", "female, no. (%)", "women", "women, n (%)", "women, no. (%)"):
                sex_rows["female"] = row

            for c in range(1, len(row)):
                ctxt = row[c]
                if not ctxt:
                    continue

                # 2b: Ratio CI in table cells
                if c in col_is_ratio:
                    m_ci = RE_CELL_CI.match(ctxt)
                    if m_ci:
                        est, lo, hi = float(m_ci.group("est")), float(m_ci.group("lo")), float(m_ci.group("hi"))
                        res = evaluate_ratio_ci(
                            col_is_ratio[c],
                            est,
                            lo,
                            hi,
                            ctxt,
                            f"{label} | Row: {row_label} | Col: {col_is_ratio[c]} | Cell: {ctxt}",
                            "table_cell",
                        )
                        if res:
                            res["table_label"] = label
                            res["row_label"] = row_label
                            findings.append(res)

                # 3a: Count (pct%) vs column N
                if c in col_n:
                    n_val = col_n[c]
                    m_cp = RE_COUNT_PCT.match(ctxt)
                    if m_cp:
                        if re.search(
                            r"median|mean|iqr|sd|range|months|years|days|weeks|score|index|bmi|size|diameter|dose|level|rate per|person-years|events per|py|incidence|follow-up",
                            row_label + " " + col_headers.get(c, ""),
                            re.I,
                        ):
                            continue
                        cnt = parse_int_num(m_cp.group(1))
                        pct = float(m_cp.group(2))
                        has_pct_signal = "%" in ctxt or bool(re.search(r"%|no\.\s*\(%\)|n\s*\(%\)", col_headers.get(c, "") + " " + row_label, re.I))

                        # Strictly impossible pct > 100
                        if pct > 100.05 and cnt <= n_val and has_pct_signal:
                            findings.append(
                                {
                                    "check": "table_impossible_pct",
                                    "subtype": "pct_over_100",
                                    "table_label": label,
                                    "row_label": row_label,
                                    "col_header": col_headers.get(c, ""),
                                    "col_N": n_val,
                                    "cell": ctxt,
                                    "count": cnt,
                                    "pct": pct,
                                    "caption": caption[:200],
                                }
                            )
                        # Subgroup count > col_N (strictly impossible)
                        elif cnt > n_val and 0.0 < pct <= 100.0 and has_pct_signal:
                            findings.append(
                                {
                                    "check": "table_impossible_count",
                                    "subtype": "count_exceeds_N",
                                    "table_label": label,
                                    "row_label": row_label,
                                    "col_header": col_headers.get(c, ""),
                                    "col_N": n_val,
                                    "cell": ctxt,
                                    "count": cnt,
                                    "pct": pct,
                                    "caption": caption[:200],
                                }
                            )
                        # Implied denominator strictly > col_N by >= 15% and >= 5, AND pct differs by >= 5 percentage points
                        elif cnt >= 10 and 2.0 <= pct <= 99.0 and has_pct_signal:
                            implied_n = cnt / (pct / 100.0)
                            expected_pct = 100.0 * cnt / n_val
                            if implied_n > n_val * 1.15 + 5 and abs(expected_pct - pct) >= 5.0:
                                findings.append(
                                    {
                                        "check": "table_impossible_pct",
                                        "subtype": "implied_denom_exceeds_N",
                                        "table_label": label,
                                        "row_label": row_label,
                                        "col_header": col_headers.get(c, ""),
                                        "col_N": n_val,
                                        "cell": ctxt,
                                        "count": cnt,
                                        "pct": pct,
                                        "expected_pct_if_N": round(expected_pct, 2),
                                        "implied_N": round(implied_n, 1),
                                        "caption": caption[:200],
                                    }
                                )

        # 3b: Mutually exclusive Male + Female sum check
        if "male" in sex_rows and "female" in sex_rows:
            mrow, frow = sex_rows["male"], sex_rows["female"]
            for c in range(1, min(len(mrow), len(frow))):
                if c not in col_n:
                    continue
                mm = RE_COUNT_PCT.match(mrow[c])
                fm = RE_COUNT_PCT.match(frow[c])
                if mm and fm:
                    mc, mp = parse_int_num(mm.group(1)), float(mm.group(2))
                    fc, fp = parse_int_num(fm.group(1)), float(fm.group(2))
                    n_val = col_n[c]
                    if mc + fc > n_val + 1 or (mp + fp > 102.5):
                        findings.append(
                            {
                                "check": "table_impossible_sum",
                                "subtype": "sex_sum_exceeds_N_or_100pct",
                                "table_label": label,
                                "col_header": col_headers.get(c, ""),
                                "col_N": n_val,
                                "male_cell": mrow[c],
                                "female_cell": frow[c],
                                "sum_count": mc + fc,
                                "sum_pct": round(mp + fp, 2),
                                "caption": caption[:200],
                            }
                        )
    return findings


def scan_xml_element(art: Dict[str, Any], root: etree._Element) -> Dict[str, Any]:
    pmcid = art["pmcid"]
    article_type = root.get("article-type", "")
    body = root.find(".//body")
    abstract = root.find(".//abstract")
    parts = []
    if abstract is not None:
        parts.append(elem_text(abstract))
    if body is not None:
        for p in body.xpath(".//p[not(ancestor::table-wrap)]"):
            parts.append(elem_text(p))
    full_text = "\n".join(parts)

    findings = []
    findings.extend(check_statcheck(full_text))
    findings.extend(check_ratio_cis_text(full_text))
    findings.extend(check_tables(root))

    if findings:
        xml_path = RAW_DIR / f"{pmcid}.xml"
        xml_path.write_bytes(etree.tostring(root, encoding="utf-8", xml_declaration=True))

    return {
        "pmcid": pmcid,
        "pmid": art.get("pmid"),
        "doi": art.get("doi"),
        "title": art.get("title"),
        "journal": art.get("journal"),
        "pubYear": art.get("pubYear"),
        "firstPublicationDate": art.get("firstPublicationDate"),
        "citedByCount": art.get("citedByCount"),
        "article_type": article_type,
        "status": "ok",
        "finding_count": len(findings),
        "findings": findings,
    }


def extract_pmcid_from_article(art_el: etree._Element) -> Optional[str]:
    for aid in art_el.xpath(".//article-meta/article-id[@pub-id-type='pmc' or @pub-id-type='pmcid']"):
        val = (aid.text or "").strip()
        if val:
            return val if val.startswith("PMC") else f"PMC{val}"
    return None


def fetch_batch_ncbi(batch: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    by_id = {a["pmcid"]: a for a in batch}
    ids_str = ",".join(by_id.keys())
    out = []
    seen = set()
    try:
        r = requests.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
            params={"db": "pmc", "id": ids_str, "retmode": "xml"},
            headers={"User-Agent": "OpenScienceAudit/2.0"},
            timeout=30,
        )
        if r.status_code != 200:
            return [{"pmcid": a["pmcid"], "journal": a["journal"], "doi": a["doi"], "pubYear": a["pubYear"], "status": f"http_{r.status_code}", "findings": []} for a in batch]
        parser = etree.XMLParser(recover=True, huge_tree=True)
        root = etree.fromstring(r.content, parser=parser)
        for art_el in root.xpath(".//article"):
            pmcid = extract_pmcid_from_article(art_el)
            if pmcid and pmcid in by_id:
                seen.add(pmcid)
                if art_el.find(".//body") is None:
                    out.append({"pmcid": pmcid, "journal": by_id[pmcid]["journal"], "doi": by_id[pmcid]["doi"], "pubYear": by_id[pmcid]["pubYear"], "status": "no_body_xml", "findings": []})
                else:
                    out.append(scan_xml_element(by_id[pmcid], art_el))
    except Exception as e:
        return [{"pmcid": a["pmcid"], "journal": a["journal"], "doi": a["doi"], "pubYear": a["pubYear"], "status": f"err_{type(e).__name__}", "findings": []} for a in batch]

    for pmcid, art in by_id.items():
        if pmcid not in seen:
            out.append({"pmcid": pmcid, "journal": art["journal"], "doi": art["doi"], "pubYear": art["pubYear"], "status": "missing_in_batch", "findings": []})
    return out


def main():
    t0 = time.time()
    max_articles = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    print(f"[1/3] Querying EuropePMC for up to {max_articles} 2024-2026 top-journal oncology OA articles...", flush=True)
    articles = fetch_article_list(max_articles=max_articles)
    print(f"      Retrieved {len(articles)} unique PMCIDs in {time.time() - t0:.1f}s", flush=True)

    batch_size = 20
    batches = [articles[i : i + batch_size] for i in range(0, len(articles), batch_size)]
    print(f"[2/3] Scanning JATS XML via NCBI batch efetch ({len(batches)} batches of {batch_size}, timeout=30s)...", flush=True)
    results = []
    ok_count = 0
    flagged = []
    for bidx, batch in enumerate(batches, 1):
        batch_res = fetch_batch_ncbi(batch)
        for res in batch_res:
            results.append(res)
            if res["status"] == "ok":
                ok_count += 1
            if res.get("findings"):
                flagged.append(res)
        if bidx % 10 == 0 or bidx == len(batches):
            print(
                f"      Batch {bidx}/{len(batches)} ({min(bidx*batch_size, len(articles))}/{len(articles)}) | "
                f"XML body OK: {ok_count} | Flagged articles: {len(flagged)} ({time.time() - t0:.1f}s)",
                flush=True,
            )
        time.sleep(0.35)

    summary = {
        "scanned_requested": len(articles),
        "xml_parsed_ok": ok_count,
        "flagged_articles": len(flagged),
        "total_raw_flags": sum(len(x["findings"]) for x in flagged),
        "elapsed_sec": round(time.time() - t0, 1),
        "by_journal": {},
        "by_check": {},
    }
    for r in results:
        if r["status"] == "ok":
            j = r["journal"]
            summary["by_journal"][j] = summary["by_journal"].get(j, 0) + 1
    for r in flagged:
        for f in r["findings"]:
            k = f"{f['check']}:{f['subtype']}"
            summary["by_check"][k] = summary["by_check"].get(k, 0) + 1

    (RESULTS_DIR / "scan_v2_summary.json").write_text(json.dumps(summary, indent=2))
    (RESULTS_DIR / "raw_candidates_v2.json").write_text(json.dumps(flagged, indent=2))
    manifest = [
        {
            "pmcid": r["pmcid"],
            "doi": r.get("doi"),
            "journal": r.get("journal"),
            "pubYear": r.get("pubYear"),
            "status": r["status"],
            "finding_count": r.get("finding_count", 0),
        }
        for r in results
    ]
    (RESULTS_DIR / "scanned_manifest_v2.json").write_text(json.dumps(manifest, indent=2))

    print("\n[3/3] SCAN V2 SUMMARY:", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
