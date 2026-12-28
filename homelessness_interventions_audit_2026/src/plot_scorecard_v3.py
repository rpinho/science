#!/usr/bin/env python3
"""
Render phone-first 4:3 (1200x900) Benchmark Scorecard v3 for Homelessness Interventions Audit.
Zero dead whitespace, huge bold KPIs, green WORKS / red FAILS tinted row cards,
zero academic jargon, zero em dashes, subtle @rpinho_sci bottom-right watermark.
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
    INK = "#111827"
    BODY = "#1F2937"
    MUTED = "#4B5563"
    LIGHT_MUTED = "#6B7280"

    GREEN = "#15803D"
    GREEN_BG = "#F0FDF4"
    GREEN_BORDER = "#86EFAC"

    RED = "#B91C1C"
    RED_BG = "#FEF2F2"
    RED_BORDER = "#FCA5A5"

    fig = plt.figure(figsize=(12.0, 9.0), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header (tight, bold, fills width)
    ax.text(
        0.032, 0.962,
        "Does Homelessness Spending Work?",
        fontsize=34.0, fontweight="bold", color=INK, ha="left", va="top", family="DejaVu Sans"
    )
    ax.text(
        0.032, 0.896,
        "18 yrs of US HUD data + 5 randomized trials (6,037 people) + CA $24B audit",
        fontsize=14.5, color=MUTED, ha="left", va="top", family="DejaVu Sans"
    )

    rows = [
        (
            "WORKS",
            "71-86%",
            "Permanent Housing + Vouchers",
            "Stayed housed in RCTs; paid back 46-69% in lower ER & jail bills"
        ),
        (
            "WORKS",
            "-55.7%",
            "Veteran Vouchers (HUD-VASH)",
            "Drop in veteran homelessness since 2009 (non-vet rose +27.7%)"
        ),
        (
            "FAILS",
            "13%",
            "Temporary Shelters",
            "Only 13% reached permanent homes (86% of CA placements)"
        ),
        (
            "FAILS",
            "0%",
            "Social Workers Without Housing",
            "Zero lasting gain without a rent voucher (VA randomized trial)"
        ),
        (
            "FAILS",
            "2 of 5",
            "Untracked Mega-Budgets",
            "CA spent $24B over 5 yrs; only 2 of 5 programs cost-effective"
        ),
    ]

    top_y = 0.848
    card_h = 0.122
    gap = 0.015
    card_x = 0.032
    card_w = 0.936

    for i, (verdict, kpi, title, proof) in enumerate(rows):
        y0 = top_y - (i + 1) * card_h - i * gap
        ymid = y0 + card_h / 2.0
        is_pass = verdict == "WORKS"

        bg_c = GREEN_BG if is_pass else RED_BG
        bd_c = GREEN_BORDER if is_pass else RED_BORDER
        fg_c = GREEN if is_pass else RED

        # Row tinted card
        ax.add_patch(FancyBboxPatch(
            (card_x, y0), card_w, card_h,
            boxstyle="round,pad=0.0,rounding_size=0.014",
            facecolor=bg_c, edgecolor=bd_c, linewidth=1.6
        ))

        # Thick left vertical accent bar
        ax.add_patch(Rectangle(
            (card_x + 0.001, y0 + 0.008), 0.011, card_h - 0.016,
            facecolor=fg_c, edgecolor="none"
        ))

        # Left KPI zone (centered at x=0.165)
        # Solid high-contrast WORKS / FAILS pill on top
        pill_w = 0.098
        pill_h = 0.030
        ax.add_patch(FancyBboxPatch(
            (0.165 - pill_w / 2.0, y0 + card_h - 0.041), pill_w, pill_h,
            boxstyle="round,pad=0.0,rounding_size=0.008",
            facecolor=fg_c, edgecolor="none"
        ))
        ax.text(
            0.165, y0 + card_h - 0.026, verdict,
            fontsize=11.0, fontweight="bold", color="#FFFFFF",
            ha="center", va="center", family="DejaVu Sans"
        )

        # Huge bold KPI underneath pill
        ax.text(
            0.165, y0 + 0.043, kpi,
            fontsize=32.0, fontweight="bold", color=fg_c,
            ha="center", va="center", family="DejaVu Sans"
        )

        # Subtle vertical divider between KPI zone and text
        ax.add_patch(Rectangle(
            (0.285, y0 + 0.018), 0.0018, card_h - 0.036,
            facecolor=bd_c, edgecolor="none"
        ))

        # Right text zone (fills width cleanly)
        ax.text(
            0.308, ymid + 0.022, title,
            fontsize=19.8, fontweight="bold", color=INK,
            ha="left", va="center", family="DejaVu Sans"
        )
        ax.text(
            0.308, ymid - 0.025, proof,
            fontsize=14.6, color=BODY,
            ha="left", va="center", family="DejaVu Sans"
        )

    # Dark bottom-line banner
    ax.add_patch(FancyBboxPatch(
        (0.032, 0.062), 0.936, 0.095,
        boxstyle="round,pad=0.0,rounding_size=0.014",
        facecolor=INK, edgecolor="none"
    ))
    ax.text(
        0.056, 0.125,
        "Bottom line: Housing works.",
        fontsize=17.5, fontweight="bold", color="#86EFAC",
        ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.056, 0.088,
        "Cities look worse because 86% of placements go to temporary shelters.",
        fontsize=16.5, fontweight="bold", color="#F9FAFB",
        ha="left", va="center", family="DejaVu Sans"
    )

    # Footer + watermark
    ax.text(
        0.032, 0.028,
        "Sources: US HUD (2007-2025), 5 RCTs, CA Auditor 2023-102.1  |  DOI: 10.5281/zenodo.25722760",
        fontsize=10.5, color=LIGHT_MUTED, ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.968, 0.028,
        "@rpinho_sci",
        fontsize=12.5, fontweight="bold", color=LIGHT_MUTED, ha="right", va="center", family="DejaVu Sans"
    )

    raw_png = os.path.join(OUT_DIR, "card1_homelessness_scorecard_v3_raw.png")
    pal_png = os.path.join(OUT_DIR, "card1_homelessness_scorecard_v3_card_pal256.png")
    palette = os.path.join(OUT_DIR, "_palette_v3.png")
    test_jpg = os.path.join(OUT_DIR, "_test_v3_q85.jpg")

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
