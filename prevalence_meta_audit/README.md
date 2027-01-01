# How Much of Published Science Is Wrong? (v5 Preprint Bundle)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25867554.svg)](https://doi.org/10.5281/zenodo.25867554) (Version DOI `10.5281/zenodo.25867554` | Concept DOI [`10.5281/zenodo.25867553`](https://doi.org/10.5281/zenodo.25867553) | Interactive Site: [rpinho.github.io/science](https://rpinho.github.io/science/))

A reproducible open-science meta-audit triangulating **18 published meta-science reference sources** and **52 open-science audit projects** (`51` external sources plus `rpinho/science` as `1` entry) to bound the prevalence of deliberate fabrication/falsification, serious honest bugs, and non-reproducible findings in published science.

**Conflict disclosure:** Compiled by Ricardo Pinho, who operates one of the 52 tracked audit projects (`rpinho/science`). Our own work enters the model in three disclosed places: (1) our independent re-audit of 30 Simmons ledger papers (`6/30` Tier-3) is one of four streams in the serious-error scenario (removing it shifts the scenario median from `7.29%` to `6.81%`, 95% sensitivity interval `5.10%-9.20%`); (2) project experience informs the assumed clean-paper false-positive range (`0.1%-0.8%`); and (3) our Fatal detection yield (`0.053%`) is shown separately as an observed surface indicator.

![Imagine 100 Published Science Papers](figures/hero_100_papers_v3_pal256.png)

## Imagine 100 Published Science Papers

If you pick 100 published scientific papers at random, what actually holds up? Triangulating automated forensic scanners against replication studies, anonymous researcher surveys, and regulatory inspections gives an illustrative floor-to-ceiling breakdown (all intervals are **95% Monte Carlo sensitivity intervals** from `100,000` bias-inversion draws under explicit assumptions, not naive binomial CIs):

- **~3 in 100 (`2.8%`, 95% MC sensitivity `1.7% to 4.2%`; across-method mixture `0.7% to 5.5%`): Deliberate Fraud (FF).** Intentional data fabrication, falsification, or image manipulation (`3.3%` when excluding the FDA OAI stream).
- **~4 in 100 (`4.5%`, 95% MC sensitivity `2.1% to 7.8%`): Serious Honest Bugs.** Coding bugs, shifted spreadsheets, or broken statistics. Together with deliberate FF, roughly **7 in 100 (`7.3%`, 95% MC sensitivity `5.3% to 10.4%`)** carry a serious or fatal error.
- **~43 in 100: Don't Replicate (Not Fraud).** Small samples, noisy biology, cherry-picking, p-hacking, or plain bad luck. Across 4 landmark projects, the equally weighted Beta-mixture non-reproducibility benchmark is **~50%** (`50.3%`; raw 4-study median `46.3%`, range `37.1% to 63.9%`; 3 direct-replication studies median `54.5%`; industrial preclinical `65% to 88.7%`). *Illustrative nesting assumption: assumes serious defects fall within the non-reproducing half; actual overlap has not been measured directly.*
- **~50 in 100: Hold Up on Replication / Reproduction.** Consistent under the replication/reproduction benchmark. Defect rates and audit density vary widely by field: Mathematics and Physics are historically underrepresented in retractions, while Biomedicine and Clinical Medicine have the largest retraction volume and audit density.
- **In 2025, ~`0.09` retractions were dated per 100 new articles (`1 in 1,100`).** Retraction Watch / Crossref 2025 (`6,041 / 6.72M`, `0.090%`) is an annual flow ratio (retractions mostly concern older papers), not a lifetime retraction rate.

**Real-world anchors:** When US FDA inspectors documented severe trial violations (OAI; `38.6%` involving falsification), **`96.2%` (`75/78`)** of the resulting published papers never disclosed the FDA findings (Seife 2015). US HHS ORI issued **`6`** formal misconduct rulings in CY 2024 versus an extrapolated **`2,300+`** annual observations of potential misconduct in a 2008 DHHS researcher survey (Titus et al. 2008). Across 2.75M PubMed Central open-access articles, **`8.86%`** contained detected data-sharing statements and **`1.21%`** code-sharing statements (Serghiou et al. 2021).

## How to Read These Numbers (Metal Detector on a Beach)

Think of every automated audit tool as a metal detector on a beach. It finds metal near the surface, misses what is buried deep, and occasionally beeps on a bottle cap.

- **The real number could be higher.** Auditors can only check accessible data; careful fabrication can look internally consistent; most tools check one narrow pattern.
- **The real number could be lower.** Some flags are false alarms, benign conventions, or minor typos that change nothing in the paper's conclusion.
- **Transparency paradox.** Journals and fields that share raw data are easier to audit; more documented flags in open fields do not mean closed fields are cleaner.
- **Core rule.** A flag is not fraud, and no flag is not a clean bill of health.

## Core Documents (v5 Bundle)

1. **[`DETECTIVES_LEDGER.md`](DETECTIVES_LEDGER.md)** & **[`detectives_ledger.json`](detectives_ledger.json)**: Complete 52-project Detectives Ledger across 4 methodological pillars (A: Seeded Synthetic Data / PRNG Wave [12]; B: Systematic AI Scanners & Open Platforms [14]; C: Classic Peer-Reviewed Corpus Audits & Registries [9]; D: Targeted Sleuths, Investigative Projects & Bug Bounties [17]), with `19` numeric-denominator sources tracked in the analysis engine.
2. **[`TRIANGULATION_REPORT.md`](TRIANGULATION_REPORT.md)** & **[`triangulation_results.json`](triangulation_results.json)**: Full floor-to-ceiling reference frame across 18 published meta-science reference sources, Lincoln-Petersen / Chapman capture-recapture analysis of scanner blind spots, and `100,000`-draw Monte Carlo bias-inversion triangulation (`seed = 20270101`).
3. **[`REAL_WORLD_AND_BY_FIELD.md`](REAL_WORLD_AND_BY_FIELD.md)**: Downstream real-world consequences (FDA post-market safety actions, withdrawn drugs, HHS ORI enforcement benchmarks, False Claims Act cases) and a 7-discipline field-by-field comparison (Clinical Medicine, Biomedicine, Psychology, Economics, Computer Science/AI, Chemistry/Materials, Physics/Mathematics).

## Reproducible Code & Figures

- **[`prevalence_analysis.py`](prevalence_analysis.py)** & **[`prevalence_summary.json`](prevalence_summary.json)**: Zero-dependency Python engine computing `27` detection-rate rows across all `19` numeric-denominator sources (`rpinho/science` as strictly `1` row), with Wilson score 95% CIs labeled *sampling error only* and omitted on non-binomial ratios.
- **[`triangulation_model.py`](triangulation_model.py)** & **[`tangential_literature_reference.json`](tangential_literature_reference.json)**: Zero-dependency Monte Carlo sensitivity-adjusted triangulation model and verified DOI reference table.
- **[`render_charts.py`](render_charts.py)** & **`figures/`**: 2x Retina warm cream-paper editorial `pal256` PNGs:
  - [`figures/hero_100_papers_v3_pal256.png`](figures/hero_100_papers_v3_pal256.png) (100-paper ELI5 waffle hero card)
  - [`figures/chart1_prevalence_by_class_v4_pal256.png`](figures/chart1_prevalence_by_class_v4_pal256.png) (27-row prevalence forest plot by error class)
  - [`figures/chart2_detectives_matrix_v4_pal256.png`](figures/chart2_detectives_matrix_v4_pal256.png) (52-project methodological matrix)

## Reproducing Locally

```bash
python3 prevalence_analysis.py
python3 triangulation_model.py
python3 render_charts.py
```
