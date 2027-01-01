# [The Global Science Audit (2026-2027)](https://rpinho.github.io/science/)

**[Explore https://rpinho.github.io/science/](https://rpinho.github.io/science/)** | [`prevalence_meta_audit/`](prevalence_meta_audit/) | **[Submit a Tip](https://rpinho.github.io/science/#tips)**

[![Zenodo v1.0 DOI 10.5281/zenodo.25867554](https://zenodo.org/badge/DOI/10.5281/zenodo.25867554.svg)](https://doi.org/10.5281/zenodo.25867554) [Zenodo v1.0 · `10.5281/zenodo.25867554`](https://doi.org/10.5281/zenodo.25867554)

In 2025, [Retraction Watch recorded **6,041 retractions**](prevalence_meta_audit/detectives_ledger.json), a count verified by Oransky. Crossref recorded **6,719,628 new journal articles**. The annual ratio was **0.090% (~1 in 1,100)**. Most notices concerned older papers, so this ratio cannot tell us how many 2025 papers will eventually be retracted.

## Live Open-Science Audit Scorecard

Updated `2027-01-01T14:06:15Z` | [Full ledger](LEDGER.md) | [Machine-readable data](audit_ledger.json) | [268-paper detail table](AUDIT_LEDGER.md) | [Agent instructions](AGENTS.md) | [Claude instructions](CLAUDE.md)

| Measure | Count |
|---|---|
| Screening volume | **115,369** items across the `v2` resweep (68,206 archived PMC articles) and 70 active waves (47,163 files). A separate text-reuse screen covered about 1 million records. |
| Published clinical and disease audits | **18** across all repositories. The 15 hosted here report a combined 165 papers with verified errors. Study populations may overlap. |
| Published audits | **35 studies / 34 unique Zenodo version DOIs** including the prevalence meta-audit (28 studies here and 7 in companion repositories) |
| JSON study index | **34 studies / 33 unique Zenodo DOIs** (27 here and 7 in companion repositories) |
| Active peer-reviewed ledger | **268** active tracked records (61 Fatal and 207 Major). Of 252 contacted, 91 gave substantive replies (40 confirmed, 44 investigating, 3 benign, 4 disputed). |
| Written author confirmations | **55** papers (40 peer-reviewed journal articles across 21 journals and 15 arXiv preprints). Severity breakdown is 6 Fatal, 37 Major and 12 Minor. Authors confirmed 17 before Dec 29 and 38 from Dec 29 through Jan 1. |
| All-time substantive replies | **111** (55 confirmed, 49 under investigation, 3 explained as benign, 4 disputed) |
| Historical X launch threads | **25** from `@rpinho_sci` (Dec 9 to 31, 2026) |

> In the [v2 resweep](rct_v2_retroactive_resweep_2026/README.md#key-findings), **13,129 articles triggered at least one raw flag**. Review found **11 additional Major discrepancies and 0 unanimous new Fatal reversals**. Two AI referees (Claude Opus 5.6 and GPT-6.3 Astra) independently check flagged findings against primary sources. We invite authors to respond privately and report what the evidence shows without inferring intent.

### Author-confirmed findings

[Table 2 of the ledger](LEDGER.md#table-2-author-confirmed-corrections) pairs each of the 55 claims with what changed after review.

| Paper | Published claim | What changed |
|---|---|---|
| [Nature Communications (2026)](https://doi.org/10.1038/s41467-026-76209-9) | Two protein levels were significantly related in 17 patients with liver cancer and diabetes. | Using consistent measurements across figures made the link statistically inconclusive (p changed from 0.0435 to 0.0841). |
| [BMC Medicine (2025)](https://doi.org/10.1186/s12916-025-03969-4) | A comparison of 220 siblings linked gut bacteria in smokers to obesity and fatty liver risk. | After the authors corrected the regression, 3 of the 4 headline links lost statistical significance. |
| [Nature (2026)](https://doi.org/10.1038/s41586-026-10366-1) | A plant study reported separate 21-row comparisons for two experimental panels. | The panels shared 19 of 21 p-values to ten decimal places. Two transcription errors changed which findings were significant. |
| [Nature Communications (2024)](https://doi.org/10.1038/s41467-023-44614-z) | A brain-inspired model beat competing neural networks on speech and sequence benchmarks. | The code used final test scores to select the winning models, so the scores no longer measured performance on unseen data. |
| [BMC Bioinformatics (2024)](https://doi.org/10.1186/s12859-024-05748-z) | A classifier predicted peptide toxicity with near-perfect accuracy across 6,623 sequences. | The authors repeated the evaluation with training and test data kept separate and confirmed that the published scores were inflated. |
| [Nucleic Acids Research (2025)](https://doi.org/10.1093/nar/gkaf431) | SCIG identified genes that distinguish cell types in human and mouse datasets. | The code kept only the last 5 cells, overwrote p-values and used test data to rescale inputs. The authors are preparing fixes and new benchmarks. |
| [OTA International (2026)](https://doi.org/10.1097/oi9.0000000000000519) | An orthopedic trial abstract reported 1 death in the intervention group and 3 in standard care. | Table 3 reversed those counts. The authors confirmed errors in Tables 3 and 4 and are seeking corrections. |
| [Scientific Reports (2026)](https://doi.org/10.1038/s41598-026-47779-x) | A surgical trial abstract reported that pregabalin reduced the 6-hour pain score to 2.16. | The reported 2.16 was the standard deviation. The mean was 2.64. |

## MIT-Licensed Open-Source Detectors (`rpinho/rstack`)

All **18 deterministic detector families** in [`rpinho/rstack`](https://github.com/rpinho/rstack/tree/main/skills/literature-audit-factory) use the Python 3.10+ standard library and cost `$0` to run.

- **XML & Clinical-Trial Arithmetic (`screen_paper.py`):** impossible CIs, Statcheck p-value recomputation, table %/sum arithmetic, 2x2 Fisher/chi2 flips, mean/SD t-test flips, 3+ arm ANOVA flips, duplicated columns/rows, GRIM, and exploratory Carlisle baseline checks.
- **Supplementary Spreadsheet Forensics (`screen_supplements.py`):** within/cross-sheet digit-swap blocks, exact duplicate blocks, constant additive-offset copies, order-independent shuffled/transposed blocks, and IEEE-754 `float32` / ADC quantization diagnostics.
- **PRNG Seed Fingerprinting (`prng_fingerprint.py`):** affine-invariant rank-permutation PRNG seed detection (`random.Random`, NumPy MT19937, NumPy PCG64; `R^2 > 0.999999`).
- **OOXML `.xlsx` Forensics (`ooxml_forensics.py`):** live volatile `RAND`/`RANDBETWEEN`/`NORM.INV` formulas, hidden/`veryHidden` numeric scratch sheets, isolated style fractures, and `calcChain.xml` edit-order anomalies.
- **Registry, CONSORT, Spin & Paper-Mill (`screen_design.py`, `screen_papermill.py`):** ClinicalTrials.gov v2 outcome switching (`--ctgov`), subgroup spin, CONSORT attrition imbalance, unadjusted multiplicity, tortured phrases, and consortium-guarded citation cliques.
- **ORCID Portfolio & Calibration (`fetch_author_portfolio.py`, `eval_recall_precision.py`):** ORCID-disambiguated OpenAlex/EPMC fetcher and built-in `--self-test` precision-recall harness.

## Clinical, journal and empirical audits

[Table 1](LEDGER.md#table-1-published-audits) lists all 35 studies. The selection below covers 18 studies in this repository. The [Pyramid releases](#the-conclusion-impact-pyramid), [companion audits](#companion-audits) and [prevalence meta-audit](prevalence_meta_audit/) complete the index.

| Study / Module | Scope | Key Output | Zenodo DOI |
|---|---|---|---|
| [`rct_v2_retroactive_resweep_2026`](rct_v2_retroactive_resweep_2026/README.md) | Retroactive `v2` resweep of `58,880` XML files from an archive of `68,206` unique PMC Open Access articles across 15 prior corpora | `2,885` `v2`-delta flagged articles (`2,166` previously `v1`-clean); `0` unanimous new Fatal reversals and `11` verified new Major discrepancies | [`10.5281/zenodo.25793266`](https://doi.org/10.5281/zenodo.25793266) |
| [`rct_audit_calibration_2026`](rct_audit_calibration_2026/README.md) | Archive of `2,203` XMLs, `N = 100` synthetic XML mutation injection-recovery (`50` mutated + `50` untouched controls) and `N = 50` blind unflagged archive audit | Unified `v1` (`60.0%` recall, `100.0%` precision) vs `v2` (`92.0%` recall, `97.9%` precision); `0/50` (`0.0%`) Fatal FOP across both labs | [`10.5281/zenodo.25792394`](https://doi.org/10.5281/zenodo.25792394) |
| [`journal_forensics_2026`](journal_forensics_2026/README.md) | `10,581` full-text 2024-2026 PMC OA articles across 5 flagship journals (`11,405` NHST statistics recalculated) | `24` court-verified error papers (`5` irreconcilable significance reversals, `16` impossible stat typos, `3` impossible % tables; `0/24` PubPeer/Crossref) | [`10.5281/zenodo.25730882`](https://doi.org/10.5281/zenodo.25730882) |
| [`oncology_rct_audit_2026`](oncology_rct_audit_2026/README.md) | `5,478` PMC OA oncology clinical trials & meta-analyses (2016-2026) | `8` verified error papers (`2` Fatal row-level significance-reversing, `6` Major; `0` prior Crossref/PubPeer) | [`10.5281/zenodo.25775399`](https://doi.org/10.5281/zenodo.25775399) |
| [`pediatrics_fertility_rct_audit_2026`](pediatrics_fertility_rct_audit_2026/README.md) | `5,351` PMC OA pediatrics, fertility & obstetrics papers (`14,949` tables + `600` CT.gov pairs) | `10` verified error papers (`3` Fatal primary/abstract, `7` Major) | [`10.5281/zenodo.25776407`](https://doi.org/10.5281/zenodo.25776407) |
| [`longevity_nutrition_rct_audit_2026`](longevity_nutrition_rct_audit_2026/README.md) | `4,650` PMC OA longevity, supplements, nutrition & exercise articles + `3,006` CT.gov v2 records | `10` verified error papers (`1` Fatal primary outcome component, `9` Major) | [`10.5281/zenodo.25776271`](https://doi.org/10.5281/zenodo.25776271) |
| [`cardio_autoimmune_rct_audit_2026`](cardio_autoimmune_rct_audit_2026/README.md) | `4,496` PMC OA cardiology, stroke, autoimmune & pain trials + `750` CT.gov v2 records | `3` dual-refereed verified error papers (`1` Fatal, `2` Major; `0` prior Crossref/PubPeer) | [`10.5281/zenodo.25775622`](https://doi.org/10.5281/zenodo.25775622) |
| [`glp1_metabolic_rct_audit_2026`](glp1_metabolic_rct_audit_2026/README.md) | `4,450` PMC OA GLP-1, diabetes, obesity & fasting trials + `2,681` CT.gov v2 records | `5` verified error papers (`2` Fatal unanimous ACCEPT, `3` Major) | [`10.5281/zenodo.25775016`](https://doi.org/10.5281/zenodo.25775016) |
| [`ortho_derm_eye_rct_audit_2026`](ortho_derm_eye_rct_audit_2026/README.md) | `4,314` PMC OA orthopedics, dermatology & ophthalmology papers (`10,355` records screened) | `8` verified error papers (`2` Fatal primary-outcome table contradictions, `6` Major) | [`10.5281/zenodo.25776256`](https://doi.org/10.5281/zenodo.25776256) |
| [`brain_psych_rct_audit_2026`](brain_psych_rct_audit_2026/README.md) | `4,250` PMC OA brain, neurology, psychiatry & sleep clinical articles | `6` verified primary table & statistical reporting error papers | [`10.5281/zenodo.25775524`](https://doi.org/10.5281/zenodo.25775524) |
| [`respiratory_sepsis_rct_audit_2026`](respiratory_sepsis_rct_audit_2026/README.md) | `4,226` PMC OA respiratory, sepsis & non-COVID infectious disease trials (`14,513` tables) | `16` verified error papers (`2` Fatal significance-reversing on 3 abstract outcomes, `14` Major) | [`10.5281/zenodo.25776850`](https://doi.org/10.5281/zenodo.25776850) |
| [`disease_audit_cancer_2026`](disease_audit_cancer_2026/REPORT.md) | `3,903` full-text 2024-2026 PMC OA oncology articles across 16 journals | `12` verified error papers (`0` Fatal, `1` Major, `11` Minor; `0` prior Crossref/PubPeer) | [`10.5281/zenodo.25773994`](https://doi.org/10.5281/zenodo.25773994) |
| [`disease_audit_metabolic_2026`](disease_audit_metabolic_2026/README.md) | `3,463` full-text 2024-2026 PMC OA diabetes, obesity & GLP-1 articles | `20` unique verified error papers (`21` errors; `21/21` unanimous cross-lab ACCEPT) | [`10.5281/zenodo.25773922`](https://doi.org/10.5281/zenodo.25773922) |
| [`disease_audit_brain_2026`](disease_audit_brain_2026/README.md) | `3,362` full-text 2024-2026 PMC OA Alzheimer's, dementia, Parkinson's & depression articles | `13` verified 2026 error papers (`0` Crossref notices; `12/13` zero PubPeer) | [`10.5281/zenodo.25773998`](https://doi.org/10.5281/zenodo.25773998) |
| [`disease_audit_cardio_2026`](disease_audit_cardio_2026/README.md) | `3,246` full-text 2024-2026 PMC OA cardiovascular & stroke articles (`9,520` tables) | `19` unconditional error papers (`20` instances; `0` prior Crossref/PubPeer) | [`10.5281/zenodo.25774036`](https://doi.org/10.5281/zenodo.25774036) |
| [`glp1_tirz_vs_sema_faers`](glp1_tirz_vs_sema_faers/README.md) | `274,497` primary-suspect FDA FAERS reports (`63,342` serious in 2024-2026 common window) | `11` of `12` crude tirzepatide-vs-semaglutide signals persist after adjustment; suicidal ideation control vanishes (`ROR 1.052`) | [`10.5281/zenodo.25464391`](https://doi.org/10.5281/zenodo.25464391) |
| [`homelessness_interventions_audit_2026`](homelessness_interventions_audit_2026/README.md) | `408` US CoCs (2007-2025 HUD PIT/HIC) + `5` flagship RCTs (`6,037` randomized units) | Non-partisan 3-Model Court `ACCEPT` econometric and primary-RCT effectiveness synthesis | [`10.5281/zenodo.25722760`](https://doi.org/10.5281/zenodo.25722760) |
| [`x_algorithm_empirical_audit_2026`](x_algorithm_empirical_audit_2026/README.md) | Open-source ranking code audit + within-author fixed-effects study of `14,838` timeline posts (`6,484` mature roots, `140` creators) | Quantifies signal vs noise across self-reply threads, native video, `<3h` spacing dip, paired visual replies (`1.59x`), and viral folklore | [`10.5281/zenodo.25761595`](https://doi.org/10.5281/zenodo.25761595) |

## The Conclusion-Impact Pyramid

[![Concept DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25312212.svg)](https://doi.org/10.5281/zenodo.25312212)
[![v8.0.0 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25421814.svg)](https://doi.org/10.5281/zenodo.25421814)
[![v7.0.0 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25380647.svg)](https://doi.org/10.5281/zenodo.25380647)
[![v6.0.0 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25361836.svg)](https://doi.org/10.5281/zenodo.25361836)
[![v5.0.0 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25349464.svg)](https://doi.org/10.5281/zenodo.25349464)
[![v4.0.0 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25336936.svg)](https://doi.org/10.5281/zenodo.25336936)
[![License: CC BY 4.0](https://img.shields.io/badge/Docs%20%26%20Data-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![License: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](LICENSE)

[Repository](https://github.com/rpinho/science) | Earlier releases [v3](https://doi.org/10.5281/zenodo.25330577) · [v2](https://doi.org/10.5281/zenodo.25313693) · [v1](https://doi.org/10.5281/zenodo.25312213)

This is unrefereed open-science work directed by me and executed with AI agents (Claude and Codex), followed by two cross-model blind AI referee audits reported verbatim in [`referee_reports/`](referee_reports/). It is not peer-reviewed. A Tier 3 rating means a verified discrepancy touches the primary evidence for a headline claim; it does not mean the claim is false or that misconduct occurred.

![Conclusion-Impact Pyramid across six datasets](figures/fig_pyramid_6studies.png)

## Method in One Sentence

I classified confirmed discrepancies across two probability-sampled corpus audits and four public third-party sleuth datasets under an operational four-tier consequence rubric ([`RUBRIC.md`](RUBRIC.md)) and had an independent cross-model blind AI referee audit every cohort.

## v8.0.0 Update

[Economics replication screening](econ_replication_rng/) covered 200 eligible Harvard Dataverse deposits. We found no matches to the tested Stata and R sequences in 105 evaluable deposits. Separate checks left 1,726 input references and column pairs unresolved. These counts do not measure replication failures. The public archive includes the aggregate checks and omits individual case evidence.

## v7.0.0 Update

Release `v7.0.0` adds the [Mycoplasma and host-species census](mycoplasma_cell_culture_census/). In public cell-culture RNA-seq from 2020–2026, 18 of 410 assessable projects (4.39%) had undisclosed Mycoplasma signal and 2 of 409 (0.49%) had an undisclosed host-species mismatch. All nine samples from one project that reported negative testing showed sequence consistent with *Mycoplasma hyorhinis*. The release includes aggregate results, the frozen protocol and amendments, figures, scorer source and a Codex referee's Round 2 ACCEPT.

Pinho, R. (2026). *Mycoplasma and Host-Species Mismatches in Public Cell-Culture RNA-seq, 2020–2026* (v7.0.0). Zenodo. [10.5281/zenodo.25380647](https://doi.org/10.5281/zenodo.25380647)

## v6.0.0 Update

Release `v6.0.0` adds [Ghost trials and moved goalposts](ghost_trials_and_goalposts/). In a census of 27,961 completed Phase 2–3 trials, the publication check estimated that 5,373 trials representing 845,311 registered enrollments lacked public results in the sources searched. In the separate archive audit, an estimated 18.6% of prospectively registered trials with complete histories had a substantive primary-outcome change after the trial began. The release includes the frozen protocol, aggregate results, figure and two rounds of AI referee review.

Pinho, R. (2026). *Ghost Trials and Moved Goalposts: Missing Public Results and Primary Outcome Changes in Phase 2–3 Trials* (v6.0.0). Zenodo. [10.5281/zenodo.25361836](https://doi.org/10.5281/zenodo.25361836)

## v5.0.0 Update

Release `v5.0.0` adds a [spreadsheet source-data audit of eLife, PLOS, Science, PNAS, and Cell Press](science_pnas_cell_elife_plos_pyramid/). Among the assembled scannable papers, the estimated share with a confirmed discrepancy was **54.0%** for eLife + PLOS (N = 1,000) and **39.1%** for Science + PNAS + Cell Press (N = 400). The trigger-qualified estimates were **40.7%** and **33.3%**. A recheck of the ten nominated papers demonstrated a change in a primary comparison for 5 of 9 eLife/PLOS nominees and 0 of 1 Science/PNAS/Cell Press nominees. The [release README](science_pnas_cell_elife_plos_pyramid/README.md) details Amendment 01, reviewer agreement, the aggregate results, and the independent Codex referee's Round 2 **ACCEPT** decision.

Pinho, R. (2026). *The Conclusion-Impact Pyramid: Spreadsheet Source-Data Audit of eLife, PLOS, Science, PNAS, and Cell Press* (v5.0.0). Zenodo. [10.5281/zenodo.25349464](https://doi.org/10.5281/zenodo.25349464)

## v4.0.0 Update (Dec 17, 2026)

Release `v4.0.0` adds the **ClinicalTrials.gov vs. Published Paper Audit (Industry vs. Academic/NIH)** ([`ctgov_pharma_vs_academic/`](ctgov_pharma_vs_academic/)), comparing structured registry primary-outcome results against linked PMC Open Access trial articles across `120` blind Phase 2/3 pairs (`60` Industry, `60` Academic/NIH), audited by dual blind AI raters (Claude + Codex) with independent Codex blind referee review ([`REFEREE_R1_CODEX.md`](ctgov_pharma_vs_academic/referee/REFEREE_R1_CODEX.md), response in [`RESPONSE_R1.md`](ctgov_pharma_vs_academic/referee/RESPONSE_R1.md)) and a zero-ID privacy scan with positive control ([`privacy_scan.json`](ctgov_pharma_vs_academic/results/privacy_scan.json)), alongside a **`17,269`-trial** ClinicalTrials.gov results-submission census (2019–2024 completions):

- **Registry vs. published paper (`120` Phase 2/3 pairs, `60` per sponsor type):**
  - Material primary-outcome discrepancies: **`10.0%`** (`6/60`) Industry vs. **`26.7%`** (`16/60`) Academic/NIH (difference `-16.7` percentage points, `95% CI -30.1` to `-2.7`; Fisher exact `p = 0.032`; moving one classification toward the null moves `p` above `0.05`).
  - **Final conclusion-changing discrepancies:** **`0/60`** in each group (upper 95% bound `~6%`; one Academic/NIH CI sign conflict split adjudicators and was kept material under the frozen least-claim rule, while the blind referee graded it conclusion-changing).
  - **Honest caveats (trial mix & masking):** Sponsor-type masking failed despite identifier redaction (trial style revealed sponsor type: Claude `118/118`, Codex `85/85` when naming a type), and trial composition differed sharply (Phase 3 component in `35/60` Industry vs. `11/60` Academic/NIH; among non-Phase-3 trials, rates were `6/25 = 24%` vs. `14/49 = 29%`; exploratory Phase-3/randomization/enrollment-adjusted Industry OR `0.50`, `95% CI 0.16–1.51`). These data cannot separate sponsor type from trial composition, selection, or differential classification.
- **Registry results-submission census (`17,269` completed Phase 2/3 trials: `8,019` Industry, `9,250` Academic/NIH):**
  - Overall by cut-off: `65.4%` Industry vs. `41.7%` Academic/NIH (`34.2%` vs. `21.2%` within 365 days).
  - **FDA-regulated-drug subset:** Gap disappears/reverses: **`85.7%`** Industry vs. **`87.0%`** Academic/NIH by cut-off (`44.1%` vs. `46.9%` within 365 days; median `423` vs. `369` days).
  - **Generic-repurposing keyword proxy (`1,970` trials):** **`87%`** (`1,712/1,970`) are academic-led, with **`~60%`** (`60.6%`; `39.4%` submitted vs. `50.8%` Industry) still unposted by cut-off.
  - **Peptide-keyword subset (`313` Industry vs. `318` Academic/NIH):** Median submission time **`443`** vs. **`1,011`** days (`78.3%` vs. `54.4%` by cut-off).
- Full report: [`CTGOV_VS_PAPER_REPORT.md`](ctgov_pharma_vs_academic/CTGOV_VS_PAPER_REPORT.md); frozen protocol: [`PROTOCOL_FROZEN.md`](ctgov_pharma_vs_academic/PROTOCOL_FROZEN.md); amendments: [`AMENDMENTS.md`](ctgov_pharma_vs_academic/AMENDMENTS.md); figure: [`figures/ctgov_pharma_vs_academic.png`](ctgov_pharma_vs_academic/figures/ctgov_pharma_vs_academic.png).

## v3.0.0 Update (Dec 17, 2026)

Release `v3.0.0` adds the **Oncology & Alzheimer's/Dementia Clinical-Trial Audit** ([`oncology_alzheimers_pyramid/`](oncology_alzheimers_pyramid/)), a two-phase probability-sampled audit of recent PMC Open Access clinical trials across **Oncology** (`N = 1,000` seeded random sample; `613` checkable) and **Alzheimer's / dementia** (`N = 837` all usable; `520` checkable), evaluated by dual blind AI raters and dual adjudicators, audited by a blind Codex referee ([`REFEREE_R1_CODEX.md`](oncology_alzheimers_pyramid/referee/REFEREE_R1_CODEX.md), response in [`RESPONSE_R1.md`](oncology_alzheimers_pyramid/referee/RESPONSE_R1.md)), and verified by a zero-ID privacy scan with positive control ([`privacy_scan.json`](oncology_alzheimers_pyramid/results/privacy_scan.json)):

- **Flagged-item confirmations vs. full dual-AI blind read:** Confirming only discrepancies flagged by the automated checker (S5, where flagged papers were still reviewed by AI raters, not an automated regex-only count) yielded **`27.3%`** in checkable Oncology trials and **`20.9%`** in checkable Alzheimer's/dementia trials, whereas including the full dual-AI blind read of abstract, tables, and primary-endpoint material raised the confirmed discrepancy rate to **`69.0%`** (`95% CI 59.0%–78.6%`) in Oncology and **`61.6%`** (`95% CI 51.3%–71.9%`) in Alzheimer's/dementia. These are model-adjudicated estimates (inter-rater `kappa = 0.43`, single-rater range `45.4%–73.2%`, no human ground-truth check) rather than a guaranteed lower bound.
- **Plain-English severity breakdown (of checkable papers, HT-weighted):**
  - **Harmless typos / baseline table slips (Tier 1):** `32.9%` (Oncology) / `32.4%` (Alzheimer's)
  - **Side-table / secondary / subgroup mistakes (Tier 2):** `20.9%` (Oncology) / `18.0%` (Alzheimer's)
  - **Wrong headline numbers without changing the conclusion (Tier 3b):** `10.5%` (Oncology) / `7.7%` (Alzheimer's)
  - **Conclusion-changing discrepancies (Tier 3a):** **`3.3%`** (`95% CI 0.8%–6.9%`, Oncology) / **`0.9%`** (`95% CI 0.0%–2.4%`, Alzheimer's)
  - *(Unassessable / Tier U: `1.4%` Oncology / `2.6%` Alzheimer's.)*
- Full report: [`ONCOLOGY_ALZHEIMERS_PYRAMID.md`](oncology_alzheimers_pyramid/ONCOLOGY_ALZHEIMERS_PYRAMID.md); frozen protocol: [`PROTOCOL_FROZEN.md`](oncology_alzheimers_pyramid/PROTOCOL_FROZEN.md); figure: [`figures/pyramid.png`](oncology_alzheimers_pyramid/figures/pyramid.png).

## v2 Update (Dec 16, 2026)

Release `v2.0.0` adds two newly completed, cross-model blind-refereed studies expanding both the unfiltered medical corpus and the third-party sleuth benchmarks:

- **Arm B Medical Pyramid (`arm_b_medical_pyramid/`, `N = 1,379` *BMJ*/*Lancet* OA articles, `n = 100` confirmed, dual blind raters Claude + Codex, blind-refereed by Codex):** `32.09%` any confirmed discrepancy → `16.74%` Tier 1, `13.79%` Tier 2, **`1.56%` Tier 3** (`95% CI [0.44%, 4.23%]`; `1.68%` among research articles; scenario range `1.6%–7%`), and **`0.47%` strict Tier 3a** (`0%` of `883` research articles; `2.37%` overall / `2.90%` research articles including 4 disputed 3a splits). Full report: [`ARM_B_CONCLUSION_IMPACT.md`](arm_b_medical_pyramid/ARM_B_CONCLUSION_IMPACT.md); referee report: [`REFEREE_ARM_B_IMPACT_CODEX.md`](arm_b_medical_pyramid/REFEREE_ARM_B_IMPACT_CODEX.md); response: [`RESPONSE_TO_REFEREE_CLAUDE.md`](arm_b_medical_pyramid/RESPONSE_TO_REFEREE_CLAUDE.md).
- **Expanded Third-Party Audits (`expanded_thirdparty_audits/`, random `seed = 20261217`, Codex CLI, blind-refereed by Claude):**
  - **Blacklight Science RNG (`n = 30/500`):** `22/30` (`73.3%`) clean replay (`24/30 = 80.0%` including seeded spectral cases), **`6/30` (`20.0%`, `95% CI 9.51%–37.31%`)** Tier 3.
  - **Simmons Research/009 Psychology (`n = 30/298` flagged in `1,000`):** `30/30` (`100%`) confirmed (`0` false positives), **`6/30` (`20.0%`, `95% CI 9.51%–37.31%`)** Tier 3 → **`5.96%`** of the 1,000-paper cohort (`95% CI 2.83%–11.12%`, adjudicator range `5.96%–7.95%`).
  - Full report: [`EXPANDED_THIRDPARTY_IMPACT.md`](expanded_thirdparty_audits/EXPANDED_THIRDPARTY_IMPACT.md); referee report: [`REFEREE_THIRDPARTY_EXPANDED_CLAUDE.md`](expanded_thirdparty_audits/REFEREE_THIRDPARTY_EXPANDED_CLAUDE.md); response: [`RESPONSE_TO_REFEREE_CODEX.md`](expanded_thirdparty_audits/RESPONSE_TO_REFEREE_CODEX.md).

## Reconciled Findings Across Six Datasets (v1 Baseline)

Across the two probability-sampled audits, 27% to 31% of papers triggered an initial flag, 10% to 21% had a verified discrepancy, and **0.5% to 2.5%** had a discrepancy touching primary evidence for a headline claim (Tier 3). The Simmons audit separately examined 100 highly cited open-access papers selected by citation count. Targeted or pre-filtered sleuth sets concentrate primary-claim hits (40% to 100% among selected cases), though their screening denominators are missing or tiny (`<0.05%` in RNG screens).

| Dataset | Frame / Sample | Raw Flags | Verified Errors | Tier 1 (Cosmetic / Table 1) | Tier 2 (Secondary / Control) | Tier 3 (Primary Evidence) | Tier U (Unclear) | Corpus Primary Share |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **Clinical Trials** (2024-2026 PMC OA) | `15,363` checkable (`92` TRUE of `118`) | `27.18%` | `21.19%` | `73.91%` (`68`) | `22.83%` (`21`) | `2.17%` (`2`)* | `1.09%` (`1`) | **`0.46%–0.69%`** |
| ***Nature* Portfolio Source Data** (v2 holdout) | `994` scannable (`82` confirmed; HT-wt) | `31.29%` | `10.02%` | `6.0%` (`6`) | `64.7%` (`50`) | `25.2%` (`22`) | `4.0%` (`4`) | **`2.53%`** (`1.72%–3.70%`) |
| **Simmons Research/008** (100 top-cited OA) | `100` papers (`20` papers / `29` findings) | `57.0%` | `20.0%` | `55%` (`11`) | `30%` (`6`) | `10%` (`2`)* | `5%` (`1`) | **`~1–2%`** (`1–2/100 + 1 U`) |
| **Public Alzheimer's Case Series** (spot-check) | `4` of `12` pairs reproduced (no N) | n/a | `4/4` (`12/12` initial) | `0%` | `50%` (`2/4`)* | `50%` (`2/4`)* | `0%` | n/a (`2/4` spot-checked) |
| **Audit Science (`audit.science` p.1)** (Dec 16) | `20` top-ranked outcome-filter cases | n/a | `20/20` | `0%` (`0`)* | `55%` (`11`) | `45%` (`9`; `8–9/20`)* | `0%` | n/a (`40%–45%` of p.1) |
| **Blacklight / Elton RNG Cases** | `3` tier-rated named cases | `<0.05%` | `93/93, 150/150, 200/200` | `0%` | `0%` | `100%` (`3/3`) | `0%` | **`<0.05%`** (`1M–8M` screened) |

*\* Asterisked cells incorporate post-audit updates from the cross-model blind referee reports (details below). Parentheses show raw paper/case counts except for Nature Source Data, where percentages are Horvitz-Thompson (HT) weighted shares of confirmed papers.*

Key takeaways from each tier and cohort:

- **Clinical Trials (`N = 15,363` checkable of `31,545`):** Initial adjudication ([`RCT_CONCLUSION_IMPACT_REPORT.md`](reports/RCT_CONCLUSION_IMPACT_REPORT.md)) found `68/20/3/1` (`0.69%` Tier 3, fixed-frame Wilson 95% CI `0.24%–1.96%`). Claude's blind referee check ([`REFEREE_PYRAMID_CLAUDE.md`](referee_reports/REFEREE_PYRAMID_CLAUDE.md)) agreed on `12/12` random Tier 1/2 cases and `2/3` Tier 3 cases, and reclassified one case (`B09`) to Tier 2 because the paper's adjusted ANCOVA reproduced from the correct counts (`9, 95% CI -34 to 52`). That gives `68/21/2/1`, or **`0.46%`** (fixed-frame Wilson `0.13%–1.62%`; Clopper-Pearson `0.06%–1.63%`, ~71 papers), presented as **`0.46%–0.69%`** depending on that call. Two printed-row `p = 0.05` threshold flips held up, though neither was caused by the sampled arithmetic slip itself.
- ***Nature* Portfolio Source Data (`N = 994`, `82` confirmed):** `75.6%` (`235/311`) of scanner-flagged papers were benign or explained on audit, leaving `10.02%` HT prevalence (`7.69%–12.54%` bootstrap CI). Tier 3 covers `22/82` papers (`25.2%` HT share; **`2.53%`** corpus prevalence, Wilson `1.72%–3.70%`, bootstrap `1.51%–3.67%`). **Zero** of the 82 papers showed a demonstrated conclusion reversal (`18` Tier 3 claims weakened, `3` undermined, `1` unaffected). Dual blind same-model raters agreed on `78/82` (`95.1%`, Cohen's kappa `0.913`), and Codex's independent blind review of `25` packets ([`REFEREE_PYRAMID_CODEX.md`](referee_reports/REFEREE_PYRAMID_CODEX.md)) matched `22/25` and reproduced `2.53%` exactly (`2.43%–2.63%` across single swaps).
- **Simmons Research/008 (`N = 100` OA papers):** All `29` findings across `20/100` papers held core verification (`23` exact, `3` weak citations, `2` overstated framing, `1` partly unverified). Note that a "30%" figure circulated online corresponds to Simmons's separate `1,000`-paper psychology audit (`Research/009`, `298/1,000 = 29.8%`, where `7/7` spot-checks held: `2` T1, `4` T2, `0` T3, `1` TU). Excluding the weak/partly unverified findings leaves `25` across `19` papers. Codex's blind review flagged `#10` as a second Tier 3 case alongside `#2` (`#1` remains Tier U), giving `11` T1 / `6` T2 / `2` T3 / `1` TU (`1–2` Tier 3 per 100).
- **Public Alzheimer's Case Series (`12` pairs across `8` cases):** Claude's re-check confirmed `12/12` image pairs against original PMC figures (`NUANCED_AUDIT_SIMMONS_MELISSA.md`) and noted that unrelated western blot strips already score raw correlation `~0.8–0.9`. Codex's blind spot-check (`4/4` reproduced) rejected an all-Tier-2 grading because pairs `3_1` and `2_2` sit on quantified endpoints specifically claimed in those abstracts (`2/4` spot-checked Tier 3).
- **Audit Science Page 1 (`n = 20`, Dec 16 evening snapshot):** Codex confirmed `20/20` core discrepancies directly against PMC JATS XML and publisher deposits (`8` Tier 3 initially). Claude's blind check confirmed `10/10` spot-checked discrepancies and shifted `4051` (`T1 -> T2`) and `3944` (`T2 -> T3` borderline), yielding **`8–9/20 (40%–45%)`** Tier 3. In the same report, the Metascience Observatory copy-paste screen's `4,677/6,484` (`72.13%`) rate is an AI-triage dismissal share (`0/4,677` dismissals human-checked; the `9` human reviews combine `5` pilot papers and `4` AI-escalated papers).
- **Blacklight / Elton RNG Cases:** Public lists cover `<50` per `100,000` (`500` of `>1,000,000` screened on Blacklight) and `5.11` per `100,000` (`407` of `7,965,839` screened on Observatory). Exact generator reproductions held for Shiiba et al. Fig. 5k (`93/93`, Tier 3), Wang et al. / Baker *Nature* Fig. 2d (`150/150` in the 10-degree block and `441/450` across three blocks, Tier 3 for originally printed size calibration while directional size-angle ordering persists after removing all 3 RNG blocks, Spearman `rho = -0.954`), Lin & Tan Table 1 (`200/200`, Tier 3 for Table 1 traceability and abstract age meta-regression), plus Hoijman et al. Fig. 2h (`78/78`, untiered numeric reproduction).

## What the Cross-Model Blind Referees Changed

Full referee reports sit unchanged in [`referee_reports/`](referee_reports/) alongside the original sub-reports in [`reports/`](reports/):

1. **Clinical Trials Tier 3 revised from `3/92` confirmed (`0.69%` corpus projection) to `2–3/92` confirmed (`0.46%–0.69%` corpus projection):** Claude's blind check (`REFEREE_PYRAMID_CLAUDE.md`) showed case `B09`'s adjusted ANCOVA reproduced from correct counts, moving it from Tier 3 to Tier 2 and replacing zero-bounded rare-tier bootstrap CIs with fixed-frame Wilson (`0.13%–1.62%`) and Clopper-Pearson (`0.06%–1.63%`) intervals.
2. **Simmons Tier 3 revised from `1` to `1–2` of `100` (and `0 false positives` framing dropped):** Codex's referee check (`REFEREE_PYRAMID_CODEX.md`) promoted finding `#10` (river systems claimed significant in abstract vs `p = 0.148/0.517`) to Tier 3 alongside `#2`, and rejected a blanket "0 false positives" claim given `3` weak citations and `1` partly unverified print check.
3. **Alzheimer’s image spot-check revised from `0/8` Tier 3 to `2/4` spot-checked Tier 3:** Codex's referee check found pairs `3_1` and `2_2` affect quantified endpoints claimed in abstracts (`p-IkB/GAPDH`, `p-GSK-3beta`, `NEP`).
4. **Audit Science page 1 revised from `8/20` (`40%`) to `8–9/20` (`40%–45%`) Tier 3:** Claude's blind check moved `4051` up to Tier 2 and `3944` up to borderline Tier 3, and confirmed Baker's `441/450` across all three blocks (`13`, `10`, and `8` degrees).

## Parent Studies and Privacy Boundaries

This synthesis builds on two released parent audits (neither private paper cohort is redistributed here):

- **Clinical Trials Arithmetic Audit (2024-2026 PMC OA):** [rpinho/rct-arithmetic-consistency-audit-2026](https://github.com/rpinho/rct-arithmetic-consistency-audit-2026) ([`doi:10.5281/zenodo.25244664`](https://doi.org/10.5281/zenodo.25244664))
- ***Nature* Portfolio Source Data Census (`v2` Holdout):** [rpinho/science-bench](https://github.com/rpinho/science-bench) ([`doi:10.5281/zenodo.25309614`](https://doi.org/10.5281/zenodo.25309614))

**The Pyramid releases protect the private cohorts.** No DOIs, PMCIDs, PMIDs, NCT IDs, titles, author names, sponsor names, or workbook filenames from the *Nature* Portfolio, Clinical Trials, Arm B *BMJ*/*Lancet*, Oncology & Alzheimer's/dementia, or ClinicalTrials.gov vs. Published Paper cohorts appear in those aggregate releases (verified in [`arm_b_medical_pyramid/results/privacy_scan.json`](arm_b_medical_pyramid/results/privacy_scan.json), [`oncology_alzheimers_pyramid/results/privacy_scan.json`](oncology_alzheimers_pyramid/results/privacy_scan.json), and [`ctgov_pharma_vs_academic/results/privacy_scan.json`](ctgov_pharma_vs_academic/results/privacy_scan.json); a few opaque anonymous internal review labels such as `B09`, `P093`, and `P102` appear in aggregate audit notes with no mapping to any paper, trial, or sponsor). External DOIs, PMCIDs, and URLs in `reports/NUANCED_AUDIT_SIMMONS_MELISSA.md`, `reports/NUANCED_AUDIT_AUDITSC_RNG.md`, `results/simmons_melissa_summary.json`, `results/auditsc_rng_summary.json`, and `expanded_thirdparty_audits/` refer strictly to publicly published third-party audit ledgers and named public case studies.

## Repository Contents

- [Prevalence meta-audit](prevalence_meta_audit/) includes the [52-project directory](prevalence_meta_audit/DETECTIVES_LEDGER.md), [triangulation report](prevalence_meta_audit/TRIANGULATION_REPORT.md) and [2025 flow ratio](prevalence_meta_audit/prevalence_summary.json).
- [`mycoplasma_cell_culture_census/`](mycoplasma_cell_culture_census/) contains the **v7.0.0** census, protocol, aggregate results, figures, privacy scan, source code and referee reports.
- [`science_pnas_cell_elife_plos_pyramid/`](science_pnas_cell_elife_plos_pyramid/) contains the **v5.0.0** spreadsheet source-data audit, aggregate results, privacy receipt, publication figure, and two rounds of AI referee review.
- [`RUBRIC.md`](RUBRIC.md): Frozen four-tier consequence rubric (`TIER_1`, `TIER_2`, `TIER_3`, `TIER_U`) and tie-break rules.
- [`reports/CONCLUSION_IMPACT_REPORT.md`](reports/CONCLUSION_IMPACT_REPORT.md): *Nature* Portfolio 82-paper impact report (maps to [`results/nature_impact_summary.json`](results/nature_impact_summary.json)).
- [`reports/RCT_CONCLUSION_IMPACT_REPORT.md`](reports/RCT_CONCLUSION_IMPACT_REPORT.md): Clinical Trials 92-paper impact report (maps to [`results/rct_impact_summary.json`](results/rct_impact_summary.json)).
- [`reports/NUANCED_AUDIT_SIMMONS_MELISSA.md`](reports/NUANCED_AUDIT_SIMMONS_MELISSA.md): Independent verification of Simmons (`Research/008`, `Research/009` spot-check) and the Alzheimer’s image series (maps to [`results/simmons_melissa_summary.json`](results/simmons_melissa_summary.json)).
- [`reports/NUANCED_AUDIT_AUDITSC_RNG.md`](reports/NUANCED_AUDIT_AUDITSC_RNG.md): Independent verification of Audit Science page 1, Blacklight/Elton RNG cases, and Observatory screens (maps to [`results/auditsc_rng_summary.json`](results/auditsc_rng_summary.json)).
- [`referee_reports/REFEREE_PYRAMID_CODEX.md`](referee_reports/REFEREE_PYRAMID_CODEX.md): Independent Codex blind referee report on *Nature* Portfolio, Simmons, and the Alzheimer’s image series.
- [`referee_reports/REFEREE_PYRAMID_CLAUDE.md`](referee_reports/REFEREE_PYRAMID_CLAUDE.md): Independent Claude blind referee report on Clinical Trials, Audit Science, Blacklight/Baker, and Observatory.
- [`arm_b_medical_pyramid/`](arm_b_medical_pyramid/): **v2** Arm B *BMJ*/*Lancet* OA conclusion-impact study (`ARM_B_CONCLUSION_IMPACT.md`, frozen rubric, freeze manifest, Codex referee report, Claude response, aggregate `results/summary.json`, and `results/privacy_scan.json`).
- [`expanded_thirdparty_audits/`](expanded_thirdparty_audits/): **v2** expanded `n = 30` random-sample audits of Blacklight Science RNG (`n = 30/500`) and Simmons Research/009 Psychology (`n = 30/298`) (`EXPANDED_THIRDPARTY_IMPACT.md`, Claude referee report, Codex response, and `results/summary.json`).
- [`oncology_alzheimers_pyramid/`](oncology_alzheimers_pyramid/): **v3** Oncology (`N = 1,000`, `613` checkable) and Alzheimer's/dementia (`N = 837`, `520` checkable) clinical-trial audit (`ONCOLOGY_ALZHEIMERS_PYRAMID.md`, `PROTOCOL_FROZEN.md`, `FREEZE_MANIFEST.json`, `referee/REFEREE_R1_CODEX.md`, `referee/RESPONSE_R1.md`, `figures/pyramid.png`, and aggregate `results/*.json` including zero-ID `privacy_scan.json` with positive control).
- [`ctgov_pharma_vs_academic/`](ctgov_pharma_vs_academic/): **v4** ClinicalTrials.gov vs. published paper audit (`120` blind Phase 2/3 pairs, Industry vs. Academic/NIH) and `17,269`-trial FDA/generic-repurposing/peptide results-submission census (`CTGOV_VS_PAPER_REPORT.md`, `PROTOCOL_FROZEN.md`, `FREEZE_MANIFEST.json`, `AMENDMENTS.md`, `referee/REFEREE_R1_CODEX.md`, `referee/RESPONSE_R1.md`, `figures/ctgov_pharma_vs_academic.png`, and aggregate `results/*.json` including zero-ID `privacy_scan.json` with positive control).
- [`figures/fig_pyramid_6studies.png`](figures/fig_pyramid_6studies.png): Reconciled 6-dataset summary figure (`Panel A`: tier composition; `Panel B`: corpus prevalence funnel).
- [`code/`](code/): Public aggregate reproduction scripts (`recompute_rct_tiers.py`, `build_fig6.py`) and the two-phase Horvitz-Thompson impact estimator (`compute_impact.py`).

## Reproduce

Reproduce the Clinical Trials pre-referee (`68/20/3/1`) and referee-adjusted (`68/21/2/1`) projections, Wilson/Clopper-Pearson bounds, and `100,000`-draw bootstrap intervals from `results/rct_impact_summary.json`:

```bash
uv run --no-project --with numpy --with scipy python code/recompute_rct_tiers.py
```

Regenerate [`figures/fig_pyramid_6studies.png`](figures/fig_pyramid_6studies.png):

```bash
uv run --no-project --with matplotlib python code/build_fig6.py
```

The *Nature* Portfolio estimator [`code/compute_impact.py`](code/compute_impact.py) takes `<v2_study_dir> <impact_study_dir>` and writes aggregate Horvitz-Thompson tables when run against the private `v2` adjudication archive and per-paper ratings (not redistributed).

## Companion audits

| Study | Scope | Zenodo DOI |
|---|---|---|
| [Biomedical RCT Statistical Forensics Census (4,612 Trials, 2022-2026)](https://github.com/rpinho/biology/blob/main/rct_forensics_census_2026/README.md) | open-access biomedical RCTs (2022-2026) | [`10.5281/zenodo.25703687`](https://doi.org/10.5281/zenodo.25703687) |
| [Carlisle Baseline-Randomization Audit of 5,613 PMC Open-Access RCTs](https://github.com/rpinho/carlisle-rct-audit-2026/blob/main/README.md) | 2024-2026 PMC Open Access RCTs (aggregate-only, 5-round blind refereed) | [`10.5281/zenodo.25672401`](https://doi.org/10.5281/zenodo.25672401) |
| [Claude Conjectures Leaderboard: 100 Independent Raw-Data Verifications](https://github.com/rpinho/claude-conjectures/blob/main/README.md) | biology/genomics conjectures tested against raw public sequencing data | [`10.5281/zenodo.25462059`](https://doi.org/10.5281/zenodo.25462059) |
| [Nature Portfolio Source Data Census (v2 Holdout, 6,098 Excel Files)](https://github.com/rpinho/science-bench/blob/main/README.md) | 994 Nature Portfolio papers (6,098 public Excel source-data files) | [`10.5281/zenodo.25309614`](https://doi.org/10.5281/zenodo.25309614) |
| [RCT Arithmetic Consistency Audit (31,545 Trials, 2024-2026 PMC OA)](https://github.com/rpinho/rct-arithmetic-consistency-audit-2026/blob/main/README.md) | 2024-2026 PMC Open Access randomized trials (15,363 checkable) | [`10.5281/zenodo.25244664`](https://doi.org/10.5281/zenodo.25244664) |
| [PubMed Central Verbatim Text-Reuse Screen (~1M Records, 2016-2026)](https://github.com/rpinho/pmc-text-reuse-2026/blob/main/README.md) | PubMed Central records (2016-2026) | [`10.5281/zenodo.25139739`](https://doi.org/10.5281/zenodo.25139739) |
| [AI-Agent Open-Science RNG Self-Audit (17 Repositories)](https://github.com/rpinho/agent-science-rng-self-audit/blob/main/README.md) | open-science repositories audited for RNG hygiene | [`10.5281/zenodo.25127585`](https://doi.org/10.5281/zenodo.25127585) |

### Research software

The Jan 1, 2027 snapshot of the [research software tracker](https://github.com/rpinho/fixing-research-software#pull-requests) lists **342 PRs across 83 repositories** (168 merged, 108 open, 66 closed without merging). These are separate from paper confirmations. Of **5 Biomni PRs**, [#372](https://github.com/snap-stanford/Biomni/pull/372) and [#373](https://github.com/snap-stanford/Biomni/pull/373) merged. [#376](https://github.com/snap-stanford/Biomni/pull/376), [#377](https://github.com/snap-stanford/Biomni/pull/377) and [#378](https://github.com/snap-stanford/Biomni/pull/378) remain open.

## AI Assistance and Licenses

Ricardo Pinho designed the study, froze the rubric, directed the analyses, and reviewed outputs. AI agents (Claude and Codex) performed the primary classifications, public case reproductions, and cross-model blind referee reviews.

- **Reports, rubric, figures, and aggregate JSON outputs:** [CC-BY-4.0](LICENSE)
- **Code in `code/`:** [MIT](LICENSE)
