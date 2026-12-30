#!/usr/bin/env python3
"""Render 4:3 (1600x1200) Warm Editorial calibration summary card.
Reads all numbers dynamically from results/calibration_summary.json.
Zero em dashes, subtle @rpinho_sci bottom-right watermark.
"""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

BG = "#FAF6EE"
CARD = "#F3ECE0"
INK = "#1E1B18"
MUTED = "#6B6258"
GRID = "#DFD6C7"
TEAL = "#1C6E6B"
CORAL = "#C8523A"
NAVY = "#243B55"
GOLD = "#C88A2E"


def main():
    summary = json.loads((RESULTS / "calibration_summary.json").read_text())
    v1 = summary["test1_injection_recovery"]["v1_calibration_scanner"]
    v2 = summary["test1_injection_recovery"]["v2_remediated_dev_check"]
    t2 = summary["test2_blind_unflagged_fop"]

    fig = plt.figure(figsize=(16, 12), dpi=100, facecolor=BG)

    # Header band (100% dynamically derived from calibration_summary.json)
    l3 = t2["level3_conclusion_reversals"]
    uf = t2["level2_unanimous_table_flip"]
    asens = t2["level2_astra_sensitivity_excl_4_secondary"]
    afull = t2["level2_astra_full_material"]

    fig.text(0.055, 0.935, "CALIBRATION AUDIT: CLINICAL-TRIAL SCANNER", fontsize=14, fontweight="bold", color=TEAL, family="sans-serif")
    fig.text(
        0.055,
        0.885,
        f"{100*v1['recall']:.0f}% Recall (v1) -> {100*v2['recall']:.0f}% Recall (v2); {l3['k']}/{l3['n']} Missed Reversals",
        fontsize=25,
        fontweight="bold",
        color=INK,
        family="sans-serif",
    )
    fig.text(
        0.055,
        0.850,
        f"Test 1: {summary['test1_injection_recovery']['n_total']} real PMC XMLs ({summary['test1_injection_recovery']['n_mutated']} mutated + {summary['test1_injection_recovery']['n_controls']} controls)  |  Test 2: {t2['n_sampled']} blind unflagged papers ({t2['xml_tables_audited']} XML tables, dual cross-lab audit)",
        fontsize=13,
        color=MUTED,
        family="sans-serif",
    )

    # Top divider
    line = patches.Rectangle((0.055, 0.832), 0.89, 0.0025, transform=fig.transFigure, facecolor=GRID, edgecolor="none")
    fig.patches.append(line)

    # Left panel: Test 1 Injection-Recovery by Error Class (v1 vs v2)
    ax1 = fig.add_axes([0.16, 0.14, 0.32, 0.58], facecolor=BG)
    classes = [
        (f"Flipped 2x2\np-value (n={v1['by_class']['flipped_2x2_p']['n']})", "flipped_2x2_p"),
        (f"CI outside\nestimate (n={v1['by_class']['ci_outside_estimate']['n']})", "ci_outside_estimate"),
        (f"Impossible >100%\nor k/n (n={v1['by_class']['impossible_pct_or_kn']['n']})", "impossible_pct_or_kn"),
        (f"Flipped t-test /\nANOVA stress (n={v1['by_class']['flipped_ttest_anova_p']['n']})", "flipped_ttest_anova_p"),
        (f"Duplicated table\ncolumn (n={v1['by_class']['duplicated_table_column']['n']})", "duplicated_table_column"),
        (f"OVERALL\nRecall (n={summary['test1_injection_recovery']['n_mutated']})", None),
    ]
    labels = [c[0] for c in classes][::-1]
    v1_vals = [100 * (v1["by_class"][c[1]]["recall"] if c[1] else v1["recall"]) for c in classes][::-1]
    v2_vals = [100 * (v2["by_class"][c[1]]["recall"] if c[1] else v2["recall"]) for c in classes][::-1]

    y = list(range(len(labels)))
    h = 0.34
    bars1 = ax1.barh([yi + h / 2 for yi in y], v1_vals, height=h, color=CORAL, label=f"v1 Calibration ({100*v1['precision']:.0f}% Prec, {100*v1['f1']:.1f}% F1)")
    bars2 = ax1.barh([yi - h / 2 for yi in y], v2_vals, height=h, color=TEAL, label=f"v2 Dev Patch ({100*v2['precision']:.1f}% Prec*, {100*v2['f1']:.1f}% F1)")

    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=11, fontweight="bold", color=INK)
    ax1.set_xlim(0, 122)
    ax1.set_xlabel("Strict Matching-Detector Recall (%)", fontsize=11.5, fontweight="bold", color=INK)
    fig.text(0.055, 0.785, "TEST 1: SYNTHETIC XML MUTATION DIAGNOSTIC", fontsize=14, fontweight="bold", color=NAVY)
    ax1.grid(axis="x", color=GRID, linestyle="--", linewidth=0.9)
    ax1.set_axisbelow(True)
    for sp in ("top", "right"):
        ax1.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax1.spines[sp].set_color(MUTED)

    for b, val in zip(bars1, v1_vals):
        ax1.text(val + 2.0, b.get_y() + b.get_height() / 2, f"{val:.0f}%", va="center", ha="left", fontsize=10.5, fontweight="bold", color=CORAL)
    for b, val in zip(bars2, v2_vals):
        ax1.text(val + 2.0, b.get_y() + b.get_height() / 2, f"{val:.0f}%", va="center", ha="left", fontsize=10.5, fontweight="bold", color=TEAL)

    ax1.legend(loc="lower left", bbox_to_anchor=(-0.34, 1.01), ncol=1, frameon=True, facecolor=CARD, edgecolor=GRID, fontsize=10)

    # Right-top panel: KPI Boxes for Test 2 Blind Unflagged Audit (dynamically populated)
    ax2 = fig.add_axes([0.55, 0.45, 0.40, 0.31], facecolor=BG)
    ax2.axis("off")
    ax2.text(0.0, 1.08, f"TEST 2: FALSE OMISSION PROPORTION (N = {t2['n_sampled']})", fontsize=14, fontweight="bold", color=NAVY)
    ax2.text(0.0, 0.96, f"Seed = {t2['seed']}  |  {t2['xml_tables_audited']} XML tables  |  {t2['xml_rows_audited']:,} rows audited", fontsize=11, color=MUTED)

    kpis = [
        (f"{l3['k']} / {l3['n']}", "Missed Level-3 Reversals", f"FOP = {l3['rate_pct']:.1f}% (95% CI: {l3['exact_95ci_pct'][0]:.1f}%-{l3['exact_95ci_pct'][1]:.1f}%)", TEAL),
        (f"{uf['k']} / {uf['n']}", "Unanimous Table-Flip Miss", f"FOP = {uf['rate_pct']:.1f}% (95% CI: {uf['exact_95ci_pct'][0]:.1f}%-{uf['exact_95ci_pct'][1]:.1f}%)", GOLD),
        (f"{asens['k']}-{afull['k']} / {afull['n']}", "Astra Material Level-2 Misses", f"FOP = {asens['rate_pct']:.0f}%-{afull['rate_pct']:.0f}% (95% CI: {asens['exact_95ci_pct'][0]:.1f}%-{afull['exact_95ci_pct'][1]:.1f}%)", CORAL),
    ]
    for idx, (big, title, sub, col) in enumerate(kpis):
        y0 = 0.62 - idx * 0.31
        rect = patches.FancyBboxPatch((0.0, y0), 0.98, 0.25, boxstyle="round,pad=0.02,rounding_size=0.03", facecolor=CARD, edgecolor=GRID, linewidth=1.2)
        ax2.add_patch(rect)
        accent = patches.Rectangle((0.0, y0), 0.022, 0.25, facecolor=col, edgecolor="none")
        ax2.add_patch(accent)
        ax2.text(0.055, y0 + 0.125, big, fontsize=19, fontweight="bold", color=col, va="center")
        ax2.text(0.35, y0 + 0.16, title, fontsize=11.5, fontweight="bold", color=INK, va="center")
        ax2.text(0.35, y0 + 0.065, sub, fontsize=10, color=MUTED, va="center")

    # Right-bottom panel: Test 2 Exact Clopper-Pearson FOP CIs (no population extrapolation)
    ax3 = fig.add_axes([0.66, 0.14, 0.29, 0.24], facecolor=BG)
    rows_fop = [
        (f"Level-3 Reversal\n({l3['k']} / {l3['n']})", l3, NAVY),
        (f"Unanimous Table Flip\n({uf['k']} / {uf['n']})", uf, TEAL),
        (f"Astra Sensitivity\n({asens['k']} / {asens['n']})", asens, GOLD),
        (f"Astra Full L2\n({afull['k']} / {afull['n']})", afull, CORAL),
    ][::-1]

    fop_labels = [r[0] for r in rows_fop]
    fop_vals = [r[1]["rate_pct"] for r in rows_fop]
    fop_lo = [r[1]["exact_95ci_pct"][0] for r in rows_fop]
    fop_hi = [r[1]["exact_95ci_pct"][1] for r in rows_fop]
    cols = [r[2] for r in rows_fop]

    y3 = list(range(len(fop_labels)))
    ax3.barh(y3, fop_vals, height=0.55, color=cols, alpha=0.88)
    xerr_lo = [v - l for v, l in zip(fop_vals, fop_lo)]
    xerr_hi = [h_ - v for v, h_ in zip(fop_vals, fop_hi)]
    ax3.errorbar(fop_vals, y3, xerr=[xerr_lo, xerr_hi], fmt="none", ecolor=INK, elinewidth=1.6, capsize=4)

    for yi, v, hi in zip(y3, fop_vals, fop_hi):
        ax3.text(hi + 0.9, yi, f"{v:.1f}%", va="center", ha="left", fontsize=11, fontweight="bold", color=INK)

    ax3.set_yticks(y3)
    ax3.set_yticklabels(fop_labels, fontsize=10, fontweight="bold", color=INK)
    ax3.set_xlim(0, 44)
    ax3.set_xlabel("False Omission Proportion (%, 95% CI)", fontsize=10.5, fontweight="bold", color=INK)
    ax3.set_title(f"TEST 2: UNFLAGGED SAMPLE FOP (N = {t2['n_sampled']})", fontsize=12, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax3.grid(axis="x", color=GRID, linestyle="--", linewidth=0.9)
    ax3.set_axisbelow(True)
    for sp in ("top", "right"):
        ax3.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax3.spines[sp].set_color(MUTED)

    # Footer + @rpinho_sci bottom-right watermark
    fig.text(0.055, 0.042, f"*v2 flagged {v2['fp']}/{summary['test1_injection_recovery']['n_controls']} untouched control(s); see results/test2_reconciliation_ledger.json and HUMAN_SPOTCHECK.md.", fontsize=10.5, color=MUTED)
    fig.text(0.945, 0.042, "@rpinho_sci", fontsize=12, fontweight="bold", color=MUTED, ha="right", alpha=0.85)

    raw_png = FIGURES / "calibration_card_v1_raw.png"
    plt.savefig(raw_png, dpi=100, facecolor=BG)
    plt.close(fig)
    print(f"Saved raw card: {raw_png}")


if __name__ == "__main__":
    main()
