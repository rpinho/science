#!/usr/bin/env python3
"""
Statistical Triangulation & Bias-Adjusted Confidence Interval Engine
for the Prevalence Meta-Audit (rpinho/science/prevalence_meta_audit).

Zero external dependencies (pure Python standard library, deterministic seed).

Modules:
  1. Lincoln-Petersen & Chapman Capture-Recapture on the Dec 2026 RNG Wave
     (Blacklight n1=500, Metascience Observatory n2=564, overlap m2=220).
  2. Generative Observation & Multi-Bias Inversion Model (100,000 Monte Carlo draws):
       Observed Flag Rate = P(True Defect) * P(Auditable) * P(Sensitivity)
                          + (1 - P(True Defect)) * P(False Positive)
     with explicit transparency-paradox / open-data selection odds ratio.
  3. Multi-Pillar Floor-to-Ceiling Triangulation (100,000 Monte Carlo draws):
     Produces bias-adjusted 95% credibility / sensitivity intervals (explicitly
     distinguished from naive binomial sampling CIs) for:
       - Hard Floor (observed retractions & single-mode automated surface scans)
       - Deliberate Fraud / Fabrication / Falsification (FFP)
       - Serious / Fatal Errors (Fraud + Major Honest Computational/Reporting Bugs)
       - Hard Ceiling (Empirical Non-Reproducibility)
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Dict, List, Tuple

SEED = 20270101
N_MC = 100_000


def quantile(sorted_vals: List[float], q: float) -> float:
    """Linear-interpolated quantile on a pre-sorted list."""
    n = len(sorted_vals)
    if n == 0:
        raise ValueError("Empty sample")
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def summarize_samples(samples: List[float], scale: float = 100.0) -> Dict[str, float]:
    """Return median, mean, and 50%/80%/95% credibility intervals."""
    s = sorted(samples)
    mean_val = sum(s) / len(s)
    return {
        "median_pct": round(quantile(s, 0.50) * scale, 2),
        "mean_pct": round(mean_val * scale, 2),
        "ci50_lo_pct": round(quantile(s, 0.25) * scale, 2),
        "ci50_hi_pct": round(quantile(s, 0.75) * scale, 2),
        "ci80_lo_pct": round(quantile(s, 0.10) * scale, 2),
        "ci80_hi_pct": round(quantile(s, 0.90) * scale, 2),
        "ci95_lo_pct": round(quantile(s, 0.025) * scale, 2),
        "ci95_hi_pct": round(quantile(s, 0.975) * scale, 2),
    }


def sample_beta(rng: random.Random, alpha: float, beta: float) -> float:
    return rng.betavariate(alpha, beta)


def beta_from_mean_sd(mean: float, sd: float) -> Tuple[float, float]:
    """Method-of-moments Beta(alpha, beta) parameters for a rate in (0, 1)."""
    var = sd * sd
    max_var = mean * (1.0 - mean)
    if var >= max_var:
        var = 0.5 * max_var
    common = mean * (1.0 - mean) / var - 1.0
    return max(0.5, mean * common), max(0.5, (1.0 - mean) * common)


def sample_triangular_clamped(
    rng: random.Random, lo: float, mode: float, hi: float, eps: float = 1e-6
) -> float:
    v = rng.triangular(lo, hi, mode)
    return min(1.0 - eps, max(eps, v))


def capture_recapture_rng_wave(
    n1: int = 500, n2: int = 564, m2: int = 220
) -> Dict[str, object]:
    """
    Lincoln-Petersen & Chapman capture-recapture estimator for the Dec 2026
    seeded-RNG detection wave:
      n1 = Blacklight unique paper DOIs (500)
      n2 = Metascience Observatory live published papers (564)
      m2 = Overlap between the two independent scanners (220)
    """
    observed_union = n1 + n2 - m2  # 844 unique papers
    # Classic Lincoln-Petersen
    n_lp = (n1 * n2) / m2
    # Bias-corrected Chapman estimator (Seber 1970)
    n_chap = ((n1 + 1) * (n2 + 1)) / (m2 + 1) - 1.0
    var_chap = (
        (n1 + 1) * (n2 + 1) * (n1 - m2) * (n2 - m2)
    ) / (((m2 + 1) ** 2) * (m2 + 2))
    se_chap = math.sqrt(var_chap)

    # Normal approximation 95% CI
    ci_norm_lo = n_chap - 1.959964 * se_chap
    ci_norm_hi = n_chap + 1.959964 * se_chap

    # Log-transformed Chao (1987) 95% CI (guarantees lower bound >= observed_union)
    f0_hat = max(1.0, n_chap - observed_union)
    c_factor = math.exp(
        1.959964 * math.sqrt(math.log(1.0 + var_chap / (f0_hat * f0_hat)))
    )
    ci_log_lo = observed_union + f0_hat / c_factor
    ci_log_hi = observed_union + f0_hat * c_factor

    missed_union = n_chap - observed_union
    missed_union_pct = (missed_union / n_chap) * 100.0
    p_detect_n1 = n1 / n_chap
    p_detect_n2 = n2 / n_chap
    p_detect_union = observed_union / n_chap

    return {
        "inputs": {
            "n1_blacklight_unique_dois": n1,
            "n2_observatory_live_published": n2,
            "m2_overlap": m2,
            "observed_union_unique_papers": observed_union,
        },
        "lincoln_petersen_n_hat": round(n_lp, 1),
        "chapman_n_hat": round(n_chap, 1),
        "se_chapman": round(se_chap, 1),
        "ci95_normal": [round(ci_norm_lo, 1), round(ci_norm_hi, 1)],
        "ci95_log_chao": [round(ci_log_lo, 1), round(ci_log_hi, 1)],
        "implied_missed_by_both_papers": round(missed_union, 1),
        "implied_missed_by_both_pct": round(missed_union_pct, 1),
        "implied_single_scanner_recall_blacklight_pct": round(p_detect_n1 * 100.0, 1),
        "implied_single_scanner_recall_observatory_pct": round(p_detect_n2 * 100.0, 1),
        "implied_combined_union_recall_pct": round(p_detect_union * 100.0, 1),
        "caveat": (
            "Assumes closed target universe of detectable seeded-PRNG papers and approximate "
            "capture independence. Positive capture heterogeneity (easy-to-find papers caught "
            "by both scanners) makes Chapman N_hat a conservative LOWER bound on the true "
            "detectable seeded-PRNG universe."
        ),
    }


def generative_bias_inversion_mc(rng: random.Random) -> Dict[str, object]:
    """
    Explicit generative observation model (100,000 MC draws):
      Observed_Flag_Rate = P(True_Defect_Open) * P(Sensitivity)
                         + (1 - P(True_Defect_Open)) * P(FP)
    And across the full literature (open + closed data):
      P(True_Defect_All) = P(Open) * P(True_Defect_Open)
                         + (1 - P(Open)) * P(True_Defect_Closed)
    where logit(P(True_Defect_Closed)) = logit(P(True_Defect_Open)) - log(OR_open)
    with OR_open < 1 representing the Transparency Paradox (papers that refuse to
    share raw data may have equal or higher defect rates than open-data papers).

    We run two concrete inversions:
      A. Serious Source-Data Defects (anchored to scienceaudit.ai 1,373/37,642 = 3.65%
         serious flags among open-data papers).
      B. Deliberate Biomedical Image Manipulation (anchored to Bik et al. 2016
         Cat II+III 552/20,621 = 2.68% among blot/photo papers, adjusted for visual
         sensitivity, intent probability, and non-image domains).
    """
    serious_all_samples: List[float] = []
    serious_open_samples: List[float] = []
    fraud_image_samples: List[float] = []
    blind_spot_multiplier_samples: List[float] = []

    for _ in range(N_MC):
        # --- Inversion A: Serious source-data defects (scienceaudit.ai anchor) ---
        # Sampling uncertainty around 1,373 / 37,642
        obs_sa = sample_beta(rng, 1373.0 + 0.5, (37642.0 - 1373.0) + 0.5)
        # Dual-AI false-positive / benign-convention rate among clean papers
        # Anchored to rpinho/science benign+disputed ~5% of flags -> ~0.1%-0.6% of all papers
        p_fp = sample_triangular_clamped(rng, 0.001, 0.003, 0.008)
        # Detector sensitivity on open-data papers (misses subtle bugs, undocumented scripts,
        # non-tabular errors, and unshared code; anchored to capture-recapture ~40% single-mode
        # up to ~75% multi-check)
        p_sens_open = sample_triangular_clamped(rng, 0.35, 0.55, 0.80)

        # Invert: obs = p_true_open * p_sens + (1 - p_true_open) * p_fp
        denom = max(1e-4, p_sens_open - p_fp)
        p_true_open = (obs_sa - p_fp) / denom
        p_true_open = min(0.60, max(0.005, p_true_open))
        serious_open_samples.append(p_true_open)

        # Open-data availability across biomedical/scientific literature
        # Anchored to Serghiou 2021 (8.9% overall, ~15-20% recent) & Gabelica 2022 (6.86%)
        p_open = sample_triangular_clamped(rng, 0.07, 0.14, 0.25)

        # Transparency Paradox odds ratio: OR_open = odds(defect | open) / odds(defect | closed)
        # Centered at 0.75 (open-data papers slightly cleaner than closed-data papers),
        # spanning 0.40 (strong selection) to 1.15 (slightly worse or null selection).
        or_open = rng.triangular(0.40, 1.15, 0.75)
        odds_open = p_true_open / (1.0 - p_true_open)
        odds_closed = odds_open / or_open
        p_true_closed = odds_closed / (1.0 + odds_closed)
        p_true_all = p_open * p_true_open + (1.0 - p_open) * p_true_closed
        serious_all_samples.append(p_true_all)

        # Effective whole-corpus blind-spot multiplier for a single open-data scanner:
        # 1 / (P(open) * P(sens))
        blind_spot_multiplier_samples.append(1.0 / (p_open * p_sens_open))

        # --- Inversion B: Image-based FFP anchor (Bik 2016 Cat II+III) ---
        obs_bik_c23 = sample_beta(rng, 552.0 + 0.5, (20621.0 - 552.0) + 0.5)
        # Fraction of Cat II+III (repositioning/alteration) that reflects deliberate intent
        # rather than accidental splicing/re-labeling (conservative 50% to 85%, mode 70%)
        p_intent_c23 = sample_triangular_clamped(rng, 0.50, 0.70, 0.85)
        # Visual screening sensitivity: catches recycled/cloned blots, misses fresh fabricated
        # tables/numbers/out-of-paper reuse not in visual memory (30% to 75%, mode 50%)
        p_vis_sens = sample_triangular_clamped(rng, 0.30, 0.50, 0.75)
        p_fp_bik = sample_triangular_clamped(rng, 0.0005, 0.0015, 0.003)
        p_fraud_img = max(
            0.003,
            min(0.35, ((obs_bik_c23 - p_fp_bik) * p_intent_c23) / p_vis_sens),
        )
        fraud_image_samples.append(p_fraud_img)

    bm_sorted = sorted(blind_spot_multiplier_samples)
    return {
        "model_equation": (
            "Observed_Flag_Rate = P(True_Defect) * P(Auditable_Data_Shared) * P(Detector_Sensitivity) "
            "+ (1 - P(True_Defect)) * P(False_Positive)"
        ),
        "n_monte_carlo_draws": N_MC,
        "serious_defects_open_data_only": summarize_samples(serious_open_samples),
        "serious_defects_all_literature_transparency_adjusted": summarize_samples(
            serious_all_samples
        ),
        "deliberate_fraud_bik_image_inversion": summarize_samples(fraud_image_samples),
        "whole_corpus_blind_spot_multiplier": {
            "description": "Ratio of true defects in full literature to defects caught by a single open-data scanner (1 / [P(open) * P(sensitivity)])",
            "median_x": round(quantile(bm_sorted, 0.50), 1),
            "ci95_lo_x": round(quantile(bm_sorted, 0.025), 1),
            "ci95_hi_x": round(quantile(bm_sorted, 0.975), 1),
        },
        "prior_specifications": {
            "p_open_data_shared": "Triangular(7%, mode=14%, 25%) [Serghiou 2021: 8.9%; Gabelica 2022: 6.86%]",
            "p_detector_sensitivity_open": "Triangular(35%, mode=55%, 80%) [Capture-recapture ~40% single-scanner recall]",
            "p_false_positive_clean": "Triangular(0.1%, mode=0.3%, 0.8%) [rpinho/science benign+disputed rate]",
            "or_transparency_paradox": "Triangular(0.40, mode=0.75, 1.15) [Open-data papers slightly cleaner or similar to closed-data papers]",
        },
    }


def multi_pillar_triangulation_mc(
    rng: random.Random,
    inversion: Dict[str, object],
) -> Dict[str, object]:
    """
    Hierarchical / mixture-of-evidence triangulation across independent peer-reviewed
    pillars (100,000 Monte Carlo draws).

    We explicitly model BOTH within-study uncertainty AND between-method epistemic
    disagreement (random-effects mixture over independent measurement modalities),
    producing sensitivity-adjusted 95% credibility intervals rather than artificially
    narrow naive binomial CIs.
    """
    # --- 1. Deliberate Fraud / Fabrication / Falsification (FFP) ---
    # Four independent evidence streams:
    #   Stream 1: Fanelli (2009) self-report 1.97% adjusted for social desirability
    #             under-reporting (factor 1.2x - 2.5x) & researcher->paper scaling (0.6x - 1.0x)
    #   Stream 2: Gopalakrishna (2022) randomized-response 4.2%-8.3% (3-yr researcher)
    #             scaled to paper-level prevalence (fraction of a misbehaving researcher's
    #             papers affected: 0.35 - 0.75)
    #   Stream 3: FDA BIMO OAI clinical site inspections (14/644 = 2.17% in FY2013),
    #             adjusted for inspection sensitivity (0.55 - 0.90)
    #   Stream 4: Bik et al. (2016) Cat II+III (552/20,621 = 2.68%), adjusted for
    #             intent probability (0.50 - 0.85) & visual sensitivity (0.30 - 0.75)
    ffp_triangulated: List[float] = []
    ffp_epistemic_mixture: List[float] = []
    ffp_streams: Dict[str, List[float]] = {
        "fanelli_2009_adjusted": [],
        "gopalakrishna_2022_paper_scaled": [],
        "fda_bimo_oai_adjusted": [],
        "bik_2016_cat23_adjusted": [],
    }

    # --- 2. Serious / Fatal Errors (Fraud + Major Honest Bugs) ---
    # Four independent evidence streams:
    #   Stream 1: scienceaudit.ai serious flags (1,373/37,642 = 3.65%) inverted for
    #             sensitivity (35%-80%) & transparency paradox
    #   Stream 2: statcheck decision-changing p-values (2,150/16,695 = 12.88% testable;
    #             7.0% floor across all 30,717 scanned), scaled for fraction affecting
    #             a substantive conclusion (0.50 - 0.90)
    #   Stream 3: Carlisle clinical trials: published baseline anomaly (82/5,015 = 1.64%)
    #             inflated for baseline-only sensitivity (0.15 - 0.45) & anchored below
    #             pre-pub submitted zombie rate (43/526 = 8.17%)
    #   Stream 4: Simmons 2026 Tier-3 spot-check projection (6/30 of 298/1,000 = 5.96%)
    #             with exact two-stage Beta uncertainty and sensitivity adjustment (0.50 - 0.90)
    serious_triangulated: List[float] = []
    serious_epistemic_mixture: List[float] = []
    serious_streams: Dict[str, List[float]] = {
        "scienceaudit_inverted": [],
        "statcheck_gross_adjusted": [],
        "carlisle_rct_adjusted": [],
        "simmons_tier3_adjusted": [],
    }

    # --- 3. Hard Ceiling: Empirical Non-Reproducibility ---
    # Mixture across direct replication landmarks:
    #   OSC (2015) Psychology: 62/97 failed p<0.05 (63.9%)
    #   Errington (2021) Cancer Biology: 61/112 failed >=3/5 criteria (54.5%)
    #   Camerer (2018) Nature/Science Social Science: 8/21 failed (38.1%)
    #   Hardwicke (2018) Computational Repro (Cognition, even with author help): 13/35 failed (37.1%)
    repro_ceiling_samples: List[float] = []

    for _ in range(N_MC):
        # ---- FFP streams ----
        # Stream 1: Fanelli 2009
        a_f, b_f = beta_from_mean_sd(0.0197, 0.004)
        p_fan = sample_beta(rng, a_f, b_f)
        underreport_mult = rng.triangular(1.1, 2.5, 1.5)
        paper_scale_f = rng.triangular(0.55, 1.00, 0.75)
        s_fan = min(0.25, p_fan * underreport_mult * paper_scale_f)
        ffp_streams["fanelli_2009_adjusted"].append(s_fan)

        # Stream 2: Gopalakrishna 2022 (overall FFP 8.3% researcher 3-yr -> paper-level)
        a_g, b_g = beta_from_mean_sd(0.083, 0.008)
        p_gop = sample_beta(rng, a_g, b_g)
        paper_scale_g = rng.triangular(0.30, 0.70, 0.45)
        s_gop = min(0.25, p_gop * paper_scale_g)
        ffp_streams["gopalakrishna_2022_paper_scaled"].append(s_gop)

        # Stream 3: FDA BIMO OAI (14/644 FY2013)
        p_fda = sample_beta(rng, 14.5, 630.5)
        sens_fda = rng.triangular(0.50, 0.90, 0.70)
        s_fda = min(0.25, p_fda / sens_fda)
        ffp_streams["fda_bimo_oai_adjusted"].append(s_fda)

        # Stream 4: Bik 2016 Cat II+III
        p_bik = sample_beta(rng, 552.5, (20621 - 552) + 0.5)
        p_int = rng.triangular(0.50, 0.85, 0.70)
        sens_vis = rng.triangular(0.30, 0.75, 0.50)
        s_bik = min(0.25, (p_bik * p_int) / sens_vis)
        ffp_streams["bik_2016_cat23_adjusted"].append(s_bik)

        # Triangulated FFP: Dirichlet-weighted consensus across all 4 streams
        w = [rng.gammavariate(2.0, 1.0) for _ in range(4)]
        w_sum = sum(w)
        ffp_val = (
            w[0] * s_fan + w[1] * s_gop + w[2] * s_fda + w[3] * s_bik
        ) / w_sum
        ffp_triangulated.append(ffp_val)
        # Epistemic mixture across domains/methods (preserves full between-method spread)
        ffp_epistemic_mixture.append((s_fan, s_gop, s_fda, s_bik)[rng.randrange(4)])

        # ---- Serious / Fatal Error streams ----
        # Stream 1: scienceaudit.ai serious flags inverted
        obs_sa = sample_beta(rng, 1373.5, (37642 - 1373) + 0.5)
        p_fp = sample_triangular_clamped(rng, 0.001, 0.003, 0.008)
        p_sens = sample_triangular_clamped(rng, 0.35, 0.55, 0.80)
        p_open = sample_triangular_clamped(rng, 0.07, 0.14, 0.25)
        or_open = rng.triangular(0.40, 1.15, 0.75)
        p_open_true = min(0.50, max(0.005, (obs_sa - p_fp) / max(1e-4, p_sens - p_fp)))
        odds_o = p_open_true / (1.0 - p_open_true)
        odds_c = odds_o / or_open
        p_closed_true = odds_c / (1.0 + odds_c)
        s_sa = p_open * p_open_true + (1.0 - p_open) * p_closed_true
        serious_streams["scienceaudit_inverted"].append(s_sa)

        # Stream 2: statcheck gross decision-flipping errors
        # Testable rate 2,150/16,695 (12.88%); all-scanned floor 2,150/30,717 (7.00%)
        p_sc_test = sample_beta(rng, 2150.5, (16695 - 2150) + 0.5)
        scope_blend = rng.triangular(0.55, 1.00, 0.78)  # bridges floor (7.0%) to testable (12.9%)
        substantive_impact = rng.triangular(0.50, 0.90, 0.70)
        s_sc = p_sc_test * scope_blend * substantive_impact
        serious_streams["statcheck_gross_adjusted"].append(s_sc)

        # Stream 3: Carlisle clinical trials (published 82/5,015 = 1.64% -> inverted for
        # baseline-table-only sensitivity, bounded near pre-pub zombie 43/526 = 8.17%)
        p_carl_pub = sample_beta(rng, 82.5, (5015 - 82) + 0.5)
        sens_carl = rng.triangular(0.15, 0.45, 0.25)
        s_carl = min(0.30, p_carl_pub / sens_carl)
        serious_streams["carlisle_rct_adjusted"].append(s_carl)

        # Stream 4: Simmons Tier-3 spot-check (298/1,000 * 6/30 = 5.96%)
        p_sim_flag = sample_beta(rng, 298.5, 702.5)
        p_sim_t3 = sample_beta(rng, 6.5, 24.5)
        sens_sim = rng.triangular(0.50, 0.90, 0.70)
        s_sim = min(0.35, (p_sim_flag * p_sim_t3) / sens_sim)
        serious_streams["simmons_tier3_adjusted"].append(s_sim)

        # Triangulated Serious Errors (Dirichlet-weighted across 4 streams, enforcing >= FFP)
        ws = [rng.gammavariate(2.0, 1.0) for _ in range(4)]
        ws_sum = sum(ws)
        ser_val = (
            ws[0] * s_sa + ws[1] * s_sc + ws[2] * s_carl + ws[3] * s_sim
        ) / ws_sum
        serious_triangulated.append(max(ffp_val, ser_val))
        serious_epistemic_mixture.append(
            max(ffp_epistemic_mixture[-1], (s_sa, s_sc, s_carl, s_sim)[rng.randrange(4)])
        )

        # ---- Non-Reproducibility Ceiling (discrete mixture over 4 empirical benchmarks) ----
        choice = rng.randrange(4)
        if choice == 0:
            r_val = sample_beta(rng, 62.5, 35.5)  # OSC 2015: 62/97 failed
        elif choice == 1:
            r_val = sample_beta(rng, 61.5, 51.5)  # Errington 2021: 61/112 failed
        elif choice == 2:
            r_val = sample_beta(rng, 8.5, 13.5)   # Camerer 2018: 8/21 failed
        else:
            r_val = sample_beta(rng, 13.5, 22.5)  # Hardwicke 2018: 13/35 failed w/ help
        repro_ceiling_samples.append(r_val)

    # Error-vs-fraud ratio implied by our triangulated distributions
    fraud_share_of_serious = [
        min(1.0, f / max(1e-6, s))
        for f, s in zip(ffp_triangulated, serious_triangulated)
    ]

    return {
        "methodology_note": (
            "All intervals below are sensitivity-adjusted 95% credibility intervals from "
            "100,000 Monte Carlo draws combining within-study sampling uncertainty, explicit "
            "detector-sensitivity/open-data-selection priors, and between-method epistemic "
            "disagreement. They are NOT naive binomial confidence intervals."
        ),
        "floor_to_ceiling_ladder": {
            "1_hard_floor_observed_surface": {
                "range_pct": [0.05, 0.30],
                "anchors": [
                    "Crossref 2025 retractions flow ratio: 0.25% (16,775 / 6.72M)",
                    "rpinho/science dual-refereed Fatal yield: 0.053% (61 / 115,369 mixed records)",
                    "Audit Science novel high/critical yield: 0.225% (4,737 / 2,108,351)",
                    "DUPED verified image dupes yield: 0.306% (3,677 / 1.20M)",
                ],
                "interpretation": "Minimum observable surface detection rate; strictly underestimates true prevalence due to closed data, narrow single-mode detectors, and massive under-reporting (e.g., Seife 2015: 96% of FDA OAI trials unmentioned in literature).",
            },
            "2_deliberate_fraud_ffp_estimate": {
                "triangulated_consensus": summarize_samples(ffp_triangulated),
                "epistemic_mixture_across_domains": summarize_samples(
                    ffp_epistemic_mixture
                ),
                "component_streams": {
                    k: summarize_samples(v) for k, v in ffp_streams.items()
                },
                "interpretation": "Estimated prevalence of deliberate fabrication, falsification, or intentional manipulation across published scientific papers.",
            },
            "3_serious_or_fatal_errors_estimate": {
                "triangulated_consensus": summarize_samples(serious_triangulated),
                "epistemic_mixture_across_domains": summarize_samples(
                    serious_epistemic_mixture
                ),
                "component_streams": {
                    k: summarize_samples(v) for k, v in serious_streams.items()
                },
                "implied_fraud_share_of_serious_errors": summarize_samples(
                    fraud_share_of_serious
                ),
                "fang_2012_retraction_benchmark": {
                    "misconduct_pct": 67.4,
                    "fraud_pct": 43.4,
                    "honest_error_pct": 21.3,
                    "reconciliation": (
                        "Fang et al. (2012) found 43.4% fraud vs 21.3% honest error among RETRACTED "
                        "papers. In the UNRETRACTED literature, our triangulation implies fraud accounts "
                        "for roughly a third to half of serious/fatal defects, while honest major errors "
                        "(coding bugs, statistical/arithmetic errors, mislabeled data) are at least as "
                        "common but far less likely to trigger formal retraction."
                    ),
                },
                "interpretation": "Estimated prevalence of papers with serious/fatal defects (deliberate fraud PLUS major honest computational, statistical, or data-handling errors).",
            },
            "4_hard_ceiling_non_reproducibility": {
                "pooled_empirical_benchmarks": summarize_samples(repro_ceiling_samples),
                "anchors": [
                    "Hardwicke 2018 (Cognition, computational repro even with author help): 37.1% failed (13/35)",
                    "Camerer 2018 (Nature/Science Social Science): 38.1% failed (8/21)",
                    "Errington 2021 (Cancer Biology): 54.5% failed overall (61/112); 59.8% positive effects (58/97); 74.1% of 193 planned experiments unattemptable",
                    "Open Science Collaboration 2015 (Psychology): 63.9% failed p<0.05 (62/97); 61.0% subjective",
                    "Prinz 2011 (Bayer): ~65% inconsistent across 67 projects",
                    "Begley & Ellis 2012 (Amgen): 88.7% failed (47/53)",
                ],
                "interpretation": "Empirical upper bound combining fraud, honest bugs, QRPs (34%-51% of researchers), underpowered designs, publication bias, and chance.",
            },
        },
        "inversion_summary_ref": {
            "serious_all_literature_median_pct": inversion[
                "serious_defects_all_literature_transparency_adjusted"
            ]["median_pct"],
            "blind_spot_multiplier_median_x": inversion[
                "whole_corpus_blind_spot_multiplier"
            ]["median_x"],
        },
    }


def main() -> None:
    rng = random.Random(SEED)
    out_dir = Path(__file__).resolve().parent

    cr_res = capture_recapture_rng_wave(n1=500, n2=564, m2=220)
    inv_res = generative_bias_inversion_mc(rng)
    tri_res = multi_pillar_triangulation_mc(rng, inv_res)

    payload = {
        "schema_version": "1.0.0",
        "generated_utc": "2027-01-01T12:35:00Z",
        "seed": SEED,
        "n_mc_draws": N_MC,
        "capture_recapture_rng_wave": cr_res,
        "generative_bias_inversion": inv_res,
        "multi_pillar_triangulation": tri_res,
    }

    out_path = out_dir / "triangulation_results.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Print concise verification summary
    ladder = tri_res["floor_to_ceiling_ladder"]
    ffp = ladder["2_deliberate_fraud_ffp_estimate"]["triangulated_consensus"]
    ffp_mix = ladder["2_deliberate_fraud_ffp_estimate"][
        "epistemic_mixture_across_domains"
    ]
    ser = ladder["3_serious_or_fatal_errors_estimate"]["triangulated_consensus"]
    ser_mix = ladder["3_serious_or_fatal_errors_estimate"][
        "epistemic_mixture_across_domains"
    ]
    ceil = ladder["4_hard_ceiling_non_reproducibility"]["pooled_empirical_benchmarks"]
    f_share = ladder["3_serious_or_fatal_errors_estimate"][
        "implied_fraud_share_of_serious_errors"
    ]

    print("=== CAPTURE-RECAPTURE (Dec 2026 RNG Wave) ===")
    print(
        f"Chapman N_hat = {cr_res['chapman_n_hat']} "
        f"(95% log-Chao CI: {cr_res['ci95_log_chao'][0]} - {cr_res['ci95_log_chao'][1]}); "
        f"Observed union = {cr_res['inputs']['observed_union_unique_papers']}; "
        f"Missed by BOTH scanners = {cr_res['implied_missed_by_both_pct']}%"
    )
    print("\n=== GENERATIVE INVERSION (100,000 MC draws) ===")
    sa_all = inv_res["serious_defects_all_literature_transparency_adjusted"]
    bm = inv_res["whole_corpus_blind_spot_multiplier"]
    print(
        f"Serious defects (transparency-adjusted): {sa_all['median_pct']}% "
        f"(95% CrI: {sa_all['ci95_lo_pct']}% - {sa_all['ci95_hi_pct']}%)"
    )
    print(
        f"Whole-corpus blind-spot multiplier: {bm['median_x']}x "
        f"(95% CrI: {bm['ci95_lo_x']}x - {bm['ci95_hi_x']}x)"
    )
    print("\n=== FLOOR-TO-CEILING TRIANGULATION LADDER ===")
    print("1. Hard Floor (Surface Scans / Retractions): 0.05% - 0.30%")
    print(
        f"2. Deliberate Fraud / FFP (Consensus):       {ffp['median_pct']}% "
        f"(95% CrI: {ffp['ci95_lo_pct']}% - {ffp['ci95_hi_pct']}%)"
    )
    print(
        f"   Deliberate Fraud / FFP (Domain Mixture):  {ffp_mix['median_pct']}% "
        f"(95% PI:  {ffp_mix['ci95_lo_pct']}% - {ffp_mix['ci95_hi_pct']}%)"
    )
    print(
        f"3. Serious / Fatal Errors (Consensus):       {ser['median_pct']}% "
        f"(95% CrI: {ser['ci95_lo_pct']}% - {ser['ci95_hi_pct']}%)"
    )
    print(
        f"   Serious / Fatal Errors (Domain Mixture):  {ser_mix['median_pct']}% "
        f"(95% PI:  {ser_mix['ci95_lo_pct']}% - {ser_mix['ci95_hi_pct']}%)"
    )
    print(
        f"   Implied Fraud Share of Serious Errors:    {f_share['median_pct']}% "
        f"(95% CrI: {f_share['ci95_lo_pct']}% - {f_share['ci95_hi_pct']}%)"
    )
    print(
        f"4. Hard Ceiling (Non-Reproducibility):       {ceil['median_pct']}% "
        f"(range across 4 landmark projects: {ceil['ci95_lo_pct']}% - {ceil['ci95_hi_pct']}%)"
    )
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    main()
