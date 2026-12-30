# Statistical Audit of 5,351 Open-Access Papers in Pediatrics, Fertility and Related Fields (2018 to 2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25776407.svg)](https://doi.org/10.5281/zenodo.25776407)

## Plain-English Summary

We scanned **5,351 full-text papers across six subfields** and checked **14,949 tables**. We also checked **600 paper and trial registry pairs** using ClinicalTrials.gov v2. **Zero DOIs** in the final corpus overlapped the exclusion list.

Three unretracted randomized controlled trials (RCTs) had discrepancies in a primary outcome or a result highlighted in the abstract.

- **Neonatal surgery.** The same event counts appear for mortality, leaks and stricture. None of the three comparisons reaches the reported threshold for statistical significance when recalculated from those counts.
- **Exclusive breastfeeding.** Each group reports more mothers exclusively breastfeeding than mothers analyzed. A different set of denominators reproduces the printed test. The intended unit of analysis remains uncertain.
- **Cesarean delivery.** Changes in hemoglobin and red blood cell count do not reach statistical significance using the published means and standard deviations. Two reported standard deviations conflict with other summaries. The primary hematocrit comparison remains significant using the printed values.

Seven additional papers had secondary or reporting discrepancies. The audit addresses the consistency of published numbers. It cannot determine individual outcomes, establish a reversal of clinical benefit or infer misconduct. The screening rules cover only some table formats and statistical tests, so these counts cannot estimate the prevalence of errors.

![Printed and recalculated p-values for neonatal surgery and blood count changes, with the breastfeeding counts that exceed arm totals](figures/pediatrics_fertility_rct_audit_card_v1.png)

## Coverage and classification

The [Europe PMC queries](results/queries.json) selected open-access journal articles indexed as randomized trials (2,834) or meta-analyses (2,517). Some meta-analyses include observational studies. Each paper appears under its first matching query. Quotas and search order favor recent publications.

| Subfield | Full texts |
|---|---:|
| Obstetrics | 1,540 |
| Pediatrics | 1,381 |
| Neonatal care | 817 |
| Fertility | 803 |
| Autism | 464 |
| Attention-deficit/hyperactivity disorder (ADHD) | 346 |
| **Total** | **5,351** |

All [5,351 unique PMCIDs and DOIs](results/corpus_manifest.jsonl) had full-text XML bodies. The [exclusion list](results/exclusions.json) contained 335,087 distinct DOI strings. The table count refers to JATS `table-wrap` elements in the article bodies.

The [registry screen](results/registry_summary.json) identified 1,648 distinct NCT identifiers in 1,385 papers. It checked 600 distinct paper and identifier pairs. Of these, 511 had no posted results, one returned HTTP 404 and 88 had posted primary results. Of the 88, 35 included a registry p-value and 12 had p-values on both sides of a text match. [Review of the six registry flags](results/review_notes.md) found no confirmed discrepancy for the same outcome, time point and comparison.

**Level 3** covers a primary or headline result with incompatible arithmetic or a change in statistical significance under the stated test on the printed summaries. **Level 2** covers secondary comparisons and reporting errors without an established primary or headline significance change. Unless specified otherwise, tests are two-sided with a 0.05 threshold.

| Classification | Verified rows | Papers contributing rows | Papers at their highest level |
|---|---:|---:|---:|
| Level 3 | 6 | 3 | 3 |
| Level 2 | 9 | 8 | 7 |
| **Total** | **15** | **10 distinct** | **10** |

PMC12667153 contributes at both levels. Fourteen of the original 15 rows remain, and review added the hemoglobin change row. Supporting checks on dispersion, regression intervals and alternative denominators do not add rows to these totals. The three neonatal surgery rows share a single pattern of counts.

**Publication status as of 2026-12-30 UTC.** Across all 10 retained papers, the [archived Crossref, PubMed and PubPeer checks](results/integrity.json) found **0 retractions, 0 errata or linked corrections and 0 PubPeer comments**. These checks reflect the records available on that date and are subject to indexing delays.

## Verified Level-3 papers

### 1. Neonatal surgery and azygos vein preservation

[Azygos vein preservation revisited: impact on early outcomes after repair of esophageal atresia/tracheoesophageal fistula in newborns](https://doi.org/10.1007/s13304-023-01684-4)  
*Updates in Surgery* (2023) · [PMC10710382](https://pmc.ncbi.nlm.nih.gov/articles/PMC10710382/) · [PMID 37945968](https://pubmed.ncbi.nlm.nih.gov/37945968/)

The trial randomized 64 newborns to preservation or disconnection of the azygos vein. The abstract reports a significant mortality difference and highlights leakage and stenosis. Table 3 specifies chi-square testing of proportions.

| Table 3 outcome | Preservation (n = 32) | Disconnection (n = 32) | Printed χ² | Printed p | Pearson χ² | Pearson p | Fisher p | Yates p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Mortality | 2 (6.25%) | 6 (18.8%) | 2.143 | 0.0485 | 2.285714 | 0.130570 | 0.256519 | 0.256839 |
| Total leaks | 2 (6.3%) | 6 (18.8%) | 2.143 | 0.0485 | 2.285714 | 0.130570 | 0.256519 | 0.256839 |
| Anastomotic stricture | 2 (6.3%) | 6 (18.8%) | 2.143 | 0.0485 | 2.285714 | 0.130570 | 0.256519 | 0.256839 |
| Pneumonitis (context) | 4 (12.5%) | 16 (50.0%) | 5.236 | 0.022 | 10.472727 | 0.001211 | 0.002514 | 0.003012 |

Mortality, total leaks and stricture share **one 2×2 table**, with 2 events and 30 non-events versus 6 events and 26 non-events. The three outcomes provide no independent replication of this calculation. The printed counts do not identify which newborns experienced multiple outcomes.

**Rounding and alternative tests.** At one degree of freedom, χ² = 2.143 gives p = 0.143222. At the upper rounding limit of 2.1435, p is still 0.143175. Even the favorable one-sided Pearson and Fisher values are 0.065285 and 0.128259. The methods describe categorical comparisons and provide no survival times for a log-rank analysis.

| Table 4 outcome | Odds ratio (95% CI) | Printed p | Adjusted odds ratio (95% CI) | Printed p |
|---|---|---:|---|---:|
| Leakage | 0.289 (0.054 to 1.557) | 0.0485 | 0.289 (0.053 to 1.568) | 0.0485 |
| Stricture | 0.289 (0.054 to 1.557) | 0.0485 | 0.289 (0.053 to 1.568) | 0.0485 |
| Mortality | 0.289 (0.054 to 1.557) | 0.0485 | 0.289 (0.053 to 1.568) | 0.0485 |

Both confidence intervals (CIs) include the null odds ratio of 1, in conflict with the repeated p = 0.0485 under a corresponding two-sided test.

**Scope and contrary context.** Pneumonitis remains significant. Halving event counts and arm sizes reproduces several other printed χ² statistics in Tables 1 and 3, including 5.236 for pneumonitis (2/16 vs 8/16). Applied to the three headline rows, the same operation gives χ² = 1.143 and p = 0.285. This arithmetic pattern does not identify the cause.

### 2. Exclusive breastfeeding during hospitalization

[Implementation of early essential neonatal care for newborns delivered by cesarean section in Jiaxing: a single-center prospective randomized controlled trial](https://doi.org/10.1186/s13006-024-00635-y)  
*International Breastfeeding Journal* (2024) · [PMC11069207](https://pmc.ncbi.nlm.nih.gov/articles/PMC11069207/) · [PMID 38702713](https://pubmed.ncbi.nlm.nih.gov/38702713/)

The trial allocated 280 women equally to early essential newborn care (EENC) or conventional care. The methods define exclusive breastfeeding per mother and specify chi-square testing for counts. Table 2 labels the statistic column `t` and prints 5.556 with **p = 0.018**. The abstract repeats the percentages and p-value.

| Population or result | EENC | Conventional | Total |
|---|---:|---:|---:|
| Allocated | 140 | 140 | 280 |
| Excluded or lost | 10 | 12 | 22 |
| Analyzed | 130 | 128 | 258 |
| Table 2 count (printed percentage) | 226 (88%) | 210 (81%) | 436 |
| Count above arm total | 96 | 82 | 178 |
| Count divided by analyzed arm size | 173.85% | 164.06% | |

The XML gives **226 > 130** and **210 > 128**. Neither count can represent distinct mothers in its arm. To test possible explanations, we enumerated integer numerators that round to 88% and 81% and separately searched for denominators matching the printed counts, percentages and statistic.

| Reconstruction | EENC | Conventional | Pearson χ² | Pearson p | Fisher p |
|---|---:|---:|---:|---:|---:|
| Printed arm sizes | 114/130 | 104/128 | 2.043335 | 0.152874 | 0.171224 |
| Printed arm sizes | 115/130 | 104/128 | 2.614088 | 0.105918 | 0.119650 |
| Arm sizes exchanged | 112/128 | 105/130 | 2.186044 | 0.139267 | 0.173211 |
| Arm sizes exchanged | 113/128 | 105/130 | 2.778241 | 0.095553 | 0.121360 |
| Total sample used twice | 226/258 | 210/258 | 3.787156 | 0.051647 | |
| Arm sizes doubled and exchanged | 226/256 | 210/260 | 5.556482 | 0.018412 | |

**Rounding bound.** With 130 and 128 mothers in the published order, no compatible integer counts give Pearson p below 0.096. The minimum is 0.105918. Even allowing exchanged arm sizes, the smallest value is 0.095553, which rounds to 0.096. The last two rows are hypothetical denominator checks.

**Scope and contrary context.** Only **226/256 vs 210/260** reproduces both percentages and χ² = 5.556, p = 0.0184 at the indicated precision. The denominators equal twice the opposite arm sizes. If mothers contributed repeated observations, the analysis would depend on within-mother correlation. For illustration, with two observations per mother and equal within-mother correlation ρ, dividing χ² by the approximate design effect `1 + ρ` would leave p below 0.05 for correlations under about 0.45. The paper describes neither repeated denominators nor a clustered analysis for this outcome. This hypothetical model cannot explain the exchanged arm sizes. The count discrepancy is established. The intended counts, clinical effect and any reversal of that effect remain unresolved.

### 3. Blood counts after cesarean delivery

[Blunt versus sharp expansion of uterine incision during lower segment cesarean section](https://doi.org/10.1186/s12884-025-08466-3)  
*BMC Pregnancy and Childbirth* (2025) · [PMC12667153](https://pmc.ncbi.nlm.nih.gov/articles/PMC12667153/) · [PMID 41291539](https://pubmed.ncbi.nlm.nih.gov/41291539/)

The trial randomized 120 women equally to blunt or sharp expansion. **Hematocrit (HCT) change was primary.** The abstract also highlights preservation of hemoglobin (Hb) and red blood cell count (RBC). Tables 4 and 5 specify independent-samples t tests. Values below are mean ± standard deviation (SD). The test statistic is shown in absolute value.

| Outcome | Blunt (n = 60) | Sharp (n = 60) | Printed t | Printed p | Recalculated t | Student p | Welch p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Table 5 Hb change | −0.6 ± 1.65 | −1.0 ± 1.25 | 4.615 | <0.001 | 1.497 | 0.137119 | 0.137314 |
| Table 5 RBC change | −0.2 ± 0.51 | −0.3 ± 0.87 | 2.817 | 0.006 | 0.768 | 0.443965 | 0.444330 |
| Table 5 HCT change (primary) | −0.9 ± 1.51 | −2.2 ± 2.77 | 3.030 | 0.003 | 3.192 | 0.001812 | 0.001940 |
| Table 4 postoperative Hb | 10.3 ± 1.11 | 9.9 ± 0.90 | 4.036 | <0.001 | 2.168 | 0.032152 | 0.032238 |
| Table 4 postoperative RBC | 3.9 ± 0.33 | 3.7 ± 0.11 | 2.216 | 0.029 | 4.454 | 0.000019 | 0.000030 |
| Table 4 postoperative PT (Level 2) | 13.4 ± 1.0 | 13.9 ± 0.83 | 0.380 | 0.704 | 2.980 | 0.003499 | 0.003521 |
| Table 4 postoperative INR (Level 2) | 1.05 ± 0.05 | 1.08 ± 0.04 | 0.153 | 0.879 | 3.629 | 0.000422 | 0.000429 |

**Rounding bounds.** We varied each mean and SD by half its last printed unit. For Hb and RBC changes we maximized the difference and minimized both SDs. For the other rows we minimized the difference and maximized both SDs. With equal arm sizes, the absolute t statistic is the mean difference in magnitude divided by `sqrt((SD₁² + SD₂²)/60)`. Student tests use 118 degrees of freedom.

| Outcome | Absolute difference | SDs at bound | Absolute t | Student p at bound | Welch p at bound |
|---|---:|---|---:|---:|---:|
| Hb change, minimum p | 0.50 | 1.645 and 1.245 | 1.877 | **0.062941** | 0.063124 |
| RBC change, minimum p | 0.20 | 0.505 and 0.865 | 1.547 | **0.124618** | 0.125264 |
| HCT change, maximum p | 1.20 | 1.515 and 2.775 | 2.940 | 0.003950 | 0.004157 |
| Postoperative Hb, maximum p | 0.30 | 1.115 and 0.905 | 1.618 | 0.108294 | 0.108407 |
| Postoperative RBC, maximum p | 0.10 | 0.335 and 0.115 | 2.187 | 0.030718 | 0.031963 |
| Postoperative PT, maximum p | 0.40 | 1.05 and 0.835 | 2.310 | 0.022650 | 0.022740 |
| Postoperative INR, maximum p | 0.02 | 0.055 and 0.045 | 2.180 | 0.031242 | 0.031320 |

**Two checks on variability**

- **Sharp-arm RBC change.** For the same people, the SD of a difference cannot exceed the sum of the component SDs. Tables 3 and 4 give 0.17 and 0.11. Even with rounding, the maximum is 0.175 + 0.115 = **0.290**, below the minimum of 0.865 implied by Table 5's **0.87**. The change comparison is conditional on those printed SDs. Substituting 0.290 and allowing the largest mean difference could yield p near 0.009. This sensitivity calculation cannot identify the correct SD.
- **Blunt-arm HCT change.** Table 5 gives SD **1.51** over a range of −1.7 to 1.0. After rounding, the width can be at most 2.80. The sample SD for 60 observations is bounded by `(2.80/2) × sqrt(60/59) = 1.411815`, below the smallest reported SD compatible with rounding, 1.505.

**Scope and contrary context.** Even the smallest p-values compatible with the displayed Hb and RBC change summaries round to 0.063 and 0.125. The Results describe some within-arm changes, while the Discussion uses p = 0.006 comparatively. Blunt-arm one-sample t values for Hb, HCT and RBC (2.817, 4.617 and 3.038) resemble the printed statistics in a different row order. Their origin is uncertain. Within-arm tests cannot answer the between-arm question.

Using the printed summaries, **primary HCT change (p = 0.0018), postoperative Hb (p = 0.032) and postoperative RBC (p < 0.001) remain significant between arms**. The postoperative Hb comparison is sensitive to rounding. The audit does not overturn the trial's main clinical conclusion.

## Verified Level-2 discrepancies

Seven additional papers contributed one row each. The first three report inconsistent confidence intervals without an established change in significance. The minimum gaps between each estimate and its nearest printed limit after allowing for rounding are available in the [verified results](results/verified_findings.json). RR denotes risk ratio and OR denotes odds ratio.

| Paper | Printed result | Recalculation and scope |
|---|---|---|
| [PMC9631462](https://doi.org/10.1093/humupd/dmac009) · *Human Reproduction Update* (2022) | Clinical pregnancy after embryo transfer, RR 1.457 [1.197, 1.261] | Abstract and Results repeat the pair for hyaluronic acid versus routine care. Table I gives **1.197 to 1.773** across nine trials. Both intervals exclude 1. |
| [PMC11183281](https://doi.org/10.3389/fendo.2024.1280692) · *Frontiers in Endocrinology* (2024) | Overweight and gestational diabetes, OR 2.92 [2.18, 2.40] | Table 3 repeats **2.18 to 2.40**. Results print 218 as the lower limit. The estimate and abstract limits exceed 1. A transposition of 2.29 and 2.92 is possible. The intended OR is uncertain. |
| [PMC13032453](https://doi.org/10.1186/s12884-026-08799-7) · *BMC Pregnancy and Childbirth* (2026) | Employment and postpartum depression, OR 0.5 [0.066, 0.38] | Abstract and Results repeat this pair for maternal or partner employment. The estimate and both limits are below 1. The pooled magnitude remains uncertain. |
| [PMC13663280](https://doi.org/10.1186/s12887-026-07329-w) · *BMC Pediatrics* (2026) | Table 5 Grade II abscess treated with antibiotics, 5/59 vs 9/59, χ² = 4.71, p = 0.031 | Pearson χ² = 1.297, p = 0.255, Fisher p = 0.394, Yates p = 0.393. Both effect intervals include 1. Using 60 per arm gives Pearson p = 0.255. The combined abscess outcome (5/59 vs 15/59) remains significant at p = 0.014 vs 0.008 printed. |
| [PMC11849827](https://doi.org/10.1371/journal.pone.0319131) · *PLOS ONE* (2025) | Secondary oxytocin augmentation, OR 10 [0.1, 0.2] | Table 2 gives 7/61 vs 34/61, crude OR 0.103. The printed 57.6% suggests 34/59, giving OR 0.095. Opposite reference groups or a missing decimal could explain the pair. The adjusted regression cannot be reconstructed. |
| [PMC12487245](https://doi.org/10.1186/s12978-025-02138-3) · *Reproductive Health* (2025) | Early miscarriage at ages 35 to 39, narrative RR 4.727 [1.078, 3.117] | Table 4 gives 8/33 vs 2/39, RR 4.727 **[1.078, 20.736]**. The preceding clinical pregnancy interval ends at 3.117. Fisher p = 0.036 exceeds the secondary Bonferroni threshold of 0.013. |
| [PMC12440452](https://doi.org/10.1097/MD.0000000000044486) · *Medicine* (2025) | Secondary neonatal catheter-related bloodstream infection, RR 0.46 [0.81, 1.19], p = 0.11 | For the direct guidewire versus anatomical positioning comparison, log symmetry implies a lower limit near 0.18. Transposition is plausible. Both intervals include 1. The abstract discusses network ranking separately. |

**Live births in PMC12487245.** Table 3 pairs 38/100 with 39.0%. Tables 4 and 5 each sum to 39 live births. Against 29/107 controls, 39/100 gives RR 1.439 and Pearson p = 0.068575, matching the printed values. Using 38 gives p = 0.094028. Either count leaves the primary comparison nonsignificant.

**Two further Level-2 rows in PMC12667153** bring the total to nine rows across eight papers. Postoperative prothrombin time (PT) and international normalized ratio (INR) remain significant under the rounding bounds above. Even allowing both PT SDs to vary by 0.05 gives a maximum Student p of 0.026.

## Rejected candidate

[PMC12217873](https://doi.org/10.1038/s41598-025-05809-0) · *Scientific Reports* (2025). Table 2 reports a secondary respiratory fluctuation range of 7.64 ± 6.13 versus 7.28 ± 1.98 for 60 infants per arm. An independent t test gives p = 0.666. The column labeled `t` could instead contain a **Mann-Whitney Z = −2.123**, giving **p = 0.0338** and matching the printed 0.034. Heart-rate variability was primary (p = 0.187).

Allowing rounding of both statistic and p, all 14 negative statistics in Tables 1, 2 and 4 fit a normal reference and three fit a t distribution with 118 degrees of freedom. A synthetic example with the same rounded summaries gives U = 1,416, Z = −2.1232 and p = 0.03374 with tie correction and no continuity correction. This establishes compatibility with a rank test. The method used remains uncertain. The [rejection log](results/rejected_candidates.json) records the decision separately from verified findings.

## Screening and reproduction

The [automated screen](results/screen_summary.json) produced 1,098 candidates in 303 papers. It checked counts, percentages, estimates outside their CIs, and two-arm comparisons. For printed p < 0.05 the initial screen required both Fisher and Pearson p > 0.12 or both Student and Welch p > 0.15. For the opposite direction it required printed p > 0.12 with all three binary tests below 0.01, or printed p > 0.15 with both t tests below 0.005. Direct review of adjacent rows identified Hb change below the automated selection threshold.

All 71 original mean comparisons were screened for agreement with normal and t reference distributions. Ten supplied a comparable statistic and exact p-value. Two matched only the normal reference at printed precision. The respiratory row was set aside for method review. The PT row retained its explicit independent t-test footnote. The remaining 61 rows lacked a separately usable statistic or comparable p-value.

### Reproduction

Run from the repository root with Python 3.12 and the archived `raw_sources/` and `results/` directories. After dependency installation the following checks run offline.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r code/requirements.txt
python3 code/reproduce_all.py
python3 code/validate.py
```

- [Reconstruction](code/reproduce_all.py) reads the [review selection](results/review_selection.json) and source XML. [Article-specific checks](code/crosschecks.py) compute the denominator alternatives, rounding bounds and supporting comparisons. The [verified findings](results/verified_findings.json) include XML hashes, full-precision calculations and source locations.
- [Validation](code/validate.py) checks identifiers, exclusions, table counts, archived registry records, the rejection example and the two level assignments. It rebuilds the findings twice and checks byte equality. The [validation record](results/validation.json) includes the SHA-256 digest.
- To repeat the full cached XML scan, run `python3 code/harvest_and_scan.py --scan-only` before reconstruction. [Registry matching](code/audit_ctgov.py) and [publication status checks](code/check_integrity.py) are separate collection steps. Live queries can change the dated snapshot.
- To redraw the [summary card](figures/pediatrics_fertility_rct_audit_card_v1.png), run `python3 code/make_card.py` on macOS with Arial, Georgia, FFmpeg and `sips`. The script uses a 256-color palette without dithering and verifies that the PNG is less than half the size of a quality-85 JPEG rendered from the same source.

## AI disclosure

AI assistance supported XML screening, statistical recomputation and two independent blind reviews using Claude Opus and OpenAI Codex Astra. The review decisions and computational checks are archived separately so readers can examine the judgments and reproduce the arithmetic.
