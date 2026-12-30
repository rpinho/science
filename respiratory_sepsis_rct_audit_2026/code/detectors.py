"""Independent, unadjusted two-group comparisons. A screen is not adjudication."""

import math
import re
from functools import lru_cache

try:
    from scipy.stats import fisher_exact
except ImportError:
    fisher_exact = None


def text(e):
    return (
        " ".join("".join(e.itertext()).replace("\u200b", "").replace("\u00ad", "").split())
        if e is not None
        else ""
    )


def exact(a, n, b, m):
    # Hypergeometric probability ordering, exact integer weights.
    k = a + b
    lo, hi = max(0, k - m), min(n, k)
    if hi - lo > 400 and fisher_exact:
        return float(fisher_exact([[a, n - a], [b, m - b]], alternative="two-sided").pvalue)
    obs = math.comb(n, a) * math.comb(m, b)
    w = math.comb(n, lo) * math.comb(m, k - lo)
    total = tail = 0
    for j in range(lo, hi + 1):
        total += w
        if w <= obs:
            tail += w
        w = w * (n - j) * (k - j) // ((j + 1) * (m - k + j + 1))
    return tail / total


@lru_cache(maxsize=30000)
def compare(a, n, b, m):
    assert 0 <= a <= n and 0 <= b <= m and min(n, m) > 0
    c, d = n - a, m - b
    den = n * m * (a + b) * (c + d)
    delta = abs(a * d - b * c)
    q = (n + m) * delta**2 / den if den else 0
    y = (n + m) * max(0, delta - (n + m) / 2) ** 2 / den if den else 0
    cells = [a, c, b, d]
    add = 0 if min(cells) else 0.5
    u, v, w, z = [x + add for x in cells]
    odds = u * z / (v * w)
    r = 1.959963984540054 * math.sqrt(sum(1 / x for x in [u, v, w, z]))
    return dict(
        fisher=exact(a, n, b, m),
        pearson_chi2=q,
        pearson=math.erfc(math.sqrt(q / 2)),
        yates_chi2=y,
        yates=math.erfc(math.sqrt(y / 2)),
        OR=odds,
        OR_Wald95=[odds * math.exp(-r), odds * math.exp(r)],
        cell_increment=add,
    )


NUM = r"(?:\d+(?:\.\d+)?|\.\d+)"
PVAL = r"(?P<op>[<>=≤≥]?)\s*(?P<p>0?\.\d+|[01](?:\.0+)?)(?![\d.]*\d)"


def flip(counts, match):
    p, op = float(match["p"]), match["op"]
    low = op in ("", "=", "<", "≤") and (p < 0.05 or (op == "<" and p == 0.05))
    high = op in ("", "=", ">", "≥") and (p > 0.12 or (op == ">" and p == 0.12))
    if not (low or high):
        return
    a, n, b, m = counts
    if not (min(m, n) > 0 and 0 <= a <= n and 0 <= b <= m and 0 < a + b < m + n):
        return
    s = compare(*counts)
    if (low and min(s["fisher"], s["pearson"]) > 0.12) or (
        high and max(s["fisher"], s["pearson"], s["yates"]) < 0.01
    ):
        return dict(counts=counts, printed_p=p, op=op or "=", **s)


def count(cell, n):
    s = re.sub(r"[*,†‡§# ]", "", cell)
    mt = re.fullmatch(r"(\d+)(?:/(\d+))?(?:[(\[](" + NUM + r")%?[)\]])?[a-z]?", s)
    if not mt:
        return
    k, d, pct = mt.groups()
    if not d and not pct:
        return
    if d and int(d) != n:
        return
    if pct and abs(float(pct) - 100 * int(k) / n) > 1.5 + 1e-10:
        return
    if int(k) <= n:
        return int(k)


def headers(table):
    rows = table.findall("./thead/tr")
    if not rows:
        rows = table.findall("./tbody/tr")[:1] or table.findall("./tr")[:1]
    grid = {}
    for i, tr in enumerate(rows):
        j = 0
        for cell in tr:
            while (i, j) in grid:
                j += 1
            for k in range(int(cell.get("rowspan") or 1)):
                for l in range(int(cell.get("colspan") or 1)):
                    grid[i + k, j + l] = text(cell)
            j += int(cell.get("colspan") or 1)
    return [
        " ".join(dict.fromkeys(grid.get((i, j), "") for i in range(len(rows)))).strip()
        for j in range(1 + max((b for a, b in grid), default=-1))
    ]


CI = re.compile(
    r"\b(?P<measure>(?:adjusted\s+|a)?(?:HR|RR|OR)|(?:adjusted )?(?:hazard ratio|risk ratio|relative risk|odds ratio))\b(?:\s*\([a-z]+\))?\s*(?:of|was|is|[=,:])?\s*(?P<est>"
    + NUM
    + r")\s*[,;:(\[]*\s*95\s*%\s*(?:CI|confidence interval)\s*[,;:=(\[]*\s*(?P<lo>"
    + NUM
    + r")\s*(?:[-–—−,;]|to)\s*(?P<hi>"
    + NUM
    + r")",
    re.I,
)
CELL_CI = re.compile(
    r"^\s*(?P<est>"
    + NUM
    + r")\s*[(\[]\s*(?P<lo>"
    + NUM
    + r")\s*(?:[-–—−,;]|to)\s*(?P<hi>"
    + NUM
    + r")\s*[)\]]",
    re.I,
)


def outside(mt, label):
    x, l, h = [float(mt[k]) for k in ["est", "lo", "hi"]]
    if h >= l and (x < l - 0.015 - 1e-10 or x > h + 0.015 + 1e-10):
        return dict(
            detector="CI_OUTSIDE",
            measure=label,
            estimate=x,
            ci=[l, h],
            opposite_side=x < 1 < l or h < 1 < x,
        )


INLINE = re.compile(
    r"(?<![\d./])(\d+)\s*/\s*(\d+)(?![\d/])[^;:!?/]{0,65}?\b(?:vs\.?|versus|compared (?:with|to))\s+[^;:!?/]{0,40}?(?<![\d./])(\d+)\s*/\s*(\d+)(?![\d/])[^/!?]{0,90}?\bp\s*(?:[- ]?value)?\s*"
    + PVAL,
    re.I,
)


def detect(root, stats):
    for iw, wrap in enumerate(root.iter("table-wrap")):
        for it, table in enumerate(wrap.iter("table")):
            stats["tables"] += 1
            hdr = headers(table)
            arms = []
            ps = []
            cis = []
            for j, s in enumerate(hdr):
                ns = re.findall(r"\bn\s*[=:]\s*([\d,]+)", s, re.I)
                if len(ns) == 1 and int(ns[0].replace(",", "") or 0) > 0:
                    arms.append((j, int(ns[0].replace(",", ""))))
                if re.fullmatch(r"p(?:[ -]?value)?[a-z*#†‡§.]*", s, re.I):
                    ps.append(j)
                if re.search(
                    r"\b(?:a?(?:RR|HR|OR)|odds ratio|risk ratio|hazard ratio)\b", s, re.I
                ) and re.search(r"95\s*%\s*CI", s, re.I):
                    cis.append(j)
            eligible = len(arms) == 2 and len(ps) == 1 and len(hdr) <= 7
            if not (eligible or cis):
                continue
            if eligible:
                stats["two_arm_tables"] += 1
            for ir, tr in enumerate(table.iter("tr")):
                if len(tr) != len(hdr) or any(
                    c.get("colspan", "1") != "1" or c.get("rowspan", "1") != "1" for c in tr
                ):
                    continue
                row = [text(c) for c in tr]

                def info():
                    return dict(
                        wrap=iw,
                        table=it,
                        row_index=ir,
                        caption=text(wrap.find("caption"))[:350],
                        headers=hdr,
                        row=row,
                    )

                for j in cis:
                    mt = CELL_CI.match(row[j])
                    if mt:
                        stats["ci_checked"] += 1
                        hit = outside(mt, hdr[j])
                        if hit:
                            yield dict(**info(), **hit)
                if not eligible:
                    continue
                (j, n), (k, m) = arms
                a, b = count(row[j], n), count(row[k], m)
                pv = re.fullmatch(r"\s*(?:p\s*)?" + PVAL + r"[ *†‡#§a-z]*", row[ps[0]], re.I)
                if a is None or b is None or not pv or a + b in (0, n + m):
                    continue
                stats["table_comparisons"] += 1
                hit = flip((a, n, b, m), pv)
                if hit:
                    yield dict(detector="TABLE_2X2_FLIP", **info(), **hit)
    for i, para in enumerate(root.findall("./front/article-meta/abstract//p") + root.findall("./body//p")):
        s = text(para)
        for mt in CI.finditer(re.sub(r"(?<=\d)·(?=\d)", ".", re.sub(r"(?<=\d),(?=\d{3}\.)", "", s))):
            stats["ci_checked"] += 1
            hit = outside(mt, mt["measure"])
            if hit:
                yield dict(paragraph=i, quote=mt[0], context=s[:850], **hit)
        for mt in INLINE.finditer(re.sub(r"(?<=\d)·(?=\d)", ".", s)):
            if re.search(r"\.\s+[A-Z][a-z]|\bp\s*[=<>].+\bp\s*[=<>]|μg|\bmg\b", mt[0]):
                continue
            stats["inline_comparisons"] += 1
            hit = flip(tuple(int(mt[j]) for j in range(1, 5)), mt)
            if hit:
                yield dict(detector="INLINE_2X2_FLIP", paragraph=i, quote=mt[0], context=s[:850], **hit)
