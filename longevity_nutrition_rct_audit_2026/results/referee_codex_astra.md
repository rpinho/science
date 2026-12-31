# Independent blind statistical referee report

**Recommendation — ACCEPT**

I independently parsed the primary XML files using Python’s `xml.etree.ElementTree`, examined the registry records, and recomputed the statistics independently of the repository’s numerical routines. I checked all nine Level-2 findings, exceeding the requested four.

The principal mathematical finding is correct. One qualification concerns the paper’s wording about two-sided testing.

## 1. Primary finding — PMC10916465

### Bibliographic verification

Direct extraction from [PMC10916465.xml](raw_sources/PMC10916465.xml) confirms every field.

| Field | Independently verified value |
|---|---|
| DOI | 10.1177/17455057241234524 |
| PMID | 38444064 |
| Journal | Women's Health |
| Publication date | 5 March 2024 |
| Corresponding author | Abdul Ghani Nur Azurah |
| Email | [redacted - see original publication] |

**Exact title**

> The role of probiotics in improving menstrual health in women with primary dysmenorrhoea: A randomized, double-blind, placebo-controlled trial (the PERIOD study)

### Table 2 verification

**Exact caption**

> Quality of life scores before and after treatment according to the treatment group (n = 67).

The relevant headers and cells, preserving the printed values, are:

| Quality of life | Mean (SD) | Probiotic (n = 34) | Placebo (n = 33) | pᵃ |
|---|---|---:|---:|---:|
| Severity score (VRS) | Baseline | 1.8 (0.7) | 1.9 (0.7) | |
| | After treatment | 1.3 (0.6) | 1.1 (0.7) | **0.03** |
| | Changes | 0.5ᵇ (0.8) | 0.8ᵇ (0.9) | |

**Exact footnote a**

> Data were analyzed by independent t-test to determine differences between treatment groups.

**Exact footnote b**

> p &lt;0.05, paired t-test analysis within the treatment group.

The XML explicitly defines SD as standard deviation. The placement of 0.03 in the after-treatment row is unambiguous.

### Outcome and statistical methods

The Outcomes section states:

> The primary outcome was improvement in quality of life, reflected by the pain, severity, physical health, and mental health scores and frequency of NSAID use on the second day of menstruation before and after treatment.

It also specifies:

> The pain score was measured using the 10-point VAS and severity score, using the VRS (grades 0–3).

The Statistical analysis section states:

> We calculated the mean scores for each life parameter and conducted an independent samples t-test to compare normally distributed data between the probiotic and placebo groups.

> We also used paired t-tests to compare baseline and post-treatment values within groups.

The Results explicitly state:

> The placebo group showed significantly lower VRS scores than the probiotic group.

The archived [NCT04119011.json](raw_sources/NCT04119011.json) independently confirms the fourth registered primary measure.

| Registry field | Exact value |
|---|---|
| Measure | severity score after treatment (verbal rating score) |
| Description | mean Verbal Rating Score on scale 0 to 3, on day 2 of menses after 3 months of treatment with placebo/probiotic |
| Time frame | after 3 months of treatment |

**Important qualification:** The paper explicitly specifies an independent samples t-test. Its only explicit reference to “a two-sided type-1 error of 0.05” occurs in the VAS sample-size calculation. The statistical analysis paragraph does not expressly specify sidedness for VRS. The repository correctly evaluates both possibilities.

The archived registry establishes primary-outcome status in that registry version. It cannot establish the original registration history.

## 2. Independent mathematical recomputation

I implemented an independent Student-t probability calculation using numerical integration of the t-density, separate from the repository’s incomplete-beta implementation.

### Printed summary statistics

| Test | t | df | Two-sided p |
|---|---:|---:|---:|
| Student, pooled variance | 1.256916 | 65 | **0.2132821842** |
| Welch | 1.254005 | 62.896190 | **0.2144807935** |
| Published | | | **0.030000** |

Both independently calculated probabilities agree with the repository to better than \(2\times10^{-13}\).

### Exhaustive integer-grade enumeration

For every nonnegative frequency vector \((c_0,c_1,c_2,c_3)\) satisfying \(\sum c_i=n\), I calculated

\[
\bar x=\frac{\sum_{i=0}^3ic_i}{n},
\qquad
s^2=\frac{\sum_{i=0}^3i^2c_i-n\bar x^2}{n-1}.
\]

I applied nearest-tenth rounding constraints using integer arithmetic to avoid floating-point boundary errors.

| Enumeration result | Independent count |
|---|---:|
| Compatible probiotic distributions | 21 |
| Compatible placebo distributions | 27 |
| Compatible distribution pairs | **567** |
| Distinct probiotic mean/SD combinations | 6 |
| Distinct placebo mean/SD combinations | 7 |
| Distinct combined summary pairs | **42** |
| Pairs yielding two-sided p ≤ 0.05 | **0** |
| Pairs yielding p rounding to 0.03 | **0** |

The extremal probabilities are:

| Test | Minimum two-sided p | Maximum two-sided p | Minimum one-sided p |
|---|---:|---:|---:|
| Student | **0.0894785482** | 0.3916161734 | 0.0447392741 |
| Welch | **0.0901042487** | 0.3930176835 | 0.0450521244 |

One distribution pair attaining the minimum is:

| VRS grade | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Probiotic | 0 | 25 | 7 | 2 |
| Placebo | 4 | 25 | 2 | 2 |

**The reported p = 0.03 is mathematically incompatible with either stated independent t-test interpretation under the repository's assumptions.**

## 3. Adversarial examination of alternative explanations

| Alternative explanation | Independent assessment |
|---|---|
| Standard errors instead of SDs | Contradicts the table heading. Treating the values as SEs gives Welch p = 0.828961. The implied SDs also exceed the possible dispersion of grades 0–3. |
| Within-group paired comparison | Printed changes give approximately p = 0.000912 and 0.0000146. Footnote b identifies those comparisons separately. |
| Between-group change scores | Student p = 0.153788 and Welch p = 0.154612. |
| One-sided test | Minimum attainable p = 0.044739, which cannot round to 0.03. |
| ITT versus complete cases | Even using all 36 participants per arm, exhaustive integer enumeration gives minimum two-sided Student p = 0.066076. |
| Ordinary continuous rounding | Relaxing the integer restriction gives a limiting Student p = 0.045250 and Welch p = 0.045932. Neither can round to 0.03. |
| Adjusted regression | Table 3 reports a separate logistic regression. Table 2 assigns the comparison to an independent t-test. Undisclosed adjusted analyses cannot be excluded without participant data. |

### A genuine alternative worth recording

An undocumented Mann–Whitney U test could produce the printed probability.

For example, the compatible grade frequencies

- Probiotic — \((1,22,10,1)\)
- Placebo — \((5,24,1,3)\)

give \(U=703\) and a tie- and continuity-corrected two-sided **p = 0.030302**. I also verified that these distributions can coexist with the rounded baseline and change summaries.

Table 4 explicitly uses Mann–Whitney testing and separately reports 0.03 for an NSAID-stratified VRS comparison.

This establishes a plausible alternative analytical explanation. It does not establish which analysis the authors actually performed. The repository appropriately leaves the cause unresolved.

I also identified a separate denominator inconsistency in the source article. The Participants section reports five losses from 72, whereas the Discussion reports 11/72 dropouts. The Table 2 denominators remain explicit and sum to 67.

## 4. Level-2 findings

I independently verified all nine records against their corresponding primary XML files.

| Article | Independently verified discrepancy | Assessment |
|---|---|---|
| [PMC6130538](raw_sources/PMC6130538.xml) | Male counts 13/50 versus 10/42. Printed p = 0.03. Pearson p = **0.809023**, Fisher p = **1.000000**, Yates p = **1.000000**. | Confirmed |
| [PMC7829229](raw_sources/PMC7829229.xml) | Smokers 3/14 versus 3/18. Printed p = 0.03. Pearson p = **0.732074**, Fisher p = **1.000000**, Yates p = **1.000000**. | Confirmed |
| [PMC12271695](raw_sources/PMC12271695.xml) | Smoking-status arm totals are **25 and 6**, versus headers of **16 and 15**. Row sums are 16 and 15, versus printed totals of 25 and 6. | Confirmed |
| [PMC12134193](raw_sources/PMC12134193.xml) | Study-arm nonresponse is **59/103 = 57.281553%**, printed 52.3%. Pearson p = **0.084951**, consistent with printed 0.085. | Confirmed |
| [PMC8066586](raw_sources/PMC8066586.xml) | Prose OR 12 exceeds CI 0.02–1.06. Counts 1/48 versus 7/48 give OR **0.124620**, Fisher p = **0.058997**. | Confirmed |
| [PMC12100857](raw_sources/PMC12100857.xml) | Estimates 0.32, 0.13 and 0.11 fall outside their respective printed intervals by **0.16, 0.19 and 0.044**. | Confirmed |
| [PMC8621620](raw_sources/PMC8621620.xml) | OR 16.6 is **75.6** below the printed lower confidence limit of 92.2. | Confirmed |
| [PMC10393776](raw_sources/PMC10393776.xml) | Adjusted estimate 0.12 is **0.07** below CI 0.19–0.81. | Confirmed |
| [PMC11481440](raw_sources/PMC11481440.xml) | ORs 1.27 and 1.32 exceed their upper confidence limits by **0.17 and 0.10**, respectively. | Confirmed |

All nine classifications are defensible as internal reporting discrepancies. The adjusted regression coefficients themselves cannot be reconstructed from the published marginal summaries.

## 5. Reproducibility and source integrity

I executed the requested command directly.

```sh
python3 code/reproduce_all.py
```

**Exit code 0**

The final output was:

```text
Verified 10 article records offline.
```

Additional independent checks confirmed:

- All 10 retained article XML hashes and the associated archived registry hashes.
- All 35 retained methods excerpts, quotations and confidence-interval text entries.
- All 12 archived XML files match their cached article bytes.
- The screening corpus contains 4,650 distinct DOI-bearing article records.
- The registry screening manifest contains 3,006 distinct registry identifiers, all present in the cached responses.
- The 12 registry screening matches concern eight trials.
- Both disclosed primary outcome amendments are supported by their archived publications and registry records.

The offline evidence supports these counts. I did not refresh external databases or independently repeat the original literature-search selection.

## 6. Scientific tone and overclaiming

| File | Assessment |
|---|---|
| [README.md](README.md) | Pass |
| [verified_findings.json](results/verified_findings.json) | Pass |

I found zero sensationalist expressions in the explanatory prose and no material scientific overclaiming.

The detector identifiers containing `FLIP` and `IMPOSSIBLE_COUNTS_PCT_DUP` are technical classification labels. The surrounding interpretations remain appropriately restrained.

The documentation correctly distinguishes a primary outcome component from the entire trial, acknowledges unavailable individual participant data, avoids imputing intent, and declines to infer discrepancy prevalence from selectively reviewed screening flags.

One optional clarification would improve precision further. Explicitly state that two-sided testing is an audit assumption supported by the sample-size discussion, and that alternative undocumented statistical tests remain possible.

## Final judgment

The audit demonstrates a reproducible internal statistical inconsistency in the PERIOD study's reported VRS comparison. Its conclusions remain appropriately limited to the published summaries and stated analytical methods.

VERDICT: ACCEPT

- Independent Student **p = 0.213282** and Welch **p = 0.214481** confirm the principal discrepancy.
- Exhaustive enumeration of **567 distribution pairs and 42 distinct summary pairs** gives minimum two-sided **p = 0.089479**.
- Minimum one-sided **p = 0.044739** excludes a rounded 0.03 under the reported denominators. An undocumented rank test remains possible.
- **9/9 Level-2 findings confirmed**, including Pearson p-values of 0.809023 and 0.732074 and the corrected percentage of 57.281553%.
- **10/10 offline records reproduced, exit code 0**, with neutral explanatory prose and no material overclaiming.