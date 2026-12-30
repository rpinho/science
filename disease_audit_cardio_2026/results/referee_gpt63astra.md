# Independent statistical referee report
## 2024–2026 Heart Disease & Stroke Publication Error / Integrity Audit

**Review type:** Blind CLEAN_ROOM statistical replication  
**Review date:** December 29, 2026  
**Recommendation:** **REVISE — three papers should be excluded before release.**

## 1. Executive findings

I independently examined all 23 retained papers, all 31 flagged instances, and the 12 previously excluded instances across eight additional papers. All corresponding compressed JATS XML files were available locally.

**Every retained numerical string was located in the original XML.** I found no fabricated extraction, incorrect article attribution, or missing source document. However, three papers fail the requested zero-false-positive standard.

| Finding | Papers | Instances |
|---|---:|---:|
| Originally retained | 23 | 31 |
| Exclude because of documented available-case analysis | −1 | −6 |
| Exclude because of plausible variable-specific denominators | −1 | −2 |
| Exclude because the estimate originates from another study | −1 | −1 |
| **Recommended revised inventory** | **20** | **22** |
| Of which, conditional GRIM findings | 1 | 2 |
| **Strict inventory without any GRIM assumptions** | **19** | **20** |

The reported corpus denominator of 3,246 agrees with the number of compressed XML files present.

| Inventory | Paper rate | Wilson 95% CI |
|---|---:|---:|
| Original, 23/3,246 | 0.709% | 0.473–1.061% |
| Revised, 20/3,246 | **0.616%** | **0.399–0.950%** |
| Conservative, 19/3,246 | **0.585%** | **0.375–0.912%** |

These are proportions of papers flagged by the implemented checks. They cannot establish the prevalence of all statistical errors or research misconduct.

---

## 2. Independent verification methodology

I parsed the compressed XML directly, independently identified the relevant cells and paragraphs, and recomputed the numerical relationships. I did not consult the other referee reports in the workspace.

For ratio estimates with confidence limits \(L,U\), I calculated the expected log-scale center and reconstructed bounds:

\[
\hat{\theta}_{\mathrm{center}}=\sqrt{LU}
\]

\[
L^*=\frac{\hat{\theta}^2}{U},
\qquad
U^*=\frac{\hat{\theta}^2}{L}.
\]

These reconstructions are diagnostic under conventional log-symmetric Wald intervals. They do not establish the author's intended correction without corroborating evidence.

For GRIM, I tested whether an integer score sum \(S\) exists within the rounding interval for a reported two-decimal mean \(m\):

\[
N(m-0.005)\le S<N(m+0.005).
\]

I additionally searched alternative denominators and tested whether **both the printed mean and sample SD** could arise from bounded integer-valued observations. This is stronger than a conventional mean-only GRIM check.

For the reported test statistics, I independently calculated normal-tail probabilities and used the R mathematical library for Student's \(t\), \(F\), and chi-square distribution checks. Both retained significance mismatches are explicitly reported as Z tests.

### Verdict definitions

- **RETAIN** — the printed inconsistency survives adversarial examination.
- **REVISE** — a real discrepancy exists, but its classification or interpretation requires qualification.
- **EXCLUDE** — a credible alternative explanation or attribution problem prevents inclusion in a zero-false-positive release.

Impact ratings concern the potential consequences of misreading the printed result. They do not establish actual patient harm.

---

## 3. Paper-by-paper verification

All numerical quotations below were checked against the raw XML. Insignificant whitespace and typographical dash differences have been normalized where necessary.

### 3.1 Confidence interval contradictions and inverted bounds

| PMCID | DOI | Journal | Printed result and location | Independent recomputation | Verdict | Impact |
|---|---|---|---|---|---|---|
| [PMC12313486](https://pmc.ncbi.nlm.nih.gov/articles/PMC12313486/) | 10.3389/fendo.2025.1579836 | Frontiers in Endocrinology | Joint eGDR–genetic risk analysis, cardiovascular mortality, low genetic risk. `HR = 0.23, 95% CI: 0.26-0.33` | 0.23 < 0.26. Geometric center 0.292916. Given HR and upper limit, expected lower limit 0.160303. | **RETAIN** | Moderate |
| [PMC13576611](https://pmc.ncbi.nlm.nih.gov/articles/PMC13576611/) | 10.1111/jce.70430 | Journal of Cardiovascular Electrophysiology | Results, old versus new cryoballoon. `OR 0.665, 95% CI: 0.026–0.163` | Table 2 gives OR = 5×232/(184×97) = **0.064993**. Wald CI 0.025916–0.162992. | **RETAIN** | High |
| [PMC13621940](https://pmc.ncbi.nlm.nih.gov/articles/PMC13621940/) | 10.2147/IJGM.S637306 | International Journal of General Medicine | Table 3, gender, univariate mortality HR. `1.480 (1.66–2.055)` | 1.480 < 1.66. Reconstructed lower limit **1.065888**, yielding approximately P = 0.01923, consistent with printed 0.019. | **RETAIN** | Moderate |
| [PMC13852640](https://pmc.ncbi.nlm.nih.gov/articles/PMC13852640/) | 10.1016/j.ijcha.2026.102031 | International Journal of Cardiology: Heart & Vasculature | Review Results and Discussion, pre-existing AF. `RR 0.94, 95%CI 0.99–1.01` | 0.94 < 0.99. Geometric center 0.999950. Explicitly attributed to Walkey (2016), reference 20. | **EXCLUDE** | Moderate |
| [PMC12138801](https://pmc.ncbi.nlm.nih.gov/articles/PMC12138801/) | 10.1001/jamacardio.2025.1592 | JAMA Cardiology | Table 2, all-cause death, highest VCAM-1 tertile, adjusted HR. `1.42 (1.06-1.37)` | 1.42 > 1.37. Expected upper limit **1.902264**. Reconstructed P = 0.01875, consistent with printed .02. | **RETAIN** | Moderate |
| [PMC13390230](https://pmc.ncbi.nlm.nih.gov/articles/PMC13390230/) | 10.1186/s12872-026-05671-6 | BMC Cardiovascular Disorders | Table 1, age ≥52 years, mortality. `1.928 (1.051 to 1.603)` | 1.928 > 1.603. Geometric center **1.297980**, yielding P ≈ 0.01544, consistent with printed 0.015. | **RETAIN** | Moderate |
| [PMC11631320](https://pmc.ncbi.nlm.nih.gov/articles/PMC11631320/) | 10.1002/ehf2.14956 | ESC Heart Failure | Sensitivity analysis, HF hospitalization in improved-EF subgroup. `HR: 2.40, 95% CI: 2.78–55.44` | 2.40 < 2.78. Geometric center **12.414637**, yielding P ≈ 0.000970, consistent with printed 0.001. | **RETAIN** | High |
| [PMC13070555](https://pmc.ncbi.nlm.nih.gov/articles/PMC13070555/) | 10.1093/eschf/xvag066 | ESC Heart Failure | Results, lactate and mortality without pre-hospital SCA. `HR = 1.13, 95%CI: 1.05–0.122` | Lower bound exceeds upper bound. Expected upper limit **1.216095**, plausibly 1.22. | **REVISE** | Low-Typo |
| [PMC13195502](https://pmc.ncbi.nlm.nih.gov/articles/PMC13195502/) | 10.1093/eschf/xvag123 | ESC Heart Failure | Table 3, BMI and all-cause mortality in stroke survivors. `2.01 (1.00–1.03)` | 2.01 > 1.03. Geometric center **1.014889**. HR near 1.01 is plausible. | **RETAIN** | High |
| [PMC13477359](https://pmc.ncbi.nlm.nih.gov/articles/PMC13477359/) | 10.1161/JAHA.125.042507 | Journal of the American Heart Association | Table 3, high-bleeding-risk group, MI, PSM-adjusted HR. `0.53 (0.66–1.36)` | 0.53 < 0.66. Geometric center **0.947418**, yielding P ≈ 0.76963, consistent with printed 0.768. | **RETAIN** | High |
| [PMC13679212](https://pmc.ncbi.nlm.nih.gov/articles/PMC13679212/) | 10.1186/s12872-026-06142-8 | BMC Cardiovascular Disorders | Abstract, monthly income 10,000–25,000 PKR. `AOR = 1.292, 95% CI: 0.616–0.993` | 1.292 > 0.993. Printed interval centers on 0.782105. Table 2 and Results instead give **1.061–1.573**, centered on 1.291880. | **RETAIN** | High |

**Adversarial assessment.** None of these discrepancies can be explained by ordinary rounding at the printed precision. The source articles describe conventional regression or primary association analyses. I found no documented nonstandard interval construction that resolves the retained discrepancies.

The exception requiring removal is the narrative review, whose inconsistent estimate is expressly a quotation of another study.

### 3.2 Five decimal-drop typographical errors

All five are genuine XML-level discrepancies. Their separation from substantive CI contradictions is justified.

| PMCID | DOI | Journal | Printed result and location | Independent recomputation | Verdict | Impact |
|---|---|---|---|---|---|---|
| [PMC11474723](https://pmc.ncbi.nlm.nih.gov/articles/PMC11474723/) | 10.1136/openhrt-2024-002975 | Open Heart | Discussion, anticoagulated AF subgroup. `HR 1.68, 95% CI 159 to 1.78` | Expected lower limit 1.585618. Earlier Results explicitly print **1.59 to 1.78**. | **RETAIN** | Low-Typo |
| [PMC12170341](https://pmc.ncbi.nlm.nih.gov/articles/PMC12170341/) | 10.1038/s44161-025-00657-7 | Nature Cardiovascular Research | HF outcomes, empagliflozin versus placebo. `RR = 079, 95% CI = 0.63 to 0.98` | Geometric center 0.785748. Event-rate ratio 8.9/11.3 = 0.787611. Both support **0.79**. | **RETAIN** | Low-Typo |
| [PMC12398432](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398432/) | 10.1007/s00228-025-03878-8 | European Journal of Clinical Pharmacology | Abstract, all non-major bleeding. `OR 0.62 (95% CI: 043–0.90)` | Expected lower limit 0.427111. Main Results explicitly print **0.43–0.90**. | **RETAIN** | Low-Typo |
| [PMC13343796](https://pmc.ncbi.nlm.nih.gov/articles/PMC13343796/) | 10.1186/s12872-026-06220-x | BMC Cardiovascular Disorders | Results, procedure outside core working hours. `OR 1.63, 95% CI 1194–2.217` | Table 4 explicitly prints **1.6327 (1.194–2.217)**. Geometric center 1.626990. | **RETAIN** | Low-Typo |
| [PMC13912109](https://pmc.ncbi.nlm.nih.gov/articles/PMC13912109/) | 10.3389/fcvm.2026.2011430 | Frontiers in Cardiovascular Medicine | Table 5, beta-blockers, No subgroup. `0737 (0.116–4.681)` | Geometric center **0.736883**. Reconstructed Wald P ≈ 0.74618. Adjacent printed P is `0746`. | **RETAIN** | Low-Typo |

Three corrections are directly corroborated by another passage or table in the same paper. The remaining two are strongly supported by independent arithmetic.

The Nature Cardiovascular Research item should be reported specifically as a missing decimal in a rate ratio. Interpreting `079` literally as an estimated 79-fold rate ratio would materially misrepresent the underlying study.

### 3.3 Table arithmetic impossibilities

| PMCID | DOI | Journal | Printed result and location | Independent recomputation | Verdict | Impact |
|---|---|---|---|---|---|---|
| [PMC13013570](https://pmc.ncbi.nlm.nih.gov/articles/PMC13013570/) | 10.1038/s41598-026-40600-9 | Scientific Reports | Table 1, AHF n=185. Male `136 (73.1%)`, female `50 (26.9%)` | 136+50 = **186**. At n=185, percentages are 73.5135% and 27.0270%. At n=186, both printed percentages agree. | **RETAIN** | Moderate |
| [PMC13099228](https://pmc.ncbi.nlm.nih.gov/articles/PMC13099228/) | 10.1093/eurheartj/ehaf347 | European Heart Journal | Table 2, main cohort N=18,201. Male `11 785 (64.7%)`, female `6416 (32.3%)` | 11,785/18,201 = 64.7492%. 6,416/18,201 = **35.2508%**, rounding to **35.3%**. | **RETAIN** | Low-Typo |
| [PMC13495618](https://pmc.ncbi.nlm.nih.gov/articles/PMC13495618/) | 10.1016/j.nicl.2026.104048 | NeuroImage: Clinical | Table 1, sham n=12. Male `7(58.3%)`, female `5(31.8%)` | 7/12 = 58.3333%. 5/12 = **41.6667%**, rounding to **41.7%**. | **RETAIN** | Low-Typo |

#### Denominator and weighting stress tests

**PMC13013570.** The adjacent non-AHF column provides particularly strong corroboration. The stated n=116 contains 102 males and 13 females, totaling 115. Its printed percentages, 88.7% and 11.3%, exactly match a denominator of 115.

The two actual count totals appear to be 186 and 115, which still sum to 301. The Results prose independently gives 185 and 116. This establishes a cross-column inconsistency that cannot be resolved by ordinary missingness. It does not establish which allocation is correct.

**PMC13099228.** The main cohort is independently identified in the Methods as 18,201 randomized participants. The male and female counts exhaust that denominator. The separate 1,841-participant substudy column is correctly distinguished. No weighted denominator is indicated for these baseline counts.

**PMC13495618.** The Methods describe categorical summaries as frequencies and percentages. Results confirm 34 completers, including 12 females overall, matching the three group counts of 3, 4, and 5. Neither attrition nor alternative subgroup membership explains the printed 31.8%.

### 3.4 GRIM integer-score findings

| PMCID | DOI | Journal | Printed result and location | Independent recomputation | Verdict | Impact |
|---|---|---|---|---|---|---|
| [PMC12246069](https://pmc.ncbi.nlm.nih.gov/articles/PMC12246069/) | 10.1038/s41598-025-07961-z | Scientific Reports | Table 1, six NIHSS and mRS means | All six fail at header denominators. All six have mathematically feasible alternative denominators matching their printed SDs. Available-case analysis explicitly documented. | **EXCLUDE** | Moderate |
| [PMC13810420](https://pmc.ncbi.nlm.nih.gov/articles/PMC13810420/) | 10.3389/fneur.2026.1953733 | Frontiers in Neurology | Table 1, MMSE `26.79 ± 2.57` and `25.62 ± 4.02`, n=22 each | Both fail at n=22. Exact bounded integer-score solutions exist at n=19 and n=21, respectively. | **EXCLUDE** | Moderate |
| [PMC13872423](https://pmc.ncbi.nlm.nih.gov/articles/PMC13872423/) | 10.2147/RMHP.S668033 | Risk Management and Healthcare Policy | Table 1, MACCE n=51, CHA₂DS₂-VASc `4.26±1.55`, HAS-BLED `2.68±0.97` | No integer sum within either rounding interval. Explicit complete-case statement and no imputation. | **REVISE** | Moderate |

The third paper can remain as a **conditional integer-score inconsistency**. Its classification requires the qualifications in Section 4.

### 3.5 Significance decision mismatches

| PMCID | DOI | Journal | Printed result and location | Independent recomputation | Verdict | Impact |
|---|---|---|---|---|---|---|
| [PMC13120919](https://pmc.ncbi.nlm.nih.gov/articles/PMC13120919/) | 10.3389/fcvm.2026.1648797 | Frontiers in Cardiovascular Medicine | Abstract, Results and Table 4 footnotes. GRACE `Z = 0.235, P < 0.0001` and CAMI-STEMI `Z = 0.4930, P < 0.0001` | Two-sided P = **0.814209** and **0.622013**. The smallest corresponding one-sided probabilities are 0.407104 and 0.311006. | **REVISE** | High |

Both numerical contradictions are unequivocal. Whether the underlying model comparisons were actually nonsignificant remains unresolved.

---

## 4. Detailed adversarial GRIM audit

This was the most consequential part of the replication. The current inventory conflates an impossible mean at a table-header denominator with an impossible mean at the actual number of observations.

### 4.1 PMC12246069 — EXCLUDE all six instances

The article's **Data and statistical analysis** section expressly acknowledges incomplete medical records and states:

> These variables were analyzed based on available cases, and descriptive statistics (such as means) were calculated using only the valid data for each variable.

The preceding completeness statement applies specifically to primary swallowing outcomes. It does not establish complete NIHSS or mRS observations.

The paper also identifies retrospective neurological data as coming from electronic medical records.

#### Independent verification of all six cells

Here \(S\) denotes the sum of individual scores and \(Q\) their sum of squares. Each alternative below admits bounded integer-valued observations with the stated moments.

| Cell | Header N | Printed mean ± SD | Nearest full-N mean | Feasible alternative n | S | Q | Reproduced mean ± SD |
|---|---:|---|---:|---:|---:|---:|---|
| NIHSS admission, control | 26 | 6.95 ± 5.79 | 6.961538 | 22 | 153 | 1767 | 6.954545 ± 5.785674 |
| NIHSS discharge, control | 26 | 3.76 ± 4.98 | 3.769231 | 25 | 94 | 948 | 3.760000 ± 4.977282 |
| NIHSS discharge, TES | 45 | 4.83 ± 5.20 | 4.822222 | 42 | 203 | 2089 | 4.833333 ± 5.198108 |
| mRS pre-admission, control | 26 | 0.91 ± 1.48 | 0.923077 | 22 | 20 | 64 | 0.909091 ± 1.477098 |
| mRS admission, TES | 45 | 2.88 ± 1.54 | 2.888889 | 41 | 118 | 434 | 2.878049 ± 1.536150 |
| mRS Visit 1, TES | 45 | 2.77 ± 1.74 | 2.777778 | 44 | 122 | 468 | 2.772727 ± 1.736926 |

The sample SD was reconstructed using

\[
s=\sqrt{\frac{Q-S^2/n}{n-1}}.
\]

Every reproduced mean and SD rounds to the corresponding published value.

These are mathematical existence demonstrations. They do not recover the original participant records or establish the actual missingness counts.

**Referee finding:** The original GRIM calculation is arithmetically correct under the full-N assumption. The paper explicitly invalidates that assumption. Retaining these six instances would create an avoidable false-positive risk.

**Required action:** Remove the paper and all six instances.

### 4.2 PMC13810420 — EXCLUDE both instances under the requested standard

The Methods require an MMSE score greater than 20 for eligibility. The article reports 46 randomized participants, one withdrawal per group, 22 completers per arm, and no statistical imputation.

This makes the findings more concerning than those in PMC12246069. Nevertheless, the table does not independently confirm completeness of the MMSE variable.

| Group | Printed | Full-N allowable sum interval | Feasible alternative n | S | Q | Reproduced mean ± SD |
|---|---|---|---:|---:|---:|---|
| tTIS-SRG | 26.79 ± 2.57 | [589.27, 589.49) | 19 | 509 | 13,755 | 26.789474 ± 2.572913 |
| SRG | 25.62 ± 4.02 | [563.53, 563.75) | 21 | 538 | 14,106 | 25.619048 ± 4.018410 |

Both alternatives can be realized using only integer MMSE scores from 21 through 30, respecting the published eligibility criterion.

The documented attrition has already been incorporated into the n=22 headers. It cannot, by itself, explain these cells. An additional three missing observations in the intervention arm and one in the control arm would suffice mathematically. Such missingness is unreported.

#### Additional statistical inconsistency

The MMSE row also prints a statistic of 0.878 and P = 0.354, with an independent-samples t-test footnote.

Using the printed means, SDs, and sample sizes:

\[
t=\frac{26.79-25.62}
{\sqrt{2.57^2/22+4.02^2/22}}
=1.150166.
\]

| Calculation | P-value |
|---|---:|
| Pooled t-test, df=42 | 0.256582 |
| Welch t-test, df≈35.709 | 0.257720 |
| Printed t=0.878, df=42, two-sided | 0.384939 |
| Printed t=0.878, df=42, one-sided | 0.192469 |
| F=0.878, df=(1,42), upper tail | **0.354107** |

The last calculation is particularly interesting. The reported statistic and P-value are consistent with an F test, potentially reflecting a different output column. That possibility requires original statistical output to resolve.

**Referee finding:** The publication warrants an author query. The missing-data explanation remains mathematically viable, and the additional test inconsistency does not establish that the means themselves are impossible.

**Required action:** Remove both GRIM instances from the strict inventory. Preserve them in an unresolved-candidate appendix.

### 4.3 PMC13872423 — retain conditionally, with revised wording

This paper offers substantially stronger protection against the missing-data explanation.

Its Statistical Analysis section reports complete values for the prespecified predictors and outcome across all 513 included patients. It also explicitly states:

> The primary analysis was therefore a complete-case analysis; no imputation was performed.

Both scores are identified in the Methods as clinical variables measured in points. Table 1 reports ordinary mean ± SD, and the statistical analysis describes independent-samples t-tests. There is no reported least-squares adjustment, survey weighting, or averaging of independently assigned clinical scores.

| Score | N | Printed | Required integer-sum interval | Nearest valid sum | Nearest valid mean |
|---|---:|---|---|---:|---:|
| CHA₂DS₂-VASc | 51 | 4.26 ± 1.55 | [217.005, 217.515) | 217 | 4.254902 |
| HAS-BLED | 51 | 2.68 ± 0.97 | [136.425, 136.935) | 137 | 2.686275 |

Neither interval contains an integer.

#### Innocent explanations tested

| Explanation | Assessment |
|---|---|
| Ordinary rounding | Fails for both cells. |
| Missing observations | Inconsistent with the declared complete-case design and stated predictor completeness. |
| Imputation | Explicitly denied. |
| Adjusted or least-squares means | No supporting indication in Table 1 or Methods. |
| Weighted estimates | No supporting indication. |
| Fractional score construction | Not described. Standard point-score interpretation supports integer totals. |
| Double rounding | Plausible specifically for CHA₂DS₂-VASc. The value 4.25490196 could first become 4.255 and subsequently 4.26. |

An alternative n=50 permits the first mean and SD simultaneously. For HAS-BLED, n=50 permits the mean but fails the joint integer mean-and-SD test. A smaller denominator such as n=37 permits both, but would require substantial undocumented exclusion.

**Referee finding:** This is the strongest retained GRIM paper. The proper characterization is an inconsistency under the stated complete-case, conventional integer-score, single-rounding assumptions.

**Required action:** Retain the two flags separately from unconditional arithmetic contradictions. Disclose the double-rounding sensitivity of the first score. For the most conservative headline analysis, omit this paper and report it as a sensitivity finding.

---

## 5. Detailed review of the high-impact journal findings

### JAMA Cardiology — PMC12138801

**Confirmed.**

The problematic cell is specifically the all-cause death outcome, adjusted HR for VCAM-1 tertile 3. It is neither the primary composite endpoint nor an unadjusted estimate.

The table contains:

- 192 all-cause deaths in tertile 3.
- Unadjusted HR 2.32 (1.80–3.00).
- Adjusted HR 1.42 (1.06–1.37).
- Adjusted P = .02.

Reconstruction gives

\[
U^*=\frac{1.42^2}{1.06}=1.902264.
\]

The corresponding approximate P-value is 0.01875.

**Assessment:** A well-supported printed upper-limit error. The likely corrected interval remains statistically significant. Do not claim that this finding overturns the paper's primary endpoint.

### European Heart Journal — PMC13099228

**Confirmed.**

The main ARISTOTLE cohort female percentage should round to 35.3%.

\[
100\frac{6416}{18201}=35.2508104\%.
\]

The printed value is 32.3%. The counts exhaust the main cohort, and the study separately identifies its smaller substudy.

**Assessment:** Genuine descriptive percentage error with low likely inferential impact.

### JAHA — PMC13477359

**Confirmed.**

The erroneous value occurs in the propensity-score-matched sensitivity analysis of MI in high-bleeding-risk patients.

\[
\sqrt{0.66\times1.36}=0.947418.
\]

The log-symmetric interval implies approximately P = 0.76963, closely matching the published 0.768.

The table's neighboring estimates are:

| Analysis | Printed HR |
|---|---|
| Unadjusted | 0.77 (0.56–1.05) |
| Multivariable-adjusted | 0.80 (0.58–1.11) |
| PSM-adjusted | **0.53 (0.66–1.36)** |
| IPTW-adjusted | 0.79 (0.55–1.33) |

The existence of weighting elsewhere in the table does not explain the incompatible point and interval within the PSM cell.

**Assessment:** Potentially important distortion of the apparent magnitude of treatment benefit. The evidence favors an HR near 0.95 for this particular cell.

### Nature Cardiovascular Research — PMC12170341

**Confirmed as a decimal typo.**

The XML literally contains `RR = 079`. The reported event rates, interval, and P-value strongly support approximately 0.79.

The Methods describe negative binomial regression for recurrent events. The simple event-rate ratio is therefore corroborative, rather than an exact reconstruction of the fitted coefficient.

**Assessment:** Low-Typo. Maintain the existing separation.

### ESC Heart Failure — three distinct findings

| PMCID | Independent assessment |
|---|---|
| PMC11631320 | HR 2.40 is incompatible with 2.78–55.44. The interval and P-value support approximately 12.4, suggesting a potentially consequential missing leading digit. |
| PMC13070555 | The inverted interval 1.05–0.122 is strongly consistent with a misplaced decimal. Reclassify as a typographical bound error. |
| PMC13195502 | BMI HR 2.01 is incompatible with 1.00–1.03. An estimate near 1.01 is supported. The printed value could substantially mislead readers about the magnitude of risk per BMI unit. |

All three discrepancies are present in JATS and concern the authors' own reported analyses.

### Frontiers in Cardiovascular Medicine — PMC13120919

**Both printed Z/P pairs are mathematically incompatible.**

The DeLong comparisons appear in three locations each:

1. Abstract Results.
2. Model development and evaluation.
3. Table 4 footnotes.

They represent two independent comparison claims and six textual occurrences.

| Comparison | Printed Z | Printed P | Two-sided P | Upper-tail P | Lower-tail P | Two-sided P allowing Z rounding |
|---|---:|---|---:|---:|---:|---|
| GRACE | 0.235 | <0.0001 | 0.814209 | 0.407104 | 0.592896 | 0.813821–0.814597 |
| CAMI-STEMI | 0.4930 | <0.0001 | 0.622013 | 0.311006 | 0.688994 | 0.621977–0.622048 |

The equivalent one-degree-of-freedom chi-square calculations using \(Z^2\) reproduce the two-sided probabilities exactly.

Neither one-tailed testing, rounding, nor a conventional alternative significance threshold resolves the conflict.

#### Critical qualification

Table 4 contains a distinct **P for comparison** column:

| Comparison | P for comparison | Footnote P |
|---|---|---|
| Predictive model + GRACE | 0.00019 | <0.0001 |
| Predictive model + CAMI-STEMI | <0.0001 | <0.0001 |

Consequently, an incorrectly transcribed or mislabeled Z statistic remains plausible. The underlying paired ROC covariance data are unavailable for a fresh DeLong analysis.

**Required classification:** Two confirmed printed Z/P inconsistencies with opposite nominal decisions at α=0.05.

**Unsupported interpretation:** The actual ROC improvements have been independently demonstrated to be nonsignificant.

That distinction is essential for a defensible release.

---

## 6. Additional issues discovered during replication

### 6.1 The original 47-candidate flow reconciles

I checked the raw candidate inventory to account for the apparent four-instance discrepancy.

| Stage | Count |
|---|---:|
| Raw candidate occurrences | 47 |
| Previously excluded occurrences | −12 |
| Duplicate textual occurrences of the two DeLong comparisons | −4 |
| Original unique retained instances | 31 |
| Newly recommended exclusions | −9 |
| **Revised unique retained instances** | **22** |

All four duplicates belong to PMC13120919. The deduplication is legitimate, but the summary should explicitly report it.

### 6.2 PMC13679212 contains an additional inferential inconsistency

The abstract gives the contradictory interval 0.616–0.993. Results and Table 2 instead give 1.061–1.573 for AOR 1.292.

| Quantity | Approximate implied two-sided Wald P |
|---|---:|
| Interval 0.616–0.993, evaluated at its geometric center | 0.04363 |
| AOR 1.292 with interval 1.061–1.573 | 0.01076 |
| Printed Table 2 P | 0.044 |

The published P-value agrees more closely with the incompatible abstract interval's geometric center.

This merits an additional author query. It should not be automatically added to the confirmed instance count without establishing the exact interval and hypothesis-test construction.

### 6.3 PMC12398432 contains another apparent malformed estimate

The abstract also prints `OR 64` for minor bleeding, whereas the main Results report `OR: 0,55`.

This discrepancy requires separate adjudication. I have not included it in the revised count because it was outside the original 31-instance inventory.

### 6.4 The severity labels overstate some substantive findings

Several genuine point-outside-CI findings are consistent with simple transcription errors. In particular:

- PMC13576611 has an independently recoverable point estimate near 0.065.
- PMC13621940 likely lost a zero in its lower limit.
- PMC13390230 likely contains transposed digits.
- PMC11631320 likely lost a leading digit.
- PMC13070555 likely contains a misplaced decimal.

The audit should distinguish mathematical contradiction, probable mechanism, and potential clinical impact as separate fields.

---

## 7. Review of previously excluded artifacts

I examined the eight excluded papers and their supporting XML context.

| PMCID | Instances | Exclusion assessment |
|---|---:|---|
| PMC12716772 | 1 | Maintain exclusion. XML includes a correction-forward link. The missingness statement primarily concerns laboratory values, so avoid claiming it definitively explains this score. |
| PMC12575409 | 1 | Maintain exclusion. Table 3 and Methods establish a mixed repeated-measures analysis. Ordinary integer-score GRIM is inappropriate. |
| PMC12918696 | 1 | Maintain conservative exclusion. The printed 28.79 ± 1.45 is jointly feasible at n=29 and n=28. The article documents discontinuations, although baseline score missingness is not conclusively demonstrated. |
| PMC13253424 | 2 | Maintain exclusion. XML identifies a subsequent correction. |
| PMC13776530 | 3 | Maintain conservative exclusion. The article documents 79 completers among 87 participants. Specific baseline cell denominators remain uncertain. |
| PMC12573834 | 1 | Maintain exclusion. The inconsistent HR is attributed to an external study. Apply the same rule to PMC13852640. |
| PMC12882343 | 2 | Maintain exclusion. Methods explicitly describe mean and regression imputation. Application to these exact scores remains unconfirmed. |
| PMC13154384 | 1 | Maintain exclusion. XML identifies a subsequent correction. |

The exclusion policy is broadly appropriate. Some recorded exclusion reasons should be softened from demonstrated explanations to plausible explanations.

---

## 8. Required revisions before release

### Mandatory changes

| Priority | Required action | Count effect |
|---|---|---:|
| Critical | Remove PMC12246069 because the article expressly uses available-case clinical data. | −6 instances |
| Critical | Remove PMC13810420 from the strict inventory because plausible alternative integer denominators reproduce both means and SDs. | −2 instances |
| Critical | Remove PMC13852640 under the existing external-citation exclusion rule. | −1 instance |
| High | Reclassify PMC13070555 as a probable decimal-placement bound typo. | No change |
| High | Qualify PMC13872423 as conditional GRIM evidence, including double-rounding sensitivity. | No change |
| High | Reword PMC13120919 as printed Z/P incompatibility. Avoid asserting independently established reversal of the actual ROC comparisons. | No change |
| High | Add an explicit duplicate-occurrence field documenting the four repeated DeLong occurrences. | No change |
| High | Recalculate headline rates and Wilson intervals. | 20 papers |
| High | Separate error mechanism, statistical contradiction and clinical impact. | No change |

### Recommended revised classification

| Check | Papers | Instances |
|---|---:|---:|
| Ordered CI with point outside bounds | 9 | 9 |
| Original decimal-drop typos | 5 | 5 |
| Additional probable decimal-placement typo | 1 | 1 |
| Table arithmetic impossibilities | 3 | 3 |
| Conditional GRIM inconsistencies | 1 | 2 |
| Printed significance-test incompatibilities | 1 | 2 |
| **Total** | **20** | **22** |

### Recommended release wording

> Among 3,246 screened publications, 20 papers (0.616%, Wilson 95% CI 0.399–0.950%) contained 22 independently reproduced reporting inconsistencies under the prespecified arithmetic and statistical checks. Two instances in one paper depend on conventional integer-score and rounding assumptions. Excluding those conditional findings leaves 19 papers (0.585%, Wilson 95% CI 0.375–0.912%). These findings concern published numerical consistency and do not independently establish errors in the original analyses or research misconduct.

---

## 9. Scope and limitations

- All 31 flagged retained instances were verified against their local JATS source documents.
- Statistical reconstructions were performed independently of the supplied recomputation fields.
- The audit establishes what appears in the XML. Publisher-rendered PDFs and original typesetting files were not independently compared.
- Participant-level data, underlying regression outputs, supplementary ROC covariance data, and unpublished scoring records were unavailable.
- The complete screening pipeline across 3,246 articles was not rerun. Sensitivity, false-negative rates, and the reported check-specific screening denominators remain outside this replication.
- Current Crossref, retraction, correction, and PubPeer status were not independently refreshed. Local XML correction links were examined where present.
- The workspace is read-only. This report is delivered in Markdown here, and the original JSON inventories remain unchanged.

## 10. Final referee determination

The audit contains numerous genuine and independently reproducible reporting discrepancies, including the flagship JAMA Cardiology, European Heart Journal, JAHA, Nature Cardiovascular Research, ESC Heart Failure, and Frontiers findings.

Its central weakness is the treatment of GRIM assumptions and inconsistent application of the external-citation exclusion rule.

**Release should be conditional on removing three papers and nine instances, revising the severity classifications, and qualifying the remaining GRIM and DeLong findings.** The resulting defensible inventory contains 20 papers and 22 instances, with a stricter sensitivity inventory of 19 papers and 20 instances.

**VERDICT: REVISE**