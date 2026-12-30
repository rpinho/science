#!/usr/bin/env python3
"""
ClinicalTrials.gov v2 Primary-Endpoint & Posted Results Auditor.
For every RCT in results/nct_links.jsonl (with <= 3 NCT IDs), queries
https://clinicaltrials.gov/api/v2/studies/{NCT} and checks posted PRIMARY
outcome statistical analyses against the published paper's abstract/conclusions.
"""

import concurrent.futures
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
RES_DIR = BASE_DIR / "results"
HTTP_TIMEOUT = 30

RE_PNUM = re.compile(r"([<>≤≥]?)\s*(0?\.\d+)")
RE_SIG_CLAIM = re.compile(
    r"(significantly\s+(?:improv|prolong|reduc|increas|higher|lower|longer|better|superior)|"
    r"met\s+its\s+primary\s+endpoint|statistically\s+significant|"
    r"p\s*[<≤=]\s*0\.0[0-4]\d*)",
    re.I,
)


def parse_ctgov_p(p_str):
    if not p_str:
        return None
    m = RE_PNUM.search(str(p_str).replace(" ", ""))
    if not m:
        return None
    try:
        v = float(m.group(2))
    except ValueError:
        return None
    return (m.group(1), v)


def fetch_nct(nct_id):
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    try:
        r = requests.get(url, timeout=HTTP_TIMEOUT, headers={"User-Agent": "OncologyRCTAudit/1.0"})
        if r.status_code != 200:
            return None
        return r.json()
    except Exception:
        return None


def fetch_abstract(pmcid):
    xml_path = RAW_DIR / f"{pmcid}.xml"
    if xml_path.exists():
        xml_text = xml_path.read_text(encoding="utf-8", errors="ignore")
    else:
        url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
        try:
            r = requests.get(url, timeout=HTTP_TIMEOUT, headers={"User-Agent": "OncologyRCTAudit/1.0"})
            if r.status_code != 200:
                return "", None
            xml_text = r.text
        except Exception:
            return "", None
    try:
        root = ET.fromstring(xml_text)
        abs_el = root.find(".//abstract")
        abs_txt = " ".join("".join(abs_el.itertext()).split()) if abs_el is not None else ""
        return abs_txt, xml_text
    except Exception:
        return "", None


def audit_pair(item):
    pmcid = item["pmcid"]
    ncts = item["ncts"]
    hits = []
    for nct in ncts:
        data = fetch_nct(nct)
        if not data or not data.get("hasResults"):
            continue
        ps = data.get("protocolSection", {})
        rs = data.get("resultsSection", {})
        om = rs.get("outcomeMeasuresModule", {})
        measures = om.get("outcomeMeasures", [])
        null_primaries = []
        sig_primaries = []
        for m in measures:
            if m.get("type") != "PRIMARY":
                continue
            title = m.get("title", "")
            for a in m.get("analyses", []):
                pv = parse_ctgov_p(a.get("pValue"))
                if not pv:
                    continue
                op, val = pv
                entry = {
                    "outcome_title": title[:200],
                    "p_raw": a.get("pValue"),
                    "p_val": val,
                    "param_type": a.get("paramType", ""),
                    "param_val": a.get("paramValue", ""),
                    "ci_lo": a.get("ciLowerLimit", ""),
                    "ci_hi": a.get("ciUpperLimit", ""),
                    "stat_method": a.get("statisticalMethod", ""),
                }
                if op in ("", ">", "≥") and val >= 0.10:
                    null_primaries.append(entry)
                elif op in ("", "<", "≤") and val < 0.05:
                    sig_primaries.append(entry)

        # Only flag if trial has NULL primary outcome(s) and NO significant primary outcome
        if null_primaries and not sig_primaries:
            abs_txt, xml_text = fetch_abstract(pmcid)
            if abs_txt and RE_SIG_CLAIM.search(abs_txt):
                # Save primary artifacts!
                (RAW_DIR / f"{nct}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
                if xml_text and not (RAW_DIR / f"{pmcid}.xml").exists():
                    (RAW_DIR / f"{pmcid}.xml").write_text(xml_text, encoding="utf-8")
                hits.append({
                    "detector": "CTGOV_PRIMARY_NULL_PAPER_SIG",
                    "pmcid": pmcid,
                    "doi": item["doi"],
                    "pmid": item["pmid"],
                    "title": item["title"],
                    "journal": item["journal"],
                    "year": item["year"],
                    "nct": nct,
                    "ctgov_brief_title": ps.get("identificationModule", {}).get("briefTitle", ""),
                    "null_primaries": null_primaries,
                    "abstract_excerpt": abs_txt[:700],
                })
    return hits


def main():
    t0 = time.time()
    nct_path = RES_DIR / "nct_links.jsonl"
    if not nct_path.exists():
        print("Missing nct_links.jsonl", file=sys.stderr)
        return
    items = []
    for line in nct_path.read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("is_rct") and 1 <= len(rec.get("ncts", [])) <= 3:
            items.append(rec)

    print(f"[ctgov] Auditing {len(items)} RCTs with 1-3 NCT links...", flush=True)
    out_path = RES_DIR / "ctgov_hits.jsonl"
    total_hits = 0
    with out_path.open("w") as f:
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
            for i, hits in enumerate(ex.map(audit_pair, items), 1):
                for h in hits:
                    total_hits += 1
                    f.write(json.dumps(h) + "\n")
                    f.flush()
                if i % 100 == 0 or i == len(items):
                    print(f"[ctgov] {i}/{len(items)} ({time.time()-t0:.1f}s) hits={total_hits}", flush=True)
    print(f"[ctgov] Done: {total_hits} CT.gov null-primary vs paper-sig candidates", flush=True)


if __name__ == "__main__":
    main()
