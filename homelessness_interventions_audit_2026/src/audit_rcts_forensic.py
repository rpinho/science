#!/usr/bin/env python3
"""
Deterministic SCIENCE-BENCH Forensic Audit for 5 Selected Homelessness RCTs (6 cohorts, N = 6,037 units).
Checks:
  A. Pre-registration & Protocol Alignment
  B. Arithmetic / Denominator Consistency (computed dynamically, never hardcoded)
  C. ITT vs. Conditional Retention, Take-Up & Attrition
  D. Baseline Balance & Clinical/Null-Outcome Nuance
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = os.path.join(ROOT, "results", "rct_forensic_audit.json")


def check_ratio(num, den, reported_pct, tol=0.6):
    calc = 100.0 * num / den
    return {
        "num": num,
        "den": den,
        "calculated_pct": round(calc, 2),
        "reported_pct": reported_pct,
        "diff_pp": round(calc - reported_pct, 2),
        "pass": abs(calc - reported_pct) <= tol,
    }


def main():
    results = {}

    cohorts = {
        "at_home_hn": 950,        # 469 HF+ACT + 481 TAU (individuals)
        "at_home_mn": 1198,       # 689 HF+ICM + 509 TAU (individuals)
        "hud_family_options": 2282,  # families
        "va_hud_vash": 460,       # 182 HUD-VASH + 90 CM + 188 Std Care (individuals)
        "santa_clara_pwh": 423,   # 199 PSH + 224 UC (individuals)
        "denver_sib": 724,        # 363 PSH + 361 UC (individuals)
    }
    total_n = sum(cohorts.values())
    total_individuals = total_n - cohorts["hud_family_options"]
    assert total_n == 6037 and total_individuals == 3755

    # 1a. At Home / Chez Soi High Need (Aubry 2016; Latimer 2020)
    hn_arm_ok = (469 + 481 == 950)
    hn_aad_ok = (71 - 29 == 42)
    hn_econ_check = check_ratio(917, 950, 96.5, tol=0.2)
    hn_icer_calc = 6311.0 / 151.30  # published +151.30 days/yr -> CAD 41.71 vs published 41.73
    hn_icer_ok = abs(hn_icer_calc - 41.73) < 0.10
    results["at_home_hn"] = {
        "n_total": 950,
        "registry": "ISRCTN42520374",
        "arm_sum_check": hn_arm_ok,
        "aad_check": {"hf_pct": 71, "tau_pct": 29, "diff_pp": 42, "reported_aad_pp": 42, "pass": hn_aad_ok},
        "econ_sample_check": hn_econ_check,
        "cost_offset_check": {
            "currency": "2016 CAD",
            "net_cost_cad": 6311,
            "reported_offset_pct": 69,
            "published_add_days_per_yr": 151.30,
            "calculated_icer_cad": round(hn_icer_calc, 2),
            "published_icer_cad": 41.73,
            "pass": hn_icer_ok,
        },
        "verdict": "PASS_WITH_CAVEATS",
        "key_caveat": "Goering 2011 protocol (ISRCTN42520374) pre-specified BOTH quality of life and days housed for economic analyses; Latimer 2020 reported cost/day housed (CAD 41.73) without a QALY ICER. QoL (ASMD 0.15, p<0.01) and functioning gains over 2 yrs attenuated by end of Yr 2. Missing data ~14% HF vs 18% TAU (multiple imputation).",
    }

    # 1b. At Home / Chez Soi Moderate Need (Stergiopoulos 2015; Latimer 2019)
    mn_arm_ok = (689 + 509 == 1198)
    mn_econ_check = check_ratio(1160, 1198, 96.8, tol=0.2)
    mn_offset_calc = 100.0 * (14496 - 7868) / 14496  # 45.72% -> 46%
    mn_offset_ok = abs(mn_offset_calc - 46.0) < 0.5
    mn_icer_calc = 7868.0 / 140.34  # 56.06 vs published 56.08
    mn_icer_ok = abs(mn_icer_calc - 56.08) < 0.10
    results["at_home_mn"] = {
        "n_total": 1198,
        "registry": "ISRCTN42520374",
        "arm_sum_check": mn_arm_ok,
        "econ_sample_check": mn_econ_check,
        "cost_offset_check": {
            "currency": "2016 CAD",
            "gross_cad": 14496,
            "net_cad": 7868,
            "calculated_offset_pct": round(mn_offset_calc, 2),
            "reported_offset_pct": 46,
            "pass": mn_offset_ok,
        },
        "icer_check": {
            "calculated_cad": round(mn_icer_calc, 2),
            "published_cad": 56.08,
            "diff": round(mn_icer_calc - 56.08, 2),
            "pass": mn_icer_ok,
        },
        "verdict": "PASS_WITH_CAVEATS",
        "key_caveat": "Days housed was pre-specified alongside QoL in ISRCTN42520374; no QALY ICER was reported (generic EQ-5D was null, diff +0.10, p=0.95). Incarceration costs did NOT drive the 46% offset (jail/justice costs were +CAD 1,022, NS); offsets came from shelters, ambulatory care, supportive housing, and substance treatment. Missing-element rates 9.4% HF vs 14.8% TAU.",
    }

    # 2. HUD Family Options Study (Gubits 2018; HUD 2016 37-month report)
    fo_20 = check_ratio(1857, 2282, 81.4, tol=0.1)
    fo_37 = check_ratio(1784, 2282, 78.2, tol=0.1)
    results["hud_family_options"] = {
        "n_total": 2282,
        "unit": "families",
        "registry": "HUD Data Collection & Analysis Plan (no external registry ID; launched 2010)",
        "response_20mo": fo_20,
        "response_37mo": fo_37,
        "takeup_pct": {
            "SUB_offered_type": 83.2,
            "SUB_any_permanent": 88.4,
            "CBRR": 58.5,
            "PBTH": 53.2,
        },
        "monthly_costs_usd": {"ES": 4819, "PBTH": 2706, "SUB": 1172, "CBRR": 880},
        "verdict": "PASS_WITH_CAVEATS",
        "key_caveat": "Pre-specified HUD analysis plan (launched 2010, no external registry ID). 21.8% attrition by 37 mo. Asymmetric take-up (83.2% offered SUB / 88.4% any permanent subsidy vs 58.5% CBRR vs 53.2% PBTH) attenuates CBRR/PBTH ITT estimates. SUB reduced psychological distress (-0.99 p<0.01 at 20 mo; -0.73 p<0.10 at 37 mo) at +9% cost; CBRR cost 9% less than UC.",
    }

    # 3. VA HUD-VASH RCT (Rosenheck 2003; Cheng 2007 reanalysis)
    va_arm_ok = (182 + 90 + 188 == 460)
    results["va_hud_vash"] = {
        "n_total": 460,
        "registry": "Pre-ICMJE 2003 (no public registry mandate at launch)",
        "arm_sum_check": va_arm_ok,
        "cm_only_days_housed_pct": 7.0,
        "cm_only_p": 0.29,
        "followup_3yr_pct_by_arm": {"HUD_VASH": 70, "CM_only": 48, "Std_Care": 40},
        "societal_cost_3yr_usd": 6200,
        "icer_usd_per_day": 45,
        "verdict": "CAVEAT",
        "key_caveat": "Severe differential 3-yr follow-up attrition (70% HUD-VASH vs 48% CM-only vs 40% Std Care). CM-only arm (+7% days housed, p=0.29, n=90, 5.6% still received vouchers) is statistically inconclusive, not proof of 0% effect. Rosenheck 2003 found null psychiatric/substance outcomes, whereas Cheng et al. (2007) multiple-imputation reanalysis found significant alcohol/drug reductions.",
    }

    # 4. Santa Clara Project Welcome Home (Raven 2020)
    sc_arm_ok = (199 + 224 == 423)
    sc_abode = check_ratio(169, 199, 84.9, tol=0.2)
    sc_any = check_ratio(172, 199, 86.0, tol=0.5)
    sc_dt = check_ratio(37, 199, 18.6, tol=0.2)
    sc_dc = check_ratio(33, 224, 14.7, tol=0.2)
    results["santa_clara_pwh"] = {
        "n_total": 423,
        "registry": "NCT02440360 (UCSF, PI Maria Raven, submitted 2015-05-05; primary outcome: stable tenancy)",
        "arm_sum_check": sc_arm_ok,
        "abode_housed_check": sc_abode,
        "any_housed_check": sc_any,
        "control_crossover_pct": 36.0,
        "mortality_treatment": sc_dt,
        "mortality_control": sc_dc,
        "total_deaths": 70,
        "verdict": "PASS_WITH_CAVEATS",
        "key_caveat": "Properly pre-registered under NCT02440360 (note: NCT02581033 is an unrelated Australian Hepatitis B trial and does not appear in Raven 2020). 86% (172/199) is ITT placement in any housing (169/199 = 84.9% Abode); 28.8 mo (92.9%) is conditional on the 169 housed. 36% control crossover and 16.5% mortality (70/423) reduced power; psych ED (-38%) and shelter days (-70%) fell, while medical ED, inpatient, and jail were null.",
    }

    # 5. Denver Supportive Housing SIB RCT (Cunningham 2021; Gillespie et al. 2021)
    den_arm_ok = (363 + 361 == 724)
    den_loc = check_ratio(325, 363, 90.0, tol=0.6)
    den_eng = check_ratio(299, 325, 92.0, tol=0.2)
    den_hsd = check_ratio(285, 363, 79.0, tol=0.6)
    den_yr1_cond = round(100.0 * 83.0 / (100.0 - 4.0), 2)
    den_yr1_ok = abs(den_yr1_cond - 86.0) < 0.6
    results["denver_sib"] = {
        "n_total": 724,
        "registry": "SIB evaluation contract (no public AEA/OSF/ClinicalTrials ID in 94-page final report)",
        "arm_sum_check": den_arm_ok,
        "located_check": den_loc,
        "engaged_of_located_check": den_eng,
        "housed_itt_check": den_hsd,
        "yr1_cond_living_calc_pct": den_yr1_cond,
        "yr1_cond_check": den_yr1_ok,
        "yr3_cond_living_early_entrants_pct": 77.0,
        "yr3_early_entrant_n": 243,
        "itt_housing_assistance_days_3yr": 559.66,
        "adjusted_3yr_mortality_pct": {"treatment": 9, "control": 7, "significant": False},
        "cost_offset_usd_per_yr": 6876,
        "gross_cost_range_usd_per_yr": [12078, 15484],
        "verdict": "CAVEAT",
        "key_caveat": "No public AEA/OSF/ClinicalTrials ID in final report. Headline 86%/81%/77% retention is conditional on leasing up (285/363 = 78.5% overall; N=243 early entrants at Yr 3) AND surviving; valid ITT housing gain is +560 housing-assistance days over 3 yrs (654 vs 94). Adjusted 3-yr mortality 9% vs 7% (NS). Table B.1 notes baseline imbalances in Native American share (8% vs 4%) and prior shelter use. Jail days -27%, arrests -40%, shelter visits -40%, EMS null; US$6,876/yr offset (~50% of US$12.1k-15.5k gross cost).",
    }

    all_checks = [
        hn_arm_ok, hn_aad_ok, hn_econ_check["pass"], hn_icer_ok,
        mn_arm_ok, mn_econ_check["pass"], mn_offset_ok, mn_icer_ok,
        fo_20["pass"], fo_37["pass"],
        va_arm_ok,
        sc_arm_ok, sc_abode["pass"], sc_any["pass"], sc_dt["pass"], sc_dc["pass"],
        den_arm_ok, den_loc["pass"], den_eng["pass"], den_hsd["pass"], den_yr1_ok,
    ]
    summary = {
        "total_randomized_units": total_n,
        "total_individuals": total_individuals,
        "total_families": cohorts["hud_family_options"],
        "cohorts_audited": len(cohorts),
        "checks_passed": sum(bool(x) for x in all_checks),
        "checks_total": len(all_checks),
        "all_arithmetic_checks_pass": all(all_checks),
        "results": results,
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"Verified {summary['checks_passed']}/{summary['checks_total']} deterministic checks (all_pass={summary['all_arithmetic_checks_pass']})")


if __name__ == "__main__":
    main()
