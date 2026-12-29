#!/usr/bin/env python3
"""Render 16:9 (X) and 9:16 (Reels/TikTok) Charon-narrated editorial videos directly from audit_summary.json.

Zero AI b-roll: 100% programmatic Pillow + FFmpeg editorial data animation.
Pass narration audio path via --vo <path.wav>.
"""
import argparse
import json
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SUMMARY_PATH = os.path.join(BASE_DIR, "results", "audit_summary.json")
OUT_16X9 = os.path.join(ASSETS_DIR, "x_algorithm_audit_16x9_v1.mp4")
OUT_9X16 = os.path.join(ASSETS_DIR, "x_algorithm_audit_9x16_v1.mp4")

FPS = 30

CREAM = (250, 250, 247)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
BORDER_L = (226, 232, 240)

DARK_BG = (11, 17, 32)
DARK_CARD = (20, 30, 52)
DARK_BDR = (45, 62, 96)
LIGHT_TXT = (248, 250, 252)
DARK_MUTED = (148, 163, 184)

GREEN = (15, 118, 110)
GREEN_BRIGHT = (16, 185, 129)
GREEN_SOFT = (236, 253, 245)
RED = (220, 38, 38)
RED_DARK = (185, 28, 28)
CYAN = (56, 189, 248)
AMBER = (245, 158, 11)


def ease_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def font(size: int, bold: bool = False):
    paths = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]
        if bold
        else ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_watermark(draw, w, h, portrait: bool, dark: bool):
    f_wm = font(26 if portrait else 24, bold=True)
    col = (148, 163, 184) if dark else (100, 116, 139)
    wm = "@rpinho_sci"
    tw = draw.textlength(wm, font=f_wm)
    if portrait:
        draw.text((w - 48 - tw, 88), wm, fill=col, font=f_wm)
    else:
        draw.text((w - 48 - tw, h - 56), wm, fill=col, font=f_wm)


def load_chart_data():
    d = json.load(open(SUMMARY_PATH, encoding="utf-8"))
    by_f = {t["factor"]: t for t in d["formal_tests"]}
    sp_bins = by_f["Inter-Post Spacing (5 bins: <1h..>=12h)"]["bins"]
    return {
        "sp_bins": [
            ("< 1 hr", sp_bins["<1h"]["fe_effect_z"], "DIP", RED),
            ("1 - 3 hr", sp_bins["1-3h"]["fe_effect_z"], "DIP", RED),
            ("3 - 6 hr", sp_bins["3-6h"]["fe_effect_z"], "BASELINE", AMBER),
            ("6 - 12 hr", sp_bins["6-12h"]["fe_effect_z"], "HIGHER", GREEN_BRIGHT),
            (">= 12 hr", sp_bins[">=12h"]["fe_effect_z"], "HIGHER", GREEN_BRIGHT),
        ],
        "sr_b": by_f["Self-Reply Thread (>=1 vs 0)"]["fe_beta_z"],
        "vid_b": by_f["Native Video (vs non-video)"]["fe_beta_z"],
        "lng_b": by_f["Long-form >280 vs <=280"]["fe_beta_z"],
        "rep_med": d["reply_media_paired"]["med_paired_lift"],
        "rep_n": d["reply_media_paired"]["n_paired_authors"],
        "d4_b": by_f["Daily 4th+ vs 1st-3rd (ONLY gap >=3h)"]["fe_beta_z"],
    }


def render_frame_16x9(t: float, beats: tuple, cd: dict) -> bytes:
    W, H = 1920, 1080
    b1, b2, b3 = beats
    if t < b1:
        img = Image.new("RGB", (W, H), CREAM)
        d = ImageDraw.Draw(img)
        p1 = ease_out(t / 1.2)
        p2 = ease_out((t - 1.5) / 1.2)
        p3 = ease_out((t - 3.0) / 1.2)

        d.rounded_rectangle([80, 76, 480, 128], radius=8, fill=INK)
        d.text((104, 86), "EMPIRICAL CODE AUDIT", fill=CREAM, font=font(28, True))

        d.text((80, 165), "X ALGORITHM:", fill=INK, font=font(86, True))
        d.text((80, 265), "SIGNAL VS. NOISE", fill=GREEN, font=font(86, True))

        cards = [
            (f"{int(round(14838 * p1)):,}", "POSTS LOADED (166 TIMELINES)", 80),
            (f"{int(round(140 * p1))}", "NORMALIZED CREATORS", 660),
            (f"{int(round(6484 * p2)):,}", "MATURE ROOT POSTS", 1240),
        ]
        for val, lbl, cx in cards:
            d.rounded_rectangle([cx, 405, cx + 540, 610], radius=16, fill=(255, 255, 255), outline=BORDER_L, width=3)
            d.text((cx + 30, 435), val, fill=INK, font=font(76, True))
            d.text((cx + 30, 535), lbl, fill=MUTED, font=font(24, True))

        if p3 > 0.01:
            y_off = int((1.0 - p3) * 40)
            d.rounded_rectangle([80, 660 + y_off, 1840, 960 + y_off], radius=16, fill=DARK_BG)
            d.text((116, 692 + y_off), "xai-org/x-algorithm  (pinned commit 303c941, open-source Rust)", fill=CYAN, font=font(30, True))
            d.text((116, 755 + y_off), "diversity_multiplier:   mult(k) = 0.75 * 0.5^k + 0.25   // per-batch ONLY, no 24h counter", fill=LIGHT_TXT, font=font(30, False))
            d.text((116, 812 + y_off), "vm-ranker/params.rs:    copy_link = +20.0  |  mutual_reply = +20.0  |  open_link = +0.20", fill=GREEN_BRIGHT, font=font(30, False))
            d.text((116, 870 + y_off), "Statistical battery:    Within-author fixed effects  |  2,000x permutations  |  3/3 placebos", fill=DARK_MUTED, font=font(26, False))

        draw_watermark(d, W, H, portrait=False, dark=False)
        return img.tobytes()

    elif t < b2:
        img = Image.new("RGB", (W, H), DARK_BG)
        d = ImageDraw.Draw(img)
        bt = t - b1

        d.rounded_rectangle([80, 72, 540, 126], radius=8, fill=RED_DARK)
        d.text((104, 82), "NO EFFECT DETECTED", fill=LIGHT_TXT, font=font(28, True))
        d.text((80, 152), "MUCH OF THE ADVICE IS UNSUPPORTED", fill=LIGHT_TXT, font=font(64, True))

        myths = [
            (0.2, "DAILY POST CAP (3H+ APART)", "NO EFFECT DETECTED", f"4th+ post spaced 3h+ apart: {cd['d4_b']:+.2f} SD (wide CI)", "No 24-hour post counter in public code"),
            (1.1, "MAGIC POSTING HOUR", "NO EFFECT DETECTED", "All 6 Eastern Time blocks: no effect detected", "No reliable hour winner across 7 niches"),
            (2.0, "MULTI-IMAGE CAROUSELS & HASHTAGS", "NO EFFECT DETECTED", "No effect detected vs text-only in FE tests", "Hashtags rarer in 10x+ high-reach outliers"),
        ]
        for idx, (delay, title, badge, line1, line2) in enumerate(myths):
            y = 285 + idx * 235
            d.rounded_rectangle([80, y, 1840, y + 205], radius=16, fill=DARK_CARD, outline=RED_DARK, width=3)
            d.text((120, y + 32), title, fill=LIGHT_TXT, font=font(42, True))

            bw = d.textlength(badge, font=font(30, True)) + 40
            d.rounded_rectangle([1800 - bw, y + 30, 1800, y + 88], radius=10, fill=RED_DARK)
            d.text((1800 - bw + 20, y + 40), badge, fill=LIGHT_TXT, font=font(30, True))

            d.text((120, y + 104), line1, fill=(254, 202, 202), font=font(30, True))
            d.text((120, y + 148), line2, fill=DARK_MUTED, font=font(26, False))

        draw_watermark(d, W, H, portrait=False, dark=True)
        return img.tobytes()

    elif t < b3:
        img = Image.new("RGB", (W, H), DARK_BG)
        d = ImageDraw.Draw(img)
        bt = t - b2
        p = ease_out(bt / 1.4)

        d.rounded_rectangle([80, 72, 540, 126], radius=8, fill=GREEN)
        d.text((104, 82), "INTER-POST SPACING SIGNAL", fill=LIGHT_TXT, font=font(28, True))
        d.text((80, 152), "UNDER-3H POSTS SHOW A REACH DIP", fill=LIGHT_TXT, font=font(64, True))
        d.text((80, 232), "Consistent with same-batch diversity_multiplier decay; levels off at 3-6+ hours", fill=DARK_MUTED, font=font(30, False))

        chart_x, chart_y, chart_w, chart_h = 120, 310, 1680, 620
        d.rounded_rectangle([chart_x, chart_y, chart_x + chart_w, chart_y + chart_h], radius=16, fill=DARK_CARD, outline=DARK_BDR, width=2)

        zero_y = chart_y + 275
        d.line([(chart_x + 60, zero_y), (chart_x + chart_w - 60, zero_y)], fill=DARK_MUTED, width=3)
        d.text((chart_x + 70, zero_y - 36), "Author Baseline (0.00 SD)", fill=DARK_MUTED, font=font(24, False))

        safe_x = chart_x + 725
        d.rounded_rectangle([safe_x, chart_y + 36, chart_x + chart_w - 40, chart_y + chart_h - 36], radius=12, fill=(14, 48, 52), outline=GREEN_BRIGHT, width=2)
        d.text((safe_x + 24, chart_y + 52), "3H+ SPACING BINS", fill=GREEN_BRIGHT, font=font(28, True))

        bar_w = 210
        step = 305
        scale = 1450.0
        for i, (lbl, zval, _, col) in enumerate(cd["sp_bins"]):
            bx = chart_x + 115 + i * step
            h_px = int(abs(zval) * scale * p)
            if zval < 0:
                d.rounded_rectangle([bx, zero_y, bx + bar_w, zero_y + max(8, h_px)], radius=8, fill=col)
                d.text((bx + 36, zero_y + max(8, h_px) + 12), f"{zval:+.2f} SD", fill=col, font=font(28, True))
            else:
                d.rounded_rectangle([bx, zero_y - max(8, h_px), bx + bar_w, zero_y], radius=8, fill=col)
                d.text((bx + 36, zero_y - max(8, h_px) - 40), f"{zval:+.2f} SD", fill=col, font=font(28, True))
            d.text((bx + 44, chart_y + chart_h - 76), lbl, fill=LIGHT_TXT, font=font(32, True))

        draw_watermark(d, W, H, portrait=False, dark=True)
        return img.tobytes()

    else:
        img = Image.new("RGB", (W, H), CREAM)
        d = ImageDraw.Draw(img)
        bt = t - b3

        d.rounded_rectangle([80, 68, 580, 122], radius=8, fill=GREEN)
        d.text((104, 78), "HIGHER-REACH ASSOCIATIONS", fill=CREAM, font=font(28, True))
        d.text((80, 146), "FOUR ROBUST REACH SIGNALS", fill=INK, font=font(68, True))
        d.text((80, 226), f"Within-author fixed effects across 140 creators (0/7 niche flips; {cd['rep_n']} paired reply creators)", fill=MUTED, font=font(28, False))

        levers = [
            (0.0, "Visual Replies (Chart / Image)", f"{cd['rep_med']:.2f}x", 1.00, f"{cd['rep_med']:.2f}x the reach of text-only replies ({cd['rep_n']} paired creators)"),
            (1.1, "Self-Reply Threads", f"{cd['sr_b']:+.2f} SD", 0.72, "Within-author FE (reverse causation possible)"),
            (2.2, "Native Video", f"{cd['vid_b']:+.2f} SD", 0.62, "Within-author FE (persists in joint multivariable model)"),
            (3.3, "Long-Form (> 280 chars)", f"{cd['lng_b']:+.2f} SD", 0.42, "Within-author FE (persists in joint multivariable model)"),
        ]
        for idx, (delay, name, badge, frac, sub) in enumerate(levers):
            p = ease_out((bt - delay) / 0.75)
            y = 300 + idx * 172
            d.rounded_rectangle([80, y, 1840, y + 146], radius=14, fill=GREEN_SOFT, outline=(167, 243, 208), width=3)
            d.text((116, y + 22), name, fill=INK, font=font(40, True))
            d.text((116, y + 80), sub, fill=GREEN, font=font(26, False))

            bar_x0 = 960
            max_bw = 620
            bw = int(max_bw * frac * p)
            d.rounded_rectangle([bar_x0, y + 36, bar_x0 + max_bw, y + 106], radius=10, fill=(209, 250, 229))
            if bw > 10:
                d.rounded_rectangle([bar_x0, y + 36, bar_x0 + bw, y + 106], radius=10, fill=GREEN)
            d.text((bar_x0 + max_bw + 24, y + 46), badge, fill=GREEN, font=font(42, True))

        d.text((80, H - 56), "Observational audit: 6,484 roots across 140 creators + open-source X code (3/3 placebos passed)", fill=MUTED, font=font(23, False))
        draw_watermark(d, W, H, portrait=False, dark=False)
        return img.tobytes()


def render_frame_9x16(t: float, beats: tuple, cd: dict) -> bytes:
    W, H = 1080, 1920
    b1, b2, b3 = beats
    if t < b1:
        img = Image.new("RGB", (W, H), CREAM)
        d = ImageDraw.Draw(img)
        p1 = ease_out(t / 1.2)
        p2 = ease_out((t - 1.5) / 1.2)
        p3 = ease_out((t - 3.0) / 1.2)

        d.rounded_rectangle([64, 150, 480, 206], radius=10, fill=INK)
        d.text((90, 160), "EMPIRICAL CODE AUDIT", fill=CREAM, font=font(30, True))

        d.text((64, 240), "X ALGORITHM:", fill=INK, font=font(84, True))
        d.text((64, 340), "SIGNAL VS.", fill=GREEN, font=font(84, True))
        d.text((64, 440), "NOISE", fill=GREEN, font=font(84, True))

        stats = [
            (f"{int(round(14838 * p1)):,}", "POSTS LOADED (166 TIMELINES)"),
            (f"{int(round(140 * p1))}", "NORMALIZED CREATORS"),
            (f"{int(round(6484 * p2)):,}", "MATURE ROOT POSTS"),
        ]
        for idx, (val, lbl) in enumerate(stats):
            y = 585 + idx * 205
            d.rounded_rectangle([64, y, W - 64, y + 175], radius=18, fill=(255, 255, 255), outline=BORDER_L, width=3)
            d.text((104, y + 26), val, fill=INK, font=font(76, True))
            d.text((104, y + 116), lbl, fill=MUTED, font=font(28, True))

        if p3 > 0.01:
            y_off = int((1.0 - p3) * 40)
            d.rounded_rectangle([64, 1230 + y_off, W - 64, 1740 + y_off], radius=18, fill=DARK_BG)
            d.text((100, 1272 + y_off), "xai-org/x-algorithm (303c941)", fill=CYAN, font=font(34, True))
            d.text((100, 1345 + y_off), "diversity_multiplier:", fill=LIGHT_TXT, font=font(32, True))
            d.text((100, 1392 + y_off), "mult(k) = 0.75 * 0.5^k + 0.25", fill=GREEN_BRIGHT, font=font(32, False))
            d.text((100, 1445 + y_off), "Per-batch ONLY. No 24h counter.", fill=DARK_MUTED, font=font(28, False))
            d.text((100, 1525 + y_off), "Within-author fixed effects", fill=GREEN_BRIGHT, font=font(32, True))
            d.text((100, 1580 + y_off), "2,000x perms | 7-fold LONO", fill=LIGHT_TXT, font=font(30, False))
            d.text((100, 1650 + y_off), "3/3 synthetic placebos passed", fill=DARK_MUTED, font=font(26, False))

        draw_watermark(d, W, H, portrait=True, dark=False)
        return img.tobytes()

    elif t < b2:
        img = Image.new("RGB", (W, H), DARK_BG)
        d = ImageDraw.Draw(img)

        d.rounded_rectangle([64, 150, 520, 206], radius=10, fill=RED_DARK)
        d.text((90, 160), "NO EFFECT DETECTED", fill=LIGHT_TXT, font=font(30, True))
        d.text((64, 240), "UNSUPPORTED", fill=LIGHT_TXT, font=font(74, True))
        d.text((64, 330), "GROWTH ADVICE", fill=RED, font=font(74, True))

        myths = [
            ("DAILY POST CAP", "NO EFFECT DETECTED", f"4th+ post 3h+ apart: {cd['d4_b']:+.2f} SD", "No 24h counter in public code"),
            ("MAGIC POSTING HOUR", "NO EFFECT DETECTED", "6 Eastern Time blocks: no effect", "No consistent hour winner"),
            ("CAROUSELS & HASHTAGS", "NO EFFECT DETECTED", "No effect detected vs text-only", "Hashtags rarer in 10x+ hits"),
        ]
        for idx, (title, badge, l1, l2) in enumerate(myths):
            y = 475 + idx * 410
            d.rounded_rectangle([64, y, W - 64, y + 365], radius=18, fill=DARK_CARD, outline=RED_DARK, width=3)
            d.text((100, y + 36), title, fill=LIGHT_TXT, font=font(46, True))

            bw = d.textlength(badge, font=font(32, True)) + 40
            d.rounded_rectangle([100, y + 115, 100 + bw, y + 176], radius=10, fill=RED_DARK)
            d.text((120, y + 126), badge, fill=LIGHT_TXT, font=font(32, True))

            d.text((100, y + 215), l1, fill=(254, 202, 202), font=font(34, True))
            d.text((100, y + 272), l2, fill=DARK_MUTED, font=font(30, False))

        d.text((64, 1735), "Within-author fixed effects | 6,484 mature root posts", fill=DARK_MUTED, font=font(28, True))
        draw_watermark(d, W, H, portrait=True, dark=True)
        return img.tobytes()

    elif t < b3:
        img = Image.new("RGB", (W, H), DARK_BG)
        d = ImageDraw.Draw(img)
        bt = t - b2
        p = ease_out(bt / 1.4)

        d.rounded_rectangle([64, 150, 540, 206], radius=10, fill=GREEN)
        d.text((90, 160), "INTER-POST SPACING", fill=LIGHT_TXT, font=font(30, True))
        d.text((64, 240), "UNDER-3H POSTS", fill=LIGHT_TXT, font=font(74, True))
        d.text((64, 330), "SHOW A REACH DIP", fill=GREEN_BRIGHT, font=font(74, True))
        d.text((64, 435), "Consistent with same-batch decay in code", fill=DARK_MUTED, font=font(32, False))

        for idx, (lbl, zval, tag, col) in enumerate(cd["sp_bins"]):
            y = 540 + idx * 225
            d.rounded_rectangle([64, y, W - 64, y + 190], radius=16, fill=DARK_CARD, outline=col, width=3)
            d.text((100, y + 26), lbl, fill=LIGHT_TXT, font=font(44, True))
            d.text((100, y + 86), f"{zval:+.2f} SD   ({tag})", fill=col, font=font(32, True))

            zero_x = 760
            d.line([(zero_x, y + 30), (zero_x, y + 160)], fill=DARK_MUTED, width=3)
            bw = int(abs(zval) * 1650 * p)
            if zval < 0:
                d.rounded_rectangle([zero_x - max(10, bw), y + 58, zero_x, y + 132], radius=8, fill=col)
            else:
                d.rounded_rectangle([zero_x, y + 58, zero_x + max(10, bw), y + 132], radius=8, fill=col)

        d.text((64, 1710), "0/140 author flips | 0/7 niche flips", fill=GREEN_BRIGHT, font=font(34, True))
        draw_watermark(d, W, H, portrait=True, dark=True)
        return img.tobytes()

    else:
        img = Image.new("RGB", (W, H), CREAM)
        d = ImageDraw.Draw(img)
        bt = t - b3

        d.rounded_rectangle([64, 150, 580, 206], radius=10, fill=GREEN)
        d.text((90, 160), "HIGHER-REACH SIGNALS", fill=CREAM, font=font(30, True))
        d.text((64, 240), "4 ROBUST", fill=INK, font=font(76, True))
        d.text((64, 330), "ASSOCIATIONS", fill=GREEN, font=font(76, True))

        levers = [
            (0.0, "Visual Replies (Chart/Img)", f"{cd['rep_med']:.2f}x", 1.00, f"{cd['rep_med']:.2f}x the reach of text replies"),
            (1.1, "Self-Reply Threads", f"{cd['sr_b']:+.2f} SD", 0.72, "Within-author FE (reverse causation possible)"),
            (2.2, "Native Video", f"{cd['vid_b']:+.2f} SD", 0.62, "Within-author FE (holds in joint model)"),
            (3.3, "Long-Form (> 280 chars)", f"{cd['lng_b']:+.2f} SD", 0.42, "Within-author FE (holds in joint model)"),
        ]
        for idx, (delay, name, badge, frac, sub) in enumerate(levers):
            p = ease_out((bt - delay) / 0.75)
            y = 465 + idx * 315
            d.rounded_rectangle([64, y, W - 64, y + 275], radius=18, fill=GREEN_SOFT, outline=(167, 243, 208), width=3)
            d.text((100, y + 28), name, fill=INK, font=font(42, True))
            d.text((100, y + 86), sub, fill=GREEN, font=font(29, False))

            bar_w = 640
            bw = int(bar_w * frac * p)
            d.rounded_rectangle([100, y + 158, 100 + bar_w, y + 226], radius=12, fill=(209, 250, 229))
            if bw > 12:
                d.rounded_rectangle([100, y + 158, 100 + bw, y + 226], radius=12, fill=GREEN)
            d.text((765, y + 166), badge, fill=GREEN, font=font(46, True))

        d.text((64, 1765), "6,484 roots | 140 creators | 3/3 placebos passed", fill=MUTED, font=font(28, True))
        draw_watermark(d, W, H, portrait=True, dark=False)
        return img.tobytes()


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
        text=True,
    ).strip()
    return float(out)


def encode_video(out_path: str, w: int, h: int, vo_wav: str, dur: float, beats: tuple, cd: dict, render_fn):
    total_frames = int(round(dur * FPS))
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "pipe:0",
        "-i", vo_wav,
        "-filter:a", "atempo=1.06,apad",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{dur:.2f}",
        "-movflags", "+faststart",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for f in range(total_frames):
        proc.stdin.write(render_fn(f / FPS, beats, cd))
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with rc={rc} for {out_path}")
    print(f"Encoded {out_path} ({os.path.getsize(out_path):,} bytes, {dur:.2f}s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vo", required=True, help="Path to Charon TTS WAV narration file")
    args = ap.parse_args()
    cd = load_chart_data()
    vo_dur = probe_duration(args.vo) / 1.06
    dur = min(29.5, round(vo_dur + 0.55, 2))
    beats = (round(dur * 0.25, 2), round(dur * 0.53, 2), round(dur * 0.74, 2))
    encode_video(OUT_16X9, 1920, 1080, args.vo, dur, beats, cd, render_frame_16x9)
    encode_video(OUT_9X16, 1080, 1920, args.vo, dur, beats, cd, render_frame_9x16)


if __name__ == "__main__":
    main()
