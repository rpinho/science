#!/usr/bin/env python3
"""Reproducible within-author fixed-effects statistical audit of X ranking factors (2026).

Reads coarsened, row-shuffled, privacy-scrubbed feature tables in results/ and computes:
- True within-author fixed-effects OLS slopes (z_log_views ~ feature + author_FE)
  where identification comes strictly from creators with >= 1 post in both arms
- Author-clustered bootstrap 95% confidence intervals (500 resamples)
- 2,000x within-author permutation tests (perm_p)
- Benjamini-Hochberg FDR (bh_q) & Bonferroni (bonf_p) across 20 prespecified hypotheses
- Leave-One-Author-Out (LOAO) & 7-fold Leave-One-Niche-Out (LONO) sign-flip stability
- 3 synthetic random-variable placebo controls
- Multivariable author-FE joint model & mechanistic sensitivity checks
- Within-author paired reply-media lift with bootstrap 95% CI & exact two-sided sign test
"""
import csv
import json
import math
import os
import statistics
from collections import defaultdict

import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
ROOTS_CSV = os.path.join(RESULTS_DIR, "anonymized_roots.csv")
REPLIES_CSV = os.path.join(RESULTS_DIR, "anonymized_reply_media_paired.csv")
COHORT_JSON = os.path.join(RESULTS_DIR, "cohort_summary.json")
OUT_JSON = os.path.join(RESULTS_DIR, "audit_summary.json")

N_PERM = 2000
N_BOOT = 500
N_BOOT_BIN = 1000

ALL_NICHES_7 = [
    "ai_benchmarks_builders",
    "astro_space",
    "math_lean",
    "metascience_audits",
    "bio_protein_compbio",
    "earth_ocean_physics_visuals",
    "general_macro_tech",
]


def boot_ci_np(arr: np.ndarray, stat: str = "median", n_boot: int = N_BOOT_BIN, seed: int = 42):
    n = len(arr)
    if n == 0:
        return {"n": 0, "est": None, "lo": None, "hi": None}
    est = float(np.median(arr) if stat == "median" else np.mean(arr))
    if n < 3:
        return {"n": n, "est": round(est, 4), "lo": round(float(np.min(arr)), 4), "hi": round(float(np.max(arr)), 4)}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    samples = arr[idx]
    boots = np.median(samples, axis=1) if stat == "median" else np.mean(samples, axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"n": int(n), "est": round(est, 4), "lo": round(float(lo), 4), "hi": round(float(hi), 4)}


def within_author_permute_z(z: np.ndarray, author_slices: list, rng: np.random.Generator) -> np.ndarray:
    out = np.empty_like(z)
    for start, end in author_slices:
        seg = z[start:end]
        out[start:end] = seg[rng.permutation(end - start)]
    return out


def fe_binary_slope(z: np.ndarray, m: np.ndarray, author_slices: list) -> float:
    """Exact within-author fixed-effects OLS slope for binary predictor m on outcome z."""
    num = 0.0
    den = 0.0
    for start, end in author_slices:
        ms = m[start:end]
        zs = z[start:end]
        m_mean = np.mean(ms)
        if m_mean <= 0.0 or m_mean >= 1.0:
            continue
        dm = ms - m_mean
        dz = zs - np.mean(zs)
        num += float(np.dot(dm, dz))
        den += float(np.dot(dm, dm))
    return num / den if den > 1e-12 else 0.0


def fe_multibin_f(z: np.ndarray, codes: np.ndarray, k: int, author_slices: list) -> tuple:
    """Exact within-author fixed-effects partial F-stat and demeaned bin means (ref = bin 0)."""
    n = len(z)
    n_auth = len(author_slices)
    if n <= n_auth + k:
        return 0.0, [0.0] * k

    # Demean z and indicator matrix X (k-1 columns, dropping bin 0) within each author
    z_tilde = np.empty(n, dtype=float)
    X_tilde = np.zeros((n, k - 1), dtype=float)
    for start, end in author_slices:
        zs = z[start:end]
        cs = codes[start:end]
        z_tilde[start:end] = zs - np.mean(zs)
        for j in range(1, k):
            col = (cs == j).astype(float)
            X_tilde[start:end, j - 1] = col - np.mean(col)

    ss_null = float(np.dot(z_tilde, z_tilde))
    if ss_null <= 1e-12:
        return 0.0, [0.0] * k

    beta, _, rank, _ = np.linalg.lstsq(X_tilde, z_tilde, rcond=None)
    resid = z_tilde - X_tilde @ beta
    ss_resid = float(np.dot(resid, resid))
    df_num = max(1, int(rank))
    df_den = n - n_auth - df_num
    if df_den <= 0 or ss_resid <= 1e-12:
        return 0.0, [0.0] + [float(b) for b in beta]
    f_stat = ((ss_null - ss_resid) / df_num) / (ss_resid / df_den)
    # Center bin effects around 0 for readability
    effs = np.array([0.0] + [float(b) for b in beta])
    effs = effs - np.mean(effs)
    return float(max(0.0, f_stat)), [float(x) for x in effs]


def benjamini_hochberg(pvals: list) -> list:
    m = len(pvals)
    if m == 0:
        return []
    indexed = sorted(enumerate(pvals), key=lambda x: x[1])
    qvals = [0.0] * m
    prev_q = 1.0
    for rank_idx in range(m - 1, -1, -1):
        orig_i, p = indexed[rank_idx]
        q = min(prev_q, p * m / (rank_idx + 1))
        qvals[orig_i] = round(min(1.0, q), 6)
        prev_q = q
    return qvals


def build_slices(authors: list) -> list:
    slices = []
    start = 0
    for i in range(1, len(authors)):
        if authors[i] != authors[start]:
            slices.append((start, i))
            start = i
    if authors:
        slices.append((start, len(authors)))
    return slices


def test_binary_fe(name, rows, mask_fn, elig_fn=None, is_placebo=False, seed=100):
    """Within-author fixed-effects binary contrast with clustered bootstrap CI, permutation p, LOAO & 7-fold LONO."""
    sub = [r for r in rows if (elig_fn(r) if elig_fn else True)]
    sub.sort(key=lambda r: r["author_id"])
    n = len(sub)
    if n < 10:
        return None
    z = np.array([r["z_log_views"] for r in sub], dtype=float)
    rel = np.array([r["rel_views"] for r in sub], dtype=float)
    m = np.array([1.0 if mask_fn(r) else 0.0 for r in sub], dtype=float)
    authors = [r["author_id"] for r in sub]
    niches = [r["niche"] for r in sub]

    n1 = int(np.sum(m == 1.0))
    n0 = int(np.sum(m == 0.0))
    if n1 < 5 or n0 < 5:
        return None

    author_slices = build_slices(authors)
    # Count identifying authors (those with >= 1 post in BOTH arms)
    id_authors = []
    for s, e in author_slices:
        ms = m[s:e]
        if np.any(ms == 1.0) and np.any(ms == 0.0):
            id_authors.append(authors[s])
    n_id_authors = len(id_authors)
    if n_id_authors < 3:
        return None

    # Observed within-author FE slope + descriptive pooled relative ratio
    obs_beta = fe_binary_slope(z, m, author_slices)
    med_rel1 = float(np.median(rel[m == 1.0]))
    med_rel0 = float(np.median(rel[m == 0.0]))
    rel_ratio = med_rel1 / med_rel0 if med_rel0 > 0 else None

    # 2,000x within-author permutation test on exact FE slope
    rng = np.random.default_rng(seed)
    ge_count = 0
    abs_obs = abs(obs_beta)
    # Precompute within-author demeaned m and denominator for fast exact permutation
    dm = np.zeros(n, dtype=float)
    den = 0.0
    active_slices = []
    for s, e in author_slices:
        ms = m[s:e]
        mm = float(np.mean(ms))
        if 0.0 < mm < 1.0:
            dms = ms - mm
            dm[s:e] = dms
            den += float(np.dot(dms, dms))
            active_slices.append((s, e))

    for _ in range(N_PERM):
        num_p = 0.0
        for s, e in active_slices:
            seg = z[s:e]
            zp = seg[rng.permutation(e - s)]
            num_p += float(np.dot(dm[s:e], zp))
        bp = num_p / den
        if abs(bp) >= abs_obs - 1e-12:
            ge_count += 1
    perm_p = (ge_count + 1) / (N_PERM + 1)

    # Author-clustered bootstrap 95% CI on FE slope (resampling identifying authors with replacement)
    auth_to_slice = {authors[s]: (s, e) for s, e in active_slices}
    auth_num_den = []
    for a in id_authors:
        s, e = auth_to_slice[a]
        dms = dm[s:e]
        dzs = z[s:e] - np.mean(z[s:e])
        auth_num_den.append((float(np.dot(dms, dzs)), float(np.dot(dms, dms))))
    auth_num_den = np.array(auth_num_den, dtype=float)

    rng_b = np.random.default_rng(seed + 333)
    picks = rng_b.integers(0, n_id_authors, size=(N_BOOT, n_id_authors))
    boot_nums = np.sum(auth_num_den[picks, 0], axis=1)
    boot_dens = np.sum(auth_num_den[picks, 1], axis=1)
    boot_betas = boot_nums / np.maximum(boot_dens, 1e-12)
    ci_lo, ci_hi = np.percentile(boot_betas, [2.5, 97.5])

    # Leave-One-Author-Out (LOAO) across identifying authors (counting SIGN FLIPS)
    total_num = float(np.sum(auth_num_den[:, 0]))
    total_den = float(np.sum(auth_num_den[:, 1]))
    loao_betas = []
    loao_flips = 0
    for idx_a in range(n_id_authors):
        d_rem = total_den - auth_num_den[idx_a, 1]
        if d_rem <= 1e-12:
            continue
        b_rem = (total_num - auth_num_den[idx_a, 0]) / d_rem
        loao_betas.append(b_rem)
        if (obs_beta > 0 and b_rem <= 0) or (obs_beta < 0 and b_rem >= 0):
            loao_flips += 1

    # 7-fold Leave-One-Niche-Out (LONO) across ALL 7 creator groups (counting SIGN FLIPS)
    auth_niche = {authors[s]: niches[s] for s, e in active_slices}
    lono_betas = []
    lono_flips = 0
    for nic in ALL_NICHES_7:
        keep_mask = np.array([auth_niche[a] != nic for a in id_authors], dtype=bool)
        if not np.any(keep_mask):
            continue
        d_rem = float(np.sum(auth_num_den[keep_mask, 1]))
        if d_rem <= 1e-12:
            continue
        b_rem = float(np.sum(auth_num_den[keep_mask, 0])) / d_rem
        lono_betas.append(b_rem)
        if (obs_beta > 0 and b_rem <= 0) or (obs_beta < 0 and b_rem >= 0):
            lono_flips += 1

    # Share of identifying authors whose own individual contrast matches observed sign
    indiv_signs = [1 if auth_num_den[i, 0] > 0 else (-1 if auth_num_den[i, 0] < 0 else 0) for i in range(n_id_authors)]
    obs_sign = 1 if obs_beta > 0 else (-1 if obs_beta < 0 else 0)
    n_same_sign = sum(1 for s in indiv_signs if s == obs_sign)

    return {
        "factor": name,
        "type": "binary_fe",
        "is_placebo": is_placebo,
        "n_total": n,
        "n_treat": n1,
        "n_ctrl": n0,
        "n_identifying_authors": n_id_authors,
        "authors_matching_sign": f"{n_same_sign}/{n_id_authors}",
        "med_rel_treat": round(med_rel1, 3),
        "med_rel_ctrl": round(med_rel0, 3),
        "rel_ratio": round(rel_ratio, 3) if rel_ratio else None,
        "fe_beta_z": round(obs_beta, 4),
        "fe_ci95_cluster": [round(float(ci_lo), 4), round(float(ci_hi), 4)],
        "perm_p": round(perm_p, 6),
        "loao_range": [round(min(loao_betas), 4), round(max(loao_betas), 4)] if loao_betas else None,
        "loao_sign_flips": f"{loao_flips}/{len(loao_betas)}",
        "lono_range": [round(min(lono_betas), 4), round(max(lono_betas), 4)] if lono_betas else None,
        "lono_sign_flips": f"{lono_flips}/{len(lono_betas)}",
    }


def test_multibin_fe(name, rows, bin_fn, bin_labels, is_placebo=False, seed=500):
    """Within-author fixed-effects multi-bin partial F-test with 2,000x permutations, LOAO & 7-fold LONO."""
    label_to_code = {lbl: i for i, lbl in enumerate(bin_labels)}
    sub = []
    for r in rows:
        b = bin_fn(r)
        if b in label_to_code:
            sub.append((r, label_to_code[b]))
    sub.sort(key=lambda x: x[0]["author_id"])
    n = len(sub)
    k = len(bin_labels)
    z = np.array([x[0]["z_log_views"] for x in sub], dtype=float)
    rel = np.array([x[0]["rel_views"] for x in sub], dtype=float)
    codes = np.array([x[1] for x in sub], dtype=np.int16)
    authors = [x[0]["author_id"] for x in sub]
    niches = [x[0]["niche"] for x in sub]
    author_slices = build_slices(authors)

    obs_f, fe_effs = fe_multibin_f(z, codes, k, author_slices)
    top_bin = bin_labels[int(np.argmax(fe_effs))]
    bot_bin = bin_labels[int(np.argmin(fe_effs))]

    bin_stats = {}
    for c, lbl in enumerate(bin_labels):
        mask = codes == c
        bin_stats[lbl] = {
            "n": int(np.sum(mask)),
            "fe_effect_z": round(fe_effs[c], 4),
            "med_rel": boot_ci_np(rel[mask], "median", seed=seed + c * 3),
            "mean_z": boot_ci_np(z[mask], "mean", seed=seed + c * 3 + 1),
        }

    # 2,000x within-author permutation test on exact FE partial F-stat
    # Precompute projection matrix on X_tilde for fast exact permutation
    X_tilde = np.zeros((n, k - 1), dtype=float)
    for s, e in author_slices:
        cs = codes[s:e]
        for j in range(1, k):
            col = (cs == j).astype(float)
            X_tilde[s:e, j - 1] = col - np.mean(col)
    Q, _ = np.linalg.qr(X_tilde, mode="reduced")
    df_num = Q.shape[1]
    df_den = n - len(author_slices) - df_num

    z_tilde_obs = np.empty(n, dtype=float)
    for s, e in author_slices:
        z_tilde_obs[s:e] = z[s:e] - np.mean(z[s:e])
    ss_null_const = float(np.dot(z_tilde_obs, z_tilde_obs))

    rng = np.random.default_rng(seed)
    ge_f = 0
    for _ in range(N_PERM):
        zp = within_author_permute_z(z_tilde_obs, author_slices, rng)
        proj = Q.T @ zp
        ss_exp = float(np.dot(proj, proj))
        ss_res = max(1e-12, ss_null_const - ss_exp)
        fp = (ss_exp / df_num) / (ss_res / df_den)
        if fp >= obs_f - 1e-12:
            ge_f += 1
    perm_p = (ge_f + 1) / (N_PERM + 1)

    # LOAO top-1 FLIPS (properly counting flips!)
    uniq_authors = list(dict.fromkeys(authors))
    loao_top_flips = 0
    loao_fs = []
    for a in uniq_authors:
        keep = np.array([x != a for x in authors], dtype=bool)
        zk, ck = z[keep], codes[keep]
        ak = [x for x in authors if x != a]
        fk, ek = fe_multibin_f(zk, ck, k, build_slices(ak))
        loao_fs.append(fk)
        if bin_labels[int(np.argmax(ek))] != top_bin:
            loao_top_flips += 1

    # 7-fold LONO top-1 FLIPS
    lono_top_flips = 0
    lono_fs = []
    for nic in ALL_NICHES_7:
        keep = np.array([x != nic for x in niches], dtype=bool)
        zk, ck = z[keep], codes[keep]
        ak = [authors[i] for i in range(n) if keep[i]]
        fk, ek = fe_multibin_f(zk, ck, k, build_slices(ak))
        lono_fs.append(fk)
        if bin_labels[int(np.argmax(ek))] != top_bin:
            lono_top_flips += 1

    # Count identifying authors (creators with >= 2 distinct bins represented)
    id_authors_mb = sum(1 for s, e in author_slices if len(set(codes[s:e].tolist())) >= 2)

    return {
        "factor": name,
        "type": f"multibin_fe_{k}",
        "is_placebo": is_placebo,
        "n_total": n,
        "n_identifying_authors": id_authors_mb,
        "k_bins": k,
        "obs_fe_f": round(obs_f, 4),
        "obs_fe_z_range": round(float(max(fe_effs) - min(fe_effs)), 4),
        "top_bin": top_bin,
        "bot_bin": bot_bin,
        "perm_p": round(perm_p, 6),
        "loao_top1_flips": f"{loao_top_flips}/{len(uniq_authors)}",
        "loao_f_range": [round(min(loao_fs), 3), round(max(loao_fs), 3)],
        "lono_top1_flips": f"{lono_top_flips}/{len(ALL_NICHES_7)}",
        "lono_f_range": [round(min(lono_fs), 3), round(max(lono_fs), 3)],
        "bins": bin_stats,
    }


def run_multivariable_fe(rows: list, seed: int = 777):
    """Joint within-author fixed-effects OLS adjusting simultaneously for format, length, thread, link, spacing."""
    sub = [r for r in rows if r["spacing_bin"] != ""]
    sub.sort(key=lambda r: r["author_id"])
    n = len(sub)
    authors = [r["author_id"] for r in sub]
    slices = build_slices(authors)
    z = np.array([r["z_log_views"] for r in sub], dtype=float)

    col_specs = [
        ("native_video", lambda r: 1.0 if r["fmt"] == "native_video" else 0.0),
        ("single_image", lambda r: 1.0 if r["fmt"] == "single_image" else 0.0),
        ("multi_image", lambda r: 1.0 if r["fmt"] == "multi_image" else 0.0),
        ("long_form_gt280", lambda r: 1.0 if r["is_long"] else 0.0),
        ("self_reply_thread", lambda r: 1.0 if r["has_self_reply"] else 0.0),
        ("link_in_post1", lambda r: 1.0 if r["link_mode"] == "link_in_post1" else 0.0),
        ("spacing_lt3h", lambda r: 1.0 if r["spacing_bin"] in ("<1h", "1-3h") else 0.0),
    ]
    p = len(col_specs)
    X = np.column_stack([[fn(r) for r in sub] for _, fn in col_specs])

    # Demean within author
    z_t = np.empty(n, dtype=float)
    X_t = np.empty_like(X)
    for s, e in slices:
        z_t[s:e] = z[s:e] - np.mean(z[s:e])
        X_t[s:e] = X[s:e] - np.mean(X[s:e], axis=0)

    beta, _, _, _ = np.linalg.lstsq(X_t, z_t, rcond=None)

    # Author-clustered bootstrap 95% CI
    rng = np.random.default_rng(seed)
    n_auth = len(slices)
    auth_blocks = [(X_t[s:e], z_t[s:e]) for s, e in slices]
    boot_betas = np.empty((N_BOOT, p), dtype=float)
    for b in range(N_BOOT):
        picks = rng.integers(0, n_auth, size=n_auth)
        Xb = np.vstack([auth_blocks[i][0] for i in picks])
        zb = np.concatenate([auth_blocks[i][1] for i in picks])
        boot_betas[b], _, _, _ = np.linalg.lstsq(Xb, zb, rcond=None)

    out = {"n_obs": n, "n_authors": n_auth, "coefficients": []}
    for j, (cname, _) in enumerate(col_specs):
        lo, hi = np.percentile(boot_betas[:, j], [2.5, 97.5])
        out["coefficients"].append({
            "feature": cname,
            "fe_beta_z": round(float(beta[j]), 4),
            "ci95_cluster": [round(float(lo), 4), round(float(hi), 4)],
        })
    return out


def exact_two_sided_sign_test_p(k_pos: int, n_nonzero: int) -> float:
    if n_nonzero == 0:
        return 1.0
    k = min(k_pos, n_nonzero - k_pos)
    tail = sum(math.comb(n_nonzero, i) for i in range(k + 1)) / (2 ** n_nonzero)
    return min(1.0, 2.0 * tail)


def load_roots():
    rows = []
    with open(ROOTS_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({
                "author_id": r["author_id"],
                "niche": r["niche"],
                "fmt": r["fmt"],
                "video_aspect": r["video_aspect"],
                "has_media": int(r["has_media"]) == 1,
                "link_mode": r["link_mode"],
                "has_self_reply": int(r["has_self_reply"]) == 1,
                "is_long": int(r["is_long"]) == 1,
                "has_hashtag": int(r["has_hashtag"]) == 1,
                "daily_bin": r["daily_bin"],
                "spacing_bin": r["spacing_bin"],
                "et_block": r["et_block"],
                "rel_views": float(r["rel_views"]),
                "z_log_views": float(r["z_log_views"]),
            })
    # Attach 3 deterministic synthetic random-variable placebos (zero tweet-ID or timestamp leakage)
    rng_p = np.random.default_rng(20261229)
    p50 = rng_p.integers(0, 2, size=len(rows))
    p30 = (rng_p.random(size=len(rows)) < 0.30).astype(int)
    p6 = rng_p.integers(0, 6, size=len(rows))
    for i, r in enumerate(rows):
        r["placebo_bin50"] = bool(p50[i] == 1)
        r["placebo_bin30"] = bool(p30[i] == 1)
        r["placebo_6bin"] = f"bin_{int(p6[i])}"
    return rows


def main():
    cohort = json.load(open(COHORT_JSON, encoding="utf-8"))
    rows = load_roots()

    tests = []
    binary_specs = [
        ("Native Video (vs non-video)", lambda r: r["fmt"] == "native_video", None, False, 101),
        ("Single Image (vs Text-Only)", lambda r: r["fmt"] == "single_image", lambda r: r["fmt"] in ("single_image", "text_only"), False, 102),
        ("Single Image (vs all other formats)", lambda r: r["fmt"] == "single_image", None, False, 112),
        ("Multi-Image (vs Text-Only)", lambda r: r["fmt"] == "multi_image", lambda r: r["fmt"] in ("multi_image", "text_only"), False, 103),
        ("Multi-Image (vs all other formats)", lambda r: r["fmt"] == "multi_image", None, False, 113),
        ("Any Media vs Text-Only", lambda r: r["has_media"], None, False, 104),
        ("Long-form >280 vs <=280", lambda r: r["is_long"], None, False, 105),
        ("Link in Reply 1 vs Link in Post 1", lambda r: r["link_mode"] == "link_in_reply1", lambda r: r["link_mode"] in ("link_in_post1", "link_in_reply1"), False, 106),
        ("Link in Post 1 vs No Link", lambda r: r["link_mode"] == "link_in_post1", lambda r: r["link_mode"] in ("link_in_post1", "no_link"), False, 107),
        ("Self-Reply Thread (>=1 vs 0)", lambda r: r["has_self_reply"], None, False, 108),
        ("Hashtags (has vs none)", lambda r: r["has_hashtag"], None, False, 109),
        ("Daily Post 4th+ vs 1st-3rd", lambda r: r["daily_bin"] in ("4th", "5th+"), None, False, 110),
        ("Daily Post 2nd+ vs 1st", lambda r: r["daily_bin"] != "1st", None, False, 111),
        ("Spacing <3h vs >=3h", lambda r: r["spacing_bin"] in ("<1h", "1-3h"), lambda r: r["spacing_bin"] != "", False, 114),
        ("Spacing <1h vs >=6h", lambda r: r["spacing_bin"] == "<1h", lambda r: r["spacing_bin"] in ("<1h", "6-12h", ">=12h"), False, 115),
        ("Daily 4th+ vs 1st-3rd (ONLY gap >=3h)", lambda r: r["daily_bin"] in ("4th", "5th+"), lambda r: r["spacing_bin"] in ("3-6h", "6-12h", ">=12h"), False, 116),
        ("Vertical (9:16) vs Landscape (16:9) Video", lambda r: r["video_aspect"] == "vertical", lambda r: r["fmt"] == "native_video" and r["video_aspect"] in ("vertical", "landscape"), False, 117),
        ("PLACEBO: random_binary_50_50", lambda r: r["placebo_bin50"], None, True, 901),
        ("PLACEBO: random_binary_30_70", lambda r: r["placebo_bin30"], None, True, 902),
    ]
    for name, mfn, efn, is_p, sd in binary_specs:
        res = test_binary_fe(name, rows, mfn, efn, is_placebo=is_p, seed=sd)
        if res:
            tests.append(res)

    multi_specs = [
        ("Daily Post Ordinal (5 bins: 1st..5th+)", lambda r: r["daily_bin"], ["1st", "2nd", "3rd", "4th", "5th+"], False, 201),
        ("Inter-Post Spacing (5 bins: <1h..>=12h)", lambda r: r["spacing_bin"], ["<1h", "1-3h", "3-6h", "6-12h", ">=12h"], False, 202),
        ("Posting Hour Block (6 ET bins)", lambda r: r["et_block"], ["00-08 ET", "09-11 ET", "12-14 ET", "15-17 ET", "18-20 ET", "21-23 ET"], False, 203),
        ("PLACEBO: random_6bin_uniform", lambda r: r["placebo_6bin"], [f"bin_{i}" for i in range(6)], True, 903),
    ]
    for name, bfn, blbls, is_p, sd in multi_specs:
        res = test_multibin_fe(name, rows, bfn, blbls, is_placebo=is_p, seed=sd)
        if res:
            tests.append(res)

    # BH-FDR and Bonferroni across the 20 prespecified real hypotheses
    real_indices = [i for i, t in enumerate(tests) if not t["is_placebo"]]
    real_pvals = [tests[i]["perm_p"] for i in real_indices]
    real_qvals = benjamini_hochberg(real_pvals)
    m_real = len(real_indices)
    for pos, i in enumerate(real_indices):
        tests[i]["bh_q"] = real_qvals[pos]
        tests[i]["bonf_p"] = round(min(1.0, tests[i]["perm_p"] * m_real), 6)
    for t in tests:
        if t["is_placebo"]:
            t["bh_q"] = None
            t["bonf_p"] = None

    # Sensitivity / mechanistic decomposition checks (separate from main 20-hypothesis family)
    sensitivity_tests = []
    sens_specs = [
        (
            "Link in Reply 1 vs Link in Post 1 (within self-reply threads only)",
            lambda r: r["link_mode"] == "link_in_reply1",
            lambda r: r["has_self_reply"] and r["link_mode"] in ("link_in_post1", "link_in_reply1"),
            301,
        ),
        (
            "Link in Post 1 vs No Link (single posts only, no self-reply)",
            lambda r: r["link_mode"] == "link_in_post1",
            lambda r: (not r["has_self_reply"]) and r["link_mode"] in ("link_in_post1", "no_link"),
            302,
        ),
    ]
    for name, mfn, efn, sd in sens_specs:
        res = test_binary_fe(name, rows, mfn, efn, is_placebo=False, seed=sd)
        if res:
            sensitivity_tests.append(res)

    multivariable_fe = run_multivariable_fe(rows)

    # Reply media paired lift (exact paired denominators + bootstrap 95% CI + exact two-sided sign test)
    paired_lifts = []
    paired_media = 0
    paired_text = 0
    with open(REPLIES_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            paired_lifts.append(float(r["paired_lift_ratio"]))
            paired_media += int(r["n_media_replies"])
            paired_text += int(r["n_text_replies"])
    lifts_np = np.array(paired_lifts, dtype=float)
    med_ci = boot_ci_np(lifts_np, "median", n_boot=2000, seed=404)
    n_gt1 = int(np.sum(lifts_np > 1.0))
    n_lt1 = int(np.sum(lifts_np < 1.0))
    sign_p = exact_two_sided_sign_test_p(n_gt1, n_gt1 + n_lt1)
    reply_media_paired = {
        "n_paired_authors": len(paired_lifts),
        "n_authors_gt_1x": n_gt1,
        "n_authors_lt_1x": n_lt1,
        "med_paired_lift": round(float(np.median(lifts_np)), 3),
        "med_paired_lift_ci95": [round(med_ci["lo"], 3), round(med_ci["hi"], 3)],
        "mean_paired_lift": round(float(np.mean(lifts_np)), 3),
        "sign_test_p": round(sign_p, 4),
        "n_paired_media_replies": paired_media,
        "n_paired_text_replies": paired_text,
        "n_whole_cohort_mature_replies": cohort["mature_replies_to_others_whole_cohort"],
    }

    # Outlier anatomy (>= 10x author median vs ordinary 0.5-2.0x)
    agg_eng = cohort.get("aggregate_outlier_engagement_ratios") or {}
    def anat(sub, prefix):
        n = len(sub)
        return {
            "n": n,
            "pct_video": round(100.0 * sum(1 for r in sub if r["fmt"] == "native_video") / n, 1),
            "pct_single_img": round(100.0 * sum(1 for r in sub if r["fmt"] == "single_image") / n, 1),
            "pct_multi_img": round(100.0 * sum(1 for r in sub if r["fmt"] == "multi_image") / n, 1),
            "pct_text_only": round(100.0 * sum(1 for r in sub if r["fmt"] == "text_only") / n, 1),
            "pct_long_gt280": round(100.0 * sum(1 for r in sub if r["is_long"]) / n, 1),
            "pct_self_reply": round(100.0 * sum(1 for r in sub if r["has_self_reply"]) / n, 1),
            "pct_link_p1": round(100.0 * sum(1 for r in sub if r["link_mode"] == "link_in_post1") / n, 1),
            "pct_link_r1": round(100.0 * sum(1 for r in sub if r["link_mode"] == "link_in_reply1") / n, 1),
            "pct_hashtag": round(100.0 * sum(1 for r in sub if r["has_hashtag"]) / n, 1),
            "med_bm_like": agg_eng.get(f"{prefix}_med_bm_like"),
            "med_quote_like": agg_eng.get(f"{prefix}_med_quote_like"),
        }

    out = {
        "estimator": "within_author_fixed_effects_ols",
        "n_perm": N_PERM,
        "n_boot_cluster": N_BOOT,
        "n_real_hypotheses": m_real,
        "cohort": cohort,
        "formal_tests": tests,
        "sensitivity_tests": sensitivity_tests,
        "multivariable_fe": multivariable_fe,
        "reply_media_paired": reply_media_paired,
        "outlier_anatomy": {
            "ge10x": anat([r for r in rows if r["rel_views"] >= 10.0], "ge10x"),
            "ordinary_0.5_2x": anat([r for r in rows if 0.5 <= r["rel_views"] <= 2.0], "ordinary_0.5_2x"),
        },
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print(f"Within-Author FE Audit complete ({len(rows)} roots, {m_real} real hypotheses + 3 placebos) -> {OUT_JSON}")
    for t in tests:
        if t["type"] == "binary_fe":
            ci = t["fe_ci95_cluster"]
            print(f"  {t['factor']:<46} beta={t['fe_beta_z']:+.4f} [{ci[0]:+.3f},{ci[1]:+.3f}] p={t['perm_p']:.4f} q={t['bh_q']} bonf={t['bonf_p']} id_a={t['n_identifying_authors']} loao={t['loao_sign_flips']} lono={t['lono_sign_flips']}")
        else:
            print(f"  {t['factor']:<46} FE_F={t['obs_fe_f']:.2f} p={t['perm_p']:.4f} q={t['bh_q']} bonf={t['bonf_p']} loao_flips={t['loao_top1_flips']} lono_flips={t['lono_top1_flips']}")
    print("Sensitivity:")
    for t in sensitivity_tests:
        ci = t["fe_ci95_cluster"]
        print(f"  {t['factor']:<62} beta={t['fe_beta_z']:+.4f} [{ci[0]:+.3f},{ci[1]:+.3f}] p={t['perm_p']:.4f} id_a={t['n_identifying_authors']}")
    print("Multivariable FE:")
    for c in multivariable_fe["coefficients"]:
        print(f"  {c['feature']:<22} beta={c['fe_beta_z']:+.4f} CI={c['ci95_cluster']}")
    print("Reply paired:", reply_media_paired)


if __name__ == "__main__":
    main()
