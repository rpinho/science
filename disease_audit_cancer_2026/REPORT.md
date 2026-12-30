# 2024-2026 Cancer & Oncology Publication Error Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25773994.svg)](https://doi.org/10.5281/zenodo.25773994)

**Zenodo Archive:** [10.5281/zenodo.25773994](https://doi.org/10.5281/zenodo.25773994) (Concept DOI: `10.5281/zenodo.25773993`)

**Deterministic full-text JATS XML census of 3,903 open-access oncology articles across 16 elite journals (2024-2026).**

- **Corpus scanned:** 3,905 PMC Open Access oncology articles retrieved via EuropePMC (`2024-01-01` to `2026-12-31`), of which **3,903 (99.95%)** returned complete full-text JATS XML bodies via NCBI E-utilities (`efetch.fcgi`).
- **Verified errors:** **12 papers** with mathematically or statistically impossible published numbers (**0 false positives**).
- **Prior-art status:** **12 of 12 (100%)** had **0 PubPeer comments** (verified live via PubPeer v3 API with positive control `10.1016/s0140-6736(20)31180-6` = 34 comments) and **0 Crossref correction/retraction updates** at audit time.
- **Cross-lab blind refereeing:** Independently audited directly against raw JATS XMLs by **Claude Opus 5.6** (`results/referee_opus56.md`) and **GPT-6.3 Astra** (`results/referee_gpt63astra.md`). Both referees confirmed **12/12 genuine errors**, **0 false positives**, and issued **VERDICT: ACCEPT**.
- **Important scope note:** None of the 12 errors implies research misconduct, fabricated patient-level data, or reversal of a study's primary conclusion (**Level 3 = 0**, **Level 2 = 1**, **Level 1 = 11**).

---

## 1. Corpus Breakdown (3,903 Parsed Full-Text JATS XMLs)

| Journal | Articles Parsed (2024-2026 OA) | Verified Error Papers |
|---|---:|---:|
| *Journal of Clinical Oncology* | 245+ | **5** |
| *Nature Medicine* | 206+ | **4** |
| *Annals of Oncology* | 9+ | **1** |
| *Science Advances* | 418+ | **1** |
| *eLife* | 145+ | **1** |
| *Nature*, *Lancet*, *Lancet Oncology*, *BMJ*, *JAMA*, *JAMA Oncology*, *Cell*, *Cancer Cell*, *PNAS*, *PLOS Medicine*, *Nature Cancer* | remaining of 3,903 | **0** |
| **Total** | **3,903** | **12** |

*(Exact per-article scan manifest of all 3,905 PMCIDs is archived in `results/scanned_manifest_v2.json` and `results/scanned_manifest_remaining.json`.)*

---

## 2. All 12 Verified Findings (Reconciled After Cross-Lab Refereeing)

| ID | Journal (Year) | PMCID / DOI | Cites | Error Category | Values as Printed (Primary XML) | Independent Arithmetic Proof | PubPeer / Crossref | Adjudicated Level |
|---|---|---|---:|---|---|---|---:|---|
| **CANCER-01** | *J Clin Oncol* (2024) | `PMC11404760` / `10.1200/JCO.23.02771` | 41 | 4 impossible 95% CIs + Abstract/Results HR contradiction + Table A2 denominator error | Abstract: 70-mo progression rate `94% (95% CI, 84 to 89)`; `hazard ratio, 0.12; 95% CI, 0.14 to 1.13; P = .03`; 70-mo OS `92% (95% CI, 82 to 89)`. Results: 70-mo TTBP `59% (95% CI, 66 to 76)`; `HR, 0.10 [95% CI, 0.01 to 0.96]; P = .046`. Appendix Table A2 (Consolidation, High Risk `n = 62`): VGPR `11 (12%)`. | All four point estimates (`94%`, `0.12`, `92%`, `59%`) sit strictly outside their own 95% CIs. Abstract HR (`0.12`, CI spans 1.0 yet `P = .03`) contradicts Results (`0.10`, CI `0.01 to 0.96`, `P = .046`). `11/62 = 17.7%`, not `12%` (`11/90 = 12.2%`). Primary uMRD endpoint (`56/90 = 62%`) is unaffected. | 0 / 0 | **Level 2** |
| **CANCER-02** | *Nature Medicine* (2026) | `PMC13099413` / `10.1038/s41591-026-04277-x` | 4 | Impossible 95% CI in prose (dropped minus sign) | Results (`Par12`): `absolute difference of 0.04% (95% CI 2.3%, 2.4%)` | `+0.04%` sits strictly outside `[2.3%, 2.4%]`. Table 2 of the same paper prints the correct CI `(-2.3, 2.4)` (`P = 0.500`), confirming an isolated dropped minus sign in prose. | 0 / 0 | **Level 1** |
| **CANCER-03** | *Nature Medicine* (2024) | `PMC11333283` / `10.1038/s41591-024-03050-2` | 98 | Impossible percentage (`>100%`) in Phase III safety table | Table 3 (`IsaRd, N = 135`, Any grade Lymphopenia): `38 (280)` | `38 / 135 = 28.1%` (`28%`), not `280%`. A patient incidence proportion cannot exceed `100%`. | 0 / 0 | **Level 1** |
| **CANCER-04** | *Nature Medicine* (2024) | `PMC11405286` / `10.1038/s41591-024-03195-0` | 38 | Impossible cohort percentage (`41.1%` printed as `20%`) | Table 1 (`Discovery, n = 4,141`, Other cancer): `1,703 (20%)` | `1,703 / 4,141 = 41.1%`, not `20%`. Validation column sums suggest Colorectal may be nested inside Other; even accounting for nesting (`817 / 4,141 = 19.7%`), the printed count `1,703` is off by roughly `+886`. | 0 / 0 | **Level 1** |
| **CANCER-05** | *J Clin Oncol* (2026) | `PMC12834270` / `10.1200/JCO-25-02558` | 15 | Impossible HR 95% CI (point outside CI) | Table 2 (Model 2, AL-ISS IIIA, European/NAC Univariable): `3.51 (2.30 to 3.35)` | `3.51` strictly exceeds its upper 95% CI bound `3.35`. Model 1 in the same table prints `3.51 (2.30 to 5.35)` (`3.51^2 / 2.30 = 5.36`). | 0 / 0 | **Level 1** |
| **CANCER-06** | *eLife* (2026) | `PMC13781445` / `10.7554/eLife.94480` | 0 | Impossible HR 95% CI (point outside CI) | Table 4 (OS, Multivariate, CA125 >= 35): `1.480 (0.942-1.326)`, `P = 0.089` | `1.480` strictly exceeds its upper 95% CI bound `1.326`. Symmetric log-CI around `1.480` with lower bound `0.942` yields upper bound `2.325` and `P = 0.089`. | 0 / 0 | **Level 1** |
| **CANCER-07** | *J Clin Oncol* (2025) | `PMC12058371` / `10.1200/JCO.24.00405` | 23 | Subgroup counts exceed stated arm `n` in both arms | Table 1: Surgery (`n = 893`): Male `609 (68.1)` + Female `285 (31.9)` = `894`; Regrowth (`n = 508`): Male `349 (68.3)` + Female `162 (31.7)` = `511` | Mutually exclusive sex counts exceed stated cohort sizes in both arms (`894 > 893` and `511 > 508`; `ypN` also sums to `894`), and percentages use `894`/`511` as denominators. Table 2 totals `1,401` (`893 + 508`). | 0 / 0 | **Level 1** |
| **CANCER-08** | *J Clin Oncol* (2024) | `PMC11191044` / `10.1200/JCO.23.01386` | 27 | Table percentage arithmetic error (category sum `90.9%`) | Table 1 (`BC Event, n = 252`, Period `1987-1997`): `110 (34.5)` | `110 / 252 = 43.7%`, not `34.5%` (which matches adjacent Total column `677 / 1,964 = 34.5%`). Counts sum to `252`, but percentages sum to `40.1 + 34.5 + 16.3 = 90.9%`. | 0 / 0 | **Level 1** |
| **CANCER-09** | *Annals of Oncology* (2026) | `PMC12981536` / `10.1016/j.annonc.2025.09.140` | 23 | Table percentage error (binary gender sums to `91.0%`) | Table 1 (`EGFR, n = 1,610`, Gender): Female `980 (60.9)`, Male `630 (30.1)` | `630 / 1,610 = 39.1%`, not `30.1%`. Counts sum cleanly (`980 + 630 = 1,610`), but percentages sum to `91.0%`. | 0 / 0 | **Level 1** |
| **CANCER-10** | *Nature Medicine* (2026) | `PMC13190242` / `10.1038/s41591-026-04304-x` | 7 | Table percentage error (`22.9%` printed as `6%`, sum `84%`) | Table 1 (`Training, n = 1,031`, Immunofixation): IgA `236 (6%)` | `236 / 1,031 = 22.9%` (`23%`), not `6%`. Immunofixation percentages sum to `84%` (`1+6+70+6+1`). (Secondary `+7` count sum `1,038` equals the 7 biclonal patients and may reflect overlap.) | 0 / 0 | **Level 1** |
| **CANCER-11** | *Science Advances* (2025) | `PMC12136030` / `10.1126/sciadv.adt5708` | 4 | Dual Table 1 errors (`+50` count excess & 20-pt percentage drop) | Table 1 (KPS): Non-trial (`n = 692`) `123 + 342 + 277 = 742`; Development (`n = 1,042`) KPS >= 80 `606 (38.2%)` | `227 / 692 = 32.8%` and `55 + 227 = 282`, proving `277` is a typo for `227` (`+50`). `606 / 1,042 = 58.2%`, not `38.2%` (KPS percentages sum to `80.1%`). | 0 / 0 | **Level 1** |
| **CANCER-12** | *J Clin Oncol* (2026) | `PMC13557492` / `10.1200/JCO-25-02508` | 1 | Age subgroup count exceeds arm `n` (`+14`) | Appendix Table A2 (`mFFX, n = 168`, Age): `<70: 142 (84.5)`, `>=70: 40 (15.5)` | `142 + 40 = 182 > 168` and `40 / 168 = 23.8%`, not `15.5%`. True count is `26` (`26 / 168 = 15.5%`, corroborated by `27 + 26 = 53` in Tables A1/A3/A4). | 0 / 0 | **Level 1** |

---

## 3. Methodology & Reproducibility

1. **Corpus Selection:** EuropePMC REST search (`OPEN_ACCESS:Y AND FIRST_PDATE:[2024-01-01 TO 2026-12-31]` across 16 top oncology and general medical journals, excluding errata, retractions, editorials, letters, and comments).
2. **Deterministic Screening (`scripts/scan_v2.py`, `scripts/scan_remaining.py`):** Full-text JATS XML fetched in batches of 20 via NCBI E-utilities (`efetch.fcgi`, `timeout=30s`). Checks: (a) `statcheck` exact p-value recomputation (`t`, `F`, `r`, `chi2`, `z`), (b) impossible ratio & percentage 95% confidence intervals (point outside CI, inverted bounds, CI vs p-value contradiction), (c) true 2D `rowspan`/`colspan` JATS table grid arithmetic (`pct > 100%`, `count > N`, implied denominator `> N`, mutually exclusive sex sums), and (d) GRIM integer-mean checks.
3. **Zero-False-Positive Primary-XML Filtering:** Candidates explained by one-sided tests (`PMC12509437` TrilynX), multi-event-per-patient adverse event tables (`PMC12794700`), stacked multi-cohort sub-panels (`PMC10921349`), non-oncology topics (`PMC10957468`, `PMC12617522`, `PMC13641365`), or small-sample log-rank vs Cox Wald differences (`PMC13190293`, `PMC12094228`) were systematically excluded.
4. **Prior-Art Verification (`scripts/verify_12_findings.py`):** Live PubPeer v3 API query (validated with positive control `10.1016/s0140-6736(20)31180-6` = 34 comments) plus Crossref `update-by` and `relation` metadata check (`results/prior_art_receipts.json`).
5. **Cross-Lab Blind Refereeing:** Independent adversarial audits of all 12 XMLs by Claude Opus 5.6 (`results/referee_opus56.md`) and GPT-6.3 Astra (`results/referee_gpt63astra.md`). All referee refinements (downgrading `CANCER-02` to Level 1, adding the 4th impossible CI in `CANCER-01`, narrowing `CANCER-04` and `CANCER-10` sub-claims) are incorporated above.

---

## 4. Visual Summary

![2024-2026 Cancer & Oncology Publication Error Audit](figures/cancer_audit_2026_card_v1.png)

---

## 5. AI Disclosure & License

Automated screening, verification scripting, and independent cross-lab refereeing were performed with AI assistance (Gemini, Claude Opus 5.6, and GPT-6.3 Astra) under human direction, with every reported value deterministically verified against archived primary PMC JATS XML files. Released under **CC-BY-4.0**.
