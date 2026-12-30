# Independent statistical referee report on the four Level-3 claims

VERDICT: REVISE

Three findings survive at Level 3 with specific limits. The fourth, SG2, warrants a serious data query. Its baseline statistics do not establish that randomisation failed or that investigators deliberately masked differences.

| Case | Verdict | Finding that survives review |
| --- | --- | --- |
| SG1 · PMC8090899 | ACCEPT_LEVEL_3 | Both abstract safety comparisons lose significance under the stated test. The observed direction stays the same. |
| SG2 · PMC13341338 | DOWNGRADE_LEVEL_2 | Seven additional nominal differences emerge at 30 per arm. A strong pattern consistent with 17 per arm has an exception. The combined test does not diagnose allocation failure. |
| SG3 · PMC11742681 | ACCEPT_LEVEL_3 | The headline NLR result is incompatible with the adjusted means and SEs as labelled, even allowing covariance. MDA has a separate Table 4 discrepancy. |
| SG4 · PMC2858197 and NCT00135330 | ACCEPT_LEVEL_3 | The main abstract omits the nonsignificant primary comparison while reporting favourable secondary results. The full paper discloses the outcome. |

I used Level 3 for a directly demonstrable discrepancy affecting an abstract claim or disclosure of the main trial comparison. I used Level 2 for a material reporting problem whose stronger interpretation depends on unresolved assumptions. These grades concern the published record. They do not establish misconduct, treatment efficacy or clinical equivalence.

## Scope and independence

I read [the claims file](verified_smoking_guns.json) and independently parsed the four JATS XML articles and the registry JSON with `.venv/bin/python` (Python 3.14.9, SciPy 1.18.1). I used no network, study verification code or other referee output. Each source's SHA-256 matched its corresponding entry. I extracted the table cells, footnotes, methods, results and complete article abstracts directly, checking registry group IDs against their titles. The four XML files identify research articles and contain no linked `related-article` notice. An offline snapshot cannot certify current correction or retraction status. Corpus counts and other cases are outside this review.

Unless specified, tests are two-sided and significance means nominal p < 0.05. Calculations use displayed values at full printed precision before rounding the results. Only aggregate data are available.

## 1. SGLT2 inhibitor safety · ACCEPT_LEVEL_3

[PMC8090899](../raw_sources/xml/PMC8090899.xml) · Materials and methods, Data analysis · Results · Table 3 (`TAB3`) · Abstract

The authors call safety secondary, specify chi-square for secondary endpoints and repeat both p-values in the abstract and Results. Their methods say “from baseline” but the abstract compares the two groups directly. Table 3 gives 155 empagliflozin and 150 dapagliflozin recipients after 16 and 21 dropouts. I used each row as a binary participant outcome, as implied by the percentages. Each pair below gives events and non-events.

| Outcome | Dapagliflozin | Empagliflozin | Printed p | Pearson χ² (1 df) | Pearson p | Yates p | Fisher p |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| UTI | 14, 136 | 7, 148 | .002 | 2.75915 | .096700 | .151317 | .115516 |
| Genital infection | 11, 139 | 6, 149 | .001 | 1.73631 | .187607 | .285491 | .218255 |

| Outcome | Risks, dapagliflozin vs empagliflozin | Odds ratio (95% CI) | Risk ratio (95% CI) |
| --- | --- | --- | --- |
| UTI | 9.33% vs 4.52% | 2.176 (0.853–5.553) | 2.067 (0.858–4.978) |
| Genital infection | 7.33% vs 3.87% | 1.965 (0.708–5.457) | 1.894 (0.719–4.993) |

I used log-Wald intervals. For cells a,b and c,d in the order shown, the log odds ratio variance is the sum of all four reciprocals. The log risk ratio variance is 1/a − 1/150 + 1/c − 1/155. The article prints 3.8% for 6/155, which rounds to 3.9%. This has no bearing on count-based inference.

The smallest expected event count exceeds eight. Even a directional Fisher test favouring greater dapagliflozin risk gives .075105 and .142719. Holding events fixed and using the implied randomised denominators of 171 each gives Pearson p = .114865 and .213503, a sensitivity check only. No participant-level follow-up or alternative adjusted analysis is provided to justify the printed comparisons. **Both significance claims fail.** The risks remain numerically higher with dapagliflozin and both intervals are wide. The overall efficacy claim was outside this test.

## 2. Tirzepatide plus metformin · DOWNGRADE_LEVEL_2

[PMC13341338](../raw_sources/xml/PMC13341338.xml) · Study Design · Sample Size and Statistical Analysis · §3.1 · Tables 1–2 (`dom70966-tbl-0001`, `dom70966-tbl-0002`)

The paper describes computer-generated 1:1 block allocation with independent sequence custody, 30 enrolled per arm and 28 completers per arm. Section 3.1 singles out total fat mass as the only baseline difference. Table 1 has **26 mean ± SD rows**, eight median/IQR rows and one binary obesity row. The methods allow independent t or Mann–Whitney tests without a row-by-row key. Means and SDs permit checking the t-test interpretation. Ranks cannot be recovered from these summaries. Obesity, 14/30 vs 21/30, gives Pearson χ² = 3.36, p = .066798, consistent with the printed .067 at 30.

### Full baseline recalculation

For equal arm sizes n, the absolute t statistic is |COM − MET|√[n/(s₁² + s₂²)]. Student uses 2n − 2 df. Welch uses (n − 1)(s₁² + s₂²)²/(s₁⁴ + s₂⁴). Bold rows cross .05 under both tests at 30. The table includes all 11 rows selected in the claims file and every additional mean/SD row.

| Variable | MET | COM | Printed p | Student 30 | Welch 30 | Student 17 | Welch 17 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Age (years) | 28 ± 4 | 29 ± 3 | 0.683 | 0.27785 | 0.27820 | 0.41569 | 0.41617 |
| **Weight (kg)** | 70.3 ± 6.7 | 75.9 ± 9.2 | 0.053 | 0.00919 | 0.00941 | 0.05087 | 0.05168 |
| **BMI (kg/m2)** | 28.07 ± 1.67 | 29.79 ± 3.22 | 0.061 | 0.01189 | 0.01277 | 0.05935 | 0.06230 |
| **WC (cm)** | 86.30 ± 7.51 | 90.44 ± 7.81 | 0.125 | 0.04075 | 0.04076 | 0.12499 | 0.12501 |
| WHR | 0.90 ± 0.05 | 0.89 ± 0.06 | 0.551 | 0.48593 | 0.48602 | 0.60120 | 0.60132 |
| SBP (mmHg) | 124.29 ± 6.01 | 126.47 ± 9.55 | 0.432 | 0.29436 | 0.29517 | 0.43157 | 0.43266 |
| DBP (mmHg) | 80.76 ± 3.78 | 82.06 ± 5.17 | 0.411 | 0.27082 | 0.27124 | 0.40884 | 0.40941 |
| TG (mmol/L) | 2.10 ± 0.77 | 2.17 ± 0.99 | 0.827 | 0.76093 | 0.76099 | 0.81946 | 0.81955 |
| **TC (mmol/L)** | 4.98 ± 0.74 | 5.54 ± 0.91 | 0.061 | 0.01135 | 0.01146 | 0.05772 | 0.05808 |
| HDL-C (mmol/L) | 1.30 ± 0.31 | 1.41 ± 0.19 | 0.227 | 0.10291 | 0.10402 | 0.22131 | 0.22315 |
| **LDL-C (mmol/L)** | 2.73 ± 0.80 | 3.19 ± 0.63 | 0.067 | 0.01630 | 0.01647 | 0.07173 | 0.07223 |
| OGTT-2h (mmol/L) | 8.40 ± 1.68 | 8.73 ± 1.83 | 0.588 | 0.46979 | 0.46981 | 0.58769 | 0.58772 |
| OGIRT-2h (mU/L) | 182.22 ± 103.48 | 213.34 ± 96.08 | 0.370 | 0.23229 | 0.23232 | 0.37032 | 0.37035 |
| DHEA-S (μg/dL) | 306.06 ± 100.64 | 273.94 ± 81.23 | 0.313 | 0.17900 | 0.17924 | 0.31352 | 0.31386 |
| E2 (pg/mL) | 43.95 ± 11.88 | 41.88 ± 12.22 | 0.620 | 0.50853 | 0.50853 | 0.61995 | 0.61995 |
| TEST (ng/dL) | 68.82 ± 15.67 | 60.91 ± 19.54 | 0.202 | 0.08900 | 0.08925 | 0.20218 | 0.20261 |
| LH (mIU/mL) | 13.67 ± 7.35 | 12.09 ± 6.63 | 0.513 | 0.38557 | 0.38561 | 0.51516 | 0.51521 |
| FSH (mIU/mL) | 6.37 ± 1.39 | 6.06 ± 1.66 | 0.562 | 0.43610 | 0.43620 | 0.55911 | 0.55923 |
| LH/FSH | 2.08 ± 0.91 | 2.09 ± 1.23 | 0.783 | 0.97157 | 0.97158 | 0.97867 | 0.97868 |
| FAI (%) | 8.09 ± 4.39 | 6.45 ± 3.27 | 0.226 | 0.10622 | 0.10666 | 0.22572 | 0.22645 |
| **hs-CRP (mg/L)** | 3.37 ± 1.05 | 4.06 ± 1.17 | 0.081 | 0.01943 | 0.01947 | 0.07975 | 0.07986 |
| AMH (ng/mL) | 6.33 ± 2.87 | 7.84 ± 3.09 | 0.151 | 0.05467 | 0.05469 | 0.14964 | 0.14969 |
| ADP (mg/L) | 10.12 ± 4.24 | 9.77 ± 4.02 | 0.810 | 0.74402 | 0.74402 | 0.80650 | 0.80650 |
| **VAT (cm2)** | 137.06 ± 36.50 | 162.65 ± 42.80 | 0.070 | 0.01559 | 0.01567 | 0.06984 | 0.07007 |
| Total fat mass (g) | 27178.71 ± 3930.66 | 31036.94 ± 4265.49 | 0.010 | 0.00058 | 0.00058 | 0.00990 | 0.00993 |
| Total lean mass (g) | 42597.76 ± 4815.60 | 44733.65 ± 6062.69 | 0.264 | 0.13622 | 0.13650 | 0.26381 | 0.26424 |

### What the denominator pattern establishes

- **Seven flips are reproducible.** COM started 5.6 kg heavier, with BMI higher by 1.72, waist by 4.14 cm, TC by 0.56, LDL-C by 0.46, hs-CRP by 0.69 and VAT by 25.59 cm². Even maximising the pooled p-values over ordinary rounding intervals at n = 30, the largest among the seven is .04135 (waist). Only total fat mass clears .05/26 = .00192, an illustrative multiplicity check.
- **Seventeen is a striking fit.** I scanned equal n from 2 through 100. For each mean and SD I allowed half a unit in its last printed place, preserving trailing zeros. Minimum p uses the largest absolute mean gap and smallest SDs. Maximum p uses the smallest attainable gap and largest SDs. I checked overlap with printed p ± .0005. The best pooled fit is 25/26 at 17, followed by 9/26 at 16 and 7/26 at 18. At 30 only age and WHR fit. Median absolute p error at the printed centres is .00151 at 17 vs .11224 at 30. Total lean mass is particularly informative, giving .263804–.263809 at 17 for a printed .264.
- **“Every single continuous” is false.** Only 10/26 pooled results at 17 match to three decimals without allowing input rounding. Age and WHR are coarsely rounded. Even with rounding, LH/FSH gives p > .9571 at 17 and > .9429 at 30 against .783. Eight further continuous rows are medians. The paper leaves open rank testing, missing observations and transcription or version errors. The pattern cannot identify the actual sample sizes or intent.
- **A separate internal check strengthens the data query.** If Table 2's 28 COM baseline records are a subset of Table 1's 30, their triglyceride sum of squared deviations must fit inside the full group's. Even allowing rounding, 27 × 1.125² = 34.172 exceeds 29 × 0.995² = 28.711. This cannot hold for the same measurements under ordinary sample SDs. Conversely, the primary weight-change contrast in Table 2 (−1.7 ± 2.5 vs −10.4 ± 3.5 kg) still gives pooled p = 5.84 × 10⁻¹⁵ at 28 per arm. The baseline discrepancy alone does not reverse that result.

### Carlisle–Stouffer challenge

I used Z = Σ Φ⁻¹(1 − pᵢ)/√k with two-sided baseline t-test pᵢ, then 2Φ(−|Z|). This scores an excess of small p-values without aligning effect directions. The following tail areas assume independent uniform p-values.

| Inputs | k | Z | Nominal two-sided p |
| --- | ---: | ---: | ---: |
| Printed p, mean/SD rows | 26 | 2.7161 | .006606 |
| Student at 17 | 26 | 2.6044 | .009204 |
| Student at 30 | 26 | 4.9945 | 5.898 × 10⁻⁷ |
| Welch at 30 | 26 | 4.9816 | 6.307 × 10⁻⁷ |
| Student at 30, omit age | 25 | 4.9756 | 6.505 × 10⁻⁷ |
| Student at 30, omit LH/FSH | 25 | 5.4743 | 4.392 × 10⁻⁸ |

The JSON's p = 3.888376 × 10⁻⁹ corresponds to Z = 5.888873, so its normal-tail conversion checks out. **I could not reproduce its 25-variable Z from the source.** At the printed centres the largest Z across all 26 leave-one-out pooled calculations is 5.4743. The JSON does not specify the full inclusion list, Monte Carlo model, seed or aggregation rule.

I independently simulated rounding uncertainty with 100,000 draws, NumPy `default_rng(20261229)`, independent uniforms over the half-unit intervals, drawing four 100000 × 26 arrays in order MET mean, MET SD, COM mean, COM SD, in table order. At 30 per arm the pooled Z median was 4.975 (central 95% range 4.612–5.257). Excluding LH/FSH after drawing gave 5.463 (5.101–5.737). These are rounding sensitivities. They do not simulate the allocation process or estimate an empirical tail near 10⁻⁹.

Weight, BMI, waist, fat mass and VAT overlap biologically, as do TC and LDL-C. The joint distribution and block assignments are unavailable. With equal pairwise correlation ρ among the **transformed scores**, the independent Z must be divided by √[1 + (k − 1)ρ]. Even the claimed 5.8889 would yield p = .0145 at ρ = .20 and .0548 at .35. These illustrate sensitivity, with no estimate of ρ implied. Screening many articles further limits interpretation. Obtain the row-specific denominators, test output, participant-level baseline data and allocation records before attributing the discrepancy to randomisation.

## 3. Intermittent fasting · ACCEPT_LEVEL_3

[PMC11742681](../raw_sources/xml/PMC11742681.xml) · Abstract (`Abs1`) · Statistical analysis · Results · Tables 3 and 4 (`Tab3`, `Tab4`)

The paper used 22 participants per arm under intention to treat, with 38 completers and regression imputation. Table 3 gives repeated-measures ANOVA. Table 4 gives baseline-adjusted ANCOVA and labels the entries mean ± SE. The Results paragraph calls the same values mean (SD) and later lists NLR among nonsignificant end-of-study comparisons. It is possible to test different hypotheses at follow-up and for changes. The abstract draws on different columns across outcomes.

| Marker | Table 3 IF before → after | Control before → after | Time × group p | Table 4 IF vs control | Table 4 p | Abstract p |
| --- | --- | --- | ---: | --- | ---: | ---: |
| NLR | 1.73 ± .5 → 1.62 ± .54 | 1.95 ± .84 → 1.96 ± .91 | .51 | −.11 ± .21 vs .008 ± .83 | .018 | .018 |
| MDA (µM) | .04 ± .004 → .03 ± .01 | .04 ± .007 → .04 ± .005 | .02 | −.01 ± .01 vs −.002 ± .09 | <.001 | .02 |
| Catalase (µM) | .16 ± .01 → .18 ± .03 | .15 ± .01 → .15 ± .01 | .004 | .02 ± .03 vs −.008 ± .01 | .016 | .004 |

### Independent-arm checks on Table 4

For displayed spreads a,b I divided the absolute mean gap by √(a² + b²) if SE, or √[(a² + b²)/22] if SD. The JSON's SE numbers use Welch degrees of freedom. I also show 42 df for comparison.

| Marker | Gap | SE, Welch p | SE, 42 df p | SD, Student p | SD, Welch p |
| --- | ---: | ---: | ---: | ---: | ---: |
| NLR | .118 | .89154 | .89104 | .52150 | .52420 |
| MDA | .008 | .93042 | .93002 | .68071 | .68270 |
| Catalase | .028 | .38416 | .38096 | .00016 | .00032 |

All three sets of JSON calculations reproduce. **These are diagnostic comparisons.** A difference between the unadjusted interaction and adjusted ANCOVA can be legitimate. Reproducing the exact ANOVA needs paired covariance, and ANCOVA can correlate adjusted estimates. The following checks address that objection.

### What adjustment could explain

**SE interpretation.** For adjusted means on the same linear scale, the contrast SE is √(a² + b² − 2ρab) ≥ |a − b| for any valid covariance. For NLR it is at least .62, so |t| ≤ .1903. For MDA it is at least .08, so |t| ≤ .1000. The reported tests would require SEs about .04788 and below .00226 respectively at 41 df. Even rounding means and SEs in the most favourable directions, the bounds are .1235/.610 = .2025 and .0135/.070 = .1929. Neither can yield the printed p. Catalase gives |t| ≤ 1.40 at the printed centres, but rounding is too coarse to make the same categorical claim.

**SD interpretation.** If the spreads describe raw changes, the control MDA change SD cannot exceed the sum of before and after SDs. Even under rounding, .085 exceeds .0075 + .0055 = .013. For NLR, testing the Table 3 raw change gap of .12 with .21 and .83 as change SDs gives p = .51450, consistent with .51. A baseline-adjusted model deserves its own check.

For a common-slope ANCOVA of change on arm and baseline using these same 44 records, let X, Y and D be the sums across arms of the two baseline, follow-up and change variances respectively. By the variance identity the within-arm slope is b = (Y − X − D)/(2X). At the printed NLR values, X = .9556, Y = 1.1197, D = .7330 and b = −.2977. The adjusted difference is −.12 − b(−.22) = −.1855. Its SE is √{[21(D − b²X)/41] [2/22 + .22²/(21X)]} = .1760, giving p ≈ .2982. Even allowing half-unit rounding, X lies in [.899725, 1.016525], Y in [1.10525, 1.13425] and D in [.72265, .74345]. Thus |b| ≤ .364, the adjusted gap is at most .14 + .23 × .364, and the SE is at least .1654. This bounds |t| below 1.36.

The methods also permit log transformation without identifying individual variables. Different scales, model outputs paired with descriptive summaries, or decimal errors could explain the reporting problem. If the SDs describe adjusted quantities instead of raw changes, the raw-change identities need not apply. **Retain the NLR reporting contradiction under the table's labels.** Ask for the analysis scale, adjusted contrast with SE and corrected tables. The abstract uses .02 for MDA and .004 for catalase, both from Table 3. The Table 4 errors do not by themselves overturn those two abstract results.

## 4. Exenatide plus rosiglitazone · ACCEPT_LEVEL_3

[PMC2858197](../raw_sources/xml/PMC2858197.xml) · Abstract (`abstract1`) · Experimental design · Statistical analyses · Tables 1–2 (`T1`, `T2`) · [NCT00135330](../raw_sources/ctgov/NCT00135330.json)

**Trial and contrast.** The article registration link contains NCT00135330. The registry references PMID 20107105 and DOI 10.2337/dc09-1521. The paper reports the randomised three-arm trial, identifies the glucose-potentiated arginine-stimulated incremental insulin AUC (ASI-iAUC) as primary and names EXE+ROSI vs ROSI as the powered comparison. The registry's `protocolSection.outcomesModule.primaryOutcomes` names only the 20-week hyperglycaemic clamp ASIiAUC change. In `resultsSection.outcomeMeasuresModule.outcomeMeasures`, the only analysis of the sole PRIMARY outcome compares OG001 with OG002 by ANCOVA, p = .282. That p-value applies only to this pair.

| Registry group | Treatment | Registry n | Table 2 clamp n | Registry baseline ± SE | Registry change ± SE | Table 2 change ± SE |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| OG000 | EXE | 17 | 16 | 643.40 ± 106.71 | 747.26 ± 187.40 | 747 ± 187 |
| OG001 | EXE+ROSI | 18 | 18 | 686.41 ± 103.70 | 194.68 ± 181.59 | 195 ± 182 |
| OG002 | ROSI | 15 | 16 | 786.12 ± 113.60 | −99.85 ± 200.04 | −100 ± 200 |

**Independent numerical reconstruction.** I used the registry denominators because the baseline SEs imply nearly identical pooled variances nᵢ SEᵢ² (193,579, 193,566, 193,574). The XML's 16/18/16 gives 182,192, 193,566 and 206,479 instead. Both sources total 50 with paired clamp results. The abstract's 73 describes participation in clamp procedures.

Assuming a common-slope, equal-error ANCOVA on the displayed change scale, denote baseline means by xᵢ, their n-weighted mean by x̄, baseline SEs by sᵢ and adjusted change SEs by eᵢ. I reconstructed within-arm Sxx = Σ(nᵢ − 1)nᵢsᵢ² = 9,097,941.30. Each eᵢ²/[1/nᵢ + (xᵢ − x̄)²/Sxx] estimates the same residual variance. The three estimates are 593,251, 593,274 and 593,269. Using their mean for MSE, the contrast SE is √{MSE[1/nᵢ + 1/nⱼ + (xᵢ − xⱼ)²/Sxx]}. With 50 − 4 = 46 df I obtain the following.

| Table 2 column order | Change difference | Reconstructed SE | Two-sided p | Printed p |
| --- | ---: | ---: | ---: | ---: |
| EXE vs EXE+ROSI | 552.58 | 260.73 | .039485 | .039 |
| EXE vs ROSI | 847.11 | 275.28 | .003514 | .004 |
| **EXE+ROSI vs ROSI** | **294.53** | **270.48** | **.281860** | **.282** |

The primary t = 1.08892 and approximate 95% CI is −249.91 to 838.97 µIU·min/mL. The registry describes a week-20/baseline ratio in `analyses[0].groupDescription`, and the paper's power calculation mentions a log ratio. The posted values and Table 2 show changes. The reconstruction verifies numerical consistency on the change scale. The precise fitted ratio model cannot be recovered from these data. The registry first posted results in 2009 according to its estimated date and was updated in 2015. This snapshot cannot establish the full history of the original registration.

**Abstract audit.** I read the objective, design, results and conclusion for the endpoint and equivalent wording. The abstract mentions clamps and β-cell function, but gives neither the arginine-stimulated endpoint nor a description of its nonsignificant combination-vs-ROSI result. It reports favourable A1C, weight, first- and second-phase secretion and insulin sensitivity results. These secretion phases are distinct from ASI-iAUC. Table 1 gives A1C p = .016 vs EXE and .039 vs ROSI for combination therapy. The registry lists HbA1c as secondary and reports .039 from a repeated-measures mixed model. Its covariance data are unavailable for an exact refit. The abstract's M-value p = .014 compares combination with EXE. Table 2 also gives .252 for the first-phase change comparing combination with ROSI, so the abstract's “at week 20” language should not be assumed to describe change tests.

**Retain the omission finding only.** Table 2 gives the null primary contrast explicitly, and the Results discuss significant ASI-iAUC comparisons involving EXE alone. The primary result is missing from the main abstract. This establishes selective emphasis in that summary without demonstrating endpoint switching, suppression from the full paper or a globally null trial.

## Required revisions

1. Replace the four-case Level-3 count with three under the criteria above. Describe SG1 as loss of statistical significance, preserving the estimates and uncertainty.
2. Reclassify SG2 as a denominator and baseline reporting discrepancy. Remove the universal match, intentional masking and failed-randomisation assertions. Supply the variable list and simulation specification if retaining a combined screen.
3. Ground SG3 in the incompatibility of the labelled estimates with their tests. Separate the adjusted NLR result from the unadjusted MDA and catalase abstract results.
4. Name the SG4 comparator and location of the omission. Flag the denominator and scale ambiguities alongside the numerical agreement.
