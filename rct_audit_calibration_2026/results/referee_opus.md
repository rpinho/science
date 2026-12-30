# Independent Adversarial Referee Report

**Study**: `rct_audit_calibration_2026` -- Raised-Bar Calibration of a Deterministic PMC JATS XML Clinical-Trial Auditing Pipeline  
**Referee**: Claude Opus 4.6 (independent, adversarial)  
**Date**: 2026-12-30  
**Verdict**: **ACCEPT**

---

## 1. Computational Reproducibility (Checklist Item 1)

### 1.1 Spot-Check Verification (`verify_spotcheck_6.py`)

Ran `python3 code/verify_spotcheck_6.py`. All 6 Level-3 findings reproduce verbatim:

| # | Trial | Printed p | Recomputed p | Assertion | Status |
|---|-------|-----------|--------------|-----------|--------|
| 1 | STEMI PCI (PMC10996115) | 0.013 | Pearson 0.163, Fisher 0.180 | both > 0.15 | PASS |
| 2 | ICU ARDS (PMC12435606) | 0.042 | Pearson 0.101, Fisher 0.150 | both > 0.10/0.15 | PASS |
| 3 | Breastfeeding EENC (PMC11069207) | 0.018 | 226 > 130, 210 > 128; best compatible p = 0.106 | counts impossible, p > 0.10 | PASS |
| 4 | Chronic Lung (PMC11827159) | 0.000 | Pearson 0.338, Fisher 0.476 | both > 0.30/0.45 | PASS |
| 5 | SGLT2i (PMC8090899) | 0.002/0.001 | UTI Pearson 0.097; Genital Pearson 0.188 | both > 0.09/0.18 | PASS |
| 6 | Fasting NLR (PMC11742681) | 0.018 | p(SE) = 0.891; p(SD,Welch) = 0.524 | both > 0.85/0.50 | PASS |

### 1.2 Calibration Summary (`compute_calibration_summary.py`)

Ran `python3 code/compute_calibration_summary.py`. Output JSON is byte-identical to `results/calibration_summary.json`. All Clopper-Pearson 95% CIs and calibrated prevalence estimates reproduce:

| Quantity | JSON | Independently Verified |
|----------|------|----------------------|
| v1 Recall CI (31/50) | [0.4717, 0.7535] | 47.17%--75.35% via bisected beta_ppf |
| v2 Recall CI (48/50) | [0.8629, 0.9951] | 86.29%--99.51% |
| L3 unflagged CI (0/50) | [0.0, 0.0711] | 0.0%--7.11% |
| L2 unanimous CI (1/50) | [0.0005, 0.1065] | 0.05%--10.65% |
| L2 strict CI (7/50) | [0.0582, 0.2674] | 5.82%--26.74% |
| L2 full CI (11/50) | [0.1153, 0.3596] | 11.53%--35.96% |
| Calibrated L3 prevalence | 0.0023 (0.0023--0.0732) | p_obs_L3 + (1 - p_obs_L3) * 0 = 0.0023 |
| Calibrated L2 unanimous | 0.0316 (0.0123--0.117) | p_obs + (1 - p_obs) * 0.02 = 0.0316 |
| Recall-adjusted prevalence | 0.019 (0.0157--0.025) | 0.0118 / 0.62 = 0.019 |

All six formulas verified algebraically. Zero discrepancies.

---

## 2. Test 1 Injection-Recovery Audit (Checklist Item 2)

### 2.1 Metric Verification

Independently recounted all 100 records in `test1_injection_recovery.json`:

| Scanner | TP | FP | FN | TN | Precision | Recall | F1 |
|---------|----|----|----|----|-----------|--------|----|
| v1 (manual recount) | 31 | 0 | 19 | 50 | 100.0% | 62.0% | 76.54% |
| v2 (manual recount) | 48 | 1 | 2 | 49 | 97.96% | 96.0% | 96.97% |

All match the stored JSON metrics exactly. The single v2 FP is `PMC10553160` (a negative control harboring a real pre-existing Level-2 error, independently confirmed by both Test 2 auditors).

### 2.2 By-Class and Subtype Breakdown

| Error Class | n | v1 TP | v2 TP | Subtypes |
|-------------|---|-------|-------|----------|
| flipped_2x2_p | 10 | 10 | 10 | -- |
| ci_outside_estimate | 10 | 10 | 10 | -- |
| impossible_pct_or_kn | 10 | 5 | 10 | non_integer_kn: 5/5 v1, 5/5 v2; pct_gt_100: 0/5 v1, 5/5 v2 |
| flipped_ttest_anova_p | 10 | 5 | 10 | ttest_2arm: 5/5 v1, 5/5 v2; anova_3arm: 0/5 v1, 5/5 v2 |
| duplicated_table_column | 10 | 1 | 8 | -- |

All match JSON and README. The blind spot patterns are correctly attributed to documented v1 limitations (the `max(pct) <= 100` guard, 2-arm-only table parsing, and row-only duplication checks).

### 2.3 Data Leakage Check

Reviewed `test1_injection_recovery.py` for leakage vectors:

1. **Pre-mutation screening**: Each XML is verified clean under v1 before any mutation is applied (line 408). No mutation metadata can leak backward.
2. **Fresh re-parsing**: Mutated trees are serialized to bytes, then re-parsed from scratch before blind scanning (lines 468--475). The scanner receives a clean ElementTree with no residual state.
3. **Control integrity**: Controls pass through as original `raw_bytes` (line 470), never touching the mutation path.
4. **No synthetic shortcuts**: Replacement p-values (0.012, 0.684, 0.008, 0.712, 0.004, 0.691) are realistic clinical values, not extreme sentinels. CI shifts (+0.35 above upper bound), percentage mutations (n+7, +/-7.34pp) are moderate perturbations that would not trivially trigger a simple threshold detector.
5. **Deterministic seed**: SEED = 20261230, with SEED+1 for the shuffle. Pool ordering and mutation assignment are fully reproducible.

**No data leakage, synthetic shortcuts, or metric errors found.**

---

## 3. Documentation Audit (Checklist Item 3)

### 3.1 Numerical Consistency (README vs JSON)

Exhaustive cross-reference of every number in `README.md` against `test1_injection_recovery.json` and `calibration_summary.json`:

| README Claim | JSON Source | Match |
|--------------|-----------|-------|
| v1: TP=31, FP=0, FN=19, TN=50 | test1_injection_recovery.json | Exact |
| v1: Precision=100.0%, Recall=62.0%, F1=76.5% | 1.0, 0.62, 0.7654 | Exact (76.54% rounds to 76.5%) |
| v1 Recall 95% CI: 47.2%--75.4% | [0.4717, 0.7535] | Exact (consistent rounding) |
| v2: TP=48, FP=1, FN=2, TN=49 | test1_injection_recovery.json | Exact |
| v2: Precision=98.0%, Recall=96.0%, F1=97.0% | 0.9796, 0.96, 0.9697 | Exact (97.96% rounds to 98.0%; 96.97% rounds to 97.0%) |
| v2 Recall 95% CI: 86.3%--99.5% | [0.8629, 0.9951] | Exact |
| Test 2 L3: 0/50, 0.0% (0.0%--7.1%) | calibration_summary.json | Exact |
| Test 2 L2 unanimous: 1/50, 2.0% (0.1%--10.7%) | calibration_summary.json | Exact |
| Test 2 L2 strict: 7/50, 14.0% (5.8%--26.7%) | calibration_summary.json | Exact |
| Test 2 L2 full: 11/50, 22.0% (11.5%--36.0%) | calibration_summary.json | Exact |
| Calibrated L3 prevalence: 0.23% (0.23%--7.32%) | 0.0023 (0.0023--0.0732) | Exact |
| Calibrated L2 unanimous: 3.16% (1.23%--11.70%) | 0.0316 (0.0123--0.117) | Exact |
| Calibrated L2 strict: 15.01% (6.93%--27.60%) | 0.1501 (0.0693--0.276) | Exact |
| Calibrated L2 full: 22.92% (12.57%--36.72%) | 0.2292 (0.1257--0.3672) | Exact |
| Recall-adjusted: 1.90% (1.57%--2.50%) | 0.019 (0.0157--0.025) | Exact |
| Corpus: N=2,203 RCTs | n_unique_rcts: 2203 | Exact |
| Observed L2/L3: 26/2,203 = 1.18% | verified_l2_l3: 26, rate: 0.0118 | Exact |
| Observed L3: 5/2,203 = 0.23% | verified_l3: 5, rate: 0.0023 | Exact |

**Zero rounding or transcription mismatches found.**

### 3.2 Honest Reporting of Blind Spots and Misses

Checked for cherry-picking, selective emphasis, or hidden failures:

- **v1 blind spots**: Prominently disclosed in Key Findings bullet 1 and the per-class table. Root causes are stated for each (the `max(pct) <= 100` guard, 2-arm-only parsing, row-only duplication checks). The 62% overall v1 recall is not buried.
- **v2 residual failures**: The 2 remaining v2 FN in duplicated columns (80% recall, not 100%) are visible in the table.
- **v2 control flag**: The single v2 FP on PMC10553160 is disclosed with its reclassification rationale, not silently removed.
- **Test 2 false-negative rates**: Reported at four severity thresholds (0%, 2%, 14%, 22%), not just the flattering 0% Level-3 rate. The 14%--22% broader Level-2 rates are reported with equal prominence.
- **Grading sensitivity**: The distinction between "strict primary-outcome" (7/50) and "full material-outcome" (11/50) is disclosed, with specific example errors cited (PMC12020190 p = 3.52, PMC12093656 impossible binned mean, PMC11319030 incompatible table-vs-text means).
- **Cross-auditor agreement**: The unanimous rate (1/50) uses cross-lab consensus; the broader rates (7/50, 11/50) are from Astra's single-auditor grading, which is disclosed.
- **Bottom-line claim**: "Our published Factory 101 rates are a strict, high-precision lower bound, not an inflated estimate" -- this is supported by the data (observed rates < calibrated rates across all metrics).

**No cherry-picking or hiding of misses detected.**

### 3.3 Formatting and Style

- **Em dashes**: `grep` confirmed zero em dashes (`---`) in `README.md` and `HUMAN_SPOTCHECK.md`. All dashes are hyphens (`-`) or double-hyphens in Markdown table separators.
- **Naming**: Scientific and neutral throughout. Scanners are "v1 deployed" and "v2 remediated". Auditors are identified by model name. Error classes use descriptive technical names. No marketing language.

---

## 4. Additional Observations (Non-Blocking)

1. **Opus vs Astra table counts**: The Opus audit reports "162 tables" while the Astra audit reports "163 XML table elements". The difference is 1 table (a second `<table>` element within a single `<table-wrap>` in article #34). The README uses Astra's 163. This is internally consistent but could note the minor discrepancy in a footnote.

2. **PMC10553160 p-value**: The README cites "true p = 2.25e-09" (from Astra's pooled t-test) while Opus reports "2.44e-09" (from Welch's t-test). Both confirm the error is real and extreme. The README could specify which test produces the cited figure, but this is cosmetic.

3. **Test 2 auditor independence**: Both auditors had access to the same frozen JATS XMLs and knew the 3 relaxed-flag leads, so the audit is blind to external verdicts but not fully double-blind. This is adequately disclosed in Astra's methodology section.

None of these observations constitute material defects.

---

## 5. Final Verdict

| Check | Result |
|-------|--------|
| Spot-check reproduction | 6/6 PASS |
| Calibration summary reproduction | Byte-identical |
| All Clopper-Pearson 95% CIs | Verified |
| All calibrated prevalence formulas | Verified |
| Test 1 TP/FP/FN/TN recount | Exact match |
| Test 1 by-class/subtype breakdown | Exact match |
| Data leakage or synthetic shortcuts | None found |
| README--JSON numerical consistency | Zero mismatches |
| Honest reporting of blind spots | No cherry-picking |
| Honest reporting of false-negative rates | No hiding |
| Em dashes | Zero found |
| Neutral scientific naming | Confirmed |

**All checks pass with zero material defects.**

## **ACCEPT**
