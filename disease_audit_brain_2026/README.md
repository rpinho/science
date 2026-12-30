# 2024-2026 Alzheimer's, Dementia, Parkinson's & Depression Publication Integrity Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25773998.svg)](https://doi.org/10.5281/zenodo.25773998)

Deterministic audit of **3,362** Open Access PubMed Central (PMC) JATS XML clinical trials and top-journal papers (2024-2026) in Alzheimer's disease, dementia, Parkinson's disease, major depressive disorder, and anxiety.

![Summary Card](figures/brain_audit_2026_card_v1.png)

## Key Numbers

- **3,362** full-body PMC Open Access JATS XML articles scanned (0 parse errors)
- **13** verified 2026 papers with mathematically impossible or internally contradictory printed statistics (`results/verified_findings.json`, `results/summary_table.csv`)
- **0** retractions and **0** publisher corrections across all 13 verified DOIs in Crossref; **12/13** have **0** PubPeer comments (`10.1186/s12871-026-03839-3` has 6 PubPeer comments)
- **Dual cross-lab blind referee verification:** Anthropic Claude Opus 5.6 (`referee/opus_referee*.md`) + OpenAI GPT-6.3 Astra (`referee/codex_referee*.md`)

See [REPORT.md](REPORT.md) for the full methods, artifact-elimination log, verified 13-paper summary table, and top 3 clinical examples.
