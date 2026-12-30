"""Article-specific checks on JATS cells, independent of the scan thresholds."""

import re
from itertools import product
from math import exp, sqrt
from scipy import stats
from screening import arms, binary, continuous, count, mean, tablegrid, txt


def grid(root, label):
    (tab,) = [
        t for t in root.xpath("body//table-wrap") if txt(t.find("label")) == label
    ]
    return tablegrid(tab.find(".//table"))


def pearson(a, b, n, m):
    test = stats.chi2_contingency([[a, n - a], [b, m - b]], correction=False)
    return dict(
        counts=[a, b],
        arm_sizes=[n, m],
        chi2=float(test.statistic),
        p=float(test.pvalue),
    )


def surgery(root, rows):
    assert len(rows) == 3 and all(
        x["counts"] == [2, 6] and x["arm_sizes"] == [32, 32] for x in rows
    )
    (chi,) = {float(x["reported_test"]) for x in rows}
    regression = [
        r
        for r in grid(root, "Table 4")
        if r[0] in ("Leakage", "Stricture", "Mortality")
    ]
    assert len(regression) == 3 and all(
        r[1:] == ["0.0485", "0.289 (0.054-1.557)", "0.0485", "0.289 (0.053-1.568)"]
        for r in regression
    )
    # Check the scaling pattern only on other rows with nonzero chi-square.
    scaled = {}
    for label in ("Table 1", "Table 3"):
        for r in grid(root, label):
            if (
                not count(r[1])
                or not count(r[2])
                or not r[3]
                or r[0] in {x["outcome"] for x in rows}
            ):
                continue
            stat = float(r[3].rstrip("*"))
            if stat:
                a, b = count(r[1])[0], count(r[2])[0]
                half = pearson(a // 2, b // 2, 16, 16)
                if round(half["chi2"], 3) == stat:
                    scaled[r[0]] = half
                if r[0] == "Pneumonitis":
                    pneumonia = binary(a, b, 32, 32)
    return dict(
        shared_table=[[2, 30], [6, 26]],
        table4=regression,
        printed_chi2_p=float(stats.chi2.sf(chi, 1)),
        min_p_rounding=float(stats.chi2.sf(chi + 0.0005, 1)),
        one_sided={k: p / 2 for k, p in rows[0]["p"].items() if k != "yates"},
        pneumonitis=pneumonia,
        halved_count_matches=scaled,
        halved_headline=pearson(1, 3, 16, 16),
    )


def breastfeeding(row):
    a, b = row["counts"]
    n, m = row["arm_sizes"]
    assert a > n and b > m
    x, y = [count(s)[1] for s in row["printed"]]

    # Nearest integer percentage with half points rounded upward.
    def fits(k, d, pc):
        return (2 * pc - 1) * d <= 200 * k < (2 * pc + 1) * d

    def denominators(k, pc):
        return [d for d in range(k, int(100 * k / (pc - 0.5)) + 1) if fits(k, d, pc)]

    def maternal(u, v):
        return [
            dict(**pearson(i, j, u, v), fisher=binary(i, j, u, v)["fisher"])
            for i, j in product(range(u + 1), range(v + 1))
            if fits(i, u, x) and fits(j, v, y)
        ]

    matches = [
        r
        for i, j in product(denominators(a, x), denominators(b, y))
        if round((r := pearson(a, b, i, j))["chi2"], 3) == float(row["reported_test"])
    ]
    (exact,) = matches
    assert exact["arm_sizes"] == [2 * m, 2 * n] and round(exact["p"], 3) == float(
        row["reported_p"]
    )
    direct, swapped = maternal(n, m), maternal(m, n)
    return dict(
        doubled_swapped=exact,
        common_total=pearson(a, b, n + m, n + m),
        maternal=direct,
        maternal_swapped=swapped,
        min_p_printed_order=min(t["p"] for t in direct),
        min_p_either_order=min(t["p"] for t in direct + swapped),
    )


def lab_row(root, table, label):
    # Hb falls below the discovery threshold of p > 0.15. Read all
    # requested rows directly so the review is independent of that cutoff.
    (tab,) = [
        t for t in root.xpath("body//table-wrap") if txt(t.find("label")) == table
    ]
    g = tablegrid(tab.find(".//table"))
    ((hi, ((u, n), (v, m)), j),) = arms(g)
    (i,) = [i for i, r in enumerate(g) if r[:2] == [label, "Mean ± SD"]]
    assert n == m == 60 and g[i + 1][:2] == [label, "Range"]
    foot = txt(tab.find("table-wrap-foot"))
    assert "Independent Sample t test" in foot
    a, b = mean(g[i][u], True), mean(g[i][v], True)
    return dict(
        kind="TABLE_MEAN_SD_T_FLIP",
        label=table,
        header=g[: hi + 1],
        caption=txt(tab.find("caption")),
        foot=foot,
        ns=[n, m],
        cols=[u, v, j],
        row=g[i],
        ranges=g[i + 1][u : v + 1],
        tests=continuous(a, b, n, m),
    )


def half_unit(s):
    return 0.5 * 10 ** (-len(s.strip().partition(".")[2]))


def rounding(h, maximize_t):
    """Move each printed mean and SD by half its final displayed unit."""
    u, v, _ = h["cols"]
    cells = [h["row"][i] for i in (u, v)]
    (x, s), (y, t) = [mean(c, True) for c in cells]
    (dx, ds), (dy, dt) = [[half_unit(z) for z in c.split("±")] for c in cells]
    sign = 1 if maximize_t else -1
    delta = max(0, abs(x - y) + sign * (dx + dy))
    s, t = s - sign * ds, t - sign * dt
    n, m = h["ns"]
    return dict(
        bound="minimum_p" if maximize_t else "maximum_p",
        difference=delta,
        sds=[s, t],
        abs_t=delta / sqrt(s * s / n + t * t / m),
        p=continuous((delta, s), (0, t), n, m),
    )


def labs(root):
    hb, rbc, hct = [lab_row(root, "Table 5", k) for k in ("Hb", "RBCs", "HCT")]
    pre = lab_row(root, "Table 3", "RBCs (10^6/uL)")
    post = lab_row(root, "Table 4", "RBCs (10^6/uL)")
    post_hb = lab_row(root, "Table 4", "Hb (g/dL)")
    pt = lab_row(root, "Table 4", "PT (sec)")
    n = hct["ns"][0]

    def sd_bound(h, arm, sign):
        cell = h["row"][h["cols"][arm]]
        return mean(cell, True)[1] + sign * half_unit(cell.split("±")[1])

    cap = sd_bound(pre, 1, 1) + sd_bound(post, 1, 1)
    lo, hi = re.fullmatch(r"(-?[\d.]+)-(-?[\d.]+)", hct["ranges"][0]).groups()
    width = float(hi) - float(lo) + half_unit(lo) + half_unit(hi)
    max_sd = width / 2 * sqrt(n / (n - 1))
    assert max_sd < sd_bound(hct, 0, -1) and cap < sd_bound(rbc, 1, -1)

    def context(h):
        return dict(row=h["row"], p=h["tests"], rounding=rounding(h, False))

    def within(h):
        x, s = mean(h["row"][h["cols"][0]], True)
        return abs(x) * sqrt(n) / s

    rbc_extreme = rounding(rbc, True)
    pt_extreme = rounding(pt, False)
    # Extra sensitivity checks. These values do not replace the reported SDs.
    pt_sds = [mean(pt["row"][j], True)[1] + 0.05 for j in pt["cols"][:2]]
    return dict(
        pt_looser_sd_rounding=continuous(
            (pt_extreme["difference"], pt_sds[0]), (0, pt_sds[1]), n, n
        ),
        illustrative_rbc_at_sd_cap=continuous(
            (rbc_extreme["difference"], rbc_extreme["sds"][0]), (0, cap), n, n
        ),
        primary_hct_change=context(hct),
        postoperative_hb=context(post_hb),
        postoperative_rbc=context(post),
        sharp_rbc_sd=dict(
            pre=pre["row"][3],
            post=post["row"][3],
            maximum=cap,
            minimum_reported=sd_bound(rbc, 1, -1),
        ),
        blunt_hct_sd=dict(
            printed_range=hct["ranges"][0],
            maximum_width=width,
            maximum=max_sd,
            minimum_reported=sd_bound(hct, 0, -1),
        ),
        illustrative_blunt_within_arm_t={
            h["row"][0]: within(h) for h in (hb, hct, rbc)
        },
    )


def fertility(root, item):
    g = grid(root, "Table 4")
    i = g.index(item["table_row"])
    a, b = [count(c)[0] for c in g[i][1:3]]
    n, m = [count(c)[0] for c in next(r for r in g if r[0] == item["subgroup"])[1:3]]
    rr = a * m / (b * n)
    radius = stats.norm.ppf(0.975) * sqrt(1 / a - 1 / n + 1 / b - 1 / m)
    interval = [rr * exp(z * radius) for z in (-1, 1)]
    assert g[i][3] == f"{rr:.3f}({interval[0]:.3f}-{interval[1]:.3f})"
    (live,) = [r for r in grid(root, "Table 3") if r[0].startswith("Live birth")]
    totals = [
        sum(count(r[1])[0] for r in grid(root, t) if r[0].startswith("Live birth"))
        for t in ("Table 4", "Table 5")
    ]
    assert totals == [39, 39] and count(live[1]) == (38, 39.0)
    return dict(
        rr=rr,
        interval=interval,
        fisher=binary(a, b, n, m)["fisher"],
        preceding_row=g[i - 1],
        live_birth=live,
        subgroup_totals=totals,
        live_birth_tests=[pearson(k, 29, 100, 107) for k in (38, 39)],
    )


def crosschecks(pmc, root, rows):
    if pmc == "PMC10710382":
        return surgery(root, rows)
    if pmc == "PMC11069207":
        return breastfeeding(rows[0])
    if pmc == "PMC12667153":
        return labs(root)
    if pmc == "PMC12487245":
        return fertility(root, rows[0])
    if pmc in ("PMC9631462", "PMC11183281"):
        label, key = (
            ("Table I", "(1.197 to 1.773)")
            if pmc == "PMC9631462"
            else ("Table 3", "2.92(2.18-2.40)")
        )
        (row,) = [r for r in grid(root, label) if key in r]
        return dict(table=label, row=row)
    if pmc == "PMC13032453":
        (repeated,) = [
            txt(p)
            for p in root.xpath("body//p")
            if "0.066-0.38" in txt(p) and "employment" in txt(p)
        ]
        assert "OR = 0.5" in repeated
        return dict(results_repeat=rows[0]["printed"])
    if pmc == "PMC13663280":
        (row,) = [
            r
            for r in grid(root, "Table 5")
            if r[0].startswith("Intra-abdominal abscess")
        ]
        a, b = [count(c)[0] for c in row[1:3]]
        return dict(
            combined=pearson(a, b, 59, 59),
            grade_ii_randomized=pearson(*rows[0]["counts"], 60, 60),
        )
    if pmc == "PMC11849827":
        g = grid(root, "Table 2")
        (row,) = [r for r in g if r[0] == "Augmentation of labor"]
        (a, _), (b, pc) = [count(s) for s in row[1:]]
        assert all("61" in c for c in g[0][1:])
        return dict(
            header=g[0],
            row=row,
            crude_or_headers=a * (61 - b) / (b * (61 - a)),
            crude_or_implied_percentage=a * (round(b * 100 / pc) - b) / (b * (61 - a)),
        )
    if pmc == "PMC12440452":
        return dict(
            log_symmetric_lower=float(rows[0]["estimate"]) ** 2
            / float(rows[0]["interval"][1])
        )
    return {}
