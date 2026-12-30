#!/usr/bin/env python3
"""Compute exact descriptive archive census, Test 1 diagnostic metrics, and
Test 2 False Omission Proportions (FOP) directly from the finding-level
reconciliation ledger (results/test2_reconciliation_ledger.json).
Pure Python 3 stdlib; retains full precision through all intermediate steps.
"""

import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

CODE_DIR = Path(__file__).resolve().parent
ROOT = CODE_DIR.parent
RESULTS = ROOT / "results"
sys.path.insert(0, str(CODE_DIR))
import scanner


def beta_cdf(x, a, b):
    return scanner.betainc_reg(a, b, x)


def beta_ppf(q, a, b, tol=1e-12):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if beta_cdf(mid, a, b) < q:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi)


def clopper_pearson(k, n, alpha=0.05):
    if n <= 0:
        return (0.0, 1.0)
    lo = 0.0 if k == 0 else beta_ppf(alpha / 2.0, k, n - k + 1)
    hi = 1.0 if k == n else beta_ppf(1.0 - alpha / 2.0, k + 1, n - k)
    return (lo, hi)


def fmt_binom(k, n):
    p = k / n
    lo, hi = clopper_pearson(k, n)
    return dict(
        k=k,
        n=n,
        rate=round(p, 6),
        rate_pct=round(100 * p, 1),
        exact_95ci=[round(lo, 6), round(hi, 6)],
        exact_95ci_pct=[round(100 * lo, 1), round(100 * hi, 1)],
    )


def main():
    resp_dir = Path("../respiratory_sepsis_rct_audit_2026")
    peds_dir = Path("../pediatrics_fertility_rct_audit_2026")

    xml_map = {}
    for d in (resp_dir, peds_dir):
        for p in sorted((d / "raw_sources").glob("PMC*.xml")):
            if p.stem not in xml_map:
                xml_map[p.stem] = p

    v1_flagged = set()
    v1_unflagged = set()
    for pmc, path in xml_map.items():
        root = ET.fromstring(path.read_bytes())
        if scanner.scan_xml(root, pmc, version="v1"):
            v1_flagged.add(pmc)
        else:
            v1_unflagged.add(pmc)

    r_vf = json.loads((resp_dir / "results" / "verified_findings.json").read_text())["reports"]
    p_vf = json.loads((peds_dir / "results" / "verified_findings.json").read_text())["papers"]
    ver_l3 = set()
    ver_l2 = set()
    for x in r_vf:
        pmc = x["citation"]["pmcid"]
        if x.get("level") == 3:
            ver_l3.add(pmc)
        elif x.get("level") == 2:
            ver_l2.add(pmc)
    for x in p_vf:
        pmc = x["pmcid"]
        lvl = max((f.get("level", 0) for f in x.get("findings", [])), default=0)
        if lvl == 3:
            ver_l3.add(pmc)
        elif lvl == 2:
            ver_l2.add(pmc)
    ver_l2 -= ver_l3
    ver_all = ver_l3 | ver_l2

    n_archive = len(xml_map)
    t1 = json.loads((RESULTS / "test1_injection_recovery.json").read_text())
    v1 = t1["v1_calibration_scanner"]
    v2 = t1["v2_remediated_dev_check"]
    v1_rec_ci = clopper_pearson(v1["tp"], v1["tp"] + v1["fn"])
    v2_rec_ci = clopper_pearson(v2["tp"], v2["tp"] + v2["fn"])

    # Derive ALL Test 2 counts directly from the finding-level reconciliation ledger
    ledger = json.loads((RESULTS / "test2_reconciliation_ledger.json").read_text())
    items = ledger["reconciled_l2_candidates"]
    n_s = ledger["n_sampled"]
    protocols = set(ledger["protocols_in_sample"])
    n_np = n_s - len(protocols)
    opus_l3 = ledger["reviewer_raw_counts"]["opus"]["L3"]
    astra_l3 = ledger["reviewer_raw_counts"]["astra"]["L3"]
    if opus_l3 != 0 or astra_l3 != 0:
        raise ValueError(f"Nonzero L3 margins ({opus_l3}, {astra_l3}) require explicit reconciled L3 adjudication records.")
    k_l3 = 0
    k_unanimous_flip = sum(1 for x in items if x["unanimous_table_flip"])
    k_opus_raw = sum(1 for x in items if x["opus_grade"] == "L2")
    k_opus_regex_fp = sum(1 for x in items if "opus_regex_false_positive" in x["opus_disposition"])
    k_disputed_real = sum(1 for x in items if x["opus_disposition"] == "real_discrepancy_disputed_severity")
    k_astra_sens = sum(1 for x in items if x["astra_sensitivity_retained"])
    k_astra_full = sum(1 for x in items if x["astra_grade"] == "L2")
    k_astra_full_np = sum(1 for x in items if x["astra_grade"] == "L2" and x["pmcid"] not in protocols)

    # Compute exact XML table and row counts directly from the 50 sampled XML files
    t2_sample = json.loads((RESULTS / "test2_unflagged_50.json").read_text())["papers"]
    xml_tables_total = 0
    xml_rows_total = 0
    for rec in t2_sample:
        root = ET.fromstring(Path(rec["xml_path"]).read_bytes())
        for tbl in root.findall(".//table-wrap//table"):
            xml_tables_total += 1
            xml_rows_total += len(list(scanner.grid(tbl)))

    summary = dict(
        study="rct_audit_calibration_2026",
        archive_census=dict(
            note="Descriptive census of the retained on-disk PMC JATS XML archive across respiratory_sepsis_rct_audit_2026 (1,884) and pediatrics_fertility_rct_audit_2026 (325), 6 shared = 2,203 unique XMLs (combined full source manifests = 9,490 distinct PMCIDs; retention depended on earlier screening flags and registry links; archive includes 59 pediatrics meta-analyses and 2 protocols in the Test 2 sample).",
            n_archive_unique=n_archive,
            n_v1_flagged=len(v1_flagged),
            n_v1_unflagged=len(v1_unflagged),
            cross_tabulation=dict(
                v1_flagged_listed_l3=len(ver_l3 & v1_flagged),
                v1_flagged_listed_l2=len(ver_l2 & v1_flagged),
                v1_flagged_unlisted=len(v1_flagged) - len(ver_all & v1_flagged),
                v1_unflagged_listed_l3=len(ver_l3 & v1_unflagged),
                v1_unflagged_listed_l2=len(ver_l2 & v1_unflagged),
                v1_unflagged_unlisted=len(v1_unflagged) - len(ver_all & v1_unflagged),
            ),
            archive_listed_l2_l3=fmt_binom(len(ver_all), n_archive),
            archive_listed_l3=fmt_binom(len(ver_l3), n_archive),
        ),
        test1_injection_recovery=dict(
            note="Conditional synthetic mutation diagnostic on 100 v1-unflagged archive XMLs (50 mutated across 5 classes + 50 untouched controls, seed=20261230), scored by strict matching-detector new-flag recovery. Both v1 and v2 are conditional development diagnostics.",
            n_total=100,
            n_mutated=50,
            n_controls=50,
            v1_calibration_scanner=dict(
                **v1,
                recall_95ci=[round(v1_rec_ci[0], 6), round(v1_rec_ci[1], 6)],
                recall_95ci_pct=[round(100 * v1_rec_ci[0], 1), round(100 * v1_rec_ci[1], 1)],
            ),
            v2_remediated_dev_check=dict(
                **v2,
                recall_95ci=[round(v2_rec_ci[0], 6), round(v2_rec_ci[1], 6)],
                recall_95ci_pct=[round(100 * v2_rec_ci[0], 1), round(100 * v2_rec_ci[1], 1)],
            ),
        ),
        test2_blind_unflagged_fop=dict(
            seed=ledger["seed"],
            note="Seeded, lead-informed audit of N=50 v1-unflagged archive originals (48/50 overlap Test 1 source pool, audited unmutated; 162 dossier tables / 163 XML tables, 2,864 rows). Counts derived directly from results/test2_reconciliation_ledger.json. Measures False Omission Proportion (FOP = P(error | v1-unflagged)); no population-wide prevalence extrapolation is claimed.",
            n_sampled=n_s,
            n_non_protocol=n_np,
            xml_tables_audited=xml_tables_total,
            xml_rows_audited=xml_rows_total,
            level3_conclusion_reversals=fmt_binom(k_l3, n_s),
            level2_unanimous_table_flip=fmt_binom(k_unanimous_flip, n_s),
            level2_opus_raw_register=fmt_binom(k_opus_raw, n_s),
            opus_reconciliation=dict(
                verified_shared_table_flip=k_unanimous_flip,
                real_discrepancy_disputed_severity=k_disputed_real,
                regex_false_positives=k_opus_regex_fp,
            ),
            level2_astra_sensitivity_excl_4_secondary=fmt_binom(k_astra_sens, n_s),
            level2_astra_full_material=fmt_binom(k_astra_full, n_s),
            level2_astra_full_non_protocol=fmt_binom(k_astra_full_np, n_np),
        ),
    )

    out_path = RESULTS / "calibration_summary.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
