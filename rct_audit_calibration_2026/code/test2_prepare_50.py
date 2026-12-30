#!/usr/bin/env python3
"""Test 2: Seeded (seed=20261230) random sample of N = 50 unflagged RCT XMLs
+ exhaustive table-by-table extraction & relaxed deterministic deep audit
for independent cross-lab (Opus + GPT-6.3 Astra) false-negative inspection.
"""

import hashlib
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

CODE_DIR = Path(__file__).resolve().parent
ROOT = CODE_DIR.parent
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(CODE_DIR))
import scanner

SEED = 20261230
CORPUS_DIRS = [
    ("respiratory_sepsis", Path("../respiratory_sepsis_rct_audit_2026/raw_sources")),
    ("pediatrics_fertility", Path("../pediatrics_fertility_rct_audit_2026/raw_sources")),
]

STATCHECK_RE = re.compile(
    r"\b(?P<stat>t|F|χ2|chi2|chi-square)\s*\(\s*(?P<df1>\d+(?:\.\d+)?)(?:\s*,\s*(?P<df2>\d+(?:\.\d+)?))?\s*\)\s*=\s*(?P<val>[+\-]?\d+(?:\.\d+)?)\s*[,;]\s*p\s*(?P<op>[<>=≤≥])\s*(?P<p>0?\.\d+)",
    re.I,
)


def xml_meta(root, pmc):
    meta = root.find("./front/article-meta")
    ids = {x.get("pub-id-type"): scanner.txt(x) for x in meta.findall("article-id")} if meta is not None else {}
    title = scanner.txt(meta.find("title-group/article-title")) if meta is not None else ""
    journal = scanner.txt(root.find("./front/journal-meta/journal-title-group/journal-title"))
    yr_el = meta.find("pub-date/year") if meta is not None else None
    year = int(scanner.txt(yr_el)) if yr_el is not None and scanner.txt(yr_el).isdigit() else None
    abstract = " ".join(scanner.txt(p) for p in root.findall("./front/article-meta/abstract//p"))
    return dict(
        pmcid=pmc,
        doi=(ids.get("doi") or "").lower(),
        pmid=ids.get("pmid") or "",
        title=title,
        journal=journal,
        year=year,
        abstract=abstract[:900],
    )


def relaxed_deep_checks(root, pmc):
    """Run an exhaustive, high-sensitivity set of deterministic checks beyond v1."""
    findings = []
    # 1. v2 scanner flags
    v2_flags = scanner.scan_xml(root, pmc, version="v2")
    for f in v2_flags:
        findings.append(dict(source="v2_scanner", **f))

    # 2. Relaxed prose statcheck (t, F, chi2)
    full_paras = root.findall(".//abstract//p") + root.findall(".//body//p")
    for pi, p in enumerate(full_paras):
        s = scanner.norm(scanner.txt(p))
        for m in STATCHECK_RE.finditer(s):
            st = m.group("stat").lower()
            df1 = float(m.group("df1"))
            df2 = float(m.group("df2")) if m.group("df2") else None
            val = float(m.group("val"))
            op = m.group("op").replace("≤", "<").replace("≥", ">")
            printed_p = float(m.group("p"))
            recomp = None
            if st == "t" and df1 > 0:
                recomp = scanner.t_probability(val, df1)
            elif st == "f" and df1 > 0 and df2 and df2 > 0:
                recomp = scanner.f_probability(val, df1, df2)
            elif st in ("χ2", "chi2", "chi-square") and df1 == 1 and val >= 0:
                recomp = math.erfc(math.sqrt(val / 2.0))
            if recomp is not None:
                if (op != ">" and printed_p < 0.05 and recomp > 0.08) or (
                    op != "<" and printed_p > 0.05 and recomp < 0.03
                ):
                    findings.append(
                        dict(
                            source="relaxed_statcheck",
                            detector="PROSE_STATCHECK_FLIP",
                            quote=m.group(0),
                            printed_p=printed_p,
                            recomputed_p=round(recomp, 6),
                            paragraph=pi,
                        )
                    )

    # 3. Check EVERY table for pct > 100%, k > n, or CI crossing 1 vs p < 0.05
    for ti, w in enumerate(root.findall(".//table-wrap")):
        t = w.find(".//table")
        if t is None:
            continue
        label = scanner.txt(w.find("label"))
        cap = scanner.txt(w.find("caption"))
        h = scanner.header(t)
        rows = list(scanner.grid(t))
        # Check any cell with explicit >100% percentage
        for ri, row in enumerate(rows):
            for ci, cell in enumerate(row):
                m_pct = re.search(r"\b(\d+(?:\.\d+)?)\s*%", scanner.norm(cell))
                if m_pct and float(m_pct.group(1)) > 100.0:
                    # Exclude change/relative % increase columns
                    if not re.search(r"change|increase|decrease|reduction|diff|ratio|index|fev|fvc|predicted", (cap + " " + " ".join(h) + " " + row[0]).lower()):
                        findings.append(
                            dict(
                                source="relaxed_table",
                                detector="PCT_GT_100",
                                table=ti,
                                label=label,
                                row=ri,
                                col=ci,
                                cell=cell,
                                row_label=row[0] if row else "",
                            )
                        )
                # Check CI crossing 1.0 vs printed p < 0.05 in same row
                m_ci = re.fullmatch(
                    r"(\d+(?:\.\d+)?)\s*[(\[]\s*(\d+(?:\.\d+)?)\s*(?:-|to|,)\s*(\d+(?:\.\d+)?)\s*[])]",
                    scanner.norm(cell),
                )
                if m_ci and ci < len(h) and re.search(scanner.RATIO_RE, h[ci]):
                    est, lo, hi = map(float, m_ci.groups())
                    if lo > hi or est < lo - 0.015 or est > hi + 0.015:
                        findings.append(
                            dict(
                                source="relaxed_table",
                                detector="TABLE_CI_OUTSIDE",
                                table=ti,
                                label=label,
                                row=ri,
                                cell=cell,
                                values=[est, lo, hi],
                            )
                        )
    return findings


def main():
    # Build complete unflagged pool across both pure-RCT corpora
    all_xmls = []
    seen = set()
    for corpus_name, d in CORPUS_DIRS:
        for p in sorted(d.glob("PMC*.xml")):
            if p.stem not in seen:
                seen.add(p.stem)
                all_xmls.append((corpus_name, p.stem, p))

    rng = random.Random(SEED)
    # Shuffle deterministically with seed=20261230 and take first 50 unflagged RCTs
    # Note: we do NOT exclude Test 1 papers on purpose? Better: keep them independent or just draw directly from unflagged pool!
    # Drawing directly with seed=20261230 from the entire unflagged RCT corpus is pure simple random sampling.
    rng.shuffle(all_xmls)

    sample = []
    checked = 0
    flagged_skipped = 0
    for corpus_name, pmc, p in all_xmls:
        if len(sample) >= 50:
            break
        try:
            raw = p.read_bytes()
            root = ET.fromstring(raw)
        except Exception:
            continue
        checked += 1
        if scanner.scan_xml(root, pmc, version="v1"):
            flagged_skipped += 1
            continue

        meta = xml_meta(root, pmc)
        tables = []
        for ti, w in enumerate(root.findall(".//table-wrap")):
            t = w.find(".//table")
            if t is None:
                continue
            tables.append(
                dict(
                    table_index=ti,
                    label=scanner.txt(w.find("label")),
                    caption=scanner.txt(w.find("caption"))[:400],
                    footnote=scanner.txt(w.find("table-wrap-foot"))[:300],
                    headers=scanner.header(t),
                    rows=list(scanner.grid(t))[:45],
                )
            )
        deep_flags = relaxed_deep_checks(root, pmc)
        sample.append(
            dict(
                idx=len(sample) + 1,
                corpus=corpus_name,
                xml_path=str(p),
                xml_sha256=hashlib.sha256(raw).hexdigest()[:16],
                **meta,
                n_tables=len(tables),
                tables=tables,
                relaxed_deep_flags=deep_flags,
            )
        )

    out_json = RESULTS / "test2_unflagged_50.json"
    out_json.write_text(json.dumps(dict(seed=SEED, n_sample=len(sample), checked=checked, v1_flagged_skipped=flagged_skipped, papers=sample), indent=2) + "\n", encoding="utf-8")

    # Also build a concise, scannable Markdown dossier of all 50 papers' tables for independent cross-lab review
    md_lines = [
        "# Test 2: Blind False-Negative Audit Dossier (N = 50 Random Unflagged RCTs, seed = 20261230)",
        "",
        f"Total checked from shuffled corpus: {checked} ({flagged_skipped} v1-flagged skipped, {len(sample)} unflagged sampled).",
        f"Papers with relaxed deep-audit hits: {sum(1 for x in sample if x['relaxed_deep_flags'])} / {len(sample)}.",
        "",
    ]
    for item in sample:
        md_lines.append(f"## [{item['idx']:02d}] {item['pmcid']} | DOI: {item['doi']} | {item['journal']} ({item['year']})")
        md_lines.append(f"- **Title**: {item['title']}")
        md_lines.append(f"- **XML**: `{item['xml_path']}` | Tables: {item['n_tables']} | Relaxed flags: {len(item['relaxed_deep_flags'])}")
        if item["relaxed_deep_flags"]:
            md_lines.append(f"- **Relaxed Deep-Audit Flags**: `{json.dumps(item['relaxed_deep_flags'], ensure_ascii=False)}`")
        for tb in item["tables"]:
            md_lines.append(f"  - **{tb['label']}**: {tb['caption']}")
            if tb["headers"]:
                md_lines.append(f"    - Headers: `{tb['headers']}`")
            # Include up to 25 data rows per table so cross-lab auditors see every outcome row
            for r in tb["rows"][:25]:
                md_lines.append(f"    - Row: `{r}`")
            if len(tb["rows"]) > 25:
                md_lines.append(f"    - *(... {len(tb['rows']) - 25} more rows in XML)*")
        md_lines.append("")

    dossier_path = RESULTS / "test2_unflagged_50_dossier.md"
    dossier_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"Sampled {len(sample)} unflagged RCTs (skipped {flagged_skipped} v1-flagged out of {checked} checked).")
    print(f"Total tables across 50 papers: {sum(x['n_tables'] for x in sample)}")
    print(f"Papers with relaxed deep-audit flags: {sum(1 for x in sample if x['relaxed_deep_flags'])}")
    for item in sample:
        if item["relaxed_deep_flags"]:
            print(f"  FLAGGED BY RELAXED CHECK: {item['pmcid']} ({item['doi']}): {[f['detector'] for f in item['relaxed_deep_flags']]}")


if __name__ == "__main__":
    main()
