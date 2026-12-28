# Does Homelessness Spending Reduce Homelessness? A Two-Track Empirical Audit of US Panel Data (2007-2025) and Randomized Controlled Trials

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25722760.svg)](https://doi.org/10.5281/zenodo.25722760)

**Author:** Ricardo Pinho, PhD (ORCID: `0009-0006-2744-2599`)  
**DOI:** `10.5281/zenodo.25722760` (`https://doi.org/10.5281/zenodo.25722760`)  
**Status:** Empirical Audit (Open Data, Reproducible Code; 3-Model Court: `ACCEPT_WITH_CAVEATS` by `GPT-6.3 Astra` & `Claude Fable 5.2`)  
**Disclosure:** Data extraction, econometric code, visualization, and adversarial refereeing were assisted by frontier AI models under human supervision; all numerical outputs were computed directly from official public datasets and verified against primary peer-reviewed publications.

![Homelessness Interventions & Spending Effectiveness Audit](assets/homelessness_interventions_audit_v1_pal256.png)

---

## Executive Summary

Empirical debates over homelessness policy often diverge because two distinct findings are simultaneously supported by official public data and peer-reviewed trials:

1. **Individual-level causal evidence (RCTs) shows that permanent housing subsidies substantially increase housing stability, while generating partial rather than full cost offsets.** Across five flagship randomized controlled trials (`6,037` randomized units: `3,755` individuals and `2,282` families across Canada and the United States), Permanent Supportive Housing (PSH) and long-term rent vouchers markedly outperform usual care across three distinct housing metrics: time stably housed (**71% vs 29%** over 24 months in At Home/Chez Soi High Need), housing placement (**86% vs 36%** in Santa Clara Project Welcome Home), and conditional housing retention among living housed participants (**86%** at Year 1, **81%** at Year 2, **77%** at Year 3 in the Denver SIB RCT). In At Home/Chez Soi and Denver SIB, reductions in shelters, emergency medical services, and/or jail days offset roughly **46% to 69%** of gross program costs, leaving a modest positive net public cost (`Can$41.73-$56.08` per additional day stably housed; `+$6,200` over 3 years in HUD-VASH; `+9%` total cost over 37 months in the HUD Family Options Study).
2. **Macro-level observational evidence (HUD 2007-2025) shows that aggregate US homelessness rebounded to record highs even as permanent housing bed inventory more than doubled.** Using official HUD AHAR state-level national totals (`2007-2025`), year-round PSH beds expanded **+116.4%** (`188,636` to `408,167`) and Rapid Re-Housing (RRH) beds expanded **+708.7%** since 2013 (`19,847` to `160,505`). Yet total Point-in-Time (PIT) homelessness reached an all-time record of **771,480** in 2024, followed by **745,652** in 2025, with unsheltered homelessness at **266,320** (`+53.7%` above its 2015 trough of `173,268`).

**Core Findings and Identification Boundaries:**
- **Naive cross-sectional correlations are heavily confounded, and Two-Way Fixed Effects (TWFE) finds no detectable aggregate reduction from marginal bed expansion:** Across `408` US Continuums of Care (`6,937` complete non-2021 CoC-years, 2007-2025), naive cross-sectional OLS produces large positive coefficients on both PSH (`+0.123`, `p = 1.3e-8`) and Emergency Shelter (`+0.676`, `p = 5.9e-97`). Absorbing CoC and Year Fixed Effects reduces the contemporaneous PSH coefficient to a statistical null (`+0.022`, `p = 0.258`; lagged PSH on unsheltered `-0.015`, `p = 0.736`), while ES remains mechanically positive for overall counts (`+0.261`, `p = 1.3e-13`, because HUD counts shelter residents as homeless) with no detectable association with unsheltered counts (`lagged beta = -0.001`, `95% CI: -0.093 to +0.090`, `p = 0.977`).
- **State-level federal CoC spending exhibits a positive association even in TWFE, though formal 1-year reverse-causality tests are inconclusive:** Across 50 states + DC (`2013-2024`, `N = 561`), naive OLS of homelessness per 10,000 on federal CoC spending per capita (`USAspending CFDA 14.267`) gives `+0.582` (`p = 0.00021`). In State+Year FE controlling for 2-BR Fair Market Rent, PSH, and RRH, the coefficient drops to `+0.208` (`p = 0.029`) and weakens further to `+0.147` (`p = 0.083`) when Census HVS rental vacancy is added (`2015-2024`, `N = 459`). One-year lagged homelessness does not positively predict next-year federal CoC obligations (`p = 0.428`) or CoC PSH bed growth (`p = 0.890`), and shows a small negative association with next-year ES bed growth (`-0.046`, `p = 0.026`). Thus, while formula-based and reactive policy endogeneity remain highly plausible confounders, TWFE cannot identify the causal macro effect of spending.
- **Veteran vs. Non-Veteran Descriptive Contrast (2009-2025):** Official HUD totals show veteran homelessness fell **-55.7%** from `73,367` (2009) to `32,495` (2025). Between 2011 and 2025, veteran homelessness fell **-50.4%** (`-46.8%` unsheltered) while non-veteran homelessness rose **+27.7%** (`+22.7%` unsheltered). In 2025, dedicated veteran PSH beds stood at `113,934` (`3.51` beds per currently homeless veteran) versus `294,233` non-veteran PSH beds (`0.41` beds per non-veteran homeless person). Because there is no exogenous assignment, inflow is unmeasured, the ratio denominator is the outcome itself, HIC veteran-bed reporting began in 2017 (after most of the decline), and the total US living veteran population also contracted over this period, this divergence is presented strictly as a descriptive contrast rather than an identified natural experiment.
- **Public Program Accountability (California State Auditor Report `2023-102.1`, April 2024):** California allocated nearly **$24 billion** over five fiscal years (`FY 2018-19` to `FY 2022-23`) across more than 30 homelessness and housing programs administered by 9 state agencies without consistent ongoing cost-outcome tracking. Only **2 of 5** audited major programs (Homekey, averaging `$144,000/unit` across 8 audited Round 1 projects vs `$380,000-$570,000` for new California affordable construction, and the CalWORKs Housing Support Program) had sufficient data to be assessed as likely cost-effective. Statewide HDIS placement records (`FY 2019-20` through March 2023; note placements can count the same person multiple times) showed **86%** of unsheltered placements (`274,817`) entered interim housing (96% emergency shelter, which the Auditor describes as a critical service partly reflecting permanent housing scarcity), where **13%** of exits reached permanent housing (`31%` returned unsheltered), versus **84%** permanent housing exits among the **14%** (`46,363`) placed into permanent housing programs.

---

## Track 1: Macro Panel Econometrics (Official Public Data, 2007-2025)

### 1.1 Data Provenance and Sample Construction

All raw datasets were downloaded directly from official US federal and state portals and archived in `raw_sources/`:

| Dataset | Source | Coverage | Key Variables & Caveats |
| :--- | :--- | :--- | :--- |
| HUD PIT Counts (CoC & State) | `huduser.gov` (`2007-2025-PIT-Counts-by-CoC.xlsb`, `2007-2025-PIT-Counts-by-State.xlsb`) | 413 CoCs (408 in 50 states + DC, including multistate `MO-604a`; 382 active in 2025); 51 state jurisdictions, 2007-2025 | Overall, Sheltered, Unsheltered, Chronic, Veteran counts. Official national & state panels use HUD State workbooks to eliminate multistate splits and CoC merger dropouts |
| HUD HIC Inventory (CoC & State) | `huduser.gov` (`2007-2025-HIC-Counts-by-CoC.xlsx`, `2007-2025-HIC-Counts-by-State.xlsx`) | 485 CoCs; 51 state jurisdictions, 2007-2025 | Year-round ES, TH, RRH (2013+), PSH, Dedicated Veteran PSH (2017+) beds |
| Federal Homelessness Obligations | `api.usaspending.gov` (CFDA `14.267`, `14.231`, `64.033`) | 50 states + DC, FY2008-FY2025 (`14.267` consistent FY2013-FY2025) | Federal obligations by place of performance; measures federal CoC/ESG/SSVF grants only, excluding state, local, and philanthropic budgets |
| HUD Fair Market Rents (FMR) | `huduser.gov` (`FMR_2Bed_1983_2027.csv`) | County/subdivision FMRs aggregated to state 75th percentile, 2007-2025 | 2-bedroom gross rent benchmark (40th percentile in most areas, 50th percentile in select historical areas) |
| Census Population & Vacancy | `census.gov` (`NST-EST2024`, `NST-EST2020`, `st-est00int`, HVS `tab1_state05_2026_rvr.xlsx`) | 50 states + DC, 2007-2024 (Pop), 2015-2025 (HVS quarterly mean) | Annual resident population; annual mean of quarterly state rental vacancy rates (%) |
| California State Auditor Report | `auditor.ca.gov` (`2023-102.1.pdf`, April 2024) | California statewide (`FY 2018-19` to `FY 2022-23`) | State homelessness and housing funding, 5-program evaluation, HDIS exit destinations |

**Methodological Safeguards:**
- **2021 Pandemic PIT Exclusion:** In January 2021, HUD allowed CoCs to waive unsheltered counts due to COVID-19, artificially lowering recorded national unsheltered homelessness from `226,080` (2020) to `54,504` (2021) before rebounding to `233,832` (2022). All 2021 PIT outcome values are masked to `NaN` *prior* to calendar-year lag and first-difference construction, ensuring zero 2021 contamination in 2022 lagged levels or 2023 lagged first-differences. All lags require strictly consecutive calendar years (`year_t - year_{t-1} == 1`).
- **Functional Form Note:** Variables with zero observations (unsheltered counts, bed inventories, per-capita obligations) use `log1p(x)` rather than `log(x)`; estimated coefficients are therefore approximate log-log elasticities for large `x` rather than exact constant elasticities near zero.
- **CoC-Level HIC Merger & Multistate Harmonization Caveat (Court Condition):** While all national totals and State-level regressions use HUD's official State workbooks (eliminating CoC merger dropouts and multistate splits), the CoC-level regression panel joins CoC PIT to CoC HIC on raw CoC codes without a historical CoC-merger crosswalk (leaving 69 early-year merged HIC codes unmatched in 2007 and `MO-604a` unmatched against `MO-604` in HIC outside 2016). Independent Red-team re-estimation harmonizing Kansas City (`N = 6,954` vs `6,937`) yielded an identical contemporaneous PSH estimate (`+0.0222`, `p = 0.259`), though residual historical CoC-merger measurement error could plausibly attenuate CoC-level PSH elasticities toward zero.

### 1.2 Official HUD National Time Series (2007-2025, from HUD State Workbooks)

| Year | Overall Homeless | Sheltered | Unsheltered | Chronic Indiv. | Veterans | ES Beds | PSH Beds | RRH Beds | Dedicated Vet PSH |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2007 | 647,258 | 391,401 | 255,857 | 119,813 | 60,988 | 211,451 | 188,636 | N/A | N/A |
| 2009 | 630,227 | 403,308 | 226,919 | 107,212 | 73,367 | 214,425 | 219,381 | N/A | N/A |
| 2011 | 623,788 | 392,316 | 231,472 | 103,522 | 65,455 | 225,840 | 267,106 | N/A | N/A |
| 2013 | 590,364 | 394,698 | 195,666 | 86,289 | 55,619 | 238,708 | 284,298 | 19,847 | N/A |
| 2016 | 549,928 | 373,571 | 176,357 | 77,486 | 39,471 | 264,629 | 340,906 | 75,686 | N/A |
| 2017 | 550,996 | 360,867 | 190,129 | 86,705 | 40,020 | 277,537 | 353,800 | 93,718 | 100,652 |
| 2020 | 580,466 | 354,386 | 226,080 | 110,528 | 37,252 | 301,589 | 373,030 | 122,815 | 105,841 |
| 2022 | 582,462 | 348,630 | 233,832 | 127,768 | 33,129 | 329,675 | 387,305 | 149,866 | 109,143 |
| 2023 | 653,104 | 396,494 | 256,610 | 143,105 | 35,574 | 358,435 | 395,986 | 144,765 | 110,794 |
| 2024 | 771,480 | 497,256 | 274,224 | 152,585 | 32,882 | 421,973 | 397,241 | 146,652 | 109,891 |
| 2025 | 745,652 | 479,332 | 266,320 | 155,750 | 32,495 | 402,719 | 408,167 | 160,505 | 113,934 |

*Note: Official HUD AHAR reports treat 2009 (`73,367`) as the baseline year for national veteran homelessness comparisons due to earlier reporting inconsistencies in 2007-2008.*

### 1.3 CoC-Level and State-Level Panel Econometrics (All Specifications Disclosed)

All regressions use entity-clustered standard errors (CoC-clustered for CoC panels; State-clustered for State panels):

| Model & Sample (Controls Disclosed) | Outcome | Predictor | Beta | Clustered SE | p-value | Interpretation |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- |
| **CoC Naive OLS** (`N=6,937`, 408 CoCs, 2007-25; ctrl: ES) | `ln(Overall)` | `ln(PSH Beds)` | `+0.1228` | `0.0216` | `1.3e-08` | Positive cross-sectional size/need confounding |
| **CoC Naive OLS** (`N=6,937`, 408 CoCs, 2007-25; ctrl: PSH) | `ln(Overall)` | `ln(ES Beds)` | `+0.6756` | `0.0323` | `5.9e-97` | Larger/higher-need CoCs operate more ES beds |
| **CoC TWFE (CoC+Yr FE)** (`N=6,937`, 408 CoCs; ctrl: ES) | `ln(Overall)` | `ln(PSH Beds)` | `+0.0223` | `0.0197` | `0.258` | No statistically detectable within-CoC association |
| **CoC TWFE (CoC+Yr FE)** (`N=6,937`, 408 CoCs; ctrl: PSH) | `ln(Overall)` | `ln(ES Beds)` | `+0.2609` | `0.0352` | `1.3e-13` | Mechanical: PIT counts people in ES beds as homeless |
| **CoC TWFE (CoC+Yr FE)** (`N=6,937`, 408 CoCs; ctrl: ES) | `ln(Unsheltered)` | `ln(PSH Beds)` | `+0.0480` | `0.0370` | `0.195` | No statistically detectable association |
| **CoC TWFE Lagged (`t-1`)** (`N=4,227`, 397 CoCs, 2014-25; ctrl: L1 RRH, ES) | `ln(Unsheltered)` | `L1_ln(PSH Beds)` | `-0.0148` | `0.0438` | `0.736` | Wide CI (`-0.101` to `+0.071`); statistically null |
| **CoC TWFE Lagged (`t-1`)** (`N=4,227`, 397 CoCs, 2014-25; ctrl: L1 PSH, ES) | `ln(Unsheltered)` | `L1_ln(RRH Beds)` | `-0.0065` | `0.0113` | `0.564` | No detectable association |
| **CoC TWFE Lagged (`t-1`)** (`N=4,227`, 397 CoCs, 2014-25; ctrl: L1 PSH, RRH) | `ln(Unsheltered)` | `L1_ln(ES Beds)` | `-0.0013` | `0.0466` | `0.977` | No detectable association (`95% CI: -0.093 to +0.090`) |
| **CoC TWFE Veteran PSH** (`N=2,681`, 395 CoCs, 2017-25) | `ln(Veterans)` | `ln(Vet PSH)` / `L1` | `+0.0127` / `-0.0018` | `0.0138` / `0.0153` | `0.360` / `0.907` | No detectable within-CoC veteran PSH association post-2017 |
| **CoC Reverse-Causality Test** (`N=5,363`, 400 CoCs, zero 2021 leak) | `d_ln(PSH)` / `d_ln(ES)` | `L1_d_ln(Overall)` | `+0.0051` / `-0.0456` | `0.0370` / `0.0205` | `0.890` / `0.026` | 1-yr lagged count growth does not positively predict next-yr beds |
| **State Naive OLS** (`N=561`, 51 states, 2013-24; no controls) | `ln(Homeless/10k)` | `ln(CoC Spend/Cap)` | `+0.5816` | `0.1567` | `0.00021` | Strong positive cross-sectional association (need-based allocation) |
| **State Naive OLS + Controls** (`N=459`, 51 states, 2015-24; ctrl: Spend, Vac) | `ln(Unsheltered/10k)` | `ln(2-BR FMR p75)` | `+1.1136` | `0.4196` | `0.0080` | Strong cross-sectional association between local rent and unsheltered rate |
| **State TWFE (State+Yr FE)** (`N=561`, 51 states, 2013-24; ctrl: FMR, PSH, RRH) | `ln(Homeless/10k)` | `ln(CoC Spend/Cap)` | `+0.2083` | `0.0952` | `0.029` | Positive association persists (`+0.147`, `p=0.083` with HVS vacancy, 2015-24) |
| **State TWFE Lagged Spend** (`N=510`, 51 states, 2014-24; ctrl: FMR) | `ln(Homeless/10k)` | `L1_ln(CoC Spend/Cap)` | `+0.2541` | `0.1014` | `0.012` | Lagged CoC spending remains positively associated with overall rate |
| **State Reverse-Causality Test** (`N=459`, 51 states, 2014-24; ctrl: FMR) | `ln(CoC Spend/Cap)` | `L1_ln(Homeless/10k)` | `+0.0475` | `0.0599` | `0.428` | Statistically inconclusive in 1-year lag TWFE |
| **State TWFE Rent (17 yrs)** (`N=867`, 51 states, 2007-24; ctrl: PSH) | `ln(Overall)` / `ln(Unsh.)` | `ln(2-BR FMR p75)` | `+0.4361` / `+0.6192` | `0.2486` / `0.3531` | `0.079` / `0.079` | Positive point estimates, borderline (`p = 0.079` for both) |

**Identification Limits:** Two-Way Fixed Effects absorbs time-invariant geographic differences and common annual shocks, but it is **not** a quasi-experiment. Because time-varying local shocks (rent increases, shelter surges, behavioral-health trends, and eviction dynamics) can co-move with both homelessness and grant allocations, neither the null CoC bed coefficients nor the positive state CoC spending coefficient (`+0.208`) should be interpreted causally. Equally, statistically insignificant coefficients (`p > 0.05`) reflect an absence of detectable aggregate association given current power and confounding, not proof of zero true effect.

### 1.4 Veteran vs. Non-Veteran Descriptive Contrast (2009-2025)

- **Official HUD Trajectory:** Veteran homelessness declined **-55.7%** from `73,367` (2009) to `32,495` (2025). From 2011 to 2025, veteran homelessness fell **-50.4%** (`65,455` to `32,495`; unsheltered `-46.8%`, `25,422` to `13,518`), whereas non-veteran homelessness rose **+27.7%** (`558,333` to `713,157`; unsheltered `+22.7%`, `206,050` to `252,802`).
- **Dedicated Capacity Comparison:** By 2025, HUD HIC recorded `113,934` dedicated veteran PSH beds (`3.51` beds per currently homeless veteran) versus `294,233` non-veteran PSH beds (`0.41` beds per currently homeless non-veteran).
- **Important Caveats:** (1) This is a descriptive contrast without exogenous assignment; (2) the beds-to-PIT ratio includes the outcome in its denominator (since 2017, dedicated veteran PSH beds rose `+13.2%` from `100,652` to `113,934`, while the ratio rose more sharply as veteran PIT counts declined); (3) HIC dedicated veteran bed reporting starts in 2017, after the majority of the 2009-2016 veteran decline had already occurred, and within-CoC veteran PSH TWFE over 2017-2025 shows no detectable association (`p = 0.360` contemporaneous, `p = 0.907` lagged); (4) aggregate homelessness inflow is not directly observed in PIT counts; and (5) the overall US living veteran population also declined substantially between 2009 and 2025 (US Census Bureau / VA estimates), accounting for a non-trivial share of the aggregate reduction.

---

## Track 2: Gold-Standard Randomized Controlled Trials (Primary Peer-Reviewed Audit)

To isolate causal individual-level effects free of macro endogeneity, we audit five flagship RCTs (`6,037` total randomized units: `3,755` individuals and `2,282` families) directly from primary PubMed, HUD, and Urban Institute sources:

| Study (Primary Source) | Design & Sample | Primary Housing Outcome (Metric Distinguished) | Secondary & Null Outcomes | Cost & Offset Findings |
| :--- | :--- | :--- | :--- | :--- |
| **At Home / Chez Soi (High Need)** (Aubry et al. 2016 *Psych. Serv.*, PMID `26620289`; Latimer et al. 2020, PMID `32838679`) | 5 Canadian cities, 24-month RCT, `N = 950` individuals (469 HF+ACT vs 481 TAU) | **Duration:** **71% vs 29%** of time stably housed (`AAD = +42 pp`, `p < .01`); faster housing entry (`73` vs `220` days) | Quality of life & community functioning gains attenuated by Year 2 | **69%** of gross cost offset by shelter/hospital/justice savings; net **Can$6,311/person/yr**; ICER **Can$41.73/day housed** |
| **At Home / Chez Soi (Moderate Need)** (Stergiopoulos et al. 2015 *JAMA*, PMID `25734732`; Latimer et al. 2019 *JAMA Netw. Open*, PMID `31433483`) | 4 Canadian cities, 24-month RCT, `N = 1,198` individuals (689 HF+ICM vs 509 TAU) | **Duration:** **+140.34 additional days** stably housed (95% CI: `128.1-153.3`) | **Null:** No difference in generic EQ-5D quality of life (`p = .95`) | Gross **Can$14,496/yr**; **46%** offset -> net **Can$7,868/person/yr**; ICER **Can$56.08/day housed** |
| **HUD Family Options Study** (Gubits et al. 2018 *JPAM*, PMID `30272428`; HUD 2016 37-month full report) | 12 US sites, 37-month RCT, `N = 2,282` families (SUB vs CBRR vs PBTH vs UC) | **Long-term vouchers (SUB)** substantially reduced subsequent homelessness and improved food security & child/adult well-being vs Usual Care | **Rapid Re-Housing (CBRR)** and **Transitional Housing (PBTH)** showed little lasting advantage over Usual Care at 37 months | SUB total 37-month cost **+9%** vs Usual Care; monthly program costs (HUD/JPAM): ES `$4,819`, PBTH `$2,706`, SUB `$1,172`, CBRR `$880` |
| **VA HUD-VASH RCT** (Rosenheck et al. 2003 *Arch. Gen. Psychiatry*, PMID `12963676`) | US VA multi-site, 3-year RCT, `N = 460` veterans (182 HUD-VASH vs 90 CM-only vs 188 Std Care) | **Duration:** **+25% more days housed** vs Std Care (`p < .001`); **-35% to -36%** fewer days homeless (`p < .005`) | **Case management alone** without vouchers: `+7%` (`p = .29`, **null**). **Null** on psychiatric or substance-use symptoms | Societal cost **+$6,200 (+15%)** over 3 years; ICER **$45/additional day housed** (95% CI: `-$19` to `$108`) |
| **Santa Clara Project Welcome Home** (Raven, Niedzwiecki, & Kushel 2020 *Health Serv. Res.*, PMID `32976633`) | Santa Clara County CA, 2015-2019 RCT, `N = 423` high utilizers (199 PSH vs 224 UC) | **Placement:** **86% vs 36%** placed in housing; housed PSH clients remained housed **28.8 months (92.9% of follow-up)** | Psych ED **-38%** (`IRR 0.62`), Shelter days **-70%** (`IRR 0.30`), Outpatient MH **+84%**. **Null** on medical ED, hospitalizations, and jail; 70 deaths (37T/33C) | Did not significantly reduce acute medical hospitalizations or jail stays (36% of control group also received other subsidized housing) |
| **Denver Supportive Housing SIB RCT** (Cunningham et al. 2021, Urban Institute) | Denver CO, 2016-2020 RCT, `N = 724` chronic jail/crisis users (363 PSH vs 361 UC) | **Conditional retention** (living housed clients): **86%** (Yr 1), **81%** (Yr 2), **77%** (Yr 3) | **-27%** jail days, **-30%** unique jail stays, **127 fewer** shelter visits per person (`-40%`) over 3 years | **$6,876/person/yr** in emergency service cost offsets (~50% of PSH cost, including `$2,386/yr` jail savings) |

### 2.1 Synthesis: Reconciling Individual RCT Efficacy with Macro Trends

1. **Direct housing subsidies drive housing stability more reliably than services alone:** In Rosenheck et al. (2003), intensive case management without vouchers yielded no statistically significant gain in days housed (`+7%`, `p = .29`). In the HUD Family Options Study (Gubits et al. 2018), supervised transitional housing (`$2,706/month`) did not outperform usual care at 37 months, whereas long-term rent subsidies (`$1,172/month`) sharply reduced subsequent homelessness.
2. **Permanent supportive housing produces partial cost offsets rather than full self-financing, and is not a standalone clinical intervention:** Across At Home/Chez Soi and the Denver SIB RCT, crisis-service offsets covered **46% to 69%** of gross program costs; jail reductions were substantial in Denver (`-27%`) but statistically null in Santa Clara; and neither HUD-VASH (primary analysis) nor At Home/Chez Soi Moderate Need found significant improvements in psychiatric symptoms or generic quality of life.
3. **Why individual efficacy and rising aggregate counts can coexist:** RCTs measure the treatment effect on **enrolled individuals** exiting homelessness, whereas national PIT counts reflect the balance between **total inflows** (driven by housing affordability, evictions, migration/shelter shocks, and behavioral-health crises) and **total permanent exits**. In states with fragmented tracking and heavy reliance on interim shelter (`86%` of unsheltered placements in California HDIS, where `13%` exited to permanent housing vs `84%` from permanent housing placements), aggregate counts can continue to rise even while permanent housing programs successfully house the individuals they reach.

### 2.2 SCIENCE-BENCH Forensic Audit of the 5 Flagship RCTs (Summary)

We downloaded primary PMC full-text XML/HTML, PubMed XML, ClinicalTrials.gov v2 JSON (`NCT02440360`), the HUD 37-month PDF, and both Urban Institute Denver SIB PDFs into `raw_sources/rct_audit/` and ran 21 deterministic summary-arithmetic and denominator consistency checks (`src/audit_rcts_forensic.py`; full audit in `RCT_SCIENCE_BENCH_AUDIT.md`):

- **Summary Arithmetic (`21/21 PASS` across 6 cohorts, `6,037` randomized units: `3,755` individuals + `2,282` families):** All arm sums, percentages, cost offsets (`46%–69%` in Canada, `~50%` in Denver), and ICERs reproduce from published totals.
- **Key Forensic Nuances & Caveats:**
  1. **Pre-Registration (`ISRCTN42520374` & `NCT02440360`):** At Home/Chez Soi (`ISRCTN42520374`) pre-specified *both* quality of life and days housed for economic analyses (no QALY ICER was reported; generic EQ-5D was null in Moderate Need, `p = 0.95`). Santa Clara was pre-registered under `NCT02440360` (UCSF, PI Maria Raven, `2015-05-05`). Family Options (2010) used a published HUD analysis plan without an external registry ID, Denver SIB (2016) cites no AEA/OSF/ClinicalTrials ID in its final report, and VA HUD-VASH (2003) predated the 2005 ICMJE mandate.
  2. **ITT vs. Conditional Metrics & Attrition:** Denver SIB's `77%` Yr-3 retention is conditional on surviving among `243` early housing entrants (`285/363 = 78.5%` leased up overall); the valid ITT housing gain is `+560` housing-assistance days over 3 years (`654` vs `94`). VA HUD-VASH had severe differential 3-yr attrition (`70%` vs `48%` vs `40%`), and its case-management-only arm (`+7%`, `p = 0.29`, `n = 90`) is statistically inconclusive rather than proof of zero effect.
  3. **Currency & Clinical Nuance:** Canadian net costs are `2016 CAD 6,311–7,868/person/yr` (and jail costs did not decline in Canada Moderate Need); Denver's `US$6,876/yr` offset covers `~50%` of `US$12.1k–15.5k` gross cost. Clinical outcomes were mixed rather than uniformly null (null generic EQ-5D in Canada Moderate Need and primary VA psych/substance outcomes, but 2-yr QoL/functioning gains in Canada High Need, lower distress in Family Options, and substance-use reductions in Cheng et al.'s 2007 VA reanalysis).

---

## 3-Model Adversarial Court Summary

Before release, this audit underwent a two-round cross-lab adversarial review (`court/`):
- **Blue Counsel (`Claude Opus 5.6`):** Audited numerical fidelity, RCT alignment, and California State Auditor citations; required full disclosure of null reverse-causality diagnostics, veteran-bed TWFE nulls, and descriptive framing of the veteran contrast.
- **Red Adversarial Referee (`GPT-6.3 Astra`, high reasoning effort):** Round 1 (`REJECT`) independently caught the `MO-604a` Kansas City regex omission, CoC-level HIC merger understatement, and 2021 lag leakage in 2023 first-differences. After rebuilding all panels from HUD State workbooks and masking 2021 PIT prior to calendar-year lag construction, Round 2 independently reproduced every saved JSON result and issued **`VERDICT: ACCEPT_WITH_CAVEATS`**.
- **Blind Arbiter (`Claude Fable 5.2`):** Verified all national HUD totals, zero 2021 lag leakage, full diagnostic disclosure, and non-partisan neutrality, issuing **`VERDICT: ACCEPT_WITH_CAVEATS`** conditioned on explicit disclosure of the CoC-level unharmonized HIC join caveat (incorporated above in Section 1.1).

---

## Reproducibility

```bash
# 1. Rebuild CoC (2007-2025), State (2007-2025), and Official National HUD panels
python3 src/build_panels.py

# 2. Run all Naive OLS, Two-Way FE, Lagged, and Reverse-Causality regressions
python3 src/run_econometrics.py

# 3. Regenerate the 4-panel figure (and quantize to lossless pal256 PNG)
python3 src/plot_audit_figure.py
```
