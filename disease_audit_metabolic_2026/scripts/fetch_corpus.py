#!/usr/bin/env python3
"""
Deterministic EuropePMC search + NCBI E-utilities batch JATS XML fetcher
for the 2024-2026 Diabetes, Obesity & GLP-1 Publication Integrity Audit.
"""
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
XML_DIR = BASE_DIR / "raw_sources" / "xml"
RESULTS_DIR = BASE_DIR / "results"
XML_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

ALREADY_PATH = Path(__file__).resolve().parent.parent / "results" / "prior_dois_optional.txt"

SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

EXCLUDE_TITLE_RE = re.compile(
    r"\b(erratum|corrigendum|correction|retract|withdrawal|commentary|comment on|letter to|"
    r"editorial|reply to|response to|protocol|study protocol|design and rationale)\b",
    re.IGNORECASE,
)

QUERIES = [
    (
        "glp1_2024_2026",
        '(TITLE_ABS:"semaglutide" OR TITLE_ABS:"tirzepatide" OR TITLE_ABS:"GLP-1" '
        'OR TITLE_ABS:"glucagon-like peptide-1" OR TITLE_ABS:"ozempic" OR TITLE_ABS:"wegovy" '
        'OR TITLE_ABS:"mounjaro" OR TITLE_ABS:"liraglutide" OR TITLE_ABS:"retatrutide") '
        'AND OPEN_ACCESS:y AND PUB_YEAR:[2024 TO 2026] AND HAS_DOI:y',
        2000,
    ),
    (
        "t2d_obesity_rct_2024_2026",
        '(TITLE_ABS:"type 2 diabetes" OR TITLE_ABS:"obesity") '
        'AND (PUB_TYPE:"Randomized Controlled Trial" OR PUB_TYPE:"Clinical Trial" '
        'OR TITLE_ABS:"randomized controlled trial" OR TITLE_ABS:"randomized trial") '
        'AND OPEN_ACCESS:y AND PUB_YEAR:[2024 TO 2026] AND HAS_DOI:y',
        1600,
    ),
]


def load_already_audited():
    if not ALREADY_PATH.exists():
        return set()
    return {line.strip().lower() for line in ALREADY_PATH.read_text().splitlines() if line.strip()}


def fetch_search_results(cohort_name, query, target_n):
    records = []
    cursor = "*"
    session = requests.Session()
    session.headers.update({"User-Agent": "OpenScienceMetabolicAudit/1.0 (mailto:rpinho@users.noreply.github.com)"})
    while len(records) < target_n:
        params = {
            "query": query,
            "format": "json",
            "pageSize": 1000,
            "resultType": "lite",
            "cursorMark": cursor,
            "sort": "CITED desc",
        }
        for attempt in range(4):
            try:
                r = session.get(SEARCH_URL, params=params, timeout=30)
                if r.status_code == 200:
                    data = r.json()
                    break
                time.sleep(1.5 * (attempt + 1))
            except Exception as e:
                if attempt == 3:
                    print(f"[WARN] Search failed for {cohort_name}: {e}", file=sys.stderr)
                    return records
                time.sleep(1.5 * (attempt + 1))
        else:
            break

        batch = data.get("resultList", {}).get("result", [])
        if not batch:
            break
        for rec in batch:
            pmcid = rec.get("pmcid")
            doi = rec.get("doi")
            title = rec.get("title") or ""
            if not pmcid or not doi:
                continue
            if EXCLUDE_TITLE_RE.search(title):
                continue
            records.append(
                {
                    "cohort": cohort_name,
                    "pmcid": pmcid.strip(),
                    "pmid": rec.get("pmid"),
                    "doi": doi.strip(),
                    "title": title.strip(),
                    "journal": rec.get("journalTitle") or "",
                    "pub_year": int(rec.get("pubYear") or 0),
                    "cited_by_count": int(rec.get("citedByCount") or 0),
                    "pub_type": rec.get("pubType") or "",
                }
            )
            if len(records) >= target_n:
                break
        next_cursor = data.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
    return records


def extract_pmcid_from_article(art_elem):
    for aid in art_elem.findall(".//article-meta/article-id"):
        id_type = aid.attrib.get("pub-id-type", "")
        if id_type in ("pmc", "pmcid"):
            val = (aid.text or "").strip()
            if val:
                return val if val.upper().startswith("PMC") else f"PMC{val}"
    return None


def fetch_batch_efetch(session, pmcids):
    ids_str = ",".join(pmcids)
    for attempt in range(4):
        try:
            r = session.post(
                EFETCH_URL,
                data={"db": "pmc", "id": ids_str, "retmode": "xml"},
                timeout=30,
            )
            if r.status_code == 200 and len(r.content) > 200:
                return r.content
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2.0 * (attempt + 1))
                continue
            return None
        except Exception as e:
            if attempt == 3:
                print(f"[WARN] efetch batch failed ({len(pmcids)}): {e}", file=sys.stderr)
            time.sleep(2.0 * (attempt + 1))
    return None


def main():
    already = load_already_audited()
    seen_pmcid = set()
    seen_doi = set()
    manifest = []

    for cohort_name, query, target_n in QUERIES:
        t0 = time.time()
        recs = fetch_search_results(cohort_name, query, target_n)
        added = 0
        for rec in recs:
            p = rec["pmcid"]
            d = rec["doi"].lower()
            if p in seen_pmcid or d in seen_doi:
                continue
            seen_pmcid.add(p)
            seen_doi.add(d)
            rec["already_in_prior_list"] = d in already
            manifest.append(rec)
            added += 1
        print(f"[SEARCH] {cohort_name}: fetched {len(recs)}, added {added} unique ({time.time()-t0:.1f}s)", flush=True)

    print(f"[CORPUS] Total unique target articles: {len(manifest)}", flush=True)

    # Determine which PMCIDs still need downloading
    to_fetch = []
    ok_pmcids = set()
    for rec in manifest:
        p = rec["pmcid"]
        out_path = XML_DIR / f"{p}.xml"
        if out_path.exists() and out_path.stat().st_size > 1000:
            ok_pmcids.add(p)
        else:
            to_fetch.append(p)

    print(f"[DL] Cached: {len(ok_pmcids)}, To fetch: {len(to_fetch)}", flush=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "OpenScienceMetabolicAudit/1.0 (mailto:rpinho@users.noreply.github.com)"})

    t0 = time.time()
    batch_size = 35
    saved_now = 0
    no_body = 0
    batch_errors = 0

    for idx in range(0, len(to_fetch), batch_size):
        chunk = to_fetch[idx : idx + batch_size]
        xml_bytes = fetch_batch_efetch(session, chunk)
        if not xml_bytes:
            batch_errors += 1
            continue
        try:
            root = ET.fromstring(xml_bytes)
        except ET.ParseError as e:
            batch_errors += 1
            print(f"[WARN] XML parse error at batch {idx}: {e}", file=sys.stderr)
            continue

        for art in root.findall("./article"):
            pmcid = extract_pmcid_from_article(art)
            if not pmcid:
                continue
            # Ensure it actually has full text <body> (not just metadata stub)
            if art.find(".//body") is None:
                no_body += 1
                continue
            out_path = XML_DIR / f"{pmcid}.xml"
            out_path.write_bytes(ET.tostring(art, encoding="utf-8", xml_declaration=True))
            ok_pmcids.add(pmcid)
            saved_now += 1

        time.sleep(0.38)
        done_n = min(idx + batch_size, len(to_fetch))
        if done_n % 350 == 0 or done_n == len(to_fetch):
            print(
                f"[DL] {done_n}/{len(to_fetch)} requested | saved_fulltext={saved_now} no_body={no_body} "
                f"batch_err={batch_errors} ({time.time()-t0:.1f}s)",
                flush=True,
            )

    manifest_path = RESULTS_DIR / "corpus_manifest.jsonl"
    with manifest_path.open("w") as f:
        for rec in manifest:
            rec["xml_downloaded"] = rec["pmcid"] in ok_pmcids
            f.write(json.dumps(rec) + "\n")

    summary = {
        "total_targeted": len(manifest),
        "xml_fulltext_downloaded": len(ok_pmcids),
        "saved_this_run": saved_now,
        "skipped_no_body": no_body,
        "batch_errors": batch_errors,
        "elapsed_sec": round(time.time() - t0, 1),
    }
    (RESULTS_DIR / "fetch_summary.json").write_text(json.dumps(summary, indent=2))
    print("[DONE]", json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
