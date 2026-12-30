# 2024-2026 Diabetes, Obesity & GLP-1 Publication Error Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25773922.svg)](https://doi.org/10.5281/zenodo.25773922)

Deterministic statistical and arithmetic integrity audit of **3,463** Open Access PMC JATS XML articles (2024-2026) covering type 2 diabetes, obesity, and GLP-1 receptor agonists (semaglutide, tirzepatide, Ozempic, Wegovy, Mounjaro).

- **Verified Errors:** **21** mathematically impossible published errors across **20 unique DOIs** (**16 primary** study/meta-analysis results, **5 secondary** errors printed in reviews, including 1 verbatim cross-journal propagation).
- **Zero False Positives:** Every retained error passed deterministic Python recomputation, raw JATS XML verification, Crossref/PubPeer checks (0 retracted, 0 statistically corrected, 0 on PubPeer), and unanimous cross-lab blind adversarial refereeing (`claude-opus-5-6` and `gpt-6.3-astra`: **21/21 ACCEPT**).
- **Full Report:** See [REPORT.md](REPORT.md) and [results/final_verified_errors.csv](results/final_verified_errors.csv).
- **Zenodo Archive:** [10.5281/zenodo.25773922](https://doi.org/10.5281/zenodo.25773922) (Concept DOI: `10.5281/zenodo.25773921`, CC-BY-4.0).

![Summary Card](figures/metabolic_audit_2026_card_v2.png)

## Contents

- `REPORT.md`: Complete findings table, top examples, methodology, and AI assistance disclosure.
- `figures/metabolic_audit_2026_card_v2.png`: 4:3 lossless 256-color summary card.
- `results/`: Verified JSON/CSV tables (`final_verified_errors.json`, `final_verified_errors.csv`, `final_summary.json`), external Crossref/PubPeer receipts (`external_checks.json`), Zenodo receipt (`zenodo_receipt.json`), and verbatim blind referee reports (`referee_claude_opus56_v2.md`, `referee_codex_gpt63.md`, `referee_codex_gpt63_v2.md`).
- `scripts/`: End-to-end deterministic fetch, scan, verification, and plotting code.
