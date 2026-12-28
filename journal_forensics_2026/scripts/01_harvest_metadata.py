import os
#!/usr/bin/env python3
"""
Harvest stratified 2024-2026 Open-Access Research Articles from Europe PMC
across 5 top journals: Cell, PNAS, eLife, PLOS Biology, Science Advances.
Stratified across 2024, 2025, and 2026 (~10,500 papers total) so 2024-2025 papers
have 1-2 full years of post-publication PubPeer exposure.
Strictly excludes any DOI in ALREADY_AUDITED_OR_POSTED_DOIS.txt.
"""
import concurrent.futures
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
EXCL_PATH = Path(os.environ.get("EXCLUDED_DOIS_FILE", ""))

# (journal_name, journal_query, per_year_limit_dict)
TARGETS = [
    ("Cell", 'JOURNAL:"Cell"', {2024: 200, 2025: 200, 2026: 200}),
    ("PLOS Biology", 'JOURNAL:"PLoS Biol"', {2024: 700, 2025: 700, 2026: 700}),
    ("eLife", 'JOURNAL:"Elife"', {2024: 1000, 2025: 1000, 2026: 1000}),
    ("PNAS", 'JOURNAL:"Proc Natl Acad Sci U S A"', {2024: 1000, 2025: 1000, 2026: 1000}),
    ("Science Advances", 'JOURNAL:"Sci Adv"', {2024: 1000, 2025: 1000, 2026: 1000}),
]

def load_excluded_dois():
    excl = set()
    if EXCL_PATH.exists():
        for line in EXCL_PATH.read_text(errors="ignore").splitlines():
            s = line.strip().lower()
            if s:
                excl.add(s)
    return excl

def fetch_journal_year(args):
    name, jq, year, limit, excluded = args
    q = (
        f'OPEN_ACCESS:y AND PUB_YEAR:{year} AND {jq} '
        f'AND (PUB_TYPE:"Journal Article" OR PUB_TYPE:"Research Article") '
        f'AND NOT PUB_TYPE:"Review" AND NOT PUB_TYPE:"Published Erratum" '
        f'AND NOT PUB_TYPE:"Retraction of Publication" AND NOT PUB_TYPE:"Editorial"'
    )
    records = []
    seen_pmc = set()
    cursor = "*"
    while len(records) < limit:
        params = {
            "query": q,
            "format": "json",
            "pageSize": 1000,
            "resultType": "lite",
            "cursorMark": cursor,
        }
        url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(params)
        data = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "JournalForensicsAudit/1.0"})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = json.load(resp)
                break
            except Exception:
                time.sleep(2 * (attempt + 1))
        if not data:
            break
        results = data.get("resultList", {}).get("result", [])
        if not results:
            break
        for r in results:
            pmcid = r.get("pmcid")
            doi = (r.get("doi") or "").strip().lower()
            if not pmcid or pmcid in seen_pmc:
                continue
            if doi and doi in excluded:
                continue
            title = (r.get("title") or "").strip()
            tlow = title.lower()
            if any(tlow.startswith(p) for p in ("correction", "erratum", "retraction", "editorial", "comment on", "reply to", "author correction")):
                continue
            seen_pmc.add(pmcid)
            records.append({
                "pmcid": pmcid,
                "pmid": r.get("pmid"),
                "doi": doi,
                "journal": name,
                "pub_year": int(r.get("pubYear") or year),
                "pub_date": r.get("firstPublicationDate"),
                "title": title,
                "cited_by": int(r.get("citedByCount") or 0),
                "is_oa": r.get("isOpenAccess"),
            })
            if len(records) >= limit:
                break
        next_cursor = data.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
    print(f"  {name:18s} {year}: {len(records)} articles", flush=True)
    return records

def main():
    excluded = load_excluded_dois()
    print(f"Loaded {len(excluded)} excluded DOIs", flush=True)
    jobs = []
    for name, jq, ymap in TARGETS:
        for yr, lim in ymap.items():
            jobs.append((name, jq, yr, lim, excluded))

    all_recs = []
    seen_global = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for recs in ex.map(fetch_journal_year, jobs):
            for r in recs:
                if r["pmcid"] not in seen_global:
                    seen_global.add(r["pmcid"])
                    all_recs.append(r)

    out = BASE / "results" / "corpus_metadata.json"
    out.write_text(json.dumps(all_recs, indent=2))
    print(f"TOTAL HARVESTED: {len(all_recs)} -> {out}", flush=True)

if __name__ == "__main__":
    main()
