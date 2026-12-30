# Forensic Audit of 4,450 GLP-1, Diabetes, Obesity, and Fasting Clinical Trials (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25775016.svg)](https://doi.org/10.5281/zenodo.25775016)

We audited **4,450 open-access peer-reviewed clinical trials and meta-analyses** (NCBI PMC full-text JATS XML) plus **2,681 completed ClinicalTrials.gov v2 randomized trials with posted results** (1,982 retrieved linked PMC articles out of 1,984 identified; 2 XML downloads unavailable) across GLP-1 receptor agonists (semaglutide, tirzepatide, liraglutide, dulaglutide, exenatide), SGLT2 inhibitors (empagliflozin, dapagliflozin, canagliflozin), metformin, intermittent fasting, diet, and obesity/metabolic studies.

All primary-table statistics for the five highlighted studies in `results/verified_discrepancies.json` are parsed directly from local PMC JATS XML tables and ClinicalTrials.gov v2 JSON records by `code/05_verify_discrepancies.py` (additional sensitivity checks such as NLR ANCOVA reconstruction and Table 2 granularity checks are documented in the independent referee reports). Both cross-lab adversarial referees (**Claude Opus 5.6** and **Codex GPT-6.3 Astra**; full reports in `results/referee_claude_opus.md`, `results/referee_codex_astra.md`, and Round-2 sign-offs) independently audited the raw sources offline. None of the highlighted articles are retracted or corrected on Crossref as of December 2026.

## Summary Counts (Strict 3-Level Taxonomy)

| Metric | Count |
|---|---:|
| Open-access PMC metabolic/GLP-1/diabetes RCTs & meta-analyses XML-scanned | **4,450** |
| Completed ClinicalTrials.gov v2 metabolic RCTs with posted results audited | **2,681** |
| Linked PMC articles retrieved & audited against ClinicalTrials.gov v2 (of 1,984 identified) | **1,982** |
| Automated XML table anomalies flagged (unique DOIs) | 239 (94 papers) |
| **Verified Level-3 Discrepancies (unanimous dual-referee ACCEPT)** | **2** |
| **Itemized Major Level-2 Discrepancies (including 2 split-referee findings)** | **3** |

### Level Definitions
- **Level 3 (Verified Conclusion-Reversing Discrepancy):** An Abstract-level clinical efficacy or safety claim loses statistical significance or is irreproducible from the paper's own printed primary table data under standard tests, with no adequate explanation in the source, confirmed unanimously by both cross-lab referees.
- **Level 2 (Major Statistical or Reporting Discrepancy):** A material sample-size/denominator discrepancy, a secondary-endpoint significance flip not in the Abstract, or selective Abstract omission of a registered null primary contrast that is printed in the paper body.
- **Level 1 (Screening Signal):** An automated table or registry flag explained by rounding, covariate adjustment, or contextual secondary-publication framing.

---

## Verified Level-3 Discrepancies (Unanimous Cross-Lab Dual-ACCEPT)

### 1. SGLT2 Inhibitor Head-to-Head RCT (`10.7759/cureus.14268` | `PMC8090899` | *Cureus*, 2021)
- **Trial:** Randomized controlled trial of empagliflozin (n = 155) vs dapagliflozin (n = 150) as add-on therapy in Type 2 Diabetes.
- **Abstract & Table 3 claim:** Dapagliflozin caused significantly more urinary tract infections (9.3% vs 4.5%, **p = 0.002**) and genital infections (7.3% vs 3.8%, **p = 0.001**) than empagliflozin.
- **Recomputed directly from Table 3 counts:**
  - **Urinary tract infection (`7/155` vs `14/150`):** Exact Fisher **p = 0.1155**, Pearson chi-square **p = 0.0967**, Yates chi-square **p = 0.1513** (OR = 2.18, 95% CI 0.85 to 5.55; RR = 2.07, 95% CI 0.86 to 4.98).
  - **Genital infection (`6/155` vs `11/150`):** Exact Fisher **p = 0.2183**, Pearson chi-square **p = 0.1876**, Yates chi-square **p = 0.2855** (OR = 1.97, 95% CI 0.71 to 5.46; RR = 1.89, 95% CI 0.72 to 4.99).
- **Referee nuance:** Both are secondary safety endpoints and the observed direction still favors empagliflozin, but neither difference is statistically significant under any standard 2x2 test (Fisher, Pearson, Yates, likelihood-ratio, Barnard, or Boschloo). Note that "not significant" does not establish clinical equivalence.

### 2. 16:8 Intermittent Fasting RCT (`10.1038/s41598-025-86734-0` | `PMC11742681` | *Scientific Reports*, 2025)
- **Trial:** 8-week 16:8 intermittent fasting RCT (n = 22 vs n = 22) in postmenopausal women with overweight/obesity and rheumatoid arthritis.
- **Abstract & Table 4 claim:** Intermittent fasting significantly reduced neutrophil-to-lymphocyte ratio (**NLR, P = 0.018**).
- **Recomputed directly from Tables 3 and 4:**
  - **Table 3 repeated-measures ANOVA:** Intervention `1.73 +/- 0.50` to `1.62 +/- 0.54` vs Control `1.95 +/- 0.84` to `1.96 +/- 0.91`, **Time x Group P = 0.51**.
  - **Table 4 ANCOVA adjusted changes (`-0.11 +/- 0.21` vs `0.008 +/- 0.83`, footnote: `mean +/- SE`):** Treating spreads as SE gives **p = 0.8915**; treating spreads as SD gives Student **p = 0.5215** (Welch **p = 0.5242**). In the independent Claude Opus 5.6 referee report, reconstructed untransformed ANCOVA from Tables 3 and 4 yields **p ~ 0.30** (0.25 to 0.36 allowing for rounding).
  - The same Results paragraph contradicts itself, first stating NLR decreased significantly and later listing NLR among markers with no significant differences.
- **Referee nuance:** Following independent review, MDA and catalase are excluded from Level 3 because ANCOVA baseline adjustment on Table 3 values can reach p < 0.001 for MDA (where `+/- 0.09` is likely a decimal typo for `0.009`) and the Abstract cites Table 3's repeated-measures p-values for MDA (p = 0.02) and catalase (p = 0.004).

---

## Major Level-2 Findings (Including Split-Referee Discrepancies)

### 3. Tirzepatide + Metformin RCT (`10.1111/dom.70966` | `PMC13341338` | *Diabetes, Obesity and Metabolism*, 2026)
- **Finding:** Table 1 states `MET (n = 30)` vs `COM (n = 30)` (60 randomized, 56 completers), yet **23 of the 26 continuous `mean +/- SD` rows fit a two-sample t-test at `n = 17` per arm and exclude `n = 30`** (Age and WHR fit both sizes; LH/FSH fits neither). At the stated `n = 30` per arm, **7 baseline variables** printed as non-significant (`p = 0.053` to `0.125`: weight, BMI, waist circumference, total cholesterol, LDL-C, hs-CRP, visceral adipose tissue) flip to nominal `p < 0.05` (`p = 0.0092` to `0.0408`). Independent granularity checks in the Claude Opus 5.6 referee report also show Table 2 BP/DXA means and change p-values fit `n = 16` rather than `n = 28`.
- **Classification & caveats:** Split-referee verdict (Opus: Level 3 rewritten as a sample-size discrepancy; Astra: Level 2 denominator/baseline reporting discrepancy). Per dual-referee review, we do not claim randomization failure or intent; the primary weight-loss effect (-10.4 vs -1.7 kg) remains highly significant even at `n = 16` per arm.

### 4. Exenatide (GLP-1) + Rosiglitazone RCT (`10.2337/dc09-1521` | `PMC2858197` | `NCT00135330` | *Diabetes Care*, 2010)
- **Finding:** ClinicalTrials.gov (`NCT00135330`) and the paper's Methods identify 20-week hyperglycemic clamp arginine-stimulated insulin response (ASI-iAUC, combination vs rosiglitazone) as the powered primary endpoint, which was **statistically null (`p = 0.282`, confirmed in Table 2)**. The main trial report Abstract omits ASI-iAUC and its `p = 0.282` result while headlining significant secondary outcomes (A1C `p < 0.05`, insulin sensitivity).
- **Classification & caveats:** Split-referee verdict (Astra: Level 3; Opus: Level 2 selective Abstract omission, since the body transparently identifies the primary endpoint and prints `p = 0.282`, and two other ASI-iAUC contrasts favoring exenatide alone were significant).

### 5. Dapagliflozin Post-Transplant Diabetes RCT (`10.1016/j.ekir.2026.106559` | `PMC13200013` | *Kidney International Reports*, 2026)
- **Finding:** Table 3 reports `Increased dosage`: **Control `16/37 (43.2%)`** vs **Dapagliflozin `7/31 (22.6%)`**, reported **p = 0.026**; exact Fisher **p = 0.1217**, Pearson chi-square **p = 0.0729**, Yates **p = 0.1243** (secondary outcome not cited in the Abstract).

---

## Reproducibility

```bash
python3 -m venv .venv && .venv/bin/pip install scipy numpy lxml matplotlib pillow requests
.venv/bin/python code/05_verify_discrepancies.py
```

- `code/02_ncbi_batch_scan.py`: Harvests and scans 4,450 open-access PMC JATS XML articles.
- `code/codex_ctgov_hunt.py`: Audits 2,681 completed ClinicalTrials.gov v2 RCTs with posted results.
- `code/05_verify_discrepancies.py`: Offline, zero-hardcoded XML/JSON verifier writing `results/verified_discrepancies.json`.
- `results/referee_claude_opus.md` and `results/referee_codex_astra.md`: Full independent cross-lab referee reports.

## AI Assistance & License
This audit was directed and reviewed by Ricardo Pinho (ORCID: 0009-0006-2744-2599) using AI-assisted software engineering and independent cross-lab statistical refereeing (Claude Opus 5.6 and OpenAI Codex GPT-6.3 Astra). All primary XML/JSON records and recomputation scripts are included for independent verification. Licensed under **CC-BY-4.0**.
