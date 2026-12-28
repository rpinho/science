# Top-Journal Statistical Forensics Census (2024-2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25730882.svg)](https://doi.org/10.5281/zenodo.25730882)
[![Court Verdict](https://img.shields.io/badge/3--Model%20Court-ACCEPT-16a34a.svg)](#3-model-adversarial-court)
[![Papers Audited](https://img.shields.io/badge/Papers%20Audited-10%2C581-1d4ed8.svg)](#corpus-design)
[![PubPeer Overlap](https://img.shields.io/badge/PubPeer%20Overlap-0%20%2F%2024%20(0%25)-dc2626.svg)](#track-b-pubpeer-and-crossref-blind-spot)

> **Important Scope Note:** Every discrepancy documented here reflects an exact mathematical inconsistency in the published full-text JATS XML (*"cannot be correct as printed"*). This audit does **not** allege fraud or research misconduct, and *"irreconcilable"* refers strictly to the published article text (supplementary source data files could still clarify transcription or reporting errors).

## Executive Summary

We audited **10,581** open-access research articles published in **2024-2026** across five flagship multidisciplinary and life-science journals (**Cell**, **PNAS**, **eLife**, **PLOS Biology**, and **Science Advances**), strictly excluding all 12,150 DOIs from prior audits. Using deterministic JATS XML full-text parsing and exact `scipy.stats` recalculation across **11,405** inline null-hypothesis significance tests (`t`, `F`, `chi2`, `r`, `z`) plus explicit `k/N (X%)` percentage checks and `<table-wrap>` column-duplication scans, we identified high-severity candidate discrepancies and subjected every single one to an independent **3-Model Adversarial Court** (`Blue Defense: Claude Opus`, `Red Traceable Re-Verifier: GPT-6.3 Astra`, `Blind Arbiter: Claude Sonnet`) reading verbatim primary XML sources.

- **Total Papers Audited (100% full-text JATS XML):** `10,581` (`2024`: `3,497`; `2025`: `3,576`; `2026`: `3,508`)
- **Total NHST Statistics Recalculated:** `11,405` across `736` papers (`7.0%` of corpus)
- **3-Model Court Verdict:** `ACCEPT` (`0` XML parser errors across all `40/40` verified excerpts)
- **Court-Verified Papers with Impossible Printed Math:** **`24` papers**
  - **`5` Irreconcilable Significance Reversals** (`VERIFIED_IRRECONCILABLE_REVERSAL`): reported `p < 0.05` where exact recalculated `p >= 0.05` and no clean `df`/digit-slip/notation reconstruction from the article text rescues the claimed inference.
  - **`16` Impossible Statistical Typos / Swaps / DF Errors** (`VERIFIED_IMPOSSIBLE_STAT_TYPO`): printed numbers cannot be correct as published, with a plausible transcription, swapped-condition, wrong-`df`, or post-hoc misattribution explanation.
  - **`3` Impossible Percentage Tables / Sentences** (`VERIFIED_IMPOSSIBLE_PERCENTAGE`): explicit `k/N (X%)` arithmetic contradictions inside a single XML cell or sentence (off by `5.7` to `10.1` percentage points, including a Table 1 where three complementary rows sum to `110%`).
- **Track B (PubPeer & Crossref Overlap):** **`0 / 24` (`0.0%`)**. Every single verified paper (including `8` from 2024 and `12` from 2025 with 1-2 years of public exposure) had **zero PubPeer comments** and **zero Crossref corrections or retractions** as of December 28, 2026.

![Scorecard](figures/scorecard_4x3_v1.png)

## Corpus Design

Articles were harvested from Europe PMC (`OPEN_ACCESS:y`, `PUB_YEAR:[2024 TO 2026]`, research articles only, excluding reviews, errata, retractions, and editorials) stratified evenly across 2024, 2025, and 2026, and downloaded in full-text JATS XML batches via NCBI PMC E-utilities (`efetch.fcgi?db=pmc`).

| Journal | 2024 | 2025 | 2026 | Total Audited | Verified Error Papers |
|---|---:|---:|---:|---:|---:|
| **PNAS** | 1,000 | 1,000 | 1,000 | 3,000 | 6 |
| **Science Advances** | 1,000 | 1,000 | 1,000 | 3,000 | 1 |
| **eLife** | 1,000 | 1,000 | 977 | 2,977 | 15 |
| **PLOS Biology** | 437 | 525 | 493 | 1,455 | 2 |
| **Cell** | 60 | 51 | 38 | 149 | 0 |
| **Total** | **3,497** | **3,576** | **3,508** | **10,581** | **24** |

## Top 5 Court-Verified Examples

All five examples below were selected by the Blind Arbiter from the primary JATS XML dossier. All five have **0 PubPeer comments** and **0 Crossref corrections/retractions**.

| Case | Journal (Year) | PMCID / DOI | Published Claim (Verbatim) | Exact Recalculated Math | Arbiter Classification |
|---|---|---|---|---|---|
| **S21** | *Science Advances* (2024) | `PMC11378912` / `10.1126/sciadv.adn6247` | `F(1,2) = 4.7, P < 0.05` (claimed significant spindle x stimulation interaction) | Exact `p = 0.1624` (even design-consistent `F(1,6) = 4.7` gives `p = 0.0733`) | `VERIFIED_IRRECONCILABLE_REVERSAL` |
| **S06** | *eLife* (2024) | `PMC11196106` / `10.7554/elife.94946` | `F(1,7) = 2.52, p = 0.015` (claimed significant main effect of group) | Exact `p = 0.1564` (even `F(1,14) = 2.52` gives `p = 0.1347`; minimum over any denominator `df` is `0.112`) | `VERIFIED_IRRECONCILABLE_REVERSAL` |
| **P03** | *eLife* (2025) | `PMC12061474` / `10.7554/elife.102749` | Table 1: `55/208 (26%)` & `153/208 (84%)`; `11/49 (22%)` & `38/49 (88%)`; `31/124 (25%)` & `93/124 (85%)`; `5/41 (21%)` & `36/41 (79%)` | Three rows sum to **110%** (`153/208 = 73.6%`, `38/49 = 77.6%`, `93/124 = 75.0%`); `5/41 = 12.2%`, `36/41 = 87.8%` | `VERIFIED_IMPOSSIBLE_PERCENTAGE` |
| **S19** | *PNAS* (2025) | `PMC12625994` / `10.1073/pnas.2509072122` | `F(8, 306) = 1.283, P = 0.0497` (claimed significant 21-trial vs 10-trial spike-count difference) | Exact `p = 0.2517` (requires `F >= 1.97` for `p = 0.0497`) | `VERIFIED_IRRECONCILABLE_REVERSAL` |
| **S12** | *eLife* (2026) | `PMC13075936` / `10.7554/elife.105951` | `F(14, 314) = 0.44, p = 0.002` (claimed significant 4-way interaction) | Exact `p = 0.9607` (Huynh-Feldt df rounding spans `0.956-0.966`) | `VERIFIED_IRRECONCILABLE_REVERSAL` |

![4-Panel Scientific Figure](figures/forensics_4panel_v1.png)

## Complete Table of All 24 Court-Verified Discrepancies

Full structured records including verbatim XML paragraphs, Blue Defense briefs, Red Re-Verifier recalculations, and Blind Arbiter rationales are stored in [`results/verified_discrepancies.json`](results/verified_discrepancies.json).

| Case | Journal (Year) | PMCID | Reported in XML | Exact Recalculated | Arbiter Verdict | PubPeer |
|---|---|---|---|---|---|---:|
| **S08** | *eLife* (2025) | `PMC12680374` | `F(2, 39) = 1.190, p < 0.05` | `p = 0.3150` | `VERIFIED_IRRECONCILABLE_REVERSAL` | 0 |
| **S06** | *eLife* (2024) | `PMC11196106` | `F(1, 7) = 2.52, p = 0.015` | `p = 0.1564` | `VERIFIED_IRRECONCILABLE_REVERSAL` | 0 |
| **S12** | *eLife* (2026) | `PMC13075936` | `F(14, 314) = 0.44, p = 0.002` | `p = 0.9607` | `VERIFIED_IRRECONCILABLE_REVERSAL` | 0 |
| **S19** | *PNAS* (2025) | `PMC12625994` | `F(8, 306) = 1.283, P = 0.0497` | `p = 0.2517` | `VERIFIED_IRRECONCILABLE_REVERSAL` | 0 |
| **S21** | *Science Advances* (2024) | `PMC11378912` | `F(1, 2) = 4.7, P < 0.05` | `p = 0.1624` | `VERIFIED_IRRECONCILABLE_REVERSAL` | 0 |
| **S01** | *PLOS Biology* (2025) | `PMC12349703` | `t = -1.756, df = 3, p = 0.033` | `p_2t = 0.1773` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S02** | *eLife* (2024) | `PMC11556788` | `t(2) = 0.582, p = 0.0366` | `p_2t = 0.6194` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S03** | *eLife* (2024) | `PMC11501206` | `t(23)=0.30, p=0.007` (+ 2 F-stats) | `p_2t = 0.7669` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S04** | *eLife* (2024) | `PMC11377036` | `Z = 1.54, P = 0.022` (swapped w/ Z=2.29) | `p_2t = 0.1236` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S05** | *eLife* (2024) | `PMC11483128` | `F(4, 47) = 0.6604, p < 0.0001` | `p = 0.6226` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S07** | *eLife* (2025) | `PMC12618005` | `F(1, 12) = 0.7584, p = 0.0175` | `p = 0.4009` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S09** | *eLife* (2025) | `PMC12563549` | `F(2, 71) = 2.9, p = 0.025` | `p = 0.0616` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S10** | *eLife* (2025) | `PMC12002797` | `chi2(2, N=25) = 2.46, p < 0.001` | `p = 0.2923` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S11** | *eLife* (2025) | `PMC11991700` | `X2(2) = 4.13, p < 0.05` | `p = 0.1268` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S13** | *eLife* (2026) | `PMC12991640` | `F(1, 79) = 2.43, p = 0.042` | `p = 0.1230` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S14** | *eLife* (2026) | `PMC12799211` | `F(1, 22) = 3.85, p < 0.01` | `p = 0.0625` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S15** | *PNAS* (2024) | `PMC11621741` | `F(2, 44) = 0.7464, P = 0.0107` (+ 6 more) | `p = 0.4800` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S16** | *PNAS* (2025) | `PMC12745809` | `t = 0.414, df = 6, P < 0.0001` (swapped) | `p_2t = 0.6933` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S17** | *PNAS* (2025) | `PMC12718335` | `F(1, 2) = 11.89, P < 0.0309` | `p = 0.0748` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S18** | *PNAS* (2025) | `PMC12704721` | `F(1, 3) = 9.6001, P = 0.0269` | `p = 0.0534` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **S20** | *PNAS* (2025) | `PMC12595489` | `F(1, 5) = 2.38, P = 0.048` (+ 3 more, wrong df) | `p = 0.1835` | `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 0 |
| **P01** | *PLOS Biology* (2026) | `PMC13773464` | `30/35 (80%)` | `85.71%` (`-5.7 pp`) | `VERIFIED_IMPOSSIBLE_PERCENTAGE` | 0 |
| **P02** | *eLife* (2024) | `PMC11658768` | `1194 of 2877 (51.6%)` | `41.50%` (`+10.1 pp`) | `VERIFIED_IMPOSSIBLE_PERCENTAGE` | 0 |
| **P03** | *eLife* (2025) | `PMC12061474` | 5 broken % cells (3 rows sum to 110%) | `73.6% / 77.6% / 75.0%` | `VERIFIED_IMPOSSIBLE_PERCENTAGE` | 0 |

## 3-Model Adversarial Court & Pre-Triage Exclusions

Why naive automated Statcheck is not enough: before convening the court, we explicitly excluded **6 syntax/notation non-reversals** (logged in `court/pretriage_exclusions.json`): `PMC12463330` (Friedman `df=2` written with sample size `(5)`), `PMC12204627` (`chi2(2, 488)` meaning `df=2, N=488`), `PMC11602188` (Pillai's Trace `0.155` printed beside `F(8, 162)`), `PMC11081634` (swapped `df1, df2` order), `PMC12916100` (explicitly declared one-tailed), and `PMC11621845` (subscript `(beta, SE)` rather than `(df1, df2)`).

All remaining 24 cases were independently audited by three models:
1. **Blue Defense (`Claude Opus`):** Aggressively defended every paper, successfully reconstructing exact underlying `df` and partial `eta^2` for `S20` (`PMC12595489`), swapped `t`-statistics for `S16` (`PMC12745809`), and decimal/digit slips for `S01, S02, S07, S09, S13, S18`.
2. **Red Traceable Re-Verifier (`GPT-6.3 Astra`):** Independently recomputed all 40 excerpts in `scipy.stats` against the local primary XML files, confirming `0` extraction or parser errors.
3. **Blind Arbiter (`Claude Sonnet`):** Adjudicated both briefs and issued **`VERDICT: ACCEPT`**, separating `5` irreconcilable reversals from `16` impossible statistical typos and `3` impossible percentage tables/sentences.

## Track B: PubPeer and Crossref Blind Spot

All 24 verified DOIs were queried against the official **PubPeer v3 API** (`https://pubpeer.com/v3/publications?devkey=PubMedChrome`) and the **Crossref Works API** (`updated-by` and `relation` fields filtered for retractions, corrections, errata, corrigenda, and expressions of concern) on December 28, 2026:
- **PubPeer comments:** `0 / 24` (`0.0%`)
- **Crossref corrections or retractions:** `0 / 24` (`0.0%`)
- **Age distribution of unreported errors:** `8` from 2024 (1-2 years post-publication), `12` from 2025 (~1 year post-publication), and `4` from 2026.

## Reproducibility

```bash
python3 scripts/01_harvest_metadata.py
python3 scripts/02_scan_forensics.py
python3 scripts/03_verify_and_pubpeer.py
python3 scripts/04_build_court_dossier.py
python3 scripts/05_compile_verified_json.py
python3 scripts/06_make_figures.py
```

## AI Disclosure & License

Automated harvesting, statistical recalculation, adversarial court verification (Claude Opus, GPT-6.3 Astra, Claude Sonnet), and figure generation were orchestrated with AI assistance under human supervision. All primary JATS XML excerpts and exact `scipy.stats` calculations are deterministically reproducible from public NCBI PMC, Europe PMC, PubPeer, and Crossref APIs. Released under **CC-BY-4.0**.
