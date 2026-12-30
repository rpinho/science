#!/usr/bin/env python3
"""
Render a clean warm-editorial 4:3 summary card for longevity_nutrition_rct_audit_2026
and quantize to lossless pal256 PNG (verifying png_bytes < 0.50 * sips Q85 JPG).
Zero em dashes; subtle bottom-right @rpinho_sci watermark.
"""

import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = BASE_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

BG = "#FAF6EE"
INK = "#1E242B"
MUTED = "#5A626A"
CRIMSON = "#B83227"
SLATE = "#2E6B5E"
AMBER = "#B56A1E"
GRID = "#E2DACB"
CARD_BG = "#F3ECE0"
HL_BG = "#F7E9E6"

rows = [
    (
        "LEVEL 3 (PRIMARY OUTCOME)\nProbiotic RCT (Women's Health 2024)\nVRS severity: 1.3 (0.6) vs 1.1 (0.7), n=67",
        0.030,
        0.213,
        "Recomputed t-test p = 0.213 (NULL)\nmin feasible t-test p = 0.089",
        True,
    ),
    (
        "LEVEL 2 (BASELINE)\nResveratrol OA RCT (Clin Interv Aging 2018)\nBaseline sex: 13/50 vs 10/42",
        0.030,
        1.000,
        "Recomputed Fisher p = 1.000 (NULL)",
        False,
    ),
    (
        "LEVEL 2 (BASELINE)\nAerobic Exercise RCT (Cardiovasc Interv 2020)\nBaseline smokers: 3/14 vs 3/18",
        0.030,
        1.000,
        "Recomputed Fisher p = 1.000 (NULL)",
        False,
    ),
]

fig, ax = plt.subplots(figsize=(12.8, 9.6), dpi=125)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

y_pos = np.array([2.2, 1.0, 0.0])

# Row bands
ax.axhspan(2.2 - 0.48, 2.2 + 0.48, color=HL_BG, zorder=0)
ax.axhspan(1.0 - 0.42, 1.0 + 0.42, color=CARD_BG, zorder=0)
ax.axhspan(0.0 - 0.42, 0.0 + 0.42, color=CARD_BG, zorder=0)

# Threshold line at p = 0.05
ax.axvline(0.05, color=CRIMSON, linestyle="--", linewidth=1.7, alpha=0.85, zorder=2)
ax.text(
    0.058, 2.64,
    "p = 0.05 cutoff\n(claimed < 0.05)",
    color=CRIMSON, fontsize=10, fontweight="bold", va="top", ha="left",
)

# Rounding bound marker on Level-3 row
ax.scatter([0.0895], [2.2], color=AMBER, marker="D", s=85, zorder=6, edgecolors=BG, linewidth=1.0)

for y, (lbl, p_rep, p_act, note, is_l3) in zip(y_pos, rows):
    ax.plot([p_rep, p_act], [y, y], color="#8E8678", linewidth=3.0 if is_l3 else 2.4, zorder=3)
    ax.scatter([p_rep], [y], color=CRIMSON, s=190 if is_l3 else 160, zorder=5, edgecolors=BG, linewidth=1.5)
    ax.scatter([p_act], [y], color=SLATE, s=210 if is_l3 else 185, zorder=5, edgecolors=BG, linewidth=1.5)

    ax.text(
        p_rep, y - 0.25, f"Printed p = {p_rep:.2f}",
        color=CRIMSON, fontsize=9.6, fontweight="bold", ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.16", facecolor=HL_BG if is_l3 else CARD_BG, edgecolor="none", alpha=0.92),
        zorder=6,
    )
    if p_act > 0.90:
        ax.text(
            p_act - 0.025, y + 0.16, note,
            color=SLATE, fontsize=10.5, fontweight="bold", ha="right", va="bottom",
            zorder=6,
        )
    else:
        ax.text(
            p_act + 0.032, y, note,
            color=SLATE, fontsize=10.5, fontweight="bold", ha="left", va="center",
            zorder=6,
        )

ax.set_yticks(y_pos)
ax.set_yticklabels([r[0] for r in rows], fontsize=10.4, color=INK, fontweight="bold")
ax.set_xlim(-0.04, 1.12)
ax.set_ylim(-0.62, 2.75)
ax.set_xlabel(
    "Two-sided p-value (closer to 0 = stronger evidence; > 0.05 = not statistically significant)",
    fontsize=10.5, color=MUTED, labelpad=10,
)
ax.set_xticks([0.0, 0.05, 0.25, 0.50, 0.75, 1.00])
ax.set_xticklabels(["0", "0.05", "0.25", "0.50", "0.75", "1.00"], fontsize=10, color=MUTED)
ax.grid(axis="x", color=GRID, linewidth=0.9, zorder=1)
for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)
ax.spines["left"].set_color("#C9BFA9")
ax.spines["bottom"].set_color("#C9BFA9")

leg_handles = [
    mpatches.Patch(color=CRIMSON, label="Printed p-value in paper (claimed p < 0.05)"),
    mpatches.Patch(color=SLATE, label="Recomputed two-sided p-value from paper's own numbers (non-significant)"),
    mpatches.Patch(color=AMBER, label="Min feasible t-test p after rounding (0.0895 across all 42 integer-grade combinations)"),
]
ax.legend(
    handles=leg_handles, loc="upper right", frameon=True,
    facecolor=BG, edgecolor=GRID, fontsize=9.2,
)

# Headline & Subtitle
fig.text(
    0.04, 0.948,
    "4,650 Nutrition, Supplement & Exercise RCT Articles Screened",
    fontsize=20.0, fontweight="bold", color=INK, ha="left", va="top",
)
fig.text(
    0.04, 0.903,
    "1 unretracted probiotic RCT prints an inconsistent primary t-test p-value (0.03 vs 0.21) | 9 more trials have Level-2 errors",
    fontsize=11.4, color=MUTED, ha="left", va="top",
)

# Bottom summary box for the other 7 Level-2 papers
box_text = (
    "7 Additional Verified Level-2 Reporting Discrepancies (Secondary / Subgroup / Baseline):\n"
    "  * 5 trials print odds/risk ratios outside their own 95% CIs (Probiotics, DHA/Omega-3, Fish oil, Zinc, Fasting)\n"
    "  * 1 Vitamin D breast cancer RCT prints 59/103 as 52.3% (actual: 57.3%)  |  "
    "1 Resistance training RCT prints transposed smoking cells (column sum 25, n = 16)"
)
fig.text(
    0.04, 0.125, box_text,
    fontsize=9.4, color=INK, ha="left", va="bottom",
    bbox=dict(boxstyle="round,pad=0.55", facecolor=CARD_BG, edgecolor="#D8CEBC", linewidth=1.0),
)

# Footnote & subtle bottom-right watermark
fig.text(
    0.04, 0.025,
    "Source: 4,650 PMC open-access RCT articles (2,424 Supplements, 1,401 Exercise, 713 Diet, 112 Longevity) + 3,006 ClinicalTrials.gov v2 trials (2018-2026).\n"
    "Zero retractions or errata on Crossref/PubMed (Dec 2026). Statistical reporting discrepancies only; no misconduct inferred.",
    fontsize=8.6, color=MUTED, ha="left", va="bottom",
)
fig.text(
    0.975, 0.020, "@rpinho_sci",
    fontsize=10, color="#8B8171", fontweight="bold", ha="right", va="bottom", alpha=0.85,
)

plt.subplots_adjust(left=0.335, right=0.96, top=0.845, bottom=0.255)

raw_png = FIG_DIR / "longevity_nutrition_rct_audit_card_raw.png"
pal_png = FIG_DIR / "longevity_nutrition_rct_audit_card_v1.png"
tmp_jpg = FIG_DIR / "_tmp_q85.jpg"
palette = FIG_DIR / "_palette.png"

fig.savefig(raw_png, dpi=125, facecolor=BG)
plt.close(fig)

subprocess.run(
    ["ffmpeg", "-y", "-i", str(raw_png), "-vf", "palettegen=max_colors=256:stats_mode=single", str(palette)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
subprocess.run(
    ["ffmpeg", "-y", "-i", str(raw_png), "-i", str(palette), "-lavfi", "paletteuse=dither=none", str(pal_png)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
subprocess.run(
    ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(raw_png), "--out", str(tmp_jpg)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

png_bytes = pal_png.stat().st_size
jpg_bytes = tmp_jpg.stat().st_size
ratio = png_bytes / jpg_bytes
print(f"pal256 PNG: {png_bytes:,} B | sips Q85 JPG: {jpg_bytes:,} B | ratio={ratio:.3f} (gate < 0.50: {'PASS' if ratio < 0.50 else 'FAIL'})")

for f in (raw_png, tmp_jpg, palette):
    if f.exists():
        f.unlink()
