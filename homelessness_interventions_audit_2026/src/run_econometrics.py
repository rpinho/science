#!/usr/bin/env python3
"""
Track 1 Panel Econometrics (Post-Court Revised Edition):
- Explicit calendar-year validation for every lag, lead, and first difference
  (prevents bridging nonconsecutive years and eliminates all 2021 COVID PIT
  contamination from 2022 lagged levels and 2023 lagged first-differences).
- Uses official HUD State workbooks for State-level regressions and national
  totals, and CoC panel (including MO-604a Kansas City) for CoC-level models.
- Zero em dashes.
"""
import os
import json
import warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")

US51 = {
    'AL','AK','AZ','AR','CA','CO','CT','DE','DC','FL','GA','HI','ID','IL','IN','IA','KS',
    'KY','LA','ME','MD','MA','MI','MN','MS','MO','MT','NE','NV','NH','NJ','NM','NY','NC',
    'ND','OH','OK','OR','PA','RI','SC','SD','TN','TX','UT','VT','VA','WA','WV','WI','WY'
}


def add_calendar_lags(df, entity_col, time_col, cols):
    """Add L1, F1, first-difference (d_), and L1_d_ ONLY when consecutive calendar years exist."""
    df = df.sort_values([entity_col, time_col]).copy()
    g = df.groupby(entity_col)
    prev_yr = g[time_col].shift(1)
    next_yr = g[time_col].shift(-1)
    prev2_yr = g[time_col].shift(2)
    consec_l1 = (df[time_col] - prev_yr) == 1
    consec_f1 = (next_yr - df[time_col]) == 1
    consec_l2 = (df[time_col] - prev2_yr) == 2

    for c in cols:
        l1 = g[c].shift(1).where(consec_l1)
        f1 = g[c].shift(-1).where(consec_f1)
        d = (df[c] - l1).where(consec_l1)
        l1_d = d.groupby(df[entity_col]).shift(1).where(consec_l1 & consec_l2)
        df[f"L1_{c}"] = l1
        df[f"F1_{c}"] = f1
        df[f"d_{c}"] = d
        df[f"L1_d_{c}"] = l1_d
    return df


def twfe_ols(df, y_col, x_cols, entity_col, time_col, cluster_col=None):
    cols = [y_col] + list(x_cols) + [entity_col, time_col]
    if cluster_col and cluster_col not in cols:
        cols.append(cluster_col)
    d = df[cols].dropna().copy()
    x_terms = " + ".join(x_cols)
    formula = f"{y_col} ~ {x_terms} + C({entity_col}) + C({time_col})"
    clust = cluster_col or entity_col
    mod = smf.ols(formula, data=d).fit(cov_type="cluster", cov_kwds={"groups": d[clust]})
    fe_only = smf.ols(f"{y_col} ~ C({entity_col}) + C({time_col})", data=d).fit()
    within_r2 = 1.0 - np.sum(mod.resid ** 2) / np.sum(fe_only.resid ** 2)

    out = {
        "n_obs": int(len(d)),
        "n_entities": int(d[entity_col].nunique()),
        "n_years": int(d[time_col].nunique()),
        "r2_overall": float(mod.rsquared),
        "r2_within": float(within_r2),
        "coefs": {}
    }
    for x in x_cols:
        out["coefs"][x] = {
            "beta": float(mod.params[x]),
            "se": float(mod.bse[x]),
            "t": float(mod.tvalues[x]),
            "p": float(mod.pvalues[x]),
            "ci_lo": float(mod.conf_int().loc[x, 0]),
            "ci_hi": float(mod.conf_int().loc[x, 1]),
        }
    return out


def pooled_ols(df, y_col, x_cols, cluster_col):
    cols = [y_col] + list(x_cols) + [cluster_col]
    d = df[cols].dropna().copy()
    formula = f"{y_col} ~ " + " + ".join(x_cols)
    mod = smf.ols(formula, data=d).fit(cov_type="cluster", cov_kwds={"groups": d[cluster_col]})
    out = {
        "n_obs": int(len(d)),
        "n_entities": int(d[cluster_col].nunique()),
        "r2": float(mod.rsquared),
        "coefs": {}
    }
    for x in x_cols:
        out["coefs"][x] = {
            "beta": float(mod.params[x]),
            "se": float(mod.bse[x]),
            "t": float(mod.tvalues[x]),
            "p": float(mod.pvalues[x]),
        }
    return out


def main():
    coc = pd.read_csv(os.path.join(RES, "coc_panel_2007_2025.csv"))
    st = pd.read_csv(os.path.join(RES, "state_panel_2007_2025.csv"))
    nat = pd.read_csv(os.path.join(RES, "national_hud_totals_2007_2025.csv")).set_index("year")

    results = {}

    # =========================================================================
    # PART 1: CoC-LEVEL PANEL (2007-2025, excluding 2021 COVID PIT disruption)
    # =========================================================================
    coc_us = coc[coc["state"].isin(US51)].copy()
    for col in ["overall_homeless", "sheltered_total", "unsheltered", "chronic_individuals",
                "veterans_total", "beds_es", "beds_th", "beds_psh", "beds_rrh", "beds_vet_psh"]:
        coc_us[f"ln_{col}"] = np.log1p(coc_us[col].clip(lower=0))

    # Set 2021 PIT outcome columns to NaN BEFORE computing lags/diffs so 2021 NEVER leaks into 2022 or 2023!
    pit_ln_cols = ["ln_overall_homeless", "ln_sheltered_total", "ln_unsheltered",
                   "ln_chronic_individuals", "ln_veterans_total"]
    coc_us.loc[coc_us["year"] == 2021, pit_ln_cols] = np.nan

    lag_cols = pit_ln_cols + ["ln_beds_psh", "ln_beds_rrh", "ln_beds_es", "ln_beds_vet_psh"]
    coc_us = add_calendar_lags(coc_us, "coc_number", "year", lag_cols)

    coc_no21 = coc_us[coc_us["year"] != 2021].copy()

    results["coc_sample"] = {
        "total_rows_all_territories": int(len(coc)),
        "unique_cocs_all_territories": int(coc["coc_number"].nunique()),
        "us51_rows_2007_2025": int(len(coc_us)),
        "us51_unique_cocs": int(coc_us["coc_number"].nunique()),
        "us51_rows_excl_2021": int(len(coc_no21)),
        "active_cocs_2025": int(coc_us[coc_us["year"] == 2025]["coc_number"].nunique()),
    }

    results["coc_naive_overall_psh_es"] = pooled_ols(
        coc_no21, "ln_overall_homeless", ["ln_beds_psh", "ln_beds_es"], "coc_number"
    )
    results["coc_naive_unsheltered_psh_es"] = pooled_ols(
        coc_no21, "ln_unsheltered", ["ln_beds_psh", "ln_beds_es"], "coc_number"
    )
    results["coc_twfe_overall_psh_es"] = twfe_ols(
        coc_no21, "ln_overall_homeless", ["ln_beds_psh", "ln_beds_es"], "coc_number", "year"
    )
    results["coc_twfe_unsheltered_psh_es"] = twfe_ols(
        coc_no21, "ln_unsheltered", ["ln_beds_psh", "ln_beds_es"], "coc_number", "year"
    )
    results["coc_twfe_chronic_psh_es"] = twfe_ols(
        coc_no21, "ln_chronic_individuals", ["ln_beds_psh", "ln_beds_es"], "coc_number", "year"
    )

    # Lagged beds (2014-2025 excl 2021; beds in 2021 HIC were NOT waived, so L1_beds is clean)
    coc_14_25 = coc_no21[coc_no21["year"] >= 2014].copy()
    results["coc_twfe_lagged_overall"] = twfe_ols(
        coc_14_25, "ln_overall_homeless", ["L1_ln_beds_psh", "L1_ln_beds_rrh", "L1_ln_beds_es"], "coc_number", "year"
    )
    results["coc_twfe_lagged_unsheltered"] = twfe_ols(
        coc_14_25, "ln_unsheltered", ["L1_ln_beds_psh", "L1_ln_beds_rrh", "L1_ln_beds_es"], "coc_number", "year"
    )

    # Reverse-causality diagnostics (strictly free of 2021 PIT contamination because 2021 PIT was set to NaN!)
    results["coc_reverse_causality_es"] = twfe_ols(
        coc_no21, "d_ln_beds_es", ["L1_d_ln_overall_homeless"], "coc_number", "year"
    )
    results["coc_reverse_causality_psh"] = twfe_ols(
        coc_no21, "d_ln_beds_psh", ["L1_d_ln_overall_homeless"], "coc_number", "year"
    )

    # Veteran dedicated PSH (2017-2025 excl 2021)
    coc_vet = coc_no21[coc_no21["year"] >= 2017].copy()
    results["coc_twfe_veteran_psh"] = twfe_ols(
        coc_vet, "ln_veterans_total", ["ln_beds_vet_psh", "L1_ln_beds_vet_psh"], "coc_number", "year"
    )

    # =========================================================================
    # PART 2: STATE-LEVEL PANEL (OFFICIAL HUD STATE WORKBOOKS, 50 STATES + DC)
    # =========================================================================
    st["homeless_per_10k"] = st["overall_homeless"] / (st["population"] / 10000.0)
    st["unsheltered_per_10k"] = st["unsheltered"] / (st["population"] / 10000.0)
    st["psh_per_10k"] = st["beds_psh"] / (st["population"] / 10000.0)
    st["rrh_per_10k"] = st["beds_rrh"] / (st["population"] / 10000.0)
    st["coc_spend_pc"] = st["coc_14_267"].fillna(0) / st["population"]

    st["ln_homeless_rate"] = np.log(st["homeless_per_10k"].clip(lower=0.01))
    st["ln_unsheltered_rate"] = np.log1p(st["unsheltered_per_10k"].clip(lower=0))
    st["ln_coc_spend_pc"] = np.log1p(st["coc_spend_pc"].clip(lower=0))
    st["ln_fmr_p75"] = np.log(st["fmr_2br_p75"].clip(lower=100))
    st["ln_psh_rate"] = np.log1p(st["psh_per_10k"].clip(lower=0))
    st["ln_rrh_rate"] = np.log1p(st["rrh_per_10k"].clip(lower=0))

    # Mask 2021 PIT outcomes to NaN prior to calendar-year lag construction
    st.loc[st["year"] == 2021, ["ln_homeless_rate", "ln_unsheltered_rate"]] = np.nan
    st = add_calendar_lags(st, "state", "year", [
        "ln_homeless_rate", "ln_unsheltered_rate", "ln_coc_spend_pc",
        "ln_fmr_p75", "rental_vacancy_rate", "ln_psh_rate", "ln_rrh_rate"
    ])

    st_13_24 = st[(st["year"] >= 2013) & (st["year"] <= 2024) & (st["year"] != 2021)].copy()
    st_15_24 = st[(st["year"] >= 2015) & (st["year"] <= 2024) & (st["year"] != 2021)].copy()
    st_07_24 = st[(st["year"] >= 2007) & (st["year"] <= 2024) & (st["year"] != 2021)].copy()

    results["state_naive_spend_only"] = pooled_ols(
        st_13_24, "ln_homeless_rate", ["ln_coc_spend_pc"], "state"
    )
    results["state_naive_spend_rent_vac"] = pooled_ols(
        st_15_24, "ln_homeless_rate", ["ln_coc_spend_pc", "ln_fmr_p75", "rental_vacancy_rate"], "state"
    )
    results["state_naive_unsheltered_spend_rent_vac"] = pooled_ols(
        st_15_24, "ln_unsheltered_rate", ["ln_coc_spend_pc", "ln_fmr_p75", "rental_vacancy_rate"], "state"
    )
    results["state_twfe_13_24_overall"] = twfe_ols(
        st_13_24, "ln_homeless_rate", ["ln_coc_spend_pc", "ln_fmr_p75", "ln_psh_rate", "ln_rrh_rate"], "state", "year"
    )
    results["state_twfe_13_24_unsheltered"] = twfe_ols(
        st_13_24, "ln_unsheltered_rate", ["ln_coc_spend_pc", "ln_fmr_p75", "ln_psh_rate", "ln_rrh_rate"], "state", "year"
    )
    results["state_twfe_15_24_overall_vac"] = twfe_ols(
        st_15_24, "ln_homeless_rate", ["ln_coc_spend_pc", "ln_fmr_p75", "rental_vacancy_rate", "ln_psh_rate", "ln_rrh_rate"], "state", "year"
    )
    results["state_twfe_lagged_spend_overall"] = twfe_ols(
        st_13_24[st_13_24["year"] >= 2014], "ln_homeless_rate", ["L1_ln_coc_spend_pc", "ln_fmr_p75"], "state", "year"
    )
    results["state_reverse_causality_spend"] = twfe_ols(
        st_13_24[st_13_24["year"] >= 2014], "ln_coc_spend_pc", ["L1_ln_homeless_rate", "ln_fmr_p75"], "state", "year"
    )
    results["state_twfe_07_24_rent_overall"] = twfe_ols(
        st_07_24, "ln_homeless_rate", ["ln_fmr_p75", "ln_psh_rate"], "state", "year"
    )
    results["state_twfe_07_24_rent_unsheltered"] = twfe_ols(
        st_07_24, "ln_unsheltered_rate", ["ln_fmr_p75", "ln_psh_rate"], "state", "year"
    )

    # =========================================================================
    # PART 3: OFFICIAL HUD NATIONAL TOTALS & VETERAN DESCRIPTIVE CONTRAST
    # =========================================================================
    nat["nonvet_overall"] = nat["overall_homeless"] - nat["veterans_total"]
    nat["nonvet_unsheltered"] = nat["unsheltered"] - nat["veterans_unsheltered"]

    results["national_verified_totals"] = {
        "overall_2007": int(nat.loc[2007, "overall_homeless"]),
        "overall_2016_trough": int(nat.loc[2016, "overall_homeless"]),
        "overall_2024_peak": int(nat.loc[2024, "overall_homeless"]),
        "overall_2025": int(nat.loc[2025, "overall_homeless"]),
        "unsheltered_2015_trough": int(nat.loc[2015, "unsheltered"]),
        "unsheltered_2024": int(nat.loc[2024, "unsheltered"]),
        "unsheltered_2025": int(nat.loc[2025, "unsheltered"]),
        "psh_2007": int(nat.loc[2007, "beds_psh"]),
        "psh_2025": int(nat.loc[2025, "beds_psh"]),
        "psh_growth_2007_2025_pct": round((nat.loc[2025, "beds_psh"] - nat.loc[2007, "beds_psh"]) / nat.loc[2007, "beds_psh"] * 100, 1),
        "rrh_2013": int(nat.loc[2013, "beds_rrh"]),
        "rrh_2025": int(nat.loc[2025, "beds_rrh"]),
        "rrh_growth_2013_2025_pct": round((nat.loc[2025, "beds_rrh"] - nat.loc[2013, "beds_rrh"]) / nat.loc[2013, "beds_rrh"] * 100, 1),
        "vet_2009_ahar": 73367,
        "vet_2011": int(nat.loc[2011, "veterans_total"]),
        "vet_2025": int(nat.loc[2025, "veterans_total"]),
        "vet_2009_2025_pct": round((nat.loc[2025, "veterans_total"] - 73367) / 73367 * 100, 1),
        "vet_2011_2025_pct": round((nat.loc[2025, "veterans_total"] - nat.loc[2011, "veterans_total"]) / nat.loc[2011, "veterans_total"] * 100, 1),
        "vet_unsh_2011": int(nat.loc[2011, "veterans_unsheltered"]),
        "vet_unsh_2025": int(nat.loc[2025, "veterans_unsheltered"]),
        "vet_unsh_2011_2025_pct": round((nat.loc[2025, "veterans_unsheltered"] - nat.loc[2011, "veterans_unsheltered"]) / nat.loc[2011, "veterans_unsheltered"] * 100, 1),
        "nonvet_2011": int(nat.loc[2011, "nonvet_overall"]),
        "nonvet_2025": int(nat.loc[2025, "nonvet_overall"]),
        "nonvet_2011_2025_pct": round((nat.loc[2025, "nonvet_overall"] - nat.loc[2011, "nonvet_overall"]) / nat.loc[2011, "nonvet_overall"] * 100, 1),
        "nonvet_unsh_2011": int(nat.loc[2011, "nonvet_unsheltered"]),
        "nonvet_unsh_2025": int(nat.loc[2025, "nonvet_unsheltered"]),
        "nonvet_unsh_2011_2025_pct": round((nat.loc[2025, "nonvet_unsheltered"] - nat.loc[2011, "nonvet_unsheltered"]) / nat.loc[2011, "nonvet_unsheltered"] * 100, 1),
        "vet_psh_2017": int(nat.loc[2017, "beds_vet_psh"]),
        "vet_psh_2025": int(nat.loc[2025, "beds_vet_psh"]),
        "vet_psh_to_homeless_ratio_2025": round(float(nat.loc[2025, "beds_vet_psh"]) / float(nat.loc[2025, "veterans_total"]), 2),
        "nonvet_psh_2025": int(nat.loc[2025, "beds_psh"] - nat.loc[2025, "beds_vet_psh"]),
        "nonvet_psh_to_homeless_ratio_2025": round(float(nat.loc[2025, "beds_psh"] - nat.loc[2025, "beds_vet_psh"]) / float(nat.loc[2025, "nonvet_overall"]), 2),
    }

    with open(os.path.join(RES, "econometrics_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    print("=== REVISED ECONOMETRICS RESULTS (ZERO PANDEMIC LEAKAGE, OFFICIAL HUD TOTALS) ===")
    for k, v in results.items():
        if isinstance(v, dict) and "coefs" in v:
            r2_str = f"R2_within={v['r2_within']:.3f}" if "r2_within" in v else f"R2={v['r2']:.3f}"
            print(f"\n[{k}] N={v['n_obs']}, entities={v['n_entities']}, {r2_str}")
            for ck, cv in v["coefs"].items():
                stars = "***" if cv["p"] < 0.001 else "**" if cv["p"] < 0.01 else "*" if cv["p"] < 0.05 else ""
                print(f"  {ck:28s}: beta={cv['beta']:+.4f} (SE={cv['se']:.4f}, t={cv['t']:+.2f}, p={cv['p']:.4g}) {stars}")
        else:
            print(f"\n[{k}] {json.dumps(v, indent=2)}")


if __name__ == "__main__":
    main()
