#!/usr/bin/env python3
"""Scan the remaining 2024-2026 top-journal oncology OA articles (beyond the first 2,000)
to achieve a complete census (~4,000+ articles), plus percentage-CI check."""

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List

import requests
from lxml import etree

import scan_v2

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_sources"
RESULTS_DIR = BASE_DIR / "results"

RE_PCT_CI = re.compile(
    r"(?P<est>\d+(?:\.\d+)?)\s*%\s*\(\s*95%\s*CI\s*[:,=]?\s*(?P<lo>\d+(?:\.\d+)?)\s*%?\s*(?:-|to|,)\s*(?P<hi>\d+(?:\.\d+)?)\s*%?\s*\)",
    re.IGNORECASE,
)


def check_pct_cis(text: str) -> List[Dict[str, Any]]:
    findings = []
    for m in RE_PCT_CI.finditer(text):
        est = float(m.group("est"))
        lo = float(m.group("lo"))
        hi = float(m.group("hi"))
        if est > 100 or lo > 100 or hi > 100:
            continue
        if lo > hi + 0.2:
            sub = "inverted_pct_ci"
        elif est < lo - 0.5 or est > hi + 0.5:
            sub = "pct_outside_ci"
        else:
            continue
        s, e = max(0, m.start() - 120), min(len(text), m.end() + 120)
        findings.append(
            {
                "check": "impossible_ci",
                "subtype": sub,
                "est": est,
                "lo": lo,
                "hi": hi,
                "matched": m.group(0),
                "source": "body_text",
                "context": text[s:e],
            }
        )
    return findings


def main():
    t0 = time.time()
    prev_manifest = json.loads((RESULTS_DIR / "scanned_manifest_v2.json").read_text())
    already_seen = {x["pmcid"] for x in prev_manifest}
    print(f"Already scanned: {len(already_seen)} PMCIDs", flush=True)

    all_articles = scan_v2.fetch_article_list(max_articles=4500)
    remaining = [a for a in all_articles if a["pmcid"] not in already_seen]
    print(f"Total corpus retrieved: {len(all_articles)} | Remaining to scan: {len(remaining)} ({time.time()-t0:.1f}s)", flush=True)

    # Monkey-patch scan_xml_element to also run check_pct_cis
    orig_scan = scan_v2.scan_xml_element

    def enhanced_scan(art, root):
        res = orig_scan(art, root)
        body = root.find(".//body")
        abstract = root.find(".//abstract")
        parts = []
        if abstract is not None:
            parts.append(scan_v2.elem_text(abstract))
        if body is not None:
            for p in body.xpath(".//p[not(ancestor::table-wrap)]"):
                parts.append(scan_v2.elem_text(p))
        extra = check_pct_cis("\n".join(parts))
        if extra:
            res["findings"].extend(extra)
            res["finding_count"] = len(res["findings"])
            (RAW_DIR / f"{art['pmcid']}.xml").write_bytes(etree.tostring(root, encoding="utf-8", xml_declaration=True))
        return res

    scan_v2.scan_xml_element = enhanced_scan

    batch_size = 20
    batches = [remaining[i : i + batch_size] for i in range(0, len(remaining), batch_size)]
    results = []
    ok_count = 0
    flagged = []
    for bidx, batch in enumerate(batches, 1):
        batch_res = scan_v2.fetch_batch_ncbi(batch)
        for res in batch_res:
            results.append(res)
            if res["status"] == "ok":
                ok_count += 1
            if res.get("findings"):
                flagged.append(res)
        if bidx % 15 == 0 or bidx == len(batches):
            print(
                f"Batch {bidx}/{len(batches)} ({min(bidx*batch_size, len(remaining))}/{len(remaining)}) | "
                f"XML OK: {ok_count} | Flagged: {len(flagged)} ({time.time()-t0:.1f}s)",
                flush=True,
            )
        time.sleep(0.35)

    summary = {
        "remaining_requested": len(remaining),
        "xml_parsed_ok": ok_count,
        "flagged_articles": len(flagged),
        "total_raw_flags": sum(len(x["findings"]) for x in flagged),
        "elapsed_sec": round(time.time() - t0, 1),
        "by_check": {},
    }
    for r in flagged:
        for f in r["findings"]:
            k = f"{f['check']}:{f['subtype']}"
            summary["by_check"][k] = summary["by_check"].get(k, 0) + 1

    (RESULTS_DIR / "scan_remaining_summary.json").write_text(json.dumps(summary, indent=2))
    (RESULTS_DIR / "raw_candidates_remaining.json").write_text(json.dumps(flagged, indent=2))
    manifest = [
        {
            "pmcid": r["pmcid"],
            "doi": r.get("doi"),
            "journal": r.get("journal"),
            "pubYear": r.get("pubYear"),
            "status": r["status"],
            "finding_count": r.get("finding_count", 0),
        }
        for r in results
    ]
    (RESULTS_DIR / "scanned_manifest_remaining.json").write_text(json.dumps(manifest, indent=2))
    print("REMAINING SCAN SUMMARY:", json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
