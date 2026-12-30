# 2024-2026 Heart Disease & Stroke Publication Error Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25774036.svg)](https://doi.org/10.5281/zenodo.25774036)

**Deterministic JATS XML audit of 3,246 PMC Open Access cardiovascular and stroke papers (196,373 paragraphs and 9,520 tables), verified by two independent cross-lab blind referees (Claude Opus 5.6 and GPT-6.3 Astra).**

![2024-2026 Heart Disease and Stroke Publication Error Audit Scorecard](figures/cardio_stroke_audit_card_v1.png)

> **Scope note:** This audit measures objective, printed mathematical and statistical reporting contradictions in PMC Open Access JATS XML. Finding a reporting inconsistency does not by itself establish an error in the underlying statistical analysis, a change in clinical conclusions, or research misconduct.

## 1. Headline Findings

Across **3,246** full-text PMC Open Access heart disease and stroke articles published in 2024-2026 (1,171 clinical trials, 1,075 top-journal articles, and 1,000 broad original research articles), deterministic mathematical checks followed by strict artifact elimination and dual blind refereeing identified **19 papers (0.585%, Wilson 95% CI 0.375%-0.912%)** containing **20 unconditional numerical reporting contradictions**:

| Check Class | Denominator Tested | Raw Candidates (Papers) | Excluded / Conditional (Papers) | Verified Unconditional Errors (Papers) | Verified Instances | Prior-Art Status (Crossref / PubPeer) |
|---|---:|---:|---:|---:|---:|---|
| HR / OR / RR point outside own 95% CI (or inverted bounds) | 15,311 ratio-CI tuples | 17 (17) | 2 (2) | **15** | **15** | 0 retracted, 0 corrected, 0 PubPeer (15/15 OK) |
| Mutually exclusive baseline sex count / % impossibility | 630 baseline sex columns | 4 (4) | 1 (1) | **3** | **3** | 0 retracted, 0 corrected, 0 PubPeer (3/3 OK) |
| Exact `statcheck` test statistic vs p-value decision clash | 677 test-p tuples | 8 (2) | 2 (1) + 4 dupes | **1** | **2** | 0 retracted, 0 corrected, 0 PubPeer (1/1 OK) |
| GRIM integer clinical scale mean (`N <= 85`) | 127 integer-scale cells | 18 (8) | 18 (8)* | **0** | **0** | 2 papers (4 cells) retained in Sensitivity Appendix |
| **Total (Unconditional Headline)** | **3,246 papers** | **47 (31)** | **27 (12)** | **19 (0.585%)** | **20** | **0 retracted, 0 corrected, 0 PubPeer (19/19 OK)** |

*\*Strict artifact elimination and cross-lab refereeing excluded 6 GRIM papers (available-case missing data, imputation, dropouts, MMRM least-squares means, or prior correction) and moved 2 assumption-dependent GRIM papers (`PMC13810420`, `PMC13872423`) to the Sensitivity Appendix below. Including those 2 conditional GRIM papers gives a sensitivity bound of **21 / 3,246 papers (0.647%, Wilson 95% CI 0.424%-0.987%)**.*

### Corpus Year Distribution Disclosure

Europe PMC cursor pagination returns newest-indexed articles first. Accordingly, the 3,246-article corpus is weighted toward 2026: **2,751 articles from 2026 (84.8%)**, **468 from 2025 (14.4%)**, and **27 from 2024 (0.8%)**. Prevalence rates describe this indexed open-access sample rather than a uniform three-year census.

### Error Mechanism Breakdown (19 Unconditional Papers)

Following cross-lab referee guidance, mathematical contradictions are separated from probable mechanism and clinical impact:

- **Wrong value printed in ratio/CI (3 papers):** `PMC12138801` (*JAMA Cardiology*), `PMC13477359` (*Journal of the American Heart Association*), `PMC13679212` (*BMC Cardiovascular Disorders*).
- **Probable digit or decimal-placement slip in ratio/CI (7 papers):** `PMC11631320`, `PMC13070555`, `PMC13195502` (*ESC Heart Failure*), `PMC13576611` (*J Cardiovasc Electrophysiol*), `PMC13390230` (*BMC Cardiovasc Disord*), `PMC12313486` (*Front Endocrinol*), `PMC13621940` (*Int J Gen Med*).
- **Missing decimal point in ratio/CI (5 papers):** `PMC12170341` (*Nature Cardiovascular Research*), `PMC11474723` (*Open Heart*), `PMC12398432` (*Eur J Clin Pharmacol*), `PMC13343796` (*BMC Cardiovasc Disord*), `PMC13912109` (*Front Cardiovasc Med*).
- **Baseline table sex count or percentage error (3 papers):** `PMC13099228` (*European Heart Journal*), `PMC13013570` (*Scientific Reports*), `PMC13495618` (*NeuroImage: Clinical*).
- **Printed Z-statistic incompatible with printed p-value (1 paper, 2 instances):** `PMC13120919` (*Frontiers in Cardiovascular Medicine*).

---

## 2. Top 3 Flagship Uncorrected Examples

1. ***JAMA Cardiology* (2025) - DAPA-HF Randomized Clinical Trial Substudy** (`PMC12138801`, DOI `10.1001/jamacardio.2025.1592`)
   - **Location:** Table 2 (*Risk of Outcomes According to Baseline VCAM-1 Levels*), All-cause death, Tertile 3 (`>= 1126.4 ng/mL`).
   - **Exact printed value:** `Adjusted HR 1.42 (95% CI 1.06-1.37), P = .02`.
   - **Recomputation:** Point estimate `1.42` lies strictly above its own upper 95% confidence limit (`1.37`). Under a log-symmetric Wald interval, `U* = 1.42^2 / 1.06 = 1.902` (implied `P = 0.019`, matching printed `.02`). The printed `1.37` matches the upper bound of the adjacent Tertile 2 row directly above (`1.01, 0.75-1.37`), consistent with a copy slip. Statistical significance is unaffected. Uncorrected on Crossref; 0 PubPeer comments.

2. ***Journal of the American Heart Association* (2026) - Complete Revascularization in Acute MI** (`PMC13477359`, DOI `10.1161/jaha.125.042507`)
   - **Location:** Table 3 (*Clinical Outcomes According to Complete Revascularization, Stratified by High Bleeding Risk*), Myocardial infarction (MI), PSM-adjusted HR.
   - **Exact printed value:** `0.53 (0.66-1.36), P = 0.768`.
   - **Recomputation:** Point estimate `0.53` lies strictly below its own lower 95% confidence limit (`0.66`). The log-scale geometric center of the interval is `sqrt(0.66 * 1.36) = 0.947` (implied `P = 0.770`, matching printed `0.768`). Reading `0.53` at face value suggests a 47% reduction in myocardial infarction when the matched analysis was null. Uncorrected on Crossref; 0 PubPeer comments.

3. ***European Heart Journal* (2026) - ARISTOTLE Anticoagulation Cohort (N = 18,201)** (`PMC13099228`, DOI `10.1093/eurheartj/ehaf347`)
   - **Location:** Table 2 (*Baseline characteristics of the fibrin clot lysis substudy*), Main study cohort (`N = 18,201`), Sex rows.
   - **Exact printed value:** `Male: 11 785 (64.7%)` and `Female: 6416 (32.3%)`.
   - **Recomputation:** `11,785 + 6,416 = 18,201` exactly (zero missing observations). Therefore `6,416 / 18,201 = 35.251%` (rounds to `35.3%`), not `32.3%`. The printed percentages sum to `97.0%`, off by 3.0 percentage points. Uncorrected on Crossref; 0 PubPeer comments.

---

## 3. Complete Verified Inventory (19 Unconditional Papers, 20 Instances)

Every printed string below was independently verified verbatim against the local compressed PMC JATS XML by both Claude Opus 5.6 and GPT-6.3 Astra.

| # | PMCID | DOI | Journal (Year) | Category | Printed Value & Location | Recomputed Check | Impact |
|---|---|---|---|---|---|---|---|
| 1 | PMC12138801 | `10.1001/jamacardio.2025.1592` | JAMA Cardiology (2025) | CI wrong value | Table 2 All-cause death T3: `1.42 (1.06-1.37)` | `1.42 > 1.37`; implied upper `1.902` (`P=0.019`) | Moderate |
| 2 | PMC13477359 | `10.1161/jaha.125.042507` | J Am Heart Assoc (2026) | CI wrong value | Table 3 HBR MI PSM-adj: `0.53 (0.66-1.36)` | `0.53 < 0.66`; CI center `0.947` (`P=0.770`) | Moderate-High |
| 3 | PMC13679212 | `10.1186/s12872-026-06142-8` | BMC Cardiovasc Disord (2026) | CI wrong value | Abstract: `AOR = 1.292, 95% CI: 0.616-0.993` | `1.292 > 0.993`; Table 2 prints `1.061-1.573` | Moderate-High |
| 4 | PMC13576611 | `10.1111/jce.70430` | J Cardiovasc Electrophysiol (2026) | CI digit/decimal slip | Results: `OR 0.665, 95% CI: 0.026-0.163` | Raw counts 5/189 vs 97/329 give exact `OR 0.0650` | Moderate |
| 5 | PMC11631320 | `10.1002/ehf2.14956` | ESC Heart Failure (2024) | CI digit/decimal slip | Results: `HR: 2.40, 95% CI: 2.78-55.44` | `2.40 < 2.78`; CI center `12.41` (`P=0.0010`) | Moderate |
| 6 | PMC13195502 | `10.1093/eschf/xvag123` | ESC Heart Failure (2026) | CI digit/decimal slip | Table 3 BMI: `2.01 (1.00-1.03)` | `2.01 > 1.03`; CI center `1.015` | Moderate |
| 7 | PMC13390230 | `10.1186/s12872-026-05671-6` | BMC Cardiovasc Disord (2026) | CI digit/decimal slip | Table 1 Age >=52y: `1.928 (1.051 to 1.603)` | `1.928 > 1.603`; CI center `1.298` (`P=0.0154`) | Low-Typo |
| 8 | PMC13621940 | `10.2147/ijgm.s637306` | Int J Gen Med (2026) | CI digit/decimal slip | Table 3 Gender: `1.480 (1.66-2.055)` | `1.480 < 1.66`; implied lower `1.066` (`P=0.0192`) | Low-Typo |
| 9 | PMC12313486 | `10.3389/fendo.2025.1579836` | Front Endocrinol (2025) | CI digit/decimal slip | Results: `HR = 0.23, 95% CI: 0.26-0.33` | `0.23 < 0.26`; implied lower `0.160` | Low-Typo |
| 10 | PMC13070555 | `10.1093/eschf/xvag066` | ESC Heart Failure (2026) | CI digit/decimal slip | Results: `HR = 1.13, 95%CI: 1.05-0.122` | Inverted bounds (`1.05 > 0.122`); implied upper `1.22` | Low-Typo |
| 11 | PMC12170341 | `10.1038/s44161-025-00657-7` | Nature Cardiovasc Res (2025) | CI missing decimal | Results: `RR = 079, 95% CI = 0.63 to 0.98` | Missing decimal (`0.79`); rate ratio `8.9/11.3 = 0.788` | Low-Typo |
| 12 | PMC11474723 | `10.1136/openhrt-2024-002975` | Open Heart (2024) | CI missing decimal | Discussion: `HR 1.68, 95% CI 159 to 1.78` | Missing decimal; Results print `1.59 to 1.78` | Low-Typo |
| 13 | PMC12398432 | `10.1007/s00228-025-03878-8` | Eur J Clin Pharmacol (2025) | CI missing decimal | Abstract: `OR 0.62 (95% CI: 043-0.90)` | Missing decimal; Results print `0.43-0.90` | Low-Typo |
| 14 | PMC13343796 | `10.1186/s12872-026-06220-x` | BMC Cardiovasc Disord (2026) | CI missing decimal | Results: `OR 1.63, 95% CI 1194-2.217` | Missing decimal; Table 4 prints `1.194-2.217` | Low-Typo |
| 15 | PMC13912109 | `10.3389/fcvm.2026.2011430` | Front Cardiovasc Med (2026) | CI missing decimal | Table 5: `0737 (0.116-4.681)` | Missing decimal (`0.737`); adjacent P also `0746` | Low-Typo |
| 16 | PMC13099228 | `10.1093/eurheartj/ehaf347` | European Heart Journal (2026) | Table % misprint | Table 2 N=18,201: Female `6416 (32.3%)` | `6,416 / 18,201 = 35.25%` (`35.3%`); counts sum to N | Low-Typo |
| 17 | PMC13013570 | `10.1038/s41598-026-40600-9` | Scientific Reports (2026) | Table N mismatch | Table 1 AHF `n=185`: `136 (73.1%) + 50 (26.9%)` | `136 + 50 = 186 > 185`; NAHF `n=116` sums to `115` | Low-Moderate |
| 18 | PMC13495618 | `10.1016/j.nicl.2026.104048` | NeuroImage: Clinical (2026) | Table % misprint | Table 1 Sham `n=12`: Female `5(31.8%)` | `5 / 12 = 41.67%` (`41.7%`); counts sum to 12 | Low-Typo |
| 19 | PMC13120919 | `10.3389/fcvm.2026.1648797` | Front Cardiovasc Med (2026) | Z/P incompatibility | Abstract/Results/Table 4: DeLong `Z = 0.235, P < 0.0001` & `Z = 0.4930, P < 0.0001` (2 instances) | Two-tailed `p = 0.814` & `0.622` (one-tailed `0.407` & `0.311`); AUC CIs suggest printed `Z` is likely misreported/mislabeled rather than null effect | Moderate |

---

## 4. Sensitivity Appendix & Excluded Artifacts

To prevent false positives, **10 candidate papers** were excluded and **2 assumption-dependent GRIM papers** were separated from the unconditional headline count:

### Conditional GRIM Sensitivity Papers (2 papers, 4 instances)
- **`PMC13810420`** (`10.3389/fneur.2026.1953733`, *Frontiers in Neurology* 2026): Table 1 reports `n = 22` per arm with MMSE `26.79 +/- 2.57` and `25.62 +/- 4.02` (both GRIM-impossible at `n = 22`, though unreported missingness at `n = 19` and `n = 21` is mathematically feasible). Both blind referees additionally verified a separate Table 1 inconsistency: three printed "t" statistics (`0.914`, `1.057`, `0.878`) match `F(1,42)` p-values (`0.345`, `0.310`, `0.354`) rather than two-sample t-tests, and baseline ARAT median `3.00` falls outside its printed IQR `(4.14, 14.22)`.
- **`PMC13872423`** (`10.2147/rmhp.s668033`, *Risk Management and Healthcare Policy* 2026): Table 1 MACCE group (`n = 51`, stated complete-case, no imputation) reports `CHA2DS2-VASc 4.26 +/- 1.55` (`217/51 = 4.2549`) and `HAS-BLED 2.68 +/- 0.97` (`137/51 = 2.6863`). Separated because double-rounding (`4.2549 -> 4.255 -> 4.26`) or truncation (`2.6863 -> 2.68`) could account for single-unit last-digit differences.

### Excluded Artifacts (10 papers, 19 occurrences)
- **Already corrected on Crossref (3 papers):** `PMC13253424` (`10.3389/fmed.2026.1902914`, also 2 PubPeer comments), `PMC13154384` (`10.3389/fcvm.2026.1874587`), `PMC12716772` (`10.1371/journal.pone.0342078`).
- **External study citations (2 papers):** `PMC12573834` (Discussion quote), `PMC13852640` (review quoting Walkey et al. 2016; caught by both referees).
- **GRIM inapplicable / missing-data / imputation (5 papers):** `PMC12246069` (available-case missing data disclosed in Methods; caught by both referees), `PMC12575409` (MMRM least-squares mean +/- SE), `PMC12882343` (mean imputation in Methods), `PMC13776530` (79/87 completers vs `n = 29` header), `PMC12918696` (discontinuations plausible `n = 29`).

---

## 5. Methods & Reproducibility

1. **Corpus Discovery & Download (`scripts/fetch_corpus.py`):** Queried Europe PMC REST API (`OPEN_ACCESS:Y`, `HAS_FT:Y`, `PUB_YEAR:[2024 TO 2026]`, excluding reviews, preprints, errata, retractions, letters, and editorials) across three strata (`clinical_trials`, `top_journals`, `broad_original`) targeting `cardiovascular`, `heart failure`, `myocardial infarction`, `hypertension`, `atrial fibrillation`, `stroke`, and `statin`. Full JATS XMLs (`N = 3,246` with `<body>`) were batch-fetched via NCBI E-utilities `efetch` (`timeout=30`).
2. **Deterministic JATS Scanner (`scripts/audit_jats.py`):** Stripped `<xref>` citation/footnote nodes before text extraction; ran exact rounding-interval + one-tailed-safe `statcheck`, comma-safe ratio-CI containment checks, rowspan-safe baseline sex table checks (excluding weighted surveys and subgroup outcome tables), and integer-scale GRIM checks.
3. **Prior-Art Verification (`scripts/prior_art_check.py`):** Queried Crossref REST API and PubPeer v3 batch API (`devkey=PubMedChrome`, positive-control verified on `10.1038/nature04533` returning `total_comments = 30`, `31/31` HTTP 200 on all audit DOIs, `timeout=30`).
4. **Cross-Lab Blind Refereeing:** Independent adversarial reviews by **Claude Opus 5.6** (`results/referee_opus56.md`) and **GPT-6.3 Astra** (`results/referee_gpt63astra.md`) directly inspected the raw compressed JATS XMLs, independently recomputed every statistic, caught the PubPeer HTTP 422 bug (subsequently fixed and re-verified 31/31 HTTP 200), caught two false positives (`PMC12246069`, `PMC13852640`), and unanimously confirmed all **19 unconditional papers (20 instances)**.

## 6. AI Disclosure

Corpus discovery, JATS XML parsing, statistical recomputation, figure rendering, and independent blind refereeing were executed with AI assistance (Gemini, Claude Opus 5.6, and GPT-6.3 Astra) under human-specified deterministic verification rules. All quantitative claims are reproducible from the bundled Python scripts and JSON receipts.
