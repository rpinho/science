#!/usr/bin/env python3
"""Batch-fetch 2024-2026 PMC Open Access JATS XML via NCBI E-utilities efetch."""
from __future__ import annotations

import gzip
import hashlib
import json
import time
from pathlib import Path
from lxml import etree
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw_sources"
XML_DIR = RAW_DIR / "xml"
XML_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST_PATH = RAW_DIR / "manifest.jsonl"
META_PATH = RAW_DIR / "metadata_index.json"

EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
BATCH_SIZE = 40


def extract_pmcid(art_el) -> str | None:
    for aid in art_el.findall(".//article-meta/article-id"):
        atype = (aid.get("pub-id-type") or "").lower()
        if atype in ("pmc", "pmcid") and aid.text:
            val = aid.text.strip()
            return val if val.startswith("PMC") else f"PMC{val}"
    return None


def main():
    t0 = time.time()
    records = json.loads(META_PATH.read_text())
    by_pmcid = {r["pmcid"]: r for r in records}

    # Check already cached
    to_fetch = []
    manifest_map = {}
    for rec in records:
        pmcid = rec["pmcid"]
        p = XML_DIR / f"{pmcid}.xml.gz"
        if p.exists() and p.stat().st_size > 400:
            data = gzip.decompress(p.read_bytes())
            manifest_map[pmcid] = {
                **rec,
                "xml_bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "xml_path": str(p),
                "status": "cached",
            }
        else:
            to_fetch.append(pmcid)

    print(f"[efetch] total={len(records)} cached={len(manifest_map)} to_fetch={len(to_fetch)}", flush=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "BrainAudit2026/1.0 (open-science-audit)"})
    parser = etree.XMLParser(recover=True, huge_tree=True)

    for start in range(0, len(to_fetch), BATCH_SIZE):
        batch = to_fetch[start : start + BATCH_SIZE]
        num_ids = [b.replace("PMC", "") for b in batch]
        for attempt in range(3):
            try:
                r = session.post(
                    EFETCH_URL,
                    data={"db": "pmc", "id": ",".join(num_ids), "retmode": "xml"},
                    timeout=30,
                )
                if r.status_code == 200 and b"<article" in r.content[:4000]:
                    root = etree.fromstring(r.content, parser=parser)
                    arts = root.findall(".//article")
                    for art in arts:
                        # Skip if article body is missing (non-OA publisher restriction)
                        if art.find(".//body") is None:
                            continue
                        pmcid = extract_pmcid(art)
                        if not pmcid or pmcid not in by_pmcid:
                            continue
                        data = etree.tostring(art, encoding="utf-8", xml_declaration=True)
                        p = XML_DIR / f"{pmcid}.xml.gz"
                        p.write_bytes(gzip.compress(data, compresslevel=4))
                        manifest_map[pmcid] = {
                            **by_pmcid[pmcid],
                            "xml_bytes": len(data),
                            "sha256": hashlib.sha256(data).hexdigest(),
                            "xml_path": str(p),
                            "status": "downloaded",
                        }
                    break
                elif r.status_code == 429:
                    time.sleep(2.0 * (attempt + 1))
                else:
                    time.sleep(1.0 * (attempt + 1))
            except Exception as e:
                print(f"  batch {start} attempt {attempt+1} err: {e}", flush=True)
                time.sleep(1.5 * (attempt + 1))

        if (start // BATCH_SIZE + 1) % 10 == 0 or start + BATCH_SIZE >= len(to_fetch):
            print(
                f"  fetched_batches={(start // BATCH_SIZE + 1)}/{(len(to_fetch) + BATCH_SIZE - 1) // BATCH_SIZE} "
                f"saved_with_body={len(manifest_map)} elapsed={time.time()-t0:.1f}s",
                flush=True,
            )
        time.sleep(0.38)

    with MANIFEST_PATH.open("w") as f:
        for pmcid, row in sorted(manifest_map.items()):
            f.write(json.dumps(row) + "\n")

    print(f"[done] saved {len(manifest_map)} full-body XMLs in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
