# Respiratory, sepsis and infectious disease trial audit
Factory 101 · Wave 2 · Lane 7 · Publication years 2018–2026

Three abstract-highlighted comparisons in two papers change from significant to nonsignificant at 0.05 under all three unadjusted tests. None was established as a formally designated primary endpoint. The checks concern the consistency of the reported numbers. Patient-level data were unavailable. These results do not establish which source value should change or whether the treatments differ.

## Screening and coverage

| Stage | Count |
|---|---:|
| Europe PMC rows across 40 searches, including duplicates | 135,347 |
| Unique PMC records requested | 32,021 |
| JATS records screened | 32,020 |
| Excluded after XML retrieval | 27,794 |
| Unique reports scanned | 4,226 |
| Indexed as randomized controlled trials | 2,547 |
| Tables inspected / two-arm tables | 14,513 / 2,104 |
| Table contrasts / prose contrasts / intervals | 6,065 / 504 / 9,112 |
| Table flags / prose flags / interval flags | 28 / 5 / 22 |
| Reports flagged by numerical screens | 44 |
| Reports with an NCT identifier / article–study links | 1,861 / 2,252 |
| Reports with 1–3 identifiers / selected reports | 1,820 / 1,500 |

The final corpus is 274 below the midpoint and within the requested 4,200–4,800 range. PMC7617818 could not be retrieved. XML exclusions included 36 abstract matches, 8,807 full-text matches and 6 additional immunization-related exclusions. The metadata screen separately excluded 3 title matches and 9 prior DOI matches. All accepted records passed the text exclusions and had no overlap with the 12,150 prior DOIs.

The unit is a publication. Several publications can describe one trial. Selection used Europe PMC journal metadata, JATS article type, subject terms and trial indexing or allocation evidence. The review restored 289 records with [specific allocation passages](../code/reviewed_inclusions.json). The scope includes randomized comparisons of mechanical ventilation settings during surgery. Peer review and eligibility were inferred from metadata and text across the corpus. Some ancillary analyses or classification errors may remain. Only machine-readable text and tables were scanned. The counts cannot estimate prevalence across all trials.

## Level 3 · abstract-highlighted results

Odds ratios use the first arm divided by the second. Intervals use the log-Wald method. Fisher tests use two-sided probability ordering. Both chi-square tests use one degree of freedom. Values in the tables are rounded. [Full precision, source rows and quotations](verified_findings.json) are available for each finding.

### Clinical analysis of 45 cases of chronic respiratory failure treated by noninvasive ventilator combined with bronchodilator and anti-infective drugs

Huwei Huang, Yuanyuan Xu, Qiaolian Li. *European Journal of Medical Research* (2025). [10.1186/s40001-025-02341-9](https://doi.org/10.1186/s40001-025-02341-9) · [PMID 39953618](https://pubmed.ncbi.nlm.nih.gov/39953618/) · [PMC11827159](https://pmc.ncbi.nlm.nih.gov/articles/PMC11827159/) · [Local XML](../raw_sources/PMC11827159.xml)

Correspondence: Huwei Huang ([redacted - see original publication])

Headline clinical efficacy. No formal primary designation identified. The binary total is explicitly defined. Separate grade rows were not counted. The first arm is control. The point estimate favors combination therapy. Other reported symptom, gas exchange and lung function outcomes may still favor it. The printed 0.000 is a display value.

Table 6 combines cured and effective cases. The totals are 4 + 11 in the control group and 11 + 9 in the observation group.

| Table 6 | Level | Control group (n = 21) | Observation group (n = 24) | Printed χ² / p | Fisher p | Pearson χ² / p | Yates χ² / p | OR (95% CI) |
|---|---:|---|---|---|---:|---|---|---|
| Total efficiency | 3 | 15 (71.42) | 20 (83.33) | 12.016 / 0.000 | 0.476372 | 0.918367 / 0.337904 | 0.358737 / 0.549208 | 0.5000 (0.1195–2.0922) |

### Individualized Lung‐Protective Ventilation Strategy Based on Esophageal Pressure Monitoring in Patients With ARDS Associated With Severe Acute Pancreatitis - A Randomized Controlled Trial

Yang Zhao, Shengxuan Zhang, Chengjiang Liu, Xiaoxia Wang. *World Journal of Surgery* (2025). [10.1002/wjs.12676](https://doi.org/10.1002/wjs.12676) · [PMID 40709724](https://pubmed.ncbi.nlm.nih.gov/40709724/) · [PMC12435606](https://pmc.ncbi.nlm.nih.gov/articles/PMC12435606/) · [Local XML](../raw_sources/PMC12435606.xml)

Correspondence: Chengjiang Liu ([redacted - see original publication]), Xiaoxia Wang ([redacted - see original publication])

Abstract-highlighted secondary clinical outcomes. PaO2/FiO2 is the designated primary outcome. EPM-guided ventilation is first. The mortality regression uses driving pressure as a predictor and does not supply the categorical arm tests. The reported oxygenation, ventilation duration and ICU stay results still favor the intervention. The three weaning and tracheotomy comparisons are secondary context.

First weaning failure and tracheotomy triggered the screen. The same table also contained two abstract results and weaning success. Those three met the 0.05 reversal criterion on review. Their Pearson p values fell below the automated 0.12 threshold. VAP denotes ventilator-associated pneumonia.

| TABLE 7 | Level | EPM‐guided group (n = 62) | Conventional group (n = 62) | Printed χ² / p | Fisher p | Pearson χ² / p | Yates χ² / p | OR (95% CI) |
|---|---:|---|---|---|---:|---|---|---|
| 28‐day mortality rate [n (%)] | 3 | 12 (19.35) | 20 (32.26) | 4.128 / 0.042 | 0.150209 | 2.695652 / 0.100622 | 2.063859 / 0.150828 | 0.5040 (0.2209–1.1500) |
| VAP incidence [n (%)] | 3 | 9 (14.52) | 16 (25.81) | 4.324 / 0.038 | 0.178575 | 2.454949 / 0.117155 | 1.803636 / 0.179273 | 0.4882 (0.1971–1.2094) |
| Weaning success rate [n (%)] | 2 | 53 (85.48) | 46 (74.19) | 4.623 / 0.032 | 0.178575 | 2.454949 / 0.117155 | 1.803636 / 0.179273 | 2.0483 (0.8269–5.0741) |
| First weaning failure rate [n (%)] | 2 | 12 (19.35) | 18 (29.03) | 4.126 / 0.042 | 0.294397 | 1.582979 / 0.208332 | 1.099291 / 0.294422 | 0.5867 (0.2545–1.3525) |
| Tracheotomy rate [n (%)] | 2 | 15 (24.19) | 21 (33.87) | 3.924 / 0.048 | 0.322612 | 1.409091 / 0.235207 | 0.978535 / 0.322561 | 0.6231 (0.2845–1.3645) |

## Level 2 · fourteen additional reports

The first three rows report secondary significance changes. One further report has conflicting numerators. The remaining ten contain estimates outside their stated intervals. An adjusted model cannot be recovered from its reported bounds alone.

| DOI | Comparison | Reported and recalculated values | Interpretation |
|---|---|---|---|
| [10.1186/s12890-026-04125-1](https://doi.org/10.1186/s12890-026-04125-1) | Secondary discharge survival | 19/20 vs 20/20. Printed p < 0.01. Fisher 1.00000, Pearson 0.31118, Yates 1.00000 | A single unrelated death. The safety result is unaffected. Fisher is preferable for the sparse cells. A half-count is used only for the odds ratio and its interval. |
| [10.7759/cureus.2181](https://doi.org/10.7759/cureus.2181) | Secondary anastomotic leak | 2/40 vs 1/40. Printed p 0.0002. Fisher 1.00000, Pearson 0.55620, Yates 1.00000 | The same printed p appears on the adjacent antibiotic-duration row. The surgical-site infection outcome is separate. |
| [10.1016/j.bjorl.2018.12.007](https://doi.org/10.1016/j.bjorl.2018.12.007) | Additional resolutions in week two | 5/28 vs 7/20. Printed p 0.009. Fisher 0.19774, Pearson 0.17630, Yates 0.31049 | Neither cumulative resolution nor restricting to those unresolved after week one reproduces the second-week claim. Week one is the abstract comparison and remains significant by uncorrected Pearson. |
| [10.3389/fped.2020.00182](https://doi.org/10.3389/fped.2020.00182) | Bronchopulmonary dysplasia numerator conflict | Prose prints 138/147 with 25.9% (138/147 would be 93.88%). Table 38/147 (25.9%). Pearson p = 0.170 | The printed percentage and test agree with Table 2. The text numerator is inconsistent. No reversal using the table. |
| [10.3389/fgstr.2023.1245993](https://doi.org/10.3389/fgstr.2023.1245993) | Diarrhea odds ratio outside its interval | 0.23 (0.28–0.65) | The count-based OR supports the reported direction. The lower interval bound excludes its own estimate. |
| [10.1093/inthealth/ihaa029](https://doi.org/10.1093/inthealth/ihaa029) | Beta-lactam resistance prevalence | 1.55 (0.89–1.49). Crude RR 1.1556 | The crude risk ratio is compatible with the interval. The printed estimate lies above the interval. Household randomization precludes a simple test of independent individuals. |
| [10.1016/j.lanwpc.2021.100312](https://doi.org/10.1016/j.lanwpc.2021.100312) | Trichuris combined follow-up adjusted estimate | 1.7 (0.9–1.6) | The abstract and adjusted model table agree with each other. The point estimate exceeds its upper bound. The reported test and interval are both nonsignificant. |
| [10.1177/17455065211060637](https://doi.org/10.1177/17455065211060637) | Absence of urinary retention | 0.07 (0.87–0.97). Crude RR 0.9267 | The interval contains the risk ratio for absence of retention. The point estimate may reflect a different metric. No inference about the bacteriuria result. |
| [10.1007/s10461-022-03574-z](https://doi.org/10.1007/s10461-022-03574-z) | Condom negotiation at six months | 12.06 (0.53–11.01) | The adjusted estimate lies above its reported interval. The interval includes unity despite the printed significance claim. The correct adjusted result cannot be inferred. |
| [10.1186/s12936-021-03761-8](https://doi.org/10.1186/s12936-021-03761-8) | Malaria subgroup interval | 0.12 (0.2–0.58) | Table 4 gives a lower bound of 0.02. This subgroup is distinct from the primary endpoint. |
| [10.2196/19703](https://doi.org/10.2196/19703) | Equipment sharing estimate | 0.06 (0.55–0.65) | The table gives 0.60 inside the same interval. Both favor the intervention. |
| [10.1136/bmj-2022-071476](https://doi.org/10.1136/bmj-2022-071476) | Adjusted surgical-site infection risk | 0.62 (0.44–0.46) | The adjusted interval is internally inconsistent. The main unadjusted result still favors prophylaxis. |
| [10.4103/jwas.jwas_159_22](https://doi.org/10.4103/jwas.jwas_159_22) | Emergency cesarean wound infection subgroup | 0.23 (0.51–1.02) | The table reports a different lower bound and the same upper bound above unity. |
| [10.14309/ctg.0000000000000194](https://doi.org/10.14309/ctg.0000000000000194) | Clarithromycin resistance association | 0.48 (0.007–0.346) | The narrative and model table repeat the inconsistency. This is a prognostic association. It does not test the randomized contrast. |

## Registry review and publication status

The selection score adds publication year and the base-two logarithm of the estimated sample size from the abstract. Among 1,670 selected links, 1,544 distinct records were requested. 5 returned HTTP 404. Of the remainder, 1,092 had no posted results, 249 lacked one or more primary analyses, 73 lacked a p value and 100 failed the threshold. All posted primary p values met or exceeded 0.10 for 25 studies linked to 30 papers. The abstract screen identified 13 candidates including 7 with explicit primary wording. No significant primary claim was verified for the same randomized contrast, endpoint, population and time point. An identifier can refer to another trial. Missing results remain unassessed.

Crossref work and update lookups, PubMed summaries and linked notices, and PubPeer returned no alerts for the 57 reviewed papers at retrieval. Later updates and unindexed notices remain possible. [Status records](integrity.json) include retrieval timestamps. [Review decisions](adjudications.json) explain candidate exclusions.

## Reproduction

From the project root run `python3 code/reproduce_all.py` to parse the retained primary sources and rebuild the findings offline. Run `python3 code/test_audit.py` for detector tests. The separate `code/validate_corpus.py` replays the corpus against the full cache. SciPy accelerates large contingency tables. The original exclusion list lives in the parent directory. The XML files are individual JATS article elements serialized from the batched responses. To follow the naming restriction, eight titles and one registry outcome label in derived files use […] and carry an abridgement flag. The source records retain their original scientific wording. Run `python3 code/report.py` after verification to regenerate this report.

The original workflow runs `code/harvest_and_scan.py`, `code/audit_ctgov.py`, then `code/check_integrity.py`. These reuse cached responses when available. See [queries](queries.json), [screening ledger](screening.jsonl), [manifest](corpus_manifest.jsonl), [numerical flags](scanner_hits.jsonl), [registry screening](ctgov_summary.json), and [validation](validation.json).
