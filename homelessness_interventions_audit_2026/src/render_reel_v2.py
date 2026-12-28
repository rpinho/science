#!/usr/bin/env python3
"""
Warm-white (#FAF9F6) editorial Economist / NYT / Nature animated data-journalism
native 9:16 vertical Reel (1080x1920, 30fps) for the Homelessness Spending Audit (launch_v4).

Reuses the exact 27.92s natural 1.0x Charon audio track and beats.json.
100% procedural Python 2D editorial charts (zero 3D wireframes, zero AI b-roll).
Zero jargon, zero abbreviations, zero em dashes, zero partisanship.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Constants & Paths
# ---------------------------------------------------------------------------
W, H = 1080, 1920
FPS = 30

BASE_DIR = Path(__file__).resolve().parent.parent
LAUNCH_DIR = BASE_DIR / "launch_v4"
WORK_DIR = Path("/tmp/homelessness_reel")
AUDIO_M4A = WORK_DIR / "audio_final.m4a"
BEATS_JSON = WORK_DIR / "beats.json"
OUT_MP4 = LAUNCH_DIR / "homelessness_audit_reel_v2_9x16.mp4"
QC_DIR = LAUNCH_DIR / "reel_v2_qc_kf"

BEATS = json.loads(BEATS_JSON.read_text(encoding="utf-8"))
DURATION = float(BEATS["duration_s"])
TOTAL_FRAMES = int(round(DURATION * FPS))

# Warm-white Economist / NYT / Nature editorial palette (matches card1_homelessness_v4_card_pal256.png)
BG_PAPER = (250, 249, 246)       # #FAF9F6
WHITE = (255, 255, 255)          # #FFFFFF
INK = (15, 23, 42)               # #0F172A
INK_BODY = (51, 65, 85)          # #334155
INK_MUTED = (100, 116, 139)      # #64748B
BORDER = (226, 232, 240)         # #E2E8F0
BORDER_STRONG = (203, 213, 225)  # #CBD5E1
GRAY_BAR = (148, 163, 184)       # #94A3B8
GRAY_LIGHT = (241, 245, 249)     # #F1F5F9

BLUE_EDIT = (29, 78, 216)        # #1D4ED8
BLUE_TINT = (239, 246, 255)      # #EFF6FF
EMERALD = (21, 128, 61)          # #15803D
EMERALD_LIGHT = (134, 239, 172)  # #86EFAC
EMERALD_TINT = (236, 253, 245)   # #ECFDF5
AMBER = (180, 83, 9)             # #B45309
AMBER_LIGHT = (252, 211, 77)     # #FCD34D
AMBER_TINT = (255, 251, 235)     # #FFFBEB
CRIMSON = (185, 28, 28)          # #B91C1C
CRIMSON_LIGHT = (252, 165, 165)  # #FCA5A5
CRIMSON_TINT = (254, 242, 242)   # #FEF2F2

FONT_AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
FONT_GEORGIA = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"

# Real US HUD annual homelessness totals (2007-2025, excluding 2021 partial pandemic unsheltered count)
HUD_SERIES = [
    (2007, 647258),
    (2008, 639784),
    (2009, 630227),
    (2010, 637077),
    (2011, 623788),
    (2012, 621553),
    (2013, 590364),
    (2014, 576450),
    (2015, 564708),
    (2016, 549928),
    (2017, 550996),
    (2018, 552830),
    (2019, 567715),
    (2020, 580466),
    (2022, 582462),
    (2023, 653104),
    (2024, 771480),
    (2025, 745652),
]

# Synced captions (exact match to 72-word Charon VO)
CAPTIONS = [
    (0.05, 2.25, "Does homelessness spending actually work?"),
    (2.36, 5.95, "I audited 18 years of US data across 408 regions,"),
    (5.95, 8.80, "California's $24 billion audit,"),
    (8.80, 12.00, "and 5 randomized trials covering 6,037 people."),
    (12.14, 13.45, "Both sides are half-right."),
    (13.49, 16.40, "Housing First keeps 2.4 times more people housed."),
    (16.49, 20.55, "But it does not pay for itself, offsetting 46% to 69% of costs,"),
    (20.62, 22.10, "while addiction gains varied."),
    (22.18, 25.05, "California proved only 2 of 5 programs cost-effective,"),
    (25.12, 27.65, "and 13% of shelter stays ended in permanent homes."),
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def get_font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key not in _FONT_CACHE:
        if weight == "bold":
            _FONT_CACHE[key] = ImageFont.truetype(FONT_AVENIR, size, index=0)
        elif weight == "demi":
            _FONT_CACHE[key] = ImageFont.truetype(FONT_AVENIR, size, index=2)
        elif weight == "medium":
            _FONT_CACHE[key] = ImageFont.truetype(FONT_AVENIR, size, index=5)
        elif weight == "serif" and os.path.exists(FONT_GEORGIA):
            _FONT_CACHE[key] = ImageFont.truetype(FONT_GEORGIA, size)
        else:
            _FONT_CACHE[key] = ImageFont.truetype(FONT_AVENIR, size, index=7)
    return _FONT_CACHE[key]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def ease_out(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ramp(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t0 else 0.0
    return ease_in_out((t - t0) / (t1 - t0))


def draw_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int] = WHITE,
    outline: tuple[int, int, int] = BORDER,
    radius: int = 18,
    width: int = 2,
    stripe_color: tuple[int, int, int] | None = None,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    if stripe_color is not None:
        x0, y0, _, y1 = box
        draw.rounded_rectangle((x0 + 10, y0 + 14, x0 + 20, y1 - 14), radius=4, fill=stripe_color)


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg: tuple[int, int, int],
    fg: tuple[int, int, int] = WHITE,
    font_size: int = 24,
) -> int:
    font = get_font("bold", font_size)
    tw = draw.textlength(text, font=font)
    pw = int(tw) + 40
    ph = font_size + 18
    draw.rounded_rectangle((x, y, x + pw, y + ph), radius=ph // 2, fill=bg)
    draw.text((x + 20, y + 7), text, font=font, fill=fg)
    return x + pw


def draw_wrapped_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int],
    pad_x: int = 28,
    line_gap: int = 10,
) -> None:
    x0, y0, x1, y1 = box
    max_w = (x1 - x0) - 2 * pad_x
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if draw.textlength(cand, font=font) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    bbox = font.getbbox("Ag")
    lh = bbox[3] - bbox[1]
    total_h = len(lines) * lh + max(0, len(lines) - 1) * line_gap
    cy = y0 + ((y1 - y0) - total_h) // 2 - 2
    for line in lines:
        draw.text((x0 + pad_x, cy), line, font=font, fill=fill)
        cy += lh + line_gap


# ---------------------------------------------------------------------------
# Beat Renderers (Warm-White Editorial Data Journalism)
# ---------------------------------------------------------------------------
def render_beat1(draw: ImageDraw.ImageDraw, t: float) -> None:
    """Beat 1 (0 - 13.49s): Real 2007-2025 US homelessness line chart + 3 audit-scale cards."""
    # Main chart card (y=350..960)
    draw_card(draw, (60, 345, W - 60, 965), fill=WHITE, outline=BORDER_STRONG, radius=22, width=2)

    # Chart header + live big counter
    draw.text((96, 372), "US HOMELESSNESS COUNT (2007 TO 2025)", font=get_font("bold", 26), fill=INK_MUTED)
    cnt_prog = ease_out(clamp(t / 2.6))
    val = int(round(745652 * cnt_prog))
    draw.text((96, 404), f"{val:,}", font=get_font("bold", 82), fill=INK)

    # Trend badge to the right of counter
    draw.text((515, 418), "Down 3% from 2024", font=get_font("demi", 27), fill=EMERALD)
    draw.text((515, 454), "Still up 15% since 2007", font=get_font("bold", 27), fill=CRIMSON)

    # Line chart axes area
    cx0, cy0, cx1, cy1 = 158, 535, W - 110, 888
    ymin, ymax = 500000, 800000
    xmin, xmax = 2007, 2025

    def to_xy(yr: float, v: float) -> tuple[float, float]:
        px = cx0 + (yr - xmin) / (xmax - xmin) * (cx1 - cx0)
        py = cy1 - (v - ymin) / (ymax - ymin) * (cy1 - cy0)
        return px, py

    # Subtle horizontal gridlines + Y labels
    f_ax = get_font("medium", 22)
    for ytick, lbl in [(500000, "500k"), (600000, "600k"), (700000, "700k"), (800000, "800k")]:
        _, py = to_xy(xmin, ytick)
        draw.line([(cx0, py), (cx1, py)], fill=BORDER, width=2)
        tw = draw.textlength(lbl, font=f_ax)
        draw.text((cx0 - tw - 16, py - 13), lbl, font=f_ax, fill=INK_MUTED)

    # X-axis year ticks
    for yr in (2007, 2012, 2016, 2020, 2025):
        px, _ = to_xy(yr, ymin)
        s = str(yr)
        tw = draw.textlength(s, font=f_ax)
        draw.text((px - tw / 2, cy1 + 14), s, font=f_ax, fill=INK_MUTED)

    # Animated line drawing left-to-right over 0.3s..3.2s
    line_prog = ease_out(clamp((t - 0.25) / 2.8))
    pts = [to_xy(yr, v) for yr, v in HUD_SERIES]
    n_segs = len(pts) - 1
    draw_f = line_prog * n_segs
    drawn_pts: list[tuple[float, float]] = [pts[0]]
    for i in range(n_segs):
        if draw_f >= i + 1:
            drawn_pts.append(pts[i + 1])
        elif draw_f > i:
            frac = draw_f - i
            p0, p1 = pts[i], pts[i + 1]
            drawn_pts.append((p0[0] + (p1[0] - p0[0]) * frac, p0[1] + (p1[1] - p0[1]) * frac))
            break

    # Light editorial tint under curve
    if len(drawn_pts) >= 2:
        poly = [(drawn_pts[0][0], cy1)] + drawn_pts + [(drawn_pts[-1][0], cy1)]
        draw.polygon(poly, fill=(219, 234, 254))
        # Redraw gridlines faintly over fill
        for ytick in (600000, 700000):
            _, py = to_xy(xmin, ytick)
            draw.line([(cx0, py), (cx1, py)], fill=(203, 213, 225), width=1)
        # Bold editorial curve
        draw.line(drawn_pts, fill=BLUE_EDIT, width=6, joint="curve")
        # Endpoint dot
        ex, ey = drawn_pts[-1]
        draw.ellipse((ex - 11, ey - 11, ex + 11, ey + 11), fill=CRIMSON, outline=WHITE, width=3)

        # Callout annotations once curve finishes
        if line_prog > 0.92:
            # 2016 low
            lx, ly = to_xy(2016, 549928)
            draw.text((lx - 58, ly + 12), "2016 low: 550k", font=get_font("demi", 21), fill=INK_MUTED)
            # 2025 label cleanly above 2024/2025 peak
            draw.text((ex - 142, ey - 72), "2025: 746k", font=get_font("bold", 24), fill=CRIMSON)

    draw.text((96, 926), "Source: US HUD Point-in-Time counts (excludes partial 2021 pandemic count)", font=get_font("medium", 20), fill=INK_MUTED)

    # 3 Audit-scale pill cards (y=990..1270) lighting up in sync with VO
    cards = [
        (2.35, "408 US REGIONS", "18 years of national housing and count data", BLUE_EDIT, BLUE_TINT),
        (5.90, "CALIFORNIA $24 BILLION AUDIT", "State Auditor review + 321,180 placements", AMBER, AMBER_TINT),
        (8.75, "5 RANDOMIZED TRIALS", "6,037 adults and families audited", EMERALD, EMERALD_TINT),
    ]
    for idx, (st, title, desc, accent, tint) in enumerate(cards):
        lit = ramp(t, st, st + 0.40)
        y0 = 992 + idx * 96
        y1 = y0 + 82
        bg = tint if lit > 0.4 else WHITE
        out = accent if lit > 0.4 else BORDER_STRONG
        draw_card(draw, (60, y0, W - 60, y1), fill=bg, outline=out, radius=16, width=3 if lit > 0.4 else 2, stripe_color=accent if lit > 0.2 else GRAY_BAR)
        draw.text((100, y0 + 11), title, font=get_font("bold", 28), fill=INK if lit > 0.2 else INK_MUTED)
        draw.text((100, y0 + 44), desc, font=get_font("medium", 23), fill=INK_BODY if lit > 0.2 else INK_MUTED)

    # Editorial pivot banner at 12.14s
    hr = ramp(t, BEATS["beat1_halfright_start"], BEATS["beat1_halfright_start"] + 0.30)
    if hr > 0.05:
        draw_card(draw, (110, 1298, W - 110, 1388), fill=INK, outline=INK, radius=18, width=2)
        msg = "BOTH SIDES OF THE DEBATE ARE HALF-RIGHT"
        f_hr = get_font("bold", 34)
        mw = draw.textlength(msg, font=f_hr)
        draw.text(((W - mw) / 2, 1322), msg, font=f_hr, fill=AMBER_LIGHT)


def render_beat2(draw: ImageDraw.ImageDraw, t: float) -> None:
    """Beat 2 (13.49 - 16.49s): WORKS · 2.4x MORE + animated horizontal paired RCT bars."""
    dt = max(0.0, t - BEATS["beat2_works_start"])
    bar_p = ease_out(clamp(dt / 1.05))

    # Top hero verdict card (y=345..545)
    draw_card(draw, (60, 345, W - 60, 545), fill=EMERALD_TINT, outline=EMERALD, radius=22, width=3, stripe_color=EMERALD)
    draw_pill(draw, 102, 374, "WORKS", EMERALD, WHITE, 26)
    draw.text((284, 360), "2.4x MORE", font=get_font("bold", 78), fill=EMERALD)
    draw.text((102, 464), "Housing First keeps people stably housed", font=get_font("bold", 34), fill=INK)

    # Main animated RCT comparison chart card (y=575..1375)
    draw_card(draw, (60, 575, W - 60, 1375), fill=WHITE, outline=BORDER_STRONG, radius=22, width=2)
    draw.text((96, 608), "SHARE OF PEOPLE STABLY HOUSED IN RANDOMIZED TRIALS", font=get_font("bold", 25), fill=INK_MUTED)

    # Inline color key
    draw.rounded_rectangle((96, 654, 128, 678), radius=6, fill=EMERALD)
    draw.text((140, 652), "Housing First", font=get_font("bold", 25), fill=INK)
    draw.rounded_rectangle((360, 654, 392, 678), radius=6, fill=GRAY_BAR)
    draw.text((404, 652), "Usual care", font=get_font("demi", 25), fill=INK_BODY)

    trials = [
        ("CANADA RANDOMIZED TRIAL", "At Home / Chez Soi (2,148 people, 24 months)", 71, 29, 725),
        ("SANTA CLARA RANDOMIZED TRIAL", "Project Welcome Home (423 people, chronically homeless)", 86, 36, 1055),
    ]

    bx0 = 96
    max_bw = 740
    for title, sub, hf_pct, uc_pct, y0 in trials:
        draw.text((96, y0), title, font=get_font("bold", 31), fill=INK)
        draw.text((96, y0 + 38), sub, font=get_font("medium", 24), fill=INK_MUTED)

        # Housing First bar
        by1 = y0 + 88
        w_hf = int(max_bw * (hf_pct / 100.0) * bar_p)
        draw.rounded_rectangle((bx0, by1, bx0 + max_bw, by1 + 66), radius=12, fill=GRAY_LIGHT)
        if w_hf > 12:
            draw.rounded_rectangle((bx0, by1, bx0 + w_hf, by1 + 66), radius=12, fill=EMERALD)
            if w_hf > 190:
                draw.text((bx0 + 20, by1 + 17), "Housing First", font=get_font("bold", 26), fill=WHITE)
        draw.text((bx0 + max_bw + 20, by1 + 11), f"{int(round(hf_pct * bar_p))}%", font=get_font("bold", 38), fill=EMERALD)

        # Usual care bar
        by2 = by1 + 82
        w_uc = int(max_bw * (uc_pct / 100.0) * bar_p)
        draw.rounded_rectangle((bx0, by2, bx0 + max_bw, by2 + 66), radius=12, fill=GRAY_LIGHT)
        if w_uc > 12:
            draw.rounded_rectangle((bx0, by2, bx0 + w_uc, by2 + 66), radius=12, fill=GRAY_BAR)
            if w_uc > 155:
                draw.text((bx0 + 20, by2 + 17), "Usual care", font=get_font("bold", 25), fill=WHITE)
        draw.text((bx0 + max_bw + 20, by2 + 11), f"{int(round(uc_pct * bar_p))}%", font=get_font("bold", 38), fill=INK_MUTED)


def render_beat3(draw: ImageDraw.ImageDraw, t: float) -> None:
    """Beat 3 (16.49 - 22.18s): MIXED · Cost offsets stacked bar + addiction & mental health."""
    dt = max(0.0, t - BEATS["beat3_mixed_start"])
    bar_p = ease_out(clamp(dt / 1.05))

    # Top hero card (y=345..545)
    draw_card(draw, (60, 345, W - 60, 545), fill=AMBER_TINT, outline=AMBER, radius=22, width=3, stripe_color=AMBER)
    draw_pill(draw, 102, 372, "MIXED", AMBER, WHITE, 26)
    draw.text((262, 368), "DOES NOT PAY FOR ITSELF", font=get_font("bold", 45), fill=AMBER)
    draw.text((102, 446), "Lower emergency room, shelter, and jail bills", font=get_font("demi", 31), fill=INK)
    draw.text((102, 486), "offset 46% to 69% of program costs.", font=get_font("bold", 31), fill=INK)

    # Stacked cost-offset chart card (y=575..1075)
    draw_card(draw, (60, 575, W - 60, 1085), fill=WHITE, outline=BORDER_STRONG, radius=22, width=2)
    draw.text((96, 608), "SHARE OF PROGRAM COST RECOVERED VS NET COST", font=get_font("bold", 25), fill=INK_MUTED)

    # Key
    draw.rounded_rectangle((96, 652, 128, 676), radius=6, fill=EMERALD)
    draw.text((140, 650), "Savings recovered", font=get_font("bold", 24), fill=INK)
    draw.rounded_rectangle((395, 652, 427, 676), radius=6, fill=AMBER)
    draw.text((439, 650), "Net taxpayer cost remaining", font=get_font("bold", 24), fill=INK)

    rows = [
        ("CANADA HIGH-NEED GROUP", 69, "69% recovered", "31% net cost", 718),
        ("CANADA MODERATE-NEED GROUP", 46, "46% recovered", "54% net cost", 844),
        ("DENVER TRIAL (INCLUDING JAIL)", 50, "~50% recovered", "~50% net cost", 970),
    ]
    bx0 = 96
    total_w = W - 192
    for label, pct, left_lbl, right_lbl, y0 in rows:
        draw.text((bx0, y0), label, font=get_font("bold", 25), fill=INK)
        by = y0 + 36
        bh = 62
        w_rec = int(total_w * (pct / 100.0) * bar_p)
        # Full remaining net cost bar
        draw.rounded_rectangle((bx0, by, bx0 + total_w, by + bh), radius=12, fill=(254, 243, 199), outline=AMBER, width=2)
        if w_rec > 16:
            draw.rounded_rectangle((bx0, by, bx0 + w_rec, by + bh), radius=12, fill=EMERALD)
            if w_rec > 200:
                draw.text((bx0 + 18, by + 16), left_lbl, font=get_font("bold", 24), fill=WHITE)
        rw = draw.textlength(right_lbl, font=get_font("bold", 24))
        draw.text((bx0 + total_w - rw - 18, by + 16), right_lbl, font=get_font("bold", 24), fill=AMBER)

    # Addiction & mental health card (y=1115..1375) highlights at 20.62s
    add_lit = ramp(t, BEATS["beat3_addiction_start"] - 0.15, BEATS["beat3_addiction_start"] + 0.30)
    bg = AMBER_TINT if add_lit > 0.35 else WHITE
    out = AMBER if add_lit > 0.35 else BORDER_STRONG
    draw_card(draw, (60, 1115, W - 60, 1375), fill=bg, outline=out, radius=22, width=3 if add_lit > 0.35 else 2, stripe_color=AMBER)
    draw_pill(draw, 102, 1142, "VARIED", AMBER, WHITE, 24)
    draw.text((255, 1142), "ADDICTION AND MENTAL HEALTH", font=get_font("bold", 31), fill=INK)
    draw.text((102, 1206), "Housing is not a clinical cure-all.", font=get_font("bold", 30), fill=AMBER)
    draw.text((102, 1252), "Quality of life stayed flat in Canada's moderate-need group,", font=get_font("medium", 26), fill=INK_BODY)
    draw.text((102, 1290), "while families saw lower psychological distress.", font=get_font("medium", 26), fill=INK_BODY)


def render_beat4(draw: ImageDraw.ImageDraw, t: float) -> None:
    """Beat 4 (22.18 - 27.92s): DATA GAPS 5-slot CA audit + social workers + 13% shelter + navy verdict."""
    dt = max(0.0, t - BEATS["beat4_gaps_start"])
    slot_p = ease_out(clamp(dt / 0.90))

    # Top hero card (y=345..535)
    draw_card(draw, (60, 345, W - 60, 535), fill=CRIMSON_TINT, outline=CRIMSON, radius=22, width=3, stripe_color=CRIMSON)
    draw_pill(draw, 102, 372, "DATA GAPS", CRIMSON, WHITE, 25)
    draw.text((314, 366), "ONLY 2 OF 5 PROVED", font=get_font("bold", 46), fill=CRIMSON)
    draw.text((102, 444), "California $24 billion audit (5 years): 3 of 5 programs", font=get_font("demi", 29), fill=INK)
    draw.text((102, 480), "lacked outcome data to judge cost-effectiveness.", font=get_font("bold", 29), fill=INK)

    # 5-Slot California Audit Program Bar Card (y=560..840)
    draw_card(draw, (60, 560, W - 60, 845), fill=WHITE, outline=BORDER_STRONG, radius=22, width=2)
    draw.text((96, 588), "FIVE CALIFORNIA PROGRAMS AUDITED ($24 BILLION)", font=get_font("bold", 25), fill=INK_MUTED)

    sx0 = 96
    gap = 18
    sw = (W - 192 - 4 * gap) // 5
    sy0, sy1 = 640, 770
    for i in range(5):
        x0 = sx0 + i * (sw + gap)
        x1 = x0 + sw
        proved = i < 2
        reveal = clamp((slot_p * 5.0) - i)
        if reveal > 0.02:
            if proved:
                draw.rounded_rectangle((x0, sy0, x1, sy1), radius=14, fill=EMERALD)
                draw.text((x0 + 22, sy0 + 28), f"#{i + 1}", font=get_font("bold", 36), fill=WHITE)
                draw.text((x0 + 22, sy0 + 76), "PROVED", font=get_font("bold", 22), fill=EMERALD_LIGHT)
            else:
                draw.rounded_rectangle((x0, sy0, x1, sy1), radius=14, fill=(226, 232, 240), outline=(100, 116, 139), width=3)
                draw.text((x0 + 22, sy0 + 28), f"#{i + 1}", font=get_font("bold", 36), fill=INK_BODY)
                draw.text((x0 + 22, sy0 + 76), "NO DATA", font=get_font("bold", 22), fill=INK_MUTED)
        else:
            draw.rounded_rectangle((x0, sy0, x1, sy1), radius=14, fill=GRAY_LIGHT, outline=BORDER, width=2)

    draw.text((96, 792), "2 green: proved cost-effective", font=get_font("bold", 24), fill=EMERALD)
    draw.text((515, 792), "3 gray: lacked tracking data", font=get_font("bold", 24), fill=INK_BODY)

    # Row 1: Social workers without priority vouchers (y=868..995)
    draw_card(draw, (60, 868, W - 60, 995), fill=AMBER_TINT, outline=AMBER, radius=18, width=2, stripe_color=AMBER)
    draw.text((100, 886), "SOCIAL WORKERS WITHOUT PRIORITY VOUCHERS", font=get_font("bold", 26), fill=AMBER)
    draw.text((100, 926), "Inconclusive: +7% days housed in the Veterans trial", font=get_font("demi", 27), fill=INK)

    # Row 2: Temporary shelter exits 13% (y=1018..1178) highlights at 25.12s
    sh_lit = ramp(t, BEATS["beat4_shelter_start"] - 0.1, BEATS["beat4_shelter_start"] + 0.30)
    draw_card(draw, (60, 1018, W - 60, 1188), fill=CRIMSON_TINT if sh_lit > 0.3 else WHITE, outline=CRIMSON, radius=18, width=3 if sh_lit > 0.3 else 2, stripe_color=CRIMSON)
    draw.text((100, 1036), "TEMPORARY SHELTER EXITS TO PERMANENT HOMES", font=get_font("bold", 26), fill=CRIMSON)
    draw.text((100, 1072), "13%", font=get_font("bold", 54), fill=CRIMSON)
    draw.text((238, 1082), "of stays ended in permanent homes", font=get_font("bold", 29), fill=INK)
    draw.text((238, 1122), "Across 321,180 California placements over 5 years", font=get_font("medium", 24), fill=INK_BODY)

    # Deep Navy Bottom-Line Verdict Card (matches card1_homelessness_v4_card_pal256.png!)
    draw_card(draw, (60, 1214, W - 60, 1384), fill=INK, outline=INK, radius=20, width=2)
    draw.text((96, 1236), "BOTTOM LINE", font=get_font("bold", 23), fill=AMBER_LIGHT)
    draw.text((96, 1268), "Housing First works for housing,", font=get_font("bold", 36), fill=EMERALD_LIGHT)
    draw.text((96, 1316), "not as a budget-neutral cure-all.", font=get_font("bold", 34), fill=WHITE)


# ---------------------------------------------------------------------------
# Full Frame Composition
# ---------------------------------------------------------------------------
def render_frame(frame_idx: int) -> bytes:
    t = frame_idx / FPS

    b2 = BEATS["beat2_works_start"]
    b3 = BEATS["beat3_mixed_start"]
    b4 = BEATS["beat4_gaps_start"]

    if t < b2:
        accent = BLUE_EDIT
        beat_idx = 1
    elif t < b3:
        accent = EMERALD
        beat_idx = 2
    elif t < b4:
        accent = AMBER
        beat_idx = 3
    else:
        accent = CRIMSON
        beat_idx = 4

    img = Image.new("RGB", (W, H), BG_PAPER)
    draw = ImageDraw.Draw(img)

    # Top editorial masthead bar (y=66, guarantees high vertical fill!)
    draw.rectangle((60, 66, W - 60, 74), fill=INK)
    draw.rectangle((60, 66, 300, 74), fill=accent)

    # Top-left kicker & top-right safe @rpinho_sci watermark
    draw.text((60, 90), "OPEN SCIENCE AUDIT  ·  2026", font=get_font("bold", 22), fill=accent)
    wm = "@rpinho_sci"
    f_wm = get_font("demi", 27)
    wm_w = draw.textlength(wm, font=f_wm)
    draw.text((W - 60 - wm_w, 86), wm, font=f_wm, fill=INK_MUTED)

    # Crisp editorial headline (y=132..320)
    draw.text((60, 132), "Does Homelessness", font=get_font("bold", 68), fill=INK)
    draw.text((60, 206), "Spending Actually Work?", font=get_font("bold", 68), fill=accent)
    draw.text((60, 290), "408 US regions · 18 years · 5 audited randomized trials", font=get_font("demi", 27), fill=INK_BODY)

    # Beat content
    if beat_idx == 1:
        render_beat1(draw, t)
    elif beat_idx == 2:
        render_beat2(draw, t)
    elif beat_idx == 3:
        render_beat3(draw, t)
    else:
        render_beat4(draw, t)

    # Synced editorial caption card in safe zone (x=56..932, y=1422..1590)
    active_cap = ""
    for c0, c1, ctxt in CAPTIONS:
        if c0 <= t <= c1:
            active_cap = ctxt
            break
    if active_cap:
        draw_card(draw, (56, 1422, 932, 1590), fill=WHITE, outline=accent, radius=18, width=3)
        draw_wrapped_centered(draw, active_cap, get_font("bold", 36), (56, 1422, 932, 1590), INK)

    # Bottom editorial progress bar & source footer (y=1618..1735)
    prog = clamp(t / DURATION)
    draw_card(draw, (56, 1618, 932, 1732), fill=WHITE, outline=BORDER_STRONG, radius=16, width=2)
    tx0, tx1 = 80, 908
    draw.rounded_rectangle((tx0, 1640, tx1, 1652), radius=6, fill=GRAY_LIGHT)
    draw.rounded_rectangle((tx0, 1640, tx0 + int((tx1 - tx0) * prog), 1652), radius=6, fill=accent)
    draw.text((80, 1666), "Full open data & code: github.com/rpinho/science", font=get_font("bold", 24), fill=INK)
    draw.text((80, 1698), "5 audited trials (6,037 people) · US HUD · California State Auditor", font=get_font("medium", 20), fill=INK_MUTED)

    # Bottom editorial rule (y=1844, ensures full-bleed vertical fill >= 0.90!)
    draw.rectangle((60, 1844, W - 60, 1850), fill=BORDER_STRONG)
    draw.rectangle((60, 1844, 60 + int((W - 120) * prog), 1850), fill=accent)

    return img.tobytes()


def main() -> None:
    t0 = time.time()
    print(f"Rendering v2 warm-white editorial Reel: {TOTAL_FRAMES} frames ({DURATION:.2f}s @ {FPS}fps, {W}x{H})...")

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", str(AUDIO_M4A),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(OUT_MP4),
    ]

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    workers = min(8, os.cpu_count() or 4)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for idx, frame_bytes in enumerate(ex.map(render_frame, range(TOTAL_FRAMES), chunksize=16)):
            proc.stdin.write(frame_bytes)
            if (idx + 1) % 200 == 0 or idx + 1 == TOTAL_FRAMES:
                print(f"  [{idx + 1}/{TOTAL_FRAMES}] elapsed={time.time() - t0:.1f}s", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with {ret}")

    # Extract 5 QC keyframes spanning all 4 beats
    QC_DIR.mkdir(parents=True, exist_ok=True)
    kf_times = [
        ("kf1_hook_linechart.png", 2.8),
        ("kf2_audit_pivot.png", 12.6),
        ("kf3_works_rct_bars.png", 15.2),
        ("kf4_mixed_cost_stack.png", 21.2),
        ("kf5_gaps_5slots_verdict.png", 26.2),
    ]
    for name, ts in kf_times:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{ts:.2f}",
            "-i", str(OUT_MP4),
            "-frames:v", "1",
            str(QC_DIR / name),
        ])

    print(f"DONE: {OUT_MP4} ({OUT_MP4.stat().st_size / 1e6:.2f} MB) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
