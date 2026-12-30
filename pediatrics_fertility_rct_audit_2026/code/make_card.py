"""Render a 1600 x 1200 indexed PNG from the verified audit results on macOS."""

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "figures/pediatrics_fertility_rct_audit_card_v1.png"
FONTS = Path("/System/Library/Fonts/Supplemental")
PAPER, INK, GRAY = "#FBF6EB", "#252D2A", "#585F57"
RUST, TEAL, LINE = "#AB452A", "#006961", "#D7CDBB"
SANS, BOLD, SERIF = "Arial", "Arial Bold", "Georgia"


def render():
    data = json.loads((ROOT / "results/verified_findings.json").read_text())
    trials = {
        p["pmcid"]: p
        for p in data["papers"]
        if any(f["level"] == 3 for f in p["findings"])
    }
    assert len(trials) == 3
    neo = trials["PMC10710382"]["findings"]
    assert len({tuple(r["counts"]) for r in neo}) == 1
    labs = {r["outcome"]: r for r in trials["PMC12667153"]["findings"]}
    milk = trials["PMC11069207"]
    (row,) = milk["findings"]
    im = Image.new("RGB", (1600, 1200), PAPER)
    draw = ImageDraw.Draw(im)

    def label(x, y, s, size, face=SANS, color=INK, anchor="lm"):
        font = ImageFont.truetype(str(FONTS / (face + ".ttf")), size)
        box = draw.textbbox((x, y), s, font=font, anchor=anchor)
        assert (
            0 <= box[0] < box[2] <= 1600
            and 0 <= box[1] < box[3] <= 1200
            and chr(8212) not in s
        ), s
        draw.text(
            (x, y),
            s,
            font=font,
            fill=color,
            anchor=anchor,
            stroke_width=4 if 365 < y < 760 and x > 450 else 0,
            stroke_fill=PAPER,
        )

    def dot(x, y, color, r=11):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)

    def x(p):
        return round(541 + 1880 * p)

    draw.rectangle((72, 52, 119, 60), fill=RUST)
    label(
        140, 56, "PEDIATRICS  /  FERTILITY     •     STATISTICAL AUDIT", 23, BOLD, RUST
    )
    label(1526, 56, "LEVEL 3     /     3 UNRETRACTED TRIALS", 22, BOLD, GRAY, "rm")
    label(70, 142, "Reported and recalculated p-values", 77, SERIF)
    label(
        74,
        218,
        "Primary or headline outcomes in three randomized trials among 5,351 papers screened",
        33,
    )
    draw.line((72, 269, 1528, 269), fill=INK, width=2)
    label(74, 316, "TWO-SIDED TESTS", 22, BOLD, GRAY)
    for xx, color, name in [
        (543, RUST, "Printed"),
        (750, TEAL, "Recalculated from tables"),
    ]:
        dot(xx, 316, color, 10)
        label(xx + 23, 316, name, 26, BOLD, color)
    for xx in range(1208, 1260, 13):
        draw.line((xx, 316, xx + 6, 316), fill=GRAY, width=3)
    label(1275, 316, "0.05 threshold", 26, SANS, GRAY)
    for j in range(6):
        xx = x(j / 10)
        draw.line((xx, 369, xx, 764), fill=LINE, width=2)
        label(xx, 797, f"{j / 10:.1f}", 24, SANS, GRAY, "mm")
    for y in range(369, 764, 15):
        draw.line((x(0.05), y, x(0.05), y + 7), fill=GRAY, width=2)
    for y in (493, 630):
        draw.line((73, y, 1526, y), fill=LINE, width=1)
    for y, title, subtitle, r in [
        (442, "Mortality, leaks, stricture", "PMC10710382   /   Shared counts", neo[0]),
        (
            579,
            "Red blood cell change",
            "PMC12667153   /   Student t test",
            labs["RBCs"],
        ),
        (716, "Hemoglobin change", "PMC12667153   /   Student t test", labs["Hb"]),
    ]:
        label(73, y - 29, title, 33, BOLD)
        label(74, y + 13, subtitle, 24, SANS, GRAY)
        if "fisher" in r["p"]:
            points = [(r["p"]["pearson"], "χ²"), (r["p"]["fisher"], "Fisher")]
        else:
            points = [(r["p"]["student"], "")]
        printed = r["reported_p"].strip("* ")
        limit = printed.startswith("<")
        value = Decimal(printed.lstrip("< "))
        pv = float(value)
        draw.line((x(pv), y, x(points[-1][0]), y), fill="#BEB49F", width=5)
        for prob, tag in points:
            dot(x(prob), y, TEAL, 12)
            label(x(prob), y - 39, f"{tag} {prob:.3f}".strip(), 28, BOLD, TEAL, "mm")
        if limit:
            draw.polygon(
                [(x(pv) - 11, y), (x(pv) + 10, y - 12), (x(pv) + 10, y + 12)], fill=RUST
            )
        else:
            dot(x(pv), y, RUST, 12)
        display = ("<" if limit else "") + str(
            value.quantize(Decimal(".001"), rounding=ROUND_HALF_UP)
        )
        label(x(pv), y - 39, display, 28, BOLD, RUST, "mm")
    draw.rectangle((72, 849, 1528, 1074), fill="#EFE6D2")
    draw.rectangle((72, 849, 80, 1074), fill=RUST)
    label(112, 895, "Exclusive breastfeeding during hospitalization", 36, SERIF)
    label(1488, 896, "PMC11069207   /   TABLE 2", 22, BOLD, GRAY, "rm")
    ratios = [f"{a}/{n}" for a, n in zip(row["counts"], row["arm_sizes"])]
    label(112, 961, "  &  ".join(ratios), 42, BOLD, RUST)
    label(535, 960, "Each count exceeds the number of mothers in its arm.", 31)
    bound = milk["crosschecks"]["min_p_either_order"]
    label(112, 1027, f"Printed p = {row['reported_p']}", 29, BOLD, RUST)
    label(535, 1027, f"Mother-level p ≥ {bound:.3f}", 29, BOLD, TEAL)
    label(895, 1027, "(rounded, either arm order)", 26, SANS, GRAY)
    label(
        73,
        1120,
        "One red blood cell SD exceeds its feasible range. The primary hematocrit comparison remains significant.",
        25,
        SANS,
        GRAY,
    )
    label(
        73,
        1160,
        "The calculations use published summaries. Clinical effects remain uncertain.",
        25,
        SANS,
        GRAY,
    )
    label(1525, 1150, "@rpinho_sci", 25, BOLD, "#827969", "rm")
    return im


def main():
    OUTPUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory() as d:
        source, jpeg, png = [
            Path(d) / name for name in ("source.png", "q85.jpg", "card.png")
        ]
        render().save(source)
        subprocess.run(
            [
                "sips",
                "-s",
                "format",
                "jpeg",
                "-s",
                "formatOptions",
                "85",
                source,
                "--out",
                jpeg,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        graph = "[0:v]split[a][b];[a]palettegen=max_colors=256:reserve_transparent=0[p];[b][p]paletteuse=dither=none"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                source,
                "-filter_complex",
                graph,
                "-frames:v",
                "1",
                "-pix_fmt",
                "pal8",
                "-compression_level",
                "9",
                png,
            ],
            check=True,
        )
        with Image.open(png) as im:
            assert im.size == (1600, 1200) and im.mode == "P"
            im.load()
            # Keep the FFmpeg palette and indices while optimizing PNG compression.
            im.save(OUTPUT, optimize=True)
        size, ref = OUTPUT.stat().st_size, jpeg.stat().st_size
        print(
            f"pal256 PNG {size:,} bytes / sips Q85 JPEG {ref:,} bytes = {size / ref:.2%}"
        )
        assert size * 2 < ref


if __name__ == "__main__":
    main()
