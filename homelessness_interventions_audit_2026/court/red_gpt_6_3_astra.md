# RED ADVERSARIAL REFEREE REPORT

**Preliminary recommendation: REJECT**

The individual-level evidence is broadly credible. However, independently verified parsing defects invalidate several headline national statistics, and the macroeconomic conclusions exceed the identification strategy.

## CRITICAL defects

**1. Systematic omission of Kansas City from PIT counts.**  
`build_panels.py:90` rejects `MO-604a` in every year. The suffix denotes a multistate CoC. This explains the entire 2025 veteran discrepancy attributed incorrectly to rounding.

| Metric | Reported | Verified HUD |
|---|---:|---:|
| 2024 homelessness | 769,299 | 771,480 |
| 2025 homelessness | 742,998 | 745,652 |
| 2025 unsheltered | 265,307 | 266,320 |
| 2025 veterans | 32,293 | 32,495 |

Use HUD's archived state workbooks to allocate Missouri and Kansas correctly.

**2. HIC merger mismatch systematically understates inventory.**  
The PIT-left-HIC join discards 69 inventory records in 2007. Historical CoC mergers require harmonization. Independently summing the raw HIC workbook yields:

| Metric | Reported | Corrected |
|---|---:|---:|
| 2007 PSH | 179,423 | 188,636 |
| 2025 PSH | 406,044 | 408,167 |
| PSH growth | 126.3% | 116.4% |
| RRH growth | 711.6% | 708.7% |

Rebuild all panels, figures and regressions.

**3. Identification overreach.**  
TWFE cannot establish funding insufficiency, resource misallocation or reverse causality. The omitted state reverse-causality diagnostic is insignificant (`p=0.437`). Veteran trends constitute a descriptive comparison lacking an identified counterfactual. Bed stocks divided by PIT prevalence cannot measure inflow. Insignificant coefficients cannot establish zero effects.

**4. Pandemic contamination.**  
The reverse-causality regressions retain 2023 observations whose lagged changes incorporate 2021 PIT counts. Grouped shifts also bridge nonconsecutive years. Require explicit calendar-year validation.

## MINOR caveats to fix

- **Econometrics:** Reported rent p-values of 0.075 and 0.081 match JSON and are honestly qualified. Independently substituting HUD state PIT/HIC data produces approximately 0.079 for both. `log1p` coefficients are not conventional constant elasticities.
- **Provenance:** CFDA 14.267 measures federal CoC obligations only. Archive API queries and geographic attribution. FMR aggregation includes county subdivisions and historical 50th-percentile benchmarks. HVS quarterly averages check out. There are 6,949 non-2021 US observations, with 6,936 complete cases.
- **RCTs:** Arithmetic is correct at 6,037 randomized units, comprising 3,755 individuals and 2,282 families. Separate housing duration, placement and conditional retention. The archived Aubry abstract is incorrectly labeled. [Correct publication](https://pubmed.ncbi.nlm.nih.gov/26620289/). [HUD's 37-month report](https://www.huduser.gov/portal/sites/default/files/pdf/family-options-study-full-report.pdf#page=147) reports monthly SUB $1,172 and CBRR $880.
- **California:** [Auditor 2023-102.1](https://www.auditor.ca.gov/reports/2023-102-1/) confirms placement percentages and two-of-five assessment. Nearly $24 billion covered housing and homelessness allocations. Homekey's $144,000 estimate covers eight projects. Placements can repeat individuals.
- **Neutrality:** No partisan advocacy or em dashes in REPORT.md. Remove “free lunch,” “resource misallocation,” and unsupported causal framing. One em dash remains in `run_econometrics.py:277`.

**Disposition:** Reconsider after geographic reconstruction, complete re-estimation and removal of unsupported causal conclusions.