# Does replication success vary by field?

**The projects differ. They do not establish a ranking of the sciences.** Under a similar test for a significant effect in the original direction, Brazilian biomedical experiments passed 20.0% of the time, psychology findings 36.1%, preclinical cancer effects 43.3% and laboratory economics experiments 61.1%. These projects tested different units, with different power and selection rules. The biology estimates fall on both sides of the psychology estimate.

The strongest comparison here comes from [SCORE](https://pmc.ncbi.nlm.nih.gov/articles/PMC13456834/). It used a common framework across six social and behavioral disciplines. Once each paper counted equally, estimates ranged from 42.5% in economics to 63.1% in education. The study found no clear evidence of variation by discipline. Particle physics and formal mathematics have no comparable denominator here.

**Coverage on 1 January 2027.** Targeted review of 35 publications, including every named project plus SCORE and an interlaboratory chemistry test. This is a bounded selection of major studies and context papers. It cannot enumerate every publication or estimate global prevalence. [Machine-readable records](reproducibility_prior_art.json) include titles, denominators, criteria, source locations and live checks for 38 distinct DOIs.

## Field comparisons

### Six disciplines in the same project

[SCORE Tables 1 to 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13456834/) and [supplementary Tables S14 and S15](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-025-10078-y/MediaObjects/41586_2025_10078_MOESM1_ESM.pdf) describe 274 claims in 164 papers. Success required statistical significance in the original pattern. Independent secondary data are observations the original analysis did not use. The two rightmost columns divide the claims by data source.

<table>
<thead>
<tr><th>Field</th><th>Claims passing</th><th>Success</th><th>95% CI by claim</th><th>Paper-weighted success</th><th>New data</th><th>Independent secondary data</th></tr>
</thead>
<tbody>
<tr><td>Business</td><td>17/36</td><td>47.2%</td><td>32.0% to 63.0%</td><td>47.2% (36 papers)</td><td>15/33</td><td>2/3</td></tr>
<tr><td>Economics and finance</td><td>18/38</td><td>47.4%</td><td>32.5% to 62.7%</td><td>42.5% (24 papers)</td><td>13/18</td><td>5/20</td></tr>
<tr><td>Education</td><td>20/28</td><td>71.4%</td><td>52.9% to 84.7%</td><td>63.1% (13 papers)</td><td>1/1</td><td>19/27</td></tr>
<tr><td>Political science</td><td>30/45</td><td>66.7%</td><td>52.1% to 78.6%</td><td>52.0% (15 papers)</td><td>1/5</td><td>29/40</td></tr>
<tr><td>Psychology and health</td><td>51/94</td><td>54.3%</td><td>44.2% to 64.0%</td><td>49.0% (58 papers)</td><td>39/70</td><td>12/24</td></tr>
<tr><td>Sociology and criminology</td><td>15/33</td><td>45.5%</td><td>29.8% to 62.0%</td><td>51.1% (18 papers)</td><td>1/1</td><td>14/32</td></tr>
</tbody>
</table>

Overall, 151/274 claims passed (55.1%, published 95% CI 49.2% to 60.9%). Equal paper weighting lowered the estimate to 49.3% (43.8% to 54.7%). The authors’ tests for differences across fields gave p = .13 by claim and p = .76 by paper. Neither test establishes equality. Some papers contributed several claims, so the Wilson intervals above may be too narrow.

Composition matters. In economics, 13/18 claims passed with new observations versus 5/20 with independent secondary data. Education used secondary data for 27 of 28 claims. Across all fields, changing the success measure produced estimates from 28.6% to 74.8% on partly different subsets. The size of a relationship matters too. For papers with comparable correlations, the median fell from .25 to .10.

### Independent tests across projects

The rows below use significance and direction. P identifies a published confidence interval. The remaining intervals use the Wilson method. Rows overlap and should never be added.

<table>
<thead>
<tr><th>Field and target</th><th>Source</th><th>Pass / scored</th><th>Success</th><th>Failure</th><th>95% CI for success</th></tr>
</thead>
<tbody>
<tr><td>Brazil, three biomedical assays</td><td><a href="https://doi.org/10.7554/eLife.111001">17. Brazilian Reproducibility Initiative 2026</a></td><td>9/45</td><td>20.0%</td><td>80.0%</td><td>10.9% to 33.8%</td></tr>
<tr><td>Preclinical cancer effects</td><td><a href="https://doi.org/10.7554/eLife.71601">16. Errington et al. 2021</a></td><td>42/97</td><td>43.3%</td><td>56.7%</td><td>25.0% to 62.0% P</td></tr>
<tr><td>Psychology, positive findings</td><td><a href="https://doi.org/10.1126/science.aac4716">1. Open Science Collaboration 2015</a></td><td>35/97</td><td>36.1%</td><td>63.9%</td><td>26.6% to 46.2% P</td></tr>
<tr><td>Cognitive psychology subset</td><td><a href="https://www.reed.edu/psychology/scalp/assets/journal-articles/OSC_RP_2015_Science.pdf">OSC Table 1</a></td><td>21/42</td><td>50.0%</td><td>50.0%</td><td>35.5% to 64.5%</td></tr>
<tr><td>Social psychology subset</td><td><a href="https://www.reed.edu/psychology/scalp/assets/journal-articles/OSC_RP_2015_Science.pdf">OSC Table 1</a></td><td>14/55</td><td>25.5%</td><td>74.5%</td><td>15.8% to 38.3%</td></tr>
<tr><td>Psychology, pooled Many Labs 2 effects</td><td><a href="https://doi.org/10.1177/2515245918810225">3. Klein et al. 2018 (Many Labs 2)</a></td><td>15/28</td><td>53.6%</td><td>46.4%</td><td>35.8% to 70.5%</td></tr>
<tr><td>Laboratory economics</td><td><a href="https://doi.org/10.1126/science.aaf0918">11. Camerer et al. 2016</a></td><td>11/18</td><td>61.1%</td><td>38.9%</td><td>38.6% to 79.7%</td></tr>
<tr><td>Nature and Science social experiments</td><td><a href="https://doi.org/10.1038/s41562-018-0399-z">12. Camerer et al. 2018</a></td><td>13/21</td><td>61.9%</td><td>38.1%</td><td>40.9% to 79.2%</td></tr>
<tr><td>SCORE, claims across both data sources</td><td><a href="https://doi.org/10.1038/s41586-025-10078-y">15. Tyner et al. 2026 (SCORE)</a></td><td>151/274</td><td>55.1%</td><td>44.9%</td><td>49.2% to 60.9% P</td></tr>
</tbody>
</table>

The [psychology project](https://www.reed.edu/psychology/scalp/assets/journal-articles/OSC_RP_2015_Science.pdf) found a difference within its sample. Cognitive effects passed about twice as often as social effects, although both shrank and the original effects and designs differed. The [cancer project](https://cdn.elifesciences.org/articles/71601/elife-71601-v3.pdf) tested many effects per paper. Its wide published interval preserves uncertainty that would be lost by treating 97 effects as independent. The [Brazilian project](https://elifesciences.org/reviewed-preprints/111001) pooled runs within experiments. The original 60 planned experiments are not the denominator for its result.

### Chemistry, physics and mathematics

In [materials chemistry](https://onlinelibrary.wiley.com/doi/full/10.1002/adma.202304832), ten groups tried the same two recipes for porous crystals. For PCN-222, 1/10 produced a pure target phase (10.0%, 95% CI 1.8% to 40.4%). For PCN-224, 3/10 obtained pure disordered dPCN-224 (30.0%, 10.8% to 60.3%). The same labs supplied both sets of results. Phase purity is a property of a product and cannot be equated with statistical significance.

In **particle physics**, [ATLAS and CMS at CERN](https://home.cern/cern-experiments-observe-particle-consistent-with-long-sought-higgs-boson/) independently observed a new particle near the same mass. Separate detectors and analyses can reveal instrument-specific effects while sharing a collider. This tests a particular signal. Two detector teams cannot provide a rate for physics papers.

In **mathematics**, a proof is an argument from stated assumptions. [Lean’s kernel](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) checks a formal proof against its definitions and axioms. People still need to check that the formal statement expresses the intended theorem. An acceptance rate for submitted formal proofs would omit informal mathematics and would answer a different question. Neither example warrants a numerical ranking.

### Can another analyst recover the result?

These studies reuse existing data. The target ranges from execution to numerical agreement. Conditional rates depend heavily on which materials were available.

<table>
<thead>
<tr><th>Field and target</th><th>Source</th><th>Pass / scored</th><th>Success</th><th>Failure</th><th>95% CI for success</th></tr>
</thead>
<tbody>
<tr><td>Macroeconomics, qualitative agreement</td><td><a href="https://doi.org/10.1561/104.00000053">13. Chang &amp; Li 2015/2022</a></td><td>29/59</td><td>49.2%</td><td>50.8%</td><td>36.8% to 61.6%</td></tr>
<tr><td>Economics and politics, inferred scored subset</td><td><a href="https://doi.org/10.1038/s41586-026-10251-x">14. Brodeur et al. 2024/2026 (I4R)</a></td><td>72/84</td><td>85.7%</td><td>14.3%</td><td>76.7% to 91.6%</td></tr>
<tr><td>Science, feasible attempts</td><td><a href="https://doi.org/10.1073/pnas.1708290115">26. Stodden et al. 2018</a></td><td>21/22</td><td>95.5%</td><td>4.5%</td><td>78.2% to 99.2%</td></tr>
<tr><td>Cognition, after contact</td><td><a href="https://doi.org/10.1098/rsos.180448">27. Hardwicke et al. 2018</a></td><td>22/35</td><td>62.9%</td><td>37.1%</td><td>46.3% to 76.8%</td></tr>
<tr><td>Psychological Science, after contact</td><td><a href="https://doi.org/10.1098/rsos.201494">28. Hardwicke et al. 2021</a></td><td>15/25</td><td>60.0%</td><td>40.0%</td><td>40.7% to 76.6%</td></tr>
<tr><td>Registered Reports with code and data</td><td><a href="https://doi.org/10.1177/2515245920918872">30. Obels et al. 2020</a></td><td>21/36</td><td>58.3%</td><td>41.7%</td><td>42.2% to 72.9%</td></tr>
<tr><td>Microarrays, close agreement</td><td><a href="https://doi.org/10.1038/ng.295">32. Ioannidis et al. 2009</a></td><td>2/18</td><td>11.1%</td><td>88.9%</td><td>3.1% to 32.8%</td></tr>
<tr><td>Dataverse, original R files</td><td><a href="https://doi.org/10.1038/s41597-022-01143-6">29. Trisovic et al. 2022</a></td><td>952/3,830</td><td>24.9%</td><td>75.1%</td><td>23.5% to 26.2%</td></tr>
</tbody>
</table>

[Stodden et al.](https://stodden.net/papers/EJP2018.pdf) recovered results for 21 of 22 feasible attempts. Considering the whole access and feasibility process, they estimated 26% of the 204 papers could be reproduced (bootstrap 95% CI 20% to 32%). For [I4R](https://www.nature.com/articles/s41586-026-10251-x/figures/5), 84 is the only integer denominator up to 110 consistent with every bar rounded to two decimal places if each paper has equal weight. The two qualifying bars imply 51 + 21 successes. This reconstruction leaves 26 papers unclassified.

### What scientists remember

[Baker’s survey](https://www.nature.com/articles/533452a) asked about ever trying and failing to reproduce someone else’s experiment. We counted all complete responses in the [public survey file](https://figshare.com/articles/dataset/Nature_Reproducibility_survey/3394951) by area of interest. The intervals refer to respondents. A scientist who repeated 100 experiments successfully and failed once would still answer yes.

<table>
<thead>
<tr><th>Area of interest</th><th>Yes / total</th><th>Yes</th><th>95% CI</th><th>No</th><th>Cannot recall</th></tr>
</thead>
<tbody>
<tr><td>Astronomy and planetary science</td><td>3/6</td><td>50.0%</td><td>18.8% to 81.2%</td><td>3</td><td>0</td></tr>
<tr><td>Biology</td><td>542/703</td><td>77.1%</td><td>73.8% to 80.1%</td><td>142</td><td>19</td></tr>
<tr><td>Chemistry</td><td>92/106</td><td>86.8%</td><td>79.0% to 92.0%</td><td>10</td><td>4</td></tr>
<tr><td>Earth and Environmental Science</td><td>61/95</td><td>64.2%</td><td>54.2% to 73.1%</td><td>33</td><td>1</td></tr>
<tr><td>Engineering</td><td>54/66</td><td>81.8%</td><td>70.9% to 89.3%</td><td>10</td><td>2</td></tr>
<tr><td>Materials Science</td><td>55/73</td><td>75.3%</td><td>64.4% to 83.8%</td><td>18</td><td>0</td></tr>
<tr><td>Medicine</td><td>136/203</td><td>67.0%</td><td>60.3% to 73.1%</td><td>62</td><td>5</td></tr>
<tr><td>Other</td><td>144/233</td><td>61.8%</td><td>55.4% to 67.8%</td><td>77</td><td>12</td></tr>
<tr><td>Physics</td><td>50/91</td><td>54.9%</td><td>44.7% to 64.8%</td><td>34</td><td>7</td></tr>
<tr><td>All respondents</td><td>1,137/1,576</td><td>72.1%</td><td>69.9% to 74.3%</td><td>389</td><td>50</td></tr>
</tbody>
</table>

The combined physics and engineering count is 104/157 (66.2%). The source file separates those fields. For their own work, 877/1,576 respondents reported a failure (55.6%). We retained uncertain answers in the denominator. To reproduce the grouping, skip the two header rows of the tab-separated file, group by column 91 and count Yes in column 80 for others or 79 for self, counting columns from one.

## How to read the scorecards

Each publication links to its DOI. Each numbered note links to the primary evidence used for the decision. Success and failure apply only to the specified unit. Read the test before comparing percentages. A lost effect, an unavailable dataset, a missing software dependency and a rejected drug target imply different things.

Success and failure refer to the indicated endpoint among scored units. Failure is the complement within that denominator. Missing evidence, inapplicable outcomes and a null result have different meanings. N/A means the source supplies no suitable binary outcome. A failed replication alone does not establish an error, its cause or author intent.

Selection bias risk describes how sampling limits generalization to a field. Low requires broad probability sampling with little attrition. Medium indicates systematic selection with limits. High indicates narrow targets, volunteer choice, major attrition or restricted access. For models and reviews the rating concerns generalizing from chosen inputs. Preregistration limits analysis flexibility but cannot make a selected sample representative.

Intervals describe success. We use the original 95% intervals for the Open Science Collaboration (OSC), cancer and overall SCORE, marked P. Other count-based intervals are two-sided Wilson score intervals without continuity correction, z = 1.959964. They assume independent units. Shared papers, sites and software packages can make them too narrow. No interval adjusts for selection or multiple comparisons. Rounded source percentages without counts receive no interval.

Direct replication uses independent observations. Reruns reuse data. Industry screens apply company criteria and surveys record experiences. Additional labels distinguish theory, reviews, predictions, reporting, builds and reuse from these four designs. HTTP 200 verifies a matching identifier and bibliographic record. It cannot verify the underlying observations or private company data.

### Record and version checks

* [Protzko et al.](https://www.nature.com/articles/s41562-023-01749-9) reported 55/64 successful attempts. The [2024 retraction](https://www.nature.com/articles/s41562-024-01997-3) removes the basis for treating 86% as evidence about preregistration. The scorecard preserves the historical claim only.
* The Brazilian initiative revised [its 2025 analysis](https://doi.org/10.1101/2025.04.02.645026) in a [2026 reviewed preprint](https://elifesciences.org/reviewed-preprints/111001). The eligible count changed from 47 to 45. Both versions report nine passes.
* [Chang and Li’s 2015 working paper](https://doi.org/10.17016/FEDS.2015.083) and the 2022 article describe one exercise. The [2024 I4R discussion paper](https://www.iza.org/en/publications/dp/16912/mass-reproducibility-and-replicability-a-new-hope) is represented by its 2026 Nature version. For [Pineau et al.](https://www.jmlr.org/papers/volume22/20-303/20-303.pdf), OpenAlex links the JMLR paper to the arXiv DOI. That identifier belongs to the preprint.
* [Hardwicke et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7890505/) audited Psychological Science papers and published in Royal Society Open Science. [Trisovic et al.](https://www.nature.com/articles/s41597-022-01143-6) give different percentages in the abstract and the results. We use the explicit counts in RQ 4 and show both descriptions below.

## Psychology and behavioral research

<table>
<thead>
<tr><th>Publication, field and type</th><th>Sample</th><th>Pass / scored</th><th>Success</th><th>Failure</th><th>95% CI</th><th>Risk</th><th>What counts as failure</th></tr>
</thead>
<tbody>
<tr><td><a href="https://doi.org/10.1126/science.aac4716">1. Open Science Collaboration 2015</a><br>Psychology<br><i>Direct Empirical Replication</i></td><td>100 studies in three journals from 2008, 97 classified as positive</td><td>35/97<br>original positive findings</td><td>36.1%</td><td>63.9%</td><td>26.6% to 46.2% P</td><td>Medium</td><td>Replication p ≥ .05 or opposite sign. The authors counted four borderline originals as positive and excluded three nulls.</td></tr>
<tr><td><a href="https://doi.org/10.1027/1864-9335/a000178">2. Klein et al. 2014 (Many Labs 1)</a><br>Psychology<br><i>Direct Empirical Replication</i></td><td>13 effects, 36 samples, 6,344 participants</td><td>10/13<br>effects</td><td>76.9%</td><td>23.1%</td><td>49.7% to 91.8%</td><td>High</td><td>Outside the authors’ consistent support category, including one weak result and two unsupported effects. No uniform p cutoff for this classification.</td></tr>
<tr><td><a href="https://doi.org/10.1177/2515245918810225">3. Klein et al. 2018 (Many Labs 2)</a><br>Psychology<br><i>Direct Empirical Replication</i></td><td>28 effects, 125 samples, 15,305 participants across 36 countries and territories</td><td>15/28<br>effects</td><td>53.6%</td><td>46.4%</td><td>35.8% to 70.5%</td><td>High</td><td>Aggregate effect p ≥ .05 or opposite sign. A stricter p &lt; .0001 retained 14/28.</td></tr>
<tr><td><a href="https://doi.org/10.1016/j.jesp.2015.10.012">4. Ebersole et al. 2016 (Many Labs 3)</a><br>Psychology<br><i>Direct Empirical Replication</i></td><td>10 effects, 20 student pools (2,696 participants) plus 737 online</td><td>3/10<br>original target effects</td><td>30.0%</td><td>70.0%</td><td>10.8% to 60.3%</td><td>High</td><td>Original focal pattern absent in aggregate by the authors’ task-specific tests. Three added main effects cannot substitute for missing interactions.</td></tr>
<tr><td><a href="https://doi.org/10.1525/collabra.35271">5. Klein et al. 2022 (Many Labs 4)</a><br>Psychology<br><i>Direct Empirical Replication</i></td><td>One target, 17 labs, 1,550 participants after initial exclusions</td><td>0/1<br>target effect</td><td>0.0%</td><td>100.0%</td><td>0.0% to 79.3%</td><td>High</td><td>Pooled random-effects 95% CI fails to establish a positive shift in preference for pro-American essay authors.</td></tr>
<tr><td><a href="https://doi.org/10.1177/2515245920958687">6. Ebersole et al. 2020 (Many Labs 5)</a><br>Psychology<br><i>Direct Empirical Replication</i></td><td>10 Open Science Collaboration targets, two protocols each</td><td>2/10<br>revised protocols</td><td>20.0%</td><td>80.0%</td><td>5.7% to 51.0%</td><td>High</td><td>Revised protocol meta-analytic p ≥ .05 or opposite sign.</td></tr>
<tr><td><a href="https://doi.org/10.1177/1745691614543974">7. Simons et al. 2014</a><br>Psychology<br><i>Methods article</i></td><td>Registered Replication Reports format, no study cohort</td><td>N/A</td><td>N/A</td><td>N/A</td><td>N/A</td><td>High</td><td>No binary criterion. Independent labs follow a common registered protocol and estimate a pooled effect.</td></tr>
<tr><td><a href="https://doi.org/10.1038/s41562-023-01749-9">8. Protzko et al. 2023 (retracted 2024)</a><br>Behavioral science<br><i>Direct Empirical Replication</i></td><td>16 discoveries from four labs, 64 repeat attempts</td><td>Retracted<br>55/64<br>attempts in retracted report</td><td>85.9%</td><td>14.1%</td><td>N/A</td><td>High</td><td>Reported criterion was p ≥ .05 or opposite direction. Excluded from synthesis.</td></tr>
<tr><td><a href="https://doi.org/10.1073/pnas.2208863120">9. Youyou et al. 2023</a><br>Psychology<br><i>Machine learning prediction</i></td><td>14,126 papers from six leading journals over 20 years</td><td>N/A</td><td>N/A</td><td>N/A</td><td>N/A</td><td>High</td><td>No observed pass or fail for the scored corpus. Scores estimate relative replication likelihood.</td></tr>
<tr><td><a href="https://doi.org/10.1146/annurev-psych-020821-114157">10. Nosek et al. 2022</a><br>Psychology<br><i>Evidence review</i></td><td>77 multisite replications within a review of 307 replications</td><td>Reported %<br>multisite replications</td><td>56.0%</td><td>44.0%</td><td>N/A</td><td>High</td><td>No same-direction p &lt; .05 in the multisite subset. Original nulls and effects unavailable as r excluded in Figure 1.</td></tr>
</tbody>
</table>

**[1. Open Science Collaboration 2015](https://www.reed.edu/psychology/scalp/assets/journal-articles/OSC_RP_2015_Science.pdf)** · Table 1, significance testing and Correlates of reproducibility.

Published behavioral associations tended to weaken on retest. Mean r fell from .403 to .197. Under the same significance rule, 21/42 cognitive and 14/55 social effects recurred. Design and power differed. *Selection.* A defined journal and year frame still depended on which studies teams could undertake.

**[2. Klein et al. 2014 (Many Labs 1)](https://www.research.unipd.it/bitstream/11577/2688304/1/ManyLabs.2014.SP.fulltext.pdf)** · Abstract, Table 2 and Results.

Imagining contact showed weak evidence of reducing prejudice. The predicted shifts in political conservatism after flag cues and in support for the status quo after money cues did not recur. *Selection.* The team chose brief, simple tasks, including some already known to replicate.

**[3. Klein et al. 2018 (Many Labs 2)](https://journals.sagepub.com/doi/full/10.1177/2515245918810225)** · Abstract, disgust sensitivity results and Discussion.

Most reported effects weakened across the new samples. Median comparable Cohen’s d fell from .60 to .15. For instance, the reported extra influence of disgust sensitivity on judgments of intent for same-sex kissing versus kissing in general shrank from q = .70 to .05. *Selection.* Preregistered, peer-reviewed protocols for deliberately chosen short, simple tasks.

**[4. Ebersole et al. 2016 (Many Labs 3)](https://existentialpsych.sites.tamu.edu/wp-content/uploads/sites/152/2016/09/Many-Labs-3.pdf)** · Sections 3.2 and 5.1, Discussion.

Conflicting word and color cues still slowed responses. Semester timing did little to explain why most other target effects failed to recur. *Selection.* Tasks were chosen to fit a timed student battery at volunteer sites.

**[5. Klein et al. 2022 (Many Labs 4)](https://online.ucpress.edu/collabra/article/8/1/35271/168050/Many-Labs-4-Failure-to-Replicate-Mortality)** · Research Question 1, exclusion set 1 and Figure 1.

Reminders of death were expected to increase preference for pro-American writers. The pooled difference was small and uncertain (Hedges’ g .07, 95% CI −.03 to .17). The effect of author input remained unresolved. *Selection.* One classic effect selected to test original-author involvement.

**[6. Ebersole et al. 2020 (Many Labs 5)](https://escholarship.org/content/qt79b094qz/qt79b094qz.pdf)** · Table 3, protocol moderator tests and note 5.

Reviewers proposed changes to improve replication. Two revised protocols met the criterion versus zero using the earlier designs again. The estimated average benefit of revision was near zero. *Selection.* Authors had raised design concerns. Only one of these ten effects had met the earlier replication criterion.

**[7. Simons et al. 2014](https://journals.sagepub.com/doi/full/10.1177/1745691614543974)** · Pages 552 to 555, treatment of meta-analysis.

The format asks how large a reported effect is across laboratories. This introduction describes the design and supplies no series-wide rate. *Selection.* Selected targets in this publication format cannot represent the discipline.

**[8. Protzko et al. 2023 (retracted 2024)](https://www.nature.com/articles/s41562-023-01749-9)** · Results and 2024 retraction notice.

The reported 86% was used to argue for high replicability under rigorous practices. The 2024 retraction cited problems with preregistration claims, outcome selection and reporting. This figure cannot establish that preregistration raises replication success. *Selection.* Lab-selected discoveries and repeated attempts per discovery. The paper was retracted.

**[9. Youyou et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9963456/)** · Results and Figure 1.

The model assigned experimental studies lower scores than nonexperimental studies. Its mean score of .42 cannot be read as 42% of papers replicating. *Selection.* Elite journals and dependence on the training set limit transport to other publications.

**[10. Nosek et al. 2022](https://www.annualreviews.org/doi/pdf/10.1146/annurev-psych-020821-114157)** · Figure 1 and accompanying text, multisite subset.

The multisite subset recovered effects about 53% as large as originally reported. Its 56% significance rate measures a different outcome. The broader review separately discussed the subsequently retracted Protzko work. *Selection.* Prominent projects include Many Labs and Registered Replication Reports. This review overlaps primary rows.

## Economics and social science

<table>
<thead>
<tr><th>Publication, field and type</th><th>Sample</th><th>Pass / scored</th><th>Success</th><th>Failure</th><th>95% CI</th><th>Risk</th><th>What counts as failure</th></tr>
</thead>
<tbody>
<tr><td><a href="https://doi.org/10.1126/science.aaf0918">11. Camerer et al. 2016</a><br>Experimental economics<br><i>Direct Empirical Replication</i></td><td>18 laboratory studies from AER and QJE, 2011 to 2014</td><td>11/18<br>experiments</td><td>61.1%</td><td>38.9%</td><td>38.6% to 79.7%</td><td>High</td><td>No effect in the original direction significant at the 5% level.</td></tr>
<tr><td><a href="https://doi.org/10.1038/s41562-018-0399-z">12. Camerer et al. 2018</a><br>Social science<br><i>Direct Empirical Replication</i></td><td>21 experiments in Nature and Science, 2010 to 2015</td><td>13/21<br>experiments</td><td>61.9%</td><td>38.1%</td><td>40.9% to 79.2%</td><td>High</td><td>No same-direction two-sided p &lt; .05 at stage one or, if continued, after pooling both stages.</td></tr>
<tr><td><a href="https://doi.org/10.1561/104.00000053">13. Chang &amp; Li 2015/2022</a><br>Macroeconomics<br><i>Computational Code/Data Rerun</i></td><td>67 papers in 13 journals, excluding 6 confidential and 2 lacking software</td><td>29/59<br>eligible papers</td><td>49.2%</td><td>50.8%</td><td>36.8% to 61.6%</td><td>High</td><td>Unable to recover key qualitative GDP results from supplied files after limited edits and author help, including missing files.</td></tr>
<tr><td><a href="https://doi.org/10.1038/s41586-026-10251-x">14. Brodeur et al. 2024/2026 (I4R)</a><br>Economics and political science<br><i>Computational Code/Data Rerun</i></td><td>110 articles in the full project, 79 economics and 31 political science</td><td>72/84<br>scored papers</td><td>85.7%</td><td>14.3%</td><td>76.7% to 91.6%</td><td>High</td><td>Score outside levels 5 and 10. Incomplete materials, execution failure or inconsistent results. Path and dependency repairs permitted.</td></tr>
<tr><td><a href="https://doi.org/10.1038/s41586-025-10078-y">15. Tyner et al. 2026 (SCORE)</a><br>Social and behavioral sciences<br><i>Direct Empirical Replication</i></td><td>274 positive claims in 164 papers from 54 journals, 2009 to 2018</td><td>151/274<br>distinct claims</td><td>55.1%</td><td>44.9%</td><td>49.2% to 60.9% P</td><td>Medium</td><td>No p &lt; .05 in the original pattern in new or independent secondary data.</td></tr>
</tbody>
</table>

**[11. Camerer et al. 2016](https://pubmed.ncbi.nlm.nih.gov/26940865/)** · Abstract.

Laboratory interventions changed decisions in the predicted direction often enough to pass in 11 tests. The average replicated effect was 66% of the original. *Selection.* Two leading journals and lab experiments only. Plans were public and powered for the original effects.

**[12. Camerer et al. 2018](https://pubmed.ncbi.nlm.nih.gov/31346273/)** · Abstract and full text pp. 637 to 639, two-stage design.

Even after allowing more data for initially inconclusive results, eight behavioral contrasts missed the criterion. Effects averaged about half their published size. *Selection.* Flagship journals, accessible samples and one focal significant comparison per paper.

**[13. Chang & Li 2015/2022](https://www.federalreserve.gov/econresdata/feds/2015/files/2015083pap.pdf)** · Abstract, pp. 7 to 8 and Table 4 of working paper. Journal abstract confirms 29/59.

A spending multiplier above one could count as agreeing with a published value of two. Even with this tolerance, only 22 papers passed unaided and seven more with help. *Selection.* US GDP studies only. Access and software exclusions change the denominator.

**[14. Brodeur et al. 2024/2026 (I4R)](https://meta-analysis.cz/reproducibility/reproducibility.pdf)** · Sections 4 and 11.8 and Extended Data Fig. 1, reconstructed counts.

Most selected results could be regenerated from analysis or raw data. The figure reports 60.71% at level 5 plus 25.00% at level 10. In separate robustness checks, 72% of significant estimates retained significance and sign. The graph implies 72/84 under equal paper weights. It does not establish 94/110. *Selection.* Leading journals required sharing. Most teams chose their paper and many packages had editorial checks.

**[15. Tyner et al. 2026 (SCORE)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13456834/)** · Abstract, Outcomes by statistical significance and Tables 1 to 4.

Only about half the reported relationships recurred. Giving papers equal weight yielded 49.3% (95% CI 43.8 to 54.7). Median paper-level correlation fell from .25 to .10 among comparable estimates. *Selection.* Random sampling within selected journals, then nonrandom matching to teams. Only 164 of 1,500 eligible papers were completed.

## Biomedical research and clinical evidence

<table>
<thead>
<tr><th>Publication, field and type</th><th>Sample</th><th>Pass / scored</th><th>Success</th><th>Failure</th><th>95% CI</th><th>Risk</th><th>What counts as failure</th></tr>
</thead>
<tbody>
<tr><td><a href="https://doi.org/10.7554/eLife.71601">16. Errington et al. 2021</a><br>Preclinical cancer biology<br><i>Direct Empirical Replication</i></td><td>53 papers targeted, 23 completed in part or whole, 50 experiments, 158 effects. Of 112 with original significance tests, 97 were interpreted as positive.</td><td>42/97<br>original positive numerical effects with tests</td><td>43.3%</td><td>56.7%</td><td>25.0% to 62.0% P</td><td>High</td><td>Replication p ≥ 0.05 or significant in the opposite direction. Original positivity follows the authors’ interpretation.</td></tr>
<tr><td><a href="https://doi.org/10.7554/eLife.111001">17. Brazilian Reproducibility Initiative 2026</a><br>Brazilian biomedical research<br><i>Direct Empirical Replication</i></td><td>60 experiments planned, 56 attempted in 143 runs. Primary analysis covered 45 experiments, with 90 individual runs scored separately.</td><td>9/45<br>experiments with pooled replication results</td><td>20.0%</td><td>80.0%</td><td>10.9% to 33.8%</td><td>Medium</td><td>The fixed-effect meta-analysis of repeat runs per experiment had p ≥ 0.05 or the wrong sign.</td></tr>
<tr><td><a href="https://doi.org/10.1038/483531a">18. Begley and Ellis 2012</a><br>Preclinical oncology at Amgen<br><i>Proprietary Industry Screen</i></td><td>53 landmark papers selected over a decade</td><td>6/53<br>papers</td><td>11.3%</td><td>88.7%</td><td>5.3% to 22.6%</td><td>High</td><td>Amgen could not confirm the key finding robustly enough for drug development, sometimes testing additional models. No uniform statistical cutoff was disclosed.</td></tr>
<tr><td><a href="https://doi.org/10.1038/nrd3439-c1">19. Prinz et al. 2011</a><br>Drug target validation at Bayer<br><i>Proprietary Industry Screen</i></td><td>23 lab heads described 67 projects, including 47 in oncology. Figure 1d contrasts 57 projects with clear outcomes.</td><td>14/57<br>fully concordant or inconsistent projects only</td><td>24.6%</td><td>75.4%</td><td>15.2% to 37.1%</td><td>High</td><td>For this conditional comparison, an inconsistency in Bayer’s validation work. Exclude the 10 partially concordant or inapplicable cases from both sides.</td></tr>
<tr><td><a href="https://doi.org/10.1371/journal.pbio.1002165">20. Freedman et al. 2015</a><br>US preclinical research spending<br><i>Economic model</i></td><td>2012 US spending baseline and four categories of potential error</td><td>N/A</td><td>N/A</td><td>N/A</td><td>N/A</td><td>High</td><td>No trial-level outcome. The cost calculation assumes 50% irreproducibility across design, reagents, protocols and analysis or reporting.</td></tr>
<tr><td><a href="https://doi.org/10.1001/jama.294.2.218">21. Ioannidis 2005 (JAMA)</a><br>Clinical interventions<br><i>Comparative clinical evidence review</i></td><td>49 highly cited studies, 45 claiming efficacy, 34 with eligible follow-up evidence</td><td>20/34<br>efficacy claims with follow-up</td><td>58.8%</td><td>41.2%</td><td>42.2% to 73.6%</td><td>High</td><td>Later research found no efficacy, at most half the original relative risk reduction, short-lived benefit or limited applicability. This combines contradiction and attenuation.</td></tr>
<tr><td><a href="https://doi.org/10.1371/journal.pmed.0020124">22. Ioannidis 2005 (PLOS Medicine)</a><br>Statistical theory across fields<br><i>Theoretical model</i></td><td>Hypothetical research settings, no empirical sample</td><td>N/A</td><td>N/A</td><td>N/A</td><td>N/A</td><td>High</td><td>A declared finding corresponds to a false relationship in the model. There is no repeat experiment.</td></tr>
</tbody>
</table>

**[16. Errington et al. 2021](https://cdn.elifesciences.org/articles/71601/elife-71601-v3.pdf)** · Table 1 and Evaluating replications against a null hypothesis, pp. 4 to 5.

Of 97 reported biological effects, 42 recurred significantly in the same direction, 48 were inconclusive and 7 significant in reverse. The authors give a 95% CI of 25% to 62%. Including agreement on null results changes the count to 53/112. *Selection.* High-impact papers, substantial feasibility losses and multiple effects per paper.

**[17. Brazilian Reproducibility Initiative 2026](https://elifesciences.org/reviewed-preprints/111001)** · Reviewed preprint v1, Data analysis and validation, Tables 1 and 3.

For cell viability, gene expression and rodent anxiety, 41 of 45 pooled effects were smaller. Data and eligibility rechecks changed 9/47 in the 2025 bioRxiv report to 9/45 in the 2026 eLife reviewed preprint. Scoring runs individually gave 17/90. *Selection.* Random article sampling followed by significance, assay, cost, lab availability and validation filters. Higher variability reduced power.

**[18. Begley and Ellis 2012](https://www.nature.com/articles/483531a)** · Reproducibility of research findings and accompanying text.

These papers proposed new cancer targets or therapeutic uses. Six cleared the internal validation standard. Failure to advance a project leaves open whether the original effect holds in a narrower setting. *Selection.* Deliberate selection for novelty and commercial relevance. Individual protocols and results were unavailable for independent checking.

**[19. Prinz et al. 2011](https://www.nature.com/articles/nrd3439-c1)** · Figure 1c and 1d, counts summed by row in 1d.

Published evidence suggested viable drug targets. Across all 67 projects, 14 agreed fully with internal results (21%, described as roughly 20% to 25%) and 43 showed inconsistencies. Partial support and inapplicable comparisons preclude a binary failure rate for all projects. *Selection.* Company-selected projects and retrospective internal reports, often using adapted models.

**[20. Freedman et al. 2015](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002165)** · Figure 2 and Economic Impact of Irreproducibility.

Applying 50% to an estimated $56.4 billion annual preclinical budget yields about $28 billion per year associated with irreproducible work. The model cannot establish the amount recoverable or the proportion of individual experiments that fail. *Selection.* Few heterogeneous inputs, including extrapolation from clinical research. Risk refers to the evidence used as model inputs.

**[21. Ioannidis 2005 (JAMA)](https://jamanetwork.com/journals/jama/fullarticle/201218)** · Methods, study classification, and abstract Results.

Of 45 reported treatment or prevention benefits, later studies supported 20, contradicted 7 and qualified or reduced 7. Eleven remained largely unchallenged. Counting confirmed benefits across all 45 gives 44%, with 11 still unresolved. *Selection.* Over 1,000 citations in selected high-impact journals and a second filter for available follow-up.

**[22. Ioannidis 2005 (PLOS Medicine)](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.0020124)** · Tables 1 to 4, model and illustrative examples.

A significant result need not identify a real relationship. Low prior odds, weak power or bias can push modeled positive predictive value below half. The paper provides no measured cross-field failure fraction. *Selection.* High risk if illustrative assumptions are generalized to the literature. Sampling bias itself is inapplicable.

## Software, data and numerical results

<table>
<thead>
<tr><th>Publication, field and type</th><th>Sample</th><th>Pass / scored</th><th>Success</th><th>Failure</th><th>95% CI</th><th>Risk</th><th>What counts as failure</th></tr>
</thead>
<tbody>
<tr><td><a href="https://doi.org/10.1145/2812803">23. Collberg &amp; Proebsting 2016</a><br>Computer systems<br><i>Software build audit</i></td><td>601 papers from 13 ACM venues, 402 eligible after hardware, code and contact exclusions</td><td>194/402<br>papers with code-based results</td><td>48.3%</td><td>51.7%</td><td>43.4% to 53.1%</td><td>Medium</td><td>Investigators could not obtain and build the code even with extra effort (weak repeatability B). Author assurances alone did not count.</td></tr>
<tr><td><a href="https://doi.org/10.1609/aaai.v32i1.11503">24. Gundersen &amp; Kjensmo 2018</a><br>Artificial intelligence<br><i>Reporting audit</i></td><td>400 papers across four AAAI and IJCAI meetings, 325 empirical</td><td>0/325<br>empirical papers assessed for full documentation</td><td>0.0%</td><td>100.0%</td><td>0.0% to 1.2%</td><td>Medium</td><td>None of the three strict reporting tests (R1, R2, R3) passed. Each requires all items in its scope, including every method item.</td></tr>
<tr><td><a href="https://doi.org/10.48550/arxiv.2003.12206">25. Pineau et al. 2021</a><br>Machine learning<br><i>Program evaluation</i></td><td>6,743 NeurIPS 2019 submissions, 173 papers chosen by challenge participants and 84 reports reviewed</td><td>N/A</td><td>N/A</td><td>N/A</td><td>N/A</td><td>High</td><td>No uniform pass criterion. Teams evaluated different combinations of methods, results and claims.</td></tr>
<tr><td><a href="https://doi.org/10.1073/pnas.1708290115">26. Stodden et al. 2018</a><br>Multidisciplinary computational science<br><i>Computational Code/Data Rerun</i></td><td>204 Science papers, 89 with materials, 56 feasible, 22 randomly chosen for attempts</td><td>21/22<br>attempted papers</td><td>95.5%</td><td>4.5%</td><td>78.2% to 99.2%</td><td>High</td><td>Unable to reconstruct computational findings with available materials, allowing code writing and reasonable parameter guesses. Resource limits alone did not count.</td></tr>
<tr><td><a href="https://doi.org/10.1098/rsos.180448">27. Hardwicke et al. 2018</a><br>Cognitive psychology<br><i>Computational Code/Data Rerun</i></td><td>35 Cognition articles with reusable data, 1,324 target values</td><td>22/35<br>articles</td><td>62.9%</td><td>37.1%</td><td>46.3% to 76.8%</td><td>High</td><td>Any target with at least 10% numerical error, a significance decision reversal at 0.05 or insufficient information after outreach.</td></tr>
<tr><td><a href="https://doi.org/10.1098/rsos.201494">28. Hardwicke et al. 2021</a><br>Psychology<br><i>Computational Code/Data Rerun</i></td><td>25 Psychological Science articles with open data badges, 789 values</td><td>15/25<br>articles</td><td>60.0%</td><td>40.0%</td><td>40.7% to 76.6%</td><td>High</td><td>After outreach, any numerical error of at least 10% under Methods, a decision reversal at the study threshold (default 0.05) or missing information.</td></tr>
<tr><td><a href="https://doi.org/10.1038/s41597-022-01143-6">29. Trisovic et al. 2022</a><br>Data science and political science<br><i>Computational Code/Data Rerun</i></td><td>9,078 R files across 2,109 Harvard Dataverse packages, 3,830 scored before cleaning</td><td>952/3,830<br>scored original R files</td><td>24.9%</td><td>75.1%</td><td>23.5% to 26.2%</td><td>High</td><td>An error in all three R versions. One success sufficed. Unresolved timeouts and unscored files were excluded.</td></tr>
<tr><td><a href="https://doi.org/10.1177/2515245920918872">30. Obels et al. 2020</a><br>Psychology<br><i>Computational Code/Data Rerun</i></td><td>62 eligible Registered Reports from 2014 to 2018, 36 sharing both data and code</td><td>21/36<br>reports sharing both inputs</td><td>58.3%</td><td>41.7%</td><td>42.2% to 72.9%</td><td>High</td><td>Could not recover the main statistics and tests with at most minor script changes such as paths and libraries. The test allowed missing figures.</td></tr>
<tr><td><a href="https://doi.org/10.1371/journal.pbio.1002295">31. Roche et al. 2015</a><br>Ecology and evolution<br><i>Data reusability audit</i></td><td>100 nonmolecular datasets from seven journals archived in Dryad in 2012 and 2013</td><td>36/100<br>datasets</td><td>36.0%</td><td>64.0%</td><td>27.3% to 45.8%</td><td>High</td><td>Archiving choices partly or fully prevented reuse through missing metadata, processed values or unsuitable formats.</td></tr>
<tr><td><a href="https://doi.org/10.1038/ng.295">32. Ioannidis et al. 2009</a><br>Genomics and biostatistics<br><i>Computational Code/Data Rerun</i></td><td>18 Nature Genetics papers from 2005 and 2006, first eligible differential expression table or figure per paper</td><td>2/18<br>target analyses</td><td>11.1%</td><td>88.9%</td><td>3.1% to 32.8%</td><td>Medium</td><td>Strict category required reproduction in principle with at most minor differences by analyst judgment. Partial matches and unavailable analyses failed that threshold.</td></tr>
</tbody>
</table>

**[23. Collberg & Proebsting 2016](https://www-dyliss.irisa.fr/files/2023/09/Repeatability_Computer_Science_Research.pdf)** · Authors’ companion technical report, section 4 and Table 2, total row.

Only 130 codebases built in 30 minutes. Allowing more time raised that to 194. A build does not establish that a system achieves its reported performance. *Selection.* Selected practical venues. Excluded special hardware and repeat contacts.

**[24. Gundersen & Kjensmo 2018](https://cdn.aaai.org/ojs/11503/11503-13-15031-1-2-20201228.pdf)** · Tables 1 and 2 and discussion of binary RX scores.

No paper met a full checklist. Papers documented 24% to 26% of items on average across the three scales. Nobody tested whether the algorithms would work again. *Selection.* Two conferences, four editions and 50 nonrandom selections.

**[25. Pineau et al. 2021](https://www.jmlr.org/papers/volume22/20-303/20-303.pdf)** · Tables 1 and 2 and section 4.

Authors reported code with 74.4% of camera-ready papers. This measures sharing. The challenge did not yield a conference-wide rerun rate. The DOI identifies the preprint. The journal source is JMLR 22(164). *Selection.* Volunteers chose papers and only a subset led to reviewed reports.

**[26. Stodden et al. 2018](https://stodden.net/papers/EJP2018.pdf)** · Reproducing Published Results, Replication and Evaluation Methods and Discussion.

The only unsuccessful attempt lacked usable extraction tools. Factoring in access and feasibility, authors estimated 26% of the full sample could be reproduced (bootstrap 95% CI 20% to 32%). *Selection.* The initial draw was random, but attempts required artifacts and a favorable feasibility review.

**[27. Hardwicke et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6124055/)** · Study 2, classification of article-level outcomes and results.

Only 11 articles met the criterion unaided. Author help resolved another 11. The 64 unresolved values gave no clear indication of serious changes to conclusions. *Selection.* Random within the reusable data subset, targeting straightforward analyses.

**[28. Hardwicke et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7890505/)** · Methods, Table 1 and abstract.

Nine articles passed unaided and six more after clarification. The remaining 37 major discrepancies did not appear to change conclusions. Royal Society Open Science published this audit. *Selection.* Only badged articles with previously screened reusable data qualified.

**[29. Trisovic et al. 2022](https://www.nature.com/articles/s41597-022-01143-6)** · RQ 4, combined runs after Table 1 and Fig. 10b.

The results table gives 952 successes and 2,878 errors before cleaning and 1,472 successes in 3,695 scored files after cleaning. These imply 75% and 60% errors versus 74% and 56% in the abstract. In the American Journal of Political Science subset, 61.7% of 316 files ran after cleaning. Execution alone cannot confirm numerical results. *Selection.* Public deposits only. Files cluster within packages, and timeouts remove many cases.

**[30. Obels et al. 2020](https://www.imprs-life.mpg.de/318287/1_2020_analysis-of-open-data.pdf)** · Abstract, Fig. 1 and Results, pp. 232 to 233.

Scripts ran in 31 cases, but only 21 yielded the main reported results. A working script alone did not ensure the published numbers could be recovered. *Selection.* Single-team Registered Reports with shared inputs. Coders judged which tests were central.

**[31. Roche et al. 2015](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002295)** · Table 1 and Fig. 2A and 2B.

Archiving made files available but only 36 datasets avoided the reuse barriers. Separately, 56 were incomplete. No ecological effect was retested. *Selection.* Only public deposits from journals with strong archiving policies.

**[32. Ioannidis et al. 2009](https://www.nature.com/articles/ng.295)** · Methods, Table 3 and Fig. 1.

Two gene expression comparisons matched closely, six showed discrepancies and ten could not be reproduced, often because data were unavailable. Missing data leave the biological claim unresolved. *Selection.* Systematic target choice in one journal and one technology.

## Materials chemistry and cross-field evidence

<table>
<thead>
<tr><th>Publication, field and type</th><th>Sample</th><th>Pass / scored</th><th>Success</th><th>Failure</th><th>95% CI</th><th>Risk</th><th>What counts as failure</th></tr>
</thead>
<tbody>
<tr><td><a href="https://doi.org/10.1002/adma.202304832">33. Boström et al. 2024 (online 2023)</a><br>Materials chemistry<br><i>Direct Empirical Replication</i></td><td>10 research groups each tried two published protocols</td><td>1/10<br>PCN-222 syntheses</td><td>10.0%</td><td>90.0%</td><td>1.8% to 40.4%</td><td>High</td><td>The PCN-222 protocol did not yield phase-pure PCN-222 by structural characterization. The second target is separate.</td></tr>
<tr><td><a href="https://doi.org/10.1038/533452a">34. Baker 2016</a><br>Cross-field<br><i>Scientist Survey</i></td><td>1,576 completed online questionnaires</td><td>N/A</td><td>N/A</td><td>N/A</td><td>N/A</td><td>High</td><td>Ever tried and failed to reproduce someone else’s experiment. No count of attempts or successful repeats.</td></tr>
<tr><td><a href="https://doi.org/10.1073/pnas.1708272114">35. Fanelli 2018</a><br>Cross-field<br><i>Evidence review</i></td><td>Opinion and synthesis across multiple bodies of evidence</td><td>N/A</td><td>N/A</td><td>N/A</td><td>N/A</td><td>High</td><td>No new trial or binary decision rule.</td></tr>
</tbody>
</table>

**[33. Boström et al. 2024 (online 2023)](https://onlinelibrary.wiley.com/doi/full/10.1002/adma.202304832)** · Summary graphic and discussion of phase purity.

The recipes were expected to yield specific porous solids. One group obtained pure PCN-222. For PCN-224, three groups obtained the pure linker-disordered form dPCN-224. Mixtures can contain some target material. *Selection.* Two deliberately challenging related materials, with the same groups testing both.

**[34. Baker 2016](https://www.nature.com/articles/533452a)** · Survey graphic and Nature raw data, Figshare file 5304313.

1,137 of 1,576 recalled at least one failed attempt with someone else’s experiment. For their own work, 877 did. One person could experience many successes as well. *Selection.* Voluntary Nature survey. Recall, career length and exposure to attempts vary.

**[35. Fanelli 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856498/)** · Opening argument and conclusions.

The view that research reliability has broadly worsened over time requires trend evidence. The reviewed indicators did not establish a general decline. *Selection.* Narrative choice of heterogeneous literature and indirect indicators.

## Search and verification

We searched by author, project, title and outcome using journal sites, PubMed, PMC, institutional copies and project materials. We checked original reports, supplements and notices where relevant. Search terms included Many Labs, direct replication, computational reproducibility, interlaboratory synthesis and SCORE. The specified reading list anchors the selection. No exhaustive database export, screening flow or publication-bias adjustment was performed.

We counted working papers and their final versions once. The 35 records include a retracted paper for traceability. Its results are excluded from comparisons. Some publications reuse targets, including Many Labs 5 and the Nosek review. No results are pooled across papers.

All 35 primary identifiers and three related identifiers returned HTTP 200 with matching DOIs on 1 January 2027. Crossref supplied 34 records and OpenAlex supplied four. The JSON records the successful endpoint, time and bibliographic metadata for each lookup. The three additional checks cover the Protzko retraction, the Brazilian preprint and the Chang and Li working paper. The counts describe this bibliography alone. They do not change the repository’s audit ledger.
