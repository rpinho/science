# Independent adversarial referee report

**I accept two candidates at Level 3 and downgrade one to Level 2.** All three contain material statistical discrepancies, although the strength and scope of the evidence differ considerably.

I independently parsed the three archived JATS XML files using Python's `xml.etree.ElementTree`, extracted the table cells, sample sizes, footnotes, abstracts, methods, results and conclusions, and recomputed the statistics using NumPy and SciPy. I did not use the scanner's implementation or results files.

All calculations below use the published summary statistics. Where the underlying observations or within-patient correlations are unavailable, I distinguish mathematical possibilities from analyses actually documented by the authors.

---

# 1. PMC11924782 — BMC Pediatrics (2025)

**DOI:** [10.1186/s12887-024-05355-0](https://doi.org/10.1186/s12887-024-05355-0)  
**Candidate:** `TABLE_ANOVA_FLIP`  
**Verdict: `LEVEL-3 ACCEPT`**

## 1.1 Direct XML-DOM verification

[Archived XML](raw_sources/PMC11924782.xml) — `table-wrap[@id="Tab2"]`

The exact caption is:

> Anthropometric indexes before and after the intervention in the three groups

The table header specifies KMC, KMC-TA and conventional care (CC), with respective sample sizes of **33, 33 and 32**.

The footnote explicitly states:

> Data presented as mean ± Standard Deviation  
> a ANOVA

The superscript `a` is attached to the P-value column header and applies to all eight measurements.

The statistical analysis section (`Sec8`) specifies:

- Kolmogorov–Smirnov testing for normality.
- One-way ANOVA for normally distributed data.
- Kruskal–Wallis for non-normally distributed data.
- Bonferroni post hoc comparisons for neonatal weight gain.

The paper initially randomized 35 participants per group. Seven were subsequently excluded, leaving 98 participants.

## 1.2 Complete independent recomputation of Table 2

I calculated the ordinary one-way ANOVA from the group summary statistics using

\[
F =
\frac{\sum_i n_i(\bar{x}_i-\bar{x})^2/(k-1)}
{\sum_i(n_i-1)s_i^2/(N-k)}.
\]

All eight comparisons have \(df=(2,95)\).

| Measurement | KMC | KMC-TA | CC | Printed P | Recomputed F | Recomputed P |
|---|---:|---:|---:|---:|---:|---:|
| Weight before | 2138.3 ± 412.07 | 2312.6 ± 341.6 | 2240 ± 378.6 | .159 | 1.765265 | .176708 |
| **Weight after** | **3199.8 ± 618.12** | **3179.3 ± 473.6** | **3054.9 ± 441.4** | **.006** | **0.742393** | **.478714** |
| Head circumference before | 33.03 ± 2.35 | 33.87 ± 1.74 | 33.15 ± 1.81 | .186 | 1.719641 | .184659 |
| Head circumference after | 36.48 ± 2.02 | 37.12 ± 1,99 | 36.01 ± 1.78 | .076 | 2.700012 | .072363 |
| Chest circumference before | 31.09 ± 2.85 | 32.09 ± 3.52 | 31.4 ± 2.33 | .287 | 0.995145 | .373490 |
| Chest circumference after | 34.6 ± 2.74 | 35.18 ± 2.44 | 34.26 ± 2.18 | .313 | 1.158916 | .318223 |
| Height before | 46.69 ± 4.62 | 47.36 ± 3.43 | 46.51 ± 3.67 | .145 | 0.422014 | .656948 |
| Height after | 50.81 ± 4.25 | 51.66 ± 3.67 | 50.26 ± 4.03 | .366 | 1.017796 | .365297 |

I interpreted the literal XML value `1,99` as the decimal value 1.99.

**The scanner's weight-after calculation is correct.** However, the hypothesis that all remaining rows reproduce their printed ANOVAs is false.

### Can rounding explain the other discrepancies?

I computed the attainable ANOVA p-value intervals allowing each printed mean and SD to vary by half a unit in its last displayed decimal place.

| Measurement | Attainable P interval | Printed P compatible? |
|---|---:|---|
| Weight before | .17612–.17729 | No |
| Weight after | .47816–.47927 | **No** |
| Head circumference before | .17556–.19404 | Yes |
| Head circumference after | .06802–.07690 | Yes |
| Chest circumference before | .35590–.38940 | No |
| Chest circumference after | .30101–.33327 | Yes |
| Height before | .64928–.66457 | No |
| Height after | .35889–.37174 | Yes |

An interesting finding is that the baseline weight result becomes **p = .158971** when using the original randomized sample sizes of 35 per group. This reproduces the printed .159 and offers a plausible explanation for that particular baseline discrepancy.

Using 35 per group for final weight gives p = .449557, leaving the principal discrepancy intact.

## 1.3 Adversarial stress test

### A. Alternative variance assumptions

| Analysis of final weight | Statistic | P |
|---|---:|---:|
| Ordinary ANOVA | F(2,95) = 0.742393 | .478714 |
| Welch ANOVA | F(2,62.487) = 0.842246 | .435573 |
| Original randomized sample sizes | F(2,102) = 0.805792 | .449557 |
| Treat ± values as SE | F(2,95) = 0.022660 | .977600 |

None supports the printed result.

The ordinary ANOVA's pooled-error pairwise comparisons also fail.

| Final-weight comparison | Difference | t(95) | Unadjusted P | Bonferroni P |
|---|---:|---:|---:|---:|
| KMC vs CC | +144.9 g | 1.128536 | .261935 | .785806 |
| KMC-TA vs CC | +124.4 g | 0.968875 | .335068 | 1.000 |
| KMC vs KMC-TA | +20.5 g | 0.160904 | .872510 | 1.000 |

Even pooling the two intervention groups into a single planned contrast against CC gives p = .230104.

### B. Could .006 be an ANOVA on weight gain?

**Yes. This is a genuine mathematical possibility.**

The implied mean weight gains are:

| Group | Mean gain |
|---|---:|
| KMC | 1061.5 g |
| KMC-TA | 866.7 g |
| CC | 814.9 g |

Individual change-score variances depend on the unpublished baseline–follow-up correlation:

\[
s_{\Delta,i}^2=s_{\text{before},i}^2+
s_{\text{after},i}^2-
2r_i s_{\text{before},i}s_{\text{after},i}.
\]

Assuming a common correlation across groups produces the following sensitivity analysis.

| Assumed correlation | F(2,95) | P |
|---:|---:|---:|
| 0.000 | 1.344994 | .265457 |
| 0.600 | ≈3.12 | ≈.049 |
| 0.700 | 3.996585 | .021551 |
| **0.792361** | **5.401669** | **.006000** |
| 0.800 | 5.563453 | .005190 |
| 0.900 | 9.151193 | .000232 |

A correlation of approximately **0.79236** would reproduce the published p-value exactly.

There is textual support for investigating this explanation. The methods mention weight gain, and Figure 2 is captioned “Weight gain in the three groups during one month intervention.”

However, this explanation encounters a more serious problem.

### C. The gain explanation fails the paper's own pairwise claims

At precisely the pooled change-score variance required to produce p = .006, the stated Bonferroni analysis produces:

| Gain comparison | Difference | t(95) | Unadjusted P | Bonferroni P |
|---|---:|---:|---:|---:|
| KMC vs CC | +246.6 g | 3.106677 | .002495 | **.007485** |
| KMC-TA vs CC | +51.8 g | 0.652579 | .515604 | **1.000** |
| KMC vs KMC-TA | +194.8 g | 2.473197 | .015168 | **.045503** |

This is inconsistent with both published assertions that:

- Both experimental groups significantly outperform CC.
- The two experimental groups do not differ significantly.

Importantly, the pooled-error result follows from the gain means and the target omnibus F statistic. Different group-specific correlations cannot rescue those same pooled-error comparisons while preserving that omnibus statistic.

Even setting every baseline–follow-up correlation to its mathematical maximum of 1 leaves the ordinary pooled-error KMC-TA versus CC gain comparison at p = .157337 before correction.

### D. Could ANCOVA explain the result?

I reconstructed a conventional common-slope baseline-adjusted ANCOVA from the group means, SDs and hypothetical within-group covariances.

A positive baseline–follow-up correlation of approximately **0.782038** produces:

\[
F(2,94)=5.404820,\quad p=.006000.
\]

The corresponding adjusted comparisons are:

| Adjusted comparison | Difference | Bonferroni P |
|---|---:|---:|
| KMC vs CC | +253.05 g | .007663 |
| KMC-TA vs CC | +47.20 g | 1.000 |
| KMC vs KMC-TA | +205.85 g | .041218 |

Again, the reported pairwise pattern fails. The other mathematical solution, with a negative correlation of approximately −.852, also fails to reproduce both intervention-versus-control claims.

Furthermore, the statistical methods do not specify ANCOVA.

### E. Repeated measures or Kruskal–Wallis?

A conventional two-time-point group-by-time interaction can reproduce a change-score analysis. It inherits the same fundamental problem with the reported pairwise conclusions.

A rank-based test could theoretically produce a different omnibus result because ranks are unavailable. However, Table 2 explicitly identifies ANOVA, and the article separately distinguishes Kruskal–Wallis in its methods and Table 1 footnotes.

There is no documented rank-based explanation for this row.

## 1.4 Does this overturn a headline conclusion?

The abstract explicitly states:

> After one month, the mean weight of neonates was significantly greater in the two experimental groups when compared to those the CC group (p = 0.006).

The Results, Discussion and Conclusions repeat the benefit for both experimental groups. Weight is the only anthropometric measurement claimed to show a significant intervention benefit.

The stated one-way ANOVA eliminates that significance. Plausible gain and ANCOVA reconstructions can recover the omnibus p-value but contradict the reported pattern of treatment superiority.

**Verdict: `LEVEL-3 ACCEPT`.**

The qualification is important. The published summaries leave open the possibility that KMC alone improves weight gain. They do not substantiate the paper's headline finding that both intervention groups significantly improve weight relative to conventional care.

---

# 2. PMC7840267 — BioMed Research International (2021)

**DOI:** [10.1155/2021/8862282](https://doi.org/10.1155/2021/8862282)  
**Candidate:** `TABLE_ANOVA_FLIP` and accompanying categorical inconsistency  
**Verdict: `LEVEL-3 ACCEPT` — specifically for the Stage 2 superiority claim**

## 2.1 Direct XML-DOM verification

[Archived XML](raw_sources/PMC7840267.xml) — `table-wrap[@id="tab3"]`

Exact caption:

> Pregnancy rate/time to conception/treatment cost between groups were compared in the second stage.

Section 2.8 specifies:

- Chi-squared tests for categorical variables.
- t-tests and one-way ANOVA for quantitative variables.
- Numerical variables presented as mean ± standard deviation.
- Significance threshold of .05.

Table 3 has an `F` column heading. Its footnote nevertheless explicitly identifies the pregnancy-rate statistic as χ² and the other two statistics as F.

The exact arm-level values extracted from the DOM are:

| Stage 2 treatment | n | Pregnancy | Time to conception, months | Treatment cost, USD |
|---|---:|---:|---:|---:|
| PAUT → TT | 11 | 4/11 | 19.50 ± 5.84 | 2,538 ± 179 |
| PAUT + TT | 34 | 17/34 | 17.75 ± 6.02 | 4,464 ± 177 |
| PAUT → AIH | 10 | 7/10 | 21.40 ± 16.73 | 19,621 ± 6,164 |
| SAUT → TT | 14 | 6/14 | 17.86 ± 5.91 | 2,597 ± 223 |
| SAUT + TT | 33 | 17/33 | 13.83 ± 7.21 | 2,248 ± 706 |
| SAUT → AIH | 19 | 8/19 | 19.84 ± 15.90 | 18,586 ± 4,237 |
| **TT → PAUT** | **13** | **9/13** | **12.67 ± 4.40** | **1,358 ± 266** |
| TT → SAUT | 8 | 6/8 | 16.62 ± 4.70 | 2,129 ± 262 |
| TT → AIH | 12 | 8/12 | 21.83 ± 18.75 | 20,726 ± 3,336 |
| **Printed total** | **154** | **76/154** | **17.75 ± 11.20** | **7,837 ± 6,864** |

The printed test statistics are:

| Outcome | Printed statistic | Printed P |
|---|---:|---:|
| Pregnancy rate | χ² = 8.405 | .015 |
| Time to conception | F = 39.876 | <.0001 |
| Treatment cost | F = 129.567 | <.0001 |

The footnote explicitly asserts that switching TT to PAUT is superior to the other treatments across all three outcomes.

## 2.2 Independent Stage 2 recomputation

| Outcome and population | Recomputed statistic | P | Significance |
|---|---:|---:|---|
| Pregnancy rate | χ²(8) = 7.848035 | **.448454** | No |
| Conception time, all 154 | F(8,145) = 1.549410 | **.145201** | No |
| Conception time, 82 pregnancies | F(8,73) = 0.880184 | **.537351** | No |
| Treatment cost, all 154 | F(8,145) = 189.810618 | 7.878 × 10⁻⁷³ | Yes |
| Treatment cost, 82 pregnancies | F(8,73) = 99.093082 | 4.602 × 10⁻³⁶ | Yes |

Both scanner-identified significance reversals reproduce independently.

The cost statistic is also numerically inconsistent, although the conclusion that costs differ between groups survives.

## 2.3 Pregnancy-rate stress test

### A. The printed χ² and P are internally incompatible

For nine independent treatment groups and a binary pregnancy outcome:

\[
df=(9-1)(2-1)=8.
\]

Even accepting the authors' printed χ² statistic without question:

\[
P(\chi^2_8\geq8.405)=.394941.
\]

However:

\[
P(\chi^2_2\geq8.405)=.014958.
\]

The printed p-value corresponds almost exactly to **two degrees of freedom**, consistent with a three-group test.

I therefore tested whether the authors might have collapsed treatment groups.

| Alternative grouping | χ² | df | P |
|---|---:|---:|---:|
| Nine published groups | 7.848035 | 8 | .448454 |
| Three original-treatment categories, using Table 3 labels | 4.752507 | 2 | .092898 |
| Three treatment-transition categories | 0.294983 | 2 | .862870 |
| Six resulting treatment categories | 4.934592 | 5 | .423915 |

I additionally enumerated **all 3,025 possible partitions of the nine published arms into three nonempty groups**. None reproduced χ² = 8.405. The largest obtainable statistic was 7.572982.

Therefore, ordinary pooling of the published pregnancy counts cannot explain the result.

### B. Small expected counts and exact inference

The minimum expected cell count is approximately 3.74. This warrants checking the asymptotic Pearson result.

I calculated the exact conditional probability of obtaining a Pearson statistic at least as large as observed, conditioning on the nine arm sizes and total pregnancies.

**Exact conditional p = .459879.**

The discrepancy survives exact inference.

### C. Could the authors have applied ANOVA to binary pregnancy indicators?

Using individual 0/1 outcomes reconstructed from each arm's counts gives:

\[
F(8,145)=0.973272,\quad p=.459304.
\]

This alternative also fails.

### D. The pregnancy totals are irreconcilable

The nine published numerators sum to:

\[
4+17+7+6+17+8+9+6+8=\mathbf{82}.
\]

Consequently:

- Published total: 76/154 = 49.35%.
- Arm-derived total: 82/154 = **53.25%**.

There is additional inconsistency with Table 4, which reports 187 successes overall. Subtracting the 107 Stage 1 pregnancies implies 80 additional successes if these measures are directly comparable. Table 4 also discusses live births, so this third total requires some caution.

The straightforward discrepancy between 76 and 82 within Table 3 is unconditional.

I tested all 2,994 ways of removing six pregnancies from the published arm numerators while preserving nonnegative counts and the published denominators. Of these, 107 allocations produce a significant Pearson test.

Thus, **if the total of 76 is correct and the arm counts are wrong, the true inference cannot be recovered uniquely**. The published table is demonstrably inconsistent regardless of which count is authoritative.

## 2.4 Conception-time stress test

### A. Sample-size ambiguity

The study does not adequately describe how conception times were assigned to patients who never conceived.

Testing both defensible denominator conventions gives:

- All patients: p = .145201.
- Pregnant patients only: p = .537351.

Neither supports the printed F statistic.

Allowing for rounding gives attainable F intervals of approximately 1.5436–1.5552 and 0.8770–0.8834 respectively.

More strongly, the range of the printed means and minimum printed SD provide a conservative upper bound on the ordinary ANOVA statistic. Even permitting alternative subgroup sizes totalling up to 154, with the displayed summaries preserved,

\[
F \leq
\frac{154(21.835-12.665)^2}{4(8)(4.395)^2}
\approx20.95.
\]

The published F = 39.876 exceeds even that deliberately generous bound.

### B. Welch ANOVA — an important qualification

The variance differences between arms are substantial. Welch ANOVA provides a legitimate alternative sensitivity analysis.

| Population | Welch F | Approximate df | P |
|---|---:|---:|---:|
| All 154 | 2.478440 | 8, 44.478 | **.025755** |
| 82 pregnancies | 1.263694 | 8, 22.307 | .310706 |

This is the strongest benign challenge to the scanner's interpretation.

The all-patient Welch analysis supports some between-group heterogeneity. It neither reproduces F = 39.876 nor establishes the claimed superiority of TT → PAUT over all alternatives.

Moreover, Welch ANOVA is not identified in the statistical methods.

### C. Other explanations

- Treating the ± quantities as SE produces p = .999513 using all patients.
- No ANCOVA, covariate adjustment or repeated-measures analysis is described for Table 3.
- The nine groups represent different patients within Stage 2. Their prior treatments do not make the nine groups paired observations.
- A survival analysis could potentially produce a different conclusion, particularly given censoring. The article supplies neither such a method nor sufficient event-level data to reconstruct it.

## 2.5 Does TT → PAUT actually outperform every other treatment?

This is the decisive question for severity.

The claimed superior group achieved **9/13 pregnancies (69.23%)**. Two competing groups had higher observed pregnancy proportions:

- TT → SAUT: 6/8 = 75.00%.
- PAUT → AIH: 7/10 = 70.00%.

None of the eight two-sided Fisher comparisons between TT → PAUT and another arm is significant, even before multiplicity correction.

Indeed, the smallest Fisher p-value among **all 36 possible arm pairs** is .165741.

Selected direct comparisons:

| Comparison against TT → PAUT | Outcome | Test | P |
|---|---|---|---:|
| TT → SAUT | Pregnancy | Fisher exact | 1.000 |
| PAUT → AIH | Pregnancy | Fisher exact | 1.000 |
| SAUT → AIH | Pregnancy | Fisher exact | .165741 |
| All other arms pooled | Pregnancy | Fisher exact | .259748 |
| SAUT + TT | Conception time | Welch t(35.795) = −0.662640 | .511806 |
| TT → SAUT | Conception time | Welch t(14.181) = −1.915923 | .075758 |
| TT → AIH | Conception time | Welch t(12.118) = −1.650889 | .124420 |

Pooling all alternative arms does yield a significant Welch comparison for conception time, p = .002092 using all patients and p = .012938 using pregnancies only. This provides limited support for a shorter average conception time against a combined comparator.

The claim of superiority over **every alternative on every outcome** still fails decisively.

## 2.6 Additional XML inconsistencies in patient flow

Section 3.3 says the Stage 1 failures comprise:

| Original group | Stage 1 failures | Stage 2 total from Table 3 labels |
|---|---:|---:|
| PAUT | 28 | 55 |
| SAUT | 61 | 66 |
| TT | 65 | 33 |
| **Total** | **154** | **154** |

The overall denominator agrees while the originating treatment groups do not.

There is also a direct narrative/table disagreement. Section 3.3 reports 8/19 for SAUT → TT, whereas Table 3 reports 6/14. The narrative repeats the 8/19 pregnancy result for SAUT → AIH.

These discrepancies materially weaken confidence in the published Stage 2 group assignments.

## 2.7 Is Stage 1 unaffected?

**Its principal pregnancy-rate finding survives, but its published statistics contain substantial errors.**

Table 2's caption is:

> Pregnancy rate/time to conception/treatment cost between groups were compared in the first stage.

The table reports:

| Outcome | PAUT, n=91 | SAUT, n=86 | TT, n=84 |
|---|---:|---:|---:|
| Pregnancy | 63/91 | 25/86 | 19/84 |
| Conception time | 1.44 ± 2.66 | 3.69 ± 2.61 | 3.86 ± 3.00 |
| Cost | 658.18 ± 398.40 | 666.67 ± 507.50 | 680.56 ± 480.94 |

The abstract, Section 3.2 and Discussion all give the first conception-time value as **2.66 ± 1.44**, reversing the mean and SD in Table 2.

| Stage 1 outcome | Printed statistic | Recomputed statistic | Recomputed P |
|---|---:|---:|---:|
| Pregnancy | χ² = 256.075 | χ²(2) = 46.774981 | 6.965 × 10⁻¹¹ |
| Time, Table 2 reading | F = 20.411 | F(2,258) = 21.301327 | 2.741 × 10⁻⁹ |
| Time, narrative reading | F = 20.411 | F(2,258) = 6.377666 | .001979 |
| Cost | F = 0.333 | F(2,258) = 0.051647 | .949674 |

The printed cost p-value is .717. The printed pregnancy and conception-time p-values are both <.0001.

The Stage 1 pregnancy advantage remains compelling under direct exact comparisons:

- PAUT versus SAUT: Fisher p = 1.042 × 10⁻⁷.
- PAUT versus TT: Fisher p = 6.637 × 10⁻¹⁰.

For conception time, restricting the narrative values to pregnant patients yields ordinary ANOVA p = .029431 and Welch ANOVA p = .072219. That finding is consequently less robust.

There is also an impossible Stage 1 cost total. The printed overall mean of $692.56 exceeds every constituent group mean. The recomputed weighted mean is $668.18.

## 2.8 Severity determination

The abstract explicitly claims that switching from TT to PAUT in Stage 2 produced significant differences from the other treatments across all three outcomes. Table 3's footnote expressly concludes superiority, and Sections 3.3 and 4 repeat it.

The pregnancy superiority claim collapses under every directly reconstructible comparison. The conception-time superiority claim also fails across numerous individual comparisons.

Nevertheless, Stage 1 retains a strong pregnancy-rate advantage for PAUT, and Stage 2 retains evidence of cost differences.

**Verdict: `LEVEL-3 ACCEPT`, limited to the explicit Stage 2 headline superiority conclusion.**

This is a partial overturn of the paper's efficacy narrative. It would be an overstatement to conclude that the entire study's evidence for PAUT efficacy disappears.

If the classification system requires invalidation of the entire paper-wide efficacy conclusion, this candidate would fall to Level 2. Under the supplied definition allowing reversal of **a primary/headline conclusion**, Stage 2 warrants Level 3.

---

# 3. PMC10163645 — Heliyon (2023)

**DOI:** [10.1016/j.heliyon.2023.e15741](https://doi.org/10.1016/j.heliyon.2023.e15741)  
**Candidate:** `TABLE_MEAN_SD_FLIP`  
**Verdict: `DOWNGRADE TO LEVEL-2`**

## 3.1 Direct XML-DOM verification

[Archived XML](raw_sources/PMC10163645.xml) — `table-wrap[@id="tbl3"]`

The exact caption, including its typographical error, reads:

> Comparison of arterial Lac, PaO2, and PaCO2 on the1nd hour after extubation between the study and control group.

The table contains:

| Measurement | Study (n=33) | Control (n=34) | Printed P |
|---|---:|---:|---:|
| Lac (mmol/L) | 1.31 ± 0.06 | 1.86 ± 0.14 | .189 |
| PaO₂ (kPa) | 18.40 ± 1.14 | 19.42 ± 1.37 | .681 |
| PaCO₂ (kPa) | 6.58 ± 0.54 | 5.92 ± 0.34 | .347 |

The footnote expressly concludes:

> There was no statistically significant difference between groups.

Section 4.3 repeats this conclusion for all three measurements.

### The SD convention is established independently of Table 1

Table 1 states “Reported as Mean ± SD.”

More importantly, Section 3.1 explicitly specifies:

> Continuous data were analyzed with a Student t-test for normally distributed values and a Mann-Whitney U test for non-normally distributed values and presented as mean ± standard deviation.

Thus, the entire article's stated reporting convention is mean ± SD.

The methods also allow one-way or two-way ANOVA with post hoc correction for multiple-group analyses. Table 3 itself contains two independent groups at one reported time point.

## 3.2 Independent Student and Welch recomputation

Using the displayed sample SDs and two-sided tests:

| Measurement | Printed P | Student t(65) | Student P | Welch t | Welch df | Welch P |
|---|---:|---:|---:|---:|---:|---:|
| Lac | .189 | −20.787435 | **2.033 × 10⁻³⁰** | −21.005812 | 45.009 | **6.809 × 10⁻²⁵** |
| PaO₂ | .681 | −3.307451 | **.001537** | −3.316573 | 63.534 | **.001510** |
| PaCO₂ | .347 | 6.005689 | **9.468 × 10⁻⁸** | 5.966474 | 53.660 | **1.969 × 10⁻⁷** |

All three cross the significance threshold under either conventional parametric analysis.

All three remain significant after Bonferroni correction across the three measurements.

## 3.3 Could Table 3 actually report SE?

I explicitly converted the reported quantities to SDs using \(s_i=SE_i\sqrt{n_i}\) and repeated both analyses.

| Measurement | Printed P | Student t(65) | Student P | Welch t | Welch df | Welch P |
|---|---:|---:|---:|---:|---:|---:|
| Lac | .189 | −3.572968 | **.000671** | −3.610927 | 44.681 | **.000768** |
| PaO₂ | .681 | −0.570604 | .570235 | −0.572303 | 63.249 | .569146 |
| PaCO₂ | .347 | 1.040890 | .301783 | 1.034285 | 54.149 | .305600 |

The SE interpretation restores nonsignificance for PaO₂ and PaCO₂, although it does not reproduce their exact printed p-values.

**Lactate remains highly significant even under the SE interpretation.**

Allowing the means and SEs to vary throughout their rounding intervals, the least favorable Welch calculation still gives approximately p = .001415.

Consequently, an undocumented switch from SD to SE cannot by itself account for the lactate discrepancy.

## 3.4 Could Mann–Whitney U explain the results?

This deserves particularly careful treatment because Mann–Whitney is explicitly authorized by the Methods.

Means and SDs ordinarily do not determine ranks. Parametric disagreement alone is therefore insufficient to declare all three printed p-values impossible.

### A. Lactate under the stated SD convention

Here the separation is sufficiently extreme to establish a mathematical bound.

Let \(X\) and \(Y\) be independent uniform draws from the observed study and control samples. Their empirical probability of reversed ordering satisfies Cantelli's inequality:

\[
P(X\geq Y)
\leq
\frac{V}{V+(\bar Y-\bar X)^2},
\]

where

\[
V=\frac{32}{33}s_X^2+\frac{33}{34}s_Y^2.
\]

Using the most favorable rounding values for explaining nonsignificance:

- Minimum mean separation = 0.540.
- Maximum study SD = 0.065.
- Maximum control SD = 0.145.

This yields:

\[
P(X\geq Y)\leq0.077518.
\]

Among \(33\times34=1122\) cross-group comparisons, this permits fewer than 87 reversed or tied pairs.

Under the Mann–Whitney null:

\[
E(U)=561,\qquad SD(U)\approx79.74.
\]

Even conservatively allowing \(U=87\), the continuity-corrected normal approximation gives:

\[
p\leq2.881\times10^{-9}.
\]

I also computed the exact untied null distribution by dynamic programming. For \(U\leq86\), the two-sided tail probability is approximately \(3.592\times10^{-11}\).

The printed lactate p-value of .189 is therefore incompatible with an ordinary Mann–Whitney analysis under the reported SD convention. Ties cannot explain the needed increase in the usual asymptotic p-value.

### B. PaO₂ and PaCO₂ under the stated SD convention

For these measurements, the same strong mathematical exclusion does not hold.

I constructed synthetic samples preserving the displayed group moments, using rounding latitude where necessary, and tested them with SciPy's asymptotic, tie-corrected Mann–Whitney test without continuity correction.

| Measurement | Constructed smaller U | Reproduced P | Printed P |
|---|---:|---:|---:|
| PaO₂ | 529 | .6810004 | .681 |
| PaCO₂ | 486 | .3469143 | .347 |

These are mathematical counterexamples to the proposition that the published p-values are impossible from the supplied means and SDs.

The constructed samples are deliberately unusual. They establish compatibility, without establishing that the authors actually used these distributions or tests.

### C. Could an undocumented SE convention combined with Mann–Whitney explain everything?

Yes, mathematically.

Under the SE interpretation, I could also construct synthetic lactate observations with the corresponding means and implied sample SDs, yielding \(U=459\) and p = .1890001. Similar constructions recover the other two published p-values under the same SE convention.

This is the strongest possible benign explanation I found. It requires both an undocumented departure from the explicit SD reporting convention and particular underlying rank distributions.

Consequently:

- The lactate discrepancy is confirmed under the article's stated reporting convention.
- The two gas discrepancies are confirmed for parametric testing but remain individually explainable by the documented nonparametric alternative.
- Even the most favorable SE explanation would imply a material reporting error.

## 3.5 Other sensitivity checks

Excluding the two study participants requiring reintubation and using \(n=31\) versus 34, while retaining the printed means and SDs, gives:

| Measurement | Welch t | df | P |
|---|---:|---:|---:|
| Lac | −20.898810 | 45.599 | 5.426 × 10⁻²⁵ |
| PaO₂ | −3.272906 | 62.503 | .001736 |
| PaCO₂ | 5.832161 | 49.704 | 4.059 × 10⁻⁷ |

The article does not identify a paired design, baseline-adjusted blood-gas comparison, or repeated-measures model for this table. No baseline gas summaries are supplied.

None of those explanations is supported by the XML.

## 3.6 Does this overturn the primary feasibility or safety conclusion?

Section 3, entitled “Outcomes,” is unambiguous:

> The primary outcome was the immediate extubation rate of patients in the operating room.

The sample-size calculation also specifies a clinically significant difference in immediate extubation rate.

The published outcomes include:

- All 33 study participants initially extubated in the operating room.
- Two required reintubation.
- Successful operating-room extubation in 31/33 participants (93.9%).
- No control-group participant met the operating-room extubation criteria.
- Two respiratory complications among controls and none among study participants.

Independent exact comparisons give:

| Outcome | Study | Control | Two-sided Fisher P |
|---|---:|---:|---:|
| Successful OR extubation | 31/33 | 0/34 | 4.428 × 10⁻¹⁷ |
| Initial OR extubation | 33/33 | 0/34 | 7.029 × 10⁻²⁰ |
| Reported respiratory complications | 0/33 | 2/34 | .492537 |

The respiratory-complication result broadly agrees with the published .492.

The blood-gas discrepancies undermine the specific assertion of similar post-extubation physiology. They do not establish that immediate extubation was infeasible or that the intervention caused clinically important harm.

The direction of the differences also matters. Lactate is lower in the study group, while PaCO₂ is higher and PaO₂ is lower. Statistical differences alone cannot establish the clinical consequences.

The authors themselves acknowledge insufficient power for conclusions about respiratory complications.

**Verdict: `DOWNGRADE TO LEVEL-2`.**

This is a material secondary safety and statistical-reporting discrepancy. The explicitly designated primary feasibility endpoint survives.

---

# Final adjudication

| Paper | Confirmed discrepancy | Effect on headline conclusions | Strict verdict |
|---|---|---|---|
| **PMC11924782** — BMC Pediatrics | Weight p = .006 → .478714. Gain and ANCOVA alternatives fail the claimed pairwise pattern. | Sole significant anthropometric benefit and claimed superiority of both interventions lose support. | **LEVEL-3 ACCEPT** |
| **PMC7840267** — BioMed Research International | Stage 2 conception p < .0001 → .145201 or .537351. Pregnancy p = .015 → .448454. Inconsistent totals. | Explicit Stage 2 superiority claim collapses. Stage 1 pregnancy benefit survives. | **LEVEL-3 ACCEPT** |
| **PMC10163645** — Heliyon | Lactate p = .189 → 6.809 × 10⁻²⁵ under Welch, or .000768 if SE. Other gases have plausible rank-test explanations. | Secondary physiological comparison undermined. Primary immediate-extubation finding survives. | **DOWNGRADE TO LEVEL-2** |

**Final tally: 2 Level-3 accepts, 1 Level-2 downgrade, 0 rejections.**

These verdicts concern the reproducibility and inferential consequences of the published statistics. They do not establish the origin of the discrepancies or imply research misconduct.
