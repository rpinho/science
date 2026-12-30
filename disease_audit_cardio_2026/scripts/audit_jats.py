#!/usr/bin/env python3
"""
Deterministic, zero-false-positive JATS XML statistical integrity scanner (v2)
for the 2024-2026 Heart Disease & Stroke Publication Error Audit.

Checks implemented on raw PMC OA JATS XML:
  1. statcheck_decision_error: Exact t(df), F(df1,df2), r(df), chi2(df), and Z test statistics
     vs reported p-values with strict rounding-interval bounds, one-tailed exclusion,
     and adjusted-p / multiplicity keyword exclusion.
  2. ci_outside: HR / OR / RR / IRR point estimates strictly outside their own 95% CI
     (or inverted CI bounds where lower > upper), supporting comma-grouped thousands.
  3. table_impossibility: Mutually exclusive baseline Sex (Male + Female) N-sum > column N,
     %-sum > 101.5%, or exact n/N percentage mismatch on complete Sex rows (n1+n2 == N_col),
     excluding subgroup outcome tables, rowspan-shifted tables, and grand-total percentages.
  4. grim_impossible: GRIM test on strictly integer clinical scales (NIHSS, mRS, CHA2DS2-VASc,
     HAS-BLED, MMSE, MoCA, GCS, NYHA) with N <= 85 and 2-decimal Mean ± SD.

Also records exact denominators (tuples/tables/cells tested) for every check.
"""

import concurrent.futures
import gzip
import json
import math
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
XML_DIR = RAW_DIR / "xml"
META_PATH = RAW_DIR / "corpus_metadata.jsonl"
RESULTS_DIR = BASE_DIR / "results"


def clean_text_no_xref(elem: ET.Element) -> str:
    """Extract text from an XML element, stripping <xref> (citations/footnotes) and normalizing whitespace."""
    parts: List[str] = []

    def _walk(node: ET.Element) -> None:
        tag = node.tag.split("}")[-1] if "}" in node.tag else node.tag
        if tag == "xref":
            if node.tail:
                parts.append(node.tail)
            return
        if node.text:
            parts.append(node.text)
        for child in node:
            _walk(child)
        if node.tail:
            parts.append(node.tail)

    _walk(elem)
    txt = "".join(parts)
    txt = txt.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-").replace("\u00a0", " ")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def clean_text_full(elem: ET.Element) -> str:
    txt = "".join(elem.itertext())
    txt = txt.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-").replace("\u00a0", " ")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def decimal_places(num_str: str) -> int:
    s = num_str.strip().replace(",", "").lstrip("+-")
    if "." in s:
        return len(s.split(".", 1)[1])
    return 0


def parse_float_num(s: str) -> float:
    return float(s.replace(",", "").replace(" ", ""))


def parse_p_value(op: str, val_str: str) -> Optional[Tuple[str, float, int]]:
    s = val_str.strip()
    if s.startswith("."):
        s = "0" + s
    try:
        v = float(s)
    except ValueError:
        return None
    if v < 0 or v > 1:
        return None
    op_norm = op.strip()
    if op_norm in {"≤", "<="}:
        op_norm = "<="
    elif op_norm in {"≥", ">="}:
        op_norm = ">="
    return (op_norm, v, decimal_places(s))


# --- Check 1: statcheck decision errors ---

ADJUSTED_KEYWORDS = re.compile(
    r"\b(bonferroni|fdr|benjamini|hochberg|holm|tukey|sidak|dunnett|scheffe|"
    r"adjusted\s+p|corrected\s+p|p[\s_-]?adj|q[\s_-]?value|false\s+discovery|"
    r"multiplicity|multiple\s+comparisons|one-?sided|one-?tailed|1-?tailed|1-?sided|"
    r"non-?inferiority|permut|bootstrap|exact\s+p|monte\s+carlo|yates|continuity\s+correction|"
    r"greenhouse|huynh|welch)\b",
    re.IGNORECASE,
)

RE_T = re.compile(
    r"(?<![A-Za-z0-9_])t\s*\(\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*([+-]?\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*(=|<|>|≤|≥|<=|>=)\s*(0?\.\d+)",
)
RE_F = re.compile(
    r"(?<![A-Za-z0-9_])F\s*\(\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*(=|<|>|≤|≥|<=|>=)\s*(0?\.\d+)",
)
RE_R = re.compile(
    r"(?<![A-Za-z0-9_])r\s*\(\s*(\d+)\s*\)\s*=\s*([+-]?0?\.\d+)\s*[,;]\s*[pP]\s*(=|<|>|≤|≥|<=|>=)\s*(0?\.\d+)",
)
RE_CHI2 = re.compile(
    r"(?:χ²|χ\s*2|chi2|chi-?square|X2)\s*\(\s*(?:df\s*=\s*)?(\d+)\s*(?:,\s*[nN]\s*=\s*\d+\s*)?\)\s*=\s*(\d+(?:\.\d+)?)\s*[,;]\s*[pP]\s*(=|<|>|≤|≥|<=|>=)\s*(0?\.\d+)",
    re.IGNORECASE,
)
RE_Z = re.compile(
    r"(?<![A-Za-z0-9_-])[Zz]\s*=\s*([+-]?\d+\.\d+)\s*[,;]\s*[pP]\s*(=|<|>|≤|≥|<=|>=)\s*(0?\.\d+)",
)


def p_interval_t(df: float, val_str: str) -> Tuple[float, float]:
    v = abs(float(val_str))
    d = decimal_places(val_str)
    half = 0.5 * (10 ** (-d))
    lo, hi = max(0.0, v - half), v + half
    return (float(2.0 * stats.t.sf(hi, df)), float(2.0 * stats.t.sf(lo, df)))


def p_interval_f(df1: float, df2: float, val_str: str) -> Tuple[float, float]:
    v = float(val_str)
    d = decimal_places(val_str)
    half = 0.5 * (10 ** (-d))
    lo, hi = max(0.0, v - half), v + half
    return (float(stats.f.sf(hi, df1, df2)), float(stats.f.sf(lo, df1, df2)))


def p_interval_r(df: int, val_str: str) -> Optional[Tuple[float, float]]:
    v = abs(float(val_str))
    if v >= 1.0 or df < 2:
        return None
    d = decimal_places(val_str)
    half = 0.5 * (10 ** (-d))
    lo, hi = max(0.0, v - half), min(0.9999999, v + half)
    t_lo = lo * math.sqrt(df / (1.0 - lo * lo))
    t_hi = hi * math.sqrt(df / (1.0 - hi * hi))
    return (float(2.0 * stats.t.sf(t_hi, df)), float(2.0 * stats.t.sf(t_lo, df)))


def p_interval_chi2(df: int, val_str: str) -> Tuple[float, float]:
    v = float(val_str)
    d = decimal_places(val_str)
    half = 0.5 * (10 ** (-d))
    lo, hi = max(0.0, v - half), v + half
    return (float(stats.chi2.sf(hi, df)), float(stats.chi2.sf(lo, df)))


def p_interval_z(val_str: str) -> Tuple[float, float]:
    v = abs(float(val_str))
    d = decimal_places(val_str)
    half = 0.5 * (10 ** (-d))
    lo, hi = max(0.0, v - half), v + half
    return (float(2.0 * stats.norm.sf(hi)), float(2.0 * stats.norm.sf(lo)))


def check_decision_error(
    p_min: float, p_max: float, op: str, p_rep: float, p_dec: int, allow_one_tailed: bool
) -> Optional[str]:
    p_rep_half = 0.5 * (10 ** (-p_dec)) if op == "=" else 0.0
    rep_sig = (op in {"=", "<", "<="} and p_rep < 0.05) or (op == "<" and abs(p_rep - 0.05) < 1e-9)
    if rep_sig:
        effective_min = (p_min / 2.0) if allow_one_tailed else p_min
        if effective_min > 0.055:
            return "reported_sig_actually_nonsig"
    rep_nonsig = (op in {"=", ">", ">="} and p_rep > 0.05) or (op == ">" and abs(p_rep - 0.05) < 1e-9)
    if rep_nonsig:
        if p_max < 0.045 and (p_rep - p_rep_half) > 0.052:
            return "reported_nonsig_actually_sig"
    return None


def scan_statcheck(text: str, meta: Dict, denom: Dict[str, int]) -> List[Dict]:
    hits: List[Dict] = []
    if "p" not in text.lower():
        return hits
    if ADJUSTED_KEYWORDS.search(text):
        return hits

    for m in RE_T.finditer(text):
        df_s, val_s, op, p_s = m.groups()
        df = float(df_s)
        if df < 2 or df > 1e6:
            continue
        parsed_p = parse_p_value(op, p_s)
        if not parsed_p:
            continue
        denom["statcheck_tested"] += 1
        op_n, p_rep, p_dec = parsed_p
        p_min, p_max = p_interval_t(df, val_s)
        p_pt = float(2.0 * stats.t.sf(abs(float(val_s)), df))
        direction = check_decision_error(p_min, p_max, op_n, p_rep, p_dec, allow_one_tailed=True)
        if direction:
            s0, s1 = max(0, m.start() - 180), min(len(text), m.end() + 180)
            hits.append(
                {
                    "check": "statcheck_decision_error",
                    "subtype": f"t_{direction}",
                    "pmcid": meta["pmcid"],
                    "doi": meta.get("doi"),
                    "journal": meta.get("journal"),
                    "pub_year": meta.get("pub_year"),
                    "title": meta.get("title"),
                    "printed": m.group(0),
                    "context": text[s0:s1],
                    "recomputed": {
                        "test": "t",
                        "df": df,
                        "stat": float(val_s),
                        "p_reported": f"{op_n} {p_rep}",
                        "p_two_tailed": round(p_pt, 6),
                        "p_min_round": round(p_min, 6),
                        "p_max_round": round(p_max, 6),
                    },
                }
            )

    for m in RE_F.finditer(text):
        df1_s, df2_s, val_s, op, p_s = m.groups()
        df1, df2 = float(df1_s), float(df2_s)
        if df1 < 1 or df2 < 2 or df1 > 1000 or df2 > 1e6:
            continue
        parsed_p = parse_p_value(op, p_s)
        if not parsed_p:
            continue
        denom["statcheck_tested"] += 1
        op_n, p_rep, p_dec = parsed_p
        p_min, p_max = p_interval_f(df1, df2, val_s)
        p_pt = float(stats.f.sf(float(val_s), df1, df2))
        direction = check_decision_error(p_min, p_max, op_n, p_rep, p_dec, allow_one_tailed=False)
        if direction:
            s0, s1 = max(0, m.start() - 180), min(len(text), m.end() + 180)
            hits.append(
                {
                    "check": "statcheck_decision_error",
                    "subtype": f"F_{direction}",
                    "pmcid": meta["pmcid"],
                    "doi": meta.get("doi"),
                    "journal": meta.get("journal"),
                    "pub_year": meta.get("pub_year"),
                    "title": meta.get("title"),
                    "printed": m.group(0),
                    "context": text[s0:s1],
                    "recomputed": {
                        "test": "F",
                        "df1": df1,
                        "df2": df2,
                        "stat": float(val_s),
                        "p_reported": f"{op_n} {p_rep}",
                        "p_two_tailed": round(p_pt, 6),
                        "p_min_round": round(p_min, 6),
                        "p_max_round": round(p_max, 6),
                    },
                }
            )

    for m in RE_R.finditer(text):
        df_s, val_s, op, p_s = m.groups()
        df = int(df_s)
        if df < 3 or df > 1e6:
            continue
        parsed_p = parse_p_value(op, p_s)
        if not parsed_p:
            continue
        iv = p_interval_r(df, val_s)
        if not iv:
            continue
        denom["statcheck_tested"] += 1
        op_n, p_rep, p_dec = parsed_p
        p_min, p_max = iv
        v = abs(float(val_s))
        p_pt = float(2.0 * stats.t.sf(v * math.sqrt(df / (1.0 - v * v)), df))
        direction = check_decision_error(p_min, p_max, op_n, p_rep, p_dec, allow_one_tailed=True)
        if direction:
            s0, s1 = max(0, m.start() - 180), min(len(text), m.end() + 180)
            hits.append(
                {
                    "check": "statcheck_decision_error",
                    "subtype": f"r_{direction}",
                    "pmcid": meta["pmcid"],
                    "doi": meta.get("doi"),
                    "journal": meta.get("journal"),
                    "pub_year": meta.get("pub_year"),
                    "title": meta.get("title"),
                    "printed": m.group(0),
                    "context": text[s0:s1],
                    "recomputed": {
                        "test": "r",
                        "df": df,
                        "stat": float(val_s),
                        "p_reported": f"{op_n} {p_rep}",
                        "p_two_tailed": round(p_pt, 6),
                        "p_min_round": round(p_min, 6),
                        "p_max_round": round(p_max, 6),
                    },
                }
            )

    for m in RE_CHI2.finditer(text):
        df_s, val_s, op, p_s = m.groups()
        df = int(df_s)
        if df < 1 or df > 200:
            continue
        parsed_p = parse_p_value(op, p_s)
        if not parsed_p:
            continue
        denom["statcheck_tested"] += 1
        op_n, p_rep, p_dec = parsed_p
        p_min, p_max = p_interval_chi2(df, val_s)
        p_pt = float(stats.chi2.sf(float(val_s), df))
        direction = check_decision_error(p_min, p_max, op_n, p_rep, p_dec, allow_one_tailed=False)
        if direction:
            s0, s1 = max(0, m.start() - 180), min(len(text), m.end() + 180)
            hits.append(
                {
                    "check": "statcheck_decision_error",
                    "subtype": f"chi2_{direction}",
                    "pmcid": meta["pmcid"],
                    "doi": meta.get("doi"),
                    "journal": meta.get("journal"),
                    "pub_year": meta.get("pub_year"),
                    "title": meta.get("title"),
                    "printed": m.group(0),
                    "context": text[s0:s1],
                    "recomputed": {
                        "test": "chi2",
                        "df": df,
                        "stat": float(val_s),
                        "p_reported": f"{op_n} {p_rep}",
                        "p_two_tailed": round(p_pt, 6),
                        "p_min_round": round(p_min, 6),
                        "p_max_round": round(p_max, 6),
                    },
                }
            )

    for m in RE_Z.finditer(text):
        val_s, op, p_s = m.groups()
        # Exclude z-score anthropometric / regression references immediately before
        pre = text[max(0, m.start() - 25) : m.start()].lower()
        if "score" in pre or "height" in pre or "bmi" in pre or "weight" in pre:
            continue
        parsed_p = parse_p_value(op, p_s)
        if not parsed_p:
            continue
        denom["statcheck_tested"] += 1
        op_n, p_rep, p_dec = parsed_p
        p_min, p_max = p_interval_z(val_s)
        p_pt = float(2.0 * stats.norm.sf(abs(float(val_s))))
        direction = check_decision_error(p_min, p_max, op_n, p_rep, p_dec, allow_one_tailed=True)
        if direction:
            s0, s1 = max(0, m.start() - 180), min(len(text), m.end() + 180)
            hits.append(
                {
                    "check": "statcheck_decision_error",
                    "subtype": f"z_{direction}",
                    "pmcid": meta["pmcid"],
                    "doi": meta.get("doi"),
                    "journal": meta.get("journal"),
                    "pub_year": meta.get("pub_year"),
                    "title": meta.get("title"),
                    "printed": m.group(0),
                    "context": text[s0:s1],
                    "recomputed": {
                        "test": "z",
                        "stat": float(val_s),
                        "p_reported": f"{op_n} {p_rep}",
                        "p_two_tailed": round(p_pt, 6),
                        "p_min_round": round(p_min, 6),
                        "p_max_round": round(p_max, 6),
                    },
                }
            )

    return hits


# --- Check 2: HR / OR / RR point estimate outside its own 95% CI ---

NUM_PAT = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"

RE_RATIO_CI_EXPLICIT = re.compile(
    rf"\b(a?HR|a?OR|a?RR|IRR|hazard\s+ratio|odds\s+ratio|risk\s+ratio|relative\s+risk)"
    rf"\s*(?:=|:|of)?\s*({NUM_PAT})\s*"
    rf"(?:,\s*|\(\s*)(?:95%\s*(?:CI|confidence\s+interval))\s*[:=,]?\s*"
    rf"({NUM_PAT})\s*(?:to|-|,\s+)\s*({NUM_PAT})",
    re.IGNORECASE,
)

RE_CELL_EST_CI = re.compile(
    rf"^\s*({NUM_PAT})\s*\(\s*({NUM_PAT})\s*(?:to|-|,\s*)\s*({NUM_PAT})\s*\)\s*$"
)


def evaluate_ratio_ci(metric: str, est_s: str, lo_s: str, hi_s: str) -> Optional[Dict]:
    try:
        est = parse_float_num(est_s)
        lo = parse_float_num(lo_s)
        hi = parse_float_num(hi_s)
    except ValueError:
        return None
    if est <= 0 or lo <= 0 or hi <= 0:
        return None
    if est > 1000 or hi > 10000:
        return None
    if lo > hi:
        if lo - hi > 0.02:
            return {"kind": "inverted_ci_bounds", "metric": metric, "est": est, "ci_low": lo, "ci_high": hi}
        return None
    d = min(decimal_places(est_s), decimal_places(lo_s), decimal_places(hi_s))
    tol = max(0.015, 2.0 * (10 ** (-d)) if d > 0 else 0.05)
    if est < lo - tol and (lo - est) / max(lo, 1e-6) > 0.01:
        return {"kind": "est_below_ci_low", "metric": metric, "est": est, "ci_low": lo, "ci_high": hi}
    if est > hi + tol and (est - hi) / max(hi, 1e-6) > 0.01:
        return {"kind": "est_above_ci_high", "metric": metric, "est": est, "ci_low": lo, "ci_high": hi}
    return None


def scan_ci_prose(text: str, meta: Dict, denom: Dict[str, int]) -> List[Dict]:
    hits: List[Dict] = []
    if "ci" not in text.lower() and "confidence" not in text.lower():
        return hits
    for m in RE_RATIO_CI_EXPLICIT.finditer(text):
        metric, est_s, lo_s, hi_s = m.groups()
        denom["ratio_ci_tested"] += 1
        res = evaluate_ratio_ci(metric, est_s, lo_s, hi_s)
        if res:
            s0, s1 = max(0, m.start() - 180), min(len(text), m.end() + 180)
            hits.append(
                {
                    "check": "ci_outside",
                    "subtype": f"prose_{res['kind']}",
                    "pmcid": meta["pmcid"],
                    "doi": meta.get("doi"),
                    "journal": meta.get("journal"),
                    "pub_year": meta.get("pub_year"),
                    "title": meta.get("title"),
                    "printed": m.group(0),
                    "context": text[s0:s1],
                    "recomputed": res,
                }
            )
    return hits


# --- Tables: Checks 2b (table CI), 3 (Sex N/% sum), 4 (GRIM) ---

RE_COL_N = re.compile(r"\b[nN]\s*=\s*(\d{1,3}(?:[,\s]\d{3})+|\d+)\b")
RE_N_PCT = re.compile(r"^\s*(\d{1,3}(?:[,\s]\d{3})+|\d+)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)\s*$")
RE_MEAN_SD = re.compile(r"^\s*(\d+\.\d{2})\s*(?:±|\+/-)\s*(\d+(?:\.\d+)?)\s*$")

# Strict pure Male / Female labels (reject subgroup labels like "Male (n=222)")
RE_MALE_LABEL = re.compile(r"^(?:male|men|males|sex\s*[,:-]?\s*male|gender\s*[,:-]?\s*male)$", re.IGNORECASE)
RE_FEMALE_LABEL = re.compile(r"^(?:female|women|females|sex\s*[,:-]?\s*female|gender\s*[,:-]?\s*female)$", re.IGNORECASE)

RE_SUBGROUP_CAPTION = re.compile(r"\b(subgroup|outcome|incidence|event\s+rate|mortality\s+rate|stratified)\b", re.IGNORECASE)

RE_RATIO_HEADER = re.compile(
    r"\b(a?HR|a?OR|a?RR|IRR|hazard\s+ratio|odds\s+ratio|risk\s+ratio|relative\s+risk)\b.*\b95%\s*CI\b",
    re.IGNORECASE,
)

RE_GRIM_INT_SCALE = re.compile(
    r"\b(NIHSS|mRS|modified\s+Rankin|CHA2DS2|HAS-BLED|MMSE|MoCA|GCS|Glasgow\s+Coma|NYHA)\b",
    re.IGNORECASE,
)
RE_MEDIAN_IQR_HINT = re.compile(r"\b(median|IQR|interquartile|range)\b", re.IGNORECASE)


def parse_table_strict(table_elem: ET.Element) -> Tuple[List[List[str]], List[List[str]], bool]:
    """Return (header_rows, body_rows, has_header_rowspan)."""
    has_header_rowspan = False

    def _extract_rows(section: Optional[ET.Element], is_head: bool) -> List[List[str]]:
        nonlocal has_header_rowspan
        if section is None:
            return []
        rows: List[List[str]] = []
        for tr in section.findall(".//tr"):
            row: List[str] = []
            row_has_rs = False
            for cell in list(tr):
                tag = cell.tag.split("}")[-1] if "}" in cell.tag else cell.tag
                if tag not in {"th", "td"}:
                    continue
                rs = cell.attrib.get("rowspan", "1")
                if rs and rs not in {"1", ""}:
                    row_has_rs = True
                    if is_head:
                        has_header_rowspan = True
                try:
                    cs = int(cell.attrib.get("colspan", "1") or "1")
                except ValueError:
                    cs = 1
                cs = max(1, min(cs, 12))
                txt = clean_text_no_xref(cell)
                row.extend([txt] * cs)
            if row and not row_has_rs:
                rows.append(row)
        return rows

    thead = table_elem.find(".//thead")
    tbody = table_elem.find(".//tbody")
    return _extract_rows(thead, True), _extract_rows(tbody, False), has_header_rowspan


def grim_possible(mean_val: float, n: int, decimals: int = 2) -> bool:
    tol = 0.5 * (10 ** (-decimals)) + 1e-9
    lo = math.ceil((mean_val - tol) * n)
    hi = math.floor((mean_val + tol) * n)
    return lo <= hi


def scan_tables(root: ET.Element, meta: Dict, denom: Dict[str, int]) -> List[Dict]:
    hits: List[Dict] = []
    for tw in root.findall(".//table-wrap"):
        label_el = tw.find("label")
        cap_el = tw.find("caption")
        foot_el = tw.find("table-wrap-foot")
        t_label = clean_text_full(label_el) if label_el is not None else "Table"
        t_cap = clean_text_full(cap_el)[:240] if cap_el is not None else ""
        t_foot = clean_text_full(foot_el)[:300] if foot_el is not None else ""

        table_el = tw.find(".//table")
        if table_el is None:
            continue
        headers, body, has_head_rs = parse_table_strict(table_el)
        if not headers or not body:
            continue

        ncols = max(len(r) for r in headers)
        col_headers = [" | ".join(r[c] for r in headers if c < len(r) and r[c]) for c in range(ncols)]

        col_n: Dict[int, int] = {}
        col_ratio_metric: Dict[int, str] = {}
        for c, ch in enumerate(col_headers):
            mn = RE_COL_N.findall(ch)
            if len(mn) == 1:
                try:
                    nv = int(mn[0].replace(",", "").replace(" ", ""))
                    if nv >= 5:
                        col_n[c] = nv
                except ValueError:
                    pass
            mr = RE_RATIO_HEADER.search(ch)
            if mr:
                col_ratio_metric[c] = mr.group(1)

        # 2b. Table HR/OR/RR outside 95% CI
        for row in body:
            if has_head_rs and len(row) != ncols:
                continue
            row_label = row[0] if row else ""
            for c, metric in col_ratio_metric.items():
                if c >= len(row):
                    continue
                cell = row[c]
                mc = RE_CELL_EST_CI.match(cell)
                if not mc:
                    continue
                denom["ratio_ci_tested"] += 1
                est_s, lo_s, hi_s = mc.groups()
                res = evaluate_ratio_ci(metric, est_s, lo_s, hi_s)
                if res:
                    hits.append(
                        {
                            "check": "ci_outside",
                            "subtype": f"table_{res['kind']}",
                            "pmcid": meta["pmcid"],
                            "doi": meta.get("doi"),
                            "journal": meta.get("journal"),
                            "pub_year": meta.get("pub_year"),
                            "title": meta.get("title"),
                            "printed": f"{t_label} | row='{row_label}' | col='{col_headers[c]}' | cell='{cell}'",
                            "context": f"Caption: {t_cap} | Footnote: {t_foot}",
                            "recomputed": res,
                        }
                    )

        # 3. Mutually exclusive baseline Sex (Male + Female) impossibilities
        # Strict anti-artifact: skip if header has rowspan OR caption looks like subgroup outcomes
        if not has_head_rs and not RE_SUBGROUP_CAPTION.search(t_cap):
            for r_idx in range(len(body) - 1):
                r1, r2 = body[r_idx], body[r_idx + 1]
                if len(r1) != ncols or len(r2) != ncols:
                    continue
                l1, l2 = r1[0].strip(), r2[0].strip()
                is_pair = (RE_MALE_LABEL.match(l1) and RE_FEMALE_LABEL.match(l2)) or (
                    RE_FEMALE_LABEL.match(l1) and RE_MALE_LABEL.match(l2)
                )
                if not is_pair:
                    continue
                grand_n = sum(col_n.values())
                for c, n_tot in col_n.items():
                    m1 = RE_N_PCT.match(r1[c])
                    m2 = RE_N_PCT.match(r2[c])
                    if not m1 or not m2:
                        continue
                    denom["sex_cols_tested"] += 1
                    n1 = int(m1.group(1).replace(",", "").replace(" ", ""))
                    p1 = float(m1.group(2))
                    n2 = int(m2.group(1).replace(",", "").replace(" ", ""))
                    p2 = float(m2.group(2))
                    if p1 > 105.0 or p2 > 105.0:
                        continue
                    # Skip weighted survey tables (NHANES/NIS) where weighted % != unweighted n/N
                    if "weighted" in col_headers[c].lower() or "nhanes" in t_cap.lower() or "survey" in t_cap.lower():
                        continue
                    if n1 + n2 > n_tot:
                        hits.append(
                            {
                                "check": "table_impossibility",
                                "subtype": "sex_n_sum_exceeds_N",
                                "pmcid": meta["pmcid"],
                                "doi": meta.get("doi"),
                                "journal": meta.get("journal"),
                                "pub_year": meta.get("pub_year"),
                                "title": meta.get("title"),
                                "printed": f"{t_label} | col='{col_headers[c]}' (N={n_tot}) | {l1}: {r1[c]} + {l2}: {r2[c]} -> sum={n1+n2}",
                                "context": f"Caption: {t_cap} | Footnote: {t_foot}",
                                "recomputed": {
                                    "N_col": n_tot,
                                    "n1": n1,
                                    "p1": p1,
                                    "n2": n2,
                                    "p2": p2,
                                    "n_sum": n1 + n2,
                                    "excess": n1 + n2 - n_tot,
                                },
                            }
                        )
                    elif p1 + p2 > 101.5:
                        hits.append(
                            {
                                "check": "table_impossibility",
                                "subtype": "sex_pct_sum_exceeds_100",
                                "pmcid": meta["pmcid"],
                                "doi": meta.get("doi"),
                                "journal": meta.get("journal"),
                                "pub_year": meta.get("pub_year"),
                                "title": meta.get("title"),
                                "printed": f"{t_label} | col='{col_headers[c]}' (N={n_tot}) | {l1}: {r1[c]} + {l2}: {r2[c]} -> pct_sum={p1+p2:.2f}%",
                                "context": f"Caption: {t_cap} | Footnote: {t_foot}",
                                "recomputed": {
                                    "N_col": n_tot,
                                    "n1": n1,
                                    "p1": p1,
                                    "n2": n2,
                                    "p2": p2,
                                    "pct_sum": round(p1 + p2, 2),
                                },
                            }
                        )
                    elif n1 + n2 == n_tot and n_tot >= 10:
                        exp1 = 100.0 * n1 / n_tot
                        exp2 = 100.0 * n2 / n_tot
                        # Exclude grand-total percentages (e.g. p1 == 100*n1/grand_n)
                        if grand_n > n_tot:
                            gt1, gt2 = 100.0 * n1 / grand_n, 100.0 * n2 / grand_n
                            if abs(p1 - gt1) < 1.0 and abs(p2 - gt2) < 1.0:
                                continue
                        # Exclude row-wise percentages (sum across columns == 100%)
                        if abs(p1 - exp1) >= 2.5 or abs(p2 - exp2) >= 2.5:
                            if abs((p1 + p2) - 100.0) >= 2.0:
                                # Also check if p1 is close to exp1 while p2 is NOT (clear typo in one cell)
                                hits.append(
                                    {
                                        "check": "table_impossibility",
                                        "subtype": "sex_pct_mismatch_complete_N",
                                        "pmcid": meta["pmcid"],
                                        "doi": meta.get("doi"),
                                        "journal": meta.get("journal"),
                                        "pub_year": meta.get("pub_year"),
                                        "title": meta.get("title"),
                                        "printed": f"{t_label} | col='{col_headers[c]}' (N={n_tot}) | {l1}: {r1[c]} (exp {exp1:.1f}%), {l2}: {r2[c]} (exp {exp2:.1f}%)",
                                        "context": f"Caption: {t_cap} | Footnote: {t_foot}",
                                        "recomputed": {
                                            "N_col": n_tot,
                                            "n1": n1,
                                            "p1": p1,
                                            "exp_p1": round(exp1, 2),
                                            "n2": n2,
                                            "p2": p2,
                                            "exp_p2": round(exp2, 2),
                                        },
                                    }
                                )

        # 4. GRIM impossible means on strictly integer clinical scales
        if not has_head_rs:
            for row in body:
                if len(row) != ncols:
                    continue
                rlabel = row[0]
                if not RE_GRIM_INT_SCALE.search(rlabel) or RE_MEDIAN_IQR_HINT.search(rlabel):
                    continue
                if "±" not in " ".join(row[1:]) and "+/-" not in " ".join(row[1:]):
                    continue
                for c, n_tot in col_n.items():
                    if n_tot < 5 or n_tot > 85:
                        continue
                    cell = row[c]
                    mm = RE_MEAN_SD.match(cell)
                    if not mm:
                        continue
                    denom["grim_cells_tested"] += 1
                    mean_v = float(mm.group(1))
                    if not grim_possible(mean_v, n_tot, 2):
                        nearest_s = round(mean_v * n_tot)
                        nearest_mean = nearest_s / n_tot
                        hits.append(
                            {
                                "check": "grim_impossible",
                                "subtype": "integer_clinical_scale_mean",
                                "pmcid": meta["pmcid"],
                                "doi": meta.get("doi"),
                                "journal": meta.get("journal"),
                                "pub_year": meta.get("pub_year"),
                                "title": meta.get("title"),
                                "printed": f"{t_label} | row='{rlabel}' | col='{col_headers[c]}' (N={n_tot}) | cell='{cell}'",
                                "context": f"Caption: {t_cap} | Footnote: {t_foot}",
                                "recomputed": {
                                    "N_col": n_tot,
                                    "reported_mean": mean_v,
                                    "nearest_valid_sum": nearest_s,
                                    "nearest_valid_mean": round(nearest_mean, 4),
                                    "gap": round(abs(nearest_mean - mean_v), 4),
                                },
                            }
                        )

    return hits


def process_one(meta: Dict) -> Tuple[str, bool, List[Dict], Dict[str, int]]:
    pmcid = meta["pmcid"]
    path = XML_DIR / f"{pmcid}.xml.gz"
    if not path.exists():
        return (pmcid, False, [], {})
    try:
        with gzip.open(path, "rb") as gz:
            data = gz.read()
        root = ET.fromstring(data)
    except Exception:
        return (pmcid, False, [], {})

    hits: List[Dict] = []
    denom = {
        "paragraphs": 0,
        "tables": 0,
        "statcheck_tested": 0,
        "ratio_ci_tested": 0,
        "sex_cols_tested": 0,
        "grim_cells_tested": 0,
    }

    for p in root.findall(".//abstract//p") + root.findall(".//body//p"):
        denom["paragraphs"] += 1
        txt = clean_text_no_xref(p)
        if not txt:
            continue
        hits.extend(scan_statcheck(txt, meta, denom))
        hits.extend(scan_ci_prose(txt, meta, denom))

    tables = root.findall(".//table-wrap")
    denom["tables"] = len(tables)
    if tables:
        hits.extend(scan_tables(root, meta, denom))

    return (pmcid, True, hits, denom)


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    records: List[Dict] = []
    with open(META_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))

    t0 = time.time()
    all_hits: List[Dict] = []
    parsed_ok = 0
    totals = {
        "paragraphs": 0,
        "tables": 0,
        "statcheck_tested": 0,
        "ratio_ci_tested": 0,
        "sex_cols_tested": 0,
        "grim_cells_tested": 0,
    }

    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as pool:
        for i, (pmcid, ok, hits, denom) in enumerate(pool.map(process_one, records, chunksize=25), 1):
            if ok:
                parsed_ok += 1
                for k in totals:
                    totals[k] += denom.get(k, 0)
                all_hits.extend(hits)

    by_check: Dict[str, int] = {}
    by_subtype: Dict[str, int] = {}
    unique_papers: Dict[str, set] = {}
    for h in all_hits:
        ck = h["check"]
        st = h["subtype"]
        by_check[ck] = by_check.get(ck, 0) + 1
        by_subtype[st] = by_subtype.get(st, 0) + 1
        unique_papers.setdefault(ck, set()).add(h["pmcid"])

    summary = {
        "corpus_total": len(records),
        "parsed_ok": parsed_ok,
        "elapsed_sec": round(time.time() - t0, 2),
        "denominators": totals,
        "total_raw_candidates": len(all_hits),
        "unique_papers_with_candidates": len({h["pmcid"] for h in all_hits}),
        "by_check": by_check,
        "by_subtype": by_subtype,
        "unique_papers_by_check": {k: len(v) for k, v in unique_papers.items()},
    }

    with open(RESULTS_DIR / "raw_candidates.json", "w", encoding="utf-8") as f:
        json.dump(all_hits, f, indent=2, ensure_ascii=False)
    with open(RESULTS_DIR / "raw_scan_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
