#!/usr/bin/env python3
"""
Fetch a deterministic corpus of 2024-2026 Heart Disease & Stroke PMC Open Access
JATS XML articles:
  1. Discover OA PMCIDs via Europe PMC REST search (fast cursor pagination).
  2. Download full JATS XML in polite batches of 40 via NCBI E-utilities efetch POST.

All HTTP requests enforce timeout=30s.
Saves metadata to raw_sources/corpus_metadata.jsonl and JATS XMLs to raw_sources/xml/{PMCID}.xml.gz.
"""

import gzip
import json
import os
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Set, Tuple

import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
XML_DIR = RAW_DIR / "xml"
META_PATH = RAW_DIR / "corpus_metadata.jsonl"

SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
TIMEOUT = 30
TARGET_COUNT = 3200
BATCH_SIZE = 40

TOPIC_CLAUSE = (
    '(TITLE:"cardiovascular" OR TITLE:"heart failure" OR TITLE:"myocardial infarction" '
    'OR TITLE:"hypertension" OR TITLE:"atrial fibrillation" OR TITLE:"stroke" OR TITLE:"statin")'
)

TOP_JOURNALS = (
    '(JOURNAL:"Circulation" OR JOURNAL:"Eur Heart J" OR JOURNAL:"J Am Coll Cardiol" '
    'OR JOURNAL:"JAMA Cardiol" OR JOURNAL:"Stroke" OR JOURNAL:"Lancet" '
    'OR JOURNAL:"N Engl J Med" OR JOURNAL:"BMJ" OR JOURNAL:"JAMA" '
    'OR JOURNAL:"Nat Med" OR JOURNAL:"Cardiovasc Res" OR JOURNAL:"Heart" '
    'OR JOURNAL:"Hypertension" OR JOURNAL:"Eur J Heart Fail" OR JOURNAL:"J Am Heart Assoc" '
    'OR JOURNAL:"Circ Res" OR JOURNAL:"Circ Heart Fail" OR JOURNAL:"Int J Stroke" '
    'OR JOURNAL:"ESC Heart Fail" OR JOURNAL:"Neurology" OR JOURNAL:"Eur Stroke J" '
    'OR JOURNAL:"Front Cardiovasc Med" OR JOURNAL:"BMC Cardiovasc Disord" '
    'OR JOURNAL:"Cardiovasc Diabetol" OR JOURNAL:"J Clin Hypertens")'
)

QUERIES: List[Tuple[str, str, int]] = [
    (
        "clinical_trials",
        f'{TOPIC_CLAUSE} AND (PUB_TYPE:"Randomized Controlled Trial" OR PUB_TYPE:"Clinical Trial" OR TITLE:"randomized" OR TITLE:"trial") '
        'AND OPEN_ACCESS:Y AND HAS_FT:Y AND PUB_YEAR:[2024 TO 2026] NOT PUB_TYPE:"Review" NOT PUB_TYPE:"Preprint"',
        1200,
    ),
    (
        "top_journals",
        f'{TOPIC_CLAUSE} AND {TOP_JOURNALS} '
        'AND OPEN_ACCESS:Y AND HAS_FT:Y AND PUB_YEAR:[2024 TO 2026] NOT PUB_TYPE:"Review" NOT PUB_TYPE:"Preprint"',
        1200,
    ),
    (
        "broad_original",
        f'{TOPIC_CLAUSE} '
        'AND OPEN_ACCESS:Y AND HAS_FT:Y AND PUB_YEAR:[2024 TO 2026] AND PUB_TYPE:"Journal Article" NOT PUB_TYPE:"Review" NOT PUB_TYPE:"Preprint"',
        1200,
    ),
]


def search_epmc(query: str, max_records: int, stratum: str, seen: Set[str]) -> List[Dict]:
    records: List[Dict] = []
    cursor = "*"
    session = requests.Session()
    session.headers.update({"User-Agent": "CardioStrokeAudit2026/1.0 (open-science)"})

    while len(records) < max_records:
        params = {
            "query": query,
            "format": "json",
            "pageSize": 1000,
            "cursorMark": cursor,
            "resultType": "core",
        }
        resp = None
        for attempt in range(4):
            try:
                resp = session.get(SEARCH_URL, params=params, timeout=TIMEOUT)
                if resp.status_code == 200:
                    break
                time.sleep(1.5 * (attempt + 1))
            except requests.RequestException:
                time.sleep(1.5 * (attempt + 1))
        if resp is None or resp.status_code != 200:
            print(f"[WARN] search failed for {stratum} cursor={cursor}", file=sys.stderr)
            break

        data = resp.json()
        results = data.get("resultList", {}).get("result", [])
        if not results:
            break

        for r in results:
            pmcid = r.get("pmcid")
            if not pmcid or not pmcid.startswith("PMC"):
                continue
            if pmcid in seen:
                continue
            pub_year = str(r.get("pubYear", ""))
            if pub_year not in {"2024", "2025", "2026"}:
                continue
            pub_types = r.get("pubTypeList", {}).get("pubType", []) or []
            if isinstance(pub_types, str):
                pub_types = [pub_types]
            pt_lower = {p.lower() for p in pub_types}
            if pt_lower & {
                "published erratum",
                "retraction of publication",
                "retracted publication",
                "comment",
                "editorial",
                "letter",
            }:
                continue
            seen.add(pmcid)
            records.append(
                {
                    "pmcid": pmcid,
                    "pmid": r.get("pmid"),
                    "doi": r.get("doi"),
                    "title": r.get("title"),
                    "journal": (r.get("journalInfo") or {}).get("journal", {}).get("title")
                    or r.get("journalTitle"),
                    "pub_year": int(pub_year),
                    "pub_date": r.get("firstPublicationDate"),
                    "pub_types": pub_types,
                    "stratum": stratum,
                }
            )
            if len(records) >= max_records:
                break

        next_cursor = data.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor

    print(f"[SEARCH] stratum={stratum} collected={len(records)} total_seen={len(seen)}", flush=True)
    return records


def extract_pmcid_from_article(art: ET.Element) -> str:
    for aid in art.findall(".//article-meta/article-id"):
        ptype = (aid.attrib.get("pub-id-type") or "").lower()
        if ptype in {"pmc", "pmcid"} and aid.text:
            val = aid.text.strip().upper()
            return val if val.startswith("PMC") else f"PMC{val}"
    return ""


def fetch_batch(session: requests.Session, pmcids: List[str]) -> int:
    saved = 0
    ids_str = ",".join(pmcids)
    resp = None
    for attempt in range(4):
        try:
            resp = session.post(
                EFETCH_URL,
                data={"db": "pmc", "retmode": "xml", "id": ids_str},
                timeout=TIMEOUT,
            )
            if resp.status_code == 200 and resp.content:
                break
            time.sleep(1.5 * (attempt + 1))
        except requests.RequestException:
            time.sleep(1.5 * (attempt + 1))
    if resp is None or resp.status_code != 200 or not resp.content:
        return 0

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError:
        return 0

    for art in root.findall(".//article"):
        # Ensure it actually has a <body> (full text, not stub/embargoed)
        if art.find(".//body") is None:
            continue
        pmcid = extract_pmcid_from_article(art)
        if not pmcid:
            continue
        out_path = XML_DIR / f"{pmcid}.xml.gz"
        xml_bytes = ET.tostring(art, encoding="utf-8")
        tmp_path = XML_DIR / f".{pmcid}.xml.gz.tmp"
        with gzip.open(tmp_path, "wb", compresslevel=5) as gz:
            gz.write(xml_bytes)
        os.replace(tmp_path, out_path)
        saved += 1
    return saved


def main() -> None:
    XML_DIR.mkdir(parents=True, exist_ok=True)
    seen: Set[str] = set()
    all_records: List[Dict] = []

    for stratum, query, limit in QUERIES:
        if len(all_records) >= TARGET_COUNT:
            break
        need = min(limit, TARGET_COUNT - len(all_records) + 200)
        recs = search_epmc(query, need, stratum, seen)
        all_records.extend(recs)

    # Filter out already cached
    to_fetch = [r["pmcid"] for r in all_records if not (XML_DIR / f"{r['pmcid']}.xml.gz").exists()]
    print(
        f"[INFO] Total candidate PMCIDs: {len(all_records)} (need fetch: {len(to_fetch)}). Batch fetching via NCBI efetch...",
        flush=True,
    )

    session = requests.Session()
    session.headers.update({"User-Agent": "CardioStrokeAudit2026/1.0 (open-science)"})
    t0 = time.time()
    total_saved = 0
    total_batches = (len(to_fetch) + BATCH_SIZE - 1) // BATCH_SIZE

    for b_idx in range(0, len(to_fetch), BATCH_SIZE):
        batch = to_fetch[b_idx : b_idx + BATCH_SIZE]
        n_saved = fetch_batch(session, batch)
        total_saved += n_saved
        bn = (b_idx // BATCH_SIZE) + 1
        if bn % 10 == 0 or bn == total_batches:
            print(
                f"[BATCH] {bn}/{total_batches} saved_this_run={total_saved} elapsed={time.time()-t0:.1f}s",
                flush=True,
            )
        time.sleep(0.35)

    ok_records = [r for r in all_records if (XML_DIR / f"{r['pmcid']}.xml.gz").exists()]
    ok_records.sort(key=lambda r: (r["stratum"], r["pmcid"]))
    with open(META_PATH, "w", encoding="utf-8") as f:
        for r in ok_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"[DONE] Total available full-text JATS XMLs: {len(ok_records)} (saved to {META_PATH})", flush=True)


if __name__ == "__main__":
    main()
