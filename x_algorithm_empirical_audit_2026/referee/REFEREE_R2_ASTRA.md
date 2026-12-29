# Round 2 Independent Referee Report

**Recommendation: Accept with required edits.**

The revision substantially resolves the principal Round 1 methodological defects. The empirical analysis is reproducible and scientifically useful as an exploratory observational study. Several publication claims still require correction.

## 1. Independent verification

I executed `python3 src/run_audit.py && python3 src/build_report.py` in an isolated `/tmp` copy using Python 3.15.2 and NumPy 2.5.5. No repository files were modified.

| Verification | Result |
|---|---|
| Regenerated `audit_summary.json` | **Byte-identical** |
| Regenerated `REPORT.md` | **Byte-identical** |
| Within-author FE slopes and partial F-statistics | PASS |
| All 25 permutation tests, including sensitivities | PASS |
| BH-FDR and Bonferroni corrections | PASS |
| Binary and joint clustered bootstrap intervals | PASS |
| LOAO and seven-fold LONO flip counts | PASS |
| Paired replies, 191 media / 2,181 text across 42 creators | PASS |
| Complete numerical synchronization | **PARTIAL** |

Independent calculations reproduced all seven joint-model coefficients.

## 2. Privacy

**Round 1's principal disclosure mechanisms are remediated.** Continuous gaps, exact hours, per-post engagement ratios, timestamp-derived placebos and personal filesystem paths are absent. Metric rounding is correct. Row ordering is consistent with shuffling, although the withheld upstream process prevents definitive verification.

Residual linkage risk remains. All 140 creators have distinct joint format/hour-block frequency profiles. This establishes uniqueness within the sample, without demonstrating successful re-identification.

Retain the pseudonymization disclosure and replace “prevent re-identification” with “reduce re-identification risk.”

## 3. Required corrections

1. **Numerical synchronization.** `build_report.py` still hard-codes several headline statistics. The adjusted link interval appears as `[-0.217, +0.046]` in the summary and `[-0.216, +0.046]` in the table. README and scorecard ratios also remain stale.

   | Factor | README / scorecard | Reproduced |
   |---|---:|---:|
   | Self-reply | 1.25× | 1.20× |
   | Native video | 1.14× | 1.10× |
   | Long-form | 1.08× | 1.10× |
   | Any media | 1.03× | 1.00× |

2. **Any-media robustness is overstated.** The joint model contains separate format indicators. My independent adjusted pooled-media specification yields **+0.100z [−0.007, +0.198]** using 5,000 creator-bootstrap resamples. Remove the claim that this contrast robustly survives joint adjustment.

3. **Identifying authors.** Daily ordinal and spacing omnibus tests each have **134** creators with within-author variation. The reported 140 is the correct LOAO denominator but an incorrect identifying-author count.

4. **Null calibration.** Replace scorecard and video badges reading “NO EFFECT” and descriptions of “flat” outcomes with “NO EFFECT DETECTED.” Replace “CONFOUNDED BY SPACING” with “sensitive to spacing adjustment.” The observational analysis cannot establish that mechanism.

5. **Link-model interpretation.** The standalone-post estimate and joint estimate use different populations and reference groups. An independent adjusted standalone-only fit nevertheless supports the unresolved conclusion, **−0.092z [−0.227, +0.040]**.

## 4. Null verdicts and source-code audit

The manuscript's principal revised conclusions are appropriately cautious.

| Contrast | Assessment |
|---|---|
| Daily fourth+ given ≥3h spacing | No effect detected, substantial uncertainty |
| Posting hour | No effect detected |
| Vertical vs landscape | Unresolved |
| External links | Suggestive negative association, unresolved |

I verified the pinned `303c941` source, including the [predicted-action scoring interpretation](https://github.com/xai-org/x-algorithm/blob/303c941ad2758d42e51c1224782d25782e9dcdb6/xai-value-model/scoring.rs#L34-L40), [disabled NegativityDemotion default](https://github.com/xai-org/x-algorithm/blob/303c941ad2758d42e51c1224782d25782e9dcdb6/vm-ranker/params.rs#L454-L488), and [disabled soft-NSFW filter default](https://github.com/xai-org/x-algorithm/blob/303c941ad2758d42e51c1224782d25782e9dcdb6/home-mixer/params/param.rs#L1170-L1174). The revised `post_video` caveat is justified.

One citation remains incorrect. Negative-feedback weights occur at [params.rs:174–198](https://github.com/xai-org/x-algorithm/blob/303c941ad2758d42e51c1224782d25782e9dcdb6/vm-ranker/params.rs#L174-L198), rather than 212–238.

## Final assessment

The central fixed-effects analysis survives independent scrutiny. The remaining defects concern reporting accuracy, interpretation, and residual disclosure risk. They are correctable without redesigning the study. Publication is defensible after these edits, with explicit acknowledgment that historical observations cannot establish the effects of December 2026 production ranking defaults.

VERDICT: ACCEPT_WITH_EDITS