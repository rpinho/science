# How often do published findings hold up?

**Replication audit | 1 January 2027** · [Analysis](replication_audit.py) · [Counts, weights and results](replication_audit.json) · [Original model](triangulation_model.py)

**About half, in the projects studied here.** Nine projects asked whether previously reported effects appeared again in independent evidence. The random-effects estimate was **47.35% replicated**. A similar new project could plausibly land anywhere from **19% to 78%**. Neither the original papers nor the replication teams represent all of science.

| Outcome | Estimate | 95% confidence interval for the center | Approximate 95% prediction interval for a new project |
| :--- | ---: | ---: | ---: |
| Met the replication test | 47.3464% | 33.3233%–61.8010% | 19.0039%–77.5089% |
| Missed the replication test | 52.6536% | 38.1990%–66.6767% | 22.4911%–80.9961% |

**For narration.** “When researchers tested published findings again, roughly half passed. The result depended on what they chose to test and how they judged success. Across 21 social science experiments, the effects were about half as large on average. A failed test alone cannot tell us whether anyone falsified data.”

A claim about a treatment, a psychological effect and a line of code require different checks. The [clinical follow-up and computational results](#clinical-and-computational-checks) below have their own denominators. None identifies intent. A repeatable calculation can even contain the same error twice.

## What the original 50% measures

I checked the [local source inventory](tangential_literature_reference.json), [field guide](REAL_WORLD_AND_BY_FIELD.md), [model](triangulation_model.py) and [saved draws summary](triangulation_results.json) against the primary reports linked below. Running the original model with seed 20270101, including its preceding simulation steps, reproduced the stored summaries at their reported precision.

| Input to the equal mixture | What counted as a miss | Misses |
| :--- | :--- | ---: |
| OSC 2015 | An originally significant psychology finding missed the directional significance test | 62/97 |
| Errington 2021 | A cancer effect failed to meet at least three of five criteria | 61/112 |
| Camerer 2018 | A social experiment missed significance in the original direction | 8/21 |
| Hardwicke 2018 | At least one number could not be recovered even with help allowed | 13/35 |

For each of 100,000 draws, the model chooses **one** project uniformly, then samples its failure probability from Beta(misses + 0.5, successes + 0.5). The median is **50.31%** and the middle 95% spans **23.69%–70.04%**. The mean is 48.62%. The median of the four unsmoothed rates is 46.28%. Removing Hardwicke gives a three-project simulated median of **54.78%** (24.08%–70.68%). Amgen and Bayer appear in explanatory text but receive zero draws.

The four-project range describes a simulation mixing different questions. It is neither a confidence interval for a pooled mean nor a bound on serious errors, despite the “strict” language in the older inventory. The website retains the historical scenario separately. Its 43 other misses per 100 assume all seven serious defects fall inside the 50 misses. No linked dataset estimates that overlap. The annual ratio of [6,041 retractions to 6,719,628 new articles](detectives_ledger.json) also compares different cohorts. Most retractions concern earlier work.

## Project selection and primary evidence

This is a targeted review of the requested landmarks, expanded with the broad 2026 SCORE study and two additional selection checks. It is not an exhaustive database search or a preregistered review. I checked reported counts and definitions in the primary papers, including updated versions and a retraction notice. I did not rerun individual experiments or independently adjudicate proprietary records. The eligibility decisions below were made with results visible.

The core uses one public aggregate per direct replication project from the requested set plus SCORE. I favored significant support in the original direction or pattern at the conventional threshold where reported. Many Labs 1 and 3 use the teams’ aggregate assessments. Differences in tests, original eligibility, labs per target and power remain. The Brazilian reviewed preprint enters once, in its revised version. The [sensitivity analysis](#selection-and-measurement-sensitivity) changes these choices. A “success” says an effect cleared that project's test. It does not guarantee the original magnitude, explanation or practical importance.

| Project and primary DOI | Supported | What the researchers tested and what changed |
| :--- | ---: | :--- |
| Psychology, [Open Science Collaboration 2015](https://doi.org/10.1126/science.aac4716) | 35/97 (36.08%) | Of 100 studies from three psychology journals, 97 had significant original findings. Only 35 of those met the directional test again. Teams judged 39/100 successful overall. Average effects were about half as large. |
| Psychology, [Klein et al. 2014, Many Labs 1](https://doi.org/10.1027/1864-9335/a000178) | 11/13 (84.62%) | Ten effects held up consistently (76.92%). Imagining contact with an outgroup had weak aggregate support for reducing prejudice. The discussion counts it as the eleventh. Two priming effects did not hold up. |
| Psychology, [Klein et al. 2018, Many Labs 2](https://doi.org/10.1177/2515245918810225) | 15/28 (53.57%) | At nominal p < .05, 15 effects returned in the predicted direction. Accounting for multiple tests left 14/28 (50%). The difference is a decision rule applied to the same data. |
| Psychology, [Ebersole et al. 2016, Many Labs 3](https://doi.org/10.1016/j.jesp.2015.10.012) | 3/10 (30.00%) | Few target effects held up. The researchers found little evidence that testing later in the semester explained the misses. Three additional main effects examined after seeing results are outside the original ten. |
| Social science, [Camerer et al. 2018](https://doi.org/10.1038/s41562-018-0399-z) | 13/21 (61.90%) | Selected Nature and Science experiments were retested with high power. Average effect size across the replications was about half the original. Other success rules gave 12 to 14 successes. |
| Social and behavioral science, [SCORE 2026](https://doi.org/10.1038/s41586-025-10078-y) | 151/274 (55.11%) | Across 164 papers from 54 journals, counting claims gave more influence to papers with many claims. Giving papers equal influence gave 49.3%. Median correlation fell from 0.25 to 0.10. |
| Experimental economics, [Camerer et al. 2016](https://doi.org/10.1126/science.aaf0918) | 11/18 (61.11%) | Lab findings from two leading journals were retested. Eleven cleared the directional test. The average replicated effect was 66% of the original size. |
| Preclinical cancer, [Errington et al. 2021, Table 1](https://doi.org/10.7554/eLife.71601) | 42/97 (43.30%) | Of the original positive effects with significance tests, 42 returned significantly in the original direction, 48 were inconclusive by that rule and seven were significant in the opposite direction. The median magnitude for positive effects fell by 85%. |
| Brazilian biomedical research, [reviewed preprint 2026, Table 1](https://doi.org/10.7554/eLife.111001.1) | 9/45 (20.00%) | Across cell viability, gene expression and animal behavior experiments, nine aggregate results cleared the directional test. Twelve of 45 passed at least half the applicable criteria. The choice of criterion gave success rates from 20% to 44%. |

### Two particularly consequential denominator checks

**Cancer biology.** The often quoted 46% is **51 of 112 effects**, including 39/97 positive and 12/15 null findings meeting at least three of five criteria. The project examined 158 effects in 50 completed experiments from 23 papers. It did not classify 46% of 50 experiments as successful. The [companion process audit](https://doi.org/10.7554/eLife.67995) started with 193 experiments in 53 papers. Published protocols alone were insufficient throughout. Missing materials, detail and other barriers mean that the 143 incomplete experiments provide no replication verdict. Easier experiments may survive this filter disproportionately.

**Brazil.** The [2025 bioRxiv report](https://doi.org/10.1101/2025.04.02.645026) counted 96 valid attempts covering 47 experiments, with 9/47 aggregate successes. The [revised analysis](https://elifesciences.org/reviewed-preprints/111001v1) retained 90 of 143 attempts covering 45 experiments. Protocol and experimental-unit problems were among the exclusions. Its results report 17/39 for the prediction-interval criterion, yet the sensitivity section counts only 36 experiments with multiple valid attempts. The reported split of nine with three attempts, 27 with two and nine with one also implies 36. Treat the reported 44% as a source figure pending reconciliation. The analysis here uses 9/45, independent of that discrepancy. Brazil sampled a broader literature than landmark oncology, but still selected significant findings, methods that participating labs could perform and accessible materials.

## Field breakdown

| Evidence | Result | Interpretation |
| :--- | :--- | :--- |
| Psychology and social science, six projects | 51.81% replicated (95% CI 33.89%–69.28%, I² 71.60%) | The 95% prediction interval spans 18.86%–83.26%. Choosing a different set of effects matters. |
| Preclinical biology, two projects | 20.00% in Brazil and 43.30% in cancer | The fitted center is 31.33% with an almost uninformative 0.04%–99.81% CI. Two projects cannot support this prediction interval. Prefer the individual results. |
| Experimental economics, one project | 61.11% replicated | No independent estimate of between-project variance. |
| Clinical medicine | 44.44% replicated among 45 positive claims, 58.82% among 34 challenged | Follow-up evidence selected by citation and subsequent study. |
| Computational | 62.86% of Cognition papers and 49.15% of eligible economics papers with help allowed | Different targets and availability filters. Script execution is a third question. |

### Clinical and computational checks

* [Ioannidis, JAMA 2005](https://doi.org/10.1001/jama.294.2.218) examined 49 highly cited studies. Of 45 reporting effective interventions, later evidence supported 20, contradicted seven and found smaller effects for seven. Eleven remained largely unchallenged. The smaller benefits need not have vanished. Counting the 11 as failures would confuse lack of follow-up with refutation.
* [Hardwicke et al. 2018](https://doi.org/10.1098/rsos.180448) recovered every target value in 11/35 Cognition articles without help and 22/35 with help allowed. Thirteen retained discrepancies. The team found no clear evidence of serious changes to the conclusions. These were articles with reusable data.
* [Chang and Li, 2015 working paper](https://doi.org/10.17016/FEDS.2015.083) and [2022 publication](https://doi.org/10.1561/104.00000053) describe the same effort. Although the title says sixty, the analysis reports 22/67 key qualitative results recovered without author contact. With help and after excluding six confidential-data and two unavailable-software papers, 29/59 were recovered. The improvement cannot be attributed entirely to help.
* [Trisovic et al. 2022](https://doi.org/10.1038/s41597-022-01143-6) identified 9,078 R files in 2,109 datasets. The abstract reports 74% failing initially and 56% after cleaning. The detailed execution table gives a different breakdown. Among files classified as success or error, 952/(952 + 2,878) = 24.86% ran before cleaning and 1,472/(1,472 + 2,223) = 39.84% after. That excludes 3,829 and 3,719 time-limit cases respectively. I use the explicit counts, without inferring exact counts from rounded abstract percentages. Paths, dependencies and execution order can prevent a run. A successful exit does not check the scientific result.

### Computer science and independent implementation

[Raff 2019](https://doi.org/10.48550/arXiv.1909.06674) tested whether a reader could implement a published machine learning method independently. In the [NeurIPS paper](https://proceedings.neurips.cc/paper_files/paper/2019/file/c429429bf1f2af051f2021dc92a8ebea-Paper.pdf), 162/255 (63.53%) met the reproduction criteria. Reproducing a method's advantage over competing algorithms is a different test from launching an archived script. The set of papers chosen for implementation also limits generalization.

### Where a comparable percentage is missing

* **Mathematics.** When someone claims a theorem follows from assumptions, another reader can inspect each deduction. The [Lean kernel](https://lean-lang.org/doc/reference/latest/External-Kernels/) checks a formal proof against a formal statement. It cannot certify that the statement captures what the author meant. Formalizing a sample of informal proofs requires substantial work and has no direct analogue of sampling a fresh group of participants.
* **Physics.** [ATLAS and CMS](https://home.cern/science/physics/higgs-boson/how/) observed evidence for the Higgs boson using separate detectors at the same collider. Repeated precision measurements and comparisons of uncertainties can be much more informative than a binary vote. Large facilities are expensive, and shared infrastructure can leave shared uncertainties. Particle physics cannot stand in for every branch of physics.
* **Chemistry.** [Organic Syntheses](https://www.organicdivision.org/organicsyntheses/) has another laboratory check reactions before publication. Reagent purity, temperature and handling can change yield. Screening procedures before publication selects what readers eventually see. It does not measure how often a random published synthesis would work elsewhere.

Participant mix and context in psychology, or cells, reagents and handling in biology, introduce variation that deductive verification avoids. None of these contrasts supplies a ranking of fields by reliability. Sparse surveillance cannot justify a zero failure rate.

## Selection and measurement sensitivity

The most useful selection check changes the sampling frame **within a project**. [Cova et al., Table 2](https://doi.org/10.1007/s13164-018-0400-9) found 9/14 (64.29%) significant replications among highly cited experimental philosophy studies and 20/23 (86.96%) among randomly selected eligible studies. The difference was −22.67 percentage points, with a two-sided Fisher exact p of 0.215. Small samples permit differences in either direction. The random subset is still drawn from one discipline.

| Change to the main selection or criterion | Replicated | 95% CI |
| :--- | ---: | ---: |
| Main nine | 47.35% | 33.32%–61.80% |
| Count 10/13 consistent Many Labs 1 and 14/28 adjusted Many Labs 2 | 46.63% | 33.73%–60.00% |
| Use OSC team judgments | 47.71% | 33.98%–61.79% |
| Use the cancer composite including nulls | 47.63% | 33.71%–61.92% |
| Use the original Brazil preprint once | 47.22% | 32.95%–61.95% |
| Exclude the reviewed preprint | 50.78% | 38.64%–62.83% |
| Use published SCORE paper estimate and cancer interval | 46.41% | 32.55%–60.85% |
| Omit SCORE and cancer together | 47.45% | 27.20%–68.58% |
| Omit Nature/Science and high-impact cancer targets | 46.58% | 27.65%–66.55% |
| Only those two high-impact projects | 50.05% | 0.99%–99.01% |
| Many Labs series alone | 56.86% | 6.28%–96.29% |
| Force proprietary Amgen results into the mix | 43.10% | 27.45%–60.27% |
| Add experimental philosophy and sensory marketing | 49.30% | 34.79%–63.93% |

The extensions pair Cova's 29/37 positive targets with [ten influential sensory marketing studies](https://doi.org/10.3389/fcomm.2022.1048896), of which only two held up online in Japan. That second project preregistered its replications. Many Labs 1 also preregistered, but favored short, simple tasks suitable for a browser, including established effects. Neither samples routine research at random. Preregistration of a replication cannot undo selection of the originals.

**How much could unseen selection matter?** Suppose a success is twice as likely as a miss to enter the evidence base. Dividing the fitted odds by two gives an illustrative underlying success rate of 31.02%. If misses are twice as likely to enter, the corresponding rate is 64.27%. This common odds shift holds project weights fixed. It is a thought experiment, not an estimated correction. These nine projects cannot identify the selection probabilities or distinguish publication bias from genuine variation.

### Evidence that should stay outside the estimate

* [Begley and Ellis, Nature Comment 2012](https://doi.org/10.1038/483531a) reported that Amgen confirmed only 6/53 landmark oncology findings (11.32%). Commercial development selected high-stakes targets. The public report lacks a reproducible case list and uniform public decision rule. Its influence above is a stress test only.
* [Prinz et al. 2011](https://doi.org/10.1038/nrd3439-c1) reported full agreement in about 20% to 25% of 67 Bayer projects and major inconsistencies in nearly two thirds. Partial agreement is possible. Those categories are not complements. The proprietary project denominator cannot be treated as a list of papers. No pseudo-count enters the model.
* [Protzko et al. 2023](https://doi.org/10.1038/s41562-023-01749-9) reported 55/64 successful attempts (85.94%) on 16 newly developed findings. The [24 September 2024 retraction](https://doi.org/10.1038/s41562-024-01997-3) cites inaccurate preregistration claims, outcome selection and reporting concerns. The authors agreed about the meta-study preregistration statements and disputed other concerns. The reported rate is historical context only. It cannot establish that preregistration raises replication to 86%. Repeated attempts on 16 discoveries also differ from 64 independent published claims.

### How the replication teams can get it wrong

1. **Selection operates twice.** Journals may favor surprising positive results, inflating initial estimates. Replicators may choose famous, disputed, easy or especially robust results. Unavailable protocols and unpublished attempts can remove difficult cases. The net direction is uncertain.
2. **Power depends on the true effect.** As a simple illustration, a two-sided normal test with an expected signal of 2.8 standard errors has about 80% power at 5%. If the signal is only 1.4, power falls to about 29%. Even faithful repeats can miss a real but smaller effect. The roughly halved average effects in OSC and Camerer 2018 concern magnitude, independently of how many tests passed.
3. **Protocols and moderators matter.** A changed task, cell line or assay may test a different proposition. Conversely, invoking an unmeasured moderator after every miss makes the original claim hard to test. Specify the proposed interaction before collecting more data and compare protocols side by side.
4. **Thresholds discard information.** Two estimates can be nearly identical with p values of .049 and .051. Compare magnitudes, uncertainty and compatibility with a meaningful effect. A nonsignificant result alone cannot establish equivalence. Conversely, a tiny significant effect may have little practical value.
5. **The audits also depend on judgments.** Check whether outcomes were added, exclusions were made after results were seen, or agreements counted multiple times. Prefer public protocols, blinded validation where feasible and sensitivity analyses. The Many Labs 3 additions and Brazil version change illustrate why the denominator needs a version and a definition.

## Estimator and uncertainty

For project successes x out of n, the analysis uses y = log(x / (n − x)) and approximate sampling variance v = 1/x + 1/(n − x). No boundary adjustment was needed. Fixed weights w = 1/v give Cochran's Q = **33.788601** on 8 degrees of freedom. **I² = 76.3234%** estimates the share of dispersion beyond the working sampling model. It is not a percentage of papers. DerSimonian–Laird gives **τ² = 0.257944** on the logit scale, using max(0, (Q − k + 1) / (Σw − Σw²/Σw)).

Random weights W = 1/(v + τ²) give mean log odds μ = −0.106243. The inverse logit gives the central project rate, not a volume-weighted proportion of papers. The modified Knapp–Hartung variance V = max(1, ΣW(y − μ)²/(k − 1)) / ΣW gives SE 0.254706. Transform μ ± t(0.975, k − 1)√V back for the CI and μ ± t(0.975, k − 2)√(V + τ²) for the approximate prediction interval. The latter targets a comparable project's underlying rate, before new sampling noise. For k = 2 the prediction interval is unavailable. No one-project pool is fitted.

**Limits.** This assumes approximately normal underlying logits and independent projects. A shared participant pool, multiple effects per paper, overlapping targets and similar lab procedures can violate independence. We did not reconcile individual target IDs across projects. The count model may overstate precision. The sensitivity using SCORE's paper-weighted 49.3% (43.8%–54.7%) and the cancer team's 43% (25%–62%) estimates logit SEs by dividing transformed interval widths by 3.92. This approximates published uncertainty without reconstructing a covariance matrix. Nine projects leave substantial uncertainty about heterogeneity and the prediction interval. Selection and measurement bias can extend beyond all reported intervals.

### Leave one project out

Each row refits the variance and weights from scratch. All percentages refer to replication success. Omitting Many Labs 1 moves the center lowest. Omitting Brazil moves it highest.

| Omitted | Replicated | 95% CI | 95% prediction interval | I² | τ² |
| :--- | ---: | ---: | ---: | ---: | ---: |
| OSC | 49.42% | 33.24%–65.73% | 18.68%–80.60% | 73.98% | 0.2687 |
| Many Labs 1 | 44.83% | 32.42%–57.92% | 18.60%–74.29% | 75.38% | 0.2192 |
| Many Labs 2 | 46.67% | 30.59%–63.47% | 16.38%–79.64% | 79.09% | 0.2902 |
| Many Labs 3 | 48.58% | 33.21%–64.23% | 18.63%–79.59% | 78.45% | 0.2619 |
| Camerer 2018 | 45.77% | 30.47%–61.91% | 16.67%–78.08% | 78.29% | 0.2694 |
| SCORE | 46.06% | 29.76%–63.26% | 15.50%–79.90% | 71.35% | 0.3071 |
| Camerer 2016 | 45.97% | 30.58%–62.17% | 16.72%–78.29% | 78.54% | 0.2710 |
| Cancer RP:CB | 48.37% | 31.51%–65.61% | 15.54%–82.67% | 78.50% | 0.3519 |
| Brazil | 50.78% | 38.64%–62.83% | 26.10%–75.09% | 65.85% | 0.1484 |

## Reproduce

Run `python3 prevalence_meta_audit/replication_audit.py` from the repository root with Python 3.10 or later. It reads the original model summary, rebuilds the JSON and prints the pool, each omission, sensitivity scenarios and field results. The script uses the standard library. Counts are transcribed from the linked publications. Full precision in the JSON supports arithmetic checks, not fine-grained claims about science. An independent base R calculation agreed on the primary model, all nine omissions and the six-project social subset to within 0.000001 percentage point.
