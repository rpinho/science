#!/usr/bin/env python3
"""
Render phone-first 4:3 (1200x900) Forensic Scorecard v4 for Homelessness Interventions Audit.
Refined after Cross-Lab Adversarial Red-Team (Claude Opus 5.6 + GPT-6.3 Astra):
  - Honest 4-tier split: WORKS (green), MIXED (amber), UNPROVEN (orange), DATA GAPS (red)
  - Zero conflated metrics (+42 pp time housed in Canada; 86% vs 36% placed in Santa Clara)
  - Exact currency (CAD 6.3k-7.9k/yr in Canada; ~50% offset incl. jail in Denver)
  - Exact clinical nuance (mixed/varied, NOT "ZERO" or "housing alone")
  - Exact VA CM-only framing (+7%, not statistically significant, NOT "0%")
  - Exact California Auditor framing (allocated nearly $24B; 2/5 likely cost-effective, 3 lacked data)
  - Zero dead whitespace, zero em dashes, subtle @rpinho_sci bottom-right watermark
  - Lossless 256-color indexed PNG (< 0.50x sips Q85 JPG)
"""
import os
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "launch_v4")
os.makedirs(OUT_DIR, exist_ok=True)


def main():
    BG = "#FAF9F6"
    INK = "#111827"
    BODY = "#1F2937"
    MUTED = "#4B5563"
    LIGHT_MUTED = "#6B7280"

    PALETTE = {
        "WORKS":     ("#15803D", "#F0FDF4", "#86EFAC"),
        "MIXED":     ("#B45309", "#FFFBEB", "#FCD34D"),
        "UNPROVEN":  ("#C2410C", "#FFF7ED", "#FDBA74"),
        "DATA GAPS": ("#B91C1C", "#FEF2F2", "#FCA5A5"),
    }

    fig = plt.figure(figsize=(12.0, 9.0), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header
    ax.text(
        0.032, 0.964,
        "Does Homelessness Spending Work?",
        fontsize=33.5, fontweight="bold", color=INK, ha="left", va="top", family="DejaVu Sans"
    )
    ax.text(
        0.032, 0.899,
        "408 US regions (18 yrs, 6,937 region-years) + 321,180 CA placements + 5 audited RCTs (6,037 adults & families)",
        fontsize=12.4, color=MUTED, ha="left", va="top", family="DejaVu Sans"
    )

    rows = [
        (
            "WORKS",
            "2.4x MORE",
            "Housing First: Keeping People Housed",
            "Canada: 71% housed vs 29% usual care. Santa Clara: 86% vs 36% usual care."
        ),
        (
            "MIXED",
            "46-69%",
            "Cost Offsets: Does Not Pay For Itself",
            "Canada offset 46-69% (net CAD 6.3k-7.9k/yr); Denver ~50% incl. jail"
        ),
        (
            "MIXED",
            "VARIED",
            "Addiction, Mental Health & Quality of Life",
            "Quality of life flat in Canada (moderate-need); lower distress in families"
        ),
        (
            "UNPROVEN",
            "UNCLEAR",
            "Case Management Without Priority Vouchers",
            "VA social workers without priority vouchers: +7% days housed (inconclusive)"
        ),
        (
            "DATA GAPS",
            "2 of 5",
            "CA $24B Allocations & Interim Exits",
            "2/5 programs likely cost-effective (3 lacked data); 13% interim exits housed"
        ),
    ]

    top_y = 0.852
    card_h = 0.122
    gap = 0.015
    card_x = 0.032
    card_w = 0.936

    for i, (verdict, kpi, title, proof) in enumerate(rows):
        y0 = top_y - (i + 1) * card_h - i * gap
        ymid = y0 + card_h / 2.0
        fg_c, bg_c, bd_c = PALETTE[verdict]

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
        pill_w = 0.126 if len(verdict) > 6 else 0.104
        pill_h = 0.030
        ax.add_patch(FancyBboxPatch(
            (0.165 - pill_w / 2.0, y0 + card_h - 0.041), pill_w, pill_h,
            boxstyle="round,pad=0.0,rounding_size=0.008",
            facecolor=fg_c, edgecolor="none"
        ))
        ax.text(
            0.165, y0 + card_h - 0.026, verdict,
            fontsize=10.6, fontweight="bold", color="#FFFFFF",
            ha="center", va="center", family="DejaVu Sans"
        )

        # Huge bold KPI underneath pill
        kpi_fs = 24.0 if len(kpi) >= 8 else (28.5 if len(kpi) >= 6 else 31.0)
        ax.text(
            0.165, y0 + 0.043, kpi,
            fontsize=kpi_fs, fontweight="bold", color=fg_c,
            ha="center", va="center", family="DejaVu Sans"
        )

        # Subtle vertical divider
        ax.add_patch(Rectangle(
            (0.285, y0 + 0.018), 0.0018, card_h - 0.036,
            facecolor=bd_c, edgecolor="none"
        ))

        # Right text zone
        ax.text(
            0.306, ymid + 0.022, title,
            fontsize=18.8, fontweight="bold", color=INK,
            ha="left", va="center", family="DejaVu Sans"
        )
        ax.text(
            0.306, ymid - 0.025, proof,
            fontsize=13.5, color=BODY,
            ha="left", va="center", family="DejaVu Sans"
        )

    # Dark bottom-line banner
    ax.add_patch(FancyBboxPatch(
        (0.032, 0.062), 0.936, 0.098,
        boxstyle="round,pad=0.0,rounding_size=0.014",
        facecolor=INK, edgecolor="none"
    ))
    ax.text(
        0.054, 0.128,
        "Bottom line: Housing First keeps people housed, but cost offsets & clinical gains vary.",
        fontsize=14.6, fontweight="bold", color="#86EFAC",
        ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.054, 0.090,
        "Jan 2025 US homelessness: 745,652 (down 3% from 2024, still up 15% since 2007).",
        fontsize=14.4, fontweight="bold", color="#F9FAFB",
        ha="left", va="center", family="DejaVu Sans"
    )

    # Footer + watermark
    ax.text(
        0.032, 0.028,
        "Sources: 5 audited RCTs (6,037 units), US HUD (2007-2025), CA Auditor 2023-102.1  |  DOI: 10.5281/zenodo.25722760",
        fontsize=10.2, color=LIGHT_MUTED, ha="left", va="center", family="DejaVu Sans"
    )
    ax.text(
        0.968, 0.028,
        "@rpinho_sci",
        fontsize=12.5, fontweight="bold", color=LIGHT_MUTED, ha="right", va="center", family="DejaVu Sans"
    )

    raw_png = os.path.join(OUT_DIR, "card1_homelessness_v4_raw.png")
    pal_png = os.path.join(OUT_DIR, "card1_homelessness_v4_card_pal256.png")
    palette = os.path.join(OUT_DIR, "_palette_v4.png")
    test_jpg = os.path.join(OUT_DIR, "_test_v4_q85.jpg")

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
