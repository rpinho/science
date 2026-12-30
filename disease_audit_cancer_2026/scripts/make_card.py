#!/usr/bin/env python3
"""
Generate Warm Editorial 4:3 lossless pal256 summary card for the 2024-2026
Cancer & Oncology Publication Integrity Audit.
Zero jargon, plain English, subtle @rpinho_sci watermark bottom-right.
"""

import json
import subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE = Path(__file__).resolve().parent.parent
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

RAW_PNG = FIG_DIR / "cancer_audit_2026_card_raw.png"
PAL_PNG = FIG_DIR / "cancer_audit_2026_card_v1.png"
JPG_REF = FIG_DIR / "cancer_audit_2026_card_ref.jpg"

# Warm Editorial cream-paper palette
BG = "#FBF8F1"
CARD_BG = "#F3ECE0"
BORDER = "#D9CEBE"
INK = "#1C1917"
MUTED = "#57534E"
ACCENT = "#B91C1C"      # deep editorial crimson
ACCENT_SOFT = "#FEE2E2"
NAVY = "#1E3A5F"
TEAL = "#0F766E"

# 4:3 canvas: 1600 x 1200 px at 100 DPI -> 16 x 12 in
fig, ax = plt.subplots(figsize=(16, 12), dpi=100)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 16)
ax.set_ylim(0, 12)
ax.axis("off")

# Top kicker + rule
ax.text(0.7, 11.35, "OPEN-SCIENCE AUDIT  |  2024-2026 TOP-JOURNAL ONCOLOGY", fontsize=13, fontweight="bold", color=ACCENT, family="DejaVu Sans")
ax.plot([0.7, 15.3], [11.12, 11.12], color=INK, linewidth=1.8)

# Headline
ax.text(0.7, 10.48, "12 Unflagged Math Errors Found Across", fontsize=31, fontweight="bold", color=INK, family="DejaVu Sans")
ax.text(0.7, 9.82, "3,903 Top-Journal Cancer Papers (2024-2026)", fontsize=31, fontweight="bold", color=INK, family="DejaVu Sans")
ax.text(
    0.7, 9.28,
    "Every error verified directly in primary PMC XML. 0 of 12 flagged on PubPeer or corrected by publishers.",
    fontsize=15.5, color=MUTED, family="DejaVu Sans"
)

# KPI strip (4 boxes)
kpis = [
    ("3,903", "Cancer papers scanned\nacross 16 elite journals", NAVY),
    ("12", "Verified math errors\n(0 false positives)", ACCENT),
    ("0 / 12", "Previously flagged on\nPubPeer or corrected", ACCENT),
    ("4 + 5", "In Nature Medicine (4)\nand J. Clin. Oncol. (5)", TEAL),
]
box_w = 3.42
gap = 0.31
start_x = 0.7
for i, (num, desc, col) in enumerate(kpis):
    x = start_x + i * (box_w + gap)
    rect = patches.FancyBboxPatch(
        (x, 7.62), box_w, 1.32,
        boxstyle="round,pad=0.06,rounding_size=0.14",
        facecolor=CARD_BG, edgecolor=BORDER, linewidth=1.3
    )
    ax.add_patch(rect)
    ax.text(x + 0.22, 8.42, num, fontsize=28, fontweight="bold", color=col, family="DejaVu Sans")
    ax.text(x + 0.22, 7.82, desc, fontsize=11.8, color=MUTED, family="DejaVu Sans", linespacing=1.28)

# Left panel: Top 3 Concrete Examples (x: 0.7 to 10.1)
ax.text(0.7, 7.12, "THREE CONCRETE EXAMPLES (ALL UNCORRECTED)", fontsize=13.5, fontweight="bold", color=INK, family="DejaVu Sans")
ax.plot([0.7, 10.1], [6.96, 6.96], color=BORDER, linewidth=1.3)

examples = [
    (
        "1.  J. Clin. Oncol. (2024)  |  41 citations  |  Myeloma Curative Trial",
        "Four separate estimates sit outside their own 95% confidence ranges:",
        "94% (range 84-89%), 92% (82-89%), 59% (66-76%), and risk ratio 0.12 (0.14-1.13).",
        "Abstract risk ratio also contradicts the paper's own Results (0.10, range 0.01-0.96).",
        ACCENT,
    ),
    (
        "2.  Nature Medicine (2024)  |  98 citations  |  Phase 3 Myeloma Trial",
        "Safety table prints a 280% side-effect rate in the control arm:",
        "38 of 135 patients developed lymphopenia, printed as '38 (280)' instead of 28%.",
        "A patient percentage cannot exceed 100%; still uncorrected after 98 citations.",
        NAVY,
    ),
    (
        "3.  Nature Medicine (2024)  |  38 citations  |  MSK Liquid Biopsy Study",
        "Baseline cohort table misreports 'Other cancer' by over 20 points:",
        "1,703 of 4,141 patients is 41.1%, but Table 1 prints '1,703 (20%)' in Discovery.",
        "Same pattern in 2026 JCO (ratio 3.51 outside 2.30-3.35) and eLife (1.48 outside 0.94-1.33).",
        TEAL,
    ),
]

y_top = 6.68
card_h = 1.72
card_gap = 0.22
for idx, (hdr, l1, l2, l3, bar_col) in enumerate(examples):
    y = y_top - idx * (card_h + card_gap) - card_h
    rect = patches.FancyBboxPatch(
        (0.7, y), 9.4, card_h,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor="#FFFFFF", edgecolor=BORDER, linewidth=1.2
    )
    ax.add_patch(rect)
    # Left accent bar
    bar = patches.Rectangle((0.7, y + 0.06), 0.11, card_h - 0.12, facecolor=bar_col, edgecolor="none")
    ax.add_patch(bar)
    ax.text(0.98, y + 1.36, hdr, fontsize=12.8, fontweight="bold", color=bar_col, family="DejaVu Sans")
    ax.text(0.98, y + 1.00, l1, fontsize=12.5, fontweight="bold", color=INK, family="DejaVu Sans")
    ax.text(0.98, y + 0.62, l2, fontsize=12.0, color=INK, family="DejaVu Sans")
    ax.text(0.98, y + 0.26, l3, fontsize=11.3, color=MUTED, family="DejaVu Sans")

# Right panel: Journal Breakdown & Severity Pyramid (x: 10.5 to 15.3)
ax.text(10.5, 7.12, "WHERE THE 12 ERRORS APPEARED", fontsize=13.5, fontweight="bold", color=INK, family="DejaVu Sans")
ax.plot([10.5, 15.3], [6.96, 6.96], color=BORDER, linewidth=1.3)

journal_counts = [
    ("J. Clin. Oncol.", 5, ACCENT),
    ("Nature Medicine", 4, NAVY),
    ("Annals of Oncology", 1, TEAL),
    ("Science Advances", 1, TEAL),
    ("eLife", 1, TEAL),
]
bar_y = 6.38
for jname, cnt, col in journal_counts:
    ax.text(10.5, bar_y + 0.10, jname, fontsize=12.5, fontweight="bold", color=INK, family="DejaVu Sans")
    max_w = 2.15
    w = (cnt / 5.0) * max_w
    bx = 12.85
    bg_bar = patches.FancyBboxPatch((bx, bar_y + 0.02), max_w, 0.30, boxstyle="round,pad=0.01,rounding_size=0.06", facecolor=CARD_BG, edgecolor="none")
    ax.add_patch(bg_bar)
    fg_bar = patches.FancyBboxPatch((bx, bar_y + 0.02), w, 0.30, boxstyle="round,pad=0.01,rounding_size=0.06", facecolor=col, edgecolor="none")
    ax.add_patch(fg_bar)
    ax.text(bx + max_w + 0.15, bar_y + 0.09, str(cnt), fontsize=13, fontweight="bold", color=col, family="DejaVu Sans")
    bar_y -= 0.56

# Severity Pyramid box (bottom right)
sev_box = patches.FancyBboxPatch(
    (10.5, 1.06), 4.8, 2.52,
    boxstyle="round,pad=0.05,rounding_size=0.12",
    facecolor=CARD_BG, edgecolor=BORDER, linewidth=1.2
)
ax.add_patch(sev_box)
ax.text(10.72, 3.24, "SEVERITY (CROSS-LAB REFEREED)", fontsize=12.2, fontweight="bold", color=INK, family="DejaVu Sans")
ax.text(10.72, 2.82, "Level 3 (Reverses conclusion):   0", fontsize=11.8, color=MUTED, family="DejaVu Sans")
ax.text(10.72, 2.44, "Level 2 (Core endpoint error):   1", fontsize=11.8, fontweight="bold", color=ACCENT, family="DejaVu Sans")
ax.text(10.72, 2.06, "Level 1 (Table / prose typo):   11", fontsize=11.8, fontweight="bold", color=NAVY, family="DejaVu Sans")
ax.text(10.72, 1.24, "Verified by two independent blind\nreferees (Opus 5.6 + GPT-6.3 Astra).\nErrors do not imply misconduct.", fontsize=10.5, color=MUTED, family="DejaVu Sans", linespacing=1.28)

# Footer + subtle @rpinho_sci watermark bottom-right
ax.plot([0.7, 15.3], [0.78, 0.78], color=BORDER, linewidth=1.2)
ax.text(
    0.7, 0.40,
    "Source: PMC Open Access JATS XML census (3,903 papers, 2024-2026) | PubPeer v3 & Crossref verified Dec 2026",
    fontsize=11.2, color=MUTED, family="DejaVu Sans"
)
ax.text(15.3, 0.40, "@rpinho_sci", fontsize=12.5, fontweight="bold", color=MUTED, ha="right", alpha=0.85, family="DejaVu Sans")

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
fig.savefig(RAW_PNG, dpi=100, facecolor=BG)
plt.close(fig)

# Quantize to lossless 256-color indexed PNG via ffmpeg palettegen/paletteuse dither=none
pal_tmp = FIG_DIR / "_palette.png"
subprocess.run(
    ["ffmpeg", "-y", "-i", str(RAW_PNG), "-vf", "palettegen=max_colors=256:stats_mode=full", str(pal_tmp)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
subprocess.run(
    ["ffmpeg", "-y", "-i", str(RAW_PNG), "-i", str(pal_tmp), "-lavfi", "paletteuse=dither=none", str(PAL_PNG)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
pal_tmp.unlink(missing_ok=True)

# Gate: png_bytes < 0.50 * sips_Q85_JPG_bytes
subprocess.run(
    ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(RAW_PNG), "--out", str(JPG_REF)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
png_bytes = PAL_PNG.stat().st_size
jpg_bytes = JPG_REF.stat().st_size
ratio = png_bytes / jpg_bytes
print(f"CARD GATE: pal256 PNG = {png_bytes:,} bytes | sips Q85 JPG = {jpg_bytes:,} bytes | ratio = {ratio:.3f} (limit < 0.50)")
assert ratio < 0.50, f"pal256 PNG too large vs JPG: {ratio:.3f}"
RAW_PNG.unlink(missing_ok=True)
JPG_REF.unlink(missing_ok=True)
print("CARD SAVED & PASSED:", PAL_PNG)
