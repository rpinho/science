# Reporting audit of randomized trial publications in orthopedics, dermatology and ophthalmology

**29 December 2026, New York time · Factory 101, Wave 2, Lane 8**

Two papers have directly verifiable inconsistencies in tables of main outcomes. In an ACL rehabilitation trial, four post-treatment comparisons fail the authors' specified independent t-test. In a hip implant follow-up, two zone-specific differences cannot be obtained from the printed arm means. The second finding concerns table arithmetic. Missing signs could change the statistical interpretation. **Neither finding establishes a reversal of the trial's overall clinical conclusion.** Six additional papers have narrower discrepancies. No primary binary significance reversal or registry contradiction survived review.

Crossref and PubMed showed no indexed correction, expression of concern or retraction for any retained paper. **PubPeer remains unresolved for all eight.** Its API returned HTTP 404 and its search page required a browser challenge. The numerical classifications below are independent of that outstanding check.

## Corpus and selection

| Domain | Papers | PubMed RCT publication type | Papers mentioning an NCT identifier |
|---|---:|---:|---:|
| Orthopedics, back pain and osteoarthritis | 2,925 | 1,487 | 1,095 |
| Dermatology | 577 | 310 | 245 |
| Ophthalmology | 812 | 417 | 316 |
| Total | **4,314** | **2,214** | **1,656** |

The five archived PMC ESearch responses use the specified 2018–2026 publication-date, open-access and randomized-trial filter. Initial searches returned 6,943 orthopedic, 1,254 dermatologic and 1,315 eye records. Supplementary terms added 571 dermatology and 318 eye records after overlap. All **10,355 unique PMCIDs** yielded parseable JATS XML. Two normalized DOIs matched the exclusion file and were excluded before statistical scanning. Each retained paper has a distinct PMCID, PMID and DOI. A publication qualifies if a JATS publication year is in range, including three with a 2017 date alongside a 2018 date.

Domain balance fell short of the requested allocation. The dermatology and eye searches produced fewer eligible reports, so orthopedics supplies 68% of the corpus. The unit is a publication. Several reports can describe one trial. This is a screened corpus, with publication type, journal metadata, topic, randomization and human-study language used as eligibility evidence. PubMed supplied an RCT tag for 2,214 papers. The other 2,100 passed the text and metadata screen. Peer review, study design and endpoint hierarchy were not independently confirmed for every corpus record. Trial follow-ups can qualify. Use the manifest's PubMed fields for a stricter subset.

Of 4,804 preliminary matches checked in PubMed, 130 were excluded for notice or update links and 30 for publication type or animal screening. Further exclusions covered topic, design and insufficient human-study evidence. The [screening log](screening.jsonl) assigns one disposition per PMCID. The [manifest](corpus_manifest.jsonl) preserves abstract text, NCT mentions, identifiers, publication years, domain and source batch. Search strings, result IDs and exact counts are archived beside the [summary](scan_summary.json).

## Screening and interpretation

The [125 raw flags](detector_flags.jsonl) span 63 papers. A flag can represent a repeated sentence, a category within an omnibus test or a comparison whose model differs from the screen. They are unsuitable for estimating error prevalence.

| Screen | Count | Rule |
|---|---:|---|
| TABLE_2X2_FLIP | 31 | Two apparent arm sizes, percentages within 1.5 points. Printed p < .05 with Fisher and Pearson both > .12, or printed p > .12 with Fisher, Pearson and Yates all < .01. |
| TABLE_MEAN_SD_FLIP | 79 | Two apparent arm sizes and mean ± spread. Printed p < .05 with both Student and Welch > .15, or printed p > .15 with both < .005. Table 1, demographic and explicit SE, median and IQR contexts are screened out. |
| CI_OUTSIDE | 15 | A labeled estimate lies strictly outside its adjacent printed 95% interval. |
| NCT_EXTRACT | 1,656 papers | 1,706 distinct identifier strings. Of these papers, 765 include an identifier in the abstract. Mentions can refer to other trials. |

Level 3 requires a direct contradiction on a main outcome under the stated test or an arithmetic impossibility in the main table. Level 2 covers secondary outcomes, internally inconsistent reporting or comparisons where a scale or model ambiguity limits inference. Only selected strong candidates underwent full source review. The independent-arm checks use two-sided tests. For rounding sensitivity, each mean and SD can vary by half its last displayed unit. The code bounds the absolute t statistic and uses conservative degrees of freedom for both tests. Without participant data it cannot reproduce paired, rank-based, longitudinal or adjusted analyses.

## Level 3

### ACL reconstruction rehabilitation · Table 2

[PMC10386671](https://pmc.ncbi.nlm.nih.gov/articles/PMC10386671/#Tab2) · [DOI 10.1186/s12891-023-06735-w](https://doi.org/10.1186/s12891-023-06735-w) · PMID 37516871 · 2023 · [JATS](../raw_sources/PMC10386671.xml)

Twenty athletes completed a randomized pilot comparison of Wii rehabilitation and conventional rehabilitation (CL). The abstract lists balance and single-leg hop tests among the main outcomes. The Table 2 headers specify mean ± SD. Footnote **a** assigns an independent between-group t-test after treatment. Separate rows and footnotes identify paired comparisons. The Results explicitly claim significant post-treatment differences except for knee effusion and thigh girth.

| Post-intervention index (%) | Wii, n = 10 | CL, n = 10 | Printed p | Student t (18 df) | Student p | Welch p |
|---|---:|---:|---:|---:|---:|---:|
| MSEBT anterior reach | 134.95 ± 12.54 | 132.62 ± 19.43 | .005 | 0.3186 | .75368 | .75430 |
| MSEBT posteromedial reach | 134.89 ± 20.12 | 132.57 ± 20.51 | .012 | 0.2554 | .80135 | .80135 |
| Single-leg hop distance symmetry | 88.14 ± 9.64 | 88.13 ± 9.27 | .017 | 0.0024 | .99814 | .99814 |
| Single-leg hop time symmetry | 127.05 ± 22.48 | 134.68 ± 24.75 | .024 | −0.7216 | .47979 | .47987 |

The distance row has an internal space in the printed p-value, preserved in JSON. Even the smallest conservative p bound across the four rows exceeds .479. A change analysis would answer a different question. Table 3 separately gives progression rates, and its printed p-values align with the abstract for these outcomes (note that Table 3 SLHT progression itself prints .013 while its displayed arm summaries yield Student p = 1.43 × 10⁻⁷). These four rows are the selected detector-positive primary examples and are non-exhaustive: in the same Table 2, posterolateral reach prints .042 (Student p = .1499, Welch p = .1521) and knee flexion prints .023 with a nonsignificance footnote (Student p = .1198). Other measures and within-group improvements may favor the intervention. The contradiction applies to Table 2's post-treatment claims.

**Corresponding author:** Arezoo Abasi, Department of Medical Informatics, Faculty of Medical Sciences, Tarbiat Modares University, Tehran, Iran. <[redacted - see original publication]>

### Total hip arthroplasty · Table 2

[PMC11490515](https://pmc.ncbi.nlm.nih.gov/articles/PMC11490515/#Tab2) · [DOI 10.1007/s00264-024-06289-z](https://doi.org/10.1007/s00264-024-06289-z) · PMID 39243289 · 2024 · [JATS](../raw_sources/PMC11490515.xml)

The randomized trial follow-up defines changes in four periacetabular bone mineral density zones at six and ten years as primary. [NCT01319227](https://clinicaltrials.gov/study/NCT01319227) lists two-year measurements and has no posted primary results. The primary designation here comes from the follow-up article. Methods specify unpaired Student tests. The paper reports 51 enrolled, 43 at six years and 38 at ten years. Calculations use the Table 2 headers. The text mentions both complete follow-up and carrying observations forward.

| Bone density change (%) | Standard shell, n = 20 | 3D porous implant, n = 18 | Printed difference (95% CI) | 3D minus standard | Printed p | Student p* | Welch p* |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zone 2, 6 years | −11.3 ± 6.1 | 11.2 ± 6.3 | −0.1 (−2.9 to 3.2) | +22.5 | .615 | 2.92 × 10⁻¹³ | 3.98 × 10⁻¹³ |
| Zone 4, 10 years | −4.1 ± 7.3 | 9.9 ± 7.3 | −5.8 (−13.5 to 1.9) | +14.0 | .187 | 9.37 × 10⁻⁷ | 9.77 × 10⁻⁷ |

\* Table 2 does not define its ± term locally. These p-values assume SD, consistent with the convention elsewhere in the paper. **The difference-column contradiction is independent of SD, group sizes and contrast direction.** Even after allowing rounding, neither magnitude agrees. With hypothetical minus signs on both 3D means, the differences become +0.1 and −5.8, and Student p becomes .961 and .0195 under the SD assumption. This illustrates why the underlying significance cannot be recovered. No sign changes were made to the source.

The combined ten-year row reports −17.7% versus −5.7%, consistent with the abstract's 12-point advantage for the 3D implant. Clinical outcomes were reported as similar. The two highlighted rows are selected detector-positive primary examples and are non-exhaustive: additional ten-year arithmetic discrepancies occur in Zone 1 (+15.7 versus printed +14.9) and Zone 3 (+20.1 versus printed +11.5). The finding is confined to the printed zone rows.

**Corresponding author:** Michael Axenhus, Division of Orthopaedics, Department of Clinical Sciences at Danderyd Hospital, Karolinska Institutet, Entrévägen 2, 182 88, Danderyd, Stockholm, Sweden. <[redacted - see original publication]>

Both contacts come from the JATS corresponding contributor, email and linked affiliation elements.

## Level 2

| Paper and endpoint | Verified observation | Scope and contrary evidence |
|---|---|---|
| [PMC10334586](https://pmc.ncbi.nlm.nih.gov/articles/PMC10334586/#Tab4), Table 4, quadriceps strength at 48 h | PENG 8.7 ± 0.8 kg (29) versus FICB 8.5 ± 0.5 (28), printed p < .001. Independent Student p = .26459, Welch p = .26170. Even with rounding, p ≥ .0714. | Footnote b identifies a between-group difference. Methods specify independent tests for normal data and also mention repeated-measures ANOVA. The longitudinal model cannot be reconstructed. Pain was primary and earlier ambulation is a separate result. |
| [PMC12921040](https://pmc.ncbi.nlm.nih.gov/articles/PMC12921040/#Tab3), Table 3, quality of life | PIL (39) versus TF (40) at two weeks, 47.00 ± 0.22 versus 44.00 ± 0.21, p = .533. At six months, 44.00 ± 0.24 versus 38.00 ± 0.20, p = .265. Both independent tests give p < 10⁻⁶⁶ as printed. | The footnote specifies SD and Methods specify independent t-tests. Multiplying only SDs by 100 gives Student p = .537 and .231. A scale mismatch is plausible. The pain-intensity comparison is separate. |
| [PMC13746650](https://pmc.ncbi.nlm.nih.gov/articles/PMC13746650/#Tab4), Table 4, day-three NK-cell proportion | ANCOVA gives −2.44 with 95% CI −7.28 to 2.41 and p = .031. The interval includes zero, inconsistent with the matching two-sided test. Results describe a 2.44-point increase for OFA while the displayed OFA mean is lower. | The authors describe ANCOVA as exploratory. Different inference procedures could affect CI and p. Table 3's primary change of −10.12 ± 5.39 versus −5.51 ± 4.89 (30 each) yields Student p = .000990, consistent with p < .001. |
| [PMC12182778](https://pmc.ncbi.nlm.nih.gov/articles/PMC12182778/#tbl0002), Results and Table 2, quadriceps weakness | Printed OR 0.06 falls below 95% CI 0.3 to 1.1. At six hours, 6/40 AQLB versus 0/40 PENG gives two-sided Fisher p = .02555, agreeing with .026. | Secondary outcome. A zero cell makes the OR method important. The check establishes a printed interval discrepancy only. [NCT05654519](https://clinicaltrials.gov/study/NCT05654519) has no posted primary results. |
| [PMC12287057](https://pmc.ncbi.nlm.nih.gov/articles/PMC12287057/#T2), abstract, Results and Table 2, opioid diary entries | Abstract and Results give RR 0.11, 95% CI 0.28–0.44, with 2/47 versus 38/102. Table 2 gives 0.028–0.44 and 39 comparator days. | Diary days cluster within people. For primary prescribing, Table 2 gives 0/43 versus 3/35, Fisher p = .08603, consistent with .086. Prose gives 36 comparator participants. [NCT04491175](https://clinicaltrials.gov/study/NCT04491175) has no posted primary results. |
| [PMC8247421](https://pmc.ncbi.nlm.nih.gov/articles/PMC8247421/#aos14588-tbl-0002), DRAGON, primary visual acuity change | Abstract pairs +1.6 letters with 95% CI −2.95 to −0.20. Table 2 labels PRN minus monthly as −1.6, consistent with the interval. | [NCT01775124](https://clinicaltrials.gov/study/NCT01775124?tab=results) also gives −1.6 and the same CI. Monthly and PRN means are 3.3 and 1.7 letters in both sources. Reversing contrast direction explains the positive magnitude. The discrepancy is in presentation. |

## Registry comparisons

The final [selection](registry_selection.json) prioritizes reviewed papers, abstract links and single identifiers. ClinicalTrials.gov API v2 returned 1,199 of 1,200 records. NCT12345678 returned HTTP 404. Preliminary retrieval before final eligibility and selection left **1,522 successful unique records** in the cache across the entire run, exceeding 1,200 total retrievals. The final comparison denominators exclude the additional records.

There were 312 studies with 581 posted primary measures and 397 paper–registry links to such studies. The [comparison file](registry_comparisons.jsonl) pairs registry titles, time frames, units, arm values and analysis p-values with candidate abstract sentences using term overlap. For 117 measure–paper pairs, at least two distinct registry values occur in the abstract. For 27 pairs, both sides have candidate p-values. Numeric overlap alone cannot verify alignment of endpoints, populations, time points, units, arms or analyses. No result was inferred from missing data.

Two opposite-threshold leads failed endpoint review.

- [PMC13022439](https://pmc.ncbi.nlm.nih.gov/articles/PMC13022439/) reports no primary pain interference advantage, consistent with [NCT04409353](https://clinicaltrials.gov/study/NCT04409353?tab=results) p = .4884 and .8095. The flagged p-values concern opioid use and an exploratory predictor.
- [PMC7216857](https://pmc.ncbi.nlm.nih.gov/articles/PMC7216857/) describes tear breakup time and ocular protection in the matched sentence. [NCT03569202](https://clinicaltrials.gov/study/NCT03569202?tab=results) lists different tests for osmolarity. Its OSDI between-arm p = .662 supports the reported lack of between-arm symptom difference.

## Other rejected interpretations

- [PMC13648882](https://pmc.ncbi.nlm.nih.gov/articles/PMC13648882/) puts complementary repigmentation categories in columns and compares three groups. [PMC11180153](https://pmc.ncbi.nlm.nih.gov/articles/PMC11180153/) uses a Monte Carlo comparison across response categories. Neither supports a separate binary test for each displayed cell.
- [PMC8184496](https://pmc.ncbi.nlm.nih.gov/articles/PMC8184496/) randomized facial halves within patients. The paired covariance is unavailable. [PMC10718007](https://pmc.ncbi.nlm.nih.gov/articles/PMC10718007/) used generalized estimating equations for serial eye outcomes.
- [PMC12729111](https://pmc.ncbi.nlm.nih.gov/articles/PMC12729111/) used mixed models and adjusted comparisons. [PMC12020280](https://pmc.ncbi.nlm.nih.gov/articles/PMC12020280/) identifies a Mann–Whitney test in the table note. [PMC12653538](https://pmc.ncbi.nlm.nih.gov/articles/PMC12653538/) has flags before patch initiation and at baseline, with repeated-measures methods also described. None establishes a primary independent-test discrepancy.
- During preliminary review, [PMC6466704](https://pmc.ncbi.nlm.nih.gov/articles/PMC6466704/) tested noninferiority with a five-point margin. An equality test has a different null hypothesis. It was also outside the final topical screen.

## Verification and reuse

[Integrity results](integrity_check.json) cover all eight retained papers and one reviewed exclusion. The checks use Crossref work and reverse-update records, PubMed EFetch publication types and linked notices, and eSummary. PubPeer API and search attempts are recorded separately. Absence of an indexed notice is limited to this snapshot. The audit establishes published reporting discrepancies and does not determine cause.

Run `python3 code/reproduce_all.py` from the lane directory. The offline script verifies the manifest, exclusion list, XML hashes and source batches, table headers, rows, identifiers, author contacts, registry results and cached notice checks. It writes [verified findings](verified_findings.json) with full precision. It uses SciPy from the parent workspace virtual environment when unavailable in the default interpreter. The saved sources include compressed PMC batches, separate candidate XML, PubMed responses, registry JSON and integrity snapshots.

The acquisition sequence is `harvest_and_scan.py search`, `harvest_and_scan.py fetch`, `expand.py`, `harvest_and_scan.py scan`, `audit_ctgov.py`, then `check_integrity.py` under `code/`. Search and download stages reuse the frozen data. PMC requests used sequential POST batches of up to 50 IDs with retries, shorter residual batches and a 30-second timeout. All source HTTP clients use a 30-second timeout.
