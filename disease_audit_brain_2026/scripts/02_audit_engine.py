#!/usr/bin/env python3
"""Deterministic PMC OA JATS XML statistical & arithmetic integrity audit engine.

Implements 4 strict zero-false-positive deterministic checks:
  1. STATCHECK: exact test statistic vs reported p-value decision errors
  2. TABLE_SUM: mutually-exclusive table count/percent impossibilities (sum > N, k > N, T2 pct)
  3. GRIM: impossible integer-scale means (MMSE, MoCA, PHQ-9, HAM-D, MADRS, GAD-7, BDI, GDS, UPDRS)
  4. OR_CI: point estimate outside 95% CI, inverted CI (lo > hi), or gross log-asymmetry
"""
from __future__ import annotations

import concurrent.futures
import gzip
import json
import math
import os
import re
import sys
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from lxml import etree
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw_sources"
MANIFEST_PATH = RAW_DIR / "manifest.jsonl"
RES_DIR = ROOT / "results"
RES_DIR.mkdir(parents=True, exist_ok=True)
ALREADY_DOIS_PATH = Path("ALREADY_AUDITED_OR_POSTED_DOIS.txt")

# ---------- Exact rounding + truncation arithmetic ----------

def decimals(s: str) -> int:
    s = s.strip()
    return len(s.split(".")[1]) if "." in s else 0


def eff_decimals(s: str) -> int:
    d = decimals(s)
    return d - 1 if d >= 1 and s.strip().endswith("0") else d


def float_interval(s: str, allow_trunc: bool = True) -> tuple[float, float]:
    x = float(s)
    h = 0.5 * (10 ** -decimals(s))
    if not allow_trunc:
        return x - h, x + h
    if x >= 0:
        return x - h, x + 2 * h
    return x - 2 * h, x + h


def frac_interval(s: str, allow_trunc: bool = True) -> tuple[Fraction, Fraction]:
    d = eff_decimals(s)
    x = Fraction(Decimal(s.strip()))
    h = Fraction(1, 2 * (10 ** d))
    if not allow_trunc:
        return x - h, x + h
    return (x - h, x + 2 * h) if x >= 0 else (x - 2 * h, x + h)


def pct_any_denominator(k: int, n_max: int, p: str) -> bool:
    """True if some integer N' with max(k, 1) <= N' <= n_max makes 100*k/N' match p."""
    if k > n_max or n_max <= 0:
        return False
    lo, hi = frac_interval(p, allow_trunc=True)
    if k == 0:
        return lo <= 0 <= hi
    if hi <= 0:
        return False
    a = math.floor(Fraction(100 * k) / hi) + 1
    b = math.floor(Fraction(100 * k) / lo) if lo > 0 else n_max
    a = max(a, max(k, 1))
    b = min(b, n_max)
    return a <= b


def grim_totals(mean: str, n: int, allow_trunc: bool = True) -> list[int]:
    lo, hi = frac_interval(mean, allow_trunc=allow_trunc)
    a = math.ceil(lo * n)
    b = math.ceil(hi * n) - 1 if (allow_trunc and float(mean) >= 0) else math.floor(hi * n)
    return list(range(a, b + 1))


def grim_ok(mean: str, n: int) -> bool:
    return len(grim_totals(mean, n, allow_trunc=True)) > 0


# ---------- Text cleaning for JATS XML ----------

def clean_text(elem) -> str:
    """Extract readable text from an XML element, removing xref/sup footnote markers that glue to numbers."""
    parts = []
    def walk(node):
        tag = etree.QName(node).localname if isinstance(node.tag, str) else ""
        if tag in ("xref", "ref-list", "back", "fn-group", "table-wrap", "fig"):
            if node.tail:
                parts.append(" " + node.tail)
            return
        if node.text:
            parts.append(node.text)
        for child in node:
            walk(child)
        if node.tail:
            parts.append(node.tail)
    walk(elem)
    txt = "".join(parts)
    txt = re.sub(r"[\u00a0\u2009\u202f]", " ", txt)
    txt = re.sub(r"[\u2212\u2013\u2014]", "-", txt)
    txt = re.sub(r"\s+", " ", txt)
    return txt.strip()


def cell_text(elem) -> str:
    """Extract text from a table cell, stripping xref/sup tags."""
    parts = []
    def walk(node):
        tag = etree.QName(node).localname if isinstance(node.tag, str) else ""
        if tag in ("xref", "sup"):
            if node.tail:
                parts.append(" " + node.tail)
            return
        if node.text:
            parts.append(node.text)
        for child in node:
            walk(child)
        if node.tail:
            parts.append(node.tail)
    walk(elem)
    txt = "".join(parts)
    txt = re.sub(r"[\u00a0\u2009\u202f]", " ", txt)
    txt = re.sub(r"[\u2212\u2013\u2014]", "-", txt)
    txt = re.sub(r"\s+", " ", txt)
    return txt.strip()


# ---------- Check 1: STATCHECK ----------

STAT_PATTERNS = [
    (
        "t",
        re.compile(
            r"(?<![A-Za-z0-9_])t\s*\(\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(-?\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥]=?)\s*(0?\.\d+)",
            re.UNICODE,
        ),
    ),
    (
        "F",
        re.compile(
            r"(?<![A-Za-z0-9_])F\s*\(\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥]=?)\s*(0?\.\d+)",
            re.UNICODE,
        ),
    ),
    (
        "chi2",
        re.compile(
            r"(?:χ2|χ²|chi2|chi-square)\s*\(\s*(?:df\s*=\s*)?(\d+(?:\.\d+)?)(?:\s*,\s*[nN]\s*=\s*\d+)?\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥]=?)\s*(0?\.\d+)",
            re.IGNORECASE | re.UNICODE,
        ),
    ),
    (
        "r",
        re.compile(
            r"(?<![A-Za-z0-9_])r\s*\(\s*(\d+)\s*\)\s*=\s*(-?0?\.\d+)\s*[,;]\s*[pP]\s*([=<>≤≥]=?)\s*(0?\.\d+)",
            re.UNICODE,
        ),
    ),
]

ADJUST_RE = re.compile(
    r"\b(bonferroni|fdr|false discovery|holm|hochberg|tukey|sidak|dunnett|adjusted|corrected|post[- ]hoc|permutation|bootstrap|one[- ]tailed|one[- ]sided|bayesian|mixed[- ]effect)\b",
    re.IGNORECASE,
)


def p_two(kind: str, x: float, df1: float, df2: float | None = None) -> float:
    x = abs(x)
    if kind == "t":
        return float(2 * stats.t.sf(x, df1))
    if kind == "F":
        return float(stats.f.sf(x, df1, df2))
    if kind == "chi2":
        return float(stats.chi2.sf(x, df1))
    if kind == "r":
        if x >= 1.0:
            return 0.0
        t = x * math.sqrt(df1 / (1.0 - x * x))
        return float(2 * stats.t.sf(t, df1))
    return 1.0


def p_range(kind: str, x_s: str, df1_s: str, df2_s: str | None = None) -> tuple[float, float]:
    xlo, xhi = float_interval(x_s, allow_trunc=True)
    if float(x_s) < 0:
        xlo, xhi = abs(xhi), abs(xlo)
    xlo = max(xlo, 0.0)
    if kind == "r":
        xhi = min(xhi, 0.999999)

    def dfr(d):
        if d is None:
            return [None]
        if decimals(d) == 0:
            return [float(d)]
        a, b = float_interval(d, allow_trunc=True)
        return [max(a, 0.5), b]

    ps = []
    for a in dfr(df1_s):
        for b in dfr(df2_s):
            for v in (xlo, xhi):
                ps.append(p_two(kind, v, a, b))
    return min(ps), max(ps)


def check_statcheck(text: str, meta: dict) -> list[dict]:
    hits = []
    for kind, pat in STAT_PATTERNS:
        for m in pat.finditer(text):
            if kind == "F":
                df1_s, df2_s, x_s, rel, p_s = m.groups()
                if float(df1_s) < 1 or float(df2_s) < 1:
                    continue
            else:
                df1_s, x_s, rel, p_s = m.groups()
                df2_s = None
                if float(df1_s) < 1:
                    continue
            p_val = float(p_s)
            if p_val > 1.0 or p_val < 0.0:
                continue
            if kind == "r" and abs(float(x_s)) >= 1.0:
                continue

            rec_lo, rec_hi = p_range(kind, x_s, df1_s, df2_s)
            ctx = text[max(0, m.start() - 180) : min(len(text), m.end() + 180)]
            has_adjust = bool(ADJUST_RE.search(ctx))

            # Direction A: Reported significant (p < 0.05 or <= 0.05), recomputed non-significant even 1-tailed!
            rep_sig = (rel in ("<", "<=", "≤") and p_val <= 0.05) or (rel == "=" and p_val < 0.05)
            rep_nonsig = (rel in (">", ">=", "≥") and p_val >= 0.05) or (rel == "=" and p_val >= 0.05)

            # One-tailed min for t/r is rec_lo / 2; for F/chi2 it's still rec_lo (F/chi2 are upper-tail)
            one_tail_min = (rec_lo / 2.0) if kind in ("t", "r") else rec_lo

            if rep_sig and one_tail_min > 0.055:
                hits.append(
                    {
                        "check": "STATCHECK_FALSE_SIG",
                        "severity": "HIGH",
                        "pmcid": meta["pmcid"],
                        "doi": meta.get("doi"),
                        "journal": meta.get("journal"),
                        "pubYear": meta.get("pubYear"),
                        "title": meta.get("title"),
                        "stat_kind": kind,
                        "df1": df1_s,
                        "df2": df2_s,
                        "stat_val": x_s,
                        "rel": rel,
                        "p_reported": p_s,
                        "p_recomputed_two_min": round(rec_lo, 6),
                        "p_recomputed_two_max": round(rec_hi, 6),
                        "p_recomputed_one_min": round(one_tail_min, 6),
                        "has_adjust_kw": has_adjust,
                        "matched": m.group(0),
                        "context": ctx,
                    }
                )
            elif rep_nonsig and rec_hi < 0.045 and not has_adjust:
                hits.append(
                    {
                        "check": "STATCHECK_FALSE_NONSIG",
                        "severity": "MEDIUM",
                        "pmcid": meta["pmcid"],
                        "doi": meta.get("doi"),
                        "journal": meta.get("journal"),
                        "pubYear": meta.get("pubYear"),
                        "title": meta.get("title"),
                        "stat_kind": kind,
                        "df1": df1_s,
                        "df2": df2_s,
                        "stat_val": x_s,
                        "rel": rel,
                        "p_reported": p_s,
                        "p_recomputed_two_min": round(rec_lo, 6),
                        "p_recomputed_two_max": round(rec_hi, 6),
                        "p_recomputed_one_min": round(one_tail_min, 6),
                        "has_adjust_kw": has_adjust,
                        "matched": m.group(0),
                        "context": ctx,
                    }
                )
    return hits


# ---------- Check 4: OR / HR / RR / 95% CI ----------

OR_CI_RE = re.compile(
    r"\b(aOR|OR|aHR|HR|aRR|RR|odds ratio|hazard ratio)\s*(?:=|:|,)?\s*(\d+(?:\.\d+)?)\s*"
    r"[,;(\[]?\s*(?:95%\s*(?:CI|confidence interval)\s*[:=]?\s*)?[\(\[]?\s*"
    r"(\d+(?:\.\d+)?)\s*(?:to|-|,)\s*(\d+(?:\.\d+)?)\s*[\)\]]?",
    re.IGNORECASE,
)

NON_WALD_RE = re.compile(
    r"\b(bayesian|credible|bootstrap|profile|exact|median|iqr|interquartile)\b",
    re.IGNORECASE,
)


def check_or_ci(text: str, meta: dict) -> list[dict]:
    hits = []
    for m in OR_CI_RE.finditer(text):
        label, pt_s, lo_s, hi_s = m.groups()
        # Require explicit 95% CI nearby or inside match
        matched_str = m.group(0)
        if "95%" not in matched_str and "CI" not in matched_str.upper():
            continue
        try:
            pt, lo, hi = float(pt_s), float(lo_s), float(hi_s)
        except ValueError:
            continue
        if pt <= 0 or lo <= 0 or hi <= 0 or pt > 1000 or hi > 1000:
            continue
        # Guard against "OR = 1.5, 95% CI: 1.1-2.0" vs weird parsing of "p = 0.01"
        pt_lo, pt_hi = float_interval(pt_s, allow_trunc=True)
        lo_lo, lo_hi = float_interval(lo_s, allow_trunc=True)
        hi_lo, hi_hi = float_interval(hi_s, allow_trunc=True)

        ctx = text[max(0, m.start() - 160) : min(len(text), m.end() + 160)]
        reason = None
        if lo_lo > hi_hi + 1e-9:
            reason = "INVERTED_CI"
        elif pt_hi < lo_lo - 1e-9 or pt_lo > hi_hi + 1e-9:
            reason = "POINT_OUTSIDE_CI"
        elif lo >= 0.05 and hi > lo * 1.05 and not NON_WALD_RE.search(ctx):
            # Log-symmetry check
            log_pt = math.log(pt)
            log_mid = 0.5 * (math.log(lo) + math.log(hi))
            # Max rounding shift on log_pt and log_mid
            max_log_pt_err = max(
                abs(math.log(max(pt_lo, 1e-9)) - log_pt),
                abs(math.log(pt_hi) - log_pt),
            )
            max_mid_err = 0.5 * (
                max(abs(math.log(max(lo_lo, 1e-9)) - math.log(lo)), abs(math.log(lo_hi) - math.log(lo)))
                + max(abs(math.log(max(hi_lo, 1e-9)) - math.log(hi)), abs(math.log(hi_hi) - math.log(hi)))
            )
            asym = abs(log_pt - log_mid)
            if asym > max_log_pt_err + max_mid_err + 0.25:
                reason = "GROSS_LOG_ASYMMETRY"

        if reason:
            hits.append(
                {
                    "check": f"OR_CI_{reason}",
                    "severity": "HIGH" if reason in ("POINT_OUTSIDE_CI", "INVERTED_CI") else "MEDIUM",
                    "pmcid": meta["pmcid"],
                    "doi": meta.get("doi"),
                    "journal": meta.get("journal"),
                    "pubYear": meta.get("pubYear"),
                    "title": meta.get("title"),
                    "label": label,
                    "point": pt_s,
                    "ci_lo": lo_s,
                    "ci_hi": hi_s,
                    "matched": matched_str,
                    "context": ctx,
                }
            )
    return hits


# ---------- Table Parsing + Checks 2 (TABLE_SUM) & 3 (GRIM) ----------

N_HEADER_RE = re.compile(r"\b[nN]\s*=\s*(\d{1,5})\b")
COUNT_PCT_RE = re.compile(r"^\s*(\d{1,5})\s*\(\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*\)\s*$")
MEAN_SD_RE = re.compile(r"^\s*(\d+(?:\.\d{1,3}))\s*(?:±|\+/-|\()\s*(\d+(?:\.\d{1,3}))\s*\)?\s*$")

GRIM_SCALE_RE = re.compile(
    r"\b(MMSE|Mini[- ]Mental State|MoCA|Montreal Cognitive|PHQ[- ]?9|HAM[- ]?D(?:[- ]?\d+)?|HDRS(?:[- ]?\d+)?|MADRS|GAD[- ]?7|BDI(?:[- ]?II)?|GDS(?:[- ]?\d+)?|UPDRS(?:[- ]?[IVX0-9]+)?|MDS[- ]UPDRS)\b",
    re.IGNORECASE,
)
GRIM_EXCLUDE_RE = re.compile(
    r"\b(change|delta|diff|adjusted|ls\s*mean|least[- ]square|imputed|weighted|z[- ]score|standardized|percentile|median|iqr|range|ratio|slope|rate|%|percent|per[- ]year|month|week|day|hour)\b",
    re.IGNORECASE,
)
SEX_ROW_RE = re.compile(r"^\s*(male|female|men|women|boys|girls)\b", re.IGNORECASE)


def expand_table(table_el) -> tuple[list[list[str]], list[list[str]]]:
    """Expand thead and tbody rows handling colspan/rowspan."""
    def parse_section(sec_el):
        if sec_el is None:
            return []
        grid = []
        spans = {}  # (r, c) -> text
        for r_idx, tr in enumerate(sec_el.findall(".//tr")):
            row = []
            c_idx = 0
            for cell in tr:
                tag = etree.QName(cell).localname if isinstance(cell.tag, str) else ""
                if tag not in ("td", "th"):
                    continue
                while (r_idx, c_idx) in spans:
                    row.append(spans.pop((r_idx, c_idx)))
                    c_idx += 1
                txt = cell_text(cell)
                try:
                    cs = max(1, int(cell.get("colspan", "1")))
                except ValueError:
                    cs = 1
                try:
                    rs = max(1, int(cell.get("rowspan", "1")))
                except ValueError:
                    rs = 1
                for dc in range(cs):
                    row.append(txt)
                    for dr in range(1, rs):
                        spans[(r_idx + dr, c_idx + dc)] = txt
                c_idx += cs
            while (r_idx, c_idx) in spans:
                row.append(spans.pop((r_idx, c_idx)))
                c_idx += 1
            grid.append(row)
        return grid

    thead = table_el.find(".//thead")
    tbody = table_el.find(".//tbody")
    return parse_section(thead), parse_section(tbody)


def check_tables(root_el, meta: dict) -> list[dict]:
    hits = []
    for tw in root_el.findall(".//table-wrap"):
        label = cell_text(tw.find("label")) if tw.find("label") is not None else ""
        caption = cell_text(tw.find("caption")) if tw.find("caption") is not None else ""
        table_el = tw.find(".//table")
        if table_el is None:
            continue
        thead, tbody = expand_table(table_el)
        if not tbody:
            continue

        # Determine column N from thead (or first row of tbody if thead empty)
        header_rows = thead if thead else tbody[:1]
        max_cols = max((len(r) for r in header_rows + tbody), default=0)
        col_n: dict[int, int] = {}
        col_header_txt: dict[int, str] = {}
        for c in range(max_cols):
            h_parts = [r[c] for r in header_rows if c < len(r) and r[c]]
            htxt = " | ".join(h_parts)
            col_header_txt[c] = htxt
            matches = N_HEADER_RE.findall(htxt)
            if len(matches) == 1:
                n_val = int(matches[0])
                if 5 <= n_val <= 50000:
                    col_n[c] = n_val

        if not col_n:
            continue

        # Track Male/Female mutually exclusive rows for sum > N check
        sex_rows = {}  # ("male"/"female") -> row_idx

        for r_idx, row in enumerate(tbody):
            if not row:
                continue
            rlabel = row[0]
            rlabel_low = rlabel.lower()

            # Check Sex rows
            sm = SEX_ROW_RE.match(rlabel)
            if sm:
                k_sex = sm.group(1).lower()
                key = "male" if k_sex in ("male", "men", "boys") else "female"
                if key not in sex_rows:
                    sex_rows[key] = (r_idx, rlabel, row)

            # Check each column with known N
            for c, n_val in col_n.items():
                if c == 0 or c >= len(row):
                    continue
                val = row[c]
                if not val:
                    continue

                # 2A: Count (percent) check -> k > N or T2 impossible percentage
                cm = COUNT_PCT_RE.match(val)
                if cm:
                    k_val = int(cm.group(1))
                    p_str = cm.group(2)
                    p_f = float(p_str)
                    # Skip if row looks like events/episodes/visits/doses
                    if re.search(r"\b(event|episode|visit|dose|session|adverse|ae|sae|fall|hospitalization|day|week|month|year|score|mg|ml)\b", rlabel_low):
                        continue
                    if k_val > n_val and p_f <= 100.0:
                        hits.append(
                            {
                                "check": "TABLE_COUNT_GT_N",
                                "severity": "HIGH",
                                "pmcid": meta["pmcid"],
                                "doi": meta.get("doi"),
                                "journal": meta.get("journal"),
                                "pubYear": meta.get("pubYear"),
                                "title": meta.get("title"),
                                "table_label": label,
                                "table_caption": caption[:250],
                                "col_header": col_header_txt[c],
                                "col_n": n_val,
                                "row_label": rlabel,
                                "cell_val": val,
                                "k": k_val,
                                "pct": p_str,
                            }
                        )
                    elif k_val <= n_val and 0.0 < p_f <= 100.0 and not pct_any_denominator(k_val, n_val, p_str):
                        # Double check it's not a proportion (<= 1.0) or row-percentage (check if k / total_row_k matches!)
                        # Also require large discrepancy from 100*k/n_val (> 2.0 percentage points) to avoid edge cases
                        expected_pct = 100.0 * k_val / n_val
                        if abs(expected_pct - p_f) >= 2.0:
                            hits.append(
                                {
                                    "check": "TABLE_PCT_IMPOSSIBLE_T2",
                                    "severity": "HIGH",
                                    "pmcid": meta["pmcid"],
                                    "doi": meta.get("doi"),
                                    "journal": meta.get("journal"),
                                    "pubYear": meta.get("pubYear"),
                                    "title": meta.get("title"),
                                    "table_label": label,
                                    "table_caption": caption[:250],
                                    "col_header": col_header_txt[c],
                                    "col_n": n_val,
                                    "row_label": rlabel,
                                    "cell_val": val,
                                    "k": k_val,
                                    "pct": p_str,
                                    "expected_pct_at_N": round(expected_pct, 2),
                                }
                            )

                # 3: GRIM check on integer-valued cognitive/depression rating scales
                if GRIM_SCALE_RE.search(rlabel) and not GRIM_EXCLUDE_RE.search(rlabel) and not GRIM_EXCLUDE_RE.search(col_header_txt[c]):
                    mm = MEAN_SD_RE.match(val)
                    if mm:
                        mean_s, sd_s = mm.group(1), mm.group(2)
                        # Require at least 2 decimals (effective) and 10 <= N <= 99 (or 5 <= N <= 9 for 1 decimal)
                        d_eff = eff_decimals(mean_s)
                        if d_eff >= 2 and 10 <= n_val < 10 ** d_eff:
                            if not grim_ok(mean_s, n_val):
                                # Check strict T2: fails for all N' in [N - floor(0.1*N), N]
                                ns_check = range(max(5, n_val - math.floor(0.10 * n_val)), n_val + 1)
                                fails_all_10pct = not any(grim_ok(mean_s, m) for m in ns_check)
                                hits.append(
                                    {
                                        "check": "GRIM_SCALE_IMPOSSIBLE",
                                        "severity": "HIGH" if fails_all_10pct else "MEDIUM",
                                        "pmcid": meta["pmcid"],
                                        "doi": meta.get("doi"),
                                        "journal": meta.get("journal"),
                                        "pubYear": meta.get("pubYear"),
                                        "title": meta.get("title"),
                                        "table_label": label,
                                        "table_caption": caption[:250],
                                        "col_header": col_header_txt[c],
                                        "col_n": n_val,
                                        "row_label": rlabel,
                                        "cell_val": val,
                                        "mean": mean_s,
                                        "sd": sd_s,
                                        "fails_all_10pct_missing": fails_all_10pct,
                                    }
                                )

        # 2B: Sex (Male + Female) mutually exclusive sum > N
        if "male" in sex_rows and "female" in sex_rows:
            r1_idx, r1_lbl, r1 = sex_rows["male"]
            r2_idx, r2_lbl, r2 = sex_rows["female"]
            if abs(r1_idx - r2_idx) <= 2:
                for c, n_val in col_n.items():
                    if c == 0 or c >= len(r1) or c >= len(r2):
                        continue
                    m1 = COUNT_PCT_RE.match(r1[c])
                    m2 = COUNT_PCT_RE.match(r2[c])
                    if m1 and m2:
                        k1, p1 = int(m1.group(1)), float(m1.group(2))
                        k2, p2 = int(m2.group(1)), float(m2.group(2))
                        if k1 + k2 > n_val or (p1 + p2 > 101.5 and p1 <= 100 and p2 <= 100):
                            hits.append(
                                {
                                    "check": "TABLE_SEX_SUM_GT_N",
                                    "severity": "HIGH",
                                    "pmcid": meta["pmcid"],
                                    "doi": meta.get("doi"),
                                    "journal": meta.get("journal"),
                                    "pubYear": meta.get("pubYear"),
                                    "title": meta.get("title"),
                                    "table_label": label,
                                    "table_caption": caption[:250],
                                    "col_header": col_header_txt[c],
                                    "col_n": n_val,
                                    "male_cell": r1[c],
                                    "female_cell": r2[c],
                                    "sum_k": k1 + k2,
                                    "sum_pct": round(p1 + p2, 2),
                                }
                            )

    return hits


def process_one(meta: dict) -> tuple[str, list[dict], str | None]:
    xml_path = Path(meta["xml_path"])
    try:
        raw = gzip.decompress(xml_path.read_bytes())
        parser = etree.XMLParser(recover=True, huge_tree=True)
        root_el = etree.fromstring(raw, parser=parser)
        if root_el is None:
            return meta["pmcid"], [], "parse_none"

        body = root_el.find(".//body")
        abstract = root_el.find(".//abstract")
        text_parts = []
        if abstract is not None:
            text_parts.append(clean_text(abstract))
        if body is not None:
            text_parts.append(clean_text(body))
        full_text = "\n".join(text_parts)

        hits = []
        hits.extend(check_statcheck(full_text, meta))
        hits.extend(check_or_ci(full_text, meta))
        hits.extend(check_tables(root_el, meta))
        return meta["pmcid"], hits, None
    except Exception as e:
        return meta["pmcid"], [], str(e)


def main():
    t0 = time.time()
    records = [json.loads(line) for line in MANIFEST_PATH.read_text().splitlines() if line.strip()]
    already = set()
    if ALREADY_DOIS_PATH.exists():
        for line in ALREADY_DOIS_PATH.read_text().splitlines():
            s = line.strip().lower()
            if s:
                already.add(s)

    print(f"[audit] scanning {len(records)} PMC OA JATS XML articles...", flush=True)
    all_hits = []
    errors = 0
    papers_with_hits = set()
    counts_by_check: dict[str, int] = {}

    with concurrent.futures.ProcessPoolExecutor(max_workers=os.cpu_count() or 8) as ex:
        for i, (pmcid, hits, err) in enumerate(ex.map(process_one, records, chunksize=20), 1):
            if err:
                errors += 1
            if hits:
                papers_with_hits.add(pmcid)
                for h in hits:
                    doi_low = (h.get("doi") or "").lower()
                    h["already_audited_before"] = doi_low in already if doi_low else False
                    all_hits.append(h)
                    counts_by_check[h["check"]] = counts_by_check.get(h["check"], 0) + 1
            if i % 500 == 0 or i == len(records):
                print(
                    f"  scanned {i}/{len(records)} hits={len(all_hits)} papers={len(papers_with_hits)} errs={errors} elapsed={time.time()-t0:.1f}s",
                    flush=True,
                )

    out_jsonl = RES_DIR / "raw_candidates.jsonl"
    with out_jsonl.open("w") as f:
        for h in all_hits:
            f.write(json.dumps(h) + "\n")

    summary = {
        "total_articles_scanned": len(records),
        "parse_errors": errors,
        "articles_with_raw_candidates": len(papers_with_hits),
        "total_raw_candidates": len(all_hits),
        "counts_by_check": counts_by_check,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    (RES_DIR / "raw_scan_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
