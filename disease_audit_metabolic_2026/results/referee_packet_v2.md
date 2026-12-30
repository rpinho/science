# Cross-Lab Blind Referee Verification Packet v2 (Artifact-Eliminated & Deduplicated)

- Corpus scanned: **3,463** 2024-2026 PMC OA JATS XML articles (diabetes, obesity, GLP-1/semaglutide/tirzepatide)
- Deduplicated candidate findings: **22** across **21** unique DOIs (**17 PRIMARY**, **5 SECONDARY**)
- All 6 Round-1 rejections (Bayesian MCMC posterior mean, reversed-only CI, duplicate detection, and all 3 GRIM hits under potential imputation/missingness) have been REMOVED.
- All Crossref (0 retracted, 0 corrected) and PubPeer (0 flagged) checks verified.

## Referee Instructions
Independently verify every item V01..V22 against the verbatim XML excerpts and raw_sources/xml/{PMCID}.xml if needed.
Output a markdown table: `ID | PMCID | DOI | Verdict (ACCEPT/REJECT) | Attribution | Recomputed Math & 1-line check`.
End with exact counts and `OVERALL_VERDICT: ACCEPT` or `OVERALL_VERDICT: REVISE`.

---

### V01 (PRIMARY) | PMC11907515 | `10.1177/14791641251322909` (2025, *Diab Vasc Dis Res*, 28 citations)
- **Title:** The impact of semaglutide on wound healing in diabetes related foot ulcer patients: A TriNetX database study.
- **Check:** `impossible_ci` / `table_estimate_below_ci`
- **Section:** Table 2.: Postoperative outcomes following diabetes related foot ulcers comparing Cohort A (diabetes related foot ulcers with prev
- **Verbatim XML:** `Row='Wound healing complications' | Col='RR (95% CI)' | Cell='0.728 (1.422, 1.717)'`
- **Audit Note:** Wound healing RR 0.728 contradicts its own 95% CI [1.422, 1.717] (complete directional flip; 5-yr ratio 0.65/0.89=0.730).

### V02 (PRIMARY) | PMC12361273 | `10.1007/s00125-025-06466-8` (2025, *Diabetologia*, 26 citations)
- **Title:** Early worsening of diabetic retinopathy in individuals with type 2 diabetes treated with tirzepatide: a real-world cohort study.
- **Check:** `impossible_ci` / `table_estimate_below_ci`
- **Section:** Table 3: Association between tirzepatide exposure and incidence of new moderate-to-severe NPDR (R2M0, R2M1) or PDR (R3M0, R3M1) i
- **Verbatim XML:** `Row='MAP (mmHg)' | Col='OR (95% CI)' | Cell='0.969 (0.989, 1.000)'`
- **Audit Note:** Tirzepatide study Table 3 prints OR 0.969 (0.989, 1.000), yet beta=-0.031, SE=0.016 gives exp(beta +/- 1.96 SE)=[0.940, 1.000].

### V03 (PRIMARY) | PMC11576767 | `10.1007/s11096-024-01779-x` (2024, *Int J Clin Pharm*, 22 citations)
- **Title:** Efficacy and safety of tirzepatide versus placebo in overweight or obese adults without diabetes: a systematic review and meta-analysis of randomized controlled trials.
- **Check:** `impossible_ci` / `prose_exp_estimate_above_ci`
- **Section:** Abstract
- **Verbatim XML:** `), WC (SMD - 0.91, 95% CI - 1.14 to - 0.69), and BP versus placebo. However, the risk of adverse events such as nausea (OR 4.26, 95% CI 2.60 to 3.81), vomiting (OR 8.35, 95% CI 5.19 to 13.45), and diarrhea (OR 3.57, 95% CI 2.80 to 4.57) was significantly higher for ti`
- **Audit Note:** Tirzepatide meta-analysis prints nausea OR 4.26 (95% CI 2.60 to 3.81) in BOTH Abstract, Results, and Table 3 (4.26 > 3.81).

### V04 (PRIMARY) | PMC11576767 | `10.1007/s11096-024-01779-x` (2024, *Int J Clin Pharm*, 22 citations)
- **Title:** Efficacy and safety of tirzepatide versus placebo in overweight or obese adults without diabetes: a systematic review and meta-analysis of randomized controlled trials.
- **Check:** `impossible_ci` / `prose_exp_estimate_below_ci`
- **Section:** Results
- **Verbatim XML:** `isk of overall adverse events (OR: 1.53, 95% CI: 1.18 to 1.98) and treatment discontinuation induced by adverse events (OR: 3.27, 95% CI: 3.40 to 5.33) was significantly higher among patients who received tirzepatide than placebo. As for the specific adverse events, tir`
- **Audit Note:** Same tirzepatide meta-analysis prints AE discontinuation OR 3.27 (95% CI 3.40 to 5.33); 3.27 < 3.40 (sqrt(3.40*5.33)=4.26, displaced nausea CI).

### V05 (PRIMARY) | PMC11420520 | `10.3389/fphar.2024.1457363` (2024, *Front Pharmacol*, 21 citations)
- **Title:** Glucagon-like peptide-1 receptor agonists (GLP-1 RAs) may reduce the risk of developing cancer-related lymphedema following axillary lymph node dissection (ALND).
- **Check:** `impossible_ci` / `prose_exp_estimate_above_ci`
- **Section:** Results
- **Verbatim XML:** `nd radiation were associated with an increased risk of developing lymphedema (OR 1.90, 95% CI 1.50-2.41, p < 0.0001 and OR 2.01, 95% CI 0.97-1.78, p < 0.0001, respectively).`
- **Audit Note:** Lymphedema study prints OR 2.01 (95% CI 0.97-1.78, p<0.0001) in prose; Table 3 gives [1.69, 2.39] while [0.97, 1.78] belongs to diabetes.

### V06 (PRIMARY) | PMC11668108 | `10.1186/s13195-024-01645-y` (2024, *Alzheimers Res Ther*, 21 citations)
- **Title:** Anti-diabetic agents and the risks of dementia in patients with type 2 diabetes: a systematic review and network meta-analysis of observational studies and randomized controlled trials.
- **Check:** `impossible_ci` / `prose_exp_estimate_below_ci`
- **Section:** Network meta-analyses of RCTs
- **Verbatim XML:** `nificantly altered dementia risks were observed in patients receiving DPP-4i (RR = 1.19, 95%CI, 0.61 to 2.32), SGLT-2i (RR = 0.45, 95%CI, 0.67 to 3.12), GLP-1RA (RR = 1.08, 95%CI, 0.57 to 2.05), TZD (RR = 0.73, 95%CI, 0.09 to 32.74), or sulfonylurea (RR = 1.75, 95%CI, 0`
- **Audit Note:** Dementia/antidiabetic network meta-analysis prints SGLT-2i RR 0.45 (95% CI 0.67 to 3.12); 0.45 < 0.67 (geometric midpoint=1.45).

### V07 (PRIMARY) | PMC11344929 | `10.1186/s12933-024-02393-x` (2024, *Cardiovasc Diabetol*, 16 citations)
- **Title:** Pentoxifylline ameliorates subclinical atherosclerosis progression in patients with type 2 diabetes and chronic kidney disease: a randomized pilot trial.
- **Check:** `impossible_ci` / `table_inverted_ci_bounds`
- **Section:** Table 5: Multivariate logistic regression analysis for variations of CIMT ≥ 0.01 mm with PTF administration and variations in ser
- **Verbatim XML:** `Row='PTF administration' | Col='Unadjusted | OR (95% CI)' | Cell='0.222 (0.75 to 0.659)'`
- **Audit Note:** Cardiovascular Diabetology Table 5 prints OR 0.222 (0.75 to 0.659): inverted CI AND 0.222 outside [0.659, 0.75] (missing zero from 0.075).

### V08 (PRIMARY) | PMC11642503 | `10.4103/ijem.ijem_45_24` (2024, *Indian J Endocrinol Metab*, 16 citations)
- **Title:** Efficacy and Safety of Cagrilintide Alone and in Combination with Semaglutide (Cagrisema) as Anti-Obesity Medications: A Systematic Review and Meta-Analysis.
- **Check:** `impossible_ci` / `prose_estimate_above_ci`
- **Section:** Safety
- **Verbatim XML:** `as similar between the cagrilintide 2.4 mg and the placebo groups. However, the occurrence of injection site reactions [OR 28.04 (95% CI: 1.64, 1.75); P = 0.92], gastrointestinal disorders [OR 0.97 (95% CI: 0.54, 1.75); P = 0.92], nausea [OR 0.97 (95% CI: 0.54, 480.32)`
- **Audit Note:** Cagrilintide 2.4 mg safety prints injection-site reactions OR 28.04 (95% CI 1.64, 1.75; P=0.92): 28.04 > 1.75 AND P=0.92 contradicts CI>1.

### V09 (PRIMARY) | PMC11478413 | `10.3390/nu16193309` (2024, *Nutrients*, 14 citations)
- **Title:** Oral Trehalose Intake Modulates the Microbiota-Gut-Brain Axis and Is Neuroprotective in a Synucleinopathy Mouse Model.
- **Check:** `statcheck_decision_error` / `reported_sig_actually_nonsig`
- **Section:** 3.1. Effect of Genotype and Sugar-Enriched Diet on Mouse Weights and Glycemia
- **Verbatim XML:** `e 2A). PrP-A53T mice had a lower weight gain (+6 g) compared to NC mice, representing a 21% increase in body mass (PrP-A53T mice age factor F (7, 214) = 0.3678, p = 0.0489), and they had a significantly lower weight than the NCs at the ages of 7 m (10.6 g, p = 0.0033), 8 m (11.8 g, p = 0.0014), 9 m (13.6 g, p `
- **Audit Note:** Nutrients mouse weight/glycemia study reports F(7, 214) = 0.3678, p = 0.0489; exact recomputed p = 0.9202 (gross decision error).

### V10 (PRIMARY) | PMC12310450 | `10.3389/fendo.2025.1593134` (2025, *Front Endocrinol (Lausanne)*, 13 citations)
- **Title:** Efficacy and safety of tirzepatide for weight loss in patients with obesity or type 2 diabetes: a systematic review and meta-analysis.
- **Check:** `impossible_ci` / `prose_exp_inverted_ci_bounds`
- **Section:** Meta-analysis of nausea and vomiting
- **Verbatim XML:** `gregated data indicated that patients treated with tirzepatide had a higher incidence of nausea comparing with placebo (OR=3.08, 95%CI:3.74 to 3.46, p<0.0001, Supplementary Figure S3A). For subgroup analysis, 5 mg group exhibited a higher incidence of nausea comparin`
- **Audit Note:** Tirzepatide meta-analysis prints nausea OR=3.08 (95% CI 3.74 to 3.46, p<0.0001): inverted bounds AND 3.08 strictly below both [3.46, 3.74].

### V11 (PRIMARY) | PMC12502889 | `10.5694/mja2.70026` (2025, *Med J Aust*, 11 citations)
- **Title:** Incidence of GLP-1 receptor agonist use by women of reproductive age attending general practices in Australia, 2011-2022: a retrospective open cohort study.
- **Check:** `impossible_ci` / `table_estimate_above_ci`
- **Section:** : 
- **Verbatim XML:** `Row='Concession card holder' | Col='Unadjusted relative risk (95% CI)' | Cell='2.20 (1.94-2.16)'`
- **Audit Note:** Med J Aust prints unadjusted RR 2.20 (95% CI 1.94-2.16): point estimate 2.20 strictly above its own upper bound 2.16.

### V12 (PRIMARY) | PMC11964988 | `10.1111/dom.16253` (2025, *Diabetes Obes Metab*, 8 citations)
- **Title:** Efficacy and safety of once-weekly semaglutide 2.4 mg for weight management in participants from China: A prespecified analysis of the STEP 7 randomized clinical trial.
- **Check:** `impossible_ci` / `prose_exp_estimate_above_ci`
- **Section:** Selected supportive secondary endpoints
- **Verbatim XML:** ` were recorded for 19.0% of participants treated with semaglutide 2.4 mg and 4.8% of participants treated with placebo (OR 4.6; 95% CI 1.6, 3.6; p = 0.0054).`
- **Audit Note:** Semaglutide 2.4 mg trial prints OR 4.6 (95% CI 1.6, 3.6; p=0.0054) in prose; 2x2 counts give OR=4.63 [1.6, 13.6] (missing leading digit).

### V13 (PRIMARY) | PMC12306345 | `10.1136/bmjdrc-2025-004902` (2025, *BMJ Open Diabetes Res Care*, 8 citations)
- **Title:** Evaluating GLP-1 receptor agonists versus metformin as first-line therapy for reducing dementia risk in type 2 diabetes.
- **Check:** `impossible_ci` / `table_estimate_below_ci`
- **Section:** Table 1: Comparison of outcome incidence in patients with type 2 diabetes receiving GLP-1 RAs versus metformin as first-line ther
- **Verbatim XML:** `Row='Cumulative incidence of overall dementia' | Col='AHR (95% CI)' | Cell='0.90 (0.95 to 1.00)'`
- **Audit Note:** GLP-1RA dementia study Table 1 prints AHR 0.90 (0.95 to 1.00), placing 0.90 strictly below its CI; Abstract & Results report 0.90 (0.85 to 0.95).

### V14 (PRIMARY) | PMC11962008 | `10.3389/fspor.2025.1520068` (2025, *Front Sports Act Living*, 6 citations)
- **Title:** Effectiveness and acceptance of virtual reality vs. traditional exercise in obese adults: a pilot randomized trial.
- **Check:** `statcheck_decision_error` / `reported_sig_actually_nonsig`
- **Section:** Physical activity level
- **Verbatim XML:** `cant differences between the pre-intervention and post-intervention scores of the physical activity variable within the intervention group, F(1,38) = 3.66, p = .035, 95% CI [pre: 30.38, 55.82, post: 54.54, 75.76], with the post-intervention scores being higher than the pre-intervention scores. There wer`
- **Audit Note:** Physical activity RCT prints F(1, 38) = 3.66, p = .035; exact p = 0.0633 (non-significant at alpha=0.05; F(2,38)=3.66 gives p=0.0352, likely df typo).

### V15 (PRIMARY) | PMC12673463 | `10.1111/dom.70181` (2026, *Diabetes Obes Metab*, 2 citations)
- **Title:** Efficacy and safety of iGlarLixi versus IDegAsp by baseline β-cell function in Chinese people with type 2 diabetes: Exploratory analyses of the Soli-D study.
- **Check:** `table_sum_impossibility` / `sex_sum_exceeds_N`
- **Section:** TABLE 1: Baseline characteristics of study participants by baseline fasting C‐peptide quartile.
- **Verbatim XML:** `Col='Baseline fasting C‐peptide quartile (nmol/L) | Q1 (<0.580) | iGlarLixi (n = 44)' (N=44) | Male: 29 (60.4) + Female: 19 (39.6) = 48 (100.0%)`
- **Extra XML:** Table 1 header n=(44,52,49,48,52,45,45,51) vs actual Male+Female sums=(48,49,45,51,49,48,48,48); Table 2 header n=(48,49,45,51,49,48,48,48) vs actual Male+Female sums=(44,52,49,48,52,45,45,51). Exact 8-for-8 swap of column header sample sizes between Table 1 and Table 2.
- **Audit Note:** Diabetes Obes Metab 2026 iGlarLixi/IDegAsp trial reciprocally swapped ALL 8 column header sample sizes (n) between Table 1 and Table 2 (e.g. Male 29 + Female 19 = 48 > header n=44).

### V16 (PRIMARY) | PMC11344960 | `10.1177/26350106241262720` (2024, *Sci Diabetes Self Manag Care*, 2 citations)
- **Title:** Perceived Cognitive Function and Glycemic Variability: Baseline Results From a Cognitive Rehabilitation Intervention.
- **Check:** `statcheck_decision_error` / `reported_sig_actually_nonsig`
- **Section:** Cognitive Function and Glucose Variability
- **Verbatim XML:** `the multivariate analysis, glucose variability as measured by the CV was a significant predictor of perceived cognitive function, R = 0.27, F(1, 88) = 2.42, P < 0.01. The interactions between cognitive function and other measures of glucose variability were not significant.`
- **Audit Note:** T2D cognitive function study prints F(1, 88) = 2.42, P < 0.01; exact recomputed p = 0.1234 (gross decision error, non-significant).

### V17 (PRIMARY) | PMC11658951 | `10.1017/jns.2024.68` (2024, *J Nutr Sci*, 2 citations)
- **Title:** Effect of double-duty interventions on double burden of malnutrition among adolescents in Debre Berhan Regiopolitan City, Ethiopia: a cluster randomised controlled trial.
- **Check:** `impossible_ci` / `table_estimate_above_ci`
- **Section:** Table 5.: Modelling the effect of intervention on DBM using generalised estimating equation model among adolescents in Debre Berha
- **Verbatim XML:** `Row='Time *group interaction' | Col='AOR (95% CI)' | Cell='0.56 (0.02, 0.38)'`
- **Audit Note:** J Nutr Sci Table 5 (and Abstract/Results) prints AOR 0.56 (95% CI 0.02, 0.38): point estimate 0.56 strictly above upper bound 0.38.

### V18 (SECONDARY) | PMC11611961 | `10.1007/s11892-024-01556-0` (2024, *Curr Diab Rep*, 30 citations)
- **Title:** A Review Article: The Relationship Between Obesity and Colorectal Cancer.
- **Check:** `impossible_ci` / `prose_exp_estimate_below_ci`
- **Section:** Obesity and Treatment of Colorectal Cancer
- **Verbatim XML:** `ic mortality (RR 1.50, 95% CI 1.20-1.87), recurrence (RR 1.07, 95% CI 1.02-1.13), and worse disease-free survival (DFS [RR 1.07; 95% CI 1.13-1.43]) compared to patients with normal weight. Therefore, it is crucial to evaluate the impact of obesity on medical and su`
- **Audit Note:** Curr Diab Rep review prints obesity DFS RR 1.07 (95% CI 1.13-1.43); primary source (Doleman et al.) reported [1.01, 1.13] (substituted underweight CI).

### V19 (SECONDARY) | PMC11815600 | `10.1111/liv.16106` (2025, *Liver Int*, 22 citations)
- **Title:** PNPLA3 I148M Interacts With Environmental Triggers to Cause Human Disease.
- **Check:** `impossible_ci` / `prose_exp_estimate_below_ci`
- **Section:** Interaction With Alcohol, Obesity, Diabetes May Cause Progression Towards Fibrosis, Cirrhosis and HCC
- **Verbatim XML:** `n p < 0.01 for both) []. In 414 209 participants enrolled in the UK Biobank the risk of cirrhosis was supra‐multiplied (HR, 7.52; 95% CI: 12.84-23.90) in obese, excessive drinkers and homozygous carriers compared with non‐obese, non‐excessive drinkers and non‐carriers `
- **Audit Note:** Liver Int review prints UK Biobank cirrhosis HR 7.52 (95% CI 12.84-23.90); primary source (Kim et al.) reported HR 17.52 (dropped leading digit).

### V20 (SECONDARY) | PMC11270814 | `10.1186/s13098-024-01412-x` (2024, *Diabetol Metab Syndr*, 22 citations)
- **Title:** The multiple actions of dipeptidyl peptidase 4 (DPP-4) and its pharmacological inhibition on bone metabolism: a review.
- **Check:** `impossible_ci` / `prose_exp_inverted_ci_bounds`
- **Section:** Inhibition oF DPP-4 activity and bone metabolism
- **Verbatim XML:** `arsWomen:49.1%N = 8,280Saxagliptin vs. placeboFracture risk: no significant difference between saxagliptin and placebo (HR 1.00, 95% CI 0.83-0.19)Josse et al. 2017 []RCTT2DMSubgroup analysis of the randomized trial Evaluating Cardiovascular Outcomes with Sitaglipti`
- **Audit Note:** Diabetol Metab Syndr review prints SAVOR-TIMI 53 saxagliptin fracture HR 1.00 (95% CI 0.83-0.19); inverted AND excludes 1.00 (primary: [0.83, 1.19]).

### V21 (SECONDARY) | PMC10880452 | `10.3389/fphar.2024.1349069` (2024, *Front Pharmacol*, 16 citations)
- **Title:** Emerging role of antidiabetic drugs in cardiorenal protection.
- **Check:** `impossible_ci` / `prose_exp_estimate_above_ci`
- **Section:** 3.1.1.1 Clinical trial
- **Verbatim XML:** `for women). On the contrary, SGLT2i were observed to improve the outcomes of women with baseline ASCVD (subdistribution HR, 0.98 [95% CI, 0.74 to 0.73] for men; subdistribution HR, 0.36 [95% CI, 0.18 to 0.71] for women) (). In another study, the effect of canagliflozin `
- **Audit Note:** Front Pharmacol review prints SGLT2i subdistribution HR 0.98 (95% CI 0.74 to 0.73): inverted AND excludes 0.98 (propagated from cited source).

### V22 (SECONDARY) | PMC12531717 | `10.1111/obr.13961` (2025, *Obes Rev*, 10 citations)
- **Title:** Efficacy and Safety of Tirzepatide on Weight Loss in Patients Without Diabetes Mellitus: A Systematic Review and Meta-Analysis of Randomized Controlled Trials.
- **Check:** `impossible_ci` / `prose_exp_estimate_below_ci`
- **Section:** Discussion
- **Verbatim XML:** `oted a higher risk of treatment discontinuation due to adverse events in patients receiving tirzepatide versus placebo (OR 3.27, 95% CI: 3.40-5.33) []. Similar to the above studies, in our study, the risk of serious adverse events was not statistically significant (`
- **Audit Note:** Obesity Reviews 2025 tirzepatide review verbatim-propagates the impossible OR 3.27 (95% CI 3.40-5.33) from M09 (PMC11576767, Int J Clin Pharm 2024).
