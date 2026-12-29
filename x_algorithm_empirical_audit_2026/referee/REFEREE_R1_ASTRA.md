# Independent Referee Report

**Manuscript:** X Open-Source Algorithm and 14,838-Tweet Empirical Audit (2026)  
**Review type:** Independent computational reproduction, statistical audit, source-code verification and privacy assessment  
**Review date:** 2026-12-29

## 1. Summary

The release contains a substantial, reproducible exploratory analysis of public X engagement data. The statistical implementation is generally competent, and the strongest descriptive associations are supported by the released feature tables.

**The computational pipeline reproduces exactly. The manuscript does not.**

My independent execution generated a byte-for-byte identical `audit_summary.json`. A separate implementation of the statistical calculations confirmed the main permutation tests, multiple-testing corrections, split-half percentages and robustness calculations.

However, the release contains material discrepancies in confidence intervals, sensitivity-test p-values, reply denominators, multibin robustness reporting and privacy claims. More importantly, several headline conclusions exceed what the observational design can establish.

| Audit dimension | Assessment |
|---|---|
| Computational reproducibility | PASS |
| Main permutation statistics | PASS |
| BH-FDR and Bonferroni calculations | PASS |
| Split-half calculations | PASS |
| LOAO/LONO reporting | PARTIAL FAIL |
| Confidence interval reporting | FAIL |
| Sensitivity-test reporting | FAIL |
| Reply sample accounting | FAIL |
| Privacy and anonymization | FAIL |
| Causal and mechanistic interpretation | FAIL |

The underlying dataset and analysis have scientific value. I would recommend reconsideration following major revisions.

## 2. Independent Verification

### 2.1 Execution and reproducibility

I inspected `REPORT.md`, `README.md`, `src/run_audit.py` and all four files under `results/`.

I executed `python3 src/run_audit.py` in an isolated temporary copy because the script overwrites the published JSON. I independently implemented the statistical calculations without importing the supplied analysis functions.

- Python 3.15.2
- NumPy 2.5.5
- Exit status 0
- Regenerated JSON identical to published JSON

SHA-256 of both JSON files:

```text
3e1e4c8bd784d40d0bfe5ff328cfddad43b37df47cabdce2b1cd26414c4d5a4a
```

No repository files were modified by this review.

### 2.2 Cohort and sample sizes

| Quantity | Reported | Independently verified |
|---|---:|---:|
| Raw posts loaded | 14,838 | Metadata only |
| Accounts loaded | 166 | Metadata only |
| Public accounts across seven niches | 165 | 165 |
| Public raw posts across seven niches | 14,638 | 14,638 |
| Normalized creators | 140 | 140 |
| Mature roots | 6,484 | 6,484 |
| Roots with spacing information | 6,348 | 6,348 |
| Native videos | 697 | 697 |
| Vertical/landscape videos | 606 | 606 |
| Creators posting both orientations | 30 | 30 |
| Videos from those creators | 369 | 369 |
| Paired reply creators | 42 | 42 |
| Media replies within paired CSV | 219 | **191** |
| Text replies within paired CSV | 4,533 | **2,181** |

All seven niche-level normalized creator and root counts agree with the CSV. All 140 authors have at least eight roots, median relative views equal to one, and approximately zero-mean, unit-sample-standard-deviation standardized outcomes.

The raw collection totals, maturity eligibility, exclusion of the author's own timeline, original normalization procedure and niche posting-frequency statistics cannot be independently reconstructed from the released inputs.

### 2.3 Complete primary statistical verification

The following values were independently reproduced. All 20 primary effects, permutation p-values, BH q-values, Bonferroni p-values and split-half percentages match the manuscript at its displayed precision.

| Factor | Effect z or F | Perm. p | BH q | Bonf. p | Split % |
|---|---:|---:|---:|---:|---:|
| Self-reply | +0.3449 | .000500 | .001429 | .01000 | 100 |
| Link in reply vs post | +0.2699 | .000500 | .001429 | .01000 | 100 |
| Native video | +0.2669 | .000500 | .001429 | .01000 | 100 |
| Long-form | +0.1694 | .000500 | .001429 | .01000 | 100 |
| Spacing <1h vs ≥6h | −0.1223 | .000500 | .001429 | .01000 | 100 |
| Any media | +0.1114 | .000500 | .001429 | .01000 | 100 |
| Spacing <3h vs ≥3h | −0.1054 | .000500 | .001429 | .01000 | 100 |
| Spacing, five bins | F 4.3462 | .001000 | .002222 | .02000 | 2.0 |
| Daily fourth+ | −0.0786 | .001499 | .002998 | .02998 | 98.5 |
| Daily second+ | −0.0653 | .001000 | .002222 | .02000 | 95.0 |
| Single image vs text | +0.0571 | .024988 | .045433 | .49976 | 90.5 |
| Post link vs no link | −0.0446 | .028486 | .047477 | .56972 | 87.5 |
| Daily ordinal | F 2.3067 | .038981 | .059971 | .77962 | 43.0 |
| Hashtags | −0.0584 | .062969 | .089956 | 1 | 61.0 |
| Video orientation | −0.0960 | .122439 | .163252 | 1 | 55.5 |
| Posting hour | F 1.0655 | .307346 | .384182 | 1 | 3.5 |
| Single image vs others | +0.0121 | .618191 | .727284 | 1 | 31.5 |
| Multi-image vs text | +0.0275 | .692654 | .738578 | 1 | 26.5 |
| Multi-image vs others | −0.0216 | .701649 | .738578 | 1 | 30.5 |
| Daily fourth+, gap ≥3h | +0.0150 | .817091 | .817091 | 1 | 15.5 |

All reported relative-view ratios also reproduce.

### 2.4 Confidence intervals

**All 19 binary-factor confidence intervals in the main table differ from the supplied script's output.** This includes the two binary placebos. All three sensitivity intervals also differ.

The independently reproduced author-clustered intervals are:

| Factor | Correct 95% CI |
|---|---:|
| Self-reply | [0.2422, 0.4397] |
| Link in reply vs post | [0.1263, 0.4404] |
| Native video | [0.1782, 0.4027] |
| Long-form | [0.1055, 0.2378] |
| Spacing <1h vs ≥6h | [−0.1991, −0.0510] |
| Any media | [0.0529, 0.1784] |
| Spacing <3h vs ≥3h | [−0.1672, −0.0406] |
| Daily fourth+ | [−0.1444, −0.0219] |
| Daily second+ | [−0.1273, −0.0116] |
| Single image vs text | [−0.0140, 0.1260] |
| Post link vs no link | [−0.1060, 0.0173] |
| Hashtags | [−0.1804, 0.0596] |
| Video orientation | [−0.3111, 0.1905] |
| Single image vs others | [−0.0565, 0.0831] |
| Multi-image vs text | [−0.1285, 0.1596] |
| Multi-image vs others | [−0.1506, 0.1193] |
| Daily fourth+, gap ≥3h | [−0.1427, 0.1781] |
| Odd-ID placebo | [−0.0387, 0.0611] |
| Even-second placebo | [−0.0069, 0.0806] |

The discrepancies appear compatible with different bootstrap realizations, but the manuscript provides no provenance establishing their origin.

The five spacing-bin point estimates and counts reproduce. Their published intervals also contain discrepancies. The corresponding implementation uses individual-post bootstrap resampling, which does not account for author clustering.

### 2.5 Sensitivity checks

All three subgroup sizes, effects and relative ratios reproduce. All three reported permutation p-values and confidence intervals require correction.

| Sensitivity | Treatment / control | Effect | Reported p | Verified p | Verified 95% CI |
|---|---:|---:|---:|---:|---:|
| Reply link vs post link within threads | 429 / 287 | +0.0062 | .917 | **.918541** | [−.2252, .2449] |
| Post link vs none within standalone posts | 2,357 / 3,046 | −0.0283 | .491 | **.499250** | [−.0919, .0342] |
| Orientation among dual-format creators | 153 / 216 | −0.1529 | .125 | **.127436** | [−.4438, .2135] |

The README repeats the incorrect `.917` result.

### 2.6 LOAO, LONO and multibin replication

Binary sign-flip counts reproduce, with one manuscript denominator error. The orientation analysis includes **73 authors**, rather than the reported 72.

The executive summary also incorrectly generalizes `0/140` across the five highlighted factors. The link-placement contrast has 126 eligible authors.

A more substantial error affects all four multibin rows. The script records how frequently the winning bin is **retained**. The manuscript labels these counts as flips.

| Factor | Published LOAO flips | Actual LOAO flips | Published LONO flips | Actual LONO flips |
|---|---:|---:|---:|---:|
| Spacing | 105/140 | **35/140** | 3/6 | 3/6 |
| Daily ordinal | 140/140 | **0/140** | 6/6 | **0/6** |
| Posting hour | 135/140 | **5/140** | 3/6 | 3/6 |
| Random hash | 140/140 | **0/140** | 5/6 | **1/6** |

All four split-half mean Spearman correlations also differ.

| Factor | Reported ρ | Reproduced ρ |
|---|---:|---:|
| Spacing | .443 | **.400** |
| Daily ordinal | .221 | **.218** |
| Posting hour | .040 | **.058** |
| Random hash | −.273 | **−.293** |

### 2.7 Placebo controls

All three placebo results reproduce.

| Placebo | Eligible n | Statistic | Perm. p | Split agreement |
|---|---:|---:|---:|---:|
| Odd tweet ID | 6,484 | +0.0136z | .602199 | 39.0% |
| Nonzero even second | 6,188 | +0.0373z | .144928 | 91.0% |
| Random six-bin hash | 6,484 | F = 0.4208 | .821589 | 14.5% |

**3/3 pass** under the specified significance criterion. Three nonsignificant controls provide limited evidence about calibration and cannot establish the absence of confounding.

### 2.8 Reply lift and viral anatomy

The paired reply ratios independently yield:

- Median **1.591781×**
- Mean **6.342823×**
- Above unity **29/42 = 69.05%**

The denominator attribution is incorrect. The 42 paired creators contribute **2,372 replies**, comprising 191 media and 2,181 text replies. The manuscript attributes the entire 4,752-reply cohort to those creators. Lines 502–503 of the script import those totals from cohort metadata instead of summing the paired CSV.

Seventeen paired creators have only two media replies. An independent 50,000-resample creator bootstrap gives an approximate median-lift interval of **[1.30×, 2.22×]**.

The outlier samples of 187 and 4,562 reproduce, as do the displayed component percentages and median engagement ratios. The enrichment ratios sometimes use rounded inputs. For example, native video enrichment is 1.918× using underlying counts.

Bookmark/like and quote/like comparisons use only 182 outliers and 4,226 ordinary posts with available ratios. Those denominators should be disclosed.

## 3. Privacy Check

### 3.1 Direct identifiers

I found no sampled-creator usernames, complete tweet IDs, tweet texts, external post URLs, follower counts, personal relationship edges or absolute local filesystem paths in either CSV or either JSON file.

The visible author name and ORCID are intentional publication identifiers.

The directory acquired additional rendering and referee files during the review. A subsequent privacy scan identified the following disclosures.

| Location | Finding |
|---|---|
| `src/render_videos.py:14` | Hard-coded absolute `[redacted-volume-path]` project path |
| `src/render_videos.py:68` | Author's public X handle |
| `src/render_scorecard.py:160` | Author's public X handle |
| `src/__pycache__/run_audit.cpython-315.pyc` | Embedded absolute home-directory path |
| Referee material | Author handle and abbreviated home-directory path |

The bytecode file is Git-ignored, although it remains present in the working directory. The video metadata contained ordinary encoder information.

### 3.2 Re-identification risk

**The assertion of “zero PII” is unsupported.**

The root table contains stable pseudonyms and unusually precise temporal information.

- Of 6,348 nonmissing gaps, **5,598 are individually unique**.
- Combining niche, ET hour and gap makes **6,231/6,348 observations unique (98.2%)**.
- All 6,348 gap values are consistent with elapsed intervals measured to whole-second precision.
- Ordered records preserve extended posting histories, accompanied by format, thread depth, link placement and engagement fingerprints.

These features create a credible linkage risk against public timelines. Uniqueness alone does not demonstrate successful identification. I did not attempt to identify any creator.

The paired reply counts and six-decimal lift ratios also provide distinctive creator-level fingerprints.

The release should describe these tables as **pseudonymized**. I recommend replacing precise gaps with analysis-preserving categories, coarsening timing and ratios, and evaluating disclosure risk before unrestricted publication.

## 4. Methodological Critique

### FATAL issues

These findings prevent acceptance of the present manuscript. Several can be resolved through reanalysis and narrower conclusions.

#### F1. The reported within-author estimator does not consistently isolate within-author comparisons

The analysis pools standardized outcomes across treatment and control groups. Within-author shuffling preserves author membership, but the observed pooled contrast can retain author-composition effects, especially after subgroup restriction.

For example, only 45 of the 102 creators in the within-thread link analysis contribute observations to both comparison groups.

I independently fitted an author-fixed-effects contrast using within-author centered outcomes and treatment indicators. I also performed 20,000 within-author permutations for selected comparisons.

| Contrast | Published pooled effect | Fixed-effects estimate | Exploratory permutation p |
|---|---:|---:|---:|
| Standalone post link vs none | −0.0283 | **−0.1380** | .00075 |
| Vertical vs landscape, dual-format creators | −0.1529 | **−0.3397** | .02285 |
| Single image vs text | +0.0571 | **+0.1298** | .00055 |
| Multi-image vs text | +0.0275 | +0.1152 | .13849 |
| Daily fourth+, gap ≥3h | +0.0150 | +0.0359 | .67552 |

These are exploratory alternative analyses without multiplicity adjustment. They demonstrate substantial estimator sensitivity. They do not establish causal penalties.

A specific concern is that the supplied absolute-value permutation test uses zero as its reference even when the restricted permutation distribution is centered elsewhere. For standalone links, the expected shuffled pooled contrast is approximately +0.028z, whereas the observed contrast is −0.028z.

The resulting `.499250` p-value obscures a potentially consequential within-author association.

The manuscript's standalone-link conclusion requires reanalysis.

#### F2. Unsupported causal and mechanistic claims

The strongest observational findings remain valuable associations. The following conclusions are insufficiently supported:

- No daily posting cap exists.
- Spacing effects are caused by feed-batch collisions.
- Inter-post spacing saturates at six hours.
- Thread structure explains the link-placement effect.
- Native video benefits because of its ranking weight.
- Posting-hour and orientation effects are settled nulls.

No feed-batch membership, recommendation exposure, predicted action scores, audience availability, content quality or counterfactual ranking outcomes are observed.

Self-reply behavior is especially vulnerable to reverse causation and post-treatment selection. Restricting analysis to threads can introduce additional selection bias.

#### F3. Temporal confounding and mismatch with the code snapshot

The manuscript connects observed performance to December 2026 feature-switch defaults.

The released inter-post gaps show that the sample spans substantially longer periods. Reconstructing elapsed time relative to each author's most recent observed root gives:

- Median observed author span of approximately **45.4 days**.
- **28 creators** spanning more than a year.
- Maximum observed span exceeding **1,405 days**.
- At least **5,011 roots** more than six days earlier than their respective latest observed root.

Consequently, much of the sample predates the cited December 23 parameter synchronization.

The six-hour maturity threshold also permits highly unequal impression accumulation periods. Without post age, observation windows and calendar controls, temporal exchangeability is unestablished.

#### F4. Failure to distinguish nonsignificance from equivalence

The controlled daily-post contrast contains only 168 treated posts. Only 55 creators contribute to both sides of that comparison.

Its verified interval of [−0.1427, +0.1781] remains compatible with meaningful effects.

The dual-format orientation interval of [−0.4438, +0.2135] permits a substantial negative association.

Claims of settled nulls require prespecified equivalence margins and suitable equivalence testing. The available evidence supports failure to detect effects under the published specifications.

#### F5. Material reporting and denominator errors

The 22 incorrect binary confidence intervals, three incorrect sensitivity p-values, four incorrect multibin correlations, inverted robustness counts and paired-reply denominator error collectively undermine the manuscript's claim of complete numerical reproducibility.

The manuscript should be generated directly from the machine-readable results or validated automatically against them.

#### F6. Privacy assurance exceeds the evidence

The high-resolution temporal fingerprints and stable pseudonyms preclude an unconditional anonymity guarantee. This requires remediation before public release.

### MINOR issues

#### M1. Multiple-testing interpretation

The 20-test BH and Bonferroni calculations are implemented correctly. The sensitivity tests, reply analysis and outlier comparisons remain outside that family.

The manuscript should distinguish prespecified hypotheses from exploratory follow-up analyses. With 2,000 permutations, `.000500` represents the attainable Monte Carlo floor.

The two Tier-2 results have author-clustered intervals spanning zero. Their dependence on the inferential procedure deserves explicit discussion.

#### M2. Split-half interpretation

The 200 splits repeatedly reuse the same creators. They measure internal directional stability and do not constitute 200 independent replications.

The assumed chance rates of 50% and 1/k require additional justification. Unequal bin sizes and complementary partitions complicate those benchmarks.

The spacing omnibus result also fails the manuscript's stated Tier-1 replication criterion of at least 95%.

#### M3. LONO coverage

The dataset contains seven niches, but LONO excludes General Macro & Tech by construction.

I independently omitted this seventh niche. The principal binary associations retained their directions. Nevertheless, the omission requires justification or complete seven-fold reporting.

#### M4. Public ranking-code interpretation

I independently checked the principal public Rust and Scala source files.

The December 23 synchronization timestamp, author-diversity parameters, positive `open_link` weight, `post_video` weight, negative-feedback weights and 48-hour configuration are supported by the public sources. See [Rust ranking parameters](https://raw.githubusercontent.com/xai-org/x-algorithm/main/vm-ranker/params.rs), [value-model scoring](https://raw.githubusercontent.com/xai-org/x-algorithm/main/xai-value-model/scoring.rs) and [age configuration](https://raw.githubusercontent.com/xai-org/x-algorithm/main/home-mixer/params/config.rs).

The legacy Scala reply scale and disabled impression-based author decay also agree with the [public Scala parameters](https://raw.githubusercontent.com/twitter/the-algorithm/main/home-mixer/server/src/main/scala/com/twitter/home_mixer/product/scored_tweets/param/ScoredTweetsParam.scala).

Several qualifications are essential:

- The video coefficient multiplies a predicted score. It cannot be interpreted as an unconditional bonus for uploading video.
- A positive predicted-link-opening coefficient cannot establish the absence of other link-related effects. The [legacy competitor URL filter](https://raw.githubusercontent.com/twitter/the-algorithm/main/home-mixer/server/src/main/scala/com/twitter/home_mixer/product/scored_tweets/filter/OutOfNetworkCompetitorURLFilter.scala) illustrates a separate filtering mechanism.
- The public diversity multiplier establishes candidate-pool decay. It does not establish production-wide absence of daily limits or a three-hour collision threshold.
- Several manuscript line references differ from the accessible source files. Immutable commit hashes and permanent line links are needed.

#### M5. Reproducibility completeness

The supplied code reproduces downstream statistics from prepared data. It does not reconstruct acquisition, deduplication, maturity filtering, normalization, aspect classification or paired-lift construction.

The source code also requires NumPy, without a pinned environment specification.

Finally, the spacing label `>12h` actually includes exactly 12 hours, affecting one observation. The outlier definition uses `>=10` although the manuscript uses `>10`; no released observation falls exactly on that boundary.

### Overall recommendation

The strongest contribution is a reproducible exploratory dataset demonstrating associations between creator behavior, content format and standardized impressions.

Publication would be scientifically defensible after correcting numerical discrepancies, addressing pseudonymization risks, performing genuine within-author and temporal sensitivity analyses, and replacing definitive algorithmic conclusions with evidence-calibrated observational findings.

**VERDICT: REJECT**