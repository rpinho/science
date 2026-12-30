#!/usr/bin/env python3
"""
Render clean warm cream-paper editorial summary card (4:3, pal256 PNG)
for cardio-autoimmune-rct-audit-2026 with subtle @rpinho_sci bottom-right watermark
and zero em dashes.
"""
import subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE = Path(__file__).resolve().parent.parent
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(exist_ok=True)
RAW_PNG = FIG_DIR / "cardio_autoimmune_rct_audit_card_raw.png"
OUT_PNG = FIG_DIR / "cardio_autoimmune_rct_audit_card_v1.png"
TMP_JPG = FIG_DIR / "_tmp_q85.jpg"

BG = "#FAF7F2"
INK = "#1E1B18"
MUTED = "#5C544D"
RED = "#B8332A"
TEAL = "#1F6E6C"
RULE = "#DDD5C8"
CARD_BG = "#FFFFFF"

fig, ax = plt.subplots(figsize=(12, 9), dpi=150)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

# Header
ax.text(4, 94.5, "OPEN-SCIENCE CLINICAL TRIAL AUDIT  |  4,496 FULL-TEXT XML RCTs",
        fontsize=10.5, fontweight="bold", color=TEAL, family="DejaVu Sans")
ax.text(4, 88.0, "Heart Attack PCI Trial Claims 4 Significant Gains.",
        fontsize=21.5, fontweight="bold", color=INK, family="DejaVu Sans")
ax.text(4, 82.8, "Recomputing the Published Counts Flips All 4 to Null.",
        fontsize=21.5, fontweight="bold", color=RED, family="DejaVu Sans")
ax.text(4, 77.6, "J. Cardiothorac. Surg. (2024), n = 179 acute anterior STEMI patients (DOI: 10.1186/s13019-024-02699-7)",
        fontsize=11.5, color=MUTED, family="DejaVu Sans")

ax.plot([4, 96], [74.5, 74.5], color=RULE, lw=1.5)

# Main data panel (Left: Slope / Dot comparison of Reported P vs Recomputed P)
rows = [
    ("TMPG 3 reperfusion (Abstract)", "70/90 vs 61/89", 0.013, 0.163, 0.180),
    ("STR >= 70% at 30 min (Abstract)", "31/90 vs 24/89", 0.047, 0.278, 0.332),
    ("STR >= 70% at 90 min (Abstract)", "36/90 vs 28/89", 0.044, 0.233, 0.276),
    ("TIMI 3 flow post-PTCA", "72/90 vs 63/89", 0.017, 0.152, 0.168),
    ("12-month MACE (Table 6)", "23/90 vs 32/89", 0.036, 0.132, 0.147),
    ("12-month Heart failure (Table 6)", "19/90 vs 27/89", 0.039, 0.158, 0.174),
]

ax.text(4, 70.2, "ENDPOINT (PRIMARY COMPOSITE COMPONENTS + 12-MO EVENTS)",
        fontsize=9.5, fontweight="bold", color=MUTED, family="DejaVu Sans")
ax.text(53, 70.2, "REPORTED P", fontsize=9.5, fontweight="bold", color=RED, family="DejaVu Sans")
ax.text(72, 70.2, "RECOMPUTED P (PEARSON / FISHER)", fontsize=9.5, fontweight="bold", color=TEAL, family="DejaVu Sans")

# Visual bar scale x = 50..88 maps p in [0.00, 0.36] so right labels have generous margin
def px(p):
    return 50.0 + (p / 0.36) * 34.0

# 0.05 threshold line
x05 = px(0.05)
ax.plot([x05, x05], [27.5, 68.5], color=INK, lw=1.2, ls="--", alpha=0.55)
ax.text(x05, 25.0, "p = 0.05", fontsize=9, fontweight="bold", color=INK, ha="center", family="DejaVu Sans")

y0 = 64.0
step = 6.5
for i, (name, cnts, rep_p, pear_p, fish_p) in enumerate(rows):
    y = y0 - i * step
    if i % 2 == 0:
        rect = patches.Rectangle((3.5, y - 2.6), 93, 5.4, facecolor=CARD_BG, edgecolor="none", zorder=0)
        ax.add_patch(rect)
    ax.text(4.5, y + 0.4, name, fontsize=11, fontweight="bold", color=INK, va="center", family="DejaVu Sans")
    ax.text(4.5, y - 1.6, f"Published counts: {cnts}", fontsize=9, color=MUTED, va="center", family="DejaVu Sans")
    # Connecting line
    ax.plot([px(rep_p), px(pear_p)], [y, y], color=MUTED, lw=2.2, alpha=0.5, zorder=2)
    # Reported dot
    ax.scatter([px(rep_p)], [y], s=95, color=RED, zorder=3)
    ax.text(px(rep_p) - 0.6, y + 1.45, f"{rep_p:.3f}", fontsize=8.5, fontweight="bold", color=RED, ha="right", family="DejaVu Sans")
    # Recomputed dot
    ax.scatter([px(pear_p)], [y], s=95, color=TEAL, zorder=3)
    ax.text(px(pear_p) + 1.2, y, f"{pear_p:.3f} (Fisher {fish_p:.3f})", fontsize=9.2, fontweight="bold", color=TEAL, va="center", family="DejaVu Sans")

# Bottom summary callout box
box = patches.FancyBboxPatch((4, 7.5), 92, 14.5, boxstyle="round,pad=0.6",
                             facecolor=CARD_BG, edgecolor=RULE, linewidth=1.4)
ax.add_patch(box)
ax.text(6, 18.8, "ADDITIONAL FINDINGS FROM 4,496-PAPER AUDIT (DUAL-REFEREED: OPUS 5.6 + GPT-6.3 ASTRA)",
        fontsize=9.5, fontweight="bold", color=INK, family="DejaVu Sans")
ax.text(6, 14.8, "1. Level-3 Primary Breakdown (PMC10996115): Joint primary composite (26.2% vs 14.8%) has no P-value and is impossible for n=90, 89.",
        fontsize=9.5, color=INK, family="DejaVu Sans")
ax.text(6, 11.4, "2. Level-2 Table Errors (PMC12870050, BMC Anesthesiol 2026): UCS < 3.5 printed RR 0.45 (P<0.01) vs crude RR 1.35 (P=0.074); Pneumonia P<0.01 vs 0.173.",
        fontsize=9.5, color=MUTED, family="DejaVu Sans")
ax.text(6, 8.4, "3. Level-2 Table Errors (PMC11520686, BMC Surg 2024): Pre-op CRP printed t=-0.633 (P=0.529) vs recomputed t=-8.84 (P=5.2e-13); WBC P=-3.377 cell swap.",
        fontsize=9.5, color=MUTED, family="DejaVu Sans")

# Footer + subtle bottom-right watermark
ax.text(4, 3.2, "Source: Primary PMC JATS XML tables (0 PubPeer comments, 0 retractions). All statistics independently recomputed.",
        fontsize=8.8, color=MUTED, family="DejaVu Sans")
ax.text(96, 3.2, "@rpinho_sci", fontsize=9.5, fontweight="bold", color=MUTED, alpha=0.65, ha="right", family="DejaVu Sans")

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
fig.savefig(RAW_PNG, dpi=150, facecolor=BG)
plt.close(fig)

# Quantize to lossless 256-color indexed PNG (palettegen/paletteuse dither=none)
subprocess.run([
    "ffmpeg", "-y", "-i", str(RAW_PNG),
    "-filter_complex", "[0:v]split[s0][s1];[s0]palettegen=max_colors=256:stats_mode=single[p];[s1][p]paletteuse=dither=none",
    str(OUT_PNG)
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Gate: png_bytes < 0.50 * sips_Q85_JPG_bytes
subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(RAW_PNG), "--out", str(TMP_JPG)],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

png_bytes = OUT_PNG.stat().st_size
jpg_bytes = TMP_JPG.stat().st_size
ratio = png_bytes / jpg_bytes
RAW_PNG.unlink(missing_ok=True)
TMP_JPG.unlink(missing_ok=True)
print(f"Rendered {OUT_PNG}: pal256 PNG = {png_bytes:,} B vs Q85 JPG = {jpg_bytes:,} B (ratio = {ratio:.3f})")
assert ratio < 0.50, f"PNG/JPG ratio {ratio:.3f} >= 0.50!"
print("PASS: pal256 PNG byte-ratio gate (< 0.50).")
