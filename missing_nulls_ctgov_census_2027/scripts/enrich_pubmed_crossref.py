#!/usr/bin/env python3
"""Enrich the 5,019-trial CT.gov census with:
1. Independent NCBI PubMed E-utilities search (NCT[si] OR NCT[tiab]) for all trials lacking
   CT.gov RESULT/DERIVED PMIDs, extracting exact NCT->PMID matches and pub dates via efetch XML.
2. Europe PMC full-text/metadata NCT search for trials still silent after CT.gov + PubMed.
3. Batched PubMed esummary for all linked PMIDs to obtain publication dates for survival curves.
"""
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path("/tmp/rpinho-science-missing-nulls/missing_nulls_ctgov_census_2027/data")
INPUT_JSONL = DATA_DIR / "ctgov_census_2018_2023.jsonl"
OUTPUT_JSONL = DATA_DIR / "ctgov_census_enriched.jsonl"
MANIFEST_JSON = DATA_DIR / "enrichment_manifest.json"

NCT_RE = re.compile(r"NCT\d{8}", re.IGNORECASE)
PROTOCOL_RE = re.compile(
    r"\b(study protocol|trial protocol|protocol for|rationale and design|design and rationale|"
    r"design and methods|study design|statistical analysis plan)\b",
    re.IGNORECASE,
)

HEADERS = {
    "User-Agent": "rpinho-science-ctgov-census/1.0 (open-science-audit)",
    "Accept": "application/json",
}


def http_post(url, form_dict, timeout=30, retries=3):
    data = urllib.parse.urlencode(form_dict).encode("utf-8")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=HEADERS, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


def http_get(url, timeout=30, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


def parse_pubmed_date(article_el):
    # Try ArticleDate (electronic pub date) first, then PubDate
    for path in [".//ArticleDate", ".//Journal/JournalIssue/PubDate"]:
        el = article_el.find(path)
        if el is not None:
            y = el.findtext("Year")
            m = el.findtext("Month") or "01"
            d = el.findtext("Day") or "01"
            if y and y.isdigit():
                m_map = {
                    "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
                    "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
                    "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12",
                }
                m_num = m_map.get(m[:3].title(), m.zfill(2) if m.isdigit() else "01")
                d_num = d.zfill(2) if d.isdigit() else "01"
                return f"{y}-{m_num}-{d_num}"
    medline = article_el.findtext(".//Journal/JournalIssue/PubDate/MedlineDate")
    if medline:
        m_yr = re.search(r"(19|20)\d{2}", medline)
        if m_yr:
            return f"{m_yr.group(0)}-07-01"
    return ""


def parse_esummary_date(date_str):
    if not date_str:
        return ""
    m_map = {
        "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
        "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
        "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12",
    }
    parts = date_str.strip().split()
    if not parts or not parts[0].isdigit() or len(parts[0]) != 4:
        m_yr = re.search(r"(19|20)\d{2}", date_str)
        return f"{m_yr.group(0)}-07-01" if m_yr else ""
    y = parts[0]
    m = "07"
    d = "01"
    if len(parts) >= 2:
        m_tok = parts[1][:3].title()
        if m_tok in m_map:
            m = m_map[m_tok]
    if len(parts) >= 3 and parts[2].isdigit():
        d = parts[2].zfill(2)
    return f"{y}-{m}-{d}"


def search_pubmed_batch(nct_list):
    """Search PubMed for a batch of NCT IDs using [si] OR [tiab], then efetch XML to map exact NCTs."""
    query = " OR ".join(f"{nct}[si] OR {nct}[tiab]" for nct in nct_list)
    esearch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    raw = http_post(
        esearch_url,
        {"db": "pubmed", "term": query, "retmax": "500", "retmode": "json"},
        timeout=30,
    )
    data = json.loads(raw.decode("utf-8"))
    pmids = data.get("esearchresult", {}).get("idlist", [])
    if not pmids:
        return {}

    time.sleep(0.35)
    efetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    xml_raw = http_post(
        efetch_url,
        {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"},
        timeout=30,
    )
    root = ET.fromstring(xml_raw)
    target_set = set(nct_list)
    matches = {nct: [] for nct in nct_list}

    for art in root.findall(".//PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID") or ""
        title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
        abstract = " ".join(
            "".join(ab.itertext()) for ab in art.findall(".//Abstract/AbstractText")
        )
        accessions = [acc.text.strip().upper() for acc in art.findall(".//DataBankList//AccessionNumber") if acc.text]
        found_ncts = set(a for a in accessions if a in target_set)
        for m in NCT_RE.findall(title + " " + abstract):
            mu = m.upper()
            if mu in target_set:
                found_ncts.add(mu)

        pub_date = parse_pubmed_date(art)
        is_protocol = bool(PROTOCOL_RE.search(title))
        for nct in found_ncts:
            matches[nct].append({
                "pmid": pmid,
                "pub_date": pub_date,
                "is_protocol": is_protocol,
                "title": title[:200],
            })
    return {k: v for k, v in matches.items() if v}


def search_epmc_batch(nct_list):
    """Search Europe PMC (full-text + metadata) for a batch of NCT IDs."""
    query = " OR ".join(f'"{nct}"' for nct in nct_list)
    url = (
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search?"
        + urllib.parse.urlencode({
            "query": query,
            "resultType": "core",
            "pageSize": "250",
            "format": "json",
        })
    )
    raw = http_get(url, timeout=30)
    data = json.loads(raw.decode("utf-8"))
    results = data.get("resultList", {}).get("result", [])
    target_set = set(nct_list)
    matches = {nct: [] for nct in nct_list}

    for r in results:
        title = r.get("title") or ""
        abstract = r.get("abstractText") or ""
        pmid = str(r.get("pmid") or "")
        doi = str(r.get("doi") or "")
        pub_date = r.get("firstPublicationDate") or (f"{r.get('pubYear')}-07-01" if r.get("pubYear") else "")
        pub_type = str(r.get("pubTypeList", {}).get("pubType", ""))
        # Exclude preprints? Keep track of source (PPR = preprint)
        source = r.get("source") or ""
        blob = f"{title} {abstract} {json.dumps(r.get('tmAccessionTypeList', {}))}"
        found = set(m.upper() for m in NCT_RE.findall(blob) if m.upper() in target_set)
        # Note: if Europe PMC matched in full text only, found may be empty for a batch query;
        # we only credit exact NCT matches in metadata/abstract here, and handle full-text in single-NCT checks.
        for nct in found:
            matches[nct].append({
                "pmid": pmid,
                "doi": doi,
                "source": source,
                "pub_date": pub_date,
                "is_protocol": bool(PROTOCOL_RE.search(title)),
                "title": title[:200],
            })
    return {k: v for k, v in matches.items() if v}


def fetch_esummary_dates(pmid_list):
    """Fetch publication dates and titles for PMIDs in batches of 200 via POST esummary."""
    esum_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    info = {}
    batch_size = 200
    for i in range(0, len(pmid_list), batch_size):
        batch = pmid_list[i:i + batch_size]
        raw = http_post(
            esum_url,
            {"db": "pubmed", "id": ",".join(batch), "retmode": "json"},
            timeout=30,
        )
        data = json.loads(raw.decode("utf-8"))
        res = data.get("result", {})
        for pid in batch:
            rec = res.get(pid, {})
            if isinstance(rec, dict) and rec.get("uid"):
                d_str = rec.get("epubdate") or rec.get("pubdate") or ""
                title = rec.get("title") or ""
                info[pid] = {
                    "pub_date": parse_esummary_date(d_str),
                    "is_protocol": bool(PROTOCOL_RE.search(title)),
                }
        if (i // batch_size) % 5 == 0:
            print(f"  esummary progress: {min(i + batch_size, len(pmid_list))}/{len(pmid_list)} PMIDs", flush=True)
        time.sleep(0.35)
    return info


def main():
    started_utc = datetime.now(timezone.utc).isoformat()
    recs = [json.loads(line) for line in INPUT_JSONL.open(encoding="utf-8")]
    print(f"Loaded {len(recs)} CT.gov records.", flush=True)

    # Step 1: Query PubMed for all trials lacking CT.gov RESULT or DERIVED PMIDs
    no_ctgov_pmid = [
        r["nct_id"] for r in recs
        if not r["ctgov_result_pmids"] and not r["ctgov_derived_pmids"]
    ]
    print(f"Step 1: Querying NCBI PubMed for {len(no_ctgov_pmid)} trials without CT.gov RESULT/DERIVED PMIDs...", flush=True)
    pubmed_extra = {}
    batch_size = 25
    for i in range(0, len(no_ctgov_pmid), batch_size):
        batch = no_ctgov_pmid[i:i + batch_size]
        m = search_pubmed_batch(batch)
        pubmed_extra.update(m)
        if (i // batch_size) % 10 == 0 or i + batch_size >= len(no_ctgov_pmid):
            print(
                f"  PubMed batch {i // batch_size + 1}/{(len(no_ctgov_pmid) + batch_size - 1) // batch_size}: "
                f"cumulative matched trials={len(pubmed_extra)}",
                flush=True,
            )
        time.sleep(0.35)

    # Step 2: Query Europe PMC for trials still lacking any linked publication AND lacking CT.gov results
    still_silent = [
        r["nct_id"] for r in recs
        if not r["has_results"]
        and not r["ctgov_result_pmids"]
        and not r["ctgov_derived_pmids"]
        and r["nct_id"] not in pubmed_extra
    ]
    print(f"Step 2: Querying Europe PMC for {len(still_silent)} still-silent trials...", flush=True)
    epmc_extra = {}
    epmc_batch = 20
    for i in range(0, len(still_silent), epmc_batch):
        batch = still_silent[i:i + epmc_batch]
        try:
            m = search_epmc_batch(batch)
            epmc_extra.update(m)
        except Exception as exc:
            print(f"  Europe PMC batch warning at {i}: {exc}", flush=True)
        if (i // epmc_batch) % 10 == 0 or i + epmc_batch >= len(still_silent):
            print(
                f"  Europe PMC batch {i // epmc_batch + 1}/{(len(still_silent) + epmc_batch - 1) // epmc_batch}: "
                f"cumulative matched trials={len(epmc_extra)}",
                flush=True,
            )
        time.sleep(0.25)

    # Step 3: Fetch esummary dates for all CT.gov RESULT/DERIVED PMIDs (for Kaplan-Meier survival curves)
    all_ctgov_pmids = sorted({
        pid
        for r in recs
        for pid in (r["ctgov_result_pmids"] + r["ctgov_derived_pmids"])
    })
    print(f"Step 3: Fetching PubMed esummary dates for {len(all_ctgov_pmids)} unique CT.gov-linked PMIDs...", flush=True)
    pmid_info = fetch_esummary_dates(all_ctgov_pmids)

    # Merge everything into enriched JSONL
    enriched = []
    for r in recs:
        nct = r["nct_id"]
        ctgov_pmids = sorted(set(r["ctgov_result_pmids"] + r["ctgov_derived_pmids"]))
        pm_matches = pubmed_extra.get(nct, [])
        ep_matches = [m for m in epmc_extra.get(nct, []) if m.get("source") != "PPR"]

        pub_dates_all = []
        pub_dates_non_protocol = []
        for pid in ctgov_pmids:
            inf = pmid_info.get(pid, {})
            d = inf.get("pub_date", "")
            if d:
                pub_dates_all.append(d)
                if not inf.get("is_protocol", False):
                    pub_dates_non_protocol.append(d)
        for m in pm_matches:
            d = m.get("pub_date", "")
            if d:
                pub_dates_all.append(d)
                if not m.get("is_protocol", False):
                    pub_dates_non_protocol.append(d)
        for m in ep_matches:
            d = m.get("pub_date", "")
            if d:
                pub_dates_all.append(d)
                if not m.get("is_protocol", False):
                    pub_dates_non_protocol.append(d)

        r_out = dict(r)
        r_out["pubmed_extra_matches"] = pm_matches
        r_out["epmc_extra_matches"] = ep_matches
        r_out["has_ctgov_linked_pub"] = bool(ctgov_pmids)
        r_out["has_pubmed_extra_pub"] = bool(pm_matches)
        r_out["has_epmc_extra_pub"] = bool(ep_matches)
        r_out["has_any_linked_pub"] = bool(ctgov_pmids or pm_matches or ep_matches)
        r_out["has_non_protocol_pub"] = bool(
            any(not pmid_info.get(pid, {}).get("is_protocol", False) for pid in ctgov_pmids)
            or any(not m.get("is_protocol", False) for m in pm_matches)
            or any(not m.get("is_protocol", False) for m in ep_matches)
        )
        r_out["earliest_pub_date"] = min(pub_dates_all) if pub_dates_all else ""
        r_out["earliest_non_protocol_pub_date"] = min(pub_dates_non_protocol) if pub_dates_non_protocol else ""
        r_out["is_silent_raw"] = (not r["has_results"]) and (not r_out["has_any_linked_pub"])
        enriched.append(r_out)

    with OUTPUT_JSONL.open("w", encoding="utf-8") as f:
        for r in enriched:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    n_total = len(enriched)
    n_res = sum(r["has_results"] for r in enriched)
    n_pub = sum(r["has_any_linked_pub"] for r in enriched)
    n_silent = sum(r["is_silent_raw"] for r in enriched)

    manifest = {
        "started_utc": started_utc,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "total_trials": n_total,
        "trials_queried_pubmed": len(no_ctgov_pmid),
        "pubmed_extra_matched_trials": len(pubmed_extra),
        "trials_queried_epmc": len(still_silent),
        "epmc_extra_matched_trials": len(epmc_extra),
        "unique_ctgov_pmids_esummary": len(all_ctgov_pmids),
        "has_results_count": n_res,
        "has_any_linked_pub_count": n_pub,
        "silent_raw_count": n_silent,
    }
    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2), flush=True)


if __name__ == "__main__":
    main()
