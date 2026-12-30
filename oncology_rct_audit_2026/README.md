# Statistical Audit of 5,478 Open-Access Oncology-Related Publications (2016-2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25775399.svg)](https://doi.org/10.5281/zenodo.25775399)

## Plain-English Summary

We scanned **5,478 open-access, peer-reviewed oncology-related clinical trial and meta-analysis publications** (PubMed Central JATS XML, publication years 2016-2026) and queried **1,101 eligible NCT-linked papers** (1 to 3 NCT IDs per paper) against the ClinicalTrials.gov v2 API (391 had at least one linked trial with posted results; 253 had a posted primary-outcome p-value). Automated flags were filtered using explicit thresholds (2x2 claimed `p < 0.05` with `min(Fisher, Pearson) > 0.12`, or claimed `p > 0.12` with `max(Fisher, Pearson, Yates) < 0.01`) and audited directly against primary XML tables and ClinicalTrials.gov v2 JSON records. Crossref retraction/erratum, PubMed, and PubPeer integrity checks were run on all retained Level-2 and Level-3 papers (checked 2026-12-29).

Because the automated scanner only parses standard 2-arm `n (%)` tables and applies conservative p-value thresholds, these counts are **lower-bound audit findings**, not prevalence estimates. All findings below document **reporting, typographical, or calculation errors** in published tables and text; **no misconduct is inferred**.

Across 5,478 scanned full-text papers:
- **2 unretracted papers** contain **Level-3 row-level significance-reversing reporting errors** on primary or headline efficacy rows (**9** primary/headline rows lose statistical significance across all three two-sided tests at `alpha = 0.05`: 7 moderate-to-severe pain rows + 1 mild pain at rest 6 h row + 1 12-month survival row; **5** of those rows passed the automated `> 0.12` scanner screen). In both papers, other rows in the same tables continue to favor the intervention, so these errors overturn the specific printed row claims rather than reversing the trials' overall clinical conclusions.
- **6 additional unretracted papers** contain **Level-2 material statistical or reporting discrepancies** (9 discrepancies across these 6 papers; 10 total if including the secondary fatigue row in `PMC12494628`).
- **12 automated Carlisle-Stouffer baseline randomization flags across 11 papers** were all cleared as **false positives** after screening out post-randomization/intervention tables, SEM-vs-SD mislabels, and applying rounding-adjusted Monte Carlo testing (4,000,000 simulations per variable on the 5 extreme-similarity candidates, verified by bivariate normal quadrature).

None of the 8 flagged papers (2 Level-3, 6 Level-2) had a linked retraction, correction, erratum, or PubPeer comment on Crossref, PubMed, or PubPeer as of 2026-12-29.

---

## Verified Level-3 Row-Level Significance-Reversing Errors

### 1. Colorectal Cancer Postoperative Pain RCT (`PMC12494628`)
- **Citation:** *Langenbeck's Archives of Surgery* (2025) | DOI: `10.1007/s00423-025-03752-2` | PMID: `41042339`
- **Title:** *Efficacy of bupivacaine liposome transversus abdominis plane block in enhancing postoperative recovery following laparoscopic colorectal cancer resection*
- **Design:** Two-arm randomized controlled trial (30 randomized per arm; modified ITT analyzed sample `n = 28` plain bupivacaine [`Bup`] vs `n = 27` liposomal bupivacaine diluted in saline [`Bup+Lip`, the authors' table label] after 2 and 3 exclusions).
- **Finding:** Table 3 labels the categorical Visual Analog Scale (VAS) pain rows as **Primary Outcomes**, with separate unspanned p-value cells for mild pain and moderate-to-severe pain at every time point. Across all **10 moderate-to-severe pain rows**, every row prints `p < 0.05`, yet **7 of 10 rows are non-significant under all three two-sided tests** (exact Fisher, Pearson chi-square, and Yates chi-square), 2 rows are significant by Pearson only, and 1 row remains significant by Fisher and Pearson. Four of the 7 non-significant rows passed the automated `min(Fisher, Pearson) > 0.12` scanner screen. Two additional Table 3 rows (mild pain at rest 6 h, and dizziness) plus fatigue also lose significance across all three tests:

| Table 3 Row | Bup (`n=28`) | Bup+Lip (`n=27`) | Printed `p` | Fisher `p` | Pearson chi2 `p` | Yates `p` | OR (95% CI) | Scanner `>0.12` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Mod-severe pain, rest 6 h (Primary) | 1 (3.6%) | 0 (0.0%) | `0.029` | `1.0000` | `0.3217` | `1.0000` | Not estimable | Yes |
| Mod-severe pain, rest 12 h (Primary) | 5 (17.9%) | 1 (3.7%) | `0.012` | `0.1927` | `0.0923` | `0.2111` | `5.652 (0.614-51.998)` | No |
| Mod-severe pain, rest 24 h (Primary) | 6 (21.4%) | 2 (7.4%) | `0.014` | `0.2516` | `0.1404` | `0.2749` | `3.409 (0.623-18.658)` | Yes |
| Mod-severe pain, rest 48 h (Primary) | 7 (25.0%) | 1 (3.7%) | `0.010` | `0.0511` | `0.0251` | `0.0633` | `8.667 (0.987-76.118)` | No |
| Mod-severe pain, rest 72 h (Primary) | 5 (17.9%) | 1 (3.7%) | `0.018` | `0.1927` | `0.0923` | `0.2111` | `5.652 (0.614-51.998)` | No |
| Mod-severe pain, movement 6 h (Primary) | 4 (14.3%) | 0 (0.0%) | `0.001` | `0.1115` | `0.0414` | `0.1285` | Not estimable | No |
| Mod-severe pain, movement 12 h (Primary) | 8 (28.6%) | 3 (11.1%) | `0.020` | `0.1771` | `0.1056` | `0.2001` | `3.200 (0.748-13.691)` | No |
| Mod-severe pain, movement 24 h (Primary) | 9 (32.1%) | 2 (7.4%) | `0.004` | `0.0403` | `0.0219` | `0.0505` | `5.921 (1.144-30.653)` | No |
| Mod-severe pain, movement 48 h (Primary) | 4 (14.3%) | 1 (3.7%) | `0.003` | `0.3516` | `0.1723` | `0.3705` | `4.333 (0.452-41.547)` | Yes |
| Mod-severe pain, movement 72 h (Primary) | 4 (14.3%) | 1 (3.7%) | `0.005` | `0.3516` | `0.1723` | `0.3705` | `4.333 (0.452-41.547)` | Yes |
| Mild pain, rest 6 h (Primary) | 5 (17.9%) | 1 (3.7%) | `0.009` | `0.1927` | `0.0923` | `0.2111` | `5.652 (0.614-51.998)` | No |
| Dizziness (Secondary safety) | 8 (28.6%) | 3 (11.1%) | `0.008` | `0.1771` | `0.1056` | `0.2001` | `3.200 (0.748-13.691)` | No |
| Fatigue (Secondary safety, Level-2) | 6 (21.4%) | 2 (7.4%) | `0.004` | `0.2516` | `0.1404` | `0.2749` | `3.409 (0.623-18.658)` | Yes |

- **Scope & Contrary Context:** These row-level p-value errors reverse significance on 7 of 10 moderate-to-severe pain rows (and mild pain at rest 6 h, dizziness, and fatigue), but **do not reverse the trial's overall analgesic conclusion**: when mild and moderate-to-severe pain from the same table are combined into "any pain," Bup+Lip remains strongly significant at **9 of 10 time points** (Fisher `p = 0.0043` at movement 6 h and `p < 0.0001` across all 8 time points from 12 h to 72 h; rest 6 h `6/28` vs `1/27`, Fisher `p = 0.10`). Repeated time points on the same patients are correlated and should be counted as table rows rather than independent replications.

### 2. Unresectable Hepatocellular Carcinoma Randomized Trial (`PMC12644562`)
- **Citation:** *Scientific Reports* (2025) | DOI: `10.1038/s41598-025-25728-4` | PMID: `41286133`
- **Title:** *Efficacy analysis of TACE in combination with anlotinib and sintilimab in the treatment of unresectable hepatocellular carcinoma*
- **Design:** Two-arm randomized controlled trial (`n = 105` TACE + anlotinib + sintilimab study group vs `n = 105` TACE + anlotinib control group; computer-generated randomization in sealed envelopes).
- **Finding:** The **Abstract**, **Results prose**, and **Table 4** explicitly claim that the 12-month survival rate (`75.24%` vs `70.48%`) was significantly higher in the study group (`chi2 = 6.785, p = 0.013`). Exact recomputation from the printed counts (`79/105` vs `74/105`) overturns the 12-month survival significance claim (and note that even the printed `chi2 = 6.785` on 1 df corresponds to `p = 0.0092`, not `0.013`):

| Table 4 Row | Study (`n=105`) | Control (`n=105`) | Printed `chi2` / `p` | Fisher `p` | Pearson `chi2` (`p`) | Yates `p` | OR (95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 12-month survival rate (Headline) | 79 (75.24%) | 74 (70.48%) | `6.785` / `0.013` | `0.5350` | `0.602` (`0.4378`) | `0.5348` | `1.273 (0.692-2.343)` |
| 18-month survival rate (Context) | 56 (53.33%) | 33 (31.43%) | `6.721` / `0.011` | `0.0020` | `10.316` (`0.0013`) | `0.0021` | `2.494 (1.420-4.378)` |

- **Scope & Contrary Context:** This error overturns the explicitly claimed 12-month survival significance from the displayed counts (`79/105` vs `74/105`). It does **not** reverse the overall survival advantage reported elsewhere in the same paper: **18-month survival** (`56/105` vs `33/105`, Fisher `p = 0.0020`) and the reported OS (`HR = 0.48` in Results; `HR = 0.63` in Discussion) and PFS (`HR = 0.53`) hazard ratios still favor the study group. Additionally, because follow-up ranged from 3 to 18 months and individual patient survival times are not published, early censoring before month 12 cannot be ruled out without IPD (under no early censoring, the maximum possible log-rank statistic from 26 vs 31 deaths by month 12 is `1.88`, well below the printed `6.785`).

---

## Verified Level-2 Material Statistical & Reporting Discrepancies (6 Additional Papers; 9 Discrepancies)

| # | PMCID | DOI | Journal (Year) | Confirmed Discrepancy & Context |
|---:|---|---|---|---|
| 1 | `PMC13185475` | `10.1002/pros.70125` | *The Prostate* (2026) | ECOG-ACRIN E2809 (`NCT01251861`): ClinicalTrials.gov registered primary ITT endpoint (44-wk undetectable PSA: `9.3%` vs `14.8%`, `5/54` vs `8/54`, one-sided Fisher `p = 0.28`) is omitted numerically in the article XML. Authors explicitly disclose replacing ITT with an evaluable-patient analysis due to high arm B attrition, report no difference on the exploratory primary endpoint EP1 (`9/49` vs `7/37`), and frame favorable `p = 0.04` / subgroup `p = 0.02` findings as exploratory. (Reporting omission, not a calculation error.) |
| 2 | `PMC12100857` | `10.1186/s13058-025-02048-z` | *Breast Cancer Res* (2025) | Three odds ratios fall strictly outside printed 95% CIs (probable typos): `OR = 0.32 [0.14, 0.16]` in Abstract (Results prints `[0.14, 0.76]`, confirming a 1-digit abstract typo), `OR = 0.13 [0.32, 0.49]`, and `OR = 0.11 [0.02, 0.066]`. |
| 3 | `PMC12847656` | `10.1177/15347354251409081` | *Integr Cancer Ther* (2026) | Internal count inconsistency (`NCT01441752`): Table 3 reports `154 + 55 = 209` NC chemotherapy patients in a 234-patient subset, exceeding the `204` NC patients in the full trial (Table 1). Thus the printed `p = 0.30` vs 2x2 Fisher `p = 0.0043` reflects impossible or mislabeled subset counts rather than a confirmed regimen imbalance. |
| 4 | `PMC13461527` | `10.1002/cnr2.70651` | *Cancer Reports* (2026) | Lung cancer meta-analysis Results prints `HR = 0.87 (95% CI 0.89-0.95)`, strictly outside its own 95% CI (probable typo; Abstract prints `0.79` and Table 4 prints `0.80` as the lower bound). |
| 5 | `PMC13318708` | `10.3389/fonc.2026.1858453` | *Frontiers in Oncology* (2026) | Prostate cancer Table 1 prints `p = 0.1206` for Metastatic (`18/44` vs `33/43`, Fisher `p = 0.0010`) and `p = 0.1674` for Prior therapy None (`31/44` vs `17/43`, Fisher `p = 0.0051`). Note: authors explicitly acknowledge the baseline disease-stage imbalance in the Abstract, Results, and Discussion. |
| 6 | `PMC13494611` | `10.1016/j.jncc.2026.04.002` | *J Natl Cancer Cent* (2026) | Prose vs binary any-grade incidence mismatch: any-grade AST elevation is `133/140` (95.0%) vs `59/60` (98.3%), binary Fisher `p = 0.4397`. However, a 4-grade severity distribution test (none / 1-2 / 3 / 4) yields `p = 0.0001`, consistent with the printed `<0.001`. Thus the table p-value is consistent with a multi-grade test, and only the prose claim of higher "overall incidence" is unsupported by the any-grade counts. |

---

## Reproducibility

All verification scripts and structured audit outputs are included:
- `code/harvest_and_scan.py` and `code/wave2_scan.py`: Corpus scanning across 5,478 open-access papers (Wave 1 reads `results/corpus_manifest.jsonl`; Wave 2 harvests 1,500 additional unique papers).
- `code/audit_ctgov.py`: ClinicalTrials.gov v2 API primary-endpoint audit across 1,101 eligible NCT-linked papers.
- `code/check_integrity.py`: Crossref retraction/erratum, PubMed, and PubPeer verification.
- `code/reproduce_all.py`: Primary-source verification script that parses and recomputes both Level-3 XML tables (headers, arm labels, cell counts, unspanned p-values, PMIDs, DOIs), validates typed ClinicalTrials.gov primary fields for `NCT01251861`, and verifies key Level-2 XML anchors directly from `raw_sources/`. Full multi-paper audit logs and Carlisle simulations are archived in `results/audit_*.json`.
- `results/verified_findings.json`: Machine-readable verified summary generated by `code/reproduce_all.py`.

## AI Disclosure

This open-science audit was conducted by Ricardo Pinho with AI assistance for automated full-text XML screening, statistical recomputation, and independent cross-lab blind refereeing (Anthropic Claude Opus 5.6 and OpenAI Codex GPT-6.3 Astra). Both Level-3 XML tables and core Level-2 XML/JSON anchors are verified programmatically by `code/reproduce_all.py`, and all detailed multi-paper recomputations and Carlisle simulations are archived in `results/audit_*.json`.
