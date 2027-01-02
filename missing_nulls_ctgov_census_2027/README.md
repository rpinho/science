# Second Wave: Missing Nulls & Silent Clinical Trial Non-Publication Census (2018-2023)

A reproducible full census of **5,019 completed interventional Phase 2/3 and Phase 3 clinical trials** (`CompletionDate` 2018-01-01 to 2023-12-31, enrollment `N >= 100`, **5,519,316 recorded enrolled participants**) pulled directly from the official **ClinicalTrials.gov REST API v2** on `2027-01-02`, cross-linked against **NCBI PubMed E-utilities** and **Europe PMC**, and audited by a blind independent cross-lab referee (`GPT-6.3 Astra`) on a seeded random sample of 30 raw-silent trials.

![ClinicalTrials.gov v2 + PubMed Full Census (2018-2023)](figures/missing_nulls_ctgov_census_v1.png)

## Headline Findings

Every trial in this census completed at least **3.0 years** (3.0 to 9.0 years) before the `2027-01-02` pull date.

| Metric | Count / N | Rate (%) | Exact 95% CI |
|---|---:|---:|---:|
| **Posted results on ClinicalTrials.gov (`hasResults`)** | 2,873 / 5,019 | **57.24%** | 55.86% - 58.62% |
| **Linked PubMed / Europe PMC publication** | 3,548 / 5,019 | **70.69%** | 69.41% - 71.95% |
| **Both CT.gov results AND linked publication** | 2,269 / 5,019 | **45.21%** | 43.82% - 46.60% |
| **Raw completely silent** (neither CT.gov results nor linked pub) | 867 / 5,019 | **17.27%** | 16.24% - 18.35% |
| **Recall-calibrated silent (peer-reviewed, 8/30 missed)** | ~636 / 5,019 | **12.67%** | 9.59% - 15.12% |
| **Strict lower bound (incl. 2 EU registry + 1 ambiguous, 11/30)** | ~549 / 5,019 | **10.94%** | 7.82% - 13.73% |

- **Enrolled participants in raw-silent trials:** `460,880` summed recorded enrollment (`456,770` restricted to `4,978` trials with `ACTUAL` enrollment; `17.18%` raw-silent).
- **The 44.5-percentage-point registry chasm (immune to publication-linkage recall error):** Industry sponsors posted ClinicalTrials.gov results for **73.43%** (`2,344 / 3,192`) of trials, compared with **28.95%** (`529 / 1,827`) for Academic / NIH / Other sponsors (Kaplan-Meier log-rank `chi2 = 847.42`, `p = 2.64e-186`; anchored to primary completion date: `chi2 = 911.54`, `p = 3.04e-200`).
- **Why Academic trials go silent nearly twice as often:** Both groups achieve virtually identical linked publication rates (**70.49%** Industry vs **71.05%** Academic/NIH/Other). Because Academic sponsors rarely post results to ClinicalTrials.gov when a manuscript is never published, their raw silence rate is **23.21%** (95% CI `21.29%` - `25.21%`) vs **13.88%** (95% CI `12.70%` - `15.13%`) for Industry.
- **Not a recent-cohort lag:** Silence is flat across every completion year from 2018 through 2023 (`2018`: `17.55%`, `2019`: `14.62%`, `2020`: `18.57%`, `2021`: `18.11%`, `2022`: `17.41%`, `2023`: `17.36%`). Phase 2/3 trials (`n = 512`) are **28.71%** raw-silent, nearly double Phase 3 (`15.98%`, `n = 4,507`).

## Stratification by Sponsor Type

| Sponsor Group | Trials | Enrolled | CT.gov Results (95% CI) | Linked Pub (95% CI) | Raw Silent (95% CI) |
|---|---:|---:|---:|---:|---:|
| **Industry** | 3,192 | 2,840,376 | **73.43%** (71.86-74.96%) | **70.49%** (68.87-72.07%) | **13.88%** (12.70-15.13%) |
| **Academic / NIH / Other** | 1,827 | 2,678,940 | **28.95%** (26.88-31.09%) | **71.05%** (68.91-73.12%) | **23.21%** (21.29-25.21%) |
| *Subgroup: Academic / Hospital (`OTHER`)* | 1,581 | 2,307,771 | 26.12% (23.97-28.36%) | 71.09% (68.79-73.32%) | 23.53% (21.46-25.70%) |
| *Subgroup: NIH / Gov (`NIH`/`FED`/`OTHER_GOV`)* | 145 | 161,898 | 34.48% (26.79-42.82%) | 61.38% (52.94-69.34%) | 28.28% (21.12-36.35%) |
| *Subgroup: Cooperative Network (`NETWORK`)* | 101 | 209,271 | 65.35% (55.23-74.54%) | 84.16% (75.56-90.66%) | 10.89% (5.56-18.65%) |

## Stratification by Primary Disease Area

Mutually exclusive primary classification from CT.gov MeSH ancestors, MeSH terms, and condition strings (order-independent multi-label sensitivity also stored in `data/census_analysis_summary.json`):

| Primary Disease Area | Trials | CT.gov Results | Linked Pub | Raw Silent (95% CI) |
|---|---:|---:|---:|---:|
| **Other / Multi-System** | 1,038 | 45.09% | 55.97% | **28.03%** (25.32-30.87%) |
| **Infectious Diseases** | 1,053 | 50.24% | 69.52% | **20.51%** (18.11-23.08%) |
| **Metabolic / Endocrine** | 369 | 58.54% | 70.19% | **17.07%** (13.38-21.31%) |
| **Cardiovascular** | 416 | 54.33% | 78.12% | **12.74%** (9.69-16.33%) |
| **Oncology** | 1,031 | 58.00% | 80.02% | **12.12%** (10.19-14.27%) |
| **Psychiatry / Neurology** | 547 | 73.13% | 71.30% | **11.15%** (8.64-14.09%) |
| **Immune / Resp. / Derm.** | 565 | 77.17% | 77.17% | **10.27%** (7.89-13.07%) |

## Time-to-Reporting Survival Curves (Kaplan-Meier)

| Endpoint | Group | Median (mo) | 12 mo | 24 mo | 36 mo | 60 mo | Log-Rank (Ind vs Acad) |
|---|---|---:|---:|---:|---:|---:|---|
| **CT.gov Results** | Industry | 17.9 | 26.4% | 57.6% | 66.9% | 73.0% | `chi2 = 847.42`, `p = 2.6e-186` |
| **CT.gov Results** | Academic / NIH / Other | Not reached | 12.3% | 22.5% | 26.0% | 28.6% | |
| **Any Public Report** | Industry | 13.5 | 40.5% | 70.5% | 80.1% | 85.6% | `chi2 = 41.55`, `p = 1.1e-10` |
| **Any Public Report** | Academic / NIH / Other | 14.8 | 44.0% | 61.9% | 70.0% | 75.7% | |

## Blind Cross-Lab Recall Calibration & Referee Stress-Test

An independent cross-lab referee (`GPT-6.3 Astra`, high reasoning effort, read-only) audited the full codebase, reproduced all 161 Clopper-Pearson intervals and Kaplan-Meier curves, and adjudicated a seeded random sample of `30` raw-silent trials (`seed = 20270102`) across PubMed, Europe PMC full-text, Crossref, and external verification (`referee/gpt63_referee_report.md`):

- **6/30 (20.0%)** had confirmed primary peer-reviewed results publications inside the automated candidate dossier (missed by CT.gov and PubMed `[si]/[tiab]` because the NCT appeared only in full text or non-MEDLINE journals: `KetECT`, Cairo indomethacin, `KCSG ST13-10`, `MeCOVID`, ipragliflozin Phase 3, `Flu-M` pediatric).
- **+2/30** (`NCT03173391` PMID `35551294`, `NCT04318015` PMID `35139097`) had confirmed peer-reviewed primary papers found by independent referee verification outside the automated candidate dossier, bringing confirmed missed peer-reviewed papers to **8/30 (26.67%, exact 95% CI 12.28%-45.89%)**.
- **+2/30** (`NCT03661489`, `NCT04898387`) had public results posted on the EU Clinical Trials Register (`EudraCT`), and **1/30** (`NCT03787069`) was ambiguous (`11/30 = 36.67%` upper sensitivity bound).
- **Propagated uncertainty (100,000 Beta-posterior draws):** Combining the raw silent rate (`17.27%`) with the `8/30` missed-publication rate yields a **recall-calibrated silent rate of 12.67% (95% CI 9.59% - 15.12%; ~636 trials)**, and a strict floor of **10.94% (95% CI 7.82% - 13.73%; ~549 trials)** when crediting EU registry disclosures and ambiguous matches.

## Explicit Caveats & Limitations

1. **No FDAAA 801 noncompliance claim:** ClinicalTrials.gov silence does not establish statutory noncompliance under FDAAA 801, which applies only to US-jurisdiction Applicable Clinical Trials (ACTs) and anchors deadlines to primary completion date with statutory extensions.
2. **No outcome-direction claim:** Non-publication in registry or bibliographic databases cannot by itself prove that a silent trial had null or unfavorable outcomes without independent outcome ascertainment.
3. **Linkage recall & protocol noise:** Automated NCT linkage misses papers that omit the NCT from title/abstract/DataBank fields (calibrated above via the 30-trial audit) and can occasionally link protocols or secondary reviews (excluding detected protocol-only titles raises raw silence slightly from `17.27%` to `17.89%`).
4. **Enrollment counts:** `460,880` (`456,770` actual-only) is summed recorded enrollment across raw-silent trials, not verified unique individual participants.

## Reproducibility & Verification

All scripts run with zero external dependencies beyond the Python 3 standard library and pass identically under `python3 -O` (`ast.Assert == 0`):

```bash
python3 -O scripts/fetch_ctgov_census.py
python3 -O scripts/enrich_pubmed_crossref.py
python3 -O scripts/analyze_census.py
python3 -O scripts/recall_calibration_30.py
python3 -O scripts/validate_pipeline.py
python3 -O scripts/render_figure.py
```

### Repository Structure

- `scripts/fetch_ctgov_census.py`: ClinicalTrials.gov REST API v2 full census fetcher (`N = 5,019`).
- `scripts/enrich_pubmed_crossref.py`: NCBI PubMed E-utilities (`esearch`, `efetch`, `esummary`) + Europe PMC enrichment.
- `scripts/analyze_census.py`: Exact Clopper-Pearson 95% CIs, stratifications, Kaplan-Meier survival curves, log-rank tests, and 100k Beta-posterior recall calibration.
- `scripts/recall_calibration_30.py`: Seeded 30-trial silent-pool recall audit across PubMed, Europe PMC full text, and Crossref.
- `scripts/validate_pipeline.py`: `ast.Assert == 0` gate, exact Clopper-Pearson verification, synthetic injection-recovery + null calibration, and dataset integrity checks.
- `scripts/render_figure.py`: Self-contained HTML/SVG -> 2x Retina Chrome -> 256-color indexed PNG (`figures/missing_nulls_ctgov_census_v1.png`).
- `data/`: Raw and enriched JSONL census, manifests, `census_analysis_summary.json`, `km_survival_curves.csv`, `recall_calibration_30.json`, and `validation_report.json`.
- `referee/gpt63_referee_report.md`: Unedited blind cross-lab referee audit and 30-trial adjudication.
