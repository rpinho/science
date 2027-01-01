# Tangential Meta-Science Literature, Floor-to-Ceiling Reference Frame, and Bias-Adjusted Prevalence Triangulation

*Generated from [`tangential_literature_reference.json`](./tangential_literature_reference.json) and [`triangulation_model.py`](./triangulation_model.py) (`seed = 20270101`, `100,000` Monte Carlo draws, zero external dependencies). All primary citations and `k/n` counts are verified directly against peer-reviewed publications.*

## 1. Executive Summary: The Floor-to-Ceiling Reference Ladder

Automated forensic scans cannot directly observe the global rate of fraud or serious error in published science. Every scanner acts like a metal detector on a beach: it catches specific surface signatures in papers that share raw data or images, misses the 80% to 99% of papers whose raw data and code remain closed, and still produces some benign flags.

To bound true prevalence rigorously, we anchor automated 2026 audit yields between two independent peer-reviewed boundaries: an **observable surface floor** (retractions and single-mode scans) and an **empirical non-reproducibility ceiling** (large-scale direct replication projects).

> **Important methodological label:** All confidence ranges below for Deliberate Fraud and Serious/Fatal Errors are **sensitivity-adjusted 95% credibility / prediction intervals** derived from explicit Monte Carlo bias-inversion models (`100,000` draws). They are **not** naive binomial sampling CIs.

| Tier | Quantity | Central Estimate | 95% Sensitivity-Adjusted Interval | Primary Peer-Reviewed Anchors |
| :--- | :--- | :---: | :---: | :--- |
| **1. Hard Floor** | Observed surface detections & administrative retractions | **0.05% - 0.30%** | *(Observed lower bound)* | Crossref 2025 retractions (`0.25%`, `16,775 / 6.72M`); `rpinho/science` Fatal (`0.053%`); `audit.science` (`0.225%`); `DUPED` (`0.306%`) |
| **2. Deliberate Fraud (FFP)** | Fabrication, falsification, or intentional manipulation | **3.35%** *(consensus)* | **2.46% - 4.46%** *(95% CrI)*<br>**1.63% - 5.44%** *(95% domain PI)* | Fanelli 2009 (`1.97%` self-report); FDA BIMO OAI (`2.17%`, `14/644`); Bik 2016 Cat II+III (`2.68%`, `552/20,621`); Gopalakrishna 2022 (`4.2%-8.3%` researcher 3-yr) |
| **3. Serious / Fatal Errors** | Deliberate fraud **plus** major honest computational, statistical, or data-handling bugs | **7.29%** *(consensus)* | **5.34% - 10.40%** *(95% CrI)*<br>**4.15% - 13.70%** *(95% domain PI)* | `scienceaudit.ai` serious (`3.65%`, `1,373/37,642`); Carlisle 2017/2021 (`1.64%` pub / `8.17%` submitted); `statcheck` decision-flips (`12.88%` testable / `7.0%` floor); Simmons Tier-3 (`5.96%`) |
| **4. Hard Ceiling** | Empirical non-reproducibility (Fraud + Honest Bugs + QRPs + Low Power + Chance) | **50.4%** *(4-study median)* | **37.1% - 63.9%** *(academic)*<br>**65% - 88.7%** *(industrial)* | Hardwicke 2018 (`37.1%`, `13/35`); Camerer 2018 (`38.1%`, `8/21`); Errington 2021 (`54.5%`, `61/112`); OSC 2015 (`63.9%`, `62/97`); Prinz 2011 (`65%`); Begley & Ellis 2012 (`88.7%`, `47/53`) |

**Error vs. Fraud decomposition:** Across our 100,000 triangulated draws, deliberate fraud accounts for an implied **45.7%** of all serious/fatal defects (**95% CrI: 28.8% - 70.1%**), meaning major honest errors (coding bugs, mislabeled columns, statistical/arithmetic mistakes) are at least as common as deliberate fabrication. This reconciles cleanly with Fang, Steen & Casadevall (2012, *PNAS*), who found `43.4%` fraud vs `21.3%` honest error among *retracted* papers (where ascertainment is skewed toward misconduct because honest errors often receive errata or go uncorrected).

---

## 2. Verified Primary Peer-Reviewed Reference Pillars

### Pillar 1: Empirical Non-Reproducibility Ceilings (Upper Reference Frame)

Non-reproducibility is a strict empirical ceiling on the sum of fraud, honest error, questionable research practices (QRPs), underpowered designs, publication bias, and chance.

| Study | Journal (Year) | DOI | Design & Sample (`k/n`) | Non-Reproducible Rate |
| :--- | :--- | :--- | :--- | :---: |
| **Open Science Collaboration** | *Science* (2015) | [`10.1126/science.aac4716`](https://doi.org/10.1126/science.aac4716) | 100 psychology studies (`35/97` achieved `p < 0.05`; `39/100` subjective) | **63.9%** (`61.0%` subjective) |
| **Camerer et al.** | *Nature Human Behaviour* (2018) | [`10.1038/s41562-018-0399-z`](https://doi.org/10.1038/s41562-018-0399-z) | 21 *Nature*/*Science* social science experiments (`13/21` replicated) | **38.1%** |
| **Errington et al. (Results)** | *eLife* (2021) | [`10.7554/eLife.71601`](https://doi.org/10.7554/eLife.71601) | 50 completed cancer biology experiments across 23 papers (`51/112` effects succeeded on >=3/5 criteria; `39/97` positive effects) | **54.5%** (`59.8%` positive effects) |
| **Errington et al. (Barriers)** | *eLife* (2021) | [`10.7554/eLife.67995`](https://doi.org/10.7554/eLife.67995) | 193 planned experiments across 53 papers (`50/193` completed; `4/193` had public data; `0/193` had complete protocols) | **74.1%** unattemptable / incomplete |
| **Begley & Ellis (Amgen)** | *Nature* (2012) | [`10.1038/483531a`](https://doi.org/10.1038/483531a) | 53 landmark preclinical oncology studies (`6/53` confirmed in-house) | **88.7%** |
| **Prinz et al. (Bayer)** | *Nat Rev Drug Discov* (2011) | [`10.1038/nrd3439-c1`](https://doi.org/10.1038/nrd3439-c1) | 67 internal target-validation projects (`~20-25%` completely in line) | **~65%** inconsistent |
| **Hardwicke et al. (Cognition)** | *R Soc Open Sci* (2018) | [`10.1098/rsos.180448`](https://doi.org/10.1098/rsos.180448) | 35 open-data articles, 1,324 target values (`11/35` reproduced without help; `22/35` with help; `13/35` failed even with help) | **68.6%** without help; **37.1%** even with help |
| **Hardwicke et al. (Psych Sci)** | *R Soc Open Sci* (2021) | [`10.1098/rsos.201494`](https://doi.org/10.1098/rsos.201494) | 25 Open Data Badge articles (`9/25` reproduced without help; `16/25` had >=1 major >10% numerical discrepancy) | **64.0%** major discrepancy without help |
| **Baker (Nature Survey)** | *Nature* (2016) | [`10.1038/533452a`](https://doi.org/10.1038/533452a) | Survey of `N = 1,576` researchers (`>70%` failed to reproduce others; `>50%` failed own; `52%` significant crisis + `38%` slight) | **>70%** researcher experience |

### Pillar 2: Self-Report & Anonymous Misconduct / QRP Surveys

Anonymous surveys measure **researcher-level** prevalence (not paper-level). Social desirability pushes direct self-admissions downward, making them conservative lower anchors for FFP.

| Study | Journal (Year) | DOI | Sample | Self-Admitted FFP | QRP / Other Metric |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Fanelli** | *PLOS ONE* (2009) | [`10.1371/journal.pone.0005738`](https://doi.org/10.1371/journal.pone.0005738) | Meta-analysis of 21 surveys (18 quantitative) | **1.97%** | **33.7%** self-admitted QRPs; **14.12%** observed colleagues |
| **Gopalakrishna et al.** | *PLOS ONE* (2022) | [`10.1371/journal.pone.0263023`](https://doi.org/10.1371/journal.pone.0263023) | `N = 6,813` Dutch academics (NSRI, 3-yr, randomized response) | **8.3%** overall (`4.3%` fab, `4.2%` fals; **10.4%** life/med) | **51.3%** frequent QRPs |
| **John, Loewenstein & Prelec** | *Psychol Sci* (2012) | [`10.1177/0956797611430953`](https://doi.org/10.1177/0956797611430953) | `N = 2,155` US psychologists (Bayesian Truth Serum) | **0.6%** control / **1.7%** BTS (**9.4%** geometric-mean est.) | QRPs widespread (prevailing norms) |
| **Martinson, Anderson & de Vries** | *Nature* (2005) | [`10.1038/435737a`](https://doi.org/10.1038/435737a) | `N = 3,247` NIH-funded scientists (3-yr window) | **0.3%** | **33.0%** top-10 serious misbehaviors |

### Pillar 3: Error vs. Fraud Attribution & Regulatory Inspections

| Study | Journal (Year) | DOI | Scope & `k/n` | Key Attribution Finding |
| :--- | :--- | :--- | :--- | :--- |
| **Fang, Steen & Casadevall** | *PNAS* (2012) | [`10.1073/pnas.1212247109`](https://doi.org/10.1073/pnas.1212247109) | `2,047` retracted PubMed biomedical papers | **67.4%** misconduct (`43.4%` fraud/suspected fraud, `14.2%` duplicate pub, `9.8%` plagiarism) vs **21.3%** honest error |
| **Seife** | *JAMA Intern Med* (2015) | [`10.1001/jamainternmed.2014.7774`](https://doi.org/10.1001/jamainternmed.2014.7774) | FDA BIMO inspections (`14/644 = 2.17%` OAI in FY2013; 57 OAI trials -> 78 papers) | **~2.2%** OAI site rate; only **3/78 (3.8%)** resulting papers ever mentioned the FDA violations |
| **Bik, Casadevall & Fang** | *mBio* (2016) | [`10.1128/mBio.00809-16`](https://doi.org/10.1128/mBio.00809-16) | `20,621` visually screened biomedical papers (`782/20,621 = 3.79%`) | Cat I simple duplication **1.12%** (`230/20,621`, often honest error) vs Cat II+III repositioning/alteration **2.68%** (`552/20,621`, more likely deliberate) |

### Pillar 4: Quantifying the Closed-Data Blind Spot

| Study | Journal (Year) | DOI | Scope & `k/n` | Auditable Share vs. Blind Spot |
| :--- | :--- | :--- | :--- | :--- |
| **Serghiou et al.** | *PLOS Biology* (2021) | [`10.1371/journal.pbio.3001107`](https://doi.org/10.1371/journal.pbio.3001107) | `2,751,420` PMC OA articles (1959-2020) | Data sharing **8.86%** (`243,783 / 2,751,420`); code sharing **1.21%** (`33,405 / 2,751,420`) -> **~91% data blind spot, ~99% code blind spot** |
| **Gabelica, Bojcic & Puljak** | *J Clin Epidemiol* (2022) | [`10.1016/j.jclinepi.2022.05.019`](https://doi.org/10.1016/j.jclinepi.2022.05.019) | `1,792` BioMed Central OA papers promising data "upon request" | Only **6.86%** (`123 / 1,792`) actually shared data; **93.14%** (`1,669 / 1,792`) did not respond or declined |

---

## 3. Capture-Recapture Proof of Scanner Blind Spots (Dec 2026 RNG Wave)

Even when two independent automated scanners inspect the **same** narrow defect class (seeded pseudo-random number generator fingerprints), neither catches everything:

- **Blacklight (`n1`):** `500` unique paper DOIs
- **Metascience Observatory (`n2`):** `564` live published papers
- **Overlap (`m2`):** `220` papers caught by both
- **Observed Union:** `844` unique papers
- **Lincoln-Petersen estimate:** `1,281.8` papers
- **Bias-corrected Chapman estimate (`N_hat`):** **`1,279.8`** (`SE = 50.1`; **95% log-Chao CI: `1,192.1 - 1,389.7`**; 95% normal CI: `1,181.6 - 1,378.1`)
- **Implied single-scanner recall:** `39.1%` (Blacklight) and `44.1%` (Observatory)
- **Missed by BOTH scanners combined:** **`435.8` papers (`34.1%`)** of the detectable seeded-PRNG universe!

Because easy-to-detect papers are positively correlated across scanners (capture heterogeneity), `1,280` is a conservative **lower bound** on the true seeded-PRNG universe.

---

## 4. Generative Multi-Bias Inversion Model & What We Cannot Detect

We explicitly model the generative process linking true defect prevalence to observed automated flags:

```text
Observed_Flag_Rate = P(True_Defect) * P(Auditable_Data_Shared) * P(Detector_Sensitivity)
                   + (1 - P(True_Defect)) * P(False_Positive)
```

Inverting this equation across `100,000` Monte Carlo draws using empirical priors (`P(Open) ~ Triangular(7%, 14%, 25%)`, `P(Sensitivity | Open) ~ Triangular(35%, 55%, 80%)`, `P(FP) ~ Triangular(0.1%, 0.3%, 0.8%)`, and Transparency Paradox odds ratio `OR_open ~ Triangular(0.40, 0.75, 1.15)`):

- **Serious source-data defects (open-data papers only, inverted from `scienceaudit.ai` `3.65%`):** **`5.80%`** (95% CrI: `4.28% - 8.37%`)
- **Serious source-data defects (all literature, adjusted for Transparency Paradox):** **`7.31%`** (95% CrI: `4.74% - 12.02%`)
- **Whole-corpus blind-spot multiplier (`1 / [P(Open) * P(Sensitivity)]`):** **`11.9x`** (95% CrI: `7.0x - 22.3x`)

### Six Structural Biases & Unobservable Blind Spots
1. **Closed-data blind spot:** `80% - 99%` of papers never release raw spreadsheets or analysis code (Serghiou 2021; Gabelica 2022; Errington 2021).
2. **Transparency paradox (selection bias):** Authors who voluntarily share raw data and code may have *lower* rates of deliberate fabrication than authors who refuse to share (`OR_open <= 1`), pushing true closed-data prevalence upward.
3. **Single-mode detector ceiling:** Even on open data, a single automated scanner misses `~34% - 60%` of its own target class (proven by our RNG capture-recapture) and misses all other defect classes (e.g., clean-looking fabricated numbers, wet-lab protocol deviations, misidentified cell lines).
4. **Retraction ascertainment bias:** Formal retractions (`0.25%`) capture only a tiny fraction of confirmed misconduct (Seife 2015 showed `96%` of FDA OAI trials went unmentioned in peer-reviewed papers) and disproportionately target fraud over honest errors.
5. **False positives & benign conventions:** Automated flags include rounding conventions, benign table formatting, and minor typos that do not alter substantive claims (accounted for via `P(FP)` and severity filters).
6. **Intent unobservability:** Statistical, arithmetic, or image anomalies establish *defect*, not *mens rea*. Separating deliberate fraud from honest bugs requires triangulation across self-report surveys, on-site regulatory audits, and intent-stratified forensics.

---

## 5. Reproducibility

To reproduce all numbers in [`triangulation_results.json`](./triangulation_results.json):

```bash
python3 triangulation_model.py
```
