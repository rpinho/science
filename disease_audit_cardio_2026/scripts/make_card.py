#!/usr/bin/env python3
"""
Render a plain-English 4:3 warm-editorial scorecard (1600x1200) for the
2024-2026 Heart Disease & Stroke Publication Error Audit, then quantize
to lossless 256-color indexed PNG (dither=none) and verify the X PNG gate
(png_bytes < 0.50 * sips_Q85_JPG_bytes).
"""

import json
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = BASE_DIR / "figures"
RESULTS_DIR = BASE_DIR / "results"


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    summary = json.loads((RESULTS_DIR / "audit_summary.json").read_text(encoding="utf-8"))

    bg = "#FAF6EE"
    card_bg = "#F3ECE0"
    ink = "#1C1B19"
    muted = "#59554E"
    rule = "#D8CFC0"
    crimson = "#B42318"
    navy = "#1E3A5F"
    amber = "#B45309"

    fig = plt.figure(figsize=(16, 12), dpi=100, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=bg)
    ax.set_xlim(0, 1600)
    ax.set_ylim(0, 1200)
    ax.axis("off")

    # Top accent bar
    ax.plot([64, 1536], [1148, 1148], color=crimson, lw=4)

    # Kicker + Title + Subtitle
    ax.text(
        64, 1114,
        "HEART DISEASE & STROKE LITERATURE AUDIT (2024-2026)   |   N = 3,246 PMC OPEN-ACCESS PAPERS",
        fontsize=13.5, fontweight="bold", color=crimson, family="sans-serif",
    )
    ax.text(
        64, 1054,
        "19 Uncorrected Math Errors Found in Heart & Stroke Papers",
        fontsize=31, fontweight="bold", color=ink, family="sans-serif",
    )
    ax.text(
        64, 1012,
        "Deterministic scan of 196,373 paragraphs & 9,520 tables. Zero corrected on Crossref. Zero flagged on PubPeer.",
        fontsize=16, color=muted, family="sans-serif",
    )
    ax.plot([64, 1536], [984, 984], color=rule, lw=1.5)

    # --- LEFT PANEL: Breakdown + Key Stats ---
    ax.text(64, 938, "WHERE THE 19 ERRORS OCCUR", fontsize=14, fontweight="bold", color=navy, family="sans-serif")
    ax.text(64, 910, "Unconditional arithmetic contradictions (20 instances across 19 papers)", fontsize=12.5, color=muted, family="sans-serif")

    bars = [
        ("Ratio outside its own 95% CI", 15, "3 wrong value, 7 digit/decimal slip, 5 missing decimal", crimson),
        ("Baseline sex count / % mismatch", 3, "1 group-N sum > header, 2 exact-count % misprints", navy),
        ("Test statistic vs p-value clash", 1, "2 DeLong Z values (p > 0.62) printed as P < 0.0001", amber),
    ]

    y_top = 835
    row_h = 128
    max_val = 15.0
    bar_max_w = 520.0

    for i, (label, val, sub, col) in enumerate(bars):
        y = y_top - i * row_h
        ax.text(64, y + 36, label, fontsize=15.5, fontweight="bold", color=ink, family="sans-serif")
        ax.text(64, y + 12, sub, fontsize=12, color=muted, family="sans-serif")

        # Background track
        track = FancyBboxPatch(
            (64, y - 34), bar_max_w, 34,
            boxstyle="round,pad=0,rounding_size=6", facecolor="#E8E0D2", edgecolor="none"
        )
        ax.add_patch(track)

        # Value bar
        w = max(24.0, bar_max_w * (val / max_val))
        bar = FancyBboxPatch(
            (64, y - 34), w, 34,
            boxstyle="round,pad=0,rounding_size=6", facecolor=col, edgecolor="none"
        )
        ax.add_patch(bar)

        # Count text
        ax.text(
            64 + bar_max_w + 18, y - 24,
            f"{val} {'paper' if val == 1 else 'papers'}",
            fontsize=15.5, fontweight="bold", color=col, family="sans-serif",
        )

    # Audit Receipt Box (Bottom Left)
    box = FancyBboxPatch(
        (64, 150), 644, 314,
        boxstyle="round,pad=0,rounding_size=12", facecolor=card_bg, edgecolor=rule, lw=1.5
    )
    ax.add_patch(box)

    ax.text(90, 428, "AUDIT RECEIPT & VERIFICATION", fontsize=13.5, fontweight="bold", color=navy, family="sans-serif")

    kpis = [
        ("0.585%", "Verified paper rate\n19/3,246 (CI 0.38-0.91%)"),
        ("0 / 19", "Corrected or PubPeer\nCrossref & PubPeer OK"),
        ("19 / 19", "Blind referee match\nOpus 5.6 + GPT-6.3"),
    ]
    for idx, (big, desc) in enumerate(kpis):
        kx = 90 + idx * 206
        ax.text(kx, 372, big, fontsize=23, fontweight="bold", color=crimson if idx == 0 else ink, family="sans-serif")
        ax.text(kx, 354, desc, fontsize=10.5, color=muted, family="sans-serif", linespacing=1.35, va="top")

    ax.plot([90, 682], [292, 292], color=rule, lw=1.0)
    ax.text(
        90, 274,
        "Strict artifact elimination excluded 10 papers (3 already\n"
        "corrected, 2 external citations, 5 missing-data/imputation/\n"
        "LS-mean cases) and moved 2 conditional GRIM papers to\n"
        "sensitivity (21/3,246 = 0.647% upper bound).",
        fontsize=11.3, color=muted, family="sans-serif", linespacing=1.42, va="top",
    )

    # --- RIGHT PANEL: 3 Flagship Uncorrected Examples ---
    ax.text(756, 938, "3 FLAGSHIP UNCORRECTED EXAMPLES", fontsize=14, fontweight="bold", color=navy, family="sans-serif")
    ax.text(756, 910, "Each confirmed verbatim in raw PMC JATS XML by both independent referees", fontsize=12.5, color=muted, family="sans-serif")

    examples = [
        (
            "1. JAMA Cardiology (2025)  |  DAPA-HF Trial Substudy",
            "DOI: 10.1001/jamacardio.2025.1592   (Table 2, All-Cause Death)",
            "Printed:  Adjusted HR 1.42 (95% CI 1.06 to 1.37), P = .02",
            "Why it fails:  The hazard ratio (1.42) sits above its own upper\n"
            "confidence bound (1.37). Upper limit 1.37 matches the row above\n"
            "(1.01, 0.75-1.37); implied upper limit is ~1.90. Still uncorrected.",
            crimson,
        ),
        (
            "2. J. Am. Heart Assoc. (2026)  |  Acute MI Revascularization",
            "DOI: 10.1161/jaha.125.042507   (Table 3, High Bleeding Risk MI)",
            "Printed:  PSM-Adjusted HR 0.53 (95% CI 0.66 to 1.36), P = 0.768",
            "Why it fails:  0.53 sits below its own 95% CI (0.66-1.36) and\n"
            "looks like a 47% drop in heart attacks. The CI center is 0.95,\n"
            "matching the null P = 0.768. Uncorrected on Crossref & PubPeer.",
            crimson,
        ),
        (
            "3. European Heart Journal (2026)  |  ARISTOTLE (N = 18,201)",
            "DOI: 10.1093/eurheartj/ehaf347   (Table 2, Main Study Cohort)",
            "Printed:  Male 11,785 (64.7%)  +  Female 6,416 (32.3%)",
            "Why it fails:  11,785 + 6,416 = 18,201 exactly (zero missing\n"
            "data), so 6,416 / 18,201 is 35.3%, not 32.3%. Printed percentages\n"
            "sum to only 97.0% (3.0 percentage points missing).",
            navy,
        ),
    ]

    ey_top = 656
    eh = 228
    for i, (head, meta, printed, why, accent) in enumerate(examples):
        ey = ey_top - i * (eh + 24)
        cbox = FancyBboxPatch(
            (756, ey), 780, eh,
            boxstyle="round,pad=0,rounding_size=12", facecolor=card_bg, edgecolor=rule, lw=1.5
        )
        ax.add_patch(cbox)
        # Left color bar
        cbar = FancyBboxPatch(
            (756, ey), 10, eh,
            boxstyle="round,pad=0,rounding_size=4", facecolor=accent, edgecolor="none"
        )
        ax.add_patch(cbar)

        ax.text(786, ey + eh - 34, head, fontsize=14.5, fontweight="bold", color=ink, family="sans-serif")
        ax.text(786, ey + eh - 59, meta, fontsize=11.3, color=muted, family="sans-serif")

        # Highlight pill for printed error
        pbox = FancyBboxPatch(
            (786, ey + eh - 106), 728, 35,
            boxstyle="round,pad=0,rounding_size=6", facecolor="#FFFFFF", edgecolor=rule, lw=1.0
        )
        ax.add_patch(pbox)
        ax.text(800, ey + eh - 95, printed, fontsize=12.6, fontweight="bold", color=accent, family="monospace")

        ax.text(786, ey + 20, why, fontsize=12.2, color=ink, family="sans-serif", linespacing=1.42)

    # Footer
    ax.plot([64, 1536], [108, 108], color=rule, lw=1.2)
    ax.text(
        64, 68,
        "Source: PMC Open Access JATS XML (2024-2026 corpus: 2,751 from 2026, 468 from 2025, 27 from 2024).\n"
        "Numerical reporting inconsistencies only; does not establish analytical error or research misconduct.",
        fontsize=11.5, color=muted, family="sans-serif", linespacing=1.4,
    )
    ax.text(
        1536, 72,
        "@rpinho_sci",
        fontsize=15, fontweight="bold", color="#7A7369", ha="right", family="sans-serif",
    )

    raw_png = FIG_DIR / "_raw_card.png"
    pal_png = FIG_DIR / "cardio_stroke_audit_card_v1.png"
    tmp_jpg = FIG_DIR / "_gate_q85.jpg"

    fig.savefig(raw_png, dpi=100, facecolor=bg)
    plt.close(fig)

    # Lossless 256-color indexed PNG quantization (dither=none)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_png),
            "-vf", "split[a][b];[a]palettegen=max_colors=256:stats_mode=single[p];[b][p]paletteuse=dither=none",
            str(pal_png),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # X lossless PNG size gate: png_bytes < 0.50 * sips_Q85_JPG_bytes
    subprocess.run(
        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(pal_png), "--out", str(tmp_jpg)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    png_bytes = pal_png.stat().st_size
    jpg_bytes = tmp_jpg.stat().st_size
    ratio = png_bytes / jpg_bytes
    raw_png.unlink(missing_ok=True)
    tmp_jpg.unlink(missing_ok=True)

    print(f"Saved: {pal_png}")
    print(f"PNG bytes: {png_bytes:,} | sips Q85 JPG bytes: {jpg_bytes:,} | ratio: {ratio:.3f} (gate < 0.50: {'PASS' if ratio < 0.50 else 'FAIL'})")
    if ratio >= 0.50:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
