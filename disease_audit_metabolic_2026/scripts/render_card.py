#!/usr/bin/env python3
"""
Render a clean, Warm Editorial 4:3 plain-English summary card for the
2024-2026 Diabetes, Obesity & GLP-1 Publication Error Audit.
Quantizes to lossless 256-color indexed PNG via ffmpeg (dither=none) and gates
png_bytes < 0.50 * sips_Q85_JPG_bytes.
"""
import subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = BASE_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

RAW_PNG = FIG_DIR / "_raw_metabolic_audit_2026_card_v1.png"
FINAL_PNG = FIG_DIR / "metabolic_audit_2026_card_v2.png"
TMP_JPG = FIG_DIR / "_tmp_q85_check.jpg"
PALETTE_PNG = FIG_DIR / "_tmp_palette.png"

# Warm Editorial Palette
BG = "#FAF7F2"
CARD_BG = "#FFFFFF"
BORDER = "#E5DDD0"
INK = "#1E1B18"
MUTED = "#5C554C"
RED = "#C0392B"
AMBER = "#B9770E"
TEAL = "#1F6F78"
LIGHT_RED = "#FDF2F0"
LIGHT_TEAL = "#EEF6F7"

fig = plt.figure(figsize=(12, 9), dpi=160, facecolor=BG)  # 1920x1440 (exact 4:3)
ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
ax.set_xlim(0, 100)
ax.set_ylim(0, 75)
ax.axis("off")

# Top kicker & title
ax.text(4, 71.2, "2024-2026 OPEN-SCIENCE AUDIT  |  DIABETES, OBESITY & GLP-1 DRUGS",
        fontsize=11.5, fontweight="bold", color=TEAL, family="sans-serif")
ax.text(4, 65.8, "21 Impossible Math Errors Found in 3,463 Metabolic Papers",
        fontsize=22.5, fontweight="bold", color=INK, family="sans-serif")
ax.text(4, 62.2, "Deterministic check of 2024-2026 PMC Open Access trials & reviews (semaglutide, tirzepatide, diabetes, obesity).",
        fontsize=12.5, color=MUTED, family="sans-serif")
ax.text(4, 59.5, "Every retained error verified blind by two independent AI referees (Claude + ChatGPT). Zero flagged on PubPeer.",
        fontsize=12.0, color=MUTED, family="sans-serif")

# Divider
ax.plot([4, 96], [57.2, 57.2], color=BORDER, lw=1.5)

# 4 KPI boxes across top
kpis = [
    ("3,463", "2024-2026 Papers\nScanned (XML)", INK, CARD_BG),
    ("21", "Verified Errors\n(20 Unique DOIs)", RED, LIGHT_RED),
    ("16 / 5", "Primary Results vs\nCopied in Reviews", AMBER, CARD_BG),
    ("0 / 20", "Retracted or Fixed\n(0 on PubPeer)", TEAL, LIGHT_TEAL),
]
bw = 21.2
gap = 2.4
for i, (val, lbl, col, bgc) in enumerate(kpis):
    x0 = 4 + i * (bw + gap)
    rect = patches.FancyBboxPatch((x0, 45.2), bw, 10.2, boxstyle="round,pad=0.4,rounding_size=1.0",
                                  facecolor=bgc, edgecolor=BORDER, linewidth=1.2)
    ax.add_patch(rect)
    ax.text(x0 + bw / 2, 51.8, val, fontsize=23, fontweight="bold", color=col, ha="center", va="center")
    ax.text(x0 + bw / 2, 47.7, lbl, fontsize=10.5, color=MUTED, ha="center", va="center", linespacing=1.2)

# Left panel: Error Breakdown Bar Chart (x=4..45, y=7..42)
ax.text(4, 41.6, "WHERE THE MATH BROKE (21 VERIFIED ERRORS)", fontsize=11.5, fontweight="bold", color=INK)

cats = [
    ("Effect Outside Own 95% Range\n(HR / OR / RR impossible)", 18, RED),
    ("Wrong Statistical Significance\n(F-test vs printed p-value)", 2, AMBER),
    ("Swapped Group Totals\n(Men + Women > column N)", 1, TEAL),
]
y_positions = [33.5, 24.5, 15.5]
for (lbl, cnt, col), yp in zip(cats, y_positions):
    ax.text(4, yp + 2.6, lbl, fontsize=11.5, fontweight="bold", color=INK, va="center")
    # Background track
    ax.add_patch(patches.FancyBboxPatch((4, yp - 2.2), 36, 2.8, boxstyle="round,pad=0.1,rounding_size=0.5",
                                        facecolor="#EFEAE1", edgecolor="none"))
    # Filled bar (max 18 -> width 31)
    w = max(2.2, (cnt / 18.0) * 31.0)
    ax.add_patch(patches.FancyBboxPatch((4, yp - 2.2), w, 2.8, boxstyle="round,pad=0.1,rounding_size=0.5",
                                        facecolor=col, edgecolor="none"))
    ax.text(4 + w + 1.0, yp - 0.8, f"{cnt}", fontsize=13, fontweight="bold", color=col, va="center")

# Small footnote box under bars
ax.add_patch(patches.FancyBboxPatch((4, 6.2), 39.5, 6.2, boxstyle="round,pad=0.3,rounding_size=0.8",
                                    facecolor=CARD_BG, edgecolor=BORDER, linewidth=1.0))
ax.text(5.5, 10.6, "Zero False Positives Policy", fontsize=10.5, fontweight="bold", color=INK)
ax.text(5.5, 7.8, "All 3 GRIM mean flags, 1 Bayesian CI, 1 reversed-only CI & 1 df typo\nwere cut during blind cross-lab review before finalizing these 21.",
        fontsize=9.3, color=MUTED, va="center", linespacing=1.25)

# Right panel: 4 Concrete Flagship Examples (x=47..96, y=6..42)
ax.text(47, 41.6, "CONCRETE EXAMPLES IN TOP METABOLIC JOURNALS", fontsize=11.5, fontweight="bold", color=INK)

examples = [
    (
        "1. Tirzepatide Side-Effect Error Copied Across Journals",
        "Int J Clin Pharm (2024, 22 cites) -> copied into Obesity Reviews (2025)",
        "Printed: Discontinuation OR = 3.27 (95% range: 3.40 to 5.33)",
        "Estimate sits below its own 95% range; a 2025 review repeated it verbatim.",
        RED,
    ),
    (
        "2. Semaglutide 2.4 mg Trial (Diabetes, Obesity & Metab., 2025)",
        "10.1111/dom.16253  |  8 citations",
        "Printed in text: OR = 4.6 (95% range: 1.6 to 3.6)",
        "4.6 exceeds its upper bound 3.6 (raw counts & Table 2 give [1.6, 13.6]).",
        RED,
    ),
    (
        "3. Tirzepatide (Diabetologia) & Foot Ulcers (DVDR, 2025)",
        "10.1007/s00125-025-06466-8 (26 cites) | 10.1177/14791641251322909",
        "Diabetologia: OR 0.969 (0.989-1.000) | DVDR: RR 0.728 (1.422-1.717)",
        "Foot-ulcer estimate says 27% lower risk; its CI says 42%-72% higher risk.",
        AMBER,
    ),
    (
        "4. All 8 Group Sizes Swapped Between Tables 1 & 2 (DOM, 2026)",
        "10.1111/dom.70181  |  iGlarLixi vs IDegAsp trial",
        "Table 1 header: n = 44, yet Men (29) + Women (19) = 48 (100%)",
        "Every column sample size in Table 1 was swapped with Table 2 (8-for-8).",
        TEAL,
    ),
]

y_top = 39.2
card_h = 7.6
card_gap = 1.05
for title, meta, printed, why, accent in examples:
    yc = y_top - card_h
    ax.add_patch(patches.FancyBboxPatch((47, yc), 49, card_h, boxstyle="round,pad=0.25,rounding_size=0.8",
                                        facecolor=CARD_BG, edgecolor=BORDER, linewidth=1.1))
    # Left accent bar
    ax.add_patch(patches.Rectangle((47.0, yc + 0.4), 0.75, card_h - 0.8, facecolor=accent, edgecolor="none"))
    ax.text(48.8, yc + 5.9, title, fontsize=10.6, fontweight="bold", color=INK, va="center")
    ax.text(48.8, yc + 4.3, meta, fontsize=9.0, color=MUTED, va="center")
    ax.text(48.8, yc + 2.65, printed, fontsize=9.4, fontweight="bold", color=accent, va="center")
    ax.text(48.8, yc + 1.05, why, fontsize=8.8, color=MUTED, va="center")
    y_top = yc - card_gap

# Footer + subtle @rpinho_sci watermark (bottom-right)
ax.text(4, 2.3, "Source: PMC Open Access JATS XML (2024-2026) | Crossref & PubPeer checked | Code & receipts: github.com/rpinho/science",
        fontsize=9.2, color=MUTED)
ax.text(96, 2.3, "@rpinho_sci", fontsize=11.0, fontweight="bold", color="#8A8175", ha="right")

fig.savefig(RAW_PNG, dpi=160, facecolor=BG)
plt.close(fig)

# Quantize to lossless 256-color indexed PNG via ffmpeg (dither=none)
subprocess.run(
    ["ffmpeg", "-y", "-i", str(RAW_PNG), "-vf", "palettegen=max_colors=256:stats_mode=full", str(PALETTE_PNG)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
subprocess.run(
    ["ffmpeg", "-y", "-i", str(RAW_PNG), "-i", str(PALETTE_PNG), "-lavfi", "paletteuse=dither=none", str(FINAL_PNG)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

# Gate: png_bytes < 0.50 * sips_Q85_JPG_bytes
subprocess.run(
    ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(RAW_PNG), "--out", str(TMP_JPG)],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

png_bytes = FINAL_PNG.stat().st_size
jpg_bytes = TMP_JPG.stat().st_size
ratio = png_bytes / jpg_bytes

# Clean up temps
for p in (RAW_PNG, TMP_JPG, PALETTE_PNG):
    p.unlink(missing_ok=True)

print(f"[CARD] {FINAL_PNG.name}: png={png_bytes:,}B vs sips_Q85_jpg={jpg_bytes:,}B (ratio={ratio:.3f}, gate<0.50: {'PASS' if ratio < 0.50 else 'FAIL'})")
if ratio >= 0.50:
    raise SystemExit("PNG size gate failed!")
