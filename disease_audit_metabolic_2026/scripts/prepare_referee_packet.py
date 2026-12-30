#!/usr/bin/env python3
"""
Assemble the curated, artifact-eliminated verification packet for independent
cross-lab blind refereeing (Claude Opus 5.6 + Codex GPT-6.3-Astra).
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan_audit import XML_DIR, RESULTS_DIR, clean_text, parse_table_grid

items = json.loads((RESULTS_DIR / "shortlist_candidates.json").read_text())

# Curated exclusion of artifacts / already-corrected / non-decision mismatches:
# - PMC12953261: already CORRECTED on Crossref
# - PMC11342549: Table 2 shows 1 missing value (n=32 vs 33), so GRIM is explainable by missingness
# - PMC12348841: F(1,57)=6.4, p=0.05 -> authors called it significant, recomputed p=0.0142 (not a significance reversal)
# - PMC11962008 (second hit F(1,38)=6.74, p=.050): authors called it significantly higher, recomputed p=0.0133 (not a reversal)
# - PMC11642503 duplicate hit (prose + prose_exp same sentence)

DROP_PMCIDS = {"PMC12953261", "PMC11342549", "PMC12348841"}

curated = []
seen_keys = set()

for h in items:
    pmcid = h["pmcid"]
    if pmcid in DROP_PMCIDS:
        continue
    if pmcid == "PMC11962008" and h["subtype"] == "reported_nonsig_actually_sig":
        continue
    # Deduplicate same paper + same matched snippet
    dedup_key = (pmcid, h["check"], (h.get("matched_text") or h.get("context", ""))[:55])
    if dedup_key in seen_keys:
        continue
    seen_keys.add(dedup_key)

    # Enrich with extra verbatim context from raw XML for PMC12220626 and PMC12673463
    extra = ""
    if pmcid == "PMC12220626":
        root = ET.parse(XML_DIR / f"{pmcid}.xml").getroot()
        for tw in root.findall(".//table-wrap"):
            cap = clean_text(tw.find("./caption")) if tw.find("./caption") is not None else ""
            if "sleep quality" in cap.lower():
                th, tb = parse_table_grid(tw.find(".//table"))
                psqi_rows = [r for r in tb if any("psqi" in c.lower() or "sleep" in c.lower() for c in r)]
                extra = f"Table 2 PSQI rows: {psqi_rows} | Body confirms: 'There were no drop-outs during the 12-week intervention period and all participants completed the study, resulting in a 100% retention rate (see Fig. 1).'"
    elif pmcid == "PMC12673463":
        extra = "Table 1 header n=(44,52,49,48,52,45,45,51) vs actual Male+Female sums=(48,49,45,51,49,48,48,48); Table 2 header n=(48,49,45,51,49,48,48,48) vs actual Male+Female sums=(44,52,49,48,52,45,45,51). Exact 8-for-8 swap of column header sample sizes between Table 1 and Table 2."

    h["extra_xml_evidence"] = extra
    curated.append(h)

# Group by unique DOI for clean numbering
packet = []
for idx, h in enumerate(curated, 1):
    entry = {
        "id": f"M{idx:02d}",
        "pmcid": h["pmcid"],
        "doi": h["doi"],
        "pub_year": h["pub_year"],
        "journal": h["journal"],
        "title": h["title"],
        "cited_by_count": h["cited_by_count"],
        "cohort": h["cohort"],
        "check": h["check"],
        "subtype": h["subtype"],
        "section": h["section"],
        "verbatim_context": h["context"],
        "extra_xml_evidence": h["extra_xml_evidence"],
        "crossref_retracted": h["crossref_retracted"],
        "crossref_corrected": h["crossref_corrected"],
        "pubpeer_flagged": h["pubpeer_flagged"],
    }
    for k in ("estimate", "ci_low", "ci_high", "reported_op", "reported_p", "recomputed_p_two_tailed", "recomputed_p_bounds", "N", "mean", "nearest_int_mean", "sum_k", "sum_p"):
        if k in h:
            entry[k] = h[k]
    packet.append(entry)

(RESULTS_DIR / "referee_packet.json").write_text(json.dumps(packet, indent=2))

# Render clean markdown packet for blind referees
lines = [
    "# Cross-Lab Blind Referee Verification Packet: 2024-2026 Diabetes, Obesity & GLP-1 Audit",
    "",
    f"- Total PMC OA JATS XML articles scanned: **3,463** (0 parse errors)",
    f"- Candidate errors submitted for independent verification: **{len(packet)}** across **{len({e['doi'] for e in packet})}** unique DOIs",
    "- All DOIs checked against Crossref (0 retracted, 0 corrected) and PubPeer (0 flagged).",
    "",
    "## Instructions for Independent Adversarial Referee",
    "For EACH item `M01`..`M{:02d}` below, independently verify:".format(len(packet)),
    "1. **Math/Logic Validity:** Is the reported statistic mathematically impossible or a true gross decision error (at alpha=0.05) given the verbatim text/table excerpt?",
    "2. **Artifact Check:** Could this be a benign parsing artifact, rounding tolerance, missing-data/imputation artifact, or non-error?",
    "3. **Primary vs Secondary:** Note whether the error occurs in the authors' own study/meta-analysis results (`PRIMARY`) or in a cited literature/review summary (`SECONDARY`).",
    "4. **Verdict per item:** `ACCEPT` (confirmed genuine published error) or `REJECT` (artifact, explainable, or ambiguous), with 1-line justification.",
    "5. **Overall Audit Verdict:** End with `OVERALL_VERDICT: ACCEPT` (if retained core findings are mathematically ironclad) or `OVERALL_VERDICT: REVISE`.",
    "",
    "---",
    "",
]

for e in packet:
    lines.append(f"### {e['id']} | {e['pmcid']} | DOI: `{e['doi']}` ({e['pub_year']}, *{e['journal']}*, {e['cited_by_count']} citations)")
    lines.append(f"- **Title:** {e['title']}")
    lines.append(f"- **Check:** `{e['check']}` / `{e['subtype']}`")
    lines.append(f"- **Section:** {e['section']}")
    lines.append(f"- **Verbatim XML Excerpt:** `{e['verbatim_context']}`")
    if e["extra_xml_evidence"]:
        lines.append(f"- **Additional XML Evidence:** {e['extra_xml_evidence']}")
    if "estimate" in e:
        lines.append(f"- **Parsed Values:** estimate=`{e['estimate']}`, 95% CI=`[{e['ci_low']}, {e['ci_high']}]`")
    if "recomputed_p_two_tailed" in e:
        lines.append(f"- **Parsed Values:** reported `p {e['reported_op']} {e['reported_p']}`, recomputed two-tailed `p = {e['recomputed_p_two_tailed']}` (rounding bounds `{e['recomputed_p_bounds']}`)")
    if "mean" in e:
        lines.append(f"- **Parsed Values:** N=`{e['N']}`, reported mean=`{e['mean']}`, nearest integer-sum mean=`{e['nearest_int_mean']}`")
    lines.append("")

(RESULTS_DIR / "referee_packet.md").write_text("\n".join(lines))
print(f"[PACKET READY] {len(packet)} items across {len({e['doi'] for e in packet})} unique DOIs written to results/referee_packet.md")
