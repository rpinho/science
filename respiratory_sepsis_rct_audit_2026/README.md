# Statistical Audit of 4,226 Open-Access Respiratory, Sepsis & Non-COVID Infectious Disease Clinical Trials (2018-2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25776850.svg)](https://doi.org/10.5281/zenodo.25776850)

## Plain-English Summary

We screened **32,020** open-access PubMed Central (PMC) JATS XML publications (2018-2026) across asthma, COPD, pneumonia, sepsis, septic shock, antibiotic stewardship, tuberculosis, malaria, ICU mechanical ventilation/ARDS, and non-COVID infectious diseases, strictly excluding COVID-19/SARS-CoV-2 and vaccine/immunization trials as well as checking against an exclusion list of 12,150 previously audited DOIs (9 matches excluded during search). This yielded a clean corpus of **4,226 open-access clinical trial reports** (2,547 formally indexed as randomized controlled trials). We also queried **1,500 NCT-linked reports** (1,544 unique registry IDs requested; 1,539 retrieved; 125 evaluable with posted p-values for all primary outcomes) against the ClinicalTrials.gov v2 API.

Automated screens evaluated **14,513 tables** (2,104 two-arm tables, 6,065 2x2 table contrasts), **504 prose contrasts**, and **9,112 effect-size confidence intervals**, flagging 44 unique papers. Candidate publication findings were audited directly against primary PMC JATS XML tables, and registry-linked candidates were additionally audited against available ClinicalTrials.gov v2 JSON records. Crossref, PubMed, and PubPeer integrity checks were run across 57 candidate papers (0 retractions, 0 errata, and 0 PubPeer comments as of 2026-12-29; PubMed lists `CommentIn` links for 2 of the 57 checked papers, including Level-2 paper `PMC9631300`, and 0 `CommentIn` links for either Level-3 paper).

Because the automated scanner only parses machine-readable two-arm tables and applies conservative p-value thresholds, these counts are **lower-bound audit findings**, not prevalence estimates. All findings below document **numerical reporting inconsistencies** in published tables and text; **no misconduct is inferred**.

Across 4,226 scanned full-text trial reports:
- **2 unretracted RCTs** contain **Level-3 significance-reversing reporting errors** on **3 abstract-highlighted clinical outcomes** (all 3 lose statistical significance across all three two-sided tests at `alpha = 0.05`: exact Fisher, Pearson chi-square, and Yates continuity-corrected chi-square). Both papers also report other endpoints that still favor the intervention, so these errors overturn the specific printed headline claims rather than reversing every outcome in either trial.
- **14 additional unretracted trial reports** contain **Level-2 material statistical or reporting discrepancies** (3 secondary-outcome significance reversals, 1 prose-vs-table numerator conflict, and 10 effect estimates falling strictly outside their printed 95% confidence intervals).
- **0 verified ClinicalTrials.gov v2 primary-outcome registry discrepancies** among **125 evaluable registry records** with posted primary p-values (out of 1,544 requested records across 1,500 NCT-linked reports: 1,092 had no posted results, 249 lacked primary analyses, 73 lacked p-values, and 5 returned HTTP 404). Across the 25 registry records where all posted primary p-values were >= 0.10, 13 candidate publication-registry pairs underwent AI-assisted adjudication, and none showed a verified reversal on the same randomized contrast, endpoint, population, and time point.

![Summary of Level-3 respiratory and ICU RCT statistical discrepancies](figures/respiratory_sepsis_rct_audit_card_v1.png)

---

## Verified Level-3 Abstract-Highlighted Significance-Reversing Errors

### 1. Chronic Respiratory Failure Noninvasive Ventilation RCT (`PMC11827159`)
- **Citation:** Huang H, Xu Y, Li Q. *European Journal of Medical Research* (2025) | DOI: `10.1186/s40001-025-02341-9` | PMID: `39953618`
- **Corresponding Author (from PMC XML):** Huwei Huang (`[redacted - see original publication]`)
- **Title:** *Clinical analysis of 45 cases of chronic respiratory failure treated by noninvasive ventilator combined with bronchodilator and anti-infective drugs*
- **Design:** Two-arm randomized controlled trial (`n = 21` control group vs `n = 24` observation group, randomly allocated via computer-generated random number table).
- **Finding:** The Abstract highlights a statistically significant (`P < 0.05`) improvement in clinical efficacy. The Methods ("Diagnosis criteria for efficacy") define total clinical efficiency as `(cured + effective) / total`, and Table 6 reports `15/21 (71.42%)` vs `20/24 (83.33%)` with a printed `chi2 = 12.016, P = 0.000`. Exact recomputation from the printed counts overturns the significance claim across all three two-sided tests:

| Table 6 Row | Control (`n=21`) | Observation (`n=24`) | Printed `chi2` / `P` | Fisher `p` | Pearson `chi2` (`p`) | Yates `chi2` (`p`) | OR (95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Total efficiency (Headline) | 15 (71.42%) | 20 (83.33%) | `12.016` / `0.000` | `0.4764` | `0.9184` (`0.3379`) | `0.3587` (`0.5492`) | `0.500 (0.119-2.092)` |

- **Scope & Contrary Context:** No formally designated primary endpoint was specified in the text, so this qualifies as a headline clinical efficacy reversal. The point estimate still favors the combination therapy arm (`83.33%` vs `71.42%`), the standalone "Cured" sub-row (`4/21` vs `11/24`) is borderline non-significant (Fisher `p = 0.068`, Pearson `p = 0.057`), and other reported symptom, blood-gas, and lung-function outcomes in the same paper favor the observation group in direction (though some printed continuous t-statistics also differ from mean/SD recomputations).

### 2. ICU ARDS Esophageal Pressure-Guided Ventilation RCT (`PMC12435606`)
- **Citation:** Zhao Y, Zhang S, Liu C, Wang X. *World Journal of Surgery* (2025) | DOI: `10.1002/wjs.12676` | PMID: `40709724`
- **Corresponding Authors (from PMC XML):** Chengjiang Liu (`[redacted - see original publication]`), Xiaoxia Wang (`[redacted - see original publication]`)
- **Title:** *Individualized Lung-Protective Ventilation Strategy Based on Esophageal Pressure Monitoring in Patients With ARDS Associated With Severe Acute Pancreatitis - A Randomized Controlled Trial*
- **Design:** Two-arm ICU randomized controlled trial (`n = 62` EPM-guided group vs `n = 62` conventional lung-protective ventilation group).
- **Finding:** The Abstract and Table 7 explicitly report statistically significant reductions in **28-day mortality** (`19.35% vs 32.26%, p = 0.042`) and **ventilator-associated pneumonia (VAP) incidence** (`14.52% vs 25.81%, p = 0.038`), alongside three additional categorical Table 7 rows (weaning success, first weaning failure, and tracheotomy rate) that also print `p < 0.05`. Exact recomputation from the printed `n = 62` vs `n = 62` counts overturns significance on all five binary rows across all three two-sided tests:

| Table 7 Row | EPM-Guided (`n=62`) | Conventional (`n=62`) | Printed `chi2` / `p` | Fisher `p` | Pearson `chi2` (`p`) | Yates `chi2` (`p`) | OR (95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 28-day mortality rate (Headline, L3) | 12 (19.35%) | 20 (32.26%) | `4.128` / `0.042` | `0.1502` | `2.6957` (`0.1006`) | `2.0639` (`0.1508`) | `0.504 (0.221-1.150)` |
| VAP incidence (Headline, L3) | 9 (14.52%) | 16 (25.81%) | `4.324` / `0.038` | `0.1786` | `2.4549` (`0.1172`) | `1.8036` (`0.1793`) | `0.488 (0.197-1.209)` |
| Weaning success rate (Secondary, L2) | 53 (85.48%) | 46 (74.19%) | `4.623` / `0.032` | `0.1786` | `2.4549` (`0.1172`) | `1.8036` (`0.1793`) | `2.048 (0.827-5.074)` |
| First weaning failure rate (Secondary, L2) | 12 (19.35%) | 18 (29.03%) | `4.126` / `0.042` | `0.2944` | `1.5830` (`0.2083`) | `1.0993` (`0.2944`) | `0.587 (0.254-1.353)` |
| Tracheotomy rate (Secondary, L2) | 15 (24.19%) | 21 (33.87%) | `3.924` / `0.048` | `0.3226` | `1.4091` (`0.2352`) | `0.9785` (`0.3226`) | `0.623 (0.285-1.365)` |

- **Scope & Contrary Context:** The authors explicitly designated the `PaO2/FiO2` oxygenation ratio as the primary endpoint for sample size calculation, reported a non-significant adjusted treatment effect on 28-day mortality (`OR = 0.63, 95% CI 0.08-4.73, p = 0.653`), and noted in Discussion that the mortality benefit should be interpreted with caution. Reported oxygenation, mechanical ventilation duration, and ICU length of stay continue to favor the EPM-guided intervention in direction (though some printed continuous t-statistics also differ from mean/SD recomputations). These discrepancies overturn the printed unadjusted significance claims for 28-day mortality, VAP incidence, and the three secondary weaning/tracheotomy rows in Table 7.

---

## Verified Level-2 Material Statistical & Reporting Discrepancies (14 Additional Papers)

| # | DOI | Outcome / Comparison | Confirmed Discrepancy & Context |
|---:|---|---|---|
| 1 | `10.1186/s12890-026-04125-1` | Secondary discharge survival | `19/20` vs `20/20`, printed `p < 0.01`; recomputed Fisher `p = 1.0000`, Pearson `p = 0.3112`, Yates `p = 1.0000`. Single unrelated death; safety conclusion unaffected. |
| 2 | `10.7759/cureus.2181` | Secondary anastomotic leak | `2/40` vs `1/40`, printed `p = 0.0002`; recomputed Fisher `p = 1.0000`, Pearson `p = 0.5562`, Yates `p = 1.0000`. Identical `0.0002` appears on adjacent antibiotic-duration row. |
| 3 | `10.1016/j.bjorl.2018.12.007` | Additional week-2 resolutions | `5/28` vs `7/20`, printed `p = 0.009`; recomputed Fisher `p = 0.1977`, Pearson `p = 0.1763`, Yates `p = 0.3105`. Week-1 abstract comparison remains significant by uncorrected Pearson. |
| 4 | `10.3389/fped.2020.00182` | Bronchopulmonary dysplasia numerator | Prose prints `138/147` with `25.9%` (`138/147` would be `93.88%`) while Table 2 prints `38/147 (25.9%)`, Pearson `p = 0.170`. Percentage and test agree with Table 2; no reversal. |
| 5 | `10.3389/fgstr.2023.1245993` | Diarrhea odds ratio | Printed `0.23 (0.28-0.65)`, point estimate below lower 95% CI bound. |
| 6 | `10.1093/inthealth/ihaa029` | Beta-lactam resistance prevalence | Printed `1.55 (0.89-1.49)`, point estimate above upper 95% CI bound (crude RR `1.1556`). |
| 7 | `10.1016/j.lanwpc.2021.100312` | *Trichuris* combined follow-up | Printed `1.7 (0.9-1.6)`, point estimate above upper 95% CI bound (both non-significant). |
| 8 | `10.1177/17455065211060637` | Absence of urinary retention | Printed `0.07 (0.87-0.97)`, point estimate below lower 95% CI bound (crude RR `0.9267`). |
| 9 | `10.1007/s10461-022-03574-z` | Condom negotiation at 6 months | Printed `12.06 (0.53-11.01)`, estimate above upper 95% CI bound; CI crosses 1.0 despite significance claim. |
| 10 | `10.1186/s12936-021-03761-8` | Malaria subgroup interval | Text prints `0.12 (0.2-0.58)`; Table 4 prints lower bound `0.02`. |
| 11 | `10.2196/19703` | Equipment sharing estimate | Text prints `0.06 (0.55-0.65)`; Table prints `0.60` inside the same interval. |
| 12 | `10.1136/bmj-2022-071476` | Adjusted surgical-site infection risk | Printed `0.62 (0.44-0.46)`, point estimate above upper bound; unadjusted result still favors prophylaxis. |
| 13 | `10.4103/jwas.jwas_159_22` | Emergency cesarean wound infection | Printed `0.23 (0.51-1.02)`, point estimate below lower bound. |
| 14 | `10.14309/ctg.0000000000000194` | Clarithromycin resistance association | Printed `0.48 (0.007-0.346)`, estimate above upper bound (prognostic association, not randomized contrast). |

---

## Reproducibility

All verification scripts and structured outputs are included:
- `code/harvest_and_scan.py`: EuropePMC harvest + NCBI PMC JATS XML screening and numerical detection across 4,226 eligible non-COVID respiratory/sepsis/ID clinical trials.
- `code/audit_ctgov.py`: ClinicalTrials.gov v2 primary-outcome audit across 1,500 NCT-linked reports.
- `code/check_integrity.py`: Crossref retraction/erratum, PubMed, and PubPeer checks across 57 candidate papers.
- `code/reproduce_all.py`: Offline primary-source verifier that parses retained XML files and recomputes all Level-3 and Level-2 findings into `results/verified_findings.json`.
- `code/test_audit.py`: Unit and regression test suite (`8/8` passing).
- `code/make_card.py`: Generates the lossless `pal256` summary card (`figures/respiratory_sepsis_rct_audit_card_v1.png`).

Run offline verification:
```bash
python3 code/reproduce_all.py
python3 code/test_audit.py
```

## AI Disclosure

This open-science audit was conducted by Ricardo Pinho with AI assistance for automated pipeline code generation, full-text XML screening, statistical recomputation, AI-assisted candidate adjudication, and cross-lab statistical refereeing (Anthropic Claude Opus 5.6 and OpenAI Codex GPT-6.3 Astra; Codex authored the audit pipeline and also ran an independent verification pass in a separate session). All Level-3 and Level-2 findings are verified programmatically from primary PMC JATS XML records by `code/reproduce_all.py`.
