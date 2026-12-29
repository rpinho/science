# Referee Report, Round 2 (Claude Opus 5.6)

**Bundle:** X Open-Source Algorithm and 14,838-Post Empirical Audit (2026)

## Summary

The Round 1 fatal problems in the data, the estimator and the main text are fixed. `REPORT.md` matches the JSON apart from one rounding slip (E1). The remaining defects are in the README, the scorecard, the videos, some verdict labels and one unanswered Round 1 point. None needs new data or a new estimator, but E1–E5 must be fixed before release.

**Scope:** I ran everything in a `/tmp` copy and did not modify the repo. I checked code claims against `xai-org/x-algorithm` at `303c941` and `twitter/the-algorithm` at `c54bec0`. I viewed video frames but could not transcribe the narration, so **the audio is unreviewed**. I did not read the Astra Round 2 report, which was being written during my review.

## 1. Privacy: Round 1 fatal issues fixed

| Check | Result |
|---|---|
| Continuous gaps, exact hours, per-row engagement ratios, ID-derived placebos | Removed |
| Rounding | `rel_views` 1 decimal, `z_log_views` 2 decimals, in all 6,484 rows |
| Row shuffle | Holds: lag-1 autocorrelation of z is -0.022, against -0.021 ± 0.012 for random order |
| Local paths and `.pyc` files | None found |

**Residual risk:** linkage by someone who already holds the timelines is still possible.
- **98.0%** of rows are unique on all released fields except `author_id`.
- All 140 creators have a unique categorical profile.
- `cohort_summary.json` reports only 44.8% singletons and does not say which fields that covers.

The report does say the data are pseudonymized and not k-anonymous. I consider this acceptable for public posts once the uniqueness figure is corrected.

## 2. Estimator and number sync: pass for `REPORT.md`, fail for the README and visuals

- **Reproduction:** `audit_summary.json` and `REPORT.md` both regenerate byte-identically (audit script about 8 s).
- **Estimator:** my own OLS with author dummies matches all seven contrasts I tested to 4 decimals. The joint model coefficients also match.
- **Reply denominators:** 191 media and 2,181 text replies, confirmed from the CSV.
- **Flip counts:** they now count flips, and leave-one-niche-out covers all seven groups. Examples: posting hour 4/140 and 3/7; spaced 4th+ post 2/55 and 3/7.

## 3. Verdicts and code citations: mostly well calibrated

- **Text verdicts:** these are appropriate for the spaced 4th+ post, posting hour, vertical video and external links.
- **Code values:** the commits, weights, diversity formula, 48h cutoff, `NegativityDemotionEnabled = false` and soft-NSFW default `false` are all correct.
- **`post_video` caveat:** correct.
- **Daily counter:** my keyword search of the ranking directories found no per-author daily post counter.

## Required edits before release

**E1. README and visuals do not match the released results.** The visuals carry the same outdated ratios as the README.

| Item | README / visuals | Script output |
|---|---:|---:|
| Self-reply ratio | 1.25x | 1.20x |
| Native video ratio | 1.14x | 1.10x |
| Long-form ratio | 1.08x | 1.10x |
| Any-media ratio | 1.03x | 1.00x |
| Native video beta (README) | +0.421 | +0.420 |

- The ratios probably come from unrounded data, so the public files cannot reproduce them. Lead with the FE betas instead.
- `build_report.py` still hardcodes several results (lines 109, 110, 112, 114, 116, 119 and 229). One already disagrees with its own table: -0.217 against -0.216.

**E2. The video spacing chart is wrong.** `render_videos.py` calls its values "exact" and from `audit_summary.json`, but they are not.

| Bin | Video | JSON |
|---|---:|---:|
| <1h | -0.111 | -0.105 |
| 1–3h | -0.075 | -0.072 |
| 3–6h | +0.025 | +0.013 |
| 6–12h | +0.075 | +0.064 |
| >=12h | +0.086 | +0.101 |

The "-0.11 SD" label also overlaps the "< 1 hr" axis label.

**E3. The visuals make unsupported claims.**
- "Flat vs text-only in joint model" is applied to hashtags, which are not in the joint model.
- "1 clean visual or video outperforms grids" was never tested for images. My single- vs multi-image contrast is **-0.001z**.
- "SAFE ZONE", "SPACE POSTS AT LEAST 3 HOURS APART" and the struck-through "NO EFFECT" cards bring back the certainty the text removed. Use "no effect detected".

**E4. Some verdict labels are too strong.**
- "Single Image vs Text-Only" is labelled **STRONG**, but its joint estimate is +0.024 [-0.084, +0.134]. Downgrade it.
- "Any media" is said to survive joint adjustment, but it is not in that model.
- "Confounded by spacing" overstates the daily-post result. Adjusting for the five spacing bins cuts the 4th+ effect from -0.127 to **-0.066 [-0.167, +0.026]**, so "attenuated by spacing" is accurate.

**E5. Astra's Round 1 point F3 was never answered.** `RESPONSE_R1.md` says every issue was resolved, but it omits this one.
- Astra found that some timelines span more than a year, and that much of the sample predates the 23 December 2026 code defaults.
- The report's own table fits this: metascience averages 54 roots per creator at a median 0.21 per day, or very roughly 257 days.
- Add a limitation on the code/data time mismatch and on account growth over time, and correct the response.

**E6. Smaller corrections.**
- "Prespecified" needs qualifying. The estimator changed after Round 1 results were seen, and no preregistration is cited.
- `AuthorDiversityScorer` does not appear in the pinned xAI repo. Cite `diversity_multiplier` and `author_pool_counts`.
- `IsPostedVideo` is in `phoenix/xrex/data/recsys/constants.py:86`, not `params.rs:153`, which holds only the weight.
- Disclose that only 159 of the 166 loaded accounts had posts.
- Say that the Round 1 transcripts contain path redactions.
- Resolve the `PENDING` DOI.

## Conclusion

The dataset, estimator and main statistical table are sound for a descriptive observational study. Acceptance depends on E1–E5. The scorecard and both videos should not be published in their current form, and someone should check the narration against the corrected numbers.

VERDICT: ACCEPT_WITH_EDITS
