# Clinical Trial Audit Pipeline Calibration Study (`rct_audit_calibration_2026`)

[![Zenodo DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25792394.svg)](https://doi.org/10.5281/zenodo.25792394)

Independent descriptive calibration of our unified deterministic PMC JATS XML clinical-trial auditing scanner (`code/scanner.py`, `v1` calibration implementation and `v2` development patch), answering three concrete questions: **how does the scanner perform on injected synthetic XML mutations, what is the empirical False Omission Proportion (`FOP = P(error | v1-unflagged)`) on 50 random unflagged archived papers, and can any reader verify six archive-listed Level-3 endpoint discrepancies directly in Python with zero AI trust?**

## Scope & Sampling Frame

- **Scanner calibrated:** `code/scanner.py` (`v1`) is a unified calibration implementation combining the table detectors from `longevity_nutrition_rct_audit_2026` (with a `0.015` CI margin tolerance) and `INLINE_2X2_FLIP` from `respiratory_sepsis_rct_audit_2026` (Fisher and Pearson on the inline branch). Individual historical domain audits used domain-specific screening variants (for example, `pediatrics_fertility_rct_audit_2026/results/screen_hits.jsonl:506` flagged `PMC10553160` on its own domain screen, whereas unified `v1` missed it because Table 1's header/caption/footnote omitted `"SD"`).
- **Archive frame (descriptive census, not a population-wide RCT denominator):** Retained on-disk PMC JATS XML archive across `respiratory_sepsis_rct_audit_2026` (`1,884` XMLs) and `pediatrics_fertility_rct_audit_2026` (`325` XMLs), with `6` shared PMCIDs = **`2,203` unique XMLs** (combined full source manifests = `9,490` distinct PMCIDs; file retention in the source archives depended in part on earlier screening flags and registry links). This retained archive includes `59` pediatrics meta-analyses and `2` trial protocols in the Test 2 sample (`PMC7326344`, `PMC10953165`).
- **Exact `v1` archive cross-tabulation (`N = 2,203`):** `770` papers (`35.0%`) are `v1`-flagged (`18` previously listed L2, `3` listed L3, `749` unlisted) and `1,433` papers (`65.0%`) are `v1`-unflagged (`3` previously listed L2, `2` listed L3 from historical domain screens, `1,428` unlisted). Overall archive listed shares: `26 / 2,203 = 1.18%` (95% CI: `0.8%-1.7%`) for L2/L3 and `5 / 2,203 = 0.23%` (95% CI: `0.1%-0.5%`) for L3.

## Key Findings

1. **Test 1: Conditional Synthetic XML Mutation Diagnostic (`N = 100` `v1`-unflagged archive XMLs, 50 mutated across 5 classes + 50 untouched controls, `seed = 20261230`):**
   - Scored by **strict matching-detector new-flag recovery** (subtracting any pre-existing baseline flags on pristine XML and requiring the intended detector class, not incidental warnings). Both `v1` and `v2` scores are conditional development diagnostics on this 100-file benchmark (preselecting `v1`-unflagged originals guarantees 0 `v1` control flags).
   - **Unified `v1` Calibration Scanner (strict matching recovery):** `TP = 30`, `FP = 0`, `FN = 20`, `TN = 50` -> **Precision = 100.0%**, **Recall = 60.0%** (95% Clopper-Pearson CI: `45.2%-73.6%`), **F1 = 75.0%** (any-new-flag recall: `31/50 = 62.0%`, where `PMC8652603` triggered incidental count/percentage warnings rather than a duplicate-column flag).
   - **Where `v1` recovered 100%:** `10/10` flipped 2x2 p-values, `10/10` CI-outside-point-estimate errors, `5/5` non-integer `k/n` percentage mismatches, and `5/5` 2-arm labeled `mean +/- SD` t-test flips.
   - **Where `v1` had blind spots (remediated in `v2`):** `0/5` impossible `>100%` percentages (`max(pct) <= 100` guard), `0/5` 3-arm summary-statistic ANOVA stress rows (`v1` only parsed 2-arm tables; note: 2 of the 5 source tables are compatible with one-way ANOVA [`PMC7817311` explicitly specifies one-way ANOVA; `PMC9597160` specifies ANOVA], 1 is ambiguous [`PMC13184453` permits ANOVA or Kruskal-Wallis], and 2 use other contrasts or models [`PMC9474493` compares 2 of 3 arms; `PMC12535129` names two-way ANOVA]), and `0/10` direct duplicate-column hits (`v1` only checked duplicated rows).
   - **Remediated `v2` Development Patch (same 100 XMLs, strict matching recovery):** `TP = 46`, `FP = 1`, `FN = 4`, `TN = 49` -> **Precision = 97.9%**, **Recall = 92.0%** (95% CI: `80.8%-97.8%`), **F1 = 94.8%** (`6/10` direct `DUPLICATED_COLUMN` hits; 4 multi-header tables missed). The single `v2` untouched-control flag (`PMC10553160`) is a verified pre-existing Level-2 error (`t = -6.435`, pooled `p = 2.25e-09`, Welch `p = 2.44e-09` vs printed `P = .304`).

2. **Test 2: Seeded, Lead-Informed Audit of `N = 50` `v1`-Unflagged Archive Papers (`seed = 20261230`):**
   - Two independent cross-lab auditors (Claude Opus on 162 dossier tables / 2,710 rows; GPT-6.3 Astra on all 163 XML table elements, 2,864 rows, and 2,508 paragraphs) audited 50 random `v1`-unflagged originals (`48/50` overlap the Test 1 source pool, audited strictly unmutated; both auditors were blind to external verdicts and given the 3 relaxed-script leads). All counts are derived programmatically from the finding-level ledger [`results/test2_reconciliation_ledger.json`](results/test2_reconciliation_ledger.json).
   - This sample directly measures the **False Omission Proportion (`FOP = P(error | v1-unflagged)`)** in the `v1`-unflagged archive stratum (no population-wide prevalence extrapolation is claimed because the 749 unlisted `v1`-flagged papers are not independently adjudicated here):
     - **Level-3 Primary Conclusion Reversals:** **0 / 50 (`0.0%`, 95% Clopper-Pearson CI: `0.0%-7.1%`)**, unanimous across both labs.
     - **Unanimous Cross-Lab Table-Flip Level-2 Miss:** **1 / 50 (`2.0%`, 95% CI: `0.1%-10.6%`)** (`PMC10553160`, `P = .304` vs pooled `p = 2.25e-09` / Welch `p = 2.44e-09`).
     - **Opus Raw Register Reconciliation (`9 / 50 = 18.0%`, 95% CI: `8.6%-31.4%`):** `1` verified shared table flip (`PMC10553160`), `1` real baseline reporting discrepancy with disputed severity (`PMC8071399`, reversed interval `0.9 (0.6, 0.1)`, graded L2 by Opus and L1 by Astra), and `7` automated regex false positives (e.g., `mean (SD)` birthweight/FEV1, median IQR, European decimal commas, patient-day denominator, and negative sedation change score).
     - **GPT-6.3 Astra Verified Material Level-2 Misses:** **11 / 50 (`22.0%`, 95% CI: `11.5%-36.0%`)** across all 50 papers (**11 / 48 = `22.9%`**, 95% CI: `12.0%-37.3%` excluding the 2 L0 protocols), or **7 / 50 (`14.0%`, 95% CI: `5.8%-26.7%`)** in a sensitivity analysis excluding 4 secondary/single-timepoint items (`PMC12020190` `p = 3.52`, `PMC13057382` ineffective-efforts CI, `PMC7801792` per-embryo RR, `PMC5857106` recurrence CI). Examples include `p = 3.52` in `PMC12020190`, impossible binned mean `0.72 +/- 0.80` (minimum `0.7325`) in `PMC12093656`, and incompatible table-vs-text hospitalization means in `PMC11319030`.

3. **Test 3: Zero-AI Human Verification Pack ([`HUMAN_SPOTCHECK.md`](HUMAN_SPOTCHECK.md)):**
   - Normalized PMC JATS XML transcriptions, copy-paste Python one-liners, and neutral plain-English verdicts for 6 archive-listed Level-3 endpoint discrepancies (`10.1186/s13019-024-02699-7`, `10.1002/wjs.12676`, `10.1186/s13006-024-00635-y`, `10.1186/s40001-025-02341-9`, `10.7759/cureus.14268`, `10.1038/s41598-025-86734-0`). Run `python3 code/verify_spotcheck_6.py` offline (Python 3 stdlib only).

## Test 1: Synthetic Injection-Recovery Diagnostic (`N = 100`, Strict Matching Recovery)

| Error Class | Injected (`n`) | `v1` Calibration TP | `v1` Recall | `v2` Dev-Patch TP | `v2` Recall | Root Cause of `v1` Misses |
|---|---:|---:|---:|---:|---:|---|
| Flipped 2x2 p-value | 10 | 10 | 100.0% | 10 | 100.0% | None |
| CI outside point estimate | 10 | 10 | 100.0% | 10 | 100.0% | None |
| Impossible `>100%` or non-integer `k/n` | 10 | 5 | 50.0% | 10 | 100.0% | `v1` `max(pct) <= 100` guard skipped 5/5 `>100%` |
| Flipped 2-arm t-test / 3-arm ANOVA stress p | 10 | 5 | 50.0% | 10 | 100.0% | `v1` only parsed 2-arm tables (missed 5/5 3-arm rows) |
| Duplicated table column | 10 | 0 | 0.0% | 6 | 60.0% | `v1` checked duplicated rows, not columns |
| Untouched Negative Controls | 50 | 0 FP (50 TN) | -- | 1 FP* (49 TN) | -- | *`PMC10553160` is a verified pre-existing Level-2 error |
| **Overall (`N = 100`)** | **50 mut / 50 ctrl** | **30 TP / 0 FP** | **60.0% Rec / 100.0% Prec / 75.0% F1** | **46 TP / 1 FP** | **92.0% Rec / 97.9% Prec / 94.8% F1** | Strict matching-detector new-flag recovery |

## Test 2: Blind Unflagged False Omission Proportion (`N = 50`, `seed = 20261230`)

| Reviewer / Severity Scope | Unflagged Misses | FOP (%) | Exact 95% Clopper-Pearson CI |
|---|---:|---:|---:|
| Level-3 Primary Conclusion Reversal (Opus + Astra unanimous) | 0 / 50 | 0.0% | 0.0%-7.1% |
| Level-2 Unanimous Table Flip (Opus + Astra: `PMC10553160`) | 1 / 50 | 2.0% | 0.1%-10.6% |
| Level-2 Opus Raw Register (1 shared + 1 disputed + 7 regex FPs) | 9 / 50 | 18.0% | 8.6%-31.4% |
| Level-2 Astra Sensitivity (excl. 4 secondary/timepoint items) | 7 / 50 | 14.0% | 5.8%-26.7% |
| Level-2 Astra Full Material Outcome Errors | 11 / 50 | 22.0% | 11.5%-36.0% |
| Level-2 Astra Full Material (excl. 2 L0 protocols) | 11 / 48 | 22.9% | 12.0%-37.3% |

## Visual Summary

![RCT Audit Calibration Card](figures/calibration_card_v1.png)

## Reproducibility

```bash
# Verify 6 archive-listed Level-3 endpoint discrepancies offline (Python 3 stdlib only)
python3 code/verify_spotcheck_6.py

# Re-run Test 1 synthetic XML injection-recovery diagnostic (N = 100)
# Requires sibling archives:
#   ../respiratory_sepsis_rct_audit_2026/raw_sources/PMC*.xml
#   ../pediatrics_fertility_rct_audit_2026/raw_sources/PMC*.xml
python3 code/test1_injection_recovery.py

# Recompute archive census, exact Clopper-Pearson 95% CIs, and ledger-derived Test 2 FOP
# Requires the sibling raw_sources/PMC*.xml and results/verified_findings.json files above
python3 code/compute_calibration_summary.py
```

## License

Data, code, and reports released under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).
