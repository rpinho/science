#!/usr/bin/env python3
"""Analyze the enriched 5,019-trial ClinicalTrials.gov v2 + PubMed + Europe PMC census.
Computes exact Clopper-Pearson 95% CIs, stratifications by Sponsor Type, Disease Area,
Completion Year, Phase, and Kaplan-Meier time-to-reporting curves with Greenwood CIs
and two-sided Log-Rank tests. Zero external dependencies beyond Python stdlib; zero assert statements.
"""
import calendar
import csv
import json
import math
import random
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

DATA_DIR = Path("/tmp/rpinho-science-missing-nulls/missing_nulls_ctgov_census_2027/data")
INPUT_JSONL = DATA_DIR / "ctgov_census_enriched.jsonl"
SUMMARY_JSON = DATA_DIR / "census_analysis_summary.json"
SURVIVAL_CSV = DATA_DIR / "km_survival_curves.csv"
CENSOR_DATE = date(2027, 1, 2)


# --- Exact Clopper-Pearson 95% CI via Regularized Incomplete Beta ---
def _betacf(a, b, x):
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def beta_ppf(q, a, b, tol=1e-11):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if betainc(a, b, mid) < q:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi)


def clopper_pearson_ci(k, n, alpha=0.05):
    if n <= 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    lo = 0.0 if k == 0 else beta_ppf(alpha / 2.0, k, n - k + 1)
    hi = 1.0 if k == n else beta_ppf(1.0 - alpha / 2.0, k + 1, n - k)
    return (p, lo, hi)


def parse_ctgov_date(s):
    if not s:
        return None
    parts = s.strip().split("-")
    try:
        y = int(parts[0])
        m = int(parts[1]) if len(parts) >= 2 else 7
        m = max(1, min(12, m))
        max_d = calendar.monthrange(y, m)[1]
        d = int(parts[2]) if len(parts) >= 3 else 15
        d = max(1, min(max_d, d))
        return date(y, m, d)
    except Exception:
        return None


def sponsor_group(cls):
    if cls == "INDUSTRY":
        return "Industry"
    return "Academic / NIH / Other"


def sponsor_subgroup(cls):
    if cls == "INDUSTRY":
        return "Industry"
    if cls in ("NIH", "FED", "OTHER_GOV"):
        return "NIH / Gov"
    if cls == "NETWORK":
        return "Cooperative Network"
    return "Academic / Hospital (OTHER)"


ONCO_RE = re.compile(
    r"\b(cancer|carcinoma|leukemia|leukaemia|lymphoma|melanoma|myeloma|sarcoma|tumor|tumour|"
    r"neoplasm|glioblastoma|glioma|mesothelioma|oncolog|metastatic|malignant)\b",
    re.IGNORECASE,
)
INFECT_RE = re.compile(
    r"\b(covid|sars-cov-2|hiv|aids|hepatitis|influenza|vaccine|vaccin|pneumonia|sepsis|"
    r"tuberculosis|malaria|infection|infectious|viral|bacterial|fungal|rsv|dengue|ebola|hpv|herpes|zoster|meningit)\b",
    re.IGNORECASE,
)
CARDIO_RE = re.compile(
    r"\b(cardiovascular|heart failure|atrial fibrillation|coronary|myocardial|hypertension|"
    r"stroke|thrombosis|atherosclerosis|angina|arrhythmia|cardiomyopathy|ischemi|vascular|aortic|venous thrombo)\b",
    re.IGNORECASE,
)
NEURO_PSYCH_RE = re.compile(
    r"\b(depression|depressive|schizophrenia|bipolar|anxiety|alzheimer|parkinson|epilepsy|"
    r"migraine|multiple sclerosis|autism|adhd|insomnia|dementia|neuropath|psychiatric|mental|"
    r"psychosis|ptsd|substance use|alcohol use|opioid|neurolog|amyotrophic|huntington)\b",
    re.IGNORECASE,
)
METAB_RE = re.compile(
    r"\b(diabetes|diabetic|obesity|obese|overweight|dyslipidemia|hypercholesterolemia|"
    r"metabolic|nafld|nash|steatohepatitis|thyroid|hyperglycemia|gout|osteoporosis|endocrine)\b",
    re.IGNORECASE,
)
IMMUNE_RESP_SKIN_RE = re.compile(
    r"\b(asthma|copd|chronic obstructive|psoriasis|arthritis|eczema|atopic dermatitis|lupus|"
    r"crohn|ulcerative colitis|autoimmune|allergy|allergic|rhinitis|urticaria|dermatitis|"
    r"fibrosis|pulmonary|bronchitis|sclerosis|inflammatory bowel)\b",
    re.IGNORECASE,
)


def classify_disease_areas_multilabel(rec):
    anc = set(rec.get("ancestor_terms", []))
    mesh = set(rec.get("mesh_terms", []))
    cond_text = " ".join(rec.get("conditions", [])) + " " + rec.get("brief_title", "")
    labels = []
    if "Neoplasms" in anc or "Neoplasms" in mesh or ONCO_RE.search(cond_text):
        labels.append("Oncology")
    if (
        "Infections" in anc
        or "Virus Diseases" in anc
        or "Bacterial Infections and Mycoses" in anc
        or "Parasitic Diseases" in anc
        or INFECT_RE.search(cond_text)
    ):
        labels.append("Infectious Diseases")
    if (
        "Cardiovascular Diseases" in anc
        or "Heart Diseases" in anc
        or "Vascular Diseases" in anc
        or CARDIO_RE.search(cond_text)
    ):
        labels.append("Cardiovascular")
    if (
        "Mental Disorders" in anc
        or "Nervous System Diseases" in anc
        or "Central Nervous System Diseases" in anc
        or NEURO_PSYCH_RE.search(cond_text)
    ):
        labels.append("Psychiatry / Neurology")
    if (
        "Nutritional and Metabolic Diseases" in anc
        or "Endocrine System Diseases" in anc
        or "Metabolic Diseases" in anc
        or METAB_RE.search(cond_text)
    ):
        labels.append("Metabolic / Endocrine")
    if (
        "Immune System Diseases" in anc
        or "Respiratory Tract Diseases" in anc
        or "Skin and Connective Tissue Diseases" in anc
        or IMMUNE_RESP_SKIN_RE.search(cond_text)
    ):
        labels.append("Immune / Resp. / Derm.")
    if not labels:
        labels.append("Other / Multi-System")
    return labels


def classify_disease_area(rec):
    return classify_disease_areas_multilabel(rec)[0]


def summarize_group(recs):
    n = len(recs)
    patients = sum(r.get("enrollment_count") or 0 for r in recs)
    k_res = sum(1 for r in recs if r["has_results"])
    k_ctgov_pub = sum(1 for r in recs if r["has_ctgov_linked_pub"])
    k_any_pub = sum(1 for r in recs if r["has_any_linked_pub"])
    k_nonprot_pub = sum(1 for r in recs if r["has_non_protocol_pub"])
    k_silent = sum(1 for r in recs if r["is_silent_raw"])
    k_silent_nonprot = sum(
        1 for r in recs if (not r["has_results"]) and (not r["has_non_protocol_pub"])
    )
    k_both = sum(1 for r in recs if r["has_results"] and r["has_any_linked_pub"])
    silent_patients = sum((r.get("enrollment_count") or 0) for r in recs if r["is_silent_raw"])

    def pack(k):
        p, lo, hi = clopper_pearson_ci(k, n)
        return {
            "count": k,
            "rate": round(p, 6),
            "pct": round(100.0 * p, 2),
            "ci95_lo_pct": round(100.0 * lo, 2),
            "ci95_hi_pct": round(100.0 * hi, 2),
        }

    return {
        "n_trials": n,
        "enrolled_patients": patients,
        "silent_enrolled_patients": silent_patients,
        "ctgov_results_posted": pack(k_res),
        "ctgov_linked_pub": pack(k_ctgov_pub),
        "any_linked_pub": pack(k_any_pub),
        "non_protocol_linked_pub": pack(k_nonprot_pub),
        "both_results_and_pub": pack(k_both),
        "completely_silent_raw": pack(k_silent),
        "completely_silent_excl_protocol": pack(k_silent_nonprot),
    }


def kaplan_meier(times, events):
    """Exact Kaplan-Meier estimator with Greenwood 95% CI.
    times: list of float (months), events: list of int (1=reported, 0=censored).
    Returns sorted list of (t, S(t), lo, hi, n_at_risk, n_events).
    """
    paired = sorted(zip(times, events), key=lambda x: x[0])
    n_total = len(paired)
    if n_total == 0:
        return []
    distinct_times = sorted(set(t for t, _ in paired))
    idx = 0
    n_risk = n_total
    surv = 1.0
    greenwood_sum = 0.0
    curve = []

    for t in distinct_times:
        d_i = 0
        c_i = 0
        while idx < n_total and paired[idx][0] == t:
            if paired[idx][1] == 1:
                d_i += 1
            else:
                c_i += 1
            idx += 1
        if d_i > 0 and n_risk > 0:
            surv *= 1.0 - (d_i / n_risk)
            if n_risk > d_i:
                greenwood_sum += d_i / (n_risk * (n_risk - d_i))
            se = surv * math.sqrt(greenwood_sum)
            lo = max(0.0, surv - 1.96 * se)
            hi = min(1.0, surv + 1.96 * se)
            curve.append((t, surv, lo, hi, n_risk, d_i))
        n_risk -= (d_i + c_i)
    return curve


def km_at_month(curve, month):
    s, lo, hi = 1.0, 1.0, 1.0
    for t, st, slo, shi, _, _ in curve:
        if t <= month:
            s, lo, hi = st, slo, shi
        else:
            break
    return {
        "month": month,
        "unreported_pct": round(100.0 * s, 2),
        "reported_pct": round(100.0 * (1.0 - s), 2),
        "reported_ci95_lo_pct": round(100.0 * (1.0 - hi), 2),
        "reported_ci95_hi_pct": round(100.0 * (1.0 - lo), 2),
    }


def km_median(curve):
    for t, st, _, _, _, _ in curve:
        if st <= 0.5:
            return round(t, 2)
    return None


def log_rank_test(times1, events1, times2, events2):
    """Two-sample Mantel-Haenszel log-rank test (chi-square 1 df)."""
    g1 = sorted(zip(times1, events1), key=lambda x: x[0])
    g2 = sorted(zip(times2, events2), key=lambda x: x[0])
    event_times = sorted(set(t for t, e in g1 if e == 1) | set(t for t, e in g2 if e == 1))
    i1 = i2 = 0
    n1, n2 = len(g1), len(g2)
    r1, r2 = n1, n2
    obs1 = 0.0
    exp1 = 0.0
    var1 = 0.0

    for t in event_times:
        while i1 < n1 and g1[i1][0] < t:
            r1 -= 1
            i1 += 1
        while i2 < n2 and g2[i2][0] < t:
            r2 -= 1
            i2 += 1
        d1 = c1 = d2 = c2 = 0
        while i1 < n1 and g1[i1][0] == t:
            if g1[i1][1] == 1:
                d1 += 1
            else:
                c1 += 1
            i1 += 1
        while i2 < n2 and g2[i2][0] == t:
            if g2[i2][1] == 1:
                d2 += 1
            else:
                c2 += 1
            i2 += 1
        r = r1 + r2
        d = d1 + d2
        if r > 1 and d > 0:
            e1 = r1 * (d / r)
            v1 = (r1 * r2 * d * (r - d)) / (r * r * (r - 1))
            obs1 += d1
            exp1 += e1
            var1 += v1
        r1 -= (d1 + c1)
        r2 -= (d2 + c2)

    if var1 <= 0.0:
        return {"chi2": 0.0, "p_value": 1.0}
    chi2 = ((obs1 - exp1) ** 2) / var1
    p_val = math.erfc(math.sqrt(chi2 / 2.0))
    return {"chi2": round(chi2, 2), "p_value": p_val}


def build_survival_arrays(recs, mode="any_report", anchor="completion_date"):
    """mode='ctgov_results' or 'any_report'; anchor='completion_date' or 'primary_completion_date'."""
    times = []
    events = []
    pre_anchor_events = 0
    for r in recs:
        comp = parse_ctgov_date(r.get(anchor) or r["completion_date"])
        if comp is None:
            continue
        censor_m = max(0.0, (CENSOR_DATE - comp).days / 30.4375)
        ev_dates = []
        if r["has_results"]:
            rd = parse_ctgov_date(r["results_first_post_date"])
            if rd is not None:
                ev_dates.append(rd)
        if mode == "any_report" and r["has_any_linked_pub"]:
            pd = parse_ctgov_date(r["earliest_non_protocol_pub_date"] or r["earliest_pub_date"])
            if pd is not None:
                ev_dates.append(pd)
        if ev_dates:
            first_ev = min(ev_dates)
            raw_m = (first_ev - comp).days / 30.4375
            if raw_m < 0.0:
                pre_anchor_events += 1
            t_m = max(0.0, raw_m)
            if t_m <= censor_m:
                times.append(round(t_m, 2))
                events.append(1)
            else:
                times.append(round(censor_m, 2))
                events.append(0)
        else:
            times.append(round(censor_m, 2))
            events.append(0)
    return times, events, pre_anchor_events


def recall_calibrated_silent(k_silent, n_total, k_missed, m_audited, n_mc=100000, seed=20270102):
    """Propagate uncertainty from both census proportion and 30-trial audit using
    100,000 Monte Carlo draws from Jeffreys Beta(k+0.5, n-k+0.5) posteriors.
    """
    raw_rate = k_silent / n_total
    fn_rate = k_missed / m_audited
    point = raw_rate * (1.0 - fn_rate)
    _, fn_lo, fn_hi = clopper_pearson_ci(k_missed, m_audited)

    rng = random.Random(seed)
    draws = []
    for _ in range(n_mc):
        s_draw = rng.betavariate(k_silent + 0.5, n_total - k_silent + 0.5)
        fn_draw = rng.betavariate(k_missed + 0.5, m_audited - k_missed + 0.5)
        draws.append(s_draw * (1.0 - fn_draw))
    draws.sort()
    ci_lo = draws[int(0.025 * n_mc)]
    ci_hi = draws[int(0.975 * n_mc)]
    return {
        "missed_in_audit": k_missed,
        "audited_sample_n": m_audited,
        "audit_missed_pct": round(100.0 * fn_rate, 2),
        "audit_missed_ci95_lo_pct": round(100.0 * fn_lo, 2),
        "audit_missed_ci95_hi_pct": round(100.0 * fn_hi, 2),
        "calibrated_silent_pct": round(100.0 * point, 2),
        "calibrated_silent_ci95_lo_pct": round(100.0 * ci_lo, 2),
        "calibrated_silent_ci95_hi_pct": round(100.0 * ci_hi, 2),
        "implied_silent_trials": round(n_total * point),
    }


def main():
    recs = [json.loads(line) for line in INPUT_JSONL.open(encoding="utf-8")]
    for r in recs:
        r["sponsor_group"] = sponsor_group(r["lead_sponsor_class"])
        r["sponsor_subgroup"] = sponsor_subgroup(r["lead_sponsor_class"])
        r["disease_area"] = classify_disease_area(r)
        r["completion_year"] = r["completion_date"][:4]
        r["phase_label"] = "Phase 2/3" if "PHASE2" in r["phases"] else "Phase 3"

    by_sponsor = defaultdict(list)
    by_sponsor_sub = defaultdict(list)
    by_disease = defaultdict(list)
    by_disease_multi = defaultdict(list)
    by_year = defaultdict(list)
    by_phase = defaultdict(list)
    for r in recs:
        by_sponsor[r["sponsor_group"]].append(r)
        by_sponsor_sub[r["sponsor_subgroup"]].append(r)
        by_disease[r["disease_area"]].append(r)
        for dl in classify_disease_areas_multilabel(r):
            by_disease_multi[dl].append(r)
        by_year[r["completion_year"]].append(r)
        by_phase[r["phase_label"]].append(r)

    # Survival curves
    milestones = [0, 6, 12, 18, 24, 30, 36, 48, 60, 72]
    survival = {}
    csv_rows = []
    for mode in ("ctgov_results", "any_report"):
        survival[mode] = {}
        t_all, e_all, pre_all = build_survival_arrays(recs, mode=mode, anchor="completion_date")
        c_all = kaplan_meier(t_all, e_all)
        survival[mode]["All Trials"] = {
            "n": len(t_all),
            "events": sum(e_all),
            "pre_completion_events": pre_all,
            "median_months": km_median(c_all),
            "milestones": [km_at_month(c_all, m) for m in milestones],
        }
        for grp in ("Industry", "Academic / NIH / Other"):
            tg, eg, preg = build_survival_arrays(by_sponsor[grp], mode=mode, anchor="completion_date")
            cg = kaplan_meier(tg, eg)
            survival[mode][grp] = {
                "n": len(tg),
                "events": sum(eg),
                "pre_completion_events": preg,
                "median_months": km_median(cg),
                "milestones": [km_at_month(cg, m) for m in milestones],
            }
            for m in range(0, 73, 3):
                pt = km_at_month(cg, m)
                csv_rows.append({
                    "mode": mode,
                    "group": grp,
                    "month": m,
                    "reported_pct": pt["reported_pct"],
                    "unreported_pct": pt["unreported_pct"],
                    "reported_ci95_lo_pct": pt["reported_ci95_lo_pct"],
                    "reported_ci95_hi_pct": pt["reported_ci95_hi_pct"],
                })
        t_ind, e_ind, _ = build_survival_arrays(by_sponsor["Industry"], mode=mode, anchor="completion_date")
        t_aca, e_aca, _ = build_survival_arrays(by_sponsor["Academic / NIH / Other"], mode=mode, anchor="completion_date")
        survival[mode]["log_rank_industry_vs_academic"] = log_rank_test(t_ind, e_ind, t_aca, e_aca)

    # Sensitivity: Primary Completion Date anchor
    survival_pcd = {}
    for mode in ("ctgov_results", "any_report"):
        t_all, e_all, pre_all = build_survival_arrays(recs, mode=mode, anchor="primary_completion_date")
        c_all = kaplan_meier(t_all, e_all)
        t_ind, e_ind, _ = build_survival_arrays(by_sponsor["Industry"], mode=mode, anchor="primary_completion_date")
        t_aca, e_aca, _ = build_survival_arrays(by_sponsor["Academic / NIH / Other"], mode=mode, anchor="primary_completion_date")
        survival_pcd[mode] = {
            "all_median_months": km_median(c_all),
            "industry_median_months": km_median(kaplan_meier(t_ind, e_ind)),
            "academic_median_months": km_median(kaplan_meier(t_aca, e_aca)),
            "pre_primary_completion_events": pre_all,
            "log_rank_industry_vs_academic": log_rank_test(t_ind, e_ind, t_aca, e_aca),
        }

    k_sil = sum(1 for r in recs if r["is_silent_raw"])
    n_tot = len(recs)
    recall_cal = {
        "referee_model": "gpt-6.3-astra (blind independent cross-lab referee)",
        "audit_seed": 20270102,
        "audit_sample_size": 30,
        "candidate_dossier_strict_6_of_30": recall_calibrated_silent(k_sil, n_tot, 6, 30),
        "independent_verified_peer_reviewed_8_of_30": recall_calibrated_silent(k_sil, n_tot, 8, 30),
        "including_eu_registry_and_ambiguous_11_of_30": recall_calibrated_silent(k_sil, n_tot, 11, 30),
    }

    with SURVIVAL_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["mode", "group", "month", "reported_pct", "unreported_pct",
                        "reported_ci95_lo_pct", "reported_ci95_hi_pct"],
        )
        w.writeheader()
        w.writerows(csv_rows)

    actual_only = [r for r in recs if r.get("enrollment_type") == "ACTUAL"]

    summary = {
        "censor_date": CENSOR_DATE.isoformat(),
        "overall": summarize_group(recs),
        "sensitivity_actual_enrollment_only": summarize_group(actual_only),
        "by_sponsor_type": {k: summarize_group(by_sponsor[k]) for k in ("Industry", "Academic / NIH / Other")},
        "by_sponsor_subgroup": {
            k: summarize_group(v)
            for k, v in sorted(by_sponsor_sub.items(), key=lambda kv: -len(kv[1]))
        },
        "by_disease_area": {
            k: summarize_group(v)
            for k, v in sorted(by_disease.items(), key=lambda kv: -len(kv[1]))
        },
        "by_disease_area_multilabel_order_independent": {
            k: summarize_group(v)
            for k, v in sorted(by_disease_multi.items(), key=lambda kv: -len(kv[1]))
        },
        "by_completion_year": {
            k: summarize_group(by_year[k]) for k in sorted(by_year.keys())
        },
        "by_phase": {
            k: summarize_group(by_phase[k]) for k in ("Phase 3", "Phase 2/3")
        },
        "survival_curves": survival,
        "survival_sensitivity_primary_completion_anchor": survival_pcd,
        "recall_calibration": recall_cal,
    }
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("Wrote", SUMMARY_JSON)
    ov = summary["overall"]
    print(f"OVERALL N={ov['n_trials']} ({ov['enrolled_patients']:,} patients)")
    print(f"  CT.gov Results Posted: {ov['ctgov_results_posted']['pct']}% ({ov['ctgov_results_posted']['ci95_lo_pct']}-{ov['ctgov_results_posted']['ci95_hi_pct']}%)")
    print(f"  Any Linked Pub:        {ov['any_linked_pub']['pct']}% ({ov['any_linked_pub']['ci95_lo_pct']}-{ov['any_linked_pub']['ci95_hi_pct']}%)")
    print(f"  Completely Silent:     {ov['completely_silent_raw']['pct']}% ({ov['completely_silent_raw']['ci95_lo_pct']}-{ov['completely_silent_raw']['ci95_hi_pct']}%) [{ov['completely_silent_raw']['count']} trials, {ov['silent_enrolled_patients']:,} patients]")
    for k, v in summary["by_sponsor_type"].items():
        print(f"  [{k}] N={v['n_trials']}: Results={v['ctgov_results_posted']['pct']}%, Pub={v['any_linked_pub']['pct']}%, Silent={v['completely_silent_raw']['pct']}% ({v['completely_silent_raw']['ci95_lo_pct']}-{v['completely_silent_raw']['ci95_hi_pct']}%)")
    for k, v in summary["by_disease_area"].items():
        print(f"  [{k}] N={v['n_trials']}: Results={v['ctgov_results_posted']['pct']}%, Pub={v['any_linked_pub']['pct']}%, Silent={v['completely_silent_raw']['pct']}%")


if __name__ == "__main__":
    main()
