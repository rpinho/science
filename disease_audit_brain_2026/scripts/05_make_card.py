#!/usr/bin/env python3
"""Render a 4:3 warm-paper editorial summary card (lossless 256-color indexed PNG) for the 2026 brain/psychiatry audit."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
OUT_PNG = FIG_DIR / "brain_audit_2026_card_v1.png"

SVG_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  html, body {
    margin: 0;
    padding: 0;
    width: 1280px;
    height: 960px;
    background: #FBF7EF;
    overflow: hidden;
  }
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="960" viewBox="0 0 1280 960">
  <rect width="1280" height="960" fill="#FBF7EF" />

  <!-- Kicker -->
  <text x="64" y="64" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" font-weight="700" letter-spacing="1.8" fill="#2E5E3F">
    BRAIN &amp; MENTAL HEALTH AUDIT · 3,362 OPEN-ACCESS PAPERS (2024–2026)
  </text>

  <!-- Title -->
  <text x="64" y="120" font-family="Georgia, serif" font-size="40" font-weight="700" fill="#1c1c28">
    13 recent brain and depression papers
  </text>
  <text x="64" y="168" font-family="Georgia, serif" font-size="40" font-weight="700" fill="#1c1c28">
    print mathematically impossible numbers.
  </text>

  <!-- Subtitle -->
  <text x="64" y="204" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="17" fill="#6b675c">
    Deterministic check of 3,362 PubMed Central clinical trials and top-journal studies in Alzheimer's, Parkinson's,
  </text>
  <text x="64" y="227" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="17" fill="#6b675c">
    dementia, depression, and anxiety. Zero retractions and zero publisher corrections on all 13 verified papers.
  </text>

  <!-- Header rule -->
  <line x1="64" y1="250" x2="1216" y2="250" stroke="#E5DFD3" stroke-width="1.5" />

  <!-- Section 1 label -->
  <text x="64" y="286" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13" font-weight="700" letter-spacing="1.4" fill="#8a8577">
    VERIFIED ERRORS BY CHECK TYPE (13 PAPERS · ZERO FALSE POSITIVES)
  </text>

  <!-- Bar 1: OR/HR/CI (4) -->
  <text x="64" y="330" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="17" font-weight="600" fill="#1c1c28">Impossible 95% confidence ranges</text>
  <text x="64" y="351" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13.5" fill="#6b675c">Point estimate outside its own range, inverted bounds, or negative odds ratio</text>
  <rect x="640" y="312" width="460" height="36" rx="6" fill="#EDE5D4" />
  <rect x="640" y="312" width="460" height="36" rx="6" fill="#C2542C" />
  <text x="1120" y="339" font-family="Georgia, serif" font-size="28" font-weight="700" fill="#C2542C">4</text>
  <text x="1144" y="337" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" fill="#6b675c">papers</text>

  <!-- Bar 2: Table Sums (4) -->
  <text x="64" y="398" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="17" font-weight="600" fill="#1c1c28">Participant counts exceed group size</text>
  <text x="64" y="419" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13.5" fill="#6b675c">Male + female counts exceed arm N, or mutually exclusive shares sum to 105%</text>
  <rect x="640" y="380" width="460" height="36" rx="6" fill="#EDE5D4" />
  <rect x="640" y="380" width="460" height="36" rx="6" fill="#C2542C" />
  <text x="1120" y="407" font-family="Georgia, serif" font-size="28" font-weight="700" fill="#C2542C">4</text>
  <text x="1144" y="405" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" fill="#6b675c">papers</text>

  <!-- Bar 3: Statcheck (3) -->
  <text x="64" y="466" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="17" font-weight="600" fill="#1c1c28">Test statistics contradict printed p-values</text>
  <text x="64" y="487" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13.5" fill="#6b675c">Exact F or t ratios yield different p-values even allowing rounding or truncation</text>
  <rect x="640" y="448" width="460" height="36" rx="6" fill="#EDE5D4" />
  <rect x="640" y="448" width="345" height="36" rx="6" fill="#4A6A85" />
  <text x="1120" y="475" font-family="Georgia, serif" font-size="28" font-weight="700" fill="#4A6A85">3</text>
  <text x="1144" y="473" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" fill="#6b675c">papers</text>

  <!-- Bar 4: GRIM (2) -->
  <text x="64" y="534" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="17" font-weight="600" fill="#1c1c28">Impossible rating-scale averages (GRIM)</text>
  <text x="64" y="555" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13.5" fill="#6b675c">Integer cognitive or depression scales (MMSE, BDI) incompatible with stated n</text>
  <rect x="640" y="516" width="460" height="36" rx="6" fill="#EDE5D4" />
  <rect x="640" y="516" width="230" height="36" rx="6" fill="#4A6A85" />
  <text x="1120" y="543" font-family="Georgia, serif" font-size="28" font-weight="700" fill="#4A6A85">2</text>
  <text x="1144" y="541" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" fill="#6b675c">papers</text>

  <!-- Divider -->
  <line x1="64" y1="588" x2="1216" y2="588" stroke="#E5DFD3" stroke-width="1.5" />

  <!-- Section 2: Three Concrete Examples -->
  <text x="64" y="622" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13" font-weight="700" letter-spacing="1.4" fill="#8a8577">
    THREE CONCRETE EXAMPLES FROM TOP 2026 JOURNALS
  </text>

  <!-- Example 1 -->
  <text x="64" y="660" font-family="Georgia, serif" font-size="18" font-weight="700" fill="#1c1c28">
    1. Alzheimer's &amp; Dementia
  </text>
  <text x="320" y="660" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" fill="#8a8577">DOI: 10.1002/alz.71590 · Dementia progression cohort</text>
  <text x="86" y="685" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="15.5" fill="#1c1c28">
    Prints EPA hazard ratio <tspan font-family="Georgia, serif" font-weight="700" fill="#C2542C">1.01</tspan> outside its own 95% range <tspan font-family="Georgia, serif" font-weight="700" fill="#C2542C">[0.53, 0.92]</tspan>, while also printing <tspan font-family="Georgia, serif" font-weight="700">p = 0.99</tspan>.
  </text>

  <!-- Example 2 -->
  <text x="64" y="726" font-family="Georgia, serif" font-size="18" font-weight="700" fill="#1c1c28">
    2. British Journal of Psychiatry
  </text>
  <text x="366" y="726" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" fill="#8a8577">DOI: 10.1192/bjp.2025.127 · 2M-patient NHS depression/anxiety study</text>
  <text x="86" y="751" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="15.5" fill="#1c1c28">
    Abstract prints an inverted 95% range <tspan font-family="Georgia, serif" font-weight="700" fill="#C2542C">1.91 to 1.04</tspan> around odds ratio <tspan font-family="Georgia, serif" font-weight="700">0.97</tspan> (Table 3 shows 0.91 to 1.04).
  </text>

  <!-- Example 3 -->
  <text x="64" y="792" font-family="Georgia, serif" font-size="18" font-weight="700" fill="#1c1c28">
    3. JAMA Network Open
  </text>
  <text x="292" y="792" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="14" fill="#8a8577">DOI: 10.1001/jamanetworkopen.2025.57241 · 570-participant MDD/PTSD RCT</text>
  <text x="86" y="817" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="15.5" fill="#1c1c28">
    Control arm (n = 178) lists 64 men (<tspan font-family="Georgia, serif" font-weight="700">36.0%</tspan>) and 114 women (<tspan font-family="Georgia, serif" font-weight="700" fill="#C2542C">69.0%</tspan>, should be 64.0% · sums to <tspan font-family="Georgia, serif" font-weight="700" fill="#C2542C">105.0%</tspan>).
  </text>

  <!-- Takeaway strip -->
  <rect x="64" y="846" width="1152" height="44" fill="#E7EFE9" />
  <rect x="64" y="846" width="4" height="44" fill="#2f6f4f" />
  <text x="84" y="873" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="15.5" font-weight="600" fill="#1c1c28">
    <tspan fill="#2f6f4f" font-weight="700">Bottom line:</tspan> Main clinical conclusions survive in all 13 papers, yet basic arithmetic errors still clear peer review uncorrected.
  </text>

  <!-- Footnote -->
  <text x="64" y="924" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13" fill="#8a8577">
    Source: PubMed Central Open Access JATS XML (3,362 papers, 2024–2026) · Dual cross-lab blind referee audit (Opus 5.6 + GPT-6.3 Astra) · Crossref &amp; PubPeer checked.
  </text>

  <!-- Subtle bottom-right watermark -->
  <text x="1216" y="924" text-anchor="end" font-family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
        font-size="13.5" font-weight="600" fill="#8a8577" opacity="0.78">
    @rpinho_sci
  </text>
</svg>
</body>
</html>
"""


def main():
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        html_p = td_p / "card.html"
        raw_png = td_p / "raw.png"
        pal_png = td_p / "palette.png"
        jpg_p = td_p / "check.jpg"
        html_p.write_text(SVG_HTML)

        subprocess.run(
            [
                "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "--headless=new",
                "--disable-gpu",
                "--force-device-scale-factor=2",
                "--window-size=1280,960",
                f"--screenshot={raw_png}",
                f"file://{html_p}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        # Quantize to lossless 256-color indexed PNG (dither=none)
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_png),
                "-vf", "palettegen=max_colors=256:stats_mode=single",
                str(pal_png),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_png), "-i", str(pal_png),
                "-lavfi", "paletteuse=dither=none",
                "-compression_level", "9",
                str(OUT_PNG),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        # Gate: png_bytes < 0.50 * sips_Q85_JPG_bytes
        subprocess.run(
            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(raw_png), "--out", str(jpg_p)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        png_bytes = OUT_PNG.stat().st_size
        jpg_bytes = jpg_p.stat().st_size
        ratio = png_bytes / jpg_bytes
        print(f"Rendered {OUT_PNG}: png_bytes={png_bytes:,} vs sips_Q85_jpg={jpg_bytes:,} (ratio={ratio:.3f}, gate <0.50: {'PASS' if ratio < 0.50 else 'FAIL'})")


if __name__ == "__main__":
    main()
