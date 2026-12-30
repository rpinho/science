# 2024-2026 Brain and Mental Health Publication Integrity Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25773998.svg)](https://doi.org/10.5281/zenodo.25773998)

Deterministic arithmetic and statistical consistency audit of **3,362** Open Access PubMed Central (PMC) JATS XML clinical trials and top-journal papers (2024-2026) across Alzheimer's disease, dementia, Parkinson's disease, major depressive disorder, antidepressants, and anxiety.

- **Corpus:** 3,362 full-body PMC Open Access JATS XML articles (0 parse errors; 2,200 clinical-trial/RCT stratum + 1,162 unique top-journal stratum), fetched via EuropePMC metadata discovery and NCBI E-utilities batch `efetch` with SHA-256 receipts (`raw_sources/manifest.jsonl`).
- **Headline finding:** **13** verified 2026 articles (2 published online in late 2025 with 2026 print/issue dates) contain mathematically impossible or internally contradictory printed statistics across all four deterministic check families, with **0 retractions** and **0 publisher corrections** in Crossref, and **12/13** having **0 PubPeer comments** (1/13, `10.1186/s12871-026-03839-3`, independently has 6 PubPeer comments).
- **Clinical nuance:** Across all 13 verified papers, the authors' main clinical conclusions survive once underlying tables or likely transcription errors are reconciled. The errors nonetheless demonstrate that basic arithmetic impossibilities (inverted 95% confidence intervals in abstracts, point estimates outside their own confidence intervals, baseline sex counts exceeding group sizes, and rating-scale means incompatible with stated sample sizes) routinely clear peer review and copy-editing uncorrected.

---

## Methods and Zero-False-Positive Pipeline

1. **Deterministic Python Checks (`scripts/02_audit_engine.py`):**
   - **Test-statistic vs. p-value consistency (`STATCHECK`):** Exact `scipy.stats` recomputation over full rounding and truncation intervals on both test statistics and non-integer degrees of freedom (`t`, `F`, `chi2`, `r`).
   - **OR / HR / 95% CI consistency (`OR_CI`):** Checks for point estimates strictly outside their own 95% CI, inverted bounds (`lower > upper`), and negative odds-ratio bounds.
   - **Mutually-exclusive table counts and percentages (`TABLE_SUM`):** Full HTML/JATS `colspan`/`rowspan` expansion, checking `Male + Female > N` and exact `Fraction`-based `T2` count-percentage impossibilities (impossible for any integer denominator `N' <= N`).
   - **GRIM integer-scale mean feasibility (`GRIM`):** Exact `Fraction` check on integer-valued cognitive and depression rating scales (`MMSE`, `MoCA`, `PHQ-9`, `HAM-D`, `MADRS`, `GAD-7`, `BDI`, `GDS`, `UPDRS`).

2. **Strict Artifact Elimination (`scripts/02c_inspect_xml_context.py`):**
   - Eliminated comma-separated thousands parsing (`N = 15,598`, `95% CI: 8.2-34,223`), weighted decimal sample sizes (`n = 492.69`), TriNetX obfuscated counts (`PMC13774404`), explicitly footnoted missingness (`PMC13445903`, `PMC13099634` Table 2), follow-up attrition (`PMC13419868`), potential Italian age/education-adjusted MMSE (`PMC13818068`), unstated baseline missingness (`PMC13191380`), and papers with existing publisher corrections (`PMC13099419`).

3. **External Verification (`scripts/03_verify_external.py`):**
   - Live Crossref REST API (`api.crossref.org/works/{doi}`) check for retractions, corrections, and citation counts.
   - Live PubPeer v3 POST API (`pubpeer.com/v3/publications`) check for existing post-publication commentary (`results/external_verification.json`).

4. **Independent Cross-Lab Blind Refereeing (`referee/`):**
   - Every retained case was independently audited against the raw gzipped JATS XML files by two adversarial blind referees from distinct labs: **Claude Opus 5.6** (`referee/opus_referee.md`, `referee/opus_referee_r2.md`) and **GPT-6.3 Astra** (`referee/codex_referee.md`, `referee/codex_referee_r2.md`).
   - Round 1 refereeing caught one false-significance overclaim (`PMC13009181`, where Table 2 prints `F = 3.240, p = 0.026` under 5-dataset multiple imputation while the Results text prints `F(2, 162) = 2.162, p = 0.026`), which was immediately withdrawn from the verified set (`results/withdrawn_candidates.json`), and tightened wording on `BR-01` through `BR-03`, `BR-06`, `BR-10`, `BR-12`, and `BR-13`.

---

## Verified Summary Table (13 Papers)

| ID | Category | Journal (Year) | DOI | Printed Error | Recomputed / Verified Finding | Conclusion Survives? | Crossref / PubPeer |
|---|---|---|---|---|---|---|---|
| **BR-01** | `STATCHECK_MISMATCH` | *Molecular Psychiatry* (2026) | `10.1038/s41380-025-03382-6` | `t(69) = 9.693, p = 0.490`; `t(47) = -2.2827, p = 0.001` | Exact `p = 1.66e-14` (likely typo for `0.693`, `p = 0.491`) and `p = 0.0270` (27x printed `0.001`). | Yes | Uncorrected / 0 PP |
| **BR-02** | `STATCHECK_MISMATCH` | *Child Adolesc Psychiatry Ment Health* (2026) | `10.1186/s13034-026-01098-1` | `F(1, 74) = 0.22, p = .002` | Exact `p = 0.6404` (`[0.6329, 0.6442]`). Table 3 corroborates `p = 0.002, d = 0.58` (probable dropped leading digit: `F = 10.22` gives `p = 0.0020`). | Yes | Uncorrected / 0 PP |
| **BR-03** | `STATCHECK_MISMATCH` | *Women's Health* (2026) | `10.1177/17455057261499422` | `F(1, 41.89) = 2.30, p = 0.011` | Exact `p = 0.1369` (matches preceding non-significant main effect `p = 0.137`). Table 3 corroborates interaction `t = 2.67, p = 0.011`. | Yes | Uncorrected / 0 PP |
| **BR-04** | `OR_CI` | *Alzheimer's & Dementia* (2026) | `10.1002/alz.71590` | `HR = 1.01, 95% CI = 0.53-0.92, p = 0.99` | Point estimate `1.01` lies outside `[0.53, 0.92]`; CI excludes `1.00` despite `p = 0.99` (likely typo `0.92` for `1.92`). | Yes | Uncorrected / 0 PP |
| **BR-05** | `OR_CI` | *Alzheimer's & Dementia* (2026) | `10.1002/alz.71618` | `renal failure (aHR 1.38, 95% CI 1.52 to 1.73)` | Point estimate `1.38 < 1.52` (copy-pasted from preceding diabetes CI; primary cohort Giang et al. `10.1002/alz.12251` Table 3 gives `1.08-1.78`). | Yes | Uncorrected / 0 PP |
| **BR-06** | `OR_CI` | *BMC Psychiatry* (2026) | `10.1186/s12888-026-08425-y` | `OR = 1.003, 95% CI: 0.001-0.004` (text & Table 7); `OR = 0.81, 95% CI: -0.385 to -0.024` (text) | Point `1.003` >250x above CI; negative CI for iron OR in text (Table 7 prints iron CI `0.68-0.98`). Unexponentiated log-odds CIs. | Yes | Uncorrected / 0 PP |
| **BR-07** | `OR_CI` | *British Journal of Psychiatry* (2026) | `10.1192/bjp.2025.127` | Abstract: `aOR 0.97, 95% CI 1.91-1.04` | Inverted 95% CI (`1.91 > 1.04`) excluding `0.97`. Three conflicting lower bounds across paper: Abstract `1.91`, Results `0.96`, Table 3 `0.91`. | Yes | Uncorrected / 0 PP |
| **BR-08** | `TABLE_SUM` | *JAMA Network Open* (2026) | `10.1001/jamanetworkopen.2025.57241` | Table 1 (`n = 178`): `Male 64 (36.0%)`, `Female 114 (69.0%)` | Mutually exclusive shares sum to `105.0%`; exact `114/178 = 64.04%` (`64.0%`, not `69.0%`). Counts exhaust `n = 178`. | Yes | Uncorrected / 0 PP |
| **BR-09** | `TABLE_SUM` | *Psycho-Oncology* (2026) | `10.1002/pon.70420` | Table 1 (`EUC N = 23`): `Male 9 (39.1%)`, `Female 23 (60.9%)` | `9 + 23 = 32 > 23` (`60.9%` implies 14 females). Total column `21 + 24 = 45 != 46`; error propagated into text (`73.9% = 34/46`). | Yes | Uncorrected / 0 PP |
| **BR-10** | `TABLE_SUM` | *Journal of Thoracic Disease* (2026) | `10.21037/jtd-2026-1612` | Table 1 (`n = 91` per arm): `21 + 79 = 100` and `28 + 72 = 100` | Every categorical row sums to `100` per arm (pre-dropout `N = 200`), contradicting `n = 91` column headers. | Yes | Uncorrected / 0 PP |
| **BR-11** | `TABLE_SUM` | *J Clin Hypertens* (2026) | `10.1111/jch.70329` | Table 1 (`Group I n = 25`): `Female 17 (65%)`, `Male 9 (35%)` | `17 + 9 = 26 > 25` (hand dominance also sums to `26`); total across 3 arms is `76` (28 males), contradicting text `N = 75` (27 males). | Yes | Uncorrected / 0 PP |
| **BR-12** | `GRIM` | *BMC Anesthesiology* (2026) | `10.1186/s12871-026-03839-3` | Table 1: `C (n = 27) MMSE = 25.003 ± 1.697`; `ES (n = 26) MMSE = 25.41 ± 1.693` | Both arms fail GRIM under unadjusted integer MMSE (`25.003` requires `n >= 286` rounding / `n >= 251` truncation; `25.41 * 26 = 660.66`). | Yes | Uncorrected / 6 PP |
| **BR-13** | `GRIM` | *BMC Psychiatry* (2026) | `10.1186/s12888-026-07903-7` | Table 1-2: `Probiotic (n = 19) BDI = 43.13`; `Placebo (n = 21) BDI = 40.31`; IL-17F `26.60 -> 40.05` called a "decrease" | Both baseline BDI means are incompatible with complete-case integer scoring at `n = 19` and `n = 21`; IL-17F direction statement is unequivocally inverted. | Yes | Uncorrected / 0 PP |

---

## Top 3 Concrete Examples

1. **BR-04 (*Alzheimer's & Dementia*, 2026, `10.1002/alz.71590`)**: In a joint Cox model of omega-3 (EPA) and dementia progression (AgeCoDe/MAPT cohorts), the paper prints `HR = 1.01, 95% CI = 0.53-0.92, p = 0.99`. The point estimate `1.01` lies completely outside its own 95% CI `[0.53, 0.92]`, and the printed CI excludes `1.00` (implying a statistically significant protective effect) directly contradicting `p = 0.99`.
2. **BR-07 (*The British Journal of Psychiatry*, 2026, `10.1192/bjp.2025.127`)**: In the Abstract of a 2,048,542-patient NHS England primary-care depression and anxiety cohort, the primary matched therapy outcome prints an inverted 95% confidence interval `adjusted odds ratio 0.97, 95% CI 1.91-1.04` (`1.91 > 1.04`, excluding `0.97`). Across the paper, three different lower bounds appear for the same estimate (`1.91` in the Abstract, `0.96` in Results, and `0.91` in Table 3).
3. **BR-08 (*JAMA Network Open*, 2026, `10.1001/jamanetworkopen.2025.57241`)**: In Table 1 of a 570-participant Oxford randomized controlled trial preventing PTSD and major depressive disorder in paramedic recruits, the standard-practice control arm (`n = 178`) lists `Male 64 (36.0%)` and `Female 114 (69.0%)`, summing to `105.0%` (`114/178 = 64.04%`, not `69.0%`).

---

## Reproducibility

```bash
python3 scripts/01_fetch_pmc.py
python3 scripts/02_audit_engine.py
python3 scripts/03_verify_external.py results/finalist_meta.json
python3 scripts/04_build_verified_bundle.py
python3 scripts/05_make_card.py
```

## AI Disclosure

Deterministic screening, JATS XML parsing, Crossref/PubPeer verification, and figure generation were implemented in Python with AI assistance. All 13 retained cases were independently verified against the raw PubMed Central JATS XML files by two blind adversarial AI referees from distinct labs (Anthropic Claude Opus 5.6 and OpenAI GPT-6.3 Astra), whose verbatim Round 1 and Round 2 reports are archived in `referee/`.
