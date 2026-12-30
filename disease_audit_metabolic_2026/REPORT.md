# 2024-2026 Diabetes, Obesity & GLP-1 Publication Error Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25773922.svg)](https://doi.org/10.5281/zenodo.25773922)

**Deterministic JATS XML statistical and arithmetic integrity audit of 3,463 Open Access clinical trials, meta-analyses, and reviews in diabetes, obesity, and GLP-1 receptor agonists (semaglutide, tirzepatide, Ozempic, Wegovy, Mounjaro).**

## Executive Summary

- **Corpus scanned:** **3,463** full-text PMC Open Access JATS XML articles published in 2024-2026 (2,000 GLP-1 / semaglutide / tirzepatide articles + 1,463 additional type 2 diabetes and obesity randomized/clinical trials; 0 XML parse errors).
- **Unanimously verified errors:** **21** mathematically impossible published statistical or arithmetic errors across **20 unique DOIs** (**16 primary** study/meta-analysis results and **5 secondary** errors printed in reviews, including 1 verbatim cross-journal propagation from a 2024 tirzepatide meta-analysis into a 2025 *Obesity Reviews* article).
- **Zero false positives:** Every candidate passed deterministic Python verification, raw JATS XML context inspection, Crossref & PubPeer checks, and **two independent blind cross-lab adversarial referees** (`claude-opus-5-6` and `gpt-6.3-astra`). All 7 borderline or potentially explainable Round-1/Round-2 candidates (1 Bayesian MCMC posterior mean, 1 reversed-only CI, 1 duplicate detection, 3 GRIM means under potential imputation/missingness, and 1 degrees-of-freedom misprint) were **removed** before finalizing the 21 unanimous findings (`21/21 ACCEPT` by both referees).
- **Correction & PubPeer status:** **0 of 20** DOIs are retracted, **0 of 20** have a correction addressing the statistical error (two papers carry unrelated errata for author affiliation or a figure axis), and **0 of 20** are flagged on PubPeer.

![2024-2026 Diabetes, Obesity & GLP-1 Publication Error Audit Summary Card](figures/metabolic_audit_2026_card_v2.png)

## Summary by Error Category

| Check Category | Primary Errors | Secondary (Review) Errors | Total Verified |
|---|---:|---:|---:|
| Impossible 95% Confidence Interval (point estimate outside own CI / inverted CI excluding estimate) | 13 | 5 | **18** |
| Gross `statcheck` F-test vs. p-value Decision Inconsistency (`alpha = 0.05`) | 2 | 0 | **2** |
| Table Sample-Size / Sum Impossibility (Men + Women > column header N) | 1 | 0 | **1** |
| Strict GRIM Impossible Means (integer scales) | 0 | 0 | **0** *(3 raw flags dropped after blind review)* |
| **Total (20 unique DOIs)** | **16** | **5** | **21** |

> **Note on independence & attribution:** Two errors (`E03` and `E04`) occur in the same tirzepatide meta-analysis (`PMC11576767`) and likely stem from a single confidence-interval swap between nausea and adverse-event discontinuation; `E21` (`PMC12531717`, *Obesity Reviews*) copies `E04` verbatim. Confirming a published reporting inconsistency does not establish which underlying number is correct or imply misconduct.

## Top Concrete Examples

1. **Tirzepatide Side-Effect Error Propagated Across Journals (`E03`, `E04` -> `E21`):**
   - In *International Journal of Clinical Pharmacy* (2024, 22 citations, `10.1007/s11096-024-01779-x`, `PMC11576767`), a tirzepatide meta-analysis prints **nausea OR = 4.26 (95% CI 2.60 to 3.81)** in its Abstract, Results, and Table 3 (`4.26` strictly above upper bound `3.81`), and **adverse-event discontinuation OR = 3.27 (95% CI 3.40 to 5.33)** (`3.27` strictly below lower bound `3.40`). The geometric midpoint `sqrt(3.40 * 5.33) = 4.26` matches the nausea OR, indicating a swapped CI.
   - A year later, *Obesity Reviews* (2025, 10 citations, `10.1111/obr.13961`, `PMC12531717`) cited the 2024 paper and **repeated the impossible `OR 3.27 (95% CI: 3.40-5.33)` verbatim** without catching that `3.27 < 3.40`.

2. **Semaglutide 2.4 mg Trial & Tirzepatide / Foot-Ulcer Impossibilities (`E12`, `E02`, `E01`):**
   - **Semaglutide 2.4 mg (*Diabetes, Obesity and Metabolism*, 2025, `10.1111/dom.16253`, `PMC11964988`):** Prose reports `OR 4.6; 95% CI 1.6, 3.6; p = 0.0054` (`4.6` strictly above `3.6`). Raw counts (`30/158` vs `4/83`) give `OR = 4.63 [1.57, 13.64]`, matching Table 2 and proving a dropped leading digit (`13.6` printed as `3.6`).
   - **Tirzepatide (*Diabetologia*, 2025, 26 citations, `10.1007/s00125-025-06466-8`, `PMC12361273`):** Table 3 prints `MAP (mmHg) OR = 0.969 (0.989, 1.000)`. From the paper's own regression coefficients (`beta = -0.031, SE = 0.016`), `exp(beta +/- 1.96 * SE) = [0.940, 1.000]`, proving the printed lower bound `0.989` is mathematically incompatible with `0.969`.
   - **Diabetic Foot Ulcers (*Diabetes and Vascular Disease Research*, 2025, 28 citations, `10.1177/14791641251322909`, `PMC11907515`):** Table 2 prints wound-healing complications `RR = 0.728 (1.422, 1.717)`. The 5-year incidence ratio (`0.65 / 0.89 = 0.730`) corroborates `RR = 0.728` (a 27% lower risk), whereas its entire printed 95% CI `[1.422, 1.717]` points in the opposite direction (42% to 72% higher risk).

3. **8-for-8 Reciprocal Swap of All Column Sample Sizes Between Table 1 & Table 2 (`E14`):**
   - In *Diabetes, Obesity and Metabolism* (2026, `10.1111/dom.70181`, `PMC12673463`, iGlarLixi vs. IDegAsp trial), Table 1 header Q1 iGlarLixi states `n = 44`, yet its own sex counts are **Male 29 (60.4%) + Female 19 (39.6%) = 48 (100%)**. Recomputing denominators across all 8 columns of Table 1 (`48, 49, 45, 51, 49, 48, 48, 48`) and Table 2 (`44, 52, 49, 48, 52, 45, 45, 51`) shows that the entire row of column sample sizes was reciprocally swapped between Table 1 and Table 2.

## Complete Table of 21 Unanimously Verified Findings

| ID | Attr | Check | PMCID | DOI | Year | Journal | Cites | Printed Error & Recomputed Verification |
|---|---|---|---|---|---:|---|---:|---|
| E01 | PRIMARY | Impossible CI | PMC11907515 | `10.1177/14791641251322909` | 2025 | Diab Vasc Dis Res | 28 | Table 2: Wound healing `RR 0.728 (1.422, 1.717)`. Incidence ratio `0.65/0.89 = 0.730` supports `0.728`, contradicting CI entirely > 1.0 (inverted CI `[0.582, 0.703]` also excludes `0.728`). |
| E02 | PRIMARY | Impossible CI | PMC12361273 | `10.1007/s00125-025-06466-8` | 2025 | Diabetologia | 26 | Table 3 (tirzepatide study): `MAP OR 0.969 (0.989, 1.000)`. `beta=-0.031, SE=0.016` gives `[0.940, 1.000]`, incompatible with `0.989`. |
| E03 | PRIMARY | Impossible CI | PMC11576767 | `10.1007/s11096-024-01779-x` | 2024 | Int J Clin Pharm | 22 | Abstract, Results & Table 3 (tirzepatide): nausea `OR 4.26 (95% CI 2.60 to 3.81)`; `4.26 > 3.81` (linked with E04). |
| E04 | PRIMARY | Impossible CI | PMC11576767 | `10.1007/s11096-024-01779-x` | 2024 | Int J Clin Pharm | 22 | Results (tirzepatide): AE discontinuation `OR 3.27 (95% CI 3.40 to 5.33)`; `3.27 < 3.40` (`sqrt(3.40*5.33)=4.26`, swapped with E03). |
| E05 | PRIMARY | Impossible CI | PMC11420520 | `10.3389/fphar.2024.1457363` | 2024 | Front Pharmacol | 21 | Prose: radiation `OR 2.01 (95% CI 0.97-1.78, p<0.0001)`; `2.01 > 1.78`. Table 3 gives `[1.69, 2.39]` for radiation and `[0.97, 1.78]` for diabetes. |
| E06 | PRIMARY | Impossible CI | PMC11668108 | `10.1186/s13195-024-01645-y` | 2024 | Alzheimers Res Ther | 21 | Results: SGLT-2i dementia `RR 0.45 (95% CI 0.67 to 3.12)`; `0.45 < 0.67` (geometric midpoint `1.45`). |
| E07 | PRIMARY | Impossible CI | PMC11344929 | `10.1186/s12933-024-02393-x` | 2024 | Cardiovasc Diabetol | 16 | Table 5: `OR 0.222 (0.75 to 0.659)`; inverted AND `0.222` outside `[0.659, 0.750]` (`0.222^2/0.659 = 0.0748`, missing zero). |
| E08 | PRIMARY | Impossible CI | PMC11642503 | `10.4103/ijem.ijem_45_24` | 2024 | Indian J Endocrinol Metab | 16 | Safety (cagrilintide 2.4 mg): injection-site reactions `OR 28.04 (95% CI 1.64, 1.75; P=0.92)`; `28.04 > 1.75` and `P=0.92` contradicts CI > 1. |
| E09 | PRIMARY | `statcheck` F/p | PMC11478413 | `10.3390/nu16193309` | 2024 | Nutrients | 14 | Results: `F(7, 214) = 0.3678, p = 0.0489`. Exact recomputed upper-tail `p = 0.9202` (gross decision mismatch at `alpha=0.05`). |
| E10 | PRIMARY | Impossible CI | PMC12310450 | `10.3389/fendo.2025.1593134` | 2025 | Front Endocrinol | 13 | Results (tirzepatide nausea): `OR 3.08 (95% CI 3.74 to 3.46, p<0.0001)`; inverted AND `3.08` below `[3.46, 3.74]`. *(Unrelated affiliation erratum only.)* |
| E11 | PRIMARY | Impossible CI | PMC12502889 | `10.5694/mja2.70026` | 2025 | Med J Aust | 11 | Box 2: concession card holder `RR 2.20 (95% CI 1.94-2.16)`; `2.20 > 2.16`. Underlying counts give `2.05 [1.94, 2.16]`. *(Unrelated figure-axis erratum only.)* |
| E12 | PRIMARY | Impossible CI | PMC11964988 | `10.1111/dom.16253` | 2025 | Diabetes Obes Metab | 8 | Prose (semaglutide 2.4 mg): `OR 4.6 (95% CI 1.6, 3.6; p=0.0054)`; `4.6 > 3.6`. Table 2 & raw counts give `4.63 [1.57, 13.64]` (dropped `1`). |
| E13 | PRIMARY | Impossible CI | PMC12306345 | `10.1136/bmjdrc-2025-004902` | 2025 | BMJ Open Diabetes Res Care | 8 | Table 1 (GLP-1RA dementia): `AHR 0.90 (0.95 to 1.00)`; `0.90 < 0.95`. Abstract & Results consistently print `0.90 (0.85 to 0.95)`. |
| E14 | PRIMARY | Table Sum | PMC12673463 | `10.1111/dom.70181` | 2026 | Diabetes Obes Metab | 2 | Tables 1 & 2 (iGlarLixi vs IDegAsp): Male `29 (60.4%)` + Female `19 (39.6%)` = `48` under header `n = 44`; all 8 column `n` headers reciprocally swapped between Tables 1 and 2. |
| E15 | PRIMARY | `statcheck` F/p | PMC11344960 | `10.1177/26350106241262720` | 2024 | Sci Diabetes Self Manag Care | 2 | Results: `R^2 = 0.27, F(1, 88) = 2.42, P < 0.01`. Exact `p` for `F(1,88)=2.42` is `0.1234` (`R^2=0.27` implies `F~32.5`, so `F` may be misprinted). |
| E16 | PRIMARY | Impossible CI | PMC11658951 | `10.1017/jns.2024.68` | 2024 | J Nutr Sci | 2 | Abstract, Results & Table 5: `AOR 0.56 (95% CI 0.02, 0.38)`; `0.56 > 0.38` (geometric midpoint `0.09`). |
| E17 | SECONDARY | Impossible CI | PMC11611961 | `10.1007/s11892-024-01556-0` | 2024 | Curr Diab Rep | 30 | Review prose: obesity DFS `RR 1.07 (95% CI 1.13-1.43)`; `1.07 < 1.13` (substituted underweight CI for `[1.01, 1.13]`). |
| E18 | SECONDARY | Impossible CI | PMC11815600 | `10.1111/liv.16106` | 2025 | Liver Int | 22 | Review prose: UK Biobank cirrhosis `HR 7.52 (95% CI 12.84-23.90)`; `7.52 < 12.84` (`sqrt(12.84*23.90)=17.52`, dropped leading `1`). |
| E19 | SECONDARY | Impossible CI | PMC11270814 | `10.1186/s13098-024-01412-x` | 2024 | Diabetol Metab Syndr | 22 | Review table/prose: SAVOR-TIMI 53 saxagliptin fracture `HR 1.00 (95% CI 0.83-0.19)`; inverted AND excludes `1.00` (original `[0.83, 1.19]`). |
| E20 | SECONDARY | Impossible CI | PMC10880452 | `10.3389/fphar.2024.1349069` | 2024 | Front Pharmacol | 16 | Review prose: SGLT2i subdistribution `HR 0.98 (95% CI 0.74 to 0.73)`; inverted AND excludes `0.98` (propagated from cited source). |
| E21 | SECONDARY | Impossible CI | PMC12531717 | `10.1111/obr.13961` | 2025 | Obes Rev | 10 | Review prose: tirzepatide discontinuation `OR 3.27 (95% CI 3.40-5.33)`; verbatim propagation of E04 (`PMC11576767`). |

## Methodology & Reproducibility

1. **Corpus acquisition (`scripts/fetch_corpus.py`):** Queried EuropePMC (`OPEN_ACCESS:y`, `PUB_YEAR:[2024 TO 2026]`, `HAS_DOI:y`, sorted by citations descending, excluding errata/corrigenda/editorials/protocols) across two stratified queries (`glp1_2024_2026` and `t2d_obesity_rct_2024_2026`), deduplicated to 3,464 unique articles, and downloaded 3,463 full-text JATS XML files via NCBI E-utilities `efetch` (`timeout=30`).
2. **Deterministic scanning (`scripts/scan_audit.py` + `scripts/scan_expanded_ci.py`):** Parsed all 3,463 JATS XMLs with Python `xml.etree.ElementTree` (stripping citation/footnote `<xref>` superscripts) and ran four deterministic checks: `statcheck` gross decision errors (`scipy.stats`, rounding-aware), impossible ratio confidence intervals (prose + tables), table count/sample-size impossibilities, and strict GRIM on integer scales.
3. **External verification (`scripts/verify_external.py`):** Queried Crossref (`/works/{doi}`) and PubPeer (`timeout=30`) for every shortlisted DOI.
4. **Cross-lab blind refereeing:** Submitted the artifact-filtered verification packet independently to `claude-opus-5-6` (`results/referee_claude_opus56_v2.md`) and `gpt-6.3-astra` (`results/referee_codex_gpt63.md` & `results/referee_codex_gpt63_v2.md`). Every candidate flagged as ambiguous, explainable by imputation/missingness, Bayesian skewness, or degrees-of-freedom misprint was dropped.

## AI Assistance Disclosure

Automated JATS XML parsing, statistical recomputation, and independent cross-lab blind refereeing (`claude-opus-5-6` and `gpt-6.3-astra`) were orchestrated by Ricardo Pinho. All code, raw scan outputs, verification scripts, and full referee transcripts are archived in this repository and on Zenodo for complete independent reproducibility.
