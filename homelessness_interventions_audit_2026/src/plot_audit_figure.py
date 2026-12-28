#!/usr/bin/env python3
"""
Render 4-panel warm-white Nature-style summary figure (Post-Court Revised Edition)
using official HUD national totals (results/national_hud_totals_2007_2025.csv)
and revised econometrics (results/econometrics_results.json).
Strict zero em dashes. Subtle @rpinho_sci bottom-right watermark.
"""
import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)


def main():
    nat = pd.read_csv(os.path.join(RES, "national_hud_totals_2007_2025.csv")).sort_values("year")
    nat["nonvet_overall"] = nat["overall_homeless"] - nat["veterans_total"]
    nat["nonvet_unsheltered"] = nat["unsheltered"] - nat["veterans_unsheltered"]

    with open(os.path.join(RES, "econometrics_results.json")) as f:
        econ = json.load(f)

    BG = "#FAF9F6"
    CARD = "#FFFFFF"
    INK = "#111827"
    MUTED = "#4B5563"
    GRID = "#E5E7EB"
    NAVY = "#1D4ED8"
    CRIMSON = "#DC2626"
    TEAL = "#0F766E"
    AMBER = "#D97706"
    SLATE = "#64748B"

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
    })

    fig = plt.figure(figsize=(16.0, 10.8), dpi=180)
    fig.patch.set_facecolor(BG)
    gs = fig.add_gridspec(2, 2, left=0.155, right=0.975, top=0.875, bottom=0.075, wspace=0.33, hspace=0.34)
    axes = np.array([
        [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])],
        [fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]
    ])

    fig.text(
        0.03, 0.945,
        "Does Homelessness Spending Work? Macro Panel Evidence vs. Randomized Controlled Trials",
        fontsize=17, fontweight="bold", color=INK
    )
    fig.text(
        0.03, 0.912,
        "Official HUD PIT/HIC (408 US CoCs & 51 State Panels, 2007-2025), USAspending CoC Grants, HUD FMR, and 5 Primary RCTs (6,037 Units)",
        fontsize=10.6, color=MUTED
    )

    # =========================================================================
    # PANEL A: Macro Paradox (Official HUD National Totals, 2007-2025)
    # =========================================================================
    ax = axes[0, 0]
    ax.set_facecolor(CARD)
    ax.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)

    nat_valid = nat[nat["year"] != 2021].copy()
    ax.axvspan(2020.6, 2021.4, color="#FEF3C7", alpha=0.85, zorder=1)
    ax.text(2021, 515, "2021 COVID\nPIT gap", fontsize=7.6, color="#92400E", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF3C7", edgecolor="#F59E0B", lw=0.6))

    ax.plot(nat_valid["year"], nat_valid["overall_homeless"] / 1e3, color=INK, lw=2.5, marker="o", ms=3.8, label="Overall Homeless (PIT)")
    ax.plot(nat_valid["year"], nat_valid["unsheltered"] / 1e3, color=CRIMSON, lw=2.2, marker="s", ms=3.5, label="Unsheltered Homeless (PIT)")
    ax.plot(nat["year"], nat["beds_psh"] / 1e3, color=TEAL, lw=2.3, linestyle="--", marker="^", ms=3.5, label="PSH Beds (HIC, +116%)")
    rrh_sub = nat[nat["year"] >= 2013]
    ax.plot(rrh_sub["year"], rrh_sub["beds_rrh"] / 1e3, color=NAVY, lw=2.0, linestyle=":", marker="d", ms=3.5, label="RRH Beds (HIC, +709%)")

    ax.annotate("746k", (2025, 745.7), xytext=(4, 2), textcoords="offset points", fontsize=8.5, fontweight="bold", color=INK)
    ax.annotate("408k", (2025, 408.2), xytext=(4, 0), textcoords="offset points", fontsize=8.5, fontweight="bold", color=TEAL)
    ax.annotate("266k", (2025, 266.3), xytext=(4, -2), textcoords="offset points", fontsize=8.5, fontweight="bold", color=CRIMSON)
    ax.annotate("161k", (2025, 160.5), xytext=(4, -2), textcoords="offset points", fontsize=8.5, fontweight="bold", color=NAVY)

    ax.set_title("A. Macro Paradox: Permanent Beds Doubled, Homelessness Rebounded", fontsize=10.4, fontweight="bold", loc="left", pad=10)
    ax.set_ylabel("People / Year-Round Beds (Thousands)", fontsize=9.5, color=MUTED)
    ax.set_xlim(2006.5, 2026.7)
    ax.set_ylim(0, 845)
    ax.xaxis.set_major_locator(mticker.MultipleLocator(3))
    ax.legend(loc="upper left", frameon=True, facecolor=CARD, edgecolor=GRID, fontsize=8.2, ncol=2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # =========================================================================
    # PANEL B: Veteran vs. Non-Veteran Descriptive Contrast (2011-2025)
    # =========================================================================
    ax = axes[0, 1]
    ax.set_facecolor(CARD)
    ax.grid(True, axis="y", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)

    sub = nat[(nat["year"] >= 2011) & (nat["year"] != 2021)].copy()
    v0 = float(sub.loc[sub["year"] == 2011, "veterans_total"].iloc[0])
    vu0 = float(sub.loc[sub["year"] == 2011, "veterans_unsheltered"].iloc[0])
    nv0 = float(sub.loc[sub["year"] == 2011, "nonvet_overall"].iloc[0])
    nvu0 = float(sub.loc[sub["year"] == 2011, "nonvet_unsheltered"].iloc[0])

    ax.axhline(100, color=SLATE, lw=1.0, linestyle="--", alpha=0.7)
    ax.plot(sub["year"], sub["nonvet_overall"] / nv0 * 100, color=CRIMSON, lw=2.4, marker="o", ms=3.8, label="Non-Veteran Overall (+27.7%)")
    ax.plot(sub["year"], sub["nonvet_unsheltered"] / nvu0 * 100, color=AMBER, lw=2.0, linestyle="--", marker="s", ms=3.4, label="Non-Veteran Unsheltered (+22.7%)")
    ax.plot(sub["year"], sub["veterans_total"] / v0 * 100, color=TEAL, lw=2.6, marker="^", ms=4.2, label="Veteran Overall (-50.4%; -55.7% vs 2009)")
    ax.plot(sub["year"], sub["veterans_unsheltered"] / vu0 * 100, color=NAVY, lw=2.0, linestyle=":", marker="d", ms=3.5, label="Veteran Unsheltered (-46.8%)")

    box_txt = (
        "2025 PSH Beds-to-PIT Ratio (Descriptive):\n"
        "  Veterans (HUD-VASH): 3.51 : 1\n"
        "  Non-Veterans: 0.41 : 1  (8.5x tighter)"
    )
    ax.text(
        2011.4, 32, box_txt, fontsize=8.3, color=INK,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#F0FDFA", edgecolor=TEAL, linewidth=1.0)
    )

    ax.set_title("B. Veteran vs. Non-Veteran Descriptive Contrast (2011 = 100)", fontsize=10.4, fontweight="bold", loc="left", pad=10)
    ax.set_ylabel("Index (2011 Official HUD Total = 100)", fontsize=9.5, color=MUTED)
    ax.set_xlim(2010.6, 2025.8)
    ax.set_ylim(25, 148)
    ax.xaxis.set_major_locator(mticker.MultipleLocator(2))
    ax.legend(loc="upper left", frameon=True, facecolor=CARD, edgecolor=GRID, fontsize=8.1)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # =========================================================================
    # PANEL C: Econometric Forest Plot (Naive OLS vs Two-Way Fixed Effects)
    # =========================================================================
    ax = axes[1, 0]
    ax.set_facecolor(CARD)
    ax.grid(True, axis="x", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)

    rows_c = [
        ("State CoC Spend/Cap\n(Naive OLS)", econ["state_naive_spend_only"]["coefs"]["ln_coc_spend_pc"], CRIMSON),
        ("State CoC Spend/Cap\n(State + Yr FE, ctrl)", econ["state_twfe_13_24_overall"]["coefs"]["ln_coc_spend_pc"], AMBER),
        ("CoC ES Beds -> Overall\n(Naive OLS)", econ["coc_naive_overall_psh_es"]["coefs"]["ln_beds_es"], CRIMSON),
        ("CoC ES Beds -> Overall\n(CoC + Yr FE)", econ["coc_twfe_overall_psh_es"]["coefs"]["ln_beds_es"], AMBER),
        ("CoC PSH Beds -> Overall\n(Naive OLS)", econ["coc_naive_overall_psh_es"]["coefs"]["ln_beds_psh"], CRIMSON),
        ("CoC PSH Beds -> Overall\n(CoC + Yr FE)", econ["coc_twfe_overall_psh_es"]["coefs"]["ln_beds_psh"], TEAL),
        ("CoC Lagged PSH -> Unsh.\n(CoC + Yr FE)", econ["coc_twfe_lagged_unsheltered"]["coefs"]["L1_ln_beds_psh"], TEAL),
        ("State 2-BR FMR -> Unsh.\n(Naive OLS, ctrl)", econ["state_naive_unsheltered_spend_rent_vac"]["coefs"]["ln_fmr_p75"], NAVY),
        ("State 2-BR FMR -> Unsh.\n(2007-24 State+Yr FE)", econ["state_twfe_07_24_rent_unsheltered"]["coefs"]["ln_fmr_p75"], NAVY),
    ]

    y_pos = np.arange(len(rows_c))[::-1]
    ax.axvline(0, color=INK, lw=1.0, linestyle="--", alpha=0.8)
    for y, (lbl, c, col) in zip(y_pos, rows_c):
        b = c["beta"]
        se = c["se"]
        ci = 1.96 * se
        ax.errorbar(b, y, xerr=ci, fmt="o", color=col, ecolor=col, elinewidth=2.0, capsize=3.5, ms=6.2, zorder=3)
        p = c["p"]
        sig = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else " ns"
        ax.text(b + ci + 0.03, y, f"{b:+.2f}{sig}", va="center", ha="left", fontsize=8.0, fontweight="bold", color=col)

    ax.set_yticks(y_pos)
    ax.set_yticklabels([r[0] for r in rows_c], fontsize=8.2, color=INK)
    ax.set_xlabel("Log / Log1p Coefficient (Beta with 95% Clustered CI)", fontsize=9.3, color=MUTED)
    ax.set_xlim(-0.25, 2.22)
    ax.set_title("C. Panel Econometrics: Naive Confounding vs. Two-Way FE", fontsize=10.4, fontweight="bold", loc="left", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # =========================================================================
    # PANEL D: Primary Peer-Reviewed RCT Evidence & CA HDIS Exits
    # =========================================================================
    ax = axes[1, 1]
    ax.set_facecolor(CARD)
    ax.grid(True, axis="x", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)

    rct_labels = [
        "At Home/Chez Soi HN\n(N=950, 24m % time housed)",
        "Santa Clara Welcome Home\n(N=423, % placed in housing)",
        "Denver SIB RCT\n(N=724, 3-yr cond. retention)",
        "CA Auditor HDIS Exits\n(Perm. vs Interim -> Perm.)"
    ]
    treat_vals = [71.0, 86.0, 77.0, 84.0]
    ctrl_vals = [29.0, 36.0, np.nan, 13.0]
    notes = [
        "69% cost offset (net Can$6.3k/yr)",
        "Psych ED -38%, Shelter -70%; Jail ns",
        "$6,876/yr offset (~50%), Jail -27%",
        "86% of CA placements go to Interim"
    ]

    y = np.arange(len(rct_labels))[::-1]
    h = 0.34
    ax.barh(y + h / 2, treat_vals, height=h, color=TEAL, label="Permanent Housing / Housing First", zorder=3)
    for yi, cv in zip(y, ctrl_vals):
        if not np.isnan(cv):
            ax.barh(yi - h / 2, cv, height=h, color="#CBD5E1", edgecolor="#94A3B8", label="Usual Care / Interim Shelter" if yi == y[0] else "", zorder=3)
        else:
            ax.text(2.5, yi - h / 2, "Control: +127 shelter visits/person (-40% in PSH)", va="center", ha="left", fontsize=7.5, color=MUTED, style="italic")

    for yi, tv, cv, note in zip(y, treat_vals, ctrl_vals, notes):
        ax.text(tv + 1.5, yi + h / 2, f"{tv:.0f}%", va="center", ha="left", fontsize=8.5, fontweight="bold", color=TEAL)
        if not np.isnan(cv):
            ax.text(cv + 1.5, yi - h / 2, f"{cv:.0f}%", va="center", ha="left", fontsize=8.3, color=MUTED)
        ax.text(102, yi, note, va="center", ha="left", fontsize=7.5, color=INK,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#F8FAFC", edgecolor=GRID, lw=0.7))

    ax.set_yticks(y)
    ax.set_yticklabels(rct_labels, fontsize=8.2, color=INK)
    ax.set_xlabel("Share Housed / Retained / Exited to Permanent Housing (%)", fontsize=9.3, color=MUTED)
    ax.set_xlim(0, 185)
    ax.set_ylim(-0.65, 3.85)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_title("D. Causal RCT Evidence: Permanent Housing vs. Usual Care", fontsize=10.4, fontweight="bold", loc="left", pad=10)
    ax.legend(loc="upper right", frameon=True, facecolor=CARD, edgecolor=GRID, fontsize=8.0, ncol=2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.text(
        0.03, 0.022,
        "Sources: HUD AHAR PIT/HIC (2007-2025), USAspending (CFDA 14.267), HUD FMR, Census PopEst/HVS, CA State Auditor 2023-102.1, Aubry 2016, Latimer 2019/2020, Gubits 2018, Raven 2020, Cunningham 2021.",
        fontsize=7.8, color=MUTED
    )
    fig.text(0.975, 0.022, "@rpinho_sci", fontsize=9.2, fontweight="bold", color="#64748B", ha="right")

    raw_png = os.path.join(ASSETS, "homelessness_interventions_audit_v1_raw.png")
    fig.savefig(raw_png, dpi=180, facecolor=BG)
    plt.close(fig)
    print("Saved raw PNG:", raw_png)


if __name__ == "__main__":
    main()
