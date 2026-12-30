#!/usr/bin/env python3
"""
Render a clean warm-editorial 4:3 summary card for respiratory_sepsis_rct_audit_2026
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
GRID = "#E2DACB"
CARD_BG = "#F3ECE0"

rows = [
    ("Chronic Respiratory Failure RCT (Eur J Med Res 2025)\nTotal clinical efficacy: 15/21 vs 20/24", 0.000, 0.476, "Printed p=0.000"),
    ("ICU ARDS Ventilation RCT (World J Surg 2025)\n28-day mortality: 12/62 vs 20/62", 0.042, 0.150, "Printed p=0.042"),
    ("ICU ARDS Ventilation RCT (World J Surg 2025)\nVentilator-associated pneumonia: 9/62 vs 16/62", 0.038, 0.179, "Printed p=0.038"),
    ("ICU ARDS Ventilation RCT (World J Surg 2025)\nWeaning success rate: 53/62 vs 46/62 (Table 7)", 0.032, 0.179, "Printed p=0.032"),
    ("ICU ARDS Ventilation RCT (World J Surg 2025)\nTracheotomy rate: 15/62 vs 21/62 (Table 7)", 0.048, 0.323, "Printed p=0.048"),
]

fig, ax = plt.subplots(figsize=(12.8, 9.6), dpi=125)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

y_pos = np.arange(len(rows))[::-1]

for i, y in enumerate(y_pos):
    if i % 2 == 0:
        ax.axhspan(y - 0.44, y + 0.44, color=CARD_BG, zorder=0)

ax.axvline(0.05, color=CRIMSON, linestyle="--", linewidth=1.6, alpha=0.85, zorder=2)
ax.text(
    0.056, len(rows) - 0.36,
    "p = 0.05 cutoff\n(claimed < 0.05)",
    color=CRIMSON, fontsize=10, fontweight="bold", va="top", ha="left",
)

for y, (lbl, p_rep, p_act, rep_txt) in zip(y_pos, rows):
    ax.plot([p_rep, p_act], [y, y], color="#8E8678", linewidth=2.6, zorder=3)
    ax.scatter([p_rep], [y], color=CRIMSON, s=160, zorder=5, edgecolors=BG, linewidth=1.5)
    ax.scatter([p_act], [y], color=SLATE, s=190, zorder=5, edgecolors=BG, linewidth=1.5)
    ax.text(
        max(p_rep, 0.002), y - 0.23, rep_txt,
        color=CRIMSON, fontsize=9.2, fontweight="bold", ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.14", facecolor=BG, edgecolor="none", alpha=0.90),
        zorder=6,
    )
    ax.text(
        p_act + 0.018, y, f"Recomputed Fisher p = {p_act:.3f} (n.s.)",
        color=SLATE, fontsize=10.2, fontweight="bold", ha="left", va="center",
        zorder=6,
    )

ax.set_yticks(y_pos)
ax.set_yticklabels([r[0] for r in rows], fontsize=10.6, color=INK, fontweight="bold")
ax.set_xlim(-0.025, 0.78)
ax.set_ylim(-0.65, len(rows) - 0.20)
ax.set_xlabel("Two-sided p-value (closer to 0 = stronger evidence; > 0.05 = not statistically significant)", fontsize=10.5, color=MUTED, labelpad=10)
ax.set_xticks([0.0, 0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65])
ax.set_xticklabels(["0", "0.05", "0.15", "0.25", "0.35", "0.45", "0.55", "0.65"], fontsize=10, color=MUTED)
ax.grid(axis="x", color=GRID, linewidth=0.9, zorder=1)
for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)
ax.spines["left"].set_color("#C9BFA9")
ax.spines["bottom"].set_color("#C9BFA9")

leg_handles = [
    mpatches.Patch(color=CRIMSON, label="Printed p-value in paper (claimed significant, p < 0.05)"),
    mpatches.Patch(color=SLATE, label="Recomputed exact Fisher p-value from paper's own counts (non-significant)"),
]
ax.legend(
    handles=leg_handles, loc="upper right", frameon=True,
    facecolor=BG, edgecolor=GRID, fontsize=9.8,
)

fig.text(
    0.045, 0.948,
    "4,226 Respiratory, Sepsis & Infectious Disease Trial Reports Audited:\n2 Unretracted RCTs Have Non-Reproducible Headline p-Values",
    fontsize=14.6, fontweight="bold", color=INK, ha="left", va="top",
)
fig.text(
    0.045, 0.880,
    "2,547 indexed RCTs | Abstract-highlighted outcomes fail Fisher re-tests (p < 0.05 printed vs p = 0.15-0.48) | 14 Level-2 reports",
    fontsize=10.6, color=MUTED, ha="left", va="top",
)

fig.text(
    0.045, 0.032,
    "Source: PubMed Central XML (2018-2026, non-COVID/non-vaccine) & 125 evaluable ClinicalTrials.gov v2 records (1,500 NCT-linked reports queried). 0 retractions/errata/PubPeer notes (Dec 2026).\n"
    "Scope: Row-level significance reversals on printed 2x2 counts; other endpoints in both trials still favor treatment. Reporting errors only; no misconduct inferred.",
    fontsize=8.3, color=MUTED, ha="left", va="bottom",
)
fig.text(
    0.975, 0.020, "@rpinho_sci",
    fontsize=10, color="#8B8171", fontweight="bold", ha="right", va="bottom", alpha=0.85,
)

plt.subplots_adjust(left=0.35, right=0.96, top=0.835, bottom=0.14)

raw_png = FIG_DIR / "respiratory_sepsis_rct_audit_card_raw.png"
pal_png = FIG_DIR / "respiratory_sepsis_rct_audit_card_v1.png"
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
