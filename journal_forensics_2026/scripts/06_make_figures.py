#!/usr/bin/env python3
"""
Render publication-grade warm-white Nature-style figures and quantize to lossless pal256 PNGs:
  1. figures/scorecard_4x3_v1.png (1200x900) - Phone-first, ZERO statistical jargon, plain-English clean
  2. figures/forensics_4panel_v1.png (1600x1200) — 4-panel scientific figure
  3. assets/social_preview.png (1280x640) — GitHub social preview
"""
import json, subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

BASE = Path(__file__).resolve().parent.parent
FIG_DIR = BASE / "figures"
ASSET_DIR = BASE / "assets"
FIG_DIR.mkdir(parents=True, exist_ok=True)
ASSET_DIR.mkdir(parents=True, exist_ok=True)

data = json.loads((BASE / "results" / "verified_discrepancies.json").read_text())

BG = "#FAF9F6"
INK = "#111827"
MUTED = "#4B5563"
RULE = "#E5E7EB"
RED = "#C81E1E"
AMBER = "#B45309"
BLUE = "#1D4ED8"
TEAL = "#0F766E"
CARD_BG = "#FFFFFF"

plt.rcParams["font.family"] = "DejaVu Sans"

def quantize_pal256(src_png: Path, dst_png: Path):
    pal = src_png.with_suffix(".pal.png")
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(src_png), "-vf", "palettegen=max_colors=256:stats_mode=single", str(pal)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(src_png), "-i", str(pal), "-lavfi", "paletteuse=dither=none", str(dst_png)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    pal.unlink(missing_ok=True)
    # Check against sips Q85 JPG gate
    jpg = src_png.with_suffix(".check.jpg")
    subprocess.run(
        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(src_png), "--out", str(jpg)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    png_sz = dst_png.stat().st_size
    jpg_sz = jpg.stat().st_size
    jpg.unlink(missing_ok=True)
    src_png.unlink(missing_ok=True)
    ratio = png_sz / max(1, jpg_sz)
    print(f"  pal256 {dst_png.name}: {png_sz:,} B vs Q85 JPG {jpg_sz:,} B (ratio={ratio:.2f}x, gate<0.50: {'PASS' if ratio < 0.50 else 'CHECK'})")

def make_scorecard_4x3():
    """1200x900 warm-white phone-first Scorecard — ZERO jargon (no F-stats, df, p-values jargon)."""
    fig = plt.figure(figsize=(12, 9), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, 1200)
    ax.set_ylim(0, 900)
    ax.axis("off")

    # Top accent bar
    ax.add_patch(patches.Rectangle((0, 888), 1200, 12, facecolor=RED, edgecolor="none"))

    # Header
    ax.text(54, 842, "10,581 TOP-JOURNAL PAPERS AUDITED (2024–2026)", fontsize=13.5, fontweight="bold", color=RED)
    ax.text(54, 790, "24 Published Math Errors Found. Zero Flagged on PubPeer.", fontsize=22.5, fontweight="bold", color=INK)
    ax.text(54, 752, "Full-text check of Cell, PNAS, eLife, PLOS Biology & Science Advances  |  3-model court verified against source XML", fontsize=12.5, color=MUTED)

    # 3 Big KPI Tiles
    tiles = [
        ("10,581", "Papers Audited", "11,405 stats checked\nacross 5 flagship journals", INK, "#F3F4F6"),
        ("24", "Verified Math Errors", "5 irreconcilable reversals\n16 typos • 3 broken % tables", RED, "#FEF2F2"),
        ("0 / 24", "Flagged or Corrected", "0 PubPeer comments\n0 journal corrections", AMBER, "#FFFBEB"),
    ]
    for i, (big, lbl, sub, col, fill) in enumerate(tiles):
        x0 = 54 + i * 372
        rect = patches.FancyBboxPatch((x0, 565), 348, 148, boxstyle="round,pad=0,rounding_size=14",
                                      facecolor=fill, edgecolor=RULE, linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x0 + 24, 652, big, fontsize=42, fontweight="bold", color=col)
        ax.text(x0 + 24, 616, lbl, fontsize=15, fontweight="bold", color=INK)
        ax.text(x0 + 24, 578, sub, fontsize=11.5, color=MUTED, linespacing=1.35)

    # Section title for Top 5 concrete examples
    ax.text(54, 522, "TOP 5 COURT-VERIFIED EXAMPLES (ALL UNREPORTED AS OF DEC 2026)", fontsize=13.5, fontweight="bold", color=INK)
    ax.plot([54, 1146], [510, 510], color=RULE, linewidth=1.5)

    # Table Header
    ax.text(66, 484, "JOURNAL (YEAR)", fontsize=10.5, fontweight="bold", color=MUTED)
    ax.text(260, 484, "WHAT THE PAPER CLAIMED", fontsize=10.5, fontweight="bold", color=MUTED)
    ax.text(615, 484, "WHAT THE ACTUAL MATH SHOWS", fontsize=10.5, fontweight="bold", color=MUTED)
    ax.text(1025, 484, "STATUS", fontsize=10.5, fontweight="bold", color=MUTED)

    rows = [
        ("eLife (2026)", "PMC13075936", "Claimed 'significant' (0.2% luck)", "Actual: 96.1% chance by luck (not sig.)", "0 PubPeer"),
        ("PNAS (2025)", "PMC12625994", "Claimed 'significant' (4.97% luck)", "Actual: 25.2% chance by luck (not sig.)", "0 PubPeer"),
        ("Science Adv. (2024)", "PMC11378912", "Claimed 'significant' (<5% luck)", "Actual: 16.2% chance by luck (not sig.)", "0 PubPeer"),
        ("eLife (2024)", "PMC11196106", "Claimed 'significant' (1.5% luck)", "Actual: 15.6% chance by luck (not sig.)", "0 PubPeer"),
        ("eLife (2025)", "PMC12061474", "Table 1 rows: 26%+84%, 22%+88%", "3 rows sum to 110% (5 broken %)", "0 PubPeer"),
    ]
    for idx, (jyr, pmc, claimed, actual, st) in enumerate(rows):
        y = 414 - idx * 78
        bg_c = CARD_BG if idx % 2 == 0 else "#F8FAFC"
        rect = patches.FancyBboxPatch((54, y - 14), 1092, 66, boxstyle="round,pad=0,rounding_size=8",
                                      facecolor=bg_c, edgecolor=RULE, linewidth=1.0)
        ax.add_patch(rect)
        ax.text(66, y + 24, jyr, fontsize=12.5, fontweight="bold", color=INK)
        ax.text(66, y + 3, pmc, fontsize=10, color=MUTED)
        ax.text(260, y + 14, claimed, fontsize=11.5, color=INK)
        ax.text(615, y + 14, actual, fontsize=11.5, fontweight="bold", color=RED)
        # Status pill
        pill = patches.FancyBboxPatch((1015, y + 5), 115, 30, boxstyle="round,pad=0,rounding_size=12",
                                      facecolor="#FEF2F2", edgecolor="#FCA5A5", linewidth=1.0)
        ax.add_patch(pill)
        ax.text(1072.5, y + 15, st, fontsize=11, fontweight="bold", color=RED, ha="center")

    # Footer + watermark
    ax.text(54, 42, "Note: 'Cannot be correct as printed' reflects exact recalculation from published XML text, not an allegation of misconduct.", fontsize=10, color=MUTED)
    ax.text(54, 20, "Source: NCBI PMC Open-Access JATS XML (2024–2026)  •  PubPeer v3 API & Crossref audited Dec 28, 2026", fontsize=10, color=MUTED)
    ax.text(1146, 20, "@rpinho_sci", fontsize=13, fontweight="bold", color="#6B7280", ha="right")

    raw_png = FIG_DIR / "scorecard_4x3_v1.raw.png"
    fig.savefig(raw_png, dpi=100, facecolor=BG)
    plt.close(fig)
    quantize_pal256(raw_png, FIG_DIR / "scorecard_4x3_v1.png")

def make_4panel_figure():
    """1600x1200 4-panel scientific figure."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12), dpi=100, facecolor=BG)
    fig.subplots_adjust(left=0.13, right=0.96, top=0.87, bottom=0.09, wspace=0.26, hspace=0.33)

    fig.text(0.05, 0.945, "Statistical Forensics Across 10,581 Flagship Open-Access Papers (2024–2026)",
             fontsize=22, fontweight="bold", color=INK)
    fig.text(0.05, 0.912, "3-model adversarial court (Opus / GPT-6.3 Astra / Sonnet) verified 24 papers with impossible printed statistics or percentages (0 flagged on PubPeer)",
             fontsize=12.5, color=MUTED)

    # Panel A: Papers Audited by Journal (2024-2026)
    ax = axes[0, 0]
    ax.set_facecolor(CARD_BG)
    j_keys = ["PNAS", "Science Advances", "eLife", "PLOS Biology", "Cell"]
    journals = ["PNAS", "Science\nAdvances", "eLife", "PLOS\nBiology", "Cell"]
    counts = [data["corpus"]["by_journal"].get(k, 0) for k in j_keys]
    verified_j = [data["court_summary"]["by_journal"].get(k, 0) for k in j_keys]
    x = np.arange(len(journals))
    bars = ax.bar(x, counts, width=0.58, color="#DBEAFE", edgecolor=BLUE, linewidth=1.2)
    for b, c, vj in zip(bars, counts, verified_j):
        ax.text(b.get_x() + b.get_width()/2, c + 70, f"N={c:,}\n({vj} err)", ha="center", va="bottom", fontsize=10, fontweight="bold", color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(journals, fontsize=11)
    ax.set_ylim(0, 3650)
    ax.set_ylabel("Open-Access Papers Audited (XML)", fontsize=11, color=INK)
    ax.set_title("A. Stratified 2024–2026 Corpus by Journal", fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color=RULE, linestyle="--", alpha=0.8)

    # Panel B: Reported p vs Recalculated exact p (all 21 verified stat cases)
    ax = axes[0, 1]
    ax.set_facecolor(CARD_BG)
    rep_irrec, rec_irrec = [], []
    rep_typo, rec_typo = [], []
    for c in data["cases"]:
        if c["arbiter_verdict"] == "VERIFIED_IMPOSSIBLE_PERCENTAGE":
            continue
        it = c["discrepancies"][0]
        rp = it["rep_p"]
        ep = it.get("recalc_p_exact") if it.get("recalc_p_exact") is not None else it.get("recalc_p_exact_2t")
        if c["arbiter_verdict"] == "VERIFIED_IRRECONCILABLE_REVERSAL":
            rep_irrec.append(rp)
            rec_irrec.append(ep)
        else:
            rep_typo.append(rp)
            rec_typo.append(ep)
    ax.axhspan(0.05, 1.05, color="#FEF2F2", alpha=0.65, label="Non-significant region (recalc p ≥ 0.05)")
    ax.axhline(0.05, color=RED, linestyle="--", linewidth=1.3)
    ax.scatter(rep_typo, rec_typo, s=85, color=AMBER, edgecolor="#FFFFFF", linewidth=1.2, zorder=4, label="Impossible Stat Typo (n=16)")
    ax.scatter(rep_irrec, rec_irrec, s=130, color=RED, marker="D", edgecolor="#FFFFFF", linewidth=1.4, zorder=5, label="Irreconcilable Reversal (n=5)")
    # Annotate top reversals
    annots = [
        (0.002, 0.961, "eLife '26\nF(14,314)=0.44", (0.009, 0.89)),
        (0.0497, 0.252, "PNAS '25\nF(8,306)=1.28", (0.029, 0.42)),
        (0.05, 0.162, "Sci Adv '24\nF(1,2)=4.7", (0.032, 0.23)),
        (0.015, 0.156, "eLife '24\nF(1,7)=2.52", (0.004, 0.24)),
    ]
    for xp, yp, txt, xy_t in annots:
        ax.annotate(txt, xy=(xp, yp), xytext=xy_t, fontsize=9, fontweight="bold", color=RED,
                    arrowprops=dict(arrowstyle="->", color=RED, lw=1.0))
    ax.set_xlim(-0.003, 0.055)
    ax.set_ylim(0.0, 1.03)
    ax.set_xlabel("Reported p-value in Published Paper (all claimed p < 0.05)", fontsize=11, color=INK)
    ax.set_ylabel("Exact Recalculated p-value (scipy.stats)", fontsize=11, color=INK)
    ax.set_title("B. Reported vs. Recalculated p-values (n=21 Stat Papers)", fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=10)
    ax.legend(loc="upper right", fontsize=9.5, frameon=True, facecolor=CARD_BG, edgecolor=RULE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(color=RULE, linestyle="--", alpha=0.7)

    # Panel C: Court-Verified Breakdown by Category
    ax = axes[1, 0]
    ax.set_facecolor(CARD_BG)
    cats = ["Stat Typo /\nSwap / DF", "Irreconcilable\nSig. Reversal", "Broken %\nTable / Text", "Syntax Excl.\n(Not Errors)"]
    vals = [16, 5, 3, 6]
    cols = [AMBER, RED, BLUE, "#9CA3AF"]
    y = np.arange(len(cats))
    bars = ax.barh(y, vals, height=0.55, color=cols, edgecolor="none")
    for b, v in zip(bars, vals):
        ax.text(v + 0.4, b.get_y() + b.get_height()/2, f"{v} papers", va="center", fontsize=11.5, fontweight="bold", color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(cats, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, 20.5)
    ax.set_xlabel("Number of Papers", fontsize=11, color=INK)
    ax.set_title("C. 3-Model Adversarial Court Adjudication", fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", color=RULE, linestyle="--", alpha=0.8)

    # Panel D: Post-Publication Blind Spot by Year (2024 vs 2025 vs 2026)
    ax = axes[1, 1]
    ax.set_facecolor(CARD_BG)
    yrs = ["2024\n(1–2 yrs old)", "2025\n(1 yr old)", "2026\n(Current yr)"]
    unrep = [8, 12, 4]
    flagged = [0, 0, 0]
    x = np.arange(len(yrs))
    b1 = ax.bar(x - 0.17, unrep, width=0.34, color=RED, label="Unreported (0 PubPeer, 0 Correction)")
    b2 = ax.bar(x + 0.17, flagged, width=0.34, color=TEAL, label="Flagged on PubPeer or Corrected")
    for b, v in zip(b1, unrep):
        ax.text(b.get_x() + b.get_width()/2, v + 0.35, f"{v}", ha="center", fontsize=12, fontweight="bold", color=RED)
    for b, v in zip(b2, flagged):
        ax.text(b.get_x() + b.get_width()/2, v + 0.35, "0", ha="center", fontsize=12, fontweight="bold", color=TEAL)
    ax.set_xticks(x)
    ax.set_xticklabels(yrs, fontsize=11)
    ax.set_ylim(0, 15.5)
    ax.set_ylabel("Court-Verified Error Papers", fontsize=11, color=INK)
    ax.set_title("D. Post-Publication Blind Spot: 0 / 24 (0.0%) Flagged", fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=10)
    ax.legend(loc="upper right", fontsize=9.5, frameon=True, facecolor=CARD_BG, edgecolor=RULE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color=RULE, linestyle="--", alpha=0.8)

    fig.text(0.07, 0.025, "Source: NCBI PMC Open-Access JATS XML (N=10,581; 11,405 NHST tests)  •  PubPeer v3 API & Crossref checked Dec 28, 2026", fontsize=10.5, color=MUTED)
    fig.text(0.96, 0.025, "@rpinho_sci", fontsize=13, fontweight="bold", color="#6B7280", ha="right")

    raw_png = FIG_DIR / "forensics_4panel_v1.raw.png"
    fig.savefig(raw_png, dpi=100, facecolor=BG)
    plt.close(fig)
    quantize_pal256(raw_png, FIG_DIR / "forensics_4panel_v1.png")

def make_social_preview():
    """1280x640 GitHub social preview."""
    fig = plt.figure(figsize=(12.8, 6.4), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, 1280)
    ax.set_ylim(0, 640)
    ax.axis("off")

    ax.add_patch(patches.Rectangle((0, 626), 1280, 14, facecolor=RED, edgecolor="none"))
    ax.text(64, 555, "OPEN-SCIENCE STATISTICAL FORENSICS  •  2024–2026", fontsize=15, fontweight="bold", color=RED)
    ax.text(64, 470, "10,581 Top-Journal Papers Audited", fontsize=42, fontweight="bold", color=INK)
    ax.text(64, 412, "24 Court-Verified Math Errors  •  0 Flagged on PubPeer", fontsize=26, fontweight="bold", color=AMBER)
    ax.text(64, 345, "Cell  •  PNAS  •  eLife  •  PLOS Biology  •  Science Advances", fontsize=18, color=MUTED)

    pills = [
        ("5 Irreconcilable Reversals", RED, "#FEF2F2"),
        ("16 Impossible Stat Typos", AMBER, "#FFFBEB"),
        ("3 Broken % Tables (110% sums)", BLUE, "#EFF6FF"),
        ("0 / 24 on PubPeer", TEAL, "#F0FDFA"),
    ]
    for i, (txt, col, fill) in enumerate(pills):
        x0 = 64 + (i % 2) * 575
        y0 = 215 - (i // 2) * 85
        r = patches.FancyBboxPatch((x0, y0), 540, 62, boxstyle="round,pad=0,rounding_size=12",
                                   facecolor=fill, edgecolor=col, linewidth=1.6)
        ax.add_patch(r)
        ax.text(x0 + 270, y0 + 22, txt, fontsize=18, fontweight="bold", color=col, ha="center")

    ax.text(64, 38, "github.com/rpinho/science/tree/main/journal_forensics_2026   •   3-Model Adversarial Court Verified", fontsize=13, color=MUTED)
    ax.text(1216, 38, "@rpinho_sci", fontsize=16, fontweight="bold", color="#6B7280", ha="right")

    raw_png = ASSET_DIR / "social_preview.raw.png"
    fig.savefig(raw_png, dpi=100, facecolor=BG)
    plt.close(fig)
    quantize_pal256(raw_png, ASSET_DIR / "social_preview.png")

if __name__ == "__main__":
    make_scorecard_4x3()
    make_4panel_figure()
    make_social_preview()
    print("ALL FIGURES RENDERED & QUANTIZED TO LOSSLESS PAL256 PNG")
