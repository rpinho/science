## Round-1 resolution

**All six exclusions and both additional deduplication issues are resolved.** I independently checked all 22 findings against the source XML, including article identifiers, statistical context, table alignment and attribution.

| Round-1 issue | Status | Verification |
|---|---|---|
| M01 | RESOLVED | Bayesian MCMC finding excluded. |
| M04 | RESOLVED | Reversed-only CI excluded. |
| M16 | RESOLVED | Duplicate of M15 removed, with one occurrence retained as V08. |
| M20, M21 | RESOLVED | Both imputation-sensitive GRIM findings excluded. |
| M26 | RESOLVED | Ambiguous GRIM finding excluded. |
| M08/M10 | RESOLVED | Repeated nausea finding consolidated into V03. |
| M27/M28 | RESOLVED | Reciprocal sample-size discrepancy consolidated into V15. |
| Primary/Secondary separation | RESOLVED | 17 primary and 5 secondary findings across 21 unique DOIs. |

**Metadata discrepancy:** The packet incorrectly claims zero corrected articles. V10 has an [affiliation correction](https://www.frontiersin.org/journals/endocrinology/articles/10.3389/fendo.2025.1683829/full), and V11 has a [figure-axis correction](https://www.mja.com.au/journal/2026/224/3/erratum). Neither addresses the statistical finding. The packet header requires amendment.

## Independent statistical verification

ACCEPT confirms a published reporting inconsistency. It does not establish which underlying numerical value is correct or imply research misconduct.

| ID | PMCID | DOI | Verdict (ACCEPT/REJECT) | Attribution | Recomputed Math & 1-sentence justification |
|---|---|---|---|---|---|
| V01 | PMC11907515 | 10.1177/14791641251322909 | ACCEPT | PRIMARY | 0.728 < 1.422, while 0.65/0.89 = 0.7303 supports the reported RR and contradicts the direction of its entire CI. |
| V02 | PMC12361273 | 10.1007/s00125-025-06466-8 | ACCEPT | PRIMARY | exp(−0.031 ± 1.96×0.016) = [0.9395, 1.0004], confirming the inconsistency of OR 0.969 with the printed lower bound 0.989. |
| V03 | PMC11576767 | 10.1007/s11096-024-01779-x | ACCEPT | PRIMARY | Nausea OR 4.26 exceeds 3.81 by 0.45, consistently reproduced in the abstract, Results and Table 3. |
| V04 | PMC11576767 | 10.1007/s11096-024-01779-x | ACCEPT | PRIMARY | Discontinuation OR 3.27 < 3.40, and √(3.40×5.33) = 4.257 strongly suggests displacement of the nausea interval. |
| V05 | PMC11420520 | 10.3389/fphar.2024.1457363 | ACCEPT | PRIMARY | Radiation OR 2.01 > 1.78, with Table 3 independently assigning [1.69, 2.39] to radiation and [0.97, 1.78] to diabetes. |
| V06 | PMC11668108 | 10.1186/s13195-024-01645-y | ACCEPT | PRIMARY | RR 0.45 < 0.67, whereas the geometric midpoint is 1.4458, and the Methods explicitly specify frequentist network meta-analysis. |
| V07 | PMC11344929 | 10.1186/s12933-024-02393-x | ACCEPT | PRIMARY | Reordering gives [0.659, 0.750], still excluding 0.222, while 0.222²/0.659 = 0.0748 suggests a missing zero. |
| V08 | PMC11642503 | 10.4103/ijem.ijem_45_24 | ACCEPT | PRIMARY | OR 28.04 > 1.75 by 26.29, and the reported p = 0.92 also conflicts with an interval entirely above unity. |
| V09 | PMC11478413 | 10.3390/nu16193309 | ACCEPT | PRIMARY | F(7,214) = 0.3678 gives upper-tail p = 0.920248 versus reported 0.0489, reversing significance at α = 0.05. |
| V10 | PMC12310450 | 10.3389/fendo.2025.1593134 | ACCEPT | PRIMARY | The reversed interval becomes [3.46, 3.74], which still excludes OR 3.08 by 0.38. |
| V11 | PMC12502889 | 10.5694/mja2.70026 | ACCEPT | PRIMARY | Printed RR 2.20 > 2.16, while the underlying counts yield (1687/5162)/(2052/12848) = 2.0462 with CI [1.9353, 2.1635]. |
| V12 | PMC11964988 | 10.1111/dom.16253 | ACCEPT | PRIMARY | (30×79)/(128×4) = 4.6289 with Wald CI [1.5715, 13.6350] and p = 0.005435, corroborating Table 2 and exposing the prose upper-bound error. |
| V13 | PMC12306345 | 10.1136/bmjdrc-2025-004902 | ACCEPT | PRIMARY | Table 1 gives 0.90 < 0.95, whereas the abstract and Results consistently report the compatible interval [0.85, 0.95]. |
| V14 | PMC11962008 | 10.3389/fspor.2025.1520068 | ACCEPT | PRIMARY | F(1,38) = 3.66 gives p = 0.063291 versus reported 0.035, although F(2,38) gives 0.035187 and suggests a possible degrees-of-freedom error. |
| V15 | PMC12673463 | 10.1111/dom.70181 | ACCEPT | PRIMARY | 29 + 19 = 48 > 44, and independently recomputed sex and age-category totals reproduce the reciprocal eight-column header swap in both tables. |
| V16 | PMC11344960 | 10.1177/26350106241262720 | ACCEPT | PRIMARY | F(1,88) = 2.42 gives p = 0.123384, incompatible with both reported p < 0.01 and the stated significant association. |
| V17 | PMC11658951 | 10.1017/jns.2024.68 | ACCEPT | PRIMARY | AOR 0.56 exceeds 0.38 by 0.18, with the identical incompatible interval appearing in Table 5, the abstract and Results. |
| V18 | PMC11611961 | 10.1007/s11892-024-01556-0 | ACCEPT | SECONDARY | RR 1.07 < 1.13, and [Doleman et al.](https://pubmed.ncbi.nlm.nih.gov/27343117/) report obesity DFS CI [1.01, 1.13] and underweight DFS CI [1.13, 1.43], confirming substitution. |
| V19 | PMC11815600 | 10.1111/liv.16106 | ACCEPT | SECONDARY | HR 7.52 < 12.84, while √(12.84×23.90) = 17.5179 and [Kim et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC9530967/) report 17.52. |
| V20 | PMC11270814 | 10.1186/s13098-024-01412-x | ACCEPT | SECONDARY | Reordering gives [0.19, 0.83], excluding HR 1.00, while [Mosenzon et al.](https://pubmed.ncbi.nlm.nih.gov/26358285/) report [0.83, 1.19]. |
| V21 | PMC10880452 | 10.3389/fphar.2024.1349069 | ACCEPT | SECONDARY | HR 0.98 exceeds both 0.74 and 0.73, and [Sharma et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC10166999/) contain the same malformed interval, confirming propagation. |
| V22 | PMC12531717 | 10.1111/obr.13961 | ACCEPT | SECONDARY | OR 3.27 < 3.40, with XML reference 15 explicitly identifying PMC11576767, confirming propagation of V04. |

## Final assessment

The statistical findings survive adversarial verification. All three F-test discrepancies remain decision errors under ordinary rounding tolerance. All four inverted intervals remain incompatible with their estimates after endpoint reordering.

V22 is a separately documented publication occurrence of V04, so the 22 findings should not be interpreted as 22 independent underlying errors. The proposed numerical repairs remain inferential wherever direct corroboration is unavailable.

The incorrect correction-status summary requires a metadata amendment but does not invalidate the retained statistical findings.

| Attribution | ACCEPT | REJECT | Total |
|---|---:|---:|---:|
| PRIMARY | 17 | 0 | 17 |
| SECONDARY | 5 | 0 | 5 |
| **Total** | **22** | **0** | **22** |

**ACCEPT: 22**  
**REJECT: 0**

OVERALL_VERDICT: ACCEPT