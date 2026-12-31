# Statistical & Reporting Audit of Brain, Neurology, Psychiatry & Sleep Clinical Articles (2015-2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25775524.svg)](https://doi.org/10.5281/zenodo.25775524) [![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

## Executive Summary

We conducted an automated primary-source statistical and table-reporting audit of **4,250 open-access journal articles** indexed as clinical trials or meta-analyses in PubMed Central (2,370 randomized trials; 1,757 meta-analyses; journal indexing used as a peer-review proxy; 12,775 XML `<table-wrap>` blocks; 12,884 parsed tables; 0 parse errors) across five neurology, psychiatry, and sleep domains (Alzheimer's/cognition: 941; sleep/insomnia: 910; anxiety/PTSD/OCD: 879; depression/MDD: 861; ADHD: 659), paired with **3,792 completed randomized ClinicalTrials.gov v2 studies with posted results** (1,652 with posted primary p-values; 784 linked to open-access publications; 11 registry-flagged papers across 10 trials, of which 5 fall outside the 4,250-article PMC corpus).

All six verified findings below had their core table inputs extracted and recomputed directly from primary PMC full-text XML tables via `code/verify_level3_findings.py` (with contextual secondary checks documented in the prose). Crossref REST API metadata checks for retractions and publisher updates are archived in `results/crossref_update_audit.json` (zero retractions or publisher updates recorded at audit time; separate manual web searches found no PubPeer entries for the six DOIs, though PubPeer is not queried programmatically by the script).

### 3-Level Audit Classification (Mutually Exclusive Within the 4,250-Article PMC Corpus)

| Severity Level | Corpus Count | Definition |
| :--- | ---: | :--- |
| **Level-3 (Verified Table & Statistical Reporting Errors)** | **6** | Manually and programmatically verified from primary PMC XML: threshold-crossing arithmetic/p-value discrepancies across p = 0.05 or verbatim duplicated outcome blocks contradicting prose/effect sizes. None is claimed to establish misconduct or overturn a trial's primary conclusion on its own. |
| **Level-2 (Unreviewed Automated Screening Hits)** | **481** | Remaining PMC corpus articles flagged by automated table/registry detectors (487 total PMC-flagged minus 6 verified Level-3; plus 5 external ClinicalTrials.gov-linked articles outside the 4,250 corpus). Includes unreviewed modeling differences, acknowledged attrition, and XML layout artifacts. |
| **Level-1 (Unflagged Corpus Articles)** | **3,763** | Remaining scanned open-access corpus articles with no threshold-crossing table or registry flags triggered by automated screening. |

---

## Verified Level-3 Findings (Primary-Source XML Recomputations)

All six findings below are reproduced directly from `raw_sources/pmc_xml/` by `code/verify_level3_findings.py` (`results/verified_level3_findings.json`). We report verifiable arithmetic and table-transcription discrepancies strictly without inferring intent or misconduct.

### 1. Infant Sleep Randomized Controlled Trial: Unadjusted 2x2 Table Threshold Discrepancy
- **Paper:** Sinthong et al., *BMC Pediatrics* (2024), [DOI: 10.1186/s12887-024-04771-6](https://doi.org/10.1186/s12887-024-04771-6) (`PMC11069131`, PMID `38704536`)
- **Corresponding Author:** Dussadee Ngernlangtawee (`[redacted - see original publication]`, from PMC XML)
- **Primary Source Location:** Table 3 (`Outcomes of infant nighttime sleep quality assessed at 6-month age`, Early Sleep Intervention N = 148 vs Usual Care N = 158; Methods list chi-square, independent t-test, and Mann-Whitney U tests among group comparisons).
- **Reported:** `Night awakening <= 2 times`: 120/148 (81.1%) vs 114/158 (72.2%), **`P = 0.006`**.
- **Recomputed from exact 2x2 counts (`[[120, 28], [114, 44]]`):**
  - Pearson chi-square: $\chi^2 = 3.3862$, **`p = 0.0657`**
  - Yates continuity-corrected chi-square: $\chi^2 = 2.9081$, **`p = 0.0881`**
  - Two-sided Fisher's exact test: **`p = 0.0795`** (OR = 1.6541)
- **Context & Scope:** Recomputing this individual unadjusted comparison crosses p = 0.05 from 0.006 to 0.0657-0.0881, aligning with Table 4's adjusted logistic regression (`AOR = 1.62, 95% CI 0.92-2.84, P = 0.095`). Printed `0.006` is plausibly a dropped-digit typo for `0.066`. The paper does not designate this dichotomous row as its primary outcome, does not highlight it as significant in the abstract/text, and other reported sleep outcomes (such as sleep duration >= 4 h/time, recomputed Pearson p = 0.0019 vs printed 0.002) remain significant.

### 2. Double-Blind Esketamine RCT: Secondary Adverse-Reaction Table Discrepancy Conflicting with Abstract
- **Paper:** Zhou et al., *BMC Anesthesiology* (2025), [DOI: 10.1186/s12871-025-03173-0](https://doi.org/10.1186/s12871-025-03173-0) (`PMC12255002`, PMID `40652217`)
- **Corresponding Authors:** Guangfen Zhang (`[redacted - see original publication]`); Yue Tian (`[redacted - see original publication]`, from PMC XML)
- **Primary Source Location:** Table 2 (`Incidence of carboprost-related adverse reactions`, Control Group C n = 41 vs Esketamine Group E n = 40; Methods specify two-sided Pearson chi-square or Fisher's exact test at alpha = 0.05, with no multiplicity correction described for these categorical comparisons).
- **Reported:** `Flushed face`: 13/41 (31.7%) vs 3/40 (7.5%), **`P = 0.06`** in Table 2.
- **Recomputed from exact 2x2 counts (`[[13, 28], [3, 37]]`):**
  - Pearson chi-square: $\chi^2 = 7.4849$, **`p = 0.0062`**
  - Yates continuity-corrected chi-square: $\chi^2 = 6.0357$, **`p = 0.0140`**
  - Two-sided Fisher's exact test: **`p = 0.0105`** (OR = 5.7262)
- **Context & Scope:** The abstract already reports that flushed face was significantly lower in Group E (`all p < 0.01`), so Table 2's `0.06` conflicts with the abstract and is plausibly a typo for `0.006`. Additional Table 2 vs Results prose discrepancies appear for vomiting (primary outcome; Table `0.01`, prose `< 0.001`, recomputed Pearson `0.0020`), nausea (Table `0.02`, prose `< 0.001`, recomputed `0.0006`), and tachycardia (Table `0.01`, prose `< 0.001`, recomputed `0.014`). The primary vomiting outcome remains statistically significant.

### 3. Elderly Coronary Heart Disease & Anxiety RCT: Impossible ANOVA F/P Pairings and Multiple Threshold-Crossing Comparisons
- **Paper:** Yuan et al., *Clinical Interventions in Aging* (2026), [DOI: 10.2147/CIA.S590893](https://doi.org/10.2147/CIA.S590893) (`PMC13311215`, PMID `42376182`)
- **Corresponding Authors:** Qing Wu (`[redacted - see original publication]`); Yuan Xue (`[redacted - see original publication]`, from PMC XML)
- **Primary Source Location:** Table 5 (`Comparison of Anxiety, Psychological Capital, Treatment Adherence, and Clinical Indices Between Intervention and Control`, completer analysis of n = 120 vs n = 120 out of 309 randomized participants; 22 protocol/non-compliance withdrawals occurred in the intervention arm).
- **Mathematically Impossible ANOVA F/P Pairings (Table 5 prints no df; recomputed under assumed standard df and checked under conservative lower-bound df = [1, 238]):**
  - **SBP Group main effect:** printed `F = 23.435, P = 0.165` -> exact `p = 2.33e-6` (assumed df = 1, 238)
  - **SBP Time main effect:** printed `F = 119.458, P = 0.307` -> exact `p = 9.07e-43` (assumed df = 2, 476; lower-bound df = 1, 238 gives `p = 8.44e-23`)
  - **SBP Interaction effect:** printed `F = 65.328, P = 0.081` -> exact `p = 8.51e-26` (assumed df = 2, 476; lower-bound df = 1, 238 gives `p = 3.20e-14`)
  - *(Note: The primary SAS Group main effect `F = 105.382, P = 0.009` is also numerically incompatible under standard df, though both remain statistically significant.)*
- **Summary-Statistic t-Test Threshold Discrepancies (approximate two-sample t-tests from displayed mean +/- SD and n = 120 vs 120; the 8 selected comparisons survive worst-case rounding; a 9th nominal crossing, baseline CHD compliance, recomputes to p = 0.0404 but is rounding-sensitive):**
  - **HDL at 3 months:** `1.4 +/- 0.4` vs `1.1 +/- 0.3`, printed `t = -1.92, P = 0.058` -> Student `t = 6.5727, p = 3.09e-10` (Welch `p = 3.51e-10`; negative sign convention also appears at 6m)
  - **Baseline LDL:** `2.6 +/- 0.6` vs `3.1 +/- 0.6`, printed `t = -1.66, P = 0.103` -> Student `t = -6.4550, p = 6.02e-10`
  - **Baseline TC:** `4.2 +/- 0.8` vs `4.6 +/- 0.7`, printed `t = -1.42, P = 0.159` -> Student `t = -4.1220, p = 5.19e-5` (Welch `p = 5.22e-5`)
  - **TC at 3 months:** `3.9 +/- 0.8` vs `4.2 +/- 0.6`, printed `t = -2.06, P = 0.062` -> Student `t = -3.2863, p = 0.0012` (Welch `p = 0.0012`)
  - **SBP at 6 months:** `131.4 +/- 17.1` vs `138.9 +/- 19.0`, printed `t = -1.85, P = 0.069` -> Student `t = -3.2141, p = 0.0015` (Welch `p = 0.0015`)
  - **Baseline LVEF:** `61.7 +/- 7.1` vs `59.4 +/- 4.3`, printed `t = 1.60, P = 0.117` -> Student `t = 3.0354, p = 0.0027` (Welch `p = 0.0027`)
  - **SBP at 3 months** (`P = 0.052` vs recomputed Student `p = 0.0116`, Welch `p = 0.0117`) and **LDL at 3 months** (`P = 0.096` vs recomputed `p = 0.0002`) also cross p = 0.05.
- **Context & Scope:** Baseline SAS prose (`t = 0.43, p = 0.561`) directly contradicts Table 5 (`t = 1.56, p = 0.119`), whereas follow-up SAS prose (`p = 0.036`, `p = 0.029`) is labelled simple-effects analysis rather than Table 5's independent t-tests. Because 69 of 309 randomized patients dropped out before analysis, baseline completer imbalances may reflect differential attrition. The primary post-intervention anxiety (SAS) differences remain significant on recomputation (3m `p = 0.0005`; 6m `p = 4e-6`).

### 4. Vascular Cognitive Impairment (VCI) Acupuncture RCT: Printed t-Statistics Incompatible with Reported Non-Significant P-Values
- **Paper:** Bai et al., *Medicine* (2025), [DOI: 10.1097/MD.0000000000044257](https://doi.org/10.1097/MD.0000000000044257) (`PMC12459471`, PMID `40988272`)
- **Corresponding Author:** Hong-Liang Cheng (`[redacted - see original publication]`, from PMC XML)
- **Primary Source Location:** Table 1 (`Clinical characteristics`) and Table 2 (`MMSE and MoCA scores`, n = 48 vs n = 49, df = 95).
- **Reported vs Recomputed (printed t-statistics closely match displayed means/SDs, but printed P-values are incompatible with those t-statistics at df = 95):**
  - **Baseline MMSE (Table 2, main outcome):** `20.29 +/- 2.43` vs `21.90 +/- 2.09`, printed **`t = -3.488, P = .226`** -> Student `t = -3.5008, p = 0.000708` (Welch `p = 0.000729`; exact p for printed `t = -3.488, df = 95` is **`0.000739`**).
  - **Age (Table 1):** `67.08 +/- 4.59` vs `63.27 +/- 5.09`, printed **`t = 3.876, P = .350`** -> Student `t = 3.8690, p = 0.000200` (Welch `p = 0.000198`; exact p for printed `t = 3.876, df = 95` is **`0.000195`**).
  - **Course of disease (Table 1):** `6.31 +/- 3.40` vs `4.65 +/- 2.53`, printed **`t = 2.730, P = .143`** -> Student `t = 2.7318, p = 0.00751` (Welch `p = 0.00781`; exact p for printed `t = 2.730, df = 95` is **`0.00755`**).
- **Context & Scope:** Section 3.1 states no significant baseline differences (`P > .05`) for Table 1's demographic and clinical characteristics (sex, age, course of disease, hypertension, diabetes), which is inconsistent with the recomputed age and disease-duration comparisons; separately, Table 2's printed `P = .226` for baseline MMSE conflicts with its own printed `t = -3.488`. Methods permit Mann-Whitney tests for non-normal variables, and a plausible benign mechanism for the t/P mismatch is inadvertently transcribing SPSS Levene's test p-values (though categorical P-values in Table 1 are also inconsistent). No baseline-adjusted analysis is reported, the paper describes 97 both as assigned and as completing the trial, and Methods state a <= 90-day eligibility criterion despite reported mean disease durations exceeding 4 months.

### 5. Isolated REM Sleep Behavior Disorder Cognitive Training RCT (CogTrAiL-RBD): Duplicated 6-Month Column Across 12 of 13 Outcomes
- **Paper:** Ophey et al., *Alzheimer's & Dementia* (2026), [DOI: 10.1002/alz.71707](https://doi.org/10.1002/alz.71707) (`PMC13440496`, PMID `42555286`)
- **Corresponding Authors:** Anja Ophey (`[redacted - see original publication]`); Elke Kalbe (`[redacted - see original publication]`, from PMC XML)
- **Primary Source Location:** Table 2 (`Results of LME models to assess training effects in primary and secondary outcomes`, N = 82).
- **Finding:** Across **12 of 13 outcomes** (**24 numeric cells**: 12 EMMs and 12 SEs, including both Purdue Pegboard rows; only `MDS-UPDRS-III` differs), the 6-month follow-up (`t2-t0`) Intervention column is verbatim identical to the 6-week (`t1-t0`) Intervention column.
- **Direct Primary-Outcome Prose vs Table Contradiction:** For the primary outcome (`Executive functions`), Results prose reports the six-month Intervention change as **`0.294 (SE 0.051)`**, whereas Table 2 prints **`0.342 (SE 0.050)`** (identical to `t1-t0`). Using the prose value (`(0.294 - 0.097) / (0.342 - 0.094) = 0.794`) matches the reported effect-size ratio (`0.397 / 0.500 = 0.794`), which is consistent with a table transcription error (without independently establishing the validity of the effect size).

### 6. Double-Blind RCT in Insomnia with Depressive Symptoms: Identical 24-Cell PSG Blocks Contradicting Full-Sample Narrative
- **Paper:** Xin et al., *BMC Complementary Medicine and Therapies* (2025), [DOI: 10.1186/s12906-025-05142-z](https://doi.org/10.1186/s12906-025-05142-z) (`PMC12535106`, PMID `41107798`)
- **Corresponding Author:** Bin Zhang (`[redacted - see original publication]`, via Southern Medical University directory; email absent from PMC XML)
- **Primary Source Location:** Table 3 (`Analysis of least squares means differences in PSG outcomes among the ZS and ZP groups`, secondary objective PSG outcomes, N = 59; major depressive disorder was explicitly excluded).
- **Finding:** All **3 rows (24 numeric cells across Week 4 and Week 8)** of Total Sleep Time (`TST, min`) are verbatim identical to Sleep Latency (`SL, min`), printing `ZS: -12.1 min (p < 0.001)` and `ZP: -9.0 min (p = 0.002)` at Week 4 and `ZS: -9.6 min (p = 0.009)` and `ZP: -11.9 min (p = 0.002)` at Week 8.
- **Context & Scope:** The identical 24-cell TST and SL blocks are directly documented in Table 3. As an inference from the block's Cohen's d values, the implied baseline SDs (~27 and ~82 min) match Table 1 SL SDs (26.6 and 83.4 min) rather than TST SDs (67.9 and 87.0 min), consistent with true full-sample TST values being missing from Table 3. Results prose cites `-12.1` and `-9.6 min` as TST improvements, whereas the abstract's claim that ZS increased TST at 8 weeks is unsupported by Table 3 (though Table 4's exploratory sleep-fragmentation subgroup reports positive TST change in ZS: `+29.6 min, p = 0.022` vs ZP `-5.4 min, p = 0.691`). The nonsignificant primary ISI outcome is unaffected.

---

## Reproducibility

```bash
# Requires Python 3 with scipy and requests
python3 code/fetch_primary_xmls.py
python3 code/verify_level3_findings.py
```

- `code/scan_pmc_brain_psych.py`: Europe PMC / PMC OA corpus builder (4,250 unique open-access articles).
- `code/audit_pmc_tables.py`: Automated XML table parser and 4-detector statistical screener.
- `code/scan_ctgov_discordance.py`: ClinicalTrials.gov v2 posted-results vs open-access publication scanner (3,792 studies).
- `code/verify_level3_findings.py`: XML-driven verification script for the core table inputs of all 6 verified Level-3 findings + Crossref audit (`results/crossref_update_audit.json`).
- `results/scan_summary.json` & `results/verified_level3_findings.json`: Machine-readable audit counts and verified recomputations.

## AI Disclosure & Author Right of Reply

This audit was conducted by Ricardo Pinho with AI-assisted corpus screening and automated XML verification. Corresponding authors' contact details are recorded for right-of-reply verification prior to any public social-media commentary.
