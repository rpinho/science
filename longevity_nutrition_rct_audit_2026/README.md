# Longevity, Supplements, Nutrition, Diet & Exercise RCT Audit (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25776271.svg)](https://doi.org/10.5281/zenodo.25776271)

This open-science audit screened 4,650 distinct DOI-bearing PMC open-access articles (2018-2026) and 3,006 unique ClinicalTrials.gov v2 records across longevity, supplements, nutrition, diet, and exercise randomized controlled trials. The verified set contains **1 Level-3 finding** (a discrepancy affecting a registered primary outcome component that reverses nominal statistical significance under the stated test) and **9 Level-2 findings** (secondary, subgroup, or baseline reporting discrepancies, or interval/count/percentage inconsistencies that do not overturn a primary trial conclusion). Verification concerns internal consistency of the published summaries; individual participant data were unavailable, and no misconduct is inferred.

## Level-3 primary outcome component

In the [PERIOD study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10916465/) (*Women's Health*, 2024; DOI `10.1177/17455057241234524`), Table 2 reports verbal rating scale (VRS) severity after treatment as 1.3 (SD 0.6) for 34 probiotic participants and 1.1 (SD 0.7) for 33 placebo participants, with printed p = 0.03. Footnote `a` identifies an independent t-test; footnote `b` applies to within-group changes in a separate row. While the Abstract states there was no significant difference in quality of life scores between groups, the Results state that the placebo group showed significantly lower VRS scores than the probiotic group. [NCT04119011](https://clinicaltrials.gov/study/NCT04119011) lists this day-two post-treatment VRS score among the primary measures.

Under an independent t-test (with two-sided testing supported by the sample-size section), the Student and Welch p-values from the printed summaries are **0.213282** and **0.214481**. Assuming one integer grade from 0 through 3 per participant, ordinary sample SD, and nearest-tenth rounding, 42 distinct pairs of arm summaries reproduce the printed means and SDs; none reproduce p = 0.03 under an independent t-test (minimum two-sided t-test p = **0.089479**; minimum one-sided t-test p = **0.044739**). Alternative explanations that cannot be ruled out without raw data include an unstated nonparametric Mann-Whitney test (used in Table 4; 17 of 567 compatible integer distribution pairs yield Mann-Whitney p near 0.03 without continuity correction), a mislabeled test column (the stated t-test also does not match printed post-treatment p-values for Pain, Physical health, or Mental health), or a typographical error in a printed summary value. In addition, Table 4 sums to 34 placebo participants (12 + 22) rather than 33, its pooled probiotic VRS change is at most 0.41 versus at least 0.45 implied by Table 2's printed 0.5, and it prints p = 0.03 for VRS change among NSAID users by Mann-Whitney. This finding concerns the reported VRS severity comparison only; its cause remains unknown.

## Summary card

![Longevity, Supplements, Nutrition, Diet & Exercise RCT Audit Card](figures/longevity_nutrition_rct_audit_card_v1.png)

## Reading the files

- [Verified findings](results/verified_findings.json) contains one record per paper, including all retained discrepancies in that paper. Table and row indices are zero-based. Rows include header rows and duplicate spanned cells for clarity. Quoted text preserves words and numerals with XML whitespace collapsed.
- [Scan summary](results/scan_summary.json) provides the denominators. [Corpus](results/corpus.json) lists screened IDs and search domains. [Screening index](results/screening_index.json) gives raw flags. A flag can represent a shared p-value, repeated summary or unsuitable test. Only selected flags received detailed review. No prevalence estimate follows from these counts.
- [Registry assessments](results/registry_assessment.json) cover the twelve matches in eight trials. [Disclosed changes](results/disclosed_changes.json) preserves the two published amendments. Both revised outcomes match current registry records. No verified published-versus-registry primary p-value reversal emerged. Current v2 records alone cannot establish a protocol's original version.
- The raw sources are complete article byte slices from PMC EFetch responses and unmodified single-study v2 responses. Original source wording is preserved. PubMed links and Crossref metadata yielded no relevant notices for retained records. PubPeer required an interactive challenge. All unavailable counts remain null.
- The parent repository's allowlist excludes many local data files. Keep the results and raw_sources directories with the code for offline verification.

## Reproduce

Run the standalone verifier with Python 3.10 or newer. It requires only the standard library, the two results manifests and the archived sources. It checks identifiers, file hashes, text, row values, authors and calculations. It does not refresh integrity status.

```sh
python3 code/reproduce_all.py
```

To rerun the pipeline from the lane directory with the parent DOI list available, use the following commands. The first command defaults to the saved PubMed ID samples. Use the optional `--refresh` flag to repeat search-based selection. The on-disk cache preserves downloaded responses, so a fresh directory is needed for a completely new retrieval. Source changes may require renewed manual adjudication.

```sh
python3 code/harvest_and_scan.py
python3 code/audit_ctgov.py
python3 code/check_integrity.py
python3 code/assemble.py
python3 code/reproduce_all.py
```

The collector uses PubMed randomized controlled trial indexing, a publication-date window of 2018–2026, PMC open-access filtering and title or abstract matching. The sample includes secondary analyses of randomized cohorts. Search topics can overlap and manual peer-review and intervention confirmation covered only selected papers. The registry discovery cohort requires randomized interventional design, completion in 2018–2026, a topical intervention name or title, and posted primary results. Every extracted NCT number was also queried regardless of date or posting status. Four returned HTTP 404. All HTTP calls use a 30-second timeout.

The optional `code/statistics_checks.py` compares the numerical routines against SciPy with a fixed seed. The main scripts and offline verifier require no third-party packages.
