| The Global Science Audit in plain English | Short answer |
| - | - |
| How many papers come from mills? | Unknown worldwide. The [1.5% to 2% estimate][nature] counts lookalikes. |
| What shows intent? | A [purchase][buy] or [agreement][ring] can prove a deliberate act. A strange result alone leaves room for a mistake. |
| How much slips through? | Our [model][audit] suggests one open-data scanner misses about 14 serious defects per real catch. The fraud share is unknown. |
| How could we check? | [Draw papers at random][irs], including ones the scanner passed or could never open. Keep the scanner’s verdict hidden from reviewers. |
| Why might people stay quiet? | [Junior researchers][power] say speaking up can put their careers at risk. Give them a safe route outside their lab. |

# The Global Science Audit | How much stays hidden?

## Paper mills, citation rings and proof of intent

**The studies below leave the global share of mill-produced papers unresolved.** None verifies mill origin in a representative worldwide sample. A mill sells manuscripts or authorship. A citation ring coordinates references to inflate a metric. Either practice can distort scientific credit even when the underlying result is correct.

| Evidence | What the investigators actually counted |
| - | - |
| [Van Noorden, Nature News (2023)][nature] | An unpublished screen of OpenAlex titles and abstracts estimated that **1.5% to 2%** of papers published in 2022 resembled known mill products, rising to **3%** in biology and medicine. New templates can escape detection. Legitimate papers can resemble a template. |
| [BMJ (2022), peer reviewed][bmj22] | For the 2019 publication year, **10.6 per 100,000** publications were subsequently retracted for mill origin by the study cutoff in June 2022. The authors used Retraction Watch for cases and Web of Science for the denominator. Late and undetected cases are missing. |
| [Richardson et al., PNAS (2025)][pnas] | The researchers traced publication brokers and clusters of shared images. Of **29,956** suspected products matched to OpenAlex, **8,589 (28.7%)** had been retracted. This measures retractions among papers already flagged by experts. It cannot tell us how many ordinary papers come from mills. |
| [BMJ (2026), peer reviewed][bmj26] | A classifier flagged **261,245 of 2,647,471 (9.87%)** original PubMed cancer research articles from 1999 to 2024. The model recognized text similar to retracted mill papers. The study did not establish the origin of each flagged paper. |

**What would rule out an honest bug?** A coding error can change an estimate. It cannot negotiate a citation swap. Evidence of the deal resolves that ambiguity. Other direct evidence, such as a documented instruction to invent measurements, can do the same.

* **Clue.** [Cabanac et al.’s preprint][pps] found odd substitutions such as “counterfeit consciousness” for “artificial intelligence.” [Citation network analysis][cidre] looks for unusually heavy exchanges after accounting for specialties. Awkward translation and genuine shared interests are alternative explanations.
* **Corroboration.** [Abalkina][ab] matched offers for authorship slots to **at least 451 potentially linked papers** using titles, timing, author counts and other details. The offers document a sales operation. A match alone cannot establish who paid.
* **Direct evidence.** In a [controlled purchase][buy], investigators obtained **50 citations** for a fictional author. In a separate [Nature interview][ring], an editor described an agreement to exchange citations to raise journal metrics. A sale and a reciprocal pact are distinct acts. Neither establishes fabrication of the underlying data or knowledge by every coauthor.

## The dark figure | What our scanner misses

Imagine checking only papers whose data files you can open. Some problems escape the check. Some clean files trigger false alarms. The inaccessible papers might also have a different rate of problems. **Bias inversion** means working backward from the alarms through each of those filters.

[Science Audit’s random sample](https://scienceaudit.ai/breakdown) covered open-access papers with data files in **48 journals**. Two AI systems flagged 5,212 of 37,642 papers and rated **1,373 (3.65%)** serious. Humans did not individually verify those ratings. Anomalies prompt a check. They do not establish intent. The [archived model and input ledger][audit] use those flags as the starting signal. After allowing for false alarms and missed cases, the median rises to **5.80%** (95% sensitivity range **4.28%–8.37%**) among accessible papers. Allowing different risks in closed papers gives **7.31%** overall (95% sensitivity range **4.74%–12.02%**). The four-source serious-error model samples this scanner input separately (median **7.30%**) and gives a combined median of **7.29%**.

| Question | Median total per real defect caught by one open-data scanner | Implied misses per catch |
| - | - | - |
| [Screening blind spot][audit] if accessible and inaccessible papers have equal risk | **11.9×** (7.0 to 22.3) | **10.9** |
| [Selection-adjusted multiplier][audit] allowing risk to differ | **14.9×** (8.0 to 31.0) | **13.9** |

The rows are alternative scenarios. Parentheses show the central 95% of [model simulations][audit]. At the selection-adjusted median, the scanner catches **1/14.9 ≈ 6.7%** of serious source-data defects and misses **93.3%**. The total includes the catch. Never apply these factors to raw flags, retractions or fraud counts.

<details>
<summary>How to reproduce the arithmetic</summary>

Let `f` be the observed flag rate among open papers, `a` the false alarm rate on clean papers, `s` sensitivity on defective open papers and `q` the accessible share. Recover open risk as `p = (f − a)/(s − a)`. Divide the odds `p/(1 − p)` by the assumed open-to-closed odds ratio, then convert those odds back to closed risk `c`. Overall risk is `P = qp + (1 − q)c`.

* Equal risk gives `1/(qs)`. Allowing selection gives `P/(qps)`. If closed papers are riskier the second grows. If they are safer it shrinks.
* [Model assumptions][audit] use triangular distributions. Minimum, most likely and maximum values are **7%, 14%, 25%** for access, **35%, 55%, 80%** for sensitivity, **0.1%, 0.3%, 0.8%** for false alarms and **0.40, 0.75, 1.15** for the odds ratio. The flag probability is sampled from `Beta(1373.5, 36269.5)`.
* The [code](triangulation_model.py) calculates ratios within each draw before taking medians. The **100,000** simulations describe sensitivity to assumptions. See [saved results](triangulation_results.json) and the [archived release][audit].

</details>

**How much fraud do we miss?** The fraction is unknown. The [separate fabrication or falsification scenario][audit] combines surveys, inspections and image screening. Its median is **2.78% of papers** (central 95% sensitivity range **1.73% to 4.17%**). That depends on assumptions about intent and how people or trials translate to papers. Measuring the fraction missed requires confirmed cases and scanner results **on the same sample**.

## Five ways to learn about the unseen

### Criminology | Ask about incidents that never reached the authorities

The [FBI’s Uniform Crime Reporting (UCR) program][crime] counts crimes known to police. Retractions are science’s closest equivalent, though honest errors also lead to retractions. The [National Crime Victimization Survey (NCVS)][crime] asks households about incidents, including those never reported. [Capture-recapture across agency lists][crimecr] uses overlap to estimate cases absent from every list. Shared reporting channels can distort the estimate.

[Fanelli’s meta-analysis][fan] found **1.97%** of scientists admitted fabricating, falsifying or modifying data or results at least once. [Gopalakrishna et al.][gop] estimated **8.3%** for fabrication or falsification over the preceding **three years** among researchers surveyed in the Netherlands. Both measure people’s own conduct. The populations, questions and privacy protections differ. The gap cannot establish a trend or a rate per paper.

### Tax compliance | Measure the auditor’s blind spot too

The [IRS National Research Program (NRP)][irs] samples returns randomly within groups. Examiners compare individual lines with third-party records and [select issues to investigate][classify]. The study made certain items mandatory. Random sampling addresses who gets checked. **Detection Controlled Estimation (DCE)** addresses what auditors overlook.

[Feinstein (1991)][dce] modeled how much income taxpayers concealed and what fraction different examiners found. The [IRS applies this logic][gap] to the underreporting part of the tax gap. Examiner differences are informative only if the model can separate examiner skill from case difficulty. Tax discrepancies alone do not establish intent.

**Borrow both steps.** Draw from all papers before checking data access. Randomly assign independent reviewers, hide scanner results and seek confidential access to closed files. Recheck a random sample even when everyone agrees. That is where shared blind spots hide.

### Election polling | Give underrepresented groups their proper weight

[Wang et al.][mrp] used **multilevel regression with poststratification (MRP)** to turn an unrepresentative Xbox poll into electorate estimates. Estimate each group’s outcome, let small groups borrow information from similar ones, then weight groups by their share of the population. [FiveThirtyEight’s house effects][house] separately adjust for pollsters that consistently lean one way relative to peers.

Group papers by field, year, design and access. If responders represent similar nonresponders, give extra weight to reviews from groups with low response rates. For MRP, average group predictions using actual publication counts. Run scanners on common papers to estimate scanner effects. If no closed papers can be checked, weighting cannot reveal their risk. Report bounds for missing cases.

### Epidemiology and wildlife | Count overlaps, protect answers and monitor trends

**Capture and recapture.** Tag animals, catch another sample, and count familiar tags. A small overlap suggests a large unseen population. [Epidemiologists use the same logic][capture] with case lists.

[Blacklight][bl] and the [Metascience Observatory][obs] flagged papers reporting measurements that matched random-number generator output. **[The overlap was 220. The estimated total was about 1,280.][audit]** A match leaves open why those values appeared.

| [Archived calculation][audit] | Papers |
| - | - |
| Distinct papers observed | 500 + 564 − 220 = **844** |
| Lincoln-Petersen estimate | 500 × 564 / 220 = **1,281.8** |
| Chapman small-sample adjustment | (501 × 565 / 221) − 1 = **1,279.8** |
| Implied unseen by both | 1,279.8 − 844 ≈ **436 (34.1%)** |

This is a diagnostic for one pattern. It assumes a stable, shared population, accurate matching and approximately independent detection with comparable chances of capture. Shared easy cases can inflate overlap and depress the estimate. Different search pools can shrink overlap and inflate it. The scanners searched different material, so absolute recall remains uncertain. [Model caveat][audit]

**Randomized response.** [Warner (1965)][warner] let a private random draw determine which question a person answered. Known odds let investigators estimate group prevalence while shielding individual answers. [The Dutch survey][gop] used randomized response for sensitive questions. People can still decline to participate.

**Wastewater and sentinel surveillance.** [Wastewater signals][water] can track change between representative surveys. [Sentinel sites][sentinel] repeatedly sample selected locations. Monitor the same journals with a fixed detector and denominator, then recalibrate against fresh random audits. A software upgrade alone can create a spike.

### Forecasting | Predict what a blinded audit will find

Could we identify people with a gift for prediction, like the Referer in [Iain M. Banks’ *Consider Phlebas*][banks]? **Philip Tetlock and colleagues’ Good Judgment Project** tested that idea in the [US intelligence agency IARPA’s Aggregative Contingent Estimation (ACE) tournament][ace]. [Training and teamwork improved accuracy][gjp]. Researchers [identified superforecasters][super] by scoring repeated forecasts with Brier scores, which penalize confident misses. [Dreber et al.][rep] found that markets predicted psychology replications better than a survey of participants.

[Metaculus][meta] aggregates forecasts. [Kalshi][kalshi] and [Polymarket][poly] settle contracts using published rules and designated sources. [Manifold][man] allows creator judgment. For science, a blinded audit gives everyone an observable outcome. A market price reflects beliefs about that outcome. It cannot independently measure prevalence.

> **Proposed question.** Will an independent panel document deliberate fabrication or falsification in at least 10 of 500 randomly drawn papers by 31 December 2028?

**Before the draw**, archive the eligible DOI list (2026 OpenAlex journal articles reporting original empirical research), evidence rubric and sampling procedure. Close forecasts. Draw uniformly without replacement. Give independent reviewers redacted evidence, hiding identities, flags and forecasts. Require a final institutional finding explicitly linking the act to the paper.

**Resolution.** Use the independent panel’s signed aggregate table in the preregistered Zenodo record. Yes if at least 10 papers qualify, No if fewer qualify. Require a disposition for all 500, keeping unavailable evidence in a separate unresolved category within the denominator. Void if the table is late, incomplete or the draw broke protocol. These are proposed terms. A No can reflect slow investigations.

**Replication variant.** Will the registered replication report an effect in the original direction with its prespecified confidence interval excluding zero? Name the endpoint, registry, deadline and cancellation rule before trading. A failed replication cannot settle a fraud claim.

## Publish or perish | Who gains and who bears the risk?

[Smaldino and McElreath (2016)][sm] showed in a simulation how rewarding publication volume lets fast, unreliable methods spread even without cheating. [Edwards and Roy (2017)][ed] reviewed how hiring and funding metrics can reward those choices. In [Lacetera and Zirulia’s game-theory model][game], competition can also increase scrutiny and deter manipulation. What gets rewarded and who checks the work both matter.

[Horbach et al.][power] found that junior and temporary researchers were less likely to report concerns. Fear of career harm and of being dismissed were common barriers. **The most useful next step is a random audit that includes scanner negatives and closed papers**, paired with protected reporting outside the supervisory chain. Publish separate outcomes for verified mistakes, documented manipulation and unresolved cases.

[nature]: https://doi.org/10.1038/d41586-023-03464-x
[audit]: https://doi.org/10.5281/zenodo.25867554
[bmj22]: https://doi.org/10.1136/bmj-2022-071517
[bmj26]: https://doi.org/10.1136/bmj-2025-087581
[pnas]: https://doi.org/10.1073/pnas.2420092122
[ab]: https://doi.org/10.1002/leap.1574
[pps]: https://doi.org/10.48550/arXiv.2107.06751
[cidre]: https://doi.org/10.1038/s41598-021-93572-3
[buy]: https://doi.org/10.1038/s41598-025-88709-7
[ring]: https://doi.org/10.1038/500510a
[crime]: https://bjs.ojp.gov/content/pub/pdf/ntcm_2014.pdf
[crimecr]: https://doi.org/10.1080/23322705.2019.1660952
[fan]: https://doi.org/10.1371/journal.pone.0005738
[gop]: https://doi.org/10.1371/journal.pone.0263023
[irs]: https://www.irs.gov/pub/irs-soi/12rescon.pdf#page=75
[classify]: https://www.irs.gov/irm/part4/irm_04-022-003
[dce]: https://doi.org/10.2307/2601005
[gap]: https://www.irs.gov/pub/irs-pdf/p5784.pdf#page=18
[mrp]: https://doi.org/10.1016/j.ijforecast.2014.06.001
[house]: https://abcnews.com/538/polling-averages-work/story?id=104546697
[capture]: https://doi.org/10.1371/journal.pone.0159832
[bl]: https://blacklight.science/posts/papers-report-rng-data/
[obs]: https://metascienceobservatory.org/scaling-forensic-metascience/findings
[warner]: https://doi.org/10.1080/01621459.1965.10480775
[water]: https://doi.org/10.1038/s41598-024-55752-9
[sentinel]: https://doi.org/10.3201/eid2902.221482
[ace]: https://www.iarpa.gov/newsroom/article/iarpa-announces-publication-of-data-from-the-good-judgment-project
[banks]: https://www.hachettebookgroup.com/titles/iain-m-banks/consider-phlebas/9780316095839/
[gjp]: https://doi.org/10.1177/0956797614524255
[super]: https://doi.org/10.1177/1745691615577794
[rep]: https://doi.org/10.1073/pnas.1516179112
[meta]: https://www.metaculus.com/question-writing/
[kalshi]: https://help.kalshi.com/en/articles/13823821-market-faqs
[poly]: https://docs.polymarket.com/concepts/resolution
[man]: https://docs.manifold.markets/faq
[sm]: https://doi.org/10.1098/rsos.160384
[ed]: https://doi.org/10.1089/ees.2016.0223
[game]: https://doi.org/10.1093/jleo/ewp031
[power]: https://doi.org/10.1007/s11948-020-00202-8
