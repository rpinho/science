#!/usr/bin/env python3
"""
Render ELI5 2-second summary card (1600x900) for Homelessness Interventions & Spending Audit.
Warm-white Nature aesthetic, two side-by-side boxes, zero em dashes, subtle @rpinho_sci watermark.
"""
import os
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "launch_v1")
os.makedirs(OUT_DIR, exist_ok=True)


def draw_stat_row(ax, x, y, stat, headline, detail, accent_color, ink, muted):
    ax.text(
        x, y, stat,
        fontsize=21.0, fontweight="bold", color=accent_color,
        ha="left", va="top", family="DejaVu Sans"
    )
    tx = x + 0.116
    ax.text(
        tx, y - 0.002, headline,
        fontsize=11.8, fontweight="bold", color=ink,
        ha="left", va="top", family="DejaVu Sans"
    )
    ax.text(
        tx, y - 0.040, detail,
        fontsize=10.1, color=muted,
        ha="left", va="top", linespacing=1.42, family="DejaVu Sans"
    )


def main():
    BG = "#FAF9F6"
    CARD = "#FFFFFF"
    INK = "#111827"
    MUTED = "#4B5563"
    LIGHT_MUTED = "#6B7280"
    BORDER = "#E5E7EB"
    CRIMSON = "#B91C1C"
    CRIMSON_BG = "#FEF2F2"
    TEAL = "#0F766E"
    TEAL_BG = "#F0FDFA"
    SLATE_BG = "#F3F4F6"

    fig = plt.figure(figsize=(16.0, 9.0), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Title & Subtitle
    ax.text(
        0.035, 0.938,
        "Why Homelessness Rose Even as Permanent Beds Doubled",
        fontsize=24.0, fontweight="bold", color=INK, ha="left", va="top", family="DejaVu Sans"
    )
    ax.text(
        0.035, 0.878,
        "Official US HUD Data (408 Regions, 2007-2025), 5 Randomized Trials (6,037 Units), and California State Audit 2023-102.1",
        fontsize=11.8, color=MUTED, ha="left", va="top", family="DejaVu Sans"
    )

    # Top thin divider
    ax.add_patch(Rectangle((0.035, 0.835), 0.93, 0.002, facecolor=BORDER, edgecolor="none"))

    # Two side-by-side cards
    card_y = 0.205
    card_h = 0.598
    card_w = 0.452
    left_x = 0.035
    right_x = 0.513

    # Left Card: Macro Reality
    ax.add_patch(FancyBboxPatch(
        (left_x, card_y), card_w, card_h,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor=CARD, edgecolor=BORDER, linewidth=1.4
    ))
    ax.add_patch(Rectangle((left_x + 0.001, card_y + card_h - 0.086), card_w - 0.002, 0.080, facecolor=CRIMSON_BG, edgecolor="none"))
    ax.add_patch(Rectangle((left_x + 0.001, card_y + card_h - 0.008), card_w - 0.002, 0.008, facecolor=CRIMSON, edgecolor="none"))
    ax.text(
        left_x + 0.022, card_y + card_h - 0.046,
        "City-Wide Macro Reality (2007-2025)",
        fontsize=15.0, fontweight="bold", color=CRIMSON, ha="left", va="center", family="DejaVu Sans"
    )

    # Left Card rows
    draw_stat_row(
        ax, left_x + 0.020, card_y + card_h - 0.128,
        "+116%",
        "Permanent beds doubled, counts hit 745,652",
        "US permanent beds grew 189k to 408k (2007-2025),\nyet homelessness hit 745,652 (771k peak in 2024).",
        CRIMSON, INK, MUTED
    )
    ax.add_patch(Rectangle((left_x + 0.020, card_y + card_h - 0.282), card_w - 0.040, 0.0015, facecolor=BORDER, edgecolor="none"))

    draw_stat_row(
        ax, left_x + 0.020, card_y + card_h - 0.310,
        "$24B",
        "California spent $24B with poor tracking",
        "Allocated across 30+ programs (FY 2019-2023).\nOnly 2 of 5 audited programs were cost-effective.",
        CRIMSON, INK, MUTED
    )
    ax.add_patch(Rectangle((left_x + 0.020, card_y + card_h - 0.452), card_w - 0.040, 0.0015, facecolor=BORDER, edgecolor="none"))

    draw_stat_row(
        ax, left_x + 0.020, card_y + card_h - 0.480,
        "86%",
        "Of CA placements went to temporary shelter",
        "Only 13% of temporary shelter exits reached permanent\nhousing, vs 84% from permanent housing programs.",
        CRIMSON, INK, MUTED
    )

    # Right Card: 5 RCTs
    ax.add_patch(FancyBboxPatch(
        (right_x, card_y), card_w, card_h,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor=CARD, edgecolor=BORDER, linewidth=1.4
    ))
    ax.add_patch(Rectangle((right_x + 0.001, card_y + card_h - 0.086), card_w - 0.002, 0.080, facecolor=TEAL_BG, edgecolor="none"))
    ax.add_patch(Rectangle((right_x + 0.001, card_y + card_h - 0.008), card_w - 0.002, 0.008, facecolor=TEAL, edgecolor="none"))
    ax.text(
        right_x + 0.022, card_y + card_h - 0.046,
        "What Worked in 5 RCTs (6,037 People)",
        fontsize=15.0, fontweight="bold", color=TEAL, ha="left", va="center", family="DejaVu Sans"
    )

    # Right Card rows
    draw_stat_row(
        ax, right_x + 0.020, card_y + card_h - 0.128,
        "71-86%",
        "Kept housed; 46%-69% of costs offset",
        "Permanent housing & vouchers beat usual care (29-36%).\nShelter, ER, and jail drops offset 46%-69% of costs.",
        TEAL, INK, MUTED
    )
    ax.add_patch(Rectangle((right_x + 0.020, card_y + card_h - 0.282), card_w - 0.040, 0.0015, facecolor=BORDER, edgecolor="none"))

    draw_stat_row(
        ax, right_x + 0.020, card_y + card_h - 0.310,
        "p=0.29",
        "Case management without housing failed",
        "In the VA HUD-VASH trial, services alone without rent\nvouchers had no significant gain (+7% days, null).",
        TEAL, INK, MUTED
    )
    ax.add_patch(Rectangle((right_x + 0.020, card_y + card_h - 0.452), card_w - 0.040, 0.0015, facecolor=BORDER, edgecolor="none"))

    draw_stat_row(
        ax, right_x + 0.020, card_y + card_h - 0.480,
        "-55.7%",
        "Drop in veteran homelessness since 2009",
        "Fell from 73,367 to 32,495 with 3.5x dedicated beds\nper homeless veteran (descriptive; non-vet +27.7%).",
        TEAL, INK, MUTED
    )

    # Bottom takeaway strip
    ax.add_patch(FancyBboxPatch(
        (0.035, 0.088), 0.93, 0.084,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor=SLATE_BG, edgecolor=BORDER, linewidth=1.0
    ))
    ax.text(
        0.055, 0.130,
        "Why both are true:",
        fontsize=11.8, fontweight="bold", color=INK, ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.185, 0.130,
        "Permanent housing & vouchers work reliably for individuals, but city-wide counts still rise when inflows and shelter churn outpace exits.",
        fontsize=10.8, color=INK, ha="left", va="center", family="DejaVu Sans"
    )

    # Footer + watermark
    ax.text(
        0.035, 0.036,
        "Sources: HUD PIT/HIC (2007-2025), At Home/Chez Soi, HUD Family Options, VA HUD-VASH, Santa Clara, Denver SIB, CA Auditor 2023-102.1 | DOI: 10.5281/zenodo.25722760",
        fontsize=9.2, color=LIGHT_MUTED, ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.965, 0.036,
        "@rpinho_sci",
        fontsize=10.8, fontweight="bold", color=LIGHT_MUTED, ha="right", va="center", family="DejaVu Sans"
    )

    raw_png = os.path.join(OUT_DIR, "card1_homelessness_eli5_raw.png")
    pal_png = os.path.join(OUT_DIR, "card1_homelessness_eli5_pal256.png")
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
