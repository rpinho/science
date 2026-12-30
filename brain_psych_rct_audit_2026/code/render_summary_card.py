#!/usr/bin/env python3
"""Render Warm Editorial 4:3 summary card v3 (post-referee-corrected) and quantize to pal256."""
import subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
RAW_PNG = FIG_DIR / "_raw_card_v3.png"
OUT_PNG = FIG_DIR / "brain_psych_rct_audit_card_v3.png"
TMP_JPG = FIG_DIR / "_tmp_q85.jpg"
PAL_PNG = FIG_DIR / "_tmp_pal.png"

BG = "#FAF6F0"
CARD_BG = "#FFFFFF"
BORDER = "#E2D9CC"
INK = "#1C1917"
MUTED = "#57534E"
RED = "#B91C1C"
RED_SOFT = "#FEE2E2"
TEAL = "#0F766E"
AMBER = "#B45309"
AMBER_SOFT = "#FEF3C7"

fig, ax = plt.subplots(figsize=(12.8, 9.6), dpi=125)  # 1600x1200
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

# Top kicker + Title
ax.text(4, 94.5, "OPEN-SCIENCE CLINICAL AUDIT  |  PRIMARY PMC XML RECOMPUTATION",
        fontsize=10.5, fontweight="bold", color=TEAL, family="sans-serif")
ax.text(4, 89.2, "6 Verified Table & Statistical Errors in Brain, Psych & Sleep RCTs",
        fontsize=21, fontweight="bold", color=INK, family="sans-serif")
ax.text(4, 84.8, "Screened 4,250 open-access PMC articles (trials & meta-analyses; 12,884 tables) + 3,792 ClinicalTrials.gov results",
        fontsize=11.3, color=MUTED, family="sans-serif")

ax.plot([4, 96], [82.2, 82.2], color=BORDER, linewidth=1.5)

rows = [
    ("1. Infant Sleep RCT (N=306)", "Sinthong et al. | BMC Pediatrics (2024) | 10.1186/s12887-024-04771-6",
     "2x2 P FLIP", RED, RED_SOFT,
     "Table 3: P = 0.006", "Recomputed: p = 0.0657 (Fisher 0.0795)",
     "Night awakening <=2 times (120/148 vs 114/158) crosses p=0.05; plausible 0.066 typo."),
    ("2. Esketamine Double-Blind RCT (N=81)", "Zhou et al. | BMC Anesthesiology (2025) | 10.1186/s12871-025-03173-0",
     "TABLE vs ABSTRACT", AMBER, AMBER_SOFT,
     "Table 2: P = 0.06", "Recomputed: p = 0.0062 (Fisher 0.0105)",
     "Flushed face (13/41 vs 3/40) printed as 0.06 vs abstract p<0.01; plausible 0.006 typo."),
    ("3. Anxiety & CHD RCT (N=240 completers)", "Yuan et al. | Clin Interv Aging (2026) | 10.2147/CIA.S590893",
     "IMPOSSIBLE F/P", RED, RED_SOFT,
     "Printed: F=119.5, P=0.307", "Assumed df: p = 9.1e-43 (+8 t-flips)",
     "SBP ANOVA F/P pairs incompatible even at df=(1,238); primary SAS remains significant."),
    ("4. Vascular Cognitive Impairment (N=97)", "Bai et al. | Medicine (2025) | 10.1097/MD.0000000000044257",
     "t / P MISMATCH", RED, RED_SOFT,
     "MMSE t=-3.488, P=.226", "Exact p = 0.00074 (Age p = 0.00020)",
     "Printed t-stats incompatible with P>.05 for baseline MMSE (T2), age & duration (T1)."),
    ("5. iRBD Cognitive Training RCT (N=82)", "Ophey et al. | Alzheimer's & Dementia (2026) | 10.1002/alz.71707",
     "24 IDENTICAL CELLS", AMBER, AMBER_SOFT,
     "Table 2: t2-t0 = t1-t0", "12 of 13 outcomes verbatim identical",
     "6-month INT column matches 6-week values; prose prints 0.294 (SE 0.051) vs 0.342."),
    ("6. Insomnia w/ Depressive Symptoms (N=59)", "Xin et al. | BMC Complement Med Ther (2025) | 10.1186/s12906-025-05142-z",
     "24 IDENTICAL CELLS", AMBER, AMBER_SOFT,
     "Table 3: TST = SL", "24 cells identical across Wk 4 & Wk 8",
     "Full-sample PSG TST matches SL (-12.1 min); abstract TST claim unsupported by Table 3."),
]

y_top = 79.5
row_h = 11.4
gap = 1.1

for idx, (title, cite, badge, bcol, bbg, rep, rec, desc) in enumerate(rows):
    y0 = y_top - idx * (row_h + gap) - row_h
    rect = patches.FancyBboxPatch((4, y0), 92, row_h, boxstyle="round,pad=0.3,rounding_size=1.0",
                                  facecolor=CARD_BG, edgecolor=BORDER, linewidth=1.1)
    ax.add_patch(rect)
    ax.add_patch(patches.Rectangle((4, y0 + 0.6), 0.7, row_h - 1.2, facecolor=bcol, edgecolor="none"))
    ax.text(6.2, y0 + 7.7, title, fontsize=11.8, fontweight="bold", color=INK, family="sans-serif")
    ax.text(6.2, y0 + 4.8, cite, fontsize=9.0, color=MUTED, family="sans-serif")
    ax.text(6.2, y0 + 1.6, desc, fontsize=9.5, color=INK, family="sans-serif")
    brect = patches.FancyBboxPatch((47.5, y0 + 6.9), 15.5, 3.2, boxstyle="round,pad=0.2,rounding_size=0.6",
                                   facecolor=bbg, edgecolor=bcol, linewidth=0.9)
    ax.add_patch(brect)
    ax.text(55.25, y0 + 8.45, badge, fontsize=8.6, fontweight="bold", color=bcol,
            ha="center", va="center", family="sans-serif")
    ax.text(64.8, y0 + 8.2, rep, fontsize=10.0, fontweight="bold", color=MUTED, family="monospace")
    ax.text(64.8, y0 + 4.7, rec, fontsize=10.0, fontweight="bold", color=bcol, family="monospace")

ax.text(4, 2.3, "Primary sources: PMC Open Access XML & ClinicalTrials.gov v2 API  |  Verifiable reporting discrepancies only; no inference of intent",
        fontsize=9.0, color=MUTED, family="sans-serif")
ax.text(96, 2.3, "@rpinho_sci", fontsize=10.5, fontweight="bold", color="#9CA3AF",
        ha="right", family="sans-serif")

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
fig.savefig(RAW_PNG, dpi=125, facecolor=BG)
plt.close(fig)

subprocess.run(["ffmpeg", "-y", "-i", str(RAW_PNG), "-vf", "palettegen=max_colors=256", str(PAL_PNG)],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(["ffmpeg", "-y", "-i", str(RAW_PNG), "-i", str(PAL_PNG),
                "-lavfi", "paletteuse=dither=none", str(OUT_PNG)],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(RAW_PNG), "--out", str(TMP_JPG)],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

png_b = OUT_PNG.stat().st_size
jpg_b = TMP_JPG.stat().st_size
ratio = png_b / jpg_b
print(f"CARD_V3_RENDERED: {OUT_PNG} | pal256={png_b:,} B | jpg_Q85={jpg_b:,} B | ratio={ratio:.3f} (gate < 0.50: {'PASS' if ratio < 0.50 else 'FAIL'})")
for tmp in (RAW_PNG, PAL_PNG, TMP_JPG):
    tmp.unlink(missing_ok=True)
