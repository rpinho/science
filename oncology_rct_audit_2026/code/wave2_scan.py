#!/usr/bin/env python3
"""
Wave 2 Open-Access Oncology RCT Scanner (+1,500 additional unique papers -> ~5,500 total).
Targets additional Phase II/III & RCT oncology trials (2015-2026) not in Wave 1 manifest,
with expanded detectors:
  1. TABLE_2X2_FLIP (both n (%) and plain k/N cells in 2-arm tables)
  2. INLINE_2X2_FLIP (prose: 'X/N1 vs Y/N2, p = ...' or 'X% (k1/N1) vs Y% (k2/N2), p = ...')
  3. CI_OUTSIDE (strictly outside 95% CI, excluding glued digits)
"""

import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
RES_DIR = BASE_DIR / "results"
ALREADY_PATH = Path("ALREADY_AUDITED_OR_POSTED_DOIS.txt")

TARGET_NEW = 1500
BATCH_SIZE = 40
HTTP_TIMEOUT = 45

QUERY_W2 = (
    'TITLE:("breast cancer" OR "lung cancer" OR "NSCLC" OR "colorectal cancer" '
    'OR "rectal cancer" OR "colon cancer" OR "prostate cancer" OR "pancreatic cancer" '
    'OR "gastric cancer" OR "ovarian cancer" OR "hepatocellular carcinoma") '
    'AND (PUB_TYPE:"Randomized Controlled Trial" OR TITLE:("randomized" OR "randomised" '
    'OR "phase II" OR "phase III")) '
    'AND OPEN_ACCESS:Y AND HAS_FT:Y AND PUB_YEAR:[2015 TO 2026] '
    'NOT TITLE:("protocol" OR "design" OR "rationale" OR "correction" OR "erratum" '
    'OR "retracted" OR "corrigendum" OR "comment" OR "editorial" OR "letter")'
)

RE_EFFECT_CI = re.compile(
    r"\b(HR|OR|RR|aHR|aOR|aRR|hazard ratio|odds ratio|risk ratio|relative risk)\b"
    r"\s*[=:]\s*"
    r"([0-9]+\.[0-9]+)\s*"
    r"(?:,?\s*95%?\s*(?:CI|confidence interval)[:\s=]*)?"
    r"[\(\[]\s*(?:95%?\s*CI[:\s=]*)?([0-9]+\.[0-9]+)\s*(?:[-–—~]|to|,)\s*([0-9]+\.[0-9]+)\s*[\)\]]",
    re.I,
)
RE_INLINE_2X2 = re.compile(
    r"\b(\d{1,4})\s*/\s*(\d{2,4})\b[^.\n]{0,45}?\b(?:vs\.?|versus|compared\s+with)\b[^.\n]{0,45}?\b(\d{1,4})\s*/\s*(\d{2,4})\b"
    r"[^.\n]{0,60}?\bp\s*([=<>≤≥])\s*(0?\.\d+)\b",
    re.I,
)
RE_N_IN_HEADER = re.compile(r"(?:n\s*=\s*|N\s*=\s*|\(\s*n\s*=\s*)(\d{2,5})\b")
RE_COUNT_PCT = re.compile(r"^\s*(\d{1,5})\s*\(\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*\)\s*$")
RE_PVAL = re.compile(r"^\s*([<>≤≥]?)\s*(0?\.\d+)\s*\*?\s*$")


def elem_text(el):
    if el is None:
        return ""
    return " ".join("".join(el.itertext()).split())


def parse_p_val(txt):
    t = txt.strip().replace(" ", "")
    m = RE_PVAL.match(t)
    if not m:
        return None
    try:
        v = float(m.group(2))
    except ValueError:
        return None
    if v < 0 or v > 1.0:
        return None
    return (m.group(1), v)


def harvest_wave2():
    already = set()
    if ALREADY_PATH.exists():
        for line in ALREADY_PATH.read_text(errors="ignore").splitlines():
            if line.strip():
                already.add(line.strip().lower())
    seen_pmc = set()
    seen_doi = set()
    w1_path = RES_DIR / "corpus_manifest.jsonl"
    if w1_path.exists():
        for line in w1_path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                seen_pmc.add(r["pmcid"])
                if r.get("doi"):
                    seen_doi.add(r["doi"].lower())

    records = []
    cursor = "*"
    session = requests.Session()
    session.headers["User-Agent"] = "OncologyRCTAudit/1.0"
    while len(records) < TARGET_NEW:
        params = {
            "query": QUERY_W2,
            "format": "json",
            "pageSize": 1000,
            "cursorMark": cursor,
            "resultType": "lite",
        }
        r = session.get(
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            params=params,
            timeout=HTTP_TIMEOUT,
        )
        r.raise_for_status()
        data = r.json()
        res_list = data.get("resultList", {}).get("result", [])
        if not res_list:
            break
        for item in res_list:
            pmcid = (item.get("pmcid") or "").strip()
            if not pmcid.startswith("PMC") or pmcid in seen_pmc:
                continue
            doi = (item.get("doi") or "").strip().lower()
            if doi and (doi in already or doi in seen_doi):
                continue
            title = (item.get("title") or "").strip()
            if re.search(r"\b(retract|errat|corrigend|withdrawal|protocol)\b", title, re.I):
                continue
            seen_pmc.add(pmcid)
            if doi:
                seen_doi.add(doi)
            records.append({
                "pmcid": pmcid,
                "pmid": item.get("pmid", ""),
                "doi": item.get("doi", ""),
                "title": title,
                "journal": item.get("journalTitle", ""),
                "year": item.get("pubYear", ""),
            })
            if len(records) >= TARGET_NEW:
                break
        next_cursor = data.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
    (RES_DIR / "corpus_manifest_w2.jsonl").write_text("\n".join(json.dumps(r) for r in records) + "\n")
    print(f"[w2-harvest] Collected {len(records)} new unique oncology RCTs", flush=True)
    return records


def check_article(art_el, rec_map):
    pmcid = None
    for aid in art_el.findall(".//article-meta/article-id"):
        if aid.attrib.get("pub-id-type") in ("pmc", "pmcid"):
            val = (aid.text or "").strip()
            if val:
                pmcid = val if val.startswith("PMC") else f"PMC{val}"
                break
    if not pmcid or pmcid not in rec_map:
        return None
    rec = rec_map[pmcid]
    body_el = art_el.find(".//body")
    if body_el is None:
        return None
    abs_el = art_el.find(".//abstract")
    full_text = elem_text(abs_el) + "\n" + elem_text(body_el)
    hits = []

    # 1. CI_OUTSIDE (strict '=' or ':' after metric to avoid table gluing)
    for m in RE_EFFECT_CI.finditer(full_text):
        est, lo, hi = float(m.group(2)), float(m.group(3)), float(m.group(4))
        if lo <= 0 or hi <= 0 or est <= 0 or lo >= hi or est > 50 or hi > 200:
            continue
        if est < lo - 0.015 or est > hi + 0.015:
            hits.append({
                "detector": "CI_OUTSIDE",
                "metric": m.group(1),
                "est": est, "lo": lo, "hi": hi,
                "crosses_one": (est < 1.0 < lo) or (hi < 1.0 < est),
                "snippet": full_text[max(0, m.start()-120):min(len(full_text), m.end()+120)],
            })

    # 2. INLINE_2X2_FLIP
    for m in RE_INLINE_2X2.finditer(full_text):
        k1, n1, k2, n2 = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        op, rep_p = m.group(5), float(m.group(6))
        if not (0 <= k1 <= n1 and 0 <= k2 <= n2 and n1 >= 10 and n2 >= 10 and 0 <= rep_p <= 1.0):
            continue
        # Skip ratios that look like dates or doses (n1/n2 wildly different by > 5x)
        if max(n1, n2) > 5 * min(n1, n2):
            continue
        try:
            _, p_f = stats.fisher_exact([[k1, n1-k1], [k2, n2-k2]])
            _, p_c, _, _ = stats.chi2_contingency([[k1, n1-k1], [k2, n2-k2]], correction=False)
        except Exception:
            continue
        if op in ("=", "<", "≤") and rep_p < 0.05 and min(p_f, p_c) > 0.12:
            hits.append({
                "detector": "INLINE_2X2_FLIP",
                "flip_type": "CLAIMED_SIG_ACTUALLY_NULL",
                "k1": k1, "n1": n1, "k2": k2, "n2": n2,
                "reported_p": f"{op}{rep_p}",
                "p_fisher": round(float(p_f), 6),
                "p_chi2": round(float(p_c), 6),
                "snippet": full_text[max(0, m.start()-100):min(len(full_text), m.end()+100)],
            })

    # 3. TABLE_2X2_FLIP
    for tw in art_el.findall(".//table-wrap"):
        label = elem_text(tw.find("label"))
        caption = elem_text(tw.find("caption"))
        table_el = tw.find(".//table")
        if table_el is None:
            continue
        rows = []
        for tr in table_el.findall(".//tr"):
            cells = []
            for c in list(tr):
                if c.tag not in ("th", "td"):
                    continue
                txt = elem_text(c)
                try:
                    cs = int(c.attrib.get("colspan", "1"))
                except ValueError:
                    cs = 1
                cells.append(txt)
                for _ in range(max(0, cs - 1)):
                    cells.append("")
            if cells:
                rows.append(cells)
        if len(rows) < 3:
            continue
        arm_ns = {}
        p_col = None
        for r in rows[:3]:
            for ci, cell in enumerate(r):
                if ci not in arm_ns:
                    mn = RE_N_IN_HEADER.search(cell)
                    if mn and 10 <= int(mn.group(1)) <= 20000:
                        arm_ns[ci] = int(mn.group(1))
                if re.search(r"^\s*p[\s\-]*(?:value)?\s*$", cell, re.I):
                    p_col = ci
        arm_cols = [(ci, arm_ns[ci]) for ci in sorted(arm_ns) if not any(w in " ".join(r[ci] for r in rows[:3] if ci < len(r)).lower() for w in ("total", "overall", "all "))]
        if len(arm_cols) != 2 or p_col is None:
            continue
        (c1, n1), (c2, n2) = arm_cols
        for r in rows[1:]:
            if max(c1, c2, p_col) >= len(r):
                continue
            m1, m2, pv = RE_COUNT_PCT.match(r[c1]), RE_COUNT_PCT.match(r[c2]), parse_p_val(r[p_col])
            if not (m1 and m2 and pv):
                continue
            k1, pct1 = int(m1.group(1)), float(m1.group(2))
            k2, pct2 = int(m2.group(1)), float(m2.group(2))
            if k1 > n1 or k2 > n2:
                continue
            if abs(100.0 * k1 / n1 - pct1) > 1.5 or abs(100.0 * k2 / n2 - pct2) > 1.5:
                continue
            try:
                _, p_f = stats.fisher_exact([[k1, n1-k1], [k2, n2-k2]])
                _, p_c, _, _ = stats.chi2_contingency([[k1, n1-k1], [k2, n2-k2]], correction=False)
            except Exception:
                continue
            op, rep_p = pv
            if op in ("", "<", "≤") and rep_p < 0.05 and min(p_f, p_c) > 0.12:
                hits.append({
                    "detector": "TABLE_2X2_FLIP",
                    "flip_type": "CLAIMED_SIG_ACTUALLY_NULL",
                    "table_label": label,
                    "caption": caption[:200],
                    "row_label": r[0][:120],
                    "k1": k1, "n1": n1, "pct1": pct1,
                    "k2": k2, "n2": n2, "pct2": pct2,
                    "reported_p": f"{op}{rep_p}",
                    "p_fisher": round(float(p_f), 6),
                    "p_chi2": round(float(p_c), 6),
                })

    if hits:
        xml_str = ET.tostring(art_el, encoding="unicode")
        (RAW_DIR / f"{pmcid}.xml").write_text(xml_str, encoding="utf-8")

    return {
        "pmcid": pmcid,
        "doi": rec["doi"],
        "pmid": rec["pmid"],
        "title": rec["title"],
        "journal": rec["journal"],
        "year": rec["year"],
        "hits": hits,
    }


def main():
    t0 = time.time()
    records = harvest_wave2()
    rec_map = {r["pmcid"]: r for r in records}
    pmcids = [r["pmcid"] for r in records]
    session = requests.Session()
    session.headers["User-Agent"] = "OncologyRCTAudit/1.0"

    ok_count = 0
    hit_papers = 0
    out_path = RES_DIR / "scanner_hits_w2.jsonl"
    with out_path.open("w") as hf:
        for start in range(0, len(pmcids), BATCH_SIZE):
            chunk = pmcids[start:start+BATCH_SIZE]
            xml_bytes = None
            for attempt in range(3):
                try:
                    r = session.post(
                        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
                        data={"db": "pmc", "retmode": "xml", "id": ",".join(chunk)},
                        timeout=HTTP_TIMEOUT,
                    )
                    if r.status_code == 200 and r.content.strip().startswith(b"<"):
                        xml_bytes = r.content
                        break
                except Exception:
                    time.sleep(2)
            if not xml_bytes:
                continue
            try:
                root = ET.fromstring(xml_bytes)
            except Exception:
                continue
            for art in root.findall(".//article"):
                res = check_article(art, rec_map)
                if res is None:
                    continue
                ok_count += 1
                if res["hits"]:
                    hit_papers += 1
                    hf.write(json.dumps(res) + "\n")
            hf.flush()
            done = min(start + BATCH_SIZE, len(pmcids))
            if done % 300 == 0 or done == len(pmcids):
                print(f"[w2] {done}/{len(pmcids)} ({time.time()-t0:.1f}s) ok={ok_count} hit_papers={hit_papers}", flush=True)
            time.sleep(0.35)

    summary = {"w2_manifest": len(pmcids), "w2_ok": ok_count, "w2_hit_papers": hit_papers, "elapsed_sec": round(time.time()-t0, 1)}
    (RES_DIR / "scan_summary_w2.json").write_text(json.dumps(summary, indent=2))
    print("[w2-done]", json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
