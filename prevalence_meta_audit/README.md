# How Much of Published Science Is Wrong? (v5 Preprint Bundle)

A reproducible open-science meta-audit triangulating **18 peer-reviewed meta-science studies** and **52 open-science audit projects** (`51` external sources plus `rpinho/science` as `1` entry) to bound the real prevalence of deliberate fraud, serious honest bugs, and non-reproducible findings in published science.

**Conflict disclosure:** Compiled by Ricardo Pinho, who operates one of the included audit projects (`rpinho/science`). None of our own numbers is used in the headline estimates.

![Imagine 100 Published Science Papers](figures/hero_100_papers_v1_pal256.png)

## Imagine 100 Published Science Papers

If you pick 100 published scientific papers at random, what actually holds up? Triangulating automated forensic scanners against direct replication studies, anonymous researcher surveys, and regulatory inspections gives a clear floor-to-ceiling breakdown (all intervals are 95% sensitivity-adjusted credibility intervals from `100,000` Monte Carlo bias-inversion draws, not naive binomial CIs):

- **~3 in 100 (`3.4%`, 95% CrI `2.5% to 4.5%`): Deliberate Fraud.** Faked data, altered images, or paper mills.
- **~4 in 100 (`3.9%`): Serious Honest Bugs.** Coding bugs, shifted spreadsheets, or broken statistics. Together with fraud, roughly **7 in 100 (`7.3%`, 95% CrI `5.3% to 10.4%`)** carry a serious or fatal error.
- **~43 in 100: Don't Replicate (Not Fraud).** Small samples, noisy biology, cherry-picking, p-hacking, or plain bad luck. Academic replication projects put the total non-reproducible ceiling around **~50%** (`37.1% to 63.9%` academic; `65% to 88.7%` industrial preclinical).
- **~50 in 100: Hold Up on Replication.** Consistent across independent labs. Defect rates vary widely by field: lowest baseline retractions in Mathematics and Physics (`~0.02% to 0.05%`), highest volume and audit density in Biomedicine and Clinical Medicine.
- **Only `0.25` in 100 (`1 in 400`) ever get retracted.** Administrative retraction notices (`16,775 / 6.72M` in Crossref 2025) are a lagging surface floor, not the true error rate.

**Real-world anchors:** When US FDA inspectors caught severe trial violations or falsification, **`96.2%` (`75/78`)** of the resulting published papers never disclosed the FDA findings (Seife 2015). US HHS ORI issues **`6`** formal misconduct rulings per year versus an extrapolated **`2,300+`** observed cases per year across US biomedical labs (Titus et al. 2008). Across PubMed Central open-access articles, **`~91%`** never share raw data and **`~99%`** never share code (Serghiou et al. 2021).

## How to Read These Numbers (Metal Detector on a Beach)

Think of every automated audit tool as a metal detector on a beach. It finds metal near the surface, misses what is buried deep, and occasionally beeps on a bottle cap.

- **The real number could be higher.** Auditors can only check accessible data; careful fabrication can look internally consistent; most tools check one narrow pattern.
- **The real number could be lower.** Some flags are false alarms, benign conventions, or minor typos that change nothing in the paper's conclusion.
- **Transparency paradox.** Journals and fields that share raw data are easier to audit; more documented flags in open fields do not mean closed fields are cleaner.
- **Core rule.** A flag is not fraud, and no flag is not a clean bill of health.

## Core Documents (v5 Bundle)

1. **[`DETECTIVES_LEDGER.md`](DETECTIVES_LEDGER.md)** & **[`detectives_ledger.json`](detectives_ledger.json)**: Complete 52-project Detectives Ledger across 4 methodological pillars (A: Seeded Synthetic Data / PRNG Wave [12]; B: Systematic AI Scanners & Open Platforms [14]; C: Classic Peer-Reviewed Corpus Audits & Registries [9]; D: Targeted Sleuths, Investigative Projects & Bug Bounties [17]), with `19` numeric-denominator sources tracked in the analysis engine.
2. **[`TRIANGULATION_REPORT.md`](TRIANGULATION_REPORT.md)** & **[`triangulation_results.json`](triangulation_results.json)**: Full floor-to-ceiling reference frame across 18 peer-reviewed meta-science studies, Lincoln-Petersen / Chapman capture-recapture proof of single-scanner blind spots, and `100,000`-draw Monte Carlo bias-inversion triangulation (`seed = 20270101`).
3. **[`REAL_WORLD_AND_BY_FIELD.md`](REAL_WORLD_AND_BY_FIELD.md)**: Downstream real-world consequences (FDA post-market safety actions, withdrawn drugs, HHS ORI / NSF OIG enforcement funnel, False Claims Act cases) and a 7-discipline field-by-field comparison (Clinical Medicine, Biomedicine, Psychology, Economics, Computer Science/AI, Physics/Chemistry, Mathematics).

## Reproducible Code & Figures

- **[`prevalence_analysis.py`](prevalence_analysis.py)** & **[`prevalence_summary.json`](prevalence_summary.json)**: Zero-dependency Python engine computing `27` detection-rate rows across all `19` numeric-denominator sources (`rpinho/science` as strictly `1` row), with Wilson score 95% CIs labeled *sampling error only* and omitted on non-binomial ratios.
- **[`triangulation_model.py`](triangulation_model.py)** & **[`tangential_literature_reference.json`](tangential_literature_reference.json)**: Zero-dependency Monte Carlo sensitivity-adjusted triangulation model and verified DOI reference table.
- **[`render_charts.py`](render_charts.py)** & **`figures/`**: 2x Retina warm cream-paper editorial `pal256` PNGs:
  - [`figures/hero_100_papers_v1_pal256.png`](figures/hero_100_papers_v1_pal256.png) (100-paper ELI5 waffle hero card)
  - [`figures/chart1_prevalence_by_class_v4_pal256.png`](figures/chart1_prevalence_by_class_v4_pal256.png) (27-row prevalence forest plot by error class)
  - [`figures/chart2_detectives_matrix_v4_pal256.png`](figures/chart2_detectives_matrix_v4_pal256.png) (52-project methodological matrix)

## Reproducing Locally

```bash
python3 prevalence_analysis.py
python3 triangulation_model.py
python3 render_charts.py
```
