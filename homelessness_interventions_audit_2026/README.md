# Homelessness Interventions & Spending Effectiveness Audit (2007-2025)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25722760.svg)](https://doi.org/10.5281/zenodo.25722760)

A strictly non-partisan, two-track empirical audit combining:
1. **Track 1 (Macro Panel Econometrics):** Official HUD Point-in-Time (PIT) and Housing Inventory Count (HIC) panels across 408 US Continuums of Care and 51 state jurisdictions (2007-2025), USAspending federal CoC grant obligations (`CFDA 14.267`), HUD 2-BR Fair Market Rents, Census Population & HVS Rental Vacancy Rates, and California State Auditor Report `2023-102.1`.
2. **Track 2 (Primary RCT Audit):** Five flagship peer-reviewed randomized controlled trials (`6,037` randomized units: At Home/Chez Soi High & Moderate Need, HUD Family Options Study, VA HUD-VASH, Santa Clara Project Welcome Home, and Denver Supportive Housing SIB).

Read the full report in [REPORT.md](REPORT.md).

![Homelessness Interventions & Spending Effectiveness Audit](assets/homelessness_interventions_audit_v1_pal256.png)

## Repository Layout

- `REPORT.md`: Complete empirical audit, econometric tables, RCT synthesis, and 3-Model Court summary.
- `assets/homelessness_interventions_audit_v1_pal256.png`: 4-panel lossless `pal256` summary figure.
- `src/`: Reproducible Python pipeline (`build_panels.py`, `run_econometrics.py`, `plot_audit_figure.py`).
- `results/`: Processed CoC/State/National CSV panels and `econometrics_results.json`.
- `court/`: Full transcripts from Blue (`Claude Opus 5.6`), Red (`GPT-6.3 Astra`, Rounds 1 & 2), and Blind Arbiter (`Claude Fable 5.2`).
- `raw_sources/MANIFEST.md`: Official download URLs and SHA-256 checksums for all primary datasets.
