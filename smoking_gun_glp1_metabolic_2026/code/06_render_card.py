#!/usr/bin/env python3
"""
Render a clean, plain-English Warm Editorial 4:3 summary card (1600x1200)
and quantize to pal256 indexed PNG via ffmpeg palettegen/paletteuse (dither=none).
Strict zero em dashes; subtle @rpinho_sci bottom-right watermark.
"""
import subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parent.parent
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
RAW_PNG = FIG_DIR / "_card_raw.png"
OUT_PNG = FIG_DIR / "glp1_metabolic_smoking_guns_card_v1.png"

BG = "#FBF8F1"
CARD_BG = "#FFFFFF"
BORDER = "#E5DEC9"
INK = "#191815"
MUTED = "#5E584D"
RED = "#C0392B"
RED_BG = "#FDECEA"
AMBER = "#B45309"
AMBER_BG = "#FEF3C7"
GREEN = "#1E6F50"
ACCENT = "#2B4C7E"

fig = plt.figure(figsize=(16, 12), dpi=100, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
ax.set_xlim(0, 1600)
ax.set_ylim(0, 1200)
ax.axis("off")

# Top kicker pill
kicker = FancyBboxPatch((64, 1112), 700, 36, boxstyle="round,pad=0.3,rounding_size=8", facecolor="#EFE9D8", edgecolor="none")
ax.add_patch(kicker)
ax.text(82, 1130, "OPEN-SCIENCE CLINICAL TRIAL AUDIT  |  4,450 PMC + 2,681 CT.GOV", fontsize=12.5, fontweight="bold", color=ACCENT, va="center", family="DejaVu Sans")

# Headline (plain-English, 2-second comprehension, zero em dashes)
ax.text(64, 1052, "4,450 diabetes, weight-loss & fasting trials audited.", fontsize=33, fontweight="bold", color=INK, va="center", family="DejaVu Sans")
ax.text(64, 1002, "Published claims that fail their own raw tables.", fontsize=30, fontweight="bold", color=RED, va="center", family="DejaVu Sans")
ax.text(64, 956, "Recomputed directly from primary PMC XML tables & ClinicalTrials.gov v2 API. Independently cross-checked by Claude & Codex.", fontsize=14, color=MUTED, va="center", family="DejaVu Sans")

# Divider
ax.plot([64, 1536], [930, 930], color=BORDER, lw=1.8)

# Column headers
ax.text(84, 902, "TRIAL & PUBLISHED CLAIM", fontsize=12.5, fontweight="bold", color=MUTED, va="center", family="DejaVu Sans")
ax.text(900, 902, "WHAT THE RAW DATA SHOWS", fontsize=12.5, fontweight="bold", color=RED, va="center", family="DejaVu Sans")

cases = [
    {
        "badge": "LEVEL 3  |  DUAL-ACCEPT",
        "badge_fg": RED,
        "badge_bg": RED_BG,
        "title": "1. SGLT2 Diabetes Drugs: Empagliflozin vs Dapagliflozin",
        "meta": "Cureus (2021)  |  DOI: 10.7759/cureus.14268  |  N = 305",
        "claim": "Abstract claims Dapagliflozin causes significantly more\nUTIs (9.3% vs 4.5%, p = 0.002) and genital infections (p = 0.001).",
        "reality_big": "BOTH FAIL: p = 0.116 & p = 0.218",
        "reality_sub": "Exact Fisher tests on Table 3 counts (7/155 vs 14/150;\n6/155 vs 11/150). Chi-square p = 0.097 & 0.188. Not significant.",
    },
    {
        "badge": "LEVEL 3  |  DUAL-ACCEPT",
        "badge_fg": RED,
        "badge_bg": RED_BG,
        "title": "2. 16:8 Intermittent Fasting in Obesity + Arthritis",
        "meta": "Scientific Reports (2025)  |  DOI: 10.1038/s41598-025-86734-0  |  N = 44",
        "claim": "Abstract claims 16:8 fasting significantly lowered\ninflammation marker NLR (p = 0.018) vs control.",
        "reality_big": "OWN TABLE 3 ANOVA: p = 0.51",
        "reality_sub": "Table 4 spreads (-0.11 ± 0.21 vs 0.008 ± 0.83) give\np = 0.89 (as SE) or p = 0.52 (as SD); ANCOVA p ~ 0.30.",
    },
    {
        "badge": "MAJOR LEVEL 2  |  SPLIT REFEREE",
        "badge_fg": AMBER,
        "badge_bg": AMBER_BG,
        "title": "3. Tirzepatide + Metformin RCT (PCOS / Obesity)",
        "meta": "Diabetes Obes Metab (2026)  |  DOI: 10.1111/dom.70966  |  Stated N = 60",
        "claim": "Table 1 states n = 30 per arm and reports balanced\nbaselines (Weight p = 0.053, BMI p = 0.061, VAT p = 0.070).",
        "reality_big": "23/26 P-VALUES FIT n = 17, NOT 30",
        "reality_sub": "At stated n = 30/arm, 7 baseline variables flip to p < 0.05\n(Weight p = 0.009, BMI p = 0.012). Weight-loss effect survives.",
    },
    {
        "badge": "MAJOR LEVEL 2  |  SPLIT REFEREE",
        "badge_fg": AMBER,
        "badge_bg": AMBER_BG,
        "title": "4. Exenatide (GLP-1) + Rosiglitazone RCT",
        "meta": "Diabetes Care (2010)  |  DOI: 10.2337/dc09-1521  |  NCT00135330",
        "claim": "Main trial Abstract headlines significant A1C (p < 0.05),\nweight, and beta-cell secretion gains.",
        "reality_big": "PRIMARY ENDPOINT NULL: p = 0.282",
        "reality_sub": "Registered primary clamp outcome (ASI-iAUC, combo vs\nrosiglitazone) is p = 0.282 in Table 2 & CT.gov (not in Abstract).",
    },
]

y_top = 875
card_h = 178
gap = 18

for c in cases:
    y0 = y_top - card_h
    box = FancyBboxPatch((64, y0), 1472, card_h, boxstyle="round,pad=0.3,rounding_size=14", facecolor=CARD_BG, edgecolor=BORDER, linewidth=1.6)
    ax.add_patch(box)

    # Left vertical accent bar
    bar = FancyBboxPatch((64, y0), 10, card_h, boxstyle="round,pad=0.0,rounding_size=4", facecolor=c["badge_fg"], edgecolor="none")
    ax.add_patch(bar)

    # Badge
    bw = 265 if "LEVEL 3" in c["badge"] else 335
    badge = FancyBboxPatch((92, y0 + card_h - 38), bw, 26, boxstyle="round,pad=0.2,rounding_size=6", facecolor=c["badge_bg"], edgecolor="none")
    ax.add_patch(badge)
    ax.text(104, y0 + card_h - 25, c["badge"], fontsize=11, fontweight="bold", color=c["badge_fg"], va="center", family="DejaVu Sans")

    # Left side text
    ax.text(92, y0 + card_h - 62, c["title"], fontsize=17.5, fontweight="bold", color=INK, va="center", family="DejaVu Sans")
    ax.text(92, y0 + card_h - 88, c["meta"], fontsize=11.5, color=MUTED, va="center", family="DejaVu Sans")
    ax.text(92, y0 + 44, c["claim"], fontsize=13.5, color=INK, va="center", linespacing=1.35, family="DejaVu Sans")

    # Vertical inner divider
    ax.plot([875, 875], [y0 + 18, y0 + card_h - 18], color=BORDER, lw=1.2)

    # Right side box highlight
    rbox = FancyBboxPatch((895, y0 + 16), 620, card_h - 32, boxstyle="round,pad=0.2,rounding_size=10", facecolor=c["badge_bg"], edgecolor="none", alpha=0.55)
    ax.add_patch(rbox)
    ax.text(915, y0 + card_h - 54, c["reality_big"], fontsize=20, fontweight="bold", color=c["badge_fg"], va="center", family="DejaVu Sans")
    ax.text(915, y0 + 58, c["reality_sub"], fontsize=13.2, color=INK, va="center", linespacing=1.38, family="DejaVu Sans")

    y_top = y0 - gap

# Footer + subtle @rpinho_sci watermark bottom-right
ax.text(64, 52, "All 4 articles unretracted on Crossref (Dec 2026). Full XML/JSON primary sources & offline recomputation code: github.com/rpinho/science", fontsize=12, color=MUTED, va="center", family="DejaVu Sans")
ax.text(1536, 52, "@rpinho_sci", fontsize=13.5, fontweight="bold", color="#9C9486", va="center", ha="right", family="DejaVu Sans")

fig.savefig(RAW_PNG, dpi=100, facecolor=BG)
plt.close(fig)

# Quantize to 256-color indexed PNG (dither=none) using ffmpeg
cmd = [
    "ffmpeg", "-y", "-v", "error", "-i", str(RAW_PNG),
    "-vf", "palettegen=max_colors=256:stats_mode=full",
    str(FIG_DIR / "_pal.png"),
]
subprocess.run(cmd, check=True)
cmd2 = [
    "ffmpeg", "-y", "-v", "error", "-i", str(RAW_PNG), "-i", str(FIG_DIR / "_pal.png"),
    "-lavfi", "paletteuse=dither=none",
    str(OUT_PNG),
]
subprocess.run(cmd2, check=True)

# Clean up temp files
RAW_PNG.unlink(missing_ok=True)
(FIG_DIR / "_pal.png").unlink(missing_ok=True)

# Check pal256 byte budget vs sips Q85 JPG
jpg_tmp = FIG_DIR / "_check.jpg"
subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(OUT_PNG), "--out", str(jpg_tmp)], check=True, stdout=subprocess.DEVNULL)
png_bytes = OUT_PNG.stat().st_size
jpg_bytes = jpg_tmp.stat().st_size
jpg_tmp.unlink(missing_ok=True)
ratio = png_bytes / jpg_bytes
print(f"CARD RENDERED: {OUT_PNG}")
print(f"  pal256 PNG bytes: {png_bytes:,} | sips Q85 JPG bytes: {jpg_bytes:,} | ratio: {ratio:.3f} (gate < 0.50 -> {'PASS' if ratio < 0.50 else 'WARN'})")
