# X Open-Source Algorithm and 14,838-Post Empirical Audit (2026)

**Author:** Ricardo Pinho ([ORCID 0009-0006-2744-2599](https://orcid.org/0009-0006-2744-2599))
**Status:** Independently checked open-science empirical audit (not peer-reviewed; audited across two blind rounds by `Claude Opus 5.6` and `GPT-6.3 Astra`, both returning `ACCEPT_WITH_EDITS` with all requested edits applied below).
**Disclosure:** Directed by Ricardo Pinho; statistical pipeline, code cross-referencing, and visual assets were executed with AI agents and audited by independent blind cross-lab AI referees. Round 1 referee transcripts in `referee/` contain two redacted local path strings (`[redacted-home-path]`, `[redacted-volume-path]`) with all verdicts and critiques verbatim.
**Snapshot Date:** `2026-12-29T14:34:26Z`
**Code Repositories Audited (Pinned Commits):**
- `xai-org/x-algorithm` commit [`303c941ad2758d42e51c1224782d25782e9dcdb6`](https://github.com/xai-org/x-algorithm/commit/303c941ad2758d42e51c1224782d25782e9dcdb6) (`2026-12-24`; feature-switch defaults synced `2026-12-23T16:00:33Z`)
- `twitter/the-algorithm` commit [`c54bec0d4e029fe34926ef3258a86ccacc0d0182`](https://github.com/twitter/the-algorithm/commit/c54bec0d4e029fe34926ef3258a86ccacc0d0182) (`2025-09-03`, legacy/hybrid Scala reference)

---

## Executive Summary

Creator advice on X frequently asserts rigid rules about daily post caps, optimal posting hours, external-link penalties, and media formats. To evaluate these claims against both public source code and observational data, I paired a line-by-line inspection of X's open-source ranking repositories with a within-author fixed-effects empirical audit of **`14,838` raw timeline posts** loaded across **`166` public timelines** (`159` with non-empty timelines; `14,638` posts across `165` non-self timelines), yielding an inferential cohort of **`140` normalized creators** (`>= 8` mature root posts each) and **`6,484` mature root posts** (`age >= 6h`, `views > 0`), plus `42` within-author paired reply creators (`191` media replies vs `2,181` text replies; `4,752` mature replies-to-others in the full cohort).

### Method in One Sentence
Every candidate factor was estimated via **within-author fixed-effects OLS** on within-author standardized log-impressions (`z_log_views`, restricting identification strictly to creators with variance in both arms), paired with **author-clustered bootstrap 95% CIs (`500x`)**, **`2,000x` within-author permutation tests** (Monte Carlo floor `p = 0.0005`), Benjamini-Hochberg FDR (`BH_q`) and Bonferroni (`Bonf_p`) corrections across `20` primary hypotheses (not preregistered; estimator upgraded to author FE after Round 1 review), Leave-One-Author-Out (`LOAO`), **7-fold Leave-One-Niche-Out (`LONO`)**, `3/3` synthetic random-variable placebo controls, and a joint multivariable author-FE regression.

### Headline Findings (Evidence-Calibrated Observational Summary)

1. **Robust within-author observational associations (surviving author FE, author-clustered 95% CIs, Bonferroni `p <= 0.01`, `0` LOAO flips, `0/7` LONO flips, and joint multivariable adjustment):**
   - **Self-reply threads (`>= 1` vs `0`):** FE `beta = +0.475z` `[+0.341, +0.598]` (`1.20x` rounded median ratio, `perm_p = 0.0005`, `118` identifying creators). *Important caveat:* direction of causation is unresolved because creators frequently add replies after a post begins gaining traction.
   - **Native video (vs non-video):** FE `beta = +0.420z` `[+0.283, +0.579]` (`1.10x`, `perm_p = 0.0005`, `76` identifying creators). Persists in joint multivariable FE (`+0.356z` `[+0.228, +0.508]`).
   - **Long-form posts (`> 280` vs `<= 280` chars):** FE `beta = +0.247z` `[+0.165, +0.347]` (`1.10x`, `perm_p = 0.0005`, `122` identifying creators). Persists in joint multivariable FE (`+0.180z` `[+0.089, +0.269]`).
   - **Inter-post spacing `< 3h` vs `>= 3h`:** FE `beta = -0.167z` `[-0.259, -0.081]` (`1.00x`, `perm_p = 0.0005`, `130` identifying creators); 5-bin FE `F = 7.25`, `perm_p = 0.0005`, `134` identifying creators, `0/140` LOAO flips, `0/7` LONO flips. This pattern is *consistent with* (though not direct proof of) batch-level `diversity_multiplier` decay in `xai-org/x-algorithm`.
   - *Univariate media note:* **Any media vs text-only** (`+0.207z` `[+0.090, +0.301]`, `perm_p = 0.0005`) is driven mainly by native video; in the joint multivariable model with separate format indicators, single image attenuates to `+0.024z` `[-0.084, +0.134]`.
2. **Factors with no effect detected in this cohort (cannot rule out small effects inside 95% CIs):**
   - **Daily `4th+` vs `1st-3rd` post when spaced `>= 3h` apart:** FE `beta = +0.036z` `[-0.140, +0.233]` (`perm_p = 0.6667`, `55` identifying creators, `n_treat = 168`). No 24-hour post counter appears in the public ranking code, and no significant penalty is detected once posts are spaced `>= 3h`, though modest effects within `[-0.140, +0.233]` remain within sampling uncertainty.
   - **Posting hour block (6 ET blocks):** FE `F = 1.14`, `perm_p = 0.3203`, `Bonf_p = 1.0000` (`140` identifying creators, `4/140` LOAO flips, `3/7` LONO flips).
   - **Multi-image carousels vs text-only** (`beta = +0.115z` `[-0.103, +0.309]`, `perm_p = 0.1479`) and **hashtags** (`beta = -0.103z` `[-0.311, +0.120]`, `perm_p = 0.0725`).
3. **Unresolved / mixed contrasts under author fixed effects:**
   - **Vertical (`9:16`) vs landscape (`16:9`) video:** FE `beta = -0.340z` `[-0.659, +0.044]` (`perm_p = 0.0270`, `Bonf_p = 0.5397`, `30` identifying creators, `18/30` creators negative). Because the author-clustered 95% CI spans zero and the test fails Bonferroni, aspect-ratio effects remain **unresolved**.
   - **External link placement:** Unconditionally, `Link in Reply 1` vs `Link in Post 1` is `+0.379z` `[+0.148, +0.592]` (`perm_p = 0.0005`), but within self-reply threads (`n = 716`, `45` creators) no difference is detected (`+0.070z` `[-0.227, +0.395]`, `perm_p = 0.5367`). Among single posts (`self_reply == 0`), `Link in Post 1 vs No Link` shows an unadjusted FE dip (`-0.138z` `[-0.264, -0.008]`, `perm_p = 0.0010`), while in the joint multivariable model `link_in_post1` is `-0.091z` `[-0.216, +0.046]` (different reference population; spans zero). Link effects therefore remain **suggestive negative but unresolved**.
4. **Within-author paired reply-media lift (`42` paired creators, `191` media replies vs `2,181` text replies):**
   - Media replies earned **`1.59x` the reach** of text-only replies by the same creator (`95% CI [1.28x, 2.15x]`, `29/42` creators `> 1.0x`, exact two-sided sign-test `p = 0.0195`).

---

## 1. Open-Source Algorithm Code Audit (Pinned Commits)

All line citations below were verified against `xai-org/x-algorithm` (`303c941`, `2026-12-24`) and `twitter/the-algorithm` (`c54bec0`, `2025-09-03`). Value-model coefficients multiply **predicted action probabilities or dwell durations** (`scoring.rs:34-40`) and cannot be read as raw additive bonuses for attaching a format.

| Mechanism | Verified Formula / Public Default | Exact File & Line Citation |
|---|---|---|
| **Author Diversity (`diversity_multiplier`)** | `mult(k) = (1 - 0.25) * 0.5^k + 0.25` (`k=0 -> 1.0`, `k=1 -> 0.625`, floor `0.25`, `enable_author_diversity = true`) applied per candidate-pool batch (`author_pool_counts`). No 24-hour daily post counter appears in the public ranking code. | `xai-org/x-algorithm` (`303c941`): `xai-value-model/scoring.rs:394-415, 461`; `vm-ranker/params.rs:260-278` |
| **Impression-Based Author Decay** | Legacy Scala `ImpressedAuthorDecayRescoringProvider` defaults to `false`. | `twitter/the-algorithm` (`c54bec0`): `ScoredTweetsParam.scala:744-748` |
| **Predicted-Action Value Weights** | Multiplies predicted `P(action)` or dwell seconds: `share_via_copy_link = +20.0`, `reply (mutual follow) = +20.0` (`5.0 + 15.0` boost), `quote = +7.0`, `reply = +5.0`, `share_via_dm = +5.0`, `follow_author = +4.0`, `share = +2.118`, `retweet = +1.0`, `favorite = +0.708`, `cont_click_dwell_time = +0.385/s`, `click = +0.274`, `open_link = +0.20`, `photo_expand = +0.05`, `dwell = +0.05`. Video-watching heads: `video_continuation = +0.005`, `vqv = 0.0`, `video_open = 0.0`. Note: `PostVideoWeight = +25.0` (`params.rs:153`) weights `IsPostedVideo` (`phoenix/xrex/data/recsys/constants.py:86`), which sits among predicted viewer actions and is NOT documented as a static bonus for video attachments. | `xai-org/x-algorithm` (`303c941`): `vm-ranker/params.rs:4-250`; `xai-value-model/scoring.rs:144-335`; `phoenix/xrex/data/recsys/constants.py:86` |
| **Negative Feedback Weights** | `report = -234.0`, `not_interested = -61.8`, `mute_author = -58.8`, `block_author = -31.2`, `not_dwelled = -0.02`. Only Home Timeline impressions count (`scoring.rs:42-55`). | `xai-org/x-algorithm` (`303c941`): `vm-ranker/params.rs:174-198`; `xai-value-model/scoring.rs:31-58` |
| **Max Age Cutoff (`AgeFilter`)** | Hard cutoff `MAX_POST_AGE = 48h` computed from Snowflake ID timestamp. | `xai-org/x-algorithm` (`303c941`): `home-mixer/filters/age_filter.rs:7-31`; `home-mixer/params/config.rs:42` |
| **Soft-NSFW OON Filter** | `NonNsfwConsumerSoftNsfwFilter` drops OON `soft_nsfw == true` posts for non-NSFW viewers when enabled; feature-switch default in `home-mixer/params/param.rs:1170-1174` is `false` (overridable in server-side YAML). | `xai-org/x-algorithm` (`303c941`): `home-mixer/filters/non_nsfw_consumer_soft_nsfw_filter.rs:9-36`; `param.rs:1170-1174` |
| **External URLs & Negativity Demotion** | `OpenLinkWeight = +0.20` (`params.rs:25`). `NegativityDemotion` (`params.rs:454-488`) includes an `open_link_ratio` parameter but is disabled by default (`NegativityDemotionEnabled = false`). Legacy Scala includes `OutOfNetworkCompetitorURLFilter`. | `xai-org/x-algorithm` (`303c941`): `vm-ranker/params.rs:25, 454-488`; `twitter/the-algorithm` (`c54bec0`): `OutOfNetworkCompetitorURLFilter.scala:14-37` |

**Scope Boundary:** Server-side production YAML overrides, trained neural ranker weights, and competitor URL domain lists are private and cannot be verified from public repositories.

---

## 2. Data Collection, Construction, and Privacy Coarsening

- **Cohort Construction:** Public timelines were collected via read-only X API v2 (`166` public accounts loaded, `159` with non-empty timelines, `14,838` raw timeline posts). Retweets and replies were separated from original root posts (quote posts without `replied_to` references are included as roots). Posts younger than `6h` or with `0` impressions were excluded as immature. One self-benchmark timeline (`200` posts, `< 8` roots in window) was excluded from the creator analysis, leaving `165` non-self timelines (`14,638` raw posts) and **`140` normalized creators** with `>= 8` mature roots (`6,484` roots total).
- **Within-Author Standardization:** Within each creator `i`, `rel_views = views / median_i(views)` and `z_log_views = (log1p(views) - mean_i(log1p(views))) / sd_i(log1p(views))`. This removes between-author follower-count and baseline-reach differences before fixed-effects estimation.
- **Privacy Controls (Coarsened Pseudonymous Release):** To reduce re-identification risk from public timelines, the released CSV (`results/anonymized_roots.csv`) strips all usernames, tweet IDs, exact timestamps, continuous inter-post gaps, exact hours, tweet texts, URLs, raw view/follower counts, and per-row engagement ratios. Continuous gaps are replaced by 5 coarse bins (`<1h`, `1-3h`, `3-6h`, `6-12h`, `>=12h`), exact hours by 6 Eastern Time blocks, `rel_views` is rounded to 1 decimal (`0.1`), `z_log_views` to 2 decimals (`0.01`), and row order is randomly shuffled within each pseudonymized `author_id` (`A001`..`A140`). Residual linkage risk remains: `98.0%` of rows are unique across all released columns excluding `author_id` (`44.8%` on the 5-field subset `(niche, fmt, spacing_bin, et_block, rel_views)`), and all `140` creators have distinct aggregate categorical profiles. This release is **coarsened and pseudonymized** (not k-anonymous), and raw upstream timelines are intentionally withheld.

| Creator Group | Public Timelines Loaded | Normalized Creators (`>= 8` roots) | Raw Posts | Mature Roots (`age >= 6h`) | Median Roots/Day |
|---|---:|---:|---:|---:|---:|
| AI Benchmarks & Builders | 42 | 38 | 3,829 | 1,268 | 1.33 |
| Astronomy & Space | 25 | 22 | 2,198 | 1,209 | 0.68 |
| Math & Lean 4 | 19 | 14 | 1,566 | 677 | 0.37 |
| Metascience & Audits | 20 | 15 | 1,726 | 810 | 0.21 |
| Bio & Protein Design | 25 | 22 | 2,313 | 998 | 0.34 |
| Earth, Ocean & Physics Visuals | 23 | 19 | 1,934 | 1,156 | 0.82 |
| General Macro & Tech | 11 | 10 | 1,072 | 366 | 2.85 |
| **TOTAL (Analyzed Public Cohort)** | **165** *(+1 excluded = 166)* | **140** | **14,638** *(14,838 loaded)* | **6,484** | - |

---

## 3. Within-Author Fixed-Effects Statistical Table (`n = 6,484` Roots, `140` Creators)

All `20` primary hypotheses are corrected via Benjamini-Hochberg FDR (`BH_q`) and Bonferroni (`Bonf_p`). With `2,000` within-author permutations, the attainable Monte Carlo p-value floor is `0.0005`. LOAO and 7-fold LONO report **flip counts** (`0/N` = zero sign flips for binary contrasts, or zero top-bin flips for multi-bin contrasts).

| Factor | FE Effect (`beta` / `FE_F`) | `95% CI` (Author-Clustered) | `perm_p` | `BH_q` | `Bonf_p` | Identifying Authors | LOAO Flips | 7-Fold LONO Flips | Verdict |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| Native Video (vs non-video) | `+0.420z` (`1.10x`) | `[+0.283, +0.579]` | 0.0005 | 0.0013 | 0.0100 | 76 (58/76) | 0/76 | 0/7 | **STRONG ASSOCIATION** |
| Single Image (vs Text-Only) | `+0.130z` (`1.00x`) | `[+0.004, +0.241]` | 0.0010 | 0.0018 | 0.0200 | 122 (76/122) | 0/122 | 0/7 | **UNADJUSTED ONLY** *(flat in joint FE)* |
| Single Image (vs all other formats) | `+0.019z` (`1.00x`) | `[-0.086, +0.131]` | 0.5687 | 0.6319 | 1.0000 | 125 (72/125) | 0/125 | 1/7 | **NO EFFECT DETECTED** |
| Multi-Image (vs Text-Only) | `+0.115z` (`1.00x`) | `[-0.103, +0.309]` | 0.1479 | 0.1849 | 1.0000 | 58 (30/58) | 0/58 | 1/7 | **NO EFFECT DETECTED** |
| Multi-Image (vs all other formats) | `-0.028z` (`1.00x`) | `[-0.191, +0.134]` | 0.7116 | 0.7116 | 1.0000 | 60 (34/60) | 1/60 | 1/7 | **NO EFFECT DETECTED** |
| Any Media vs Text-Only | `+0.207z` (`1.00x`) | `[+0.090, +0.301]` | 0.0005 | 0.0013 | 0.0100 | 126 (85/126) | 0/126 | 0/7 | **STRONG ASSOCIATION** |
| Long-form >280 vs <=280 | `+0.247z` (`1.10x`) | `[+0.165, +0.347]` | 0.0005 | 0.0013 | 0.0100 | 122 (87/122) | 0/122 | 0/7 | **STRONG ASSOCIATION** |
| Link in Reply 1 vs Link in Post 1 | `+0.379z` (`1.20x`) | `[+0.148, +0.592]` | 0.0005 | 0.0013 | 0.0100 | 70 (48/70) | 0/70 | 0/7 | **STRONG ASSOC.** *(thread-confounded; Sec. 3.1)* |
| Link in Post 1 vs No Link | `-0.132z` (`1.00x`) | `[-0.259, +0.007]` | 0.0010 | 0.0018 | 0.0200 | 106 (57/106) | 0/106 | 0/7 | **UNRESOLVED** *(CI spans 0; see Sec. 3.1)* |
| Self-Reply Thread (>=1 vs 0) | `+0.475z` (`1.20x`) | `[+0.341, +0.598]` | 0.0005 | 0.0013 | 0.0100 | 118 (99/118) | 0/118 | 0/7 | **STRONG ASSOC.** *(endogeneity likely)* |
| Hashtags (has vs none) | `-0.103z` (`1.00x`) | `[-0.311, +0.120]` | 0.0725 | 0.0966 | 1.0000 | 45 (27/45) | 0/45 | 0/7 | **NO EFFECT DETECTED** |
| Daily Post 4th+ vs 1st-3rd | `-0.127z` (`1.00x`) | `[-0.221, -0.035]` | 0.0020 | 0.0031 | 0.0400 | 82 (47/82) | 0/82 | 0/7 | **ATTENUATED BY SPACING** |
| Daily Post 2nd+ vs 1st | `-0.099z` (`1.00x`) | `[-0.191, -0.015]` | 0.0010 | 0.0018 | 0.0200 | 134 (76/134) | 0/134 | 0/7 | **ATTENUATED BY SPACING** |
| Spacing <3h vs >=3h | `-0.167z` (`1.00x`) | `[-0.259, -0.081]` | 0.0005 | 0.0013 | 0.0100 | 130 (81/130) | 0/130 | 0/7 | **STRONG ASSOC.** *(consistent with batch decay)* |
| Spacing <1h vs >=6h | `-0.194z` (`1.00x`) | `[-0.300, -0.086]` | 0.0005 | 0.0013 | 0.0100 | 114 (68/114) | 0/114 | 0/7 | **STRONG ASSOC.** *(consistent with batch decay)* |
| Daily 4th+ vs 1st-3rd (ONLY gap >=3h) | `+0.036z` (`1.00x`) | `[-0.140, +0.233]` | 0.6667 | 0.7018 | 1.0000 | 55 (24/55) | 2/55 | 3/7 | **NO EFFECT DETECTED** *(wide CI)* |
| Vertical (9:16) vs Landscape (16:9) Video | `-0.340z` (`0.92x`) | `[-0.659, +0.044]` | 0.0270 | 0.0386 | 0.5397 | 30 (18/30) | 0/30 | 0/7 | **UNRESOLVED** *(CI spans 0; fails Bonf)* |
| PLACEBO: random_binary_50_50 | `-0.039z` (`1.00x`) | `[-0.081, +0.008]` | 0.1189 | placebo | placebo | 140 (71/140) | 0/140 | 0/7 | **PLACEBO PASS (NULL)** |
| PLACEBO: random_binary_30_70 | `-0.021z` (`1.00x`) | `[-0.076, +0.026]` | 0.4463 | placebo | placebo | 140 (73/140) | 0/140 | 0/7 | **PLACEBO PASS (NULL)** |
| Daily Post Ordinal (5 bins: 1st..5th+) | `FE_F = 4.23` (`1st`) | range `0.195z` | 0.0015 | 0.0025 | 0.0300 | 134 | 0/140 | 0/7 | **ATTENUATED BY SPACING** |
| Inter-Post Spacing (5 bins: <1h..>=12h) | `FE_F = 7.25` (`>=12h`) | range `0.206z` | 0.0005 | 0.0013 | 0.0100 | 134 | 0/140 | 0/7 | **STRONG ASSOC.** *(consistent with batch decay)* |
| Posting Hour Block (6 ET bins) | `FE_F = 1.14` (`15-17 ET`) | range `0.082z` | 0.3203 | 0.3769 | 1.0000 | 140 | 4/140 | 3/7 | **NO EFFECT DETECTED** |
| PLACEBO: random_6bin_uniform | `FE_F = 0.64` (`bin_2`) | range `0.064z` | 0.6842 | placebo | placebo | 140 | 0/140 | 2/7 | **PLACEBO PASS (NULL)** |

### 3.1 Exploratory Sensitivity Checks & Joint Multivariable Author-FE Model

These follow-up analyses lie outside the 20-hypothesis primary family and test confounding between thread structure, links, format, length, and spacing.

| Sensitivity Check (Within-Author FE) | `n` (`treat` / `ctrl`) | Identifying Authors | FE `beta` (`rel_ratio`) | `95% CI` (Author-Clustered) | `perm_p` |
|---|---:|---:|---:|---|---:|
| Link in Reply 1 vs Link in Post 1 (within self-reply threads only) | 716 (429 / 287) | 45 | `+0.070z` (`1.09x`) | `[-0.227, +0.395]` | 0.5367 |
| Link in Post 1 vs No Link (single posts only, no self-reply) | 5,403 (2,357 / 3,046) | 101 | `-0.138z` (`1.00x`) | `[-0.264, -0.008]` | 0.0010 |

**Joint Multivariable Within-Author FE OLS (`n = 6,348` posts with spacing bin across `140` creators):**

| Feature (Simultaneously Adjusted) | Joint FE `beta` (`z_log_views`) | `95% CI` (Author-Clustered) |
|---|---:|---|
| `native_video` | `+0.3564` | `[+0.228, +0.508]` |
| `single_image` | `+0.0237` | `[-0.084, +0.134]` |
| `multi_image` | `-0.0279` | `[-0.201, +0.150]` |
| `long_form_gt280` | `+0.1801` | `[+0.089, +0.269]` |
| `self_reply_thread` | `+0.4144` | `[+0.298, +0.531]` |
| `link_in_post1` | `-0.0910` | `[-0.216, +0.046]` |
| `spacing_lt3h` | `-0.1466` | `[-0.226, -0.060]` |

---

## 4. Bin Distributions: Inter-Post Spacing vs Posting Hour Block

### 4.1 Inter-Post Spacing (`n = 6,348`, `134` identifying creators, `FE_F = 7.25`, `perm_p = 0.0005`)

| Spacing Bin | `n` | FE Effect (`z`, centered) | Descriptive Median `rel_views` `[95% CI]` | Descriptive Mean `z` `[95% CI]` |
|---|---:|---:|---|---|
| `<1h` | 1,122 | `-0.1052` | `1.000x` `[0.900, 1.000]` | `-0.0832` `[-0.1410, -0.0251]` |
| `1-3h` | 1,035 | `-0.0722` | `1.000x` `[1.000, 1.000]` | `-0.0592` `[-0.1152, +0.0032]` |
| `3-6h` | 498 | `+0.0131` | `1.000x` `[1.000, 1.100]` | `-0.0052` `[-0.0903, +0.0799]` |
| `6-12h` | 399 | `+0.0639` | `1.000x` `[1.000, 1.100]` | `+0.0404` `[-0.0559, +0.1316]` |
| `>=12h` | 3,294 | `+0.1005` | `1.000x` `[1.000, 1.000]` | `+0.0387` `[+0.0060, +0.0707]` |

### 4.2 Posting Hour Block (6 ET Bins, `n = 6,484`, `140` identifying creators, `FE_F = 1.14`, `perm_p = 0.3203`)

| ET Hour Block | `n` | FE Effect (`z`, centered) | Descriptive Median `rel_views` `[95% CI]` | Descriptive Mean `z` `[95% CI]` |
|---|---:|---:|---|---|
| `00-08 ET` | 1,410 | `-0.0250` | `1.000x` `[0.900, 1.000]` | `-0.0211` `[-0.0720, +0.0298]` |
| `09-11 ET` | 1,556 | `+0.0349` | `1.000x` `[1.000, 1.000]` | `+0.0292` `[-0.0208, +0.0761]` |
| `12-14 ET` | 1,524 | `-0.0255` | `1.000x` `[1.000, 1.000]` | `-0.0294` `[-0.0781, +0.0246]` |
| `15-17 ET` | 1,053 | `+0.0449` | `1.000x` `[1.000, 1.100]` | `+0.0376` `[-0.0193, +0.0954]` |
| `18-20 ET` | 591 | `+0.0074` | `1.000x` `[1.000, 1.000]` | `+0.0035` `[-0.0661, +0.0839]` |
| `21-23 ET` | 350 | `-0.0367` | `1.000x` `[1.000, 1.100]` | `-0.0361` `[-0.1297, +0.0609]` |

---

## 5. Within-Author Paired Reply-Media Lift & High-Reach Outlier Anatomy

- **Paired Reply-Media Lift (`42` paired creators with `>= 2` media and `>= 2` text mature replies; `191` media replies and `2,181` text replies; out of `4,752` mature replies-to-others in the full cohort):**
  - Median paired ratio = **`1.591x` the reach** (`95% CI [1.279x, 2.153x]`, mean `6.343x` skewed by outliers, `29/42` creators `> 1.0x`, exact two-sided sign-test `p = 0.0195`).

- **Outlier Anatomy (`rel_views >= 10.0x` author median, `n = 188` vs ordinary `0.5-2.0x`, `n = 4,740`):**
  - Native video: **`19.7%`** vs `9.9%`
  - Single image: **`31.4%`** vs `28.2%`
  - Multi-image: `2.7%` vs `4.2%`
  - Text-only: `44.1%` vs `56.5%`
  - Long-form `> 280` chars: **`37.8%`** vs `26.9%`
  - Self-reply thread (`>= 1`): **`34.6%`** vs `14.0%`
  - Link in Reply 1: **`14.4%`** vs `5.4%` (Link in Post 1: `30.3%` vs `45.0%`)
  - Hashtags: **`5.9%`** vs `10.8%`
  - Aggregate median Bookmark/Like ratio: **`0.19`** vs `0.12` (computed upstream before stripping per-row ratios)
  - Aggregate median Quote/Like ratio: **`0.03`** vs `0.01`

---

## 6. Limitations and Threats to Validity

1. **Observational Design (No Randomization):** Within-author fixed effects remove time-invariant author differences (follower count, niche baseline), but cannot eliminate post-level selection (e.g., creators invest more production effort in native videos and long-form posts) or reverse causality (creators adding self-replies *after* a post begins gaining traction).
2. **Code/Data Time Mismatch & Account Growth:** Low-cadence creator timelines (e.g., metascience at a median `0.21` roots/day) span many months to over a year, predating the `2026-12-23` open-source parameter sync. Historical observations therefore cannot isolate the effects of December 2026 production defaults from earlier ranking regimes or within-creator follower growth over time.
3. **Post Age & Serial Correlation:** Posts mature beyond the `6h` cutoff at different rates across niches, and consecutive posts within a timeline can share temporal autocorrelation not removed by standard i.i.d. within-author permutations (though author-clustered bootstrap CIs account for arbitrary within-author correlation).
4. **Power on Controlled Subgroups:** Absence of evidence is not proof of zero effect. Controlled `Daily 4th+ (gap >= 3h)` (`55` identifying creators, `95% CI` `[-0.140, +0.233]`) and `Vertical vs Landscape Video` (`30` identifying creators, `95% CI` `[-0.659, +0.044]`) retain wide confidence intervals.
5. **Cohort Generality & Downstream Reproducibility:** The cohort emphasizes science, math, AI, space, biology, metascience, and macro/tech creators (`140` normalized creators). `src/run_audit.py` deterministically reproduces all downstream statistics from the coarsened public CSVs; upstream API acquisition and coarsening are omitted to reduce re-identification risk.

---

## 7. One-Command Reproduction

```bash
pip install -r requirements.txt
python3 src/run_audit.py
python3 src/build_report.py
```
