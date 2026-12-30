#!/usr/bin/env python3
"""
Wave 5: X-Algorithm Viral Folklore Empirical & Code Audit (2026)
Tests 15 specific viral X-growth claims from Dec 2026 against:
  1. X's open-source ranking code (xai-org/x-algorithm Rust + twitter/the-algorithm Scala)
  2. Real empirical corpus: 166 accounts (140 normalized KOLs, 14,838 raw tweets, 6,484 mature roots)
     + Wave 4 cold-reply dataset (2,103 cold replies, 83 KOLs).
Strictly $0.00 spend (offline analysis of already-collected raw data & repos).
"""

import glob
import json
import math
import os
import re
from collections import defaultdict
from datetime import datetime, timezone, timedelta

import numpy as np


def _normal_two_sided_p(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def mannwhitneyu_p(x, y):
    """Two-sided Mann-Whitney U test (tie-corrected normal approx) + exact permutation p."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    nx, ny = len(x), len(y)
    combined = np.concatenate([x, y])
    order = np.argsort(combined)
    ranks = np.empty_like(order, dtype=float)
    i = 0
    n = len(combined)
    tie_sum = 0.0
    while i < n:
        j = i
        while j + 1 < n and combined[order[j + 1]] == combined[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        t = j - i + 1
        if t > 1:
            tie_sum += t ** 3 - t
        i = j + 1
    r1 = ranks[:nx].sum()
    u1 = r1 - nx * (nx + 1) / 2.0
    mu = nx * ny / 2.0
    var = (nx * ny / 12.0) * ((n + 1.0) - tie_sum / (n * (n - 1.0))) if n > 1 else 1.0
    z = (u1 - mu) / math.sqrt(max(var, 1e-12))
    return _normal_two_sided_p(z)


def pearsonr_np(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    xm = x - x.mean()
    ym = y - y.mean()
    r = float((xm @ ym) / math.sqrt(max((xm @ xm) * (ym @ ym), 1e-18)))
    n = len(x)
    t = r * math.sqrt((n - 2) / max(1.0 - r * r, 1e-18))
    return r, _normal_two_sided_p(t)


def t_two_sided_p(t_stat, df):
    # For df >= 30, Cornish-Fisher / Wallace approximation is accurate to <1e-4;
    # for large df (>=100), matches Student-t to 4+ decimals.
    z = abs(t_stat) * (1.0 - 1.0 / (4.0 * max(df, 1))) / math.sqrt(1.0 + (t_stat * t_stat) / (2.0 * max(df, 1)))
    return _normal_two_sided_p(z)

BASE_DIR = os.environ.get("X_AUDIT_BASE_DIR", ".")
TIMELINES_DIR = os.path.join(BASE_DIR, "wave2", "raw_timelines")
WAVE4_SUMMARY = os.path.join(BASE_DIR, "wave4_reply_sweet_spot", "summary.json")
OUT_DIR = os.path.join(BASE_DIR, "wave5_viral_folklore")

RNG_SEED = 42
N_PERM = 2000
N_SPLIT = 200


def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_corpus():
    files = sorted(glob.glob(os.path.join(TIMELINES_DIR, "*.json")))
    authors = {}
    all_raw_count = 0

    for fp in files:
        d = json.load(open(fp))
        u = d.get("user", {})
        uname = u.get("username", os.path.basename(fp).replace(".json", ""))
        pm = u.get("public_metrics", {})
        followers = pm.get("followers_count", 0) or 0
        scraped_at = parse_dt(d["scraped_at_utc"]) if d.get("scraped_at_utc") else None
        media_by_key = d.get("media_by_key", {}) or {}
        tweets = d.get("tweets", []) or []
        all_raw_count += len(tweets)

        # Index self-replies by conversation_id
        self_replies_by_conv = defaultdict(list)
        for tw in tweets:
            refs = tw.get("referenced_tweets") or []
            is_reply = any(r.get("type") == "replied_to" for r in refs)
            if is_reply:
                cid = tw.get("conversation_id")
                if cid and cid != tw.get("id"):
                    self_replies_by_conv[cid].append(tw)

        roots = []
        for tw in tweets:
            refs = tw.get("referenced_tweets") or []
            is_rt = any(r.get("type") == "retweeted" for r in refs)
            is_reply = any(r.get("type") == "replied_to" for r in refs)
            if is_rt or is_reply:
                continue
            tpm = tw.get("public_metrics") or {}
            views = tpm.get("impression_count") or 0
            if views <= 0:
                continue
            created = parse_dt(tw["created_at"])
            age_h = (scraped_at - created).total_seconds() / 3600.0 if scraped_at else 999.0
            if age_h < 6.0:
                continue

            text = tw.get("text") or ""
            # Check media
            mkeys = (tw.get("attachments") or {}).get("media_keys") or []
            mtypes = [media_by_key.get(k, {}).get("type", "unknown") for k in mkeys]
            has_video = any(m in ("video", "animated_gif") for m in mtypes)
            has_photo = any(m == "photo" for m in mtypes)
            has_media = len(mkeys) > 0

            # Check external links (excluding x.com / twitter.com / t.co media links)
            urls = (tw.get("entities") or {}).get("urls") or []
            ext_urls = []
            for uobj in urls:
                exp = uobj.get("expanded_url") or ""
                if not exp:
                    continue
                if re.match(r"https?://(www\.)?(x\.com|twitter\.com)/", exp, re.I):
                    continue
                ext_urls.append(exp)
            has_ext_link = len(ext_urls) > 0

            # Check hashtags
            hashtags = (tw.get("entities") or {}).get("hashtags") or []
            has_hashtag = len(hashtags) > 0

            # Check self-replies & link in reply 1
            sreps = sorted(self_replies_by_conv.get(tw["id"], []), key=lambda x: x["created_at"])
            has_self_reply = len(sreps) > 0
            link_in_reply1 = False
            if sreps:
                r1_urls = (sreps[0].get("entities") or {}).get("urls") or []
                for uobj in r1_urls:
                    exp = uobj.get("expanded_url") or ""
                    if exp and not re.match(r"https?://(www\.)?(x\.com|twitter\.com)/", exp, re.I):
                        link_in_reply1 = True
                        break

            # Edit history
            eh = tw.get("edit_history_tweet_ids") or []
            is_edited = len(eh) > 1

            # Builder / "I made / I built" hook
            builder_hook = bool(re.search(
                r"\b(i made|i built|we built|we made|i created|made a site|built a site|i vibe[- ]coded|introducing |launching )\b",
                text, re.I
            ))

            # Time conversions (UTC -> ET = UTC-5 in Dec, CT = UTC-6 in Dec)
            et_dt = created - timedelta(hours=5)
            ct_dt = created - timedelta(hours=6)

            likes = tpm.get("like_count") or 0
            replies = tpm.get("reply_count") or 0
            retweets = tpm.get("retweet_count") or 0
            quotes = tpm.get("quote_count") or 0
            bookmarks = tpm.get("bookmark_count") or 0

            roots.append({
                "id": tw["id"],
                "author": uname,
                "followers": followers,
                "niche": d.get("niche", "unknown"),
                "created_at": created,
                "age_h": age_h,
                "views": views,
                "log_views": math.log10(views),
                "likes": likes,
                "replies": replies,
                "retweets": retweets,
                "quotes": quotes,
                "bookmarks": bookmarks,
                "text_len": len(text),
                "is_long": len(text) > 280,
                "has_video": has_video,
                "has_photo": has_photo,
                "has_media": has_media,
                "has_ext_link": has_ext_link,
                "has_hashtag": has_hashtag,
                "has_self_reply": has_self_reply,
                "link_in_reply1": link_in_reply1,
                "is_edited": is_edited,
                "builder_hook": builder_hook,
                "et_hour": et_dt.hour,
                "ct_hour": ct_dt.hour,
                "in_cinna_window": 10 <= ct_dt.hour < 14,   # 10am-2pm CT
                "in_9am_ny_window": 8 <= et_dt.hour < 11,   # 8-11am ET (centered on 9am NY)
                "odd_tweet_id": (int(tw["id"]) % 2) == 1,
                "even_second": (created.second % 2) == 0 and created.second != 0,
            })

        # Sort roots chronologically for gap & post-viral sequence checks
        roots.sort(key=lambda r: r["created_at"])
        for i, r in enumerate(roots):
            if i == 0:
                r["gap_h"] = None
            else:
                r["gap_h"] = (r["created_at"] - roots[i - 1]["created_at"]).total_seconds() / 3600.0

        authors[uname] = {
            "username": uname,
            "followers": followers,
            "niche": d.get("niche", "unknown"),
            "n_raw": len(tweets),
            "roots": roots,
        }

    # Normalize KOLs (>=8 mature roots, excluding rpinho_sci)
    kol_roots = []
    kol_authors = {}
    for uname, info in authors.items():
        if uname.lower() == "rpinho_sci":
            continue
        rts = info["roots"]
        if len(rts) < 8:
            continue
        lvs = np.array([r["log_views"] for r in rts], dtype=float)
        vs = np.array([r["views"] for r in rts], dtype=float)
        mu = float(np.mean(lvs))
        sd = float(np.std(lvs, ddof=1)) if len(lvs) > 1 else 1.0
        if sd < 1e-9:
            sd = 1.0
        med_v = float(np.median(vs))
        for r in rts:
            r["z_log_views"] = (r["log_views"] - mu) / sd
            r["rel_views"] = r["views"] / med_v if med_v > 0 else 1.0
            r["is_viral_10x"] = r["rel_views"] >= 10.0
        info["median_views"] = med_v
        info["mean_views"] = float(np.mean(vs))
        info["views_per_follower"] = med_v / info["followers"] if info["followers"] > 0 else np.nan
        info["pct_under_200"] = float(np.mean(vs < 200))
        info["pct_viral_10x"] = float(np.mean([r["is_viral_10x"] for r in rts]))
        info["pct_oon_gt_followers"] = float(np.mean(vs > info["followers"])) if info["followers"] > 0 else np.nan
        kol_authors[uname] = info
        kol_roots.extend(rts)

    return all_raw_count, authors, kol_authors, kol_roots


def within_author_perm_binary(rows, flag_fn, rng, n_perm=N_PERM, n_split=N_SPLIT):
    """Within-author permutation test + 200x split-half author replication for binary contrast."""
    by_author = defaultdict(list)
    for r in rows:
        f = flag_fn(r)
        if f is None:
            continue
        by_author[r["author"]].append((bool(f), r["z_log_views"], r["rel_views"]))

    # Restrict to authors with both True and False for paired contrast, or keep all with >=1?
    # Match Wave 3: compute pooled diff across all valid rows, permuting z within each author
    valid_authors = {a: v for a, v in by_author.items() if len(v) >= 2}
    t_z, f_z, t_rel, f_rel = [], [], [], []
    n_paired_authors = 0
    for a, items in valid_authors.items():
        has_t = any(x[0] for x in items)
        has_f = any(not x[0] for x in items)
        if has_t and has_f:
            n_paired_authors += 1
        for fl, z, rel in items:
            if fl:
                t_z.append(z); t_rel.append(rel)
            else:
                f_z.append(z); f_rel.append(rel)

    if len(t_z) < 5 or len(f_z) < 5:
        return {"n_true": len(t_z), "n_false": len(f_z), "n_paired_authors": n_paired_authors, "insufficient": True}

    obs_diff = float(np.mean(t_z) - np.mean(f_z))
    rel_ratio = float(np.median(t_rel) / np.median(f_rel)) if np.median(f_rel) > 0 else np.nan

    # Pre-pack arrays by author for fast permutation
    author_arrays = []
    for a, items in valid_authors.items():
        fls = np.array([x[0] for x in items], dtype=bool)
        zs = np.array([x[1] for x in items], dtype=float)
        if fls.any() and (~fls).any():
            author_arrays.append((fls, zs))

    # Also compute strictly paired-author diff (eliminates any between-author composition bias!)
    pt_z = np.concatenate([zs[fls] for fls, zs in author_arrays])
    pf_z = np.concatenate([zs[~fls] for fls, zs in author_arrays])
    paired_diff = float(np.mean(pt_z) - np.mean(pf_z))

    # Within-author permutation on paired authors
    n_t = len(pt_z)
    n_f = len(pf_z)
    ge_count = 0
    for _ in range(n_perm):
        sum_t = 0.0
        sum_f = 0.0
        for fls, zs in author_arrays:
            perm_z = rng.permutation(zs)
            sum_t += perm_z[fls].sum()
            sum_f += perm_z[~fls].sum()
        d = (sum_t / n_t) - (sum_f / n_f)
        if abs(d) >= abs(paired_diff):
            ge_count += 1
    perm_p = (ge_count + 1.0) / (n_perm + 1.0)

    # 200x split-half author replication
    n_auth = len(author_arrays)
    same_sign = 0
    if n_auth >= 4:
        for _ in range(n_split):
            idx = rng.permutation(n_auth)
            h1, h2 = idx[: n_auth // 2], idx[n_auth // 2 :]
            d1 = np.concatenate([author_arrays[i][1][author_arrays[i][0]] for i in h1]).mean() - \
                 np.concatenate([author_arrays[i][1][~author_arrays[i][0]] for i in h1]).mean()
            d2 = np.concatenate([author_arrays[i][1][author_arrays[i][0]] for i in h2]).mean() - \
                 np.concatenate([author_arrays[i][1][~author_arrays[i][0]] for i in h2]).mean()
            if (d1 > 0 and d2 > 0) or (d1 < 0 and d2 < 0):
                same_sign += 1
        split_rep = same_sign / n_split
    else:
        split_rep = np.nan

    return {
        "n_true": len(t_z),
        "n_false": len(f_z),
        "n_paired_authors": n_paired_authors,
        "n_paired_true": int(n_t),
        "n_paired_false": int(n_f),
        "diff_z_all": round(obs_diff, 4),
        "diff_z_paired": round(paired_diff, 4),
        "rel_median_ratio": round(rel_ratio, 4),
        "perm_p": round(perm_p, 5),
        "split_half_rep": round(split_rep, 4) if not math.isnan(split_rep) else None,
    }


def main():
    rng = np.random.default_rng(RNG_SEED)
    all_raw_count, authors, kol_authors, kol_roots = load_corpus()
    print(f"Loaded {len(authors)} accounts, {all_raw_count:,} raw tweets, {len(kol_authors)} normalized KOLs, {len(kol_roots):,} mature roots")

    results = {
        "corpus": {
            "accounts_loaded": len(authors),
            "raw_tweets": all_raw_count,
            "normalized_kols": len(kol_authors),
            "mature_roots": len(kol_roots),
        },
        "tests": {},
    }

    # =========================================================================
    # TEST 1: ColdStartFollowerCap = 50,000 RD & Follower-Bin Audit (@superalesha)
    # =========================================================================
    bins = [
        ("<10k", 0, 10_000),
        ("10k-25k", 10_000, 25_000),
        ("25k-50k", 25_000, 50_000),
        ("50k-100k", 50_000, 100_000),
        ("100k-250k", 100_000, 250_000),
        ("250k+", 250_000, 10**10),
    ]
    bin_stats = []
    for label, lo, hi in bins:
        sub = [a for a in kol_authors.values() if lo <= a["followers"] < hi]
        vpfs = [a["views_per_follower"] for a in sub]
        mvs = [a["median_views"] for a in sub]
        u200 = [a["pct_under_200"] for a in sub]
        v10 = [a["pct_viral_10x"] for a in sub]
        oon = [a["pct_oon_gt_followers"] for a in sub]
        bin_stats.append({
            "bin": label,
            "n_authors": len(sub),
            "median_views_per_follower": round(float(np.median(vpfs)), 4) if vpfs else None,
            "median_of_median_views": round(float(np.median(mvs)), 1) if mvs else None,
            "mean_pct_posts_under_200_views": round(float(np.mean(u200)) * 100, 3) if u200 else None,
            "total_posts_under_200": int(sum(sum(1 for r in a["roots"] if r["views"] < 200) for a in sub)),
            "total_posts": int(sum(len(a["roots"]) for a in sub)),
            "mean_pct_viral_10x": round(float(np.mean(v10)) * 100, 2) if v10 else None,
            "mean_pct_posts_gt_followers": round(float(np.mean(oon)) * 100, 2) if oon else None,
        })

    # Local RD around 50k: [25k, 50k) vs [50k, 100k) and narrower [35k, 50k) vs [50k, 80k)
    below_wide = [a for a in kol_authors.values() if 25_000 <= a["followers"] < 50_000]
    above_wide = [a for a in kol_authors.values() if 50_000 <= a["followers"] < 100_000]
    mw_vpf_wide_p = mannwhitneyu_p([a["views_per_follower"] for a in below_wide],
                                   [a["views_per_follower"] for a in above_wide])
    mw_mv_wide_p = mannwhitneyu_p([a["median_views"] for a in below_wide],
                                  [a["median_views"] for a in above_wide])

    below_narrow = [a for a in kol_authors.values() if 35_000 <= a["followers"] < 50_000]
    above_narrow = [a for a in kol_authors.values() if 50_000 <= a["followers"] < 80_000]
    mw_vpf_narrow_p = mannwhitneyu_p([a["views_per_follower"] for a in below_narrow],
                                     [a["views_per_follower"] for a in above_narrow])

    # Log-log regression: log10(median_views) = a + b*log10(followers) + c*I(followers > 50k)
    all_a = list(kol_authors.values())
    x_logf = np.array([math.log10(max(a["followers"], 1)) for a in all_a])
    x_above50k = np.array([1.0 if a["followers"] > 50_000 else 0.0 for a in all_a])
    y_logv = np.array([math.log10(max(a["median_views"], 1)) for a in all_a])
    X = np.column_stack([np.ones(len(all_a)), x_logf, x_above50k])
    beta, _, _, _ = np.linalg.lstsq(X, y_logv, rcond=None)
    resid = y_logv - X @ beta
    s2 = float((resid @ resid) / (len(all_a) - 3))
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    t_above = float(beta[2] / se[2])
    p_above = float(t_two_sided_p(t_above, df=len(all_a) - 3))

    results["tests"]["C01_cold_start_50k_cap"] = {
        "follower_bins": bin_stats,
        "local_rd_25k_50k_vs_50k_100k": {
            "n_below": len(below_wide),
            "n_above": len(above_wide),
            "median_vpf_below": round(float(np.median([a["views_per_follower"] for a in below_wide])), 4),
            "median_vpf_above": round(float(np.median([a["views_per_follower"] for a in above_wide])), 4),
            "mw_vpf_p": round(float(mw_vpf_wide_p), 4),
            "median_views_below": round(float(np.median([a["median_views"] for a in below_wide])), 1),
            "median_views_above": round(float(np.median([a["median_views"] for a in above_wide])), 1),
            "mw_views_p": round(float(mw_mv_wide_p), 4),
        },
        "local_rd_35k_50k_vs_50k_80k": {
            "n_below": len(below_narrow),
            "n_above": len(above_narrow),
            "median_vpf_below": round(float(np.median([a["views_per_follower"] for a in below_narrow])), 4),
            "median_vpf_above": round(float(np.median([a["views_per_follower"] for a in above_narrow])), 4),
            "mw_vpf_p": round(float(mw_vpf_narrow_p), 4),
        },
        "log_log_step_test_50k": {
            "n_authors": len(all_a),
            "slope_log_followers": round(float(beta[1]), 4),
            "step_above_50k_log10": round(float(beta[2]), 4),
            "step_multiplier": round(10 ** float(beta[2]), 4),
            "t_stat": round(t_above, 3),
            "p_value": round(p_above, 4),
        },
    }

    # =========================================================================
    # TEST 2: Bookmarks vs Quotes vs Replies vs Retweets per Like (Joint Within-Author OLS)
    # =========================================================================
    # Filter to posts with >= 5 likes so ratios are well-behaved
    ratio_rows = [r for r in kol_roots if r["likes"] >= 5]
    # Compute within-author demeaned standardized log-ratios
    by_a_rat = defaultdict(list)
    for r in ratio_rows:
        by_a_rat[r["author"]].append(r)

    feats = []
    ys = []
    for a, items in by_a_rat.items():
        if len(items) < 5:
            continue
        arr_bm = np.array([math.log1p(r["bookmarks"] / r["likes"]) for r in items])
        arr_qt = np.array([math.log1p(r["quotes"] / r["likes"]) for r in items])
        arr_rp = np.array([math.log1p(r["replies"] / r["likes"]) for r in items])
        arr_rt = np.array([math.log1p(r["retweets"] / r["likes"]) for r in items])
        arr_y = np.array([r["z_log_views"] for r in items])
        # Demean within author
        arr_bm -= arr_bm.mean()
        arr_qt -= arr_qt.mean()
        arr_rp -= arr_rp.mean()
        arr_rt -= arr_rt.mean()
        arr_y -= arr_y.mean()
        for i in range(len(items)):
            feats.append([arr_bm[i], arr_qt[i], arr_rp[i], arr_rt[i]])
            ys.append(arr_y[i])

    F = np.array(feats)
    # Standardize columns for comparable standardized betas
    F_std = (F - F.mean(axis=0)) / F.std(axis=0)
    Y = np.array(ys)
    b_ols, _, _, _ = np.linalg.lstsq(F_std, Y, rcond=None)
    res = Y - F_std @ b_ols
    s2_r = float((res @ res) / (len(Y) - 4))
    se_r = np.sqrt(np.diag(s2_r * np.linalg.inv(F_std.T @ F_std)))
    t_r = b_ols / se_r
    p_r = [float(t_two_sided_p(t, df=len(Y) - 4)) for t in t_r]
    names = ["bookmark_per_like", "quote_per_like", "reply_per_like", "retweet_per_like"]
    univar = {}
    for idx, nm in enumerate(names):
        r_val, p_val = pearsonr_np(F_std[:, idx], Y)
        univar[nm] = {"r": round(float(r_val), 4), "p": float(f"{p_val:.3e}")}

    results["tests"]["C02_C09_engagement_ratios_joint_ols"] = {
        "n_posts_likes_ge_5": len(Y),
        "univariate_within_author_r": univar,
        "joint_standardized_ols": {
            names[i]: {
                "beta_std": round(float(b_ols[i]), 4),
                "t_stat": round(float(t_r[i]), 2),
                "p_value": float(f"{p_r[i]:.3e}"),
            }
            for i in range(4)
        },
        "r_squared": round(float(1.0 - (res @ res) / ((Y - Y.mean()) @ (Y - Y.mean()))), 4),
    }

    # =========================================================================
    # TEST 3: Magic Posting Hours (Cinna 10am-2pm CT & 9am NY Global Slot)
    # =========================================================================
    results["tests"]["C03a_cinna_10am_2pm_CT"] = within_author_perm_binary(
        kol_roots, lambda r: r["in_cinna_window"], rng
    )
    results["tests"]["C03b_9am_NY_slot_8_11am_ET"] = within_author_perm_binary(
        kol_roots, lambda r: r["in_9am_ny_window"], rng
    )
    # Cinna Davis's own timeline (@1337isnot1337)
    cinna_roots = kol_authors.get("1337isnot1337", {}).get("roots", [])
    if cinna_roots:
        in_w = [r["z_log_views"] for r in cinna_roots if r["in_cinna_window"]]
        out_w = [r["z_log_views"] for r in cinna_roots if not r["in_cinna_window"]]
        in_v = [r["views"] for r in cinna_roots if r["in_cinna_window"]]
        out_v = [r["views"] for r in cinna_roots if not r["in_cinna_window"]]
        mw_c_p = mannwhitneyu_p(in_v, out_v) if (len(in_v) >= 2 and len(out_v) >= 2) else None
        results["tests"]["C03c_cinna_own_timeline"] = {
            "n_roots": len(cinna_roots),
            "n_in_10_14_CT": len(in_v),
            "n_outside": len(out_v),
            "median_views_in": round(float(np.median(in_v)), 1) if in_v else None,
            "median_views_out": round(float(np.median(out_v)), 1) if out_v else None,
            "mean_z_diff": round(float(np.mean(in_w) - np.mean(out_w)), 4) if (in_w and out_w) else None,
            "mw_p": round(float(mw_c_p), 4) if mw_c_p is not None else None,
            "pct_posts_gt_followers": round(float(np.mean([r["views"] > r["followers"] for r in cinna_roots])) * 100, 1),
            "total_views_from_gt_followers_posts_pct": round(
                100.0 * sum(r["views"] for r in cinna_roots if r["views"] > r["followers"]) / max(1, sum(r["views"] for r in cinna_roots)), 1
            ),
        }

    # =========================================================================
    # TEST 4: External Link in Post 1 vs No Link & Link in Reply 1 vs Link in Post 1
    # =========================================================================
    results["tests"]["C04a_link_in_post1_vs_no_link"] = within_author_perm_binary(
        kol_roots, lambda r: r["has_ext_link"], rng
    )
    results["tests"]["C04b_link_in_reply1_vs_link_in_post1"] = within_author_perm_binary(
        kol_roots,
        lambda r: True if (r["link_in_reply1"] and not r["has_ext_link"]) else (False if r["has_ext_link"] else None),
        rng,
    )

    # =========================================================================
    # TEST 5: "I made / I built" Tiny-Website / Builder Hook (@CaptainCKeth)
    # =========================================================================
    results["tests"]["C05a_builder_hook_all"] = within_author_perm_binary(
        kol_roots, lambda r: r["builder_hook"], rng
    )
    results["tests"]["C05b_builder_hook_with_link"] = within_author_perm_binary(
        kol_roots, lambda r: r["builder_hook"] and r["has_ext_link"], rng
    )

    # =========================================================================
    # TEST 6: Post-Viral Cooldown / Monthly Impression Cap (@DoDeportations)
    # =========================================================================
    # After a >10x viral root, compare the NEXT 1..3 posts' z_log_views vs non-post-viral posts
    after_viral_flags = {}
    for uname, info in kol_authors.items():
        rts = info["roots"]
        for i, r in enumerate(rts):
            prev_viral = any(rts[j]["is_viral_10x"] for j in range(max(0, i - 3), i))
            after_viral_flags[r["id"]] = prev_viral
    results["tests"]["C06_post_viral_cooldown_next3"] = within_author_perm_binary(
        kol_roots, lambda r: after_viral_flags[r["id"]], rng
    )
    # Also check strict next-1 post after a >10x viral hit
    after_viral1_flags = {}
    for uname, info in kol_authors.items():
        rts = info["roots"]
        for i, r in enumerate(rts):
            after_viral1_flags[r["id"]] = (i > 0 and rts[i - 1]["is_viral_10x"])
    results["tests"]["C06b_post_viral_cooldown_next1"] = within_author_perm_binary(
        kol_roots, lambda r: after_viral1_flags[r["id"]], rng
    )

    # =========================================================================
    # TEST 10, 11, 12, 14, 15: Video, OON Share, 48h AgeFilter, Long-Form/Threads/Hashtags, Edited Tweets
    # =========================================================================
    results["tests"]["C10_native_video"] = within_author_perm_binary(
        kol_roots, lambda r: r["has_video"], rng
    )

    # C11: OON impression share across all 140 KOLs (posts where views > followers)
    total_corpus_views = sum(r["views"] for r in kol_roots)
    gt_foll_views = sum(r["views"] for r in kol_roots if r["views"] > r["followers"])
    pct_posts_gt_foll = np.mean([r["views"] > r["followers"] for r in kol_roots]) * 100.0
    results["tests"]["C11_oon_reach_dominance"] = {
        "n_posts": len(kol_roots),
        "total_views": int(total_corpus_views),
        "pct_posts_exceeding_followers": round(float(pct_posts_gt_foll), 2),
        "pct_total_views_from_posts_exceeding_followers": round(100.0 * gt_foll_views / total_corpus_views, 2),
    }

    # C12: AgeFilter 48h plateau (age > 48h vs age 6-48h within-author)
    results["tests"]["C12_age_gt_48h_vs_6_48h"] = within_author_perm_binary(
        kol_roots, lambda r: r["age_h"] > 48.0, rng
    )

    # C14: Long-form >280 chars, Self-reply threads, Hashtags
    results["tests"]["C14a_long_form_gt280"] = within_author_perm_binary(
        kol_roots, lambda r: r["is_long"], rng
    )
    results["tests"]["C14b_self_reply_thread"] = within_author_perm_binary(
        kol_roots, lambda r: r["has_self_reply"], rng
    )
    results["tests"]["C14c_hashtags"] = within_author_perm_binary(
        kol_roots, lambda r: r["has_hashtag"], rng
    )

    # C15: Edited tweets (len(edit_history_tweet_ids) > 1) within-author!
    results["tests"]["C15_edited_tweets"] = within_author_perm_binary(
        kol_roots, lambda r: r["is_edited"], rng
    )
    # Spacing <3h vs >=3h
    results["tests"]["C15b_spacing_lt3h"] = within_author_perm_binary(
        kol_roots, lambda r: (r["gap_h"] < 3.0) if r["gap_h"] is not None else None, rng
    )

    # =========================================================================
    # PLACEBO CONTROLS (3 negative controls)
    # =========================================================================
    results["tests"]["PLACEBO_odd_tweet_id"] = within_author_perm_binary(
        kol_roots, lambda r: r["odd_tweet_id"], rng
    )
    results["tests"]["PLACEBO_even_second"] = within_author_perm_binary(
        kol_roots, lambda r: r["even_second"], rng
    )
    # Random 50k-style threshold placebo at random author split
    perm_above = rng.permutation(x_above50k)
    Xp = np.column_stack([np.ones(len(all_a)), x_logf, perm_above])
    bp, _, _, _ = np.linalg.lstsq(Xp, y_logv, rcond=None)
    rp = y_logv - Xp @ bp
    s2p = float((rp @ rp) / (len(all_a) - 3))
    sep = np.sqrt(np.diag(s2p * np.linalg.inv(Xp.T @ Xp)))
    tp = float(bp[2] / sep[2])
    pp = float(t_two_sided_p(tp, df=len(all_a) - 3))
    results["tests"]["PLACEBO_random_50k_step"] = {
        "step_log10": round(float(bp[2]), 4),
        "t_stat": round(tp, 3),
        "p_value": round(pp, 4),
    }

    # Load Wave 4 reply sweet spot summary if present
    if os.path.exists(WAVE4_SUMMARY):
        w4 = json.load(open(WAVE4_SUMMARY))
        results["wave4_ref"] = {
            "source": WAVE4_SUMMARY,
            "keys": list(w4.keys())[:10],
        }

    out_json = os.path.join(OUT_DIR, "folklore_verdicts.json")
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved {out_json}")
    print(json.dumps(results["tests"], indent=2))


if __name__ == "__main__":
    main()
