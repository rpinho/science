#!/usr/bin/env python3
"""Render 4:3 (1200x900) Warm Editorial SIGNAL vs NOISE scorecard PNG directly from audit_summary.json."""
import json
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SUMMARY_PATH = os.path.join(BASE_DIR, "results", "audit_summary.json")
os.makedirs(ASSETS_DIR, exist_ok=True)
RAW_PNG = os.path.join(ASSETS_DIR, "_raw_scorecard.png")
OUT_PNG = os.path.join(ASSETS_DIR, "x_algorithm_signal_vs_noise_v1_pal256.png")

W, H = 1200, 900
BG = (250, 250, 247)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
BORDER = (226, 232, 240)

GREEN_HDR = (15, 118, 110)
GREEN_BG = (236, 253, 245)
GREEN_DARK = (6, 95, 70)
GREEN_BDR = (167, 243, 208)

RED_HDR = (185, 28, 28)
RED_BG = (254, 242, 242)
RED_DARK = (153, 27, 27)
RED_BDR = (254, 202, 202)


def load_font(size: int, bold: bool = False):
    candidates = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]
        if bold
        else ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_rounded_rect(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def main():
    d = json.load(open(SUMMARY_PATH, encoding="utf-8"))
    by_f = {t["factor"]: t for t in d["formal_tests"]}
    rep = d["reply_media_paired"]
    coh = d["cohort"]

    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = load_font(38, bold=True)
    f_sub = load_font(21, bold=False)
    f_col_hdr = load_font(23, bold=True)
    f_item = load_font(22, bold=True)
    f_stat = load_font(20, bold=True)
    f_note = load_font(17, bold=False)
    f_foot = load_font(16, bold=False)
    f_wm = load_font(18, bold=True)

    draw.text((44, 28), "X ALGORITHM AUDIT: SIGNAL VS. NOISE", fill=INK, font=f_title)
    draw.text(
        (44, 78),
        f"{coh['mature_roots_analyzed']:,} mature posts across {coh['accounts_normalized_creators']} creators ({coh['raw_tweets_total_loaded']:,} loaded) + open-source X code",
        fill=MUTED,
        font=f_sub,
    )
    draw.line([(44, 116), (W - 44, 116)], fill=BORDER, width=2)

    works_rows = [
        ("Self-reply threads", f"{by_f['Self-Reply Thread (>=1 vs 0)']['fe_beta_z']:+.2f} SD", "Strongest link (reverse causation possible)"),
        ("Native video", f"{by_f['Native Video (vs non-video)']['fe_beta_z']:+.2f} SD", "Holds after adjusting for length & spacing"),
        ("Long-form (>280 chars)", f"{by_f['Long-form >280 vs <=280']['fe_beta_z']:+.2f} SD", "Holds in joint model across all 7 niches"),
        ("Any media vs text-only", f"{by_f['Any Media vs Text-Only']['fe_beta_z']:+.2f} SD", "Univariate; driven mainly by native video"),
        ("Visual replies (chart/img)", f"{rep['med_paired_lift']:.2f}x reach", f"Paired median across {rep['n_paired_authors']} creators"),
        ("Space posts 3+ hours", f"{by_f['Spacing <3h vs >=3h']['fe_beta_z']:+.2f} SD dip", "Under-3h dip consistent with batch decay"),
    ]

    noise_rows = [
        ("Daily post cap (3h+ apart)", "NO EFFECT DET.", "No 24h counter in code; 4th+ post +0.04 SD"),
        ("Magic posting hour", "NO EFFECT DET.", "6 Eastern Time blocks: no effect detected"),
        ("Multi-image carousels", "NO EFFECT DET.", "No effect detected vs text-only"),
        ("Hashtags", "NO EFFECT DET.", "Slightly negative; rarer in 10x+ outliers"),
        ("9:16 vs 16:9 video", "UNRESOLVED", "30 creators; clustered interval spans zero"),
        ("External links (adjusted)", "UNRESOLVED", "No code ban; suggestive dip, CI spans zero"),
    ]

    col_w = 544
    gap = 24
    x_left = 44
    x_right = x_left + col_w + gap
    y_top = 134
    hdr_h = 54

    draw_rounded_rect(draw, [x_left, y_top, x_left + col_w, y_top + hdr_h], 10, fill=GREEN_HDR)
    draw.text((x_left + 18, y_top + 14), "HIGHER-REACH SIGNALS (FE)", fill=(255, 255, 255), font=f_col_hdr)

    draw_rounded_rect(draw, [x_right, y_top, x_right + col_w, y_top + hdr_h], 10, fill=RED_HDR)
    draw.text((x_right + 18, y_top + 14), "NO EFFECT DETECTED / UNRESOLVED", fill=(255, 255, 255), font=f_col_hdr)

    row_h = 98
    row_gap = 10
    y_start = y_top + hdr_h + 12

    for i, (label, badge, note) in enumerate(works_rows):
        ry = y_start + i * (row_h + row_gap)
        draw_rounded_rect(draw, [x_left, ry, x_left + col_w, ry + row_h], 10, fill=GREEN_BG, outline=GREEN_BDR, width=2)
        draw.text((x_left + 18, ry + 14), label, fill=INK, font=f_item)
        bw = draw.textlength(badge, font=f_stat) + 22
        bx = x_left + col_w - bw - 14
        draw_rounded_rect(draw, [bx, ry + 11, bx + bw, ry + 45], 7, fill=GREEN_HDR)
        draw.text((bx + 11, ry + 16), badge, fill=(255, 255, 255), font=f_stat)
        draw.text((x_left + 18, ry + 56), note, fill=GREEN_DARK, font=f_note)

    for i, (label, badge, note) in enumerate(noise_rows):
        ry = y_start + i * (row_h + row_gap)
        draw_rounded_rect(draw, [x_right, ry, x_right + col_w, ry + row_h], 10, fill=RED_BG, outline=RED_BDR, width=2)
        draw.text((x_right + 18, ry + 14), label, fill=INK, font=f_item)
        bw = draw.textlength(badge, font=f_stat) + 22
        bx = x_right + col_w - bw - 14
        draw_rounded_rect(draw, [bx, ry + 11, bx + bw, ry + 45], 7, fill=RED_HDR)
        draw.text((bx + 11, ry + 16), badge, fill=(255, 255, 255), font=f_stat)
        draw.text((x_right + 18, ry + 56), note, fill=RED_DARK, font=f_note)

    draw.line([(44, H - 50), (W - 44, H - 50)], fill=BORDER, width=1)
    draw.text(
        (44, H - 36),
        "Observational within-author fixed effects (140 creators) + xai-org/x-algorithm (3/3 placebos passed)",
        fill=MUTED,
        font=f_foot,
    )
    wm = "@rpinho_sci"
    wm_w = draw.textlength(wm, font=f_wm)
    draw.text((W - 44 - wm_w, H - 38), wm, fill=(100, 116, 139), font=f_wm)

    img.save(RAW_PNG, "PNG")
    pal = os.path.join(ASSETS_DIR, "_pal.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", RAW_PNG, "-vf", "palettegen=max_colors=256:stats_mode=full", pal], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", RAW_PNG, "-i", pal, "-lavfi", "paletteuse=dither=none", OUT_PNG], check=True)
    os.remove(RAW_PNG)
    os.remove(pal)

    tmp_jpg = os.path.join(ASSETS_DIR, "_tmp_q85.jpg")
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", OUT_PNG, "--out", tmp_jpg], check=True, stdout=subprocess.DEVNULL)
    png_b = os.path.getsize(OUT_PNG)
    jpg_b = os.path.getsize(tmp_jpg)
    os.remove(tmp_jpg)
    ratio = png_b / jpg_b
    print(f"Rendered {OUT_PNG}: {png_b} bytes vs Q85 JPG {jpg_b} bytes (ratio={ratio:.3f}, gate <0.50: {'PASS' if ratio < 0.50 else 'FAIL'})")


if __name__ == "__main__":
    main()
