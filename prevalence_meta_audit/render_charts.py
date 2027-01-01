#!/usr/bin/env python3
"""
Render the 100-paper hero and two v4 2x Retina warm cream-paper editorial charts (pal256 PNGs) directly
from the published scenario and prevalence_summary.json.

Court-adjudicated v4 edition:
- Zero ">99% clean" zones, zero synthetic global ranges, zero "exact Wilson".
- Plots all 27 estimates transparently with unit/scope tags, evidence-stage
  markers (filled / hollow / lower-bound arrow), and clean observed k/n counts.
- Chart 2 is strictly alphabetical within each methodological pillar, with zero
  X-reach vanity metrics and zero self-promotion optics.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import shutil
import subprocess
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HERE = Path(__file__).resolve().parent
FIG_DIR = HERE / "figures"


def render_html_to_pal256(
    html_text: str, out_pal256: Path, width: int, height: int
) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    tmp_html = FIG_DIR / f".{out_pal256.stem}.html"
    tmp_raw = FIG_DIR / f".{out_pal256.stem}_raw.png"
    tmp_pal = FIG_DIR / f".{out_pal256.stem}_palette.png"

    tmp_html.write_text(html_text, encoding="utf-8")

    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={width},{height}",
            f"--screenshot={tmp_raw}",
            f"file://{tmp_html}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(tmp_raw),
            "-vf",
            "palettegen=max_colors=256:stats_mode=full",
            str(tmp_pal),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(tmp_raw),
            "-i",
            str(tmp_pal),
            "-lavfi",
            "paletteuse=dither=none",
            str(out_pal256),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for p in (tmp_html, tmp_raw, tmp_pal):
        if p.exists():
            p.unlink()


def build_hero() -> tuple[str, int, int]:
    """Draw the 100-paper scenario at 1200 x 900 CSS pixels before 2x capture."""
    # Whole tiles keep the two serious categories at seven in total.
    categories = [
        ("fraud", 3, "2.8%", "Deliberate Fraud",
         "Faked data, altered images, or paper mills.",
         "95% MC sensitivity: 1.7%–4.2%"),
        ("bug", 4, "4.5%", "Serious Honest Bugs",
         "Coding bugs, shifted spreadsheets, broken stats.",
         "95% MC: 2.1%–7.8% · Together: 5.3%–10.4% (~7 serious in 100)"),
        ("norep", 43, "", "Don't Replicate (Not Fraud)",
         "Small samples, noisy biology, cherry-picking, chance.",
         "Including the 7 serious cases, ~50 in 100 don’t replicate."),
        ("rep", 50, "", "Replicate",
         "These findings hold up across independent labs.",
         "Results vary by field and by what the new study checks."),
    ]
    tiles, cards = [], []
    for key, count, estimate, title, description, note in categories:
        tiles.extend([f'<div class="tile {key}"></div>'] * count)
        pct = f' <small>({estimate})</small>' if estimate else ""
        cards.append(f"""
        <article class="{key}">
          <div class="swatch"></div>
          <div>
            <h2>~{count} in 100{pct}: <span>{title}</span></h2>
            <p>{description}</p>
            <em>{note}</em>
          </div>
        </article>""")

    doc = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<style>
* { box-sizing:border-box; margin:0 }
body { width:1200px; height:900px; background:#fbf7f0; color:#161412;
       font:15px -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
       padding:36px 48px 26px; -webkit-font-smoothing:antialiased }
header { height:150px }
.kicker { font-size:13px; font-weight:700; letter-spacing:1.4px; color:#b42318 }
h1 { font:700 50px/1.1 Georgia, serif; letter-spacing:0; margin:8px 0 10px }
.subtitle { font-size:19px; font-weight:500; color:#44403c }
main { display:grid; grid-template-columns:490px 1fr; gap:52px; height:596px }
.badge { display:inline-block; border:1.5px solid; border-radius:20px; color:#991b1b;
         background:#fffdf9; padding:6px 16px; font-weight:700; line-height:19px }
.grid, article, aside { background:#f4efe6; border:1.5px solid #e2d9c8 }
.grid { height:490px; margin-top:12px; display:grid; grid-template:repeat(10,1fr) / repeat(10,1fr);
        gap:7px; border-radius:15px; padding:16px }
.fraud { --color:#b42318; --ink:#b42318 }
.bug { --color:#d96b06; --ink:#b45309 }
.norep { --color:#8b9bb2; --ink:#475569 }
.rep { --color:#d6ebe0; --ink:#1e6b47 }
.tile, .swatch { background:var(--color); border-radius:5px }
.tile.rep, .rep .swatch { border:1.5px solid #2a7d56 }
.tile:first-child { position:relative }
.tile:first-child::before { content:""; position:absolute; width:30%; height:30%;
  background:#fffdf9; border-right:1.5px solid; border-bottom:1.5px solid }
.tile:first-child::after { content:""; position:absolute; left:4px; bottom:73%; width:8px;
  height:41px; background:linear-gradient(#b42318,#b42318) center top / 2px 38px no-repeat,
  radial-gradient(circle at 50% 90%,#b42318 3.5px,transparent 4px) }
figcaption, footer { display:flex; justify-content:space-between; color:#57534e; font-size:13.5px }
figcaption { margin-top:12px }
strong { color:#161412 }
section { display:grid; grid-auto-rows:110px; gap:16.5px; padding-top:13.5px; align-content:start }
article { display:flex; gap:14px; padding:19px 18px 15px 22px; position:relative;
          border-radius:13px; background:linear-gradient(to right,var(--color) 6px,#f4efe6 6px) }
article.rep { background:linear-gradient(to right,#2a7d56 6px,#f4efe6 6px) }
.swatch { width:22px; height:22px; margin-top:2px }
h2 { font-size:21px; font-weight:800; line-height:25px; letter-spacing:0 }
small { color:#44403c; font-weight:600 }
h2 span { color:var(--ink) }
article p { color:#292524; margin:5px 0 4px; line-height:19px }
em { font-size:13.5px; color:#57534e }
aside { border-radius:10px; font-size:15px; line-height:40px; text-align:center }
footer { margin-top:29px; align-items:center }
footer b { font-size:15px; color:#44403c }
</style>
<header>
  <div class="kicker">OPEN-SCIENCE META-AUDIT · SENSITIVITY-ADJUSTED PREVALENCE TRIANGULATION</div>
  <h1>Imagine 100 Published Science Papers</h1>
  <div class="subtitle">Triangulated from 18 published references &amp; 52 tracked audit projects (intent &amp; overlap modeled)</div>
</header>
<main>
  <figure>
    <div class="badge">2025 retraction flow: ~0.09 per 100 new papers (1 in 1,100)</div>
    <div class="grid">""" + "".join(tiles) + """</div>
    <figcaption><span><strong>1 square = 1 paper</strong> (100 total)</span><span>Top 50: fail to hold up · Bottom 50: replicate</span></figcaption>
  </figure>
  <section>""" + "".join(cards) + """</section>
</main>
<aside>Only <strong>8.9%</strong> of 2.75M open-access PMC papers carry a data-sharing statement · 2025 retraction flow: <strong>0.09% (1 in 1,100)</strong></aside>
<footer>
  <span>Full 52-source ledger, triangulation model &amp; field-by-field audit: github.com/rpinho/science/tree/main/prevalence_meta_audit</span>
  <b>@rpinho_sci</b>
</footer>
</html>"""
    return doc, 1200, 900


def build_chart1(summary: dict) -> tuple[str, int, int]:
    by_id = {e["id"]: e for e in summary["systematic_prevalence_estimates"]}

    # All 27 estimates grouped cleanly with explicit scope/unit tags and marker styles:
    # style: "solid" (verified/published w/ sampling CI), "hollow" (AI-flagged/subset/yield),
    #        "arrow" (incomplete lower bound), "distinct" (pre-pub, flow ratio, or AI disclosure)
    groups = [
        (
            "1. STATISTICAL & ARITHMETIC CHECKS (PUBLISHED COHORTS & SELECTED SUBSETS)",
            "#2E5E3F",
            "#EBF3EE",
            [
                ("publicpaper_paper_level", "PublicPaper (@bsilone): Fully confirmed [completion subset]", "176 / 257", "hollow"),
                ("cjhandmer_astro_deep_subset", "Casey Handmer: Astro deep-recomp [659 selected, not 50k]", "433 / 659", "hollow"),
                ("grim_any", "GRIM (Brown & Heathers 2017): Impossible mean [testable]", "36 / 71", "solid"),
                ("statcheck_any", "statcheck (Nuijten 2016): Any p-value slip [testable]", "8,273 / 16,695", "solid"),
                ("simmons_009_flagged", "Simmons (Research/009): AI-flagged [high-cited psych/soc]", "298 / 1,000", "hollow"),
                ("statcheck_gross", "statcheck (Nuijten 2016): Crossed p = 0.05 [testable]", "2,150 / 16,695", "solid"),
                ("publicpaper_item_level", "PublicPaper (@bsilone): Flagged items [ITEMS, not papers]", "829 / 11,082", "hollow"),
            ],
        ),
        (
            "2. SOURCE DATA, SPREADSHEETS & MULTI-MODAL SCANS",
            "#3B5B78",
            "#ECF2F7",
            [
                ("scienceaudit_random_any", "Science Audit (2026): Dual-AI data flags [48-journal random]", "5,212 / 37,642", "solid"),
                ("scienceaudit_random_serious", "Science Audit (2026): Serious data flags [48-journal random]", "1,373 / 37,642", "solid"),
                ("observatory_copypaste_scan", "Observatory: Copy-paste [~8% AI-screened, lower bound]", "1,559 / 246,133", "arrow"),
                ("auditscience_novel_high_crit_papers", "Audit Science (@MarcusBuffett): High/crit [selective PMC]", "4,737 / 2.11M", "hollow"),
                ("rpinho_science_unified", "rpinho/science: AI-refereed Fatal [mixed articles + files]", "61 / 115,369", "hollow"),
            ],
        ),
        (
            "3. IMAGES, NUCLEOTIDE REAGENTS & AI USE / DISCLOSURE",
            "#6C4F77",
            "#F3EEF6",
            [
                ("park_byrne_labbe_oncreports", "Park, Byrne & Labbe (2022): Wrong DNA [Oncology Reports]", "436 / 3,778", "solid"),
                ("imagetwin_genai_2026", "ImageTwin (Dec 2026): GenAI figures [AI USE, ~5.0% undiscl.]", "16,023 / 268,157", "distinct"),
                ("bik_2016_any", "Bik, Casadevall & Fang (2016): Any image dup. [40 journals]", "782 / 20,621", "solid"),
                ("bik_2016_cat2_3", "Bik, Casadevall & Fang (2016): Cat II+III [intent unknown]", "552 / 20,621", "solid"),
                ("park_byrne_labbe_gene", "Park, Byrne & Labbe (2022): Wrong DNA [Gene]", "128 / 7,399", "solid"),
                ("acuna_2018_fraudulent_reuse", "Acuna et al. (2018 preprint): Extrapolated reuse [PMC]", "~0.59% of 760k", "hollow"),
                ("cjhandmer_biomed_images", "Casey Handmer: Biomed dupes [~9% reviewed, lower bound]", "~700 / 143,560", "arrow"),
                ("melissa_duped_1_2m", "DUPED (@melissa): Verified dupes [DUPES / 1.20M papers]", "3,677 / 1.20M", "hollow"),
                ("strangemodels_full_index", "strangemodels: Cross-paper reuse [index yield, not rate]", "2,672 / 942,606", "hollow"),
            ],
        ),
        (
            "4. CLINICAL TRIALS, PRNG SCANS & ADMINISTRATIVE RETRACTIONS",
            "#A84426",
            "#FBF0EC",
            [
                ("carlisle_2021_ipd_zombie", "Carlisle (2021): 'Zombie' [PRE-PUB SUBMITTED, raw IPD]", "40 / 153", "distinct"),
                ("carlisle_2021_submitted_all_zombie", "Carlisle (2021): 'Zombie' [PRE-PUB SUBMITTED, all 526]", "43 / 526", "distinct"),
                ("carlisle_2017_baseline", "Carlisle (2017): Baseline anomaly p<1e-4 [published RCTs]", "82 / 5,015", "solid"),
                ("crossref_retractions_2025", "Retraction Watch / Crossref (2025): Retractions / articles [FLOW RATIO]", "6,041 / 6.72M", "distinct"),
                ("blacklight_overall_bound", "Blacklight: PRNG matches [500 DOIs / >1M deposits]", "500 / >1.00M", "hollow"),
                ("observatory_prng_screen", "Metascience Observatory: Published PRNG [all PMC OA]", "564 / 9.49M", "hollow"),
            ],
        ),
    ]

    W = 1440
    row_h = 34
    hdr_h = 28
    group_gap = 12
    y_start = 226

    # Pre-calculate exact height
    y_calc = y_start
    for _, _, _, rlist in groups:
        y_calc += hdr_h + 8 + len(rlist) * row_h + group_gap
    y_plot_bottom = y_calc - group_gap + 6
    H = int(y_plot_bottom + 150)

    x_label = 52
    x_plot_l = 590
    x_plot_r = 1095
    x_obs = 1255
    x_rate = 1388

    log_min = math.log10(0.001)
    log_max = math.log10(100.0)

    def x_pos(pct: float) -> float:
        v = max(0.001, min(100.0, pct))
        t = (math.log10(v) - log_min) / (log_max - log_min)
        return x_plot_l + t * (x_plot_r - x_plot_l)

    ticks = [
        (0.001, "0.001%"),
        (0.01, "0.01%"),
        (0.1, "0.1%"),
        (1.0, "1%"),
        (10.0, "10%"),
        (100.0, "100%"),
    ]

    svg: list[str] = []
    svg.append(f'<rect width="{W}" height="{H}" fill="#FBF7EF"/>')

    # Header
    svg.append(
        '<text x="52" y="42" font-family="-apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif" '
        'font-size="14" font-weight="700" letter-spacing="1.6" fill="#2E5E3F">'
        'SCIENTIFIC LITERATURE AUDITS (v4) · 19 NUMERIC-DENOMINATOR SOURCES (27 ESTIMATES)</text>'
    )
    svg.append(
        '<text x="52" y="88" font-family="Georgia, serif" font-size="38" font-weight="700" fill="#1c1c28">'
        'What different scientific audits actually found</text>'
    )
    svg.append(
        '<text x="52" y="122" font-family="-apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif" '
        'font-size="16.5" fill="#59554b">'
        'Different papers, different checks, different units. Percentages apply only to the cohort examined in each study.</text>'
    )
    svg.append(f'<line x1="52" y1="142" x2="{W-52}" y2="142" stroke="#E5DFD3" stroke-width="1.5"/>')

    # Legend strip
    ly = 169
    svg.append(f'<circle cx="62" cy="{ly-5}" r="6" fill="#2E5E3F"/>')
    svg.append(f'<text x="76" y="{ly}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="13.5" font-weight="600" fill="#2E5E3F">Published cohort (sampling CI)</text>')

    svg.append(f'<circle cx="318" cy="{ly-5}" r="6" fill="#FBF7EF" stroke="#3B5B78" stroke-width="2.5"/>')
    svg.append(f'<text x="332" y="{ly}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="13.5" font-weight="600" fill="#3B5B78">AI-flagged / subset / platform yield</text>')

    svg.append(f'<circle cx="614" cy="{ly-5}" r="6" fill="#A84426"/>')
    svg.append(f'<text x="628" y="{ly}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="13.5" font-weight="600" fill="#A84426">Pre-pub / flow ratio / AI disclosure</text>')

    svg.append(f'<line x1="896" y1="{ly-5}" x2="914" y2="{ly-5}" stroke="#8A611C" stroke-width="2.5"/>')
    svg.append(f'<polygon points="914,{ly-10} 924,{ly-5} 914,{ly}" fill="#8A611C"/>')
    svg.append(f'<text x="932" y="{ly}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="13.5" font-weight="600" fill="#8A611C">Incomplete lower bound (partial review)</text>')

    # Column headers
    hy = 205
    svg.append(
        f'<text x="{x_label}" y="{hy}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="12.5" font-weight="700" letter-spacing="0.8" fill="#7c776b">STUDY, CHECK &amp; DENOMINATOR SCOPE</text>'
    )
    svg.append(
        f'<text x="{(x_plot_l+x_plot_r)/2:.0f}" y="{hy}" text-anchor="middle" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="12.5" font-weight="700" letter-spacing="0.8" fill="#7c776b">OBSERVED DETECTION YIELD (LOG10 SCALE)</text>'
    )
    svg.append(
        f'<text x="{x_obs}" y="{hy}" text-anchor="end" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="12.5" font-weight="700" letter-spacing="0.8" fill="#7c776b">OBSERVED (k / n)</text>'
    )
    svg.append(
        f'<text x="{x_rate}" y="{hy}" text-anchor="end" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="12.5" font-weight="700" letter-spacing="0.8" fill="#7c776b">RATE</text>'
    )

    # Vertical gridlines (drawn behind data)
    for val, tlabel in ticks:
        tx = x_pos(val)
        svg.append(
            f'<line x1="{tx:.1f}" y1="{y_start}" x2="{tx:.1f}" y2="{y_plot_bottom}" '
            f'stroke="#E5DFD3" stroke-width="1"/>'
        )
        svg.append(
            f'<text x="{tx:.1f}" y="{y_plot_bottom + 24}" text-anchor="middle" '
            f'font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="13.5" font-weight="600" fill="#59554b">{tlabel}</text>'
        )

    # Draw groups & rows
    y = y_start
    for gtitle, gaccent, gbg, rlist in groups:
        svg.append(f'<rect x="52" y="{y}" width="{W-104}" height="{hdr_h}" rx="4" fill="{gbg}"/>')
        svg.append(f'<rect x="52" y="{y}" width="4" height="{hdr_h}" fill="{gaccent}"/>')
        svg.append(
            f'<text x="66" y="{y+19}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
            f'font-size="12.5" font-weight="700" letter-spacing="0.5" fill="{gaccent}">{html.escape(gtitle)}</text>'
        )
        y += hdr_h + 8

        for idx, (rid, label, obs_str, style) in enumerate(rlist):
            yc = y + row_h / 2
            if idx % 2 == 1:
                svg.append(
                    f'<rect x="52" y="{y+1}" width="{W-104}" height="{row_h-2}" rx="3" fill="#F4EFE5" opacity="0.65"/>'
                )

            st = by_id[rid]["stats"]
            pct = st["pct"]
            lo = st["ci_lo_pct"]
            hi = st["ci_hi_pct"]

            svg.append(
                f'<text x="{x_label}" y="{yc+5}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
                f'font-size="13.8" font-weight="500" fill="#1c1c28">{html.escape(label)}</text>'
            )

            x_pt = x_pos(pct)
            if style == "solid":
                col = "#2E5E3F"
                if lo is not None and hi is not None:
                    x_lo = x_pos(lo)
                    x_hi = x_pos(hi)
                    svg.append(
                        f'<line x1="{x_lo:.1f}" y1="{yc:.1f}" x2="{x_hi:.1f}" y2="{yc:.1f}" '
                        f'stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
                    )
                svg.append(f'<circle cx="{x_pt:.1f}" cy="{yc:.1f}" r="5.8" fill="{col}"/>')
            elif style == "distinct":
                col = "#A84426"
                if lo is not None and hi is not None:
                    x_lo = x_pos(lo)
                    x_hi = x_pos(hi)
                    svg.append(
                        f'<line x1="{x_lo:.1f}" y1="{yc:.1f}" x2="{x_hi:.1f}" y2="{yc:.1f}" '
                        f'stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
                    )
                svg.append(f'<circle cx="{x_pt:.1f}" cy="{yc:.1f}" r="5.8" fill="{col}"/>')
            elif style == "arrow":
                col = "#8A611C"
                svg.append(
                    f'<line x1="{x_pt:.1f}" y1="{yc:.1f}" x2="{min(x_plot_r, x_pt+22):.1f}" y2="{yc:.1f}" '
                    f'stroke="{col}" stroke-width="2.8"/>'
                )
                ax = min(x_plot_r, x_pt + 22)
                svg.append(
                    f'<polygon points="{ax:.1f},{yc-5:.1f} {ax+9:.1f},{yc:.1f} {ax:.1f},{yc+5:.1f}" fill="{col}"/>'
                )
                svg.append(f'<circle cx="{x_pt:.1f}" cy="{yc:.1f}" r="5.2" fill="#FBF7EF" stroke="{col}" stroke-width="2.4"/>')
            else:
                col = "#3B5B78"
                if lo is not None and hi is not None:
                    x_lo = x_pos(lo)
                    x_hi = x_pos(hi)
                    svg.append(
                        f'<line x1="{x_lo:.1f}" y1="{yc:.1f}" x2="{x_hi:.1f}" y2="{yc:.1f}" '
                        f'stroke="{col}" stroke-width="2.4" stroke-dasharray="3,2"/>'
                    )
                svg.append(f'<circle cx="{x_pt:.1f}" cy="{yc:.1f}" r="5.5" fill="#FBF7EF" stroke="{col}" stroke-width="2.6"/>')

            svg.append(
                f'<text x="{x_obs}" y="{yc+5}" text-anchor="end" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
                f'font-size="13.2" fill="#59554b">{html.escape(obs_str)}</text>'
            )

            if rid == "blacklight_overall_bound":
                rate_str = "<0.05%"
            elif style == "arrow":
                rate_str = f">={pct:.2f}%"
            elif pct < 0.02:
                rate_str = f"{pct:.4f}%"
            elif pct < 1.0:
                rate_str = f"{pct:.2f}%"
            else:
                rate_str = f"{pct:.1f}%"

            svg.append(
                f'<text x="{x_rate}" y="{yc+5}" text-anchor="end" font-family="Georgia, serif" '
                f'font-size="15" font-weight="700" fill="{col}">{html.escape(rate_str)}</text>'
            )
            y += row_h
        y += group_gap

    # Bottom Metal Detector callout
    strip_y = H - 102
    svg.append(f'<rect x="52" y="{strip_y}" width="{W-104}" height="48" rx="4" fill="#EFEBE1"/>')
    svg.append(f'<rect x="52" y="{strip_y}" width="4" height="48" fill="#2E5E3F"/>')
    svg.append(
        f'<text x="68" y="{strip_y + 20}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="13.8" fill="#1c1c28"><tspan font-weight="700" fill="#2E5E3F">Metal Detector Rule: </tspan>'
        f'A flag alone cannot prove fraud or conclusion reversal, and no flag is not a clean bill of health.</text>'
    )
    svg.append(
        f'<text x="68" y="{strip_y + 39}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="13" fill="#59554b">'
        f'Wilson score 95% CIs (sampling error only) are omitted on flow ratios, panel extrapolations, partial reviews, clustered items &amp; mixed units.</text>'
    )

    svg.append(
        f'<text x="52" y="{H - 22}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="12" fill="#7c776b">'
        f'Snapshot Jan 1, 2027 (01:48 UTC) · Compiled by Ricardo Pinho (operates rpinho/science; excluded from 3-number summary). Full methods: github.com/rpinho/science</text>'
    )
    svg.append(
        f'<text x="{W - 52}" y="{H - 22}" text-anchor="end" '
        f'font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="13.5" font-weight="600" '
        f'fill="#7c776b" opacity="0.8">@rpinho_sci</text>'
    )

    doc = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; padding: 0; background: #FBF7EF; overflow: hidden; }}
svg {{ display: block; }}
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
{''.join(svg)}
</svg></body></html>"""
    return doc, W, H


def build_chart2(live: dict) -> tuple[str, int, int]:
    # Strictly alphabetical within each of the 4 pillars; zero vanity X reach metrics;
    # zero self-promotion optics (rpinho/science sits alphabetically in Group B).
    sec_a = sorted([
        ("Anonymous PubPeer & Neuroskeptic", "PRNG Catalyst (Oct 2026)", "1 paper (NeuroSTORM)", "Cracked 4-call seed-42 recipe in PDF vectors; EoC issued"),
        ("Blacklight Science (Derik Kauffman)", "PRNG Source Data", ">1M source-data deposits", "500 unique DOIs (<0.05%; 168 Nat. Comms, ~0.45% reported)"),
        ("Chris DeWeese (@chrisdeweese_)", "Education PRNG Audit", "Targeted ed. datasets", "Matched 6,607-student survey & 10k-student file to seed 42"),
        ("DVU, Integrity, Aldous & 'David'", "PRNG Replications", "Single cases / Blacklight 500", "Independent seed-42 replays, author clusters & dev-psych scan"),
        ("Lior Pachter & Sina Booeshaghi", "Deep Source & Review Audits", "Baker Nature & genomics", "Fig. 4g control-scaling check & peer-review file audit"),
        ("Matteo Lisi (Royal Holloway)", "Early PRNG Audit (Oct 2026)", "1 scatterplot paper", "Parameter search matching scatterplot to NumPy seed 42"),
        ("Metascience Observatory (Elton & Fitzgerald)", "PRNG + Copy-Paste", "9.49M PMC / 246k CP", "564 live PRNG (48 rev., 844 combined); 1,559 CP (~8% scr.)"),
        ("Sergei Kosakovsky Pond (Temple)", "Generator Share Analysis", "Blacklight 500 dataset", "NumPy share of detected hits: 1.8% (2014-22) -> 76.4% (2026)"),
    ], key=lambda r: r[0].lower())

    project_counts = (
        f"{live['dual_refereed_fatal']} Fatal / {live['dual_refereed_major']} Major tracked, "
        f"{live['author_reply_outcomes_all_time']['confirmed_total']} confirmed all-time"
    )
    sec_b = sorted([
        ("anomalies.io", "Open Anomaly Catalog", "Public searchable DB", "8,780 anomalies (4,332 images, 4,160 stats, 288 data)"),
        ("Audit Science (Marcus Buffett)", "Multi-Modal Rust CV", "2.11M selective PMC", "4,737 novel high/crit papers (5,595 findings); 41 retracted"),
        ("Bunsen & PubBug (Donncha O'Toole)", "Paper & Software Audits", "226 papers / 91 pkgs", "50+ Nature-family checks; 21 merged upstream software fixes"),
        ("Casey Handmer (@CJHandmer)", "Astro + Biomed AI/CV", "659 astro / 143.6k bio", "433/659 deep astro subset; ~700 biomed (~9% reviewed)"),
        ("Clear Skies & Proofig AI", "Commercial Pre-Screen", "Publisher-wide streams", "Pre-pub blot/GenAI checks & paper-mill network scoring"),
        ("DUPED (Melissa / rtrd.dev)", "Biomed Image Dupes", "1.20M papers / 8.3M figs", "3,677 verified dupes (3,649 within, 28 cross; 234 actioned)"),
        ("ImageTwin (Dec 2026 White Paper)", "AI Use & Image Dupes", "268,157 PMC (Aug-Nov)", "16,023 papers / 29,395 GenAI figs (5.98%; ~5.0% undiscl.)"),
        ("Paper Broadside (stlin256)", "AI/ML Eval Registry", "219 public cases", "Reproducible ML/robotics benchmark & table audit registry"),
        ("PublicPaper (Ben Silone)", "Multi-Model Consensus", "5.01M idx / 257 full", "829/11,082 items (7.5%); 176/257 confirmed subset (68.5%)"),
        ("Ricardo Pinho (rpinho/science)", "Deterministic XML/Excel", "68.2k art. + 47.2k files", project_counts),
        ("Science Audit (Jack Yuan)", "Random Data-File Scan", "37,642 OA (48 journals)", "3.65% AI-rated serious, 185 confirmed, 78 notices in separate cohort"),
        ("Simmons AI Audits (Josh C. Simmons)", "High-Cited AI Audit", "1,000 psych/soc/hum", "298/1,000 AI-flagged (30/30 spot-checked; 6/30 Tier 3)"),
        ("strangemodels (@strangemodels)", "Cross-Paper Image Reuse", "942.6k art. / 4.68M figs", "2,672 listed papers (author warns not misconduct prevalence)"),
    ], key=lambda r: r[0].lower())

    sec_c = sorted([
        ("Acuna, Brookes & Kording (2018)", "PMC Image Reuse (Preprint)", "760,036 PMC (~2M figs)", "~0.59% panel-extrapolated fraudulent figure reuse"),
        ("Bik, Casadevall & Fang (2016)", "Human Visual Blot Audit", "20,621 biomed (40 jrn)", "3.79% (782) any dup.; 2.68% (552) Cat II+III (intent unk.)"),
        ("Carlisle (2017 & 2021, Anaesthesia)", "RCT Baseline & Raw IPD", "5,015 pub / 526 subm.", "1.64% pub. baseline; 8.2% all / 26.1% IPD submitted zombie"),
        ("Retraction Watch / Crossref (Oransky & Marcus)", "Administrative Retractions", "6.72M articles (2025)", "6,041 retractions / 6.72M new articles (0.090% flow ratio)"),
        ("GRIM (Brown & Heathers 2017)", "Integer-Mean Arithmetic", "71 testable (of 260)", "50.7% (36/71) inconsistent mean (13.8% floor across 260)"),
        ("Park, Byrne & Labbe (2022, Seek & Blastn)", "Nucleotide Reagents", "7,399 Gene / 3,778 Onc", "1.73% Gene; 11.54% Oncology Reports; 712 across 5 corpora"),
        ("Problematic Paper Screener (Cabanac et al.)", "Tortured Phrases / Mills", "~130M monitored works", "~19,000 tortured-phrase papers; >1,000 retractions catalyzed"),
        ("statcheck (Nuijten et al. 2016)", "APA NHST p-Values", "16,695 testable (30.7k)", "49.6% (8,273) any slip; 12.9% (2,150) crossed p = 0.05"),
    ], key=lambda r: r[0].lower())

    sec_d = sorted([
        ("Asturias Project & PubPeer", "Trackers & Clearinghouse", "Global literature", "526k+ PubPeer comments (~285k papers); weekly retraction tracker"),
        ("Black Spatula & YesNoError", "2024-25 Early LLM Audits", "~500 / paused 2027-01-01", "Early LLM sprint (~10% FP); YNE high FP & Vercel paused"),
        ("Data Colada (Simonsohn, Nelson & Simmons)", "Forensic Behavioral Stats", "Targeted investigations", "Pioneered p-curve, Excel metadata forensics & landmark audits"),
        ("Dorothy Bishop, Leonid Schneider & Nick Wise", "Paper Mills & Journalism", "Special issues / mills", "Exposed paper-mill rings, brokered authorship & tortured phrases"),
        ("ERROR (Elson, Arslan & Hussey)", "Opt-In Human Bug Bounty", "6 done / 8 pending", "Canonical 5-level severity taxonomy; paid expert code reviews"),
        ("Kapoor & Narayanan (2023, Patterns)", "ML Data Leakage Survey", "294 affected papers", "8-type ML data-leakage taxonomy across 17 scientific fields"),
        ("Kevin Patrick (Cheshire) & Mu Yang", "Human Blot & Mill Forensics", "Thousands of dossiers", "Extensive PubPeer blot, microscopy & neuroscience portfolios"),
        ("mathluvr3000, AmericanDebunk & Cinna Davis", "Targeted Plot/Excel Audits", "Single/small case sets", "Plot-point exclusions, image reuse & 15-digit Excel checks"),
        ("Sholto David & Reese Richardson", "Image & Vendor Forensics", ">=15 antibody vendors", "Dana-Farber blots & 2026 commercial antibody catalog audits"),
    ], key=lambda r: r[0].lower())

    W = 1440
    row_step = 34
    hdr_h = 28
    y_start = 208

    sections = [
        ("A. SEEDED SYNTHETIC DATA (PRNG) WAVE (12 ENTRIES · ALPHABETICAL)", "#A84426", "#FBF0EC", sec_a),
        ("B. SYSTEMATIC AI SCANNERS & OPEN PLATFORMS (14 ENTRIES · ALPHABETICAL)", "#2E5E3F", "#EBF3EE", sec_b),
        ("C. CLASSIC PEER-REVIEWED CORPUS AUDITS & REGISTRIES (9 ENTRIES · ALPHABETICAL)", "#3B5B78", "#ECF2F7", sec_c),
        ("D. TARGETED SLEUTHS, INVESTIGATIVE PROJECTS & BUG BOUNTIES (17 ENTRIES · ALPHABETICAL)", "#7A5B2A", "#F6F0E4", sec_d),
    ]

    y_calc = y_start
    for _, _, _, rlist in sections:
        y_calc += hdr_h + 10 + len(rlist) * row_step + 12
    H = int(y_calc + 108)

    c1, c2, c3, c4 = 52, 430, 670, 915

    svg: list[str] = []
    svg.append(f'<rect width="{W}" height="{H}" fill="#FBF7EF"/>')

    # Header
    svg.append(
        '<text x="52" y="42" font-family="-apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif" '
        'font-size="14" font-weight="700" letter-spacing="1.6" fill="#2E5E3F">'
        'SCIENCE-AUDIT ECOSYSTEM DIRECTORY (v4) · 52 PROJECTS, INVESTIGATORS &amp; DATASETS</text>'
    )
    svg.append(
        '<text x="52" y="88" font-family="Georgia, serif" font-size="38" font-weight="700" fill="#1c1c28">'
        'Who is checking the scientific literature?</text>'
    )
    svg.append(
        '<text x="52" y="122" font-family="-apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif" '
        'font-size="16.5" fill="#59554b">'
        '51 external sources (Jan 1, 2027 at 01:48 UTC) plus rpinho/science (14:06 UTC), grouped by method and ordered alphabetically.</text>'
    )
    svg.append(f'<line x1="52" y1="142" x2="{W-52}" y2="142" stroke="#E5DFD3" stroke-width="1.5"/>')

    hy = 180
    for x, title in [
        (c1, "INVESTIGATOR / PROJECT"),
        (c2, "METHOD / FOCUS"),
        (c3, "CORPUS / SCOPE"),
        (c4, "REPORTED FINDINGS & KEY CAVEAT"),
    ]:
        svg.append(
            f'<text x="{x}" y="{hy}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
            f'font-size="12.5" font-weight="700" letter-spacing="0.8" fill="#7c776b">{title}</text>'
        )

    y = y_start
    for title, accent, bg, rows in sections:
        svg.append(f'<rect x="52" y="{y}" width="{W-104}" height="{hdr_h}" rx="4" fill="{bg}"/>')
        svg.append(f'<rect x="52" y="{y}" width="4" height="{hdr_h}" fill="{accent}"/>')
        svg.append(
            f'<text x="66" y="{y+19}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
            f'font-size="12.5" font-weight="700" letter-spacing="0.5" fill="{accent}">{html.escape(title)}</text>'
        )
        y += hdr_h + 10

        for idx, (name, method, scope, finding) in enumerate(rows):
            yc = y + row_step / 2
            if idx % 2 == 1:
                svg.append(f'<rect x="52" y="{y+1}" width="{W-104}" height="{row_step-2}" rx="3" fill="#F4EFE5" opacity="0.65"/>')

            svg.append(
                f'<text x="{c1}" y="{yc+5}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
                f'font-size="13.2" font-weight="600" fill="#1c1c28">{html.escape(name)}</text>'
            )
            svg.append(
                f'<text x="{c2}" y="{yc+5}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
                f'font-size="12.8" fill="#59554b">{html.escape(method)}</text>'
            )
            svg.append(
                f'<text x="{c3}" y="{yc+5}" font-family="Georgia, serif" '
                f'font-size="13" font-weight="700" fill="#1c1c28">{html.escape(scope)}</text>'
            )
            svg.append(
                f'<text x="{c4}" y="{yc+5}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
                f'font-size="12.8" font-weight="500" fill="{accent}">{html.escape(finding)}</text>'
            )
            y += row_step
        y += 12

    strip_y = H - 92
    svg.append(f'<rect x="52" y="{strip_y}" width="{W-104}" height="42" rx="4" fill="#EFEBE1"/>')
    svg.append(f'<rect x="52" y="{strip_y}" width="4" height="42" fill="#3B5B78"/>')
    svg.append(
        f'<text x="68" y="{strip_y + 26}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="13.5" fill="#1c1c28"><tspan font-weight="700" fill="#3B5B78">Conflict disclosure: </tspan>'
        f'Ricardo Pinho runs rpinho/science. Its counts are excluded from the retraction flow, image duplication and p-value summary.</text>'
    )

    svg.append(
        f'<text x="52" y="{H - 22}" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" '
        f'font-size="12" fill="#7c776b">'
        f'Full 52-entry machine-readable ledger, primary URLs &amp; optional reach appendix: github.com/rpinho/science/tree/main/prevalence_meta_audit</text>'
    )
    svg.append(
        f'<text x="{W - 52}" y="{H - 22}" text-anchor="end" '
        f'font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="13.5" font-weight="600" '
        f'fill="#7c776b" opacity="0.8">@rpinho_sci</text>'
    )

    doc = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; padding: 0; background: #FBF7EF; overflow: hidden; }}
svg {{ display: block; }}
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
{''.join(svg)}
</svg></body></html>"""
    return doc, W, H


def main() -> None:
    parser = argparse.ArgumentParser(description="Render v4 global prevalence editorial charts.")
    parser.add_argument("--copy-to", type=Path, default=None, help="Optional extra output directory")
    parser.add_argument("--hero-only", action="store_true", help="Render just the 100-paper card")
    args = parser.parse_args()

    hero = FIG_DIR / "hero_100_papers_v4_pal256.png"
    doc, w, h = build_hero()
    render_html_to_pal256(doc, hero, w, h)
    print(f"Rendered {hero.name}: {hero.stat().st_size:,} bytes")
    if args.hero_only:
        if args.copy_to:
            args.copy_to.mkdir(parents=True, exist_ok=True)
            shutil.copy2(hero, args.copy_to)
        return

    summary = json.loads((HERE / "prevalence_summary.json").read_text(encoding="utf-8"))

    c1 = FIG_DIR / "chart1_prevalence_by_class_v4_pal256.png"
    c2 = FIG_DIR / "chart2_detectives_matrix_v4_pal256.png"

    doc1, w1, h1 = build_chart1(summary)
    doc2, w2, h2 = build_chart2(summary["rpinho_science_live"])

    render_html_to_pal256(doc1, c1, w1, h1)
    render_html_to_pal256(doc2, c2, w2, h2)

    if args.copy_to:
        args.copy_to.mkdir(parents=True, exist_ok=True)
        for src in (hero, c1, c2):
            dst = args.copy_to / src.name
            shutil.copy2(src, dst)
            print(f"Rendered {src.name}: {src.stat().st_size:,} bytes -> {dst}")
    else:
        for src in (c1, c2):
            print(f"Rendered {src.name}: {src.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
