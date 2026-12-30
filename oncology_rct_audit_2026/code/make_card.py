#!/usr/bin/env python3
"""
Render a clean warm-editorial 4:3 summary card for oncology_rct_audit_2026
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
    ("Liver cancer RCT (Sci Rep 2025)\n12-mo survival: 79/105 vs 74/105", 0.013, 0.535),
    ("Colorectal RCT (Langenbecks 2025)\nPain at rest 6 h: 1/28 vs 0/27", 0.029, 1.000),
    ("Colorectal RCT (Langenbecks 2025)\nPain on movement 48 h: 4/28 vs 1/27", 0.003, 0.352),
    ("Colorectal RCT (Langenbecks 2025)\nPain on movement 72 h: 4/28 vs 1/27", 0.005, 0.352),
    ("Colorectal RCT (Langenbecks 2025)\nPain at rest 24 h: 6/28 vs 2/27", 0.014, 0.252),
]

fig, ax = plt.subplots(figsize=(12.8, 9.6), dpi=125)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

y_pos = np.arange(len(rows))[::-1]

# Background alternating subtle bands
for i, y in enumerate(y_pos):
    if i % 2 == 0:
        ax.axhspan(y - 0.44, y + 0.44, color=CARD_BG, zorder=0)

# Threshold line at p = 0.05
ax.axvline(0.05, color=CRIMSON, linestyle="--", linewidth=1.6, alpha=0.85, zorder=2)
ax.text(
    0.056, len(rows) - 0.38,
    "p = 0.05 cutoff\n(claimed < 0.05)",
    color=CRIMSON, fontsize=10, fontweight="bold", va="top", ha="left",
)

# Dumbbell connectors and points
for y, (lbl, p_rep, p_act) in zip(y_pos, rows):
    ax.plot([p_rep, p_act], [y, y], color="#8E8678", linewidth=2.6, zorder=3)
    ax.scatter([p_rep], [y], color=CRIMSON, s=160, zorder=5, edgecolors=BG, linewidth=1.5)
    ax.scatter([p_act], [y], color=SLATE, s=190, zorder=5, edgecolors=BG, linewidth=1.5)
    # Annotations (cleanly above/beside bars, never overlapping connector or dashed line)
    ax.text(
        p_rep, y - 0.24, f"Claimed p={p_rep:.3f}",
        color=CRIMSON, fontsize=9.2, fontweight="bold", ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.15", facecolor=BG, edgecolor="none", alpha=0.88),
        zorder=6,
    )
    if p_act > 0.90:
        ax.text(
            p_act, y + 0.17, f"Actual Fisher p = {p_act:.3f} (NULL)",
            color=SLATE, fontsize=10.5, fontweight="bold", ha="right", va="bottom",
            zorder=6,
        )
    else:
        ax.text(
            p_act + 0.028, y, f"Actual Fisher p = {p_act:.3f} (NULL)",
            color=SLATE, fontsize=10.5, fontweight="bold", ha="left", va="center",
            zorder=6,
        )

ax.set_yticks(y_pos)
ax.set_yticklabels([r[0] for r in rows], fontsize=11, color=INK, fontweight="bold")
ax.set_xlim(-0.04, 1.18)
ax.set_ylim(-0.65, len(rows) - 0.25)
ax.set_xlabel("Two-sided p-value (closer to 0 = stronger evidence; > 0.05 = not statistically significant)", fontsize=10.5, color=MUTED, labelpad=10)
ax.set_xticks([0.0, 0.05, 0.25, 0.50, 0.75, 1.00])
ax.set_xticklabels(["0", "0.05", "0.25", "0.50", "0.75", "1.00"], fontsize=10, color=MUTED)
ax.grid(axis="x", color=GRID, linewidth=0.9, zorder=1)
for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)
ax.spines["left"].set_color("#C9BFA9")
ax.spines["bottom"].set_color("#C9BFA9")

# Legend
leg_handles = [
    mpatches.Patch(color=CRIMSON, label="Printed p-value in paper (claimed significant, p < 0.05)"),
    mpatches.Patch(color=SLATE, label="Recomputed exact Fisher p-value from paper's own counts (non-significant)"),
]
ax.legend(
    handles=leg_handles, loc="upper right", frameon=True,
    facecolor=BG, edgecolor=GRID, fontsize=9.8,
)

# Headline & Subtitle
fig.text(
    0.045, 0.945,
    "5,478 Cancer Trials Audited: 2 Unretracted RCTs Print Impossible p-Values",
    fontsize=18.5, fontweight="bold", color=INK, ha="left", va="top",
)
fig.text(
    0.045, 0.903,
    "Primary counts in both papers fail exact Fisher re-tests (p < 0.05 printed vs p = 0.25 to 1.00 actual) | 6 more papers have Level-2 errors",
    fontsize=11.3, color=MUTED, ha="left", va="top",
)

# Footnote & subtle bottom-right watermark
fig.text(
    0.045, 0.032,
    "Source: PubMed Central XML (2016-2026) & ClinicalTrials.gov v2. Both Level-3 RCTs are unretracted with 0 errata and 0 PubPeer comments (Dec 2026).\n"
    "Scope: Row-level significance reversals on printed 2x2 counts; other endpoints in both trials still favor treatment. Reporting errors only; no misconduct inferred.",
    fontsize=8.8, color=MUTED, ha="left", va="bottom",
)
fig.text(
    0.975, 0.020, "@rpinho_sci",
    fontsize=10, color="#8B8171", fontweight="bold", ha="right", va="bottom", alpha=0.85,
)

plt.subplots_adjust(left=0.31, right=0.96, top=0.855, bottom=0.14)

raw_png = FIG_DIR / "oncology_rct_audit_card_raw.png"
pal_png = FIG_DIR / "oncology_rct_audit_card_v2.png"
tmp_jpg = FIG_DIR / "_tmp_q85.jpg"
palette = FIG_DIR / "_palette.png"

fig.savefig(raw_png, dpi=125, facecolor=BG)
plt.close(fig)

# Quantize to 256-color indexed PNG (dither=none)
subprocess.run(
    ["ffmpeg", "-y", "-i", str(raw_png), "-vf", "palettegen=max_colors=256:stats_mode=single", str(palette)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
subprocess.run(
    ["ffmpeg", "-y", "-i", str(raw_png), "-i", str(palette), "-lavfi", "paletteuse=dither=none", str(pal_png)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
# Compare against sips Q85 JPG
subprocess.run(
    ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(raw_png), "--out", str(tmp_jpg)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

png_bytes = pal_png.stat().st_size
jpg_bytes = tmp_jpg.stat().st_size
ratio = png_bytes / jpg_bytes
print(f"pal256 PNG: {png_bytes:,} B | sips Q85 JPG: {jpg_bytes:,} B | ratio={ratio:.3f} (gate < 0.50: {'PASS' if ratio < 0.50 else 'FAIL'})")

# Cleanup temps
for f in (raw_png, tmp_jpg, palette):
    if f.exists():
        f.unlink()
