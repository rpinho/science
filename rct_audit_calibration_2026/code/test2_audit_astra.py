"""Run with Python 3.12, numpy and scipy. Audit only the frozen sample."""

import sys
from pathlib import Path
from itertools import combinations, zip_longest
from collections import defaultdict, Counter
import re
import math
import json
import hashlib
import xml.etree.ElementTree as ET
import scipy
from scipy import stats
import numpy as np

D = Path(__file__).resolve().parents[1] / "results"
data = json.loads((D / "test2_unflagged_50.json").read_text())
dossier = (D / "test2_unflagged_50_dossier.md").read_text()
P = {p["idx"]: p for p in data["papers"]}
assert (
    len(P) == 50
    and sum(len(p["tables"]) for p in P.values()) == 162
    and data["seed"] == 20261230
)


def flat(x):
    return " ".join("".join(x.itertext()).split())


def norm(s):
    s = re.sub(r"[−–—‐]", "-", s).replace(" ", " ")
    if re.match(r"^[1-9]\d{0,2},\d{3}\b", s):
        s = s.replace(",", "", 1)
    if re.fullmatch(r"0,\d+[*]?", s):
        s = s.replace(",", ".")
    return re.sub(r"\s+", " ", s.replace(".ß...ß", "±").replace(".ß", " ")).replace(
        "- ", "-"
    )


def f(x):
    return f"{x:.10g}"


num = r"[+\-]?(?:\d*\.\d+|\d+)"
pv = re.compile(r"(?i)\bp\s*(?:-?\s*value\s*)?([<>=≤≥])\s*(" + num + ")")
interval = re.compile(
    rf"({num})\s*%?\s*(?:[\(\[]\s*(?:95\s*%\s*CI[ ,:=]*)?|[, ]+95\s*%\s*CI[ ,:=\[\(]*)({num})\s*%?\s*(?:to|[-,;&])\s*({num})\s*%?"
)
pair = re.compile(rf"\(?({num})\s*(?:to|[-,;&])\s*({num})\)?")
frac = re.compile(r"(\d+)\s*/\s*(\d+)\s*\(\s*(\d*\.?\d+)\s*%?\)")
revfrac = re.compile(r"(\d*\.?\d+)\s*%\s*\(\s*(\d+)\s*/\s*(\d+)\)")
kp = re.compile(r"^(\d+)(?:\.0)?\s*\(\s*(\d*\.?\d+)\s*%?\)")
ms = re.compile(rf"^({num})\s*±\s*({num})")


def prec(x):
    return 0.5 * 10 ** (-len(x.split(".")[1]) if "." in x else 0) + 1e-9


# Optional diagnostic stream includes unadjudicated parsing hits.
def diagnostic(*args):
    if "--diagnostics" in sys.argv:
        import builtins

        builtins.print(*args)


def candidate(i, k, r, *args):
    diagnostic(i, k, r, *args)


def dist(a, b):
    if min(a, b) <= 0:
        return math.inf
    return abs(math.log(a / b))


T = {}
X = {}
Q = {}
cnt = Counter()
results = defaultdict(list)
Prose = defaultdict(list)


def pct(i, k, r, a, b, y):
    cnt["pct"] += 1
    if not b or a > b or abs(100 * a / b - float(y)) > max(prec(y), 0.10001):
        candidate(i, k, r, "pct", a, b, y, round(100 * a / b, 3) if b else None)


def checkci(i, k, r, a, b, c, s):
    cnt["triple"] += 1
    if not float(b) <= float(a) <= float(c):
        candidate(i, k, r, "bounds", s[:140])


def rr(i, k, r, a, b, c, p=None):
    a, b, c = map(float, (a, b, c))
    cnt["rr"] += 1
    if not 0 < b <= a <= c:
        candidate(i, k, r, "ratio", a, b, c)
    elif c > b:
        z = 3.919928 * math.log(a) / math.log(c / b)
        p0 = 2 * stats.norm.sf(abs(z))
        if abs(math.log(a * a / b / c)) > 0.045 or (
            p
            and re.fullmatch(num, p.strip("* "))
            and dist(float(p.strip("* ")), p0) > 0.85
        ):
            candidate(i, k, r, "logWald?", a, b, c, p, f(p0))


for i, p in P.items():
    xml = Path(p["xml_path"]).read_bytes()
    assert (
        hashlib.sha256(xml).hexdigest().startswith(p["xml_sha256"])
        and p["pmcid"] in dossier
    )
    root = ET.fromstring(xml)
    assert p["pmcid"][3:] in [
        flat(x).replace("PMC", "") for x in root.findall(".//article-id")
    ]
    tabs = root.findall(".//table")
    assert len(tabs) == p["n_tables"] + (i == 34)
    for k, tab in enumerate(tabs, 1):
        meta = p["tables"][k - 1] if k <= p["n_tables"] else dict(rows=[], headers=[])
        raw = [
            [flat(x) for x in row if x.tag in ("td", "th")]
            for row in tab.findall(".//tr")
        ]
        X[i, k] = raw
        R = meta["rows"] + raw[len(meta["rows"]) :]
        assert len(R) == len(raw)
        T[i, k] = R
        cnt["rawrows"] += len(raw)
        cnt["jsonrows"] += len(meta["rows"])
        H = meta["headers"]
        den = {}
        for j, h in enumerate(H):
            m = re.search(r"(?i)\bn\s*=\s*([\d,]+)", norm(h))
            if m:
                den[j] = int(m[1].replace(",", ""))
        if (i, k) == (8, 3):
            den = dict(
                enumerate(
                    [
                        139,
                        138,
                        70,
                        69,
                        134,
                        124,
                        65,
                        65,
                        118,
                        113,
                        59,
                        62,
                        114,
                        107,
                        58,
                        58,
                    ],
                    1,
                )
            )
        if (i, k) == (17, 1):
            den = {1: 20, 2: 20, 3: 40}
        if (i, k) == (20, 3):
            den = {1: 117, 2: 117}
        if (i, k) == (33, 2):
            den = {1: 90, 2: 85}
        if (i, k) == (36, 5):
            den = {1: 551, 2: 197, 3: 210, 5: 73, 6: 71}
        if (i, k) == (43, 3):
            den = {1: 119, 2: 126, 3: 133}
        for seq in (R, list(zip_longest(*R, fillvalue=""))):
            for a, b in combinations(range(len(seq)), 2):
                va = seq[a][1:]
                vb = seq[b][1:]
                if va == vb and any(re.search("[1-9]", x) for x in va):
                    candidate(i, k, a, "duplicate", b, seq[a][0][:25], seq[b][0][:25])
        for n, row in enumerate(R):
            row = list(map(norm, row))
            ctx = " ".join(row[:1])
            if i == 7 and k == 3:
                ctx = row[1]
            for j, s in enumerate(row):
                cnt["cells"] += 1
                if re.search(
                    r"(?i)^p(?:\b|[ -]?value)", H[j] if j < len(H) else ""
                ) or re.fullmatch(r"(?i)p( value)?", ctx.strip()):
                    if re.fullmatch(num, s) and not 0 <= float(s) <= 1:
                        candidate(i, k, n, "p outside", s)
                for m in interval.finditer(s):
                    checkci(i, k, n, *m.groups(), s)
                    h = (H[j] if j < len(H) else "") + " " + row[0]
                    if (
                        re.search(
                            r"\b(?:a?OR|a?RR|IRR|HR|[Rr]isk ratio|[Oo]dds ratio|[Rr]elative [Rr]isk)\b",
                            h,
                        )
                        and i not in (14, 19)
                        and j
                        and float(m[2]) > 0
                    ):
                        rr(
                            i,
                            k,
                            n,
                            *m.groups(),
                            row[j + 1] if j + 1 < len(row) else None,
                        )
                for m in frac.finditer(s):
                    pct(i, k, n, int(m[1]), int(m[2]), m[3])
                for m in revfrac.finditer(s):
                    pct(i, k, n, int(m[2]), int(m[3]), m[1])
                match = kp.match(s)
                if (
                    match
                    and j in den
                    and not re.search(r"(?i)\b(mean|median|IQR|SD|SE)\b", ctx)
                ):
                    pct(i, k, n, int(match[1]), den[j], match[2])
                if ms.search(s):
                    cnt["pm"] += 1
                    if float(ms.match(s)[2]) < 0:
                        candidate(i, k, n, "negative spread", s)
                if j and re.fullmatch(num, s.strip("ab")) and j + 1 < len(row):
                    a = s.strip("ab")
                    m = pair.fullmatch(row[j + 1])
                    if m:
                        checkci(i, k, n, a, *m.groups(), str(row))
                        if ((i == 24 and k >= 3) or i in (30, 34)) and not (
                            i == 34 and k == 3
                        ):
                            rr(
                                i,
                                k,
                                n,
                                a,
                                *m.groups(),
                                row[j + 2] if j + 2 < len(row) else None,
                            )
            if i == 44 and 4 <= k <= 6 and n and row[1]:
                rr(i, k, n, *row[1:5])
            if i == 45 and k == 4 and n and row[-1]:
                rr(i, k, n, *row[-3:], row[8])
            for s in set(map(norm, raw[n])) - set(row):
                for m in interval.finditer(s):
                    checkci(i, k, n, *m.groups(), s)
    for x in root.findall(".//table-wrap"):
        for note_xml in x.findall("table-wrap-foot") + x.findall("caption"):
            for m in interval.finditer(norm(flat(note_xml))):
                checkci(i, 0, -1, *m.groups(), m[0])
        x.clear()
    Q[i] = [
        flat(x) for x in root.findall(".//abstract//p") + root.findall(".//body//p")
    ]
    assert len(Q[i])
    # Preserve the source text. Check ratio syntax where CI labels precede the estimate.
    for n, q in enumerate(Q[i]):
        t = norm(q)
        for m in re.finditer(
            r"(?i)\b(?:a?HR|a?OR|a?RR|IRR|odds ratio|risk ratio|relative risk|hazard ratio)\b(?:\s*\[?95% CI\]?)?\s*[:=,]?\s*("
            + num
            + r")(?![.\d])\s*(?:[;,]\s*|[\[(]\s*)(?:95%?\s*CI[\]\[,:( =]*)?("
            + num
            + r")\s*[-,]\s*("
            + num
            + r")",
            t,
        ):
            a, b, c = map(float, m.groups())
            if b > 0 and c > 0:
                rr(i, 0, n, a, b, c)
    # Index every prose inequality and exact p against all plausible table occurrences.
    tableps = defaultdict(set)
    for (ii, k), R in T.items():
        if i != ii:
            continue
        for n, row in enumerate(R):
            for s in row:
                for m in re.finditer(
                    r"(?<![\d.])(?:[01]?\.\d+|[01])(?![\d.])", norm(s)
                ):
                    tableps[float(m[0])].add((k, n))
    for n, q in enumerate(Q[i]):
        s = norm(q)
        for m in interval.finditer(s):
            checkci(i, 0, n, *m.groups(), m[0])
        for m in frac.finditer(s):
            pct(i, 0, n, int(m[1]), int(m[2]), m[3])
        for m in revfrac.finditer(s):
            pct(i, 0, n, int(m[2]), int(m[3]), m[1])
        for m in pv.finditer(s):
            v = float(m[2])
            locations = tableps[v]
            Prose[i].append(
                (n, m[0], sorted(locations), s[max(0, m.start() - 65) : m.end() + 25])
            )
            if v > 1 or v < 0 or (m[1] == "=" and not locations):
                candidate(i, 0, n, "prose", s[max(0, m.start() - 52) : m.end() + 15])
diagnostic(cnt)


# Reproducible contrasts, including sensitivity tests which do not by themselves determine grades.
def exact3(K, N):
    # Fisher-Freeman-Halton conditional two-sided probability ordering, integer weights.
    M = sum(K)
    obs = math.prod(math.comb(n, k) for k, n in zip(K, N))
    total = 0
    for a in range(max(0, M - N[1] - N[2]), min(M, N[0]) + 1):
        for b in range(max(0, M - a - N[2]), min(M - a, N[1]) + 1):
            w = math.comb(N[0], a) * math.comb(N[1], b) * math.comb(N[2], M - a - b)
            if w <= obs:
                total += w
    return total / math.comb(sum(N), M)


def cat(i, label, K, N, printed="", exact=True):
    A = [[k, n - k] for k, n in zip(K, N)]
    if not 0 < sum(K) < sum(N):
        return
    ch = stats.chi2_contingency(A, correction=False)
    vals = [ch.pvalue]
    test = f"χ² {f(ch.statistic)}, p {f(ch.pvalue)}"
    if len(K) == 2 and exact:
        vals.extend([stats.chi2_contingency(A).pvalue, stats.fisher_exact(A).pvalue])
        test += f", Yates {f(vals[1])}, Fisher {f(vals[2])}"
    elif len(K) == 3 and max(N) < 200:
        vals.append(exact3(K, N))
        test += f", exact {f(vals[-1])}"
    res = f"{label} {' vs '.join(f'{k}/{n}' for k, n in zip(K, N))} → {test}"
    if printed:
        res += " · printed " + printed
    results[i].append(res)
    if (
        printed
        and re.fullmatch(r"\d*\.\d+", printed)
        and min(abs(float(printed) - v) for v in vals) > max(0.005, prec(printed))
    ):
        diagnostic("TEST", i, res)


def omnibus(i, label, A):
    ch = stats.chi2_contingency(A, correction=False)
    results[i].append(
        f"{label} {A} → Pearson χ²({ch.dof}) {f(ch.statistic)}, p {f(ch.pvalue)}"
    )


def cont(i, label, ma, sa, na, mb, sb, nb, printed=""):
    t, p = stats.ttest_ind_from_stats(ma, sa, na, mb, sb, nb)
    tw, pw = stats.ttest_ind_from_stats(ma, sa, na, mb, sb, nb, equal_var=False)
    res = f"{label} {ma} ± {sa} ({na}) vs {mb} ± {sb} ({nb}) → t({na + nb - 2}) {f(t)}, p {f(p)}, Welch t {f(tw)}, p {f(pw)}"
    if printed:
        res += " · printed " + printed
    results[i].append(res)
    if (
        printed
        and re.fullmatch(r"\d*\.\d+", printed)
        and min(abs(float(printed) - v) for v in (p, pw)) > max(0.012, prec(printed))
    ):
        diagnostic("TEST", i, res)


def n0(s):
    return int(re.match(r"\d+", s.replace(",", ""))[0])


def tag(k, n, row):
    return f"T{k} r{n} " + (row[0] if len(row[0]) <= 40 else row[0][:39] + "…")


def compare(i, k, n, cols, N, pindex=-1, mode="auto"):
    row = T[i, k][n]
    ss = [norm(row[c]) for c in cols]
    label = tag(k, n, row)
    y = row[pindex].strip("* abcd") if pindex is not None else ""
    if mode == "sd":
        ss = [s.replace(" (", "±").rstrip(")") for s in ss]
    if all(ms.match(s) for s in ss) and len(N) == 2:
        args = [
            v for s, x in zip(ss, N) for v in (*map(float, ms.match(s).groups()), x)
        ]
        cont(i, label, *args, y)
    elif mode == "count" or (
        all(kp.match(s) or s == "0" for s in ss) and any(kp.match(s) for s in ss)
    ):
        K = [n0(s) for s in ss]
        if all(x <= a for x, a in zip(K, N)):
            cat(i, label, K, N, y)


for i, k, N, cols in [
    (4, 2, [275, 277], [1, 2]),
    (10, 1, [37, 37], [1, 2]),
    (20, 1, [117] * 2, [1, 2]),
    (20, 3, [117] * 2, [1, 2]),
    (22, 1, [20, 21], [1, 2]),
    (25, 1, [105] * 2, [1, 2]),
    (30, 1, [92, 87], [1, 2]),
    (30, 2, [92, 87], [1, 2]),
    (31, 1, [77, 44], [1, 2]),
    (31, 2, [77, 44], [1, 2]),
    (33, 1, [90, 85], [2, 3]),
    (33, 2, [90, 85], [1, 2]),
    (37, 1, [54, 54], [2, 3]),
    (43, 2, [17, 18, 19], [1, 2, 3]),
    (43, 3, [119, 126, 133], [1, 2, 3]),
    (45, 1, [78, 78], [1, 2]),
    (47, 1, [65, 65], [1, 2]),
    (48, 2, [60, 60], [2, 3]),
    (49, 1, [159, 211], [1, 2]),
]:
    for n, row in enumerate(T[i, k][1:], 1):
        if (
            (i, k, n) in [(30, 2, 19), (37, 1, 1), (37, 1, 7), (30, 1, 22)]
            or "median" in row[0].lower()
            or (i == 49 and n in [4, 5, 7, 14, 15])
        ):
            continue
        compare(
            i,
            k,
            n,
            cols,
            N,
            None
            if (
                (i == 20 and k == 1 and n >= 26)
                or (i == 25 and n in [5, 6, 7, 8, 10, 11, 12, 17, 18, 19, 20])
                or (i == 48 and n in [5, 6, 7, 8, 10, 11, 12])
            )
            else -1,
            mode="sd" if i == 49 and n in (1, 2, 8, 10) else "auto",
        )
for i, k, rows, N in [
    (4, 3, [7, 16, 19], [228, 239]),
    (22, 2, range(2, 12), [20, 21]),
    (25, 2, [1, 2, 9], [105] * 2),
    (25, 3, [2, 3, 14, 15, 17, 18, 19, 27, 28, 30, 32, 37, 39, 41, 43, 44], [105] * 2),
    (30, 1, [22], [58, 59]),
    (30, 2, [19], [56, 40]),
    (42, 2, [8, 16], [56, 55]),
    (45, 2, [2, 4], [75, 75]),
]:
    for n in rows:
        compare(
            i, k, n, [1, 2], N, None if i == 45 else -1, "count" if i == 22 else "auto"
        )
for k in (2, 3):
    for n, row in enumerate(T[32, k]):
        if row[1].isdigit() and row[3].isdigit() and (k == 2 or row[-1].endswith("a")):
            compare(32, k, n, [2, 4], [int(row[1]), int(row[3])], mode="sd")
for n in [1, 7]:
    compare(37, 1, n, [2, 3], [54] * 2, mode="sd")
for k in (3, 4, 5):
    for j in range(1, len(T[47, k][2])):
        a, b = [
            list(map(float, ms.match(norm(T[47, k][n][j])).groups())) for n in (2, 3)
        ]
        cont(47, f"T{k} c{j}", *a, 65, *b, 65, T[47, k][5][j])
for n in (3, 7):
    cat(
        9,
        f"T2 r{n}",
        [int(T[9, 2][n][j]) for j in [1, 3, 5]],
        [53] * 3,
        T[9, 2][n][-1].replace(",", "."),
    )
for n, row in enumerate(T[9, 4][3:], 3):
    K = [int(row[j]) for j in (1, 3, 5)]
    assert sum(K) == int(row[7])
    for j, a in enumerate(K):
        pct(9, 4, n, a, 53, row[2 * j + 2].replace(",", "."))
    cat(9, tag(4, n, row), K, [53] * 3, row[-1].replace(",", ".").strip("*"))
for n, row in enumerate(T[36, 5][2:8], 2):
    for a, b, N in [(2, 3, [197, 210]), (5, 6, [73, 71])]:
        compare(36, 5, n, [a, b], N, b + 1, "count")
for i, k in [
    (18, 3),
    (26, 2),
    (26, 3),
    (26, 5),
    (26, 6),
    (35, 3),
    (38, 2),
    (44, 3),
    (46, 2),
    (46, 3),
]:
    for n, row in enumerate(T[i, k]):
        if (i, k, n) == (44, 3, 5):
            continue  # shares of one event total
        pairs = []
        for s in row[1:]:
            m = re.search(r"(\d+)\s*/\s*(\d+)", s)
            if m and int(m[2]) > 0 and int(m[1]) <= int(m[2]):
                pairs.append(tuple(map(int, m.groups())))
        if len(pairs) >= 2:
            for j in range(0, len(pairs), 3):
                K, N = zip(*pairs[j : j + 3])
                if len(N) > 1:
                    cat(
                        i,
                        tag(k, n, row),
                        K,
                        N,
                        row[-1].strip("*") if i == 18 else "",
                        exact=i != 26,
                    )
for k in (3, 4, 5):
    for n, row in enumerate(T[24, k]):
        if n not in (
            [2, 3, 4, 5, 7, 8, 10, 11, 12, 13, 15, 16, 17, 18]
            if k == 3
            else [2, 3, 4, 5, 7, 8] + ([10] if k == 5 else [])
        ):
            continue
        if k == 3:
            N = {7: [153, 130], 8: [126, 111], 5: [465, 460], 13: [465, 460]}.get(
                n, [465, 461] if n < 15 else [467, 466]
            )
        if k == 4:
            N = {7: [148, 135], 8: [123, 114], 5: [452, 470]}.get(n, [452, 471])
        if k == 5:
            N = {7: [143, 112], 8: [119, 96], 10: [435, 413]}.get(n, [371, 343])
        a, b = [n0(row[j]) for j in ([2, 4] if k == 3 else [1, 2])]
        v = (a / N[0]) / (b / N[1])
        w = 1.959964 * math.sqrt(1 / a - 1 / N[0] + 1 / b - 1 / N[1])
        results[24].append(
            f"T{k} r{n} {a}/{N[0]} vs {b}/{N[1]} → RR {f(v)} [{f(v * math.exp(-w))}, {f(v * math.exp(w))}] · printed {row[-2]} {row[-1]}"
        )
        if abs(v - float(row[-2])) > 0.007:
            diagnostic("TEST", results[24][-1])
for i, label, k, n in [
    (3, "Failures inferred", [7, 5], [109] * 2),
    (3, "Reinfections inferred", [31, 33], [109] * 2),
    (9, "Two vs three doses", [43, 51], [53] * 2),
    (12, "SSI randomized", [10, 6], [162, 161]),
    (12, "SSI table strata", [10, 6], [162, 158]),
    (18, "Re-engaged, site sums", [526, 394], [958, 935]),
    (18, "Re-engaged, prose", [525, 394], [958, 935]),
    (18, "Retained", [490, 435], [958, 935]),
    (22, "Critical rSO₂", [6, 6], [20, 21]),
    (22, "Ephedrine", [4, 4], [20, 21]),
    (25, "CTG instrumental", [4, 14], [6, 16]),
    (29, "Mf known, any AE", [1421, 1705], [11786, 14229]),
    (42, "IPSS day 15", [27, 24], [56, 55]),
    (42, "IPSS day 30", [8, 19], [56, 55]),
    (48, "Han 1", [56, 36], [60, 60]),
    (48, "Han 1 subset", [22, 11], [24, 18]),
    (49, "Cesarean", [116, 123], [159, 211]),
]:
    cat(i, label, k, n)
for j in [1, 2, 3]:
    cat(47, f"T2 c{j}", [n0(T[47, 2][r][j]) for r in (1, 2)], [65] * 2, T[47, 2][4][j])
for i, label, A in [
    (4, "Year 1", [[149, 44, 18, 17], [127, 48, 37, 27]]),
    (4, "Year 2", [[106, 86, 27, 9], [40, 62, 75, 62]]),
    (
        20,
        "Sepsis source (inferred)",
        [[68, 15, 7, 6, 4, 2, 13, 2], [74, 6, 3, 7, 1, 3, 19, 4]],
    ),
    (22, "ASA", [[11, 7, 2], [14, 6, 1]]),
    (25, "Delivery", [[56, 43, 6], [39, 50, 16]]),
    (25, "CTG", [[65, 32, 8], [64, 30, 11]]),
    (48, "BMI classes", [[8, 28, 10, 14], [9, 33, 9, 9]]),
    (
        49,
        "Breastfeeding, compatible with totals and approximate percentages",
        [[40, 21, 53], [56, 20, 75]],
    ),
]:
    omnibus(i, label, A)
for k, rows in [(1, [4, 5, 7, 14, 15]), (2, range(1, 8))]:
    for n in rows:
        A = [[int(y) for y in re.findall(r"(\d+) \(", s)] for s in T[49, k][n][1:3]]
        omnibus(49, f"T{k} r{n}", A)
        for col, s in zip(A, T[49, k][n][1:3]):
            for y, z in zip(col, re.findall(r"\(([\d.]+)\)", s)):
                pct(49, k, n, y, sum(col), z)
for j in range(1, 5):
    for k in (2, 3, 4):
        Z = [kp.match(T[39, k][r][j]) for r in (2, 3)]
        K = [int(m[1]) for m in Z]
        N = [round(100 * int(m[1]) / float(m[2])) for m in Z]
        cat(39, f"T{k} c{j} implied n", K, N, T[39, k][4][j])
# Joint checks and local denominators, including tables with nonstandard layouts.
for i, k, arm, total in [
    (5, 1, [2, 3], 1),
    (13, 1, [1, 2, 3], 4),
    (15, 2, [1, 2], 3),
    (15, 4, [1, 2], 3),
    (17, 1, [1, 2], 3),
    (18, 2, [1, 2], 3),
    (26, 1, [1, 2, 3], 4),
    (35, 1, [2, 3], 1),
    (35, 2, [3, 5], 1),
    (35, 5, [2, 3], 1),
    (36, 1, [2, 3], 1),
    (36, 1, [6, 7], 5),
    (36, 5, [2, 3, 5, 6], 1),
    (36, 6, [1, 2, 3, 4], 5),
    (41, 1, [2, 3, 4], 1),
    (44, 7, [1, 2], 3),
]:
    for n, row in enumerate(T[i, k]):
        if len(row) <= max(arm + [total]) or (i == 13 and n in (17, 24)):
            continue
        cells = [row[j] for j in arm + [total]]
        if all(re.fullmatch(r"\d+(?:\.0)?(?:\s*\(<?\s*[.\d]+%?\))?", s) for s in cells):
            values = list(map(n0, cells))
            cnt["sums"] += 1
            if sum(values[:-1]) != values[-1]:
                diagnostic("SUM", i, k, n, values)
for i, k, first, last, cols, expected in [
    (1, 1, 8, 13, [1, 2, 3], [12, 15, 15]),
    (4, 3, 3, 6, [1, 2], [228, 239]),
    (4, 3, 12, 15, [1, 2], [228, 239]),
    (7, 2, 4, 7, [1, 3, 5], [50, 25, 25]),
    (8, 1, 2, 4, [1, 2, 3, 4], [115, 114, 58, 57]),
    (9, 1, 3, 6, [1, 2, 3], [53] * 3),
    (9, 1, 13, 18, [1, 2, 3], [53] * 3),
    (17, 1, 16, 22, [1, 2], [20, 20]),
    (19, 1, 33, 36, [1], [25]),
    (22, 2, 2, 11, [1, 2], [20, 21]),
    (25, 3, 5, 8, [1, 2], [105] * 2),
    (25, 3, 17, 19, [1, 2], [105] * 2),
    (26, 1, 16, 20, [1, 2, 3], [296, 336, 328]),
    (29, 2, 2, 6, [1, 2], [12280, 14556]),
    (29, 4, 1, 5, [1, 2, 3, 4, 5, 6, 7], [26186, 3147, 2863, 257, 21, 0, 6]),
    (35, 1, 2, 5, [1, 2, 3], [560, 292, 268]),
    (36, 6, 3, 6, [1, 2, 3, 4, 5], [1, 11, 27, 176, 213]),
    (43, 1, 5, 10, [1], [54]),
    (43, 1, 12, 14, [1], [54]),
    (43, 3, 2, 8, [1, 2, 3], [6, 11, 22]),
    (44, 7, 1, 17, [1, 2, 3], [42, 29, 71]),
    (45, 3, 1, 6, [1, 2], [20, 10]),
    (48, 2, 5, 8, [2, 3], [60, 60]),
]:
    values = [
        sum(
            n0(T[i, k][n][j])
            for n in range(first, last + 1)
            if re.match(r"\d", T[i, k][n][j])
        )
        for j in cols
    ]
    cnt["sums"] += len(cols)
    if expected != values:
        diagnostic("SUM", i, k, first, last, values, expected)
for i, k, start, cols in [
    (18, 2, s, [1, 2, 3])
    for s in (22, 27, 32, 37, 48, 54, 60, 66, 79, 84, 89, 94, 100, 106, 112, 118)
]:
    for j in cols:
        cells = [
            kp.match(T[i, k][n][j])
            for n in range(
                start, start + (5 if 48 <= start <= 66 or start >= 100 else 4)
            )
        ]
        total = sum(int(m[1]) for m in cells)
        for m in cells:
            pct(i, k, start, int(m[1]), total, m[2])
for i, k, den in [
    (27, 3, {1: 150, 2: 150, 3: 288, 4: 150}),
    (50, 3, {2: 22, 3: 23, 4: 22, 5: 23}),
    (43, 1, {1: 54}),
    (44, 2, {1: 44, 2: 46}),
]:
    for n, row in enumerate(T[i, k]):
        if i == 50 and n > 15:
            continue
        for j, N in den.items():
            if j < len(row) and (m := kp.match(row[j])):
                pct(i, k, n, int(m[1]), N, m[2])
for n, row in enumerate(T[38, 1]):
    if len(row) != 4:
        continue
    m = [re.fullmatch(r"(\d+)%?\s*\((\d+)\)", s) for s in row[1:]]
    if all(m):
        for y, N in zip(m, (25, 20, 45)):
            pct(38, 1, n, int(y[2]), N, y[1])
        if int(m[0][2]) + int(m[1][2]) != int(m[2][2]):
            diagnostic("SUM", 38, 1, n)
for k in (3, 4):
    for n, row in enumerate(T[29, k][1:], 1):
        j = 2 if k == 3 else 1
        for s in row[j + 1 :]:
            if m := kp.match(norm(s)):
                pct(29, k, n, int(m[1]), n0(row[j]), m[2])
for n in (2, 5, 9, 12, 16, 19):
    for j in range(2, 6):
        v = sum(float(T[35, 4][r][j].strip("%")) for r in range(n, n + 3))
        if abs(v - 100) > 0.151:
            diagnostic("SUM", 35, 4, n, j, v)
for k in (2, 3):
    for n, row in enumerate(T[46, k]):
        if (m := frac.match(row[1])) and (u := frac.match(row[2])):
            rd = 100 * (int(m[1]) / int(m[2]) - int(u[1]) / int(u[2]))
            assert abs(rd - float(norm(row[3]).split()[0])) < 0.051
for k in [4, 5]:
    for n in (2, 7, 12):
        for a, b, md in zip(*T[4, k][n : n + 3]):
            if ms.match(a) and ms.match(b):
                assert (
                    abs(
                        float(ms.match(a)[1])
                        - float(ms.match(b)[1])
                        - float(norm(md).split()[0])
                    )
                    < 0.016
                )
for j in [1, 2, 3]:
    results[9].append(
        f"T3 dose {j}, age strata → "
        + str(sum(int(T[9, 3][n][3 * j - 2]) for n in range(7, 11)))
        + " cures"
    )
for n in (3, 4, 7, 8):
    row = T[38, 2][n]
    a, b, c, d = [int(z) for s in row[1:3] for z in revfrac.search(s).groups()[1:]]
    a, c = b - a, d - c
    v = a * d / (b * c)
    se = math.sqrt(1 / a - 1 / b + 1 / c - 1 / d)
    results[38].append(
        f"T2 r{n} failure RR {f(v)} [{f(v * math.exp(-1.959964 * se))}, {f(v * math.exp(1.959964 * se))}], log-Wald p {f(2 * stats.norm.sf(abs(math.log(v) / se)))}"
    )
for i, label, K, N in [
    (17, "90 d", [11, 9], [19, 20]),
    (17, "1 y", [15, 12], [19, 20]),
    (43, "A vs C, FI", [2, 10], [17, 19]),
    (43, "A vs B, FI", [2, 4], [17, 18]),
    (43, "B vs C, FI", [4, 10], [18, 19]),
    (33, "Satisfaction, 70 implied by truncated percent", [60, 70], [90, 85]),
]:
    cat(i, label, K, N)
for i, label, A in [
    (25, "Ethnicity", [[74, 19, 8, 4], [65, 29, 10, 1]]),
    (25, "Education", [[59, 28, 18], [62, 29, 14]]),
    (25, "Induction", [[35, 28, 29, 13], [44, 28, 24, 9]]),
    (48, "Mallampati", [[43, 16, 1], [40, 20, 0]]),
]:
    omnibus(i, label, A)
for n, row in enumerate(T[45, 4][1:10], 1):
    b, se = map(float, map(norm, row[3:5]))
    assert abs(math.log(float(row[9])) - b) < 0.005
    assert abs(2 * stats.norm.sf(abs(b / se)) - float(row[8])) < 0.003
for n, row in enumerate(T[7, 3]):
    if row[1] == "p value":
        for s in row[2:]:
            if s and not 0 <= float(s) <= 1:
                diagnostic("BAD P", 7, n, s)
cont(48, "Between-arm anxiety change", -22.07, 11.79, 60, 9.66, 11.83, 60)

diagnostic(cnt)
# Extra consistency diagnostics. The crude comparisons in the appendix are descriptive only.
for lab, K in [("≥1 first year", [79, 112]), ("≥3 second year", [9, 62])]:
    cat(4, lab, K, [228, 239])
for k in (3, 4):
    for n, row in enumerate(T[4, k]):
        if k == 4 and n in (2, 7, 12):
            for j in range(1, len(row)):
                a, b = [
                    tuple(map(float, ms.match(norm(T[4, k][r][j])).groups()))
                    for r in [n, n + 1]
                ]
                cont(4, f"T4 r{n} c{j}", *a, 228, *b, 239, T[4, k][n + 3][j])
for n in (2, 7, 12):
    for j in range(1, 8):
        a, b = [
            tuple(map(float, ms.match(norm(T[4, 5][r][j])).groups()))
            for r in [n, n + 1]
        ]
        cont(4, f"T5 r{n} c{j}", *a, 228, *b, 239, T[4, 5][n + 3][j])
for n, row in enumerate(T[14, 1][1:], 1):
    if n == 2:
        continue
    for j in (1, 3):
        a, s = map(float, ms.match(norm(row[j])).groups())
        w = stats.t.ppf(0.975, 24) * s / 5
        results[14].append(
            f"T1 r{n} c{j} unadjusted arm mean CI [{f(a - w)}, {f(a + w)}] · printed {row[j + 1]}"
        )
for n, row in enumerate(T[14, 2][2:], 2):
    for j, s in enumerate(row[1:7], 1):
        m = ms.match(norm(s))
        if m and (u := pair.search(norm(s)[m.end() :])):
            a, sd = map(float, m.groups())
            b, c = map(float, u.groups())
            if a < b or a > c:
                diagnostic("MEANBOUND", 14, n, j, s)
for n, row in enumerate(T[11, 2][2:], 2):
    if n == 7:
        continue
    a, b, c, d = [float(ms.match(norm(s))[1]) for s in row[1:5]]
    results[11].append(
        f"T2 r{n} displayed change contrast ({d} − {b}) − ({c} − {a}) = {f(d - b - c + a)} · printed {row[5]}"
    )
for i, k in [(1, 3), (1, 4)]:
    assert all(0 <= float(s) <= 100 for row in T[i, k][2:] for s in row[1:])
for n, row in enumerate(T[2, 2]):
    if not row[0].startswith("LS mean change"):
        continue
    for j in [1, 3]:
        if row[j] == "–":
            continue
        v = float(norm(row[j]).split()[0]) - float(norm(row[j + 1]).split()[0])
        nxt = T[2, 2][n + 1]
        ref = nxt[j if len(nxt) > 3 else (j + 1) // 2]
        results[2].append(
            f"T2 r{n} c{j} arm LS change difference {f(v)} · printed {ref}"
        )
for i, k, n, cols, N in [(7, 2, r, [1, 3, 5], [50, 25, 25]) for r in range(3, 12)]:
    row = T[i, k][n]
    assert int(row[1]) == int(row[3]) + int(row[5])
    for j, x in zip(cols, N):
        pct(i, k, n, int(row[j]), x, row[j + 1].strip("%"))
for n in [3, 4, 7, 8, 9, 10]:
    for j in [1, 4, 7]:
        row = T[9, 3][n]
        pct(9, 3, n, int(row[j]), int(row[j + 2]), row[j + 1].replace(",", "."))
for k in [2, 3]:
    for n, row in enumerate(T[46, k]):
        if not frac.match(row[1]):
            continue
        a, b, c, d = [int(z) for s in row[1:3] for z in frac.match(s).groups()[:2]]
        diff = a / b - c / d
        w = 1.959964 * math.sqrt(a * (b - a) / b**3 + c * (d - c) / d**3) + 0.5 * (
            1 / b + 1 / d
        )
        results[46].append(
            f"T{k} r{n} RD in points with continuity correction {f(100 * diff)} [{f(100 * (diff - w))}, {f(100 * (diff + w))}] · printed {row[3]}"
        )
for n in [1, 2, 3]:
    row = T[30, 4][n]
    a = float(row[1])
    b, c = map(float, pair.match(norm(row[2])).groups())
    z = math.log(a) * 3.919928 / math.log(c / b)
    results[30].append(
        f"T4 r{n} OR {a}, implied log-Wald p {f(2 * stats.norm.sf(abs(z)))} · printed {row[3]}"
    )
for i, a, b, c in [
    (17, 1.74, 0.81, 3.75),
    (17, 1.15, 0.49, 2.67),
    (20, 1.40, 0.85, 2.31),
    (29, 1.15, 0.87, 1.52),
    (44, 1.652, 0.975, 2.799),
]:
    results[i].append(
        f"Ratio {a} [{b}, {c}] → log-Wald diagnostic p {f(2 * stats.norm.sf(abs(3.919928 * math.log(a) / math.log(c / b))))}"
    )
for n in [1, 2, 3, 4]:
    a, b = [n0(T[39, 2][r][n]) for r in (2, 3)]
    N = [
        round(100 * int(m[1]) / float(m[2]))
        for m in [kp.match(T[39, 2][r][n]) for r in (2, 3)]
    ]
    args = [
        v
        for r, x in zip([2, 3], N)
        for v in (*map(float, ms.match(norm(T[39, 1][r][n])).groups()), x)
    ]
    cont(39, f"T1 c{n} assuming T2 denominators", *args, T[39, 1][4][n])
for i, k in [(25, 3), (45, 2)]:
    for n, row in enumerate(T[i, k]):
        if i == 25 and n not in [2, 14, 15, 17, 18, 19, 24, 27, 28, 30, 37]:
            continue
        if i == 45 and n != 2:
            continue
        a, c = [n0(s) for s in row[1:3]]
        b, d = [6, 16] if n == 24 else ([105, 105] if i == 25 else [75, 75])
        v = a * d / b / c
        w = 1.959964 * math.sqrt(1 / a + 1 / c - 1 / b - 1 / d)
        results[i].append(
            f"T{k} r{n} RR {f(v)}, log-Wald CI [{f(v * math.exp(-w))}, {f(v * math.exp(w))}] · printed {row[3 if i == 25 else 4]}"
        )

diagnostic("PROSE", sum(map(len, Prose.values())), sum(map(len, Q.values())))
# Adjudication after review of the original article text, methods, table spans and notes.
# The raw screens above are deliberately permissive. Only this ledger assigns levels.
audit = {}


def note(i, level, focus, detail, rows="", quotes=()):
    assert i not in audit
    audit[i] = (level, focus, detail, rows, quotes)


note(
    1,
    0,
    "Antibiotic concentrations",
    "Randomization totals 12 + 15 + 15 = 42. The overlapping exposure groups sum separately to 11 + 12 + 14 = 37 and 9 + 13 + 11 = 33. Patient coverage and sample coverage have different units. All PK estimates lie within their displayed intervals. Both modeled attainment grids stay within 0–100%.",
    "1.2,3,4 2.1 3.4 4.4",
    [(2, "84%")],
)
note(
    2,
    0,
    "Lung function",
    "Week 52 pre-bronchodilator FEV1 change contrast 0.23 − 0.10 = 0.13 L, inside 0.08–0.18. The two arm columns share one contrast via colspan. Subgroup changes have SEs, baseline data have SDs. Week 52 combined strata sum to 471 and 453.",
    "2.5,6,51 3.18",
    [(2, "0.13")],
)
note(
    3,
    1,
    "Recrudescence and reinfection",
    "The abstract and figure reverse the order of endpoints relative to the Results sentence. Treatment failure is assigned .768 in the endpoint-specific text. With 109 pairs, 6.4% and 4.6% imply 7 and 5, giving two-sided Fisher .767952. If all 38 recurrences classify into those two categories, 31 vs 33 reinfections give .881855. The precise .887 is unresolved. These paired assays do not support an independent reanalysis from marginals alone. No main table.",
    "",
    [(0, "0.887"), (8, "0.887"), (8, "6.4%")],
)
note(
    4,
    2,
    "COPD exacerbations",
    f"""The 52-week follow-up bins are mutually exclusive. The experimental counts sum to 228. Even putting every ≥3 case at exactly three gives 86 + 2×27 + 3×9 = 167 events, mean ≥ {167 / 228:.8f}. The reported 0.72 allows at most 0.725. The same minimal vector has sample SD {np.std(np.repeat(range(4), [106, 86, 27, 9]), ddof=1):.8f}. Increasing any top-bin value increases variance. Both figures contradict the displayed distribution. This is the primary event measure during follow-up. The treatment-year mean contrast gives pooled p = .002036.
 
The quoted χ² values 10.511 and 95.673 reproduce the four-category comparisons, not the binary proportions discussed beside them. Fewer than three and at least three are complementary, so they cannot give opposite significance decisions in the same binary comparison. A binary follow-up test gives p = 3.67×10⁻¹¹. T4 week 52 percent-predicted FEV1 and T5 week 26 dyspnea have interval/p tensions, but the methods allow rank tests. No primary reversal established.""",
    "3.3,4,5,6,7,12,13,14,15,16",
    [(25, "primary outcome"), (41, "10.511"), (42, "fewer than"), (42, "0.72")],
)
note(
    5,
    1,
    "Asthma quality of life",
    "T1 management mean 5.27 exceeds the printed range maximum .007. Both self-efficacy arm means print as 4.63, so 4.59 cannot be their weighted mean. Routine office totals fit 319 respondents. The adjusted 15-month quality-of-life contrast is 0.75 − 0.37 = 0.38. The treatment coefficient 0.25 is a separate model quantity.",
    "1.24,25",
    [(9, "0.75")],
)
note(
    6,
    0,
    "Khanya protocol",
    "Protocol. The RE-AIM table defines outcomes. Feasibility and adherence outcomes are prospective. No observed efficacy contrast to grade. Retained in the sample.",
    "",
    [(2, "Results")],
)
note(
    7,
    2,
    "Cerebral perfusion pressure",
    "T3 explicitly labels the control CPP row p value. At T0 the printed value 3.52 exceeds 1. CPP is one of the two central physiological outcomes. The direction in the prose also needs checking. Control medians at T3 and T5 are 78 and 77 against 76 at rest despite the word inferior. The direction of a paired rank contrast cannot be deduced from those marginal medians. No repair to .352 or .0352 is identifiable. This is a verified invalid result in a main outcome table, with no verified reversal.",
    "3.0,7,8,9",
    [(41, "inferior")],
)
note(
    8,
    0,
    "Japanese safety extension",
    "139 + 138 + 70 + 69 = 416. Each arm’s mild, moderate and severe counts sum to its any-event count. The four rates span 82.6–82.9%. Period-specific denominators decline. Patients can occur in multiple periods.",
    "1.1,2,3,4,10",
    [(2, "416")],
)
note(
    9,
    1,
    "Six-month cure",
    "The second dose arm’s T1 age counts sum to 43. T3 gives 1 + 27 + 20 + 5 = 53, consistent with the T1 percentages. In T4 swelling, exact 3×2 p = .975705 for 15, 17, 16 of 53 each, versus .701. Headache exact p = .028507. Six-month cures sum to 118 and the two- versus three-dose Fisher p = .028332 supports .03. Decimal commas are preserved.",
    "1.3,4,5,6 2.7 3.7,8,9,10 4.5,10",
    [(33, "24/53")],
)
note(
    10,
    1,
    "Cough score",
    "Prior-treatment p values in T1 rows 13–18 do not reproduce under the specified categorical test. Both 7 vs 7 and 12 vs 12 with equal n = 37 give p = 1 by Pearson or Fisher. The social-domain baseline Borg coefficient has an asymmetric CI, a possible sign typo only. The adjusted LCQ total −1.26 lies inside −2.69 to 0.17. No independent t-test substituted for the mixed model.",
    "1.15,16 2.3,5",
    [(16, "chi-square")],
)
note(
    11,
    1,
    "Cycling oxygen uptake",
    "The primary contrast is (596 − 226) − (729 − 237) = −122 mL/min. In T2 the ancillary lactate contrast is (1.7 − 1.0) − (2.4 − 1.0) = −0.7, but +0.7 is printed and exceeds the upper bound +0.1. PaO₂ also gives −0.5 from displayed means versus +0.5. These are sign problems in additional blood-gas measurements. I counted the lactate error as minor because it is ancillary to the named oxygen uptake, ventilation and hemodynamics outcomes and the CI and p remain nonsignificant. A definition counting all secondary lab values would raise this paper to L2. No refit of the crossover model.",
    "2.2,8,12",
    [(1, "main outcome"), (21, "blood gas")],
)
note(
    12,
    1,
    "Surgical site infection",
    "T2 and T3 mix a randomized total of 323 with strata totaling 81 + 82 + 81 + 76 = 320. T1 describes the randomized 323. The abstract and Results resolve the efficacy denominator as 162 + 158. Fisher p = .443297 reproduces .44, while the methods name χ² (Pearson .329682). T1 subgroup totals for liver disease give 8 and 11 versus 10 and 9, and myocardial infarction 4 and 5 versus 3 and 6. T2 prophylaxis and drainage percentages use the original strata. No change to the SSI finding.",
    "1.1,11,15 2.2,3,5,6 3.2",
    [(54, "6/158")],
)
note(
    13,
    0,
    "Trough FEV1 and dyspnea",
    "Trough contrasts of 66 and 141 mL have positive limits. T2 adjusted dyspnea contrasts 0.37 and 0.45 are compatible with the displayed LS means to their precision. Responder odds ratios are modeled. The T1 multiple-race cell 3/812 = 0.37% shown as 1% may reflect whole-percent allocation. No material discrepancy.",
    "2.3,4,6",
    [(2, "66 mL")],
)
note(
    14,
    2,
    "Hospitalization and asthma scores",
    f"""Hospitalization is one of three sample-size outcomes. T1 gives Bilevel 6.87 ± 4.6 vs HFNC 4.25 ± 1.37. The Results give 6.10 ± 1.97 vs 4.35 ± 1.37. The differences are 2.62 and 1.75 days. The abstract agrees more closely with the latter. These are incompatible unadjusted descriptions. A usual t interval for the first table mean with n = 25 has half-width {stats.t.ppf(0.975, 24) * 4.6 / 5:.6f}, versus .02 printed.
 
The systemic corticosteroid interval 25.76–25.72 is reversed and excludes 25.84. T2 has a reversed FEF interval and discharge PAS 5.2 with lower limit 5.27, above even the rounding ceiling 5.25. Adjusted between-group intervals cannot reconcile these within-arm entries. The shorter-stay direction agrees.""",
    "1.7,15,16 2.4,8",
    [(37, "sample size"), (48, "6.10")],
)
note(
    15,
    0,
    "Day 3 awake cough frequency",
    "The modified analysis set has 23 + 19 = 42 infected participants versus 46 randomized. The modeled difference is 2.4 − 2.7 = −0.3. The CI crosses zero, p .748 rounds to .75. Safety uses 23 per arm.",
    "2.10 3.2 4.1",
    [(23, "0.75")],
)
note(
    16,
    0,
    "Agrarian diet",
    "Cohorts total 36 + 21 + 9 = 66. Baseline medians are within IQRs. Diet composition values describe diets. LDL reductions at two and four weeks recur consistently in text. Individual longitudinal and microbiome results cannot be reconstructed.",
    "1.1,10 2.1",
    [(0, "0.4138")],
)
note(
    17,
    1,
    "Readmission",
    "The initial admission cause rows give 20 and 21 for groups of 20. Multiple causes might overlap, but even with overlap the combined COPD with/without infection count must be at least max(13,4) + max(5,9) = 22 across arms, above the narrative 18. Time to first readmission uses 19 vs 20, HR 1.74 within 0.81–3.75. Fisher tests reproduce .53 and .30 for the two secondary windows.",
    "1.16,17",
    [(33, "18 patients"), (35, "1.74")],
)
note(
    18,
    2,
    "90-day re-engagement",
    "T3 swaps the all-sites Black and Hispanic re-engagement results relative to T2 and the site rows. Black intervention denominators add to 123 + 134 + 203 = 460 with 55 + 68 + 132 = 255 successes. Controls give 141 + 119 + 195 = 455 with 63 + 60 + 77 = 200. Hispanic totals are 124/239 and 82/213. The two labels therefore assign outcomes and p values to the wrong populations. The Results specifically interpret the Black subgroup. Overall site counts give 170 + 167 + 189 = 526 and 526/958 = 54.91%, versus 525 in text. Both totals preserve significance. T3 r30 gives 80/174 = 45.98%, and r55 gives 31/54 = 57.41%. T2 Connecticut pooled age IQR 32–52 also merits review against both site arms.",
    "2.22,24,43 3.3,5,8,10,13,15,18,20,30,55",
    [(25, "525"), (33, "non-Hispanic")],
)
note(
    19,
    2,
    "Crossover asynchrony",
    """The relaxed age hit alone is L1. This is a median and IQR, not a CI. The text confirms median 11 months, below Q1 = 13. Pressure support also has a malformed range. The diagnosis counts use rowspans.
 
Independently, ineffective efforts are a component of major asynchrony. The reported difference +0.001 lies 0.301 above its negative upper confidence limit −0.3. The interval excludes zero while p = .97 and the prose says unchanged. The primary AI, major and minor AI, DB, AT, TD and EtCO₂ rows show >0.001 where narrative values are <0.001 or ≤0.001. Comfort-B is 13 vs 14 in the table and 14 vs 14 in text. SpO₂ CI and p deserve review. No paired test was re-created from marginal quartiles. The primary direction is consistent and >.001 alone says nothing about crossing .05.""",
    "1.2,8 2.0,2,4,5,6,7,8,9,12,13,14",
    [(53, "median age"), (54, "P <"), (58, "0.97"), (59, "Comfort-B")],
)
note(
    20,
    1,
    "Heart rate and mortality",
    "At 96 h the medians are 88 vs 110, consistent with the adjusted negative difference. The 14-day log-rank p is .18 in Results and .38 in the caption. T3 mortality counts give Pearson .240703 and Fisher .304613. They cannot identify the log-rank result. The ARR from counts is 8/117 = 6.84 points versus 6.9 from rounded rates. Baseline coronary disease gives 8.55% and 9.40%, and the control ejection-fraction counts total 116 of 117. A baseline age t-test gives .796 vs .1, pending knowledge of the test. Counted the contradictory log-rank labels as nonmaterial since both are null.",
    "1.17,26,27,28 2.3 3.1",
    [(30, "19.1"), (37, "log-rank"), (38, "log-rank")],
)
note(
    21,
    0,
    "Monocyte phenotypes",
    "No tabulated outcomes. The time-specific phenotypes and stimulation responses are distinct endpoints. There are no arm summaries sufficient to recompute the longitudinal associations in the XML.",
    "",
    [(2, "TLR4")],
)
note(
    22,
    1,
    "Cerebral oxygenation",
    "T2 gives different p values for the same 0/20 versus 1/21 counts. Two-sided Fisher is 1, while 0 vs 2 gives .487805. These are baseline diagnoses. PaCO₂ Welch p .03868 supports .039 and the critical rSO₂ comparison has 6 events in each group. The repeated series requires subject data.",
    "1.8,10 2.8,10,11",
    [(2, "oxygenation")],
)
note(
    23,
    0,
    "Pharmacokinetics",
    "T2 and T3 separate single doses and repeated doses, Tmax ranges and geometric summaries. T4 ratios 1.43 and 1.58 are inside their 90% intervals. All four T5 food-effect estimates are enclosed. No comparison of geometric data as arithmetic SDs.",
    "4.1,2 5.2,3",
    [(0, "safety")],
)
note(
    24,
    2,
    "Implantation after scratching",
    "The investigators define implantation per embryo and specify 2×2 risk ratios. T5 gives 121/435 vs 99/413. The ratio equals 1.160408685, which cannot round to 1.09. A conventional log CI is 0.923–1.459. The point-estimate discrepancy does not depend on CI technique. The given RR and interval resemble a comparison with different denominators. This is a named secondary pregnancy endpoint. The main live-birth estimate is consistent with an RR about 1.24. One missing final status explains possible 460 vs 461 denominators.",
    "3.5 5.9,10",
    [(28, "2 × 2"), (28, "gestational sacs"), (5, "110/465")],
)
note(
    25,
    1,
    "Amniotomy and delivery",
    "The primary 97.5% upper bound 1.47 h is below 2 h. Rounded arm means can yield a difference of 0.37. Maternal satisfaction uses ranks. In the secondary neonatal section the median −4.4 exceeds Q3 −5.8. T3 also prints an implausible upper RR limit 14.900 for 4/6 vs 14/16 (log-Wald 1.382), identical 1 vs 1 counts with different upper limits, and an Apgar label at 4 rather than 5 minutes. The cesarean indication RR .84 does not equal (22/43)/(29/50) = .882. The indication percentages 30/105 and 25/105 are 28.57 and 23.81. These concern ancillary rows. Neither co-primary nor the overall mode-of-delivery result changes.",
    "2.1,8 3.6,7,14,20,21,24,37,40",
    [(29, "1.5 h"), (21, "base excess")],
)
note(
    26,
    1,
    "HIV testing and sexual behavior",
    "T1 last-test timing arm sums are 328, 334, 294 against 296, 336, 328. The first exceeds enrollment. The total 280/956 is 29.29%, versus 19.3%. T7 r4 contrasts imply +0.06 from −0.21 + 0.27 and CI midpoint +.055, versus −0.06. T8 r8 and r14 intervals exclude zero beside .12 and .08. Mirroring the lower limits about the estimates suggests upper limits +4.6 and +.05. These are sensitivity analyses, with the main mixed models unrecoverable. No attempt to convert raw cluster counts to independent inference.",
    "1.16,17,18,19,20 7.4 8.8,14",
    [(17, "risk differences")],
)
note(
    27,
    0,
    "Childhood asthma symptoms",
    "Adjusted means −3.97 and −3.01 can differ by −0.97 before rounding. Its CI crosses zero, consistent with .21. The SEs do not describe individual SDs. Double-blind and extension safety denominators were separated.",
    "2.1,2,3,4,5 3.3",
    [(2, "0.21")],
)
note(
    28,
    1,
    "Rehabilitation and exercise",
    "T1 baseline grade 2 displays 0.9 with limits 0.6, 0.1. The endpoints are reversed and neither reaches 0.9. The Bayesian outcome comparisons do not permit interpreting BF10 as a frequentist p value.",
    "1.13",
    [(0, "EqCO2")],
)
note(
    29,
    0,
    "Mass administration safety",
    "The five country counts sum to 26,186 assessed and 3,147 events or affected participants as tabulated (12.02%). The known infection subset totals 26,015. These populations differ by 171. The covariate-adjusted odds ratio 1.15 and its interval are coherent. Raw proportions cannot replace cluster-adjusted inference.",
    "3.3,6 4.6",
    [(1, "0.316")],
)
note(
    30,
    1,
    "Day 7 clinical cure",
    "Pearson for 56/92 vs 40/87 gives .04582693, matching .046. Fisher .05218 is a sensitivity result. Clinical cure by organism sums to 56 and 40. Treatment-end mortality gives .415709 Pearson or .504590 Fisher against .510, a small mismatch under either stated test. In T4 route OR 2.017 implies Wald p .02586 rather than .003 and SOFA implies .0000895 versus .01. T5 repeats 3.755 as the lower bound, where a log-symmetric CI would start near 1.627. Model test type is insufficiently specified for those diagnostics to establish a material error.",
    "2.1,3 4.1,3 5.3",
    [(8, "0.046"), (39, "Fisher")],
)
note(
    31,
    0,
    "Heart-rate recovery",
    "Asthma versus healthy controls is a secondary comparison. The printed recovery gap is 10 beats and supports slower recovery. The second-minute heart-rate comparison need not match a t-test on rounded means. Both rank and parametric tests were available.",
    "2.1,4,5",
    [(2, "69 ±")],
)
note(
    32,
    1,
    "Labor duration and experience",
    "Hyoscine counts give 4/49 = 8.16% and 3/49 = 6.12%, versus 32.7 and 24.5. The T2 vaginal-only footnote conflicts with n = 49 each and the separate sensitivity analysis after 3 and 7 cesareans. The all-participant primary duration contrast is −1.34 h, pooled p .00000459. The experience score and adjusted pain estimates were checked with their own samples.",
    "1.27 2.2,3 3.11",
    [(38, "1.57"), (50, "all participants")],
)
note(
    33,
    2,
    "Wound healing and hospital stay",
    "The designated primary wound-healing contrast is −8.15 days (Welch p = 9.29×10⁻¹⁶). The slough clearance narrative calls 2.83 days a reduction versus 2.48. The sign is reversed for this specified secondary outcome. Hospital stay 4.96 vs 9.33 yields pooled t = −20.94074, p = 2.63×10⁻⁴⁹, versus .007. Satisfaction 60/90 vs 71/85 yields Pearson .010173, Yates .016594 and Fisher .014211, all below .05 versus .226. The second proportion is 83.53%. Even using 70 to approximate 82.3% leaves all three tests significant. The secondary direction and significance errors do not reverse the primary result.",
    "2.1,2,3,4,5",
    [
        (10, "primary outcome"),
        (10, "secondary outcomes"),
        (19, "Chi-square"),
        (22, "reduced number"),
        (22, "satisfaction"),
    ],
)
note(
    34,
    0,
    "Buttonhole cannulation",
    "One XML wrapper contains two tables. Success RRs .99 and .98 include unity in their CIs. The continuous crude pain coefficient −.28 has limits −.61 to −.05 despite p .09. A symmetric Wald interval starting at −.61 would end at +.05. The adjusted line is coherent. Because the continuous GEE uses a reciprocal link and neither a common test/interval construction nor its covariance is available, this possible sign typo remains unresolved. No independent test on 1,269 procedures.",
    "2.2,5 3.3",
    [(32, "0.28")],
)
note(
    35,
    1,
    "Otitis externa cure",
    "Pathogen-positive cure 205/292 − 98/268 = 33.64 points approximately. Full ITT cure also supports p < .0001. T1 212/560 = 37.86%, not 27.9%. T2 Turicella counts 141 + 146 = 287, versus 297 overall. Nausea 7/618 = 1.13% versus 1.8%. In the otowick subgroup 49/79 = 62.03% versus 64.5%, and 216 + 79 = 295 > 292. A denominator of 76 would reconcile both. T4 vehicle edema at day 11 sums to 99.8%. The microbiology denominator 542 versus 543 could reflect missing assessment.",
    "1.2 2.12 3.3,11 5.6",
    [(2, "70.2"), (34, "49 out of")],
)
note(
    36,
    2,
    "Malaria recurrence",
    """At day 28 the prose gives 2.4% above the upper 95% limit 0.9%, for the PCR-adjusted Pf-noPQ failure estimate. T3 gives 2.35% [0.59–9.08], suggesting the upper endpoint was mistyped by a factor of ten. The uncertainty on the recurrence outcome is materially misstated. Day 42 is primary and the table HR .247 [ .026, 2.378 ] agrees with the rounded text. No reversal.
 
T1 male counts 53 + 65 differ from 117. T2 has a reversed 9.23–7.06 range. T5 nausea is 145/551 = 26.32%. For abdominal pain 29/197 vs 51/210 gives Yates .02135 and Fisher .01763 versus <.001. Other safety discrepancies appear in the appendix. T6 column counts are 1, 11, 26, 175, totaling 213. Printed margins sum to 215. Spectrophotometry below 60% totals 20 versus 21 in Discussion.""",
    "1.2 2.8 3.4,9 5.3,4 6.3,5,6,7",
    [(25, "primary endpoint"), (39, "PCR adjusted"), (60, "21 participants")],
)
note(
    37,
    0,
    "Infant gut microbiota",
    "T1 concerns the baseline subset, 54 and 54, with row-specific tests. Female counts 19 and 31 support .03 with continuity correction. Single IQR widths are not SDs. The full study uses 558 samples from 132 infants. The second table is a resource list. Community tests require underlying specimen data.",
    "1.11",
    [(0, "558")],
)
note(
    38,
    0,
    "Week 24 viral suppression",
    "The RR is explicitly for failure. Thus (3/25)/(9/20) = 0.266667. All four log-RR intervals and p values reproduce, including the per-protocol p .05507. Methods mention Fisher for categorical variables. If applied to the same per-protocol counts, two-sided Fisher gives .04859, while the main mITT Fisher p is .01879. This is a method-reporting ambiguity. An internally coherent RR test is identified, so I did not count a numerical flip. The main direction and decision survive either test.",
    "2.3,4,7,8 3.5",
    [(2, "relative risk"), (16, "Fisher's")],
)
note(
    39,
    1,
    "HBV DNA decline",
    "T2 HBeAg-negative at 240 weeks gives 21/21 and 25/25 undetectable. Fisher p = 1 with fixed margins, and a conventional χ² test has a zero expected column. Printed .912 duplicates the T1 continuous result. The binary inference remains null. The primary continuous decline and the earlier binary comparisons present no verified reversal.",
    "1.2,3,4 2.2,3,4",
    [(27, "primary endpoint"), (34, "100%")],
)
note(
    40,
    0,
    "SAIA-HTN protocol",
    "The stepped-wedge report contains enrollment, planned outcomes, data collection and economic evaluation definitions. No observed primary contrast. Retained in the sample.",
    "",
    [(2, "stepped-wedge")],
)
note(
    41,
    0,
    "Endotoxin reduction",
    "All three day 3 medians and intervals agree with the narrative and p .82. At 24 h two triples repeat later control values at 48 and 72 h. Suspicious, but neither an entire duplicated column nor disproof of the repeated values. The group and time effects have different null hypotheses.",
    "2.2,3,4,5",
    [(29, "12 [1")],
)
note(
    42,
    1,
    "Postoperative urinary symptoms",
    "Day 15 urine-culture 3 vs 10 gives Fisher .042447. The percentages are of all 111, not arm-specific. Arm rates are 5.36% and 18.18%. For the day 30 symptom categories 8/56 vs 19/55, Fisher gives .015473, conventionally .02 versus .01 reported. Day 15 gives .70453 versus .6. The reported values are compatible with Pearson .01287 and .62847, respectively, despite the Fisher specification. The decisions agree. Continuous IPSS medians require rank data.",
    "2.8,10,16",
    [(22, "Fisher"), (32, "19 patients")],
)
note(
    43,
    2,
    "Feeding intolerance",
    "The abstract and Results describe 2.55 days as longer than 3.50 and 4.85. The differences are −0.95 and −2.30 days. T2 feeding intolerance reproduces the global p .01928. The narrative attaches .019 to A vs C alone, which gives .00941 Pearson or .01395 Fisher. T3 diarrhea on 2/119, 2/126, 8/133 patient-days gives Pearson χ²(2) = 5.387758, p .067618, and exact conditional p .083859, versus .046. The likelihood-ratio p is .078844. IAH and ileus have identical count vectors and different p values. The symptom rows sum to 39 episodes. These are checks of the displayed count tests only. Serial days are clustered, so a valid patient-level effect cannot be inferred from that recalculation. T1 AGI counts sum to 42 while the percentages imply 17, 30 and 7 of 54.",
    "1.12,13,14 2.1 3.0,1,3,7,8",
    [(20, "2.55"), (22, "0.019"), (22, "diarrhea, P")],
)
note(
    44,
    2,
    "Month 4 seizure freedom",
    f"""The statement that both arms exceeded 50% seizure freedom contradicts the primary count 20/46 = {2000 / 46:.5f}%. The other arm was 24/44 = {2400 / 44:.5f}%. The next paragraph confirms the lower control proportion. This materially misstates the primary absolute result. The adjusted OR remains above one with CI crossing one and p .062. No primary reversal.
 
For ordinary unweighted, one-observation-per-person logistic information with intercept and a 0/1 treatment indicator, each weight is at most 1/4. The usual coefficient SE is at least √(4/44 + 4/46) = {math.sqrt(4 / 44 + 4 / 46):.6f} before additional nuisance adjustment. The printed log-Wald interval implies {math.log(2.799 / 0.975) / 3.919928:.6f}. Check coding, weights and variance estimator before interpreting the narrow interval. This diagnostic is separate from the verified count statement. The 43 participants with events would be {4300 / 90:.2f}% of 90, not 78.9%. The event total itself is 71 = 42 + 29. T7 lists fever twice and asthenia 10/71 is 14.1% versus 12.7% in text.""",
    "3.2,5 4.1 7.2,6,12",
    [(1, "primary endpoint"), (36, "More than 50%"), (37, "43.5%"), (41, "78.9%")],
)
note(
    45,
    1,
    "Antibiotic-associated diarrhea",
    "16/75 vs 7/75 gives OR 2.634 and RR 2.286. Pearson p .04140 explains .04. Fisher .06817 is not evidence of reversal. The log-Wald RR interval is approximately 1.00–5.23, but the authors’ interval method is unspecified. The abstract OR lower bound 1.01 differs from the table 1.02. The rehydration row gives 1.28% for 1/75 = 1.33%, consistent with using randomized n = 78. Minor precision/denominator discrepancies only.",
    "2.0,2,4 4.2",
    [(2, "1.01")],
)
note(
    46,
    0,
    "Penicillin noninferiority",
    "The PP risk difference is −3.72937 percentage points. Adding a continuity correction to the normal half-width yields −9.7080 to 2.2493. The lower bound clears the prespecified −10 margin. All T2–3 differences reproduce from row denominators. Some baseline denominators vary by one or two. A zero-null superiority p is not the trial decision.",
    "2.2,3",
    [(5, "10 percentage"), (6, "181/202")],
)
note(
    47,
    2,
    "IVF nursing and pregnancy",
    f"""The relaxed hit is real. T1 compares the post-intervention complication cognition means, with SDs and 65 per group. The double asterisks denote a separate within-person comparison. Pooled t(128) = −6.43519221, two-sided p = 2.25255423×10⁻⁹. Welch gives 2.43559926×10⁻⁹. Even moving both means together by .005 each and both SDs up .005 gives |t| ≥ {2.92 / math.sqrt((2.355**2 + 2.825**2) / 65):.6f}. The printed .304 flips significance. The prose says significant, agreeing with recalculation.
 
The other T1 p entries are also inconsistent with their t statistics. T3 post SAS and SDS, T4 baseline proteins and T5 hs-CRP show further mismatches. T2 appears to label χ² statistics as t and p values as χ². Fertility and blastocyst p values reproduce. Clinical pregnancy 22/65 vs 34/65 gives χ²(1) = 4.517375 and p .033552, not .002. Yates and Fisher are near .05, but the first two outcomes and the stated statistic identify Pearson. The abstract overstates IVF relative to the detailed fertility result. No unique primary reversal is established.""",
    "1.0,13,14,15 2.1,2,3,4 3.4,5 4.4,5 5.4,5",
    [
        (14, "standard deviation"),
        (16, "After intervention"),
        (17, "clinical pregnancy"),
        (2, "IVF rate"),
    ],
)
note(
    48,
    0,
    "Mask ventilation",
    "Han grade 1 counts 56/60 vs 36/60 give Pearson p .00001584. Overweight plus obese totals are 24 and 18. In that subset, Fisher for 22 vs 11 gives .025095, rounding to .03. Anxiety changes reproduce by subtraction and were compared as changes.",
    "3.1,3 4.2",
    [(2, "91.7%")],
)
note(
    49,
    1,
    "Breastfeeding after hypoglycemia",
    """The relaxed flag is a false positive. The XML explicitly labels grams and SD. Welch p .752534 supports .75. Separately 35/405 = 8.64%, not 7%, and the cesarean p in text .04 conflicts with table .004. Pearson gives .003506. The breastfeeding totals 96 + 41 + 128 = 265 allow the approximate split in the appendix, which returns .51370. It is a reconstruction, not an observed cross-tab.
 
T2 reasons use 33 + 66 = 99 versus 96 stopped by the main definition. The first item confirms 99 actual responses. A no-hypoglycemia count of 66 also exceeds the roughly 56 implied by 37% of 151. Different respondents or questionnaires might explain this. The XML does not reconcile the subset, so I record it as an unresolved denominator issue, without claiming a secondary flip. Individual item nonresponse explains smaller row totals.""",
    "1.7,10 2.0,1",
    [(19, "35 of 405"), (19, "cesarean,"), (20, "96)"), (20, "0.51")],
)
note(
    50,
    0,
    "Nutrition safety and tolerability",
    "Safety uses 22 vs 23 randomized participants. Event categories can overlap. The safety table gives visit summaries and the text reports changes and severity-adjusted comparisons. In particular the corrected systolic BP p = .0418 differs from the uncorrected .0118 as stated. No refit from marginal SDs.",
    "3.4,5,19",
    [(2, "well tolerated"), (22, "0.0418")],
)
# Explicitly validate the decisive XML entries before publishing a report.
for k in (4, 5, 6):
    for n, row in enumerate(T[44, k][1:], 1):
        if not row[1]:
            continue
        a, b, c = map(float, row[1:4])
        results[44].append(
            f"T{k} r{n} OR {a} [{b}, {c}] → log-Wald diagnostic p {f(2 * stats.norm.sf(abs(math.log(a) * 3.919928 / math.log(c / b))))} · printed {row[4]}"
        )
for n in (3, 4, 5):
    for j in range(1, len(T[47, n][4])):
        t = float(norm(T[47, n][4][j]))
        results[47].append(
            f"T{n} c{j} printed t {t} → p(128 df) {f(2 * stats.t.sf(abs(t), 128))} · printed {T[47, n][5][j]}"
        )
for n, row in enumerate(T[47, 1]):
    if n and row[3]:
        t = float(norm(row[3]))
        results[47].append(
            f"T1 r{n} printed t {t} → p(128 df) {f(2 * stats.t.sf(abs(t), 128))} · printed {row[4]}"
        )
for n in (3, 4, 5):
    for j in (1, 2):
        assert T[47, n][j + 1][0].find("65") >= 0
assert set(audit) == set(range(1, 51))
assert X[19, 1][2][1] == "11 (13–55.5)" and X[19, 2][7][-2] == "0.001 (–0.5 to –0.3)"
assert X[47, 1][15][-2:] == ["−6.43", ".304"] and "SD" in X[49, 1][10][0]
assert [n0(X[4, 3][r][1]) for r in (12, 13, 14, 15)] == [106, 86, 27, 9]
assert 167 / 228 > 0.725 and abs(float(X[7, 3][9][3])) > 1
assert int(X[18, 3][3][1].split("/")[0]) == 124
assert [
    sum(int(X[18, 3][r][j].split("/")[0]) for r in (8, 13, 18)) for j in (1, 2)
] == [255, 200]
assert (121 / 435) / (99 / 413) > 1.095 and float(X[33, 2][1][1].split("±")[0]) > 2.48
assert (
    stats.chi2_contingency(
        [[2, 117], [2, 124], [8, 125]], lambda_="log-likelihood"
    ).pvalue
    > 0.05
)
assert exact3([2, 2, 8], [119, 126, 133]) > 0.05 and 20 / 46 < 0.5
assert stats.fisher_exact([[21, 0], [25, 0]]).pvalue == 1
assert len(X) == 163 and cnt["rawrows"] == 2864
# The alternative printed denominator changes neither the rounded RR nor its decision.
results[24].append(
    f"Abstract fresh live birth 110/465 vs 88/461 → RR {f((110 / 465) / (88 / 461))}"
)
levels = Counter(v[0] for v in audit.values())
high = [i for i in P if audit[i][0] >= 2]
material_count = len(high)


def pc(x):
    return f"{100 * x / 50:g}%"


def names(ids):
    return ", ".join(P[i]["pmcid"] for i in ids)


def wilson(x, n):
    z = stats.norm.ppf(0.975)
    m = (x + z * z / 2) / (n + z * z)
    w = z * math.sqrt(x * (n - x) / n + z * z / 4) / (n + z * z)
    return f"{(m - w) * 100:.1f}–{(m + w) * 100:.1f}%"


out = []
add = out.append
add(f"""# Blind false-negative audit of 50 scanner-negative reports

**{material_count}/50 ({pc(material_count)}) had a verified material reporting or numerical error under the grading decisions below. No primary conclusion reversal was verified.** Some articles give conflicting values for the same endpoint. Others report statistics that cannot be reproduced from the displayed inputs. An invalid result in a table does not establish that the underlying trial analysis was invalid.

| Highest grade per report | Reports | Share |
|---|---:|---:|
| L0 · No verified error | {levels[0]} | {pc(levels[0])} |
| L1 · Nonmaterial discrepancy | {levels[1]} | {pc(levels[1])} |
| L2 · Material outcome error | {levels[2]} | {pc(levels[2])} |
| L3 · Verified primary reversal | {levels[3]} | {pc(levels[3])} |

This estimates the share of sampled **negative reports** with at least one material miss. The conventional false-negative rate requires the number of true errors among scanner positives as well. A descriptive Wilson 95% interval is {wilson(material_count, 50)} assuming independent random draws. It does not capture classification uncertainty. The sample includes two protocols (#6 and #40) and secondary reports. Retaining all 50 preserves the requested denominator. Omitting just the two protocols gives {material_count}/48 ({100 * material_count / 48:.1f}%). No report was replaced.

## The three relaxed hits

| PMCID | Decision on the flagged item | Highest grade | Basis |
|---|---|---|---|
| PMC13057382 | L1 | L2 | Median age below Q1. Separately the ineffective-efforts CI excludes its estimate and contradicts the null result. |
| PMC10553160 | L2 | L2 | Complication cognition has a printed .304 against a two-sided pooled p of 2.25×10⁻⁹. |
| PMC13091607 | False positive | L1 | Birthweight uses grams and SD. Unrelated enrollment and cesarean numbers disagree. |

**{sum(i not in [19, 47, 49] for i in high)} of the other 47** have material misses. They are {names(i for i in high if i not in [19, 47, 49])}.

## Which errors affect interpretation?

- **Contradictions on the principal comparisons** include an impossible event mean (#4), an invalid probability for a CPP time point (#7), two sets of hospitalization means (#14), mislabeled re-engagement subgroups (#18) and a false claim about both arms reaching a majority seizure-free (#44).
- **Other material results** include the ineffective-effort CI (#19), the per-embryo implantation RR (#24), direction and significance problems for wound-care outcomes (#33), a tenfold discrepancy in a recurrence CI limit (#36), feeding-time direction and symptom p values (#43), and the cognition and pregnancy comparisons (#47).
- **Sensitivity to grading** matters. I treated a named physiological outcome at one time point (#7), an asynchrony component (#19), an explicitly defined implantation endpoint (#24) and the earlier recurrence estimate (#36) as key. Removing all four from the material set would leave {material_count - 4}/50. Conversely I treated ancillary blood chemistry (#11), an ancillary neonatal quartile (#25) and exploratory subgroup sensitivity estimates (#26) as nonmaterial. The case notes preserve these errors for reclassification.

## Scope and reproducibility

I used only the frozen JSON, supplied dossier and local raw PMC JATS files. The prompt and dossier identify the three leads, so the audit is blind to external verdicts but those leads were known. The seed is {data["seed"]}. All 50 article identifiers and all 50 supplied 16-character SHA-256 prefixes matched. I read all 162 dossier tables ({cnt["jsonrows"]:,} rows), including nonnumeric framework and resource tables. The XML adds {cnt["rawrows"] - cnt["jsonrows"]} rows, including a second table in the same wrapper in #34. The audit covers **{len(X)} XML table elements, {cnt["rawrows"]:,} raw rows and {sum(map(len, Q.values())):,} abstract/body paragraph entries**. Paragraph entries can overlap when JATS nests captions or paragraphs.

Run `python code/test2_audit_astra.py` from the workspace with Python 3.12, NumPy {np.__version__} and SciPy {scipy.__version__}. The optional `--diagnostics` stream includes permissive parsing candidates and sensitivity analyses. The case ledger below records the adjudications. T numbers count XML table elements in order, including highlights and the extra #34 table. They can differ from printed labels. Row and column indices start at 0 and include headers. XML quotations use concatenated element text with whitespace collapsed. Vertical dividers separate actual XML cells, including cells that span multiple rows or columns. Quotes are fragments, with ellipses outside the original wording.

### Checks and limits

- Checked each table for repeated row/column vectors, denominators, proportion bounds, subgroup sums, arm totals, intervals, summary type and reported tests as applicable. Compared overlaps against the raw cells and notes. Spans, repeated n rows, sparse events, subgroups, missing values and cumulative visits can mimic duplication or impossible percentages.
- Scanned every abstract and body paragraph after removing table wrappers, including primary-outcome statements, and indexed {sum(map(len, Prose.values()))} explicit p comparisons against table numbers. Matching a numeric token alone does not identify an endpoint. The appendix gives the prose index, including comparisons with no table equivalent. Figures represented only by image references, external supplements and participant records were outside the inputs. This is a full source screen with targeted verification. It cannot establish that every printed number is correct.
- Recomputed identifiable independent contrasts with pooled and Welch two-sided t tests. Checked Pearson, continuity-corrected and two-sided Fisher probabilities where applicable. For three arms with modest totals, exact probabilities sum tables with fixed margins having hypergeometric weights no greater than observed. For ratios, checked containment, direction, denominators and conventional log-scale intervals. Log-Wald diagnostics use the interval width divided by 3.919928 on the log scale. These checks do not impose Wald inference where another method is possible.
- Used the reported model, endpoint population, pairing, significance threshold and noninferiority margin for interpretation. No independent-test discrepancy alone counted against a plausible adjusted, paired, cluster, survival, rank or repeated-measures analysis. Rounding of input means can move an approximate p value. Results reported as .000 were treated as rounded. L0 includes insufficient data for verification or plausible explanations. L1 includes nonmaterial baseline and ancillary errors. L2 requires a demonstrable contradiction on a primary or key outcome. L3 requires a verified primary significance or treatment direction reversal. The unit of counting is the article, once at its highest level.

## Article register

| # | PMCID | Outcome or scope | Dossier tables | XML rows | Grade |
|---:|---|---|---:|---:|---|""")
for i, p in P.items():
    grade, title, *_ = audit[i]
    add(
        f"| {i:02} | [{p['pmcid']}](https://pmc.ncbi.nlm.nih.gov/articles/{p['pmcid']}/) | {title} | {p['n_tables']} | {sum(len(r) for (j, k), r in X.items() if j == i)} | L{grade} |"
    )
add("\n## Evidence and adjudication\n")


def excerpt(s, anchor):
    pos = s.index(anchor)
    left = max(0, pos - 108)
    if left:
        left = s.rfind(" ", 0, left) + 1
    end = min(len(s), pos + len(anchor) + 113)
    if end < len(s):
        end = s.find(" ", end)
    if end < 0:
        end = len(s)
    return ("… " if left else "") + s[left:end] + (" …" if end < len(s) else "")


for i, p in P.items():
    grade, focus, detail, refs, quotes = audit[i]
    add(f"### {i:02} · {p['pmcid']} · L{grade} · {focus}\n\n{detail.strip()}\n")
    add("<details><summary>XML evidence and table coverage</summary>\n")
    add(f"**{p['title']}**  \nDOI `{p['doi']}` · SHA-256 prefix `{p['xml_sha256']}`\n")
    for (j, k), R in X.items():
        if j != i:
            continue
        meta = p["tables"][k - 1] if k <= p["n_tables"] else {}
        cap = meta.get("caption") or (R[0][0] if R[0] else "Untitled")
        add(f"- T{k} · {len(R)} rows · {cap[:148]}{'…' if len(cap) > 148 else ''}")
    add("\n```text")
    for v in refs.split():
        k, rows = v.split(".")
        for a in map(int, rows.split(",")):
            add(f"T{k} r{a}  " + " | ".join(X[i, int(k)][a]))
    for n, anchor in quotes:
        add(f"¶{n}  " + excerpt(Q[i][n], anchor))
    add("```\n\n</details>\n")
add("""## Appendix A · Python calculations

The audit used the displayed inputs. Values below show up to ten significant digits. For 2×2 results χ² denotes uncorrected Pearson and Yates and Fisher entries are p values. Additional crude tests on adjusted outcomes, repeated days, subgroups and clustered data are sensitivity checks of the displayed counts. They do not estimate a corrected trial effect. Omnibus p values apply to entire categories. The independent contrasts for #4 use per-protocol n for follow-up, #24 uses outcome-specific follow-up and #39 uses inferred n where indicated. The article notes determine which comparisons are admissible for grading.
""")
for i in sorted(results):
    add(
        f"<details><summary>{i:02} · {P[i]['pmcid']} · {len(results[i])} checks</summary>\n\n```text\n"
        + "\n".join(results[i])
        + "\n```\n\n</details>\n"
    )
add("""## Appendix B · Prose p-value index

The entries below are normalized search strings, grouped by article and XML paragraph index. Parentheses after an entry list tables with the same numerical token anywhere. A dash means no identical token, including cases of rounding, figures, thresholds and prose-only results. Repeated entries are retained. This index is for locating candidates. The findings above use substantive endpoint comparisons.
""")
for i, matches in sorted(Prose.items()):
    add(
        f"<details><summary>{i:02} · {P[i]['pmcid']} · {len(matches)} expressions</summary>\n\n```text"
    )
    for n, token, loc, context in matches:
        tab = ",".join("T" + str(k) for k in sorted(set(k for k, r in loc))) or "–"
        add(f"¶{n} {token} ({tab})  {context}")
    add("```\n\n</details>\n")
report = "\n".join(out)
assert report.count("### ") - report.count("### Checks") == 50
assert (
    report.count("<details>") == report.count("</details>")
    and report.count("```") % 2 == 0
)
path = D / "test2_audit_astra.md"
assert (
    len(re.findall(r"^### [0-9]{2} · PMC[0-9]+ · L[23] ", report, re.M))
    == material_count
)
assert f"{material_count}/50 ({pc(material_count)})" in report
path.write_text(report, encoding="utf-8")
print(
    "1. Audited 50 reports and 162 supplied tables against 50 hash-matched XML files."
)
print(f"2. The raw XML contained {len(X)} table elements and {cnt['rawrows']:,} rows.")
print(f"3. L0 {levels[0]} reports, L1 {levels[1]}, L2 {levels[2]}, L3 {levels[3]}.")
print(
    f"4. Material misses occurred in {material_count}/50 scanner-negative reports ({pc(material_count)})."
)
print("5. No verified primary conclusion reversal.")
print("6. PMC13057382 had an L1 age error and a separate L2 outcome CI error.")
print("7. PMC10553160 had an L2 p-value error, .304 versus 2.25e-9.")
print("8. PMC13091607 birthweight was a false alarm with separate L1 discrepancies.")
print(
    f"9. {sum(i not in [19, 47, 49] for i in high)} of the remaining 47 reports had material misses."
)
print(f"10. Report saved to {path}.")
