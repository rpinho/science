# How many papers are retracted?

**Audit date 1 January 2027** · [Machine-readable counts, queries and DOI checks](retractions_prior_art.json)

**The 2025 ratio holds at 0.090%.** The [Retraction Watch snapshot](https://gitlab.com/crossref/retraction-watch-data/-/raw/90b37afe6261ff32ef8d9b50558f9e6260f418f4/retraction_watch.csv) contains **6,041 retraction records dated 2025**. [Crossref](https://api.crossref.org/works?filter=type:journal-article,from-pub-date:2025-01-01,until-pub-date:2025-12-31&rows=0) lists **6,719,653 journal articles published that year**. That gives 0.08990048%, about one retraction record per 1,112 new articles. Of those records, 5,748 (95.15%) list an earlier publication year. The ratio says little about what will happen to the 2025 papers themselves.

**Where the number came from.** The [ledger](detectives_ledger.json) used 6,719,628 articles, 25 fewer than the live result. Its arithmetic is correct at 0.08990081%. In the correspondence reviewed, Ivan Oransky questioned an earlier count of 16,775. The audit team supplied the corrected 6,041 and the rounded ratio. The exchange provides no independent verification of that calculation by Oransky. His [separate estimate of one paper in 50](https://doi.org/10.1038/d41586-022-02071-6) concerns eligibility for retraction.

**The high point depends on the clock.** Retraction Watch recorded the most retractions in 2023. The largest share of flagged articles in the 2015 to 2025 OpenAlex cohorts belongs to **2022**. Hindawi contributed 72.31% of the 2023 records. In that year alone, 7,997 records across publishers concerned papers dated 2022.

## 1. Annual flow

Each row divides the number of records dated in the year by the number of new articles in the same year. The [Crossref series](https://api.crossref.org/types/journal-article/works?filter=from-pub-date:2025-01-01,until-pub-date:2025-12-31&rows=0) reproduces the ledger definition. [OpenAlex](https://api.openalex.org/works?filter=type:article,publication_year:2015-2025&include_pulled=true&group_by=publication_year) provides a second denominator. Both ratios mix publication years and work types. The lag column uses records with usable dates.

| Year | RW records | Crossref articles | RW / Crossref | OpenAlex articles | RW / OpenAlex | Median lag, years |
| :- | -: | -: | -: | -: | -: | -: |
| 2015 | 1,546 | 3,348,847 | 0.0462% | 5,481,673 | 0.0282% | 1.38 |
| 2016 | 1,684 | 3,585,359 | 0.0470% | 5,422,075 | 0.0311% | 1.63 |
| 2017 | 1,711 | 3,794,370 | 0.0451% | 5,193,743 | 0.0329% | 1.80 |
| 2018 | 2,534 | 4,101,538 | 0.0618% | 5,216,637 | 0.0486% | 1.19 |
| 2019 | 2,907 | 4,441,437 | 0.0655% | 5,485,265 | 0.0530% | 3.58 |
| 2020 | 3,209 | 4,899,032 | 0.0655% | 5,785,859 | 0.0555% | 1.83 |
| 2021 | 3,957 | 5,289,372 | 0.0748% | 5,591,415 | 0.0708% | 1.71 |
| 2022 | 5,594 | 5,475,701 | 0.1022% | 5,251,380 | 0.1065% | 1.75 |
| 2023 | 13,377 | 5,631,760 | 0.2375% | 5,494,654 | 0.2435% | 1.40 |
| 2024 | 6,521 | 6,119,155 | 0.1066% | 6,063,594 | 0.1075% | 2.30 |
| 2025 | 6,041 | 6,719,653 | 0.0899% | 6,977,956 | 0.0866% | 1.92 |

### Three checks on 2025

1. **Recount the records.** The [Labs CSV](https://api.labs.crossref.org/data/retractionwatch) and the [Crossref GitLab export](https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv) agreed field for field by Record ID across 75,141 rows. Filtering on `RetractionNature = Retraction` retained 69,635 distinct IDs and excluded 3,752 expressions of concern, 1,587 corrections and 167 reinstatements. Grouping by `RetractionDate` reproduced the ledger's 13,377, 6,521 and 6,041. These are two distributions of the same registry.
2. **Change the clock.** The [Crossref metadata update filter](https://api.crossref.org/works?filter=update-type:retraction,from-update-date:2025-01-01,until-update-date:2025-12-31&rows=0) returns 16,775 records with a retraction relationship. The [publication date filter](https://api.crossref.org/works?filter=update-type:retraction,from-pub-date:2025-01-01,until-pub-date:2025-12-31&rows=0) returns 7,803. The first dates metadata changes, the second dates Crossref works. Neither query counts Retraction Watch rows by the date of the published retraction. The difference alone cannot attribute every extra record to backfilling.
3. **Rebuild the denominator.** Both the [works endpoint](https://api.crossref.org/works?filter=type:journal-article,from-pub-date:2025-01-01,until-pub-date:2025-12-31&rows=0) and the [journal article endpoint](https://api.crossref.org/types/journal-article/works?filter=from-pub-date:2025-01-01,until-pub-date:2025-12-31&rows=0) returned 6,719,653. OpenAlex returned 6,977,956, giving 0.08657%. Its [default results](https://api.openalex.org/works?filter=type:article,publication_year:2015-2025&group_by=publication_year) omit pulled works and give 6,973,992. Including pulled works restores the population at risk.

**Unit check.** The 6,041 rows contain 6,029 distinct original DOI strings and 4,040 distinct notice DOI strings after format screening. A single notice can cover multiple papers and some identifiers are absent. The count includes 1,066 rows tagged as conference material. Removing those alone gives 4,975 / 6,719,653 = 0.07404%. That sensitivity check still mixes source populations. A binomial confidence interval would require the numerator to be a subset of the denominator.

## 2. Publication cohorts and follow-up

Here a year identifies when the original article appeared. Both columns count flagged articles within the same index as their denominator, as observed on the audit date. [OpenAlex flags](https://help.openalex.org/data/works/attributes/) can reflect registry links, PubMed or title rules. The [Europe PMC comparison](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC%3AMED%20AND%20FIRST_PDATE%3A%5B2020-01-01%20TO%202020-12-31%5D%20AND%20PUB_TYPE%3A%22Journal%20Article%22%20NOT%20PUB_TYPE%3A%22Retraction%20of%20Publication%22%20AND%20PUB_TYPE%3A%22Retracted%20Publication%22&format=json&pageSize=1&resultType=idlist) selects MED records tagged as journal articles and excludes retraction notices. Its coverage is mainly biomedical. The two series overlap and should be read separately.

| Published | OpenAlex flagged / articles | Share | MED retracted / articles | Share | RW rows by original year |
| :- | -: | -: | -: | -: | -: |
| 2015 | 1,991 / 5,481,673 | 0.0363% | 1,215 / 1,009,107 | 0.1204% | 2,777 |
| 2016 | 2,043 / 5,422,075 | 0.0377% | 1,160 / 1,036,607 | 0.1119% | 2,473 |
| 2017 | 2,646 / 5,193,743 | 0.0509% | 1,646 / 1,061,476 | 0.1551% | 2,570 |
| 2018 | 3,640 / 5,216,637 | 0.0698% | 1,974 / 1,097,732 | 0.1798% | 3,420 |
| 2019 | 4,079 / 5,485,265 | 0.0744% | 2,430 / 1,154,182 | 0.2105% | 3,537 |
| 2020 | 6,121 / 5,785,859 | 0.1058% | 2,635 / 1,335,806 | 0.1973% | 4,851 |
| 2021 | 8,950 / 5,591,415 | 0.1601% | 3,567 / 1,443,727 | 0.2471% | 7,484 |
| 2022 | 13,316 / 5,251,380 | 0.2536% | 7,228 / 1,447,803 | 0.4992% | 11,405 |
| 2023 | 5,496 / 5,494,654 | 0.1000% | 2,192 / 1,365,496 | 0.1605% | 4,056 |
| 2024 | 4,918 / 6,063,594 | 0.0811% | 1,863 / 1,427,403 | 0.1305% | 2,771 |
| 2025 | 2,883 / 6,977,956 | 0.0413% | 985 / 1,559,031 | 0.0632% | 831 |

**Interpretation.** OpenAlex flags 0.0363% of the 2015 cohort and 0.1058% of the 2020 cohort. The biomedical comparison gives 0.1204% and 0.1973%. Calendar period, subject mix and coverage differ. The 2025 cohort has had only about one to two years to accrue retractions. The last column counts Retraction Watch rows across all work types and dates. For example, 831 records refer to 2025 publications, while 6,041 retractions were dated 2025.

### Equal follow-up using original and retraction dates

To compare equal windows, count events by each paper's fifth or tenth anniversary, using only cohorts whose entire window ended by December 2025. The table shows how many distinct original DOIs can be recovered alongside the raw event count. The percentages scale those DOIs by Crossref output. They are **proxies** because this calculation does not match individual DOIs to Crossref journal membership. The within-index percentages above are preferable for cohort shares.

| Cohort | 5-year rows | 5-year DOIs | DOIs / output | 10-year rows | 10-year DOIs | DOIs / output |
| :- | -: | -: | -: | -: | -: | -: |
| 2015 | 1,958 | 1,215 | 0.0363% | 2,567 | 1,704 | 0.0509% |
| 2016 | 1,831 | 1,199 | 0.0334% | n/a | n/a | n/a |
| 2017 | 1,624 | 1,288 | 0.0339% | n/a | n/a | n/a |
| 2018 | 2,496 | 2,236 | 0.0545% | n/a | n/a | n/a |
| 2019 | 2,610 | 2,400 | 0.0540% | n/a | n/a | n/a |
| 2020 | 4,051 | 3,856 | 0.0787% | n/a | n/a | n/a |

For 2015, another 489 DOIs appeared between the fifth and tenth anniversaries. A five-year cutoff misses 28.7% of that cohort's ten-year DOI count. Later cohorts lack a full ten-year window.

**Delay varies.** Across 62,388 usable records, the median interval was 549.5 days (1.50 years). We excluded 7,246 rows marked with unknown dates and one negative interval from lag and anniversary calculations. For 2025 the median was 701 days among 5,649 usable rows. Even after exclusion, 5,377 concerned earlier years. Steen and colleagues reported a **mean** of 32.91 months. Gaudino and colleagues reported a **median** of 1.8 years. None measures how long undetected problems take to surface.

## 3. How large is the gap?

The [local scenario model](TRIANGULATION_REPORT.md) puts fabrication or falsification at a median of 2.78% and serious problems overall at 7.29%. The requested rounded benchmarks of 3% and 7% **overlap**. The broader category includes the narrower one. These are model assumptions for comparison, with uncertainty about translation from researchers, trials and selected samples to papers.

The last two columns divide the annual ratio by each benchmark. A value of 7.92% means the record count is 7.92% as large as the hypothetical number of affected new papers.

| Year | Output source | Flow | Relative to 3% | Relative to 7% |
| :- | :- | -: | -: | -: |
| 2023 | Crossref | 0.2375% | 7.92% | 3.39% |
| 2023 | OpenAlex | 0.2435% | 8.12% | 3.48% |
| 2024 | Crossref | 0.1066% | 3.55% | 1.52% |
| 2024 | OpenAlex | 0.1075% | 3.58% | 1.54% |
| 2025 | Crossref | 0.0899% | 3.00% | 1.28% |
| 2025 | OpenAlex | 0.0866% | 2.89% | 1.24% |

**The proposed one-in-15 claim fails two checks.** At the 2023 Crossref peak, the size comparison is about 1 in 12.6 against 3% and 1 in 29.5 against 7%. Even a hypothetical 0.20% divided by 3% equals exactly 1 in 15. At 0.17% it would be 1 in 17.6.

To measure the fraction caught, investigators would need to identify affected papers independently in a defined cohort and then follow those same papers to a retraction, correction or other outcome. Annual totals mix older work with new output, and retractions include duplicate publication, publisher mistakes and other reasons unrelated to either benchmark. Some serious errors can be corrected. The ratios cannot tell us how many cases went undetected.

## 4. Where retractions concentrate

### Publisher and reason

These percentages use all Retraction Watch retraction rows in the indicated year as the denominator. Publisher names follow the registry exactly. Reason tags can overlap. The last column covers tags beginning with `Error in `, which describe an error without establishing intent.

| Year | Total | Hindawi | Paper mill | Both | Compromised review | Misconduct by author tag | Error tags |
| :- | -: | -: | -: | -: | -: | -: | -: |
| 2023 | 13,377 | 9,673 (72.3%) | 6,783 (50.7%) | 6,276 (46.9%) | 2,808 (21.0%) | 59 (0.4%) | 370 (2.8%) |
| 2024 | 6,521 | 1,116 (17.1%) | 1,804 (27.7%) | 1,115 (17.1%) | 2,087 (32.0%) | 50 (0.8%) | 369 (5.7%) |
| 2025 | 6,041 | 0 (0.0%) | 1,116 (18.5%) | 0 (0.0%) | 2,016 (33.4%) | 19 (0.3%) | 283 (4.7%) |
| All dates | 69,635 | 11,486 (16.5%) | 11,724 (16.8%) | 7,393 (10.6%) | 11,787 (16.9%) | 1,852 (2.7%) | 5,263 (7.6%) |

Removing only the Hindawi rows from the 2023 numerator leaves 3,704 records, or 0.06577% of unchanged Crossref output. The largest 2025 labels were IOS Press (1,110), EDP Sciences (727) and Springer's Nature Publishing Group label (592). A zero under Hindawi reflects that exact label. Acquisitions and label changes complicate publisher comparisons.

* **Special issues.** [Gao and colleagues, Table 1](https://chinarxiv.org/items/chinaxiv-202406.00021) linked 11,340 of 11,371 batch retractions (99.7%) across 51 Hindawi journals to 468 special issues from the November 2022 to March 2024 action. The denominator is the batch. The study does not show that 99.7% of all special issue papers were retracted.
* **Publisher output.** [Oppenlaender, Table 2](https://arxiv.org/pdf/2602.19197) analysed 46,087 retractions across ten publishers. Against Dimensions research articles and proceedings from 1997 to early 2026, the study reports 320.02 per 10,000 for Hindawi, 17.70 for IEEE, 9.06 for Springer Nature and 3.97 for Elsevier. The rates restrict the numerator to research material. The publisher comparison is an arXiv preprint. Its [DataCite record](https://api.datacite.org/dois/10.48550/arXiv.2602.19197) and DOI landing page returned HTTP 200. The [journal version of the batch analysis](https://www.cjstp.cn/EN/10.11946/cjstp.202403080209) has an ISTIC DOI with a [verified handle](https://doi.org/api/handles/10.11946/cjstp.202403080209) (HTTP 200). These two supplemental sources are outside the Crossref table.
* **Reason coding.** The narrow registry tag for author misconduct misses other categories included in published classifications. Moylan and Kowalczuk explicitly coded 102 of 134 notices as misconduct, 17 as honest error and 15 as unclear. Ten of the honest errors involved publication by mistake. Fang and colleagues included suspected fraud, duplicate publication and plagiarism under misconduct. Neither taxonomy assigns intent to every paper with an error tag.
* **Before publication.** The [STM Integrity Hub](https://stm-assoc.org/stm-integrity-hub-in-action-a-chronicle/) reported screening over 125,000 manuscripts a month and intercepting about 1,000 suspected mill submissions per month. Submissions may be rejected, revised or resubmitted. These counts cannot be added to retractions.

### Journal concentration within one publication year

The first three titles had the most 2023 Hindawi retraction rows. Two large general journals provide context. These [2022 OpenAlex cohorts](https://api.openalex.org/works?filter=primary_location.source.issn:2040-2295,publication_year:2022,type:article&group_by=is_retracted) include all indexed article records in each title, including pulled works. Selection by retraction volume makes these examples unsuitable for estimating a typical journal's risk.

| Journal | ISSN-L | Flagged / articles | Share |
| :- | :- | -: | -: |
| Journal of Healthcare Engineering | 2040-2295 | 563 / 1,021 | 55.142% |
| Computational Intelligence and Neuroscience | 1687-5265 | 893 / 3,222 | 27.716% |
| Computational and Mathematical Methods in Medicine | 1748-670X | 824 / 1,507 | 54.678% |
| PLoS ONE | 1932-6203 | 144 / 14,818 | 0.972% |
| Scientific Reports | 2045-2322 | 45 / 21,573 | 0.209% |

### Fields across 2015 to 2025 publication cohorts

[OpenAlex articles](https://api.openalex.org/works?filter=type:article,publication_year:2015-2025&include_pulled=true&group_by=primary_topic.field.id) and [flagged articles](https://api.openalex.org/works?filter=type:article,publication_year:2015-2025,is_retracted:true&group_by=primary_topic.field.id) are grouped by the field of the primary topic. Biochemistry, genetics and molecular biology had about 8.4 times the share in physics and astronomy. Engineering had about 1.8 times the share in mathematics. Topic assignment, age mix, investigation intensity and journal clusters can shift these comparisons. The rates cannot rank fields by integrity.

| Primary field | Flagged | Articles | Share |
| :- | -: | -: | -: |
| Biochemistry, Genetics and Molecular Biology | 6,748 | 1,944,285 | 0.3471% |
| Computer Science | 7,463 | 2,385,029 | 0.3129% |
| Decision Sciences | 1,525 | 577,203 | 0.2642% |
| Pharmacology, Toxicology and Pharmaceutics | 578 | 326,738 | 0.1769% |
| Energy | 1,061 | 800,998 | 0.1325% |
| Neuroscience | 862 | 667,032 | 0.1292% |
| Chemical Engineering | 390 | 321,796 | 0.1212% |
| Medicine | 13,003 | 11,041,468 | 0.1178% |
| Materials Science | 2,252 | 1,968,103 | 0.1144% |
| Engineering | 6,289 | 5,872,545 | 0.1071% |
| Immunology and Microbiology | 660 | 622,087 | 0.1061% |
| Chemistry | 1,135 | 1,093,140 | 0.1038% |
| Health Professions | 721 | 807,439 | 0.0893% |
| Environmental Science | 1,805 | 2,403,849 | 0.0751% |
| Economics, Econometrics and Finance | 1,185 | 1,637,887 | 0.0723% |
| Dentistry | 332 | 497,968 | 0.0667% |
| Nursing | 243 | 415,553 | 0.0585% |
| Mathematics | 558 | 954,416 | 0.0585% |
| Business, Management and Accounting | 1,621 | 3,054,422 | 0.0531% |
| Agricultural and Biological Sciences | 1,667 | 3,337,995 | 0.0499% |
| Earth and Planetary Sciences | 415 | 969,575 | 0.0428% |
| Physics and Astronomy | 596 | 1,441,526 | 0.0413% |
| Psychology | 671 | 1,807,852 | 0.0371% |
| Social Sciences | 3,620 | 11,066,794 | 0.0327% |
| Veterinary | 19 | 95,914 | 0.0198% |
| Arts and Humanities | 546 | 4,914,520 | 0.0111% |
| Outside returned field groups | 118 | 938,117 | 0.0126% |
| All | 56,083 | 61,964,251 | 0.0905% |

## 5. What happened to papers with known problems?

In a [ten-year interview on 19 April 2026](https://retractionwatch.com/2026/04/19/elisabeth-bik-scientific-sleuth-image-duplication-mbio-biorxiv-preprint/), Elisabeth Bik reported outcomes for the 782 flagged papers from the [2016 screen](https://doi.org/10.1128/mbio.00809-16). The follow-up is a first-person update to that study and has no separate journal DOI.

| Reported outcome | Papers | Share of 782 |
| :- | -: | -: |
| Retraction | 177 | 22.63% |
| Correction | 256 | 32.74% |
| Expression of concern | 42 | 5.37% |
| None of those three reported | 307 | 39.26% |

The interview reports 475 formal notices (60.74%). Retractions alone account for 22.63% of flagged papers. The other 605 include papers that received corrections. These outcomes do not establish that all flags warranted retraction. In a different setting, [Seife](https://doi.org/10.1001/jamainternmed.2014.7774) found that 75 of 78 publications did not mention significant inspection findings. That study measured disclosure in a selected group of trials.

## 6. Prior art and primary sources

The table covers **24 DOI-verified sources**. Each DOI returned **HTTP 200** from the Crossref work endpoint and matched the work's title. Links in the first column go to the paper or its indexed abstract. The DOI links in the second column open the registration record. The [JSON companion](retractions_prior_art.json) includes source locations, samples and search URLs.

The search combined the requested landmarks with 2024 to 2026 searches in Crossref and OpenAlex for Retraction Watch data, paper mill retractions, Hindawi special issues and STM or Crossref. I reviewed targeted results for relevance to counts, timing, causes, indexing and outcomes, and checked publisher and biomedical records. This is a targeted review. It cannot establish exhaustive coverage, and studies that reuse data should not be pooled as independent samples.

Sample sizes follow the units in each row. Where a news report gives a threshold or rounded sample, the table preserves it. Oransky's commentary has no original sample. The web edition of *Science* credits both authors and dates the piece 25 October 2018. Crossref dates the web entry to 2021 and omits the byline. The companion [print record](https://api.crossref.org/works/10.1126/science.362.6413.390) credits Jeffrey Brainard. The table uses the original web byline and date. The Nature headline uses a comma in place of its original dash.

### 2009 to 2016

| Work and authors | Venue and DOI | Sample and denominator | What the study found |
| :- | :- | :- | :- |
| [How Many Scientists Fabricate and Falsify Research? A Systematic Review and Meta-Analysis of Survey Data](https://pubmed.ncbi.nlm.nih.gov/19478950/)<br>Daniele Fanelli | *PLoS ONE* (2009)<br>[10.1371/journal.pone.0005738](https://api.crossref.org/works/10.1371/journal.pone.0005738) | 21 researcher surveys reviewed, 18 pooled, 7 for the self-report estimate. | 1.97% of respondents reported ever fabricating, falsifying or modifying results (95% CI 0.86 to 4.45%). One respondent can publish many papers. |
| [Why and how do journals retract articles? An analysis of Medline retractions 1988–2008](https://pubmed.ncbi.nlm.nih.gov/21486985/)<br>Elizabeth Wager, Peter Williams | *Journal of Medical Ethics* (2011)<br>[10.1136/jme.2010.040964](https://api.crossref.org/works/10.1136/jme.2010.040964) | 312 of 870 MEDLINE retractions, all available in 2005 to 2008 and a one-third sample from 1988 to 2004. | 40% named honest error or failure to replicate, 28% research misconduct, 17% redundancy. The authors reported retractions at 0.02% of indexed articles at the time. |
| [Misconduct accounts for the majority of retracted scientific publications](https://doi.org/10.1073/pnas.1212247109)<br>Ferric C. Fang, R. Grant Steen, Arturo Casadevall | *Proceedings of the National Academy of Sciences* (2012)<br>[10.1073/pnas.1212247109](https://api.crossref.org/works/10.1073/pnas.1212247109) | 2,047 retracted PubMed biomedical and life science research articles as of 3 May 2012. | Review beyond the notices attributed 67.4% to misconduct (43.4% fraud or suspected fraud, 14.2% duplicate publication, 9.8% plagiarism) and 21.3% to error. These categories describe retractions. |
| [A Comprehensive Survey of Retracted Articles from the Scholarly Literature](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0044118)<br>Michael L. Grieneisen, Minghua Zhang | *PLoS ONE* (2012)<br>[10.1371/journal.pone.0044118](https://api.crossref.org/works/10.1371/journal.pone.0044118) | 4,449 retracted works across 42 sources, 1928 to 2011. Of 4,232 notices obtained, 3,631 gave reasons. | Among those 3,631, 47% cited publishing misconduct, 20% research misconduct and 42% questionable data or interpretations. Categories overlap. |
| [Why Has the Number of Scientific Retractions Increased?](https://pubmed.ncbi.nlm.nih.gov/23861902/)<br>R. Grant Steen, Arturo Casadevall, Ferric C. Fang | *PLoS ONE* (2013)<br>[10.1371/journal.pone.0068397](https://api.crossref.org/works/10.1371/journal.pone.0068397) | 2,047 retracted PubMed articles. Publication to notice interval. | Mean 32.91 months. The mean fell from 49.82 months for 714 published through 2002 to 23.82 for 1,333 published later. Recent cohorts have less time to accumulate long delays. |
| [Why Growing Retractions Are (Mostly) a Good Sign](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.1001563)<br>Daniele Fanelli | *PLoS Medicine* (2013)<br>[10.1371/journal.pmed.1001563](https://api.crossref.org/works/10.1371/journal.pmed.1001563) | 2,294 title matches for retraction among roughly 304,000 Web of Science correction records. | More journals began issuing retractions, while the rate per retracting journal showed no corresponding increase. Expanded oversight can raise counts. |
| [Research Misconduct Identified by the US Food and Drug Administration](https://pubmed.ncbi.nlm.nih.gov/25664866/)<br>Charles Seife | *JAMA Internal Medicine* (2015)<br>[10.1001/jamainternmed.2014.7774](https://api.crossref.org/works/10.1001/jamainternmed.2014.7774) | 78 publications from 57 trials linked to serious FDA inspection findings, 1998 to September 2013. | Only 3/78 mentioned the problems. The study found zero subsequent notices acknowledging the key issues. This measures disclosure in selected trials. |
| [The Prevalence of Inappropriate Image Duplication in Biomedical Research Publications](https://doi.org/10.1128/mbio.00809-16)<br>Elisabeth M. Bik, Arturo Casadevall, Ferric C. Fang | *mBio* (2016)<br>[10.1128/mbio.00809-16](https://api.crossref.org/works/10.1128/mBio.00809-16) | 20,621 papers screened visually in 40 biomedical journals, 1995 to 2014. | 782 (3.8%) had inappropriate image duplication. Image screening alone cannot establish intent or a need for retraction. See the separate 2026 follow-up. |
| [Why articles are retracted: a retrospective cross-sectional study of retraction notices at BioMed Central](https://pubmed.ncbi.nlm.nih.gov/27881524/)<br>Elizabeth C Moylan, Maria K Kowalczuk | *BMJ Open* (2016)<br>[10.1136/bmjopen-2016-012047](https://api.crossref.org/works/10.1136/bmjopen-2016-012047) | 134 notices per 190,514 eligible BioMed Central articles in 2000 to 2015, excluding supplements, corrections, retractions and commissioned material. | 0.07% overall. Authors classified 102/134 as misconduct, 17 as honest error (10 published in error) and 15 as unclear. Median delay 337.5 days. |

### 2018 to 2023

| Work and authors | Venue and DOI | Sample and denominator | What the study found |
| :- | :- | :- | :- |
| [Analysis and Correction of Inappropriate Image Duplication: the Molecular and Cellular Biology Experience](https://pubmed.ncbi.nlm.nih.gov/30037982/)<br>Elisabeth M. Bik, Ferric C. Fang, Amy L. Kullas, Roger J. Davis, Arturo Casadevall | *Molecular and Cellular Biology* (2018)<br>[10.1128/mcb.00309-18](https://api.crossref.org/works/10.1128/mcb.00309-18) | 960 Molecular and Cellular Biology papers, 2009 to 2016. Of these, 59 had image duplication. | The 59 cases led to 41 corrections, 5 retractions (8.47% of flags, 0.52% of screened papers) and 13 without action. Corrections accounted for most outcomes. |
| [What a massive database of retracted papers reveals about science publishing's ‘death penalty'](https://www.science.org/content/article/what-massive-database-retracted-papers-reveals-about-science-publishing-s-death-penalty)<br>Jeffrey Brainard, Jia You | *Science* (2018)<br>[10.1126/science.aav8384](https://api.crossref.org/works/10.1126/science.aav8384) | About 10,500 retracted journal articles analysed from more than 18,000 database entries. Annual scientific output from NSF. | About 4 per 10,000 papers (0.04%) at the time. Journals reporting retractions rose from 44 in 1997 to 488 in 2016. |
| [Misconduct as the main cause for retraction. A descriptive study of retracted publications and their authors](https://pubmed.ncbi.nlm.nih.gov/29776690/)<br>Isabel Campos-Varela, Alberto Ruano-Raviña | *Gaceta Sanitaria* (2019)<br>[10.1016/j.gaceta.2018.01.009](https://api.crossref.org/works/10.1016/j.gaceta.2018.01.009) | 1,082 retracted PubMed publications in 2013 to 2016. The companion analysis gives 4,384,945 publications. | 2.5 per 10,000 publications. The authors classified 65.3% of retractions as misconduct. Online in 2018, issue in 2019. |
| [Retraction of publications: a study of biomedical journals retracting publications based on impact factor and journal category](https://gacetasanitaria.org/en-retraction-publications-study-biomedical-journals-articulo-S0213911119301529)<br>Isabel Campos-Varela, Ramón Villaverde-Castañeda, Alberto Ruano-Raviña | *Gaceta Sanitaria* (2020)<br>[10.1016/j.gaceta.2019.05.008](https://api.crossref.org/works/10.1016/j.gaceta.2019.05.008) | Same 1,082 retractions in 611 journals among 4,384,945 publications. Online in 2019, issue in 2020. | Among retractions, the authors classified 73% in lower impact journals and 61% in higher impact journals as misconduct. This reuses the previous sample. |
| [Trends and Characteristics of Retracted Articles in the Biomedical Literature, 1971 to 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8111562/)<br>Mario Gaudino, N. Bryce Robinson, Katia Audisio, Mohamed Rahouma, Umberto Benedetto, Paul Kurlansky, Stephen E. Fremes | *JAMA Internal Medicine* (2021)<br>[10.1001/jamainternmed.2021.1807](https://api.crossref.org/works/10.1001/jamainternmed.2021.1807) | 5,209 biomedical articles retracted from January 1971 to August 2020. Annual ratios paired same-year events and publications. | 3,245/5,209 (62.3%) met the study’s broad misconduct definition. Median delay 1.8 years, 2.4 for misconduct and 1.1 for other causes. |
| [Retractions are increasing, but not enough](https://www.nature.com/articles/d41586-022-02071-6)<br>Ivan Oransky | *Nature* (2022)<br>[10.1038/d41586-022-02071-6](https://api.crossref.org/works/10.1038/d41586-022-02071-6) | Expert synthesis of surveys and case reports. No new sample or measured denominator. | Oransky estimated about 1 in 50 papers (2%) could meet a retraction criterion. This is a judgment about eligibility, separate from observed retractions and fraud. |
| [Retracted papers originating from paper mills: cross sectional study](https://www.bmj.com/content/379/bmj-2022-071517)<br>Cristina Candal-Pedreira, Joseph S Ross, Alberto Ruano-Ravina, David S Egilman, Esteve Fernández, Mónica Pérez-Ríos | *BMJ* (2022)<br>[10.1136/bmj-2022-071517](https://api.crossref.org/works/10.1136/bmj-2022-071517) | 1,182 paper mill retractions in Retraction Watch from 2004 through 26 June 2022. Expressions of concern excluded. | In the then-current data, 772/3,544 retractions in 2021 (21.8%) involved mills. Fifteen journals accounted for 812/1,182 (68.7%) across the study. |
| [Causes for Retraction in the Biomedical Literature: A Systematic Review of Studies of Retraction Notices](https://pubmed.ncbi.nlm.nih.gov/37873630/)<br>Soo Young Hwang, Dong Keon Yon, Seung Won Lee, Min Seo Kim, Jong Yeob Kim, Lee Smith, Ai Koyanagi, Marco Solmi, Andre F Carvalho, Eunyoung Kim, Jae Il Shin, John P A Ioannidis | *Journal of Korean Medical Science* (2023)<br>[10.3346/jkms.2023.38.e333](https://api.crossref.org/works/10.3346/jkms.2023.38.e333) | 43 studies included from 11,181 candidate items. 17 specialty studies contributed to the pooled estimates. | Pooled shares among retractions were 60% misconduct (95% CI 53 to 67%), 17% error (12 to 22%) and 9% publication issues (6 to 13%). |
| [More than 10,000 research papers were retracted in 2023, a new record](https://media.nature.com/original/magazine-assets/d41586-023-03974-8/d41586-023-03974-8.pdf)<br>Richard Van Noorden | *Nature* (2023)<br>[10.1038/d41586-023-03974-8](https://api.crossref.org/works/10.1038/d41586-023-03974-8) | Interim global count on 12 December 2023. The separate rate uses publication cohorts. | Over 10,000 retractions in 2023 so far, over 8,000 from Hindawi. The article places the rate above 0.2% in the 2022 publication cohort. |

### 2024 to 2026

| Work and authors | Venue and DOI | Sample and denominator | What the study found |
| :- | :- | :- | :- |
| [Identification of retracted publications and completeness of retraction notices in public health](https://www.jclinepi.com/article/S0895-4356(24)00182-3/pdf)<br>Caitlin J. Bakker, Erin E. Reardon, Sarah Jane Brown, Nicole Theis-Mahon, Sara Schroter, Lex Bouter, Maurice P. Zeegers | *Journal of Clinical Epidemiology* (2024)<br>[10.1016/j.jclinepi.2024.111427](https://api.crossref.org/works/10.1016/j.jclinepi.2024.111427) | 441 retracted public health publications represented by 2,841 records from 11 resources. | 1,413/2,841 records (49.7%) displayed the retraction. Only 21/441 works (4.8%) were marked in every resource carrying them. |
| [Citation Contamination by Paper Mill Articles in Systematic Reviews of the Life Sciences](https://pubmed.ncbi.nlm.nih.gov/40504528/)<br>Gengyan Tang, Hao Cai | *JAMA Network Open* (2025)<br>[10.1001/jamanetworkopen.2025.15160](https://api.crossref.org/works/10.1001/jamanetworkopen.2025.15160) | 200,000 Web of Science life science systematic reviews from 2013 to 2024, matched to Retraction Watch. | 299/200,000 (0.15%) incorporated at least one retracted paper mill article. Of 385 citations, 124 (32.2%) occurred after retraction. Incorporation does not establish a changed conclusion. |
| [The entities enabling scientific fraud at scale are large, resilient, and growing rapidly](https://amaral.northwestern.edu/media/publication_pdfs/richardson-et-al-the-entities.pdf)<br>Reese A. K. Richardson, Spencer S. Hong, Jennifer A. Byrne, Thomas Stoeger, Luís A. Nunes Amaral | *Proceedings of the National Academy of Sciences* (2025)<br>[10.1073/pnas.2420092122](https://api.crossref.org/works/10.1073/pnas.2420092122) | 47,387 unique retraction records. One network analysis covered 276,956 PLOS ONE articles, 702 retracted, and 18,329 editors. | 45 editors flagged by network and publication patterns handled 1.3% of articles and 30.2% of retracted ones. The network shows concentration without determining individual intent. |
| [Identifying common patterns in journals that retracted papers from paper mills: a cross-sectional study](https://pubmed.ncbi.nlm.nih.gov/41029804/)<br>Noa Mascato Fontaíña, Cristina Candal-Pedreira, Guadalupe García, Joseph S. Ross, Alberto Ruano-Ravina, Lucía Martin-Gisbert | *Research Integrity and Peer Review* (2025)<br>[10.1186/s41073-025-00177-9](https://api.crossref.org/works/10.1186/s41073-025-00177-9) | 2,051 paper mill retractions in 142 journals identified in Retraction Watch, January 2020 to December 2022. | 71 journals had one, 36 had two to nine and 35 had at least ten. Four exceeded 100. Only journals with such retractions were eligible. |
| [Authorship Patterns Among Paper Mill-Related Retractions: Evidence from the Retraction Watch Database, 2000–2024](https://www.tandfonline.com/doi/full/10.1080/0361526X.2026.2738368)<br>Serhii Nazarovets, Jaime A. Teixeira da Silva | *The Serials Librarian* (2026)<br>[10.1080/0361526x.2026.2738368](https://api.crossref.org/works/10.1080/0361526X.2026.2738368) | 11,704 records tagged as paper mill related in Retraction Watch, originally published in 2000 to 2024. | 81.1% had multiple authors and 18.9% one. Much of the conference pattern came from one venue, limiting generalization. |
| [Asking Retraction Watch Twice: Retraction Data Revise Their Own Past](https://osf.io/9wgpy_v2)<br>Tanay Pratap Singh | *MetaArXiv* (2026)<br>[10.31222/osf.io/9wgpy_v2](https://api.crossref.org/works/10.31222/osf.io/9wgpy_v2) | 39 Retraction Watch snapshots from 2 September 2024 to 16 October 2026. Fixed event cutoff at end of 2023. | Recorded retractions grew 9.1% for the same historical period. Of 4,482 added records, 3,921 were Hindawi. Snapshot revisions can change historical totals. |

## 7. Reproduction notes

* **Snapshot.** The [dated GitLab file](https://gitlab.com/crossref/retraction-watch-data/-/raw/90b37afe6261ff32ef8d9b50558f9e6260f418f4/retraction_watch.csv) matches the working export byte for byte. SHA-256 is `35f28c91773431a1787664665229941ca1836b477a7dc513b072de4c3f976626`. The Labs file has a different byte hash but identical parsed records. The latest recorded retraction date is 17 December 2026. Counts may change as older cases are added. See the [Crossref data dictionary](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) and [2025 API integration note](https://api.crossref.org/works/10.13003/692016).
* **Dates and identifiers.** Parse CSV dates as month/day/year. Count all retraction rows for the administrative series, including records with a date-quality warning. For time intervals exclude the exact tag `Date of Article and/or Notice Unknown` and negative gaps. Divide days by 365.2425. Assign 28 February to leap-day anniversaries in non-leap years. Trim and lowercase DOI strings, require a 10 prefix, a dot, four to nine digits, slash and nonempty suffix without whitespace. A unique string need not resolve. The literature table separately verifies DOI registration.
* **API checks.** For every calendar year, read Crossref `total-results` for `type:journal-article` from 1 January to 31 December inclusive. On OpenAlex use `type:article`, [include pulled works](https://help.openalex.org/data/works/pulled/) and group by publication year. Compare each result with a separate annual grouping by [retraction status](https://api.openalex.org/works?filter=publication_year:2025,type:article&group_by=is_retracted). All 11 totals equal the sum of the true and false groups. Registry definitions overlap. Title-based identification may include notices, and reinstatements or indexing delays can change flags.
* **Biomedical check.** In Europe PMC use `SRC:MED` and `FIRST_PDATE` for each calendar year, require `PUB_TYPE:"Journal Article"`, exclude `PUB_TYPE:"Retraction of Publication"` and additionally require `PUB_TYPE:"Retracted Publication"` for the numerator. [Example denominator](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC%3AMED%20AND%20FIRST_PDATE%3A%5B2020-01-01%20TO%202020-12-31%5D%20AND%20PUB_TYPE%3A%22Journal%20Article%22%20NOT%20PUB_TYPE%3A%22Retraction%20of%20Publication%22&format=json&pageSize=1&resultType=idlist) and [numerator](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC%3AMED%20AND%20FIRST_PDATE%3A%5B2020-01-01%20TO%202020-12-31%5D%20AND%20PUB_TYPE%3A%22Journal%20Article%22%20NOT%20PUB_TYPE%3A%22Retraction%20of%20Publication%22%20AND%20PUB_TYPE%3A%22Retracted%20Publication%22&format=json&pageSize=1&resultType=idlist) for 2020.
* **Search limits.** Each of four topics used the first 15 records per discovery API, with OpenAlex sorted by citation count. This can favor older or well-cited work. DOI checks verify metadata. Quantitative claims come from the named authors' articles, abstracts, tables or direct reports. Preprints and operational statements are identified separately. No private messages or headers are reproduced.
