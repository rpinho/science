"""Exploratory screens. Each hit requires study-specific review."""

from collections import Counter
from harvest_and_scan import C, S, R, ET, gzip, write, lines, re
from scipy import stats


def norm(s):
    s = s.translate(
        str.maketrans(
            {
                "−": "-",
                "–": "-",
                "\u2014": "-",
                "＜": "<",
                "＞": ">",
                "％": "%",
                "，": ",",
                "：": ":",
                "（": "(",
                "）": ")",
                " ": " ",
                "\u200b": "",
            }
        )
    )
    return re.sub(r"\s+", " ", s).strip()


def txt(el):
    if el is None:
        return ""
    return norm("".join(el.itertext()))


def load(p):
    return ET.fromstring(
        gzip.decompress((C / (p + ".xml.gz")).read_bytes()),
        ET.XMLParser(resolve_entities=False),
    )


def tablegrid(table):
    spans = {}
    result = []
    for i, tr in enumerate(table.xpath("./thead/tr|./tbody/tr|./tr")):
        j = 0
        for cell in tr.xpath("./th|./td"):
            while (i, j) in spans:
                j += 1
            v = txt(cell)
            w = int(cell.get("colspan") or 1)
            for x in range(j, j + w):
                for y in range(i, i + int(cell.get("rowspan") or 1)):
                    spans[y, x] = v
            j += w
        result.append(
            [
                spans.get((i, j), "")
                for j in range(max([x for y, x in spans if y == i], default=0) + 1)
            ]
        )
    return result


N = r"\bn\s*[=:]?\s*([1-9]\d{0,5})\b"


def arms(grid):
    ns = {}
    ps = set()
    ready = None
    for i, row in enumerate(grid[:4]):
        for j, c in enumerate(row):
            m = re.search(N, c.replace(",", ""), re.I)
            if m:
                ns[j] = int(m[1])
            if re.fullmatch(
                r"(?:overall )?p(?:\s*[- ]?\s*values?)?(?:\s*\(.*\))?[*†‡a-c¹²³ ]*",
                c,
                re.I,
            ):
                ps.add(j)
        if len(ns) > 2:
            return
        if len(ns) == 2 and not ps and ready is None:
            ready = i, sorted(ns.items()), None
        if len(ns) == 2 and len(ps) == 1 and not ps.intersection(ns):
            yield i, sorted(ns.items()), next(iter(ps))
            return
    if ready:
        yield ready


def pvalue(s):
    m = re.fullmatch(
        r"[\s*pP]*([<>=≤≥]?)\s*(0?\.\d+|1(?:\.0+)?|0)[a-z*†‡§#¶¹²³ ]*",
        s.replace(",", "."),
    )
    if m:
        return m[1] or "=", float(m[2])


def flip(op, p, tests, kind):
    upper, lower, limit = (0.12, 0.01, 0.12) if kind == "count" else (0.15, 0.005, 0.15)
    return (
        op in ("=", "<", "≤")
        and (p < 0.05 or op == "<" and p == 0.05)
        and min(list(tests.values())[:2]) > upper
        or op in ("=", ">", "≥")
        and (p > limit or op == ">" and p == limit)
        and max(tests.values()) < lower
    )


def binary(a, b, n, m):
    t = [[a, n - a], [b, m - b]]
    if not 0 < a + b < n + m:
        return dict(fisher=1.0, pearson=1.0, yates=1.0)
    return dict(
        fisher=float(stats.fisher_exact(t).pvalue),
        pearson=float(stats.chi2_contingency(t, correction=False).pvalue),
        yates=float(stats.chi2_contingency(t, correction=True).pvalue),
    )


def continuous(a, b, n, m):
    x, s = a
    y, t = b
    return {
        key: float(stats.ttest_ind_from_stats(x, s, n, y, t, m, equal_var=eq).pvalue)
        for key, eq in [("student", True), ("welch", False)]
    }


def count(s):
    m = re.fullmatch(
        r"(\d+)\s*[(\[]\s*(\d+(?:\.\d+)?)\s*%?\s*[)\]]\s*%?[*†‡a-c ]*",
        s.replace(",", "."),
    )
    if m:
        return int(m[1]), float(m[2])


def mean(s, paren):
    if "±" in s and re.search(r"\d,\d{3}\b", s) and not re.search(r"\d,\d{1,2}\b", s):
        return
    m = re.fullmatch(
        r"(-?\d*\.?\d+)\s*(?:±|\+/-"
        + (r"|\(" if paren else "")
        + r")\s*(\d*\.?\d+)\)?[*†‡a-c ]*",
        s.replace(",", "."),
    )
    if m:
        return float(m[1]), float(m[2])


def reference_check(row, cols, ns):
    """Compare the printed statistic with both reference laws at printed p precision."""
    u, v, j = cols
    if j - 1 in (u, v) or j == 0:
        return dict(status="no_statistic")
    stat = re.fullmatch(r"(?:[tz]\s*=?\s*)?(-?\s*\d*\.?\d+)[*†‡ ]*", row[j - 1], re.I)
    p = pvalue(row[j])
    if not stat or not p or p[0] != "=":
        return dict(status="not_comparable")
    value = float(stat[1].replace(" ", ""))
    decimals = (
        len(re.search(r"[.,](\d+)", row[j])[1]) if re.search(r"[.,]\d", row[j]) else 0
    )
    z = float(2 * stats.norm.sf(abs(value)))
    df = sum(ns) - 2
    t = float(2 * stats.t.sf(abs(value), df))
    matches = [
        name for name, prob in [("z", z), ("t", t)] if round(prob, decimals) == p[1]
    ]
    return dict(
        status="_and_".join(matches) or "neither",
        statistic=value,
        z_p=z,
        student_p=t,
        df=df,
    )


def tables(root):
    for ti, tab in enumerate(root.xpath("./body//table-wrap")):
        cap = txt(tab.find("caption"))
        foot = txt(tab.find("table-wrap-foot"))
        for table in tab.xpath(".//table"):
            grid = tablegrid(table)
            for hi, ns, pcol in arms(grid):
                (u, n), (v, m) = ns
                if min(n, m) < 2:
                    continue
                head = " ".join(" ".join(r) for r in grid[: hi + 1])
                context = " ".join([cap, foot, head])
                for ri, row in enumerate(grid[hi + 1 :], hi + 1):
                    if max(u, v) >= len(row):
                        continue
                    x, y = row[u], row[v]
                    info = dict(
                        table=ti,
                        label=txt(tab.find("label")),
                        caption=cap,
                        header=grid[: hi + 1],
                        foot=foot,
                        row_index=ri,
                        row=row,
                        ns=[n, m],
                        cols=[u, v, pcol],
                    )
                    p = (
                        pvalue(row[pcol])
                        if pcol is not None and pcol < len(row)
                        else None
                    )
                    a, b = count(x), count(y)
                    if (
                        a
                        and b
                        and (
                            "%" in " ".join([x, y] + row[:u])
                            or not re.search(
                                r"\b(median|IQR|mean|SD|range)\b",
                                " ".join(row[:u]),
                                re.I,
                            )
                        )
                        and not re.search(r"\(\d+,\d+\)", x + y)
                    ):
                        errors = [
                            abs(100 * k / d - pc) for (k, pc), d in zip([a, b], [n, m])
                        ]
                        if a[0] > n or b[0] > m or max(errors) >= 10:
                            yield dict(
                                kind=(
                                    "COUNT_EXCEEDS_DENOMINATOR"
                                    if a[0] > n or b[0] > m
                                    else "COUNT_PERCENTAGE_MISMATCH"
                                ),
                                **info,
                                errors=errors,
                            )
                        if not p or max(errors) > 1.5 or a[0] > n or b[0] > m:
                            continue
                        tests = binary(a[0], b[0], n, m)
                        if flip(*p, tests, "count"):
                            yield dict(kind="TABLE_2X2_FLIP", **info, tests=tests)
                    if not p or (
                        a
                        and b
                        and (
                            all(
                                abs(100 * k / d - pc) <= 1.5
                                for (k, pc), d in zip([a, b], [n, m])
                            )
                            or "%" in " ".join(row)
                            or "n (%)" in context.lower()
                        )
                    ):
                        continue
                    c = context + " " + " ".join(row[:u])
                    if re.search(
                        r"\b(?:sem|se|median|iqr|adjusted|ancova|standard error|interquartile)\b",
                        c,
                        re.I,
                    ):
                        continue
                    paren = bool(re.search(r"\b(?:SD|standard deviation)s?\b", c, re.I))
                    a, b = mean(x, paren), mean(y, paren)
                    if a and b and min(a[1], b[1]) > 0:
                        tests = continuous(a, b, n, m)
                        if flip(*p, tests, "mean"):
                            ref = reference_check(row, info["cols"], info["ns"])
                            # A Z match prompts method review. Explicit t-test footnotes
                            # still permit checking the named test from the summaries.
                            explicit = re.search(
                                r"independent.sample t test", foot, re.I
                            )
                            kind = (
                                "MEAN_TEST_REVIEW"
                                if ref["status"] == "z" and not explicit
                                else "TABLE_MEAN_SD_T_FLIP"
                            )
                            yield dict(kind=kind, **info, tests=tests, reference=ref)


ratio = r"(?:a?(?:OR|RR|HR)|odds ratio|risk ratio|relative risk|hazard ratio)"
num = r"(\d*\.?\d+)"
ci = r"95\s*%\s*(?:CI|confidence interval|C\.I\.)"
sep = r"[\s:;,=()\[\]]*"
interval = num + r"\s*(?:-|to|,|~)\s*" + num + r"(?![\d.]\d)"
ci_patterns = [
    re.compile(r"\b" + ratio + r"\b" + sep + num + sep + ci + sep + interval, re.I),
    re.compile(
        r"\b" + ratio + r"\b" + sep + ci + sep + num + r"\s*[(\[]\s*" + interval, re.I
    ),
]


def cis(root):
    for tab in root.xpath("./body//table-wrap//table"):
        grid = tablegrid(tab)
        if not grid:
            continue
        for j, label in enumerate(grid[0]):
            if not re.search(r"\b" + ratio + r"\b", label, re.I) or not re.search(
                ci, label, re.I
            ):
                continue
            for ri, row in enumerate(grid[1:], 1):
                if j >= len(row):
                    continue
                hit = re.fullmatch(
                    num + r"\s*[(\[]\s*" + interval + r"\s*[)\]][*†‡ ]*", row[j], re.I
                )
                if hit:
                    x, lower, h = map(float, hit.groups())
                    if not lower <= x <= h:
                        yield dict(
                            kind="CI_OUTSIDE",
                            match=hit[0],
                            context=str(row),
                            header=grid[0],
                            cross=(x < 1 < lower or h < 1 < x),
                            path=root.getroottree().getpath(tab),
                            row_index=ri,
                        )
    for el in root.xpath("./front/article-meta/abstract//p|./body//p|./body//td"):
        s = txt(el)
        if not s or "95" not in s:
            continue
        for pat in ci_patterns:
            for hit in pat.finditer(s):
                x, lower, h = map(float, hit.groups())
                if not lower <= x <= h:
                    yield dict(
                        kind="CI_OUTSIDE",
                        match=hit[0],
                        context=s[max(0, hit.start() - 150) : hit.end() + 120],
                        cross=(x < 1 < lower or h < 1 < x),
                        path=root.getroottree().getpath(el),
                    )


def ncts(s):
    return sorted(
        set("NCT" + x for x in re.findall(r"\bNCT[ \-:]*(\d{8})(?!\d)", s, re.I))
    )


def scan(corpus):
    hits = []
    receipt = []
    linked = []
    for i, a in enumerate(corpus):
        p = a["pmcid"]
        record = {"pmcid": p, "status": "unavailable"}
        receipt.append(record)
        if not (C / (p + ".xml.gz")).exists():
            continue
        root = load(p)
        if root.find("body") is None:
            record.update(status="no_body")
            continue
        abstract = txt(root.find("front/article-meta/abstract"))
        nums = ncts(" ".join(root.itertext()) + " " + " ".join(root.xpath("//@*")))
        record.update(
            status="scanned",
            ncts=nums,
            abstract_ncts=ncts(abstract),
            table_count=len(root.xpath("./body//table-wrap")),
        )
        if nums:
            linked.append(
                dict(**record, trial="randomized controlled trial" in a["pubtype"])
            )
        rows = list(cis(root)) + list(tables(root))
        if rows:
            (S / (p + ".xml")).write_bytes(ET.tostring(root, encoding="UTF-8"))
            hits.extend(dict(pmcid=p, **h) for h in rows)
        if not i % 500:
            print(i, len(hits), flush=True)
    lines(R / "scan_receipts.jsonl", receipt)
    lines(R / "nct_extract.jsonl", linked)
    lines(R / "screen_hits.jsonl", hits)
    summary = dict(
        status=Counter(x["status"] for x in receipt),
        hits=Counter(x["kind"] for x in hits),
        mean_reference_checks=Counter(
            h["reference"]["status"] for h in hits if "reference" in h
        ),
        articles=len(set(x["pmcid"] for x in hits)),
        linked=len(linked),
    )
    write(R / "screen_summary.json", summary)
    print(summary)
