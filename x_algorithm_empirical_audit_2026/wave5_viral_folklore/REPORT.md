# Wave 5: X-Algorithm Viral Folklore Empirical & Code Audit (2026)

**Generated:** 2026-12-30 UTC
**Spend:** `$0.00` (100% offline analysis of cloned `xai-org/x-algorithm` Rust repo + `twitter/the-algorithm` Scala repo + existing 166-account corpus + local bookmarks + `$0` `grok-ask`)
**Codebases Audited:**
- `xai-org/x-algorithm` (Rust, commit `303c941`) (`https://github.com/xai-org/x-algorithm`)
- `twitter/the-algorithm` (Scala, legacy 2023 commit `c54bec0`) (`https://github.com/twitter/the-algorithm`)

**Empirical Corpus Audited:**
- `166` loaded accounts, `14,838` raw tweets, **`140` normalized KOL accounts** (`>= 8` mature roots each, excluding `@rpinho_sci`), **`6,529` mature root posts** (`age >= 6h`, `views > 0`, `981.8M` total views)
- Wave 4 cold-reply corpus: `2,103` cold replies across `83` KOLs
- **Statistical Battery:** Within-author paired fixed effects (`z_log_views`, `rel_views = views / author_median_views`), `2,000x` within-author permutation tests (`perm_p`), `200x` split-half author replication, local Regression Discontinuity / Mann-Whitney U + log-log step tests at `50,000` followers, joint within-author standardized OLS for engagement ratios, and **3 Placebo Negative Controls** (all passed as NULL).

---

## 1. Master Verdict Table (15 Viral X-Growth Folklore Claims)

| ID | Viral Folklore Claim | Source Handle (Tweet ID) | In X Open-Source Code (`xai-org/x-algorithm`)? | Empirical Result (`N`, Effect, `p`) | Verdict |
|---|---|---|---|---|---|
| **C01** | Crossing **50,000 followers** triggers `ColdStartFollowerCap = 50000` and kills your reach boost | `@superalesha` (`2137933788101685357`) | **YES, but narrow:** `param.rs:797-802` (`50000`), `author_cold_start.rs:240-390` — ONLY lifts posts with **`<200` Home views** & `<=2h` age into slot 15–16 | **ZERO cliff at 50k (`N=140` KOLs):** RD `25k–50k` vs `50k–100k` views/follower `0.154` vs `0.134` (`p=0.921`); narrow `35k–50k` vs `50k–80k` (`p=0.979`); log-log step `+0.033` (`1.08x`, `p=0.818`). Only `3.2%` of `25k–50k` posts ever stall `<200` views (vs `32.1%` for `<10k`). | **MISLEADING** |
| **C02** | **Bookmarks** are the #1 hidden algorithm multiplier ("pick the winner with the most bookmarks") | `@0xPaulvibe` (`2137863337161408829`) | **NO (0.0 weight in 2026):** `bookmark_score` is predicted & debiased (`vm-ranker/scoring/debias.rs:31`), but **`xai-value-model/weights.rs` has ZERO `bookmark` weight** (dropped from 2023 `HomeGlobalParams.scala:894`) | **Strong proxy (`N=5,981`):** Joint within-author OLS `bookmark/like` `beta=+0.182` (`t=15.10`, `p=1.5e-50`), tied with `quote/like` (`+0.188`). Works as a *utility/dwell/share proxy*, not a direct ranker weight. | **MISLEADING** |
| **C03** | **Magic Posting Hour** ("Post 10am–2pm CT" / "Best global slot: 9am NY, 2pm London, 7:30pm India") | `@1337isnot1337` Cinna Davis (`2128504078711803987`), `@arjunmakes` (`2137748960286773643`), `@Denche2005` (`2138051184996831626`) | **NO (`0` hits):** Zero time-of-day weights anywhere in `x-algorithm` | **SETTLED NULL (`N=6,529`):** `10am–2pm CT` = `-0.033z` (`0.988x`, `perm_p=0.184`, `138` KOLs); `9am NY (8–11am ET)` = `+0.044z` (`1.006x`, `perm_p=0.133`, `125` KOLs). On Cinna's own 44 roots it was `+1.02z` (`p=0.0038`) — classic N=1 overfitting. | **FALSE** |
| **C04** | **External links in Post 1** are hard-penalized by the algorithm | `@orangeblood_07` (`2137525432425804160`) vs `@ThePeterMick` (`2134949644547272992`) | **NO explicit penalty:** `OpenLinkWeight = 0.2` (`param.rs:536`) and `ContClickDwellTimeWeight = 0.385` (`param.rs:607`) are *positive*; `has_url` (`content_features.rs:18`) is debias-only | **Modest drag in Post 1, large gain in Reply 1:** Link in Post 1 vs No Link = `-0.085z` (`0.979x`, `perm_p=0.0005`, `95.5%` rep, `107` KOLs); Link in Reply 1 vs Post 1 = **`+0.202z`** (`1.043x`, `perm_p=0.0020`, `97.0%` rep, `67` KOLs). Indirect dwell/thread effect, not a URL penalty. | **MISLEADING** |
| **C05** | **"I made a site where..." / "I built..." + Link** goes viral | `@CaptainCKeth` (`2137939045955104865`) | **NO (`0` hits):** No phrase/template rules in `x-algorithm` | **Split result:** Builder hooks overall (`n=67`, `39` KOLs) = **`+0.411z` (`1.332x`, `perm_p=0.0005`, `99.0%` rep)**; builder hooks *with link in Post 1* (`n=18`, `13` KOLs) = `+0.166z` (`0.927x`, `perm_p=0.466`, `43%` rep -> NULL). Hook works; put link in Reply 1. | **MISLEADING** *(Hook TRUE, Link-in-Post-1 FALSE)* |
| **C06** | **Monthly impression cap / throttling** after viral hits or past 30k–150k followers | `@DoDeportations` (`2132855369215181080`) | **NO (`0` hits):** Zero monthly cap or post-viral throttle in `x-algorithm` | **FALSE (`N=6,529`, `77` paired KOLs):** Next 1 post after a `>10x` viral hit = `+0.127z` (`1.137x`, `perm_p=0.086`); next 3 posts = `+0.056z` (`1.103x`, `perm_p=0.216`). Median views rise monotonically with followers (`1.4k` -> `35.3k`). | **FALSE** |
| **C07** | **Engagement pods / groupchats** boost your posts in For You | `@jaggadaku931` (`2137771462283120876`) & `param.rs:498-503` | **EXPLICITLY NEUTRALIZED:** `param.rs:498-503` states direct navigation (coordinating via groupchat) has **zero** ranking impact; only Home-Timeline-served engagements count | N/A (unlabeled in public timelines; **code-settled**) | **FALSE** |
| **C08** | **Reply-guy blitzes** (320 replies/day) are the best growth hack | `@KevinFengX` (`2133292713910911273`) | **Partial + Spam Filter:** `ReplyWeight = 5.0` (`+15.0` mutual = `20.0`, `param.rs:510-516`), **but** `grox/flows/reply_spam/` + `VFFilter` (`vf_filter.rs`) flag & drop spam blitzes | **Targeting beats volume (Wave 4, `N=2,103` cold replies, `83` KOLs):** Early (`<60m`) root replies (`3.27x` vs nested) on `100k–1M` posts with `10–50` replies (`5.5x` vs `200+`) + media (`1.59x`) work; raw 320/day blitzes trigger `VFFilter`. | **MISLEADING** |
| **C09** | **Quote-tweets & copy-link shares** carry ~10x–28x the weight of likes | `@orangeblood_07` (`2137525432425804160`), `@ConcaveWindow` (`2134984473829912791`) | **YES (probability caveat):** `ShareViaCopyLinkWeight = 20.0`, `QuoteWeight = 7.0`, `ReplyWeight = 5.0`, `FavoriteWeight = 0.708` (`param.rs:504-558`); `param.rs:478-485` warns weights multiply `P(action)`, not raw counts | **CONFIRMED (`N=5,981`):** `quote/like` is the #1 standardized predictor in joint within-author OLS (**`beta=+0.188`, `t=15.24`, `p=1.8e-51`**). | **TRUE** |
| **C10** | **Native video** gets a massive algorithm boost (`PostVideoWeight = 25.0`) | `@adrianshaw_` (`2133979989699965313`) | **YES:** `PostVideoWeight = 25.0` (`param.rs:584-588`, `vm-ranker/params.rs:151-155`) | **CONFIRMED (`N=6,529`, `82` paired KOLs):** **`+0.265z` (`1.117x`, `perm_p=0.0005`, `100.0%` split-half)**; `1.93x` enriched in `>10x` viral outliers. | **TRUE** |
| **C11** | **Out-of-network posts** take a 25% cut, yet non-followers drive viral reach | `@d2fl` (`2137537802933837866`), `@1337isnot1337` (`2128504078711803987`) | **YES:** `OonWeightFactor = 0.75` (`vm-ranker/params.rs:302-306`), `NewUserOonWeightFactor = 0.00001` (`vm-ranker/params.rs:338-342`) | **CONFIRMED (`N=6,529`, `981.8M` views):** Just `7.14%` of posts exceed the author's follower count, yet they generate **`49.31%` of all corpus impressions**. | **TRUE** |
| **C12** | **Posts drop out of For You after 48 hours** | `@ConcaveWindow` (`2134984473829912791`) | **YES:** `MAX_POST_AGE = 48 * 60 * 60` (`home-mixer/params/config.rs:42`, `age_filter.rs`, `tweet_mixer_source.rs:17`) | **Consistent (`N=6,529`, `61` paired KOLs):** `>48h` vs `6–48h` posts = `+0.183z` (`1.051x`, `perm_p=0.0005`, `100%` rep), reflecting cumulative impressions across the 48h window before cutoff. | **TRUE** |
| **C13** | **X Premium / Blue Check** gives a hardcoded algorithm multiplier | Perennial folklore (checked by `@grok`, `2133891369064132865`) | **NO (`0` hits in 2026):** Zero `blue_verified` ranking multiplier in `xai-org/x-algorithm`; `SubscriptionLevel::Premium` only skips ads (`ads/user_load.rs:119-122`). Legacy 2023 `the-algorithm` had `AuthorIsBlueVerifiedFeature` (`HomeFeatures.scala:74`). | `UNVERIFIABLE` empirically (`verified_type` not in timeline JSONs); **code-settled as FALSE (outdated 2023 folklore)**. | **FALSE** |
| **C14** | **Short punchy posts** beat long-form & threads; **hashtags** help discovery | Classic X growth folklore (`@orangeblood_07` cites `future_time_5m = 0.000225`) | **OPPOSITE:** `ContDwellTimeWeight = 0.0075` (`param.rs:601`) & `FutureTime5mWeight = 0.000225` (`vm-ranker/params.rs:91-95`) reward longer dwell; `0` hits for any hashtag boost | **REFUTED (`N=6,529`):** Long-form `>280` chars = **`+0.150z` (`1.081x`, `perm_p=0.0005`, `100%` rep)**; Self-reply threads = **`+0.452z` (`1.317x`, `perm_p=0.0005`, `100%` rep)**; Hashtags = `-0.068z` (`0.979x`, `perm_p=0.076`, NULL). | **FALSE** |
| **C15** | **Editing a tweet** kills reach; **posting >3x/day** hits a daily cap | Perennial X growth folklore | **NO (`0` hits):** Zero edit penalty or daily cap in `x-algorithm`; only per-feed-fetch `AuthorDiversity` (`decay=0.5, floor=0.25`, `vm-ranker/params.rs:260-276`) | **SETTLED NULL:** Edited vs unedited (`n=139` edited roots, `53` paired KOLs) = **`+0.042z` (`1.000x`, `perm_p=0.619`, `28.5%` rep)**; Daily `4th+` (`gap>=3h`, Wave 3) = `+0.015z` (`perm_p=0.838`). Only `<3h` spacing dips (`-0.104z`, `perm_p=0.0005`). | **FALSE** |

---

## 2. Deep-Dive Highlights & Statistical Proof

### 2.1 The 50,000-Follower `ColdStartFollowerCap` Myth (`@superalesha`)
`@superalesha` correctly located `ColdStartFollowerCap = 50000` in `home-mixer/params/param.rs:797-802` and `home-mixer/scorers/author_cold_start.rs:240-245`, but overstated its real-world impact. In `author_cold_start.rs:344-365`, a post is eligible **only if** ALL of the following hold simultaneously:
1. Original post (`in_reply_to_tweet_id.is_none() && retweeted_tweet_id.is_none()`)
2. `author_followers_count <= 50_000`
3. `age <= 7200` seconds (2 hours)
4. **`view_count_on_home < 200`** (`ColdStartImpressionThreshold = 200`)

When eligible, Thompson Sampling (`Beta(0.75 + favs, 49.25 + (views - favs))`) lifts **at most 1** small-account post per feed request to slot `15–16`.

| Follower Tier | KOLs (`N`) | Median Views / Follower | Median of Median Views | `%` Posts `<200` Views | `%` Viral (`>10x` Median) | `%` Posts `>Followers` |
|---|---:|---:|---:|---:|---:|---:|
| `<10k` | 6 | `0.7904` | `1,444` | **32.12%** (`89/194`) | `8.43%` | `44.99%` |
| `10k–25k` | 18 | `0.3646` | `6,652` | `9.07%` (`58/834`) | `4.51%` | `18.85%` |
| `25k–50k` | 26 | `0.1538` | `5,440` | `3.21%` (`26/1,132`) | `5.32%` | `10.04%` |
| `50k–100k` | 17 | `0.1340` | `11,455` | `0.41%` (`2/588`) | `3.77%` | `8.88%` |
| `100k–250k` | 19 | `0.1241` | `25,642` | `0.08%` (`1/868`) | `2.91%` | `8.07%` |
| `250k+` | 54 | `0.0389` | `35,317` | `0.21%` (`5/2,913`) | `1.72%` | `4.56%` |

- **Local RD (`25k–50k` vs `50k–100k`):** `views/follower` `0.1538` vs `0.1340` (`p = 0.9209`); narrow window (`35k–50k` vs `50k–80k`): `0.1693` vs `0.1566` (`p = 0.9785`).
- **Full Log-Log Step Test (`N = 140`):** $\log_{10}(\text{median\_views}) = a + 0.663 \log_{10}(\text{followers}) + 0.033 \cdot \mathbf{1}[\text{followers} > 50\text{k}]$ (`step = 1.08x`, `t = +0.231`, `p = 0.8177`).
- **Takeaway:** Cold-start rescue matters for **sub-10k accounts** (where `32%` of posts risk dying under 200 views). By 50,000 followers, organic in-network views blow past 200 impressions almost immediately — crossing 50k produces **zero empirical cliff**.

### 2.2 Bookmarks vs Quotes vs Replies vs Retweets (Joint Within-Author OLS, `N = 5,981`)
| Signal (log1p ratio per Like, within-author demeaned) | Univariate `r` (`p`) | Joint Standardized `beta` (`t`, `p`) | Weight in `xai-value-model/weights.rs` |
|---|---:|---:|---:|
| `quote_per_like` | `+0.188` (`1.9e-49`) | **`+0.188`** (`t = +15.24`, `p = 1.8e-51`) | **`7.0`** (`9.9x` Like) |
| `bookmark_per_like` | `+0.210` (`6.0e-62`) | **`+0.182`** (`t = +15.10`, `p = 1.5e-50`) | **`0.0` (NOT IN WEIGHTS!)** |
| `reply_per_like` | `-0.098` (`2.7e-14`) | `-0.135` (`t = -11.12`, `p = 1.9e-28`) | `5.0` (`+15.0` mutual) |
| `retweet_per_like` | `+0.073` (`1.9e-08`) | `+0.016` (`t = +1.34`, `p = 0.180`) | `1.0` |

**Why `bookmark_per_like` predicts views despite having `0.0` ranker weight:** High-bookmark posts are reference/utility content that independently drives `ContDwellTimeWeight` (`0.0075`), `ShareViaCopyLinkWeight` (`20.0`), and `QuoteWeight` (`7.0`).

### 2.3 Placebo Negative Controls (All Passed as NULL)
- `PLACEBO: odd_tweet_id` (`140` KOLs, `6,529` roots): `+0.018z` (`1.008x`), `perm_p = 0.4808`, split-half `57.5%` -> **PASS (NULL)**
- `PLACEBO: even_second` (`140` KOLs, `6,529` roots): `+0.041z` (`1.010x`), `perm_p = 0.1020`, split-half `90.0%` -> **PASS (NULL)**
- `PLACEBO: random_50k_step` (`140` KOLs): `-0.0069 log10`, `t = -0.071`, `p = 0.9437` -> **PASS (NULL)**

---

## 3. Reproducibility & Artifacts
- Reproducible script: `./audit_wave5_folklore.py`
- Machine-readable JSON: `./folklore_verdicts.json`
- Report: `./REPORT.md`
