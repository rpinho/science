# CLEAN_ROOM referee report

**7 CONFIRM · 6 CAVEAT · 1 REJECT**

I independently parsed all 14 gzipped JATS files. Every PMCID, DOI, journal, title, XML byte count and SHA-256 checksum matches the supplied record. All targeted numerical passages are present, although several JSON quotations combine separate passages or reconstruct table cells.

Recalculations used R’s standalone mathematical library. The p-value bounds below encompass both rounding and truncation of the printed statistic.

## 1. Test-statistic inconsistencies

### BR-01 — REJECT

*Scientific Reports* · [10.1038/s41598-026-40244-9](https://doi.org/10.1038/s41598-026-40244-9)

- XML Results: `stress (F(2, 162) = 2.162, p = 0.026)`
- Recomputed **p = .118404** [.118289–.118462].
- **Decisive counterevidence:** Table 2 reports the same interaction as F = 3.240, giving p = .041716. Methods explicitly determine significance using median p-values across five imputations.

The conflicting F statistics warrant correction. The proposed false-significance accusation is unsupported.

### BR-02 — CAVEAT

*Molecular Psychiatry* · [10.1038/s41380-025-03382-6](https://doi.org/10.1038/s41380-025-03382-6)

| XML statistic | Printed p | Recomputed p | Rounding/truncation bounds |
|---|---:|---:|---:|
| t(69) = 9.693 | .490 | 1.660×10⁻¹⁴ | 1.653–1.664×10⁻¹⁴ |
| χ²(10) = 7.527 | .023 | .674930 | .674833–.674979 |
| χ²(9) = 12.281 | .002 | .197927 | .197874–.197954 |
| t(47) = −2.2827 | .001 | .027016 | .027010–.027020 |

All four printed pairings fail. However, using two contrast degrees of freedom reproduces both χ² probabilities (.02320 and .00215). A hypothetical t = .693 gives p = .49064. The last comparison remains significant at .05.

Four reporting inconsistencies are established. Four erroneous inferential decisions are not.

### BR-03 — CAVEAT

*Child and Adolescent Psychiatry and Mental Health* · [10.1186/s13034-026-01098-1](https://doi.org/10.1186/s13034-026-01098-1)

- XML: `TAS-20, F (1, 74) = 0.22, p = .002, d= 0.58`
- Recomputed **p = .640419** [.632938–.644237].
- F = 10.22 gives p = .002044. Table 3 independently reports completer p = .002 and d = .58, alongside an imputed ITT result of p = .002.

Probable dropped leading digit. The neighboring malformed `F (1, 72) = 0.6.79` reinforces transcription concerns. The efficacy reversal is unproven.

### BR-04 — CAVEAT

*Women's Health* · [10.1177/17455057261499422](https://doi.org/10.1177/17455057261499422)

- XML: `F (1, 41.89) = 2.30, p = 0.011`
- Recomputed **p = .136885** [.136055–.137302], matching the preceding condition main-effect p = .137.
- **Table 3 independently supports the interaction:** t = 2.67, equivalent F = 7.1289, giving p = .01075.

The wrong F statistic was likely inserted into the narrative. The interaction itself has corroborating evidence. FDR adjustment cannot explain the printed pairing.

## 2. Hazard and odds ratios

| Case | Verified journal and DOI | XML evidence and independent finding | Verdict |
|---|---|---|---|
| **BR-05** | Alzheimer's & Dementia · [10.1002/alz.71590](https://doi.org/10.1002/alz.71590) | `EPA: HT: HR = 1.01, 95% CI = 0.53–0.92, p = 0.99` — HR exceeds the upper bound. The interval excludes unity despite p = .99. Its geometric midpoint is .698. The intended interval remains unresolved. | **CONFIRM** |
| **BR-06** | Alzheimer's & Dementia · [10.1002/alz.71618](https://doi.org/10.1002/alz.71618) | `renal failure (aHR 1.38, 95% CI 1.52 to 1.73)` — duplicates the preceding diabetes interval. [Original cohort, Table 3](https://alz-journals.onlinelibrary.wiley.com/doi/full/10.1002/alz.12251) establishes the correct renal interval as **1.08–1.78**. | **CONFIRM** |
| **BR-07** | BMC Psychiatry · [10.1186/s12888-026-08425-y](https://doi.org/10.1186/s12888-026-08425-y) | `OR = 1.003; 95% CI: 0.001–0.004` and `OR = 0.81; 95% CI: -0.385- -0.024` — exponentiation yields approximately 1.001–1.004 and .680–.976. **Table 7 correctly reports iron as .68–.98.** Only energy remains incorrectly scaled there. | **CAVEAT** |
| **BR-08** | The British Journal of Psychiatry · [10.1192/bjp.2025.127](https://doi.org/10.1192/bjp.2025.127) | Abstract: `adjusted odds ratio 0.97, 95% CI 1.91–1.04`. Inverted and excludes .97 even after swapping bounds. Results say .96–1.04. Table 3 establishes **.91–1.04**, p = .4148, matched analysis N = 19,902. | **CONFIRM** |

Rounding cannot reconcile these discrepancies. BR-05 assumes conventional Cox confidence intervals, consistent with the reported methods.

## 3. Mutually exclusive baseline counts

| Case | Verified journal and DOI | XML Table 1 and arithmetic | Verdict |
|---|---|---|---|
| **BR-09** | JAMA Network Open · [10.1001/jamanetworkopen.2025.57241](https://doi.org/10.1001/jamanetworkopen.2025.57241) | Standard practice n = 178. `64 (36.0)` and `114 (69.0)` sum to 105%. Correct female percentage **64.0%**. Counts exhaust the denominator. | **CONFIRM** |
| **BR-10** | Psycho-Oncology · [10.1002/pon.70420](https://doi.org/10.1002/pon.70420) | EUC N = 23. `9 (39.1%)` and `23 (60.9%)` total 32. The percentage implies 14 females. Overall counts 21 + 24 = 45, while narrative 73.9% implies 34 females. | **CONFIRM** |
| **BR-11** | Journal of Thoracic Disease · [10.21037/jtd-2026-1612](https://doi.org/10.21037/jtd-2026-1612) | Both headers n = 91. Sex counts 21 + 79 and 28 + 72 each equal **100**. Race, occupation and marital status independently reproduce 100 per arm. Evident randomized-versus-completer denominator mixing. | **CONFIRM** |
| **BR-12** | The Journal of Clinical Hypertension · [10.1111/jch.70329](https://doi.org/10.1111/jch.70329) | Group I n = 25. `17 (65)` and `9 (35)` total **26**. Percentages fit 26. Dominant-side counts independently total 26. Across arms, 76 participants and 28 males conflict with narrative 75 and 27. | **CONFIRM** |

Missing observations cannot explain counts exceeding the stated denominators. These establish reporting errors without establishing fabricated participants.

## 4. GRIM feasibility

### BR-13 — CAVEAT

*BMC Anesthesiology* · [10.1186/s12871-026-03839-3](https://doi.org/10.1186/s12871-026-03839-3)

XML Table 1: `MMSE score | 25.003 ± 1.697` (C group, n = 27).

- Implied sum = 675.081.
- Combined rounding/truncation interval for integer sums = [675.0675, 675.108). No integer exists.
- Minimum feasible denominator is **286 under rounding, 251 under truncation**.

The JSON's universal n ≤ 285 assertion requires a rounding qualification. The baseline table explicitly reports descriptive means and SDs. Longitudinal mixed models do not explain this entry. Fractional scoring or undisclosed adjustment remains possible.

### BR-14 — CAVEAT

*BMC Psychiatry* · [10.1186/s12888-026-07903-7](https://doi.org/10.1186/s12888-026-07903-7)

XML Tables 1–2 reproduce both baseline entries.

| Arm | Printed mean ± SD | Feasible integer-sum interval | Result |
|---|---|---|---|
| Probiotic, n = 19 | 43.13 ± 7.14 | [819.375, 819.660) | Impossible |
| Placebo, n = 21 | 40.31 ± 12.67 | [846.405, 846.720) | Impossible |

Both post-treatment means pass ordinary rounding.

**Adversarial counterexample:** I constructed integer-valued samples reproducing both baseline means *and SDs* at n = 15 and n = 13, respectively. Undisclosed missing baseline observations could therefore explain the discrepancy. No such handling is described.

The separate IL17F statement describing 26.60 → 40.05 as a decrease is unequivocally wrong.

## Top three clinical findings

1. **BR-05 — Dementia progression.** A near-null hazard ratio and p-value paired with an apparently protective confidence interval create directly conflicting interpretations.
2. **BR-08 — Psychological therapy outcomes.** An impossible primary-outcome abstract interval, with three different lower bounds across the publication.
3. **BR-06 — Post-CABG dementia risk.** The original cohort independently establishes the review’s incorrect renal-failure confidence interval.

## Overall assessment

The collection contains substantial genuine reporting errors. Its principal weakness is conflating inconsistent printed statistics with demonstrated false clinical conclusions. BR-01 should be removed as a false-significance finding. BR-02 through BR-04 need narrower claims, and both GRIM findings require explicit assumptions.

BR-02 and BR-08 also appeared electronically in 2025, although their print publication years are 2026.

Only seven cases meet the strict, unqualified CONFIRM standard. The requested acceptance threshold is unmet.

**VERDICT: REVISE**