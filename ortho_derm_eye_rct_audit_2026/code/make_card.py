#!/usr/bin/env python3
"""
Render a clean warm-editorial 4:3 summary card for ortho_derm_eye_rct_audit_2026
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
AMBER = "#B5651D"
GRID = "#E2DACB"
CARD_BG = "#F3ECE0"
BORDER = "#D4C9B5"

acl_rows = [
    ("Single-leg hop distance\n88.14 ± 9.64 vs 88.13 ± 9.27", 0.017, 0.998),
    ("Balance: posteromedial reach\n134.89 ± 20.12 vs 132.57 ± 20.51", 0.012, 0.801),
    ("Balance: anterior reach\n134.95 ± 12.54 vs 132.62 ± 19.43", 0.005, 0.754),
    ("Single-leg hop time\n127.05 ± 22.48 vs 134.68 ± 24.75", 0.024, 0.480),
]

fig = plt.figure(figsize=(12.8, 9.6), dpi=125)
fig.patch.set_facecolor(BG)

# Top panel: ACL Rehab RCT dumbbell chart
ax = fig.add_axes([0.31, 0.345, 0.645, 0.47])
ax.set_facecolor(BG)

y_pos = np.arange(len(acl_rows))[::-1]
for i, y in enumerate(y_pos):
    if i % 2 == 0:
        ax.axhspan(y - 0.43, y + 0.43, color=CARD_BG, zorder=0)

ax.axvline(0.05, color=CRIMSON, linestyle="--", linewidth=1.6, alpha=0.85, zorder=2)
ax.text(
    0.058, len(acl_rows) - 0.36,
    "p = 0.05 cutoff\n(all 4 printed < 0.05)",
    color=CRIMSON, fontsize=9.8, fontweight="bold", va="top", ha="left",
)

for y, (lbl, p_rep, p_act) in zip(y_pos, acl_rows):
    ax.plot([p_rep, p_act], [y, y], color="#8E8678", linewidth=2.6, zorder=3)
    ax.scatter([p_rep], [y], color=CRIMSON, s=155, zorder=5, edgecolors=BG, linewidth=1.5)
    ax.scatter([p_act], [y], color=SLATE, s=185, zorder=5, edgecolors=BG, linewidth=1.5)
    ax.text(
        p_rep, y - 0.24, f"Printed p={p_rep:.3f}",
        color=CRIMSON, fontsize=9.0, fontweight="bold", ha="left", va="top",
        bbox=dict(boxstyle="round,pad=0.14", facecolor=BG, edgecolor="none", alpha=0.9),
        zorder=6,
    )
    if p_act > 0.90:
        ax.text(
            p_act, y + 0.18, f"Actual t-test p = {p_act:.3f} (NULL)",
            color=SLATE, fontsize=10.3, fontweight="bold", ha="right", va="bottom",
            zorder=6,
        )
    else:
        ax.text(
            p_act + 0.025, y, f"Actual t-test p = {p_act:.3f} (NULL)",
            color=SLATE, fontsize=10.3, fontweight="bold", ha="left", va="center",
            zorder=6,
        )

ax.set_yticks(y_pos)
ax.set_yticklabels([r[0] for r in acl_rows], fontsize=10.6, color=INK, fontweight="bold")
ax.set_xlim(-0.04, 1.18)
ax.set_ylim(-0.62, len(acl_rows) - 0.22)
ax.set_xlabel("Two-sided Student t-test p-value (df = 18; > 0.05 = not statistically significant)", fontsize=10.2, color=MUTED, labelpad=8)
ax.set_xticks([0.0, 0.05, 0.25, 0.50, 0.75, 1.00])
ax.set_xticklabels(["0", "0.05", "0.25", "0.50", "0.75", "1.00"], fontsize=9.8, color=MUTED)
ax.grid(axis="x", color=GRID, linewidth=0.9, zorder=1)
for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)
ax.spines["left"].set_color("#C9BFA9")
ax.spines["bottom"].set_color("#C9BFA9")

ax.set_title(
    "Level-3 Case 1: ACL Rehab RCT (BMC Musculoskelet Disord 2023, n=10 vs n=10, Table 2)",
    loc="left", fontsize=11.5, fontweight="bold", color=INK, pad=10,
)

leg_handles = [
    mpatches.Patch(color=CRIMSON, label="Printed p-value (claimed significant, independent t-test)"),
    mpatches.Patch(color=SLATE, label="Recomputed Student t-test p-value from printed mean ± SD"),
]
ax.legend(
    handles=leg_handles, loc="lower right", frameon=True,
    facecolor=BG, edgecolor=GRID, fontsize=9.3,
)

# Bottom panel: Hip Arthroplasty RCT Level-3 arithmetic contradiction box
ax2 = fig.add_axes([0.045, 0.115, 0.91, 0.165])
ax2.set_facecolor(CARD_BG)
ax2.set_xlim(0, 1)
ax2.set_ylim(0, 1)
ax2.set_xticks([])
ax2.set_yticks([])
for spine in ax2.spines.values():
    spine.set_color(BORDER)
    spine.set_linewidth(1.2)

ax2.text(
    0.018, 0.85,
    "Level-3 Case 2: Total Hip Arthroplasty 10-Yr RCT (Int Orthop 2024, n=20 vs n=18, Table 2 Primary Bone Density)",
    fontsize=11.2, fontweight="bold", color=INK, va="top", ha="left",
)
ax2.text(
    0.018, 0.56,
    "Zone 2 (6 yr):  Std -11.3 ± 6.1% vs 3D +11.2 ± 6.3%  |  Printed diff: -0.1% (p = 0.615)  vs  Actual 3D - Std: +22.5% (t-test p = 2.9e-13*)",
    fontsize=9.1, color=CRIMSON, fontweight="bold", va="top", ha="left",
)
ax2.text(
    0.018, 0.32,
    "Zone 4 (10 yr): Std  -4.1 ± 7.3% vs 3D  +9.9 ± 7.3%  |  Printed diff: -5.8% (p = 0.187)  vs  Actual 3D - Std: +14.0% (t-test p = 9.4e-7*)",
    fontsize=9.1, color=CRIMSON, fontweight="bold", va="top", ha="left",
)
ax2.text(
    0.018, 0.08,
    "*Assuming SD. Even if both 3D means omitted a minus sign (-11.2, -9.9), Zone 4 flips to p = 0.0195 (significant). Combined 10-yr BMD still favors 3D (-17.7% vs -5.7%).",
    fontsize=8.9, color=MUTED, va="bottom", ha="left",
)

# Headline & Subtitle
fig.text(
    0.045, 0.952,
    "4,314 Ortho, Derm & Eye Trials Audited: 2 Unretracted RCTs Fail Primary Checks",
    fontsize=18.2, fontweight="bold", color=INK, ha="left", va="top",
)
fig.text(
    0.045, 0.908,
    "4 ACL rehab endpoints print p < 0.025 (actual t-test p = 0.48 to 1.00) | Hip implant RCT prints impossible primary diffs | 6 Level-2 papers",
    fontsize=11.1, color=MUTED, ha="left", va="top",
)

# Footnote & subtle bottom-right watermark
fig.text(
    0.045, 0.030,
    "Source: PubMed Central JATS XML (2018-2026; 2,925 ortho, 812 eye, 577 derm) & ClinicalTrials.gov v2 (1,199 trials). 0 retractions/errata on Crossref & PubMed (PubPeer unresolved).\n"
    "Scope: Primary table-row contradictions only; other endpoints in both trials still favor treatment. Reporting/arithmetic errors only; no misconduct inferred.",
    fontsize=8.5, color=MUTED, ha="left", va="bottom",
)
fig.text(
    0.975, 0.018, "@rpinho_sci",
    fontsize=10, color="#8B8171", fontweight="bold", ha="right", va="bottom", alpha=0.85,
)

raw_png = FIG_DIR / "ortho_derm_eye_rct_audit_card_raw.png"
pal_png = FIG_DIR / "ortho_derm_eye_rct_audit_card_v1.png"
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
