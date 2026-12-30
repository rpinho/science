# Blind false-negative audit of 50 scanner-negative reports

**11/50 (22%) had a verified material reporting or numerical error under the grading decisions below. No primary conclusion reversal was verified.** Some articles give conflicting values for the same endpoint. Others report statistics that cannot be reproduced from the displayed inputs. An invalid result in a table does not establish that the underlying trial analysis was invalid.

| Highest grade per report | Reports | Share |
|---|---:|---:|
| L0 · No verified error | 20 | 40% |
| L1 · Nonmaterial discrepancy | 19 | 38% |
| L2 · Material outcome error | 11 | 22% |
| L3 · Verified primary reversal | 0 | 0% |

This estimates the share of sampled **negative reports** with at least one material miss. The conventional false-negative rate requires the number of true errors among scanner positives as well. A descriptive Wilson 95% interval is 12.8–35.2% assuming independent random draws. It does not capture classification uncertainty. The sample includes two protocols (#6 and #40) and secondary reports. Retaining all 50 preserves the requested denominator. Omitting just the two protocols gives 11/48 (22.9%). No report was replaced.

## The three relaxed hits

| PMCID | Decision on the flagged item | Highest grade | Basis |
|---|---|---|---|
| PMC13057382 | L1 | L2 | Median age below Q1. Separately the ineffective-efforts CI excludes its estimate and contradicts the null result. |
| PMC10553160 | L2 | L2 | Complication cognition has a printed .304 against a two-sided pooled p of 2.25×10⁻⁹. |
| PMC13091607 | False positive | L1 | Birthweight uses grams and SD. Unrelated enrollment and cesarean numbers disagree. |

**9 of the other 47** have material misses. They are PMC12093656, PMC12020190, PMC11319030, PMC9903939, PMC7801792, PMC9930691, PMC5857106, PMC8371509, PMC6977765.

## Which errors affect interpretation?

- **Contradictions on the principal comparisons** include an impossible event mean (#4), an invalid probability for a CPP time point (#7), two sets of hospitalization means (#14), mislabeled re-engagement subgroups (#18) and a false claim about both arms reaching a majority seizure-free (#44).
- **Other material results** include the ineffective-effort CI (#19), the per-embryo implantation RR (#24), direction and significance problems for wound-care outcomes (#33), a tenfold discrepancy in a recurrence CI limit (#36), feeding-time direction and symptom p values (#43), and the cognition and pregnancy comparisons (#47).
- **Sensitivity to grading** matters. I treated a named physiological outcome at one time point (#7), an asynchrony component (#19), an explicitly defined implantation endpoint (#24) and the earlier recurrence estimate (#36) as key. Removing all four from the material set would leave 7/50. Conversely I treated ancillary blood chemistry (#11), an ancillary neonatal quartile (#25) and exploratory subgroup sensitivity estimates (#26) as nonmaterial. The case notes preserve these errors for reclassification.

## Scope and reproducibility

I used only the frozen JSON, supplied dossier and local raw PMC JATS files. The prompt and dossier identify the three leads, so the audit is blind to external verdicts but those leads were known. The seed is 20261230. All 50 article identifiers and all 50 supplied 16-character SHA-256 prefixes matched. I read all 162 dossier tables (2,710 rows), including nonnumeric framework and resource tables. The XML adds 154 rows, including a second table in the same wrapper in #34. The audit covers **163 XML table elements, 2,864 raw rows and 2,508 abstract/body paragraph entries**. Paragraph entries can overlap when JATS nests captions or paragraphs.

Run `python code/test2_audit_astra.py` from the workspace with Python 3.12, NumPy 2.2.6 and SciPy 1.15.3. The optional `--diagnostics` stream includes permissive parsing candidates and sensitivity analyses. The case ledger below records the adjudications. T numbers count XML table elements in order, including highlights and the extra #34 table. They can differ from printed labels. Row and column indices start at 0 and include headers. XML quotations use concatenated element text with whitespace collapsed. Vertical dividers separate actual XML cells, including cells that span multiple rows or columns. Quotes are fragments, with ellipses outside the original wording.

### Checks and limits

- Checked each table for repeated row/column vectors, denominators, proportion bounds, subgroup sums, arm totals, intervals, summary type and reported tests as applicable. Compared overlaps against the raw cells and notes. Spans, repeated n rows, sparse events, subgroups, missing values and cumulative visits can mimic duplication or impossible percentages.
- Scanned every abstract and body paragraph after removing table wrappers, including primary-outcome statements, and indexed 574 explicit p comparisons against table numbers. Matching a numeric token alone does not identify an endpoint. The appendix gives the prose index, including comparisons with no table equivalent. Figures represented only by image references, external supplements and participant records were outside the inputs. This is a full source screen with targeted verification. It cannot establish that every printed number is correct.
- Recomputed identifiable independent contrasts with pooled and Welch two-sided t tests. Checked Pearson, continuity-corrected and two-sided Fisher probabilities where applicable. For three arms with modest totals, exact probabilities sum tables with fixed margins having hypergeometric weights no greater than observed. For ratios, checked containment, direction, denominators and conventional log-scale intervals. Log-Wald diagnostics use the interval width divided by 3.919928 on the log scale. These checks do not impose Wald inference where another method is possible.
- Used the reported model, endpoint population, pairing, significance threshold and noninferiority margin for interpretation. No independent-test discrepancy alone counted against a plausible adjusted, paired, cluster, survival, rank or repeated-measures analysis. Rounding of input means can move an approximate p value. Results reported as .000 were treated as rounded. L0 includes insufficient data for verification or plausible explanations. L1 includes nonmaterial baseline and ancillary errors. L2 requires a demonstrable contradiction on a primary or key outcome. L3 requires a verified primary significance or treatment direction reversal. The unit of counting is the article, once at its highest level.

## Article register

| # | PMCID | Outcome or scope | Dossier tables | XML rows | Grade |
|---:|---|---|---:|---:|---|
| 01 | [PMC9978593](https://pmc.ncbi.nlm.nih.gov/articles/PMC9978593/) | Antibiotic concentrations | 4 | 80 | L0 |
| 02 | [PMC10567907](https://pmc.ncbi.nlm.nih.gov/articles/PMC10567907/) | Lung function | 3 | 84 | L0 |
| 03 | [PMC6085787](https://pmc.ncbi.nlm.nih.gov/articles/PMC6085787/) | Recrudescence and reinfection | 0 | 0 | L1 |
| 04 | [PMC12093656](https://pmc.ncbi.nlm.nih.gov/articles/PMC12093656/) | COPD exacerbations | 6 | 120 | L2 |
| 05 | [PMC8652603](https://pmc.ncbi.nlm.nih.gov/articles/PMC8652603/) | Asthma quality of life | 2 | 83 | L1 |
| 06 | [PMC7326344](https://pmc.ncbi.nlm.nih.gov/articles/PMC7326344/) | Khanya protocol | 1 | 10 | L0 |
| 07 | [PMC12020190](https://pmc.ncbi.nlm.nih.gov/articles/PMC12020190/) | Cerebral perfusion pressure | 3 | 43 | L2 |
| 08 | [PMC6934178](https://pmc.ncbi.nlm.nih.gov/articles/PMC6934178/) | Japanese safety extension | 3 | 39 | L0 |
| 09 | [PMC6231690](https://pmc.ncbi.nlm.nih.gov/articles/PMC6231690/) | Six-month cure | 4 | 62 | L1 |
| 10 | [PMC8010445](https://pmc.ncbi.nlm.nih.gov/articles/PMC8010445/) | Cough score | 3 | 60 | L1 |
| 11 | [PMC12101805](https://pmc.ncbi.nlm.nih.gov/articles/PMC12101805/) | Cycling oxygen uptake | 4 | 89 | L1 |
| 12 | [PMC12165995](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165995/) | Surgical site infection | 3 | 30 | L1 |
| 13 | [PMC6821007](https://pmc.ncbi.nlm.nih.gov/articles/PMC6821007/) | Trough FEV1 and dyspnea | 3 | 81 | L0 |
| 14 | [PMC11319030](https://pmc.ncbi.nlm.nih.gov/articles/PMC11319030/) | Hospitalization and asthma scores | 2 | 31 | L2 |
| 15 | [PMC9458823](https://pmc.ncbi.nlm.nih.gov/articles/PMC9458823/) | Day 3 awake cough frequency | 4 | 44 | L0 |
| 16 | [PMC12710365](https://pmc.ncbi.nlm.nih.gov/articles/PMC12710365/) | Agrarian diet | 2 | 40 | L0 |
| 17 | [PMC9145163](https://pmc.ncbi.nlm.nih.gov/articles/PMC9145163/) | Readmission | 1 | 42 | L1 |
| 18 | [PMC9903939](https://pmc.ncbi.nlm.nih.gov/articles/PMC9903939/) | 90-day re-engagement | 3 | 194 | L2 |
| 19 | [PMC13057382](https://pmc.ncbi.nlm.nih.gov/articles/PMC13057382/) | Crossover asynchrony | 2 | 53 | L2 |
| 20 | [PMC13899986](https://pmc.ncbi.nlm.nih.gov/articles/PMC13899986/) | Heart rate and mortality | 4 | 63 | L1 |
| 21 | [PMC11521501](https://pmc.ncbi.nlm.nih.gov/articles/PMC11521501/) | Monocyte phenotypes | 0 | 0 | L0 |
| 22 | [PMC10533958](https://pmc.ncbi.nlm.nih.gov/articles/PMC10533958/) | Cerebral oxygenation | 2 | 23 | L1 |
| 23 | [PMC5989765](https://pmc.ncbi.nlm.nih.gov/articles/PMC5989765/) | Pharmacokinetics | 5 | 42 | L0 |
| 24 | [PMC7801792](https://pmc.ncbi.nlm.nih.gov/articles/PMC7801792/) | Implantation after scratching | 5 | 76 | L2 |
| 25 | [PMC11609989](https://pmc.ncbi.nlm.nih.gov/articles/PMC11609989/) | Amniotomy and delivery | 3 | 85 | L1 |
| 26 | [PMC6510910](https://pmc.ncbi.nlm.nih.gov/articles/PMC6510910/) | HIV testing and sexual behavior | 8 | 137 | L1 |
| 27 | [PMC6850202](https://pmc.ncbi.nlm.nih.gov/articles/PMC6850202/) | Childhood asthma symptoms | 3 | 94 | L0 |
| 28 | [PMC8071399](https://pmc.ncbi.nlm.nih.gov/articles/PMC8071399/) | Rehabilitation and exercise | 1 | 15 | L1 |
| 29 | [PMC6590784](https://pmc.ncbi.nlm.nih.gov/articles/PMC6590784/) | Mass administration safety | 4 | 38 | L0 |
| 30 | [PMC8949268](https://pmc.ncbi.nlm.nih.gov/articles/PMC8949268/) | Day 7 clinical cure | 5 | 84 | L1 |
| 31 | [PMC7896361](https://pmc.ncbi.nlm.nih.gov/articles/PMC7896361/) | Heart-rate recovery | 2 | 16 | L0 |
| 32 | [PMC11523604](https://pmc.ncbi.nlm.nih.gov/articles/PMC11523604/) | Labor duration and experience | 3 | 58 | L1 |
| 33 | [PMC9930691](https://pmc.ncbi.nlm.nih.gov/articles/PMC9930691/) | Wound healing and hospital stay | 2 | 16 | L2 |
| 34 | [PMC8861953](https://pmc.ncbi.nlm.nih.gov/articles/PMC8861953/) | Buttonhole cannulation | 2 | 27 | L0 |
| 35 | [PMC13617206](https://pmc.ncbi.nlm.nih.gov/articles/PMC13617206/) | Otitis externa cure | 5 | 98 | L1 |
| 36 | [PMC5857106](https://pmc.ncbi.nlm.nih.gov/articles/PMC5857106/) | Malaria recurrence | 6 | 76 | L2 |
| 37 | [PMC7974321](https://pmc.ncbi.nlm.nih.gov/articles/PMC7974321/) | Infant gut microbiota | 2 | 76 | L0 |
| 38 | [PMC13895519](https://pmc.ncbi.nlm.nih.gov/articles/PMC13895519/) | Week 24 viral suppression | 3 | 75 | L0 |
| 39 | [PMC9545224](https://pmc.ncbi.nlm.nih.gov/articles/PMC9545224/) | HBV DNA decline | 4 | 20 | L1 |
| 40 | [PMC10953165](https://pmc.ncbi.nlm.nih.gov/articles/PMC10953165/) | SAIA-HTN protocol | 4 | 68 | L0 |
| 41 | [PMC10721780](https://pmc.ncbi.nlm.nih.gov/articles/PMC10721780/) | Endotoxin reduction | 2 | 42 | L0 |
| 42 | [PMC8840549](https://pmc.ncbi.nlm.nih.gov/articles/PMC8840549/) | Postoperative urinary symptoms | 2 | 35 | L1 |
| 43 | [PMC8371509](https://pmc.ncbi.nlm.nih.gov/articles/PMC8371509/) | Feeding intolerance | 3 | 41 | L2 |
| 44 | [PMC6977765](https://pmc.ncbi.nlm.nih.gov/articles/PMC6977765/) | Month 4 seizure freedom | 7 | 95 | L2 |
| 45 | [PMC8215102](https://pmc.ncbi.nlm.nih.gov/articles/PMC8215102/) | Antibiotic-associated diarrhea | 4 | 37 | L1 |
| 46 | [PMC6776830](https://pmc.ncbi.nlm.nih.gov/articles/PMC6776830/) | Penicillin noninferiority | 4 | 56 | L0 |
| 47 | [PMC10553160](https://pmc.ncbi.nlm.nih.gov/articles/PMC10553160/) | IVF nursing and pregnancy | 5 | 39 | L2 |
| 48 | [PMC11917019](https://pmc.ncbi.nlm.nih.gov/articles/PMC11917019/) | Mask ventilation | 4 | 32 | L0 |
| 49 | [PMC13091607](https://pmc.ncbi.nlm.nih.gov/articles/PMC13091607/) | Breastfeeding after hypoglycemia | 2 | 24 | L1 |
| 50 | [PMC5803606](https://pmc.ncbi.nlm.nih.gov/articles/PMC5803606/) | Nutrition safety and tolerability | 3 | 91 | L0 |

## Evidence and adjudication

### 01 · PMC9978593 · L0 · Antibiotic concentrations

Randomization totals 12 + 15 + 15 = 42. The overlapping exposure groups sum separately to 11 + 12 + 14 = 37 and 9 + 13 + 11 = 33. Patient coverage and sample coverage have different units. All PK estimates lie within their displayed intervals. Both modeled attainment grids stay within 0–100%.

<details><summary>XML evidence and table coverage</summary>

**Plasma concentration of orally administered amoxicillin and clindamycin in patients receiving haemodialysis**  
DOI `10.1093/jac/dkad002` · SHA-256 prefix `e98ac12f68006533`

- T1 · 61 rows · Baseline characteristics for patients in each randomization group
- T2 · 9 rows · Population PK estimates
- T3 · 5 rows · PTA for amoxicillin during the entire HD period
- T4 · 5 rows · PTA for clindamycin during the entire HD period

```text
T1 r2  Total (n) | 12 | 15 | 15
T1 r3  AMX (n) | 11 | 12 | 14
T1 r4  CLI (n) | 9 | 13 | 11
T2 r1  Population mean (95% CI) | V/F (L) | 20.6 (12.6–33.6) | 57.7 (45.3–73.4)
T3 r4  120 | 75.7 | 52.2 | 31.9
T4 r4  120 | 93.7 | 86.6 | 77.6
¶2  In the amoxicillin cohort (n = 37), 84% of patients and 95% of all plasma amoxicillin concentrations were above or at the threshold throughout the dialysis …
```

</details>

### 02 · PMC10567907 · L0 · Lung function

Week 52 pre-bronchodilator FEV1 change contrast 0.23 − 0.10 = 0.13 L, inside 0.08–0.18. The two arm columns share one contrast via colspan. Subgroup changes have SEs, baseline data have SDs. Week 52 combined strata sum to 471 and 453.

<details><summary>XML evidence and table coverage</summary>

**Effect of Tezepelumab on Lung Function in Patients With Severe, Uncontrolled Asthma in the Phase 3 NAVIGATOR Study**  
DOI `10.1007/s12325-023-02659-y` · SHA-256 prefix `a51c5e571399ff02`

- T1 · 6 rows · Severe asthma has been associated with airway inflammation and remodeling, leading to the progressive decline of lung function over time and increas…
- T2 · 52 rows · Change from baseline to week 2 and week 52 in lung function parameters
- T3 · 26 rows · Change from baseline to week 52 in pre-bronchodilator FEV1 in patients grouped by disease duration, baseline post-bronchodilator FEV1 reversibility,…

```text
T2 r5  LS mean change from baseline (SE) | 0.16 (0.02) | 0.05 (0.02) | 0.23 (0.02) | 0.10 (0.02)
T2 r6  LS mean difference (95% CI) | 0.11 (0.07, 0.15) | 0.13 (0.08, 0.18)
T2 r51  LS mean difference (95% CI) | 12.5 (7.69, 17.21) | 14.9 (6.31, 23.41)
T3 r18  < 20% and < 0.7 | 1.6 (0.5) | 1.6 (0.5) | 0.21 (0.03) | 0.04 (0.03) | 0.18 (0.10, 0.25)
¶2  … weeks compared with placebo [least-squares mean difference (95% confidence interval): pre-bronchodilator FEV1, 0.13 (0.08, 0.18) L; post-bronchodilator FEV1, 0.12 (0.07, 0.16) L; FVC, 0.13 (0.07, 0.19) L; FEV1/FVC ratio, 2.06% (1.22%, …
```

</details>

### 03 · PMC6085787 · L1 · Recrudescence and reinfection

The abstract and figure reverse the order of endpoints relative to the Results sentence. Treatment failure is assigned .768 in the endpoint-specific text. With 109 pairs, 6.4% and 4.6% imply 7 and 5, giving two-sided Fisher .767952. If all 38 recurrences classify into those two categories, 31 vs 33 reinfections give .881855. The precise .887 is unresolved. These paired assays do not support an independent reanalysis from marginals alone. No main table.

<details><summary>XML evidence and table coverage</summary>

**Comparison of Two Genotyping Methods for Distinguishing Recrudescence from Reinfection in Antimalarial Drug Efficacy/Effectiveness Trials**  
DOI `10.4269/ajtmh.18-0002` · SHA-256 prefix `32114a16b074b5c7`


```text
¶0  … recrudescence and reinfection estimated by the two methods did not differ significantly (Fisher’s exact test; P = 0.887 and P = 0.768, respectively). There was a strong agreement between the two methods in predicting treatment outcomes …
¶8  … of reinfection and treatment failure did not differ significantly between methods (Fisher’s exact test; P = 0.887 and P = 0.768, respectively) (Figure 1A). There was a strong concordance between the two methods in predicting treatment …
¶8  … presumably reflects subtle differences in the resolution power of the two assays. Treatment failure rate was 6.4% by the 24-SNP Barcoding Assay and 4.6% by msp-1 and msp-2 genotyping (P = 0.768). The small discrepancy between recrudescence …
```

</details>

### 04 · PMC12093656 · L2 · COPD exacerbations

The 52-week follow-up bins are mutually exclusive. The experimental counts sum to 228. Even putting every ≥3 case at exactly three gives 86 + 2×27 + 3×9 = 167 events, mean ≥ 0.73245614. The reported 0.72 allows at most 0.725. The same minimal vector has sample SD 0.82012093. Increasing any top-bin value increases variance. Both figures contradict the displayed distribution. This is the primary event measure during follow-up. The treatment-year mean contrast gives pooled p = .002036.
 
The quoted χ² values 10.511 and 95.673 reproduce the four-category comparisons, not the binary proportions discussed beside them. Fewer than three and at least three are complementary, so they cannot give opposite significance decisions in the same binary comparison. A binary follow-up test gives p = 3.67×10⁻¹¹. T4 week 52 percent-predicted FEV1 and T5 week 26 dyspnea have interval/p tensions, but the methods allow rank tests. No primary reversal established.

<details><summary>XML evidence and table coverage</summary>

**Effect of traditional Chinese medicine combined with conventional Western medicine for patients with severe/very severe chronic obstructive pulmonary disease: a multi-center, randomized, double-blind, controlled study**  
DOI `10.1186/s13020-025-01117-x` · SHA-256 prefix `a1c2a0a8ab6c47ee`

- T1 · 19 rows · Main components of TCM granules
- T2 · 31 rows · Baseline characteristics of included COPD patients
- T3 · 24 rows · Comparison of the acute exacerbation
- T4 · 16 rows · Comparison of the lung function
- T5 · 16 rows · Comparison of the mMRC, 6MWT, and CAT
- T6 · 14 rows · Adverse events in the experimental and control group

```text
T3 r3  0 | 149 (65.4) | 127 (53.1) | 
T3 r4  1 | 44 (19.3) | 48 (20.1) | 
T3 r5  2 | 18 (7.9) | 37 (15.5) | 
T3 r6  ≥3 | 17 (7.5) | 27 (11.3) | 
T3 r7  Number of AECOPD events per patient, mean ± SD | 0.63 ± 1.15 | 1.03 ± 1.59 | 0.002
T3 r12  0 | 106 (46.5) | 40 (16.7) | 
T3 r13  1 | 86 (37.7) | 62 (25.9) | 
T3 r14  2 | 27 (11.8) | 75 (31.4) | 
T3 r15  ≥3 | 9 (3.9) | 62 (25.9) | 
T3 r16  Number of AECOPD events per patient, mean ± SD | 0.72 ± 0.80 | 1.81 ± 1.31 | <0.001
¶25  The primary outcome measure is the frequency of AEs in COPD. An AE is defined as an acute onset of respiratory symptoms in patients with …
¶41  … participants (46.9%) in the control group experienced at least one AE of COPD (between-group comparison: χ2 = 10.511, P = 0.015). The frequency of AEs was significantly lower in the trial group compared to the control group (0.63 …
¶42  During the 52-week follow-up, no significant difference was observed between the groups in the incidence of fewer than three AEs. However, 9 participants (3.9%) in the trial group and 62 participants (25.9%) in the control group experienced …
¶42  … comparison: χ2 = 95.673, P < 0.001). The frequency of AEs in the trial group remained lower than in the control group (0.72 vs. 1.81 events per patient per year, P < 0.001). No significant difference in the length of hospital stays due to …
```

</details>

### 05 · PMC8652603 · L1 · Asthma quality of life

T1 management mean 5.27 exceeds the printed range maximum .007. Both self-efficacy arm means print as 4.63, so 4.59 cannot be their weighted mean. Routine office totals fit 319 respondents. The adjusted 15-month quality-of-life contrast is 0.75 − 0.37 = 0.38. The treatment coefficient 0.25 is a separate model quantity.

<details><summary>XML evidence and table coverage</summary>

**Long-term Effectiveness of a Peer-Led Asthma Self-management Program on Asthma Outcomes in Adolescents Living in Urban Areas**  
DOI `10.1001/jamanetworkopen.2021.37492` · SHA-256 prefix `7acd17e4c81ddb5c`

- T1 · 42 rows · Participant Characteristics and Study Variables at Baseline, by Treatment Group
- T2 · 41 rows · Longitudinal Associations of the Treatment With Outcome Measures in AMDs vs Baseline for Each Group After Controlling for Sex, Camp Season, and Site…

```text
T1 r24  Management | 5.33 (1.54) [0.00-7.00] | 5.27 (1.66) [0.00-.007] | 5.39 (1.39) [1.00-7.00]
T1 r25  Self-efficacy | 4.59 (0.83) [1.71-6.00] | 4.63 (0.82) [1.79-6.00] | 4.63 (0.83) [1.71-6.00]
¶9  … in outcomes than the adult-led group, with adjusted mean differences (AMDs) between baseline and 15 months of 0.75 vs 0.37 for quality of life (between-group AMD, 0.38; 95% CI, 0.07 to 0.63) and −0.59 vs −0.31 for asthma control …
```

</details>

### 06 · PMC7326344 · L0 · Khanya protocol

Protocol. The RE-AIM table defines outcomes. Feasibility and adherence outcomes are prospective. No observed efficacy contrast to grade. Retained in the sample.

<details><summary>XML evidence and table coverage</summary>

**Project Khanya: a randomized, hybrid effectiveness-implementation trial of a peer-delivered behavioral intervention for ART adherence and substance use in Cape Town, South Africa**  
DOI `10.1186/s43058-020-00004-w` · SHA-256 prefix `4a048231beac2fe1`

- T1 · 10 rows · RE-AIM framework applied to study outcomes

```text
¶2  Results of this trial will provide important evidence as to whether peer delivery of an integrated intervention for ART adherence …
```

</details>

### 07 · PMC12020190 · L2 · Cerebral perfusion pressure

T3 explicitly labels the control CPP row p value. At T0 the printed value 3.52 exceeds 1. CPP is one of the two central physiological outcomes. The direction in the prose also needs checking. Control medians at T3 and T5 are 78 and 77 against 76 at rest despite the word inferior. The direction of a paired rank contrast cannot be deduced from those marginal medians. No repair to .352 or .0352 is identifiable. This is a verified invalid result in a main outcome table, with no verified reversal.

<details><summary>XML evidence and table coverage</summary>

**Effects of rapid chest compression technique on intracranial and cerebral perfusion pressures in acute neurocritical patients: a randomized controlled trial**  
DOI `10.1186/s13054-025-05405-8` · SHA-256 prefix `6b4d891da4570f27`

- T1 · 12 rows · Eligibility criteria
- T2 · 12 rows · Sample description (ABI: acute brain injury) n = 50
- T3 · 19 rows · Intragroup mean or median values compared with the rest period (T − 5) and the respective p values

```text
T3 r0   |  | T − 5 | T0 | T1 | T2 | T3 | T4 | T5 | T + 5 | T + 30
T3 r7  CPP | Median | 76 | 75 | 77 | 78 | 78 | 78 | 77 | 75 | 75
T3 r8  Control | IQR | (68–89.5) | (69–83) | (70–85) | (71.5–86) | (71–86) | (70.5–87) | (70.5–88.5) | (65.5–84.5) | (69–87.5)
T3 r9   | p value |  | 3.52 | .727 | .167 | .040 | .36 | .048 | .670 | .050
¶41  … found between the groups at any time. Compared with the preintervention rest period, the CPP was significantly inferior at T1, T2 and T4 during the intervention period and at T + 5 postintervention in the intervention group and at T3, …
```

</details>

### 08 · PMC6934178 · L0 · Japanese safety extension

139 + 138 + 70 + 69 = 416. Each arm’s mild, moderate and severe counts sum to its any-event count. The four rates span 82.6–82.9%. Period-specific denominators decline. Patients can occur in multiple periods.

<details><summary>XML evidence and table coverage</summary>

**Long-Term Safety and Efficacy of Budesonide/Glycopyrrolate/Formoterol Fumarate Metered Dose Inhaler Formulated Using Co-Suspension Delivery Technology in Japanese Patients with COPD**  
DOI `10.2147/copd.s220861` · SHA-256 prefix `836bd9ad701a52f6`

- T1 · 14 rows · Summary of Adverse Events (Japanese Safety Population)
- T2 · 17 rows · Adverse Events Occurring in ≥3% of Patients in Any Treatment Group (Japanese Safety Population)
- T3 · 8 rows · Summary of Adverse Events by Time Period (Japanese Safety Population)

```text
T1 r1  Patients with ≥1 TEAE | 115 (82.7) | 114 (82.6) | 58 (82.9) | 57 (82.6)
T1 r2  Mild | 66 (47.5) | 60 (43.5) | 36 (51.4) | 31 (44.9)
T1 r3  Moderate | 34 (24.5) | 33 (23.9) | 17 (24.3) | 17 (24.6)
T1 r4  Severe | 15 (10.8) | 21 (15.2) | 5 (7.1) | 9 (13.0)
T1 r10  Patients with confirmedb pneumonia | 13 (9.4) | 5 (3.6) | 4 (5.7) | 2 (2.9)
¶2  The safety population included 416 patients who received BGF MDI (n=139), GFF MDI (n=138), BFF MDI (n=70), or BUD/FORM DPI (n=69). Treatment-emergent …
```

</details>

### 09 · PMC6231690 · L1 · Six-month cure

The second dose arm’s T1 age counts sum to 43. T3 gives 1 + 27 + 20 + 5 = 53, consistent with the T1 percentages. In T4 swelling, exact 3×2 p = .975705 for 15, 17, 16 of 53 each, versus .701. Headache exact p = .028507. Six-month cures sum to 118 and the two- versus three-dose Fisher p = .028332 supports .03. Decimal commas are preserved.

<details><summary>XML evidence and table coverage</summary>

**An open label randomized clinical trial comparing the safety and effectiveness of one, two or three weekly pentamidine isethionate doses (seven milligrams per kilogram) in the treatment of cutaneous leishmaniasis in the Amazon Region**  
DOI `10.1371/journal.pntd.0006850` · SHA-256 prefix `9b099937f6217b0e`

- T1 · 20 rows · Baseline characteristics of the included patients with ACL in Manaus in 2013–2015.
- T2 · 11 rows · Follow-up endpoint results in treatment groups.
- T3 · 12 rows · Responses to treatment at follow-up six months after the treatment for ACL according to sex and age of patients in Manaus in 2013–2015.
- T4 · 19 rows · Adverse events six months after treatment according to the treatment group of ACL patients in Manaus in 2013–2015.

```text
T1 r3  < 18 | 1 (1,9) | 1 (1,9) | 2 (3,8)
T1 r4  18 |— 36 | 30 (56,6) | 21 (50,9) | 29 (54,7)
T1 r5  36 |— 54 | 20 (37,7) | 17 (37,7) | 20 (37,7)
T1 r6  > = 54 | 2 (3,8) | 4 (9,4) | 2 (3,8)
T2 r7  No. of patients healed/failed | 24 | 29 | 43 | 10 | 51 | 2 | <0,001
T3 r7  < 18 | 1 | 100,0 | 1 | 1 | 100,0 | 1 | 2 | 100,0 | 2 | 4
T3 r8  18–36 | 17 | 56,7 | 30 | 21 | 77,8 | 27 | 28 | 96,6 | 29 | 86
T3 r9  36–54 | 6 | 30,0 | 20 | 17 | 85,0 | 20 | 19 | 95,0 | 20 | 60
T3 r10  > 54 | 0 | 0,0 | 2 | 4 | 80,0 | 5 | 2 | 100,0 | 2 | 9
T4 r5  Swelling at injection site | 15 | 28,3 | 17 | 32,1 | 16 | 30,2 | 48 | 0,701
T4 r10  Headache | 2 | 3,8 | 0 | 0,0 | 6 | 11,3 | 8 | 0,029*
¶33  … patients with ACL regardless of the identified Leishmania species. The clinically cured proportion was 45.3% (24/53) in the single PI dose group, 81.1% (43/53) in the two PI dose group, and 96.2% (51/53) in the three PI dose group. …
```

</details>

### 10 · PMC8010445 · L1 · Cough score

Prior-treatment p values in T1 rows 13–18 do not reproduce under the specified categorical test. Both 7 vs 7 and 12 vs 12 with equal n = 37 give p = 1 by Pearson or Fisher. The social-domain baseline Borg coefficient has an asymmetric CI, a possible sign typo only. The adjusted LCQ total −1.26 lies inside −2.69 to 0.17. No independent t-test substituted for the mixed model.

<details><summary>XML evidence and table coverage</summary>

**Effects of Oral Procaterol for Postinfectious Cough in Adults: Single-Centre, Randomized Double-Blind, Placebo-Controlled Trial**  
DOI `10.4082/kjfm.19.0118` · SHA-256 prefix `c4d2f06863928d00`

- T1 · 47 rows · Baseline characteristics of subjects administered procaterol or placebo
- T2 · 8 rows · Comparison of the LCQ-T score after 4 weeks between procaterol and placebo groups (intention-to-treat analyses)
- T3 · 5 rows · Adverse events

```text
T1 r15  Corticosteroids | 7 (18.9) | 7 (18.9) | 0.422
T1 r16  Cough suppressants | 12 (32.4) | 12 (32.4) | 0.730
T2 r3  Procaterol | -1.26 (-2.69 to 0.17) | -0.35 (-0.76 to 0.06) | -0.53 (-1.06 to 0.01) | -0.38 (-0.92 to 0.16)
T2 r5  Borg Cough Scale score at baseline | -0.59 (-0.94 to -0.24) | -0.18 (-0.28 to -0.09) | -0.17 (-0.30 to -0.04) | -0.23 (-0.36 to 0.10)
¶16  … baseline data between the two groups, an independent t-test or Mann-Whitney test for continuous variables and chi-square test for categorical variables were used. A mixed linear regression model was applied to assess the treatment effect …
```

</details>

### 11 · PMC12101805 · L1 · Cycling oxygen uptake

The primary contrast is (596 − 226) − (729 − 237) = −122 mL/min. In T2 the ancillary lactate contrast is (1.7 − 1.0) − (2.4 − 1.0) = −0.7, but +0.7 is printed and exceeds the upper bound +0.1. PaO₂ also gives −0.5 from displayed means versus +0.5. These are sign problems in additional blood-gas measurements. I counted the lactate error as minor because it is ancillary to the named oxygen uptake, ventilation and hemodynamics outcomes and the CI and p remain nonsignificant. A definition counting all secondary lab values would raise this paper to L2. No refit of the crossover model.

<details><summary>XML evidence and table coverage</summary>

**Effect of Eccentric Cycling on Oxygen Uptake and Hemodynamics in Patients with Chronic Obstructive Pulmonary Disease: A Randomized Controlled Crossover Trial**  
DOI `10.1159/000545787` · SHA-256 prefix `6c422f614ffbc91c`

- T1 · 49 rows · Patient characteristics (n = 17)
- T2 · 13 rows · Ergospirometry data at rest and end-exercise
- T3 · 18 rows · End-exercise ergospirometry data
- T4 · 9 rows · End-exercise echocardiography data

```text
T2 r2  VO2, mL/min | 237±69 | 226±50 | 729±102 (492) | 596±172 (370) | −122 (−213 to −47), 25 | 0.005
T2 r8  PaO2, kPa | 9.3±1.2 | 8.9±1.8 | 8.4±1.6 | 0.5 (−0.6 to 0.5), 5 | 0.987
T2 r12  Lactate, mmol/L | 1.0±0.4 | 2.4±0.7 | 1.7±1.1 | 0.7 (−1.4 to 0.1), 28 | 0.114
¶1  … identical submaximal stepwise incremental cycling tests using ECC and CON, each step increasing by 10 W. The main outcome was oxygen uptake (V˙O2). Additional outcomes were breath-by-breath ergospirometric measurements including minute …
¶21  … dead space fraction, V˙E/V˙O2 or oxygen uptake efficiency slope. Similarly, there was no difference in arterial blood gas parameters (Table 2).
```

</details>

### 12 · PMC12165995 · L1 · Surgical site infection

T2 and T3 mix a randomized total of 323 with strata totaling 81 + 82 + 81 + 76 = 320. T1 describes the randomized 323. The abstract and Results resolve the efficacy denominator as 162 + 158. Fisher p = .443297 reproduces .44, while the methods name χ² (Pearson .329682). T1 subgroup totals for liver disease give 8 and 11 versus 10 and 9, and myocardial infarction 4 and 5 versus 3 and 6. T2 prophylaxis and drainage percentages use the original strata. No change to the SSI finding.

<details><summary>XML evidence and table coverage</summary>

**Chlorhexidine - coated vs non-coated Suture to prevent surgical site infections following laparoscopic abdominal surgery (a prospective, randomized, controlled trial; NOVOTILAC)**  
DOI `10.1007/s00423-025-03757-x` · SHA-256 prefix `0855bcd5ae063695`

- T1 · 18 rows · Demographic and preoperative patient data showing the overall no. & results as well the results within the respective groups [non-coated (PGL) and C…
- T2 · 7 rows · Primary study endpoint of surgical site infections (SSI) in the appendectomy and cholecystectomy groups subdivided into non-coated (PGL) and chlorhe…
- T3 · 5 rows · Adverse (AE) and serious adverse events (SAE) in the appendectomy (APP) & cholecystectomy (CHO) groups subdivided into non-coated (PGL) and chlorhex…

```text
T1 r1  Operation (n =) | 323 | 162 | 161 | APP(n = 81) | APP-CHD(n = 83) | CHO(n = 81) | CHO-CHD(n = 78) | 
T1 r11  Chronic liver disease | 19 (5.9%) | 10 | 9 | 4 | 5 | 4 | 6 | n.s.
T1 r15  Myocardial infarct | 9 (2.8%) | 3 | 6 | 1 | 3 | 3 | 2 | n.s.
T2 r2  Patients | 323 | 81 | 82 | 81 | 76 | n.s.
T2 r3  SSI (A1-A2) | 16 (5%) | 5 (6.2%) | 1 (1.2%) | 5 (6.2%) | 5 (6.6%) | n.s.
T2 r5  Antibiotic prophylaxis | 245 (76%) | 72 (88.9%) | 72 (86.8%) | 53 (65.4%) | 48 (61.5%) | n.s.
T2 r6  Drainage | 93 (28.8%) | 16 (19.8%) | 22 (26.5%) | 29 (35.8%) | 26 (33.3%) | n.s.
T3 r2  Patients | 323 | 81 | 82 | 81 | 76 | n.s.
¶54  … 10 SSI-A1 were diagnosed in the PGL-group (n = 10/162; 6.2%) compared to 6 SSI-A1 in the PGL-CHD group (n = 6/158, 3.8%) with a non-significant tendency to a lower SSI (p = 0.44; Fig. 2).
```

</details>

### 13 · PMC6821007 · L0 · Trough FEV1 and dyspnea

Trough contrasts of 66 and 141 mL have positive limits. T2 adjusted dyspnea contrasts 0.37 and 0.45 are compatible with the displayed LS means to their precision. Responder odds ratios are modeled. The T1 multiple-race cell 3/812 = 0.37% shown as 1% may reflect whole-percent allocation. No material discrepancy.

<details><summary>XML evidence and table coverage</summary>

**Efficacy of umeclidinium/vilanterol versus umeclidinium and salmeterol monotherapies in symptomatic patients with COPD not receiving inhaled corticosteroids: the EMAX randomised trial**  
DOI `10.1186/s12931-019-1193-9` · SHA-256 prefix `8fb84a30078043ee`

- T1 · 32 rows · Patient demographics and baseline characteristics
- T2 · 32 rows · LS mean change from baseline and proportion of responders for patient reported-outcomes
- T3 · 17 rows · Adverse events

```text
T2 r3  LS mean (95% CI) | 1.68 (1.46, 1.89) | 1.30 (1.08, 1.53) | 1.22 (1.00, 1.44)
T2 r4  UMEC/VI vs comparator mean difference (95% CI) | – | 0.37 (0.06, 0.68) p = 0.018 | 0.45 (0.15, 0.76) p = 0.004
T2 r6  UMEC/VI vs comparator odds ratio (95% CI) | – | 1.43 (1.17, 1.75); p < 0.001 | 1.48 (1.21, 1.81); p < 0.001
¶2  Change from baseline in trough FEV1 at Week 24 was 66 mL (95% confidence interval [CI]: 43, 89) and 141 mL (95% CI: 118, 164) greater with umeclidinium/vilanterol versus …
```

</details>

### 14 · PMC11319030 · L2 · Hospitalization and asthma scores

Hospitalization is one of three sample-size outcomes. T1 gives Bilevel 6.87 ± 4.6 vs HFNC 4.25 ± 1.37. The Results give 6.10 ± 1.97 vs 4.35 ± 1.37. The differences are 2.62 and 1.75 days. The abstract agrees more closely with the latter. These are incompatible unadjusted descriptions. A usual t interval for the first table mean with n = 25 has half-width 1.898787, versus .02 printed.
 
The systemic corticosteroid interval 25.76–25.72 is reversed and excludes 25.84. T2 has a reversed FEF interval and discharge PAS 5.2 with lower limit 5.27, above even the rounding ceiling 5.25. Adjusted between-group intervals cannot reconcile these within-arm entries. The shorter-stay direction agrees.

<details><summary>XML evidence and table coverage</summary>

**Comparison of the effects of high-flow nasal cannula and bilevel positive airway pressure treatments as respiratory physiotherapy interventions for children with asthma exacerbation: a randomized clinical trial**  
DOI `10.31744/einstein_journal/2024ao0588` · SHA-256 prefix `1c16cbc0b5feca2d`

- T1 · 17 rows · General characteristics of the sample
- T2 · 14 rows · Data of the Bilevel and HFNC Groups

```text
T1 r7  Systemic corticosteroids (mg/6h) | 24.85±6.75 | (24.77–24.93) | 25.84±7.26 | (25.76–25.72) | (-3.64; 3.25)
T1 r15  Days of hospitalization | 6.87±4.6 | (6.85–6.89) | 4.25±1.37* | (4.23–4.26) | (-5.00; -0.69)
T1 r16  Days of oxygen use | 5.16±3.4 | (5.15–5.18) | 2.95±1.27* | (2.94–2.95) | (-3.52; -0.54)
T2 r4  FEF25%-75% | 24.58±15.0 (24.51-24.66) | - | 28±24.5 | 24.3±15.6 (24.25-24.40) | - | 40.76±19.3*† | (1.03; 0.55) | (1.05; 25.49)
T2 r8  PAS | 10.47±1.4 (10.44-10.5) | 9.11±0.8 (9.08-9.14) | 5.12±0.33 (5.1-5.14) | 10.78±1.65 (10.75-10.82) | 9.32±1.18 (9.29-9.34) | 5.2±0.6 (5.27-5.3) | (4.69; 5.94) | (-1.00;1.00)
¶37  The sample size was calculated based on a pilot study of the following three main outcomes (all with 80% power and alpha of 0.05): …
¶48  … of hospitalization attributable to asthma exacerbation was 4.35±1.37 days for the HFNC Group; however, it was 6.10±1.97 days for the Bilevel Group (Table 2).
```

</details>

### 15 · PMC9458823 · L0 · Day 3 awake cough frequency

The modified analysis set has 23 + 19 = 42 infected participants versus 46 randomized. The modeled difference is 2.4 − 2.7 = −0.3. The CI crosses zero, p .748 rounds to .75. Safety uses 23 per arm.

<details><summary>XML evidence and table coverage</summary>

**Treatment with the P2X3-Receptor Antagonist Gefapixant for Acute Cough in Induced Viral Upper Respiratory Tract Infection: A Phase 2a, Randomized, Placebo-Controlled Trial**  
DOI `10.1007/s41030-022-00193-w` · SHA-256 prefix `1722ccf7ff39586c`

- T1 · 6 rows · Why carry out this study?
- T2 · 12 rows · Baseline demographics and characteristics for all randomized participants
- T3 · 16 rows · Primary and secondary efficacy endpoints (modified full analysis set)
- T4 · 10 rows · Summary of AEs for all participants as treated

```text
T2 r10  Positive | 23 (100) | 19 (83) | 42 (91)
T3 r2  ACF on day 3, model-based mean (95% CI), coughs per hour | 2.4 (1.0, 3.8) | 2.7 (1.2, 4.2) | −0.3 (−2.3, 1.7) | 0.748
T4 r1  ≥ 1 AE | 23 (100) | 22 (96) | 45 (98)
¶23  … groups on day 3 [2.4 versus 2.7 coughs per hour, respectively; mean difference (95% CI), −0.3 (−2.3, 1.7); P = 0.75; Table 2]. The awake cough frequency ranges on day 3 were 0–11.8 coughs per hour (gefapixant group) and 0–12.5 coughs …
```

</details>

### 16 · PMC12710365 · L0 · Agrarian diet

Cohorts total 36 + 21 + 9 = 66. Baseline medians are within IQRs. Diet composition values describe diets. LDL reductions at two and four weeks recur consistently in text. Individual longitudinal and microbiome results cannot be reconstructed.

<details><summary>XML evidence and table coverage</summary>

**Agrarian diet improves metabolic health in HIV-positive men with Prevotella-rich microbiomes: results from a randomized trial**  
DOI `10.1128/msystems.01185-25` · SHA-256 prefix `253a70508ed6c412`

- T1 · 29 rows · Study populationa
- T2 · 11 rows · Standard diet compositionsa

```text
T1 r1  Sample number | 36 | 21 | 9
T1 r10  LDL-C (mg/dL) (median [IQR]) | 102.00 (83.00–117.50) | 94.00 (78.00–121.00) | 80.00 (72.00–112.00)
T2 r1  Fat (%) | 15 ± 0.0002 | 21.3 ± 1. 2 | 30 ± 0.0002 | 38.6 ± 0.8
¶0  … samples. The AD reduced plasma low-density lipoprotein cholesterol (LDL-C) in HIV(+)MSM, with median reductions of 0.4138 mmoL/L at 2 weeks and 0.2845 mmol/L at 4 weeks. Greater LDL-C reductions were predicted by Prevotella-rich/Bacteroides-poor …
```

</details>

### 17 · PMC9145163 · L1 · Readmission

The initial admission cause rows give 20 and 21 for groups of 20. Multiple causes might overlap, but even with overlap the combined COPD with/without infection count must be at least max(13,4) + max(5,9) = 22 across arms, above the narrative 18. Time to first readmission uses 19 vs 20, HR 1.74 within 0.81–3.75. Fisher tests reproduce .53 and .30 for the two secondary windows.

<details><summary>XML evidence and table coverage</summary>

**Effect of pharmacist-led inhaler technique assessment service on readmissions in hospitalized COPD patients: a randomized, controlled pilot study**  
DOI `10.1186/s12890-022-02004-z` · SHA-256 prefix `996780b03b850254`

- T1 · 42 rows · Patients’ baseline characteristics

```text
T1 r16  COPD exacerbation | 13 | 5 | 18
T1 r17  COPD exacerbation with infection | 4 | 9 | 13
¶33  … group. COPD exacerbation, with or without infection, was the most common cause of hospital admissions, in total, 18 patients.
¶35  … 3. The median time to readmission was 41 days in the intervention group and 95 days in the control group, (HR 1.74, 95% CI 0.81–3.75, p = 0.16). A sensitivity analysis adjusting for the duration of index hospital stay and number …
```

</details>

### 18 · PMC9903939 · L2 · 90-day re-engagement

T3 swaps the all-sites Black and Hispanic re-engagement results relative to T2 and the site rows. Black intervention denominators add to 123 + 134 + 203 = 460 with 55 + 68 + 132 = 255 successes. Controls give 141 + 119 + 195 = 455 with 63 + 60 + 77 = 200. Hispanic totals are 124/239 and 82/213. The two labels therefore assign outcomes and p values to the wrong populations. The Results specifically interpret the Black subgroup. Overall site counts give 170 + 167 + 189 = 526 and 526/958 = 54.91%, versus 525 in text. Both totals preserve significance. T3 r30 gives 80/174 = 45.98%, and r55 gives 31/54 = 57.41%. T2 Connecticut pooled age IQR 32–52 also merits review against both site arms.

<details><summary>XML evidence and table coverage</summary>

**The Cooperative Re-Engagement Controlled trial (CoRECT): A randomised trial to assess a collaborative data to care model to improve HIV care continuum outcomes**  
DOI `10.1016/j.lana.2021.100057` · SHA-256 prefix `fb7a308224af766b`

- T1 · 9 rows · Organizational and operational aspects of CoRECT in the three participating jurisdictions.
- T2 · 123 rows · CoRECT demographic and clinical care characteristics at Baseline.
- T3 · 62 rows · Analysis of demographic and clinical characteristics to assess who re-engaged in care by study arm. §.

```text
T2 r22  Black | 460 (48.0%) | 455 (48.7%) | 915 (48.3%)
T2 r24  Hispanic | 239 (25.0%) | 213 (22.8%) | 452 (23.9%)
T2 r43  Connecticut | 47.5 years (36–56) | 46.0 years (34–55) | 47.0 years (32–52)
T3 r3  Black | 124/239 (51.9%) | 82/213 (38.5%) | 0.004
T3 r5  Hispanic | 255/460 (55.4%) | 200/455 (44.0%) | 0.0005
T3 r8  Black | 55/123 (44.7%) | 63/141 (44.7%) | 1.00
T3 r10  Hispanic | 69/138 (50.0%) | 44/104 (42.3%) | 0.24
T3 r13  Black | 68/134 (50.7%) | 60/119 (50.4%) | 0.96
T3 r15  Hispanic | 35/65 (53.9%) | 26/69 (37.7%) | 0.06
T3 r18  Black | 132/203 (65.0%) | 77/195 (39.5%) | < 0.0001
T3 r20  Hispanic | 20/36 (55.6%) | 12/40 (30.0%) | 0.02
T3 r30  IDU (IDU or HET/IDU) | 120/198 (60.6%) | 80/174 (46.9%) | 0.005
T3 r55  Massachusetts | 31/54 (63.0%) | 22/52 (42.3%) | 0.12
¶25  Comparing the intervention to SOC, re-engagement outcomes were: All sites 525 (54.9%) vs 394 (42.1%) (p < 0.0001); CT 170 (51.2%) vs 135 (41.9%) (p = 0.02); MA, 167 (52.7%) vs 138 (44.1%) (p …
¶33  Overall, the intervention improved re-engagement at 90 days across various high priority subgroups including non-Hispanic Black persons, MSM, and people who inject drugs (PWID). These improvements are notable because non-Hispanic Black …
```

</details>

### 19 · PMC13057382 · L2 · Crossover asynchrony

The relaxed age hit alone is L1. This is a median and IQR, not a CI. The text confirms median 11 months, below Q1 = 13. Pressure support also has a malformed range. The diagnosis counts use rowspans.
 
Independently, ineffective efforts are a component of major asynchrony. The reported difference +0.001 lies 0.301 above its negative upper confidence limit −0.3. The interval excludes zero while p = .97 and the prose says unchanged. The primary AI, major and minor AI, DB, AT, TD and EtCO₂ rows show >0.001 where narrative values are <0.001 or ≤0.001. Comfort-B is 13 vs 14 in the table and 14 vs 14 in text. SpO₂ CI and p deserve review. No paired test was re-created from marginal quartiles. The primary direction is consistent and >.001 alone says nothing about crossing .05.

<details><summary>XML evidence and table coverage</summary>

**Closed-loop synchronization versus conventional synchronization in spontaneously breathing pediatric patients (CHESTSIPP) – a randomized controlled cross-over study**  
DOI `10.3389/fmed.2026.1745939` · SHA-256 prefix `3de7dc7593251ede`

- T1 · 37 rows · Baseline characteristics of the study cohort.
- T2 · 16 rows · Primary and secondary outcomes.

```text
T1 r2  Age (months) | 11 (13–55.5)
T1 r8  PS (cmH2O) | 8.5 (6–5–10.5)
T2 r0  Variable | Closed-loop | Conventional | Median difference (95%CI) | P-value
T2 r2  AI (%) | 5.1 (4.2 to 6.4) | 12.4 (9.9 to 15.6) | –6.6 (–8 to –4.9) | >0.001
T2 r4  Major AI (%) | 2.6 (2.1 to 3.3) | 4.8 (3.8 to 6.0) | –2.2 (–3.1 to –1.4) | >0.001
T2 r5  DB | 0.1 (0 to 0.2) | 0.8 (0.3 to 1.7) | –1 (–1.5 to –0.6) | >0.001
T2 r6  AT | 0.4 (0.2 to 0.8) | 1.2 (0.7 to 2) | –0.9 (–1.3 to –0.6) | >0.001
T2 r7  IE | 1.8 (1.4 to 2.7) | 1.8 (1.2 to 3.1) | 0.001 (–0.5 to –0.3) | 0.97
T2 r8  Minor AI (%) | 2.6 (2.3 to 3.5) | 7.7 (4.9 to 9.4) | –4.3 (–5.4 to –2.7) | >0.001
T2 r9  TD | 0.6 (0.3 to 0.8) | 3.5 (1.8 to 4.3) | –2.5 (–3.5 to –1.7) | >0.001
T2 r12  Comfort B | 13 (13 to 14.5) | 14 (13 to 15) | –1 (–1.0 to –0.001) | 0.02
T2 r13  EtCO2 (mmHg) | 42 (39 to 44) | 43 (40 to 45) | –1.5 (–2 to –1) | >0.001
T2 r14  SpO2 (%) | 96 (94 to 97) | 96 (94 to 97) | 1 (0.001 to 1.0) | 0.07
¶53  Table 1 summarizes baseline characteristics. Patients were predominantly infants (median age 11 months, IBW 11 kg), with typical ventilator settings (PEEP 5 cmH2O, PS 8.5 cmH2O). The baseline asynchrony index …
¶54  … synchronization (median 5.1% [IQR 4.2–6.4] vs. 12.4% [IQR 9.9–15.6]; median difference -6.6% [95% CI −8.0 to −4.9]; P < 0.001) (Figure 2 and Table 2).
¶58  … were all significantly lower during IS+ (P ≤ 0.001), while ineffective efforts (IE) remained unchanged (P = 0.97). In contrast, late cycling (LC) occurred slightly more frequently under IS+ (P < 0.001) (Table 2).
¶59  Closed-loop synchronization maintained patient comfort and leak stability (Comfort-B 14 [IQR 13–14] vs. 14 [IQR 13–15]; P = 0.02; Leak 6% [IQR 4–7] vs. 6% [IQR 4–7]; P = 0.48), and improved ventilatory …
```

</details>

### 20 · PMC13899986 · L1 · Heart rate and mortality

At 96 h the medians are 88 vs 110, consistent with the adjusted negative difference. The 14-day log-rank p is .18 in Results and .38 in the caption. T3 mortality counts give Pearson .240703 and Fisher .304613. They cannot identify the log-rank result. The ARR from counts is 8/117 = 6.84 points versus 6.9 from rounded rates. Baseline coronary disease gives 8.55% and 9.40%, and the control ejection-fraction counts total 116 of 117. A baseline age t-test gives .796 vs .1, pending knowledge of the test. Counted the contradictory log-rank labels as nonmaterial since both are null.

<details><summary>XML evidence and table coverage</summary>

**Effectiveness of Enteral Ivabradine Plus Standard Therapy vs Standard Therapy Alone for Heart Rate Control in Patients with Septic Shock: A Single-blind Randomized Controlled Trial**  
DOI `10.5005/jp-journals-10071-25299` · SHA-256 prefix `343e17b4e004092f`

- T1 · 29 rows · Baseline characteristics
- T2 · 19 rows · Hemodynamic, metabolic, and organ function parameters in patients with septic shock
- T3 · 9 rows · Clinical outcomes and safety profile
- T4 · 6 rows · Comparison of RCTs evaluating ivabradine for heart rate control in septic shock

```text
T1 r17  Coronary artery disease | 10 (9.1%) | 11 (9.2%) | 
T1 r26  <40% | 13 (11.1%) | 13 (11.1%) | 0.43
T1 r27  41–49% | 52 (44.4%) | 42 (35.9%)
T1 r28  ≥50% | 52 (44.4%) | 61 (52.1%)
T2 r3   | 96 | 88 (84–94) | 110 (99–118) | <0.001
T3 r1  14-day mortality, n (%) | 28 (23.9%) | 36 (30.8%) | 0.38
¶30  … associated with lower heart rate at 96 hours compared with standard therapy alone (adjusted mean difference –19.1 bpm; 95% confidence interval (CI) –22.7 to –15.5; p < 0.001). These findings indicate that the primary outcome remained …
¶37  Kaplan–Meier analysis demonstrated a log-rank p-value of 0.18 (Fig. 3). Cox proportional hazards analysis yielded a hazard ratio of 1.40 (95% CI 0.85–2.31; p = …
¶38  … intervention group demonstrated a numerically higher survival rate (74.35%) compared to the control group (68.37%), the log-rank test indicates that this difference did not reach statistical significance (p = 0.38)
```

</details>

### 21 · PMC11521501 · L0 · Monocyte phenotypes

No tabulated outcomes. The time-specific phenotypes and stimulation responses are distinct endpoints. There are no arm summaries sufficient to recompute the longitudinal associations in the XML.

<details><summary>XML evidence and table coverage</summary>

**Impact of Extreme Prematurity, Chorioamnionitis, and Sepsis on Neonatal Monocyte Characteristics and Functions**  
DOI `10.1159/000541468` · SHA-256 prefix `467822e0fb3dc564`


```text
¶2  … monocyte characteristics that were further aggravated in chorioamnionitis cases. They showed a markedly reduced TLR4 expression and hampered LPS-stimulated cytokine responses 14 days after birth. Notably, at later timepoints, TLR4 …
```

</details>

### 22 · PMC10533958 · L1 · Cerebral oxygenation

T2 gives different p values for the same 0/20 versus 1/21 counts. Two-sided Fisher is 1, while 0 vs 2 gives .487805. These are baseline diagnoses. PaCO₂ Welch p .03868 supports .039 and the critical rSO₂ comparison has 6 events in each group. The repeated series requires subject data.

<details><summary>XML evidence and table coverage</summary>

**Cerebral oxygenation assessed by near-infrared spectroscopy in the sitting and prone positions during posterior fossa surgery: a prospective, randomized clinical study**  
DOI `10.1016/j.bjane.2021.09.016` · SHA-256 prefix `d78f93d94505d87a`

- T1 · 11 rows · Patient characteristics, critical rSO2, ephedrine administration and PaCO2.
- T2 · 12 rows · Patients... diagnosis.

```text
T1 r8  Critical rSO2, (n)a | 6/14 | 6/15 | 0.920
T1 r10  PaCO2, mean.ß...ßSDb | 34.71.ß...ß2.90 | 36.94.ß...ß3.73 | 0.039
T2 r8  Hemangioma (n)a | 0 | 1 | 1.00
T2 r10  Metastasis (n)a | 0 | 2 | 0.454
T2 r11  Ependymoma (n)a | 0 | 1 | 0.488
¶2  Cerebral oxygenation slowly reduced in both the sitting and prone position patients following the positioning (p.ß<.ß0.002), without any …
```

</details>

### 23 · PMC5989765 · L0 · Pharmacokinetics

T2 and T3 separate single doses and repeated doses, Tmax ranges and geometric summaries. T4 ratios 1.43 and 1.58 are inside their 90% intervals. All four T5 food-effect estimates are enclosed. No comparison of geometric data as arithmetic SDs.

<details><summary>XML evidence and table coverage</summary>

**The safety, tolerability, and pharmacokinetic profile of GSK2838232, a novel 2nd generation HIV maturation inhibitor, as assessed in healthy subjects**  
DOI `10.1002/prp2.408` · SHA-256 prefix `c5f35d5b8c8aaf72`

- T1 · 5 rows · Demographics (Mean ± SD)
- T2 · 17 rows · Single dose pharmacokinetics of GSK2838232 (Fasted) with and without ritonavir
- T3 · 13 rows · Multiple Dose Pharmacokinetics of GSK2838232 with and without Ritonavir—Study 204953
- T4 · 3 rows · Summary of results of comparisons for relative bioavailability of GSK2828232 API PIB versus API capsule formulations + Ritonavir—Study 204953)
- T5 · 4 rows · Summary of food effect assessment on GSK2838232 PK parameters—studies HMI116787 and 204953

```text
T4 r1  AUC(0‐∞) | Capsule : API PiB | 12 | 1.43 | 1.196, 1.702
T4 r2  C max | Capsule : API PiB | 12 | 1.58 | 1.312, 1.900
T5 r2  AUC(0‐∞) | 1.61 (1.266, 2.053) | 1.58 (1.412,1.777)
T5 r3  C max | 1.60 (0.995, 2.566) | 1.62 (1.376,1.911)
¶0  This work aimed to assess the safety, tolerability, pharmacokinetics (PK), and relative bioavailability of GSK2838232, an investigational HIV maturation …
```

</details>

### 24 · PMC7801792 · L2 · Implantation after scratching

The investigators define implantation per embryo and specify 2×2 risk ratios. T5 gives 121/435 vs 99/413. The ratio equals 1.160408685, which cannot round to 1.09. A conventional log CI is 0.923–1.459. The point-estimate discrepancy does not depend on CI technique. The given RR and interval resemble a comparison with different denominators. This is a named secondary pregnancy endpoint. The main live-birth estimate is consistent with an RR about 1.24. One missing final status explains possible 460 vs 461 denominators.

<details><summary>XML evidence and table coverage</summary>

**Endometrial scratching in women with one failed IVF/ICSI cycle—outcomes of a randomised controlled trial (SCRaTCH)**  
DOI `10.1093/humrep/deaa268` · SHA-256 prefix `64e5a044b24f5746`

- T1 · 17 rows · Baseline characteristics of the participants.
- T2 · 17 rows · Symptoms within the first week after the scratch.
- T3 · 22 rows · Pregnancy outcomes—intention-to-treat analysis.
- T4 · 9 rows · Pregnancy outcomes—as-treated analysis.
- T5 · 11 rows · Pregnancy outcomes—as-treated analysis of the population with a fresh transfer.

```text
T3 r5  Live birthb,c | 110 | (23.7%) | 88 | (19.1%) | 1.24 | 0.96–1.59
T5 r9  Total no. of embryos transferred | n = 435 | n = 413 |  | 
T5 r10  Implantation ratec | 121 (27.8%) | 99 (24.0%) | 1.09 | 0.96–1.25
¶28  All pregnancy outcomes were calculated by 2 × 2 contingency tables and expressed as risk ratios (RR) with 95% CI. In addition, risk differences (RD) with 95% CIs …
¶28  … leading to live birth was visualised in a Kaplan–Meier curve. Implantation rate was defined as the number of gestational sacs visible on ultrasound divided by the number of transferred embryos and was thus calculated per embryo. In order to …
¶5  After the fresh transfer, 4.6% more live births were observed in the scratch compared to control group (110/465 versus 88/461, respectively, risk ratio (RR) 1.24 [95% CI 0.96–1.59]). These data are consistent with a true difference …
```

</details>

### 25 · PMC11609989 · L1 · Amniotomy and delivery

The primary 97.5% upper bound 1.47 h is below 2 h. Rounded arm means can yield a difference of 0.37. Maternal satisfaction uses ranks. In the secondary neonatal section the median −4.4 exceeds Q3 −5.8. T3 also prints an implausible upper RR limit 14.900 for 4/6 vs 14/16 (log-Wald 1.382), identical 1 vs 1 counts with different upper limits, and an Apgar label at 4 rather than 5 minutes. The cesarean indication RR .84 does not equal (22/43)/(29/50) = .882. The indication percentages 30/105 and 25/105 are 28.57 and 23.81. These concern ancillary rows. Neither co-primary nor the overall mode-of-delivery result changes.

<details><summary>XML evidence and table coverage</summary>

**Routine vaginal examination to assess labor progress at 8 compared to 4 h after early amniotomy following Foley balloon ripening in the labor induction of nulliparas: A randomized trial**  
DOI `10.1111/aogs.14975` · SHA-256 prefix `28cd105aeea24dc4`

- T1 · 23 rows · Characteristics of participants of a randomized trial dichotomized to routine vaginal examination at 8 h vs 4 after Foley balloon ripening of the ce…
- T2 · 10 rows · Primary outcomes of randomized trial of routine vaginal examination at 8 vs 4 h after Foley catheter ripening of the cervix and early amniotomy with…
- T3 · 52 rows · Secondary outcomes of randomized trial of routine vaginal examination at 8 vs 4 h after Foley catheter ripening of the cervix and early amniotomy in…

```text
T2 r1  Amniotomy‐to‐delivery interval (h) | 8.7 ± 3.4 | 8.4 ± 3.7 | 0.37 (−0.72 to 1.47) | 0.442
T2 r8  Maternal satisfaction a | 8 [7.5–10] | 8 [7.0–10] |  | 0.248
T3 r6  Urge to bear down | 30 (28.8) | 10 (9.5) |  | 
T3 r7  Non‐reassuring CTG | 25 (23.6) | 13 (12.4) |  | 
T3 r14  Uterine tachysystole b | 1 (1.0) | 1 (1.0) | 1.00 (0.06 to 15.78) | >0.99
T3 r20  Indication for cesarean | n = 43 | n = 50 | 0.84 (0.57 to 1.23) | 0.377
T3 r21  Labor dystocia | 22 (51.2) | 29 (58.0) |  | 
T3 r24  Abnormal CTG | 4 (66.7) | 14 (87.5) | 0.76 (0.42 to 14.900) | 0.292
T3 r37  <7 at 4 min | 1 (1.0) | 1 (1.0) | 1.0 (0.06 to 16.78) | >0.99
T3 r40  Cord artery base excess | −4.4[−6.3 to −2.8] | −4.4[−8.5 to −5.8] |  | 0.639
¶29  … interval in hours was mean ± standard deviation 8.7 ± 3.4 vs 8.4 ± 3.7 and mean difference 0.4 (97.5% CI: −0.7 to 1.5 h) p = 0.442 (Bonferroni correction), which was non‐inferior within the 2‐hour margin, and maternal satisfaction score …
¶21  … induction until discharge. Neonatal outcomes were Apgar score at 1 and 5 min, umbilical cord arterial blood pH and base excess, birthweight, rate and place of neonatal admission to either Neonatal Intensive Care Unit or Special Care Nursery, …
```

</details>

### 26 · PMC6510910 · L1 · HIV testing and sexual behavior

T1 last-test timing arm sums are 328, 334, 294 against 296, 336, 328. The first exceeds enrollment. The total 280/956 is 29.29%, versus 19.3%. T7 r4 contrasts imply +0.06 from −0.21 + 0.27 and CI midpoint +.055, versus −0.06. T8 r8 and r14 intervals exclude zero beside .12 and .08. Mirroring the lower limits about the estimates suggests upper limits +4.6 and +.05. These are sensitivity analyses, with the main mixed models unrecoverable. No attempt to convert raw cluster counts to independent inference.

<details><summary>XML evidence and table coverage</summary>

**The Effect of HIV Self-Testing Delivery Models on Female Sex Workers’ Sexual Behaviors: A Randomized Controlled Trial in Urban Uganda**  
DOI `10.1007/s10461-019-02393-z` · SHA-256 prefix `db5dfb7aa8b83b3f`

- T1 · 32 rows · Participants’ socio-demographic characteristics at baseline
- T2 · 8 rows · Participants’ sexual behaviors by study arm at 1 month and at 4 months
- T3 · 17 rows · Pathways through with HIV self-testing might affect FSWs’ sexual behaviors at 4 months
- T4 · 16 rows · Sensitivity analysis 1: incident risk ratios and risk ratios of HIV self-testing on risky sexual behaviors among participants self-reporting HIV-neg…
- T5 · 16 rows · Sensitivity analysis 2: risk differences of pooled HIV self-testing arms on risky sexual behaviors at 1 and 4 months
- T6 · 16 rows · Sensitivity analysis 2: participants’ sexual behaviors by study arm by self-reported HIV status at 1 month and at 4 months
- T7 · 16 rows · Sensitivity analysis 3: risk differences of HIV self-testing on risky sexual behaviors among participants self-reporting HIV-negative status at 1 an…
- T8 · 16 rows · Sensitivity analysis 3: risk differences of HIV self-testing on risky sexual behaviors among participants self-reporting HIV-positive status at 1 an…

```text
T1 r16  > 3–6 months | 123 (37.5%) | 119 (35.6%) | 108 (36.7%) | 350 (36.6%)
T1 r17  > 6–12 months | 102 (31.1%) | 88 (26.4%) | 90 (30.6%) | 280 (19.3%)
T1 r18  > 12–24 months | 42 (12.8%) | 68 (20.4%) | 46 (15.7%) | 156 (16.3%)
T1 r19  > 24 months | 42 (12.8%) | 42 (12.6%) | 30 (10.2%) | 114 (11.9%)
T1 r20  Never tested | 19 (5.8%) | 17 (5.1%) | 20 (6.8%) | 56 (5.9%)
T7 r4  Avg # clients/night (MD) | − 0.06 (− 0.46 to 0.57) | 0.83 | − 0.21 (− 0.72 to 0.29) | 0.41 | 0.27 (− 0.25 to 0.79) | 0.31
T8 r8  Inconsistent condom usec (PP) | − 17.8 (− 40.2 to − 4.7) | 0.12 | − 4.8 (− 25.8 to 16.1) | 0.65 | − 12.9 (− 34.2 to 8.3) | 0.23
T8 r14  # Non-clients, past month (MD) | − 0.09 (− 0.52 to 0.34) | 0.68 | 0.27 (− 0.10 to 0.65) | 0.16 | − 0.36 (− 0.77 to − 0.04) | 0.08
¶17  … were intention-to-treat, complete case analyses conducted at the unit of the individual [37–39]. We estimated risk differences at 1 and 4 months for the sexual behaviors outcomes and at 4 months for the pathway variables using generalized linear …
```

</details>

### 27 · PMC6850202 · L0 · Childhood asthma symptoms

Adjusted means −3.97 and −3.01 can differ by −0.97 before rounding. Its CI crosses zero, consistent with .21. The SEs do not describe individual SDs. Double-blind and extension safety denominators were separated.

<details><summary>XML evidence and table coverage</summary>

**The efficacy and safety of fluticasone/salmeterol compared to fluticasone in children younger than four years of age**  
DOI `10.1111/pai.13010` · SHA-256 prefix `3c55fc7f3e357a56`

- T1 · 35 rows · Demographics and baseline characteristics (intent‐to‐treat population)
- T2 · 6 rows · Mean change from baseline in total asthma symptom scores (daytime plus night‐time) over the last 7 days of the double‐blind period (intent‐to‐treat …
- T3 · 53 rows · Summary of on‐treatment adverse events reported during the double‐blind and open‐label periods (intent‐to‐treat population)

```text
T2 r1  Number of children evaluated, n | 148 | 142
T2 r2  LS mean (standard error) | −3.97 (0.534) | −3.01 (0.545)
T2 r3  LS mean difference versus FP | −0.97
T2 r4  95% confidence interval | (−2.47, 0.54)
T2 r5  P‐value | 0.21
T3 r3  Any AEs | 111 (74) | 110 (73) | 262 (91) | 139 (93)
¶2  … was –3.97 for FP/SAL and –3.01 with FP. The between‐group difference was not statistically significant (P = 0.21; 95% confidence interval: −2.47, 0.54). No new safety signals were seen with FP/SAL.
```

</details>

### 28 · PMC8071399 · L1 · Rehabilitation and exercise

T1 baseline grade 2 displays 0.9 with limits 0.6, 0.1. The endpoints are reversed and neither reaches 0.9. The Bayesian outcome comparisons do not permit interpreting BF10 as a frequentist p value.

<details><summary>XML evidence and table coverage</summary>

**Effects of a Rehabilitation Programme Using a Nasal Inspiratory Restriction Device in COPD**  
DOI `10.3390/ijerph18084207` · SHA-256 prefix `b2332faf991369b0`

- T1 · 15 rows · Descriptive characteristics of the sample.

```text
T1 r13  2 | 6 (85%) | 5 (100%) | 4 (100%) | 0.9 (0.6, 0.1) |  | 0.9 (0.7, 1.0) |  | 0.9 (0.7, 1.0) | 
¶0  … differences at PrePOST, FBG obtained a greater negative increment than ONBG in the ventilatory equivalent of CO2 (EqCO2, −3.8 L/min, BF10 = 1.1) and compared to CG in VE (−8.3 L/min, BF10 = 3.6), VCO2 (−215.9 L/min, BF10 = 3.0), EqCO2 …
```

</details>

### 29 · PMC6590784 · L0 · Mass administration safety

The five country counts sum to 26,186 assessed and 3,147 events or affected participants as tabulated (12.02%). The known infection subset totals 26,015. These populations differ by 171. The covariate-adjusted odds ratio 1.15 and its interval are coherent. Raw proportions cannot replace cluster-adjusted inference.

<details><summary>XML evidence and table coverage</summary>

**The safety of double- and triple-drug community mass drug administration for lymphatic filariasis: A multicenter, open-label, cluster-randomized study**  
DOI `10.1371/journal.pmed.1002839` · SHA-256 prefix `f5911c3c819c5960`

- T1 · 8 rows · Filarial infection prevalence in the study sites.
- T2 · 16 rows · Demographic information and other characteristics of enrolled subjects by treatment group.
- T3 · 7 rows · AEs by treatment regimen and infection status.
- T4 · 7 rows · AEs by country.

```text
T3 r3  Total | 11,786 | 1,421 (12.1) | 1,300 (11.0) | 106 (0.9) | 10 (0.1) | 0 (0.0) | 5 (0.0)
T3 r6  Total | 14,229 | 1,705 (12.0) | 1,545 (10.9) | 148 (1.0) | 11 (0.1) | 0 (0.0) | 1 (0.0)
T4 r6  Total | 26,186 | 3,147 (12.0) | 2,863 (10.9) | 257 (1.0) | 21 (0.1) | 0 (0.0) | 6 (0.0)
¶1  … after IDA and DA treatment (12% versus 12.1%, adjusted odds ratio for IDA versus DA 1.15, 95% CI 0.87–1.52, P = 0.316); 10.9% of participants experienced mild (grade 1) AEs, 1% experienced moderate (grade 2) AEs, and 0.1% experienced …
```

</details>

### 30 · PMC8949268 · L1 · Day 7 clinical cure

Pearson for 56/92 vs 40/87 gives .04582693, matching .046. Fisher .05218 is a sensitivity result. Clinical cure by organism sums to 56 and 40. Treatment-end mortality gives .415709 Pearson or .504590 Fisher against .510, a small mismatch under either stated test. In T4 route OR 2.017 implies Wald p .02586 rather than .003 and SOFA implies .0000895 versus .01. T5 repeats 3.755 as the lower bound, where a log-symmetric CI would start near 1.627. Model test type is insufficiently specified for those diagnostics to establish a material error.

<details><summary>XML evidence and table coverage</summary>

**Continuous Versus Intermittent Linezolid Infusion for Critically Ill Patients with Hospital-Acquired and Ventilator-Associated Pneumonia: Efficacy and Safety Challenges**  
DOI `10.3390/ph15030296` · SHA-256 prefix `7fb26231c2ec689a`

- T1 · 45 rows · Baseline and demographic data in both groups.
- T2 · 26 rows · Clinical outcomes in both groups after linezolid administration.
- T3 · 5 rows · Microbiological data and clinical cure according to bacterial isolate.
- T4 · 4 rows · Multivariate stepwise logistic regression analysis for parameters affecting a clinical cure.
- T5 · 4 rows · Multivariate stepwise logistic regression analysis for risk factors involving the incidence of linezolid-induced thrombocytopenia.

```text
T2 r1  Clinical cure, n% | 56 (60.9%) | 40 (46.0%) | 0.046 *
T2 r3  Mortality at the end of linezolid treatment, n% | 10 (10.9%) | 13 (14.9%) | 0.510
T4 r1  Route of linezolid administration (continuous infusion) | 2.017 | 1.088–3.738 | 0.003 *
T4 r3  SOFA score | 0.721 | 0.612–0.849 | 0.01 *
T5 r3  CrCl < 30 | 3.755 | 3.755–8.664 | 0.002 *
¶8  The clinical cure showed a significant difference between the two groups (p = 0.046), favoring continuous linezolid infusion (Table 2). In addition, the clinical cure was assessed for each bacterial …
¶39  … test was used to check the normality of variables. Categorical variables were compared using the chi-square or Fisher’s exact test. An independent t-test and a Mann–Whitney U test were used to compare the two groups for normally and …
```

</details>

### 31 · PMC7896361 · L0 · Heart-rate recovery

Asthma versus healthy controls is a secondary comparison. The printed recovery gap is 10 beats and supports slower recovery. The second-minute heart-rate comparison need not match a t-test on rounded means. Both rank and parametric tests were available.

<details><summary>XML evidence and table coverage</summary>

**Heart rate recovery in asthmastic children and adolescents after clinical field test**  
DOI `10.1186/s12890-020-01355-9` · SHA-256 prefix `4717c8e5c8f44776`

- T1 · 10 rows · Anthropometric and lung function for asthma and control groups
- T2 · 6 rows · Heart rate behavior and distance walked in the Shuttle Modified Test between groups

```text
T2 r1  Distance walked, meters (%pred) | 799 ± 213 (83 ± 18) | 952 ± 286 (95 ± 19) | 0.001
T2 r4  Heart rate 2°min recovery, bpm | 116 ± 16 | 112 ± 18 | 0.13
T2 r5  ΔHRR, beats | 69 ± 12 | 79 ± 15 | 0.001
¶2  … CG was 952 ± 286 m and AG 799 ± 313 m, p = 0.001. HRR was more efficient in CG (79 ± 15 bpm) compared to AG (69 ± 12 bpm), p = 0.001. The mild (69 ± 12 beats) and severe (72 ± 15 beats) AG presented worse HRR compared to control …
```

</details>

### 32 · PMC11523604 · L1 · Labor duration and experience

Hyoscine counts give 4/49 = 8.16% and 3/49 = 6.12%, versus 32.7 and 24.5. The T2 vaginal-only footnote conflicts with n = 49 each and the separate sensitivity analysis after 3 and 7 cesareans. The all-participant primary duration contrast is −1.34 h, pooled p .00000459. The experience score and adjusted pain estimates were checked with their own samples.

<details><summary>XML evidence and table coverage</summary>

**Effect of topical magnesium sulfate on labor duration and childbirth experience: a randomized controlled trial**  
DOI `10.1186/s12884-024-06831-2` · SHA-256 prefix `c14070f45dd615a7`

- T1 · 28 rows · Baseline characteristics of participants by study group
- T2 · 4 rows · Comparison of the groups in terms of primary outcomes
- T3 · 26 rows · Comparison of the groups in terms of the secondary outcomes

```text
T1 r27  Hyoscine | 4 (32.7) | 3 (24.5)
T2 r2  Intervention to delivery duration (h)b | 49 | 1.59 (1.05) | 49 | 2.93 (1.62) | -1.34 (-1.88 to -0.79) | < 0.001
T2 r3  Total score childbirth experience (1–4)c | 48 | 3.1 (0.5) | 47 | 2.3 (0.7) | 0.84 (0.59 to 1.08) | < 0.001
T3 r11  Second staged | 46 | 17.4 (14.6) | 42 | 17.7 (14.7) | -0.2 (-6.5 to 5.9) | 0.935 a
¶38  … additional unplanned analysis, excluding those who had cesarean deliveries, the results changed only slightly to 1.57 versus 2.83 h; MD -1.26, 95% CI -1.89 to -0.67 regarding intervention to delivery duration and 3.1 versus 2.4; MD …
¶50  … risk of attrition bias in this result. Although we assessed the outcome of intervention to delivery duration in all participants, the relatively higher number of emergency cesarean sections in the control group compared to the sulfate group (7 …
```

</details>

### 33 · PMC9930691 · L2 · Wound healing and hospital stay

The designated primary wound-healing contrast is −8.15 days (Welch p = 9.29×10⁻¹⁶). The slough clearance narrative calls 2.83 days a reduction versus 2.48. The sign is reversed for this specified secondary outcome. Hospital stay 4.96 vs 9.33 yields pooled t = −20.94074, p = 2.63×10⁻⁴⁹, versus .007. Satisfaction 60/90 vs 71/85 yields Pearson .010173, Yates .016594 and Fisher .014211, all below .05 versus .226. The second proportion is 83.53%. Even using 70 to approximate 82.3% leaves all three tests significant. The secondary direction and significance errors do not reverse the primary result.

<details><summary>XML evidence and table coverage</summary>

**A Comparative Study Between Use of Topical Honey and Edinburgh University’s Solution of Lime (EUSOL) Dressing in Necrotizing Fascitis Wounds**  
DOI `10.7759/cureus.33825` · SHA-256 prefix `19fc07abdfa0c924`

- T1 · 10 rows · Demographic factors (%)DM: diabetes mellitus; IHD: ischemic heart disease; CLD: chronic liver disease; CKD: chronic kidney disease; HTN: hypertensio…
- T2 · 6 rows · Outcome factors (%)EUSOL: Edinburgh University’s solution of lime

```text
T2 r1  Day required for clearance of slough | 2.83 ± 0.79 | 2.48 ± 0.82 | 0.005
T2 r2  Day required for healthy granulation | 7.39 ± 1.48 | 7.05 ± 1.45 | 0.126
T2 r3  Duration of hospital stay | 4.96 ± 1.31 | 9.33 ± 1.45 | 0.007
T2 r4  Patient satisfaction | 60(66.6) | 71(82.3) | 0.226
T2 r5  Wound healing time | 20.23 ± 4.45 | 28.38 ± 7.06 | 0.000
¶10  … of this study is to compare the effects of dressings with honey and EUSOL in the management of NF wounds. The primary outcome was to compare the wound healing time. The secondary outcomes were clearance of slough and length of hospital stay.
¶10  … honey and EUSOL in the management of NF wounds. The primary outcome was to compare the wound healing time. The secondary outcomes were clearance of slough and length of hospital stay.
¶19  … were analyzed as proportions, while continuous parametric data were analyzed as mean with standard deviation. Chi-square was used to measure categorical variables, whereas continuous parametric variables’ variance was assessed using the …
¶22  The intervention arm showed a reduced number of days in the clearance of the slough (2.83 ± 0.79 days) compared to the control arm (2.48 ± 0.82 days), p=0.005. …
¶22  … stay was 4.96 ± 1.31 days in the honey group and 9.33 ± 1.45 days in the EUSOL, with a p-value of 0.007. The satisfaction rate between the two groups did not differ significantly (p=0.226). The intervention group also demonstrated earlier …
```

</details>

### 34 · PMC8861953 · L0 · Buttonhole cannulation

One XML wrapper contains two tables. Success RRs .99 and .98 include unity in their CIs. The continuous crude pain coefficient −.28 has limits −.61 to −.05 despite p .09. A symmetric Wald interval starting at −.61 would end at +.05. The adjusted line is coherent. Because the continuous GEE uses a reciprocal link and neither a common test/interval construction nor its covariance is available, this possible sign typo remains unresolved. No independent test on 1,269 procedures.

<details><summary>XML evidence and table coverage</summary>

**Direction- and Angle-Assisted Buttonhole Cannulation of Arteriovenous Fistula in Hemodialysis Patients: A Multicenter Randomized Controlled Trial**  
DOI `10.1016/j.xkme.2021.10.006` · SHA-256 prefix `4cb5bb42df1ac5a1`

- T1 · 17 rows · Baseline Characteristics of Patients and Their Arteriovenous Fistulas by Randomization Group
- T2 · 6 rows · Effect of Study Intervention Versus the Control Group for Various Outcomes Evaluated With Regression Analyses
- T3 · 4 rows · Continuous outcomes

```text
T2 r2  Successful cannulation (no/yes) | 0.99 | 0.87 to 1.12 | 0.85 | 0.98a | 0.86 to 1.12 | 0.78
T2 r5  Painful cannulation (0-2/3-10) | 0.72 | 0.51 to 1.02 | 0.06 | 0.66b | 0.45 to 0.98 | 0.04
T3 r3  Pain intensity at cannulation (0-10) | −0.28 | −0.61 to −0.05 | 0.09 | −0.52b | −0.83 to −0.21 | 0.001
¶32  … respectively (P = 0.06 and P = 0.04). On the continuous scale, the intervention decreased the mean pain with 0.28 and 0.52 points, respectively (P = 0.09 and P = 0.001).Figure 5Probability of painful cannulation by level of anxiety …
```

</details>

### 35 · PMC13617206 · L1 · Otitis externa cure

Pathogen-positive cure 205/292 − 98/268 = 33.64 points approximately. Full ITT cure also supports p < .0001. T1 212/560 = 37.86%, not 27.9%. T2 Turicella counts 141 + 146 = 287, versus 297 overall. Nausea 7/618 = 1.13% versus 1.8%. In the otowick subgroup 49/79 = 62.03% versus 64.5%, and 216 + 79 = 295 > 292. A denominator of 76 would reconcile both. T4 vehicle edema at day 11 sums to 99.8%. The microbiology denominator 542 versus 543 could reflect missing assessment.

<details><summary>XML evidence and table coverage</summary>

**Efficacy and Safety of Finafloxacin Otic Suspension, 0.3% for the Treatment of Acute Otitis Externa: Results from two Phase III Randomized Clinical Studies**  
DOI `10.1177/00034894261453726` · SHA-256 prefix `8256ab3737775bb4`

- T1 · 13 rows · Demographic Characteristics* By Treatment–Pathogen Positive Subset of the ITT.
- T2 · 28 rows · Etiology of Pre-Therapy Bacteria Recovered From AOE Patients.
- T3 · 23 rows · Clinical Cure and Microbiological Success Rate at Day 11 for ITT, Culture Positive Subset and Pathogen Positive Subset.
- T4 · 22 rows · Frequency of AOE Symptom Severity During the Study Visits–Pathogen Positive Subset of the ITT.
- T5 · 12 rows · Overall Frequency and Incidence of Adverse Events (≥1% in Any Treatment Group; Safety Analysis Set).

```text
T1 r2  2-11 y | 212 (27.9) | 106 (36.3) | 106 (39.6)
T2 r12  Turicella otitidis | 297 | 11.1 | 141 | 10.4 | 146 | 11
T3 r3  n/nn (%) | 439/618 (71.0) | 307/616 (49.8)
T3 r11  n/nn (%) | 205/292 (70.2) | 98/268 (36.6)
T5 r6  Nausea | 8 (0.6) | 7 (1.8) | 1 (0.2)
¶2  … of the pathogen positive subset of the ITT population treated with finafloxacin had a clinical cure rate of 70.2% on day 11 (test of cure visit, ToC) compared to 36.6% in the vehicle group (P < .0001). A comparable effect was …
¶34  … with finafloxacin 156 of 216 patients (72.2%) without an otowick had a successful clinical cure compared to 49 out of 79 patients with an otowick (64.5%; P = .24). Clinical cure rates in the vehicle group were 36.1% (66 of 183) without …
```

</details>

### 36 · PMC5857106 · L2 · Malaria recurrence

At day 28 the prose gives 2.4% above the upper 95% limit 0.9%, for the PCR-adjusted Pf-noPQ failure estimate. T3 gives 2.35% [0.59–9.08], suggesting the upper endpoint was mistyped by a factor of ten. The uncertainty on the recurrence outcome is materially misstated. Day 42 is primary and the table HR .247 [ .026, 2.378 ] agrees with the rounded text. No reversal.
 
T1 male counts 53 + 65 differ from 117. T2 has a reversed 9.23–7.06 range. T5 nausea is 145/551 = 26.32%. For abdominal pain 29/197 vs 51/210 gives Yates .02135 and Fisher .01763 versus <.001. Other safety discrepancies appear in the appendix. T6 column counts are 1, 11, 26, 175, totaling 213. Printed margins sum to 215. Spectrophotometry below 60% totals 20 versus 21 in Discussion.

<details><summary>XML evidence and table coverage</summary>

**Low risk of recurrence following artesunate–Sulphadoxine–pyrimethamine plus primaquine for uncomplicated Plasmodium falciparum and Plasmodium vivax infections in the Republic of the Sudan**  
DOI `10.1186/s12936-018-2266-9` · SHA-256 prefix `5d057544a227728d`

- T1 · 16 rows · Baseline characteristics
- T2 · 10 rows · Treatment provided (in mg/kg bodyweight)
- T3 · 24 rows · Failure rates overall and per site on day 28 and 42 using the ITT and mITT populations
- T4 · 9 rows · Relative change in the mean Hb concentration between baseline and day of follow up
- T5 · 9 rows · Overview of main adverse events
- T6 · 8 rows · Categorized G6PD result/assay

```text
T1 r2  N (%) male | 117 (50.6%) | 53 (47.3%) | 65 (53.7%) | 0.329 | 40 (51.3%) | 20 (51.3%) | 20 (51.3%) | 1.000
T2 r8  Median total dose received in mg/kg (IQR, range) | 10.81 (9.23–7.06, 6.12–27.78) | 30.0 (23.07– 55.56, 15.31–111.11) | 1.5 (1/15–2.78, 0.77–5.56) | 4.2 (3.18–4.67, 0.12–11.67)
T3 r4  Overall (95% CI) | 2.35 (0.59–9.08) | 0.86 (0.12–5.96) | 0.419 | 0.385 (0.035–4.241) | 9.93 (3.31–27.76) | 0.00 | 0.046 | –
T3 r9  Overall (95% CI) | 3.75 (1.22–11.22) | 0.86 (0.12–5.96) | 0.189 | 0.247 (0.026–2.378) | 13.39 (5.24–31.91) | 5.26 (1.34–19.44) | 0.212 | 0.358 (0.066–1.956)
T5 r3  Nausea, n (%) | 145 (25.6) | 58 (29.4) | 60 (28.6) | 0.533 | 13 (17.8) | 14 (19.7) | 0.769
T5 r4  Abdominal pain, n (%) | 114 (20.7) | 29 (14.7) | 51 (24.3) | < 0.001 | 21 (28.8) | 13 (18.3) | 0.140
T6 r3  < 10 % | 0 | 0 | 2 | 0 | 2
T6 r5  30 to < 60 % | 0 | 2 | 7 | 9 | 18
T6 r6  ≥ 60 % | 1 | 9 | 17 | 166 | 193
T6 r7  Total | 1 | 11 | 27 | 176 | 213
¶25  The primary endpoint of the study was the rate of recurrence of peripheral asexual parasitaemia within 42 days of follow up. Secondary …
¶39  … in the Pf-noPQ arm, with the 4 other recurrent samples of the Pf-PQ1 arm providing indeterminate results. The PCR adjusted risk of failure on day 28 was 2.4% (95% CI 0.6–0.9%) and 3.8% (1.2–11.2%) on day 42 (HR = 0.25 [95 CI 0.03–2.38], …
¶60  … severe G6PD deficiency, a finding consistent with a recent similar study conducted in Bangladesh [21]. Out of the 21 participants with G6PD activities below 60% by spectrophotometry only 11 (52.4%) were correctly classified with both patients …
```

</details>

### 37 · PMC7974321 · L0 · Infant gut microbiota

T1 concerns the baseline subset, 54 and 54, with row-specific tests. Female counts 19 and 31 support .03 with continuity correction. Single IQR widths are not SDs. The full study uses 558 samples from 132 infants. The second table is a resource list. Community tests require underlying specimen data.

<details><summary>XML evidence and table coverage</summary>

**Effects of Lactobacillus reuteri supplementation on the gut microbiota in extremely preterm infants in a randomized placebo-controlled trial**  
DOI `10.1016/j.xcrm.2021.100206` · SHA-256 prefix `8bd18e226832a0e3`

- T1 · 27 rows · Background and clinical characteristics of extremely low birth weight preterm infants from which stool samples were collected at 1 week of age
- T2 · 49 rows · REAGENT or RESOURCE

```text
T1 r11  Gender female/male, n (%) | Pearson’s Χ2 test | 19 (35%)/35 (65%) | 31 (57%)/23 (43%) | 0.03
¶0  … from birth to post-menstrual week (PMW)36, on infant gut microbiota. We performed 16S amplicon sequencing in 558 stool samples from 132 ELBW preterm infants at 1 week, 2 weeks, 3 weeks, 4 weeks, PMW36, and 2 years. Probiotic supplementation …
```

</details>

### 38 · PMC13895519 · L0 · Week 24 viral suppression

The RR is explicitly for failure. Thus (3/25)/(9/20) = 0.266667. All four log-RR intervals and p values reproduce, including the per-protocol p .05507. Methods mention Fisher for categorical variables. If applied to the same per-protocol counts, two-sided Fisher gives .04859, while the main mITT Fisher p is .01879. This is a method-reporting ambiguity. An internally coherent RR test is identified, so I did not count a numerical flip. The main direction and decision survive either test.

<details><summary>XML evidence and table coverage</summary>

**Direct Initiation of Long-Acting Cabotegravir Plus Rilpivirine in People With HIV and Suboptimal Virologic Suppression: A Randomized Trial**  
DOI `10.1093/cid/ciag504` · SHA-256 prefix `445f6fafbfa8d85f`

- T1 · 50 rows · Baseline Demographic and Clinical Characteristics of Study Participants
- T2 · 14 rows · Week 24 Efficacy Outcome in SUPLA Study
- T3 · 11 rows · Week 52 Outcomes of Long-acting CAB/RPV Treatment

```text
T2 r3  Modified intention-to-treat | 88.0% (22/25) | 55.0% (11/20) | .026 | 0.267 (0.083, 0.857)
T2 r4  Per protocol | 91.7% (22/24) | 64.7% (11/17) | .055 | 0.236 (0.054, 1.032)
T2 r7  Modified intention-to-treat | 76.0% (19/25) | 40.0% (8/20) | .022 | 0.400 (0.183, 0.876)
T2 r8  Per protocol | 79.2% (19/24) | 47.1% (8/17) | .042 | 0.394 (0.160, 0.967)
T3 r5  Modified intention-to-treat | 84.0% (21/25)
¶2  … suppression was achieved in 88.0% (22/25) in the immediate LA group versus 55.0% (11/20) in the delayed-switch group (relative risk for failure to achieve viral suppression, 0.27; 95% CI, 0.08–0.86; P = .026). The effect of LA CAB+RPV was sustained …
¶16  … weight and body mass index (BMI) at Weeks 24 and 52. Categorical and continuous variables were compared using Fisher's exact test and the Mann–Whitney U test, respectively. Within-group changes were assessed using the Wilcoxon signed-rank …
```

</details>

### 39 · PMC9545224 · L1 · HBV DNA decline

T2 HBeAg-negative at 240 weeks gives 21/21 and 25/25 undetectable. Fisher p = 1 with fixed margins, and a conventional χ² test has a zero expected column. Printed .912 duplicates the T1 continuous result. The binary inference remains null. The primary continuous decline and the earlier binary comparisons present no verified reversal.

<details><summary>XML evidence and table coverage</summary>

**240‐week entecavir maleate treatment in Chinese chronic hepatitis B predominantly genotype B or C**  
DOI `10.1111/jvh.13724` · SHA-256 prefix `7c516e099cbdd9fd`

- T1 · 5 rows · Reduction of HBV DNA levels from baseline in CHB patients at Weeks 216 and 240 (Mean ± SD, log10IU/ml)
- T2 · 5 rows · Rate of undetectable HBV DNA (<20 IU/ml) in CHB patients at Weeks 216 and 240
- T3 · 5 rows · HBeAg loss and seroconversion in HBeAg‐positive CHB patients at Weeks 216 and 240
- T4 · 5 rows · ALT normalization rates in CHB patients at Weeks 216 and 240

```text
T1 r2  A | 6.65 ± 1.41 | 6.67 ± 1.77 | 6.06 ± 1.31 | 6.05 ± 1.26
T1 r3  B | 6.66 ± 1.11 | 6.74 ± 1.60 | 6.06 ± 1.23 | 6.10 ± 1.53
T1 r4  p | .959 | .803 | .996 | .912
T2 r2  A | 63 (81.82) | 65 (91.55) | 22 (95.65) | 21 (100)
T2 r3  B | 58 (84.06) | 58 (87.88) | 27 (100) | 25 (100)
T2 r4  p | .827 | .577 | .460 | .912
¶27  The primary endpoint was the decline in HBV DNA from baseline in each group at the end of treatment. Secondary endpoints included the …
¶34  … 6.10 log10 IU/ml, p > .05) (Table 2). The HBV DNA undetectable rates were comparable between the two groups (A: 100% vs. B: 100%) at Week 240 (Table 2).
```

</details>

### 40 · PMC10953165 · L0 · SAIA-HTN protocol

The stepped-wedge report contains enrollment, planned outcomes, data collection and economic evaluation definitions. No observed primary contrast. Retained in the sample.

<details><summary>XML evidence and table coverage</summary>

**Scaling-up and scaling-out the Systems Analysis and Improvement Approach to optimize the hypertension diagnosis and care cascade for HIV infected individuals (SCALE SAIA-HTN): a stepped-wedge cluster randomized trial**  
DOI `10.1186/s43058-024-00564-1` · SHA-256 prefix `22abd49eea00d81e`

- T1 · 21 rows · SCALE SAIA-HTN enrolled districts and facilities
- T2 · 10 rows · SCALE SAIA-HTN effectiveness outcome measures
- T3 · 31 rows · CFIR data collection
- T4 · 6 rows · Economic evaluation summary

```text
¶2  This study employs a stepped-wedge design with randomization at the district level. The SAIA strategy will be “scaled up” with delivery by district …
```

</details>

### 41 · PMC10721780 · L0 · Endotoxin reduction

All three day 3 medians and intervals agree with the narrative and p .82. At 24 h two triples repeat later control values at 48 and 72 h. Suspicious, but neither an entire duplicated column nor disproof of the repeated values. The group and time effects have different null hypotheses.

<details><summary>XML evidence and table coverage</summary>

**Effects of enhanced adsorption haemofiltration versus haemoadsorption in severe, refractory septic shock with high levels of endotoxemia: the ENDoX bicentric, randomized, controlled trial**  
DOI `10.1186/s13613-023-01224-8` · SHA-256 prefix `edbe70e5600dbadd`

- T1 · 24 rows · Baseline and population characteristics
- T2 · 18 rows · Reduction in endotoxin activity, Interleukin-6, procalcitonin and HMGB-1 over time

```text
T2 r2  A. Reduction in endotoxin activity [%] | 0.82 | < 0.01
T2 r3  Standard of care | 0 | 16 [10–28] | 2 [− 18–21] | 12 [1–42] |  | 
T2 r4  oXiris | 0 | 2 [− 18–21] | 32 [− 8–53] | 21 [10–51] |  | 
T2 r5  Toraymyxin | 0 | 12 [1–42] | 15 [− 4–34] | 23 [10–36] |  | 
¶29  The median reduction in EAA after 72 h was 12 [1–42]% in the SOC, 21 [10–51]% in the oXiris and 23 [10–36] % in the Toraymyxin arm, as such no difference between …
```

</details>

### 42 · PMC8840549 · L1 · Postoperative urinary symptoms

Day 15 urine-culture 3 vs 10 gives Fisher .042447. The percentages are of all 111, not arm-specific. Arm rates are 5.36% and 18.18%. For the day 30 symptom categories 8/56 vs 19/55, Fisher gives .015473, conventionally .02 versus .01 reported. Day 15 gives .70453 versus .6. The reported values are compatible with Pearson .01287 and .62847, respectively, despite the Fisher specification. The decisions agree. Continuous IPSS medians require rank data.

<details><summary>XML evidence and table coverage</summary>

**The efficacy of a suppository based on Phenolmicin P3 and Bosexil (Mictalase®) in control of irritative symptoms in patients undergoing thulium laser enucleation of prostate: a single-center, randomized, controlled, open label, phase III study**  
DOI `10.1186/s12894-022-00974-0` · SHA-256 prefix `c20ac3615849574f`

- T1 · 16 rows · Distribution of baseline characteristics, peri-operative and post-operative outcomes of patients in the treatment groups
- T2 · 19 rows · Distribution of post-operative outcomes in the treatment groups

```text
T2 r8  Positive urine culture | 3 (2.7) | 10 (9.0) | 0.04
T2 r10  IPSS | 6 (3–11) | 10 (5–13) | 0.02
T2 r16  Positive urine culture | 1 (0.9) | 1 (0.9) | 1
¶22  … using the two-samples Mann Whitney test, while proportions of categorical variables were compared by using the Fisher's exact test.
¶32  … severity, 8 patients (14.3%) in Group A referred moderate symptoms (no patients had severe symptoms), whilst 19 patients (34.5%) in Group B still had moderate-to-severe symptoms (2/19 had severe symptoms) (p = 0.01). Urinalysis parameters …
```

</details>

### 43 · PMC8371509 · L2 · Feeding intolerance

The abstract and Results describe 2.55 days as longer than 3.50 and 4.85. The differences are −0.95 and −2.30 days. T2 feeding intolerance reproduces the global p .01928. The narrative attaches .019 to A vs C alone, which gives .00941 Pearson or .01395 Fisher. T3 diarrhea on 2/119, 2/126, 8/133 patient-days gives Pearson χ²(2) = 5.387758, p .067618, and exact conditional p .083859, versus .046. The likelihood-ratio p is .078844. IAH and ileus have identical count vectors and different p values. The symptom rows sum to 39 episodes. These are checks of the displayed count tests only. Serial days are clustered, so a valid patient-level effect cannot be inferred from that recalculation. T1 AGI counts sum to 42 while the percentages imply 17, 30 and 7 of 54.

<details><summary>XML evidence and table coverage</summary>

**Effects of permissive hypocaloric vs standard enteral feeding on gastrointestinal function and outcomes in sepsis**  
DOI `10.3748/wjg.v27.i29.4900` · SHA-256 prefix `3a094d7141fc739b`

- T1 · 25 rows · Demographic data and clinical parameters on admission
- T2 · 7 rows · Number of patients with feeding intolerance and clinical severity and outcome variables
- T3 · 9 rows · Incidence of feeding intolerance symptoms, n (%)

```text
T1 r12  I | 13 (31.5)
T1 r13  II | 24 (55.6)
T1 r14  III | 5 (13.0)
T2 r1  Feeding intolerance, n (%) | 2 (11.8) | 4 (22.2) | 10 (52.6) | 0.019
T3 r0   | Group A (n = 17 × 7) | Group B (n = 18 × 7) | Group C (n = 19 × 7) | P value
T3 r1  Feeding intolerance | 6 (5.0) | 11 (8.7) | 22 (16.5) | 0.009
T3 r3  Diarrhea | 2 (1.7) | 2 (1.6) | 8 (6.0) | 0.046
T3 r7  IAH | 0 (0.0) | 1 (0.8) | 1 (0.8) | 0.422
T3 r8  Paralytic ileus | 0 (0.0) | 1 (0.8) | 1 (0.8) | 0.444
¶20  … differences in the AGI grades were found among the three groups (Figure 2A). The days to goal calorie of group C (2.55 ± 0.82) were significantly longer than those of groups A (3.50 ± 1.51; P = 0.046) and B (4.85 ± 1.68; P < 0.001) …
¶22  … proportion of patients with FI symptoms of group A was significantly lower than that of group C (11.8% vs 52.6%, P = 0.019). However, no difference in the proportion was found between groups B and A (P = 0.658) or C (P = 0.057). Table 3 …
¶22  … was different (P = 0.009) among the three groups, no difference in the incidence of single symptom (except for diarrhea, P = 0.046) was found. Moreover, there was no difference in the incidence of all symptoms between groups A and B.
```

</details>

### 44 · PMC6977765 · L2 · Month 4 seizure freedom

The statement that both arms exceeded 50% seizure freedom contradicts the primary count 20/46 = 43.47826%. The other arm was 24/44 = 54.54545%. The next paragraph confirms the lower control proportion. This materially misstates the primary absolute result. The adjusted OR remains above one with CI crossing one and p .062. No primary reversal.
 
For ordinary unweighted, one-observation-per-person logistic information with intercept and a 0/1 treatment indicator, each weight is at most 1/4. The usual coefficient SE is at least √(4/44 + 4/46) = 0.421741 before additional nuisance adjustment. The printed log-Wald interval implies 0.269030. Check coding, weights and variance estimator before interpreting the narrow interval. This diagnostic is separate from the verified count statement. The 43 participants with events would be 47.78% of 90, not 78.9%. The event total itself is 71 = 42 + 29. T7 lists fever twice and asthenia 10/71 is 14.1% versus 12.7% in text.

<details><summary>XML evidence and table coverage</summary>

**Ivermectin as an adjuvant to anti-epileptic treatment in persons with onchocerciasis-associated epilepsy: A randomized proof-of-concept clinical trial**  
DOI `10.1371/journal.pntd.0007966` · SHA-256 prefix `c79a5e012b4064d9`

- T1 · 8 rows · Eligibility criteria.
- T2 · 20 rows · Baseline characteristics of randomized participants in both treatment arms.
- T3 · 9 rows · Characteristics of participants at month 4.
- T4 · 12 rows · Multiple logistic regression exploring the association between the treatment arms and being seizure-free at month 4.
- T5 · 14 rows · Multiple logistic regression model exploring factors associated with >50% seizures reduction at month 4.
- T6 · 14 rows · The parameter estimates of a GEE with unstructured correlation matrix to assess the probability of seizure freedom in the two treatment arms.
- T7 · 18 rows · The frequency of adverse events in both treatment arms.

```text
T3 r2  Number of PWE seizure-free at month 4, n (%) | 24/44 (54.5) | 20/46 (43.5)
T3 r5  Adverse event observed, n (%) | 42/71 (59.2) | 29/71 (40.8)
T4 r1  Phenobarbital + ivermectin | 1.652 | 0.975 | 2.799 | 0.062
T7 r2  Asthenia | 5 | 5 | 10 | 14.1
T7 r6  Fever | 2 | 4 | 6 | 8.5
T7 r12  Fever | 1 | 0 | 1 | 1.4
¶1  … treatment arms: the anti-epileptic drug phenobarbital supplemented with ivermectin, versus phenobarbital alone. The primary endpoint was defined as the probability of being seizure-free at month 4. A secondary endpoint was defined as >50% reduction …
¶36  More than 50% participants in both arms were seizure-free at month 4 (Table 3). Poor seizure control during follow-up resulted …
¶37  … the average probability of being seizure-free for PWE treated with phenobarbital + ivermectin was 54.5%, and 43.5% among those treated with phenobarbital alone (Fig 2).
¶41  A total of 71 adverse events were reported in 43 (78.9%) participants; 42/71 (59.2%) of these adverse events occurred among PWE treated with phenobarbital + ivermectin, …
```

</details>

### 45 · PMC8215102 · L1 · Antibiotic-associated diarrhea

16/75 vs 7/75 gives OR 2.634 and RR 2.286. Pearson p .04140 explains .04. Fisher .06817 is not evidence of reversal. The log-Wald RR interval is approximately 1.00–5.23, but the authors’ interval method is unspecified. The abstract OR lower bound 1.01 differs from the table 1.02. The rehydration row gives 1.28% for 1/75 = 1.33%, consistent with using randomized n = 78. Minor precision/denominator discrepancies only.

<details><summary>XML evidence and table coverage</summary>

**Bovine Lactoferrin in the Prevention of Antibiotic-Associated Diarrhea in Children: A Randomized Clinical Trial**  
DOI `10.3389/fped.2021.675606` · SHA-256 prefix `a30aa114649311f2`

- T1 · 13 rows · Baseline characteristics of the study groups.
- T2 · 6 rows · Primary and secondary outcome measures.
- T3 · 7 rows · Etiological factor of diarrhea.
- T4 · 11 rows · Logistic regression analysis results in regard to different levels of effect.

```text
T2 r0  Outcome | bLf group (n = 75) | Placebo group (n = 75) | Odds ratio (95% CI) | Relative risk (95% CI)
T2 r2  Antibiotic-associated diarrhea | 16 (21.3) | 7 (9.3) | 2.6 (1.02–6.8) | 2.29 (0.89–5.88)
T2 r4  Intravenous rehydration | 0 | 1 (1.28) |  | 
T4 r2  bLf usage | 1 | 2 | −0.992 | 0.550 | 3.253 | −2.069 | 0.086 | 0.071 | 0.371 | 0.126 | 1.090
¶2  … 16 of 75 (21.3%) patients in bLf group and in 7 of 75 (9.3%) individuals in placebo group [OR = 2.6, (95% CI: 1.01–6.84), p = 0.04]. Relative risk was 2.29 (95% CI: 0.89–5.88). The need for intravenous rehydration occurred in one …
```

</details>

### 46 · PMC6776830 · L0 · Penicillin noninferiority

The PP risk difference is −3.72937 percentage points. Adding a continuity correction to the normal half-width yields −9.7080 to 2.2493. The lower bound clears the prespecified −10 margin. All T2–3 differences reproduce from row denominators. Some baseline denominators vary by one or two. A zero-null superiority p is not the trial decision.

<details><summary>XML evidence and table coverage</summary>

**Penicillin V four times daily for five days versus three times daily for 10 days in patients with pharyngotonsillitis caused by group A streptococci: randomised controlled, open label, non-inferiority study**  
DOI `10.1136/bmj.l5337` · SHA-256 prefix `d1463c52f35f9e92`

- T1 · 24 rows · Demographic and baseline data for modified intention to treat population (n=422)* who received five days or 10 days of penicillin V treatment. Value…
- T2 · 16 rows · Primary and secondary endpoints for per protocol, modified intention to treat*, and subgroup populations. Values are numbers (percentages) unless st…
- T3 · 7 rows · Self reported clinical cure according to patient diaries for per protocol population.* Values are numbers (percentages) unless stated otherwise
- T4 · 9 rows · Adverse events with possible relation to study drug assessed and registered by physician (modified intention to treat population,* n=422) and self r…

```text
T2 r2  PP population (n=397) | 181/202 (89.6) | 182/195 (93.3) | −3.7 (−9.7 to 2.2)
T2 r3  MITT population (n=422)‡ | 190/212 (89.6) | 197/210 (93.8) | −4.2 (−9.9 to 1.5)
¶5  … cure five to seven days after the end of antibiotic treatment. The non-inferiority margin was prespecified to 10 percentage points. Secondary outcomes were bacteriological eradication, time to relief of symptoms, frequency of relapses, complications …
¶6  … to the five day (n=215) or 10 day (n=218) regimen. Clinical cure in the per protocol population was 89.6% (n=181/202) in the five day group and 93.3% (n=182/195) in the 10 day group (95% confidence interval −9.7 to 2.2). Bacteriological …
```

</details>

### 47 · PMC10553160 · L2 · IVF nursing and pregnancy

The relaxed hit is real. T1 compares the post-intervention complication cognition means, with SDs and 65 per group. The double asterisks denote a separate within-person comparison. Pooled t(128) = −6.43519221, two-sided p = 2.25255423×10⁻⁹. Welch gives 2.43559926×10⁻⁹. Even moving both means together by .005 each and both SDs up .005 gives |t| ≥ 6.400950. The printed .304 flips significance. The prose says significant, agreeing with recalculation.
 
The other T1 p entries are also inconsistent with their t statistics. T3 post SAS and SDS, T4 baseline proteins and T5 hs-CRP show further mismatches. T2 appears to label χ² statistics as t and p values as χ². Fertility and blastocyst p values reproduce. Clinical pregnancy 22/65 vs 34/65 gives χ²(1) = 4.517375 and p .033552, not .002. Yates and Fisher are near .05, but the first two outcomes and the stated statistic identify Pearson. The abstract overstates IVF relative to the detailed fertility result. No unique primary reversal is established.

<details><summary>XML evidence and table coverage</summary>

**Effect of comprehensive nursing intervention on the outcomes of in vitro fertilization in patients with polycystic ovary syndrome: A randomized controlled study**  
DOI `10.1097/md.0000000000035489` · SHA-256 prefix `8436578a1887e174`

- T1 · 16 rows · Comparison of cognitive levels between 2 groups.
- T2 · 5 rows · Comparison of pregnancy outcomes between 2 groups.
- T3 · 6 rows · Comparison of negative emotion scores between 2 groups.
- T4 · 6 rows · Comparison of serum and follicular fluid amyloid protein related protein levels between 2 groups.
- T5 · 6 rows · Comparison hs-CRP levels between 2 groups.

```text
T1 r0  Item | Control group (n = 65) | Study group (n = 65) | t | P
T1 r13  Complication |  |  |  | 
T1 r14  Before intervention | 8.24 ± 2.19 | 7.75 ± 2.24 | 1.16 | .76
T1 r15  After intervention | 13.15 ± 2.35** | 16.08 ± 2.82** | −6.43 | .304
T2 r1  Control group (n = 65) | 51 (78.46) | 30 (46.15) | 22 (33.85)
T2 r2  Study group (n = 65) | 54 (83.07) | 37 (56.92) | 34 (52.31)
T2 r3  t | 0.446 | 1.509 | 4.517
T2 r4  χ2 | 0.504 | 0.219 | 0.002
T3 r4  t | −0.042 | 10.061 | 0 | 7.391
T3 r5  P | .965 | .005 | .67 | .009
T4 r4  t | 1.647 | 6.9 | 1.243 | 8.139
T4 r5  P | .505 | <.001 | .079 | <.001
T5 r4  t | 0.112 | 5.978
T5 r5  P | .822 | .035
¶14  … count data were represented as n (%), and x2 test was used. The measurement data were represented as mean ± standard deviation, and t test was used. P < .05 was defined as the standard for statistical significance.
¶16  … transfer surgery, and complication cognition scores between the 2 groups of patients before intervention (P > .05). After intervention, the IVF-ET related examinations, ovulation induction therapy, egg retrieval surgery, embryo transfer surgery, and …
¶17  … no statistically significant difference between the 2 groups in fertility and blastocyst rate (P > .05). The clinical pregnancy rate in the study group was significantly higher than that in the control group, and the difference was statistically …
¶2  The data on IVF rate and pregnancy rate in the study group were significantly better than those in the control group (P < .05). The SAS …
```

</details>

### 48 · PMC11917019 · L0 · Mask ventilation

Han grade 1 counts 56/60 vs 36/60 give Pearson p .00001584. Overweight plus obese totals are 24 and 18. In that subset, Fisher for 22 vs 11 gives .025095, rounding to .03. Anxiety changes reproduce by subtraction and were compared as changes.

<details><summary>XML evidence and table coverage</summary>

**Midazolam premedication facilitates mask ventilation in children during propofol induction of anesthesia: a randomized clinical trial**  
DOI `10.1186/s12871-025-03002-4` · SHA-256 prefix `b511f05964c36244`

- T1 · 6 rows · Han grading Scale10
- T2 · 17 rows · Characteristics of patients in the intervention and control groups
- T3 · 5 rows · Han classification of patients in the intervention and control groups
- T4 · 4 rows · The anxiety score, sedation level, and the change of anxiety score between the preoperative room and the operating room

```text
T3 r1  HAN Grading Score (for all patients) | 1 (Ventilated by mask) | 56 (93.3%) | 36 (60%) | < 0.001 a
T3 r3  HAN Grading Score (only for overweight and obese patients) | 1 (Ventilated by mask) | 22 (91.7%) | 11 (61.1%) | 0.03 b
T4 r2  Anxiety (m-YPAS) | 54.51 ± 14.68 | 32.44 ± 7.67 | -22.07 ± 11.79 | < 0.001 | 43.82 ± 10.13 | 53.48 ± 17.46 | 9.66 ± 11.83 | < 0.001 | < 0.001
¶2  … score of 1, and 40% had 2. In the subgroup analysis of overweight children, a Han score of 1 was determined in 91.7% of the midazolam group and 61.1% of the control group (p = 0.03).
```

</details>

### 49 · PMC13091607 · L1 · Breastfeeding after hypoglycemia

The relaxed flag is a false positive. The XML explicitly labels grams and SD. Welch p .752534 supports .75. Separately 35/405 = 8.64%, not 7%, and the cesarean p in text .04 conflicts with table .004. Pearson gives .003506. The breastfeeding totals 96 + 41 + 128 = 265 allow the approximate split in the appendix, which returns .51370. It is a reconstruction, not an observed cross-tab.
 
T2 reasons use 33 + 66 = 99 versus 96 stopped by the main definition. The first item confirms 99 actual responses. A no-hypoglycemia count of 66 also exceeds the roughly 56 implied by 37% of 151. Different respondents or questionnaires might explain this. The XML does not reconcile the subset, so I record it as an unresolved denominator issue, without claiming a secondary flip. Individual item nonresponse explains smaller row totals.

<details><summary>XML evidence and table coverage</summary>

**Association between Neonatal Hypoglycemia and 30-Day Breastfeeding Outcomes among Gravidas with Type 2 Diabetes**  
DOI `10.1055/a-2827-0515` · SHA-256 prefix `e907add012e68968`

- T1 · 16 rows · Baseline demographics for neonates with and without neonatal hypoglycemia among participants intending to breastfeed
- T2 · 8 rows · Indications for breastfeeding cessation among participants who stopped breastfeeding by 30-day postpartum

```text
T1 r7  Mode of delivery, n (%) Vaginal Cesarean | 43 (27.0)116 (73.0) | 88 (41.7)123 (58.3) | 0.004
T1 r10  Birthweight, mean, g (SD) | 3166 (826) | 3191 (647) | 0.75
T2 r0  Reasons for cessation, n (%) | Neonatal hypoglycemia ( n = 33) | No neonatal hypoglycemia ( n = 66) | p -Value
T2 r1  Trouble sucking/latching Not at all important Not very important Somewhat important Very important | 12 (36.4)3 (9.1)5 (15.2)13 (39.4) | 22 (33.3)3 (4.6)9 (13.6)32 (48.5) | 0.69
¶19  … exclusions, there were 405 eligible participants; of them, 370 (91%) reported intention to breastfeed, whereas 35 of 405 (7%) endorsed intention not to breastfeed and were also excluded. Among the 370 included participants, 265 (72%) …
¶19  … born at earlier gestation (36.5 vs. 37.6 weeks, p < 0.0001), more likely to deliver via cesarean (73 vs. 58% cesarean, p = 0.04), have received antenatal corticosteroids (81% no steroids vs. 93%, p = 0.001), and be admitted to the NICU …
¶20  … questionnaire, the prevalence of not breastfeeding, exclusive breastfeeding, and partial breastfeeding were 36% ( n = 96), 16% ( n = 41), and 48% ( n = 128), respectively. The majority of participants (64%, 169/265) reported some form …
¶20  … 50%) did not significantly differ between neonates with and without neonatal hypoglycemia, respectively ( p = 0.51, Fig. 2 ). This remained true in a subanalysis of NICU-admitted neonates ( p = 0.29). Participants who stopped breastfeeding …
```

</details>

### 50 · PMC5803606 · L0 · Nutrition safety and tolerability

Safety uses 22 vs 23 randomized participants. Event categories can overlap. The safety table gives visit summaries and the text reports changes and severity-adjusted comparisons. In particular the corrected systolic BP p = .0418 differs from the uncorrected .0118 as stated. No refit from marginal SDs.

<details><summary>XML evidence and table coverage</summary>

**Targeted medical nutrition for cachexia in chronic obstructive pulmonary disease: a randomized, controlled trial**  
DOI `10.1002/jcsm.12228` · SHA-256 prefix `f23390c7203a6c98`

- T1 · 22 rows · Measurement of primary, secondary, and exploratory study endpoints
- T2 · 22 rows · Baseline patient demographics and characteristics
- T3 · 47 rows · Safety parameters in the targeted medical nutrition and isocaloric comparator groups: (a) treatment‐related adverse events deemed to be related to s…

```text
T3 r4   | Constipation | 2 (9.1) | 0 | 0 | 0
T3 r5   | Diarrhoea | 1 (4.5) | 2 (8.7) | 0 | 2 (8.7)
T3 r19   | Systolic BP (mmHg) | 144.7 (22.7) | 141.6 (17.8) | 129.4 (20.0) | 142.7 (19.3)
¶2  … randomized to receive TMN (n = 22; mean 69.2 years) or isocaloric comparator (n = 23; mean 69.7 years). TMN was well tolerated. Adverse events were similar in number and type in both groups. Compliance to both products was good (TMN, 79%; comparator, …
¶22  … vs. +0.2 mmHg; P = 0.0118); this difference remained significant after correction for disease severity (P = 0.0418). Mean diastolic BP decreased from >90 to ≤90 mmHg in 20.0 and 5.3% of patients in the TMN and comparator groups, …
```

</details>

## Appendix A · Python calculations

The audit used the displayed inputs. Values below show up to ten significant digits. For 2×2 results χ² denotes uncorrected Pearson and Yates and Fisher entries are p values. Additional crude tests on adjusted outcomes, repeated days, subgroups and clustered data are sensitivity checks of the displayed counts. They do not estimate a corrected trial effect. Omnibus p values apply to entire categories. The independent contrasts for #4 use per-protocol n for follow-up, #24 uses outcome-specific follow-up and #39 uses inferred n where indicated. The article notes determine which comparisons are admissible for grading.

<details><summary>02 · PMC10567907 · 17 checks</summary>

```text
T2 r5 c1 arm LS change difference 0.11 · printed 0.11 (0.07, 0.15)
T2 r5 c3 arm LS change difference 0.13 · printed 0.13 (0.08, 0.18)
T2 r10 c1 arm LS change difference 3.77 · printed 3.77 (2.46, 5.08)
T2 r10 c3 arm LS change difference 4.81 · printed 4.81 (3.22, 6.40)
T2 r15 c3 arm LS change difference 0.12 · printed 0.12 (0.07, 0.16)
T2 r20 c1 arm LS change difference 0.1 · printed 0.10 (0.05, 0.15)
T2 r20 c3 arm LS change difference 0.13 · printed 0.13 (0.07, 0.19)
T2 r25 c3 arm LS change difference 0.09 · printed 0.09 (0.04, 0.14)
T2 r30 c1 arm LS change difference 1.9 · printed 1.89 (1.15, 2.63)
T2 r30 c3 arm LS change difference 2.1 · printed 2.06 (1.22, 2.90)
T2 r35 c3 arm LS change difference 1.79 · printed 1.78 (0.98, 2.59)
T2 r40 c1 arm LS change difference 0.11 · printed 0.12 (0.06, 0.17)
T2 r40 c3 arm LS change difference 0.13 · printed 0.13 (0.07, 0.19)
T2 r45 c1 arm LS change difference 13.9 · printed 13.9 (9.15, 18.65)
T2 r45 c3 arm LS change difference 16.6 · printed 16.6 (8.07, 25.05)
T2 r50 c1 arm LS change difference 12.5 · printed 12.5 (7.69, 17.21)
T2 r50 c3 arm LS change difference 14.9 · printed 14.9 (6.31, 23.41)
```

</details>

<details><summary>03 · PMC6085787 · 2 checks</summary>

```text
Failures inferred 7/109 vs 5/109 → χ² 0.3527508091, p 0.5525600792, Yates 0.7664938846, Fisher 0.7679520971
Reinfections inferred 31/109 vs 33/109 → χ² 0.08847402597, p 0.7661261534, Yates 0.881772276, Fisher 0.8818552056
```

</details>

<details><summary>04 · PMC12093656 · 62 checks</summary>

```text
T2 r1 Age (years), mean ± SD 65.77 ± 7.79 (275) vs 66.18 ± 7.85 (277) → t(550) -0.6158919704, p 0.5382206111, Welch t -0.615909123, p 0.5382092981 · printed 0.608
T2 r3 Male 222/275 vs 232/277 → χ² 0.8660905345, p 0.3520398925, Yates 0.4126417153, Fisher 0.3741667651
T2 r4 Female 53/275 vs 45/277 → χ² 0.8660905345, p 0.3520398925, Yates 0.4126417153, Fisher 0.3741667651
T2 r5 BMI, mean ± SD 22.55 ± 3.19 (275) vs 22.52 ± 3.41 (277) → t(550) 0.1067210992, p 0.9150491581, Welch t 0.1067468986, p 0.9150288367 · printed 0.937
T2 r7 Yes 201/275 vs 214/277 → χ² 1.283211063, p 0.2573028451, Yates 0.3010171444, Fisher 0.2789798502
T2 r8 No 74/275 vs 63/277 → χ² 1.283211063, p 0.2573028451, Yates 0.3010171444, Fisher 0.2789798502
T2 r10 GOLD 3 211/275 vs 196/277 → χ² 2.538715951, p 0.1110850921, Yates 0.1344920478, Fisher 0.1220733486
T2 r11 GOLD 4 64/275 vs 81/277 → χ² 2.538715951, p 0.1110850921, Yates 0.1344920478, Fisher 0.1220733486
T2 r12 Course of disease (months), mean ± SD 121.41 ± 120.91 (275) vs 117.84 ± 117.09 (277) → t(550) 0.3523930678, p 0.7246784915, Welch t 0.3523520204, p 0.7247094629 · printed 0.704
T2 r14 Lung-spleen qi deficiency 85/275 vs 91/277 → χ² 0.2398554179, p 0.6243105591, Yates 0.6903216949, Fisher 0.6485376076
T2 r15 Lung-kidney qi deficiency 105/275 vs 101/277 → χ² 0.1744720593, p 0.6761675496, Yates 0.7416305321, Fisher 0.7249376943
T2 r16 Lung-kidney qi and yin deficiency 85/275 vs 85/277 → χ² 0.003224869711, p 0.9547141239, Yates 1, Fisher 1
T2 r17 Numbers of acute exacerbation, previous… 1.44 ± 1.17 (275) vs 1.42 ± 1.33 (277) → t(550) 0.1875289924, p 0.8513150548, Welch t 0.1876157851, p 0.8512480456 · printed 0.543
T2 r19 FVC (l), mean ± SD 2.11 ± 0.58 (275) vs 2.11 ± 0.64 (277) → t(550) 0, p 1, Welch t 0, p 1 · printed 0.776
T2 r20 FEV1 (l), mean ± SD 1.01 ± 0.55 (275) vs 0.95 ± 0.29 (277) → t(550) 1.604791275, p 0.1091137596, Welch t 1.601503923, p 0.1100266738 · printed 0.199
T2 r21 FEV1 (% predicted), mean ± SD 34.46 ± 8.3 (275) vs 35.65 ± 8.89 (277) → t(550) -1.625279236, p 0.1046759217, Welch t -1.625683771, p 0.1045919187 · printed 0.297
T2 r22 mMRC 2.01 ± 0.75 (275) vs 2.0 ± 0.81 (277) → t(550) 0.1504736519, p 0.8804461044, Welch t 0.15051561, p 0.8804132864 · printed 0.443
T2 r23 6MWT (m), mean ± SD 330.61 ± 114.05 (275) vs 333.46 ± 115.07 (277) → t(550) -0.2922383545, p 0.7702145917, Welch t -0.2922477991, p 0.7702073751 · printed 0.771
T2 r24 CAT total score, mean ± SD 17.64 ± 7.38 (275) vs 17.91 ± 7.51 (277) → t(550) -0.4259958976, p 0.670277493, Welch t -0.4260228964, p 0.670257849 · printed 0.746
T3 r7 Number of AECOPD events per patient, me… 0.63 ± 1.15 (228) vs 1.03 ± 1.59 (239) → t(465) -3.1025325, p 0.002035535906, Welch t -3.12554728, p 0.001893960857 · printed 0.002
T3 r16 Number of AECOPD events per patient, me… 0.72 ± 0.8 (228) vs 1.81 ± 1.31 (239) → t(465) -10.78993973, p 2.24893433e-24, Welch t -10.90689956, p 2.107726963e-24 · printed <0.001
T3 r19 Two-year average number of AECOPD events 0.68 ± 0.72 (228) vs 1.42 ± 1.17 (239) → t(465) -8.185242653, p 2.632517398e-15, Welch t -8.272779756, p 1.98304728e-15 · printed <0.001
Year 1 [[149, 44, 18, 17], [127, 48, 37, 27]] → Pearson χ²(3) 10.51063073, p 0.01468895593
Year 2 [[106, 86, 27, 9], [40, 62, 75, 62]] → Pearson χ²(3) 95.67310455, p 1.323288532e-20
≥1 first year 79/228 vs 112/239 → χ² 7.200087975, p 0.007290000711, Yates 0.009621297921, Fisher 0.008377367892
≥3 second year 9/228 vs 62/239 → χ² 43.78311681, p 3.668560756e-11, Yates 8.700257375e-11, Fisher 6.859198132e-12
T4 r2 c1 1.01 ± 0.58 (228) vs 0.95 ± 0.29 (239) → t(465) 1.423624173, p 0.1552259219, Welch t 1.403601344, p 0.1613771193 · printed 0.414
T4 r2 c2 1.01 ± 0.36 (228) vs 1.05 ± 0.67 (239) → t(465) -0.7982048322, p 0.4251590865, Welch t -0.8086728254, p 0.4192251824 · printed 0.758
T4 r2 c3 1.0 ± 0.39 (228) vs 1.01 ± 0.58 (239) → t(465) -0.2176011769, p 0.8278353177, Welch t -0.2195477435, p 0.8263304355 · printed 0.503
T4 r2 c4 0.99 ± 0.38 (228) vs 0.98 ± 0.39 (239) → t(465) 0.2804640637, p 0.7792462262, Welch t 0.2806360463, p 0.7791144373 · printed 0.524
T4 r2 c5 0.99 ± 0.37 (228) vs 0.97 ± 0.37 (239) → t(465) 0.5838969481, p 0.5595727735, Welch t 0.5838969481, p 0.5595734046 · printed 0.710
T4 r7 c1 36.64 ± 8.32 (228) vs 35.65 ± 8.85 (239) → t(465) 1.244169164, p 0.2140640881, Welch t 1.245981861, p 0.2133985725 · printed 0.237
T4 r7 c2 38.99 ± 12.38 (228) vs 37.53 ± 13.04 (239) → t(465) 1.239659765, p 0.2157265175, Welch t 1.241179199, p 0.2151653396 · printed 0.114
T4 r7 c3 39.39 ± 12.85 (228) vs 37.05 ± 13.43 (239) → t(465) 1.922189372, p 0.05519260099, Welch t 1.924192236, p 0.05494045573 · printed 0.019
T4 r7 c4 38.88 ± 13.33 (228) vs 36.66 ± 12.83 (239) → t(465) 1.833877113, p 0.06731114361, Welch t 1.832223676, p 0.06756214075 · printed 0.066
T4 r7 c5 39.24 ± 13.13 (228) vs 37.36 ± 12.49 (239) → t(465) 1.585761327, p 0.1134732344, Welch t 1.583893434, p 0.1139042129 · printed 0.158
T4 r12 c1 2.11 ± 0.57 (228) vs 2.11 ± 0.64 (239) → t(465) 0, p 1, Welch t 0, p 1 · printed 0.731
T4 r12 c2 2.12 ± 0.6 (228) vs 2.12 ± 0.66 (239) → t(465) 0, p 1, Welch t 0, p 1 · printed 0.960
T4 r12 c3 2.11 ± 0.64 (228) vs 2.15 ± 0.73 (239) → t(465) -0.6284507821, p 0.5300172326, Welch t -0.63039449, p 0.5287483687 · printed 0.907
T4 r12 c4 2.13 ± 0.62 (228) vs 2.12 ± 0.66 (239) → t(465) 0.1685759067, p 0.8662035327, Welch t 0.1688245515, p 0.8660080741 · printed 0.568
T4 r12 c5 2.1 ± 0.62 (228) vs 2.12 ± 0.64 (239) → t(465) -0.3427517688, p 0.7319400976, Welch t -0.343008649, p 0.7317470018 · printed 0.717
T5 r2 c1 2.01 ± 0.75 (228) vs 2.02 ± 0.82 (239) → t(465) -0.1373252396, p 0.8908331609, Welch t -0.1376140282, p 0.89060514 · printed 0.999
T5 r2 c2 1.74 ± 0.79 (228) vs 1.85 ± 0.86 (239) → t(465) -1.437545381, p 0.1512356635, Welch t -1.440422292, p 0.1504218637 · printed 0.130
T5 r2 c3 1.64 ± 0.77 (228) vs 1.79 ± 0.85 (239) → t(465) -1.995628764, p 0.04655724235, Welch t -2.000275408, p 0.04605310097 · printed 0.057
T5 r2 c4 1.66 ± 0.78 (228) vs 1.76 ± 0.76 (239) → t(465) -1.403182079, p 0.1612299253, Welch t -1.402322162, p 0.1614898638 · printed 0.129
T5 r2 c5 1.6 ± 0.75 (228) vs 1.77 ± 0.78 (239) → t(465) -2.398891893, p 0.01683758748, Welch t -2.401112709, p 0.01673704482 · printed 0.015
T5 r2 c6 1.54 ± 0.79 (228) vs 1.76 ± 0.76 (239) → t(465) -3.067230703, p 0.00228653438, Welch t -3.064430337, p 0.002308564917 · printed 0.002
T5 r2 c7 1.54 ± 0.78 (228) vs 1.72 ± 0.91 (239) → t(465) -2.290120891, p 0.02246123759, Welch t -2.298403636, p 0.02198665145 · printed 0.011
T5 r7 c1 327.22 ± 114.33 (228) vs 333.97 ± 112.08 (239) → t(465) -0.6442089644, p 0.5197575731, Welch t -0.6439068244, p 0.5199547442 · printed 0.520
T5 r7 c2 366.88 ± 110.68 (228) vs 353.47 ± 105.48 (239) → t(465) 1.340642216, p 0.1806912195, Welch t 1.339121377, p 0.1811913051 · printed 0.181
T5 r7 c3 381.96 ± 112.36 (228) vs 363.76 ± 105.65 (239) → t(465) 1.804028652, p 0.07187381038, Welch t 1.801411653, p 0.07229332971 · printed 0.072
T5 r7 c4 399.98 ± 123.62 (228) vs 372.88 ± 96.68 (239) → t(465) 2.645518781, p 0.00843284041, Welch t 2.630512897, p 0.008831949871 · printed 0.016
T5 r7 c5 406.19 ± 111.52 (228) vs 376.95 ± 91.71 (239) → t(465) 3.100760824, p 0.00204750216, Welch t 3.086657728, p 0.002152137634 · printed 0.002
T5 r7 c6 398.78 ± 99.53 (228) vs 372.51 ± 85.1 (239) → t(465) 3.070243973, p 0.002264048204, Welch t 3.059004649, p 0.002354283846 · printed 0.002
T5 r7 c7 389.39 ± 99.61 (228) vs 370.16 ± 96.31 (239) → t(465) 2.121045129, p 0.03444655115, Welch t 2.119359628, p 0.03459287544 · printed 0.034
T5 r12 c1 17.99 ± 7.3 (228) vs 17.76 ± 7.64 (239) → t(465) 0.3323297158, p 0.7397900592, Welch t 0.3326867779, p 0.7395206623 · printed 0.633
T5 r12 c2 13.79 ± 6.11 (228) vs 15.15 ± 6.07 (239) → t(465) -2.412464599, p 0.01623117912, Welch t -2.412090596, p 0.01624874982 · printed 0.040
T5 r12 c3 13.58 ± 6.23 (228) vs 14.89 ± 5.74 (239) → t(465) -2.364676634, p 0.01845563191, Welch t -2.360118693, p 0.01868802881 · printed 0.017
T5 r12 c4 12.57 ± 6.17 (228) vs 14.9 ± 5.29 (239) → t(465) -4.387511567, p 1.419863274e-05, Welch t -4.371727291, p 1.534589802e-05 · printed <0.001
T5 r12 c5 12.52 ± 6.63 (228) vs 15.63 ± 4.43 (239) → t(465) -5.985379089, p 4.317814117e-09, Welch t -5.931551435, p 6.578232101e-09 · printed <0.001
T5 r12 c6 12.36 ± 6.03 (228) vs 15.0 ± 5.84 (239) → t(465) -4.806179375, p 2.079878377e-06, Welch t -4.802549705, p 2.119998134e-06 · printed <0.001
T5 r12 c7 12.88 ± 6.11 (228) vs 14.36 ± 5.78 (239) → t(465) -2.689897248, p 0.007404503152, Welch t -2.686377681, p 0.007484477888 · printed 0.002
```

</details>

<details><summary>09 · PMC6231690 · 22 checks</summary>

```text
T2 r3 50/53 vs 52/53 vs 53/53 → χ² 3.590322581, p 0.1661006598, exact 0.3248407643 · printed 0.325
T2 r7 24/53 vs 43/53 vs 51/53 → χ² 37.92600248, p 5.81397555e-09, exact 2.71360136e-09 · printed <0.001
T4 r3 Pain 41/53 vs 47/53 vs 48/53 → χ² 4.371483376, p 0.1123943412, exact 0.1351213745 · printed 0.135
T4 r4 Erythema 11/53 vs 21/53 vs 18/53 → χ² 4.609541284, p 0.09978168374, exact 0.09979042464 · printed 0.099
T4 r5 Swelling at injection site 15/53 vs 17/53 vs 16/53 → χ² 0.1790540541, p 0.9143635523, exact 0.9757050204 · printed 0.701
T4 r6 Astenia 6/53 vs 13/53 vs 16/53 → χ² 5.788479263, p 0.05534108873, exact 0.05438251075 · printed 0.054
T4 r7 Local pruritus 1/53 vs 1/53 vs 6/53 → χ² 6.581125828, p 0.03723288459, exact 0.05134469195 · printed 0.051
T4 r8 Fever 3/53 vs 4/53 vs 2/53 → χ² 0.7066666667, p 0.70234304, exact 0.9095487438 · printed 0.909
T4 r9 Malaise 6/53 vs 10/53 vs 12/53 → χ² 2.427480916, p 0.2970839685, exact 0.3467080602 · printed 0.347
T4 r10 Headache 2/53 vs 0/53 vs 6/53 → χ² 7.370860927, p 0.02508637363, exact 0.0285070199 · printed 0.029
T4 r11 Taste change 1/53 vs 2/53 vs 2/53 → χ² 0.412987013, p 0.8134315435, exact 1 · printed 0.999
T4 r12 Abscess 5/53 vs 4/53 vs 6/53 → χ² 0.4416666667, p 0.8018503109, exact 0.9417920893 · printed 0.942
T4 r13 Nausea 0/53 vs 1/53 vs 1/53 → χ² 1.012738854, p 0.6026796844, exact 1 · printed 0.999
T4 r14 Shortness of breath after injection 1/53 vs 1/53 vs 0/53 → χ² 1.012738854, p 0.6026796844, exact 1 · printed 0.999
T4 r15 Vomiting 0/53 vs 0/53 vs 1/53 → χ² 2.012658228, p 0.365558443, exact 1 · printed 0.999
T4 r16 Paresthesia 0/53 vs 0/53 vs 1/53 → χ² 2.012658228, p 0.365558443, exact 1 · printed 0.999
T4 r17 Vaginal bleeding 0/53 vs 1/53 vs 0/53 → χ² 2.012658228, p 0.365558443, exact 1 · printed 0.999
T4 r18 Urticaria 1/53 vs 1/53 vs 2/53 → χ² 0.5129032258, p 0.7737924352, exact 1 · printed 0.999
Two vs three doses 43/53 vs 51/53 → χ² 6.014184397, p 0.01419133595, Yates 0.03188610645, Fisher 0.0283320387
T3 dose 1, age strata → 24 cures
T3 dose 2, age strata → 43 cures
T3 dose 3, age strata → 51 cures
```

</details>

<details><summary>10 · PMC8010445 · 36 checks</summary>

```text
T1 r2 Female 22/37 vs 26/37 → χ² 0.9487179487, p 0.3300458472, Yates 0.4650747446, Fisher 0.4654725165
T1 r3 Male 15/37 vs 11/37 → χ² 0.9487179487, p 0.3300458472, Yates 0.4650747446, Fisher 0.4654725165
T1 r4 Age (y) 39.4 ± 14.2 (37) vs 41.8 ± 12.5 (37) → t(72) -0.7716801374, p 0.4428292869, Welch t -0.7716801374, p 0.4428697889 · printed 0.437
T1 r7 Post-nasal drip 25/37 vs 11/37 → χ² 10.60233918, p 0.001129446777, Yates 0.002498334406, Fisher 0.002270626876 · printed 0.001
T1 r8 Nasal symptoms 32/37 vs 26/37 → χ² 2.870689655, p 0.09020620755, Yates 0.1579718083, Fisher 0.1567469112 · printed 0.090
T1 r9 Ex-smoker 3/37 vs 4/37 → χ² 0.157782516, p 0.6912063603, Yates 1, Fisher 1 · printed 1.000
T1 r10 Non-smoker 34/37 vs 33/37 → χ² 0.157782516, p 0.6912063603, Yates 1, Fisher 1
T1 r11 Allergic rhinitis 17/37 vs 12/37 → χ² 1.417624521, p 0.2337947913, Yates 0.3408372278, Fisher 0.3409629226 · printed 0.234
T1 r13 Inhaled B2 agonists 3/37 vs 1/37 → χ² 1.057142857, p 0.3038677387, Yates 0.6071909819, Fisher 0.6145089716 · printed 0.448
T1 r14 Antibiotics 20/37 vs 18/37 → χ² 0.216374269, p 0.6418165399, Yates 0.8160873741, Fisher 0.8163006491 · printed 0.607
T1 r15 Corticosteroids 7/37 vs 7/37 → χ² 0, p 1, Yates 1, Fisher 1 · printed 0.422
T1 r16 Cough suppressants 12/37 vs 12/37 → χ² 0, p 1, Yates 1, Fisher 1 · printed 0.730
T1 r17 Nasal decongestants 8/37 vs 6/37 → χ² 0.3523809524, p 0.5527684153, Yates 0.7666127769, Fisher 0.7675522941 · printed 0.191
T1 r18 Antihistamines 14/37 vs 16/37 → χ² 0.2242424242, p 0.6358262438, Yates 0.8128342873, Fisher 0.8130823549 · printed 0.224
T1 r19 GERD-Q 5.8 ± 2.8 (37) vs 6.1 ± 1.6 (37) → t(72) -0.565855377, p 0.5732514654, Welch t -0.565855377, p 0.5737036076 · printed 0.573
T1 r20 Borg Cough Scale score 5.0 ± 1.8 (37) vs 4.1 ± 2.0 (37) → t(72) 2.034576802, p 0.04557708975, Welch t 2.034576802, p 0.04561796832 · printed 0.031
T1 r22 Total score 10.76 ± 2.3 (37) vs 10.92 ± 3.6 (37) → t(72) -0.2278187215, p 0.8204328934, Welch t -0.2278187215, p 0.8205466965 · printed 0.821
T1 r23 Physical domain 3.99 ± 0.9 (37) vs 3.94 ± 1.0 (37) → t(72) 0.2260640891, p 0.8217920933, Welch t 0.2260640891, p 0.821799138 · printed 0.812
T1 r24 Psychological domain 3.44 ± 0.8 (37) vs 3.59 ± 1.4 (37) → t(72) -0.565855377, p 0.5732514654, Welch t -0.565855377, p 0.5737036076 · printed 0.556
T1 r25 Social domain 3.34 ± 0.9 (37) vs 3.39 ± 1.5 (37) → t(72) -0.1738641946, p 0.8624601069, Welch t -0.1738641946, p 0.8625679141 · printed 0.852
T1 r27 Physical 75.0 ± 21.1 (37) vs 78.2 ± 21.2 (37) → t(72) -0.6507651048, p 0.5172695668, Welch t -0.6507651048, p 0.517269613 · printed 0.511
T1 r28 Role physical 74.5 ± 23.9 (37) vs 74.7 ± 28.5 (37) → t(72) -0.03270751538, p 0.9739983329, Welch t -0.03270751538, p 0.974001075 · printed 0.978
T1 r29 Body pain 70.5 ± 22.5 (37) vs 71.6 ± 23.8 (37) → t(72) -0.2042943854, p 0.8386998367, Welch t -0.2042943854, p 0.8387016481 · printed 0.841
T1 r30 General-health 54.7 ± 21.1 (37) vs 58.2 ± 21.1 (37) → t(72) -0.7134629961, p 0.4778655892, Welch t -0.7134629961, p 0.4778655892 · printed 0.473
T1 r31 Vitality 59.1 ± 17.6 (37) vs 63.7 ± 18.3 (37) → t(72) -1.102038331, p 0.2741152782, Welch t -1.102038331, p 0.274120835 · printed 0.279
T1 r32 Social function 69.6 ± 22.1 (37) vs 73.3 ± 23.0 (37) → t(72) -0.7055935223, p 0.4827176492, Welch t -0.7055935223, p 0.4827212631 · printed 0.482
T1 r33 Role emotion 74.8 ± 20.9 (37) vs 78.8 ± 24.2 (37) → t(72) -0.7609214271, p 0.4491889242, Welch t -0.7609214271, p 0.4492414224 · printed 0.443
T1 r34 Mental health 65.5 ± 18.1 (37) vs 72.6 ± 19.3 (37) → t(72) -1.632221792, p 0.1069991262, Welch t -1.632221792, p 0.1070170405 · printed 0.110
T1 r36 FVC (% predicted) 94.4 ± 12.7 (37) vs 92.2 ± 13.3 (37) → t(72) 0.7276953218, p 0.469159958, Welch t 0.7276953218, p 0.4691649657 · printed 0.466
T1 r37 FEV1 (% predicted) 91.3 ± 10.8 (37) vs 87.5 ± 11.4 (37) → t(72) 1.471932595, p 0.1453968086, Welch t 1.471932595, p 0.1454094841 · printed 0.142
T1 r38 FEV1/FVC (%) 83.0 ± 6.2 (37) vs 82.0 ± 5.9 (37) → t(72) 0.7107175627, p 0.4795552345, Welch t 0.7107175627, p 0.4795608577 · printed 0.479
T1 r39 FEF25%–75% (% predicted) 89.9 ± 23.2 (37) vs 83.5 ± 21.8 (37) → t(72) 1.22285016, p 0.2253739168, Welch t 1.22285016, p 0.2253892673 · printed 0.228
T1 r41 R5 (cmH2O/L/s) 3.58 ± 1.03 (37) vs 3.92 ± 1.2 (37) → t(72) -1.307770739, p 0.1951114022, Welch t -1.307770739, p 0.1952066402 · printed 0.193
T1 r42 R20 (cmH2O/L/s) 2.78 ± 0.75 (37) vs 3.01 ± 0.91 (37) → t(72) -1.186390295, p 0.2393683267, Welch t -1.186390295, p 0.2395100478 · printed 0.245
T1 r44 Fres (Hz) 13.31 ± 3.01 (37) vs 15.03 ± 3.4 (37) → t(72) -2.304007696, p 0.02411082956, Welch t -2.304007696, p 0.02415408748 · printed 0.025
T1 r45 X5 (cmH2O/L/s) -1.36 ± 0.41 (37) vs -1.62 ± 0.58 (37) → t(72) 2.22660728, p 0.02910239291, Welch t 2.22660728, p 0.02945625334 · printed 0.011
```

</details>

<details><summary>11 · PMC12101805 · 10 checks</summary>

```text
T2 r2 displayed change contrast (596.0 − 226.0) − (729.0 − 237.0) = -122 · printed −122 (−213 to −47), 25
T2 r3 displayed change contrast (525.0 − 198.0) − (682.0 − 213.0) = -142 · printed −142 (−237 to −62), 30
T2 r4 displayed change contrast (26.6 − 12.9) − (33.6 − 14.2) = -5.7 · printed −5.7 (−10.0 to −1.6), 29
T2 r5 displayed change contrast (1.03 − 0.76) − (1.2 − 0.8) = -0.13 · printed −0.13 (−0.29 to −0.02), 33
T2 r6 displayed change contrast (25.9 − 17.8) − (28.8 − 18.3) = -2.4 · printed −2.4 (−4.4 to 0.5), 23
T2 r8 displayed change contrast (8.4 − 9.3) − (8.9 − 9.3) = -0.5 · printed 0.5 (−0.6 to 0.5), 5
T2 r9 displayed change contrast (5.4 − 5.2) − (5.4 − 5.2) = 0 · printed 0.1 (−0.3 to 0.2), 1
T2 r10 displayed change contrast (23.6 − 24.9) − (23.5 − 24.9) = 0.1 · printed 0.15 (−0.76 to 1.37), 0.6
T2 r11 displayed change contrast (90.0 − 94.0) − (91.0 − 94.0) = -1 · printed 1.1 (−1.7 to 2.2), 1
T2 r12 displayed change contrast (1.7 − 1.0) − (2.4 − 1.0) = -0.7 · printed 0.7 (−1.4 to 0.1), 28
```

</details>

<details><summary>12 · PMC12165995 · 2 checks</summary>

```text
SSI randomized 10/162 vs 6/161 → χ² 1.026229822, p 0.3110458219, Yates 0.4492914156, Fisher 0.4428412874
SSI table strata 10/162 vs 6/158 → χ² 0.9501484607, p 0.3296815108, Yates 0.4726087257, Fisher 0.4432974155
```

</details>

<details><summary>14 · PMC11319030 · 30 checks</summary>

```text
T1 r1 c1 unadjusted arm mean CI [6.415718547, 7.984281453] · printed (7.21–7.31)
T1 r1 c3 unadjusted arm mean CI [6.876996518, 8.363003482] · printed (7.60–7.64)
T1 r3 c1 unadjusted arm mean CI [125.5309249, 133.8690751] · printed (129.46–130.28)
T1 r3 c3 unadjusted arm mean CI [122.2832571, 131.1167429] · printed (126.35–127.14)
T1 r4 c1 unadjusted arm mean CI [26.42798607, 32.37201393] · printed (29.18–29.37)
T1 r4 c3 unadjusted arm mean CI [25.01520636, 31.78479364] · printed (28.31–28.48)
T1 r5 c1 unadjusted arm mean CI [1.965718547, 3.534281453] · printed (2.74–2.75)
T1 r5 c3 unadjusted arm mean CI [1.380830432, 2.619169568] · printed (2.04–2.05)
T1 r6 c1 unadjusted arm mean CI [0.8165813021, 1.683418698] · printed (1.24–1.25)
T1 r6 c3 unadjusted arm mean CI [0.9872202877, 1.812779712] · printed (1.39–1.4)
T1 r7 c1 unadjusted arm mean CI [22.06373694, 27.63626306] · printed (24.77–24.93)
T1 r7 c3 unadjusted arm mean CI [22.84321929, 28.83678071] · printed (25.76–25.72)
T1 r8 c1 unadjusted arm mean CI [31.86823967, 48.13176033] · printed (39.87–40.12)
T1 r8 c3 unadjusted arm mean CI [31.54146692, 45.65853308] · printed (38.49–38.73)
T1 r9 c1 unadjusted arm mean CI [27.11536548, 37.10463452] · printed (32.01–32.21)
T1 r9 c3 unadjusted arm mean CI [26.33558925, 35.66441075] · printed (30.9–31.09)
T1 r10 c1 unadjusted arm mean CI [18.38830432, 30.77169568] · printed (24.51–24.66)
T1 r10 c3 unadjusted arm mean CI [17.86063649, 30.73936351] · printed (24.25–24.40)
T1 r11 c1 unadjusted arm mean CI [26.44335155, 42.37664845] · printed (34.30–34.51)
T1 r11 c3 unadjusted arm mean CI [24.63507706, 39.16492294] · printed (3.84–31.93)
T1 r12 c1 unadjusted arm mean CI [2.913437593, 3.466562407] · printed (3.18–3.20)
T1 r12 c3 unadjusted arm mean CI [3.246581302, 4.113418698] · printed (3.67-3.69)
T1 r13 c1 unadjusted arm mean CI [9.892108403, 11.0478916] · printed (10.44–10.5)
T1 r13 c3 unadjusted arm mean CI [10.09891347, 11.46108653] · printed (10.75-10.82)
T1 r14 c1 unadjusted arm mean CI [4.978325708, 5.861674292] · printed (5.41–5.44)
T1 r14 c3 unadjusted arm mean CI [5.221763301, 6.658236699] · printed (5.92-5.96)
T1 r15 c1 unadjusted arm mean CI [4.971213323, 8.768786677] · printed (6.85–6.89)
T1 r15 c3 unadjusted arm mean CI [3.684491794, 4.815508206] · printed (4.23–4.26)
T1 r16 c1 unadjusted arm mean CI [3.756548978, 6.563451022] · printed (5.15–5.18)
T1 r16 c3 unadjusted arm mean CI [2.425769765, 3.474230235] · printed (2.94–2.95)
```

</details>

<details><summary>17 · PMC9145163 · 4 checks</summary>

```text
90 d 11/19 vs 9/20 → χ² 0.6484695291, p 0.4206603948, Yates 0.6278117988, Fisher 0.5272539842
1 y 15/19 vs 12/20 → χ² 1.642105263, p 0.2000368622, Yates 0.3501037287, Fisher 0.3008447825
Ratio 1.74 [0.81, 3.75] → log-Wald diagnostic p 0.1565458882
Ratio 1.15 [0.49, 2.67] → log-Wald diagnostic p 0.7465909911
```

</details>

<details><summary>18 · PMC9903939 · 47 checks</summary>

```text
T3 r3 Black 124/239 vs 82/213 → χ² 8.135099355, p 0.004341646827, Yates 0.005822556661, Fisher 0.004613037242 · printed 0.004
T3 r4 White 139/237 vs 108/245 → χ² 10.23306758, p 0.001379450558, Yates 0.001884994004, Fisher 0.001451259832 · printed 0.001
T3 r5 Hispanic 255/460 vs 200/455 → χ² 12.05617186, p 0.000516211879, Yates 0.0006590288325, Fisher 0.0005820262814 · printed 0.0005
T3 r6 Other 8/22 vs 4/22 → χ² 1.833333333, p 0.1757343356, Yates 0.3098652594, Fisher 0.3101545631 · printed 0.31
T3 r8 Black 55/123 vs 63/141 → χ² 3.180880403e-05, p 0.9955000112, Yates 1, Fisher 1 · printed 1.00
T3 r9 White 44/63 vs 27/72 → χ² 14.09556951, p 0.0001737525638, Yates 0.0003414206782, Fisher 0.0002591406871 · printed 0.0002
T3 r10 Hispanic 69/138 vs 44/104 → χ² 1.40985008, p 0.2350812824, Yates 0.2904050398, Fisher 0.2445305783 · printed 0.24
T3 r11 Other 2/8 vs 1/5 → χ² 0.04333333333, p 0.8350988867, Yates 1, Fisher 1 · printed 1.00
T3 r13 Black 68/134 vs 60/119 → χ² 0.002681362097, p 0.9587025015, Yates 1, Fisher 1 · printed 0.96
T3 r14 White 62/113 vs 51/118 → χ² 3.133530958, p 0.07669745507, Yates 0.1013119713, Fisher 0.0876171404 · printed 0.08
T3 r15 Hispanic 35/65 vs 26/69 → χ² 3.526676866, p 0.06038870978, Yates 0.088306973, Fisher 0.08241446033 · printed 0.06
T3 r16 Other 2/5 vs 1/7 → χ² 1.028571429, p 0.3104944343, Yates 0.7353166906, Fisher 0.5227272727 · printed 0.52
T3 r18 Black 132/203 vs 77/195 → χ² 26.0112202, p 3.394388801e-07, Yates 5.741315737e-07, Fisher 4.532830855e-07 · printed < 0.0001
T3 r19 White 33/61 vs 30/55 → χ² 0.002329869326, p 0.9615020833, Yates 1, Fisher 1 · printed 0.96
T3 r20 Hispanic 20/36 vs 12/40 → χ² 5.076262626, p 0.02425560027, Yates 0.04334152639, Fisher 0.03602894757 · printed 0.02
T3 r21 Other 4/9 vs 2/10 → χ² 1.30997151, p 0.2523998137, Yates 0.5154941021, Fisher 0.3498452012 · printed 0.35
T3 r29 MSM, MSM/HET 193/376 vs 137/359 → χ² 12.87227476, p 0.0003334860023, Yates 0.0004420493463, Fisher 0.0003685225918 · printed 0.0003
T3 r30 IDU (IDU or HET/IDU) 120/198 vs 80/174 → χ² 7.973171976, p 0.00474756743, Yates 0.006538597091, Fisher 0.005023697547 · printed 0.005
T3 r31 MSM/IDU or MSM/HET/IDU 19/37 vs 20/54 → χ² 1.83700367, p 0.1753025418, Yates 0.2543965302, Fisher 0.200558573 · printed 0.18
T3 r32 HET 117/213 vs 91/223 → χ² 8.709434326, p 0.003165674239, Yates 0.004300075869, Fisher 0.003969000063 · printed 0.003
T3 r33 Other (Peri/NIR/Other) 77/134 vs 66/125 → χ² 0.568581852, p 0.4508230015, Yates 0.5293402972, Fisher 0.4564972473 · printed 0.45
T3 r35 MSM, MSM/HET 45/94 vs 34/100 → χ² 3.862816942, p 0.0493673775, Yates 0.0688800955, Fisher 0.05786853268 · printed 0.05
T3 r36 IDU (IDU or HET/IDU) 52/95 vs 42/83 → χ² 0.3038409919, p 0.5814844236, Yates 0.6886175131, Fisher 0.6521994586 · printed 0.58
T3 r37 MSM/IDU or MSM/HET/IDU 5/8 vs 5/14 → χ² 1.473214286, p 0.2248392358, Yates 0.4420625693, Fisher 0.3777089783 · printed 0.34
T3 r38 HET 43/97 vs 38/93 → χ² 0.233709344, p 0.6287869424, Yates 0.7363389264, Fisher 0.661640061 · printed 0.63
T3 r39 Other (Peri/NIR/Other) 25/38 vs 16/32 → χ² 1.78478155, p 0.1815632741, Yates 0.2746470829, Fisher 0.2266217103 · printed 0.18
T3 r41 MSM, MSM/HET 68/133 vs 53/129 → χ² 2.657210819, p 0.1030813484, Yates 0.1320263878, Fisher 0.1089008836 · printed 0.10
T3 r42 IDU (IDU or HET/IDU) 21/34 vs 14/40 → χ² 5.281568627, p 0.02155232242, Yates 0.03896450549, Fisher 0.03492498609 · printed 0.02
T3 r43 MSM/IDU or MSM/HET/IDU 6/14 vs 8/18 → χ² 0.008062484253, p 0.9284530322, Yates 1, Fisher 1 · printed 0.93
T3 r44 HET 25/47 vs 19/43 → χ² 0.7288001674, p 0.3932723776, Yates 0.5204714963, Fisher 0.4081554805 · printed 0.39
T3 r45 Other (Peri/NIR/Other) 47/89 vs 44/83 → χ² 0.0007107493232, p 0.9787310111, Yates 1, Fisher 1 · printed 0.98
T3 r47 MSM, MSM/HET 80/149 vs 50/130 → χ² 6.471262156, p 0.01096326444, Yates 0.01536867236, Fisher 0.01182525742 · printed 0.01
T3 r48 IDU (IDU or HET/IDU) 47/69 vs 24/51 → χ² 5.382003383, p 0.0203455019, Yates 0.03300132332, Fisher 0.02481725631 · printed 0.02
T3 r49 MSM/IDU or MSM/HET/IDU 8/15 vs 7/22 → χ² 1.712736455, p 0.190630714, Yates 0.3331881131, Fisher 0.3070219395 · printed 0.19
T3 r50 HET 49/69 vs 34/87 → χ² 15.76157193, p 7.184710894e-05, Yates 0.0001397854764, Fisher 9.574684579e-05 · printed 0.0001
T3 r51 Other (Peri/NIR/Other) 5/7 vs 6/10 → χ² 0.2354978355, p 0.627476895, Yates 1, Fisher 1 · printed 0.63
T3 r53 All Sites 96/180 vs 74/184 → χ² 6.288398239, p 0.01215308326, Yates 0.01627878471, Fisher 0.01556520589 · printed 0.01
T3 r54 Connecticut 21/57 vs 25/54 → χ² 1.021337206, p 0.31220203, Yates 0.4134333357, Fisher 0.3403058296 · printed 0.31
T3 r55 Massachusetts 31/54 vs 22/52 → χ² 2.415954416, p 0.1201047496, Yates 0.1738165336, Fisher 0.1735501901 · printed 0.12
T3 r56 Philadelphia 44/69 vs 27/78 → χ² 12.46084769, p 0.0004155713058, Yates 0.0007664646488, Fisher 0.0005119692825 · printed 0.0004
T3 r58 All Sites 37/76 vs 38/84 → χ² 0.1902796206, p 0.6626839936, Yates 0.7813282496, Fisher 0.7513638533 · printed 0.66
T3 r59 Connecticut 9/26 vs 15/34 → χ² 0.5542986425, p 0.4565665712, Yates 0.6322124858, Fisher 0.5960445965 · printed 0.46
T3 r60 Massachusetts 12/23 vs 13/26 → χ² 0.02307971014, p 0.879249972, Yates 1, Fisher 1 · printed 0.88
T3 r61 Philadelphia 16/27 vs 10/24 → χ² 1.573589744, p 0.2096864608, Yates 0.3301398099, Fisher 0.2668312113 · printed 0.21
Re-engaged, site sums 526/958 vs 394/935 → χ² 30.87492627, p 2.752045324e-08, Yates 3.577513023e-08, Fisher 3.280558968e-08
Re-engaged, prose 525/958 vs 394/935 → χ² 30.37395085, p 3.562805832e-08, Yates 4.622130858e-08, Fisher 4.258471264e-08
Retained 490/958 vs 435/935 → χ² 4.049268668, p 0.04419048525, Yates 0.04926439283, Fisher 0.04799524406
```

</details>

<details><summary>20 · PMC13899986 · 21 checks</summary>

```text
T1 r1 Age (years), mean ± SD 43.66 ± 14.91 (117) vs 43.14 ± 15.76 (117) → t(232) 0.2592571679, p 0.7956667211, Welch t 0.2592571679, p 0.7956674259 · printed 0.1
T1 r2 Female gender, n (%) 54/117 vs 62/117 → χ² 1.094097019, p 0.2955652214, Yates 0.3600645681, Fisher 0.3600977387 · printed 0.29
T1 r3 Weight (kg), mean ± SD 58.1 ± 11.61 (117) vs 57.6 ± 12.646 (117) → t(232) 0.3150380293, p 0.7530159486, Welch t 0.3150380293, p 0.7530180061 · printed 0.75
T1 r4 Hemoglobin (gm/dL) 10.16 ± 1.421 (117) vs 10.33 ± 1.681 (117) → t(232) -0.8354007713, p 0.4043515902, Welch t -0.8354007713, p 0.4043753841 · printed 0.39
T1 r13 Unspecified 2/117 vs 4/117 → χ² 0.6842105263, p 0.4081406042, Yates 0.6791779902, Fisher 0.6834237599
T1 r15 Diabetes mellitus 38/117 vs 36/117 → χ² 0.07905405405, p 0.7785834433, Yates 0.8881995654, Fisher 0.8882647049
T1 r16 Hypertension 40/117 vs 38/117 → χ² 0.07692307692, p 0.781511295, Yates 0.8897069355, Fisher 0.8897662792
T1 r17 Coronary artery disease 10/117 vs 11/117 → χ² 0.0523138833, p 0.8190847736, Yates 1, Fisher 1
T1 r18 No comorbidities 59/117 vs 64/117 → χ² 0.4284772577, p 0.5127370821, Yates 0.6005112891, Fisher 0.6006106172
T1 r20 Heart rate (bpm), mean ± SD 116.5 ± 8.3 (117) vs 114.5 ± 10.0 (117) → t(232) 1.664642424, p 0.09733403385, Welch t 1.664642424, p 0.09737982135 · printed 0.1
T1 r21 MAP (mm Hg) 59.6 ± 4.6 (117) vs 60.1 ± 5.2 (117) → t(232) -0.7790035128, p 0.4367715065, Welch t -0.7790035128, p 0.43678331 · printed 0.44
T1 r22 Serum lactate (mmol/L) 2.71 ± 0.794 (117) vs 2.41 ± 1.035 (117) → t(232) 2.487583473, p 0.01356520029, Welch t 2.487583473, p 0.0136129226 · printed 0.014
T1 r23 SOFA score, mean ± SD 7.47 ± 1.91 (117) vs 6.7 ± 1.52 (117) → t(232) 3.412048409, p 0.000760585921, Welch t 3.412048409, p 0.0007667373344 · printed 0.001
T1 r24 Noradrenaline (μ/kg/min) 0.15 ± 0.06 (117) vs 0.13 ± 0.07 (117) → t(232) 2.346461667, p 0.01979512373, Welch t 2.346461667, p 0.01981497041 · printed 0.014
T1 r26 <40% 13/117 vs 13/117 → χ² 0, p 1, Yates 1, Fisher 1
T1 r27 41–49% 52/117 vs 42/117 → χ² 1.778115502, p 0.1823809024, Yates 0.2300950782, Fisher 0.2300160394
T1 r28 ≥50% 52/117 vs 61/117 → χ² 1.386235647, p 0.2390418388, Yates 0.2953004714, Fisher 0.2952893674
T3 r1 14-day mortality, n (%) 28/117 vs 36/117 → χ² 1.376470588, p 0.2407032505, Yates 0.3046196986, Fisher 0.3046128238 · printed 0.38
T3 r6 New-onset atrial fibrillation 1/117 vs 0/117 → χ² 1.004291845, p 0.3162742307, Yates 1, Fisher 1 · printed 0.50
Sepsis source (inferred) [[68, 15, 7, 6, 4, 2, 13, 2], [74, 6, 3, 7, 1, 3, 19, 4]] → Pearson χ²(7) 9.579253727, p 0.2136964974
Ratio 1.4 [0.85, 2.31] → log-Wald diagnostic p 0.1870838604
```

</details>

<details><summary>22 · PMC10533958 · 18 checks</summary>

```text
T1 r4 Age, years, mean.ß...ßSDb 38.4 ± 16.24 (20) vs 42.62 ± 13.67 (21) → t(39) -0.9018064641, p 0.3726955693, Welch t -0.8979658604, p 0.3749789036 · printed 0.373
T1 r5 Height, cm, mean.ß...ßSDb 166.4 ± 9.04 (20) vs 163.71 ± 8.48 (21) → t(39) 0.9831392121, p 0.33159901, Welch t 0.981569797, p 0.3324399516 · printed 0.333
T1 r6 Weight, kg, mean.ß...ßSDb 77.35 ± 13.35 (20) vs 71.9 ± 15.32 (21) → t(39) 1.211848804, p 0.2328614679, Welch t 1.216002077, p 0.2313484036 · printed 0.233
T1 r7 BMI, kg.m-2, mean.ß...ßSDb 26.68 ± 4.69 (20) vs 27.79 ± 5.43 (21) → t(39) -0.698938187, p 0.4887381628, Welch t -0.7014860045, p 0.4872029831 · printed 0.488
T1 r10 PaCO2, mean.ß...ßSDb 34.71 ± 2.9 (20) vs 36.94 ± 3.73 (21) → t(39) -2.129653912, p 0.03956656461, Welch t -2.142825548, p 0.03867604607 · printed 0.039
T2 r2 Schwannoma (n)a 6/20 vs 2/21 → χ² 2.73481241, p 0.09818302982, Yates 0.2078409466, Fisher 0.130013691 · printed 0.130
T2 r3 Meningioma (n)b 6/20 vs 6/21 → χ² 0.01009852217, p 0.9199542073, Yates 1, Fisher 1 · printed 0.920
T2 r4 Glial tumor (n)a 3/20 vs 6/21 → χ² 1.101264881, p 0.2939886833, Yates 0.5015889854, Fisher 0.4537295269 · printed 0.454
T2 r5 Epidermoid tumor (n)a 2/20 vs 1/21 → χ² 0.4144527987, p 0.5197180491, Yates 0.9649888209, Fisher 0.6060037523 · printed 0.606
T2 r6 Cavernoma (n)a 1/20 vs 2/21 → χ² 0.3091269841, p 0.5782163974, Yates 1, Fisher 1 · printed 1.00
T2 r7 Glomus jugulare tumor (n)a 1/20 vs 0/21 → χ² 1.07625, p 0.2995379738, Yates 0.9802937861, Fisher 0.487804878 · printed 0.488
T2 r8 Hemangioma (n)a 0/20 vs 1/21 → χ² 0.9761904762, p 0.3231411294, Yates 1, Fisher 1 · printed 1.00
T2 r9 Neurofibroma (n)a 1/20 vs 0/21 → χ² 1.07625, p 0.2995379738, Yates 0.9802937861, Fisher 0.487804878 · printed 0.488
T2 r10 Metastasis (n)a 0/20 vs 2/21 → χ² 2.002442002, p 0.1570460156, Yates 0.4902885971, Fisher 0.487804878 · printed 0.454
T2 r11 Ependymoma (n)a 0/20 vs 1/21 → χ² 0.9761904762, p 0.3231411294, Yates 1, Fisher 1 · printed 0.488
Critical rSO₂ 6/20 vs 6/21 → χ² 0.01009852217, p 0.9199542073, Yates 1, Fisher 1
Ephedrine 4/20 vs 4/21 → χ² 0.005916305916, p 0.9386891545, Yates 1, Fisher 1
ASA [[11, 7, 2], [14, 6, 1]] → Pearson χ²(2) 0.7463101343, p 0.6885584518
```

</details>

<details><summary>24 · PMC7801792 · 28 checks</summary>

```text
T3 r2 153/465 vs 130/461 → RR 1.166799007 [0.9599887166, 1.418162422] · printed 1.17 0.96–1.42
T3 r3 126/465 vs 111/461 → RR 1.125370532 [0.9029229634, 1.402621137] · printed 1.13 0.90–1.40
T3 r4 112/465 vs 94/461 → RR 1.181239991 [0.927325882, 1.504679146] · printed 1.18 0.93–1.51
T3 r5 110/465 vs 88/460 → RR 1.23655914 [0.9640701278, 1.586065642] · printed 1.24 0.96–1.59
T3 r7 27/153 vs 19/130 → RR 1.207430341 [0.7048027473, 2.068505029] · printed 1.21 0.71–2.07
T3 r8 14/126 vs 17/111 → RR 0.7254901961 [0.3750664564, 1.403314041] · printed 0.73 0.38–1.40
T3 r10 207/465 vs 187/461 → RR 1.097429705 [0.9445468278, 1.275057966] · printed 1.10 0.95–1.28
T3 r11 175/465 vs 161/461 → RR 1.077606358 [0.9082933657, 1.278480618] · printed 1.08 0.91–1.28
T3 r12 152/465 vs 139/461 → RR 1.084118512 [0.8960152035, 1.311710943] · printed 1.08 0.90–1.31
T3 r13 149/465 vs 132/460 → RR 1.116650375 [0.9182393266, 1.357933627] · printed 1.12 0.92–1.36
T3 r15 271/467 vs 240/466 → RR 1.126748751 [1.002240926, 1.266724113] · printed 1.13 1.00–1.27
T3 r16 234/467 vs 211/466 → RR 1.106629997 [0.9671377824, 1.266241452] · printed 1.11 0.97–1.27
T3 r17 208/467 vs 186/466 → RR 1.115884967 [0.9599645727, 1.29713043] · printed 1.12 0.96–1.30
T3 r18 202/467 vs 178/466 → RR 1.132401415 [0.9694806328, 1.32270096] · printed 1.13 0.97–1.32
T4 r2 148/452 vs 135/471 → RR 1.142379548 [0.9406385149, 1.387388471] · printed 1.14 0.94–1.39
T4 r3 123/452 vs 114/471 → RR 1.124301351 [0.9025323444, 1.400563132] · printed 1.12 0.90–1.40
T4 r4 109/452 vs 97/471 → RR 1.170946994 [0.9199696921, 1.490393514] · printed 1.17 0.92–1.49
T4 r5 107/452 vs 91/470 → RR 1.222649032 [0.9542233223, 1.566583651] · printed 1.22 0.95–1.57
T4 r7 25/148 vs 21/135 → RR 1.085907336 [0.6384036249, 1.84709907] · printed 1.09 0.64–1.85
T4 r8 14/123 vs 17/114 → RR 0.7632711621 [0.3945486205, 1.476580671] · printed 0.76 0.40–1.48
T5 r2 143/371 vs 112/343 → RR 1.180424528 [0.9673993846, 1.440358645] · printed 1.18 0.97–1.44
T5 r3 119/371 vs 96/343 → RR 1.146029874 [0.9148847872, 1.435573627] · printed 1.15 0.92–1.44
T5 r4 106/371 vs 81/343 → RR 1.209876543 [0.9429860324, 1.552304275] · printed 1.21 0.94–1.55
T5 r5 104/371 vs 76/343 → RR 1.265143992 [0.978651294, 1.635505241] · printed 1.27 0.98–1.64
T5 r7 24/143 vs 16/112 → RR 1.174825175 [0.6563185433, 2.102963882] · printed 1.18 0.66–2.10
T5 r8 13/119 vs 15/96 → RR 0.6991596639 [0.3498714546, 1.397153809] · printed 0.70 0.35–1.40
T5 r10 121/435 vs 99/413 → RR 1.160408685 [0.92295266, 1.458957077] · printed 1.09 0.96–1.25
Abstract fresh live birth 110/465 vs 88/461 → RR 1.239247312
```

</details>

<details><summary>25 · PMC11609989 · 51 checks</summary>

```text
T1 r1 Age 29.5 ± 4.1 (105) vs 29.8 ± 3.9 (105) → t(208) -0.5432568867, p 0.5875346596, Welch t -0.5432568867, p 0.5875361109 · printed 0.528
T1 r2 Gestational age 38.5 ± 1.0 (105) vs 38.4 ± 1.0 (105) → t(208) 0.7245688373, p 0.4695308303, Welch t 0.7245688373, p 0.4695308303 · printed 0.541
T1 r5 Malay 74/105 vs 65/105 → χ² 1.723578883, p 0.1892330152, Yates 0.2432188297, Fisher 0.2431288577
T1 r6 Chinese 19/105 vs 29/105 → χ² 2.700617284, p 0.1003094025, Yates 0.1391349841, Fisher 0.1386487737
T1 r7 Indian 8/105 vs 10/105 → χ² 0.2430555556, p 0.6220078896, Yates 0.8052926314, Fisher 0.8060518704
T1 r8 Other a 4/105 vs 1/105 → χ² 1.843902439, p 0.1744942455, Yates 0.3653228271, Fisher 0.3689757992
T1 r10 Degree and post graduate 59/105 vs 62/105 → χ² 0.1755037608, p 0.6752660563, Yates 0.7800239733, Fisher 0.7801131472
T1 r11 Diploma 28/105 vs 29/105 → χ² 0.02407980736, p 0.8766820187, Yates 1, Fisher 1
T1 r12 Up to secondary school 18/105 vs 14/105 → χ² 0.5898876404, p 0.4424625707, Yates 0.5645941785, Fisher 0.5651257175
T1 r14 Paid employment 81/105 vs 87/105 → χ² 1.071428571, p 0.3006229882, Yates 0.3883673585, Fisher 0.3885525783 · printed 0.301
T1 r15 Housemaker and student 24/105 vs 18/105 → χ² 1.071428571, p 0.3006229882, Yates 0.3883673585, Fisher 0.3885525783 · printed 0.301
T1 r17 Non‐reassuring fetal status 35/105 vs 44/105 → χ² 1.643637066, p 0.1998271777, Yates 0.2544551724, Fisher 0.2543922854
T1 r18 Prolonged pregnancy 28/105 vs 28/105 → χ² 0, p 1, Yates 1, Fisher 1
T1 r19 Diabetes in pregnancy 29/105 vs 24/105 → χ² 0.630933782, p 0.4270130033, Yates 0.5251344959, Fisher 0.5253756549
T1 r20 Other b 13/105 vs 9/105 → χ² 0.8123791103, p 0.3674177996, Yates 0.4990466328, Fisher 0.499856094
T2 r1 Amniotomy‐to‐delivery interval (h) 8.7 ± 3.4 (105) vs 8.4 ± 3.7 (105) → t(208) 0.6117658259, p 0.5413607997, Welch t 0.6117658259, p 0.5413655499 · printed 0.442
T2 r2 Oxytocin‐to‐delivery interval (h) 8.1 ± 3.4 (105) vs 7.9 ± 3.7 (105) → t(208) 0.4078438839, p 0.6838077763, Welch t 0.4078438839, p 0.6838107592 · printed 0.723
T2 r9  8.2 ± 1.9 (105) vs 8.0 ± 1.9 (105) → t(208) 0.7627040393, p 0.4465040121, Welch t 0.7627040393, p 0.4465040121 · printed 0.330
T3 r2 Amniotomy to oxytocin ≤60 min 20/105 vs 14/105 → χ² 1.263368984, p 0.26101435, Yates 0.3489313859, Fisher 0.3490781866 · printed 0.261
T3 r3 Amniotomy to first vaginal examination … 5.9 ± 2.3 (105) vs 3.6 ± 1.0 (105) → t(208) 9.397171715, p 1.042245805e-17, Welch t 9.397171715, p 1.312142209e-16 · printed <0.001
T3 r14 Uterine tachysystole b 1/105 vs 1/105 → χ² 0, p 1, Yates 1, Fisher 1 · printed >0.99
T3 r15 Epidural analgesia 61/105 vs 57/105 → χ² 0.3095062638, p 0.5779833197, Yates 0.6764958098, Fisher 0.6766066229 · printed 0.578
T3 r17 Spontaneous vaginal 56/105 vs 39/105 → χ² 5.555148741, p 0.0184264072, Yates 0.0265348617, Fisher 0.02629186566 · printed 0.018
T3 r18 Cesarean 43/105 vs 50/105 → χ² 0.9456851392, p 0.3308200453, Yates 0.4045401976, Fisher 0.4046070724 · printed 0.331
T3 r19 Instrumental vaginal 6/105 vs 16/105 → χ² 5.077369439, p 0.02424012024, Yates 0.04256313567, Fisher 0.04055868311 · printed 0.024 e
T3 r27 Blood loss ≥500 mL 26/105 vs 22/105 → χ² 0.4320987654, p 0.510960909, Yates 0.6220078896, Fisher 0.6223035175 · printed 0.511
T3 r28 Blood loss ≥1000 mL 2/105 vs 1/105 → χ² 0.3381642512, p 0.5608907723, Yates 1, Fisher 1 · printed >0.99
T3 r30 Fever f 10/105 vs 8/105 → χ² 0.2430555556, p 0.6220078896, Yates 0.8052926314, Fisher 0.8060518704 · printed 0.622
T3 r32 Birthweight (kg) 2.97 ± 0.37 (105) vs 2.94 ± 0.4 (105) → t(208) 0.5641710611, p 0.5732455444, Welch t 0.5641710611, p 0.5732492209 · printed 0.604
T3 r37 <7 at 4 min 1/105 vs 1/105 → χ² 0, p 1, Yates 1, Fisher 1 · printed >0.99
T3 r39 <7.0 0/105 vs 1/105 → χ² 1.004784689, p 0.3161555163, Yates 1, Fisher 1 · printed >0.99
T3 r41 < −12 mmol/L 0/105 vs 1/105 → χ² 1.004784689, p 0.3161555163, Yates 1, Fisher 1 · printed >0.99
T3 r43 Intensive care 4/105 vs 5/105 → χ² 0.1160862355, p 0.7333186709, Yates 1, Fisher 1
T3 r44 Special care nursery 25/105 vs 21/105 → χ² 0.4453870626, p 0.5045337445, Yates 0.6167019786, Fisher 0.6170179832
CTG instrumental 4/6 vs 14/16 → χ² 1.273148148, p 0.2591769192, Yates 0.6116269951, Fisher 0.2918660287
Delivery [[56, 43, 6], [39, 50, 16]] → Pearson χ²(2) 8.114441529, p 0.01729702488
CTG [[65, 32, 8], [64, 30, 11]] → Pearson χ²(2) 0.5459522775, p 0.7611109485
Ethnicity [[74, 19, 8, 4], [65, 29, 10, 1]] → Pearson χ²(3) 4.688289369, p 0.1960977351
Education [[59, 28, 18], [62, 29, 14]] → Pearson χ²(2) 0.5919240249, p 0.7438156832
Induction [[35, 28, 29, 13], [44, 28, 24, 9]] → Pearson χ²(3) 2.224287296, p 0.527180388
T3 r2 RR 1.428571429, log-Wald CI [0.7630320822, 2.674614048] · printed 1.42 (0.76 to 2.68)
T3 r14 RR 1, log-Wald CI [0.06338189606, 15.77737591] · printed 1.00 (0.06 to 15.78)
T3 r15 RR 1.070175439, log-Wald CI [0.842536193, 1.359319017] · printed 1.07 (0.84 to 1.36)
T3 r17 RR 1.435897436, log-Wald CI [1.056875499, 1.9508461] · printed 1.44 (1.06 to 1.95) c
T3 r18 RR 0.86, log-Wald CI [0.6339575051, 1.16663971] · printed 0.86 (0.63 to 1.17) d
T3 r19 RR 0.375, log-Wald CI [0.1527042647, 0.92089766] · printed 0.38 (0.15 to 0.92) e
T3 r24 RR 0.7619047619, log-Wald CI [0.420098606, 1.38181574] · printed 0.76 (0.42 to 14.900)
T3 r27 RR 1.181818182, log-Wald CI [0.7173906136, 1.946908962] · printed 1.18 (0.72 to 1.95)
T3 r28 RR 2, log-Wald CI [0.1841473562, 21.72173461] · printed 2.0 (0.19 to 21.7)
T3 r30 RR 1.25, log-Wald CI [0.513591614, 3.042300453] · printed 1.25 (0.51 to 3.24)
T3 r37 RR 1, log-Wald CI [0.06338189606, 15.77737591] · printed 1.0 (0.06 to 16.78)
```

</details>

<details><summary>26 · PMC6510910 · 24 checks</summary>

```text
T2 r4 Inconsistent condom usea (n/N, %) 60/287 vs 93/321 vs 57/314 → χ² 11.39250372, p 0.003358530136
T2 r4 Inconsistent condom usea (n/N, %) 87/262 vs 95/295 vs 82/299 → χ² 2.579854849, p 0.2752907617
T2 r7 Inconsistent condom useb (n/N, %) 129/286 vs 146/313 vs 153/310 → χ² 1.115400191, p 0.5725243019
T2 r7 Inconsistent condom useb (n/N, %) 124/261 vs 155/297 vs 156/300 → χ² 1.529000065, p 0.4655666409
T3 r4 Received/collected HIV self-testb 260/262 vs 283/297 → χ² 7.813434599, p 0.005185924907
T3 r5 Gave an HIV self-test to othersc 4/262 vs 1/297 → χ² 2.223802794, p 0.1358979624
T3 r6 Tested for HIVd 261/262 vs 288/297 vs 263/302 → χ² 47.03311758, p 6.121928938e-11
T3 r9 Always used a condom with clients when … 203/262 vs 226/297 vs 225/301 → χ² 0.5737122902, p 0.7506197014
T3 r10 Always/often ask client to share HIV st… 16/262 vs 17/297 vs 21/302 → χ² 0.4026338337, p 0.8176532624
T3 r12 Not depressed (PHQ-9)f 208/262 vs 214/297 vs 206/302 → χ² 9.059489529, p 0.01078342803
T3 r14 Always/often share HIV status with clie… 30/260 vs 20/296 vs 22/300 → χ² 4.804794559, p 0.09050073746
T3 r16 Confident in HIV statusg 126/262 vs 132/297 vs 148/302 → χ² 1.383414087, p 0.5007205872
T5 r5 Inconsistent condom useb (n/N; PP) 153/608 vs 57/314 → χ² 5.787620505, p 0.0161394203
T5 r8 Inconsistent condom usec (n/N; PP) 275/599 vs 153/310 → χ² 0.9730591102, p 0.3239184289
T5 r12 Inconsistent condom useb (n/N; PP) 182/557 vs 82/299 → χ² 2.51444445, p 0.112807382
T5 r15 Inconsistent condom usec (n/N; PP) 279/558 vs 156/300 → χ² 0.3122289068, p 0.576315649
T6 r5 Inconsistent condom useb 50/239 vs 59/247 vs 46/262 → χ² 3.10885158, p 0.2113106845
T6 r5 Inconsistent condom useb 68/212 vs 60/207 vs 68/245 → χ² 1.060676744, p 0.5884058359
T6 r8 Inconsistent condom usec 115/238 vs 113/243 vs 127/258 → χ² 0.3827885972, p 0.8258069095
T6 r8 Inconsistent condom usec 105/211 vs 104/208 vs 129/245 → χ² 0.4778238459, p 0.7874842386
T6 r12 Inconsistent condom useb 7/38 vs 26/54 vs 9/38 → χ² 10.83840704, p 0.004430674176, exact 0.004914561758
T6 r12 Inconsistent condom useb 15/34 vs 26/65 vs 11/43 → χ² 3.400938768, p 0.1825977955, exact 0.1776568688
T6 r15 Inconsistent condom usec 10/38 vs 24/51 vs 19/37 → χ² 5.698792816, p 0.0578792458, exact 0.05752182417
T6 r15 Inconsistent condom usec 11/34 vs 36/66 vs 20/44 → χ² 4.471504551, p 0.1069116726, exact 0.104638418
```

</details>

<details><summary>29 · PMC6590784 · 2 checks</summary>

```text
Mf known, any AE 1421/11786 vs 1705/14229 → χ² 0.03348595748, p 0.8548045414, Yates 0.8698578103, Fisher 0.8631502197
Ratio 1.15 [0.87, 1.52] → log-Wald diagnostic p 0.3261635537
```

</details>

<details><summary>30 · PMC8949268 · 20 checks</summary>

```text
T1 r2 Male 58/92 vs 55/87 → χ² 0.0005877324143, p 0.9806586251, Yates 1, Fisher 1 · printed 0.981
T1 r3 Female 34/92 vs 32/87 → χ² 0.0005877324143, p 0.9806586251, Yates 1, Fisher 1 · printed 0.981
T1 r6 Mean ± SD 66.55 ± 10.56 (92) vs 66.89 ± 14.93 (87) → t(177) -0.1766561132, p 0.8599804862, Welch t -0.1750107625, p 0.8613010068 · printed 0.865
T1 r9 Mean ± SD 30.24 ± 6.97 (92) vs 28.99 ± 5.58 (87) → t(177) 1.319889439, p 0.1885764322, Welch t 1.328027729, p 0.185924781 · printed 0.190
T1 r12 Mean ± SD 43.8 ± 8.61 (92) vs 42.1 ± 8.86 (87) → t(177) 1.301799706, p 0.1946765428, Welch t 1.300753725, p 0.195045813 · printed 0.195
T1 r17 HAP 58/92 vs 59/87 → χ² 0.4498783831, p 0.5023927139, Yates 0.6075440386, Fisher 0.5325528229 · printed 0.502
T1 r18 VAP 34/92 vs 28/87 → χ² 0.4498783831, p 0.5023927139, Yates 0.6075440386, Fisher 0.5325528229 · printed 0.502
T1 r21 Mean ± SD 7.26 ± 0.83 (92) vs 7.25 ± 0.7 (87) → t(177) 0.08689025503, p 0.9308569643, Welch t 0.08730303044, p 0.9305305989 · printed 0.941
T1 r26 Body temperature (>38 °C), n% 30/92 vs 30/87 → χ² 0.07047421667, p 0.7906475687, Yates 0.914731209, Fisher 0.8743862209 · printed 0.791
T1 r43 Multi lobar infiltrates, n% 54/92 vs 49/87 → χ² 0.1031341126, p 0.748100508, Yates 0.8651133154, Fisher 0.7643368205 · printed 0.748
T1 r44 Pleural effusion, n% 36/92 vs 44/87 → χ² 2.369254514, p 0.123746133, Yates 0.1648804105, Fisher 0.1349254512 · printed 0.124
T2 r1 Clinical cure, n% 56/92 vs 40/87 → χ² 3.987944783, p 0.04582692965, Yates 0.06474096716, Fisher 0.05218088246 · printed 0.046
T2 r2 Development of sepsis, n% 26/92 vs 41/87 → χ² 6.795274737, p 0.009139945697, Yates 0.01419591783, Fisher 0.01316992839 · printed 0.009
T2 r3 Mortality at the end of linezolid treat… 10/92 vs 13/87 → χ² 0.6624128014, p 0.4157094238, Yates 0.5548937576, Fisher 0.5045895704 · printed 0.510
T2 r4 30-Day mortality, n% 26/92 vs 19/87 → χ² 0.9798393506, p 0.3222384711, Yates 0.4136381764, Fisher 0.3894542287 · printed 0.322
T1 r22 HAP patients required mechanical ventil… 13/58 vs 16/59 → χ² 0.3472777336, p 0.555658199, Yates 0.7075286723, Fisher 0.6693835312 · printed 0.669
T2 r19 Mean ± SD 5.82 ± 1.21 (56) vs 6.96 ± 0.97 (40) → t(94) -4.931229337, p 3.511953357e-06, Welch t -5.115290029, p 1.683486962e-06 · printed <0.001
T4 r1 OR 2.017, implied log-Wald p 0.02585638851 · printed 0.003 *
T4 r2 OR 3.037, implied log-Wald p 0.008666575043 · printed 0.008 *
T4 r3 OR 0.721, implied log-Wald p 8.950767165e-05 · printed 0.01 *
```

</details>

<details><summary>31 · PMC7896361 · 7 checks</summary>

```text
T1 r2 Children, n (%) 40/77 vs 19/44 → χ² 0.8612141686, p 0.3533991381, Yates 0.4599216278, Fisher 0.449830265 · printed 0.35
T1 r3 Gender (male), n (%) 49/77 vs 24/44 → χ² 0.9668949772, p 0.3254557853, Yates 0.4294352912, Fisher 0.3409817784 · printed 0.32
T1 r5 Eutrofic Z-score, n (%) 60/77 vs 37/44 → χ² 0.670118434, p 0.4130103186, Yates 0.5608076742, Fisher 0.4832581846 · printed 0.51
T2 r1 Distance walked, meters (%pred) 799.0 ± 213.0 (77) vs 952.0 ± 286.0 (44) → t(119) -3.346377156, p 0.001096138462, Welch t -3.092197985, p 0.002844841075 · printed 0.001
T2 r2 Heart rate at rest, bpm 93.0 ± 13.0 (77) vs 86.0 ± 13.0 (44) → t(119) 2.849270643, p 0.005165238565, Welch t 2.849270643, p 0.005435477485 · printed 0.003
T2 r4 Heart rate 2°min recovery, bpm 116.0 ± 16.0 (77) vs 112.0 ± 18.0 (44) → t(119) 1.263622311, p 0.2088355017, Welch t 1.223504121, p 0.2246768696 · printed 0.13
T2 r5 ΔHRR, beats 69.0 ± 12.0 (77) vs 79.0 ± 15.0 (44) → t(119) -4.01993191, p 0.00010250654, Welch t -3.784035073, p 0.0003095392453 · printed 0.001
```

</details>

<details><summary>32 · PMC11523604 · 12 checks</summary>

```text
T2 r2 Intervention to delivery duration (h)b 1.59 ± 1.05 (49) vs 2.93 ± 1.62 (49) → t(96) -4.858799391, p 4.592886335e-06, Welch t -4.858799391, p 5.564959588e-06 · printed < 0.001
T2 r3 Total score childbirth experience (1–4)c 3.1 ± 0.5 (48) vs 2.3 ± 0.7 (47) → t(93) 6.420302099, p 5.675754775e-09, Welch t 6.398185169, p 8.781690393e-09 · printed < 0.001
T3 r3 Baseline 7.0 ± 2.6 (49) vs 6.1 ± 2.3 (49) → t(96) 1.814876286, p 0.07266567285, Welch t 1.814876286, p 0.07271219278 · printed 0.071
T3 r8 Baseline 4.9 ± 0.9 (49) vs 4.8 ± 0.9 (49) → t(96) 0.5499719409, p 0.5836159296, Welch t 0.5499719409, p 0.5836159296 · printed 0.663
T3 r11 Second staged 17.4 ± 14.6 (46) vs 17.7 ± 14.7 (42) → t(86) -0.09596486945, p 0.923771744, Welch t -0.09593475319, p 0.9237977713 · printed 0.935
T3 r12 Third stage 6.3 ± 4.3 (49) vs 7.2 ± 4.3 (49) → t(96) -1.035993656, p 0.3028076833, Welch t -1.035993656, p 0.3028076833 · printed 0.293
T3 r14 Baseline 52.7 ± 15.2 (49) vs 51.4 ± 16.1 (49) → t(96) 0.4109912645, p 0.6819949244, Welch t 0.4109912645, p 0.6819979441 · printed 0.666
T3 r17 2 h after delivery 59.2 ± 25.6 (49) vs 71.2 ± 23.5 (49) → t(96) -2.417218646, p 0.01752804222, Welch t -2.417218646, p 0.01754207817 · printed 0.018
T3 r18 5 weeks after delivery 47.8 ± 27.1 (48) vs 85.1 ± 28.3 (47) → t(93) -6.561997754, p 2.971670243e-09, Welch t -6.558975317, p 3.052627492e-09 · printed < 0.001
T3 r19 Birth satisfaction scale- revised (BSS-… 24.9 ± 6.0 (49) vs 23.2 ± 6.3 (49) → t(96) 1.367816092, p 0.1745630813, Welch t 1.367816092, p 0.1745706512 · printed 0.189
T3 r21 Baseline 12.6 ± 1.4 (49) vs 12.4 ± 1.2 (49) → t(96) 0.7592566024, p 0.4495593873, Welch t 0.7592566024, p 0.4496028073 · printed 0.322
T3 r24 Baseline 37.3 ± 3.4 (49) vs 36.6 ± 2.5 (49) → t(96) 1.161085283, p 0.2484861862, Welch t 1.161085283, p 0.2487413203 · printed 0.243
```

</details>

<details><summary>33 · PMC9930691 · 15 checks</summary>

```text
T1 r1 Age 51.82 ± 12.07 (90) vs 50.66 ± 13.15 (85) → t(173) 0.6084066348, p 0.5437157812, Welch t 0.6069137865, p 0.5447200043 · printed 0.543
T1 r2 Gender 48/90 vs 36/85 → χ² 2.111613876, p 0.1461850765, Yates 0.1929948037, Fisher 0.1737186779 · printed -
T1 r3 Gender 42/90 vs 49/85 → χ² 2.111613876, p 0.1461850765, Yates 0.1929948037, Fisher 0.1737186779 · printed -
T1 r4 Number of Comorbidities (>3) (DM, IHD, … 43/90 vs 43/85 → χ² 0.1381545127, p 0.7101226129, Yates 0.8255427804, Fisher 0.7631174361 · printed 0.76
T1 r5 Site 51/90 vs 55/85 → χ² 1.182964983, p 0.2767532096, Yates 0.3508735993, Fisher 0.2841249871 · printed -
T1 r6 Site 20/90 vs 15/85 → χ² 0.5718954248, p 0.4495067066, Yates 0.570593078, Fisher 0.5710321919 · printed -
T1 r7 Site 19/90 vs 15/85 → χ² 0.3350968395, p 0.5626731856, Yates 0.698210405, Fisher 0.5736012157 · printed -
T1 r8 Smoking 45/90 vs 64/85 → χ² 11.90606142, p 0.000559515773, Yates 0.0009860220023, Fisher 0.000616393991 · printed 0.001
T1 r9 Duration of symptoms (day) 6.2 ± 2.72 (90) vs 6.67 ± 4.08 (85) → t(173) -0.901241747, p 0.3687127457, Welch t -0.8913345622, p 0.374224586 · printed 0.359
T2 r1 Day required for clearance of slough 2.83 ± 0.79 (90) vs 2.48 ± 0.82 (85) → t(173) 2.875692239, p 0.00453828482, Welch t 2.872615274, p 0.004585356172 · printed 0.005
T2 r2 Day required for healthy granulation 7.39 ± 1.48 (90) vs 7.05 ± 1.45 (85) → t(173) 1.533916631, p 0.1268769036, Welch t 1.534819451, p 0.1266574828 · printed 0.126
T2 r3 Duration of hospital stay 4.96 ± 1.31 (90) vs 9.33 ± 1.45 (85) → t(173) -20.94074022, p 2.632232105e-49, Welch t -20.8799355, p 1.217600345e-48 · printed 0.007
T2 r4 Patient satisfaction 60/90 vs 71/85 → χ² 6.604380128, p 0.01017282113, Yates 0.01659391104, Fisher 0.01421100311 · printed 0.226
T2 r5 Wound healing time 20.23 ± 4.45 (90) vs 28.38 ± 7.06 (85) → t(173) -9.188824779, p 1.223858667e-16, Welch t -9.07561651, p 9.290588544e-16 · printed 0.000
Satisfaction, 70 implied by truncated percent 60/90 vs 70/85 → χ² 5.630970337, p 0.01764586099, Yates 0.02781131145, Fisher 0.02402823032
```

</details>

<details><summary>35 · PMC13617206 · 5 checks</summary>

```text
T3 r3 n/nn (%) 439/618 vs 307/616 → χ² 57.98462673, p 2.641742479e-14, Yates 4.139235918e-14, Fisher 2.895087141e-14
T3 r7 n/nn (%) 396/550 vs 266/543 → χ² 60.58844344, p 7.034578045e-15, Yates 1.145512216e-14, Fisher 7.363522412e-15
T3 r11 n/nn (%) 205/292 vs 98/268 → χ² 63.6793166, p 1.4641379e-15, Yates 2.901939369e-15, Fisher 1.565872888e-15
T3 r16 n/nn (%) 344/550 vs 91/542 → χ² 238.4635695, p 8.505901574e-54, Yates 2.214020491e-53, Fisher 6.101805199e-56
T3 r20 n/nn (%) 194/292 vs 33/268 → χ² 169.8361632, p 8.034339381e-39, Yates 2.476161484e-38, Fisher 2.910346569e-41
```

</details>

<details><summary>36 · PMC5857106 · 11 checks</summary>

```text
T5 r2 Poor appetite, n (%) 93/197 vs 75/210 → χ² 5.539910496, p 0.01858753334, Yates 0.0242610435, Fisher 0.02064731749 · printed 0.012
T5 r2 Poor appetite, n (%) 30/73 vs 24/71 → χ² 0.8168242331, p 0.3661103246, Yates 0.4643919346, Fisher 0.3934428363 · printed 0.366
T5 r3 Nausea, n (%) 58/197 vs 60/210 → χ² 0.03738815546, p 0.8466769062, Yates 0.933010347, Fisher 0.9130204605 · printed 0.533
T5 r3 Nausea, n (%) 13/73 vs 14/71 → χ² 0.08619896407, p 0.7690661735, Yates 0.9361801509, Fisher 0.8326796676 · printed 0.769
T5 r4 Abdominal pain, n (%) 29/197 vs 51/210 → χ² 5.888480609, p 0.01524024408, Yates 0.02134513522, Fisher 0.01762948174 · printed < 0.001
T5 r4 Abdominal pain, n (%) 21/73 vs 13/71 → χ² 2.182268853, p 0.1396085184, Yates 0.2001899688, Fisher 0.1708720953 · printed 0.140
T5 r5 Vomiting, n (%) 15/197 vs 13/210 → χ² 0.3216193994, p 0.5706360667, Yates 0.7105062447, Fisher 0.695855259 · printed 0.536
T5 r5 Vomiting, n (%) 5/73 vs 4/71 → χ² 0.09075824812, p 0.7632154043, Yates 1, Fisher 1 · printed 0.518
T5 r6 Rash, n (%) 0/197 vs 1/210 → χ² 0.9404058175, p 0.3321734976, Yates 1, Fisher 1 · printed 0.521
T5 r7 Other, n (%) 2/197 vs 14/210 → χ² 8.596094119, p 0.003368847537, Yates 0.007434770974, Fisher 0.003782365463 · printed 0.004
T5 r7 Other, n (%) 4/73 vs 16/71 → χ² 8.754556148, p 0.003088295266, Yates 0.006571340252, Fisher 0.003549082187 · printed 0.004
```

</details>

<details><summary>37 · PMC7974321 · 15 checks</summary>

```text
T1 r10 Small for gestational age (weight <2 SD… 10/54 vs 17/54 → χ² 2.419753086, p 0.1198138142, Yates 0.1824224395, Fisher 0.1818609103 · printed 0.18
T1 r11 Gender female/male, n (%) 19/54 vs 31/54 → χ² 5.362758621, p 0.02057120836, Yates 0.03377205521, Fisher 0.03328436063 · printed 0.03
T1 r12 Infants from multiple pregnancy, n (%) 17/54 vs 17/54 → χ² 0, p 1, Yates 1, Fisher 1 · printed 1.00
T1 r13 Caesarean section, n (%) 30/54 vs 40/54 → χ² 4.060150376, p 0.04390658932, Yates 0.06975730673, Fisher 0.06908386973 · printed 0.07
T1 r14 Maternal smoking, n (%) 4/54 vs 4/54 → χ² 0, p 1, Yates 1, Fisher 1 · printed 1.00
T1 r15 Pre-eclampsia, n (%) 4/54 vs 5/54 → χ² 0.1212121212, p 0.7277235467, Yates 1, Fisher 1 · printed 1.00
T1 r16 Chorioamnionitis, n (%) 8/54 vs 14/54 → χ² 2.054968288, p 0.1517104133, Yates 0.2322446335, Fisher 0.231848193 · printed 0.23
T1 r17 Preterm premature rupture of membranes,… 13/54 vs 19/54 → χ² 1.598684211, p 0.206089777, Yates 0.2920390491, Fisher 0.2920133889 · printed 0.29
T1 r18 Maternal antibiotics, n (%) 27/54 vs 33/54 → χ² 1.35, p 0.2452781168, Yates 0.3329216081, Fisher 0.3329727564 · printed 0.33
T1 r19 Antenatal corticosteroids, n (%) 53/54 vs 53/54 → χ² 0, p 1, Yates 1, Fisher 1 · printed 1.00
T1 r20 Inclusion site—Stockholm/Linköping, n (… 35/54 vs 35/54 → χ² 0, p 1, Yates 1, Fisher 1 · printed 1.00
T1 r24 Insulin within the actual week, n (%) 9/54 vs 12/54 → χ² 0.5320197044, p 0.4657589694, Yates 0.6267796178, Fisher 0.6275505636 · printed 0.63
T1 r26 Corticosteroids within the actual week,… 4/54 vs 2/54 → χ² 0.7058823529, p 0.4008141694, Yates 0.6744240722, Fisher 0.6784839333 · printed 0.68
T1 r1 Gestational age, weeks, mean (SD) 25.5 ± 1.3 (54) vs 25.5 ± 1.3 (54) → t(106) 0, p 1, Welch t 0, p 1 · printed 0.89
T1 r7 Birth head circumference Z score, mean … -0.7 ± 0.8 (54) vs -1.0 ± 0.8 (54) → t(106) 1.948557159, p 0.05399182132, Welch t 1.948557159, p 0.05399182132 · printed 0.06
```

</details>

<details><summary>38 · PMC13895519 · 10 checks</summary>

```text
T2 r3 Modified intention-to-treat 22/25 vs 11/20 → χ² 6.1875, p 0.01286558129, Yates 0.03169244525, Fisher 0.01879025248
T2 r4 Per protocol 22/24 vs 11/17 → χ² 4.605800654, p 0.03186397095, Yates 0.08078393327, Fisher 0.0485860206
T2 r7 Modified intention-to-treat 19/25 vs 8/20 → χ² 6, p 0.01430587844, Yates 0.03208873398, Fisher 0.03070611512
T2 r8 Per protocol 19/24 vs 8/17 → χ² 4.562201733, p 0.03268502891, Yates 0.07159539599, Fisher 0.04764174359
T2 r11 Lost to follow-up (%, n) 1/25 vs 3/20 → χ² 1.660060976, p 0.1975950913, Yates 0.4464497816, Fisher 0.3087016343
T2 r12 Discontinuation of ART for any treatmen… 2/25 vs 0/20 → χ² 1.674418605, p 0.1956677425, Yates 0.5713108085, Fisher 0.4949494949
T2 r3 failure RR 0.2666666667 [0.08302404184, 0.8565122769], log-Wald p 0.0264103794
T2 r4 failure RR 0.2361111111 [0.05402967834, 1.031811747], log-Wald p 0.05506730415
T2 r7 failure RR 0.4 [0.1826330497, 0.8760736363], log-Wald p 0.02197921787
T2 r8 failure RR 0.3935185185 [0.1600734776, 0.9674108839], log-Wald p 0.04213774099
```

</details>

<details><summary>39 · PMC9545224 · 15 checks</summary>

```text
T2 c1 implied n 63/77 vs 58/69 → χ² 0.1286416446, p 0.7198446064, Yates 0.8897313251, Fisher 0.8269254032 · printed .827
T3 c1 implied n 39/76 vs 19/69 → χ² 8.521008136, p 0.003510699566, Yates 0.005971124837, Fisher 0.004050807231 · printed .0041
T4 c1 implied n 69/76 vs 57/69 → χ² 2.12566958, p 0.1448494684, Yates 0.2256753043, Fisher 0.2173262124 · printed .2173
T2 c2 implied n 65/71 vs 58/66 → χ² 0.5022755404, p 0.4785019723, Yates 0.6697693874, Fisher 0.5770323144 · printed .577
T3 c2 implied n 37/68 vs 20/64 → χ² 7.208916409, p 0.007254227787, Yates 0.01210245739, Fisher 0.008626283371 · printed .0086
T4 c2 implied n 62/71 vs 51/61 → χ² 0.3679641049, p 0.5441161021, Yates 0.7203942459, Fisher 0.6226362956 · printed .6226
T2 c3 implied n 22/23 vs 27/27 → χ² 1.197870453, p 0.273747722, Yates 0.9353846529, Fisher 0.46 · printed .460
T3 c3 implied n 17/70 vs 13/67 → χ² 0.4772145282, p 0.4896867373, Yates 0.6282664075, Fisher 0.5396243204 · printed .5396
T4 c3 implied n 21/23 vs 22/23 → χ² 0.3565891473, p 0.5504066652, Yates 1, Fisher 1 · printed 1.000
T3 c4 implied n 17/63 vs 13/62 → χ² 0.6201098625, p 0.4310064633, Yates 0.5632392129, Fisher 0.5307977451 · printed .5308
T4 c4 implied n 20/22 vs 21/22 → χ² 0.3577235772, p 0.5497732285, Yates 1, Fisher 1 · printed 1.000
T1 c1 assuming T2 denominators 6.65 ± 1.41 (77) vs 6.66 ± 1.11 (69) → t(144) -0.04723383261, p 0.9623923076, Welch t -0.04784962738, p 0.9619034522 · printed .959
T1 c2 assuming T2 denominators 6.67 ± 1.77 (71) vs 6.74 ± 1.6 (66) → t(135) -0.2422028641, p 0.8089905297, Welch t -0.2431006503, p 0.8082966909 · printed .803
T1 c3 assuming T2 denominators 6.06 ± 1.31 (23) vs 6.06 ± 1.23 (27) → t(48) 0, p 1, Welch t 0, p 1 · printed .996
T1 c4 assuming T2 denominators 6.05 ± 1.26 (21) vs 6.1 ± 1.53 (25) → t(44) -0.1194867233, p 0.9054336606, Welch t -0.1215412304, p 0.9038158834 · printed .912
```

</details>

<details><summary>42 · PMC8840549 · 4 checks</summary>

```text
T2 r8 Positive urine culture 3/56 vs 10/55 → χ² 4.413641206, p 0.03565266274, Yates 0.07096807332, Fisher 0.04244664366 · printed 0.04
T2 r16 Positive urine culture 1/56 vs 1/55 → χ² 0.000165316335, p 0.98974145, Yates 1, Fisher 1 · printed 1
IPSS day 15 27/56 vs 24/55 → χ² 0.2341472498, p 0.6284656114, Yates 0.7692002004, Fisher 0.7045309409
IPSS day 30 8/56 vs 19/55 → χ² 6.187260359, p 0.01286732369, Yates 0.02344014984, Fisher 0.01547282586
```

</details>

<details><summary>43 · PMC8371509 · 14 checks</summary>

```text
T2 r1 Feeding intolerance, n (%) 2/17 vs 4/18 vs 10/19 → χ² 7.897181033, p 0.01928186009, exact 0.02599285701 · printed 0.019
T2 r5 MODS, n (%) 6/17 vs 8/18 vs 6/19 → χ² 0.6883991987, p 0.7087874404, exact 0.729054314 · printed 0.709
T2 r6 Death, n (%) 4/17 vs 5/18 vs 5/19 → χ² 0.08448695268, p 0.9586363469, exact 1 · printed 0.856
T3 r1 Feeding intolerance 6/119 vs 11/126 vs 22/133 → χ² 9.490224179, p 0.008694087435, exact 0.01040112854 · printed 0.009
T3 r2 Nausea or vomiting 2/119 vs 3/126 vs 3/133 → χ² 0.1640762279, p 0.921236846, exact 1 · printed 0.758
T3 r3 Diarrhea 2/119 vs 2/126 vs 8/133 → χ² 5.387758209, p 0.06761813216, exact 0.08385868486 · printed 0.046
T3 r4 Abdominal pain 0/119 vs 0/126 vs 1/133 → χ² 1.846991484, p 0.3971283535, exact 1 · printed 0.238
T3 r5 Abdominal distention 1/119 vs 2/126 vs 6/133 → χ² 4.153590576, p 0.1253312198, exact 0.1614412026 · printed 0.054
T3 r6 High gastric residuals 1/119 vs 2/126 vs 2/133 → χ² 0.3131201288, p 0.8550801563, exact 1 · printed 0.653
T3 r7 IAH 0/119 vs 1/126 vs 1/133 → χ² 0.9259518477, p 0.629407786, exact 1 · printed 0.422
T3 r8 Paralytic ileus 0/119 vs 1/126 vs 1/133 → χ² 0.9259518477, p 0.629407786, exact 1 · printed 0.444
A vs C, FI 2/17 vs 10/19 → χ² 6.743034056, p 0.009411442857, Yates 0.02492036102, Fisher 0.0139537758
A vs B, FI 2/17 vs 4/18 → χ² 0.6731274885, p 0.4119633426, Yates 0.7100689807, Fisher 0.6581483033
B vs C, FI 4/18 vs 10/19 → χ² 3.634012568, p 0.05661017609, Yates 0.1170666309, Fisher 0.09109821724
```

</details>

<details><summary>44 · PMC6977765 · 35 checks</summary>

```text
T3 r2 Number of PWE seizure-free at month 4, … 24/44 vs 20/46 → χ² 1.102344983, p 0.293752054, Yates 0.4014673401, Fisher 0.3990096827
T3 r3 >50% decrease in seizure frequency, n (… 30/44 vs 32/46 → χ² 0.02008160143, p 0.8873094177, Yates 1, Fisher 1
T3 r6 Skin snip positivity, n (%) 18/43 vs 25/46 → χ² 1.387814238, p 0.2387745696, Yates 0.3341369867, Fisher 0.2907716532
T3 r8 Serum concentration of phenobarbital wi… 38/40 vs 40/40 → χ² 2.051282051, p 0.1520780808, Yates 0.4739204202, Fisher 0.4936708861
Ratio 1.652 [0.975, 2.799] → log-Wald diagnostic p 0.06205392896
T4 r1 OR 1.652 [0.975, 2.799] → log-Wald diagnostic p 0.06205392896 · printed 0.062
T4 r3 OR 0.768 [0.452, 1.306] → log-Wald diagnostic p 0.329462161 · printed 0.331
T4 r5 OR 1.256 [1.074, 1.469] → log-Wald diagnostic p 0.004333438843 · printed 0.004
T4 r6 OR 0.961 [0.903, 1.023] → log-Wald diagnostic p 0.2113789563 · printed 0.210
T4 r7 OR 0.969 [0.893, 1.052] → log-Wald diagnostic p 0.4512548307 · printed 0.458
T4 r8 OR 0.821 [0.707, 0.952] → log-Wald diagnostic p 0.009363860237 · printed 0.009
T4 r9 OR 1.134 [1.017, 1.265] → log-Wald diagnostic p 0.02388681317 · printed 0.024
T4 r10 OR 0.931 [0.826, 1.05] → log-Wald diagnostic p 0.2428121496 · printed 0.243
T4 r11 OR 0.997 [0.991, 1.004] → log-Wald diagnostic p 0.3661647357 · printed 0.416
T5 r1 OR 1.177 [0.707, 1.96] → log-Wald diagnostic p 0.5309848566 · printed 0.530
T5 r3 OR 0.938 [0.563, 1.564] → log-Wald diagnostic p 0.8060212208 · printed 0.807
T5 r5 OR 1.219 [1.046, 1.42] → log-Wald diagnostic p 0.01110282675 · printed 0.011
T5 r6 OR 0.972 [0.912, 1.036] → log-Wald diagnostic p 0.3825274214 · printed 0.385
T5 r7 OR 1.08 [0.984, 1.185] → log-Wald diagnostic p 0.10457649 · printed 0.104
T5 r8 OR 1.25 [0.437, 3.572] → log-Wald diagnostic p 0.6771618987 · printed 0.678
T5 r10 OR 0.813 [0.701, 0.943] → log-Wald diagnostic p 0.006210436669 · printed 0.006
T5 r11 OR 1.073 [1.023, 1.125] → log-Wald diagnostic p 0.003661362058 · printed 0.004
T5 r12 OR 0.92 [0.822, 1.029] → log-Wald diagnostic p 0.145603332 · printed 0.146
T5 r13 OR 1.001 [0.994, 1.008] → log-Wald diagnostic p 0.7793775838 · printed 0.783
T6 r1 OR 0.541 [0.209, 1.397] → log-Wald diagnostic p 0.2049347784 · printed 0.204
T6 r3 OR 0.728 [0.59, 0.897] → log-Wald diagnostic p 0.002974164256 · printed 0.003
T6 r4 OR 1.374 [1.004, 1.88] → log-Wald diagnostic p 0.04708889692 · printed 0.047
T6 r5 OR 0.98 [0.504, 1.906] → log-Wald diagnostic p 0.9525256623 · printed 0.953
T6 r7 OR 1.091 [0.984, 1.21] → log-Wald diagnostic p 0.09867818931 · printed 0.097
T6 r8 OR 0.936 [0.849, 1.032] → log-Wald diagnostic p 0.1841025967 · printed 0.186
T6 r9 OR 0.968 [0.929, 1.009] → log-Wald diagnostic p 0.1227512645 · printed 0.123
T6 r10 OR 0.967 [0.905, 1.032] → log-Wald diagnostic p 0.3164961197 · printed 0.311
T6 r11 OR 1.032 [1.004, 1.061] → log-Wald diagnostic p 0.02535064616 · printed 0.023
T6 r12 OR 0.935 [0.867, 1.007] → log-Wald diagnostic p 0.07841269113 · printed 0.077
T6 r13 OR 1.021 [0.842, 1.238] → log-Wald diagnostic p 0.8326213407 · printed 0.835
```

</details>

<details><summary>45 · PMC8215102 · 13 checks</summary>

```text
T1 r1 Age, mean 4.28 ± 3.3 (78) vs 4.06 ± 2.6 (78) → t(154) 0.4624849741, p 0.6443863545, Welch t 0.4624849741, p 0.6444220592 · printed 0.6
T1 r2 Male sex, n (%) 30/78 vs 44/78 → χ² 5.038892551, p 0.02478432947, Yates 0.03712301227, Fisher 0.03678336956 · printed 0.03
T1 r4 Upper respiratory tract infection, n (%) 42/78 vs 33/78 → χ² 2.08, p 0.1492401763, Yates 0.1998518418, Fisher 0.1997070302 · printed 0.2
T1 r5 Lower respiratory tract infection, n (%) 24/78 vs 37/78 → χ² 4.549439172, p 0.03292953063, Yates 0.04896813411, Fisher 0.04855417861 · printed 0.03
T1 r6 Urine tract infection, n (%) 12/78 vs 8/78 → χ² 0.9176470588, p 0.3380935371, Yates 0.4724772638, Fisher 0.4732818117
T1 r8 Penicillins n (%) 51/78 vs 42/78 → χ² 2.156682028, p 0.1419509185, Yates 0.1917598202, Fisher 0.1915789451 · printed 0.1
T1 r9 Cephalosporins, n (%) 20/78 vs 21/78 → χ² 0.03308589608, p 0.8556649018, Yates 1, Fisher 1 · printed 0.9
T1 r10 Clindamycin, n (%) 1/78 vs 0/78 → χ² 1.006451613, p 0.315754426, Yates 1, Fisher 1 · printed 1.0
T1 r11 Macrolides, n (%) 6/78 vs 15/78 → χ² 4.457142857, p 0.03475558436, Yates 0.06057054149, Fisher 0.05861155898 · printed 0.04
T1 r12 Duration of treatment with antibiotics,… 8.6 ± 2.8 (78) vs 9.2 ± 4.3 (78) → t(154) -1.032697492, p 0.3033645358, Welch t -1.032697492, p 0.3036289082 · printed 0.3
T2 r2 Antibiotic-associated diarrhea 16/75 vs 7/75 → χ² 4.159534406, p 0.04140078293, Yates 0.06984982912, Fisher 0.06817189635
T2 r4 Intravenous rehydration 0/75 vs 1/75 → χ² 1.006711409, p 0.3156919746, Yates 1, Fisher 1
T2 r2 RR 2.285714286, log-Wald CI [0.9981682634, 5.234077247] · printed 2.29 (0.89–5.88)
```

</details>

<details><summary>46 · PMC6776830 · 30 checks</summary>

```text
T2 r2 PP population (n=397) 181/202 vs 182/195 → χ² 1.76222994, p 0.1843466159, Yates 0.2509224345, Fisher 0.211435397
T2 r3 MITT population (n=422)‡ 190/212 vs 197/210 → χ² 2.431476643, p 0.1189208287, Yates 0.1667236349, Fisher 0.1572986538
T2 r5 Men PP (n=142) 64/72 vs 66/70 → χ² 1.336198616, p 0.247705464, Yates 0.3929908107, Fisher 0.3669130915
T2 r6 Women PP (n=255) 117/130 vs 116/125 → χ² 0.6337690207, p 0.4259761734, Yates 0.5666350557, Fisher 0.5062497494
T2 r7 Age <18 years PP (n=101) 48/53 vs 46/48 → χ² 1.083397851, p 0.2979386752, Yates 0.5165981936, Fisher 0.4405146111
T2 r8 Age ≥18 years PP (n=296) 133/149 vs 136/147 → χ² 0.945912846, p 0.3307618338, Yates 0.4408856971, Fisher 0.4201743781
T2 r9 Centor score 3 PP (n=194) 94/100 vs 90/94 → χ² 0.3016780759, p 0.5828323255, Yates 0.8224541202, Fisher 0.7485832887
T2 r10 Centor score 4 PP (n=203) 87/102 vs 92/101 → χ² 1.634778367, p 0.2010434052, Yates 0.2885973237, Fisher 0.2770923562
T2 r12 Bacteriological eradication at test of … 156/194 vs 165/182 → χ² 7.89558167, p 0.004955569894, Yates 0.007724093612, Fisher 0.005437586287
T2 r13 Relapse within one month (n=359) 8/179 vs 7/180 → χ² 0.07550964421, p 0.7834774414, Yates 0.991206695, Fisher 0.7991107868
T2 r14 Complication by three month follow-up (… 0/198 vs 4/189 → χ² 4.234240955, p 0.03961633423, Yates 0.1199491699, Fisher 0.05596080853
T2 r15 New tonsillitis by three month follow-u… 6/197 vs 13/189 → χ² 3.027523726, p 0.08186286663, Yates 0.1324145523, Fisher 0.1006810741
T3 r1 Five days after randomisation 142/164 vs 112/167 → χ² 17.66042463, p 2.640639849e-05, Yates 4.654455031e-05, Fisher 2.74316837e-05
T3 r3 Seven days after randomisation 122/129 vs 142/168 → χ² 7.462001661, p 0.006301489889, Yates 0.0109147472, Fisher 0.008314887992
T3 r5 Nine days after randomisation 113/126 vs 152/167 → χ² 0.1481799141, p 0.7002808007, Yates 0.8538162924, Fisher 0.6942293375
T2 r2 RD in points with continuity correction -3.729372937 [-9.708031442, 2.249285568] · printed −3.7 (−9.7 to 2.2)
T2 r3 RD in points with continuity correction -4.1868823 [-9.902538012, 1.528773412] · printed −4.2 (−9.9 to 1.5)
T2 r5 RD in points with continuity correction -5.396825397 [-15.87538593, 5.081735138] · printed −5.4 (−15.9 to 5.1)
T2 r6 RD in points with continuity correction -2.8 [-10.4496273, 4.849627305] · printed −2.8 (−10.4 to 4.8)
T2 r7 RD in points with continuity correction -5.267295597 [-16.94171086, 6.407119666] · printed −5.3 (−16.9 to 6.4)
T2 r8 RD in points with continuity correction -3.255261836 [-10.47341541, 3.962891733] · printed −3.3 (−10.5 to 4.0)
T2 r9 RD in points with continuity correction -1.744680851 [-8.96657654, 5.477214838] · printed −1.7 (−9.0 to 5.5)
T2 r10 RD in points with continuity correction -5.794991264 [-15.6183039, 4.028321376] · printed −5.8 (−15.6 to 4.0)
T2 r12 RD in points with continuity correction -10.24696953 [-17.78389358, -2.710045467] · printed −10.2 (−17.8 to −2.7)
T2 r13 RD in points with continuity correction 0.5803848541 [-4.116696699, 5.277466407] · printed 0.6 (−4.1 to 5.3)
T2 r14 RD in points with continuity correction -2.116402116 [-4.685448772, 0.4526445393] · printed −2.1 (−4.7 to 0.5)
T2 r15 RD in points with continuity correction -3.832621599 [-8.684201111, 1.018957912] · printed −3.8 (−8.7 to 1.0)
T3 r1 RD in points with continuity correction 19.51949759 [10.08265654, 28.95633864] · printed 19.5 (10.1 to 29.0)
T3 r3 RD in points with continuity correction 10.04983389 [2.642036234, 17.45763154] · printed 10.0 (2.6 to 17.5)
T3 r5 RD in points with continuity correction -1.335424389 [-8.8884411, 6.217592321] · printed −1.3 (−8.9 to 6.2)
```

</details>

<details><summary>47 · PMC10553160 · 43 checks</summary>

```text
T1 r2 Before intervention 8.15 ± 3.14 (65) vs 7.84 ± 3.07 (65) → t(128) 0.5691335407, p 0.5702628565, Welch t 0.5691335407, p 0.5702633626 · printed .802
T1 r3 After intervention 14.01 ± 3.25 (65) vs 16.28 ± 3.13 (65) → t(128) -4.056019628, p 8.620814203e-05, Welch t -4.056019628, p 8.626973975e-05 · printed .042
T1 r5 Before intervention 8.85 ± 2.62 (65) vs 8.36 ± 2.78 (65) → t(128) 1.034149778, p 0.3030160464, Welch t 1.034149778, p 0.3030228681 · printed .873
T1 r6 After intervention 12.63 ± 2.81 (65) vs 15.42 ± 3.08 (65) → t(128) -5.395165389, p 3.196901168e-07, Welch t -5.395165389, p 3.233121137e-07 · printed .038
T1 r8 Before intervention 8.24 ± 2.19 (65) vs 7.75 ± 2.24 (65) → t(128) 1.261061798, p 0.2095802016, Welch t 1.261061798, p 0.2095813675 · printed .972
T1 r9 After intervention 13.65 ± 2.75 (65) vs 16.08 ± 3.12 (65) → t(128) -4.710628059, p 6.333166732e-06, Welch t -4.710628059, p 6.418321342e-06 · printed .039
T1 r11 Before intervention 7.85 ± 2.62 (65) vs 7.36 ± 2.48 (65) → t(128) 1.09505015, p 0.2755509008, Welch t 1.09505015, p 0.2755570766 · printed .539
T1 r12 After intervention 12.63 ± 2.71 (65) vs 15.42 ± 2.35 (65) → t(128) -6.270887098, p 5.074220477e-09, Welch t -6.270887098, p 5.304415306e-09 · printed .036
T1 r14 Before intervention 8.24 ± 2.19 (65) vs 7.75 ± 2.24 (65) → t(128) 1.261061798, p 0.2095802016, Welch t 1.261061798, p 0.2095813675 · printed .76
T1 r15 After intervention 13.15 ± 2.35 (65) vs 16.08 ± 2.82 (65) → t(128) -6.435192211, p 2.252554233e-09, Welch t -6.435192211, p 2.435599256e-09 · printed .304
T3 c1 68.58 ± 8.25 (65) vs 68.56 ± 8.23 (65) → t(128) 0.01383707021, p 0.9889815117, Welch t 0.01383707021, p 0.9889815118 · printed .965
T3 c2 42.21 ± 6.21 (65) vs 29.34 ± 8.24 (65) → t(128) 10.05630709, p 6.874375942e-18, Welch t 10.05630709, p 1.364074304e-17 · printed .005
T3 c3 65.35 ± 10.24 (65) vs 65.36 ± 10.23 (65) → t(128) -0.005569981871, p 0.9955644921, Welch t -0.005569981871, p 0.9955644921 · printed .67
T3 c4 40.25 ± 6.75 (65) vs 31.25 ± 7.14 (65) → t(128) 7.384835353, p 1.727680794e-11, Welch t 7.384835353, p 1.748138282e-11 · printed .009
T4 c1 3.66 ± 1.51 (65) vs 3.24 ± 1.39 (65) → t(128) 1.649876652, p 0.1014200514, Welch t 1.649876652, p 0.1014367743 · printed .505
T4 c2 2.87 ± 0.76 (65) vs 2.11 ± 0.46 (65) → t(128) 6.897262141, p 2.181384976e-10, Welch t 6.897262141, p 4.073639052e-10 · printed <.001
T4 c3 0.43 ± 0.1 (65) vs 0.41 ± 0.08 (65) → t(128) 1.259113122, p 0.2102808249, Welch t 1.259113122, p 0.2103909925 · printed .079
T4 c4 0.31 ± 0.09 (65) vs 0.21 ± 0.04 (65) → t(128) 8.185982487, p 2.349808583e-13, Welch t 8.185982487, p 1.887004299e-12 · printed <.001
T5 c1 25.84 ± 5.11 (65) vs 25.74 ± 5.12 (65) → t(128) 0.111454045, p 0.9114308867, Welch t 0.111454045, p 0.9114308874 · printed .822
T5 c2 18.12 ± 5.67 (65) vs 12.41 ± 5.21 (65) → t(128) 5.978484041, p 2.098347661e-08, Welch t 5.978484041, p 2.126889351e-08 · printed .035
T2 c1 51/65 vs 54/65 → χ² 0.4457142857, p 0.5043772296, Yates 0.6562627277, Fisher 0.6568862241 · printed 0.504
T2 c2 30/65 vs 37/65 → χ² 1.509121061, p 0.2192732536, Yates 0.2923555724, Fisher 0.2923391505 · printed 0.219
T2 c3 22/65 vs 34/65 → χ² 4.517374517, p 0.03355228226, Yates 0.05137979743, Fisher 0.05093447667 · printed 0.002
T3 c1 printed t -0.042 → p(128 df) 0.9665641426 · printed .965
T3 c2 printed t 10.061 → p(128 df) 6.693817236e-18 · printed .005
T3 c3 printed t 0.0 → p(128 df) 1 · printed .67
T3 c4 printed t 7.391 → p(128 df) 1.672456984e-11 · printed .009
T4 c1 printed t 1.647 → p(128 df) 0.1020109719 · printed .505
T4 c2 printed t 6.9 → p(128 df) 2.150966565e-10 · printed <.001
T4 c3 printed t 1.243 → p(128 df) 0.2161399109 · printed .079
T4 c4 printed t 8.139 → p(128 df) 3.034883164e-13 · printed <.001
T5 c1 printed t 0.112 → p(128 df) 0.9109988536 · printed .822
T5 c2 printed t 5.978 → p(128 df) 2.10322452e-08 · printed .035
T1 r2 printed t 0.639 → p(128 df) 0.5239647602 · printed .802
T1 r3 printed t -3.977 → p(128 df) 0.0001160712805 · printed .042
T1 r5 printed t 0.844 → p(128 df) 0.4002440111 · printed .873
T1 r6 printed t -5.37 → p(128 df) 3.582903897e-07 · printed .038
T1 r8 printed t 1.259 → p(128 df) 0.2103215491 · printed .972
T1 r9 printed t -4.747 → p(128 df) 5.437940002e-06 · printed .039
T1 r11 printed t 1.008 → p(128 df) 0.3153561747 · printed .539
T1 r12 printed t -6.067 → p(128 df) 1.370283502e-08 · printed .036
T1 r14 printed t 1.16 → p(128 df) 0.2482079292 · printed .76
T1 r15 printed t -6.43 → p(128 df) 2.311462165e-09 · printed .304
```

</details>

<details><summary>48 · PMC11917019 · 20 checks</summary>

```text
T2 r1 Age (y) 5.5 ± 2.24 (60) vs 6.18 ± 1.62 (60) → t(118) -1.905377451, p 0.05916444387, Welch t -1.905377451, p 0.05940364636 · printed 0.06
T2 r2 Sex 50/60 vs 45/60 → χ² 1.263157895, p 0.2610541896, Yates 0.3685874791, Fisher 0.3688636103 · printed 0.26
T2 r3 Sex 10/60 vs 15/60 → χ² 1.263157895, p 0.2610541896, Yates 0.3685874791, Fisher 0.3688636103 · printed 0.26
T2 r4 BMI (kg/m2) 17.04 ± 2.82 (60) vs 16.51 ± 3.42 (60) → t(118) 0.92615458, p 0.3562559838, Welch t 0.92615458, p 0.3563244741 · printed 0.35
T2 r5 BMI for age 8/60 vs 9/60 → χ² 0.06853226728, p 0.7934859067, Yates 1, Fisher 1
T2 r6 BMI for age 28/60 vs 33/60 → χ² 0.8335648791, p 0.3612437285, Yates 0.4651468216, Fisher 0.4653108194
T2 r7 BMI for age 10/60 vs 9/60 → χ² 0.06253256905, p 0.802536982, Yates 1, Fisher 1
T2 r8 BMI for age 14/60 vs 9/60 → χ² 1.344688481, p 0.2462088346, Yates 0.3535706648, Fisher 0.3538278209
T2 r10 Mallampati class (I/II/III/IV) 43/60 vs 40/60 → χ² 0.3516769782, p 0.5531653651, Yates 0.6925852975, Fisher 0.6928965998
T2 r11 Mallampati class (I/II/III/IV) 16/60 vs 20/60 → χ² 0.6349206349, p 0.4255561164, Yates 0.5500973172, Fisher 0.5504438598
T2 r12 Mallampati class (I/II/III/IV) 1/60 vs 0/60 → χ² 1.008403361, p 0.3152856483, Yates 1, Fisher 1
T2 r13 Inter-incisor Gap (cm) 3.65 ± 0.55 (60) vs 3.82 ± 0.58 (60) → t(118) -1.647434295, p 0.1021292709, Welch t -1.647434295, p 0.1021367548 · printed 0.11
T2 r14 Thyromental distance (cm) 5.16 ± 1.21 (60) vs 5.48 ± 0.93 (60) → t(118) -1.62420506, p 0.1070003669, Welch t -1.62420506, p 0.1071767978 · printed 0.11
T2 r15 Sternomental distance (cm) 10.08 ± 2.11 (60) vs 10.41 ± 1.47 (60) → t(118) -0.9940089705, p 0.3222524707, Welch t -0.9940089705, p 0.3224960501 · printed 0.33
T2 r16 Neck Circumference (cm) 24.32 ± 2.12 (60) vs 25.05 ± 1.85 (60) → t(118) -2.009652213, p 0.04674951051, Welch t -2.009652213, p 0.0467915023 · printed 0.05
Han 1 56/60 vs 36/60 → χ² 18.63354037, p 1.58408965e-05, Yates 4.116788317e-05, Fisher 2.209354744e-05
Han 1 subset 22/24 vs 11/18 → χ² 5.703703704, p 0.01692915299, Yates 0.04461194362, Fisher 0.02509519069
BMI classes [[8, 28, 10, 14], [9, 33, 9, 9]] → Pearson χ²(3) 1.608247696, p 0.6575211593
Mallampati [[43, 16, 1], [40, 20, 0]] → Pearson χ²(2) 1.552878179, p 0.4600412638
Between-arm anxiety change -22.07 ± 11.79 (60) vs 9.66 ± 11.83 (60) → t(118) -14.71567471, p 1.800254624e-28, Welch t -14.71567471, p 1.800742389e-28
```

</details>

<details><summary>49 · PMC13091607 · 21 checks</summary>

```text
T1 r1 Maternal age (y), mean (SD) 32.7 ± 6.0 (159) vs 33.5 ± 5.2 (211) → t(368) -1.370696666, p 0.1713049722, Welch t -1.343510243, p 0.1800824461 · printed 0.17
T1 r2 Maternal BMI (kg/m 2 ), mean (SD) 36.6 ± 8.1 (159) vs 36.8 ± 8.8 (211) → t(368) -0.2238809793, p 0.8229741537, Welch t -0.2265053993, p 0.8209392432 · printed 0.85
T1 r3 Hispanic ethnicity, n (%) 77/159 vs 113/211 → χ² 0.9540100114, p 0.3287006795, Yates 0.3833837215, Fisher 0.3457202819 · printed 0.33
T1 r8 GA at delivery (wk), mean (SD) 36.5 ± 2.3 (159) vs 37.6 ± 1.9 (211) → t(368) -5.032945901, p 7.572208388e-07, Welch t -4.9007889, p 1.559676562e-06 · printed <0.0001
T1 r9 Preterm birth, n (%) 64/159 vs 46/211 → χ² 14.77533748, p 0.0001211091198, Yates 0.0001922497714, Fisher 0.0001456166562 · printed 0.0001
T1 r10 Birthweight, mean, g (SD) 3166.0 ± 826.0 (159) vs 3191.0 ± 647.0 (211) → t(368) -0.3264368011, p 0.7442794673, Welch t -0.3155978822, p 0.752533914 · printed 0.75
T1 r12 NICU admission, n (%) 102/159 vs 40/211 → χ² 78.30904681, p 8.811737367e-19, Yates 2.305137889e-18, Fisher 8.558366013e-19 · printed <0.0001
Cesarean 116/159 vs 123/211 → χ² 8.523276805, p 0.003506325886, Yates 0.004959290544, Fisher 0.004242093674
Breastfeeding, compatible with totals and approximate percentages [[40, 21, 53], [56, 20, 75]] → Pearson χ²(2) 1.332240513, p 0.5136977319
T1 r4 [[31, 71, 51], [44, 96, 59]] → Pearson χ²(2) 0.5761420516, p 0.7497083417
T1 r5 [[29, 123, 7], [46, 149, 15]] → Pearson χ²(2) 2.241760854, p 0.3259926555
T1 r7 [[43, 116], [88, 123]] → Pearson χ²(1) 8.523276805, p 0.003506325886
T1 r14 [[129, 7, 23], [196, 1, 14]] → Pearson χ²(2) 13.4592307, p 0.001194992523
T1 r15 [[74, 85], [117, 94]] → Pearson χ²(1) 2.881957528, p 0.08957706567
T2 r1 [[12, 3, 5, 13], [22, 3, 9, 32]] → Pearson χ²(3) 1.244537815, p 0.7423433025
T2 r2 [[7, 1, 6, 19], [24, 6, 10, 25]] → Pearson χ²(3) 4.7720143, p 0.1892730931
T2 r3 [[13, 4, 3, 13], [31, 8, 9, 17]] → Pearson χ²(3) 1.993919616, p 0.5736696697
T2 r4 [[6, 2, 6, 18], [18, 3, 7, 38]] → Pearson χ²(3) 1.846066434, p 0.6049620351
T2 r5 [[17, 8, 3, 4], [40, 10, 6, 9]] → Pearson χ²(3) 1.35615895, p 0.7158427092
T2 r6 [[19, 7, 2, 5], [37, 15, 3, 10]] → Pearson χ²(3) 0.1259179205, p 0.9885553211
T2 r7 [[22, 6, 1, 3], [40, 7, 7, 11]] → Pearson χ²(3) 3.559309322, p 0.313150976
```

</details>

## Appendix B · Prose p-value index

The entries below are normalized search strings, grouped by article and XML paragraph index. Parentheses after an entry list tables with the same numerical token anywhere. A dash means no identical token, including cases of rounding, figures, thresholds and prose-only results. Repeated entries are retained. This index is for locating candidates. The findings above use substantive endpoint comparisons.

<details><summary>01 · PMC9978593 · 2 expressions</summary>

```text
¶18 P = 0.17 (–)  centration decreased by 0.023 mg/L (95% CI -0.057 to 0.011 mg/L, P = 0.17) for every 1 mL/min incr
¶22 P = 0.94 (–)   clindamycin decreased with 0.0017 mg/L (95% CI -0.048 to 0.045, P = 0.94) for every 1 mL/min incr
```

</details>

<details><summary>03 · PMC6085787 · 7 expressions</summary>

```text
¶0 P = 0.887 (–)  e two methods did not differ significantly (Fisher’s exact test; P = 0.887 and P = 0.768, respectiv
¶0 P = 0.768 (–)  did not differ significantly (Fisher’s exact test; P = 0.887 and P = 0.768, respectively). There wa
¶8 P = 0.887 (–)  d not differ significantly between methods (Fisher’s exact test; P = 0.887 and P = 0.768, respectiv
¶8 P = 0.768 (–)  ignificantly between methods (Fisher’s exact test; P = 0.887 and P = 0.768, respectively) (Figure 1
¶8 P = 0.768 (–)  e 24-SNP Barcoding Assay and 4.6% by msp-1 and msp-2 genotyping (P = 0.768). The small discrepancy 
¶9 P = 0.887 (–)   estimated by the two methods were similar (Fisher’s exact test; P = 0.887 and P = 0.768, respectiv
¶9 P = 0.768 (–)  the two methods were similar (Fisher’s exact test; P = 0.887 and P = 0.768, respectively). (B) Agre
```

</details>

<details><summary>04 · PMC12093656 · 50 expressions</summary>

```text
¶2 P = 0.002 (T3,T5)   granules group significantly reduced AEs (0.63 vs. 1.03 events, P = 0.002), improved mMRC scores (
¶2 P = 0.015 (T3,T5)  002), improved mMRC scores (-0.17 points, 95% CI -0.30 to -0.03; P = 0.015), 6MWT (29.24 m, 95% CI 
¶2 P = 0.002 (T3,T5)  I -0.30 to -0.03; P = 0.015), 6MWT (29.24 m, 95% CI 10.71-47.77; P = 0.002), and CAT (-3.11 points,
¶2 P < 0.001 (T3,T5)  47.77; P = 0.002), and CAT (-3.11 points, 95% CI -4.13 to -2.09, P < 0.001), compared with the cont
¶40 P > 0.05 (T4)  e previous year, lung function, mMRC, 6MWT, and CAT total score (P > 0.05), These results indicate
¶41 P = 0.015 (T3,T5)   at least one AE of COPD (between-group comparison: χ2 = 10.511, P = 0.015). The frequency of AEs w
¶41 P = 0.002 (T3,T5)  to the control group (0.63 vs. 1.03 events per patient per year, P = 0.002). However, the duration 
¶42 P < 0.001 (T3,T5)  hree or more AEs of COPD (between-group comparison: χ2 = 95.673, P < 0.001). The frequency of AEs i
¶42 P < 0.001 (T3,T5)  in the control group (0.72 vs. 1.81 events per patient per year, P < 0.001). No significant differe
¶43 P < 0.001 (T3,T5)  Repeated measures analysis revealed a time effect (F = 36.009, P < 0.001), a group effect (F = 37
¶43 P < 0.001 (T3,T5)  time effect (F = 36.009, P < 0.001), a group effect (F = 37.759, P < 0.001), and a significant inte
¶43 P < 0.001 (T3,T5)  nd a significant interaction between time and group (F = 29.298, P < 0.001) for the frequency of AE
¶45 P = 0.019 (T4)  ontrol group (mean difference [MD] -2.34, 95% CI -4.73 to -0.05, P = 0.019) (Table 4; Fig. 2). Simi
¶45 P = 0.011 (T5)  EV1 (as a percentage) (at 26 weeks: MD = 2.35, 95% CI 1.10-3.61, P = 0.011; at 52 weeks: MD = 2.75,
¶45 P = 0.049 (–)   1.10-3.61, P = 0.011; at 52 weeks: MD = 2.75, 95% CI 1.25-4.24, P = 0.049), whereas no improvement
¶45 P < 0.001 (T3,T5)  ifference at various time points, with a time effect (F = 8.639, P < 0.001) for FEV1 (as a percenta
¶47 P = 0.015 (T3,T5)   compared to the control group (MD -0.17, 95% CI -0.30 to -0.03, P = 0.015; MD -0.22, 95% CI -0.35 
¶47 P = 0.002 (T3,T5)   CI -0.30 to -0.03, P = 0.015; MD -0.22, 95% CI -0.35 to -0.075, P = 0.002; MD -0.18, 95% CI -0.34 
¶47 P = 0.011 (T5)   CI -0.35 to -0.075, P = 0.002; MD -0.18, 95% CI -0.34 to -0.03, P = 0.011) (Table 5; Fig. 3). Simi
¶47 P = 0.019 (T4)  measures analysis revealed significant group effects (F = 5.556, P = 0.019) and time effects (F = 2
¶47 P < 0.001 (T3,T5)  oup effects (F = 5.556, P = 0.019) and time effects (F = 27.303, P < 0.001) in mMRC scores, althoug
¶47 P = 0.101 (–)  h no interaction between time and group was observed (F = 1.867, P = 0.101).Fig. 3Comparison of dif
¶49 P < 0.001 (T3,T5)  52 weeks) compared to baseline (MD -0.41, 95% CI -0.52 to -0.30, P < 0.001). At the 1-year follow-u
¶49 P < 0.001 (T3,T5)  ching the greatest improvement (MD -0.47, 95% CI -0.59 to -0.36, P < 0.001). In contrast, the contr
¶49 P < 0.001 (T3,T5)  cores at both weeks 52 and 108 (MD -0.25, 95% CI -0.36 to -0.15, P < 0.001; MD -0.30, 95% CI -0.42 
¶49 P < 0.001 (T3,T5)  % CI -0.36 to -0.15, P < 0.001; MD -0.30, 95% CI -0.42 to -0.17, P < 0.001) (Tables S9, S10).
¶50 P = 0.016 (T5)  ty compared to the control group (MD 27.10 m, 95% CI 6.97-47.23, P = 0.016; MD 29.24 m, 95% CI 10.7
¶50 P = 0.002 (T3,T5)  m, 95% CI 6.97-47.23, P = 0.016; MD 29.24 m, 95% CI 10.71-47.77, P = 0.002; MD 26.27 m, 95% CI 9.45
¶50 P = 0.002 (T3,T5)  m, 95% CI 10.71-47.77, P = 0.002; MD 26.27 m, 95% CI 9.45-43.08, P = 0.002; MD 19.23 m, 95% CI 1.42
¶50 P = 0.034 (T5)   m, 95% CI 9.45-43.08, P = 0.002; MD 19.23 m, 95% CI 1.42-37.05, P = 0.034) (Table 5; Fig. 3). Simi
¶50 P < 0.001 (T3,T5)  easures analysis revealed a significant time effect (F = 77.833, P < 0.001), a significant group ef
¶50 P = 0.037 (–)   (F = 77.833, P < 0.001), a significant group effect (F = 4.389, P = 0.037), and a significant inte
¶50 P = 0.014 (–)  and a significant interaction between time and group (F = 6.597, P = 0.014) for the 6-min walking d
¶51 P < 0.001 (T3,T5)  (52 weeks) compared to baseline (MD 78.97 m, 95% CI 66.42-91.52, P < 0.001), and this improvement w
¶51 P < 0.001 (T3,T5)  he 1-year follow-up (108 weeks) (MD 62.17 m, 95% CI 49.56-74.79, P < 0.001). In contrast, the contr
¶51 P < 0.001 (T3,T5)  pacity at both weeks 52 and 108 (MD 49.28 m, 95% CI 32.96-53.00, P < 0.001; MD 36.19 m, 95% CI 24.4
¶51 P < 0.001 (T3,T5)  , 95% CI 32.96-53.00, P < 0.001; MD 36.19 m, 95% CI 24.43-47.96, P < 0.001) (Tables S9, S10).
¶52 P = 0.040 (T4,T5)   compared to the control group (MD -1.36, 95% CI -2.27 to -0.25, P = 0.040; MD -1.31, 95% CI -2.40 
¶52 P = 0.017 (T5)  % CI -2.27 to -0.25, P = 0.040; MD -1.31, 95% CI -2.40 to -0.22, P = 0.017; MD -2.33, 95% CI -3.37 
¶52 P < 0.001 (T3,T5)  % CI -2.40 to -0.22, P = 0.017; MD -2.33, 95% CI -3.37 to -1.29, P < 0.001; MD -3.11, 95% CI -4.13 
¶52 P < 0.001 (T3,T5)  % CI -3.37 to -1.29, P < 0.001; MD -3.11, 95% CI -4.13 to -2.09, P < 0.001; MD -2.64, 95% CI -3.73 
¶52 P < 0.001 (T3,T5)  % CI -4.13 to -2.09, P < 0.001; MD -2.64, 95% CI -3.73 to -1.57, P < 0.001; MD -1.48, 95% CI -2.57 
¶52 P = 0.002 (T3,T5)  % CI -3.73 to -1.57, P < 0.001; MD -1.48, 95% CI -2.57 to -0.41, P = 0.002) (Table 5; Fig. 3). Repe
¶52 P < 0.001 (T3,T5)  epeated measures analysis revealed significant time (F = 52.281, P < 0.001) and group effects (F = 
¶52 P < 0.001 (T3,T5)  cant time (F = 52.281, P < 0.001) and group effects (F = 16.983, P < 0.001), with a significant int
¶52 P < 0.001 (T3,T5)  ith a significant interaction between time and group (F = 7.013, P < 0.001) for CAT scores.
¶53 P < 0.001 (T3,T5)  52 weeks) compared to baseline (MD -5.47, 95% CI -6.55 to -4.40, P < 0.001). This improvement was s
¶53 P < 0.001 (T3,T5)  e 1-year follow-up (108 weeks) (MD -5.11, 95% CI -6.26 to -3.97, P < 0.001). In contrast, the contr
¶53 P < 0.001 (T3,T5)  s at both week 52 and week 108 (MD -2.13, 95% CI -3.08 to -1.18, P < 0.001; MD -3.40, 95% CI -4.53 
¶53 P < 0.001 (T3,T5)  % CI -3.08 to -1.18, P < 0.001; MD -3.40, 95% CI -4.53 to -2.26, P < 0.001). (Tables S9, S10).
```

</details>

<details><summary>05 · PMC8652603 · 2 expressions</summary>

```text
¶28 P < .05 (T2)  interaction effects. The significance threshold for each test is P < .05. Sociodemographic variab
¶41 P = .01 (T2)  se who did not receive any contact (B = 1.21; 95% CI, 1.25-2.28; P = .01) (eFigure 3 in Supplemen
```

</details>

<details><summary>07 · PMC12020190 · 1 expressions</summary>

```text
¶36 p < 0.05 (T3)  t was applied, depending on the normality of the data. Values of p < 0.05 were considered statisti
```

</details>

<details><summary>09 · PMC6231690 · 4 expressions</summary>

```text
¶3 p<0.0001 (–)   the three PI dose group was higher compared to the single-dose (p<0.0001) and two-dose groups (p 
¶3 p = 0.03 (–)  gher compared to the single-dose (p<0.0001) and two-dose groups (p = 0.03). No serious adverse eve
¶33 p<0.0001 (–)   group was higher compared to the single-dose (Fisher exact test p<0.0001) and two-dose groups (Fi
¶33 p = 0.03 (–)  sher exact test p<0.0001) and two-dose groups (Fisher exact test p = 0.03).
```

</details>

<details><summary>10 · PMC8010445 · 6 expressions</summary>

```text
¶2 P=0.821 (T1)  acebo group (10.9) at baseline were not significantly different (P=0.821). After adjustment for b
¶16 P-value <0.05 (–)  ut by STATA ver. 15.0 (Stata Corp., College Station, TX, USA). A P-value <0.05 was considered significa
¶17 P=0.031 (T1)   worse post-nasal drip at baseline than those receiving placebo (P=0.031 and P=0.001, respectivel
¶17 P=0.001 (T1)  nasal drip at baseline than those receiving placebo (P=0.031 and P=0.001, respectively). Particip
¶17 P=0.025 (T1)  eater reduction of X5) compared with those receiving procaterol (P=0.025 and P=0.011, respectivel
¶17 P=0.011 (T1)  ion of X5) compared with those receiving procaterol (P=0.025 and P=0.011, respectively).
```

</details>

<details><summary>11 · PMC12101805 · 13 expressions</summary>

```text
¶2 p = 0.005 (T2)  5 W, ECC lowered V˙O2 by -122 mL/min (-25%, 95% CI: -213 to -47, p = 0.005) and V˙E by -5.7 L/min (
¶2 p = 0.012 (T2)  , p = 0.005) and V˙E by -5.7 L/min (-29%, 95% CI: -10.0 to -1.6, p = 0.012) compared to CON. Percei
¶2 p = 0.063 (T4)  3 mm Hg ECC vs. 48 ± 7 mm Hg CON), but this was not significant (p = 0.063). No adverse events occu
¶15 p value <0.05 (–)  tiles. A 95% confidence interval excluding the null effect and a p value <0.05 was considered statistic
¶18 p = 0.005 (T2)  ntly lower mean delta V˙O2 of 122 mL/min (95% CI: 47-213 mL/min, p = 0.005) in ECC compared to CON 
¶18 p = 0.012 (T2)  entified a lower delta V˙E of 5.7 L/min (95% CI: 1.6-10.0 L/min, p = 0.012) in ECC compared to CON 
¶19 p < 0.05 (–)  statistically significant differences between exercise methods (*p < 0.05; **p < 0.01; ***p < 0.00
¶19 p < 0.01 (–)  y significant differences between exercise methods (*p < 0.05; **p < 0.01; ***p < 0.001). b, d Sho
¶19 p < 0.001 (–)   differences between exercise methods (*p < 0.05; **p < 0.01; ***p < 0.001). b, d Show boxplots, wh
¶20 p = 0.004 (T3)  an difference of -1.9 mL/kg/min (95% CI: -3.2 to -0.7 mL/kg/min, p = 0.004), as shown in Table 3. H
¶22 p = 0.063 (T4)  y data (Table 4), median sPAP tended to be lower in ECC vs. CON (p = 0.063). There was also a trend
¶22 p = 0.003 (T3)  cise was 16 mm Hg higher in ECC than in CON (95% CI: 7-25 mm Hg, p = 0.003), while systolic blood p
¶26 p = 0.063 (T4)  o CON, as the median sPAP in ECC was 11 mm Hg lower than in CON (p = 0.063). This favorable exercis
```

</details>

<details><summary>12 · PMC12165995 · 2 expressions</summary>

```text
¶2 p = 0.44 (–)  ) and 6 in the coated group (6/158; 95% CI: 3.79% [1.57-8.22%]), p = 0.44. Surgical handling of bo
¶54 p = 0.44 (–)  n = 6/158, 3.8%) with a non-significant tendency to a lower SSI (p = 0.44; Fig. 2).
```

</details>

<details><summary>13 · PMC6821007 · 27 expressions</summary>

```text
¶2 p < 0.001 (T2)  ilanterol versus umeclidinium and salmeterol, respectively (both p < 0.001). Umeclidinium/vilantero
¶2 p = 0.018 (T2)  herapies at Week 24 (vs umeclidinium: 0.37 [95% CI: 0.06, 0.68], p = 0.018; vs salmeterol: 0.45 [95
¶2 p = 0.004 (T2)  .06, 0.68], p = 0.018; vs salmeterol: 0.45 [95% CI: 0.15, 0.76], p = 0.004) and all other symptom m
¶2 p < 0.01 (–)  y important deterioration compared with umeclidinium (by 16-25% [p < 0.01]) and salmeterol (by 26-
¶2 p < 0.001 (T2)  h umeclidinium (by 16-25% [p < 0.01]) and salmeterol (by 26-41% [p < 0.001]). Safety profiles were 
¶19 p < 0.001 (T2)  with UMEC/VI compared with UMEC (HR [95% CI]: 0.60 [0.46, 0.77]; p < 0.001) and salmeterol (HR [95%
¶19 p = 0.022 (–)  .77]; p < 0.001) and salmeterol (HR [95% CI]: 0.73 [0.56, 0.96]; p = 0.022).
¶21 p < 0.001 (T2)  ater with UMEC/VI versus UMEC and salmeterol, respectively (both p < 0.001; Fig. 2). The greater im
¶23 p < 0.001 (T2)  antly greater with UMEC/VI versus both UMEC and salmeterol (both p < 0.001) (Table 2 and Additional
¶23 p < 0.001 (T2)  terol (95% CI: 1.2, 1.9 for each treatment) at Weeks 21-24 (both p < 0.001) (Table 2). UMEC/VI show
¶23 p ≤ 0.001 (T2)  UMEC/VI compared with UMEC or salmeterol at all time points (all p ≤ 0.001) (Table 2 and Additional
¶26 p < 0.05 (–)  ith UMEC/VI versus salmeterol at all time points (OR: 1.27-1.49, p < 0.05), and at Weeks 4 and 12 
¶26 p < 0.01 (–)  49, p < 0.05), and at Weeks 4 and 12 versus UMEC (OR: 1.33-1.34, p < 0.01) (Table 2 and Additional
¶26 p < 0.05 (–)   UMEC/VI versus salmeterol were observed at all time points (all p < 0.05); however, statistically
¶26 p < 0.05 (–)  ents in the proportion of CAT responders versus UMEC at Week 12 (p < 0.05) and versus both UMEC an
¶26 p < 0.05 (–)   (p < 0.05) and versus both UMEC and salmeterol at Week 24 (both p < 0.05) (Table 2 and Additional
¶26 p = 0.045 (–)  , which favoured UMEC in terms of both proportion of responders (p = 0.045) and LS mean difference 
¶26 p = 0.004 (T2)  oth proportion of responders (p = 0.045) and LS mean difference (p = 0.004); however, no significan
¶27 p = 0.114 (–)  of a first moderate or severe exacerbation was 0.81 (0.62, 1.05; p = 0.114) with UMEC/VI versus UME
¶27 p < 0.001 (T2)  1.05; p = 0.114) with UMEC/VI versus UMEC, and 0.64 (0.50, 0.83; p < 0.001) with UMEC/VI versus sal
¶27 p < 0.05 (–)  e risk of all individual CID component events versus salmeterol (p < 0.05), and the FEV1 and TDI c
¶27 p < 0.001 (T2)  meterol (p < 0.05), and the FEV1 and TDI components versus UMEC (p < 0.001) (Additional file 10: Fi
¶30 p < 0.001 (T2)  significantly reduced the risk of FEV1 events versus salmeterol (p < 0.001); however, significant d
¶40 p < 0.001 (T2)  y treatment; UMEC/VI versus UMEC HR (95% CI): 0.60 (0.46, 0.77), p < 0.001; UMEC/VI versus SAL HR (
¶40 p = 0.022 (–)  ), p < 0.001; UMEC/VI versus SAL HR (95% CI): 0.73 (0.56, 0.96), p = 0.022. SAL, salmeterol; UMEC, 
¶47 p < 0.001 (T2)  y treatment; UMEC/VI versus UMEC HR (95% CI): 0.60 (0.46, 0.77), p < 0.001; UMEC/VI versus SAL HR (
¶47 p = 0.022 (–)  ), p < 0.001; UMEC/VI versus SAL HR (95% CI): 0.73 (0.56, 0.96), p = 0.022. SAL, salmeterol; UMEC, 
```

</details>

<details><summary>14 · PMC11319030 · 4 expressions</summary>

```text
¶40 p≤0.05 (–)  icance for the acceptance of statistical probably was set at 5% (p≤0.05).
¶46 p=0.002 (–)  C Group used oxygen during a significantly fewer number of days (p=0.002); therefore, the HFNC Gr
¶47 p<0.001 (–)  ever, the reduction was significantly greater in the HFNC Group (p<0.001).
¶50 p<0.001 (–)  e of 90.5 hours (±35.5 hours) of therapy during hospitalization (p<0.001). This difference occurr
```

</details>

<details><summary>15 · PMC9458823 · 4 expressions</summary>

```text
¶2 P = 0.75 (–)  mean difference (95% confidence interval, CI), -0.3 (-2.3, 1.7); P = 0.75]. There were no signific
¶23 P = 0.75 (–)   hour, respectively; mean difference (95% CI), -0.3 (-2.3, 1.7); P = 0.75; Table 2]. The awake cou
¶27 P = 0.99 (–)   hour, respectively; mean difference (95% CI), 0.01 (-1.4, 1.4); P = 0.99]. There was also no sign
¶27 P = 0.06 (–)  21.5, respectively; mean difference (95% CI), -8.4 (-17.0, 0.3); P = 0.06].
```

</details>

<details><summary>16 · PMC12710365 · 21 expressions</summary>

```text
¶9 P = 2.98 (–)  anges from baseline at T3. Those on the WD still had higher fat (P = 2.98 × 10-10) and lower carbo
¶9 P = 9.07 (–)  still had higher fat (P = 2.98 × 10-10) and lower carbohydrates (P = 9.07 × 10-11) than those on t
¶10 P < 0.05 (T2)  ating significance determined by the Wilcoxon-signed rank test. *P < 0.05, **P < 0.01, ***P < 0.00
¶10 P < 0.01 (T2)  icance determined by the Wilcoxon-signed rank test. *P < 0.05, **P < 0.01, ***P < 0.001. PCA = pri
¶10 P < 0.001 (–)  ined by the Wilcoxon-signed rank test. *P < 0.05, **P < 0.01, ***P < 0.001. PCA = principal compone
¶11 P=1.05 (–)  (Fig. 1B). AD conferred bigger disturbances from baseline at T2 (P=1.05 × 10-8) and T3 (P = 0.00
¶11 P = 0.006 (–)   bigger disturbances from baseline at T2 (P=1.05 × 10-8) and T3 (P = 0.006) compared with WD as mea
¶14 P ≤ 0.05 (T2)  pants while thick black lines and dots represent median values; *P ≤ 0.05, **P ≤ 0.01. Healthy ran
¶14 P ≤ 0.01 (T2)  thick black lines and dots represent median values; *P ≤ 0.05, **P ≤ 0.01. Healthy ranges for each
¶14 P < 0.05 (T2)  e. Darker blue in panel B represents statistical significance at P < 0.05. P-values determined by 
¶17 P = 0.008 (–)  of the run contributed significantly to the results (R2 = 0.042, P = 0.008), indicating batch effec
¶18 P < 0.05 (T2)  opposite. Dark red and blue in panel A represent significance at P < 0.05. P-values determined by 
¶19 P = 0.001 (–)  MANOVA indicated community difference by MSM status (R2 = 0.044, P = 0.001), with no significance b
¶19 P = 0.069 (–)  , with HIV(+)MSM also having somewhat reduced Shannon diversity (P = 0.069).
¶20 P ≤ 0.05 (T2)  tistics determined by Kruskal-Wallis with Dunn’s post hoc test; *P ≤ 0.05, **P ≤ 0.01, PCo = princ
¶20 P ≤ 0.01 (T2)  rmined by Kruskal-Wallis with Dunn’s post hoc test; *P ≤ 0.05, **P ≤ 0.01, PCo = principal coordin
¶21 P = 0.001 (–)  in Fig. S3. Samples clustered by individual in PCoA (R2 = 0.730, P = 0.001), consistent with studie
¶22 P = 0.010 (T2)   with greater LDL-C reductions from T1 to T3 on the AD (Spearman P = 0.010) (Fig. 4D), whereas the 
¶22 P = 0.011 (–)  nt. The same was true for elevated baseline Prevotella (Spearman P = 0.011) and reduced baseline Ba
¶22 P = 0.030 (–)   (Spearman P = 0.011) and reduced baseline Bacteroides (Spearman P = 0.030) (Fig. 4E and F).
¶25 P ≤ .05 (T2)  cance as determined by Kruskal-Wallis and Dunn’s post hoc test; *P ≤ .05. (C to E) Scatter plots 
```

</details>

<details><summary>17 · PMC9145163 · 8 expressions</summary>

```text
¶2 p = 0.16 (–)  s in the control group (20 patients), HR 1.74, 95% CI 0.81-3.75, p = 0.16). There was no statistic
¶2 p = 0.29 (–)   and 24 in the intervention and the control group, respectively (p = 0.29). There was, however, a 
¶35 p = 0.16 (–)  up and 95 days in the control group, (HR 1.74, 95% CI 0.81-3.75, p = 0.16). A sensitivity analysis
¶35 p = 0.75 (–)  no difference between the two groups (HR 1.15, 95% CI 0.49-2.67, p = 0.75).Fig. 3Time to readmissi
¶37 p = 0.53 (–)   nine (45%) in the control group were readmitted within 90 days, p = 0.53. In total 15 patients (7
¶37 p = 0.30 (–)  and 12 (60%) in the control group were readmitted within 1 year, p = 0.30.
¶39 p = 0.29 (–)   and 24 in the intervention and the control group, respectively (p = 0.29). For the 29 patients co
¶43 p > 0.05 (–)   results showed no significant improvement in inhaler technique (p > 0.05) directly after inhaler 
```

</details>

<details><summary>18 · PMC9903939 · 28 expressions</summary>

```text
¶2 p < 0.0001 (T3)  erall and in all three jurisdictions (All sites: 54.9% vs 42.1%, p < 0.0001; CT: 51.2% vs 41.9%, p =
¶2 p = 0.02 (T3)  ions (All sites: 54.9% vs 42.1%, p < 0.0001; CT: 51.2% vs 41.9%, p = 0.02; MA: 52.7% vs 44.1%, p =
¶2 p = 0.03 (–)  %, p < 0.0001; CT: 51.2% vs 41.9%, p = 0.02; MA: 52.7% vs 44.1%, p = 0.03; PHL 61.2% vs 40.3%, p <
¶2 p < 0.0001 (T3)  .9%, p = 0.02; MA: 52.7% vs 44.1%, p = 0.03; PHL 61.2% vs 40.3%, p < 0.0001). Retention in care over
¶2 p = 0.04 (–)   p < 0.0001). Retention in care over 12 months improved overall (p = 0.04). Median time to viral s
¶2 p = 0.0006 (–)  p = 0.04). Median time to viral suppression was reduced overall (p = 0.0006); CT (p = 0.32), MA (p =
¶2 p = 0.32 (–)   time to viral suppression was reduced overall (p = 0.0006); CT (p = 0.32), MA (p = 0.02) and PHL 
¶2 p = 0.02 (T3)  suppression was reduced overall (p = 0.0006); CT (p = 0.32), MA (p = 0.02) and PHL (p < 0.0001).
¶2 p < 0.0001 (T3)  uced overall (p = 0.0006); CT (p = 0.32), MA (p = 0.02) and PHL (p < 0.0001).
¶23 p < 0.05 (T3)  s was a pooled analysis. Statistical significance was defined as p < 0.05. For a time-to-event ana
¶25 p < 0.0001 (T3)  -engagement outcomes were: All sites 525 (54.9%) vs 394 (42.1%) (p < 0.0001); CT 170 (51.2%) vs 135 
¶25 p = 0.02 (T3)  .9%) vs 394 (42.1%) (p < 0.0001); CT 170 (51.2%) vs 135 (41.9%) (p = 0.02); MA, 167 (52.7%) vs 138
¶25 p = 0.03 (–)  1.2%) vs 135 (41.9%) (p = 0.02); MA, 167 (52.7%) vs 138 (44.1%) (p = 0.03); PHL, 189 (61.2%) vs 12
¶25 p < 0.0001 (T3)  .7%) vs 138 (44.1%) (p = 0.03); PHL, 189 (61.2%) vs 121 (40.3%) (p < 0.0001) (Fig. 2). The intervent
¶25 p = 0.005 (T3)   compared to SOC; All sites (Log-Rank p= < 0.0001); CT (Log-Rank p = 0.005); MA (Log-Rank p = 0.001
¶25 p = 0.001 (T3)  es (Log-Rank p= < 0.0001); CT (Log-Rank p = 0.005); MA (Log-Rank p = 0.001); PHL (Log-Rank p = < 0.
¶28 p = 0.04 (–)  n vs SOC were as follows: All sites, 490 (51.2%) vs 435 (46.5%) (p = 0.04); CT, 176 (53.0%) vs 167
¶28 p = 0.77 (–)  1.2%) vs 435 (46.5%) (p = 0.04); CT, 176 (53.0%) vs 167 (51.9%) (p = 0.77); MA, 139 (43.9%) vs 144
¶28 p = 0.59 (–)  3.0%) vs 167 (51.9%) (p = 0.77); MA, 139 (43.9%) vs 144 (39.9%) (p = 0.59); PHL, 177 (56.6%) vs 12
¶28 p = 0.0002 (T3)  .9%) vs 144 (39.9%) (p = 0.59); PHL, 177 (56.6%) vs 129 (41.3%) (p = 0.0002).
¶29 p = 0.22 (–)   results were as follows: All sites, 615 (64.2%) vs 575 (61.5%) (p = 0.22); CT, 225 (67.8%) vs 198
¶29 p = 0.09 (–)  4.2%) vs 575 (61.5%) (p = 0.22); CT, 225 (67.8%) vs 198 (61.5%) (p = 0.09); MA, 197 (62.1%) vs 204
¶29 p = 0.43 (–)  7.8%) vs 198 (61.5%) (p = 0.09); MA, 197 (62.1%) vs 204 (65.2%) (p = 0.43); PHL, 193 (62.5%) vs 17
¶29 p = 0.23 (–)  .1%) vs 204 (65.2%) (p = 0.43); PHL, 193 (62.5%) vs 173 (57.7%) (p = 0.23) (Fig. 2). Among all par
¶29 p = 0.0006 (–)   days (IQR = 33-164, n = 615) vs 100 days (IQR = 49-194, n-575); p = 0.0006; CT: 85 days (IQR = 40.0
¶29 p = 0.32 (–)  = 40.0-196.0, n = 225) vs. 104 days (IQR = 54.0-176.0, n = 198); p = 0.32; MA: 76 days (IQR = 36.0
¶29 p = 0.02 (T3)   = 36.0-155.0, n = 197) vs. 95 days (IQR = 43.0-209.0, n = 204); p = 0.02; PHL: 64 days (IQR = 20.
¶29 p < 0.0001 (T3)  = 20.0-138.0, n = 193) vs. 102 days (IQR = 50.0-198.0, n = 173); p < 0.0001 [Supplementary Fig. 1].
```

</details>

<details><summary>19 · PMC13057382 · 22 expressions</summary>

```text
¶2 P < 0.001 (T2)   overall AI (median 5.1% [IQR 4.2-6.4] vs. 12.4% [IQR 9.9-15.6]; P < 0.001), as well as both major 
¶2 P < 0.001 (T2)   P < 0.001), as well as both major and minor asynchrony indices (P < 0.001 for both). The frequenci
¶2 P = 0.02 (T2)   cycling slightly increased. Comfort-B scores improved modestly (P = 0.02) and EtCO2 decreased (P 
¶2 P < 0.001 (T2)  mfort-B scores improved modestly (P = 0.02) and EtCO2 decreased (P < 0.001), whereas SpO2 and leak 
¶54 P < 0.001 (T2)  % [IQR 9.9-15.6]; median difference -6.6% [95% CI -8.0 to -4.9]; P < 0.001) (Figure 2 and Table 2).
¶56 P < 0.001 (T2)   CI -3.1 to -1.4] and -4.3% [95% CI -5.4 to -2.7], respectively; P < 0.001 for both) (Figure 3 and 
¶58 P ≤ 0.001 (T2)   and early cycling (EC) were all significantly lower during IS+ (P ≤ 0.001), while ineffective effo
¶58 P = 0.97 (T2)   (P ≤ 0.001), while ineffective efforts (IE) remained unchanged (P = 0.97). In contrast, late cycl
¶58 P < 0.001 (T2)  , late cycling (LC) occurred slightly more frequently under IS+ (P < 0.001) (Table 2).
¶59 P = 0.02 (T2)  and leak stability (Comfort-B 14 [IQR 13-14] vs. 14 [IQR 13-15]; P = 0.02; Leak 6% [IQR 4-7] vs. 6
¶59 P = 0.48 (T2)  s. 14 [IQR 13-15]; P = 0.02; Leak 6% [IQR 4-7] vs. 6% [IQR 4-7]; P = 0.48), and improved ventilato
¶59 P < 0.001 (T2)  ower end-tidal CO2 (42 mmHg [IQR 39-44] vs. 43 mmHg [IQR 40-45]; P < 0.001) without significant cha
¶59 P = 0.07 (T2)  45]; P < 0.001) without significant change in oxygen saturation (P = 0.07) (Figure 3 and Table 2).
¶64 P < 0.001 (T2)  tional physician-tailored synchronization to 5.1% (IQR 4.2-6.4) (P < 0.001). This reduction was acc
¶64 P < 0.001 (T2)  to 2.6% (IQR 2.1-3.3) and 2.6% (IQR 2.3-3.5), respectively (both P < 0.001). Among the major asynch
¶64 P = 0.97 (T2)  change between modes (1.8% [IQR 1.4-2.7] vs. 1.8% [IQR 1.2-3.1]; P = 0.97). In contrast, both AT a
¶64 P < 0.001 (T2)   and 0.1% [IQR 0-0.2] vs. 0.8% [IQR 0.3-1.7], respectively; both P < 0.001), accounting for the ove
¶65 P ≤ 0.001 (T2)  IQR 1.8-4.3] and 0.2% [IQR 0.1-0.3] vs. 2.8% [IQR 1.9-3.9]; both P ≤ 0.001), whereas LC increased s
¶65 P < 0.001 (T2)  C increased slightly (1.8% [IQR 1.0-2.7] vs. 0.7% [IQR 0.2-0.9]; P < 0.001). Despite this rise in L
¶66 P > 0.05 (–)  ian-tailored modes, leak percentage and SpO2 remained unchanged (P > 0.05). However, patients demo
¶66 P = 0.02 (T2)  demonstrated a statistically significant improvement in comfort (P = 0.02) and ventilatory efficie
¶66 P < 0.001 (T2)  and ventilatory efficiency as indicated by reduced EtCO2 levels (P < 0.001), suggesting enhanced sy
```

</details>

<details><summary>20 · PMC13899986 · 22 expressions</summary>

```text
¶2 p < 0.001 (T1,T2,T4)  [interquartile range (IQR) 84-94] vs 110 [IQR 99-118] beats/min; p < 0.001]. Mean arterial pressure
¶2 p = 0.04 (T2,T4)  as higher in the intervention group at 96 hours (80 vs 78 mm Hg; p = 0.04). Although between-group
¶2 p = 0.38 (T2,T3)   risk reduction 6.9%; 95% confidence interval (CI) -4.5 to 18.3; p = 0.38). Intensive care unit st
¶25 p = 0.001 (T1,T2,T4)  elevated in the intervention group. (7.47 ± 1.91 vs 6.70 ± 1.52; p = 0.001). Baseline serum lactate
¶25 p = 0.014 (T1)  d noradrenaline dose were also higher in the intervention group (p = 0.014 for both). Baseline hear
¶26 p = 0.10 (T1,T2)  ne and control groups [114 (108-122) vs 112 (106-120) beats/min; p = 0.10]. Following randomizatio
¶27 p = 0.003 (T2)  roup compared with 112 (100-121) beats/min in the control group (p = 0.003). The difference became 
¶27 p < 0.001 (T1,T2,T4)  e pronounced at 48 hours [95 (90-102) vs 110 (99-116) beats/min; p < 0.001] and persisted at 96 hou
¶27 p < 0.001 (T1,T2,T4)  and persisted at 96 hours [88 (84-94) vs 110 (99-118) beats/min; p < 0.001] (Table 2; Fig. 2).
¶28 p = 0.003 (T2)  rol group (group B) at all post-randomization time points (24 h: p = 0.003; 48 h, and 96 h: p < 0.0
¶28 p < 0.001 (T1,T2,T4)  post-randomization time points (24 h: p = 0.003; 48 h, and 96 h: p < 0.001)
¶30 p < 0.001 (T1,T2,T4)  fference -19.1 bpm; 95% confidence interval (CI) -22.7 to -15.5; p < 0.001). These findings indicat
¶31 p = 0.04 (T2,T4)  P compared to the control group [80 (75-88) vs 78 (71-84) mm Hg; p = 0.04] (Table 2).
¶32 p = 0.014 (T1)  he intervention group (2.71 ± 0.79 mmol/L vs 2.41 ± 1.03 mmol/L; p = 0.014). Although serum lactate
¶33 p = 0.10 (T1,T2)  stically significant difference was observed between the groups (p = 0.10) (Table 2).
¶34 p = 0.001 (T1,T2,T4)  p had a higher median SOFA score than the control group (7 vs 6; p = 0.001). Sequential organ failu
¶35 p = 0.43 (T1)   differences were observed between the groups at any time point (p = 0.43-0.95). At the 96-hour ma
¶36 p = 0.38 (T2,T3)   the intervention group and 30.8% (36/117) in the control group (p = 0.38), corresponding to an ab
¶37 p = 0.18 (–)  zards analysis yielded a hazard ratio of 1.40 (95% CI 0.85-2.31; p = 0.18).
¶38 p = 0.38 (T2,T3)  tes that this difference did not reach statistical significance (p = 0.38)
¶39 p = 0.25 (T3)  ble between groups [11.0 (6.0-17.0) days vs 9.0 (6.0-18.0) days; p = 0.25].
¶42 p < 0.001 (T1,T2,T4)  e of 88 bpm compared with 110 bpm in the standard therapy group (p < 0.001). These results align wi
```

</details>

<details><summary>21 · PMC11521501 · 3 expressions</summary>

```text
¶21 p < 0.05 (–)  ell was less than five. Results were considered significant when p < 0.05, and actual p values wer
¶22 p < 0.05 (–)  d immune data were explored using Pearson correlation (|r| >0.4, p < 0.05; Hmisc package). Relatio
¶36 p < 0.05 (–)   richness: observed ASVs. The significant differences (|r| >0.4, p < 0.05) are depicted by display
```

</details>

<details><summary>22 · PMC10533958 · 16 expressions</summary>

```text
¶2 p < 0.002 (–)  e sitting and prone position patients following the positioning (p < 0.002), without any difference
¶14 p < 0.05 (–)   groups and one-way ANOVA was used for within group comparisons; p < 0.05 was considered statistic
¶18 p = 0.814 (–)   11 minutes after intubation, and the surgical incision periods (p = 0.814, 0.847, 0.528, 0.528, an
¶18 p = 0.013 (–)   measurement intervals 3, 6, 9 and 12 minutes after positioning (p = 0.013, 0.029, 0.024 and 0.044,
¶18 p < 0.001 (–)   from baseline to following measurement intervals in each group (p < 0.001, Fig. 2).Figure 2Heart r
¶18 p < 0.001 (–)   groups, t-test.p**: within group comparisons, one-way ANOVA, ** p < 0.001 for all.* p values for H
¶22 p < 0.001 (–)  p**: within group comparisons, one-way ANOVA, ** p < 0.001 for all.
¶25 p = 0.300 (–)  12 minutes after positioning, and the surgical incision periods (p = 0.300, 0.144, 0.203, 0.051 and
¶25 p = 0.020 (–)  1 minute after intubation, 3, 6 and 9 minutes after positioning (p = 0.020, 0.001, 0.001, and 0.005
¶25 p < 0.001 (–)   from baseline to following measurement intervals in each group (p < 0.001, Fig. 2).
¶26 p > 0.05 (–)  ght rSO2 levels at all measurement intervals between the groups (p > 0.05, Fig. 3). The baseline l
¶26 p < 0.002 (–)  cantly reduced at following measurement intervals in each group (p < 0.002, Fig. 3).Figure 3Left an
¶26 p < 0.002 (–)  ted as mean (SD).p**: within group comparisons, one-way ANOVA, **p < 0.002 for all.There was no sta
¶29 p < 0.002 (–)  p**: within group comparisons, one-way ANOVA, **p < 0.002 for all.
¶32 p = 0.920 (T1,T2)   levels and need of ephedrine administration between the groups (p = 0.920 and 0.939 respectively, 
¶32 p = 0.039 (T1)  aCO2 levels were lower in the Group SP compared to the Group PP (p = 0.039, Table 1).
```

</details>

<details><summary>25 · PMC11609989 · 17 expressions</summary>

```text
¶2 p = 0.442 (T2)  vs 8.4 ± 3.7, mean difference 0.4 (97.5% CI: -0.7 to 1.5) hours, p = 0.442 within the pre-specified
¶2 p = 0.248 (T2)  or care was median [interquartile range] 8[7.5-10] vs 8[7.0-10], p = 0.248 for 8 vs 4 h arms, respe
¶2 p < 0.001 (T3)  irst vaginal examination intervals was 5.9 ± 2.3 vs 3.6 ± 1.0 h, p < 0.001, and the number of vagin
¶2 p < 0.001 (T3)  and the number of vaginal examinations was 2[1-2.5] vs 3 [2, 3], p < 0.001 for 8 vs 4 h, respective
¶2 p < 0.001 (T3)   bear down, and non-reassuring cardiotocography for the 8 h arm (p < 0.001). Spontaneous vaginal de
¶2 p = 0.017 (T3)  t cesarean rate was not significantly different for the 8 h arm (p = 0.017).
¶25 p < 0.025 (–)  sis was by intention to treat. Significance levels were taken at p < 0.025 for the primary outcomes
¶25 p < 0.05 (–)  ance levels were taken at p < 0.025 for the primary outcomes and p < 0.05 for other analyses (2-si
¶29 p = 0.442 (T2)  4 vs 8.4 ± 3.7 and mean difference 0.4 (97.5% CI: -0.7 to 1.5 h) p = 0.442 (Bonferroni correction),
¶29 p = 0.248 (T2)  abor care was median[interquartile range] 8[7.5-10] vs 8[7.0-10] p = 0.248 (11-point 0-10 VNRS), fo
¶30 p < 0.001 (T3)  irst vaginal examination intervals were 5.9 ± 2.3 vs 3.6 ± 1.0 h p < 0.001, number of vaginal exami
¶30 p < 0.001 (T3)  aminations (from amniotomy to second stage) 2[1-2.5] vs 3 [2, 3] p < 0.001 for 8 vs 4 h, respective
¶30 p < 0.001 (T3)  icated by the urge to bear down and non-reassuring cardiography (p < 0.001). For the 8 h arm, spont
¶32 p = 0.475 (–)  were 8.0 ± 3.2 (8 h arm, n = 62) vs 7.6 ± 3.3 (4 h arm n = 55) h p = 0.475, mean difference 0.4 (97
¶32 p = 0.585 (–)  s were 8.5 ± 1.9 (8 h arm, n = 62) vs 8.3 ± 1.6 (4 h arm n = 55) p = 0.585, mean difference 0.2 (97
¶32 p = 0.136 (T2)  arms (10.4 [95% CI: 9.5-11.2] vs 11.7 [95% CI: 10.7-12.7] hours, p = 0.136 and 10.1 [95% CI: 9.3-10
¶32 p = 0.634 (T2,T3)  36 and 10.1 [95% CI: 9.3-10.9] vs 10.5 [95% CI: 9.5-11.4] hours, p = 0.634 for spontaneous vaginal 
```

</details>

<details><summary>26 · PMC6510910 · 5 expressions</summary>

```text
¶19 p < 0.05 (T3,T7)  USA) for all analyses. All statistical tests were two-sided with p < 0.05 considered statistically
¶23 p = 0.02 (T5,T7)   to inconsistently use condoms with clients (95% CI 1.3 to 16.3, p = 0.02) compared to those in th
¶23 p = 0.81 (T4,T7,T8)  e standard-of-care arm at 4 months (PP 1.1, 95% CI -7.9 to 10.1, p = 0.81).Fig. 3The effect of the
¶27 p = 0.05 (T3,T7)   standard-of-care arm at 4 months (PP 10.3, 95% CI -0.1 to 20.7, p = 0.05), this was only of borde
¶29 p = 0.04 (T5,T7,T8)   in the facility collection arm (PP -17.5, 95% CI -33.8 to -1.2, p = 0.04), but these differences 
```

</details>

<details><summary>27 · PMC6850202 · 5 expressions</summary>

```text
¶2 P = 0.21 (T2)   The between-group difference was not statistically significant (P = 0.21; 95% confidence interval
¶33 P = 0.21 (T2)  .01 (FP), but there was no statistically significant difference (P = 0.21; Table 2).
¶38 P = 0.04 (–)  n the FP/SAL group (0.4 points) than the FP group (-0.3 points), P = 0.04. For the open-label peri
¶39 P = 0.34 (–)  f rescue-free days with no statistically significant difference (P = 0.34 [95% CI, -0.20, 0.07] an
¶39 P = 0.39 (–)  cally significant difference (P = 0.34 [95% CI, -0.20, 0.07] and P = 0.39 [-3.3, 8.6], respectivel
```

</details>

<details><summary>29 · PMC6590784 · 9 expressions</summary>

```text
¶1 P = 0.316 (–)  %, adjusted odds ratio for IDA versus DA 1.15, 95% CI 0.87-1.52, P = 0.316); 10.9% of participants 
¶1 P < 0.001 (–)  n in study participants with microfilaremia (33.4% versus 11.1%, P < 0.001) and more common in micr
¶1 P < 0.001 (–)  aremic participants after IDA than after DA (39.4% versus 25.6%, P < 0.001). However, there was no 
¶31 P < 0.001 (–)  les had in all study sites (overall 5.8% and 2.9%, respectively, P < 0.001; Fig 2).
¶33 P = 0.09 (–)  were not significantly different after treatment with DA or IDA (P = 0.09, Table 3). AEs were more
¶33 P < 0.001 (–)   (geometric means: 15.7 [95% CI 12.4-19.8] versus 6.7 [5.5-8.3], P < 0.001). Although AE rates in p
¶33 P < 0.001 (–)  f were higher after IDA treatment (39.4%) than after DA (25.6%) (P < 0.001 by chi-squared test), on
¶37 P < 0.001 (–)  . Scrotal AEs were more common in men with Mf (1.9% versus 0.3%, P < 0.001) and more common after D
¶37 P < 0.001 (–)  .001) and more common after DA than after IDA (0.6% versus 0.2%, P < 0.001). Most scrotal AEs were 
```

</details>

<details><summary>30 · PMC8949268 · 32 expressions</summary>

```text
¶0 p = 0.046 (T2)   higher clinical cure rate than the intermittent infusion group (p = 0.046). Furthermore, efficacy 
¶0 p = 0.030 (T2)  ermore, efficacy was proven by greater improvement of P/F ratio (p = 0.030) on day 7 of treatment, 
¶0 p = 0.009 (T2)   lower incidence of developing sepsis after beginning treatment (p = 0.009), and a shorter time to 
¶0 p < 0.001 (T1,T2,T5)  reatment (p = 0.009), and a shorter time to reach clinical cure (p < 0.001). Hematological paramete
¶0 p =0.001 (T1,T2,T5)  ociated with thrombocytopenia (OR =4.128; 95% CI = 1.681-10.139; p =0.001). The current study is t
¶8 p = 0.046 (T2)  cal cure showed a significant difference between the two groups (p = 0.046), favoring continuous li
¶9 p < 0.001 (T1,T2,T5)  The time to reach clinical cure was significantly lower (p < 0.001) in the continuous group
¶9 p = 0.037 (T2)  reatment showed a significant difference between the two groups (p = 0.037). Moreover, the number o
¶9 p = 0.009 (T2)  ion group, with a significant difference between the two groups (p = 0.009). The length of hospital
¶10 p = 0.062 (–)  out any significant difference between the two groups on day 11 (p = 0.062), day 13 (p = 0.437), an
¶10 p = 0.437 (–)  difference between the two groups on day 11 (p = 0.062), day 13 (p = 0.437), and day 15 (p = 0.931)
¶10 p = 0.931 (–)  wo groups on day 11 (p = 0.062), day 13 (p = 0.437), and day 15 (p = 0.931), and day 11 (p = 0.391)
¶10 p = 0.391 (–)   0.062), day 13 (p = 0.437), and day 15 (p = 0.931), and day 11 (p = 0.391), day 13 (p = 0.880), an
¶10 p = 0.880 (–)   0.437), and day 15 (p = 0.931), and day 11 (p = 0.391), day 13 (p = 0.880), and day 15 (p = 0.484)
¶10 p = 0.484 (–)   0.931), and day 11 (p = 0.391), day 13 (p = 0.880), and day 15 (p = 0.484), respectively.
¶11 p = 0.001 (T1,T2,T5)   with a significant difference between the two groups on day 11 (p = 0.001), day 13 (p = 0.005), an
¶11 p = 0.005 (–)  difference between the two groups on day 11 (p = 0.001), day 13 (p = 0.005), and day 15 (p = 0.002)
¶11 p = 0.002 (T5)  wo groups on day 11 (p = 0.001), day 13 (p = 0.005), and day 15 (p = 0.002) (Figure 2).
¶12 p = 0.005 (–)  in comparison to the intermittent infusion (II) group on day 11 (p = 0.005), day 13 (p = 0.025), an
¶12 p = 0.025 (–)   intermittent infusion (II) group on day 11 (p = 0.005), day 13 (p = 0.025), and day 15 (p = 0.016)
¶12 p = 0.016 (–)  II) group on day 11 (p = 0.005), day 13 (p = 0.025), and day 15 (p = 0.016). Moreover, patients wit
¶12 p = 0.011 (–)   group than the II group on day 9 with a significant difference (p = 0.011). Concurrently, there wa
¶14 p = 0.003 (T4)  inezolid administration route (OR = 2.017, 95% CI = 1.088-3.738, p = 0.003), sepsis (OR = 3.037, 95
¶14 p = 0.008 (T4)  088-3.738, p = 0.003), sepsis (OR = 3.037, 95% CI = 1.325-6.961, p = 0.008) and SOFA score (OR = 0.
¶14 p = 0.01 (T4)  61, p = 0.008) and SOFA score (OR = 0.721, 95% CI = 0.612-0.849, p = 0.01) were the only independe
¶14 p = 0.17 (–)   Hosmer-Lemeshow test results showed acceptable goodness of fit (p = 0.17). Table 4 shows the mult
¶15 p = 0.001 (T1,T2,T5)   intermittent administration (OR = 4.128, 95% CI = 1.681-10.139, p = 0.001), baseline platelet coun
¶15 p =0.014 (T5)  latelet count ≤ 200 × 103/mm3 (OR = 3.148, 95% CI = 1.251-7.922, p =0.014) and CrCl < 30 mL/min (O
¶15 p = 0.002 (T5)   =0.014) and CrCl < 30 mL/min (OR = 3.755, 95% CI = 3.755-8.664, p = 0.002) were considered signifi
¶15 p = 0.22 (–)  ia. The Hosmer-Lemeshow test results indicated a good fit model (p = 0.22).
¶39 p < 0.1 (–)  ely in the univariate analysis model. Moreover, variables with a p < 0.1 in the univariate analys
¶39 p-value < 0.05 (–)  tatistical tests were two-tailed and considered significant at a p-value < 0.05.
```

</details>

<details><summary>31 · PMC7896361 · 23 expressions</summary>

```text
¶1 p < 0.05 (–)  egorical variables. Statistical significance was considered when p < 0.05. SPSS version 20 was use
¶2 p = 0.001 (T2)  T. Distance walked in the CG was 952 ± 286 m and AG 799 ± 313 m, p = 0.001. HRR was more efficient 
¶2 p = 0.001 (T2)  more efficient in CG (79 ± 15 bpm) compared to AG (69 ± 12 bpm), p = 0.001. The mild (69 ± 12 beats
¶2 p < 0.05 (–)   AG presented worse HRR compared to control group (79 ± 15 bpm), p < 0.05.
¶23 p < 0.05 (–)  Statistical significance was considered when p < 0.05. SPSS version 20 was use
¶24 p = 0.001 (T2)  etric characteristics and lung function are described in Table 1.p = 0.001 (Table 2). At rest, HR w
¶24 p = 0.003 (T2)  tically higher in AG (93 ± 13 bpm) compared to CG (86 ± 13 bpm), p = 0.003, although at exercise pe
¶24 p = 0.06 (T2)  there was no statistically significant different between groups, p = 0.06 (Table 2). HRR was worse
¶24 p = 0.001 (T2)  rease after exercise (79 ± 15 bpm) compared to CG (69 ± 12 bpm), p = 0.001.
¶25 p = 0.014 (–)  thma groups had lower ΔHRR compared to the CG (severe x control, p = 0.014 and mild x control, p = 
¶25 p = 0.013 (–)  pared to the CG (severe x control, p = 0.014 and mild x control, p = 0.013). (Fig. 1).Fig. 1Heart r
¶25 p = 0.01 (–)  te asthma: GINA Step 3; and severe asthma: GINA Steps 4 and 5. * p = 0.01 vs control group
¶26 p = 0.01 (–)  te asthma: GINA Step 3; and severe asthma: GINA Steps 4 and 5. * p = 0.01 vs control group
¶27 p = 0.02 (–)  up (> 19) and with partially or uncontrolled asthma group (≤19), p = 0.02. However, there was no d
¶27 p = 0.56 (–)  control asthma group and partially or uncontrolled asthma group (p = 0.56) (Fig. 2).Fig. 2Heart ra
¶27 p = 0.01 (–)  ACT over 19, and poor or uncontrolled asthma: ACT / C-ACT ≤19. * p = 0.01 vs control group
¶28 p = 0.01 (–)  ACT over 19, and poor or uncontrolled asthma: ACT / C-ACT ≤19. * p = 0.01 vs control group
¶29 p = 0.39 (–)   did not correlate significantly with distance walked (r = 0.09, p = 0.39), asthma severity (r = -
¶29 p = 0.53 (–)  istance walked (r = 0.09, p = 0.39), asthma severity (r = -0.07, p = 0.53) and asthma control (r =
¶29 p = 0.11 (–)  hma severity (r = -0.07, p = 0.53) and asthma control (r = 0.17, p = 0.11). Similarly, in the CG, 
¶29 p = 0.40 (T1)  ad no statistically significant correlation with ΔHRR (r = 0.12, p = 0.40).
¶30 p = 0.05 (–)   to the control group (n = 44), the post hoc power was 99%, with p = 0.05. According to the asthma
¶30 p = 0 (–)   to the control group (n = 44), the post hoc power was 98%, with p = 0 .05.
```

</details>

<details><summary>32 · PMC11523604 · 14 expressions</summary>

```text
¶39 P < 0.001 (T2,T3)  e one hour after the intervention compared to the control group (P < 0.001). In addition, the mean 
¶39 P = 0.003 (T3)  roup (P < 0.001). In addition, the mean pain intensity one hour (P = 0.003) and three hour after th
¶39 P = 0.040 (T3)  sity one hour (P = 0.003) and three hour after the intervention (P = 0.040), as well as the mean fe
¶39 P < 0.001 (T2,T3)   as well as the mean fear score one hour after the intervention (P < 0.001), two hours after delive
¶39 P = 0.018 (T3)  ur after the intervention (P < 0.001), two hours after delivery (P = 0.018), and 4-5 weeks after de
¶39 P < 0.001 (T2,T3)   hours after delivery (P = 0.018), and 4-5 weeks after delivery (P < 0.001) in the magnesium sulfat
¶40 P = 0.116 (T3)  ntrol group, the differences were not statistically significant (P = 0.116). Furthermore, no statis
¶40 P = 0.94 (–)  etween the two groups in terms of the mean length of the second (P = 0.94) and third (P = 0.29) st
¶40 P = 0.29 (–)   in terms of the mean length of the second (P = 0.94) and third (P = 0.29) stages of labor, as wel
¶40 P = 0.19 (–)   0.29) stages of labor, as well as the birth satisfaction score (P = 0.19), hemoglobin level (P = 
¶40 P = 0.30 (T3)  ll as the birth satisfaction score (P = 0.19), hemoglobin level (P = 0.30), and hematocrit level (
¶40 P = 0.21 (–)  e (P = 0.19), hemoglobin level (P = 0.30), and hematocrit level (P = 0.21) assessed at 12-24 h aft
¶41 P = 0.001 (T2,T3)  gnesium sulfate group than in the control group (63 vs. 125 min, P = 0.001). Additionally, the magn
¶41 P < 0.01 (–)  r (38.8% vs. 16.3%) and the second stage (32.6% vs. 16.3%) (both P < 0.01).
```

</details>

<details><summary>33 · PMC9930691 · 5 expressions</summary>

```text
¶20 p=0.76 (T1)  OL groups had 43 patients with greater than three comorbidities (p=0.76). The lower limb was fou
¶20 p=0.001 (T1)  kers in the intervention group (50%) vs. the control group (75%) p=0.001. The mean duration of sy
¶22 p=0.005 (T2)  .83 ± 0.79 days) compared to the control arm (2.48 ± 0.82 days), p=0.005. Healthy granulation tis
¶22 p=0.226 (T2)  action rate between the two groups did not differ significantly (p=0.226). The intervention group
¶22 p=0.000 (T2)  23 ± 4.45) in contrast to the control group (28.38 ± 7.06 days), p=0.000. See Table 2 for further
```

</details>

<details><summary>34 · PMC8861953 · 13 expressions</summary>

```text
¶5 P = 0.85 (T2)  oups, respectively (relative risk [RR], 0.99; 95% CI, 0.87-1.12; P = 0.85). However, the probabili
¶5 P = 0.001 (T2,T3)  ly lower in the intervention group (RR, 0.69; 95% CI, 0.55-0.85; P = 0.001). There were no improvem
¶5 P = 0.06 (T2)  as lower in the intervention group (RR, 0.72; 95% CI, 0.51-1.02; P = 0.06).
¶28 P = 0.85 (T2)  udy period (relative risk [RR] for successful cannulation, 0.99; P = 0.85). Adjustment for clinica
¶30 P < 0.001 (T2,T3)  nt, -0.27), and this intervention effect was highly significant (P < 0.001). Defining the upper ter
¶30 P = 0.001 (T2,T3)  he intervention group compared with the control group (RR, 0.69; P = 0.001). Adjustment for the sam
¶30 P = 0.30 (T2)  annulations did not improve in the intervention group (RR, 0.90; P = 0.30).Figure 4Patient-reporte
¶32 P = 0.06 (T2)  sted RRs for painful cannulation of 0.72 and 0.66, respectively (P = 0.06 and P = 0.04). On the co
¶32 P = 0.04 (T2)  painful cannulation of 0.72 and 0.66, respectively (P = 0.06 and P = 0.04). On the continuous scal
¶32 P = 0.09 (T3)  decreased the mean pain with 0.28 and 0.52 points, respectively (P = 0.09 and P = 0.001).Figure 5P
¶32 P = 0.001 (T2,T3)   mean pain with 0.28 and 0.52 points, respectively (P = 0.09 and P = 0.001).Figure 5Probability of 
¶32 P < 0.05 (T3)  fidence intervals (n = 1,269). Abbreviation: Pr, probability. ∗, P < 0.05.
¶33 P < 0.05 (T3)  fidence intervals (n = 1,269). Abbreviation: Pr, probability. ∗, P < 0.05.
```

</details>

<details><summary>35 · PMC13617206 · 10 expressions</summary>

```text
¶2 P < .0001 (T3)  test of cure visit, ToC) compared to 36.6% in the vehicle group (P < .0001). A comparable effect wa
¶2 P < .0001 (T3)   in the finafloxacin group versus 7.0 days in the vehicle group (P < .0001), and thus markedly shor
¶33 P < .0001 (T3)  pared to 36.6% (98 of 268) of the patients in the vehicle group (P < .0001; Table 3). A significant
¶33 P < .0001 (T3)  (169 of 292) for finafloxacin and 26.5% (71 of 268) for vehicle (P < .0001). This difference was no
¶34 P = .24 (–)  l cure compared to 49 out of 79 patients with an otowick (64.5%; P = .24). Clinical cure rates in
¶34 P = .89 (–)   36.1% (66 of 183) without and 37.6% (32 of 85) with an otowick (P = .89). In the overall ITT pop
¶43 P < .0001 (T3)  d to 7.0 days in the vehicle group (n = 253; 95% CI: [2.0, 4.5]; P < .0001; Figure 3).
¶47 P < .0001 (T3)   versus 7.1 days in the vehicle group, a difference of 2.2 days (P < .0001).
¶48 P < .0001 (T3)  locity of ear pain resolution versus 69.0% in the vehicle group (P < .0001) and they reported a sig
¶48 P < .0001 (T3)  esolution of symptoms like itching or a stopped-up feeling (each P < .0001).
```

</details>

<details><summary>36 · PMC5857106 · 19 expressions</summary>

```text
¶2 p = 0.189 (T3)  % CI 0.1-6.0%) in the Pf-PQ1 arm; (HR = 0.25 [95% CI 0.03-2.38], p = 0.189). The corresponding risk
¶2 p = 0.212 (T3)  (95% CI 1.3-19.4%) in the Pv-PQ14 arm (HR 0.36 [95% CI 0.1-2.0], p = 0.212). Two (0.9%) patients ha
¶2 p < 0.001 (T5)  on between spectrophotometry and Biosensor™ was low (rs = 0.330, p < 0.001).
¶38 p = 0.203 (–)   treated with Pf-PQ1; Hazard Ratio HR = 0.26 [95% CI 0.03-2.47], p = 0.203.
¶39 p = 0.092 (–)  % (95% CI 0.1-6.0%) in the Pf-PQ14 (HR = 0.19 [95 CI 0.02-1.67], p = 0.092); Fig. 2. PCR demonstrat
¶39 p = 0.188 (–)  9%) and 3.8% (1.2-11.2%) on day 42 (HR = 0.25 [95 CI 0.03-2.38], p = 0.188) for the Pf-noPQ arm. Si
¶39 p > 0.05 (–)  en sites for the individual arms did not vary significantly (all p > 0.05). No patients initially 
¶41 p = 0.046 (T3)  pared to 0% in those treated with AS/SP plus 14 days primaquine; p = 0.046. At day 42 the respectiv
¶41 p = 0.212 (T3)  95% CI 1.3-19.4%] in the Pv-PQ14 arm; HR 0.36, [95% CI 0.1-2.0], p = 0.212 (Fig. 2). There was no d
¶43 p = 0.003 (–)  in patients of the same arm who received higher treatment doses (p = 0.003). No significant differe
¶44 p = 0.015 (–)  .1 to + 7.7 to 4.6, range -23.1 to + 50.0) over the same period; p = 0.015 (Fig. 3). A total of 1.7
¶44 p = 0.316 (T1)  e this was not the case for any patient with P. vivax infection (p = 0.316).Fig. 3Fractional change
¶46 p = 0.007 (T4)  compared to 13.2% (IQR 0.0 to 23.9) after treatment with Pf-PQ1; p = 0.007. In patients with P. viv
¶46 p = 0.106 (T4)  .0 to 15.4) in vivax patients treated with primaquine (Pv-PQ14); p = 0.106. None of the patients in
¶47 p = 0.155 (–)   those with Pf-noPQ; relative risk = 0.820 [95% CI 0.631-1.065], p = 0.155. The corresponding relat
¶47 p = 0.808 (–)   to patients from the Pv-noPQ arm was 0.943 [95% CI 0.592-1.50], p = 0.808. No serious adverse even
¶48 p < 0.001 (T5)   was 9.7 U/gHb, compared to 7.9 U/gHb derived by the Biosensor™ (p < 0.001). By spectrophotometry 2
¶50 p < 0.001 (T5)   between the activity recorded by the two assays was rs = 0.330 (p < 0.001), with a mean difference
¶56 p = 0.212 (T3)  primaquine although this did not reach statistical significance (p = 0.212); Table 3. A longer foll
```

</details>

<details><summary>37 · PMC7974321 · 29 expressions</summary>

```text
¶14 p = 0.001 (–)  during the 1st month of life (analysis of similarities [ANOSIM], p = 0.001; Figures 3A-3D). Lactoba
¶14 p = 0.001 (–)  ping) also affected the bacterial community composition (ANOSIM; p = 0.001). The difference between
¶14 p = 0.001 (–)  er stratifying the data according to the inclusion site (ANOSIM; p = 0.001). At PMW36 and 2 years, 
¶14 p < 0.001 (–)  lacebo (Pl). PMW36, post-menstrual week 36; w, week; y, year. ∗∗∗p < 0.001, ∗∗p < 0.01, and ∗p < 0.
¶14 p < 0.01 (–)  PMW36, post-menstrual week 36; w, week; y, year. ∗∗∗p < 0.001, ∗∗p < 0.01, and ∗p < 0.05 with Mann
¶14 p < 0.05 (–)  strual week 36; w, week; y, year. ∗∗∗p < 0.001, ∗∗p < 0.01, and ∗p < 0.05 with Mann-Whitney U test
¶14 p < 0.01 (–)  t significantly contributed to the variance explained (envfit(); p < 0.01 and R2 > 0.3) were class
¶14 p < 0.01 (–)  nce of L. reuteri DSM 17938 (qPCR data) significantly (envfit(); p < 0.01 and R2 > 0.3) correlated
¶14 p < 0.001 (–)  gestational age using the standard deviation score (Z score). ∗∗∗p < 0.001 with ANOSIM and p value 
¶16 p < 0.001 (–)  lacebo (Pl). PMW36, post-menstrual week 36; w, week; y, year. ∗∗∗p < 0.001, ∗∗p < 0.01, and ∗p < 0.
¶16 p < 0.01 (–)  PMW36, post-menstrual week 36; w, week; y, year. ∗∗∗p < 0.001, ∗∗p < 0.01, and ∗p < 0.05 with Mann
¶16 p < 0.05 (–)  strual week 36; w, week; y, year. ∗∗∗p < 0.001, ∗∗p < 0.01, and ∗p < 0.05 with Mann-Whitney U test
¶19 p < 0.01 (–)  t significantly contributed to the variance explained (envfit(); p < 0.01 and R2 > 0.3) were class
¶20 p < 0.01 (–)  nce of L. reuteri DSM 17938 (qPCR data) significantly (envfit(); p < 0.01 and R2 > 0.3) correlated
¶20 p < 0.001 (–)  gestational age using the standard deviation score (Z score). ∗∗∗p < 0.001 with ANOSIM and p value 
¶22 p = 0.01 (–)  tive abundance between the L. reuteri and placebo groups (LEfSE; p = 0.01; Table S3).
¶24 p = 0.01 (–)  tive abundance between the L. reuteri and placebo groups (LEfSE; p = 0.01; Table S3).
¶27 p < 0.001 (–)  d to the placebo group (Figure 5A; Fisher’s exact test; adjusted p < 0.001). At 2 years, the strain
¶27 p < 0.001 (–)  iple comparisons with the method from Benjamini and Hochberg. ∗∗∗p < 0.001; ∗∗p < 0.01.
¶27 p < 0.01 (–)  ons with the method from Benjamini and Hochberg. ∗∗∗p < 0.001; ∗∗p < 0.01.
¶32 p < 0.001 (–)  iple comparisons with the method from Benjamini and Hochberg. ∗∗∗p < 0.001; ∗∗p < 0.01.
¶32 p < 0.01 (–)  ons with the method from Benjamini and Hochberg. ∗∗∗p < 0.001; ∗∗p < 0.01.
¶33 p < 0.01 (–)  gnificantly more relatively abundant in the sepsis group (LEfSE; p < 0.01).
¶34 p = 0.007 (–)  ated to microbial diversity at 1 week (simple linear regression; p = 0.007; adjusted R2 = 0.06; A) 
¶34 p = 0.035 (–)   A) and microbial richness at 2 weeks (simple linear regression; p = 0.035; adjusted R2 = 0.03; B).
¶34 p < 0.05 (–)   (head) and weight (weight) growth rate significantly (envfit(); p < 0.05 and R2 0.1-0.2) correlat
¶36 p = 0.007 (–)  ated to microbial diversity at 1 week (simple linear regression; p = 0.007; adjusted R2 = 0.06; A) 
¶36 p = 0.035 (–)   A) and microbial richness at 2 weeks (simple linear regression; p = 0.035; adjusted R2 = 0.03; B).
¶37 p < 0.05 (–)   (head) and weight (weight) growth rate significantly (envfit(); p < 0.05 and R2 0.1-0.2) correlat
```

</details>

<details><summary>38 · PMC13895519 · 10 expressions</summary>

```text
¶2 P = .026 (T2)  r failure to achieve viral suppression, 0.27; 95% CI, 0.08-0.86; P = .026). The effect of LA CAB+R
¶16 P < .05 (–)  d-rank test. Statistical significance was defined as a two-sided P < .05 except for within-group 
¶16 P < .05 (–)   load comparisons between Weeks 24 and 52, for which a one-sided P < .05 was used.
¶22 P = .026 (T2)  ayed-switch group for both HIV-1 RNA <200 copies/mL (88% vs 55%; P = .026) and <50 copies/mL (76% 
¶22 P = .022 (T2)   copies/mL (88% vs 55%; P = .026) and <50 copies/mL (76% vs 40%; P = .022) (Table 2). Figure 2 sho
¶22 P = .007 (T2)  gher in the delayed-switch group than in the immediate LA group (P = .007); this difference resolv
¶22 P = .032 (–)  hin-group reduction in HIV-1 RNA levels between Weeks 24 and 52 (P = .032).
¶23 P = .007 (T2)  nificantly lower HIV-1 RNA levels than the delayed-switch group (P = .007, Mann-Whitney U test). F
¶23 P = .032 (–)  oup reduction in viral loads was observed by Week 52 (W = 19.00, P = .032, Wilcoxon signed-rank te
¶34 P = .055 (T2)   the PP analysis reached only marginal statistical significance (P = .055). These constraints refl
```

</details>

<details><summary>39 · PMC9545224 · 20 expressions</summary>

```text
¶0 p > .05 (–)   both groups (A: by 6.67 log10 IU/ml vs. B: by 6.74 log10 IU/ml; p > .05) at Week 240. Patients w
¶0 p > .05 (–)   at Week 240 were similar between groups (A:91.55% vs. B:87.88%; p > .05). Both groups achieved s
¶0 p > .05 (–)  r HBeAg seroconversion rates at week 240 (A:26.98% vs. B:20.97%; p > .05). Both groups achieved s
¶0 p > .05 (–)  ps achieved similar normalization of ALT (A:87.32% vs. B:83.61%; p > .05) at Week 240 (p > .05). 
¶0 p > .05 (–)  rmalization of ALT (A:87.32% vs. B:83.61%; p > .05) at Week 240 (p > .05). For the HBeAg-negative
¶0 p > .05 (–)   both groups (A: by 6.05 log10 IU/ml vs. B: by 6.10 log10 IU/ml; p > .05) at Week 240. Patients w
¶0 p > .05 (–)  ps achieved similar normalization rates (A:90.91% vs. B: 95.45%; p > .05) of ALT at Week 240 (p >
¶0 p > .05 (–)  tion rates (A:90.91% vs. B: 95.45%; p > .05) of ALT at Week 240 (p > .05). In conclusion, long-te
¶33 p > .05 (–)   from baseline to Week 216(A: by 6.65 vs. B: by 6.66 log10IU/ml, p > .05) and 240 (A: by 6.67 vs.
¶33 p > .05 (–)  0IU/ml, p > .05) and 240 (A: by 6.67 vs. B: by 6.74 log10 IU/ml, p > .05) were similar in group A
¶33 p > .05 (–)  he HBV DNA undetectable rates were 91.55% in group A and 87.88% (p > .05) in group B at Week 240 
¶34 p > .05 (–)  was comparable at Weeks 216 (A: by 6.06 vs. B: 6.06 log10 IU/ml, p > .05) (Table 1) and 240 (A: b
¶34 p > .05 (–)   p > .05) (Table 1) and 240 (A: by 6.05 vs. B: 6.10 log10 IU/ml, p > .05) (Table 2). The HBV DNA 
¶35 p < .05 (–)  loss rates at Week 240 between groups A and B (54.41% vs 31.25%, p < .05). However, HBeAg serocon
¶36 p > .05 (–)   achieved similar normalization of ALT (A: 87.32% vs. B: 83.61%; p > .05) at Week 240 (p > .05) (
¶36 p > .05 (–)  alization of ALT (A: 87.32% vs. B: 83.61%; p > .05) at Week 240 (p > .05) (Table 4). For the HBeA
¶36 p > .05 (–)  LT normalization rates were comparable (A: 90.91% vs. B: 95.45%; p > .05) at Week 240 as well.
¶38 p > .05 (–)  s similar in both groups (12.6% in group A and 16.0% in group B, p > .05). Overall, 2 and 4 cases
¶38 p > .05 (–)  n (AR), all of which were mild, occurred in group A and group B (p > .05), respectively. AR inclu
¶39 p > .05 (–)  Three and 2 cases of SAE occurred in group A and group B (p > .05), respectively. Subjects
```

</details>

<details><summary>41 · PMC10721780 · 7 expressions</summary>

```text
¶2 p = 0.82 (T2)   Care: 12 [1-42]%, oXiris: 21 [10-51]%, Toraymyxin: 23 [10-36]%, p = 0.82). Furthermore, no differ
¶2 p = 0.58 (T2)   observed neither for reduction of inflammatory cytokine levels (p = 0.58), nor for vasopressor we
¶2 p = 0.95 (–)  mmatory cytokine levels (p = 0.58), nor for vasopressor weaning (p = 0.95) or reversal of organ in
¶2 p = 0.22 (–)   for vasopressor weaning (p = 0.95) or reversal of organ injury (p = 0.22).
¶23 p < 0.05 (–)   and the Chi-squared test for categorical variables. A two-sided p < 0.05 was considered statistic
¶29 p = 0.82 (T2)  e Toraymyxin arm, as such no difference between arms was patent (p = 0.82). Regarding the reductio
¶29 p = 0.9 (–)  %) group, statistical significance between groups was not given (p = 0.9).
```

</details>

<details><summary>42 · PMC8840549 · 7 expressions</summary>

```text
¶2 p = 0.04 (T2)  fference in the rate of positive urine cultures favored Group A (p = 0.04). At 30-days follow-up, 
¶2 p = 0.02 (T2)  core (6 [IQR 3-11] versus 10 [5-13], Group A vs B, respectively, p = 0.02). Urinalysis parameters 
¶23 p value < 0.05 (–)  Significance level was set at p value < 0.05. Statistical analysis wa
¶29 p = 0.04 (T2)  tistically significant difference was found in favor of Group A (p = 0.04) (Table 2 and Fig. 3). F
¶31 p = 0.6 (T1,T2)  .2%) versus 24/55 (43.6%), Group A versus Group B, respectively, p = 0.6).
¶32 p = 0.02 (T2)   (6 [IQR 3-11] versus 10 [IQR 5-13], Group A vs B, respectively, p = 0.02). Figure 4 detailed the 
¶32 p = 0.01 (–)  till had moderate-to-severe symptoms (2/19 had severe symptoms) (p = 0.01). Urinalysis parameters 
```

</details>

<details><summary>43 · PMC8371509 · 25 expressions</summary>

```text
¶3 P = 0.046 (T3)  2) were significantly longer than those of group A (3.50 ± 1.51; P = 0.046) or B (4.85 ± 1.68; P < 
¶3 P < 0.001 (–)  han those of group A (3.50 ± 1.51; P = 0.046) or B (4.85 ± 1.68; P < 0.001). The FI incidence of gr
¶3 P = 0.009 (T3)  up C (16.5%) was higher than that of group A (5.0%) or B (8.7%) (P = 0.009). No difference in the i
¶3 P < 0.05 (–)  rkers of group B were significantly lower than those of group A (P < 0.05) on the 7th day of feedi
¶3 P < 0.05 (–)  min and IL-6 levels of group A were lower than those of group B (P < 0.05) on the 7th day of feedi
¶18 P < 0.05 (–)  tates) software was used for statistical analyses, and two-sided P < 0.05 was considered statistic
¶20 P = 0.046 (T3)  ) were significantly longer than those of groups A (3.50 ± 1.51; P = 0.046) and B (4.85 ± 1.68; P <
¶20 P < 0.001 (–)  n those of groups A (3.50 ± 1.51; P = 0.046) and B (4.85 ± 1.68; P < 0.001) (Figure 2B). However, n
¶20 P = 0.077 (–)  ver, no difference in the days was found between groups A and B (P = 0.077). Figure 2C shows the di
¶20 P < 0.001 (–)  y lower than those of group C during the 7 d of enteral feeding (P < 0.001). The daily intakes of g
¶20 P < 0.01 (–)  lower than those of group B from the 2th day of enteral feeding (P < 0.01). The daily intakes of g
¶20 P < 0.05 (–)  lower than those of group C from the 3th day of enteral feeding (P < 0.05).
¶22 P = 0.019 (T2)   A was significantly lower than that of group C (11.8% vs 52.6%, P = 0.019). However, no difference
¶22 P = 0.658 (–)  o difference in the proportion was found between groups B and A (P = 0.658) or C (P = 0.057). Table
¶22 P = 0.057 (–)  he proportion was found between groups B and A (P = 0.658) or C (P = 0.057). Table 3 shows the diff
¶22 P = 0.009 (T3)  tion. Although the total frequency of FI symptoms was different (P = 0.009) among the three groups,
¶22 P = 0.046 (T3)  ference in the incidence of single symptom (except for diarrhea, P = 0.046) was found. Moreover, th
¶23 P < 0.05 (–)  iFABP of group B were significantly lower than those of group A (P < 0.05) on the 7th day of feedi
¶23 P > 0.05 (–)  merically lower than those of group A on the 7th day of feeding (P > 0.05). Figure 4 shows the dif
¶23 P = 0.031 (–)  s lower than those of groups B (71.09 ± 20.23 vs 103.33 ± 40.45, P = 0.031) and C (71.09 ± 20.23 vs
¶23 P = 0.008 (–)  3.33 ± 40.45, P = 0.031) and C (71.09 ± 20.23 vs 110.62 ± 37.05, P = 0.008) on the 7th day of feedi
¶23 P = 0.028 (–)  as higher than that of group B (115.54 ± 72.37 vs 62.00 ± 35.59, P = 0.028) on the 7th day of feedi
¶23 P = 0.126 (–)  o difference in the IL-6 level was found between groups B and C (P = 0.126). No significant differe
¶27 P > 0.05 (–)  ACHE II scores or SOFA scores were found among the three groups (P > 0.05; Figure 5A and B). As sh
¶27 P > 0.05 (–)   incidence, or 28-d mortality were found among the three groups (P > 0.05). The results of surviva
```

</details>

<details><summary>44 · PMC6977765 · 3 expressions</summary>

```text
¶2 p = 0.062 (T4)  nd being seizure-free at month 4 (OR: 1.652, 95% CI 0.975-2.799; p = 0.062). There was no significa
¶26 p-value ≥ 0.8 (–)   We reduced the size of the model by excluding covariates with a p-value ≥ 0.8, and consequently assess
¶38 p = 0.062 (T4)  d being seizure-free at month 4 (OR: 1.652, 95% CI: 0.975-2.799; p = 0.062) (Table 4).
```

</details>

<details><summary>45 · PMC8215102 · 4 expressions</summary>

```text
¶2 p = 0.04 (T1)  3%) individuals in placebo group [OR = 2.6, (95% CI: 1.01-6.84), p = 0.04]. Relative risk was 2.29
¶2 p = 0.3 (T1)  venous rehydration occurred in one patient in the placebo group (p = 0.3). We observed no adverse
¶28 p = 0.071 (T4)   of bLf usage on gender, antibiotic preparation, or route given (p = 0.071, 0.880, 0.059, and 0.270
¶28 p = 0.012 (T4)   children developed AAD less often (OR = 1.4; 95% CI: 1.07-1.74; p = 0.012).
```

</details>

<details><summary>46 · PMC6776830 · 3 expressions</summary>

```text
¶32 P<0.001 (–)  in the per protocol and modified intention to treat populations (P<0.001, log rank test; fig 2). 
¶32 P=0.48 (–)   groups for time to relief of fever recorded in patient diaries (P=0.48, log rank test).
¶35 P<0.05 (–)  99) and 100% (53%-100%, 3.2%-96.8%) in the 10 day group (n=190) (P<0.05). During the telephone f
```

</details>

<details><summary>47 · PMC10553160 · 14 expressions</summary>

```text
¶2 P < .05 (–)  group were significantly better than those in the control group (P < .05). The SAS and SDS scores
¶2 P < .05 (–)  ention were significantly lower than those of the control group (P < .05). After intervention, th
¶2 P < .05 (–)   group were significantly lower than those in the control group (P < .05).
¶14 P < .05 (–)  e represented as mean ± standard deviation, and t test was used. P < .05 was defined as the stand
¶16 P > .05 (–)  ion scores between the 2 groups of patients before intervention (P > .05). After intervention, th
¶16 P < .05 (–)   the control group, with a statistically significant difference (P < .05).
¶17 P > .05 (–)  ifference between the 2 groups in fertility and blastocyst rate (P > .05). The clinical pregnancy
¶17 P = .002 (T2)  control group, and the difference was statistically significant (P = .002).
¶18 P > .05 (–)  gnificant difference in SAS and SDS scores between the 2 groups (P > .05). After intervention, th
¶18 P < .05 (–)   the control group, with a statistically significant difference (P < .05) (Table 3).
¶19 P > .05 (–)  d proteins between the 2 groups of patients before intervention (P > .05). After intervention, th
¶19 P < .001 (T4)   the study group was significantly lower than the control group (P < .001) (Table 4).
¶20 P > .05 (–)  CRP levels between the 2 groups of patients before intervention (P > .05). After intervention, th
¶20 P < .05 (–)   the study group was significantly lower than the control group (P < .05).
```

</details>

<details><summary>48 · PMC11917019 · 16 expressions</summary>

```text
¶2 p < 0.001 (T3,T4)  on of Han scores was significantly different between the groups (p < 0.001). In the midazolam group
¶2 p = 0.03 (T3)   in 91.7% of the midazolam group and 61.1% of the control group (p = 0.03).
¶41 p = 0.117 (–)  idazolam group and 2.66 mg/kg (0.19 mg/kg) in the control group (p = 0.117).
¶44 p < 0.001 (T3,T4)  an scale results was significantly different between the groups (p < 0.001). A Han score of 1 was d
¶44 p = 0.03 (T3)  nce in the distribution of Han scale results between the groups (p = 0.03). In the sub-group of ov
¶45 p = 0.53 (T2)  e no significant associations were found in the midazolam group (p = 0.53), there was seen to be a
¶45 p = 0.02 (–)  way use was 31.1% in males and 66.7% in females (Han score two) (p = 0.02). No significant correla
¶45 p > 0.05 (T2)  ed in the groups between age and difficulty in mask ventilation (p > 0.05). The age of patients wi
¶45 p = 0.92 (–)  ores 1 and 2 or Han scores 2 and 3 did not differ significantly (p = 0.92, p = 0.29, respectively)
¶45 p = 0.29 (T2)   2 or Han scores 2 and 3 did not differ significantly (p = 0.92, p = 0.29, respectively).
¶46 p < 0.001 (T3,T4)  ignificantly different between the control and midazolam groups (p < 0.001, p < 0.001, Table 4). Th
¶46 p < 0.001 (T3,T4)  y different between the control and midazolam groups (p < 0.001, p < 0.001, Table 4). The MOAA/S an
¶48 p < 0.001 (T3,T4)  re and after anesthesia induction (104 (72-150) vs. 95 (65-130), p < 0.001, 109.5 (75-144) vs. 104 
¶48 p < 0.001 (T3,T4)  , p < 0.001, 109.5 (75-144) vs. 104 (72-150) vs. 109.5 (75-144), p < 0.001, respectively). A decrea
¶48 p = 0.72 (–)  ed between the groups in respect of the changes in these values (p = 0.72, p = 0.4, respectively).
¶48 p = 0.4 (–)   the groups in respect of the changes in these values (p = 0.72, p = 0.4, respectively).
```

</details>

<details><summary>49 · PMC13091607 · 12 expressions</summary>

```text
¶2 p = 0.51 (–)   did not differ between neonates with and without hypoglycemia ( p = 0.51). This persisted in a ne
¶2 p = 0.29 (T1)   persisted in a neonatal intensive care unit-admitted subgroup ( p = 0.29). Participants who stopp
¶2 p = 0.76 (–)  ho stopped breastfeeding did so on average at 2.6 to 2.8 weeks ( p = 0.76).
¶19 p = 0.003 (–)  e postpartum survey were more likely to be Hispanic (57 vs. 37%, p = 0.003) than those who did not;
¶19 p < 0.0001 (T1)  ypoglycemia were born at earlier gestation (36.5 vs. 37.6 weeks, p < 0.0001), more likely to deliver
¶19 p = 0.04 (–)  0001), more likely to deliver via cesarean (73 vs. 58% cesarean, p = 0.04), have received antenata
¶19 p = 0.001 (T1)  ave received antenatal corticosteroids (81% no steroids vs. 93%, p = 0.001), and be admitted to the
¶19 p < 0.0001 (T1)  ds vs. 93%, p = 0.001), and be admitted to the NICU (64 vs. 19%, p < 0.0001) with longer hospital st
¶19 p < 0.0001 (T1)  64 vs. 19%, p < 0.0001) with longer hospital stay (4 vs. 2 days, p < 0.0001). There were no differen
¶20 p = 0.51 (–)   neonates with and without neonatal hypoglycemia, respectively ( p = 0.51, Fig. 2 ). This remained
¶20 p = 0.29 (T1)   This remained true in a subanalysis of NICU-admitted neonates ( p = 0.29). Participants who stopp
¶20 p = 0.76 (–)  lycemia group and 2.8 ± 2.2 weeks in the no hypoglycemia group ( p = 0.76, Fig. 2 ). Participants 
```

</details>

<details><summary>50 · PMC5803606 · 30 expressions</summary>

```text
¶2 P = 0.0013 (–)  ed weight, but the TMN group gained comparatively more fat mass (P = 0.0013). Reductions in systolic
¶2 P = 0.0418 (–)  re fat mass (P = 0.0013). Reductions in systolic blood pressure (P = 0.0418) and secondary endpoints
¶2 P = 0.0217 (–)   pressure (P = 0.0418) and secondary endpoints of triglycerides (P = 0.0217) and exercise-induced fa
¶2 P = 0.0223 (–)  ints of triglycerides (P = 0.0217) and exercise-induced fatigue (P = 0.0223) and dyspnoea (P = 0.038
¶2 P = 0.0382 (–)   0.0217) and exercise-induced fatigue (P = 0.0223) and dyspnoea (P = 0.0382), and increases in high-
¶2 P = 0.0254 (–)   0.0382), and increases in high-density lipoprotein cholesterol (P = 0.0254), were observed in the T
¶17 P < 0.1 (–)  s a factor, for efficacy endpoints in which treatment effects of P < 0.1 were observed in one or 
¶18 P ≤ 0.05 (–)  All tests were two-sided, and P ≤ 0.05 was considered significa
¶19 P > 0.1 (–)  ignificantly, higher in the TMN group than the comparator group (P > 0.1). A greater proportion o
¶22 P = 0.0118 (–)  ed in the TMN but not the comparator group (-12.7 vs. +0.2 mmHg; P = 0.0118); this difference remain
¶22 P = 0.0418 (–)  ence remained significant after correction for disease severity (P = 0.0418). Mean diastolic BP decr
¶22 P = 0.2445 (–)  ce in mean diastolic BP was not significant (-3.9 vs. +0.8 mmHg; P = 0.2445). Physical examination o
¶23 P = 0.0013 (–)  ificantly more FM than the comparator group (+1.87 vs. +0.60 kg; P = 0.0013), and a difference was e
¶23 P = 0.0013 (–)  5). This difference remained after adjustment for COPD severity (P = 0.0013).
¶24 P = 0.0223 (–)  e 2A). When accounting for COPD severity, reductions in fatigue (P = 0.0223) and dyspnoea (P = 0.038
¶24 P = 0.0382 (–)   COPD severity, reductions in fatigue (P = 0.0223) and dyspnoea (P = 0.0382) in the TMN group were b
¶25 P < 0.05 (–)  stimated by analysis of covariance adjusted for baseline value. *P < 0.05 for the TMN vs. isocalor
¶28 P = 0.0226 (–)  fferences in LDL and triglycerides were significant before (LDL: P = 0.0226; triglycerides: P = 0.02
¶28 P = 0.0286 (–)  cerides were significant before (LDL: P = 0.0226; triglycerides: P = 0.0286) and after correcting fo
¶28 P = 0.0325 (–)  erides: P = 0.0286) and after correcting for COPD severity (LDL: P = 0.0325; triglycerides: P = 0.02
¶28 P = 0.0217 (–)  er correcting for COPD severity (LDL: P = 0.0325; triglycerides: P = 0.0217), whereas differences in
¶28 P = 0.0254 (–)  ifferences in HDL levels were significant only after correction (P = 0.0254). These changes were evi
¶29 P = 0.0592 (–)  erence was not significant when accounting for disease severity (P = 0.0592). There were no between-
¶31 P < 0.0001 (–)  nces remained when accounting for disease severity (O3:O6 ratio: P < 0.0001; vitamin D3: P < 0.0001)
¶31 P < 0.0001 (–)  nting for disease severity (O3:O6 ratio: P < 0.0001; vitamin D3: P < 0.0001). At baseline, EPA and D
¶31 P < 0.0001 (–)  hanges were apparent after correcting for disease severity (EPA: P < 0.0001; DHA: P < 0.0001).
¶31 P < 0.0001 (–)  ent after correcting for disease severity (EPA: P < 0.0001; DHA: P < 0.0001).
¶32 P < 0.0001 (–)  stimated by analysis of covariance adjusted for baseline value. *P < 0.0001 for the TMN group vs. th
¶33 P = 0.8381 (–)   and did not differ significantly between the groups by week 12 (P = 0.8381).
¶34 P = 0.3689 (–)  o between-group difference in the change in mean FEV1 over time (P = 0.3689).
```

</details>
