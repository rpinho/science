#!/usr/bin/env python3
"""
Render Benchmark Scorecard v2 (1600x900) for Homelessness Interventions & Spending Audit.
Warm-white Nature aesthetic, 5-row WORKS vs FAILS scorecard, zero academic jargon,
zero em dashes, subtle @rpinho_sci bottom-right watermark.
"""
import os
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "launch_v2")
os.makedirs(OUT_DIR, exist_ok=True)


def main():
    BG = "#FAF9F6"
    CARD = "#FFFFFF"
    INK = "#111827"
    BODY = "#374151"
    MUTED = "#4B5563"
    LIGHT_MUTED = "#6B7280"
    BORDER = "#E5E7EB"
    ROW_DIV = "#F1F5F9"

    GREEN = "#15803D"
    GREEN_BG = "#DCFCE7"
    GREEN_EDGE = "#86EFAC"

    RED = "#B91C1C"
    RED_BG = "#FEE2E2"
    RED_EDGE = "#FCA5A5"

    fig = plt.figure(figsize=(16.0, 9.0), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header
    ax.text(
        0.035, 0.942,
        "Does Homelessness Spending Work?",
        fontsize=27.5, fontweight="bold", color=INK, ha="left", va="top", family="DejaVu Sans"
    )
    ax.text(
        0.035, 0.876,
        "Audit of 18 years of US HUD data + 5 randomized trials (6,037 people) + CA $24B audit",
        fontsize=12.6, color=MUTED, ha="left", va="top", family="DejaVu Sans"
    )

    # Top-right mini legend pills
    ax.add_patch(FancyBboxPatch(
        (0.775, 0.892), 0.088, 0.040,
        boxstyle="round,pad=0.0,rounding_size=0.010",
        facecolor=GREEN_BG, edgecolor=GREEN_EDGE, linewidth=1.2
    ))
    ax.text(0.819, 0.912, "WORKS", fontsize=11.0, fontweight="bold", color=GREEN, ha="center", va="center", family="DejaVu Sans")

    ax.add_patch(FancyBboxPatch(
        (0.877, 0.892), 0.088, 0.040,
        boxstyle="round,pad=0.0,rounding_size=0.010",
        facecolor=RED_BG, edgecolor=RED_EDGE, linewidth=1.2
    ))
    ax.text(0.921, 0.912, "FAILS", fontsize=11.0, fontweight="bold", color=RED, ha="center", va="center", family="DejaVu Sans")

    # Main white scorecard container
    box_x, box_y, box_w, box_h = 0.035, 0.185, 0.930, 0.650
    ax.add_patch(FancyBboxPatch(
        (box_x, box_y), box_w, box_h,
        boxstyle="round,pad=0.0,rounding_size=0.014",
        facecolor=CARD, edgecolor=BORDER, linewidth=1.5
    ))

    # Table header row
    hdr_y = box_y + box_h - 0.056
    ax.add_patch(Rectangle((box_x + 0.001, hdr_y), box_w - 0.002, 0.054, facecolor="#F8FAFC", edgecolor="none"))
    ax.add_patch(Rectangle((box_x, hdr_y), box_w, 0.002, facecolor=BORDER, edgecolor="none"))
    ax.text(0.060, hdr_y + 0.027, "VERDICT", fontsize=10.5, fontweight="bold", color=LIGHT_MUTED, ha="left", va="center", family="DejaVu Sans")
    ax.text(0.172, hdr_y + 0.027, "INTERVENTION", fontsize=10.5, fontweight="bold", color=LIGHT_MUTED, ha="left", va="center", family="DejaVu Sans")
    ax.text(0.455, hdr_y + 0.027, "WHAT THE DATA SHOWS", fontsize=10.5, fontweight="bold", color=LIGHT_MUTED, ha="left", va="center", family="DejaVu Sans")

    rows = [
        (
            "WORKS",
            "Permanent Housing +\nRent Vouchers",
            "Kept 71% to 86% housed (vs 29-36% usual care); paid back\n46% to 69% of costs in lower ER, shelter & jail bills."
        ),
        (
            "WORKS",
            "Dedicated Veteran\nVouchers (HUD-VASH)",
            "Veteran homelessness fell 55.7% since 2009\n(while non-veteran homelessness rose 27.7%)."
        ),
        (
            "FAILS",
            "Temporary Shelters",
            "86% of California placements went to temporary shelters;\nonly 13% reached permanent homes (vs 84% from permanent housing)."
        ),
        (
            "FAILS",
            "Social Workers\nWithout Housing",
            "Case managers without a rent voucher had zero lasting\neffect in the VA randomized trial."
        ),
        (
            "FAILS",
            "Untracked\nMega-Budgets",
            "California spent $24B over 5 years without tracking outcomes;\nonly 2 of 5 audited programs were cost-effective."
        ),
    ]

    row_h = (box_h - 0.056) / len(rows)
    for i, (verdict, name, detail) in enumerate(rows):
        ry_top = hdr_y - i * row_h
        ry_mid = ry_top - row_h / 2.0

        # Subtle row tint for WORKS vs FAILS left accent strip
        is_pass = verdict == "WORKS"
        pill_bg = GREEN_BG if is_pass else RED_BG
        pill_fg = GREEN if is_pass else RED
        pill_edge = GREEN_EDGE if is_pass else RED_EDGE

        # Left color bar
        ax.add_patch(Rectangle((box_x + 0.001, ry_top - row_h + 0.004), 0.006, row_h - 0.008, facecolor=pill_fg, edgecolor="none"))

        # Row divider
        if i < len(rows) - 1:
            ax.add_patch(Rectangle((box_x + 0.018, ry_top - row_h), box_w - 0.036, 0.0018, facecolor=ROW_DIV, edgecolor="none"))

        # Verdict pill
        ax.add_patch(FancyBboxPatch(
            (0.058, ry_mid - 0.024), 0.092, 0.048,
            boxstyle="round,pad=0.0,rounding_size=0.010",
            facecolor=pill_bg, edgecolor=pill_edge, linewidth=1.3
        ))
        ax.text(
            0.104, ry_mid, verdict,
            fontsize=12.0, fontweight="bold", color=pill_fg,
            ha="center", va="center", family="DejaVu Sans"
        )

        # Intervention name
        ax.text(
            0.172, ry_mid, name,
            fontsize=13.4, fontweight="bold", color=INK,
            ha="left", va="center", linespacing=1.28, family="DejaVu Sans"
        )

        # Detail
        ax.text(
            0.455, ry_mid, detail,
            fontsize=11.8, color=BODY,
            ha="left", va="center", linespacing=1.38, family="DejaVu Sans"
        )

    # Bottom dark takeaway banner
    ax.add_patch(FancyBboxPatch(
        (0.035, 0.078), 0.930, 0.080,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor=INK, edgecolor="none"
    ))
    ax.text(
        0.055, 0.118,
        "Bottom line:",
        fontsize=12.2, fontweight="bold", color="#86EFAC", ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.148, 0.118,
        "Housing works. Temporary shelters and untracked programs don't. Cities look worse because 86% of placements go to the stuff that doesn't work.",
        fontsize=11.0, color="#F9FAFB", ha="left", va="center", family="DejaVu Sans"
    )

    # Footer + watermark
    ax.text(
        0.035, 0.034,
        "Sources: US HUD (2007-2025), 5 RCTs (At Home/Chez Soi, HUD Family Options, VA HUD-VASH, Santa Clara, Denver SIB), CA Auditor 2023-102.1 | DOI: 10.5281/zenodo.25722760",
        fontsize=8.9, color=LIGHT_MUTED, ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.965, 0.034,
        "@rpinho_sci",
        fontsize=10.8, fontweight="bold", color=LIGHT_MUTED, ha="right", va="center", family="DejaVu Sans"
    )

    raw_png = os.path.join(OUT_DIR, "card1_homelessness_scorecard_v2_raw.png")
    pal_png = os.path.join(OUT_DIR, "card1_homelessness_scorecard_v2_card_pal256.png")
    palette = os.path.join(OUT_DIR, "_palette.png")
    test_jpg = os.path.join(OUT_DIR, "_test_q85.jpg")

    fig.savefig(raw_png, dpi=100, facecolor=BG)
    plt.close(fig)

    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", raw_png,
        "-vf", "palettegen=max_colors=256:stats_mode=single", palette
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", raw_png, "-i", palette,
        "-lavfi", "paletteuse=dither=none", pal_png
    ], check=True)

    subprocess.run([
        "sips", "-s", "format", "jpeg", "-s", "formatOptions", "85",
        raw_png, "--out", test_jpg
    ], check=True, stdout=subprocess.DEVNULL)

    raw_sz = os.path.getsize(raw_png)
    pal_sz = os.path.getsize(pal_png)
    jpg_sz = os.path.getsize(test_jpg)
    ratio = pal_sz / jpg_sz
    print(f"raw_png={raw_sz:,}B  pal256_png={pal_sz:,}B  sips_q85_jpg={jpg_sz:,}B  ratio={ratio:.3f} (<0.50 PASS={ratio < 0.50})")

    for tmp in (palette, test_jpg, raw_png):
        if os.path.exists(tmp):
            os.remove(tmp)


if __name__ == "__main__":
    main()
