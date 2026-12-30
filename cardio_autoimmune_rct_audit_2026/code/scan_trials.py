"""Screen Europe PMC JATS and CT.gov v2. Findings are for verification, not adjudications."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import threading
import time
import zlib
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import requests
from lxml import etree as ET
from scipy import stats
from scipy.special import ndtri, stdtr

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE = ROOT.parent / "ALREADY_AUDITED_OR_POSTED_DOIS.txt"
OUT = ROOT / "results"
XML = ROOT / "raw_sources/xml"
CT = ROOT / "raw_sources/ctgov"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
REG = "https://clinicaltrials.gov/api/v2/studies/"
DOMAINS = {
    "Heart Disease": [
        "heart failure",
        "heart disease",
        "myocardial infarction",
        "coronary",
        "atrial fibrillation",
    ],
    "Stroke": ["stroke", "cerebral infarction", "intracerebral hemorrhage"],
    "Hypertension": ["hypertension", "blood pressure", "hypertensive"],
    "Autoimmune": [
        "rheumatoid arthritis",
        "lupus",
        "inflammatory bowel disease",
        "IBD",
        "Crohn",
        "ulcerative colitis",
        "psoriasis",
    ],
    "Chronic Pain": ["osteoarthritis", "migraine", "neuropathic pain", "fibromyalgia"],
}
FILTER = (
    " AND OPEN_ACCESS:Y AND SRC:MED AND PUB_YEAR:[2015 TO 2026] "
    'AND (PUB_TYPE:"Randomized Controlled Trial" OR PUB_TYPE:"Meta-Analysis") '
    'NOT RETRACTED NOT ERRATUM NOT PUB_TYPE:"Retracted Publication" NOT PUB_TYPE:"Published Erratum"'
)
local = threading.local()


def get(url, params=None, kind="json", tries=4):
    if not hasattr(local, "http"):
        local.http = requests.Session()
        local.http.headers.update(
            {"User-Agent": "OpenScienceTrialAudit/1.0", "Accept-Encoding": "gzip, deflate"}
        )
    client = local.http
    for attempt in range(tries):
        delay = 2**attempt + random.random()
        try:
            r = client.get(url, params=params, timeout=30)
            if r.status_code == 429 and r.headers.get("Retry-After", "").isdigit():
                delay = max(delay, int(r.headers["Retry-After"]))
            r.raise_for_status()
            if kind == "xml":
                if b"<article" not in r.content[:10000]:
                    raise ValueError("Not article XML")
                return r.content
            obj = json.loads(r.content)
            return obj if kind == "json" else r.content
        except (requests.RequestException, ValueError) as e:
            if attempt == tries - 1 or (
                isinstance(e, requests.HTTPError) and e.response.status_code in (400, 401, 403, 404, 410)
            ):
                raise
            time.sleep(delay)


def doi(s):
    return re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", (s or "").strip().lower()).strip()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def write_lines(path, rows):
    with path.open("w") as f:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, allow_nan=False), file=f)


def exclusions():
    return {doi(s) for s in EXCLUDE.read_text().splitlines() if s.strip()}


def search(domain, quota, excluded):
    query = "(" + " OR ".join(f'TITLE:"{term}"' for term in DOMAINS[domain]) + ")" + FILTER
    cursor, rows, seen = "*", [], set()
    counts = Counter()
    while cursor and cursor not in seen:
        seen.add(cursor)
        page = get(
            EPMC + "search",
            dict(query=query, pageSize=1000, resultType="lite", cursorMark=cursor, format="json"),
        )
        for r in page["resultList"]["result"]:
            counts["retrieved"] += 1
            pt = r.get("pubType", "").lower().split("; ")
            d = doi(r.get("doi"))
            title = r.get("title", "")
            if d in excluded:
                counts["excluded_doi"] += 1
                continue
            if (
                not re.fullmatch(r"PMC\d+", r.get("pmcid", ""))
                or not d.startswith("10.")
                or not 2015 <= int(r["pubYear"]) <= 2026
                or r.get("isOpenAccess") != "Y"
                or "journal article" not in pt
                or not r.get("journalTitle")
                or not {"randomized controlled trial", "meta-analysis"}.intersection(pt)
                or re.search(
                    "retract|erratum|correction|preprint|protocol|editorial|letter|comment",
                    r["pubType"],
                    re.I,
                )
                or re.search(
                    r"\b(protocol|retracted|erratum|corrigendum|rationale and design|heat stroke)\b|^correction",
                    title,
                    re.I,
                )
            ):
                counts["ineligible"] += 1
                continue
            rows.append(
                dict(
                    domain=domain,
                    pmcid=r["pmcid"],
                    doi=d,
                    pmid=r["pmid"],
                    title=title,
                    journal=r["journalTitle"],
                    year=int(r["pubYear"]),
                    pubType=r["pubType"],
                    type="meta-analysis" if "meta-analysis" in pt else "RCT",
                    citedByCount=int(r.get("citedByCount", 0)),
                    isOpenAccess="Y",
                )
            )
        cursor = page.get("nextCursorMark")
        if len(rows) >= quota + 120 and sum(p["type"] == "RCT" for p in rows) >= quota * 0.85:
            break
    print(domain, "eligible", len(rows), counts, flush=True)
    return rows, dict(query=query, pages=len(seen), hits=page["hitCount"], **counts)


def corpus(target=4500):
    excluded = exclusions()
    with ThreadPoolExecutor(5) as pool:
        batches = list(pool.map(lambda d: search(d, target // 5, excluded), DOMAINS))
    meta = dict(
        fetched=datetime.now(timezone.utc).isoformat(),
        exclusions=len(excluded),
        exclusion_sha256=hashlib.sha256(EXCLUDE.read_bytes()).hexdigest(),
        searches={d: b[1] for d, b in zip(DOMAINS, batches)},
    )
    rng = random.Random(2026)
    stacks = []
    for papers, _ in batches:
        rng.shuffle(papers)
        rct = [r for r in papers if r["type"] == "RCT"]
        ma = [r for r in papers if r["type"] != "RCT"]
        # Prefer four trials for each synthesis, with backfill for small domains.
        order = []
        while rct or ma:
            for group in (rct, rct, rct, rct, ma):
                if group:
                    order.append(group.pop())
        stacks.append(order[::-1])
    rows, ids, dois = [], set(), set()
    while len(rows) < target and any(stacks):
        for stack in stacks:
            while stack and len(rows) < target:
                p = stack.pop()
                if p["pmcid"] not in ids and p["doi"] not in dois:
                    rows.append(p)
                    ids.add(p["pmcid"])
                    dois.add(p["doi"])
                    break
    write_lines(OUT / "corpus_index.jsonl", rows)
    write_json(OUT / "search.json", meta)
    print("Indexed", len(rows), Counter(p["type"] for p in rows), flush=True)
    return rows


def download(p):
    return zlib.compress(get(EPMC + p["pmcid"] + "/fullTextXML", kind="xml"), 2)


def collect(papers, workers=16):
    payload, errors = {}, {}
    start = time.monotonic()
    with ThreadPoolExecutor(workers) as pool:
        jobs = {pool.submit(download, p): p["pmcid"] for p in papers}
        for i, f in enumerate(as_completed(jobs), 1):
            key = jobs[f]
            try:
                payload[key] = f.result()
            except Exception as e:
                errors[key] = str(e)
            if i in (1, 10, 30) or i % 100 == 0 or i == len(jobs):
                print(
                    f"{time.monotonic() - start:.0f}s XML {len(payload)}/{i} failures {len(errors)}",
                    next(iter(errors.values()), ""),
                    flush=True,
                )
    return payload, errors


def archive_url(pmcid):
    return f"https://pmc-oa-opendata.s3.amazonaws.com/{pmcid}.1/{pmcid}.1.xml"


def archive(papers, workers=16):
    def fetch(p):
        return zlib.compress(get(archive_url(p["pmcid"]), kind="xml"), 2)

    data, errors = {}, {}
    with ThreadPoolExecutor(workers) as pool:
        jobs = {pool.submit(fetch, p): p["pmcid"] for p in papers}
        for i, f in enumerate(as_completed(jobs), 1):
            key = jobs[f]
            try:
                data[key] = f.result()
            except Exception as e:
                errors[key] = str(e)
            if i % 500 == 0 or i == len(jobs):
                print(
                    "Archive",
                    len(data),
                    "failures",
                    len(errors),
                    next(iter(errors.values()), ""),
                    flush=True,
                )
    return data, errors


def index():
    rows = [json.loads(line) for line in (OUT / "corpus_index.jsonl").read_text().splitlines()]
    excluded = exclusions()
    return [p for p in rows if doi(p["doi"]) not in excluded]


def norm(s):
    return " ".join(s.translate(str.maketrans("−–‐﹣", "----")).replace("\u200b", "").split())


def txt(node):
    return norm("".join(node.itertext())) if node is not None else ""


def cell(node):
    # Ignore footnote calls, keeping both the text of the cell and inline math signs.
    return norm("".join(node.xpath(".//text()[not(ancestor::xref or ancestor::sup)]")))


NUMBER = r"(?:\d+(?:\.\d+)?|\.\d+)"
PVAL = re.compile(rf"(?:p(?:-?value)?)?(<=|>=|[<>=≤≥])?({NUMBER}(?:e[+-]?\d+)?)", re.I)


def compact(s):
    return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", re.sub(r"\s+", "", norm(s))).rstrip("†‡*#")


def pval(s):
    m = PVAL.fullmatch(compact(str(s)))
    if m and 0 <= float(m[2]) <= 1:
        return m[1] or "=", float(m[2])


def side(p):
    if not p:
        return 0
    op, n = p
    if op in ("=", "<", "<=", "≤") and (n < 0.05 or n == 0.05 and op == "<"):
        return -1
    if op in ("=", ">", ">=", "≥") and (n > 0.05 or n == 0.05 and op == ">"):
        return 1
    return 0


def n_header(s):
    sizes = re.findall(r"\bn\s*[=:]\s*(\d[\d,]*)", s, re.I)
    if not sizes:
        sizes = re.findall(r"\(\s*(\d[\d,]*)\s*(?:patients|participants|subjects)\s*\)", s, re.I)
    if len(set(sizes)) == 1:
        n = int(sizes[0].replace(",", ""))
        if 1 < n < 10000000:
            return n


def binary(s, n):
    m = re.fullmatch(rf"(\d+)(?:/(\d+))?(?:\(({NUMBER})%?\))?", compact(s))
    if not m or not (m[2] or (n and m[3])):
        return
    x, total = int(m[1]), int(m[2] or n)
    if 0 <= x <= total and 1 < total < 10000000:
        return x, total, m[3]


def continuous(s):
    m = re.fullmatch(rf"([+-]?{NUMBER})(?:(?:±|\+/-)({NUMBER})|\(({NUMBER})\))", compact(s))
    if m and float(m[2] or m[3]) > 0:
        return float(m[1]), float(m[2] or m[3])


def binary_tests(a, b):
    x, n = a[:2]
    y, m = b[:2]
    if x + y in (0, n + m):
        return dict.fromkeys(("fisher", "pearson", "yates", "two_proportion_z"), 1.0)
    tab = [[x, n - x], [y, m - y]]
    pooled = (x + y) / (n + m)
    z = (x / n - y / m) / math.sqrt(pooled * (1 - pooled) * (1 / n + 1 / m))
    return dict(
        fisher=float(stats.fisher_exact(tab).pvalue),
        pearson=float(stats.chi2_contingency(tab, correction=False).pvalue),
        yates=float(stats.chi2_contingency(tab, correction=True).pvalue),
        two_proportion_z=math.erfc(abs(z) / math.sqrt(2)),
    )


def t_tests(a, b, n, m):
    x, sx = a
    y, sy = b
    pooled = ((n - 1) * sx * sx + (m - 1) * sy * sy) / (n + m - 2)
    t = abs(x - y) / math.sqrt(pooled * (1 / n + 1 / m))
    u, v = sx * sx / n, sy * sy / m
    df = (u + v) ** 2 / (u**2 / (n - 1) + v**2 / (m - 1))
    return dict(
        student=float(2 * stdtr(n + m - 2, -t)),
        welch=float(2 * stdtr(df, -abs(x - y) / math.sqrt(u + v))),
    )


def reversal(check, reported, tests):
    return (side(reported) == -1 and min(tests.values()) > (0.08 if check == "A" else 0.10)) or (
        side(reported) == 1 and max(tests.values()) < 0.01
    )


FAMILIES = [
    r"\b(height|weight|body mass index|bmi|waist|obesity)\b",
    r"\b(sbp|dbp|map|blood pressure|arterial pressure|pulse pressure|bp)\b",
    r"\b(ldl|hdl|cholesterol|triglycerides?|tg)\b",
    r"\b(glucose|glycated|hba1c|fpg|fasting glucose)\b",
    r"\b(creatinine|egfr|glomerular filtration)\b",
    r"\b(age|aged)\b",
]


def family(label):
    for i, pat in enumerate(FAMILIES):
        if re.search(pat, label, re.I):
            return str(i)
    return re.split(r"[,(/]", label.lower())[0].strip()


def combine(rows):
    ps = [r["student"] for r in rows]
    k = len(ps)

    def fisher(values):
        return float(stats.chi2.sf(-2 * sum(math.log(max(v, 1e-300)) for v in values), 2 * k))

    # The two-sided p is uniform under a continuous independent null. Its
    # complement tests excess similarity. Report directional Stouffer separately.
    zs = [
        math.copysign(-float(ndtri(max(p / 2, 1e-300))), r["means"][0] - r["means"][1])
        for p, r in zip(ps, rows)
    ]
    z = sum(zs) / math.sqrt(k)
    bounds = [r.get("rounding_interval", [p, p]) for r, p in zip(rows, ps)]
    return dict(
        p_diff=fisher(ps),
        p_sim=fisher(1 - p for p in ps),
        conservative_diff=fisher(v[1] for v in bounds),
        conservative_sim=fisher(1 - v[0] for v in bounds),
        signed_z=zs,
        stouffer_z=z,
        stouffer_p=math.erfc(abs(z) / math.sqrt(2)),
    )


def grid(table):
    """Expand JATS XHTML spans so header and data columns have the same indices."""
    head, body, carry = [], [], {}
    for tr in table.xpath("./tr|./thead/tr|./tbody/tr"):
        row = {c: v for c, (left, v) in carry.items()}
        carry = {c: (left - 1, v) for c, (left, v) in carry.items() if left > 1}
        c = 0
        for td in tr.xpath("./td|./th"):
            while c in row:
                c += 1
            value = cell(td)

            def span(attr):
                v = td.get(attr, "1")
                return min(128, max(1, int(v))) if v.isdigit() else 1

            # A shared p is an omnibus comparison, not an individual row result.
            if (
                tr.getparent().tag != "thead"
                and span("rowspan") > 1
                and (pval(value) or continuous(value) or "%" in value)
            ):
                value = ""
            for _ in range(span("colspan")):
                row[c] = value
                if span("rowspan") > 1:
                    carry[c] = span("rowspan") - 1, value
                c += 1
        if not row:
            continue
        items = [row.get(j, "") for j in range(max(row) + 1)]
        if tr.getparent().tag == "thead" or (not body and (not head or not tr.findall("td"))):
            head.append(items)
        else:
            body.append(items)
    cols = [
        " | ".join(dict.fromkeys(r[j] for r in head if j < len(r) and r[j]))
        for j in range(max(map(len, head), default=0))
    ]
    return cols, body


OUTCOME = re.compile(
    r"outcome|efficacy|event|end[ -]?point|mortality|stroke|bleed|pain|\bacr\d*|response|safety|adverse|result|effect|follow.up|change|improvement|complication|death|post.intervention|remission|treatment success",
    re.I,
)
BASE = re.compile(
    r"\bbaseline\b|demographic|initial characteristics|pre.treatment characteristics", re.I
)
SD = re.compile(r"\bs\.?d\.?s?\b|standard deviation", re.I)
BAN = re.compile(
    r"\bs\.?e\.?m?s?\b|standard error|\biqr\b|interquartile|median|\badjusted|ancova|\bls[ -]?means?|least.squares|geometric mean",
    re.I,
)
MODEL = re.compile(
    r"non[ -]?inferior|freeman.halton|\badjusted|regression|cox\b|hazard ratio|log.rank|kaplan.meier|stratified|mixed.model|paired t|within.group|within.arm|interaction|ancova|repeated.measures|mann.whitney|wilcoxon|time.to.event|person.years|generalized estimating",
    re.I,
)
PH = re.compile(r"(?:^|[ (|])p(?:\s*[- ]?\s*val(?:ue)?s?)?(?:$|[ *†‡(|])", re.I)


def duplicates(row, label, seen, findings, info, counts):
    # Compare full numeric cell sequences, not four tokens in one confidence interval.
    if re.search(
        r"missing|^n\b|sample size|number (of )?(patients|subjects|participants)|\bbaseline\b",
        label,
        re.I,
    ):
        return
    values = []
    for s in row[1:]:
        s = compact(s)
        if not re.fullmatch(r"[-+±%.0-9,()/<>≤≥=]+", s):
            continue
        nums = re.findall(NUMBER, s)
        if not nums:
            continue
        values.append(s)
    nonzero = [
        v
        for v in values
        if not re.match(r"^0(?:\.0+)?(?:/|\(|%|$)", v) and any(float(x) for x in re.findall(NUMBER, v))
    ]
    if all(re.fullmatch(r"\d+(?:/\d+)?\([0-9.]+%?\)|[<>]?[0-9.]+", v) for v in values):
        # Rare categorical events often give identical percentages and derived p values.
        counts_only = [int(v.split("(")[0].split("/")[0]) for v in values if "(" in v]
        if counts_only and max(counts_only) <= 3:
            return
    if (
        len(nonzero) < 4
        or len(set(nonzero)) < 3
        or sum(
            "." in v or "±" in v or any(float(f) > 100 for f in re.findall(NUMBER, v)) for v in nonzero
        )
        < 3
    ):
        return
    counts["E_rows"] += 1
    key = tuple(values)
    evidence = dict(**info, row_label=label, row=row)
    if key in seen:
        other = seen[key]
        if label.casefold() != other["row_label"].casefold() or info["headers"] != other["headers"]:
            findings.append(
                dict(
                    check="E",
                    level=2,
                    reason="Repeated multi-cell outcome pattern; verify shared populations or nested endpoints",
                    first=other,
                    second=evidence,
                    matched_cells=values,
                )
            )
    else:
        seen[key] = evidence


NCT = re.compile(r"NCT\d{8}(?!\d)", re.I)
POS = re.compile(
    r"\bsignificantly (?:more effective|superior|improv|lower|reduc|decreas|increas|better|higher|greater)|\bsignificant (?:benefit|improvement|reduction|decrease|increase)|\bsuperior to\b",
    re.I,
)
NEG = re.compile(
    r"\b(?:no|not|neither|without|non|did not|failed to)\b.{0,40}"
    + r"(?:significant|superior)"
    + r"|\b(?:no|not|without|non)[ -](?:a )?(?:statistically )?significant",
    re.I,
)
PRIMARY = re.compile(
    r"\b(?:co[ -]?)?primary (?:efficacy )?(?:outcome|measure|end[ -]?point|objective)", re.I
)


def parse(p, buf):
    root = ET.fromstring(zlib.decompress(buf), ET.XMLParser(resolve_entities=False, no_network=True))
    if root.tag != "article":
        raise ValueError("missing article")
    meta = root.find("./front/article-meta")
    ids = {a.get("pub-id-type"): txt(a) for a in meta.findall("article-id")}
    pmc = ids.get("pmcid") or ids.get("pmc") or ids.get("pmcaid")
    if not pmc or pmc.removeprefix("PMC") != p["pmcid"][3:] or doi(ids.get("doi")) != p["doi"]:
        raise ValueError("ID mismatch " + str(ids))
    if root.get("article-type") in ("correction", "retraction", "letter", "editorial"):
        raise ValueError("ineligible article type")
    return root


def registration(p, root):
    meta = root.find("./front/article-meta")
    abstract = " ".join(txt(a) for a in meta.findall("abstract"))
    sentences = re.split(r"(?<=[.!?])\s+", abstract)
    claims = [v for v in sentences if POS.search(v) and not NEG.search(v)]
    primary = [v for v in sentences if PRIMARY.search(v)]

    def ids(s):
        return set(NCT.findall(s.upper()))

    front = ids(ET.tostring(meta, encoding="unicode"))
    body = (
        ids(ET.tostring(root.find("body"), encoding="unicode"))
        if root.find("body") is not None
        else set()
    )
    all_ids = ids(ET.tostring(root, encoding="unicode"))
    return dict(
        pmcid=p["pmcid"],
        rct=p["type"] == "RCT",
        claims=claims,
        primary=primary,
        front=sorted(front),
        body=sorted(body),
        ncts=sorted(all_ids),
        cited=p["citedByCount"],
    )


def priority(entries, limit=750):
    scores = {}
    for x in entries:
        for nct in x["ncts"]:
            score = (
                x["rct"],
                nct in x["front"],
                len(x["front"]) == 1,
                bool(x["claims"]),
                nct in x["body"],
                -len(x["ncts"]),
                x["cited"],
            )
            scores[nct] = max(scores.get(nct, ()), score)
    return sorted(scores, key=scores.get, reverse=True)[:limit]


def fetch_registry(selected, cache, workers=8):
    def fetch(nct):
        raw = get(REG + nct, kind="raw")
        if json.loads(raw)["protocolSection"]["identificationModule"]["nctId"] != nct:
            raise ValueError("registry ID mismatch")
        return raw

    failed = {}
    with ThreadPoolExecutor(workers) as pool:
        jobs = {pool.submit(fetch, n): n for n in selected if n not in cache}
        for i, f in enumerate(as_completed(jobs), 1):
            try:
                cache[jobs[f]] = f.result()
            except Exception as e:
                failed[jobs[f]] = str(e)
            if i % 100 == 0 or i == len(jobs):
                print("CT.gov", i, "errors", len(failed), next(iter(failed.values()), ""), flush=True)
    return failed


def gather(papers, data):
    entries, invalid = [], {}
    for p in papers:
        key = p["pmcid"]
        if key not in data:
            continue
        try:
            root = parse(p, data[key])
            entries.append(registration(p, root))
        except Exception as e:
            invalid[key] = str(e)
    return entries, invalid


def half_unit(value):
    return 0.5 * 10 ** (-len(value.partition(".")[2]))


def test_table(wrap, table, paper, counts, seen, findings, diagnostics=None):
    headers, rows = grid(table)
    label, caption, foot = (txt(wrap.find(k)) for k in ("label", "caption", "table-wrap-foot"))
    desc = label + " " + caption
    info = dict(
        table_id=wrap.get("id"), table_label=label, caption=caption, headers=headers, notes=foot[:1400]
    )
    baseline = bool(BASE.search(desc) or re.search(r"\btable\s*(?:0?1|i)\b", label, re.I))
    outcome = bool(OUTCOME.search(desc) and not baseline)
    if not (baseline or outcome):
        return
    counts["baseline_tables" if baseline else "outcome_tables"] += 1
    ns = [n_header(h) for h in headers]
    arms = [
        i for i, n in enumerate(ns) if n and not re.search(r"\boverall\b|\btotal\b", headers[i], re.I)
    ]
    ps = [i for i, h in enumerate(headers) if PH.search(h)]
    context = " ".join([desc, *headers, foot])
    is_sd = SD.search(" ".join([desc, *headers]) if outcome else context) and not BAN.search(context)
    modeled = MODEL.search(context) or re.search(
        r"cross[ -]?over|cluster.random|split.body", paper["title"], re.I
    )
    eligible = paper["type"] == "RCT" and not modeled
    if baseline and (
        re.search(
            r"change from baseline|with and without|by sex|by .* status|according to|subgroup|women versus men|treatment received",
            desc,
            re.I,
        )
        or re.search(
            r"\b(male|female|men|women|frail|prefrail|diabetes|episodic|chronic|normal|prolonged|nmm|healthy)\b",
            " ".join(headers[i] for i in arms),
            re.I,
        )
    ):
        return
    base_rows, families = [], set()
    subgroup = ""
    for num, row in enumerate(rows, 1):
        unique = set(filter(None, row))
        if len(unique) == 1:
            subgroup = next(iter(unique))
            continue
        if len(row) < 3 or not row[0]:
            continue
        split = min(arms) if arms else 1
        name = " / ".join(dict.fromkeys(filter(None, [subgroup, *row[:split]])))
        line = dict(**info, row_number=num, row_label=name, row=row)
        if outcome:
            duplicates(row, name, seen, findings, info, counts)
        if (
            not eligible
            or len(headers) != len(row)
            or (
                outcome
                and re.search(
                    r"(?<!from )baseline|pre[- ]?(?:treatment|test|operative|intervention)|\bbefore\b|\bT1a?\b|\binitial\b",
                    name,
                    re.I,
                )
            )
        ):
            continue
        report = None
        if outcome:
            if len(ps) == 1:
                report = pval(row[ps[0]])
            elif not ps:
                explicit = [pval(v) for v in row if re.match(r"^[pP]\s*[<>=≤≥]", v)]
                if len(explicit) == 1:
                    report = explicit[0]
            if not report:
                continue
        if outcome and len(arms) <= 2:
            pairs = [(j, binary(v, ns[j])) for j, v in enumerate(row) if j and j not in ps]
            pairs = [(j, a) for j, a in pairs if a]
            if len(pairs) == 2 and (not arms or all(j in arms for j, _ in pairs)):
                (i, a), (j, b) = pairs
                # Parenthetical decimals can also denote SDs. Require a percentage cue.
                if not all(
                    "/" in row[c]
                    or "%" in row[c]
                    or "%" in headers[c]
                    or "%" in name
                    or re.search(r"\bn\s*\(%\)|percent", context, re.I)
                    for c in (i, j)
                ):
                    continue
                if not all("/" in row[c] or "%" in row[c] for c in (i, j)) and is_sd and "%" not in name:
                    continue
                gaps = []
                for x, n, percent in (a, b):
                    if percent:
                        gaps.append(abs(x * 100 / n - float(percent)) - half_unit(percent))
                if gaps and max(gaps) > 1e-7:
                    # A percentage mismatch can be due to missing data. Don't assume the header N.
                    if all("/" in row[c] for c in (i, j)) or max(gaps) < 0.1:
                        level = 1 if max(gaps) < 0.1 else 2
                        findings.append(
                            dict(
                                **line,
                                check="A",
                                level=level,
                                arms=[a, b],
                                reason="Count percentage outside rounding interval",
                            )
                        )
                    continue
                tests = binary_tests(a, b)
                counts["A_rows"] += 1
                if reversal("A", report, tests):
                    findings.append(
                        dict(
                            **line,
                            check="A",
                            level=3,
                            arms=[a, b],
                            columns=[i, j],
                            reported=report,
                            tests=tests,
                            reason="All four unadjusted binary tests reverse significance",
                        )
                    )
                continue
        # JATS row headings can also explicitly define the summary format.
        row_sd = SD.search(name) and not BAN.search(context)
        if not (is_sd or row_sd) or len(arms) != 2 or BAN.search(name):
            continue
        i, j = arms
        a, b = continuous(row[i]), continuous(row[j])
        n, m = ns[i], ns[j]
        if not a or not b or "%" in name or not i:
            continue
        if baseline and not all("±" in row[c] or "+/-" in row[c] or SD.search(name) for c in arms):
            continue
        if not all(
            (
                "±" in row[c]
                or "+/-" in row[c]
                or SD.search(name + " " + headers[c])
                or re.search(r"mean.{0,16}(?:\bsd\b|standard deviation)", context, re.I)
            )
            for c in arms
        ):
            continue
        tests = t_tests(a, b, n, m)
        if baseline:
            if (
                min(n, m) < 15
                or family(name) in families
                or re.search(
                    r"\b(?:week|month|day)\s*\d+|follow.up|post.treatment|change from", name, re.I
                )
            ):
                continue
            families.add(family(name))
            # Bound both tails under the last displayed digit of means and SDs.
            h1, h2 = ([half_unit(v) for v in re.findall(NUMBER, compact(row[c]))] for c in arms)
            gap = abs(a[0] - b[0])
            high = t_tests((max(0, gap - h1[0] - h2[0]), a[1] + h1[1]), (0, b[1] + h2[1]), n, m)[
                "student"
            ]
            low = t_tests((gap + h1[0] + h2[0], a[1] - h1[1]), (0, b[1] - h2[1]), n, m)["student"]
            base_rows.append(
                dict(
                    row=row,
                    label=name,
                    means=[a[0], b[0]],
                    student=tests["student"],
                    rounding_interval=[low, high],
                )
            )
        else:
            counts["B_rows"] += 1
            if reversal("B", report, tests):
                findings.append(
                    dict(
                        **line,
                        check="B",
                        level=3,
                        arms=[a, b],
                        sizes=[n, m],
                        columns=arms,
                        reported=report,
                        tests=tests,
                        reason="Both independent-sample t tests reverse significance",
                    )
                )
    if baseline and len(base_rows) >= 6:
        counts["C_tables"] += 1
        stats_c = combine(base_rows)
        if diagnostics is not None:
            diagnostics.append(
                dict(
                    pmcid=paper["pmcid"], table=label, table_id=wrap.get("id"), rows=base_rows, **stats_c
                )
            )
        if min(stats_c["p_sim"], stats_c["p_diff"]) < 1e-6:
            counts["C_nominal_extreme"] += 1
        if min(stats_c["conservative_sim"], stats_c["conservative_diff"]) < 1e-6:
            findings.append(
                dict(
                    **info,
                    check="C",
                    level=2,
                    rows=base_rows,
                    sizes=[ns[i], ns[j]],
                    reason="Extreme baseline screen under independent unrounded null; check design, correlations and rounding",
                    **stats_c,
                )
            )


def tables(papers, data, valid):
    scans, flags, failures, diagnostics = {}, {}, {}, []
    for p in papers:
        key = p["pmcid"]
        if key not in valid:
            continue
        root = parse(p, data[key])
        seen, findings, counts = {}, [], Counter()
        for wrap in root.findall(".//table-wrap"):
            counts["table_wraps"] += 1
            for tab in wrap.xpath("./table|./alternatives/table"):
                counts["tables"] += 1
                try:
                    test_table(wrap, tab, p, counts, seen, findings, diagnostics)
                except Exception as e:
                    failures.setdefault(key, []).append([wrap.get("id"), repr(e)])
        if any(f["level"] == 3 for f in findings):
            methods = " ".join(
                txt(x)
                for x in root.findall(".//sec")
                if re.search("statisti|data analys", txt(x.find("title")), re.I)
            )
            abstract = txt(root.find("./front/article-meta/abstract"))
            for f in findings[:]:
                if f["level"] != 3:
                    continue
                if f["check"] == "B" and re.search(
                    r"ancova|analysis of covariance|adjusted for baseline|mixed.effects model",
                    methods,
                    re.I,
                ):
                    counts["excluded_modeled"] += 1
                    findings.remove(f)
                    continue
                if (
                    f["check"] == "B"
                    and re.search(
                        r"mann.whitney|wilcoxon rank.sum|nonparametric analyses were performed",
                        methods,
                        re.I,
                    )
                    and not re.search(
                        r"(independent|unpaired|student).{0,22}t[ -]?test",
                        methods + " " + f["notes"],
                        re.I,
                    )
                ):
                    counts["excluded_nonparametric"] += 1
                    findings.remove(f)
                    continue
                f["methods_excerpt"] = methods[:1800]
                f["abstract_p_match"] = any(
                    pval(x) == tuple(f["reported"])
                    for x in re.findall(r"\bp\s*[≤≥<>=]\s*(?:\d*\.)?\d+", abstract, re.I)
                )
                if f["abstract_p_match"]:
                    f["abstract"] = abstract
        scans[key] = counts
        if findings:
            flags[key] = findings
    print(
        "Scanned",
        len(scans),
        "errors",
        len(failures),
        "flags",
        Counter((f["check"], f["level"]) for fs in flags.values() for f in fs),
        flush=True,
    )
    return scans, flags, failures, diagnostics


def terms(text):
    stop = set(
        "from with into this that during compared between primary secondary outcome endpoint participants "
        "patients change baseline score number percentage proportion week weeks month months time study "
        "treatment group mean total after trial measure significant significantly reduction increase "
        "decrease improvement greater lower higher than more were those placebo control difference".split()
    )
    return {x.rstrip("s") for x in re.findall(r"[a-z][a-z0-9]{2,}", text.lower()) if x not in stop}


def overlap(a, b):
    x, y = terms(a), terms(b)
    return len(x & y) / max(2, min(len(x), len(y)))


def outcomes(study):
    protocol = study["protocolSection"].get("outcomesModule", {})
    prereg = [o["measure"] for o in protocol.get("primaryOutcomes", []) if o.get("measure")]
    secondary = [o["measure"] for o in protocol.get("secondaryOutcomes", []) if o.get("measure")]
    posted = []
    if study.get("hasResults"):
        for m in (
            study.get("resultsSection", {}).get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
        ):
            if m.get("type") != "PRIMARY":
                continue
            for a in m.get("analyses", []):
                p = pval(a.get("pValue", ""))
                if p:
                    posted.append(
                        dict(
                            measure=m.get("title", ""),
                            time=m.get("timeFrame"),
                            p=a["pValue"],
                            sign=side(p),
                            method=a.get("statisticalMethod"),
                            groups=a.get("groupIds"),
                        )
                    )
    return prereg, secondary, posted


def registry_checks(entries, selected, cache):
    by_nct = defaultdict(list)
    for r in entries:
        for nct in r["ncts"]:
            by_nct[nct].append(r)
    log, keep, flags = [], set(), defaultdict(list)
    for nct in selected:
        if nct not in cache:
            continue
        study = json.loads(cache[nct])
        primary, secondary, posted = outcomes(study)
        nulls = [a for a in posted if a["sign"] == 1]
        if nulls:
            keep.add(nct)
        row = dict(
            nct=nct,
            hasResults=bool(study.get("hasResults")),
            primary=primary,
            posted=posted,
            has_null=bool(nulls),
            linked_papers=[r["pmcid"] for r in by_nct[nct]],
            flags=[],
            positive_abstracts=[],
        )
        for r in by_nct[nct]:
            # A positive secondary analysis, a citation or an unrelated NCT is not a reversal.
            if not r["rct"] or r["front"] != [nct] or not r["claims"] or not primary:
                continue
            if nulls:
                row["positive_abstracts"].append(
                    dict(pmcid=r["pmcid"], claims=r["claims"], primary=r["primary"])
                )

            def best(sentence, labels):
                return max((overlap(sentence, m) for m in labels), default=0)

            explicit = [
                v
                for v in r["primary"]
                if not re.search(r"not significant|no significant|did not|failed to", v, re.I)
            ]
            switch = [
                v
                for v in explicit
                if best(v, primary) == 0
                and best(v, secondary) >= 0.75
                and any(overlap(v, c) >= 0.6 for c in r["claims"])
            ]
            matched = [
                c
                for c in r["claims"]
                if best(c, [a["measure"] for a in nulls]) >= 0.65
                and best(c, primary) >= 0.5
                and (PRIMARY.search(c) or any(overlap(c, v) >= 0.6 for v in explicit))
            ]
            if not switch and not (matched and all(a["sign"] == 1 for a in posted)):
                continue
            keep.add(nct)
            row["flags"].append(r["pmcid"])
            flags[r["pmcid"]].append(
                dict(
                    check="D",
                    level=2,
                    nct=nct,
                    registered=primary,
                    posted=posted,
                    possible_secondary=[
                        v for v in secondary if any(overlap(v, m) >= 0.75 for m in switch)
                    ],
                    abstract_primary=explicit,
                    claims=matched or r["claims"],
                    reason=(
                        "Possible primary/secondary mismatch"
                        if switch
                        else "Possible claim conflict with posted primary analysis"
                    )
                    + "; verify population, endpoint, time, model and registration history",
                )
            )
        log.append(row)
    return log, keep, flags


def rank(papers, flags):
    citations = Counter()
    journals = Counter()
    for p in papers:
        journals[p["journal"]] += 1
        citations[p["journal"]] += math.log1p(p["citedByCount"])
    candidates = []
    for p in papers:
        for f in flags.get(p["pmcid"], []):
            if f["level"] != 3:
                continue
            # Within-corpus citation proxy, not a journal impact factor.
            j = p["journal"]
            impact = math.log1p(p["citedByCount"]) + citations[j] / journals[j]
            ps = f["tests"].values()
            distance = min(ps) / 0.05 if side(f["reported"]) == -1 else 0.05 / max(max(ps), 1e-300)
            severity = 5 * int(f["abstract_p_match"]) + math.log10(distance)
            clarity = (
                int(bool(f["table_id"])) + int(bool(f["methods_excerpt"])) + int(bool(f["row_label"]))
            )
            score = severity + 0.12 * impact + 0.25 * clarity
            candidates.append(
                dict(
                    **p,
                    **f,
                    score=score,
                    severity=severity,
                    impact_proxy=impact,
                    verifiability=clarity,
                    xml=str((XML / (p["pmcid"] + ".xml")).relative_to(ROOT)),
                )
            )
    return sorted(candidates, key=lambda c: -c["score"])


def print_summary(summary, candidates):
    print(f"\nCorpus {summary['corpus']}  {summary['types']}  {summary['domains']}")
    print(
        f"XML scanned {summary['xml_scanned']}  {summary['xml_sources']}  tables {summary['coverage'].get('tables', 0)}"
    )
    print("ClinicalTrials.gov", summary["ctgov"])
    print(
        "Findings by level",
        summary["findings_by_level"],
        "unique papers by highest level",
        summary["papers_by_highest_level"],
    )
    print(f"Top {min(15, len(candidates))} Level-3 rows (up to 15, pending verification)")
    for i, c in enumerate(candidates[:15], 1):
        tests = ", ".join(f"{test}={v:.5g}" for test, v in c["tests"].items())
        print(
            f"{i:2}. {c['pmcid']} {c['doi']} {c['journal']} {c['table_label']} {c['row_label']} "
            f"p{c['reported'][0]}{c['reported'][1]}  {tests}"
        )


def report(papers, data, epmc, failures, entries, invalid, screen, selected, cache, reg_errors):
    scans, table_flags, table_errors, diagnostics = screen
    log, keep, reg_flags = registry_checks(entries, selected, cache)
    flags = {k: table_flags.get(k, []) + reg_flags.get(k, []) for k in scans}
    candidates = rank(papers, flags)
    xml_keys = {k for k, fs in flags.items() if any(f["level"] >= 2 for f in fs)}
    for dest in (XML, CT, OUT):
        dest.mkdir(parents=True, exist_ok=True)
    for k in sorted(xml_keys):
        (XML / (k + ".xml")).write_bytes(zlib.decompress(data[k]))
    for n in sorted(keep):
        (CT / (n + ".json")).write_bytes(cache[n])
    manifest = []
    for k, counts in scans.items():
        url = EPMC + k + "/fullTextXML" if k in epmc else archive_url(k)
        manifest.append(
            dict(
                pmcid=k,
                url=url,
                sha256=hashlib.sha256(zlib.decompress(data[k])).hexdigest(),
                saved=k in xml_keys,
                counts=counts,
                levels=sorted({f["level"] for f in flags[k]}),
            )
        )
    for item in log:
        nct = item["nct"]
        item.update(saved=nct in keep, sha256=hashlib.sha256(cache[nct]).hexdigest())
    counts = Counter()
    for row in scans.values():
        counts.update(row)
    all_flags = [dict(pmcid=k, **f) for k, fs in flags.items() for f in fs]
    summary = dict(
        completed_utc=datetime.now(timezone.utc).isoformat(),
        corpus=len(papers),
        types=Counter(p["type"] for p in papers),
        domains=Counter(p["domain"] for p in papers),
        xml_fetched=len(data),
        xml_scanned=len(scans),
        xml_saved=len(xml_keys),
        xml_sources={
            "Europe PMC": len(epmc & scans.keys()),
            "PMC Open Access AWS": len(scans.keys() - epmc),
        },
        scanned_domains=Counter(p["domain"] for p in papers if p["pmcid"] in scans),
        scanned_types=Counter(p["type"] for p in papers if p["pmcid"] in scans),
        coverage=counts,
        papers_with_tables=sum(bool(c["tables"]) for c in scans.values()),
        papers_tested={
            q: sum(bool(c[q]) for c in scans.values())
            for q in ("A_rows", "B_rows", "C_tables", "E_rows")
        },
        ctgov=dict(
            ncts_found=len({n for r in entries for n in r["ncts"]}),
            attempted=len(selected),
            checked=len(log),
            has_results=sum(i["hasResults"] for i in log),
            primary_p_available=sum(bool(i["posted"]) for i in log),
            any_primary_p_above_005=sum(i["has_null"] for i in log),
            saved=len(keep),
            positive_abstract_and_null_links=sum(len(i["positive_abstracts"]) for i in log),
        ),
        findings_by_level={str(i): sum(f["level"] == i for f in all_flags) for i in (1, 2, 3)},
        papers_by_highest_level=Counter(max(f["level"] for f in fs) for fs in flags.values() if fs),
        findings_by_check={ch: sum(f["check"] == ch for f in all_flags) for ch in "ABCDE"},
        level3_papers=len({c["pmcid"] for c in candidates}),
        level3_rows=len(candidates),
        xml_errors=failures,
        identifier_or_parse_errors=invalid,
        table_errors=table_errors,
        registry_errors=reg_errors,
        limitations=[
            "Europe PMC MED journal article type is a proxy for peer review. RCT indexing can include secondary reports.",
            "Screening leads only. Level 3 signals row significance reversal, not a confirmed conclusion reversal or misconduct.",
            "Level 2 includes counts, repeated patterns, baseline or registry anomalies that may have benign explanations.",
            "Level 1 is a small percentage inconsistency. No findings inferred from inaccessible or unparseable tables.",
            "Tests require compatible JATS rows. Baseline combination assumes independence and a simple randomization scheme.",
            "Registry outcomes are current, not historical. P above .05 may refer to another contrast or alpha. Text matching is heuristic.",
            "Impact score uses article citations and within-corpus journal mean log citations. Abstract p matching is numerical only.",
        ],
    )
    write_json(OUT / "scan_summary.json", summary)
    write_json(OUT / "candidates_level3.json", candidates[:40])
    write_lines(OUT / "findings.jsonl", all_flags)
    write_lines(OUT / "xml_manifest.jsonl", manifest)
    write_lines(OUT / "ctgov_checks.jsonl", log)
    write_lines(OUT / "baseline_checks.jsonl", diagnostics)
    print_summary(summary, candidates)
    return summary


def top_up(papers, data, epmc, workers=16, minimum=3000):
    """Replace mirror copies up to the direct download target, checking IDs first."""
    pending = [p for p in papers if p["pmcid"] not in epmc and p["pmcid"] in data]
    while pending and len(epmc) < minimum:
        n = minimum - len(epmc)
        batch, pending = pending[:n], pending[n:]
        responses, _ = collect(batch, workers)
        for p in batch:
            k = p["pmcid"]
            if k not in responses:
                continue
            try:
                parse(p, responses[k])
            except (ValueError, ET.XMLSyntaxError):
                continue
            data[k] = responses[k]
            epmc.add(k)
    return len(epmc)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reuse-index", action="store_true")
    cli.add_argument("--target", type=int, default=4500)
    cli.add_argument("--workers", type=int, default=16)
    cli.add_argument("--ncts", type=int, default=750)
    cli.add_argument(
        "--mirror",
        action="store_true",
        help="Supplement Europe PMC with PMC Open Access AWS, prioritizing direct retrieval of flagged XML",
    )
    args = cli.parse_args()
    OUT.mkdir(exist_ok=True)
    papers = index() if args.reuse_index else corpus(args.target)
    if args.mirror:
        data, errors = archive(papers, args.workers)
        epmc = set()
        entries, invalid = gather(papers, data)
        first = tables(papers, data, {r["pmcid"] for r in entries})
        wanted = {k for k, fs in first[1].items() if any(f["level"] >= 2 for f in fs)}
        check = [p for p in papers if p["pmcid"] in wanted | errors.keys() | invalid.keys()]
        extra, errored = collect(check, args.workers)
        for p in check:
            k = p["pmcid"]
            if k in extra:
                try:
                    parse(p, extra[k])
                except (ValueError, ET.XMLSyntaxError):
                    continue
                data[k] = extra[k]
                epmc.add(k)
                errors.pop(k, None)
            elif k not in data:
                errors[k] = errored[k]
        top_up(papers, data, epmc, args.workers)
    else:
        data, errors = collect(papers, args.workers)
        epmc = set(data)
    entries, invalid = gather(papers, data)
    selected = priority(entries, args.ncts)
    cache = {}
    with ThreadPoolExecutor(1) as pool:
        reg_job = pool.submit(fetch_registry, selected, cache, min(8, args.workers))
        screen = tables(papers, data, {r["pmcid"] for r in entries})
        reg_errors = reg_job.result()
    report(papers, data, epmc, errors, entries, invalid, screen, selected, cache, reg_errors)


if __name__ == "__main__":
    main()
