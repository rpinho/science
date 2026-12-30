# Statistical Audit of 4,314 Open-Access Orthopedics, Dermatology & Ophthalmology Randomized Trials (2018-2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25776256.svg)](https://doi.org/10.5281/zenodo.25776256)

## Plain-English Summary

We screened **10,355 open-access PubMed Central (PMC) JATS XML records** (2018-2026) across orthopedics, back pain, osteoarthritis, dermatology, and ophthalmology, yielding **4,314 eligible randomized trial publications** (**2,925** orthopedics/back pain/osteoarthritis, **812** ophthalmology, and **577** dermatology; 2 already-audited DOIs excluded). We also retrieved **1,199 of 1,200** targeted ClinicalTrials.gov v2 registry records (**312** studies with **581** posted primary outcome measures).

Automated statistical screens flagged **125 raw discrepancies across 63 papers** (79 mean-SD t-test flips, 31 2x2 count flips, and 15 effect estimates strictly outside their own 95% CI). Strong candidates were audited directly against primary JATS XML tables and ClinicalTrials.gov v2 JSON records. Crossref and PubMed integrity checks were run on all retained papers (checked 2026-12-29); PubPeer returned HTTP 404 / browser challenge and remains unresolved.

Because the automated scanner only parses standard two-arm tables and applies conservative thresholds, these counts are **lower-bound audit findings**, not prevalence estimates. All findings below document **reporting, typographical, or arithmetic discrepancies** in published tables and text; **no misconduct is inferred**.

Across 4,314 screened publications:
- **2 unretracted papers** contain **Level-3 primary-outcome table contradictions** verifiable directly from printed numbers:
  1. An **ACL reconstruction rehabilitation RCT** (`PMC10386671`) prints `p = 0.005` to `0.024` across four post-intervention primary outcomes under an explicitly specified independent t-test, yet exact two-sided Student t-tests (`df = 18`) yield `p = 0.480` to `0.998` (non-significant under both Student and Welch tests and rounding bounds).
  2. A **total hip arthroplasty 10-year RCT follow-up** (`PMC11490515`) prints two primary periacetabular bone mineral density (BMD) zone differences (`-0.1%` and `-5.8%`) that are arithmetically impossible from its printed arm means (`-11.3` vs `+11.2` gives `+22.5%`; `-4.1` vs `+9.9` gives `+14.0%`). Even if both 3D means omitted a minus sign, Zone 4 at 10 years flips from non-significant (`p = 0.187`) to significant (`p = 0.0195` under SD).
- **6 additional unretracted papers** contain **Level-2 material statistical or reporting discrepancies** (quadriceps strength, quality-of-life SD scale mismatch, exploratory ANCOVA CI/p mismatch, and three OR/RR/MD confidence-interval or sign-direction errors).
- **Neither Level-3 finding reverses the overall clinical conclusion** of its trial when other endpoints in the same paper are considered.

![Summary Card](figures/ortho_derm_eye_rct_audit_card_v1.png)

---

## Verified Level-3 Primary-Outcome Table Contradictions

### 1. ACL Reconstruction Rehabilitation RCT (`PMC10386671`)
- **Citation:** *BMC Musculoskeletal Disorders* (2023) | DOI: `10.1186/s12891-023-06735-w` | PMID: `37516871`
- **Title:** *Therapy-based expert system on function and postural stability after anterior cruciate ligament reconstruction: a pilot study*
- **Design:** Two-arm randomized pilot trial (`n = 10` Wii rehabilitation vs `n = 10` conventional rehabilitation `CL`).
- **Finding:** Table 2 headers explicitly specify `Mean ± SD`, and Footnote **a** explicitly specifies an **independent sample t-test post-intervention**. The Abstract lists balance (MSEBT) and single-leg hop tests (SLHD, SLHT) among the main outcomes. Four post-intervention primary rows print `p < 0.025`, yet exact two-sided Student and Welch t-tests (`df = 18`) yield `p = 0.480` to `0.998`:

| Table 2 Post-Intervention Outcome (%) | Wii (`n=10`) | CL (`n=10`) | Printed `p` | Student `t` (18 df) | Student `p` | Welch `p` | Rounding min `p` |
|---|---:|---:|---:|---:|---:|---:|---:|
| MSEBT anterior reach | `134.95 ± 12.54` | `132.62 ± 19.43` | `0.005a` | `0.3186` | `0.7537` | `0.7543` | `0.7526` |
| MSEBT posteromedial reach | `134.89 ± 20.12` | `132.57 ± 20.51` | `0.012a` | `0.2554` | `0.8013` | `0.8013` | `0.8005` |
| Single-leg hop distance symmetry | `88.14 ± 9.64` | `88.13 ± 9.27` | `0. 017a` | `0.0024` | `0.9981` | `0.9981` | `0.9963` |
| Single-leg hop time symmetry | `127.05 ± 22.48` | `134.68 ± 24.75` | `0.024a` | `-0.7216` | `0.4798` | `0.4799` | `0.4791` |

- **Scope & Contrary Context:** These four detector-positive rows are non-exhaustive (in the same Table 2, posterolateral reach prints `0.042a` vs Student `p = 0.1499`, and knee flexion prints `0.023e` with a nonsignificance footnote vs Student `p = 0.1198`). Table 3 separately reports progression rates whose printed p-values align with the Abstract (note that Table 3 SLHT progression prints `0.013*` while its displayed arm summaries give Student `p = 1.43e-7`). Within-group gains and other outcomes may still favor Wii rehabilitation; the contradiction applies specifically to Table 2's post-treatment between-group claims.

### 2. Total Hip Arthroplasty 10-Year RCT Follow-Up (`PMC11490515`)
- **Citation:** *International Orthopaedics* (2024) | DOI: `10.1007/s00264-024-06289-z` | PMID: `39243289`
- **Title:** *Long-term follow-up of bone density changes in total hip arthroplasty: comparative analysis from a randomized controlled trial of a porous titanium construct shell vs. a porous coated shell*
- **Design:** 10-year follow-up of a two-arm randomized controlled trial (`n = 20` standard porous coated titanium shell vs `n = 18` 3D porous titanium acetabular implant; `NCT01319227` has no posted results). Methods specify unpaired Student t-tests.
- **Finding:** Table 2 (Primary endpoint: periacetabular BMD change %) prints two zone-specific differences and 95% CIs that cannot be obtained from the printed arm means (independent of SD vs SE or sample size):

| Table 2 Primary BMD Change (%) | Standard (`n=20`) | 3D Implant (`n=18`) | Printed Diff (95% CI) | Actual `3D - Std` | Printed `p` | Student `p`* | Welch `p`* |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zone 2, 6 years | `-11.3 ± 6.1` | `11.2 ± 6.3` | `-0.1 (-2.9 to 3.2)` | `+22.5` | `0.615` | `2.92e-13` | `3.98e-13` |
| Zone 4, 10 years | `-4.1 ± 7.3` | `9.9 ± 7.3` | `-5.8 (-13.5 to 1.9)` | `+14.0` | `0.187` | `9.37e-07` | `9.77e-07` |

\* Table 2 does not define `±` locally; p-values assume SD per the rest of the paper. If both 3D means hypothetically omitted a minus sign (`-11.2` and `-9.9`), the differences become `+0.1` and `-5.8`, and Student `p` becomes `0.961` (Zone 2) and **`0.0195`** (Zone 4, crossing `p < 0.05`).
- **Scope & Contrary Context:** These two highlighted rows are non-exhaustive (additional 10-year arithmetic discrepancies occur in Zone 1: `+15.7` vs printed `+14.9`, and Zone 3: `+20.1` vs printed `+11.5`). The combined 10-year BMD row (`-17.7%` vs `-5.7%`, printed `p < 0.001`) still favors the 3D implant, and clinical outcomes were reported as similar.

---

## Verified Level-2 Material Statistical & Reporting Discrepancies (6 Papers)

| # | PMCID | DOI | Journal (Year) | Confirmed Discrepancy & Context |
|---:|---|---|---|---|
| 1 | `PMC10334586` | `10.1097/MD.0000000000034252` | *Medicine* (2023) | Table 4 quadriceps strength at 48 h: `8.7 ± 0.8` (`n=29`) vs `8.5 ± 0.5` (`n=28`), printed `p < 0.001`, independent Student `p = 0.2646`, Welch `p = 0.2617` (rounding min `0.0714`). Repeated-measures ANOVA is also mentioned; secondary outcome. |
| 2 | `PMC12921040` | `10.1186/s12891-026-09585-4` | *BMC Musculoskelet Disord* (2026) | Table 3 quality of life (`n=39` vs `n=40`): `47.00 ± 0.22` vs `44.00 ± 0.21` (`p = 0.533`) and `44.00 ± 0.24` vs `38.00 ± 0.20` (`p = 0.265`); both give `p < 1e-66` as printed. Multiplying SDs by 100 gives `p = 0.537` and `0.231` (plausible scale mismatch). |
| 3 | `PMC13746650` | `10.2147/DDDT.S571688` | *Drug Des Devel Ther* (2026) | Table 4 exploratory day-3 NK-cell ANCOVA: `-2.44 (95% CI -7.28 to 2.41), p = 0.031` (CI includes 0, and Results prose describes a 2.44-point increase despite a lower OFA mean). Primary Table 3 outcome is consistent (`p = 0.00099`). |
| 4 | `PMC12182778` | `10.1016/j.jclinane.2025.111912` | *J Clin Anesth* (2025) | Secondary quadriceps weakness: printed `OR = 0.06` falls strictly below its printed `95% CI (0.3 to 1.1)`. At 6 h, `6/40` vs `0/40` gives Fisher `p = 0.0256`, matching printed `0.026`. |
| 5 | `PMC12287057` | `10.1001/jamanetworkopen.2025.22296` | *JAMA Netw Open* (2025) | Abstract and Results print `RR = 0.11 (95% CI 0.28-0.44)` (estimate outside CI); Table 2 prints `0.028-0.44` (confirming a missing zero in prose). Primary prescribing outcome (`0/43` vs `3/35`, Fisher `p = 0.086`) is consistent. |
| 6 | `PMC8247421` | `10.1111/aos.14588` | *Acta Ophthalmol* (2021) | DRAGON trial (`NCT01775124`): Abstract pairs `+1.6` letters with `95% CI (-2.95 to -0.20)`. Table 2 and ClinicalTrials.gov both report `-1.6` (PRN minus monthly), showing a sign-reversal presentation error in the Abstract. |

---

## Corpus Summary & Reproducibility

| Domain | Screened RCTs | PubMed RCT Type | NCT-Linked |
|---|---:|---:|---:|
| Orthopedics, back pain & osteoarthritis | 2,925 | 1,487 | 1,095 |
| Ophthalmology | 812 | 417 | 316 |
| Dermatology | 577 | 310 | 245 |
| **Total** | **4,314** | **2,214** | **1,656** |

Run `python3 code/reproduce_all.py` from this directory to verify all manifest hashes, exclusion-list integrity, XML DOM tables, corresponding author contacts, ClinicalTrials.gov v2 primary-measure counts (`581` posted primary measures across `312` studies), and recomputed statistics offline.

## Cross-Lab Blind Refereeing & AI Disclosure

This open-science audit was conducted by Ricardo Pinho with AI assistance for automated full-text JATS XML screening, statistical recomputation, and independent cross-lab blind refereeing (Anthropic Claude Opus 4.6 and OpenAI Codex GPT-6.3 Astra). Both independent blind referees verified the raw XML DOMs and recomputed statistics (`results/referee_claude_opus.md`, `results/referee_codex_astra_r2.md`).
