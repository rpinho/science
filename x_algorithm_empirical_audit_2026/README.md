# X Open-Source Algorithm and 14,838-Post Empirical Audit (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25761595.svg)](https://doi.org/10.5281/zenodo.25761595)
[![Concept DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25761594.svg)](https://doi.org/10.5281/zenodo.25761594)
[![License: CC BY 4.0](https://img.shields.io/badge/Docs%20%26%20Data-CC%20BY%204.0-lightgrey.svg)](../LICENSE)
[![License: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](../LICENSE)

**Author:** Ricardo Pinho ([ORCID 0009-0006-2744-2599](https://orcid.org/0009-0006-2744-2599))
**Status:** Independently checked open-science empirical audit (not peer-reviewed; audited across two blind rounds by `Claude Opus 5.6` and `GPT-6.3 Astra`, both returning `ACCEPT_WITH_EDITS` with all requested edits applied; transcripts in [`referee/`](referee/)).

## Summary

A line-by-line inspection of X's open-source ranking repositories (`xai-org/x-algorithm` commit `303c941`, `2026-12-24`; `twitter/the-algorithm` commit `c54bec0`, `2025-09-03`) paired with a **within-author fixed-effects** observational audit of **`14,838` raw timeline posts** loaded across `166` public timelines (`159` non-empty; `14,638` posts across `165` non-self timelines), yielding an inferential cohort of **`140` normalized creators** and **`6,484` mature root posts** (`2,000x` within-author permutation tests, author-clustered bootstrap 95% CIs, BH-FDR/Bonferroni corrections across `20` primary hypotheses, LOAO, 7-fold LONO, `3/3` synthetic placebos, and joint multivariable author-FE regression).

![X Algorithm Empirical Audit: SIGNAL vs NOISE](assets/x_algorithm_signal_vs_noise_v1_pal256.png)

### Key Observational Results (Within-Author Fixed Effects)
- **Robust positive associations (Bonferroni `p <= 0.01`, `0` LOAO flips, `0/7` LONO flips, persist in joint multivariable FE):** Self-reply threads (`+0.475z`, `1.20x` rounded median ratio; *direction of causation unresolved*), native video (`+0.420z`, `1.10x`), and long-form `> 280` chars (`+0.247z`, `1.10x`). Univariate any media vs text-only (`+0.207z`, `1.00x`) is driven mainly by native video.
- **Inter-post spacing `< 3h` dip:** `-0.167z` (`95% CI [-0.259, -0.081]`, `perm_p = 0.0005`; 5-bin `FE_F = 7.25`, `134` identifying creators, `0/140` LOAO flips, `0/7` LONO flips), consistent with batch-level `diversity_multiplier` decay (`scoring.rs:394-415`).
- **No effect detected (wide CIs cannot rule out small effects):** Daily `4th+` vs `1st-3rd` post when spaced `>= 3h` apart (`+0.036z [-0.140, +0.233]`, `perm_p = 0.667`, `55` identifying creators; no 24h counter in public code), posting hour across 6 ET blocks (`FE_F = 1.14`, `perm_p = 0.320`, `140` identifying creators), multi-image carousels vs text-only (`perm_p = 0.148`), and hashtags (`perm_p = 0.073`).
- **Unresolved under author FE:** Vertical (`9:16`) vs landscape (`16:9`) video (`-0.340z [-0.659, +0.044]`, `perm_p = 0.027`, `Bonf_p = 0.540`, `30` creators) and external links (single posts `-0.138z` unadjusted; joint multivariable FE `-0.091z [-0.216, +0.046]`).
- **Paired visual replies:** Across `42` paired creators (`191` media vs `2,181` text replies), media replies earned **`1.59x` the reach** of text-only replies (`95% CI [1.28x, 2.15x]`, exact sign-test `p = 0.020`).

## Repository Layout

- [`REPORT.md`](REPORT.md): Machine-generated full statistical report, pinned open-source code citations, sensitivity checks, and limitations.
- [`src/run_audit.py`](src/run_audit.py): Self-contained within-author FE reproduction script (`python3 src/run_audit.py`).
- [`src/build_report.py`](src/build_report.py): Generates `REPORT.md` directly from `results/audit_summary.json`.
- [`src/render_scorecard.py`](src/render_scorecard.py) & [`src/render_videos.py`](src/render_videos.py): Data-driven scorecard and narrated video renderers (reading directly from `results/audit_summary.json`).
- [`results/anonymized_roots.csv`](results/anonymized_roots.csv): Coarsened, row-shuffled, pseudonymized feature table (`6,484` rows, `140` creators).
- [`results/anonymized_reply_media_paired.csv`](results/anonymized_reply_media_paired.csv): Pseudonymized paired reply-media lift table (`42` creators).
- [`results/cohort_summary.json`](results/cohort_summary.json) & [`results/audit_summary.json`](results/audit_summary.json): Cohort metadata and complete machine-readable outputs.
- [`assets/`](assets/): Lossless `4:3` `pal256` scorecard PNG and `Charon`-narrated `16:9` / `9:16` videos.
- [`referee/`](referee/): Independent blind cross-lab referee reports (`Claude Opus 5.6` and `GPT-6.3 Astra`, Rounds 1 & 2) and Round 1 response.

## Reproduce

```bash
pip install -r requirements.txt
python3 src/run_audit.py
python3 src/build_report.py
```
