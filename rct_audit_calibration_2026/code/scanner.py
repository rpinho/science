#!/usr/bin/env python3
"""Deterministic JATS XML statistical integrity scanner for RCT audits.

Version v1 is a unified calibration implementation combining the table detectors
from longevity_nutrition_rct_audit_2026/code/detectors.py (with a 0.015 CI margin
tolerance) and INLINE_2X2_FLIP from respiratory_sepsis_rct_audit_2026/code/detectors.py
(evaluating Fisher and Pearson on the inline branch). Individual historical domain
audits (such as pediatrics_fertility_rct_audit_2026/code/screening.py) used
domain-specific variants.

Version v2 is a development remediation patch addressing blind spots uncovered
during the rct_audit_calibration_2026 injection-recovery benchmark:
  1. Duplicated numeric table columns (DUPLICATED_COLUMN)
  2. Impossible percentages > 100% (removes the max(pct) <= 100 guard)
  3. Multi-arm (>=3 arms) one-way ANOVA F-test p-value flips (TABLE_ANOVA_FLIP)
"""

import math
import re
from collections import Counter
from math import erfc, exp, fsum, lgamma, log, log1p, sqrt
from xml.etree import ElementTree as ET

NUM = r"[+\-]?(?:\d+(?:\.\d+)?|\.\d+)"
PVAL_RE = r"(?P<op>[<>=≤≥]?)\s*(?P<p>0?\.\d+|[01](?:\.0+)?)(?![\d.]*\d)"
RATIO_RE = r"(?i)\b(?:a?HR|a?OR|a?RR|hazard ratio|odds ratio|risk ratio|relative risk)\b"
CI_TEXT_RE = re.compile(
    r"(?i)\b(a?HR|a?OR|a?RR|hazard ratio|odds ratio|risk ratio|relative risk)\b"
    r"\s*(?:\(95\s*%\s*CI\))?\s*(?:of|was|is|[=:,])?\s*([\d.]+)"
    r"[ ,;:\[(]+(?:95\s*%\s*(?:CI|confidence interval)[ ,;:=\[(]*)?"
    r"(\d*\.\d+|\d+)\s*(?:-|to|,)\s*(\d*\.\d+|\d+)"
)
INLINE_2X2_RE = re.compile(
    r"(?<![\d./])(\d+)\s*/\s*(\d+)(?![\d/])[^;:!?/]{0,65}?\b(?:vs\.?|versus|compared (?:with|to))\s+"
    r"[^;:!?/]{0,40}?(?<![\d./])(\d+)\s*/\s*(\d+)(?![\d/])[^/!?]{0,90}?\bp\s*(?:[- ]?value)?\s*"
    + PVAL_RE,
    re.I,
)


def txt(e):
    return " ".join("".join(e.itertext()).replace("\u200b", "").replace("\u00ad", "").split()) if e is not None else ""


def norm(s):
    return re.sub(r"\s+", " ", s.translate(str.maketrans("−–—‐‑﹣，％", "------,%"))).strip()


def exact_2x2(a, n, b, m):
    if not (0 <= a <= n and 0 <= b <= m and n * m > 0):
        raise ValueError("invalid 2x2 table")
    s = a + b
    total = n + m
    if s in (0, total):
        return dict(fisher=1.0, pearson=1.0, yates=1.0)

    def lc(x, k):
        return lgamma(x + 1) - lgamma(k + 1) - lgamma(x - k + 1)

    def weight(i):
        return lc(n, i) + lc(m, s - i)

    w0 = weight(a)
    mode = max(0, s - m, min(n, s, int((n + 1) * (s + 1) / (total + 2))))
    peak = weight(mode)
    masses = [weight(i) - peak for i in range(max(0, s - m), min(n, s) + 1)]
    pf = fsum(exp(w) for w in masses if w <= w0 - peak + 1e-8) / fsum(exp(w) for w in masses)
    d = abs(a * m - b * n)
    scale = sqrt(total / (2 * n * m * s * (total - s)))
    return dict(fisher=pf, pearson=erfc(d * scale), yates=erfc(max(d - total / 2, 0) * scale))


def beta_cf(a, b, x):
    def guard(v):
        return v if abs(v) > 1e-300 else 1e-300

    c = 1.0
    d = 1.0 / guard(1.0 - (a + b) * x / (a + 1.0))
    result = d
    for m in range(1, 10001):
        t = a + 2 * m
        for q in (m * (b - m) * x / ((t - 1) * t), -(a + m) * (a + b + m) * x / (t * (t + 1))):
            d = 1.0 / guard(1.0 + q * d)
            c = guard(1.0 + q / c)
            step = d * c
            result *= step
        if abs(step - 1.0) < 2e-14:
            return result
    raise ArithmeticError("beta fraction did not converge")


def betainc_reg(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    v = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log1p(-x))
    return v * beta_cf(a, b, x) / a if x < (a + 1.0) / (a + b + 2.0) else 1.0 - v * beta_cf(b, a, 1.0 - x) / b


def t_probability(t, df):
    if df <= 0:
        return 1.0
    x = df / (df + t * t)
    return betainc_reg(df / 2.0, 0.5, x)


def f_probability(f_stat, df1, df2):
    if f_stat <= 0.0 or df1 <= 0 or df2 <= 0:
        return 1.0
    x = df2 / (df2 + df1 * f_stat)
    return betainc_reg(df2 / 2.0, df1 / 2.0, x)


def means_2arm(x, s, n, y, r, m):
    v, w = s * s / n, r * r / m
    df = n + m - 2
    se = sqrt(((n - 1) * s * s + (m - 1) * r * r) / df * (1.0 / n + 1.0 / m))
    wd = (v + w) ** 2 / (v * v / (n - 1) + w * w / (m - 1)) if (v + w) > 0 else df
    t = (x - y) / se if se > 0 else 0.0
    u = (x - y) / sqrt(v + w) if (v + w) > 0 else 0.0
    return dict(
        student=t_probability(t, df),
        welch=t_probability(u, wd),
        student_t=t,
        welch_t=u,
        student_df=df,
        welch_df=wd,
    )


def anova_from_summary(groups):
    """One-way ANOVA from [(mean, sd, n), ...] with k >= 3 groups."""
    k = len(groups)
    total_n = sum(n for _, _, n in groups)
    if k < 3 or total_n <= k:
        return None
    grand_mean = sum(n * mu for mu, _, n in groups) / total_n
    ss_between = sum(n * (mu - grand_mean) ** 2 for mu, _, n in groups)
    ss_within = sum((n - 1) * (sd ** 2) for _, sd, n in groups)
    df1 = k - 1
    df2 = total_n - k
    if ss_within <= 0:
        return None
    ms_between = ss_between / df1
    ms_within = ss_within / df2
    f_stat = ms_between / ms_within
    return dict(f_stat=f_stat, df1=df1, df2=df2, anova_p=f_probability(f_stat, df1, df2))


def grid(table):
    pending = {}
    for tr in table.findall(".//tr"):
        row = {}
        for col, (left, val) in list(pending.items()):
            row[col] = val
            if left == 1:
                del pending[col]
            else:
                pending[col] = (left - 1, val)
        i = 0
        for x in tr:
            if x.tag not in ("th", "td"):
                continue
            while i in row:
                i += 1
            for _ in range(min(100, int(x.get("colspan", "1") or 1))):
                row[i] = txt(x)
                left = int(x.get("rowspan", "1") or 1) - 1
                if left > 0:
                    pending[i] = (left, txt(x))
                i += 1
        yield [row.get(j, "") for j in range(max(row, default=-1) + 1)]


def header(t):
    h = list(grid(t.find("thead"))) if t.find("thead") is not None else list(grid(t))[:1]
    return [
        " ".join(dict.fromkeys(r[i] for r in h if len(r) > i)).strip()
        for i in range(max(map(len, h), default=0))
    ]


def size(s):
    m = re.search(r"(?i)(?:\bn|(?<=\d)n|(?<=\))n|(?<=[a-z])n(?=\s*=))\.?\s*[:=]?\s*(\d[\d,]*)", s)
    if m:
        return int(m[1].rstrip(",").replace(",", ""))
    return None


def countval(s):
    m = re.fullmatch(r"(\d[\d,]*)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)\s*[*a-z†‡]*", norm(s))
    if m:
        return int(m[1].replace(",", "")), float(m[2])
    return None


def meanval(s):
    m = re.fullmatch(r"(" + NUM + r")\s*(?:±|\+/-|\()\s*(" + NUM + r")\s*\)?\s*[a-z*†‡#]*", norm(s))
    if m and float(m[2]) >= 0:
        return float(m[1]), float(m[2])
    return None


def pvalue(s):
    m = re.fullmatch(r"\s*(?:p\s*)?([=<>]?)\s*(" + NUM + r")\s*[a-z*†‡#§¶⁎]*", norm(s), re.I)
    if m and 0.0 <= float(m[2]) <= 1.0:
        return m[1], float(m[2])
    return None


def is_flip(p, ps, cut):
    op, v = p
    return (op != ">" and (v < 0.05 or (op == "<" and v == 0.05)) and min(ps) > cut) or (
        op != "<" and (v > cut or (op == ">" and v == cut)) and max(ps) < 0.01
    )


def ci_outlier(v):
    a, l, h = v
    return 0 <= l < h and (a < l - 0.015 - 1e-10 or a > h + 0.015 + 1e-10)


def scan_xml(root, name, version="v1", stats=None):
    """Scan a parsed PMC JATS ElementTree root and return list of flag dicts."""
    if stats is None:
        stats = Counter()
    flags = []

    def flag(kind, **data):
        flags.append(dict(pmc=name, detector=kind, **data))

    # 1. Prose CI_OUTSIDE and INLINE_2X2_FLIP
    for pi, p in enumerate(root.findall(".//abstract//p") + root.findall(".//body//p")):
        if p.find(".//table") is not None:
            continue
        line = norm(txt(p))
        for m in CI_TEXT_RE.finditer(line):
            try:
                v = list(map(float, m.groups()[1:]))
            except ValueError:
                continue
            if "95" in m[0] and "ci" in m[0].lower():
                stats["ci_checked"] += 1
                if ci_outlier(v):
                    flag("CI_OUTSIDE", quote=m[0], values=v, paragraph=pi)
        for m in INLINE_2X2_RE.finditer(re.sub(r"(?<=\d)·(?=\d)", ".", line)):
            if re.search(r"\.\s+[A-Z][a-z]|\bp\s*[=<>].+\bp\s*[=<>]|μg|\bmg\b", m[0]):
                continue
            a, n, b, mm = (int(m[j]) for j in range(1, 5))
            if not (min(n, mm) > 0 and 0 <= a <= n and 0 <= b <= mm and 0 < a + b < n + mm):
                continue
            stats["inline_comparisons"] += 1
            pv = exact_2x2(a, n, b, mm)
            op = m.group("op").replace("≤", "<").replace("≥", ">")
            val = float(m.group("p"))
            if is_flip((op, val), [pv["fisher"], pv["pearson"]], 0.12):
                flag("INLINE_2X2_FLIP", quote=m[0], counts=[a, n, b, mm], printed_p=val, tests=pv)

    # 2. Table checks
    seen_rows = {}
    for ti, w in enumerate(root.findall(".//table-wrap")):
        cap = txt(w.find("caption"))
        note = txt(w.find("table-wrap-foot"))
        t = w.find(".//table")
        if t is None:
            continue
        stats["tables"] += 1
        h = header(t)
        rows = list(grid(t))
        context = norm(" ".join([cap, *h, note]))
        sd = bool(re.search(r"\bSDs?\b|standard deviations?", context, re.I)) and not re.search(
            r"\bSEMs?\b|\bSE\b|standard error", context, re.I
        )
        pct = "%" in context
        ns = {i: size(s) for i, s in enumerate(h) if size(s) and size(s) > 1}
        totals = [i for i in ns if re.search(r"\b(overall|all|total|combined)\b", h[i], re.I)]
        arms = [i for i in ns if i not in totals]
        ps = [i for i, s in enumerate(h) if re.search(r"(?i)(?:^|\W)p(?:[a-e]?\b|value)", norm(s))]

        def add(kind, **values):
            flag(kind, table=ti, label=txt(w.find("label")), headers=h, **values)

        if len(arms) == 2 and len(totals) == 1 and sum(ns[i] for i in arms) != ns[totals[0]]:
            add("IMPOSSIBLE_COUNTS_PCT_DUP", reason="arm_sum", sizes=ns)

        # v2: Duplicated numeric outcome-table columns across distinct arm/data columns
        if version == "v2" and len(rows) >= 4:
            # Skip header rows (usually row 0 if thead absent, or rows identical to header)
            body_rows = rows[1:] if len(rows) > 1 else rows
            col_sigs = {}
            for c_idx in range(1, len(h)):
                vals = [norm(r[c_idx]) for r in body_rows if c_idx < len(r)]
                num_vals = [v for v in vals if re.search(r"\d[.±(]|\d\s+[(±]", v)]
                if len(num_vals) >= 3 and len(set(num_vals)) >= 3:
                    sig = tuple(vals)
                    if sig in col_sigs:
                        add(
                            "DUPLICATED_COLUMN",
                            reason="duplicate_column",
                            columns=[col_sigs[sig], c_idx],
                            n_numeric_cells=len(num_vals),
                        )
                    else:
                        col_sigs[sig] = c_idx

        for ri, row in enumerate(rows):
            if not row:
                continue
            sig = tuple(x for x in row if re.search(r"\d[.±(]|\d\s+[(±]", x))
            if len(sig) >= 2 and len(set(sig)) > 1 and len("".join(sig)) >= 14 and re.search("[1-9]", str(sig)):
                if sig in seen_rows and seen_rows[sig][2] != row[0] and not re.search(r"(?i)\bn\s*=", str(sig)):
                    add("IMPOSSIBLE_COUNTS_PCT_DUP", reason="duplicate", row=ri, cells=row, other=seen_rows[sig])
                else:
                    seen_rows[sig] = (ti, ri, row[0])

            for j, s in enumerate(row[: len(h)]):
                if re.search(RATIO_RE, h[j]) and re.search(r"95\s*%", context):
                    m = re.fullmatch(
                        r"([\d.]+)\s*[(\[]\s*([\d.]+)\s*(?:-|to|,)\s*([\d.]+)\s*[])]", norm(s)
                    )
                    if m:
                        try:
                            v = list(map(float, m.groups()))
                        except ValueError:
                            continue
                        stats["ci_checked"] += 1
                        if ci_outlier(v):
                            add("CI_OUTSIDE", row=ri, cells=row, values=v, column=j)

            # v2: Multi-arm (>=3 arms) ANOVA mean±SD flip
            if version == "v2" and len(arms) >= 3 and max(arms) < len(row):
                parsed_means = [meanval(row[ai]) for ai in arms]
                if all(parsed_means) and all(m[1] > 0 for m in parsed_means) and (sd or "±" in "".join(row[ai] for ai in arms)):
                    groups = [(m[0], m[1], ns[ai]) for m, ai in zip(parsed_means, arms)]
                    an = anova_from_summary(groups)
                    if an:
                        for pi in ps:
                            if pi >= len(row) or pi in arms:
                                continue
                            p = pvalue(row[pi])
                            if p and is_flip(p, [an["anova_p"]], 0.15):
                                stats["anova_comparisons"] += 1
                                add("TABLE_ANOVA_FLIP", row=ri, cells=row, sizes=[ns[ai] for ai in arms], columns=arms + [pi], tests=an)

            if len(arms) != 2 or max(arms) >= len(row):
                continue
            i, j = arms
            n, m = ns[i], ns[j]
            a, b = countval(row[i]), countval(row[j])
            u, v = meanval(row[i]), meanval(row[j])
            both = bool(a and b and (pct or "%" in row[i] + row[j]))
            ok = False
            if both:
                stats["count_pairs"] += 1
                errors = [abs(z[0] * 100.0 / k - z[1]) for z, k in [(a, n), (b, m)]]
                ok = max(errors) <= 1.5 and a[0] <= n and b[0] <= m and max(a[1], b[1]) <= 100.0
                if version == "v1":
                    # Exact verbatim v1 condition from longevity_nutrition_rct_audit_2026/code/detectors.py
                    if not ok and (min(errors) <= 1.5 or a[0] > n or b[0] > m) and max(a[1], b[1]) <= 100:
                        add(
                            "IMPOSSIBLE_COUNTS_PCT_DUP",
                            reason="count_percentage",
                            row=ri,
                            cells=row,
                            sizes=[n, m],
                            errors=errors,
                        )
                else:
                    # v2: removes max(pct) <= 100 blind spot and flags >100% explicitly
                    if not ok and (min(errors) <= 1.5 or a[0] > n or b[0] > m or max(a[1], b[1]) > 100.0):
                        add(
                            "IMPOSSIBLE_COUNTS_PCT_DUP",
                            reason="pct_gt_100" if max(a[1], b[1]) > 100.0 else "count_percentage",
                            row=ri,
                            cells=row,
                            sizes=[n, m],
                            errors=errors,
                        )

            for pi in ps:
                if pi >= len(row) or pi in arms:
                    continue
                p = pvalue(row[pi])
                if not p:
                    continue
                kw = dict(row=ri, cells=row, sizes=[n, m], columns=[i, j, pi])
                if ok:
                    stats["count_comparisons"] += 1
                    pv = exact_2x2(a[0], n, b[0], m)
                    if is_flip(p, list(pv.values()), 0.12):
                        add("TABLE_2X2_FLIP", **kw, tests=pv)
                sd_ok = sd if version == "v1" else (sd or "±" in row[i] + row[j])
                if sd_ok and u and v and u[1] + v[1] > 0 and not ok and not (both and ("%" in row[i] + row[j] or "%" in row[0])):
                    stats["sd_comparisons"] += 1
                    pv = means_2arm(*u, n, *v, m)
                    if is_flip(p, [pv["student"], pv["welch"]], 0.15):
                        add("TABLE_MEAN_SD_FLIP", **kw, tests=pv)

    return flags
