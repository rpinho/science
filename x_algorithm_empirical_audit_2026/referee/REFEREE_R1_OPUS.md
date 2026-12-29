# Referee Report: X Open-Source Algorithm and 14,838-Tweet Empirical Audit (2026)

## Summary

The analysis script is deterministic, and most headline point estimates reproduce. I still cannot accept the bundle, for four reasons:

1. The "anonymized" data can be re-identified, contrary to the README's "zero PII" claim.
2. The main estimator is not a within-author contrast, and correcting it undermines two headline nulls.
3. Several nulls are called "settled" or "proven" on intervals that cannot support that.
4. No confidence interval in the main or sensitivity tables matches the shipped output, and the reply sample sizes are wrong.

**Scope:** I ran the script on a copy in `/tmp`, so the bundle is untouched. I checked code claims against a fresh clone of `xai-org/x-algorithm` (HEAD `303c941`, 2026-12-24) and of `twitter/the-algorithm`. The bundle changed during my review: a scorecard and `render_scorecard.py` appeared, and `launch/` disappeared.

## Independent Verification

`python3 src/run_audit.py` ran in 11 s and gave an `audit_summary.json` byte-identical to the shipped one.

| Item | Result |
|---|---|
| 6,484 roots, 140 creators, 20 hypotheses + 3 placebos | Match |
| Effects, relative ratios, F values, main-table permutation p, BH q, Bonferroni p | Match |
| Split-half percentages | Match |
| Viral-outlier table | Match |
| **Confidence intervals, main and sensitivity tables** | **0 of 22 match** (e.g. native video: report `[+0.167, +0.410]`, output `[+0.178, +0.403]`) |
| Section 4.1 bin intervals and the multi-bin `rho` values | Mismatch (spacing `rho`: report +0.443, output +0.400) |
| Sensitivity p-values | Mismatch: 0.917 / 0.491 / 0.125 reported, 0.919 / 0.499 / 0.127 output |
| Leave-one-author-out, vertical video | Mismatch: 0/72 reported, 0/73 output |
| Leave-one-out counts, multi-bin rows | **Mislabelled**: the "Flips" columns show *keeps*, so 105/140 means 35 flips and 140/140 means none |
| **Reply media sample size** | **Wrong**: the 42 paired creators have **191** media and **2,181** text replies. The reported 219 and 4,533 are whole-cohort totals |
| Three placebos | All p > 0.05, as reported |

The interval differences are small and do not change any sign. They do show that the report was written from a different run than the one shipped, so "100% reproducible" is false.

## Privacy Check

**What is clean:** I found no usernames, tweet IDs, tweet text, post URLs or `/Volumes` paths in the documents, source or results. The `@rpinho_sci` mark on the scorecard is author branding.

**FATAL: the creators are pseudonymous, not anonymous.**
- **Timestamps:** `gap_h` is given to 4 decimals (0.36 s) and rows are in chronological order. With `et_hour`, this rebuilds each creator's posting timeline. All 6,344 consecutive gaps I could test were consistent with the hour field.
- **Uniqueness:** 88% of gaps are unique in the dataset, as are 98% of (gap, hour) pairs.
- **Raw views:** `rel_views` is given to 6 decimals. Searching for a median that makes every value an integer gave a solution for **99 of 140 creators**. This contradicts the claim that raw view counts were stripped.
- **Engagement:** 99% of (views, bookmark/like, quote/like) tuples are unique.
- **Consequence:** anyone holding public timelines of candidate accounts could match them. I did not attempt to identify anyone.

**Fix:** replace `gap_h` with the five bins and `et_hour` with the six blocks. Round `rel_views`, `z_log_views` and the ratios coarsely, shuffle rows within author, and drop the ID- and second-derived placebo bits. Then repeat the uniqueness test.

**MINOR:** `src/__pycache__/*.pyc` embeds a `[redacted-home-path]` path. It is gitignored, but a zip or Zenodo upload could include it.

## Methodological Critique

### FATAL

**F1. The estimator is not within-author.** The script takes a pooled difference in mean z across all posts.
- Creators who always or never use a feature carry no information, yet they pull the contrast toward zero.
- In subset tests, differences between creators leak back in.

I re-estimated with author fixed effects and within-author permutation:

| Contrast | Report | Fixed effects (95% CI) | Permutation p | Report's verdict |
|---|---:|---|---:|---|
| Vertical vs landscape video | -0.096 | **-0.340** [-0.70, +0.04] | **0.021** | "Settled null", "no penalty" |
| Link in post vs none, single posts | -0.028 | **-0.138** [-0.27, -0.01] | **0.001** | "No significant penalty" |
| Multi-image vs text | +0.028 | +0.115 [-0.10, +0.32] | 0.14 | "Settled noise" |
| Native video | +0.267 | +0.421 [+0.28, +0.59] | 0.0005* | Signal (holds) |
| Spacing under 3h | -0.105 | -0.167 [-0.27, -0.07] | 0.0005* | Signal (holds) |

*Circular-shift permutation, which preserves autocorrelation.

I am not claiming the two penalties are proven:
- The link effect weakens to -0.096 [-0.22, +0.04] after adjusting for media and length.
- Only 18 of 30 creators show a negative vertical-video effect.

The correct verdict for both is **unresolved**, not null.

**F2. Failure to reject is presented as proof of no effect.**
- **Daily cap:** the spaced-post test has 168 treated posts and a shipped interval of [-0.143, +0.178]. That includes the uncontrolled -0.079 dip it is said to make "disappear completely".
- **Link in reply vs post, within threads:** the shipped interval [-0.225, +0.245] nearly reaches the +0.270 effect said to "vanish".
- **Scorecard:** it goes further, with "MYTH (PROVEN NOISE / NULL)", "NO CAP" and "NO PENALTY".

These claims need equivalence tests against a stated margin, or the wording "no effect detected".

**F3. The central code-to-data match for video is unsupported.** The report says the video lift matches `post_video = +25.0`.
- The public code labels this action `SERVER_TWEET_POST_VIDEO` / `IsPostedVideo`. It sits among viewer actions such as favorite, reply and quote. The likely meaning is that the viewer goes on to *post* a video, not that the ranked post *contains* one. This is my inference, but the report needs evidence for its own reading.
- The report omits the weights that do concern watching video: `vqv = 0.0`, `video_open = 0.0` and `video_continuation = 0.005`.
- `scoring.rs` warns that weights multiply predicted probabilities and should not be read as raw effect sizes.

The scorecard's "Top code weight (+25)" should be removed.

### MINOR (required edits)

1. **Causal wording.** "Works", "+25% reach", "rewards click-dwell" and "avoids same-batch decay" are causal claims from observational data. No feed-batch data exists here, so the spacing dip is only *consistent with* author diversity decay. The Limitations section is sound, but the headlines and scorecard ignore it.
2. **Self-reply threads.** Reverse causation is acknowledged, yet this is still the top "confirmed" signal. It needs reply timing or a demotion.
3. **Split-half agreement is not replication.** It reuses the same data. In 500 random binary placebos, 13% reached 85% agreement or more, and the report's own even-second placebo scored 91%.
4. **"3.5%, worse than 16.7% chance" is a misreading.** Complementary halves are negatively correlated. For random 6-bin placebos the median match was 6%, and 43% scored 3.5% or lower.
5. **Tier rules are not applied.** Five-bin spacing is Tier 1 with 2.0% split-half agreement and 35 author flips, against stated rules of at least 95% and zero flips. The text says "five" Tier 1 signals, but the table lists eight.
6. **Two Tier 2 signals have intervals that include zero** (single image, and link in post vs none).
7. **Headline sample size.** The 14,838 posts come from 166 loaded accounts, including 200 posts from an excluded self window. They are not "across 140 creators", as the README and scorecard say. The inferential sample is 6,484 roots.
8. **Leave-one-niche-out** never drops the seventh niche, General Macro & Tech. The spacing result does survive dropping it (-0.158).
9. **Reply lift** has no interval, p-value or place in the hypothesis family.
   - I get a 95% CI of [1.30, 2.15] and a sign-test p of 0.020, so it is suggestive.
   - However, 17 of 42 creators have only two media replies, and the mean of 6.34x is driven by outliers.
   - "1.59x more reach" should read "1.59x the reach".
10. **Missing methods.** Account selection, collection method, z-score construction and treatment of quote posts are not described. Feature construction cannot be reproduced from the bundle. Post age beyond the 6h cutoff is not discussed as a confounder.
11. **Code citations.** The weights I checked match the public defaults, as do the diversity formula and the 48h cutoff. Three fixes are needed:
    - Pin a commit hash. Several line numbers do not match current HEAD (author diversity is at `params.rs:260-278`, not 286-303).
    - State that the soft-NSFW filter defaults to **false**. The report says it "hard-drops" posts.
    - Disclose the `NegativityDemotion` parameters, which include an open-link ratio. They are disabled by default but bear on the link claim.
12. **Premature status claims.** The README and report say independent refereeing has happened, but both referee files were empty when I reviewed. The DOI is still `PENDING`, and the README lists narrated videos that are not in `assets/`.

### What survives

These associations hold under my fixed-effects re-analysis: native video, long-form posts, any media, self-reply threads (direction of causation unknown) and the spacing dip under 3h. No daily post counter turned up in my keyword search of the ranking code. With proper anonymization, a corrected estimator and calibrated wording, this could be a useful descriptive study.

### Required for resubmission

1. Coarsen the data and re-test it for re-identification **before any public release**.
2. Replace the estimator with author fixed effects and rerun every test.
3. Regenerate all report numbers directly from the JSON.
4. Correct the reply sample sizes and the flip/keep columns.
5. Reword the nulls, or support them with equivalence tests.
6. Remove or substantiate the `post_video` claim.
7. Rebuild the scorecard to match.

VERDICT: REJECT
