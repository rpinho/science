#!/usr/bin/env python3
"""
Cinema-grade, full-bleed native 9:16 vertical Reel (1080x1920, 30fps)
for the Homelessness Spending Audit (launch_v4).

Aesthetic: Dark-slate #0B1120 3D glowing wireframe + live numeric telemetry HUD.
100% procedural Python 3D wireframe + PIL bloom (zero AI b-roll).
Zero jargon, zero abbreviations, zero em dashes, zero partisanship.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
OUT_MP4 = LAUNCH_DIR / "homelessness_audit_reel_v1_9x16.mp4"
QC_DIR = LAUNCH_DIR / "reel_qc_kf"

BEATS = json.loads(BEATS_JSON.read_text(encoding="utf-8"))
DURATION = float(BEATS["duration_s"])
TOTAL_FRAMES = int(round(DURATION * FPS))

# Color palette (Dark-slate #0B1120 HUD)
BG_HEX = (11, 17, 32)
BG_PANEL = (17, 26, 46, 224)
BG_PANEL_BORDER = (56, 84, 128, 175)
CYAN = (56, 189, 248)
CYAN_BRIGHT = (125, 211, 252)
BLUE_DEEP = (30, 64, 175)
EMERALD = (16, 185, 129)
EMERALD_BRIGHT = (52, 211, 153)
AMBER = (245, 158, 11)
AMBER_BRIGHT = (252, 211, 77)
CRIMSON = (239, 68, 68)
CRIMSON_BRIGHT = (252, 165, 165)
WHITE = (248, 250, 252)
SLATE_LIGHT = (203, 213, 225)
SLATE_MUTED = (148, 163, 184)
SLATE_DIM = (71, 85, 105)

FONT_AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
FONT_MONO = "/System/Library/Fonts/Menlo.ttc"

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
# Font & Math Helpers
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
        elif weight == "mono":
            _FONT_CACHE[key] = ImageFont.truetype(FONT_MONO, size, index=0)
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


def project_3d(
    pts: np.ndarray,
    yaw: float,
    pitch: float,
    cx: float,
    cy: float,
    scale: float,
    cam_dist: float = 6.5,
) -> tuple[np.ndarray, np.ndarray]:
    """Perspective project (N, 3) points -> (N, 2) screen coords + (N,) depths."""
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    cpit, spit = math.cos(pitch), math.sin(pitch)

    x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
    # Rotate around Y (yaw)
    x1 = x * cyaw + z * syaw
    z1 = -x * syaw + z * cyaw
    # Rotate around X (pitch)
    y2 = y * cpit - z1 * spit
    z2 = y * spit + z1 * cpit

    denom = np.maximum(0.8, cam_dist + z2)
    persp = scale / denom
    sx = cx + x1 * persp
    sy = cy - y2 * persp
    return np.stack([sx, sy], axis=1), z2


def draw_glow_lines(
    base_rgba: Image.Image,
    segments: list[tuple[tuple[float, float], tuple[float, float], tuple[int, int, int], int, int]],
    glow_radius: float = 6.0,
) -> None:
    """Draw additive glowing wireframe segments onto base_rgba."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    cdraw = ImageDraw.Draw(base_rgba)
    for p0, p1, col, width, alpha in segments:
        if alpha <= 2:
            continue
        gdraw.line([p0, p1], fill=(col[0], col[1], col[2], int(alpha * 0.72)), width=width + 3)
        cdraw.line([p0, p1], fill=(min(255, col[0] + 40), min(255, col[1] + 40), min(255, col[2] + 40), alpha), width=width)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=glow_radius))
    base_rgba.alpha_composite(glow)


def draw_rounded_panel(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    radius: int = 20,
    fill: tuple[int, int, int, int] = BG_PANEL,
    outline: tuple[int, int, int, int] = BG_PANEL_BORDER,
    width: int = 2,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    x: int,
    y: int,
    fill: tuple[int, int, int, int],
    line_gap: int = 8,
    center: bool = False,
) -> int:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if draw.textlength(cand, font=font) <= max_width:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    cy = y
    for line in lines:
        lw = draw.textlength(line, font=font)
        lx = x + (max_width - lw) / 2.0 if center else x
        draw.text((lx, cy), line, font=font, fill=fill)
        bbox = font.getbbox(line)
        lh = bbox[3] - bbox[1]
        cy += lh + line_gap
    return cy


# ---------------------------------------------------------------------------
# Precomputed 3D Geometries (Deterministic)
# ---------------------------------------------------------------------------
RNG = np.random.default_rng(20260408)

# Beat 1: 3D US-proportioned topographic grid (14 x 9 nodes) + 48 regional spikes
GRID_X = np.linspace(-2.4, 2.4, 15)
GRID_Z = np.linspace(-1.45, 1.45, 10)
GX, GZ = np.meshgrid(GRID_X, GRID_Z)
# Subtle US-like density humps (West Coast, Northeast, Sunbelt)
GY = (
    0.55 * np.exp(-((GX + 1.85) ** 2 / 0.38 + (GZ + 0.1) ** 2 / 0.65))
    + 0.42 * np.exp(-((GX - 1.65) ** 2 / 0.42 + (GZ - 0.35) ** 2 / 0.45))
    + 0.28 * np.exp(-((GX - 0.25) ** 2 / 0.90 + (GZ + 0.55) ** 2 / 0.50))
    - 0.22
)
GRID_PTS = np.stack([GX.ravel(), GY.ravel(), GZ.ravel()], axis=1)
GRID_ROWS, GRID_COLS = GX.shape

# Regional telemetry pillars on the grid
PILLAR_IDX = RNG.choice(len(GRID_PTS), size=34, replace=False)
PILLAR_H = 0.22 + 0.85 * np.maximum(0.0, GRID_PTS[PILLAR_IDX, 1] + 0.25) + RNG.uniform(0.05, 0.25, size=34)

# Background subtle 3D starfield/grid particles
BG_DOTS_X = RNG.uniform(40, W - 40, size=65)
BG_DOTS_Y = RNG.uniform(70, H - 70, size=65)
BG_DOTS_R = RNG.uniform(1.2, 3.0, size=65)
BG_DOTS_PH = RNG.uniform(0, 2 * math.pi, size=65)


# ---------------------------------------------------------------------------
# Scene Renderers
# ---------------------------------------------------------------------------
def render_background(t: float, accent: tuple[int, int, int]) -> Image.Image:
    """Full-bleed dark-slate #0B1120 canvas with subtle perspective grid & radial aura."""
    # Base gradient (vertical dark navy -> deep slate -> dark navy)
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
    # Subtle radial glow behind 3D stage (around y=0.40)
    dist2 = (xx * 0.9) ** 2 + ((yy - 0.39) * 1.55) ** 2
    aura = np.exp(-dist2 * 2.6) * 0.22

    r = np.clip(BG_HEX[0] + aura * accent[0] + (1.0 - np.abs(yy - 0.5) * 1.6) * 6.0, 0, 255)
    g = np.clip(BG_HEX[1] + aura * accent[1] + (1.0 - np.abs(yy - 0.5) * 1.6) * 10.0, 0, 255)
    b = np.clip(BG_HEX[2] + aura * accent[2] + (1.0 - np.abs(yy - 0.5) * 1.6) * 18.0, 0, 255)

    rgb = np.stack([r, g, b], axis=2).astype(np.uint8)
    img = Image.fromarray(rgb, mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(img)

    # Full-bleed subtle HUD telemetry grid lines from y=60 to y=1860 (ensures >=90% vertical fill!)
    for gx in range(60, W, 120):
        draw.line([(gx, 60), (gx, H - 60)], fill=(56, 84, 128, 28), width=1)
    for gy in range(80, H - 40, 120):
        draw.line([(40, gy), (W - 40, gy)], fill=(56, 84, 128, 28), width=1)

    # Corner HUD framing brackets (top y=62, bottom y=1858)
    bcol = (accent[0], accent[1], accent[2], 140)
    L = 34
    # Top-left & Top-right
    draw.line([(42, 62), (42 + L, 62)], fill=bcol, width=3)
    draw.line([(42, 62), (42, 62 + L)], fill=bcol, width=3)
    draw.line([(W - 42, 62), (W - 42 - L, 62)], fill=bcol, width=3)
    draw.line([(W - 42, 62), (W - 42, 62 + L)], fill=bcol, width=3)
    # Bottom-left & Bottom-right
    draw.line([(42, H - 62), (42 + L, H - 62)], fill=bcol, width=3)
    draw.line([(42, H - 62), (42, H - 62 - L)], fill=bcol, width=3)
    draw.line([(W - 42, H - 62), (W - 42 - L, H - 62)], fill=bcol, width=3)
    draw.line([(W - 42, H - 62), (W - 42, H - 62 - L)], fill=bcol, width=3)

    # Subtle pulsing telemetry dust particles
    for dx, dy, dr, ph in zip(BG_DOTS_X, BG_DOTS_Y, BG_DOTS_R, BG_DOTS_PH):
        a = int(35 + 45 * (0.5 + 0.5 * math.sin(t * 2.2 + ph)))
        draw.ellipse((dx - dr, dy - dr, dx + dr, dy + dr), fill=(accent[0], accent[1], accent[2], a))

    return img


def render_beat1_scene(img: Image.Image, t: float, alpha_scale: float) -> None:
    """Beat 1 (0 - 13.49s): 3D US wireframe data grid + rising 745,652 counter + audit scope."""
    if alpha_scale <= 0.01:
        return
    draw = ImageDraw.Draw(img)

    # 3D wireframe grid centered cleanly inside y=545..985 stage
    yaw = -0.35 + t * 0.14
    pitch = 0.50 + 0.05 * math.sin(t * 0.6)
    pts = GRID_PTS.copy()
    # Gentle living telemetry wave
    wave = 0.045 * np.sin(pts[:, 0] * 1.8 - t * 2.4) * np.cos(pts[:, 2] * 1.6)
    pts[:, 1] += wave
    proj, _ = project_3d(pts, yaw, pitch, W / 2.0, 770.0, 980.0, cam_dist=6.4)

    segs = []
    a_grid = int(175 * alpha_scale)
    # Grid mesh edges
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            idx = r * GRID_COLS + c
            if c + 1 < GRID_COLS:
                segs.append((tuple(proj[idx]), tuple(proj[idx + 1]), CYAN, 2, a_grid))
            if r + 1 < GRID_ROWS:
                segs.append((tuple(proj[idx]), tuple(proj[idx + GRID_COLS]), CYAN, 2, a_grid))

    # Rising regional telemetry pillars
    rise = ease_out(clamp((t - 0.4) / 2.8))
    base_pts = pts[PILLAR_IDX]
    top_pts = base_pts.copy()
    top_pts[:, 1] += PILLAR_H * 0.78 * rise
    p_base, _ = project_3d(base_pts, yaw, pitch, W / 2.0, 770.0, 980.0, cam_dist=6.4)
    p_top, _ = project_3d(top_pts, yaw, pitch, W / 2.0, 770.0, 980.0, cam_dist=6.4)

    for i in range(len(PILLAR_IDX)):
        col = AMBER_BRIGHT if PILLAR_H[i] > 0.72 else CYAN_BRIGHT
        segs.append((tuple(p_base[i]), tuple(p_top[i]), col, 3, int(230 * alpha_scale)))

    draw_glow_lines(img, segs, glow_radius=5.5)

    # Node dots on pillar tops
    for i in range(len(PILLAR_IDX)):
        x, y = p_top[i]
        col = AMBER_BRIGHT if PILLAR_H[i] > 0.72 else CYAN_BRIGHT
        r_dot = 4.5 if PILLAR_H[i] > 0.72 else 3.2
        draw.ellipse((x - r_dot, y - r_dot, x + r_dot, y + r_dot), fill=(*col, int(240 * alpha_scale)))

    # Huge live counter panel above the 3D map (y=360..545)
    panel_a = int(225 * alpha_scale)
    draw_rounded_panel(draw, (64, 355, W - 64, 540), radius=24, fill=(14, 22, 40, panel_a), outline=(56, 189, 248, int(190 * alpha_scale)), width=2)

    # Animated counter ticking up to 745,652
    cnt_prog = ease_out(clamp(t / 2.6))
    count_val = int(round(745652 * cnt_prog))
    f_lbl = get_font("demi", 26)
    f_big = get_font("bold", 92)
    f_sub = get_font("medium", 26)

    lbl = "JANUARY 2025 US HOMELESSNESS COUNT"
    lw = draw.textlength(lbl, font=f_lbl)
    draw.text(((W - lw) / 2, 374), lbl, font=f_lbl, fill=(*CYAN_BRIGHT, int(240 * alpha_scale)))

    num_str = f"{count_val:,}"
    nw = draw.textlength(num_str, font=f_big)
    draw.text(((W - nw) / 2, 404), num_str, font=f_big, fill=(*WHITE, int(255 * alpha_scale)))

    sub = "DOWN 3% FROM 2024  ·  STILL UP 15% SINCE 2007"
    sw = draw.textlength(sub, font=f_sub)
    draw.text(((W - sw) / 2, 502), sub, font=f_sub, fill=(*SLATE_LIGHT, int(225 * alpha_scale)))

    # 3 Audit Scope Telemetry Cards below 3D map (y=1010..1265), lighting up with VO
    cards = [
        (2.35, "408 US REGIONS", "18 years of national data", CYAN),
        (5.90, "CALIFORNIA $24 BILLION", "State audit + 321,180 placements", AMBER),
        (8.75, "5 RANDOMIZED TRIALS", "6,037 adults and families", EMERALD),
    ]
    f_ct = get_font("bold", 30)
    f_cs = get_font("medium", 24)
    cy0 = 1005
    for idx, (start_t, title, desc, col) in enumerate(cards):
        lit = ramp(t, start_t, start_t + 0.45)
        y0 = cy0 + idx * 92
        y1 = y0 + 78
        border_a = int((65 + 175 * lit) * alpha_scale)
        fill_a = int((140 + 85 * lit) * alpha_scale)
        draw_rounded_panel(draw, (64, y0, W - 64, y1), radius=16, fill=(15, 24, 44, fill_a), outline=(*col, border_a), width=2)
        # Left status bar
        draw.rounded_rectangle((74, y0 + 14, 84, y1 - 14), radius=4, fill=(*col, int((90 + 165 * lit) * alpha_scale)))
        draw.text((106, y0 + 10), title, font=f_ct, fill=(*WHITE, int((130 + 125 * lit) * alpha_scale)))
        draw.text((106, y0 + 44), desc, font=f_cs, fill=(*SLATE_LIGHT, int((110 + 135 * lit) * alpha_scale)))

    # "BOTH SIDES ARE HALF-RIGHT" dramatic banner at 12.14s
    hr = ramp(t, BEATS["beat1_halfright_start"], BEATS["beat1_halfright_start"] + 0.35)
    if hr > 0.02:
        ba = int(245 * hr * alpha_scale)
        draw_rounded_panel(draw, (110, 1300, W - 110, 1392), radius=20, fill=(24, 38, 68, ba), outline=(*AMBER_BRIGHT, ba), width=3)
        f_hr = get_font("bold", 42)
        msg = "BOTH SIDES ARE HALF-RIGHT"
        mw = draw.textlength(msg, font=f_hr)
        draw.text(((W - mw) / 2, 1320), msg, font=f_hr, fill=(*AMBER_BRIGHT, ba))


def render_beat2_scene(img: Image.Image, t: float, alpha_scale: float) -> None:
    """Beat 2 (13.49 - 16.49s): 3D emerald wireframe apartment structure + 2.4x MORE housing lift."""
    if alpha_scale <= 0.01:
        return
    draw = ImageDraw.Draw(img)
    dt = max(0.0, t - BEATS["beat2_works_start"])
    rise = ease_out(clamp(dt / 0.85))

    # Build 3D wireframe apartment tower (5 floors x 3 bays) cleanly inside y=545..990
    yaw = 0.42 + dt * 0.28
    pitch = 0.24
    segs = []
    bw, bd, bh = 1.38, 0.98, 2.15 * rise
    floors = 5
    # Vertical columns
    for ix in (-1.0, -0.33, 0.33, 1.0):
        for iz in (-1.0, 1.0):
            p = np.array([[ix * bw, -1.05, iz * bd], [ix * bw, -1.05 + bh, iz * bd]])
            pr, _ = project_3d(p, yaw, pitch, W / 2.0, 775.0, 1020.0, cam_dist=6.4)
            segs.append((tuple(pr[0]), tuple(pr[1]), EMERALD, 3, int(235 * alpha_scale)))

    # Floor slabs & roof wireframe
    for f in range(floors + 1):
        yf = -1.05 + (bh * f / floors)
        corners = np.array([
            [-bw, yf, -bd], [bw, yf, -bd], [bw, yf, bd], [-bw, yf, bd]
        ])
        pr, _ = project_3d(corners, yaw, pitch, W / 2.0, 775.0, 1020.0, cam_dist=6.4)
        for k in range(4):
            segs.append((tuple(pr[k]), tuple(pr[(k + 1) % 4]), EMERALD_BRIGHT, 3, int(230 * alpha_scale)))

    # Lit apartment windows on front face (z = -bd)
    for f in range(floors):
        y_bot = -1.05 + bh * (f + 0.22) / floors
        y_top = -1.05 + bh * (f + 0.78) / floors
        for b in (-0.66, 0.0, 0.66):
            w_pts = np.array([
                [(b - 0.20) * bw, y_bot, -bd],
                [(b + 0.20) * bw, y_bot, -bd],
                [(b + 0.20) * bw, y_top, -bd],
                [(b - 0.20) * bw, y_top, -bd],
            ])
            pr, _ = project_3d(w_pts, yaw, pitch, W / 2.0, 775.0, 1020.0, cam_dist=6.4)
            for k in range(4):
                segs.append((tuple(pr[k]), tuple(pr[(k + 1) % 4]), (167, 243, 208), 2, int(215 * alpha_scale)))

    draw_glow_lines(img, segs, glow_radius=7.0)

    # Top badge: WHAT WORKS — HOUSING FIRST (y=345..520)
    a = int(240 * alpha_scale)
    draw_rounded_panel(draw, (64, 345, W - 64, 520), radius=24, fill=(10, 34, 32, int(228 * alpha_scale)), outline=(*EMERALD_BRIGHT, a), width=3)
    draw.rounded_rectangle((96, 370, 290, 416), radius=14, fill=(*EMERALD, a))
    f_pill = get_font("bold", 25)
    draw.text((142, 378), "WORKS", font=f_pill, fill=(*BG_HEX, a))

    f_big = get_font("bold", 78)
    draw.text((318, 354), "2.4x MORE", font=f_big, fill=(*EMERALD_BRIGHT, a))
    f_sub = get_font("demi", 30)
    draw.text((96, 456), "Housing First keeps people stably housed", font=f_sub, fill=(*WHITE, a))

    # Inline legend above trial bars
    draw.text((94, 996), "Gray = usual care   ·   Green = Housing First", font=get_font("demi", 22), fill=(*SLATE_LIGHT, a))

    # Trial comparison bars below 3D housing tower (y=1030..1365)
    trials = [
        ("CANADA RANDOMIZED TRIAL", 71, 29, "71% housed vs 29% usual care"),
        ("SANTA CLARA RANDOMIZED TRIAL", 86, 36, "86% housed vs 36% usual care"),
    ]
    bar_fill = ease_out(clamp((dt - 0.15) / 0.85))
    f_tl = get_font("bold", 26)
    f_tv = get_font("medium", 26)
    for idx, (label, hi, lo, caption) in enumerate(trials):
        y0 = 1035 + idx * 165
        draw_rounded_panel(draw, (64, y0, W - 64, y0 + 144), radius=20, fill=(14, 24, 42, int(225 * alpha_scale)), outline=(*EMERALD, int(185 * alpha_scale)), width=2)
        draw.text((94, y0 + 16), label, font=f_tl, fill=(*EMERALD_BRIGHT, a))
        draw.text((94, y0 + 48), caption, font=f_tv, fill=(*SLATE_LIGHT, a))
        # Animated dual bar
        bx0, bx1 = 94, W - 94
        bw_max = bx1 - bx0
        # Usual care bar (slate)
        draw.rounded_rectangle((bx0, y0 + 90, bx1, y0 + 118), radius=8, fill=(30, 41, 59, a))
        w_hi = int(bw_max * (hi / 100.0) * bar_fill)
        w_lo = int(bw_max * (lo / 100.0) * bar_fill)
        if w_hi > 10:
            draw.rounded_rectangle((bx0, y0 + 90, bx0 + w_hi, y0 + 118), radius=8, fill=(*EMERALD, a))
        if w_lo > 10:
            draw.rounded_rectangle((bx0, y0 + 90, bx0 + w_lo, y0 + 118), radius=8, fill=(*SLATE_MUTED, a))


def render_beat3_scene(img: Image.Image, t: float, alpha_scale: float) -> None:
    """Beat 3 (16.49 - 22.18s): 3D wireframe cost-offset ring gauge + addiction/mental health reality."""
    if alpha_scale <= 0.01:
        return
    draw = ImageDraw.Draw(img)
    dt = max(0.0, t - BEATS["beat3_mixed_start"])
    sweep = ease_out(clamp(dt / 1.1))

    # 3D wireframe radial cost-offset gauge cleanly inside y=545..1005
    yaw = -0.25 + dt * 0.22
    pitch = 0.36
    segs = []
    n_seg = 48
    r_outer, r_inner = 1.65, 1.12
    offset_frac = 0.58 * sweep  # midpoint of 46%-69%

    for i in range(n_seg):
        a0 = (i / n_seg) * 2 * math.pi - math.pi / 2
        a1 = ((i + 1) / n_seg) * 2 * math.pi - math.pi / 2
        frac = i / n_seg
        is_offset = frac <= offset_frac
        col = AMBER_BRIGHT if is_offset else CRIMSON
        alp = int((235 if is_offset else 155) * alpha_scale)

        ring_pts = np.array([
            [r_outer * math.cos(a0), r_outer * math.sin(a0), 0.22],
            [r_outer * math.cos(a1), r_outer * math.sin(a1), 0.22],
            [r_inner * math.cos(a0), r_inner * math.sin(a0), -0.22],
            [r_inner * math.cos(a1), r_inner * math.sin(a1), -0.22],
        ])
        pr, _ = project_3d(ring_pts, yaw, pitch, W / 2.0, 775.0, 1020.0, cam_dist=6.4)
        segs.append((tuple(pr[0]), tuple(pr[1]), col, 4 if is_offset else 2, alp))
        segs.append((tuple(pr[2]), tuple(pr[3]), col, 2, int(alp * 0.8)))
        if i % 3 == 0:
            segs.append((tuple(pr[0]), tuple(pr[2]), col, 2, int(alp * 0.75)))

    draw_glow_lines(img, segs, glow_radius=6.5)

    # Center readout inside 3D gauge
    a = int(245 * alpha_scale)
    f_mid = get_font("bold", 66)
    f_ml = get_font("demi", 26)
    mtxt = "46% to 69%"
    mw = draw.textlength(mtxt, font=f_mid)
    draw.text(((W - mw) / 2, 728), mtxt, font=f_mid, fill=(*AMBER_BRIGHT, a))
    mlbl = "COST OFFSET"
    mlw = draw.textlength(mlbl, font=f_ml)
    draw.text(((W - mlw) / 2, 804), mlbl, font=f_ml, fill=(*SLATE_LIGHT, a))

    # Top panel: MIXED — DOES NOT PAY FOR ITSELF (y=345..520)
    draw_rounded_panel(draw, (64, 345, W - 64, 520), radius=24, fill=(38, 28, 12, int(228 * alpha_scale)), outline=(*AMBER_BRIGHT, a), width=3)
    draw.rounded_rectangle((96, 368, 280, 412), radius=14, fill=(*AMBER, a))
    draw.text((132, 375), "MIXED", font=get_font("bold", 25), fill=(*BG_HEX, a))
    draw.text((304, 360), "DOES NOT PAY FOR ITSELF", font=get_font("bold", 44), fill=(*AMBER_BRIGHT, a))
    draw.text((96, 444), "Lower emergency room, shelter, and jail bills cover 46% to 69%", font=get_font("medium", 27), fill=(*WHITE, a))

    # Bottom telemetry cards (y=1030..1365)
    draw_rounded_panel(draw, (64, 1030, W - 64, 1178), radius=20, fill=(14, 24, 42, int(228 * alpha_scale)), outline=(*AMBER, int(195 * alpha_scale)), width=2)
    draw.text((94, 1048), "REAL NET COST REMAINS", font=get_font("bold", 28), fill=(*AMBER_BRIGHT, a))
    draw.text((94, 1086), "Canada offset 46% to 69%  ·  Denver offset about 50% with jail", font=get_font("medium", 26), fill=(*SLATE_LIGHT, a))
    draw.text((94, 1126), "Strong housing results, but public budgets still pay net cost", font=get_font("medium", 25), fill=(*SLATE_MUTED, a))

    # Second card lights up sharply at addiction timestamp
    add_lit = ramp(t, BEATS["beat3_addiction_start"] - 0.15, BEATS["beat3_addiction_start"] + 0.35)
    b_col = CRIMSON_BRIGHT if add_lit > 0.3 else AMBER
    draw_rounded_panel(draw, (64, 1200, W - 64, 1360), radius=20, fill=(28, 18, 28, int((175 + 65 * add_lit) * alpha_scale)), outline=(*b_col, int((130 + 115 * add_lit) * alpha_scale)), width=3 if add_lit > 0.3 else 2)
    draw.text((94, 1220), "ADDICTION AND MENTAL HEALTH: VARIED", font=get_font("bold", 30), fill=(*b_col, a))
    draw.text((94, 1264), "Not a cure-all: quality of life stayed flat in Canada's", font=get_font("medium", 26), fill=(*WHITE, a))
    draw.text((94, 1300), "moderate-need group, while families saw lower distress.", font=get_font("medium", 26), fill=(*SLATE_LIGHT, a))


def render_beat4_scene(img: Image.Image, t: float, alpha_scale: float) -> None:
    """Beat 4 (22.18 - 27.92s): 3D 5-pillar California audit wireframe + social workers + shelter + verdict."""
    if alpha_scale <= 0.01:
        return
    draw = ImageDraw.Draw(img)
    dt = max(0.0, t - BEATS["beat4_gaps_start"])
    rise = ease_out(clamp(dt / 0.85))

    # 3D wireframe 5-pillar bar chart cleanly inside y=545..915
    yaw = 0.24 - dt * 0.12
    pitch = 0.26
    segs = []
    xs = [-2.0, -1.0, 0.0, 1.0, 2.0]
    for idx, x0 in enumerate(xs):
        proved = idx < 2
        h_val = (1.85 if proved else 1.18) * rise
        col = EMERALD_BRIGHT if proved else CRIMSON
        w_b = 0.30
        d_b = 0.30
        y_base = -0.82
        y_top = y_base + h_val
        box_pts = np.array([
            [x0 - w_b, y_base, -d_b], [x0 + w_b, y_base, -d_b], [x0 + w_b, y_base, d_b], [x0 - w_b, y_base, d_b],
            [x0 - w_b, y_top, -d_b],  [x0 + w_b, y_top, -d_b],  [x0 + w_b, y_top, d_b],  [x0 - w_b, y_top, d_b],
        ])
        pr, _ = project_3d(box_pts, yaw, pitch, W / 2.0, 745.0, 960.0, cam_dist=6.4)
        alp = int((240 if proved else 210) * alpha_scale)
        # Bottom, top, verticals
        for k in range(4):
            segs.append((tuple(pr[k]), tuple(pr[(k + 1) % 4]), col, 2, alp))
            segs.append((tuple(pr[k + 4]), tuple(pr[((k + 1) % 4) + 4]), col, 3 if proved else 2, alp))
            segs.append((tuple(pr[k]), tuple(pr[k + 4]), col, 3 if proved else 2, alp))
        # Diagonal X on the 3 untracked pillars
        if not proved:
            segs.append((tuple(pr[0]), tuple(pr[5]), CRIMSON_BRIGHT, 2, int(195 * alpha_scale)))
            segs.append((tuple(pr[1]), tuple(pr[4]), CRIMSON_BRIGHT, 2, int(195 * alpha_scale)))

    draw_glow_lines(img, segs, glow_radius=6.5)

    a = int(245 * alpha_scale)
    # Top panel: DATA GAPS & UNPROVEN (y=345..520)
    draw_rounded_panel(draw, (64, 345, W - 64, 520), radius=24, fill=(40, 14, 22, int(230 * alpha_scale)), outline=(*CRIMSON_BRIGHT, a), width=3)
    draw.rounded_rectangle((96, 370, 326, 416), radius=14, fill=(*CRIMSON, a))
    draw.text((130, 378), "DATA GAPS", font=get_font("bold", 25), fill=(*WHITE, a))
    draw.text((352, 358), "ONLY 2 OF 5 PROVED", font=get_font("bold", 48), fill=(*CRIMSON_BRIGHT, a))
    draw.text((96, 444), "California $24 billion audit: 3 of 5 programs lacked tracking data", font=get_font("medium", 27), fill=(*WHITE, a))

    # Label cleanly below 3D pillars (y=934)
    lbl_ok = "2 PROVED COST-EFFECTIVE"
    lbl_no = "3 LACKED TRACKING DATA"
    draw.text((110, 934), lbl_ok, font=get_font("bold", 24), fill=(*EMERALD_BRIGHT, a))
    draw.text((555, 934), lbl_no, font=get_font("bold", 24), fill=(*CRIMSON_BRIGHT, a))

    # Telemetry rows below (y=985..1375)
    # Row 1: Social workers without priority vouchers
    draw_rounded_panel(draw, (64, 985, W - 64, 1098), radius=18, fill=(14, 24, 42, int(225 * alpha_scale)), outline=(*AMBER, int(185 * alpha_scale)), width=2)
    draw.text((94, 1002), "SOCIAL WORKERS WITHOUT PRIORITY VOUCHERS", font=get_font("bold", 26), fill=(*AMBER_BRIGHT, a))
    draw.text((94, 1040), "Inconclusive: +7% days housed in the Veterans trial", font=get_font("medium", 26), fill=(*SLATE_LIGHT, a))

    # Row 2: Shelter exits (lights up at 25.12s)
    sh_lit = ramp(t, BEATS["beat4_shelter_start"] - 0.1, BEATS["beat4_shelter_start"] + 0.35)
    draw_rounded_panel(draw, (64, 1118, W - 64, 1234), radius=18, fill=(36, 16, 24, int((185 + 55 * sh_lit) * alpha_scale)), outline=(*CRIMSON_BRIGHT, int((145 + 105 * sh_lit) * alpha_scale)), width=3 if sh_lit > 0.3 else 2)
    draw.text((94, 1136), "TEMPORARY SHELTER TO PERMANENT HOMES: 13%", font=get_font("bold", 28), fill=(*CRIMSON_BRIGHT, a))
    draw.text((94, 1176), "Across 321,180 California placements over 5 years", font=get_font("medium", 26), fill=(*WHITE, a))

    # Stark closing verdict card
    draw_rounded_panel(draw, (64, 1254, W - 64, 1384), radius=20, fill=(11, 20, 38, int(242 * alpha_scale)), outline=(*CYAN_BRIGHT, a), width=3)
    draw.text((94, 1272), "VERDICT: Housing First works for housing,", font=get_font("bold", 32), fill=(*EMERALD_BRIGHT, a))
    draw.text((94, 1318), "not as a budget-neutral cure-all.  github.com/rpinho/science", font=get_font("demi", 26), fill=(*WHITE, a))


# ---------------------------------------------------------------------------
# Full Frame Composition
# ---------------------------------------------------------------------------
def render_frame(frame_idx: int) -> bytes:
    t = frame_idx / FPS

    b2 = BEATS["beat2_works_start"]
    b3 = BEATS["beat3_mixed_start"]
    b4 = BEATS["beat4_gaps_start"]

    # Determine active beat accent color
    if t < b2:
        accent = CYAN
    elif t < b3:
        accent = EMERALD
    elif t < b4:
        accent = AMBER
    else:
        accent = CRIMSON

    img = render_background(t, accent)
    draw = ImageDraw.Draw(img)

    # Top-right subtle @rpinho_sci watermark (safe top-right corner, clear of IG/TikTok icons)
    wm = "@rpinho_sci"
    f_wm = get_font("demi", 28)
    wm_w = draw.textlength(wm, font=f_wm)
    draw.text((W - 64 - wm_w, 82), wm, font=f_wm, fill=(203, 213, 225, 195))

    # Top-left live telemetry tag
    draw.text((64, 84), "OPEN SCIENCE AUDIT  ·  2026", font=get_font("mono", 22), fill=(*accent, 215))

    # Persistent Hero Hook Header (y=136..316) — clear of top 120px safe zone
    f_h1 = get_font("bold", 62)
    f_h2 = get_font("demi", 28)
    draw.text((64, 138), "DOES HOMELESSNESS", font=f_h1, fill=(*WHITE, 255))
    draw.text((64, 206), "SPENDING WORK?", font=f_h1, fill=(*accent, 255))
    draw.text((64, 282), "408 US regions · 18 years · 5 audited randomized trials", font=f_h2, fill=(*SLATE_LIGHT, 230))

    # Crossfade between the 4 scenes (0.28s smooth transitions)
    xf = 0.28
    a1 = 1.0 - ramp(t, b2 - xf, b2)
    a2 = ramp(t, b2 - xf, b2) * (1.0 - ramp(t, b3 - xf, b3))
    a3 = ramp(t, b3 - xf, b3) * (1.0 - ramp(t, b4 - xf, b4))
    a4 = ramp(t, b4 - xf, b4)

    if a1 > 0.01:
        render_beat1_scene(img, t, a1)
    if a2 > 0.01:
        render_beat2_scene(img, t, a2)
    if a3 > 0.01:
        render_beat3_scene(img, t, a3)
    if a4 > 0.01:
        render_beat4_scene(img, t, a4)

    # Synced kinetic captions in safe caption box (x=56..932, y=1422..1592), vertically centered
    active_cap = ""
    for c0, c1, ctxt in CAPTIONS:
        if c0 <= t <= c1:
            active_cap = ctxt
            break
    if active_cap:
        draw_rounded_panel(draw, (56, 1422, 932, 1592), radius=20, fill=(9, 14, 26, 224), outline=(*accent, 165), width=2)
        f_cap = get_font("bold", 37)
        # Measure wrapped height to vertically center cleanly
        words = active_cap.split()
        lines, cur = [], ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if draw.textlength(cand, font=f_cap) <= 828:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        total_h = len(lines) * 44 + max(0, len(lines) - 1) * 10
        start_y = 1422 + (170 - total_h) // 2 - 4
        draw_wrapped_text(
            draw,
            active_cap,
            f_cap,
            max_width=828,
            x=80,
            y=start_y,
            fill=(*WHITE, 255),
            line_gap=10,
            center=False,
        )

    # Bottom progress telemetry bar + source footer (y=1635..1795, well inside frame, ensures full vertical fill)
    prog = clamp(t / DURATION)
    draw_rounded_panel(draw, (56, 1624, 932, 1732), radius=16, fill=(11, 18, 34, 210), outline=(56, 84, 128, 130), width=1)
    # Progress track
    tx0, tx1 = 80, 908
    draw.rounded_rectangle((tx0, 1646, tx1, 1658), radius=6, fill=(30, 41, 59, 220))
    draw.rounded_rectangle((tx0, 1646, tx0 + int((tx1 - tx0) * prog), 1658), radius=6, fill=(*accent, 245))
    draw.text((80, 1672), "Full data & code: github.com/rpinho/science", font=get_font("demi", 24), fill=(*SLATE_LIGHT, 225))
    draw.text((80, 1702), "5 audited trials (6,037 people) · US HUD · California State Auditor", font=get_font("medium", 20), fill=(*SLATE_MUTED, 210))

    return img.convert("RGB").tobytes()


def main() -> None:
    t0 = time.time()
    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION:.2f}s @ {FPS}fps, {W}x{H})...")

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
        for idx, frame_bytes in enumerate(ex.map(render_frame, range(TOTAL_FRAMES), chunksize=12)):
            proc.stdin.write(frame_bytes)
            if (idx + 1) % 150 == 0 or idx + 1 == TOTAL_FRAMES:
                print(f"  [{idx + 1}/{TOTAL_FRAMES}] elapsed={time.time() - t0:.1f}s", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with {ret}")

    # Extract 5 QC keyframes spanning all 4 beats
    QC_DIR.mkdir(parents=True, exist_ok=True)
    kf_times = [
        ("kf1_hook_grid.png", 1.8),
        ("kf2_audit_scope.png", 12.6),
        ("kf3_works_housing.png", 15.0),
        ("kf4_mixed_cost.png", 21.2),
        ("kf5_gaps_verdict.png", 26.2),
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
