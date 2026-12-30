"""Broaden the independent two-arm outcome screen. Flags require manual review."""

import argparse
import hashlib
import json
import re
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import quote

import requests
from lxml import etree as ET
from scan_trials import (
    OUT,
    XML,
    binary_tests,
    compact,
    continuous,
    doi,
    n_header,
    norm,
    pval,
    reversal,
    side,
    t_tests,
    txt,
    write_json,
)

PRIORITY = ("Stroke", "Autoimmune", "Chronic Pain", "Heart Disease", "Hypertension")
LOCAL = threading.local()


def papers():
    with (OUT / "corpus_index.jsonl").open() as f:
        index = {p["pmcid"]: p for p in map(json.loads, f)}
    with (OUT / "xml_manifest.jsonl").open() as f:
        batch = [
            dict(index[m["pmcid"]], url=m["url"], manifest_sha256=m["sha256"])
            for m in map(json.loads, f)
            if m["counts"].get("outcome_tables", 0) >= 1
        ]
    return sorted(
        batch,
        key=lambda p: (
            ".s3." not in p["url"],
            p["type"] != "RCT",
            PRIORITY.index(p["domain"]),
        ),
    )


def request(url, payload=None, attempts=3):
    if not hasattr(LOCAL, "client"):
        LOCAL.client = requests.Session()
        LOCAL.client.headers.update({"User-Agent": "OpenScienceTrialAudit/2.0"})
    for attempt in range(attempts):
        try:
            r = LOCAL.client.request(
                "GET" if payload is None else "POST", url, timeout=30, json=payload
            )
            r.raise_for_status()
            return r
        except requests.RequestException as exc:
            response = exc.response
            if attempt == attempts - 1 or (
                response is not None
                and response.status_code not in (408, 429, 500, 502, 503, 504)
            ):
                raise
            delay = (
                response.headers.get("Retry-After", "") if response is not None else ""
            )
            time.sleep(int(delay) if delay.isdigit() else 2**attempt)


def fetch(p, cache=None, reuse_saved=False):
    path = cache / (p["pmcid"] + ".xml") if cache else None
    if path and path.exists():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == p["manifest_sha256"]:
            p["cached"] = True
            return data
    saved = XML / (p["pmcid"] + ".xml")
    backup = (
        saved.is_file()
        and hashlib.sha256(saved.read_bytes()).hexdigest() == p["manifest_sha256"]
    )
    if backup and reuse_saved:
        p["cached"] = True
        return saved.read_bytes()
    try:
        data = request(p["url"], attempts=1 if backup else 3).content
    except requests.RequestException:
        if not backup:
            raise
        p["source_fallback"] = "hash-matched pass 1 XML after request failed"
        return saved.read_bytes()
    if b"<article" not in data[:10000]:
        raise ValueError("Missing article XML")
    if path:
        path.write_bytes(data)
    return data


TABLE1 = re.compile(r"^\s*(?:tab(?:le)?\.?\s*)?(?:0?1|i)(?:\b|[a-d]\b)", re.IGNORECASE)
BASE = re.compile(
    r"\bbaseline\b|demographic|pre[- ]treatment characteristics", re.IGNORECASE
)
P_HEADER = re.compile(
    r"\bp(?:\s*[-.]?\s*val(?:ue)?s?)?\b|\bprobability\b", re.IGNORECASE
)
UNSUITABLE_P = re.compile(
    r"\b(?:within|intra)[ -]?(?:group|arm)|interaction|heterogeneity|"
    r"non[- ]?inferior|\btrend\b|\bpaired\b|\badj\b",
    re.IGNORECASE,
)
MODEL = re.compile(
    r"\badjust(?:ed|ment|ing)?\b|\bmultiva(?:riate|riable)\w*|"
    r"\b(?:aHR|aOR)\b|covariate[- ]adjusted|\bANCOVA\b",
    re.IGNORECASE,
)
RATIO = re.compile(r"\b(?:odds|hazard) ratios?\b|\bHRs?\b", re.IGNORECASE)
SD = re.compile(r"\bs\.?\s?d\.?s?\b|\bstandard deviations?\b", re.IGNORECASE)
NO_SD = re.compile(
    r"\bs\.?\s?e\.?(?:\s?m\.?)?s?\b|standard errors?|\bIQRs?\b|"
    r"inter[- ]?quartile|\bmedians?\b|\bc\.?i\.?s?\b|confidence intervals?|"
    r"\bl\.?s\.?[ -]?means?|least[ -]squares|log[ -]?rank|geometric mean",
    re.IGNORECASE,
)
TOTAL = re.compile(
    r"\boverall\b|(?:^|\| )total\b|^all (?:patients|participants|subjects)\b",
    re.IGNORECASE,
)
FIRST = re.compile(r"^(?:total(?:\b.*)?|n\s*[:.]?(?:\s*\(%\))?)$", re.IGNORECASE)
COUNT = re.compile(r"(\d+)(?:/(\d+))?(?:\(((?:\d+(?:\.\d+)?|\.\d+))%?\))?")
OR = re.compile(r"\bORs?\b")


def binary(value, size):
    m = COUNT.fullmatch(compact(value))
    if not m or not (m[2] or (size and m[3])):
        return None
    k, n = int(m[1]), int(m[2] or size)
    if not 0 <= k <= n or not 0 < n < 10_000_000:
        return None
    if m[3] and abs(k * 100 / n - float(m[3])) > 1.5 + 1e-12:
        return None
    return k, n, m[3]


def value(node):
    # Keep line breaks between an arm name and N. Omit inline footnote links.
    if len(node) == 0:
        return norm(node.text or "")
    parts = [node.text or ""]
    for child in node:
        if child.tag not in ("xref", "sup") and isinstance(child.tag, str):
            if child.tag in ("break", "br", "p"):
                parts.append(" ")
            parts.append(value(child))
        parts.append(child.tail or "")
    return norm("".join(parts))


def span(node, key):
    raw = node.get(key, "1")
    return max(1, min(int(raw), 512)) if raw.isdigit() else 1


def grid(table):
    """Expand both axes. Keep header ancestry, suppress shared numeric body cells."""
    head, rows, origins = [], [], []
    for group in [*table.findall("thead"), table, *table.findall("tbody")]:
        carry = {}
        for tr in group.findall("tr"):
            cells = [td for td in tr if td.tag in ("td", "th")]
            header = group.tag == "thead" or (
                not rows
                and (
                    all(td.tag == "th" for td in cells)
                    or (
                        not head
                        and any(
                            P_HEADER.search(value(td)) or n_header(value(td))
                            for td in cells
                        )
                    )
                )
            )
            row = {i: v for i, (v, _) in carry.items()}
            carry = {i: (v, n - 1) for i, (v, n) in carry.items() if n > 1}
            sources = {}
            col = 0
            for td in cells:
                width, height = span(td, "colspan"), span(td, "rowspan")
                v = value(td)
                if (
                    not header
                    and (width > 1 or height > 1)
                    and (pval(v) or continuous(v) or COUNT.fullmatch(compact(v)))
                ):
                    v = ""
                while any(j in row for j in range(col, col + width)):
                    col += 1
                for j in range(col, col + width):
                    row[j] = v
                    sources[j] = col
                    if height > 1:
                        carry[j] = (v, height - 1)
                col += width
            if row:
                if header:
                    # Track which columns share one parent cell (e.g. pre and post).
                    origins.append(sources)
                    head.append(row)
                else:
                    rows.append(row)
    width = 1 + max((max(r) for r in head + rows), default=-1)
    headers = [
        " | ".join(dict.fromkeys(r[i] for r in head if r.get(i))) for i in range(width)
    ]
    sizes = [None] * width
    source = list(range(width))
    for r, cells in zip(head, origins):
        for i, origin in cells.items():
            n = n_header(r[i])
            if n:
                sizes[i], source[i] = n, origin
    body = [[r.get(i, "") for i in range(width)] for r in rows]
    if body and FIRST.fullmatch(body[0][0]):
        for j, v in enumerate(body[0][1:], 1):
            m = re.fullmatch(r"(?:[nN][=:]?)?(\d+)(?:\(100(?:\.0+)?%?\))?", compact(v))
            if m and not sizes[j] and 1 < int(m[1]) < 10_000_000:
                sizes[j], source[j] = int(m[1]), j
    return headers, sizes, body, source


def count_cells(cols, headers, sizes, source, row):
    # Some tables put count and percentage in adjacent subcolumns within one arm.
    pairs = []
    for i in cols:
        cell = row[i]
        if (
            i + 1 in cols
            and source[i] == source[i + 1]
            and headers[i + 1].split(" | ")[-1].lower()
            in ("%", "percent", "percentage")
            and re.fullmatch(r"\d+", compact(cell))
        ):
            cell += " (" + row[i + 1].rstrip("%") + "%)"
        item = binary(cell, sizes[i])
        if item:
            pairs.append((i, item))
    return pairs


def comparisons(headers):
    """Pair a p column with its block, e.g. week 4 (A,B,P), week 8 (A,B,P)."""
    ps = [i for i, h in enumerate(headers) if P_HEADER.search(h)]
    valid = [
        i
        for i in ps
        if not UNSUITABLE_P.search(headers[i]) and not MODEL.search(headers[i])
    ]
    for pos, j in enumerate(ps):
        if j not in valid:
            continue
        if len(valid) == 1:
            block = range(len(headers))
        else:
            block = range(1 + ps[pos - 1] if pos else 0, j)
            if pos == 0 and len(ps) > 1 and ps[1] - j < 3:
                continue  # several adjacent p-values without a clear assignment
        yield j, [i for i in block if i not in ps and not TOTAL.search(headers[i])]


def scan_table(wrap, table, counts):
    label, caption, foot = (
        txt(wrap.find(k)) for k in ("label", "caption", "table-wrap-foot")
    )
    if (
        TABLE1.search(label)
        or re.match(r"^table\s+(?:0?1|i)\b", caption, re.IGNORECASE)
        or BASE.search(label + " " + caption)
    ):
        return
    headers, sizes, body, source = grid(table)
    desc = " ".join([caption, *headers])
    context = desc + " " + foot
    if MODEL.search(caption + " " + foot) or re.search(
        r"non[- ]?inferior", caption, re.IGNORECASE
    ):
        return
    plans = list(comparisons(headers))
    has_p = any(P_HEADER.search(h) for h in headers)
    if has_p and not plans:
        return
    counts["tables_screened"] += 1
    section = ""
    for num, row in enumerate(body, 1):
        unique = set(filter(None, row))
        if len(unique) == 1:
            section = next(iter(unique))
            continue
        if len(unique) < 2:
            continue
        local = {j: n for j, v in enumerate(row) if (n := n_header(v))}
        if len(local) >= 2:
            for j, n in local.items():
                sizes[j], source[j] = n, j
            section = row[0]
            continue
        choices = plans
        if not has_p:
            js = [
                i
                for i, v in enumerate(row)
                if re.match(r"^p\s*[<>=≤≥]", v, re.IGNORECASE)
            ]
            if len(js) != 1:
                continue
            choices = [
                (
                    js[0],
                    [
                        i
                        for i, h in enumerate(headers)
                        if i != js[0] and not TOTAL.search(h)
                    ],
                )
            ]
        for pc, cols in choices:
            report = pval(re.sub(r"(?<=\d)[a-f∗⁎§¶]+$", "", row[pc]))
            if not report or len(cols) < 2:
                continue
            line = " ".join([section, *row])
            if MODEL.search(line) or (
                MODEL.search(desc)
                and not re.search(r"unadjusted|crude", headers[pc], re.IGNORECASE)
            ):
                continue
            pairs = count_cells(cols, headers, sizes, source, row)
            arms = [i for i in cols if sizes[i]]
            if len({source[i] for i in arms}) > 2:
                continue
            if len(pairs) == 2 and not (
                SD.search(line + " " + desc)
                and all("%" not in row[k] and "/" not in row[k] for k, _ in pairs)
                and (SD.search(line) or "%" not in line + " " + desc)
            ):
                check = "A"
                (i, a), (j, b) = pairs
                if (
                    MODEL.search(headers[i] + " " + headers[j])
                    or RATIO.search(headers[pc])
                    or OR.search(headers[pc])
                ):
                    continue
                if re.search(
                    r"\bPYs?\b|(?:person|patient)s?[ -]years?",
                    headers[i] + " " + headers[j],
                    re.IGNORECASE,
                ):
                    continue
                ratio_context = RATIO.search(desc) or OR.search(desc)
                if ratio_context and re.search(
                    r"\bcox\b|IPTW|hazard ratios?.*p[- ]?values?", foot, re.IGNORECASE
                ):
                    continue
                if ratio_context and re.search(r"\bHR\s*/\s*OR\b", desc):
                    continue
                # A single p covering >2 exhaustive categories is an omnibus test.
                if (
                    i >= 2
                    and row[0]
                    and num + 1 < len(body)
                    and all(
                        r[0] == row[0]
                        and not r[pc]
                        and binary(r[i], sizes[i])
                        and binary(r[j], sizes[j])
                        for r in body[num : num + 2]
                    )
                ):
                    continue
                if not any("%" in row[k] or "/" in row[k] for k in (i, j)) and (
                    SD.search(line)
                    or re.search(r"\bmedian|\bIQR\b", line, re.IGNORECASE)
                    or (
                        re.search(r"\bmedian|\bIQR\b", desc, re.IGNORECASE)
                        and "%" not in line
                    )
                ):
                    continue
                ns = [a[1], b[1]]
            elif len(arms) == 2:
                check = "B"
                i, j = arms
                if (
                    MODEL.search(desc)
                    or not SD.search(desc + " " + line)
                    or NO_SD.search(context + " " + line)
                ):
                    continue
                a, b = continuous(row[i]), continuous(row[j])
                if (
                    not a
                    or not b
                    or re.search(r"\bn\s*\(\s*%\s*\)", line, re.IGNORECASE)
                ):
                    continue
                ns = [sizes[i], sizes[j]]
            else:
                continue
            if source[i] == source[j] or (
                re.search(r"\b(?:pre|before)\b", headers[i], re.IGNORECASE)
                and re.search(r"\b(?:post|after)\b", headers[j], re.IGNORECASE)
            ):
                continue
            labels = [
                v
                for k, v in enumerate(row[:i])
                if not sizes[k]
                and not P_HEADER.search(headers[k])
                and not pval(v)
                or (k == 0 and not sizes[k])
            ]
            name = " / ".join(dict.fromkeys(filter(None, [section, *labels])))
            if re.search(
                r"(?<!from )\bbaseline\b|\bpre[- ]?(?:treatment|test|intervention)\b",
                name,
                re.IGNORECASE,
            ):
                continue
            tests = binary_tests(a, b) if check == "A" else t_tests(a, b, *ns)
            counts[check + "_rows"] += 1
            if reversal(check, report, tests):
                cautions = []
                if re.search(
                    r"\bpreoperative\b|\bT1a\b|at inclusion|lost to follow|\bpretest\b",
                    name + " " + caption + " " + headers[i],
                    re.IGNORECASE,
                ):
                    cautions.append("Possible pretreatment or attrition comparison")
                if re.search(
                    r"\brelapse\b|\bdeaths\b|\bsurvivors\b|\bwithout instability\b|\bno AF\b",
                    headers[i] + " " + headers[j],
                    re.IGNORECASE,
                ):
                    cautions.append("Possible nonrandomized subgroup comparison")
                if RATIO.search(desc + " " + line) or OR.search(desc + " " + line):
                    cautions.append(
                        "HR/OR alongside arm counts. Check the p-value contrast"
                    )
                if re.search(
                    r"wilcoxon|kruskal|mann.whitney|log.rank|cox\b|friedman",
                    context,
                    re.IGNORECASE,
                ):
                    cautions.append("Alternative test mentioned")
                yield {
                    "cautions": cautions,
                    "level": 3,
                    "check": check,
                    "table_id": wrap.get("id"),
                    "table_label": label,
                    "caption": caption,
                    "headers": headers,
                    "notes": foot,
                    "row_number": num,
                    "row_label": name,
                    "row": row,
                    "columns": [i, j],
                    "sizes": ns,
                    "arms": [a, b],
                    "p_column": pc,
                    "reported_text": row[pc],
                    "reported": report,
                    "tests": tests,
                }


EMAIL = re.compile(r"[\w.+%-]+@[\w.-]+\.[a-zA-Z]{2,}")


def contacts(root):
    meta = root.find("front/article-meta")
    notes = meta.findall(".//corresp")
    notes.extend(
        n
        for n in meta.findall(".//author-notes/fn")
        if re.search("correspond", txt(n), re.IGNORECASE)
    )
    info = root.findall(".//sec[@sec-type='contrib-info']/p")
    authors = []
    for c in meta.iter("contrib"):
        refs = c.findall("xref")
        links = {rid for x in refs for rid in x.get("rid", "").split()}
        linked = [n for n in notes if n.get("id") in links]
        if not (
            c.get("corresp") == "yes"
            or linked
            or any(x.get("ref-type") == "corresp" or "✉" in txt(x) for x in refs)
        ):
            continue
        name = norm(
            " ".join(txt(c.find("name/" + tag)) for tag in ("given-names", "surname"))
        )
        name = name or txt(c.find("string-name"))
        emails = [txt(n) for n in c.iter("email") if EMAIL.fullmatch(txt(n))]
        if not emails and name:
            emails = [e for n in info if name in txt(n) for e in EMAIL.findall(txt(n))]
        if not emails:
            initials = "".join(part[0] for part in re.findall(r"\w+", name))
            for note in linked or notes:
                values = EMAIL.findall(txt(note))
                if len(values) == 1 and (
                    linked or name in txt(note) or len(notes) == 1
                ):
                    emails = values
                elif initials:
                    emails = [
                        email
                        for email, code in re.findall(
                            r"(" + EMAIL.pattern + r")\s*\(([^)]+)\)", txt(note)
                        )
                        if re.sub(r"\W", "", code) == initials
                    ]
                if emails:
                    break
        for email in dict.fromkeys(emails or [None]):
            authors.append({"name": name or None, "email": email})
    return authors


def crossref(p):
    url = "https://api.crossref.org/works/" + quote(p["doi"], safe="/")
    data = request(url).json()
    m = data["message"]
    if data["status"] != "ok" or doi(m["DOI"]) != doi(p["doi"]):
        raise ValueError("Crossref response mismatch")
    updates = {k: m[k] for k in ("updated-by", "update-to") if m.get(k)}
    for key, links in m.get("relation", {}).items():
        if links and re.search(
            "retract|correct|update|withdraw|erratum|concern", key, re.IGNORECASE
        ):
            updates[key] = links
    return {
        "url": url,
        "status": "review" if updates else "no_updates_found",
        "updates": updates,
        "indexed": m.get("indexed", {}).get("date-time"),
    }


def pubpeer(p):
    url = "https://pubpeer.com/v3/publications?devkey=PubPeerExtension"
    ids = {"dois": [p["doi"]], "pmids": [p["pmid"]]}
    data = request(url, ids).json()
    if data.get("status") != "good" or not isinstance(data.get("feedbacks"), list):
        raise ValueError("Unexpected PubPeer response")
    feedback = data["feedbacks"]
    if any(
        str(f["id"]).lower() not in (p["doi"].lower(), str(p["pmid"])) for f in feedback
    ):
        raise ValueError("PubPeer ID mismatch")
    comments = max((int(f["total_comments"]) for f in feedback), default=0)
    return {
        "url": url,
        "query": ids,
        "status": "comments_found" if comments else "no_comments_returned",
        "comments": comments,
        "threads": [f.get("url") for f in feedback],
    }


def verify(p):
    for key, check in (("crossref", crossref), ("pubpeer", pubpeer)):
        try:
            p[key] = check(p)
        except (requests.RequestException, ValueError, KeyError, TypeError) as e:
            p[key] = {"status": "unknown", "error": str(e)}
    p["verified"] = (
        p["crossref"]["status"] == "no_updates_found"
        and p["pubpeer"].get("comments") == 0
    )
    p["checked_utc"] = datetime.now(UTC).isoformat()


def strength(hit):
    tests = hit["tests"].values()
    return (
        min(tests) / (0.08 if hit["check"] == "A" else 0.10)
        if side(hit["reported"]) == -1
        else 0.01 / max(max(tests), 1e-300)
    )


def scan(p, cache, reuse_saved=False):
    data = fetch(p, cache, reuse_saved)
    digest = hashlib.sha256(data).hexdigest()
    root = ET.fromstring(data, ET.XMLParser(resolve_entities=False, no_network=True))
    ids = {
        n.get("pub-id-type"): txt(n)
        for n in root.findall("front/article-meta/article-id")
    }
    pmc = ids.get("pmcid") or ids.get("pmc") or ids.get("pmcaid", "")
    if (
        root.tag != "article"
        or pmc.removeprefix("PMC") != p["pmcid"][3:]
        or doi(ids.get("doi")) != doi(p["doi"])
    ):
        raise ValueError("Article ID mismatch " + str(ids))
    counts = Counter()
    hits = [
        h
        for w in root.iter("table-wrap")
        for t in w.iter("table")
        for h in scan_table(w, t, counts)
    ]
    if hits:
        methods = " ".join(
            txt(sec)
            for sec in root.iter("sec")
            if re.search(
                r"statistic|data analys", txt(sec.find("title")), re.IGNORECASE
            )
        )
        if re.search(
            r"mann.whitney|kruskal|wilcoxon", methods, re.IGNORECASE
        ) and not re.search(r"\bt[- ]tests?\b", methods, re.IGNORECASE):
            for hit in hits:
                if hit["check"] == "B":
                    hit["cautions"].append(
                        "Methods mention rank tests without an explicit t-test"
                    )
        if p["type"] == "meta-analysis":
            for hit in hits:
                hit["cautions"].append(
                    "Meta-analysis. Check pooling and individual study contrasts"
                )
        hits.sort(key=lambda h: (bool(h["cautions"]), -strength(h)))
        path = XML / (p["pmcid"] + ".xml")
        if path.exists() and path.read_bytes() != data:
            raise ValueError(f"Preserving different XML at {path}")
        if not path.exists():
            path.write_bytes(data)
        p.update(sha256=digest, hits=hits, corresponding_authors=contacts(root))
    return counts, digest


def rank(p):
    best = p["hits"][0]
    return (
        not p["verified"],
        p["type"] != "RCT",
        bool(best["cautions"]),
        -len(p["hits"]),
        -strength(best),
        p["pmcid"],
    )


def report(candidates):
    lines = []
    for i, p in enumerate(candidates[:15], 1):
        h = p["hits"][0]
        tests = "  ".join(f"{k}={v!r}" for k, v in h["tests"].items())
        cells = " vs ".join(
            f"{h['row'][c]} (N={n})" for c, n in zip(h["columns"], h["sizes"])
        )
        lines.append(
            f"{i}. {p['pmcid']}  {p['title']}\n"
            f"   {p['type']}  {h['table_label'] or h['table_id']} row {h['row_number']}  "
            f"{h['row_label']}  {cells}\n"
            f"   Check {h['check']}  reported {h['reported_text']}  {tests}\n"
            f"   {p['crossref']['status']}  {p['pubpeer']['status']}  "
            + " / ".join(h["cautions"])
        )
    top = "\n".join(line.rstrip() for line in lines) + "\n"
    (OUT / "pass2_top15.txt").write_text(top)
    print(top)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache", type=Path, help="Optional directory for hash-checked XML reuse"
    )
    parser.add_argument(
        "--reuse-saved",
        action="store_true",
        help="Use retained XML when its SHA-256 matches the manifest before requesting the same bytes",
    )
    args = parser.parse_args()
    start = time.monotonic()
    batch = papers()
    XML.mkdir(parents=True, exist_ok=True)
    if args.cache:
        args.cache.mkdir(parents=True, exist_ok=True)
    totals, tested, errors, changed, candidates = Counter(), Counter(), {}, {}, []
    with ThreadPoolExecutor(max_workers=20) as pool:
        jobs = {pool.submit(scan, p, args.cache, args.reuse_saved): p for p in batch}
        for i, job in enumerate(as_completed(jobs), 1):
            p = jobs[job]
            try:
                counts, digest = job.result()
            except (
                ValueError,
                OSError,
                ET.XMLSyntaxError,
                requests.RequestException,
            ) as e:
                errors[p["pmcid"]] = repr(e)
                continue
            totals.update(counts)
            tested.update(k for k in ("A_rows", "B_rows") if counts[k])
            if digest != p["manifest_sha256"]:
                changed[p["pmcid"]] = digest
            if p.get("hits"):
                candidates.append(p)
            if i % 500 == 0 or (i >= 2250 and i % 20 == 0) or i == len(batch):
                print(
                    f"{i}/{len(batch)}  {time.monotonic() - start:.1f}s  {dict(totals)}",
                    flush=True,
                )
    elapsed = time.monotonic() - start
    # Limit concurrent metadata requests to the public APIs.
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(verify, candidates))
    candidates.sort(key=rank)
    write_json(OUT / "pass2_level3_candidates.json", candidates)
    summary = {
        "eligible": len(batch),
        "scanned": len(batch) - len(errors),
        "errors": errors,
        "xml_threads": 20,
        "timeout_seconds": 30,
        "changed_sha256": changed,
        "sources": Counter("S3" if ".s3." in p["url"] else "Europe PMC" for p in batch),
        "source_fallbacks": [p["pmcid"] for p in batch if p.get("source_fallback")],
        "cached": sum(1 for p in batch if p.get("cached")),
        "coverage": totals,
        "papers_tested": tested,
        "level3_rows": Counter(h["check"] for p in candidates for h in p["hits"]),
        "level3_papers": len(candidates),
        "verified": sum(p["verified"] for p in candidates),
        "scan_seconds": elapsed,
        "total_seconds": time.monotonic() - start,
        "completed_utc": datetime.now(UTC).isoformat(),
    }
    write_json(OUT / "pass2_summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False))
    report(candidates)
    if errors:
        raise SystemExit("Incomplete coverage, see pass2_summary.json")


if __name__ == "__main__":
    main()
