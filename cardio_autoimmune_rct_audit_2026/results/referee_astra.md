# Independent statistical referee report

**Release verdict — REVISE.** Retain one of the three papers as a confirmed Level 3 finding. The numerical discrepancies in the other two papers warrant correction, but the evidence falls short of reversing their conclusions or invalidating the primary efficacy result.

| Paper | Randomized → analyzed, intervention / control | Verdict | Decisive evidence |
|---|---|---|---|
| [PMC10996115](../raw_sources/xml/PMC10996115.xml) · STEMI | 90 / 89 → 90 / 89 | **LEVEL-3 ACCEPT** | All four claimed component differences lose significance. The required joint endpoint cannot be reconstructed and its printed percentages cannot come from the stated denominators. |
| [PMC12870050](../raw_sources/xml/PMC12870050.xml) · blood pressure | 82 / 84 → 74 / 70 | **LEVEL-2 REVISE** | The primary AKI analysis reproduces. The secondary urine and pneumonia results contain material errors. The pooled urine threshold cannot adjudicate the abstract's time-specific score claims. |
| [PMC11520686](../raw_sources/xml/PMC11520686.xml) · anesthesia | 40 / 40 → 36 / 36 | **LEVEL-2 REVISE** | Baseline CRP contradicts the text. Both CRP test statistics fail, but lower postoperative CRP and the principal recovery findings reproduce. The effect on change remains uncertain. |

## Scope and decision rule

I read the local JATS files, extracted their tables and ran the initial SciPy comparisons before opening [verified_level3_report.json](verified_level3_report.json). I then checked all 15 listed comparisons and tested alternative explanations. The source is aggregate publication data. It cannot establish what happened to individual patients, the validity of randomization, or author intent. I did not audit the corpus totals, registrations, external comments or publication-update fields.

I count a claim as reversed when the stated comparison no longer supports a conclusion the paper actually draws. A primary-outcome breakdown also qualifies if the reported evidence cannot sustain the efficacy assessment defined in Methods. For a paper with several primary measures, I ask whether the error defeats the treatment inference on the affected measure. A wrong baseline test alone is insufficient. All significance decisions below use nominal two-sided 0.05 unless specified. Loss of significance leaves benefit uncertain. It does not establish equivalence or harm.

**Verification.** Python 3.12.13 and SciPy 1.18.1 ran under `python3`. I used Pearson χ² without continuity correction, Yates, two-sided Fisher and the pooled two-proportion z test. The latter gives the same P as Pearson. For means I used independent Student and Welch tests. Two-group ordinary ANOVA gives F = t² for the pooled test. Confidence limits use 1.96 standard errors on the log scale for risk ratios (RR) and the unpooled original scale for risk differences (RD). Results derived from rounded summaries are conditional on those summaries.

The detailed JSON fields for the 11 binary comparisons reproduce to the displayed precision, including the RR and RD intervals under those formulas. The four sets of continuous test fields also reproduce under the JSON's sample-size assumptions. The main problems concern interpretation, denominators and discrepancies between the JSON prose and its own entries. Appendix A preserves the XML wording and all 16 tables. Appendix B gives runnable Python for the central checks.

## 1. PMC10996115 — LEVEL-3 ACCEPT

Journal of Cardiothoracic Surgery (2024) · DOI 10.1186/s13019-024-02699-7 · PMID 38580976

**What was tested.** Sec5 and Sec11 give 90 receiving pre-dilatation plus intracoronary pro-UK (ICPpD) and 89 receiving pro-UK alone (ICP). Table 4 prints ICP first. I put ICPpD first below. Sec6–7 define **one composite**. Sec7 says “In this study, the patient had to meet all of the mentioned four criteria to achieve the primary endpoint.” These are TFG 3, TMPG 3 and complete ST resolution (STR) at both 30 and 90 minutes. Sec9 specifies intention-to-treat, χ² or Fisher for nominal outcomes, one-way ANOVA for continuous variables and separate Kaplan–Meier/log-rank analysis. The abstract highlights TMPG and both STR times. Sec13 adds TFG and claims significant differences in each component.

**Table 4.** These are the exact counts and reported P values for the eight JSON rows. The paper supplies no RR for these rows. The final two columns give the more favorable one-sided pooled z and Fisher P values, as sensitivity checks only.

| Outcome | ICPpD /90 | ICP /89 | Printed P | χ²(1) | Pearson P | Yates P | Fisher P | One-sided z / Fisher P |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TMPG 3 | 70 | 61 | 0.013 | 1.94613 | .163005 | .220081 | .180045 | .081502 / .109950 |
| Complete STR 30 min | 31 | 24 | 0.047 | 1.17568 | .278237 | .356383 | .331663 | .139118 / .178233 |
| Complete STR 90 min | 36 | 28 | 0.044 | 1.42054 | .233314 | .300243 | .275681 | .116657 / .150115 |
| TFG 3 after PTCA | 72 | 63 | 0.017 | 2.04902 | .152304 | .208448 | .168098 | .076152 / .104104 |
| TFG 0 after PTCA | 3 | 6 | 0.031 | 1.08856 | .296789 | .483119 | .329687 | .148395 / .242703 |
| Reperfusion syndrome, total | 34 | 43 | 0.022 | 2.02682 | .154544 | .203127 | .175653 | .077272 / .101502 |
| Premature ventricular contraction | 16 | 24 | 0.031 | 2.17722 | .140068 | .194938 | .154589 | .070034 / .097307 |
| TMPG 1 | 6 | 13 | 0.027 | 2.97345 | .084641 | .138417 | .094952 | .042320 / .068469 |

For the four components in order, the recalculated RRs (95% CIs) are 1.1348 (0.9489–1.3571), 1.2773 (0.8184–1.9935), 1.2714 (0.8543–1.8921) and 1.1302 (0.9546–1.3379). All favor treatment numerically. None excludes 1. The JSON minimum of “≥ 0.085” is a rounded value, with actual minimum 0.084641. One-sided z for TMPG 1 alone crosses .05 among the eight, contrary to the stipulated two-sided rule and still different from .027.

**Could the authors have tested whole distributions?** Table 4 prints distinct P values by category. A single omnibus test cannot provide those separate results. I nevertheless tested each complete distribution. Exact P sums all fixed-margin tables no more probable than the observed table. U uses ordered categories, asymptotic tie correction and continuity correction.

| Categories in order | ICPpD | ICP | Pearson χ² (df) | P | Exact P | U test P |
|---|---|---|---:|---:|---:|---:|
| TFG 0/1/2/3 | 3/4/11/72 | 6/11/9/63 | 5.06124 (3) | .167368 | .170169 | .103233 |
| TMPG 0/1/2/3 | 5/6/9/70 | 7/13/8/61 | 3.58395 (3) | .310036 | .308583 | .134240 |
| STR 30 complete/partial/none | 31/47/12 | 24/46/19 | 2.47680 (2) | .289848 | .292585 | .136036 |
| STR 90 complete/partial/none | 36/49/5 | 28/45/16 | 6.92675 (2) | .031324 | .029477 | .046238 |

**The strongest counterargument is real.** At 90 minutes the entire distribution differs. The ordinal P is close to .044. The “none” row alone gives Pearson .009816 and Fisher .010920 (printed .026). That signal concerns fewer patients with poor resolution. It cannot substantiate the abstract's specific complete-resolution test. Table 4 also prints “&gt; 70%” where the abstract and Sec6–7 use “≥ 70%”. Each set of categories exhausts both arms, and the abstract percentages identify exactly the displayed counts. No boundary reclassification is justified from these data. The other three components fail even under the alternative distribution tests. Adjustment for covariates or a joint model of repeated STR could change an estimate, but the paper specifies neither and provides no joint data. A time interaction would answer a different question.

**The primary endpoint itself.** Sec13 gives 26.2% vs 14.8% and cites Table 4. That table contains no joint count or composite P. Multiplying gives 23.58 and 13.172 patients. Neither percentage is possible to one decimal at N = 90 and 89. The adjacent fractions are 23/90 = 25.6%, 24/90 = 26.7%, 13/89 = 14.6% and 14/89 = 15.7%. The margins alone permit joint counts from 0 to 31 and 0 to 24. Even nearby hypothetical counts of 24 vs 13 give Pearson .04634, Yates .07066 and Fisher .06418, while 23 vs 13 give Pearson .06767. Those are illustrations only. **The joint result is indeterminate.** The Level 3 finding rests on the broken primary reporting and the loss of all four claimed component significances.

**Other evidence.** Table 6 reports combined events 23/90 vs 32/89 (P = .036) and heart failure 19/90 vs 27/89 (P = .039). Binary Pearson P values are .131589 and .157840. Figure 3 separately labels a log-rank P = .039, which event counts alone cannot verify. The abstract reports MACE counts without a P. Sec6 calls MACE exploratory. Some favorable continuous results survive, including LVEF 54.0 ± 9.6 vs 49.0 ± 8.3 (Table 5 P = .023, ANOVA P = .000262). The report should request exact composite counts by arm, denominators, handling of 70% and missing observations, and the original test output.

## 2. PMC12870050 — LEVEL-2 REVISE

BMC Anesthesiology (2026) · DOI 10.1186/s12871-025-03588-9 · PMID 41491434

**Endpoint hierarchy.** Sec12 gives 166 randomized, 82 individualized and 84 usual care. Tables 2–4 analyze 74 and 70 respectively, excluding 8 and 14. The JSON's 144 is the analysis population. Sec9 identifies seven-day creatinine-defined AKI as the primary outcome. Biomarkers and urine measures are secondary. Pneumonia appears under other outcomes and Sec18 calls it potentially a chance finding. The location of UCS above the “Other outcomes” line in Table 4 does not supersede Sec9. Sec10 specifies χ² or Fisher for binary variables, Student or Mann–Whitney for paired or unpaired comparisons, one- and two-way ANOVA with Bonferroni post hoc correction, and two-tailed P ˂ .05.

| Source and event | Individualized vs usual | Printed RR (95% CI) | Printed P | Crude RR (95% CI) | χ²(1) | Pearson / Yates / Fisher P | One-sided z / Fisher P |
|---|---|---|---|---|---:|---|---|
| T4 AKI | 10/74 vs 10/70 | 0.95 (0.42 to 2.13) | 0.893 | 0.9459 (0.4194–2.1335) | .01793 | .893465 / 1 / 1 | .446732 / .541870 |
| T4 UCS &lt;3.5, measurements | 57/148 vs 40/140 | 0.45 (0.34 to 0.56) | &lt;0.01 | 1.3480 (0.9674–1.8782)¹ | 3.18370 | .074376 / .097002 / .081655¹ | .037188 / .048309¹ |
| T4 pneumonia | 7/74 vs 12/70 | 0.33 (0.15 to 0.87) | &lt;0.01 | 0.5518 (0.2305–1.3211) | 1.85411 | .173306 / .264710 / .220375 | .086653 / .132311 |
| T3 phentolamine use | 13/74 vs 7/70 | — | &lt;0.01 | 1.7568 (0.7443–4.1465) | 1.72248 | .189375 / .284002 / .231870 | .094687 / .141902 |

¹ Independence calculation for comparison to the JSON only. The score-level point estimates are descriptive. The intervals and P values ignore pairing.

**Primary result.** AKI RD = −0.772 percentage points (95% CI −12.080 to 10.536), matching −0.8 (−12.1 to 10.5). A joint no-AKI/stage 1/stage 2 test using 64/7/3 vs 60/5/5 gives χ²(2) = .85191, P = .65315. Stage 3 has no events. Stage-specific crude RRs of 1.3243 and .5676 conflict with the printed .60 and .32, but the totals and primary null finding stand. Wide intervals preclude an equivalence claim.

**Which RR?** Table 4 says “Unadjusted Relative risk (95% CI)”. Sec15 calls the AKI, UCS and pneumonia estimates “adjusted relative risk”. No adjustment variables, link, regression model or repeated-measure covariance appear in Sec10. For the specified UCS event, reversing arms gives .7419, complementing the event gives .8608 and doing both gives 1.1617. None yields .45. For pneumonia the reported direction agrees with the counts, but the magnitude fails. The reported RDs in percentage points are 10 (2.4 to 16.3) and −7 (−12 to −1). Direct calculations give +9.94 (−0.90 to 20.78, independence only) and −7.68 (−18.75 to 3.38). An undisclosed adjusted analysis cannot be excluded. The two RRs are inconsistent **as labeled unadjusted**. Calling both directionally inverted or impossible under any model exceeds the evidence. The JSON narrative should also use .097002 for the UCS upper P and the intervals in its own detailed fields.

**The urine denominator matters.** The Table 4 footnote explicitly pools end-of-surgery and 24-hour measurements. Its percentages 38.5% and 28.6% and maxima of two observations per patient identify 148 and 140 measurements. Dividing by 74 and 70 instead gives 77.0% and 57.1% and Pearson P = .01098, a different comparison. A nominally significant one-sided test with that denominator would require two departures from the paper.

- Even before modeling, Sec15 gives individualized medians of 2.3 (IQR 1.8–3.4) and 3.3 (1.8–4.0). With 74 measurements each time, **at least 37 at each time must be below 3.5**. The minimum total of 74 exceeds the printed 57. This contradiction holds even allowing ordinary rounding. The quartiles strengthen it. At least one summary, population or time label needs correction.
- Holding only the threshold totals fixed, I enumerated all 29 × 21 possible counts of patients below threshold twice. With S successes in n patients and k double successes, n−S+k, S−2k and k patients have fractions 0, ½ and 1. Welch tests on these independent patient fractions give P from .01116 to .20715. Of 609 configurations, 67 give P &lt; .05 and none gives P &lt; .01. This is a sensitivity range for one patient-level test, with no probability assigned to configurations. It neither validates those totals against the medians nor bounds all adjusted tests. Repeated-measures models require the missing time and pairing information. A global R×2 test of score categories would also need the unreported cells.
- The abstract reports lower scores at each time, and Sec21 refers to decreased urinary concentrations. Neither states the pooled threshold P or RR. Differences in ranks or time-specific scores could coexist with a nonsignificant pooled threshold. Table 5 explicitly uses Mann–Whitney for skewed NGAL and KIM-1, with NGAL P &lt; .05 at both follow-ups and KIM-1 P &lt; .01 then &lt; .05. The IQRs alone cannot reproduce or disprove those tests. The abstract's word “elevated” conflicts with its results and Sec21's “reduced”. The JSON has not reversed the trial's biomarker conclusion.

**Other findings and alternative tests.** Pneumonia and phentolamine are binary. No larger exclusive category table is given, and concomitant drugs or complications can overlap. Continuity, exact and favorable one-sided tests all miss .01. Multiplicity correction cannot lower a given raw P. Table 3 separately shows norepinephrine **use**, 59 (80.9) vs 12 (17.1), P &lt; .001. Pearson gives 5.99 × 10⁻¹⁴ using table headers, although 59/74 is 79.7%. The **dose** row gives 0.04 (0.09) vs 0.03 (0.02) µg/kg/min, P &lt; .001, with no t or dose-specific n.

| Dose denominator assumption | Student t, P | Welch t, P |
|---|---|---|
| Full arms 74 / 70, as JSON | 0.908485, .365162 | 0.931801, .354222 |
| Recipients 59 / 12 | 0.380918, .704435 | 0.765567, .446570 |

Neither t test explains the dose P, even allowing ±.005 rounding of each mean and SD (largest absolute Welch t under either assumption &lt; 2). A full-arm mean with 58 zeros among 70 usual-care patients would require SD ≥ .05536 even at mean .025, by setting all 12 positive doses equal. That contradicts SD .02. A recipient-only summary is plausible. A rank test could give P &lt; .001 with these moments. For example, hypothetical recipient samples with 58 doses of .028283 and one of .719586 versus 11 of .0242265 and one of .0935085 match the displayed moments to rounding and yield U = 650, asymptotic P ≈ 1.48 × 10⁻¹¹. These synthetic samples illustrate what the reported moments permit. The paper's mean/SD convention favors a t comparison, but the dose claim remains conditional.

**Disposition.** Correct the secondary results and obtain paired UCS data, score distributions by time, RR model output and exact dose denominators. Preserve the primary AKI conclusion. The JSON's claim that the abstract's urine result has been statistically reversed is unproven.

## 3. PMC11520686 — LEVEL-2 REVISE

BMC Surgery (2024) · DOI 10.1186/s12893-024-02604-y · **XML PMID 39472848**, replacing JSON 39434066

**Population and claims.** Sec3–4 randomize 40 per arm. Sec9 records three who gave up surgery, two withdrawals and three lost to follow-up. Tables 1–5 show 36 per arm, A opioid-sparing vs B conventional. The abstract and Sec6 include changes in albumin, CRP and WBC among multiple primary measures alongside intestinal recovery, MAP/HR and VAS. Sec7 assigns t tests to mean ± SD, Mann–Whitney to median/quartiles and χ² to counts. Sec4 uses two-tailed α = .05 for power. Sec7 says P &lt; .05 without specifying tails. Sec12 explicitly says “Before surgery, there was no significant difference in the changes of albumin, CRP and WBC between the A and B groups (P &gt; 0.05).” The abstract says lower **postoperative levels**. Sec15 focuses on recovery, complications and length of stay.

**Table 4, exact source pairs and recalculation.** All pooled t tests use 70 df. Equal n gives identical Student and Welch t statistics. Welch changes the df.

| Measure | A mean ± SD | B mean ± SD | Printed t | Printed P | Calculated t | Student P | Welch P |
|---|---|---|---:|---:|---:|---:|---:|
| Albumin pre, g/L | 36.27 ± 3.35 | 36.62 ± 3.94 | −0.403 | 0.688 | −0.40606 | .685938 | .685970 |
| Albumin post | 34.61 ± 3.32 | 31.66 ± 4.47 | 3.187 | 0.002 | 3.17884 | .002202 | .002270 |
| CRP pre, mg/L | 28.58 ± 13.85 | 60.62 ± 16.76 | −0.633 | 0.529 | −8.84182 | 5.1578×10⁻¹³ | 6.8370×10⁻¹³ |
| CRP post | 30.56 ± 12.57 | 77.25 ± 24.51 | −3.361 | &lt;0.001 | −10.17015 | 1.9724×10⁻¹⁵ | 5.5120×10⁻¹⁴ |
| WBC pre, ×10⁹/L | 7.26 ± 1.59 | 6.76 ± 1.48 | 1.388 | **−3.377** | 1.38108 | .171647 | .171670 |
| WBC post | 11.20 ± 1.86 | 13.19 ± 3.00 | **0.169** | &lt;0.001 | −3.38261 | .001179 | .001286 |

**CRP integrity.** Preoperative t = −.633 does give .52880, consistent with the printed P but incompatible with the summaries. Rounding every mean and SD by up to .005 permits t only in [−8.84745, −8.83620] before and [−10.17482, −10.16548] after surgery. Using 40 per group would give −9.320 and −10.720. A one-sided test cannot change t. The printed postoperative t yields two-sided P = .001261 or one-sided .0006305. Only the latter meets its printed threshold, while the displayed means yield a much smaller P regardless. The JSON's detailed values are correct. Replace its prose “−10.163, P = 2.02e-15” with −10.1701, P = 1.9724e−15.

**Can an alternative analysis save the CRP rows?**

- **Rank test.** Sec7 ties mean ± SD to the t test. A rank statistic would not explain the t column. Even as an alternative, choose independent uniform draws from the two empirical baseline samples and take B minus A. Its mean is 32.04 and variance is (35/36)(13.85² + 16.76²). The one-sided variance bound gives Pr(B &gt; A) ≥ .69075. Thus at least that fraction of all 1,296 pairs favors B. Even without reducing the null variance for ties, the continuity-corrected asymptotic U z is at least 2.77 in magnitude. This cannot explain .529. There is no categorical R×2 or Yates comparison for these continuous rows.
- **Change scores or group-by-time interaction.** A rose 1.98 and B rose 16.63 mg/L. The difference between mean changes is −14.65, compared with raw postoperative −46.69 and baseline −32.04. For a common within-arm correlation r, the independent change t is −14.65 × 6 divided by the square root of the sum of the four variances minus 2r(13.85 × 12.57 + 16.76 × 24.51). At r = 0, P = .01458. At r = .5, P = .000933. At r = −1, P = .07717. The printed −3.361 could be a change t at r ≈ .468, but would still give .001261 with 70 df. This is a plausible mislabeled comparison. It cannot explain the baseline row. A valid paired change analysis requires the missing covariances.
- **Baseline ANCOVA.** As a stronger check, I allowed every feasible pooled within-arm covariance in ordinary common-slope regression of postoperative CRP on arm and baseline, with complete data and conventional homoscedastic errors. The smallest absolute treatment t is 3.42925 (69 df, P ≈ .001025), so a sizable adjusted difference is compatible with the summaries across this model family. It cannot exactly reproduce −3.361 or explain the unadjusted preoperative t. Other covariates, transformations or variance models are unspecified. These calculations test possible explanations and do not reconstruct the authors' analysis.

**WBC.** The raw JATS cells themselves put −3.377 under P and .169 under t. Exchanging those cells is a persuasive typesetting explanation. The preoperative t = 1.388 gives P ≈ .16954, and postoperative t = −3.377 gives P ≈ .001200. Thus the swap would still leave a strict “&lt; .001” error for a two-sided test. Even the most favorable rounding of the postoperative summaries gives P ≥ .00109. Both WBC decisions at .05 survive. The JSON should describe the transposition as likely, with its cause unverified.

**Does the principal clinical conclusion survive?** Yes at the paper's nominal threshold. Table 3 pooled P values for bowel sounds, first exhaust, first defecation and feeding are .000762, .000898, .071712 and .006838. Printed values are &lt;.001, &lt;.001, .072 and .007. Table 5 nausea/vomiting is 2/36 vs 10/36, Pearson χ² = 6.400, P = .011412, Yates .026857, Fisher .023825. Length of stay is 12.00 ± 3.05 vs 14.61 ± 3.42 days, t = −3.41738, P = .001057. This last P misses the printed &lt;.001 but supports the abstract's &lt;.05. MAP, HR and VAS show no significant between-arm differences on recalculation. These checks cannot establish safety or familywise significance across all outcomes.

**Disposition.** The strongest Level 3 argument is that CRP change is explicitly primary, both corresponding t values conflict with the data and the paper omits a verifiable paired change test. That warrants source-data review. Under the strict rule I retain Level 2 because the contradicted null concerns baseline, the claimed postoperative contrast survives, and the published evidence does not demonstrate failure of the treatment comparison on CRP or of the recovery endpoints. The imbalance is a reason to request verification of units, source columns, allocations, paired changes and analysis output. It does not prove failed randomization. A lower cross-sectional level is distinct from a fall within arm A.

## Release corrections

1. Change the three-paper summary to **one Level 3 and two Level 2**. Reconcile overall counts against the rest of the corpus before revising aggregate totals. Treat the eight STEMI checks as four components and four other rows. Report the unverified composite separately and preserve the 90-minute distribution finding.
2. Distinguish randomized and analyzed sizes, patient and measurement denominators, adjusted and crude RRs, and within-time and change comparisons. Retain secondary discrepancies with their assumptions. The kidney XML marks Zong-ming Jiang and Shuyun Liu as corresponding authors via `_fncrsp93pmc__`. The JSON list is empty. The other two corresponding author names match.
3. Correct the anesthesia PMID and summary arithmetic. Separate proven cell conflicts from suggested causes. None of these aggregate checks justifies alleging misconduct.

For the statistical distinctions concerning [repeated observations within participants](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-23) and [baseline adjustment versus change](https://www.bmj.com/content/323/7321/1123), I consulted methodological references only. All trial numbers and quotations come from the three local XML files. The reviewed JSON has SHA-256 `d7d031a0ad6269c7cb4af13ce022b9434bcdf26fca700971cb85a376ef05a2b6`.

## Appendix A. Source text and table checks

The excerpts below come directly from the local XML. Whitespace and inline typography are normalized. The abstract includes the full aim, methods, results and conclusion. Registration and publisher material are omitted. Table entries preserve printed values, inequalities, empty cells and apparent errors. A downward arrow continues a vertically merged cell. The last column contains my checks, in original table order, with up to six significant digits. Open each table for the complete transcription.

For categorical rows I give Pearson χ² and P, with **F** for two-sided Fisher P on binary rows. A category tested separately is compared with all remaining patients. Shared P cells for exclusive categories get a joint test on the first row. Overlapping categories such as medications get individual diagnostics only. **ANOVA F** is the two-group variance ratio. **t** and P use pooled variance, **W** gives Welch P. Quantiles alone do not identify ranks, variances or exact tests. Constant rows have no ordinary Pearson statistic. These supplementary checks assume the printed group sizes and unrounded inputs equal to the printed summaries. Small deviations can reflect rounding.

† Subset size uncertain. The calculation uses the column header only as a sensitivity check. ‡ Observed categories do not sum to the header. § Measurements treated as independent for an arithmetic check only. For time-to-event outcomes, binary checks ignore censoring. Reference values without a matching reported test do not imply errors.

### PMC10996115 · Efficacy and safety of intracoronary pro-urokinase combined with low-pressure balloon pre-dilatation during percutaneous coronary intervention in patients with anterior ST-segment elevation myocardial infarction

Source [PMC10996115.xml](../raw_sources/xml/PMC10996115.xml) · SHA-256 `1c26952e465e54e326e8c3ce4fdb2d16a1561f333f92c41fd63891ff1e151340`

**Abstract · Background**

> The efficacy and safety of low-pressure balloon pre-dilatation before intracoronary pro-urokinase (pro-UK) in preventing no-reflow during percutaneous coronary intervention (PCI) remains unknown. This study aimed to evaluate the clinical outcomes of intracoronary pro-UK combined with low-pressure balloon pre-dilatation in patients with anterior ST-segment-elevation myocardial infarction (STEMI).

**Abstract · Methods**

> This was a randomized, single-blind, investigator-initiated trial that included 179 patients diagnosed with acute anterior STEMI. All patients were eligible for PCI and were randomized into two groups: intracoronary pro-UK combined with (ICPpD group, n = 90) or without (ICP group, n = 89) low-pressure balloon pre-dilatation. The main efficacy endpoint was complete epicardial and myocardial reperfusion. The safety endpoints were major adverse cardiovascular events (MACEs), which were analyzed at 12 months follow-up.

**Abstract · Results**

> Patients in the ICPpD group presented significantly higher TIMI myocardial perfusion grade 3 (TMPG3) compared to those in the ICP group (77.78% versus 68.54%, P = 0.013), and STR ≥ 70% after PCI 30 min (34.44% versus 26.97%, P = 0.047) or after PCI 90 min (40.0% versus 31.46%, P = 0.044). MACEs occurred in 23 patients (25.56%) in the ICPpD group and in 32 patients (35.96%) in the ICP group. There was no difference in hemorrhagic complications during hospitalization between the groups.

**Abstract · Conclusion**

> Patients with acute anterior STEMI presented more complete epicardial and myocardial reperfusion with adjunctive low-pressure balloon pre-dilatation before intracoronary pro-UK during PCI.

**Sec6 · Efficacy endpoints and safety endpoints**

> The primary efficacy endpoint was defined as a composite of complete epicardial and myocardial reperfusion after PCI, defined as TIMI flow grade (TFG) 3 for epicardial reperfusion, TIMI myocardial perfusion grade (TMPG) 3 for myocardial reperfusion, and ST-segment resolution (STR) ≥ 70% at 30 min and 90 min after PCI. The secondary endpoints consisted of left ventricular (LV) function assessed by echocardiography and hemorrhagic complications before discharge. Additional prespecified exploratory end points were major adverse cardiovascular events (MACEs), which is a composite of cardiac death, recurrent myocardial infarction, heart failure, and stroke within 12 months of follow-up. Safety endpoints were defined as all-cause death, recurrent myocardial infarction, heart failure, and stroke during the follow-up time. The main safety end point was the incidence of hemorrhagic complications. Bleeding complications were classified using the GUSTO (Global Utilization of Streptokinase and Tissue Plasminogen Activator for Occluded Coronary Arteries) severity criteria [17]. All source documents were reviewed for accuracy and completeness by an independent study supervisor in the field. Endpoint events were verified by a blinded review committee.

**Sec9 · Statistical analysis**

> Primary analysis was performed on the full analysis set on an intention-to-treat basis. The distribution of all continuous variables was assessed for normality using the Shapiro–Wilk test and is presented as mean ± standard deviation (SD) or median (Q1, Q3), appropriately. For nominal variables, either the Chi-square test or Fisher’s exact test was used to compare the groups. For continuous variables, a one-way analysis of variance (ANOVA) was performed to compare the groups. Two-sided P-values less than 0.05 were considered statistically significant. Survival analysis was determined using Kaplan–Meier curves followed by a log-rank test. All data analyses were conducted using GraphPad Prism version 9 for Windows.

**Sec16 · Conclusion**

> In patients with acute anterior STEMI presenting within 12 h of symptom onset, adjunctive low-pressure balloon pre-dilatation prior to intracoronary pro-urokinase during PCI could provide more comprehensive epicardial and myocardial reperfusion compared with intracoronary pro-urokinase alone.

<details>
<summary>PMC10996115 · Table 1 · Baseline clinical and treatment characteristics of the randomized participants (n = 179)</summary>

| Baseline Characteristics | Total (n = 179) | ICP group (n = 89) | ICPpD group (n = 90) | P Value | Independent check |
|---|---|---|---|---|---|
| Demographics |  |  |  |  |  |
| Age, mean (SD), y | 62.2 ± 13.0 | 61.9 ± 13.2 | 62.5 ± 12.8 | 0.766 | ANOVA F 0.0953165, P 0.757887 |
| Male | 129(72.1) | 62(69.7) | 67(74.4) | 0.173 | χ² 0.508228, P 0.475907, F 0.508437 |
| Female | 50(27.9) | 27(30.3) | 23(25.6) | 0.283 | χ² 0.508228, P 0.475907, F 0.508437 |
| BMI, mean (SD), kg/m² | 24.98(3.07) | 24.26(3.31) | 25.57(3.82) | 0.124 | ANOVA F 6.00672, P 0.0152234 |
| Weight, mean (SD), kg | 68.99 ± 10.89 | 67.91 ± 12.21 | 70.32 ± 8.10 | 0.349 | ANOVA F 2.42649, P 0.121086 |
| Presenting characteristics, mean (SD) |  |  |  |  |  |
| Heart rate, beat/min | 82.56 ± 15.52 | 75.4 ± 12.54 | 91.5 ± 15.503 | 0.128 | ANOVA F 58.2785, P 1.36114e-12 |
| Systolic blood pressure, mmHg | 123.7 ± 22.84 | 120 ± 27.009 | 128.25 ± 19.19 | 0.624 | ANOVA F 5.55936, P 0.019474 |
| Medical history |  |  |  |  |  |
| Hypertension | 81 (45.3) | 38 (42.7) | 43 (47.8) | 0.531 | χ² 0.466335, P 0.494678, F 0.549112 |
| Hypercholesterolemia | 51 (28.5) | 27 (30.3) | 24 (26.7) | 0.323 | χ² 0.295893, P 0.586469, F 0.62201 |
| Diabetes mellitus | 21 (11.7) | 10 (11.2) | 11 (12.2) | 0.317 | χ² 0.0420338, P 0.837555, F 1 |
| Atrial fibrillation | 11 (6.2) | 6 (6.7) | 5 (5.6) | 0.673 | χ² 0.109135, P 0.741131, F 0.76652 |
| Renal impairment | 7 (3.9) | 3 (3.4) | 4 (4.4) | 0.783 | χ² 0.137275, P 0.711005, F 1 |
| Smoking |  |  |  |  |  |
| Current | 67 (37.4) | 35 (39.3) | 32 (35.6) | 0.364 | χ² 0.271607, P 0.602256, F 0.644811 |
| Former (stopped &gt; 3 mo) | 16 (39.3) | 9 (10.1) | 7 (7.8) | 0.247 | χ² 0.299637, P 0.58411, F 0.611438 |
| Never | 96 (53.6) | 45 (50.6) | 51 (56.7) | 0.155 | χ² 0.670639, P 0.412829, F 0.455155 |
| Preexisting maintenance medication |  |  |  |  |  |
| Aspirin | 32 (17.9) | 15 (16.9) | 17 (18.9) | 0.754 | χ² 0.12622, P 0.722384, F 0.845706 |
| Statin | 60 (33.5) | 31 (34.8) | 29 (32.2) | 0.813 | χ² 0.136715, P 0.711569, F 0.75296 |
| β-blocker | 66 (36.9) | 34 (38.2) | 32 (35.6) | 0.471 | χ² 0.13467, P 0.713639, F 0.757923 |
| ACE inhibitor/ARB | 54 (30.2) | 25 (28.1) | 29 (32.2) | 0.542 | χ² 0.362721, P 0.546999, F 0.625813 |
| Killip class |  |  |  |  |  |
| I | 158 (88.3) | 77 (86.5) | 81 (90.0) | 0.267 | χ² 0.524267, P 0.469027, F 0.495583 |
| II‒IV | 21 (11.7) | 12 (13.5) | 9 (10.0) | 0.361 | χ² 0.524267, P 0.469027, F 0.495583 |
| TIMI risk score |  |  |  |  |  |
| Low risk (0–3) | 32 (17.9) | 15 (16.9) | 17 (18.9) | 0.383 | χ² 0.12622, P 0.722384, F 0.845706 |
| Moderate risk (4–6) | 115 (64.3) | 56 (62.9) | 59 (65.6) | 0.186 | χ² 0.135178, P 0.713122, F 0.756428 |
| High risk (7–14) | 32 (17.9) | 18 (20.2) | 14 (15.6) | 0.369 | χ² 0.664502, P 0.414975, F 0.441357 |
| Initial blood results on admission |  |  |  |  |  |
| Glucose, mean (SD), mmol/L | 7.50 ± 3.19 | 7.73 ± 3.46 | 7.27 ± 2.90 | 0.343 | ANOVA F 0.93007, P 0.33616 |
| Creatinine, mean (SD), μmol/L | 75.71 ± 25.53 | 75.25 ± 26.29 | 76.17 ± 24.91 | 0.809 | ANOVA F 0.0577686, P 0.810336 |
| Uric acid, mean (SD), μmol/L | 365.00 ± 110.60 | 355.64 ± 99.66 | 374.25 ± 120.362 | 0.262 | ANOVA F 1.26799, P 0.261669 |
| Total cholesterol, mean (SD), mmol/L | 4.981 ± 1.33 | 5.10 ± 1.34 | 4.86 ± 1.32 | 0.235 | ANOVA F 1.45717, P 0.228991 |
| Triglycerides, mean (SD), mmol/L | 1.84 ± 2.10 | 1.57 ± 1.19 | 2.10 ± 2.69 | 0.089 | ANOVA F 2.89459, P 0.0906332 |
| HDL-C, mean (SD), mmol/L | 1.26 ± 0.30 | 1.31 ± 0.32 | 1.21 ± 0.28 | 0.022 | ANOVA F 4.95378, P 0.0272962 |
| LDL-C, mean (SD), mmol/L | 3.15 ± 1.06 | 3.24 ± 1.11 | 3.07 ± 1.01 | 0.279 | ANOVA F 1.14903, P 0.285212 |
| Creatine kinase isoenzyme, mean (SD), IU/L | 190.60 ± 137.50 | 182.94 ± 138.52 | 198.56 ± 136.85 | 0.467 | ANOVA F 0.575946, P 0.448915 |
| Troponin I, median (IQR), ng/mL | 4882.00 ± 13,801.00 | 6562.34 ± 16,067.71 | 4161.18 ± 13,312.99 | 0.732 | quantiles |
| Platelet count, mean (SD), × 10⁹/L | 215.90 ± 62.14 | 214.47 ± 52.02 | 217.35 ± 71.18 | 0.782 | ANOVA F 0.095341, P 0.757857 |
| Mean platelet volume, mean (SD), fL | 10.93 ± 1.23 | 10.85 ± 1.10 | 11.00 ± 1.36 | 0.459 | ANOVA F 0.657377, P 0.418576 |
| Leukocyte count, mean (SD), × 10⁹/L | 10.90 ± 3.28 | 11.00 ± 3.38 | 10.80 ± 3.20 | 0.717 | ANOVA F 0.165294, P 0.68482 |
| Neutrophil count, mean (SD), × 10⁹/L | 8.64 ± 3.25 | 8.76 ± 3.36 | 8.52 ± 3.16 | 0.653 | ANOVA F 0.242387, P 0.623098 |
| Lymphocyte percentage, mean (SD), % | 13.9 ± 7.1 | 13.9 ± 7.0 | 13.9 ± 7.4 | 0.967 | ANOVA F 0, P 1 |
| Neutrophil, mean (SD), % | 77.7 ± 9.4 | 78.1 ± 9.1 | 77.2 ± 9.8 | 0.579 | ANOVA F 0.405158, P 0.52526 |
| Monocyte, mean (SD), % | 7.7 ± 3.3 | 7.3 ± 3.3 | 8.1 ± 3.3 | 0.132 | ANOVA F 2.62985, P 0.106651 |
| Eosinophil, mean (SD), % | 0.7 ± 0.1 | 0.7 ± 1.0 | 0.7 ± 1.1 | 0.703 | ANOVA F 0, P 1 |
| Basophil, mean (SD), % | 0.2 ± 0.1 | 0.2 ± 0.1 | 0.2 ± 0.2 | 0.309 | ANOVA F 0, P 1 |

> ICPpD group Intracoronary pro-UK combined with pre-dilatation, ICP group Intracoronary pro-UK

</details>

<details>
<summary>PMC10996115 · Table 2 · Time intervals recorded in the chest pain center</summary>

| Time Delay (min) | Intracoronary pro-UK (n = 89) | Intracoronary pro-UK combined with pre-dilatation (n = 90) | P Value | Independent check |
|---|---|---|---|---|
| Symptom onset to first medical contact | 205 (115–399) | 213 (109–411) | 0.718 | quantiles |
| Symptom onset to arterial sheath insertion | 246 (154–441) | 247 (144–440) | 0.904 | quantiles |
| Symptom onset to randomization by CAG | 249 (158–447) | 251 (148–445) | 0.866 | quantiles |
| Symptom onset to wiring of culprit vessel | 255 (162–459) | 257 (155–452) | 0.797 | quantiles |
| Symptom onset to low-pressure balloon pre-dilatation | - | 258 (158–459) | - | quantiles |
| Symptom onset to intracoronary pro-urokinase | 257 (166–463) | 261 (161–462) | 0.823 | quantiles |
| Symptom onset to conventional PTCA | 261 (170–467) | 264 (164–465) | 0.742 | quantiles |
| Symptom onset to provisional stent | 266 (174–472) | 271 (169–472) | 0.831 | quantiles |
| Interval between wiring of culprit vessel and intracoronary pro-urokinase, median (IQR), min | 3.5 (2.2–4.3) | 3.8 (2.0–4.0) | 0.691 | quantiles |

</details>

<details>
<summary>PMC10996115 · Table 3 · Procedure characteristics</summary>

|  | Intracoronary pro-UK No. (%) of patients (n = 89) | Intracoronary pro-UK combined with pre-dilatation No. (%) of patients (n = 90) | P Value | Independent check |
|---|---|---|---|---|
| Acute therapy following the first medical contact, No./total (%) |  |  |  |  |
| Loading dose of aspirin, 300 mg | 89 (100) | 90 (100) | 0.977 | constant |
| Loading dose of ticagrelor, 180 mg | 89 (100) | 90 (100) | 0.977 | constant |
| Inhaled oxygen | 74 (83.2) | 77 (85.6) | 0.893 | χ² 0.196879, P 0.657252, F 0.685664 |
| Percutaneous morphine | 9 (10.1) | 10 (11.1) | 0.615 | χ² 0.0470465, P 0.828285, F 1 |
| Artery access |  |  |  |  |
| Right radial artery | 79 (88.8) | 77 (85.6) | 0.733 | χ² 0.411372, P 0.521274, F 0.655994 |
| Left radial artery | 3 (3.4) | 5 (5.6) | 0.524 | χ² 0.500277, P 0.479378, F 0.720294 |
| Right femoral artery | 7 (7.9) | 8 (8.9) | 0.658 | χ² 0.061082, P 0.804794, F 1 |
| Coronary artery disease |  |  |  |  |
| Single vessel disease | 27 (30.3) | 31 (34.5) | 0.588 | χ² 0.344666, P 0.557148, F 0.632512 |
| Multivessel disease | 62 (69.7) | 59 (65.6) | 0.636 | χ² 0.344666, P 0.557148, F 0.632512 |
| Intracoronary pro-urokinase, No./total (%) |  |  |  |  |
| 20 mg according to protocol | 89 (100) | 90 (100) | 0.977 | constant |
| Duration of infusion, mean (SD), min | 3.4 (1.9) | 3.6 (1.6) | 0.856 | ANOVA F 0.580767, P 0.447026 |
| Stent implantation |  |  |  |  |
| PCI with stent implant | 87 (99.3) | 88 (98.5) | 0.922 | χ² 0.000127698, P 0.990984, F 1 |
| Total No. of stents deployed, mean (SD) | 2.14 (1.1) | 2.27 (1.1) | 0.848 | ANOVA F 0.625001, P 0.430253 † |
| Total length of stents deployed, mean (SD), mm | 29.52 (11.7) | 31.73 (10.6) | 0.632 | ANOVA F 1.75469, P 0.186996 † |
| Poststent dilatation | 11 (12.4) | 13 (14.4) | 0.509 | χ² 0.167537, P 0.68231, F 0.826902 |
| Intravenous glycoprotein IIb/IIIa antagonistafter PCI | 81 (91.1) | 83 (92.2) | 0.724 | χ² 0.085473, P 0.770013, F 0.794291 |

</details>

<details>
<summary>PMC10996115 · Table 4 · Procedure outcomes</summary>

|  | Intracoronary pro-UK No. (%) of patients (n = 89) | Intracoronary pro-UK combined with pre-dilatation No. (%) of patients (n = 90) | P Value | Independent check |
|---|---|---|---|---|
| TIMI thrombus grade at initial angiography |  |  |  |  |
| 0 (no thrombus) | 8 (8.99) | 8 (8.89) | 0.927 | χ² 0.000548394, P 0.981317, F 1 |
| 1–2 (definite, &lt; ½ vessel diameter) | 13 (14.6) | 12 (13.3) | 0.579 | χ² 0.0603893, P 0.805882, F 0.832485 |
| 3 (3, definite, &gt; ½ but &lt; 2 vessel diameters) | 17 (19.1) | 19 (21.1) | 0.642 | χ² 0.112521, P 0.737292, F 0.852403 |
| 4 (definite thrombus ≥ 2 vessel diameters) | 5 (5.6) | 7 (7.8) | 0.769 | χ² 0.333745, P 0.563462, F 0.76652 |
| 5 (total occlusion) | 46 (51.7) | 44 (48.9) | 0.875 | χ² 0.139986, P 0.708295, F 0.765681 |
| TIMI flow grade at initial angiography |  |  |  |  |
| 0 (no flow) | 61 (68.5) | 61 (67.8) | 0.631 | χ² 0.0119576, P 0.912924, F 1 |
| 1 (minimal flow) | 12 (13.5) | 14 (15.6) | 0.611 | χ² 0.1548, P 0.69399, F 0.832485 |
| 2 (slow but complete) | 9 (10.1) | 8 (8.9) | 0.528 | χ² 0.0779307, P 0.780121, F 0.804527 |
| 3 (normal flow) | 7 (7.87) | 7(7.78) | 0.827 | χ² 0.000474029, P 0.98263, F 1 |
| TIMI flow grade after conventional PTCA procedure |  |  |  |  |
| 0 (no flow) | 6 (6.7) | 3 (3.3) | 0.031 | χ² 1.08857, P 0.296789, F 0.329687 |
| 1 (minimal flow) | 11 (12.4) | 4 (4.4) | 0.021 | χ² 3.65144, P 0.0560208, F 0.063915 |
| 2 (slow but complete) | 9 (10.1) | 11 (12.2) | 0.059 | χ² 0.200709, P 0.654149, F 0.813147 |
| 3 (normal flow) | 63 (70.8) | 72 (80.0) | 0.017 | χ² 2.04902, P 0.152304, F 0.168098 |
| TMPG flow after PCI |  |  |  |  |
| 0 | 7 (7.9) | 5 (5.6) | 0.055 | χ² 0.381651, P 0.536721, F 0.566393 |
| 1 | 13 (14.6) | 6 (6.7) | 0.027 | χ² 2.97345, P 0.084641, F 0.0949523 |
| 2 | 8 (9.0) | 9 (10.0) | 0.056 | χ² 0.0532386, P 0.817521, F 1 |
| 3 | 61 (68.5) | 70 (77.8) | 0.013 | χ² 1.94613, P 0.163005, F 0.180045 |
| Corrected TIMI frame count (CTFC) | 27.42 ± 5.457 | 23.17 ± 6.328 | 0.036 | ANOVA F 23.133, P 3.22027e-06 |
| Reperfusion syndrome |  |  |  |  |
| Premature ventricular contraction | 24 (27.0) | 16 (17.8) | 0.031 | χ² 2.17722, P 0.140068, F 0.154589 |
| Ventricular tachycardia | 9 (10.1) | 7 (7.8) | 0.057 | χ² 0.299637, P 0.58411, F 0.611438 |
| Ventricular fibrillation | 1 (1.1) | 2 (2.2) | 0.252 | χ² 0.327757, P 0.566983, F 1 |
| Bradycardia | 1 (1.1) | 1 (1.1) | 0.881 | χ² 6.31273e-05, P 0.993661, F 1 |
| Atrioventricular block | 0 (0) | 0 (0) | - | constant |
| Transient drop of blood pressure ≥ 30 mmHg | 11 (12.4) | 8 (8.9) | 0.728 | χ² 0.568115, P 0.451009, F 0.477609 |
| Total | 43 (48.3) | 34 (37.8) | 0.022 | χ² 2.02682, P 0.154544, F 0.175653 |
| Necessity of other medical therapy for No-flow |  |  |  |  |
| Nitroglycerin | 29 (32.6) | 17 (18.9) | 0.028 | χ² 4.39566, P 0.0360305, F 0.0410677 |
| Sodium nitroprusside | 13 (14.6) | 11 (12.2) | 0.337 | χ² 0.219151, P 0.639687, F 0.667119 |
| Verapamil | 3 (3.4) | 2 (2.2) | 0.835 | χ² 0.217409, P 0.641021, F 0.682173 |
| Adenosine | 4 (4.5) | 6 (6.7) | 0.649 | χ² 0.400343, P 0.526912, F 0.746792 |
| Aspiration thrombectomy | 9 (10.1) | 7 (7.8) | 0.753 | χ² 0.299637, P 0.58411, F 0.611438 |
| Total | 58 (65.2) | 43 (47.8) | 0.018 | χ² 5.50436, P 0.0189691, F 0.0237713 |
| Resolution of ST-segment elevation |  |  |  |  |
| 30 min after PCI |  |  |  |  |
| Complete (&gt; 70%) | 24 (27.0) | 31 (34.4) | 0.047 | χ² 1.17568, P 0.278237, F 0.331663 |
| Partial (30% to &lt; 70%) | 46 (51.7) | 47 (52.2) | 0.872 | χ² 0.00516626, P 0.9427, F 1 |
| None (&lt; 30%) | 19 (21.4) | 12 (13.3) | 0.034 | χ² 2.00755, P 0.156518, F 0.17173 |
| 90 min after PCI |  |  |  |  |
| Complete (&gt; 70%) | 28 (31.5) | 36 (40.0) | 0.044 | χ² 1.42054, P 0.233314, F 0.275681 |
| Partial (30% to &lt; 70%) | 45 (50.6) | 49 (54.4) | 0.896 | χ² 0.270517, P 0.602985, F 0.654528 |
| None (&lt; 30%) | 16 (18.0) | 5 (5.6) | 0.026 | χ² 6.66792, P 0.00981638, F 0.0109202 |
| Thrombosis and coagulation indexes |  |  |  |  |
| Prothrombin time (PT), sec | 12.7 ± 2.979 | 12.4 ± 1.733 | 0.546 | ANOVA F 0.680038, P 0.410684 |
| International Normalized Ratio (INR) | 1.03 ± 0.317 | 0.99 ± 0.154 | 0.515 | ANOVA F 1.15694, P 0.283566 |
| D-Dimer, mg/L | 1.71 ± 4.238 | 1.47 ± 1.404 | 0.798 | ANOVA F 0.259811, P 0.610885 |
| Fibrinogen degradation products (FDP), mg/L | 3.23 ± 2.777 | 5.74 ± 4.629 | 0.069 | ANOVA F 19.2985, P 1.92114e-05 |
| MPO-DNA, ng/mL | 925.67 ± 93.23 | 938.88 ± 71.32 | 0.916 | ANOVA F 1.13517, P 0.288127 |
| Bleeding events in hospital |  |  |  |  |
| Gingival | 9 (10.1) | 7 (7.8) | 0.925 | χ² 0.299637, P 0.58411, F 0.611438 |
| Hematuria | 2 (2.3) | 4 (4.5) | 0.873 | χ² 0.666881, P 0.414141, F 0.682173 |
| Hemoptysis | 0 (0) | 0 (0) | - | constant |
| Gastrointestinal hemorrhage | 2 (2.3) | 2 (2.2) | 0.912 | χ² 0.000127698, P 0.990984, F 1 |
| Cath access site bleeding | 4 (4.5) | 3 (3.3) | 0.892 | χ² 0.160531, P 0.688668, F 0.720294 |
| Intraocular hemorrhage | 1 (1.1) | 0 (0) | - | χ² 1.01692, P 0.313251, F 0.497207 |
| Epistaxis | 3 (3.5) | 4 (4.5) | 0.851 | χ² 0.137275, P 0.711005, F 1 |
| Others | 1 (1.1) | 0 (0) | - | χ² 1.01692, P 0.313251, F 0.497207 |
| Total, n (%) | 22 (24.7) | 20 (22.2) | 0.794 | χ² 0.15535, P 0.693474, F 0.72692 |

</details>

<details>
<summary>PMC10996115 · Table 5 · LV function before discharge</summary>

|  | Intracoronary pro-UK (n = 89) | Intracoronary pro-UK combined with pre-dilatation (n = 90) | P Value | Independent check |
|---|---|---|---|---|
| Echocardiography |  |  |  |  |
| Left ventricular end-diastolic diameter (LVDd), mm | 53.37 ± 7.99 | 48.26 ± 4.23 | 0.039 | ANOVA F 28.6837, P 2.62237e-07 |
| left ventricular end-diastolic volume, ml | 127.18 ± 11.98 | 119.09 ± 12.67 | 0.027 | ANOVA F 19.2586, P 1.95764e-05 |
| Interventricular Septum Thickness (IVSTH), mm | 10.06 ± 2.00 | 9.61 ± 1.66 | 0.108 | ANOVA F 2.68549, P 0.103043 |
| Posterior wall thickness (PWTH), mm | 10.02 ± 1.48 | 9.76 ± 1.36 | 0.241 | ANOVA F 1.49824, P 0.222569 |
| Left ventricular ejection fraction (LVEF), % | 49.0 ± 8.3 | 54.0 ± 9.6 | 0.023 | ANOVA F 13.8814, P 0.000261678 |
| Stroke volume (SV), ml | 68.85 ± 15.25 | 66.5 ± 13.7 | 0.517 | ANOVA F 1.17678, P 0.279487 |
| Left atrial diameter (LAD), mm | 38.03 ± 5.09 | 39.00 ± 5.13 | 0.216 | ANOVA F 1.61234, P 0.205831 |
| Pulmonary artery systolic pressure (PASP), mmHg | 39.07 ± 9.52 | 30.97 ± 9.02 | 0.046 | ANOVA F 34.1512, P 2.4002e-08 |
| Biomarker |  |  |  |  |
| B-type natriuretic peptides (BNP), pg/ml | 417.23 ± 18.81 | 290.35 ± 28.72 | 0.012 | ANOVA F 1219.63, P 2.58352e-81 |

</details>

<details>
<summary>PMC10996115 · Table 6 · Clinical and safety outcomes</summary>

|  | Total No. (%) of patients | Intracoronary pro-UK No. (%) of patients | Intracoronary pro-UK combined with pre-dilatation No. (%) of patients | P Value | Independent check |
|---|---|---|---|---|---|
| Clinical outcomes |  |  |  |  |  |
| Cardiac death | 5 (2.8) | 3 (3.4) | 2 (2.2) | 0.923 | χ² 0.217409, P 0.641021, F 0.682173 |
| Reinfarction | 4 (2.2) | 2 (2.3) | 2 (2.2) | 0.947 | χ² 0.000127698, P 0.990984, F 1 |
| Heart failure | 46 (25.7) | 27 (30.3) | 19 (21.1) | 0.039 | χ² 1.9948, P 0.15784, F 0.17426 |
| Stroke | 0 (0) | 0 (0) | 0 (0) | — | constant |
| Combined clinical outcome | 55 (30.7) | 32 (36.0) | 23 (25.6) | 0.036 | χ² 2.27366, P 0.131589, F 0.147 |
| Safety outcomes |  |  |  |  |  |
| Minor non-ICH bleeding | 25 (14.0) | 14 (15.7) | 11 (12.2) | 0.646 | χ² 0.458324, P 0.498408, F 0.525375 |
| Major non-ICH bleeding | 1 (0.6) | 1 (1.1) | 0 (0) | — | χ² 1.01692, P 0.313251, F 0.497207 |
| ICH bleeding | 0 (0) | 0 (0) | 0 (0) | — | constant |

</details>

### PMC12870050 · Individualized intraoperative blood pressure control with norepinephrine reduces kidney injury biomarkers but not creatinine-defined acute kidney injury in older patients with hypertension undergoing major abdominal surgery: a single-center randomized controlled trial

Source [PMC12870050.xml](../raw_sources/xml/PMC12870050.xml) · SHA-256 `81b38b6abc29bd9c3f0e7bdfe36f7eccdb75a3efb8697da25bf4d015517cf6b6`

**Abstract · Background**

> This randomized trial aimed to determine whether achievement of individualized blood pressure targets through norepinephrine administration can mitigate acute kidney injury (AKI) and reduce urine concentration, which serves as a surrogate marker for fluid retention, in older patients undergoing major abdominal surgery.

**Abstract · Methods**

> This study included 166 patients aged 55–80 years who were scheduled to undergo gastrectomy or colorectal cancer resection. They were randomly assigned to the individualized care group, in which systolic blood pressure or mean arterial pressure was maintained within ± 10% and ± 20% of baseline, respectively, using norepinephrine; or to the usual care group, in which mean arterial pressure was maintained at ≥ 65 mmHg without individualized titration. Individuals in both groups underwent continuous arterial monitoring and goal-directed fluid therapy. AKI was diagnosed based on the Kidney Disease: Improving Global Outcomes criteria. Further, renal injury was assessed based on serum neutrophil gelatinase-associated lipocalin (NGAL) and kidney injury molecule-1 (KIM-1) levels. Urine concentration scores were calculated from the urine parameters.

**Abstract · Results**

> AKI occurred in 13.5% and 14.3% of patients in the individualized and usual care groups, respectively. Patients in the usual care group experienced significant intraoperative fluctuations in mean arterial pressure. Norepinephrine was administered to 80.9% and 17.1% of patients in the individualized and usual care groups, respectively. Compared with the usual care group, the individualized care group demonstrated reduced NGAL levels and KIM-1 levels at the end of surgery and on postoperative day 2, and lower urine concentration scores at the end of surgery and on postoperative day 1.

**Abstract · Conclusion**

> Individualized blood pressure management using norepinephrine mitigated kidney damage, as indicated by elevated biomarkers, and decreased urine concentration, a surrogate indicator of fluid retention. However, it did not significantly reduce the incidence of AKI.

**Sec9 · Study outcomes**

> The primary outcome was the incidence of AKI within 7 PODs based on the Kidney Disease: Improving Global Outcomes (KDIGO) criteria [20]. This was defined as either an absolute serum creatinine increase of 26.5 µmol/L (0.3 mg/dL) within 48 h or a 50% relative increase from baseline within 7 days. According to KDIGO, the percentage of maximal increase in serum creatinine (△Cr) levels during the first 7 PODs is calculated as follows: ΔCr = [Maximum (CrPOD1, CrPOD2, …, CrPOD7) − CrBase] / CrPrep × 100% [21]. The baseline creatinine value for each patient was determined either at the time of admission or at a recent preoperative clinic visit. Serum creatinine levels were routinely measured before surgery (baseline value) and on days 2, 3, and 7 post-surgery using the picric acid method. The urine output volume was not factored into the determination of AKI. Additionally, the severity and stage of AKI were characterized in accordance with the KDIGO guidelines.

> Secondary outcomes included serum levels of kidney damage biomarkers. Specifically, serum neutrophil gelatinase-associated lipocalin (NGAL) and kidney injury molecule-1 (KIM-1) levels were assayed using enzyme-linked immunosorbent assay preoperatively, at the end of surgery, and on POD 2. Additionally, urine samples were collected (preoperatively, at the end of surgery, and 24 h postoperatively) to assess specific gravity, osmolarity, creatinine, and color grade following the chromatomap (Supplementary Fig. 2). The urine concentration score was calculated as the mean dehydration score of the four urinary indices (Table 1) [22, 23].

> Other recorded parameters included intraoperative treatment, pulmonary complications, length of hospital stay, new-onset stroke, cardiovascular events, and unplanned transfer to the intensive care unit.

**Sec10 · Statistical analysis**

> All statistical analyses were performed using Stata 16.0 (StataCorp, College Station, TX, USA) and SPSS Statistics (IBM Inc., Chicago, IL, USA). We used the chi-squared or Fisher’s exact test for binary categorical variables, as appropriate. The normality of the distribution of continuous data was assessed using the Shapiro–Wilk test. Normally and non-normally distributed variables are presented as the mean ± standard deviation (SD) and median (interquartile range), respectively. For comparisons between paired or unpaired groups, Student’s t-test or the Mann–Whitney U test was used. Among-group comparisons were conducted using one- and two-way analyses of variance followed by post-hoc Bonferroni correction. Statistical significance was set at a two-tailed P ˂ 0.05.

**Sec21 · Conclusions**

> Our study confirms the feasibility of administering norepinephrine intraoperatively to regulate blood pressure in a personalized manner. Individualized blood pressure management using low-dose norepinephrine titration attenuated kidney damage, as indicated by the reduced postoperative levels of NGAL and KIM-1. However, this individualized strategy did not significantly decrease the postoperative incidence of AKI. Additionally, it is associated with decreased urinary concentrations, suggesting lower fluid retention. These findings highlight the necessity of tailoring intraoperative blood pressure targets to patient needs, rather than relying on a uniform threshold approach.

<details>
<summary>PMC12870050 · Table 1 · Urine concentration score calculation: the average of dehydration scores for four fluid conservation urinary indices</summary>

| Urine concentration score | 1 | 2 | 3 | 4 | 5 | 6 | Independent check |
|---|---|---|---|---|---|---|---|
| Specific gravity | &lt; 1.005 | 1.010 | 1.015 | 1.020 | 1.025 | 1.030 |  |
| Osmolarity (mOsmol/kg) | &lt; 250 | 250–450 | 450–600 | 600–800 | 800–1000 | 1000 |  |
| Creatinine (mmol/L) | &lt; 4 | 4–7 | 7–12 | 12–17 | 17–25 | 25 |  |
| Color (shade) | 1 | 2 | 3 | 4 | 5 | 6 |  |

</details>

<details>
<summary>PMC12870050 · Table 2 · Comparison of baseline characteristics</summary>

| Parameters | Individualized care group (n = 74) | Usual care group(n = 70) | P value | Independent check |
|---|---|---|---|---|
| Age, mean (SD) | 70.4 (6.3) | 69.4 (6.3) | 0.353 | t 0.952013, P 0.342708, W 0.342713 |
| Male, n (%) | 50 (67.6) | 41 (59.4) | 0.312 | χ² 1.25166, P 0.263235, F 0.301627 |
| BMI (kg/m²) | 24.5 ± 3.4 | 25.3 ± 3.6 | 0.32 | t -1.37144, P 0.1724, W 0.173109 |
| ASA physical status class, n (%) |  |  |  |  |
| Ⅰ | 0 (0%) | 3 (4.3%) | 0.08 | χ²(3) 3.32154, P 0.344655 ‡ |
| Ⅱ | 69 (93.2%) | 61 (88.4%) | ↓ |  |
| Ⅲ | 4 (5.4%) | 4 (5.8%) | ↓ |  |
| Ⅳ | 1 (1.4%) | 1 (1.4%) | ↓ |  |
| Acute kidney injury risk index, n (%) |  |  |  |  |
| Ⅲ | 34 (45.7%) | 25 (35.7%) | 0.821 | χ²(2) 1.86129, P 0.394299 |
| Ⅳ | 30 (40.1%) | 36 (51.4%) | ↓ |  |
| Ⅴ | 10 (14.2%) | 9 (10.7%) | ↓ |  |
| Baseline blood pressure, mean (SD) |  |  |  |  |
| Systolic | 142.4 (28.9) | 137.6 (30.1) | 0.073 | t 0.976252, P 0.3306, W 0.331163 |
| Diastolic | 78.5 (12.3) | 77.2 (15.8) | 0.902 | t 0.552603, P 0.581404, W 0.584065 |
| Source of baseline BP, n (%) |  |  |  |  |
| Surgical ward | 52 (70.3) | 48 (68.6) | 0.237 | χ²(2) 0.883255, P 0.642989 |
| Preparatory site | 8 (10.8) | 11 (15.7) | ↓ |  |
| ABPM | 14 (18.9) | 11 (15.7) | ↓ |  |
| Baseline comorbidities, n (%) |  |  |  |  |
| Ischemic heart disease | 5 (6.75%) | 4 (5.71%) | 0.503 | χ² 0.0667181, P 0.796176, F 1 |
| Diabetic mellitus | 3 (4.05%) | 3 (4.29%) | ↓ | χ² 0.00483465, P 0.944566, F 1 |
| Renal impairment | 3 (4.05%) | 3 (4.29%) | ↓ | χ² 0.00483465, P 0.944566, F 1 |
| Pulmonary disease | 2 (2.86%) | 4 (5.71%) | ↓ | χ² 0.817056, P 0.366042, F 0.432198 |
| Baseline serum Cr, mean (SD), mg/dL | 0.91(0.28) | 0.93(0.32) | 0.242 | t -0.399708, P 0.689972, W 0.691082 |
| Estimated GFR (mL/min/1.73 m²) |  |  |  |  |
| Overall, median (IQR) | 85.4 (69.4–108.3) | 88.7 (70.2–110.3) | 0.347 | quantiles |
| Estimated GFR &lt; 60, n (%) | 12 (16.2%) | 12 (17.1%) | 0.072 | χ² 0.0222394, P 0.881452, F 1 |
| Antihypertensive medications, n (%) |  |  |  |  |
| ACEI | 42 (56.7%) | 38 (54.3%) | 0.112 | χ² 0.0889575, P 0.765507, F 0.866935 |
| Calcium channel blocker | 51 (68.9%) | 40 (57.1%) | ↓ | χ² 2.14474, P 0.143059, F 0.168177 |
| Diuretic | 6 (8.1%) | 10 (14.3%) | ↓ | χ² 1.38996, P 0.238412, F 0.293518 |
| Combined preparations | 15 (20.3%) | 11 (15.7%) | ↓ | χ² 0.504663, P 0.477458, F 0.52143 |

> Abbreviations: ABPM ambulatory blood pressure monitoring, BMI body mass index, BP blood pressure, Cr creatinine, SD standard deviation, GFR glomerular filtration rate, IQR interquartile range, ACEI angiotensin-converting enzyme inhibitor

> The estimated GFR was calculated using the CKD-EPI 2021 equation. Acute Kidney Injury risk index classes: class I (zero, one, or two risk factors), class II (three risk factors), class III (four risk factors), class IV (five risk factors), and class V (six or more risk factors). The ASA physical status classification is a grading system for the preoperative physical health assessment of surgical patients, ranging from class I to V, with higher classes indicating more severe systemic disease: class I indicates a completely healthy, fit patient; II, a patient with mild systemic disease that does not limit physical activity; III, a patient with severe systemic disease; IV, a patient with severe systemic disease that is a constant threat to life; and V, a moribund patient who is not expected to survive 24 h with or without surgery.asasasasas

</details>

<details>
<summary>PMC12870050 · Table 3 · Blood transfusion and vasoactive agents during surgery</summary>

| Parameters | Individualized care(n = 74) | Usual care(n = 70) | P value | Independent check |
|---|---|---|---|---|
| Duration of Surgery, median (IQR), min | 213.0 (190.0, 255.5) | 202 (170.5, 240.5) | 0.080 | quantiles |
| Estimated blood loss, median (IQR), mL | 20 (20, 50) | 25 (22, 50) | 0.54 | quantiles |
| Erythrocyte transfusion, n (%) | 32 (43.2) | 27 (38.5) | 0.065 | χ² 0.324633, P 0.568837, F 0.613359 |
| Erythrocytes transfusion volume, mean (SD), mL | 450 (135) | 550 (155) | 0.27 | t -4.13453, P 6.05613e-05, W 6.55742e-05 † |
| Crystalloid, median (IQR), mL | 2255.0 (1707.5–2662.0) | 2925.0 (2000.5–3217.5) | 0.031 | quantiles |
| HES, median (IQR), mL | 455.5 (423.8–478.3) | 623.5 (480–715) | &lt; 0.01 | quantiles |
| CV of MAP, mean (SD) | 0.12 ± 0.02 | 0.13 ± 0.03 | 0.02 | t -2.36533, P 0.0193659, W 0.0209443 |
| Surgical type, n (%) |  |  |  |  |
| Open | 20 (27) | 15 (21.4) | 0.42 | χ²(2) 0.651296, P 0.722059 |
| Laparoscopy | 44 (59.5) | 44 (62.9) | ↓ |  |
| Conversion | 10 (13.5) | 11 (15.7) | ↓ |  |
| Vasoactive agents (mg) |  |  |  |  |
| Norepinephrine |  |  |  |  |
| Patients, n (%) | 59 (80.9) | 12 (17.1) | &lt; 0.001 | χ² 56.3738, P 5.99226e-14, F 1.47936e-14 |
| Dose, mean (SD), µg/kg/min | 0.04 (0.09) | 0.03 (0.02) | &lt; 0.001 | t 0.908485, P 0.365162, W 0.354222 † |
| Ephedrine |  |  |  |  |
| Patients, n (%) | 3 (4.05) | 37 (52.3) | &lt; 0.01 | χ² 42.7065, P 6.3602e-11, F 1.65853e-11 |
| Dose, mean (SD), mg | 4.5 (3–6) | 20 (15–45) | &lt; 0.001 | quantiles |
| Phentolamine |  |  |  |  |
| Patients, n (%) | 13 (17.6) | 7 (10) | &lt; 0.01 | χ² 1.72248, P 0.189375, F 0.23187 |
| Dose, mean (SD) | 1.7 (0.5) | 1.5 (0.5) | 0.43 | t 2.39907, P 0.0177343, W 0.0177384 † |
| Nitroglycerin |  |  |  |  |
| Patients, n (%) | 11 (14.8) | 10 (14.3) | 0.067 | χ² 0.00968614, P 0.9216, F 1 |
| Dose, mean (SD), mg/kg/min | 0.05 (0.01) | 0.04 (0.01) | 0.98 | t 5.99768, P 1.57942e-08, W 1.58825e-08 † |

> Abbreviations: SD standard difference, HES hydroxyethyl starch, IQR interquartile range, NA not applicable, CV coefficient of variation, MAP mean arterial pressure

> CV is the standard deviation of blood pressure divided by the mean value at a specific time interval

</details>

<details>
<summary>PMC12870050 · Table 4 · Primary and secondary outcomes and adverse events</summary>

| Variables | Individualized care (n = 74) | Usual care(n = 70) | Between group absolute difference % (95% CI) | Unadjusted Relative risk (95% CI) | P value | Independent check |
|---|---|---|---|---|---|---|
| Primary outcome, n (%) |  |  |  |  |  |  |
| Incidence of AKI | 10 (13.5) | 10 (14.3) | -0.8 (-12.1 to 10.5) | 0.95 (0.42 to 2.13) | 0.893 | χ² 0.017935, P 0.893465, F 1 |
| KDIGO stage 1 | 7 (9.4) | 5 (7.1) | 2 (-5 to 3) | 0.60 (0.33 to 1.02) |  | χ² 0.25272, P 0.615166, F 0.765591 |
| KDIGO stage 2 | 3 (4.1) | 5 (7.2) | -2 (-5 to 2) | 0.32 (0.20 to 1.27) |  | χ² 0.654099, P 0.418651, F 0.485179 |
| KDIGO stage 3 | 0 | 0 | - | - | - | constant |
| UCS &lt; 3.5, points(%) | 57 (38.5) | 40 (28.6) | 10 (2.4 to 16.3) | 0.45 (0.34 to 0.56) | &lt; 0.01 | χ² 3.1837, P 0.0743762, F 0.0816554 § |
| Other outcomes, n (%) |  |  |  |  |  |  |
| Severe bradycardia | 4 (5.4) | 2 (2.85) | - | - | - | χ² 0.584992, P 0.444362, F 0.681562 |
| Major bleeding | 2 (2.7) | 2 (2.85) | - | - | - | χ² 0.00317705, P 0.955051, F 1 |
| Pneumonia | 7 (9.46) | 12 (17.1) | -7 (-12 to -1) | 0.33 (0.15 to 0.87) | &lt; 0.01 | χ² 1.85411, P 0.173306, F 0.220375 |
| ARDS | 5 (6.75%) | 4 (5.7%) | 1 (-5 to 5) | 1.01 (0.34 to 2.32) | 0.86 | χ² 0.0667181, P 0.796176, F 1 |
| Length of stay, d | 18 (14–22) | 20 (13–25) | 2 (-3 to 3) | 0.2 4(0.15 to 1.13) | 0.42 | quantiles |
| Admitted to ICU | 5 (6.75) | 4 (5.7) | 1 (-5 to 5) | 1.01 (0.34 to 2.32) | 0.55 | χ² 0.0667181, P 0.796176, F 1 |
| New-onset stroke | 1 (1.35) | 0 | - | - | - | χ² 0.952561, P 0.329068, F 1 |

> ICU intensive care unit, ARDS adult respiratory distress syndrome, KDIGO Kidney Disease: Improving Global Outcomes, UCS urine concentration score

> The KDIGO guidelines address the definition, classification, and management of acute kidney injury and chronic kidney disease. Severe bradycardia refers to a heartbeat of &lt; 40 beats/min due to multiple factors, and cannot be simply attributed to the doses of vasoactive agents. The timepoints for the measurement of the UCS &lt; 3.5 were at the end of surgery and 24 h after surgery, the final proportion was obtained by dividing total number of UCS points &lt; 3.5 by the sum of measurements

</details>

<details>
<summary>PMC12870050 · Table 5 · Comparisons between renal injury biomarkers at various timepoints</summary>

| Biomarker | Group | Baseline | End of surgery | POD 2 | Independent check |
|---|---|---|---|---|---|
| NGAL, median (IQR), ng/mL | Individualized care | 24.5 (12.1–36.2) | 26.1 (13.5–50.4)\* | 22.4 (10.3–48.6) \* | quantiles |
| ↓ | Usual care | 29.8 (19.5–39.8) | 39.0 (25.3–45.8) | 37.4 (20.8–45.8) | quantiles |
| KIM-1, median (IQR), ng/mL | Individualized care | 1.4 (0.9–2.3) | 1.2 (0.7–2.0)# | 0.9 (0.5–1.7)\* | quantiles |
| ↓ | Usual care | 1.5(1.1–1.8) | 1.7(1.2–1.9) | 1.6(1.1–1.9) | quantiles |

> Compared to the usual care group, \*P &lt; 0.05, #P &lt; 0.01. NGAL, neutrophil gelatinase-associated lipocalin

> KIM-1 kidney injury molecule-1, POD 2 postoperative day 2

> The distributions of serum NGAL and KIM-1 levels were skewed after one-way analysis of variance; therefore, the Mann–Whitney U test was used for analysis

</details>

### PMC11520686 · Effect of multimodal opioid-sparing anesthesia on intestinal function and prognosis of elderly patients with hypertension after colorectal cancer surgery

Source [PMC11520686.xml](../raw_sources/xml/PMC11520686.xml) · SHA-256 `db97c8fcf15b83fac5ee1c5132ed9059b5d4ffb3baecdc6a069e5800bb427e4a`

**Abstract · Purpose**

> Colorectal cancer (CRC) surgery in elderly patients with hypertension poses challenges due to potential complications and prolonged recovery. This study aimed to assess the impact of multimodal opioid-sparing anesthesia on intestinal function and prognosis of elderly hypertension patients undergoing CRC surgery.

**Abstract · Methods**

> A total of 80 elderly hypertension patients who underwent open surgery for CRC in the People’s Hospital of Xinjiang Uygur Autonomous Region from October 2020 to October 2022 were selected and randomly divided into two group (A and B, n = 40) through the random number table method. Group A received multimodal opioid-sparing anesthesia, defined as low-dose opioid general anesthesia combined with a transversus abdominis plane block, incision infiltration with local anesthetics, and postoperative analgesia via a patient-controlled analgesia (PCA) pump, with the remifentanil dose set at one-third (± 10%) of the conventional group’s dose. Group B received conventional opioid anesthesia, involving standard general anesthesia maintained with remifentanil at 0.4–0.5 µg/(kg·min), incision infiltration with local anesthetics, and postoperative PCA. Primary outcomes included mean arterial pressure (MAP) and heart rate (HR), changes in albumin, C-reactive protein (CRP) and white blood cell (WBC), indicators of intestinal function recovery (the recovery time of bowel sounds, the first exhaust time, the first defecation time and the feeding recovery time), and visual analogue scale (VAS) pain scores. Second outcomes included postoperative complications and total hospital stays.

**Abstract · Results**

> After excluding 8 patients, 72 were included in the final analysis. Compared with patients in the B group, patients in the A group exhibited shorter recovery time of bowel sounds, first exhaust time and feeding recovery time (P &lt; 0.05), higher levels of postoperative albumin, and lower levels of CRP and WBC (P &lt; 0.05). Moreover, the incidence of nausea and vomiting was lower and the total hospital stays were fewer in the A group than in the B group (P &lt; 0.05).

**Abstract · Conclusion**

> Multimodal opioid-sparing anesthesia contributes to rapid recovery of postoperative intestinal function and reduction of postoperative adverse reactions. Therefore, it is safe and feasible to apply multimodal opioid-sparing anesthesia to elderly hypertension patients receiving open surgery for CRC.

**Sec6 · Outcome measures**

> Primary outcome: Intestinal function recovery indicators, such as the recovery time of bowel sounds (the time when normal bowel sounds are first auscultated), the first exhaust time (the time when the patient first expels gas from the anus after surgery), the first defecation time and the feeding recovery time (when the patient first tolerates a soft liquid diet after surgery), were record. The vital signs, including MAP and heart rate (HR), were recorded at four time points: upon entry (T0), at intubation (T1), at extubation (T2) and 1 h after extubation (T3). Prognostic indicators, including the changes in albumin, C-reactive protein (CRP) and white blood cell (WBC) on the first day before and after surgery, as well as the visual analogue scale (VAS) pain scores 3 days after surgery (1–3 points indicated mild pain; 4–10 points indicated moderate and severe pain), were monitored.

> Secondary outcomes: General information and intraoperative factors were collected, including gender, age, BMI, ASA classification, surgery type (right hemicolectomy only/left hemicolectomy only/total colectomy /Hartmann procedure/others), surgery time, anesthesia time and hemorrhage volume. Postoperative complications (such as fever, nausea and vomiting, deep vein thrombosis, intestinal obstruction) and total hospital stays were record.

**Sec7 · Statistical analysis**

> SPSS 25.0 and GraphPad Prism 8.0 software were employed for statistical analysis. Firstly, the Shapiro-Wilk test was applied to check the normal distribution of measurement data. The measurement data conforming to the normal distribution were expressed by the mean ± standard deviation (SD), and the T test was used for comparison between groups. The measurement data conforming to the skewed distribution were expressed by median (the 1st quartile, the 3rd quartile) [M (Q1, Q3)], and Mann-Whitney U test was adopted for comparison between groups. The enumeration data were expressed by n (%), and χ2 was used for comparison between groups. P &lt; 0.05 indicated a significant difference.

**Sec15 · Conclusion**

> This study demonstrates that multimodal opioid-sparing anesthesia significantly improves the postoperative recovery of intestinal function and reduces complications in elderly hypertensive patients undergoing colorectal cancer surgery. Specifically, it shortens the recovery time for bowel sounds, first exhaust, and feeding, and decreases the incidence of nausea, vomiting, and overall hospital stay duration, compared to conventional opioid anesthesia. Clinically, these findings suggest that multimodal opioid-sparing anesthesia could be a safer and more effective alternative in managing anesthesia for elderly patients, minimizing opioid-related adverse effects while promoting faster recovery.

<details>
<summary>PMC11520686 · Table 1 · Comparison between two groups of patients in general information and intraoperative indexes [n (%), mean ± SD, median (Q1, Q3)]</summary>

| Indexes | A group (n = 36) | B group (n = 36) | t/z/χ² | P values | Independent check |
|---|---|---|---|---|---|
| Gender (case, male/ female) | 25/11 | 23/13 | 0.250 | 0.617 | χ²(1) 0.25, P 0.617075 |
| Age (year, mean ± SD) | 69.86 ± 4.02 | 70.42 ± 4.87 | -0.528 | 0.599 | t -0.532079, P 0.596356, W 0.596416 |
| BMI (kg/m², mean ± SD) | 22.77 ± 2.48 | 23.39 ± 2.89 | -0.984 | 0.328 | t -0.976836, P 0.332014, W 0.332092 |
| ASA classification (II/III) | 22/14 | 25/11 | 0.551 | 0.458 | χ²(1) 0.551489, P 0.45771 |
| Surgery type (right hemicolectomy only/left hemicolectomy only/total colectomy /Hartmann procedure/others) | 12/6/6/8/4 | 11/7/6/9/3 | 0.322 | 0.988 | χ²(4) 0.322082, P 0.988344 |
| Surgery time (h, mean ± SD) | 3.68 ± 1.06 | 3.59 ± 1.02 | 0.351 | 0.726 | t 0.367084, P 0.714664, W 0.714666 |
| Anesthesia time (h, mean ± SD) | 4.35 ± 1.03 | 4.36 ± 0.97 | -0.035 | 0.972 | t -0.0424073, P 0.966295, W 0.966295 |
| Hemorrhage volume [mL, M(Q1, Q3)] | 100 (50,150) | 100 (50,138) | -0.302 | 0.763 | quantiles |

> A group: multimodal opioid-sparing anesthesia; B group: anesthesia with conventional dosage of opioids; BMI: body mass index; ASA: American Society of Anesthesiology

</details>

<details>
<summary>PMC11520686 · Table 2 · Comparison between two groups of patients in mean arterial pressure (MAP) and heart rate (HR) at different time points (mean ± SD)</summary>

|  |  | A group (n = 36) | B group (n = 36) | t | P | Independent check |
|---|---|---|---|---|---|---|
| MAP | T0 | 98.07 ± 8.81 | 97.34 ± 8.33 | 0.359 | 0.720 | t 0.36125, P 0.719, W 0.719004 |
| ↓ | T1 | 100.13 ± 8.68 | 101.68 ± 8.45 | -0.771 | 0.444 | t -0.767717, P 0.445237, W 0.445239 |
| ↓ | T2 | 94.80 ± 7.77 | 95.78 ± 7.92 | -0.530 | 0.598 | t -0.529968, P 0.597811, W 0.597812 |
| ↓ | T3 | 93.94 ± 7.57 | 94.27 ± 7.74 | -0.186 | 0.853 | t -0.182885, P 0.855417, W 0.855417 |
| HR | T0 | 79.25 ± 9.30 | 78.56 ± 7.48 | 0.349 | 0.728 | t 0.346884, P 0.729719, W 0.729767 |
| ↓ | T1 | 82.58 ± 9.10 | 82.50 ± 7.70 | 0.042 | 0.967 | t 0.0402665, P 0.967995, W 0.967998 |
| ↓ | T2 | 76.33 ± 9.18 | 75.72 ± 6.99 | 0.318 | 0.752 | t 0.317204, P 0.752033, W 0.752099 |
| ↓ | T3 | 75.44 ± 8.49 | 74.92 ± 7.21 | 0.284 | 0.777 | t 0.280112, P 0.780218, W 0.78024 |

> A group: multimodal opioid-sparing anesthesia; B group: anesthesia with conventional dosage of opioids; MAP: mean arterial pressure; HR: heart rate. T0: the time at entry; T1: the time at intubation; T2: the time at extubation; T3: 1 h after extubation

</details>

<details>
<summary>PMC11520686 · Table 3 · Postoperative recovery for intestinal function in two groups of patients (mean ± SD)</summary>

| Indexes | A group (n = 36) | B group (n = 36) | t | P values | Independent check |
|---|---|---|---|---|---|
| Recovery time of bowel sounds (days) | 1.98 ± 0.49 | 2.43 ± 0.59 | -3.517 | &lt; 0.001 | t -3.52047, P 0.000762283, W 0.000775558 |
| The first exhaust time (days) | 2.60 ± 0.53 | 3.05 ± 0.57 | -3.469 | &lt; 0.001 | t -3.46896, P 0.000898216, W 0.000900536 |
| The first defecation time (days) | 3.44 ± 0.51 | 3.68 ± 0.60 | -1.825 | 0.072 | t -1.82865, P 0.0717116, W 0.0718223 |
| Feeding recovery time (days) | 3.88 ± 0.50 | 4.25 ± 0.62 | -2.769 | 0.007 | t -2.78722, P 0.00683812, W 0.00691055 |

> A group: multimodal opioid-sparing anesthesia; B group: anesthesia with conventional dosage of opioids

</details>

<details>
<summary>PMC11520686 · Table 4 · Changes in albumin, C-reactive protein (CRP) and white blood cell (WBC) between two groups of patients before and after surgery (mean ± SD)</summary>

|  |  | A group (n = 36) | B group (n = 36) | t | P | Independent check |
|---|---|---|---|---|---|---|
| Albumin (g/L) | Preoperative | 36.27 ± 3.35 | 36.62 ± 3.94 | -0.403 | 0.688 | t -0.406059, P 0.685938, W 0.68597 |
| ↓ | Postoperative | 34.61 ± 3.32 | 31.66 ± 4.47 | 3.187 | 0.002 | t 3.17884, P 0.00220248, W 0.00227026 |
| CRP (mg/L) | Preoperative | 28.58 ± 13.85 | 60.62 ± 16.76 | -0.633 | 0.529 | t -8.84182, P 5.1578e-13, W 6.83696e-13 |
| ↓ | Postoperative | 30.56 ± 12.57 | 77.25 ± 24.51 | -3.361 | &lt; 0.001 | t -10.1701, P 1.97244e-15, W 5.51201e-14 |
| WBC (×10⁹/L) | Preoperative | 7.26 ± 1.59 | 6.76 ± 1.48 | 1.388 | -3.377 | t 1.38108, P 0.171647, W 0.17167 |
| ↓ | Postoperative | 11.20 ± 1.86 | 13.19 ± 3.00 | 0.169 | &lt; 0.001 | t -3.38261, P 0.00117879, W 0.0012864 |

> A group: multimodal opioid-sparing anesthesia; B group: anesthesia with conventional dosage of opioids; CRP: C-reactive protein; WBC: white blood cell

</details>

<details>
<summary>PMC11520686 · Table 5 · Comparison of clinical prognosis between two groups of patients (mean ± SD) [n (%)]</summary>

| Indexes | A group (n = 36) | B group (n = 36) | x²/t | P | Independent check |
|---|---|---|---|---|---|
| VAS pain score on the 1st day |  |  | 0.158 | 0.691 |  |
| Mild pain | 33 (91.7) | 32 (88.9) |  |  | χ² 0.158242, P 0.69078, F 1 |
| Moderate and severe pain | 3 (8.3) | 4 (11.1) |  |  |  |
| VAS pain score on the 2nd day |  |  | 0.107 | 0.743 |  |
| Mild pain | 30 (83.3) | 31 (86.1) |  |  | χ² 0.107303, P 0.743236, F 1 |
| Moderate and severe pain | 6 (16.7) | 5 (13.9) |  |  |  |
| VAS pain score on the 3rd day |  |  | 0.348 | 0.555 |  |
| Mild pain | 35 (97.2) | 34 (94.4) |  |  | χ² 0.347826, P 0.555346, F 1 |
| Moderate and severe pain | 1 (2.8) | 2 (5.6) |  |  |  |
| Postoperative complications |  |  |  |  |  |
| Fever | 7 (19.4) | 9 (25.0) | 0.321 | 0.571 | χ² 0.321429, P 0.57075, F 0.777546 |
| Nausea and vomiting | 2 (5.6) | 10 (27.8) | 6.400 | 0.011 | χ² 6.4, P 0.011412, F 0.0238254 |
| Deep venous thrombosis | 0 | 0 | - | - | constant |
| Intestinal obstruction | 0 | 0 | - | - | constant |
| Total hospital stays (days) | 12.00 ± 3.05 | 14.61 ± 3.42 | -3.415 | &lt; 0.001 | t -3.41738, P 0.00105709, W 0.00106349 |

> A group: multimodal opioid-sparing anesthesia; B group: anesthesia with conventional dosage of opioids; VAS: visual analogue scale

</details>

## Appendix B. Reproduce the central tests

Run this Python block from the project root with the interpreter specified above. It reads only the three XML files. Row indices count the header as zero and include category headings. The binary output gives χ², Pearson P, Yates P, Fisher P, one-sided z P and one-sided Fisher P. The effect output gives RR and its limits, then RD and its limits in percentage points. Continuous output gives Student t and P followed by Welch t and P.

```python
import xml.etree.ElementTree as et, re
import numpy as np
from scipy import stats as st
from math import sqrt, exp
from itertools import product
from math import comb, prod
from scipy.optimize import minimize_scalar

files=['PMC10996115','PMC12870050','PMC11520686']
paths=['raw_sources/xml/'+id+'.xml' for id in files]
xml=list(map(et.parse,paths))

def txt(a):return ' '.join(''.join(a.itertext()).split()) if a is not None else ''

def table(a,i):
    return [[txt(x) for x in row] for row in a.find(f".//table-wrap[@id='Tab{i}']").findall('.//tr')]
A,B,C=[[None]+[table(x,i+1) for i in range(len(x.findall('.//table-wrap')))] for x in xml]

def count(s):return int(s.split('(')[0])

def binary(a,b,n,m):
    x=[[a,n-a],[b,m-b]]
    q,p,*_=st.chi2_contingency(x,correction=False)
    y=st.chi2_contingency(x,correction=True).pvalue
    f=st.fisher_exact(x).pvalue
    one=st.fisher_exact(x,alternative='greater' if a/n>b/m else 'less').pvalue
    pool=(a+b)/(n+m)
    z=(a/n-b/m)/sqrt(pool*(1-pool)*(1/n+1/m))
    assert np.isclose(2*st.norm.sf(abs(z)),p)
    return q,p,y,f,p/2,one

def rr(a,b,n,m):
    r=a/n/(b/m)
    d=1.96*sqrt(1/a+1/b-1/n-1/m)
    diff=a/n-b/m
    e=1.96*sqrt(a/n*(1-a/n)/n+b/m*(1-b/m)/m)
    return r,r*exp(-d),r*exp(d),100*diff,100*(diff-e),100*(diff+e)

def ms(v):return [float(x) for x in re.findall(r'\d+(?:\.\d+)?',v.replace(',',''))]

def cont(s,t,n,m):
    a,b=ms(s)
    c,d=ms(t)
    return [float(z) for pooled in [True,False] for z in st.ttest_ind_from_stats(a,b,n,c,d,m,equal_var=pooled)]

def fmt(z):return ' '.join('%.8g'%float(i) for i in z)

for i in [21,40,44,16,13,30,24,19]:
    label,b,a,p=A[4][i]
    args=(count(a),count(b),90,89)
    print("STEMI",i,label,p,fmt(binary(*args)),fmt(rr(*args)))
for start,end in [(13,17),(18,22),(40,43),(44,47)]:
    x=np.array([[count(r[1]),count(r[2])] for r in A[4][start:end]])
    assert list(x.sum(axis=0))==[89,90]
    margins=list(map(int,x.sum(axis=1)))
    def weight(v):
        return prod(comb(n,k) for n,k in zip(margins,v))
    observed=weight(x[:,0])
    total=extreme=0
    for v in product(*(range(n+1) for n in margins[:-1])):
        k=89-sum(v)
        if 0<=k<=margins[-1]:
            w=weight((*v,k))
            total+=w
            if w<=observed:
                extreme+=w
    assert total==comb(179,89)
    u=st.mannwhitneyu(*(np.repeat(np.arange(len(z)),z) for z in x.T),
                      method='asymptotic')
    print("Global",start,st.chi2_contingency(x,correction=False)[:3],
          extreme/total,u)
for a,b in product([23,24],[13,14]):
    print("Hypothetical composite",a,b,fmt(binary(a,b,90,89)))
for row in [B[4][2],B[4][6],B[4][10],B[3][20]]:
    n,m=(148,140) if row==B[4][6] else (74,70)
    args=(count(row[1]),count(row[2]),n,m)
    print(row[0],fmt(binary(*args)),fmt(rr(*args)))
for n,m in [(74,70),(59,12)]:
    print("Dose",n,m,fmt(cont(*B[3][15][1:3],n,m)))

def fraction(n,s,k):
    return np.repeat([0.,.5,1.],[n-s+k,s-2*k,k])
a,b=map(count,B[4][6][1:3])
ps=[st.ttest_ind(fraction(74,a,i),fraction(70,b,j),equal_var=False).pvalue
    for i in range(a//2+1) for j in range(b//2+1)]
print("UCS",len(ps),min(ps),max(ps),sum(p<.05 for p in ps))
for row in C[3][1:]+C[4][1:]+[C[5][-1]]:
    print(row,fmt(cont(*row[-4:-2],36,36)))
(x,s),(z,h),(y,t),(w,g)=[ms(v) for row in C[4][3:5] for v in row[-4:-2]]
dx,dy=x-z,y-w
X,Y,Z=s*s+h*h,t*t+g*g,s*t+h*g
# r*Z spans all possible sums of the two within-arm covariances.

def adjusted(r):
    slope=r*Z/X
    mse=35*(Y-slope*slope*X)/69
    return (dy-slope*dx)/sqrt(mse*(2/36+dx*dx/(35*X)))
opt=minimize_scalar(lambda r:abs(adjusted(r)),bounds=(-1,1),method='bounded')
print("ANCOVA",opt.x,opt.fun,2*st.t.sf(opt.fun,69))
for r in [-1,0,.468033914,.5,1]:
    stat=(dy-dx)*6/sqrt(X+Y-2*r*Z)
    print("Change",r,stat,2*st.t.sf(abs(stat),70))
```
