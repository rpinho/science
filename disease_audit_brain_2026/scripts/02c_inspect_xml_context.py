#!/usr/bin/env python3
"""Dump exact raw JATS XML context (tables, footnotes, captions, methods/missingness) for top candidates."""
from __future__ import annotations

import gzip
import json
import re
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
XML_DIR = ROOT / "raw_sources" / "xml"

TARGETS = [
    # Statcheck
    "PMC13009181", "PMC13099419", "PMC13099634", "PMC13270657", "PMC13775485",
    # OR/CI
    "PMC13253362", "PMC13575337", "PMC13721568", "PMC13871038", "PMC13711961",
    # Table Sex Sum / Count
    "PMC12887744", "PMC12974551", "PMC13460193", "PMC13774404", "PMC13357690",
    # GRIM
    "PMC13097662", "PMC13191380", "PMC13195965", "PMC13419868", "PMC13445903",
    "PMC13656714", "PMC13812050", "PMC13818068", "PMC13187876", "PMC13252805",
]


def txt(el):
    if el is None:
        return ""
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def main():
    out_lines = []
    for pmcid in TARGETS:
        p = XML_DIR / f"{pmcid}.xml.gz"
        if not p.exists():
            continue
        root = etree.fromstring(gzip.decompress(p.read_bytes()), parser=etree.XMLParser(recover=True, huge_tree=True))
        title = txt(root.find(".//article-title"))
        journal = txt(root.find(".//journal-title"))
        doi = ""
        for aid in root.findall(".//article-meta/article-id"):
            if aid.get("pub-id-type") == "doi":
                doi = txt(aid)
        body_txt = txt(root.find(".//body"))
        has_trinetx = bool(re.search(r"trinetx", body_txt, re.I))
        has_mi = bool(re.search(r"multiple imputation|imputed|least[- ]square|mixed[- ]model|emmeans|lsmean", body_txt, re.I))
        out_lines.append(f"==================== {pmcid} | {doi} | {journal} ====================")
        out_lines.append(f"TITLE: {title}")
        out_lines.append(f"FLAGS: TriNetX={has_trinetx} | Imputation/LSMean_in_body={has_mi}")

        # Dump relevant tables (labels, captions, footnotes, and matching rows)
        for tw in root.findall(".//table-wrap"):
            lbl = txt(tw.find("label"))
            cap = txt(tw.find("caption"))
            foot = txt(tw.find("table-wrap-foot"))
            rows = tw.findall(".//tr")
            table_dump = []
            for r in rows[:40]:
                cells = [txt(c) for c in r if isinstance(c.tag, str) and etree.QName(c).localname in ("td", "th")]
                if cells:
                    table_dump.append(" | ".join(cells))
            # Only print tables that mention Sex/Male/Female or MMSE/BDI/PHQ/GAD/UPDRS/HAMD/Baseline or N=
            joined = "\n".join(table_dump)
            if re.search(r"MMSE|BDI|PHQ|GAD|UPDRS|HAMD|Male|Female|Standard practice|EUC|Trial group|DORAs", joined, re.I):
                out_lines.append(f"--- {lbl}: {cap[:220]}")
                for line in table_dump[:25]:
                    if re.search(r"n\s*=|N\s*=|Male|Female|Sex|Gender|MMSE|BDI|PHQ|GAD|UPDRS|HAMD|Total|Group|Mean|Baseline|Follow", line, re.I):
                        out_lines.append("  ROW: " + line[:220])
                if foot:
                    out_lines.append("  FOOT: " + foot[:350])

        # Also dump paragraphs mentioning key stats for statcheck/OR-CI targets
        if pmcid in ("PMC13009181", "PMC13099419", "PMC13099634", "PMC13270657", "PMC13775485", "PMC13253362", "PMC13575337", "PMC13721568", "PMC13871038", "PMC13711961"):
            for para in root.findall(".//body//p"):
                pt = txt(para)
                if re.search(r"2\.162|2\.99|7\.527|12\.281|9\.693|0\.22|41\.89|0\.53|1\.52 to 1\.73|1\.003|1\.91|0\.5\.27", pt):
                    out_lines.append("  PARA: " + pt[:700])
        out_lines.append("")

    out_path = ROOT / "results" / "deep_xml_inspection.txt"
    out_path.write_text("\n".join(out_lines))
    print(f"Wrote {len(out_lines)} lines to {out_path}")


if __name__ == "__main__":
    main()
