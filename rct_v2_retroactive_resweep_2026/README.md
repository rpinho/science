# Retroactive `v2` Clinical-Trial Scanner Resweep (`rct_v2_retroactive_resweep_2026`)

[![Zenodo DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25793266.svg)](https://doi.org/10.5281/zenodo.25793266)

Independent retroactive resweep applying our calibrated `v2` deterministic PMC JATS XML statistical scanner (`97.9%` precision, `92.0%` recall on synthetic XML mutations; see [`rct_audit_calibration_2026`](https://doi.org/10.5281/zenodo.25792394)) across **68,206 unique archived open-access articles** drawn from 15 prior clinical-trial audit corpora.

## Key Findings

1. **Corpus-Scale Retroactive Resweep (`N = 68,206` unique archived articles):**
   - Scanned `58,880` archived XML / XML.GZ files (`818` cross-corpus duplicates removed by PMCID/DOI).
   - Under `v1` (`60.0%` recall): `10,963` articles triggered at least one automated flag.
   - Under `v2` (`92.0%` recall): `13,129` articles triggered at least one automated flag, producing **`2,885` `v2`-delta articles** (`2,166` completely unflagged under `v1` and newly caught by `v2`).
   - Delta flags by new `v2` detector: `9,651` `TABLE_ANOVA_FLIP` (3+ arm one-way ANOVA), `2,256` `DUPLICATED_COLUMN`, `1,189` `TABLE_MEAN_SD_FLIP` (`±` relaxation when `SD` is omitted from table header/caption), and `447` `PCT_GT_100` (`>100%` percentage guard removal).

2. **Blind Cross-Lab Dual Refereeing (`Claude Opus` + `Codex GPT-6.3 Astra`) of Top 3 Level-3 Candidates:**
   - All 3 sharpest `v1`-clean (`v1 = 0`), non-retracted, previously unreported RCT candidates underwent independent direct XML-DOM verification by both labs:
     - **`PMC11924782`** (*BMC Pediatrics*, 2025, `10.1186/s12887-024-05355-0`, `TABLE_ANOVA_FLIP`): Table 2 `Weight After` prints `P = 0.006` (`ANOVA`), whereas exact one-way ANOVA on the printed means and SDs (`3199.8 ± 618.12`, `3179.3 ± 473.6`, `3054.9 ± 441.4`; `n = 33, 33, 32`) gives `F(2, 95) = 0.742, p = 0.479`. Codex Astra graded `LEVEL-3 ACCEPT`; Claude Opus digitized the publisher's Figure 2 and found a `196 g` contradiction between Figure 2 (`Control ~2,859 g`, yielding `p = 0.033`) and Table 2 (`3,054.9 g`), downgrading to `LEVEL-2` (headline unresolved pending author clarification rather than definitively overturned).
     - **`PMC7840267`** (*BioMed Research International*, 2021, `10.1155/2021/8862282`, `TABLE_ANOVA_FLIP`): Stage-2 9-arm Table 3 prints `Time to conception: F = 39.876, P < 0.0001` vs recomputed one-way ANOVA `F(8, 145) = 1.549, p = 0.145` (conceivers-only `F(8, 73) = 0.880, p = 0.537`), and `Pregnancy rate: chi2 = 8.405, P = 0.015` vs exact `chi2(8) = 7.848, p = 0.448` (`8.405` gives `P = 0.015` only at wrong `df = 2`), with arm numerators summing to `82/154` rather than the printed total `76/154`. Codex Astra graded `LEVEL-3 ACCEPT` on the Stage-2 switching claim; Claude Opus downgraded to `LEVEL-2` because Stage 1's primary pregnancy result (`69.2%` vs `29.1%` vs `22.6%`) survives.
     - **`PMC10163645`** (*Heliyon*, 2023, `10.1016/j.heliyon.2023.e15741`, `TABLE_MEAN_SD_FLIP`): Table 3 post-extubation lactate (`1.31 ± 0.06` vs `1.86 ± 0.14`, `n = 33, 34`) prints `P = 0.189` vs Welch `p = 6.81e-25` under SD (`p = 0.00077` even under SE). Both labs unanimously graded `DOWNGRADE TO LEVEL-2` because the primary operating-room extubation endpoint (`31/33` vs `0/34`) survives.
   - **Strict Unanimous Cross-Lab Tally:** **`0` unanimous new Level-3 full-conclusion reversals** (empirically validating our calibration study's `0/50 = 0.0%` Level-3 False Omission Proportion at 68,206-article scale) and **`11` verified new Level-2 discrepancies** (0 prior reports, 0 Crossref/PubMed retractions or errata). Because zero papers reached unanimous Level-3 status, zero author right-of-reply emails were sent.

## Verified New `v2`-Only Discrepancies (`v1 = 0`, Non-Retracted, Previously Unreported)

| PMCID | Journal (Year) | DOI | `v2` Detector | Printed vs Recomputed | Reconciled Level |
|---|---|---|---|---|---|
| `PMC11924782` | *BMC Pediatrics* (2025) | `10.1186/s12887-024-05355-0` | `TABLE_ANOVA_FLIP` | Weight After `P = 0.006` vs ANOVA `F(2,95) = 0.742, p = 0.479` (Fig 2 vs Table 2 `196 g` mismatch) | Level-2 (Split: Astra L3 / Opus L2) |
| `PMC7840267` | *BioMed Res Int* (2021) | `10.1155/2021/8862282` | `TABLE_ANOVA_FLIP` | Stage-2 time `F = 39.88, P < 0.0001` vs `p = 0.145` (`0.537` conceivers); pregnancy `P = 0.015` vs `p = 0.448` | Level-2 (Split: Astra L3 / Opus L2) |
| `PMC10163645` | *Heliyon* (2023) | `10.1016/j.heliyon.2023.e15741` | `TABLE_MEAN_SD_FLIP` | Table 3 Lac `P = 0.189` vs Welch `p = 6.81e-25` (`p = 0.00077` even if SE) | Level-2 (Unanimous) |
| `PMC9301980` | *Clin Neuropharmacol* (2022) | `10.1097/wnf.0000000000000507` | `TABLE_ANOVA_FLIP` | Table 2 UPDRS-III 4-arm `F = 5.84, P = 0.039` vs `F(3,114) = 0.842, p = 0.474` | Level-2 |
| `PMC12855477` | *Front Med* (2026) | `10.3389/fmed.2025.1695970` | `TABLE_ANOVA_FLIP` | Table 5 GI- VT 3-arm `P < 0.001` vs `F(2,149) = 0.225, p = 0.799` | Level-2 |
| `PMC12391534` | *Cureus* (2025) | `10.7759/cureus.91147` | `TABLE_ANOVA_FLIP` | Table 10 satisfaction `P = 0.415` vs `F(2,117) = 23.49, p = 2.65e-09` | Level-2 |
| `PMC11193267` | *BMC Anesthesiol* (2024) | `10.1186/s12871-024-02596-5` | `TABLE_ANOVA_FLIP` | Table 2 Pneumoperitoneum `P = 0.871` vs `F(2,48) = 10.54, p = 0.00016` | Level-2 |
| `PMC13447328` | *Tech Coloproctol* (2026) | `10.1007/s10151-026-03362-0` | `TABLE_MEAN_SD_FLIP` | Table 2 SMIS `P = 0.86` vs `t = -5.97, p = 7.55e-07` | Level-2 |
| `PMC10154604` | *Front Endocrinol* (2023) | `10.3389/fendo.2023.1148832` | `TABLE_MEAN_SD_FLIP` | Table 6 OSAS Vascularity 6m `P = 0.923` vs `t = 3.59, p = 0.00053` | Level-2 |
| `PMC12217417` | *Res Nurs Health* (2025) | `10.1002/nur.22472` | `TABLE_MEAN_SD_FLIP` | Table 3 NIPS Before/after `z = -0.811, p = 0.724` vs `t = -14.33, p = 1.46e-23` | Level-2 |
| `PMC13602066` | *BJS Open* (2026) | `10.1093/bjsopen/zrag043` | `PCT_GT_100` | Table 1 Stage I,II `70 (851%)` out of `n = 82` (exact `85.4%`) | Level-2 |

## Visual Summary

![Retroactive v2 Clinical-Trial Resweep Card](figures/rct_v2_retroactive_resweep_card_v1.png)

## Reproducibility

```bash
# Independently recompute all 11 verified findings (Python 3 stdlib only, zero external dependencies)
python3 code/verify_resweep_findings.py

# Render the 4:3 editorial summary card from results/resweep_final_summary.json
python3 code/render_card.py
```

## License

Data, code, and reports released under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).
