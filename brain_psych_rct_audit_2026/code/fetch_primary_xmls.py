#!/usr/bin/env python3
"""Fetch the 6 primary open-access PMC full-text XMLs from Europe PMC for local verification."""
from pathlib import Path
import requests

PMCIDS = ["PMC11069131", "PMC12255002", "PMC13311215", "PMC12459471", "PMC13440496", "PMC12535106"]
OUT_DIR = Path(__file__).resolve().parent.parent / "raw_sources" / "pmc_xml"
OUT_DIR.mkdir(parents=True, exist_ok=True)

for pmcid in PMCIDS:
    dest = OUT_DIR / f"{pmcid}.xml"
    if dest.exists():
        continue
    r = requests.get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", timeout=30)
    r.raise_for_status()
    dest.write_text(r.text, encoding="utf-8")
    print(f"Downloaded {pmcid} -> {dest}")
