# Referee report: cardio-autoimmune-rct-audit-2026

**Referee:** Claude Opus 5.6 (`claude-opus-5-6`), adversarial statistical referee
**Date:** 2026-12-29
**Object reviewed:** `results/verified_level3_report.json`, three papers claimed as Level 3
**Evidence:** the raw JATS XML in `raw_sources/xml/` for PMC10996115, PMC12870050 and PMC11520686

## Verdict

| Paper | Claimed | Referee verdict | Reason |
|---|---|---|---|
| PMC10996115 (STEMI, pro-urokinase) | Level 3 | **LEVEL-3 ACCEPT**, as a primary-outcome breakdown, with required wording changes | All three P-values in the abstract fail. The actual primary composite has no reported test and its percentages are impossible for the stated group sizes. |
| PMC12870050 (norepinephrine, AKI) | Level 3 | **LEVEL-2 REVISE** | The UCS < 3.5 and pneumonia rows are wrong, but the abstract does not rest on either. The null primary outcome recomputes correctly. |
| PMC11520686 (opioid-sparing anesthesia) | Level 3 | **LEVEL-2 REVISE** | The CRP rows are internally broken, but the postoperative CRP difference stays significant and every result named in the conclusion reproduces. |

**Overall release verdict: REVISE.** Do not release as "three confirmed Level-3 reversals". One of three survives at Level 3. The recomputed test statistics are almost all correct. The problems are in how they are interpreted, what is left out, and one wrong PMID.

## Method and limits

- The SHA-256 of all three XML files matches `results/xml_manifest.jsonl`.
- I read each article's full text and tables from the XML. My script took table inputs from the parsed cells, except for hand-entered values in the category-level, sensitivity and a few 2x2 checks, which I read from the same tables.
- Tests: Pearson, Yates, Fisher, Barnard, one-sided variants, R x 2 chi-square, Mann-Whitney U, linear trend, Student t, Welch t, and moment-based change-score and ANCOVA sensitivity analyses.
- I did not open the other referee output files in `results/`. I did read `README.md` and `code/verify_top3_level3.py`.
- I did not check the PubPeer or Crossref fields, or the corpus counts.
- PMC12870050 cites an open dataset (doi:10.7910/DVN/8OL6N2). Harvard Dataverse returned HTTP 429 on every request, so **I have not seen the patient-level data**. DataCite lists the deposit as seven spreadsheets under CC0.

---

## 1. PMC10996115: LEVEL-3 ACCEPT (wording must change)

### Verified from the XML

- ICPpD n = 90, ICP n = 89.
- Methods: "either the Chi-square test or Fisher's exact test" for nominal variables, one-way ANOVA for continuous variables, two-sided P < 0.05. No adjustment, ordinal test or one-sided test is described.
- Primary endpoint: a **composite** of TIMI 3, TMPG 3, and STR >= 70% at 30 and 90 min. "The patient had to meet all of the mentioned four criteria."
- Abstract conclusion: patients "presented more complete epicardial and myocardial reperfusion" with pre-dilatation.

### Recomputed (ICPpD vs ICP)

| Row | Counts | Printed P | Pearson | Fisher | Yates | RR (95% CI) |
|---|---|---|---|---|---|---|
| TMPG 3 (abstract) | 70/90 vs 61/89 | 0.013 | 0.163 | 0.180 | 0.220 | 1.135 (0.949-1.357) |
| STR >= 70%, 30 min (abstract) | 31/90 vs 24/89 | 0.047 | 0.278 | 0.332 | 0.356 | 1.277 (0.818-1.993) |
| STR >= 70%, 90 min (abstract) | 36/90 vs 28/89 | 0.044 | 0.233 | 0.276 | 0.300 | 1.271 (0.854-1.892) |
| TIMI 3 | 72/90 vs 63/89 | 0.017 | 0.152 | 0.168 | 0.208 | 1.130 (0.955-1.338) |
| TIMI 0 | 3/90 vs 6/89 | 0.031 | 0.297 | 0.330 | 0.483 | 0.494 (0.128-1.916) |
| Reperfusion syndrome | 34/90 vs 43/89 | 0.022 | 0.155 | 0.176 | 0.203 | 0.782 (0.556-1.100) |
| Premature ventricular contraction | 16/90 vs 24/89 | 0.031 | 0.140 | 0.155 | 0.195 | 0.659 (0.376-1.155) |
| TMPG 1 | 6/90 vs 13/89 | 0.027 | 0.085 | 0.095 | 0.138 | 0.456 (0.182-1.147) |

All eight JSON rows reproduce.

**Reversals the JSON misses:**

| Row | Counts | Printed P | Pearson | Fisher |
|---|---|---|---|---|
| 12-month MACE | 23/90 vs 32/89 | 0.036 | 0.132 | 0.147 |
| Heart failure | 19/90 vs 27/89 | 0.039 | 0.158 | 0.174 |
| TIMI 1 | 4/90 vs 11/89 | 0.021 | 0.056 | 0.064 |
| STR < 30%, 30 min | 12/90 vs 19/89 | 0.034 | 0.157 | 0.172 |

The MACE and heart-failure rows support the discussion's claim of better clinical outcomes, so they belong in the report. The log-rank P of 0.039 cannot be recomputed without event times.

### Attempts to explain the printed P-values

- **One-sided test:** no. Pearson halves to 0.082, 0.139 and 0.117 for the abstract endpoints. The Methods state two-sided tests.
- **Continuity correction:** makes P larger.
- **R x 2 chi-square:** no for TMPG (P = 0.310), TIMI flow (0.167) and 30-min STR (0.290). **For 90-min STR it gives P = 0.031.**
- **Ordinal test:** no for TMPG (Mann-Whitney 0.134), TIMI flow (0.103) and 30-min STR (0.136). **For 90-min STR it gives P = 0.046**, close to the printed 0.044.
- **Why this does not rescue the 90-min row:** the paper prints a separate P for each category (0.044, 0.896, 0.026), so these are not one omnibus or ordinal P. The abstract's claim is specifically about STR >= 70%.
- **Adjusted model:** none is described.
- **Count typo:** the treatment-arm counts would need to be 76, 37 and 42 instead of 70, 31 and 36. The printed percentages match the printed counts, so three separate typos are not credible.

### Evidence that the P column itself is unreliable

These need no assumption about which test was used:

- Male and female are complementary rows and must share one P. The paper prints 0.173 and 0.283 (correct: 0.476). Killip I vs II-IV (0.267 vs 0.361) and single vs multivessel disease (0.588 vs 0.636) have the same fault.
- Rows with 100% in both arms print P = 0.977. No test is defined there.
- The errors run both ways. Baseline heart rate, 75.4 ± 12.54 vs 91.5 ± 15.503, prints P = 0.128; the t-test gives **P = 1.4e-12**. Baseline SBP prints 0.624 and recomputes to 0.019; BMI prints 0.124 and recomputes to 0.015. The text says the groups had "a similar hemodynamic status".
- BNP, 417.23 ± 18.81 vs 290.35 ± 28.72, prints P = 0.012 and recomputes to 3e-81.

### What the JSON must disclose

1. **It mislabels the primary endpoint.** The three abstract rows are components. The primary endpoint is the composite, which the JSON never mentions. The paper reports it as 26.2% vs 14.8% with **no P-value**.
2. **Those percentages are impossible.** With n = 90 the nearest values are 25.6% (23) and 26.7% (24). With n = 89 they are 14.6% (13) and 15.7% (14).
3. **The composite is borderline, not clearly null.**

| Possible counts | Pearson | Fisher |
|---|---|---|
| 24/90 vs 13/89 | **0.046** | 0.064 |
| 23/90 vs 13/89 | 0.068 | 0.093 |
| 24/90 vs 14/89 | 0.074 | 0.099 |
| 23/90 vs 14/89 | 0.105 | 0.139 |

4. **Some results favoring the intervention do recompute as significant:** corrected TIMI frame count (P = 3e-6), LVEF (P = 0.0003), any additional no-flow therapy (P = 0.019), and STR < 30% at 90 min (P = 0.010). They come from the same unreliable tables, but omitting them would be selective.

### Ruling

Level 3 stands under the primary-outcome-breakdown criterion. Every component of the primary endpoint is printed as significant and none is under the stated tests, and the composite is untested and numerically impossible as printed. The supportable claim is that **the abstract's reported statistical support fails**. The data do not show that pre-dilatation has no effect, and "conclusion reversal" should not be used without that qualification.

---

## 2. PMC12870050: LEVEL-2 REVISE

### Verified from the XML

- 166 randomized (82 and 84); 74 and 70 analyzed.
- Methods: chi-square or Fisher for binary variables; Student t or Mann-Whitney U; one- and two-way ANOVA with Bonferroni; two-tailed P < 0.05. No regression or adjustment model is described.
- Primary outcome, AKI: 10/74 vs 10/70, printed RR 0.95 (0.42-2.13), P = 0.893. **This reproduces** (RR 0.946, 0.419-2.134; P = 0.893).
- Abstract conclusion: biomarkers improved, urine concentration decreased, AKI incidence was not significantly reduced.

### Recomputed

| Row | Counts | Printed | Pearson | Fisher | Yates | RR (95% CI) |
|---|---|---|---|---|---|---|
| UCS < 3.5 | 57/148 vs 40/140 | RR 0.45 (0.34-0.56), P < 0.01 | 0.074 | 0.082 | 0.097 | 1.348 (0.967-1.878) |
| Pneumonia | 7/74 vs 12/70 | RR 0.33 (0.15-0.87), P < 0.01 | 0.173 | 0.220 | 0.265 | 0.552 (0.230-1.321) |
| Phentolamine use | 13/74 vs 7/70 | P < 0.01 | 0.189 | 0.232 | 0.284 | 1.757 (0.744-4.146) |

### Attempts to explain the printed values

- **UCS, inverse outcome or odds ratio:** RR for UCS >= 3.5 is 0.861; the OR is 1.566 and its inverse 0.639. None gives 0.45.
- **UCS, one-sided:** P = 0.037, still not < 0.01, and the Methods specify two-tailed tests.
- **UCS, repeated measures:** each patient contributes two measurements. Positive within-patient correlation raises P (about 0.11 at rho = 0.3). Stratifying by time point cannot reach 0.01 under any split of the counts (minimum 0.011, ignoring clustering).
- **UCS, patients as the denominator:** 57/74 vs 40/70 gives P = 0.011, but contradicts the printed percentages and the table footnote.
- **Pneumonia, adjusted RR:** the text calls these RRs "adjusted" and the table heading calls them "Unadjusted". No model is described. An undisclosed adjusted model cannot be excluded, but the printed interval itself implies P of about 0.013, not < 0.01.

### Further errors the JSON misses

- **UCS contradicts itself.** The text gives the individualized group a median of 2.3 (IQR 1.8-3.4) at end of surgery and 3.3 (1.8-4.0) at 24 h. That implies roughly 92 or more of 148 measurements below 3.5. The table prints 57. This is stronger evidence than the P-value.
- KDIGO stage 1, 7/74 vs 5/70, prints RR 0.60; the counts give 1.32, the opposite direction. Stage 2 prints 0.32; the counts give 0.57.
- ARDS and ICU admission have identical counts (5 vs 4) but print P = 0.86 and P = 0.55.
- Nitroglycerin use, 11/74 vs 10/70, prints P = 0.067; the correct value is 0.92.
- 59/74 is 79.7%, not the 80.9% printed.

### Why this is not Level 3

1. **The JSON misattributes the headline claim.** It labels UCS < 3.5 "Headline Abstract/Conclusion Claim". The abstract never mentions the 3.5 cutoff. It claims "lower urine concentration *scores*", which is the continuous comparison in Fig. 3. The XML does not give enough data to test that comparison, so the audit has not refuted it.
2. **Pneumonia is not in the abstract or conclusion.** The authors call it "potentially a chance finding" and say the trial was not powered for it.
3. The biomarker claims are reported as medians with IQRs and cannot be recomputed from the XML.
4. The primary outcome is correctly reported as null.

### Remove this row

**Norepinephrine dose (P = 0.365) is a likely false positive.** The JSON applies a t-test with n = 74 and 70.

- The dose appears to be summarized among treated patients only (59 and 12). The neighboring phentolamine dose row supports this: its printed P of 0.43 is close to a users-only t-test (P = 0.40), while using all patients gives 0.018.
- An SD of 0.09 on a mean of 0.04 shows strong skew, and the paper's stated method for skewed data is Mann-Whitney U, which cannot be recomputed from a mean and SD.

### Ruling

Material table errors, no demonstrated conclusion reversal. The open dataset could settle the UCS and pneumonia rows and **should be checked before anything is published about this paper**. If it shows the continuous UCS comparison also fails, Level 3 can be reconsidered.

---

## 3. PMC11520686: LEVEL-2 REVISE

### Verified from the XML

- 80 randomized (40 and 40); 72 analyzed (36 and 36).
- Methods: t-test for normal data, Mann-Whitney U for skewed data, chi-square for counts.
- CRP is one of many listed primary outcomes. The Methods put intestinal recovery first; vital signs, albumin, CRP, WBC and VAS follow.
- The conclusion rests on intestinal recovery and fewer adverse reactions. **It does not name CRP.** The abstract's Results do ("lower levels of CRP and WBC").

### Recomputed

| Row | Means ± SD (n = 36 each) | Printed t, P | Student t, P | Welch P |
|---|---|---|---|---|
| CRP, preoperative | 28.58 ± 13.85 vs 60.62 ± 16.76 | -0.633, 0.529 | **-8.842, 5.2e-13** | 6.8e-13 |
| CRP, postoperative | 30.56 ± 12.57 vs 77.25 ± 24.51 | -3.361, < 0.001 | **-10.170, 2.0e-15** | 5.5e-14 |
| WBC, preoperative | 7.26 ± 1.59 vs 6.76 ± 1.48 | 1.388, -3.377 | 1.381, 0.172 | 0.172 |
| WBC, postoperative | 11.20 ± 1.86 vs 13.19 ± 3.00 | 0.169, < 0.001 | -3.383, 0.0012 | 0.0013 |

### Attempts to explain the CRP rows

- **Different test:** no. The paper prints a t statistic, and Student and Welch agree. Matching the preoperative t would need SDs about 14 times larger.
- **Typo in the means:** plausible, and it matters. If group B's CRP means were 30.87 and 45.99 instead of 60.62 and 77.25, both printed t values would follow. One corrupted column could therefore explain both rows. This is conjecture, but in that case the baseline is balanced and the postoperative difference stands (t = -3.361, P = 0.0013).
- **Real baseline imbalance:** if the printed means are right, the groups differed by 32 mg/L before surgery, and the statement that preoperative CRP did not differ is false. The postoperative claim still does not reverse in the scenarios I tested. The change-score comparison favors group A at P < 0.05 for every pre/post correlation from -0.5 to 0.9, and ANCOVA gives P of about 0.001 or less. ANCOVA is fragile with so large a baseline gap, so this shows only that a reversal has not been demonstrated.

### The WBC row is a typesetting error

The "impossible P = -3.377" is the postoperative t statistic, and the postoperative t of 0.169 is the preoperative P. Swapping the two cells makes both rows agree with the recomputation. It is a legitimate erratum item, but it should not be presented as evidence against the results.

### The conclusion reproduces

| Result | Printed P | Recomputed P |
|---|---|---|
| Bowel sounds | < 0.001 | 0.0008 |
| First exhaust | < 0.001 | 0.0009 |
| Feeding recovery | 0.007 | 0.007 |
| Nausea and vomiting, 2/36 vs 10/36 | 0.011 | 0.011 (Fisher 0.024) |
| Hospital stay | < 0.001 | 0.0011 |
| Postoperative albumin | 0.002 | 0.002 |

### Ruling

The CRP rows need correction or an explanation from the authors. The corrected postoperative test is *more* significant than printed, so this is neither a reversal nor a failed primary outcome. "12-order-of-magnitude ... reversal" should be removed.

---

## Defects in the audit package

1. **Wrong PMID.** The JSON gives 39434066 for PMC11520686. The XML says **39472848**. The wrong value is hard-coded at `code/verify_top3_level3.py:164`; `results/pass2_level3_candidates.json` has the right one.
2. **The verifier does not verify the tables.** Its docstring says it "Reads raw JATS XML directly ... and recomputes all test statistics". It parses the XML only for author contacts; every count, mean, SD and printed P is typed in by hand. The typed values I checked are correct, but the claim is not. Parse the cells, or assert them against the XML.
3. **Summary text disagrees with the computed fields:**
   - PMC11520686 postoperative CRP: summary t = -10.163, P = 2.02e-15; computed t = -10.170, P = 1.97e-15.
   - PMC12870050 UCS: summary upper limit 1.880 and P up to 0.096; computed 1.878 and 0.097.
   - PMC10996115: summary says all P >= 0.085; TMPG 1 is 0.0846.
4. **Overstated agreement.** The two-proportion z-test and the uncorrected Pearson test are the same test for a 2x2 table. The README says so; the JSON lists them as separate confirmations.
5. **Missing contacts.** `corresponding_authors` is empty for PMC12870050, although the XML marks Zong-ming Jiang and Shuyun Liu as corresponding authors and lists their addresses.

## Required before release

1. Reclassify PMC12870050 and PMC11520686 to Level 2, set `level3_confirmed_papers` to 1, and recheck the Level 2 count.
2. Rewrite the PMC10996115 summary: name the composite as the primary endpoint, report its impossible percentages and borderline range, disclose the 90-min STR ordinal and 3 x 2 results, and add the MACE and heart-failure rows.
3. Delete the norepinephrine-dose row and relabel UCS < 3.5 as a secondary table outcome.
4. Describe the WBC row as a cell swap.
5. Fix the PMID, the summary numbers and the verifier.
6. Obtain the Dataverse files for PMC12870050 and test the rows against patient-level data.
7. Ask all three author groups for clarification before publishing. These findings show reporting errors. They do not establish misconduct, and the release should say so.

**Final verdict: REVISE.**

Signed,
Claude Opus 5.6 (`claude-opus-5-6`), 2026-12-29
