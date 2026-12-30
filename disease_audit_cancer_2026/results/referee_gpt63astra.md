# Independent CLEAN_ROOM Statistical Referee Report

**Scope:** CANCER-01 through CANCER-12  
**Evidence:** `results/verified_findings.json` and the 12 corresponding raw JATS XML articles  
**Disposition:** 12 genuine reporting discrepancies, zero false positives, one impact downgrade.

## 1. Audit methodology

I independently parsed each original XML file, extracted its article-level DOI and PMCID, located the disputed passages and table cells, inspected the relevant headers, captions, footnotes and statistical methods, and recomputed the numerical discrepancies.

I did not use the project's verification scripts or previously generated audit reports.

All 12 PMCIDs match exactly. All 12 DOIs match after case normalization. Six DOI strings in the JSON differ in capitalization from their XML originals. The table below preserves the original XML capitalization.

All 19 `xml_checks` strings were verified in the parsed XML text. Seventeen are literal raw-file substrings. Two CANCER-01 strings span inline XML formatting tags.

### Impact classification

| Level | Definition | Findings |
|---|---|---:|
| 0 | False positive or reject | 0 |
| 1 | Cosmetic or reporting typo | 11 |
| 2 | Methodological or core endpoint reporting error | 1 |
| 3 | Demonstrably conclusion-changing | 0 |

## 2. Verification table

Quoted numerical entries reproduce the XML text verbatim. Table locations and column descriptions provide context separately.

| ID | Verified PMCID and DOI | Verbatim XML evidence | Independent arithmetic and contextual verification | Level |
|---|---|---|---|---|
| **CANCER-01** | [PMC11404760](raw_sources/PMC11404760.xml)<br>`10.1200/JCO.23.02771` | Abstract `94% (95% CI, 84 to 89)` and `hazard ratio, 0.12; 95% CI, 0.14 to 1.13; P = .03`<br>Results `59% (95% CI, 66 to 76; Fig 2A)` and `HR, 0.10 [95% CI, 0.01 to 0.96]; P = .046; Fig 3B`<br>Table A2 `11 (12)` | 94 > 89, 0.12 < 0.14, and 59 < 66. Abstract and Results disagree on the HR, CI and P value. Consolidation VGPR is 11/62 = 17.74%. Kaplan–Meier and Cox methods provide no explanation for these interval discrepancies. | **2 ✓** |
| **CANCER-02** | [PMC13099413](raw_sources/PMC13099413.xml)<br>`10.1038/s41591-026-04277-x` | Par12 `absolute difference of 0.04% (95% CI 2.3%, 2.4%)`<br>Table 2 `(−2.3, 2.4)` | The observed difference is +0.04153 percentage points. Independent Wald calculation gives [−2.3017, 2.3848]. Table 2 confirms the missing minus sign. Its footnote explicitly specifies a two-sided PPV test. | **1 ↓** |
| **CANCER-03** | [PMC11333283](raw_sources/PMC11333283.xml)<br>`10.1038/s41591-024-03050-2` | Table 3, lymphopenia, IsaRd any grade `38 (280)` | 38/135 = 28.15%. Caption specifies worst grade by patient, and the header specifies patients (%). Repeated adverse events cannot explain 280%. | **1 ✓** |
| **CANCER-04** | [PMC11405286](raw_sources/PMC11405286.xml)<br>`10.1038/s41591-024-03195-0` | Table 1, discovery cohort, Other cancer `1,703 (20%)` | 1,703/4,141 = 41.13%. Ten cancer-type counts total 5,143, exceeding N by 1,002. The footnote confirms number (%). The percentage discrepancy is definitive. Exclusivity requires qualification. | **1 ✓** |
| **CANCER-05** | [PMC12834270](raw_sources/PMC12834270.xml)<br>`10.1200/JCO-25-02558` | Table 2, Model 2, European/NAC univariable stage IIIA `3.51 (2.30 to 3.35)` | 3.51 > 3.35. The corresponding Model 1 entry reads `3.51 (2.30 to 5.35)`. The log-rank trend footnote concerns significance testing and cannot explain the malformed interval. | **1 ✓** |
| **CANCER-06** | [PMC13781445](raw_sources/PMC13781445.xml)<br>`10.7554/eLife.94480` | Table 4, multivariate OS, `CA125≥35` and `1.480 (0.942–1.326)` with `0.089` | 1.480 > 1.326. Log-symmetric reconstruction gives 1.480²/0.942 = 2.32527. The implied two-sided P ≈ 0.08898 independently corroborates the printed 0.089. | **1 ✓** |
| **CANCER-07** | [PMC12058371](raw_sources/PMC12058371.xml)<br>`10.1200/JCO.24.00405` | Table 1, Surgery `609 (68.1)` and `285 (31.9)`<br>Regrowth `349 (68.3)` and `162 (31.7)` | Surgery 609 + 285 = 894 > 893. Regrowth 349 + 162 = 511 > 508. Percentages reproduce using 894 and 511. Surgery ypN also sums to 894. Missing observations cannot explain these excesses. | **1 ✓** |
| **CANCER-08** | [PMC11191044](raw_sources/PMC11191044.xml)<br>`10.1200/JCO.23.01386` | Table 1, BC Event treatment periods `101 (40.1)`, `110 (34.5)`, `41 (16.3)` | Counts total 252 exactly. Percentages total 90.9%. The middle entry should be 110/252 = 43.65%, rounding to 43.7%. The adjacent total-column percentage is 34.5%. | **1 ✓** |
| **CANCER-09** | [PMC12981536](raw_sources/PMC12981536.xml)<br>`10.1016/j.annonc.2025.09.140` | Table 1, EGFR Gender, Female `980 (60.9)` and Male `630 (30.1)` | 980 + 630 = 1,610. Male percentage is 630/1,610 = 39.13%. Printed percentages total 91.0%. The subsequent Unknown row belongs to smoking status. | **1 ✓** |
| **CANCER-10** | [PMC13190242](raw_sources/PMC13190242.xml)<br>`10.1038/s41591-026-04304-x` | Table 1, training immunofixation `7 (1%)`, `236 (6%)`, `723 (70%)`, `62 (6%)`, `10 (1%)` | IgA 236/1,031 = 22.89%. Printed percentages total 84%. Counts total 1,038, exceeding N by seven. Biclonal overlap remains possible, but cannot explain the IgA percentage. | **1 ✓** |
| **CANCER-11** | [PMC12136030](raw_sources/PMC12136030.xml)<br>`10.1126/sciadv.adt5708` | Table 1, non-trial KPS `123 (17.8%)`, `342 (49.4%)`, `277 (32.8%)`<br>Development KPS `154 (14.8%)`, `606 (38.2%)`, `282 (27.1%)` | Non-trial counts total 742 > 692. Both 692 − 123 − 342 and 282 − 55 give 227. Development 606/1,042 = 58.16%. Printed percentages total 80.1%. Unknown is explicitly included. | **1 ✓** |
| **CANCER-12** | [PMC13557492](raw_sources/PMC13557492.xml)<br>`10.1200/JCO-25-02508` | Table A2, mFFX age `142 (84.5)` and `40 (15.5)` | 142 + 40 = 182 > 168. 40/168 = 23.81%. The implied older count is 26, giving 15.48%. Table A1 independently supports 53 − 27 = 26. | **1 ✓** |

## 3. Adversarial objections and downgrades

### CANCER-01 — Retain Level 2

The evidence is stronger than the submitted finding suggests. The XML contains an additional malformed interval in both the abstract and Results.

> The 70-month overall survival was 92% (95% CI, 82 to 89).

The Results likewise report:

> The 70-month OS rate was 92% (95% CI, 82 to 89; Fig 3C).

This establishes a fourth distinct point-estimate/interval incompatibility.

| Endpoint | Estimate | Reported 95% CI | Violation |
|---|---:|---:|---|
| Time to progression | 94% | 84–89% | 5 percentage points above upper bound |
| SLiM progression HR | 0.12 | 0.14–1.13 | 0.02 below lower bound |
| Time to biochemical progression | 59% | 66–76% | 7 percentage points below lower bound |
| Overall survival | 92% | 82–89% | 3 percentage points above upper bound |

Two qualifications apply.

- The crude progression proportion of 5/90 = 5.56% cannot independently reconstruct a censored Kaplan–Meier estimate. The Results and Figure 3 caption specifically identify the 94% estimate as TTP. PFS has a separate definition incorporating death.
- A CI crossing unity alongside P = .03 is not independently decisive without establishing identical tests and sidedness. The point estimate falling below its own lower bound and the conflicting Results estimate remain sufficient evidence.

The primary endpoint was post-transplant undetectable measurable residual disease. The verified discrepancies materially compromise reporting of important survival outcomes, supporting Level 2. The XML does not establish that the primary conclusion reverses.

### CANCER-02 — Downgrade Level 2 → Level 1

This is a genuine sign omission with an internally documented correction.

Table 2 supplies the underlying counts:

\[
100\left(\frac{228}{1723}-\frac{198}{1501}\right)
=0.04153
\]

Using the independent-proportions Wald calculation described by the authors gives:

\[
95\%\ \mathrm{CI}=[-2.3017,\ 2.3848]
\]

The table correctly displays `(−2.3, 2.4)`.

The statistical methods explicitly distinguish the two-sided PPV test from the one-sided noninferiority tests for cancer detection and recall rates. PPV is secondary, and the narrative correctly describes the strategies as similar.

The isolated prose error therefore warrants Level 1.

**Additional observation:** The conventional two-sided independent-proportions z-test produces P ≈ .972, whereas Table 2 prints P = .500. This merits separate investigation and does not invalidate the verified sign omission.

### CANCER-04 — Retain Level 1, narrow the claim

The percentage error is conclusive. The claim of **1,002 phantom patients** exceeds the available evidence.

The table footnote refers readers to Supplementary Table 1 for the complete cancer-type classification. The inspected XML does not expressly establish mutual exclusivity across every displayed cancer-type row.

Furthermore, the validation cohort's cancer-type rows total 1,486 against a stated 1,426, independently demonstrating that the additive interpretation requires caution.

The proposed remainder of 701 is mathematically correct **conditional on mutually exclusive and exhaustive categories**. It should not be represented as a confirmed patient count.

### CANCER-05 and CANCER-06 — Retain Level 1

Both are genuine inconsistencies under the reported conventional Cox regression framework.

| Finding | Log-symmetric implied upper bound | Corroboration |
|---|---:|---|
| CANCER-05 | 3.51²/2.30 = 5.3566 | Corresponding Model 1 upper bound is 5.35 |
| CANCER-06 | 1.480²/0.942 = 2.3253 | Reconstructed P ≈ .08898 matches .089 |

These reconstructions strongly support transcription errors. Exact original unrounded limits cannot be recovered conclusively from rounded published values.

### CANCER-07 — Retain Level 1

The abstract and Results independently confirm the stated cohort sizes of 893 and 508. Table 2 also accounts for 1,194 + 207 = 1,401 participants, consistent with 893 + 508.

The Table 1 discrepancy is genuine. The available evidence cannot identify whether outdated subgroup counts or another reporting mistake produced it.

### CANCER-08 — Retain Level 1, qualify causation

The incorrect 34.5% exactly matches the adjacent total-column percentage after rounding. A copy-paste mistake is plausible, although the XML establishes only the numerical error.

### CANCER-10 — Retain Level 1, qualify overlap

The seven excess observations exactly equal the reported biclonal count.

\[
236+723+62+10=1,031
\]

Biclonal patients could conceivably have been counted concurrently within the other immunofixation categories. No footnote resolves that possibility.

The IgA percentage remains independently erroneous under either interpretation. Retain the finding and describe the count excess as an unresolved secondary inconsistency.

### CANCER-11 and CANCER-12 — Retain Level 1

Both proposed count corrections have independent internal support.

| Finding | First reconstruction | Independent cross-check |
|---|---|---|
| CANCER-11 | 692 − 123 − 342 = **227** | 282 − 55 = **227** |
| CANCER-12 | 168 − 142 = **26** | 53 − 27 = **26** |

Neither article provides evidence that the erroneous displayed counts propagated into its underlying statistical analysis.

## 4. Evidence-integrity observations

The following metadata improvements are warranted before publication of the audit.

- **DOI capitalization:** Preserve `JCO` and `eLife` as represented in the original XML for CANCER-01, 05, 06, 07, 08 and 12.
- **Verbatim quotation:** The JSON `exact_quote` fields combine source text, editorial labels and reconstructed table layouts. The underlying numerical evidence is verified, although those composite fields are not literal contiguous XML quotations.
- **CI terminology:** The interval discrepancies are incompatible with the conventional estimation methods reported in these articles. Point-estimate containment is not a universal mathematical requirement for every conceivable confidence-interval construction.
- **Impact attribution:** None of the 12 findings independently establishes corrupted patient-level data, invalid underlying analyses, research misconduct or reversal of a study's main conclusion.

## 5. Final adjudication

| Criterion | Result |
|---|---:|
| Articles independently inspected | 12/12 |
| Correct article identities | 12/12 |
| XML evidence checks reproduced | 19/19 |
| Genuine numerical reporting discrepancies | 12/12 |
| False-positive findings | **0** |
| Impact downgrades | **1** |
| Findings requiring narrower subsidiary claims | CANCER-01, 04, 08, 10 |
| Demonstrably conclusion-changing findings | 0 |

**All twelve findings survive independent adversarial review.** Acceptance applies to the existence of each reporting discrepancy, subject to the impact downgrade and evidentiary qualifications above.

VERDICT: ACCEPT