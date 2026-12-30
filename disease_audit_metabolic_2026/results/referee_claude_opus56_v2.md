All 22 flagged strings are now confirmed verbatim in the local XML, so none is a parsing artifact. I recomputed p-values and crude ratios by hand, not with software. "Midpoint" means √(L·U), where a ratio estimate should sit within its CI.

| ID | PMCID | DOI | Verdict | Attribution | Recomputed Math & 1-sentence justification |
|---|---|---|---|---|---|
| V01 | PMC11907515 | 10.1177/14791641251322909 | ACCEPT | PRIMARY | 0.65/0.89 = 0.730 matches the printed 0.728, which lies below its CI (1.422, 1.717); inverting the CI (0.582–0.703) still excludes it. |
| V02 | PMC12361273 | 10.1007/s00125-025-06466-8 | ACCEPT | PRIMARY | exp(−0.031 ± 1.96×0.016) = 0.940–1.000, but the paper prints 0.969 (0.989, 1.000); the 0.020 gap is too large for rounding. |
| V03 | PMC11576767 | 10.1007/s11096-024-01779-x | ACCEPT | PRIMARY | Nausea 4.26 [2.60; 3.81] has midpoint 3.15, and the estimate exceeds the upper bound in the Abstract, Results and Table 3. |
| V04 | PMC11576767 | 10.1007/s11096-024-01779-x | ACCEPT | PRIMARY | Discontinuation 3.27 [3.40; 5.33] has midpoint 4.26, which is V03's OR, so the two CIs look swapped (one probable cause, two printed errors). |
| V05 | PMC11420520 | 10.3389/fphar.2024.1457363 | ACCEPT | PRIMARY | Prose gives 2.01 (0.97–1.78), but Table 3 gives 2.01 (1.69, 2.39), midpoint 2.01; the prose CI belongs to the diabetes row. |
| V06 | PMC11668108 | 10.1186/s13195-024-01645-y | ACCEPT | PRIMARY | RR 0.45 (0.67 to 3.12) has midpoint 1.45, so the leading digit is probably wrong. |
| V07 | PMC11344929 | 10.1186/s12933-024-02393-x | ACCEPT | PRIMARY | 0.222 (0.75 to 0.659) is inverted; √(0.075×0.659) = 0.222 points to a missing zero. |
| V08 | PMC11642503 | 10.4103/ijem.ijem_45_24 | ACCEPT | PRIMARY | 28.04 (1.64, 1.75) is impossible; √(1.64×480.32) = 28.07 shows its upper bound was printed under nausea. |
| V09 | PMC11478413 | 10.3390/nu16193309 | ACCEPT | PRIMARY | F(7,214) = 0.3678 gives p ≈ 0.92, not 0.0489; the source does not show whether F or p is wrong. |
| V10 | PMC12310450 | 10.3389/fendo.2025.1593134 | ACCEPT | PRIMARY | OR 3.08 (3.74 to 3.46) is inverted; √(2.74×3.46) = 3.08, so 2.74 was probably misprinted as 3.74. |
| V11 | PMC12502889 | 10.5694/mja2.70026 | ACCEPT | PRIMARY | (1687/5162)/(2052/12848) = 2.05 = √(1.94×2.16), so the printed 2.20 (1.94–2.16) has a wrong point estimate. |
| V12 | PMC11964988 | 10.1111/dom.16253 | ACCEPT | PRIMARY | Prose gives 4.6 (1.6, 3.6), but Table 2 gives [1.6, 13.6], and 30/158 vs 4/83 gives a crude OR of 4.63; a "1" was dropped. |
| V13 | PMC12306345 | 10.1136/bmjdrc-2025-004902 | ACCEPT | PRIMARY | Table 1 gives 0.90 (0.95 to 1.00), but the Abstract, Results and Discussion give 0.90 (0.85 to 0.95). |
| V14 | PMC11962008 | 10.3389/fspor.2025.1520068 | **REJECT** | PRIMARY | F(1,38) = 3.66 gives p = .063, but the three time points imply 2 numerator df, and F(2,37) gives p = .035 as printed; this is a df misprint, not the filed decision error. |
| V15 | PMC12673463 | 10.1111/dom.70181 | ACCEPT | PRIMARY | All 8 Table 1 header n's disagree with their sex-count sums (e.g. 44 vs 48) and Table 2 shows the reverse; missing data cannot push a sum above n. |
| V16 | PMC11344960 | 10.1177/26350106241262720 | ACCEPT | PRIMARY | F(1,88) = 2.42 gives p ≈ 0.12, not < 0.01; R² = 0.27 would imply F ≈ 32.5, so F may be the misprint and non-significance is not established. |
| V17 | PMC11658951 | 10.1017/jns.2024.68 | ACCEPT | PRIMARY | AOR 0.56 (0.02, 0.38) has midpoint 0.09, and the estimate exceeds the upper bound in the Abstract, Results and Table 5. |
| V18 | PMC11611961 | 10.1007/s11892-024-01556-0 | ACCEPT | SECONDARY | DFS RR 1.07 (1.13–1.43) has midpoint 1.27, and the estimate falls below the lower bound. |
| V19 | PMC11815600 | 10.1111/liv.16106 | ACCEPT | SECONDARY | HR 7.52 (12.84–23.90) has midpoint 17.52, so a leading "1" was dropped. |
| V20 | PMC11270814 | 10.1186/s13098-024-01412-x | ACCEPT | SECONDARY | HR 1.00 (0.83–0.19) is inverted; √(0.83×1.19) = 0.99, so 1.19 was probably intended. |
| V21 | PMC10880452 | 10.3389/fphar.2024.1349069 | ACCEPT | SECONDARY | Subdistribution HR 0.98 (0.74 to 0.73) is inverted; a midpoint of 0.98 needs an upper bound near 1.30. |
| V22 | PMC12531717 | 10.1111/obr.13961 | ACCEPT | SECONDARY | OR 3.27 (3.40–5.33) repeats V04's impossible string, so it is a real printed error but not independent of V04. |

## Required revisions
1. **V14:** drop it, or refile it as a degrees-of-freedom misprint. Remove any claim that the result is actually non-significant.
2. **V16:** the source prints R² = 0.27, not R = 0.27. Describe the item as an F/p inconsistency, not a proven false positive.
3. **V01:** remove "complete directional flip", because the reciprocal CI still excludes the estimate.
4. **V03, V04 and V22:** disclose that they are linked. V03 and V04 probably come from one swap, and V22 copies V04.
5. **V22:** change the stale "M09" reference to V04.
6. **V11:** fill in the blank Section field with "Box 2".
7. **V18 and V21:** source the claims about what the cited papers reported, or remove them. The local files don't establish them.

## Not checked
- **Cited originals:** I did not open them for V18–V21, so those four rest on the reviews' printed text and the arithmetic.
- **Packet claims:** I did not check the Crossref/PubPeer results or the 3,463-article scan count.

## Counts
- **ACCEPT: 21** (16 PRIMARY, 5 SECONDARY)
- **REJECT: 1** (V14, PRIMARY)
- **Total: 22**

OVERALL_VERDICT: REVISE