# Tangential Meta-Science Literature, Floor-to-Ceiling Reference Frame, and Bias-Adjusted Prevalence Triangulation

*Generated from [`tangential_literature_reference.json`](./tangential_literature_reference.json) and [`triangulation_model.py`](./triangulation_model.py) (`seed = 20270101`, `100,000` Monte Carlo draws, zero external dependencies). Primary citations and `k/n` counts are verified directly against published articles and official records.*

## 1. Executive Summary: The Floor-to-Ceiling Reference Ladder

Automated forensic scans cannot directly observe the global rate of fabrication or serious error in published science. Every scanner acts like a metal detector on a beach: it catches specific surface signatures in papers that share raw data or images, misses the majority of papers whose raw data and code remain closed, and still produces some benign flags.

To bound true prevalence transparently, we anchor automated 2026 audit yields between two empirical reference layers: **observed surface indicators** (retractions and single-mode scans) and an **empirical non-reproducibility benchmark** (large-scale replication and computational-reproduction projects).

> **Important methodological label:** All ranges below for Deliberate Fabrication/Falsification (FF) and Serious/Fatal Errors are **95% Monte Carlo sensitivity intervals** (and **across-method mixture intervals**) derived from explicit bias-inversion and scaling assumptions (`100,000` draws). They quantify uncertainty under the stated model assumptions; they are **not** naive binomial confidence intervals, and their coverage for the global population of published papers has not been established.

| Tier | Quantity | Model Scenario Median | 95% Monte Carlo Sensitivity Interval | Primary Published & Web Anchors |
| :--- | :--- | :---: | :---: | :--- |
| **1. Observed Surface Indicators** | Retraction flow ratio & single-mode automated scans *(mixed units)* | **0.05% - 0.31%** | *(Observed surface range; incompatible units)* | Retraction Watch / Crossref 2025 retraction flow ratio (`0.090%`, `6,041` retractions / `6.72M` new articles, mostly older papers); `rpinho/science` Fatal (`0.053%`, `61/115,369` mixed records); `audit.science` (`0.225%`); `DUPED` (`0.306%`) |
| **2. Deliberate Fabrication / Falsification (FF)** | Intentional data fabrication, falsification, or image manipulation | **2.78%** *(scenario median; `3.30%` excl. FDA OAI, 95% sensitivity `2.09%–4.83%`)* | **1.73% - 4.17%** *(95% MC sensitivity)*<br>**0.73% - 5.49%** *(95% across-method mixture)* | Fanelli 2009 (`1.97%`, 95% CI `0.86%-4.45%`); Gopalakrishna 2022 (`8.3%` overall 3-yr researcher FF, `4.3%` fab, `4.2%` fals); Seife 2015 FDA BIMO (`~2%` of `644` site inspections classified OAI, scaled using a separate sample of `22/57` trials cited for falsification or false information); Bik 2016 Cat II+III (`2.68%`, `552/20,621`) |
| **3. Serious / Fatal Errors** | Deliberate FF **plus** major honest computational, statistical, or data-handling bugs | **7.29%** *(scenario median; `6.81%` excl. Simmons re-audit)* | **5.33% - 10.41%** *(95% MC sensitivity)*<br>**4.14% - 13.72%** *(95% across-method mixture)* | At Jack Yuan’s `scienceaudit.ai`, two AI systems flagged 5,212 of 37,642 open-access papers with data files across 48 journals. They rated 1,373 serious (3.65% of the sample). Those ratings were not individually verified by humans. Carlisle 2017 unretracted (`1.64%`, `82/5,015`); `statcheck` decision-flips (`12.88%` testable / `7.00%` floor); Simmons Tier-3 owner re-audit (`5.96%`, `6/30` of `298/1,000`) |
| **4. Empirical Non-Reproducibility Benchmark** *(illustrative ceiling)* | Combined effect of FF, honest bugs, questionable research practices, low power, publication bias, and chance | **50.3%** *(4-study Beta mixture; raw median `46.3%`; 3 direct-replication median `54.5%`)* | **23.7% - 70.0%** *(95% mixture sim)*<br>**37.1% - 63.9%** *(4-study observed range)*<br>**65% - 88.7%** *(industrial preclinical)* | Hardwicke 2018 computational repro (`37.1%`, `13/35`); Camerer 2018 (`38.1%`, `8/21`); Errington 2021 (`54.5%`, `61/112` effects); OSC 2015 (`63.9%`, `62/97`); Prinz 2011 (`~65%`); Begley & Ellis 2012 (`88.7%`, `47/53`) |

**Error vs. Fraud decomposition:** Across our 100,000 triangulated draws, implied major honest errors (Serious minus FF) have a scenario median of **4.51%** (95% MC sensitivity: **2.10% - 7.78%**), and deliberate FF accounts for an implied **37.9%** of all serious/fatal defects (**95% MC sensitivity: 21.2% - 63.8%**). Honest errors exceed deliberate FF in **85.0%** of modeled draws, though the upper sensitivity tail still allows FF to exceed half. This reconciles with Fang, Steen & Casadevall (2012, *PNAS*), who found `43.4%` fraud or suspected fraud vs `21.3%` honest error among *retracted* biomedical papers (where ascertainment skews toward misconduct because honest errors often receive errata or go uncorrected).

**Illustrative nesting note:** Non-reproducibility is an *illustrative benchmark*, not a strict mathematical upper bound: a defective paper can still report a true effect that independently replicates, and a sound paper can fail replication by chance. The 100-paper breakdown (`~3` FF, `~4` serious honest bugs, `~43` other non-reproducing, `~50` reproducing) assumes serious defects fall within the non-reproducing half; actual overlap has not been measured directly.

---

## 2. Verified Primary Reference Pillars (18 Published Sources)

### Pillar 1: Empirical Non-Reproducibility Benchmarks (Illustrative Upper Frame)

| Study | Journal (Year) | DOI | Design & Sample (`k/n`) | Non-Reproducible Rate |
| :--- | :--- | :--- | :--- | :---: |
| **Open Science Collaboration** | *Science* (2015) | [`10.1126/science.aac4716`](https://doi.org/10.1126/science.aac4716) | 100 psychology direct replications (`35/97` achieved `p < 0.05` in original direction; `39/100` subjective) | **63.9%** (`61.0%` subjective) |
| **Camerer et al.** | *Nature Human Behaviour* (2018) | [`10.1038/s41562-018-0399-z`](https://doi.org/10.1038/s41562-018-0399-z) | 21 *Nature*/*Science* social science direct replications (`13/21` replicated) | **38.1%** |
| **Errington et al. (Results)** | *eLife* (2021) | [`10.7554/eLife.71601`](https://doi.org/10.7554/eLife.71601) | 50 completed cancer biology experiments across 23 papers (`51/112` effects succeeded on >=3/5 criteria; `39/97` positive effects) | **54.5%** (`59.8%` positive effects) |
| **Errington et al. (Barriers)** | *eLife* (2021) | [`10.7554/eLife.67995`](https://doi.org/10.7554/eLife.67995) | 193 planned experiments across 53 papers (`50/193` completed; `4/193` had public numerical data for power calcs; `0/193` had complete protocols without clarification) | **74.1%** (`143/193`) not completed |
| **Begley & Ellis (Amgen)** | *Nature* Comment (2012) | [`10.1038/483531a`](https://doi.org/10.1038/483531a) | 53 landmark preclinical oncology studies (`6/53` confirmed in-house) | **88.7%** |
| **Prinz et al. (Bayer)** | *Nat Rev Drug Discov* Corresp. (2011) | [`10.1038/nrd3439-c1`](https://doi.org/10.1038/nrd3439-c1) | 67 internal target-validation projects (`~20-25%` completely in line) | **~65%** inconsistent |
| **Hardwicke et al. (Cognition)** | *R Soc Open Sci* (2018) | [`10.1098/rsos.180448`](https://doi.org/10.1098/rsos.180448) | **Computational reproduction** of 35 open-data articles, 1,324 target values (`11/35` without help; `22/35` with help; `13/35` retained >=1 unreproduced value even with help, with no clear evidence original conclusions were seriously impacted) | **68.6%** without help; **37.1%** even with help |
| **Hardwicke et al. (Psych Sci)** | *R Soc Open Sci* (2021) | [`10.1098/rsos.201494`](https://doi.org/10.1098/rsos.201494) | **Computational reproduction** of 25 Open Data Badge articles (`9/25` without help; `16/25` had >=1 major >10% numerical discrepancy initially; `10/25` remained after author contact) | **64.0%** initial major discrepancy (`40.0%` after help) |
| **Baker (Nature News Survey)** | *Nature* (2016) | [`10.1038/533452a`](https://doi.org/10.1038/533452a) | News survey of `N = 1,576` researchers (`>70%` failed to reproduce others; `>50%` failed own; `52%` significant crisis + `38%` slight) | **>70%** researcher experience |

### Pillar 2: Self-Report & Anonymous Misconduct / QRP Surveys

Anonymous surveys measure **researcher-level** prevalence (not paper-level). Social desirability pushes direct self-admissions downward, while converting researcher-level prevalence to paper-level prevalence requires explicit scaling assumptions (productivity, coauthorship, and fraction of affected papers).

| Study | Journal (Year) | DOI | Sample | Self-Admitted FF | QRP / Other Metric |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Fanelli** | *PLOS ONE* (2009) | [`10.1371/journal.pone.0005738`](https://doi.org/10.1371/journal.pone.0005738) | Meta-analysis of 21 surveys (18 quantitative; 7 contributing to FF pool) | **1.97%** (95% CI `0.86%-4.45%`) | **Up to 33.7%** self-admitted questionable research practices; **14.12%** observed colleagues |
| **Gopalakrishna et al.** | *PLOS ONE* (2022) | [`10.1371/journal.pone.0263023`](https://doi.org/10.1371/journal.pone.0263023) | `N = 6,813` Dutch academics (NSRI, 3-yr, randomized response) | **8.3%** overall FF (95% CI `6.2%-10.3%`; `4.3%` fab, `4.2%` fals; **10.4%** life/med) | **51.3%** frequent questionable research practices |
| **John, Loewenstein & Prelec** | *Psychol Sci* (2012) | [`10.1177/0956797611430953`](https://doi.org/10.1177/0956797611430953) | `N = 2,155` US psychologists (Bayesian Truth Serum) | **0.6%** control / **1.7%** BTS (**~9%** geometric-mean est.) | questionable research practices widespread (prevailing norms) |
| **Martinson, Anderson & de Vries** | *Nature* (2005) | [`10.1038/435737a`](https://doi.org/10.1038/435737a) | `N = 3,247` NIH-funded scientists (3-yr window) | **0.3%** | **33.0%** top-10 serious misbehaviors |

### Pillar 3: Error vs. Fraud Attribution & Regulatory Inspections

| Study | Journal (Year) | DOI | Scope & `k/n` | Key Attribution Finding |
| :--- | :--- | :--- | :--- | :--- |
| **Fang, Steen & Casadevall** | *PNAS* (2012) | [`10.1073/pnas.1212247109`](https://doi.org/10.1073/pnas.1212247109) | `2,047` retracted PubMed biomedical papers | **67.4%** misconduct (`43.4%` fraud or suspected fraud, `14.2%` duplicate pub, `9.8%` plagiarism) vs **21.3%** honest error |
| **Seife** | *JAMA Intern Med* (2015) | [`10.1001/jamainternmed.2014.7774`](https://doi.org/10.1001/jamainternmed.2014.7774) | FDA classified `~2%` of `644` FY2013 site inspections as OAI. The model approximates this with `14/644`. A separate search identified 57 trials with serious inspection findings (1998-2013) and 78 publications. | **`22/57` (`38.6%`)** of OAI trials involved falsification/false info; only **`3/78` (`3.8%`)** resulting publications mentioned FDA violations (**`75/78 = 96.2%`** omitted them) |
| **Bik, Casadevall & Fang** | *mBio* (2016) | [`10.1128/mBio.00809-16`](https://doi.org/10.1128/mBio.00809-16) | `20,621` visually screened biomedical papers (`782/20,621 = 3.79%`) | Cat I simple duplication **1.12%** (`230/20,621`) vs Cat II+III repositioning/alteration **2.68%** (`552/20,621`; authors noted at least half of the 3.8%, ~1.9%, suggested deliberate manipulation) |

### Pillar 4: Quantifying the Closed-Data Blind Spot

| Study | Journal (Year) | DOI | Scope & `k/n` | Auditable Share vs. Blind Spot |
| :--- | :--- | :--- | :--- | :--- |
| **Serghiou et al.** | *PLOS Biology* (2021) | [`10.1371/journal.pbio.3001107`](https://doi.org/10.1371/journal.pbio.3001107) | `2,751,420` PMC OA articles (1959-2020) | Data-sharing statements detected in **8.86%** (`243,783 / 2,751,420`); code-sharing statements in **1.21%** (`33,405 / 2,751,420`) |
| **Gabelica, Bojcic & Puljak** | *J Clin Epidemiol* (2022) | [`10.1016/j.jclinepi.2022.05.019`](https://doi.org/10.1016/j.jclinepi.2022.05.019) | `1,792` BioMed Central OA papers promising data "upon request" | Only **6.86%** (`123 / 1,792`) actually supplied requested data; **93.14%** (`1,669 / 1,792`) did not respond or declined |

---

## 3. Capture-Recapture Analysis of Scanner Blind Spots (Dec 2026 RNG Wave)

Comparing two independent automated scanners targeting the **same** narrow defect class (seeded pseudo-random number generator fingerprints) illustrates that single-scanner recall is well below 100%:

- **Blacklight (`n1`):** `500` unique paper DOIs (implied recall `39.1%`, implied single-scanner miss `60.9%`)
- **Metascience Observatory (`n2`):** `564` live published papers (implied recall `44.1%`, implied single-scanner miss `55.9%`)
- **Overlap (`m2`):** `220` papers caught by both
- **Observed Union:** `844` unique papers
- **Lincoln-Petersen estimate:** `1,281.8` papers
- **Bias-corrected Chapman estimate (`N_hat`):** **`1,279.8`** (`SE = 50.1`; **95% log-Chao CI: `1,192.1 - 1,389.7`**; 95% normal CI: `1,181.6 - 1,378.1`)
- **Implied missed by BOTH scanners combined:** **`435.8` papers (`34.1%`)** under independent capture

**Methodological caveat:** This estimate assumes a closed population, comparable scanner eligibility, and approximate capture independence. Because Blacklight (`~1M` data deposits) and Metascience Observatory (`~9.49M` PMC articles) have different coverage and verification pipelines, dependence and absolute recall remain unidentified: positive capture heterogeneity (easy-to-find papers caught by both) can bias `N_hat` downward, whereas non-shared corpus coverage can bias `N_hat` upward.

---

## 4. Generative Multi-Bias Inversion Model & What We Cannot Detect

Starting with the `scienceaudit.ai` AI ratings (`1,373 / 37,642 = 3.65%` serious in a 48-journal open-access sample with data files), we explicitly model the **conditional open-data observation process** and then project across open and closed literature using a Transparency Paradox odds ratio (`100,000` Monte Carlo draws):

```text
Flag_Rate_open      = P(Defect | open) * Sensitivity + (1 - P(Defect | open)) * FP_clean
odds(Defect | closed) = odds(Defect | open) / OR_open
P(Defect_all)       = P(open) * P(Defect | open) + (1 - P(open)) * P(Defect | closed)
```

Using evidence-informed and analyst-specified sensitivity priors (`P(open) ~ Tri(7%, 14%, 25%)`, `Sensitivity ~ Tri(35%, 55%, 80%)`, `FP_clean ~ Tri(0.1%, 0.3%, 0.8%)`, `OR_open ~ Tri(0.40, 0.75, 1.15)`):

- **Serious source-data defects (open-data papers only, inverted from the `scienceaudit.ai` AI rating of `3.65%`):** **`5.80%`** (95% MC sensitivity: `4.28% - 8.37%`)
- **Serious source-data defects (all literature, Transparency Paradox adjusted):** **`7.31%`** (95% MC sensitivity: `4.74% - 12.02%`)
- **Inverse screening coverage under equal prevalence (`1 / [P(open) * Sensitivity]`):** **`11.9x`** (95% MC sensitivity: `7.0x - 22.3x`)
- **Selection-adjusted true-defect multiplier (`P(Defect_all) / [P(open) * P(Defect | open) * Sensitivity]`):** **`14.9x`** (95% MC sensitivity: `8.0x - 31.0x`)

The open-data adjustment enters one of four **serious-error** inputs. The separate **deliberate fraud** estimate uses surveys, FDA inspections and Bik’s image study. The model assumes serious errors include all deliberate fabrication or falsification, so it raises any lower total to that draw’s fraud estimate. The remaining share gives the modeled honest bugs. The Carlisle input assumes baseline anomalies reflect serious errors, adjusts for missed cases and caps the result at 30%. The Simmons input is capped at 35%.

The [script](./triangulation_model.py) reproduces the [scenario summaries](./triangulation_results.json), including sensitivity to excluding the FDA input or our Simmons re-audit. The scanner overlap intervals are analytic.

### Six Structural Biases & Unobservable Blind Spots
1. **Closed-data blind spot:** Only `8.86%` of PMC OA articles contained detected data-sharing statements and `1.21%` code-sharing statements (Serghiou 2021); only `6.86%` supplied data upon request (Gabelica 2022).
2. **Transparency paradox (selection bias):** Authors who voluntarily share raw data and code may have lower fabrication rates than closed-data authors (our prior centers `OR_open` at `0.75`, spanning `0.40` to `1.15` to allow null or slightly reversed selection).
3. **Single-mode detector ceiling:** Even on open data, a single automated scanner can miss `~56% - 61%` of its own target class (with `~34%` missed by two scanners combined under independent capture) and misses all other defect classes (cleanly fabricated tables, wet-lab protocol deviations, misidentified cell lines).
4. **Retraction ascertainment & disclosure bias:** Annual retractions (`0.090%` flow ratio in 2025: `6,041` / `6.72M`, `~1 in 1,100`) mostly target older papers and skew toward misconduct over honest errors, while `75/78 (96.2%)` of publications from FDA OAI trials never disclosed the FDA findings (Seife 2015).
5. **False positives & benign conventions:** Automated flags include rounding conventions, benign table formatting, and minor typos that do not alter substantive claims (modeled via an assumed clean-paper `FP_clean` range of `0.1%-0.8%`).
6. **Intent unobservability:** Statistical, arithmetic, or image anomalies prompt a check. They do not establish intent. Separating deliberate FF from honest bugs requires triangulating surveys, regulatory inspections, and intent-stratified forensics.

---

## 5. Reproducibility

To reproduce all numbers in [`triangulation_results.json`](./triangulation_results.json):

```bash
python3 triangulation_model.py
```
