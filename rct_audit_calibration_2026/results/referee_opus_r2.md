# Independent Adversarial Referee Report -- Round 2

**Study**: `rct_audit_calibration_2026` -- Calibration of a Deterministic PMC JATS XML Clinical-Trial Auditing Pipeline  
**Referee**: Claude Opus 4.6 (independent, adversarial)  
**Date**: 2026-12-30  
**Round**: 2 (following cross-lab Round 1 critique from GPT-6.3 Astra)  
**Verdict**: **ACCEPT**

---

## Round 1 Revisions Verified

The Round 1 Astra referee report (verdict: REVISE) raised five substantive methodological critiques. Each is addressed below with the specific evidence of resolution.

### R1-1. Stratum-Weighted False Omission Proportion (FOP)

**R1 critique**: The prevalence formula `p_obs + (1 - p_obs) * k/50` extrapolated the unflagged-sample rate to the entire archive including 749 flagged-but-unlisted papers. The correct approach weights each stratum by its population share.

**Resolution**: `compute_calibration_summary.py:108-125` now implements proper stratum weighting:

```
archive_floor = (verified_in_flagged / N_archive) + (N_unflagged / N_archive) * FOP
```

Where `w_unflagged = 1,433 / 2,203 = 0.650477`. Verified for all five rows:

| Row | FOP (k/n) | Flagged floor | Stratum floor | JSON | Match |
|-----|-----------|---------------|---------------|------|-------|
| L3 (0/50) | 0.0% | 3/2203 = 0.136% | 0.14% | 0.14 | Exact |
| L2 unan (1/50) | 2.0% | 21/2203 = 0.953% | 2.25% | 2.25 | Exact |
| Astra sens (7/50) | 14.0% | 21/2203 = 0.953% | 10.06% | 10.06 | Exact |
| Astra full (11/50) | 22.0% | 21/2203 = 0.953% | 15.26% | 15.26 | Exact |
| Astra non-prot (11/48) | 22.9% | 21/2203 = 0.953% | 15.86% | 15.86 | Exact |

The withdrawn claims ("calibrated true prevalence", "recall-adjusted", "1.90%") do not appear in any revised file. The README now labels these as "Stratum-Weighted Archive Lower Bounds" with the explicit stratum partition (770 flagged / 1,433 unflagged) and correctly uses "False Omission Proportion (FOP = P(error | v1-unflagged))" terminology throughout.

**Status: RESOLVED.**

### R1-2. Five Validated Independent-Arm ANOVA Targets

**R1 critique**: All five original ANOVA targets were invalid (pre/post repeated measures, nested parent totals, count cells misread as means, non-parametric tests).

**Resolution**: `test1_injection_recovery.py:188-256` now enforces strict validation:

- Excludes pre/post, repeated-measures, timepoint, crossover headers (line 200-201)
- Excludes Kruskal-Wallis/Friedman tests (line 205-206)
- Requires exactly one `n = X` per arm column header (line 208)
- Requires 3-4 distinct arm labels after excluding totals (lines 213-218)
- Excludes categorical row labels (sex, gender, count, smoke, etc.) (line 229)
- **Strictly requires explicit +/- or +/- in every arm cell** (line 237) -- prevents count(%) cells being parsed as means

The five new ANOVA targets in `test1_injection_recovery.json` are:

| PMCID | Arms | Row | true p | Injected p | v2 Recovery |
|-------|------|-----|--------|------------|-------------|
| PMC9474493 | 14-Day BQT (102) / MIT (99) / CTT (581) | Age, yr | 0.404 | 0.004 | TABLE_ANOVA_FLIP |
| PMC12535129 | PEEP0 (40) / PEEP5 (40) / PEEP10 (40) | GI | 1.000 | 0.004 | TABLE_ANOVA_FLIP |
| PMC9597160 | Acupuncture (26) / Sham (24) / SOC (22) | Age (mean +/- SD) | 0.483 | 0.004 | TABLE_ANOVA_FLIP |
| PMC7817311 | Group A (28) / B (30) / C (30) | Age (years) | 0.910 | 0.004 | TABLE_ANOVA_FLIP |
| PMC13184453 | 0.1 mg/(kg*h) (11) / 0.2 (12) / 0.4 (11) | RASS % time | 0.629 | 0.004 | TABLE_ANOVA_FLIP |

I independently verified PMC9597160 against the source XML: Table 1 "Baseline characteristics" with headers `Acupuncture(n = 26)`, `Sham(n = 24)`, `SOC(n = 22)`, `p value`; row `Age (mean +/- SD)` with cells `69.2 +/- 10.1`, `70.7 +/- 8.1`, `67.4 +/- 9.3`, `0.47`. This is a genuine 3-arm independent-groups RCT baseline table. All five targets have distinct treatment-group headers with no pre/post structure, no nested parent totals, and all cells contain explicit +/- notation. None of the five PMCIDs overlap with the R1 problematic set (PMC9060133, PMC6134472, PMC11590700, PMC12165995, PMC7533165).

v1 recovery: 0/5 (correctly shows the 2-arm-only blind spot). v2 recovery: 5/5, each with exactly 1 new `TABLE_ANOVA_FLIP` flag.

**Status: RESOLVED.**

### R1-3. Strict New-Flag Recovery

**R1 critique**: "Any flag counts as recovery" inflated v2 metrics because some mutated papers already triggered v2 on pristine XML. Three specific papers (PMC9060133, PMC6134472, PMC13091607) had pre-existing v2 flags.

**Resolution**: `test1_injection_recovery.py:496-516` now computes baseline flags on the pristine (unmutated) XML for both v1 and v2, constructs a signature set `{(detector, table, row, paragraph)}` for each, and counts only *new* flags (those not in the baseline set) as recovery:

```python
v1_new = [f for f in v1_flags if (f["detector"], ...) not in v1_base_sig]
v2_new = [f for f in v2_flags if (f["detector"], ...) not in v2_base_sig]
```

For mutated papers: `flagged = len(v2_new) > 0` (strict new-flag only).  
For controls: `flagged = len(v2_flags) > 0` (any flag is a valid FP).

The v2 metrics changed from R1 (TP=48, FP=1, FN=2) to the revised (TP=47, FP=1, FN=3, TN=49), reflecting 1 paper whose only v2 flags were pre-existing. The JSON records include `n_new_flags` and `new_detectors` for full transparency. README line 47 explicitly states "Strict new-flag recovery required."

**Status: RESOLVED.**

### R1-4. Single-Rounded Confidence Intervals

**R1 critique**: Double-rounding produced 75.4% and 10.7% instead of the correct 75.3% and 10.6% (rounding 0.753499 and 0.106470 through an intermediate 4-decimal step).

**Resolution**: `compute_calibration_summary.py` now rounds once from full precision:

- v1 Recall 95% CI: `[0.471749, 0.753499]` -> `[47.2%, 75.3%]` (single round, was 75.4%)
- L2 unanimous FOP 95% CI: `[0.000506, 0.106470]` -> `[0.1%, 10.6%]` (single round, was 10.7%)

Both corrected values appear in README and JSON. All other CI endpoints were already correctly single-rounded and remain unchanged.

**Status: RESOLVED.**

### R1-5. Neutral Spot-Check Wording

**R1 critique**: "RANDOM NOISE" language in the verification pack was non-neutral; a non-significant test does not establish absence of an effect.

**Resolution**: `HUMAN_SPOTCHECK.md` and `verify_spotcheck_6.py` now use specific, factual verdicts:

- "NOT SUPPORTED BY DISPLAYED COUNTS (NON-SIGNIFICANT)" (spots 1, 2, 4, 5)
- "IMPOSSIBLE COUNTS (EXCEED GROUP SIZE)" (spot 3)
- "INTERNALLY INCONSISTENT (NON-SIGNIFICANT UNDER DISPLAYED ERROR BARS)" (spot 6)

`grep -ri "random noise"` across all project files returns zero hits. All verdicts describe what the data show rather than making claims about absence of effects.

**Status: RESOLVED.**

---

## Independent Verification Checks

### V1. Computational Reproducibility

| Script | Result |
|--------|--------|
| `python3 code/verify_spotcheck_6.py` | 6/6 assertions PASS, all recomputed p-values match within rounding |
| `python3 code/compute_calibration_summary.py` | Output byte-identical to stored `results/calibration_summary.json` |

### V2. README-JSON Numerical Consistency

Exhaustive cross-reference of every number in `README.md` against both JSON files:

| README Claim | JSON Value | Match |
|---|---|---|
| v1: TP=31, FP=0, FN=19, TN=50 | test1: same | Exact |
| v1: Precision=100.0%, Recall=62.0%, F1=76.5% | 1.0, 0.62, 0.7654 | Exact (76.54 -> 76.5) |
| v1 Recall CI: 47.2%-75.3% | [0.471749, 0.753499] | Exact (single-rounded) |
| v2: TP=47, FP=1, FN=3, TN=49 | test1: same | Exact |
| v2: Precision=97.9%, Recall=94.0%, F1=95.9% | 0.9792, 0.94, 0.9592 | Exact |
| v2 Recall CI: 83.5%-98.7% | [0.834518, 0.987451] | Exact |
| L3 FOP: 0/50, 0.0% (0.0%-7.1%) | summary: same | Exact |
| L2 unan FOP: 1/50, 2.0% (0.1%-10.6%) | summary: same | Exact |
| Astra sens FOP: 7/50, 14.0% (5.8%-26.7%) | summary: same | Exact |
| Astra full FOP: 11/50, 22.0% (11.5%-36.0%) | summary: same | Exact |
| Astra non-prot FOP: 11/48, 22.9% (12.0%-37.3%) | summary: same | Exact |
| All 5 stratum-weighted floors and CIs | summary: same | Exact |
| Archive: 2,203 unique, 770 flagged, 1,433 unflagged | summary: same | Exact |
| By-class TP/recall in Test 1 table | test1 by_class: same | Exact |

**Zero rounding or transcription mismatches.**

### V3. Test 1 By-Class and Subtype Verification

| Class | n | v1 TP | v2 TP | JSON | Match |
|---|---|---|---|---|---|
| flipped_2x2_p | 10 | 10 | 10 | same | Exact |
| ci_outside_estimate | 10 | 10 | 10 | same | Exact |
| impossible_pct_or_kn | 10 | 5 (0 pct_gt_100 + 5 non_int_kn) | 10 | same | Exact |
| flipped_ttest_anova_p | 10 | 5 (5 ttest + 0 anova) | 10 (5+5) | same | Exact |
| duplicated_table_column | 10 | 1 | 7 | same | Exact |
| Controls | 50 | 0 FP (50 TN) | 1 FP (49 TN) | same | Exact |

### V4. Formatting and Editorial

- **Em dashes**: `grep -c '---'` returns 0 in both README.md and HUMAN_SPOTCHECK.md.
- **Withdrawn claims**: `grep -ri "random noise\|calibrated true prevalence\|recall.adjusted\|1\.90%"` returns zero hits across all revised files.
- **Neutral language**: All verdicts are specific and factual. Scanner versions labeled "v1 calibration" and "v2 development remediation check."
- **Disclosure**: v1 blind spots, v2 residual failures, Opus 9/50 raw register, audit leads, sample overlap, protocols -- all disclosed prominently.

---

## Non-Blocking Observations

1. **Heterogeneous stratum-floor components**: The L2 stratum-weighted rows all use `flagged_l2_l3 = 21` as the flagged-stratum numerator, while the FOP denominators measure progressively broader L2 definitions (unanimous table-flip, sensitivity, full material). This makes each row a valid lower bound on "total L2+ archive errors" rather than a category-specific bound. The interpretation is correct as stated ("archive lower bounds") but a footnote noting that the flagged-stratum contribution counts all verified L2+ findings, not just the specific sub-category, would clarify this for readers comparing rows.

2. **ANOVA target age rows**: Four of the five ANOVA targets are baseline "Age" rows. These are valid independent-arm one-way ANOVA targets, but they test scanner recovery on a narrow slice of clinical variables. A future held-out evaluation could diversify the target variable types (clinical outcomes, lab values, efficacy endpoints).

3. **Spot-check 6 (NLR ANCOVA)**: The recomputed `p = 0.891` assumes independent SE and df=42, not baseline-adjusted ANCOVA. The script notes this limitation inline ("mean +/- SE") and the HUMAN_SPOTCHECK.md verdict correctly says "INTERNALLY INCONSISTENT (NON-SIGNIFICANT UNDER DISPLAYED ERROR BARS)" rather than claiming to reconstruct the exact ANCOVA. This is adequate.

None of these observations constitute material defects.

---

## Final Checklist

| Check | Result |
|-------|--------|
| R1-1: Stratum-weighted FOP | RESOLVED -- formula correct, all 5 rows verified |
| R1-2: 5 validated ANOVA targets | RESOLVED -- all 5 are genuine independent-arm, source-verified |
| R1-3: Strict new-flag recovery | RESOLVED -- baseline subtraction implemented, v2 metrics adjusted |
| R1-4: Single-rounded CIs | RESOLVED -- 75.3% and 10.6% correct |
| R1-5: Neutral wording | RESOLVED -- zero "RANDOM NOISE", all verdicts factual |
| Spot-check reproduction | 6/6 PASS |
| Calibration summary reproduction | Byte-identical |
| README-JSON consistency | Zero mismatches |
| Honest reporting of blind spots | Confirmed |
| Test 1 recount | Exact match |
| Withdrawn claims removed | Confirmed |
| Em dashes | Zero |

**All five Round 1 critiques resolved. All verification checks pass with zero material defects.**

## **ACCEPT**
