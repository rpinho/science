#!/usr/bin/env python3
"""
Deterministic JATS XML Statistical & Arithmetic Integrity Scanner
for the 2024-2026 Diabetes, Obesity & GLP-1 Publication Audit.

Checks:
1. statcheck gross decision-error p-value mismatches (t, F, chi2, r, z)
2. Impossible confidence intervals (HR/OR/RR/aHR/aOR/IRR/PR point estimate outside 95% CI or inverted CI)
3. Table count/percentage impossibilities (k > N, binary sex sum > N, or n(%) implying denominator > N)
4. Strict GRIM impossible means on integer-sum clinical scales (N in [10, 99], 2 decimals)
"""
import concurrent.futures
import json
import math
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
XML_DIR = BASE_DIR / "raw_sources" / "xml"
RESULTS_DIR = BASE_DIR / "results"

# ---------- Text normalization ----------
MINUS_TRANS = str.maketrans({
    "\u2212": "-",  # minus sign
    "\u2013": "-",  # en dash
    "\u2014": "-",  # em dash
    "\u00a0": " ",  # nbsp
    "\u2009": " ",  # thin space
    "\u202f": " ",  # narrow nbsp
})


def clean_text(elem):
    """Extract text from JATS element while stripping citation/footnote xref superscripts."""
    parts = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        tag = child.tag.split("}")[-1]
        if tag == "xref" and child.attrib.get("ref-type") in ("bibr", "fn", "table-fn"):
            pass
        elif tag in ("disp-formula", "inline-formula", "tex-math", "mml:math", "math"):
            pass
        elif tag == "sup":
            # Keep superscripts only if they look like exponents (e.g. -3, 2 in χ2), drop letter/footnote sups
            stxt = "".join(child.itertext()).strip()
            if re.fullmatch(r"[+-]?\d+", stxt) and len(stxt) <= 3:
                # Could be χ2 or 10^-3, keep only if preceded by χ, X, chi, 10, e, E
                prev = parts[-1] if parts else ""
                if re.search(r"(?:χ|chi|X|10|[eE])\s*$", prev):
                    parts.append(stxt)
        else:
            parts.append(clean_text(child))
        if child.tail:
            parts.append(child.tail)
    txt = "".join(parts).translate(MINUS_TRANS)
    return re.sub(r"\s+", " ", txt).strip()


# ---------- Check 1: statcheck gross decision errors ----------
ADJ_P_RE = re.compile(
    r"\b(adjust\w*|bonferroni|fdr|false discovery|holm|sidak|benjamini|tukey|dunnett|"
    r"correct\w*|q[\s-]*value|p[\s_]*adj|padj|permut\w*|bootstrap\w*|satterthwaite|"
    r"greenhouse|huynh|welch|yates|continuity|fisher|exact|mann[\s-]whitney|wilcoxon|"
    r"kruskal|signed[\s-]rank)\b",
    re.IGNORECASE,
)

STAT_PATTERNS = [
    (
        "t",
        re.compile(
            r"(?<![A-Za-z0-9_])t\s*\(\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(-?\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*([0-9]*\.?[0-9]+(?:[eE][+-]?\d+)?)"
        ),
    ),
    (
        "F",
        re.compile(
            r"(?<![A-Za-z0-9_])F\s*\(\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*([0-9]*\.?[0-9]+(?:[eE][+-]?\d+)?)"
        ),
    ),
    (
        "chi2",
        re.compile(
            r"(?:χ2|χ²|chi2|chi-square|X2)\s*\(\s*(\d+(?:\.\d+)?)(?:\s*,\s*[nN]\s*=\s*\d+)?\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*([0-9]*\.?[0-9]+(?:[eE][+-]?\d+)?)",
            re.IGNORECASE,
        ),
    ),
    (
        "r",
        re.compile(
            r"(?<![A-Za-z0-9_])r\s*\(\s*(\d+)\s*\)\s*=\s*(-?0?\.\d+)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*([0-9]*\.?[0-9]+(?:[eE][+-]?\d+)?)"
        ),
    ),
    (
        "z",
        re.compile(
            r"(?<![A-Za-z0-9_])[zZ]\s*=\s*(-?\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*([=<>≤≥])\s*([0-9]*\.?[0-9]+(?:[eE][+-]?\d+)?)"
        ),
    ),
]


def decimals_of(num_str):
    if "." not in num_str:
        return 0
    return len(num_str.split(".", 1)[1])


def compute_p_bounds(stat_type, groups):
    """Return (p_two_min, p_two_max, p_one_min, p_one_max, p_two_mid) accounting for rounding."""
    if stat_type == "t":
        df = float(groups[0])
        val_s = groups[1]
        val = abs(float(val_s))
        if df < 1 or df > 1e7:
            return None
        eps = 0.5 * (10 ** (-decimals_of(val_s)))
        lo, hi = max(0.0, val - eps), val + eps
        p_mid = float(2 * stats.t.sf(val, df))
        p_min = float(2 * stats.t.sf(hi, df))
        p_max = float(2 * stats.t.sf(lo, df))
        return p_min, p_max, p_min / 2, p_max / 2, p_mid

    if stat_type == "F":
        df1, df2 = float(groups[0]), float(groups[1])
        val_s = groups[2]
        val = float(val_s)
        if df1 < 1 or df2 < 1 or df1 > 1e6 or df2 > 1e7 or val < 0:
            return None
        eps = 0.5 * (10 ** (-decimals_of(val_s)))
        lo, hi = max(0.0, val - eps), val + eps
        p_mid = float(stats.f.sf(val, df1, df2))
        p_min = float(stats.f.sf(hi, df1, df2))
        p_max = float(stats.f.sf(lo, df1, df2))
        return p_min, p_max, p_min, p_max, p_mid

    if stat_type == "chi2":
        df = float(groups[0])
        val_s = groups[1]
        val = float(val_s)
        if df < 1 or df > 1e5 or val < 0:
            return None
        eps = 0.5 * (10 ** (-decimals_of(val_s)))
        lo, hi = max(0.0, val - eps), val + eps
        p_mid = float(stats.chi2.sf(val, df))
        p_min = float(stats.chi2.sf(hi, df))
        p_max = float(stats.chi2.sf(lo, df))
        return p_min, p_max, p_min, p_max, p_mid

    if stat_type == "r":
        df = float(groups[0])
        val_s = groups[1]
        val = abs(float(val_s))
        if df < 2 or val >= 1.0:
            return None
        eps = 0.5 * (10 ** (-decimals_of(val_s)))
        lo, hi = max(0.0, val - eps), min(0.999999, val + eps)
        def r_to_p(rv):
            tval = rv * math.sqrt(df / max(1e-12, 1.0 - rv * rv))
            return float(2 * stats.t.sf(tval, df))
        p_mid = r_to_p(val)
        p_min = r_to_p(hi)
        p_max = r_to_p(lo)
        return p_min, p_max, p_min / 2, p_max / 2, p_mid

    if stat_type == "z":
        val_s = groups[0]
        val = abs(float(val_s))
        if val > 50:
            return None
        eps = 0.5 * (10 ** (-decimals_of(val_s)))
        lo, hi = max(0.0, val - eps), val + eps
        p_mid = float(2 * stats.norm.sf(val))
        p_min = float(2 * stats.norm.sf(hi))
        p_max = float(2 * stats.norm.sf(lo))
        return p_min, p_max, p_min / 2, p_max / 2, p_mid

    return None


def scan_statcheck(paragraphs):
    hits = []
    for sec_title, p_text in paragraphs:
        for stat_type, pat in STAT_PATTERNS:
            for m in pat.finditer(p_text):
                groups = m.groups()
                op = groups[-2]
                rep_p_str = groups[-1]
                try:
                    rep_p = float(rep_p_str)
                except ValueError:
                    continue
                if rep_p < 0 or rep_p > 1.0:
                    continue

                # Check local context for adjusted p-values or non-parametric tests
                s0 = max(0, m.start() - 140)
                s1 = min(len(p_text), m.end() + 140)
                ctx = p_text[s0:s1]
                if ADJ_P_RE.search(ctx):
                    continue

                bounds = compute_p_bounds(stat_type, groups)
                if not bounds:
                    continue
                p_min, p_max, p_one_min, p_one_max, p_mid = bounds

                decision_err = None
                if op in ("=", "<", "≤") and rep_p < 0.05:
                    # Reported significant (< 0.05)
                    if p_min > 0.06 and p_one_min > 0.05 and abs(p_mid - rep_p) > 0.02:
                        decision_err = "reported_sig_actually_nonsig"
                elif op in ("=", ">", "≥") and rep_p >= 0.05:
                    # Reported non-significant (>= 0.05)
                    if p_max < 0.04 and abs(p_mid - rep_p) > 0.02:
                        decision_err = "reported_nonsig_actually_sig"

                if decision_err:
                    hits.append(
                        {
                            "check": "statcheck_decision_error",
                            "subtype": decision_err,
                            "stat_type": stat_type,
                            "matched_text": m.group(0),
                            "reported_op": op,
                            "reported_p": rep_p,
                            "recomputed_p_two_tailed": round(p_mid, 6),
                            "recomputed_p_bounds": [round(p_min, 6), round(p_max, 6)],
                            "section": sec_title,
                            "context": ctx,
                        }
                    )
    return hits


# ---------- Check 2: Impossible Confidence Intervals (Prose + Tables) ----------
PROSE_CI_RE = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(aHR|HR|aOR|OR|aRR|RR|IRR|PR|hazard ratio|odds ratio|risk ratio|relative risk)"
    r"\s*(?:=|of|:)?\s*"
    r"(\d+\.\d+|\d+)\s*[,;]?\s*"
    r"\(\s*(?:95%\s*)?(?:CI|confidence interval)\s*[:=,]?\s*"
    r"(-?\d+\.\d+|-?\d+)\s*(?:to|-|,)\s*(-?\d+\.\d+|-?\d+)\s*\)"
)

RATIO_HEADER_RE = re.compile(
    r"\b(a?HR|a?OR|a?RR|IRR|PR|hazard ratio|odds ratio|risk ratio|relative risk)\b",
    re.IGNORECASE,
)
CI_HEADER_RE = re.compile(r"\b(95%\s*CI|CI|confidence interval)\b", re.IGNORECASE)
NON_CI_HEADER_RE = re.compile(r"\b(SD|IQR|range|median|mean|%|n\s*\(|min|max|age|weight|bmi|hba1c)\b", re.IGNORECASE)
CELL_EST_CI_RE = re.compile(
    r"^\s*(\d+\.\d+)\s*\(\s*(-?\d+\.\d+)\s*(?:to|-|,)\s*(-?\d+\.\d+)\s*\)\s*$"
)


def check_ci_impossibility(metric, est_s, lo_s, hi_s):
    try:
        est = float(est_s)
        lo = float(lo_s)
        hi = float(hi_s)
    except ValueError:
        return None
    if est <= 0 or est > 500 or hi > 1000:
        return None
    # Inverted bounds
    if lo > hi + 0.01:
        return "inverted_ci_bounds"
    # Negative bound on ratio measure
    if lo < 0:
        return "negative_ratio_ci"
    # Point estimate strictly outside [lo, hi] beyond rounding tolerance
    tol = max(0.015, 0.01 * est)
    if est < lo - tol:
        return "estimate_below_ci"
    if est > hi + tol:
        return "estimate_above_ci"
    return None


def scan_prose_ci(paragraphs):
    hits = []
    for sec_title, p_text in paragraphs:
        for m in PROSE_CI_RE.finditer(p_text):
            metric, est_s, lo_s, hi_s = m.groups()
            err = check_ci_impossibility(metric, est_s, lo_s, hi_s)
            if err:
                s0 = max(0, m.start() - 120)
                s1 = min(len(p_text), m.end() + 120)
                hits.append(
                    {
                        "check": "impossible_ci",
                        "subtype": f"prose_{err}",
                        "metric": metric,
                        "estimate": float(est_s),
                        "ci_low": float(lo_s),
                        "ci_high": float(hi_s),
                        "matched_text": m.group(0),
                        "section": sec_title,
                        "context": p_text[s0:s1],
                    }
                )
    return hits


# ---------- Table parsing helper ----------
def parse_table_grid(table_elem):
    """Parse JATS <table> into (header_rows, body_rows) with colspan/rowspan expansion."""
    def parse_section(sec_elem):
        if sec_elem is None:
            return []
        rows = []
        span_map = {}  # (r, c) -> text
        for r_idx, tr in enumerate(sec_elem.findall("./tr")):
            row = []
            c_idx = 0
            for cell in list(tr):
                tag = cell.tag.split("}")[-1]
                if tag not in ("th", "td"):
                    continue
                while (r_idx, c_idx) in span_map:
                    row.append(span_map.pop((r_idx, c_idx)))
                    c_idx += 1
                txt = clean_text(cell)
                try:
                    cs = max(1, min(20, int(cell.attrib.get("colspan", "1"))))
                except ValueError:
                    cs = 1
                try:
                    rs = max(1, min(20, int(cell.attrib.get("rowspan", "1"))))
                except ValueError:
                    rs = 1
                for dc in range(cs):
                    row.append(txt)
                    for dr in range(1, rs):
                        span_map[(r_idx + dr, c_idx + dc)] = txt
                c_idx += cs
            while (r_idx, c_idx) in span_map:
                row.append(span_map.pop((r_idx, c_idx)))
                c_idx += 1
            rows.append(row)
        return rows

    thead = parse_section(table_elem.find("./thead"))
    tbody = parse_section(table_elem.find("./tbody"))
    if not tbody and not thead:
        # Fallback: direct tr children
        all_rows = parse_section(table_elem)
        if all_rows:
            thead = [all_rows[0]]
            tbody = all_rows[1:]
    return thead, tbody


def col_headers_from_thead(thead, ncols):
    cols = []
    for c in range(ncols):
        parts = []
        for r in thead:
            if c < len(r) and r[c] and (not parts or parts[-1] != r[c]):
                parts.append(r[c])
        cols.append(" | ".join(parts))
    return cols


# ---------- Check 2B (Tables CI), Check 3 (Table Sums/n%), Check 4 (Strict GRIM) ----------
COL_N_RE = re.compile(r"\b[Nn]\s*=\s*(\d{1,3}(?:,\d{3})*|\d+)\b")
COUNT_PCT_RE = re.compile(r"^\s*(\d{1,3}(?:,\d{3})*|\d+)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)\s*$")
BAD_COUNT_ROW_RE = re.compile(
    r"\b(mean|median|sd|iqr|range|age|bmi|weight|height|hba1c|glucose|cholesterol|"
    r"triglyceride|ldl|hdl|pressure|sbp|dbp|egfr|creatinine|alt|ast|duration|year|month|"
    r"week|day|hour|minute|dose|mg|ug|mcg|ml|mmol|kg|cm|score|index|ratio|rate|events|"
    r"episodes|visits|admissions|hospitalizations|person-years|per 100|total events|"
    r"adverse events|serious adverse|teae|sae|p-value|ci|95%)\b",
    re.IGNORECASE,
)
WEIGHTED_RE = re.compile(r"\b(weighted|nhanes|brfss|survey|complex sample|projected|national estimate|swedish|propensity|iptw|matched)\b", re.IGNORECASE)
MALE_ROW_RE = re.compile(r"^\s*(male|males|men)\b(?![a-z])", re.IGNORECASE)
FEMALE_ROW_RE = re.compile(r"^\s*(female|females|women)\b(?![a-z])", re.IGNORECASE)
OTHER_SEX_RE = re.compile(r"\b(other|unknown|missing|non-binary|unspecified|not reported|transgender)\b", re.IGNORECASE)

GRIM_SCALE_RE = re.compile(
    r"\b(PHQ-9|GAD-7|PSQI|WHO-5|MMSE|MoCA|ESS|ISI|BDI-II|HADS|PAID|DTSQ)\b"
)
MEAN_SD_RE = re.compile(r"^\s*(\d+\.\d{2})\s*(?:\(\s*\d+\.\d+\s*\)|±\s*\d+\.\d+)\s*$")


def scan_tables(root, full_text_weighted):
    hits = []
    for tw in root.findall(".//table-wrap"):
        label = clean_text(tw.find("./label")) if tw.find("./label") is not None else ""
        caption = clean_text(tw.find("./caption")) if tw.find("./caption") is not None else ""
        table_elem = tw.find(".//table")
        if table_elem is None:
            continue
        thead, tbody = parse_table_grid(table_elem)
        if not tbody:
            continue
        ncols = max((len(r) for r in thead + tbody), default=0)
        if ncols < 2:
            continue
        col_hdrs = col_headers_from_thead(thead, ncols)
        table_is_weighted = full_text_weighted or bool(WEIGHTED_RE.search(caption))

        # --- 2B: Impossible CI in table cells ---
        for c in range(1, ncols):
            ch = col_hdrs[c]
            if not (RATIO_HEADER_RE.search(ch) and CI_HEADER_RE.search(ch)):
                continue
            if NON_CI_HEADER_RE.search(ch):
                continue
            for r in tbody:
                if c >= len(r):
                    continue
                row_lbl = r[0] if r else ""
                cell = r[c]
                m = CELL_EST_CI_RE.match(cell)
                if not m:
                    continue
                est_s, lo_s, hi_s = m.groups()
                err = check_ci_impossibility(ch, est_s, lo_s, hi_s)
                if err:
                    hits.append(
                        {
                            "check": "impossible_ci",
                            "subtype": f"table_{err}",
                            "metric": ch,
                            "estimate": float(est_s),
                            "ci_low": float(lo_s),
                            "ci_high": float(hi_s),
                            "matched_text": f"{row_lbl} | {ch}: {cell}",
                            "section": f"{label}: {caption[:120]}",
                            "context": f"Row='{row_lbl}' | Col='{ch}' | Cell='{cell}'",
                        }
                    )

        # --- 3: Table N / count impossibilities ---
        col_ns = {}
        for c in range(1, ncols):
            ms = COL_N_RE.findall(col_hdrs[c])
            if len(ms) == 1:
                n_val = int(ms[0].replace(",", ""))
                if 20 <= n_val <= 500000:
                    col_ns[c] = n_val

        if col_ns and not table_is_weighted:
            # 3A: Binary sex sum > N
            for r_i in range(len(tbody) - 1):
                r1 = tbody[r_i]
                r2 = tbody[r_i + 1]
                if not r1 or not r2:
                    continue
                lbl1, lbl2 = r1[0], r2[0]
                is_sex_pair = (
                    (MALE_ROW_RE.match(lbl1) and FEMALE_ROW_RE.match(lbl2))
                    or (FEMALE_ROW_RE.match(lbl1) and MALE_ROW_RE.match(lbl2))
                )
                if not is_sex_pair:
                    continue
                # Ensure no "Other/Unknown" row immediately after
                if r_i + 2 < len(tbody) and tbody[r_i + 2] and OTHER_SEX_RE.search(tbody[r_i + 2][0]):
                    continue
                for c, n_val in col_ns.items():
                    if c >= len(r1) or c >= len(r2):
                        continue
                    m1 = COUNT_PCT_RE.match(r1[c])
                    m2 = COUNT_PCT_RE.match(r2[c])
                    if not (m1 and m2):
                        continue
                    k1, p1 = int(m1.group(1).replace(",", "")), float(m1.group(2))
                    k2, p2 = int(m2.group(1).replace(",", "")), float(m2.group(2))
                    if p1 > 100 or p2 > 100:
                        continue
                    tot_k = k1 + k2
                    tot_p = p1 + p2
                    # Bulletproof: Male + Female > N (by >= 3) OR Male + Female == N yet % sum > 103% or < 97%
                    if tot_k > n_val + 2:
                        hits.append(
                            {
                                "check": "table_sum_impossibility",
                                "subtype": "sex_sum_exceeds_N",
                                "N": n_val,
                                "k1": k1,
                                "p1": p1,
                                "k2": k2,
                                "p2": p2,
                                "sum_k": tot_k,
                                "sum_p": round(tot_p, 2),
                                "section": f"{label}: {caption[:120]}",
                                "context": f"Col='{col_hdrs[c]}' (N={n_val}) | {lbl1}: {r1[c]} + {lbl2}: {r2[c]} = {tot_k} ({tot_p:.1f}%)",
                            }
                        )
                    elif abs(tot_k - n_val) <= 1 and (tot_p > 103.0 or tot_p < 97.0):
                        hits.append(
                            {
                                "check": "table_sum_impossibility",
                                "subtype": "sex_pct_sum_contradiction",
                                "N": n_val,
                                "k1": k1,
                                "p1": p1,
                                "k2": k2,
                                "p2": p2,
                                "sum_k": tot_k,
                                "sum_p": round(tot_p, 2),
                                "section": f"{label}: {caption[:120]}",
                                "context": f"Col='{col_hdrs[c]}' (N={n_val}) | {lbl1}: {r1[c]} + {lbl2}: {r2[c]} = {tot_k} ({tot_p:.1f}%)",
                            }
                        )

            # 3B: Single cell k > N or implied denominator > N (strictly n(%) rows only)
            for r in tbody:
                if not r:
                    continue
                row_lbl = r[0]
                if not row_lbl or BAD_COUNT_ROW_RE.search(row_lbl):
                    continue
                row_explicit_pct = bool(re.search(r"(n\s*\(%\)|%|\bno\.\s*\(%\))", row_lbl, re.IGNORECASE))
                for c, n_val in col_ns.items():
                    if c >= len(r):
                        continue
                    cell = r[c]
                    cell_has_pct = "%" in cell
                    col_has_pct = bool(re.search(r"(n\s*\(%\)|%)", col_hdrs[c], re.IGNORECASE))
                    if not (cell_has_pct or row_explicit_pct or col_has_pct):
                        continue
                    m = COUNT_PCT_RE.match(cell)
                    if not m:
                        continue
                    k = int(m.group(1).replace(",", ""))
                    pct = float(m.group(2))
                    if k <= 0 or pct <= 0 or pct > 100:
                        continue
                    if k > n_val + 2 and pct <= 100:
                        # Count strictly exceeds column N!
                        hits.append(
                            {
                                "check": "table_sum_impossibility",
                                "subtype": "count_exceeds_N",
                                "N": n_val,
                                "k": k,
                                "pct": pct,
                                "section": f"{label}: {caption[:120]}",
                                "context": f"Row='{row_lbl}' | Col='{col_hdrs[c]}' (N={n_val}) | Cell='{cell}'",
                            }
                        )
                    elif n_val >= 30 and k <= n_val and pct >= 5.0:
                        expected_pct = (k / n_val) * 100.0
                        implied_n = k / (pct / 100.0)
                        # Missing data can only REDUCE denominator (< N), NEVER increase it above N!
                        if expected_pct - pct > 6.0 and implied_n > n_val * 1.15 + 5:
                            hits.append(
                                {
                                    "check": "table_sum_impossibility",
                                    "subtype": "pct_implies_denominator_gt_N",
                                    "N": n_val,
                                    "k": k,
                                    "pct": pct,
                                    "expected_pct": round(expected_pct, 2),
                                    "implied_N": round(implied_n, 1),
                                    "section": f"{label}: {caption[:120]}",
                                    "context": f"Row='{row_lbl}' | Col='{col_hdrs[c]}' (N={n_val}) | Cell='{cell}' (k/N={expected_pct:.1f}%, implied N={implied_n:.1f})",
                                }
                            )

        # --- 4: Strict GRIM on integer scales (10 <= N <= 99, 2 decimal places) ---
        if col_ns and not table_is_weighted:
            for r in tbody:
                if not r or not GRIM_SCALE_RE.search(r[0]):
                    continue
                for c, n_val in col_ns.items():
                    if not (10 <= n_val <= 99) or c >= len(r):
                        continue
                    m = MEAN_SD_RE.match(r[c])
                    if not m:
                        continue
                    mean_v = float(m.group(1))
                    # Check if any integer exists in [n*(mean-0.005), n*(mean+0.005)]
                    lo_sum = n_val * (mean_v - 0.005)
                    hi_sum = n_val * (mean_v + 0.005)
                    if math.floor(hi_sum) < math.ceil(lo_sum):
                        nearest = round(n_val * mean_v)
                        dist = abs(n_val * mean_v - nearest)
                        if dist > 0.06:
                            hits.append(
                                {
                                    "check": "grim_impossible_mean",
                                    "subtype": "integer_scale_grim",
                                    "N": n_val,
                                    "mean": mean_v,
                                    "nearest_int_mean": round(nearest / n_val, 4),
                                    "section": f"{label}: {caption[:120]}",
                                    "context": f"Row='{r[0]}' | Col='{col_hdrs[c]}' (N={n_val}) | Cell='{r[c]}'",
                                }
                            )

    return hits


def scan_one_xml(rec):
    pmcid = rec["pmcid"]
    xml_path = XML_DIR / f"{pmcid}.xml"
    if not xml_path.exists():
        return pmcid, [], "missing"
    try:
        root = ET.parse(xml_path).getroot()
    except Exception as e:
        return pmcid, [], f"parse_err:{e}"

    paragraphs = []
    # Abstract paragraphs
    for ab in root.findall(".//article-meta/abstract"):
        for p in ab.findall(".//p"):
            txt = clean_text(p)
            if txt:
                paragraphs.append(("Abstract", txt))
    # Body paragraphs
    body = root.find(".//body")
    if body is not None:
        for sec in body.iter("sec"):
            t_el = sec.find("./title")
            sec_title = clean_text(t_el) if t_el is not None else "Body"
            for p in sec.findall("./p"):
                txt = clean_text(p)
                if txt:
                    paragraphs.append((sec_title, txt))
        # Direct body paragraphs not inside <sec>
        for p in body.findall("./p"):
            txt = clean_text(p)
            if txt:
                paragraphs.append(("Body", txt))

    full_txt_sample = " ".join(p for _, p in paragraphs[:15])
    is_weighted = bool(WEIGHTED_RE.search(full_txt_sample))

    hits = []
    hits.extend(scan_statcheck(paragraphs))
    hits.extend(scan_prose_ci(paragraphs))
    hits.extend(scan_tables(root, is_weighted))

    for h in hits:
        h["pmcid"] = pmcid
        h["doi"] = rec["doi"]
        h["title"] = rec["title"]
        h["journal"] = rec["journal"]
        h["pub_year"] = rec["pub_year"]
        h["cited_by_count"] = rec["cited_by_count"]
        h["cohort"] = rec["cohort"]
        h["already_in_prior_list"] = rec.get("already_in_prior_list", False)

    return pmcid, hits, "ok"


def main():
    manifest_path = RESULTS_DIR / "corpus_manifest.jsonl"
    records = [json.loads(line) for line in manifest_path.read_text().splitlines() if line.strip()]
    downloaded = [r for r in records if r.get("xml_downloaded")]
    print(f"[SCAN] Scanning {len(downloaded)} full-text JATS XML articles...", flush=True)

    t0 = time.time()
    all_hits = []
    scanned = 0
    errors = 0
    by_check = {}
    papers_with_hits = set()

    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as ex:
        for i, (pmcid, hits, status) in enumerate(ex.map(scan_one_xml, downloaded, chunksize=25), 1):
            if status == "ok":
                scanned += 1
            else:
                errors += 1
            if hits:
                papers_with_hits.add(pmcid)
                all_hits.extend(hits)
                for h in hits:
                    k = f"{h['check']}:{h['subtype']}"
                    by_check[k] = by_check.get(k, 0) + 1
            if i % 500 == 0 or i == len(downloaded):
                print(
                    f"[SCAN] {i}/{len(downloaded)} done ({time.time()-t0:.1f}s) | "
                    f"hits={len(all_hits)} papers={len(papers_with_hits)}",
                    flush=True,
                )

    out_path = RESULTS_DIR / "raw_candidates.jsonl"
    with out_path.open("w") as f:
        for h in all_hits:
            f.write(json.dumps(h) + "\n")

    summary = {
        "articles_scanned": scanned,
        "parse_errors": errors,
        "total_raw_hits": len(all_hits),
        "unique_papers_flagged": len(papers_with_hits),
        "hits_by_type": dict(sorted(by_check.items(), key=lambda kv: -kv[1])),
        "elapsed_sec": round(time.time() - t0, 1),
    }
    (RESULTS_DIR / "scan_summary.json").write_text(json.dumps(summary, indent=2))
    print("[SCAN DONE]", json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
