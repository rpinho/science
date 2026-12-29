# Response to Round 1 Blind Cross-Lab Referees (Claude Opus 5.6 & GPT-6.3 Astra)

Both independent blind referees (`REFEREE_R1_OPUS.md` and `REFEREE_R1_ASTRA.md`) returned `VERDICT: REJECT` and converged on the same core defects. Every FATAL and MINOR issue has been resolved in Round 2:

## 1. Privacy & Re-Identification Risk (Opus Privacy FATAL; Astra F6)
- **Critique:** Continuous `gap_h` (4 decimals), exact `et_hour`, chronological row ordering, 6-decimal `rel_views`, per-row engagement ratios, and ID/second-derived placebo bits allowed potential re-identification of pseudonymized creators from public timelines. Also `src/render_videos.py` contained a hardcoded local-volume path and `src/__pycache__/` existed locally.
- **Round 2 Fix:**
  - Replaced continuous `gap_h` with ONLY the 5 categorical spacing bins (`<1h`, `1-3h`, `3-6h`, `6-12h`, `>=12h`).
  - Replaced exact `et_hour` with ONLY the 6 categorical ET hour blocks (`00-08 ET`..`21-23 ET`).
  - Rounded `rel_views` to 1 decimal (`0.1`) and `z_log_views` to 2 decimals (`0.01`).
  - Stripped per-row `bm_like_ratio` and `quote_like_ratio` from `anonymized_roots.csv` (retaining only aggregate outlier medians in `cohort_summary.json`).
  - Randomly shuffled row order within each `author_id` (destroying chronological sequence fingerprints).
  - Removed tweet-ID and timestamp-second placebo columns; replaced with 3 deterministic synthetic random-variable placebos in `src/run_audit.py`.
  - Updated `REPORT.md` and `README.md` to describe the dataset accurately as **coarsened and pseudonymized** (not unconditionally anonymous).
  - Removed hardcoded local-volume path from `src/render_videos.py` (now takes `--vo` CLI argument) and removed `__pycache__`.

## 2. True Within-Author Fixed-Effects Estimator (Opus F1; Astra F1/F2)
- **Critique:** Pooled differences in `mean(z)` diluted within-author contrasts with zero-variance creators and leaked cross-author composition in subset tests.
- **Round 2 Fix:**
  - Replaced all binary and multi-bin tests in `src/run_audit.py` with **exact within-author fixed-effects OLS (`z_log_views ~ feature + author_FE`)** and exact FE partial F-tests, restricting identification strictly to creators with variance in both arms (`n_identifying_authors` reported for every test).
  - Added author-clustered bootstrap 95% CIs (`500x`), `2,000x` within-author permutations, proper **LOAO flip counts** (fixing the inverted keep/flip bug), and **7-fold LONO** covering all 7 creator groups (including General Macro & Tech).
  - Added a **joint multivariable author-FE OLS model** adjusting simultaneously for format, length, thread, link, and spacing (`n = 6,348`).
  - Updated verdicts honestly: `Vertical (9:16) vs Landscape (16:9) Video` (`FE beta = -0.340z [-0.659, +0.044]`, `p = 0.027`, `Bonf_p = 0.540`, `30` creators) and `Link in Post 1 vs No Link` (single posts `-0.138z`, multivariable `-0.091z [-0.217, +0.046]`) are now explicitly classified as **UNRESOLVED**, not null.

## 3. Null Wording & Causal Calibration (Opus F2, Minor 1-5; Astra F3, F4, M1-M2)
- **Critique:** Failure to reject was presented as "proven myth" / "settled null" despite wide CIs; observational findings used causal wording; split-half agreement was mislabeled as independent replication.
- **Round 2 Fix:**
  - Replaced "settled null" / "proven myth" / "NO CAP" / "NO PENALTY" with **"no effect detected"** (with explicit 95% CIs and power caveats) and **"unresolved"** where CIs span zero or tests fail Bonferroni.
  - Replaced causal verbs ("works", "avoids", "rewards") with observational wording ("associated with higher reach", "consistent with batch decay") across `REPORT.md`, `README.md`, scorecard PNG, and video narration.
  - Dropped the broken complementary split-half `1/k` comparison; reported exact identifying-author directional counts alongside LOAO and 7-fold LONO flip counts.

## 4. Code Citations & `post_video = +25.0` Interpretation (Opus F3, Minor 11; Astra M4)
- **Critique:** `post_video = +25.0` (`IsPostedVideo`) sits among predicted viewer actions and is not documented as a static bonus for video attachments; line numbers lacked pinned commit hashes; `NonNsfwConsumerSoftNsfwFilter` defaults to `false`; `NegativityDemotion` was omitted.
- **Round 2 Fix:**
  - Pinned exact commit hashes (`xai-org/x-algorithm` `303c941ad2758d42e51c1224782d25782e9dcdb6`, `twitter/the-algorithm` `c54bec0d4e029fe34926ef3258a86ccacc0d0182`) and verified line numbers (`vm-ranker/params.rs:260-278`, `params.rs:25`, `params.rs:153`, `params.rs:454-490`, `param.rs:1170`).
  - Removed the unsupported `post_video = +25.0` video-attachment claim from `REPORT.md`, `README.md`, scorecard, and videos; accurately reported `video_continuation = +0.005`, `vqv = 0.0`, `video_open = 0.0`, and `NegativityDemotion` (`default = false`).

## 5. Exact Numerical Sync & Denominators (Opus F4, Minor 7, 9; Astra F5, M5)
- **Critique:** Report CIs, sensitivity p-values, and multi-bin `rho` drifted from `audit_summary.json`; reply paired sample sizes showed whole-cohort totals (`219` / `4,533`) instead of paired totals (`191` / `2,181`); `>12h` vs `>=12h` boundary and `requirements.txt` missing.
- **Round 2 Fix:**
  - Added `src/build_report.py` to generate `REPORT.md` directly from `results/audit_summary.json`, guaranteeing 100% exact numerical sync.
  - Corrected paired reply sample sizes to **`191` media replies and `2,181` text replies** across `42` paired creators (distinct from `4,752` whole-cohort mature replies), added bootstrap 95% CI (`[1.279x, 2.153x]`) and exact two-sided sign-test `p = 0.0195`, and fixed `"1.59x more reach"` -> `"1.59x the reach"`.
  - Corrected headline sample wording (`14,838` raw posts across `166` public timelines, `159` non-empty; `6,484` mature roots across `140` normalized creators), fixed `>=12h` and `>=10x` labels, added explicit limitation on code/data time mismatch and account growth over time (Astra F3), and added `requirements.txt`.
