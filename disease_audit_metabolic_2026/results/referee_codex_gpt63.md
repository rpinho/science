# Independent adversarial statistical referee report

I checked all 30 candidates against the original JATS XML, verified their DOI mappings, and independently recomputed the numerical discrepancies using Python.

**Adjudication standard.** ACCEPT requires a demonstrable published reporting inconsistency. REJECT includes plausible statistical explanations, unresolved denominator assumptions, and duplicate detections of the identical passage. Confidence-interval discrepancies were tested against the displayed rounding precision. F-test probabilities were calculated using the upper tail of the F distribution.

| ID | PMCID | DOI | Verdict | Primary/Secondary | Recomputed Math & 1-sentence justification |
|---|---|---|---|---|---|
| M01 | PMC12491879 | 10.3389/fphar.2025.1613610 | **REJECT** | PRIMARY | 2.21 > 2.10 by 0.11, but the Bayesian MCMC analysis does not specify its posterior point summary, and a sufficiently skewed posterior can have a mean outside its central credible interval. |
| M02 | PMC11611961 | 10.1007/s11892-024-01556-0 | **ACCEPT** | SECONDARY | 1.07 < 1.13 by 0.06, and [Doleman et al.](https://pubmed.ncbi.nlm.nih.gov/27343117/) actually report obesity DFS RR 1.07 [1.01, 1.13], confirming that the review substituted the underweight interval. |
| M03 | PMC11907515 | 10.1177/14791641251322909 | **ACCEPT** | PRIMARY | Five-year incidence ratio 0.65/0.89 ≈ 0.730 corroborates RR 0.728, whereas the entire reported CI [1.422, 1.717] lies in the opposite direction. |
| M04 | PMC10814593 | 10.3390/diseases12010014 | **REJECT** | PRIMARY | Reordering the endpoints gives [0.6, 5.1], containing 1.8 and the null, with the implied log-symmetric lower bound 1.8²/5.1 = 0.635 rounding to 0.6, so only endpoint ordering is defective. |
| M05 | PMC12361273 | 10.1007/s00125-025-06466-8 | **ACCEPT** | PRIMARY | Table 3 gives β = −0.031 and SE = 0.016, yielding exp(β ± 1.96SE) = [0.9395, 1.0004], incompatible with the printed lower bound 0.989. |
| M06 | PMC11815600 | 10.1111/liv.16106 | **ACCEPT** | SECONDARY | √(12.84 × 23.90) = 17.518, and [Kim et al.](https://pubmed.ncbi.nlm.nih.gov/36190732/) confirm HR 17.52, establishing that the review dropped the leading digit. |
| M07 | PMC11270814 | 10.1186/s13098-024-01412-x | **ACCEPT** | SECONDARY | Even sorted, [0.19, 0.83] excludes HR 1.00, whereas the [original SAVOR-TIMI 53 analysis](https://pubmed.ncbi.nlm.nih.gov/26358285/) reports [0.83, 1.19]. |
| M08 | PMC11576767 | 10.1007/s11096-024-01779-x | **ACCEPT** | PRIMARY | Abstract OR 4.26 exceeds 3.81 by 0.45, with a minimum discrepancy of 0.44 after rounding, and Table 3 independently confirms the printed pairing. |
| M09 | PMC11576767 | 10.1007/s11096-024-01779-x | **ACCEPT** | PRIMARY | OR 3.27 falls 0.13 below 3.40, and √(3.40 × 5.33) = 4.257 strongly suggests displacement of the nausea interval. |
| M10 | PMC11576767 | 10.1007/s11096-024-01779-x | **ACCEPT** | PRIMARY | Results text independently prints 4.26 > 3.81 by 0.45, confirming a second published occurrence of M08's underlying error. |
| M11 | PMC11420520 | 10.3389/fphar.2024.1457363 | **ACCEPT** | PRIMARY | 2.01 > 1.78 by 0.23, and Table 3 gives radiation [1.69, 2.39] while assigning the prose interval [0.97, 1.78] to diabetes. |
| M12 | PMC11668108 | 10.1186/s13195-024-01645-y | **ACCEPT** | PRIMARY | RR 0.45 < 0.67 by 0.22, and the frequentist network interval has geometric midpoint √(0.67 × 3.12) = 1.446, incompatible with the stated estimate. |
| M13 | PMC10880452 | 10.3389/fphar.2024.1349069 | **ACCEPT** | SECONDARY | HR 0.98 exceeds both 0.74 and 0.73, and the [cited primary paper](https://www.thelancet.com/article/S266660652300010X/pdf) contains the same inconsistency, establishing propagation of an existing reporting error. |
| M14 | PMC11344929 | 10.1186/s12933-024-02393-x | **ACCEPT** | PRIMARY | Even reordered, [0.659, 0.75] excludes OR 0.222, whereas 0.222²/0.659 = 0.07479 suggests a missing zero in the lower endpoint. |
| M15 | PMC11642503 | 10.4103/ijem.ijem_45_24 | **ACCEPT** | PRIMARY | 28.04 exceeds 1.75 by 26.29, and the reported CI excludes unity despite p = 0.92, establishing multiple internal contradictions. |
| M16 | PMC11642503 | 10.4103/ijem.ijem_45_24 | **REJECT** | PRIMARY | 28.04 − 1.75 = 26.29, but this is the identical XML sentence and numerical occurrence as M15 captured by a second detection rule. |
| M17 | PMC11478413 | 10.3390/nu16193309 | **ACCEPT** | PRIMARY | F(7,214) = 0.3678 gives p = 0.920248, with rounding range [0.920220, 0.920275], decisively contradicting reported p = 0.0489. |
| M18 | PMC12310450 | 10.3389/fendo.2025.1593134 | **ACCEPT** | PRIMARY | The printed bounds are reversed and even [3.46, 3.74] excludes OR 3.08, whose implied log-symmetric lower endpoint is 3.08²/3.46 = 2.742. |
| M19 | PMC12502889 | 10.5694/mja2.70026 | **ACCEPT** | PRIMARY | Reconstructing the unadjusted RR gives (1687/5162)/(2052/12848) = 2.0462 with approximate CI [1.9353, 2.1635], confirming the interval and contradicting 2.20. |
| M20 | PMC12220626 | 10.1186/s12889-025-23549-8 | **REJECT** | PRIMARY | 20 × 13.08 = 261.6 is impossible for complete integer totals, but the statistical methods explicitly report multiple imputation, invalidating the required GRIM assumption. |
| M21 | PMC12220626 | 10.1186/s12889-025-23549-8 | **REJECT** | PRIMARY | 20 × 16.08 = 321.6 is noninteger, but the same documented multiple-imputation procedure permits fractional pooled means despite complete participant retention. |
| M22 | PMC12531717 | 10.1111/obr.13961 | **ACCEPT** | SECONDARY | 3.27 < 3.40 by 0.13, and reference 15 is the M09 publication, confirming propagation of its erroneous estimate–interval pairing into another article. |
| M23 | PMC11964988 | 10.1111/dom.16253 | **ACCEPT** | PRIMARY | The observed counts give OR = (30 × 79)/(128 × 4) = 4.629 with CI approximately [1.6, 13.6], matching Table 2 and demonstrating the missing leading digit in prose. |
| M24 | PMC12306345 | 10.1136/bmjdrc-2025-004902 | **ACCEPT** | PRIMARY | 0.90 falls 0.05 below the table's lower bound 0.95, while both the abstract and corresponding results explicitly give AHR 0.90 [0.85, 0.95]. |
| M25 | PMC11962008 | 10.3389/fspor.2025.1520068 | **ACCEPT** | PRIMARY | F(1,38) = 3.66 gives p = 0.063291 [0.063119, 0.063463], although F(2,38) reproduces p = 0.035187, suggesting a degrees-of-freedom reporting error. |
| M26 | PMC11140277 | 10.2196/55483 | **REJECT** | PRIMARY | Although 22 × 12.71 = 279.62 is noninteger, 14 valid integer PHQ-9 scores can simultaneously produce mean 12.7143 and sample SD 3.6040, and baseline item completeness is unestablished. |
| M27 | PMC12673463 | 10.1111/dom.70181 | **ACCEPT** | PRIMARY | 29 + 19 = 48 > 44, with 29/48 = 60.4% and 19/48 = 39.6%, and all eight reconstructed denominators match Table 2's headers exactly. |
| M28 | PMC12673463 | 10.1111/dom.70181 | **ACCEPT** | PRIMARY | 21 + 31 = 52 > 49, with 21/52 = 40.4% and 31/52 = 59.6%, and all eight reconstructed denominators reciprocally match Table 1's headers. |
| M29 | PMC11344960 | 10.1177/26350106241262720 | **ACCEPT** | PRIMARY | F(1,88) = 2.42 gives p = 0.123384 [0.123003, 0.123767], decisively contradicting p < 0.01 regardless of the XML's superscript formatting. |
| M30 | PMC11658951 | 10.1017/jns.2024.68 | **ACCEPT** | PRIMARY | AOR 0.56 exceeds 0.38 by 0.18, and the GEE interval's geometric midpoint is 0.0872, with the identical incompatible pairing repeated in the abstract and results. |

## Critical referee findings

**The GRIM evidence requires revision.** The packet emphasizes 100% participant retention for M20–M21 while omitting the following sentence from the original statistical methods:

> To minimize potential bias, an intention-to-treat (ITT) analysis was implemented, and missing data were handled using multiple imputation techniques.

This directly undermines the integer-sum assumption. I also constructed valid integer-score counterexamples reproducing all three flagged means and sample standard deviations at alternative denominators.

| ID | Alternative n | Integer sum | Sum of squares | Recomputed mean | Recomputed SD |
|---|---:|---:|---:|---:|---:|
| M20 | 12 | 157 | 2,069 | 13.0833 | 1.1645 |
| M21 | 12 | 193 | 3,133 | 16.0833 | 1.6214 |
| M26 | 14 | 178 | 2,432 | 12.7143 | 3.6040 |

These counterexamples establish mathematical feasibility under missingness. They do not establish the authors' actual denominators.

**The three F-test discrepancies are genuine as printed.** M25 requires particularly careful wording because changing the numerator degrees of freedom to two reproduces the reported significance. The publication contains an inconsistent statistical triplet, but the underlying substantive decision remains uncertain.

**The candidate count overstates independence.** M08/M10 repeat one result, M15/M16 are duplicate detections of one passage, M09/M22 represent cross-publication propagation, and M27/M28 arise from one reciprocal header transposition.

**M01 remains unresolved.** The numerical discrepancy is suspicious, but the Bayesian reporting convention is insufficiently specified to establish mathematical impossibility. I could verify the article text but could not independently inspect the numerical cells of its graphical Figure 6.

## Summary

| Classification | ACCEPT | REJECT | Total |
|---|---:|---:|---:|
| PRIMARY | 19 | 6 | 25 |
| SECONDARY | 5 | 0 | 5 |
| **Total** | **24** | **6** | **30** |

**ACCEPT: 24/30 (80%)**  
**REJECT: 6/30 (20%)**

Rejected items are M01, M04, M16, M20, M21 and M26.

The retained findings provide substantial evidence of published reporting inconsistencies. The submitted audit requires removal of unsupported candidates, deduplication, and separation of statistical reporting contradictions from demonstrated errors in the underlying analyses.

OVERALL_VERDICT: REVISE