"""Two-sided independent-arm reconstructions and screening rules."""

import math
import os
import re
import sys
from pathlib import Path

try:
    from scipy import stats
    from scipy.special import stdtr
except ImportError:
    env = Path(__file__).resolve().parents[2] / ".venv/bin/python"
    if env.is_file() and Path(sys.executable) != env:
        os.execv(str(env), [str(env), *sys.argv])
    raise

from harvest_and_scan import txt


def binary(n, k):
    a, b = n
    c, d = k
    N = a + b
    s = c + d
    if s in (0, N):
        return dict(fisher=1.0, pearson=1.0, yates=1.0)
    z = abs(c * b - d * a)

    def tail(delta):
        return math.erfc(max(0, z - delta) * math.sqrt(N / (2 * a * b * s * (N - s))))

    return dict(
        fisher=float(stats.fisher_exact([[c, a - c], [d, b - d]]).pvalue),
        pearson=tail(0),
        yates=tail(N / 2),
    )


def continuous(n, means, sd):
    a, b = n
    x, y = sd
    u, v = x * x / a, y * y / b
    if not (u + v):
        return {}
    pooled = ((a - 1) * x * x + (b - 1) * y * y) / (a + b - 2)
    diff = means[0] - means[1]
    t = diff / math.sqrt(pooled * (1 / a + 1 / b))
    w = diff / math.sqrt(u + v)
    df = (u + v) ** 2 / (u * u / (a - 1) + v * v / (b - 1))
    return dict(
        t=t,
        student_df=a + b - 2,
        student=float(2 * stdtr(a + b - 2, -abs(t))),
        welch_t=w,
        welch_df=df,
        welch=float(2 * stdtr(df, -abs(w))),
    )


def grid(rows):
    spans = {}
    out = []
    for r, tr in enumerate(rows):
        cells = {}
        for (i, j), v in spans.items():
            if i == r:
                cells[j] = v
        j = 0
        for cell in tr:
            if cell.tag not in ("td", "th"):
                continue
            while j in cells:
                j += 1
            v = txt(cell)
            for _ in range(min(100, int(cell.get("colspan") or 1))):
                cells[j] = v
                for i in range(1, min(100, int(cell.get("rowspan") or 1))):
                    spans[r + i, j] = v
                j += 1
        out.append([cells.get(i, "") for i in range(max(cells, default=-1) + 1)])
    return out


def tables(x):
    for i, t in enumerate(x.findall("body//table-wrap")):
        h = grid(t.findall(".//thead/tr"))
        b = grid(t.findall(".//tbody/tr"))
        if not h and b:
            h = [b.pop(0)]
        if not h:
            continue
        headers = [
            " ".join(dict.fromkeys(row[j] for row in h if j < len(row))) for j in range(max(map(len, h)))
        ]
        yield dict(
            table_index=i,
            label=txt(t.find("label")),
            caption=txt(t.find("caption")),
            foot=txt(t.find("table-wrap-foot")),
            headers=headers,
            rows=b,
        )


num = r"(?:\d+(?:\.\d+)?|\.\d+)"
p_re = re.compile(r"^(?:p\s*)?([<>≤≥=]?)\s*(" + num + r")\s*[*†‡§#a-z⁎]*$", re.I)
k_re = re.compile(r"^(\d+)\s*[\[(]\s*(" + num + r")\s*%?\s*[\])]\s*[*†‡a-z]*$")
m_re = re.compile(r"^([+-]?" + num + r")\s*(?:±|\+\s*/\s*-)\s*(" + num + r")\s*[*†‡a-z]*$")
ci_re = re.compile(
    r"\b((?:a|c|adj\.?)?(?:HR|OR|RR|MD)|(?:adjusted )?(?:odds ratio|hazard ratio|risk ratio|relative risk|mean difference))\s*[,=:; (]*\s*(-?"
    + num
    + r")\s*[,;:(\[]*\s*95\s*%\s*(?:CI|confidence interval)\s*[,;:=\[(]*\s*(-?"
    + num
    + r")\s*(?:to|[-–—,;])\s*(-?"
    + num
    + r")",
    re.I,
)


def scan(x):
    for sec, path in [("abstract", "front/article-meta/abstract"), ("body", "body//p")]:
        for j, node in enumerate(x.findall(path)):
            s = txt(node)
            for m in ci_re.finditer(s):
                e, l, u = map(float, m.groups()[1:])
                if l <= u and not l <= e <= u:
                    yield dict(
                        detector="CI_OUTSIDE",
                        section=sec,
                        paragraph=j,
                        quote=m.group(),
                        context=s[max(0, m.start() - 75) : m.end() + 75],
                        estimate=e,
                        low=l,
                        high=u,
                    )
    for tab in tables(x):
        headers = tab["headers"]
        arms = [
            (i, int(m[1]))
            for i, h in enumerate(headers)
            if (m := re.search(r"\bn\s*=\s*(\d[\d,]*)", h.replace(",", ""), re.I))
        ]
        ps = [i for i, h in enumerate(headers) if re.search(r"(?i)(?:^|\b)p(?:\b|value|值)", h)]
        if len(arms) != 2 or len(ps) != 1:
            continue
        col, n = map(list, zip(*arms))
        if min(n) < 2:
            continue
        context = " ".join([tab["label"], tab["caption"], tab["foot"], *headers])
        skip_mean = bool(
            re.search(
                r"\b(?:SEM|SE|median|IQR|interquartile|standard error)\b|\btable\s*1\b|baseline characteristics|demograph",
                context,
                re.I,
            )
        )
        rows = tab.pop("rows")
        for j, row in enumerate(rows):
            if max(ps + col) >= len(row):
                continue
            p = p_re.match(re.sub(r"(?<=\.) +(?=\d)", "", row[ps[0]]))
            if not p:
                continue
            z = float(p[2])
            if z > 1:
                continue
            sig = p[1] not in (">", "≥") and (z < 0.05 or z == 0.05 and p[1] == "<")
            above = lambda v: p[1] not in ("<", "≤") and (z > v or z == v and p[1] == ">")
            values = [row[i] for i in col]
            rec = dict(
                tab, row_index=j, row=row, arm_columns=col, n=n, p_column=ps[0], p_printed=row[ps[0]]
            )
            kk = [k_re.match(v) for v in values]
            mm = [m_re.match(v) for v in values]
            if all(kk) and (sig or above(0.12)):
                k = [int(q[1]) for q in kk]
                pct = [float(q[2]) for q in kk]
                if any(c > a or abs(100 * c / a - b) > 1.5 for a, c, b in zip(n, k, pct)):
                    continue
                st = binary(n, k)
                if (sig and min(st["fisher"], st["pearson"]) > 0.12) or (
                    above(0.12) and max(st.values()) < 0.01
                ):
                    yield dict(rec, detector="TABLE_2X2_FLIP", k=k, pct=pct, statistics=st)
            if all(mm) and not skip_mean and (sig or above(0.15)):
                means = [float(q[1]) for q in mm]
                sd = [float(q[2]) for q in mm]
                st = continuous(n, means, sd)
                if st and (
                    (sig and min(st["student"], st["welch"]) > 0.15)
                    or (above(0.15) and max(st["student"], st["welch"]) < 0.005)
                ):
                    yield dict(rec, detector="TABLE_MEAN_SD_FLIP", means=means, sd=sd, statistics=st)
