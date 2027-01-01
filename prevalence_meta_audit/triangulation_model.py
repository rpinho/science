#!/usr/bin/env python3
"""
Statistical Triangulation & Sensitivity-Adjusted Interval Engine
for the Prevalence Meta-Audit (rpinho/science/prevalence_meta_audit).

Zero external dependencies (pure Python standard library, deterministic seed).

Modules:
  1. Lincoln-Petersen & Chapman Capture-Recapture on the Dec 2026 RNG Wave
     (Blacklight n1=500, Metascience Observatory n2=564, overlap m2=220).
  2. Generative Observation & Multi-Bias Inversion Model (100,000 Monte Carlo draws):
       Flag_Rate_open = P(Defect | open) * Sensitivity + (1 - P(Defect | open)) * FP_clean
       odds(Defect | closed) = odds(Defect | open) / OR_open
       P(Defect_all) = P(open) * P(Defect | open) + (1 - P(open)) * P(Defect | closed)
     reporting both inverse screening coverage (1 / [P(open)*Sens]) and the
     selection-adjusted defect multiplier (P(Defect_all) / [P(open)*P(Defect|open)*Sens]).
  3. Multi-Pillar Floor-to-Ceiling Triangulation (100,000 Monte Carlo draws):
     Produces 95% Monte Carlo sensitivity intervals (and across-method mixture
     intervals, explicitly distinguished from naive binomial CIs and likelihood-
     identified posterior intervals) for:
       - Observed Surface Indicators (retractions & single-mode automated scans)
       - Deliberate Fabrication / Falsification (FF)
       - Serious / Fatal Errors (FF + Major Honest Computational/Reporting Bugs)
       - Empirical Non-Reproducibility Benchmark (illustrative ceiling)
     Includes leave-one-out sensitivity runs excluding the FDA OAI stream and
     excluding the owner's Simmons Tier-3 spot-check.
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
    """Return median, mean, and central 50%/80%/95% Monte Carlo sensitivity intervals."""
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
    if not (0.0 < mean < 1.0):
        raise ValueError(f"mean must be in (0, 1), got {mean}")
    if sd <= 0.0:
        raise ValueError(f"sd must be > 0, got {sd}")
    var = sd * sd
    max_var = mean * (1.0 - mean)
    if var >= max_var:
        raise ValueError(f"sd^2 ({var}) must be < mean*(1-mean) ({max_var})")
    common = mean * (1.0 - mean) / var - 1.0
    alpha = mean * common
    beta = (1.0 - mean) * common
    if alpha <= 0.0 or beta <= 0.0:
        raise ValueError(f"Invalid Beta parameters alpha={alpha}, beta={beta}")
    return alpha, beta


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
    f0_hat = n_chap - observed_union
    if f0_hat <= 0.0:
        ci_log_lo = float(observed_union)
        ci_log_hi = float(observed_union)
    else:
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
        "implied_single_scanner_miss_blacklight_pct": round((1.0 - p_detect_n1) * 100.0, 1),
        "implied_single_scanner_recall_observatory_pct": round(p_detect_n2 * 100.0, 1),
        "implied_single_scanner_miss_observatory_pct": round((1.0 - p_detect_n2) * 100.0, 1),
        "implied_combined_union_recall_pct": round(p_detect_union * 100.0, 1),
        "caveat": (
            "Assumes a closed population, comparable scanner eligibility, and approximate "
            "capture independence. Because Blacklight (~1M deposits) and Metascience Observatory "
            "(~9.49M PMC articles) have different coverage and verification pipelines, dependence "
            "and absolute recall remain unidentified; positive capture heterogeneity could increase "
            "the number missed by both scanners, whereas non-shared coverage can bias N_hat upward."
        ),
    }


def generative_bias_inversion_mc(rng: random.Random) -> Dict[str, object]:
    """
    Explicit conditional observation & bias-inversion model (100,000 MC draws):
      Flag_Rate_open = P(Defect | open) * Sensitivity
                     + (1 - P(Defect | open)) * FP_clean
      odds(Defect | closed) = odds(Defect | open) / OR_open
      P(Defect_all) = P(open) * P(Defect | open)
                    + (1 - P(open)) * P(Defect | closed)

    We run two concrete inversions:
      A. Serious Source-Data Defects (anchored to scienceaudit.ai 1,373/37,642 = 3.65%
         serious flags among open-data papers).
      B. Deliberate Biomedical Image Manipulation (anchored to Bik et al. 2016
         Cat II+III 552/20,621 = 2.68% among blot/photo papers, using the unified
         observation-inversion equation followed by conditional intent probability).
    """
    serious_all_samples: List[float] = []
    serious_open_samples: List[float] = []
    fraud_image_samples: List[float] = []
    coverage_multiplier_samples: List[float] = []
    selection_multiplier_samples: List[float] = []

    for _ in range(N_MC):
        # --- Inversion A: Serious source-data defects (scienceaudit.ai open-data anchor) ---
        obs_sa = sample_beta(rng, 1373.0 + 0.5, (37642.0 - 1373.0) + 0.5)
        # Assumed clean-paper false-positive sensitivity range (0.1% - 0.8%, mode 0.3%)
        p_fp = sample_triangular_clamped(rng, 0.001, 0.003, 0.008)
        # Detector sensitivity on open-data papers (35% - 80%, mode 55%)
        p_sens_open = sample_triangular_clamped(rng, 0.35, 0.55, 0.80)

        # Invert conditional open-data flag rate
        denom = max(1e-4, p_sens_open - p_fp)
        p_true_open = (obs_sa - p_fp) / denom
        p_true_open = min(0.60, max(0.005, p_true_open))
        serious_open_samples.append(p_true_open)

        # Open-data availability across scientific literature (7% - 25%, mode 14%)
        p_open = sample_triangular_clamped(rng, 0.07, 0.14, 0.25)

        # Transparency Paradox odds ratio: OR_open = odds(defect | open) / odds(defect | closed)
        # Triangular(0.40, mode=0.75, 1.15)
        or_open = rng.triangular(0.40, 1.15, 0.75)
        odds_open = p_true_open / (1.0 - p_true_open)
        odds_closed = odds_open / or_open
        p_true_closed = odds_closed / (1.0 + odds_closed)
        p_true_all = p_open * p_true_open + (1.0 - p_open) * p_true_closed
        serious_all_samples.append(p_true_all)

        # 1) Inverse screening coverage under equal prevalence: 1 / (P(open) * P(sens))
        coverage_multiplier_samples.append(1.0 / (p_open * p_sens_open))
        # 2) Selection-adjusted true-defect multiplier: P(D_all) / (P(open) * P(D|open) * P(sens))
        selection_multiplier_samples.append(
            p_true_all / (p_open * p_true_open * p_sens_open)
        )

        # --- Inversion B: Image-based FF anchor (Bik 2016 Cat II+III) ---
        obs_bik_c23 = sample_beta(rng, 552.0 + 0.5, (20621.0 - 552.0) + 0.5)
        p_int_c23 = sample_triangular_clamped(rng, 0.50, 0.70, 0.85)
        p_vis_sens = sample_triangular_clamped(rng, 0.30, 0.50, 0.75)
        p_fp_bik = sample_triangular_clamped(rng, 0.0005, 0.0015, 0.003)
        p_defect_img = (obs_bik_c23 - p_fp_bik) / max(1e-4, p_vis_sens - p_fp_bik)
        p_fraud_img = max(0.003, min(0.35, p_defect_img * p_int_c23))
        fraud_image_samples.append(p_fraud_img)

    cov_sorted = sorted(coverage_multiplier_samples)
    sel_sorted = sorted(selection_multiplier_samples)
    return {
        "model_equations": [
            "Flag_Rate_open = P(Defect | open) * Sensitivity + (1 - P(Defect | open)) * FP_clean",
            "odds(Defect | closed) = odds(Defect | open) / OR_open",
            "P(Defect_all) = P(open) * P(Defect | open) + (1 - P(open)) * P(Defect | closed)",
        ],
        "n_monte_carlo_draws": N_MC,
        "serious_defects_open_data_only": summarize_samples(serious_open_samples),
        "serious_defects_all_literature_transparency_adjusted": summarize_samples(
            serious_all_samples
        ),
        "deliberate_fraud_bik_image_inversion": summarize_samples(fraud_image_samples),
        "inverse_screening_coverage_equal_prevalence": {
            "description": "Inverse screening coverage under equal open/closed prevalence: 1 / [P(open) * P(sensitivity)]",
            "median_x": round(quantile(cov_sorted, 0.50), 1),
            "ci95_lo_x": round(quantile(cov_sorted, 0.025), 1),
            "ci95_hi_x": round(quantile(cov_sorted, 0.975), 1),
        },
        "whole_corpus_blind_spot_multiplier": {
            "description": "Selection-adjusted ratio of true defects in full literature to true defects caught by a single open-data scanner: P(Defect_all) / [P(open) * P(Defect | open) * P(sensitivity)]",
            "median_x": round(quantile(sel_sorted, 0.50), 1),
            "ci95_lo_x": round(quantile(sel_sorted, 0.025), 1),
            "ci95_hi_x": round(quantile(sel_sorted, 0.975), 1),
        },
        "prior_specifications": {
            "p_open_data_shared": "Triangular(7%, mode=14%, 25%) [Serghiou 2021: 8.86% PMC OA data mentions; Gabelica 2022: 6.86% supplied on request]",
            "p_detector_sensitivity_open": "Triangular(35%, mode=55%, 80%) [Analyst sensitivity range informed by RNG single-scanner recall]",
            "p_false_positive_clean": "Triangular(0.1%, mode=0.3%, 0.8%) [Assumed clean-paper false-positive sensitivity range informed by rpinho/science experience]",
            "or_transparency_paradox": "Triangular(0.40, mode=0.75, 1.15) [Open-data papers slightly cleaner, equal, or slightly noisier than closed-data papers]",
            "bik_cat23_intent_fraction": "Triangular(50%, mode=70%, 85%) [Sensitivity assumption for deliberate intent among Cat II+III image alterations]",
            "bik_visual_sensitivity": "Triangular(30%, mode=50%, 75%) [Sensitivity assumption for visual blot/image screening]",
            "bik_false_positive_clean": "Triangular(0.05%, mode=0.15%, 0.30%) [Assumed clean-paper visual false-positive range]",
        },
    }


def multi_pillar_triangulation_mc(
    rng: random.Random,
    inversion: Dict[str, object],
) -> Dict[str, object]:
    """
    Scenario-based triangulation across heterogeneous evidence streams (100,000 MC draws).

    Explicitly models within-study uncertainty, analyst-specified bias/scaling priors,
    and between-method epistemic disagreement. Intervals are 95% Monte Carlo sensitivity
    intervals under stated assumptions, NOT naive binomial CIs and NOT likelihood-
    identified population coverage intervals.
    """
    # --- 1. Deliberate Fabrication / Falsification (FF) ---
    # Four heterogeneous evidence streams:
    #   Stream 1: Fanelli (2009) self-report 1.97% (published 95% CI 0.86%-4.45%, SD=0.009)
    #             * under-reporting Triangular(1.1, mode=1.5, 2.5)
    #             * researcher->paper scaling Triangular(0.55, mode=0.75, 1.00)
    #   Stream 2: Gopalakrishna (2022) randomized-response 8.3% (published 95% CI 6.2%-10.3%,
    #             SD=0.0105) * paper scaling Triangular(0.30, mode=0.45, 0.70)
    #   Stream 3: FDA BIMO OAI clinical site inspections (~2% of 644 in FY2013 -> 14/644)
    #             * empirical falsification share among OAI trials Beta(22.5, 35.5) [22/57 = 38.6%, Seife 2015]
    #             / inspection sensitivity Triangular(0.50, mode=0.70, 0.90)
    #   Stream 4: Bik et al. (2016) Cat II+III (552/20,621 = 2.68%), unified observation-
    #             inversion with FP Triangular(0.05%, mode=0.15%, 0.30%), visual sensitivity
    #             Triangular(30%, mode=50%, 75%), intent Triangular(50%, mode=70%, 85%)
    ffp_triangulated: List[float] = []
    ffp_excluding_fda: List[float] = []
    ffp_epistemic_mixture: List[float] = []
    ffp_streams: Dict[str, List[float]] = {
        "fanelli_2009_adjusted": [],
        "gopalakrishna_2022_paper_scaled": [],
        "fda_bimo_oai_falsification_adjusted": [],
        "bik_2016_cat23_adjusted": [],
    }

    # --- 2. Serious / Fatal Errors (FF + Major Honest Bugs) ---
    # Four heterogeneous evidence streams:
    #   Stream 1: scienceaudit.ai serious flags (1,373/37,642 = 3.65%) inverted for
    #             sensitivity (35%-80%, mode 55%) & transparency paradox OR(0.40, 0.75, 1.15)
    #   Stream 2: statcheck gross decision-changing p-values (2,150/16,695 = 12.88% testable;
    #             7.00% floor across 30,717 scanned), scope_blend Triangular(0.55, 0.78, 1.00)
    #             * substantive impact Triangular(0.50, 0.70, 0.90)
    #   Stream 3: Carlisle 2017 published unretracted RCT baseline anomalies (82/5,015 = 1.64%)
    #             / baseline-only sensitivity Triangular(0.15, mode=0.25, 0.45), capped at 0.30
    #   Stream 4: Simmons 2026 Tier-3 spot-check (owner's re-audit: 6/30 of 298/1,000 = 5.96%)
    #             with two-stage Beta uncertainty / sensitivity Triangular(0.50, mode=0.70, 0.90)
    serious_triangulated: List[float] = []
    serious_excluding_simmons: List[float] = []
    serious_epistemic_mixture: List[float] = []
    serious_streams: Dict[str, List[float]] = {
        "scienceaudit_inverted": [],
        "statcheck_gross_adjusted": [],
        "carlisle_rct_adjusted": [],
        "simmons_tier3_adjusted": [],
    }

    # --- 3. Empirical Non-Reproducibility Benchmark (Illustrative Ceiling) ---
    # Equally weighted discrete Beta mixture over 4 landmark studies:
    #   OSC (2015) Psychology direct replication: 62/97 failed p<0.05 in orig dir (63.92%)
    #   Errington (2021) Cancer Biology direct replication: 61/112 effects failed >=3/5 criteria (54.46%)
    #   Camerer (2018) Nature/Science Social Science direct replication: 8/21 failed (38.10%)
    #   Hardwicke (2018) Cognition computational reproduction (even with author help): 13/35 failed (37.14%)
    repro_ceiling_samples: List[float] = []
    repro_direct_only_samples: List[float] = []

    a_f, b_f = beta_from_mean_sd(0.0197, 0.009)
    a_g, b_g = beta_from_mean_sd(0.083, 0.0105)

    for _ in range(N_MC):
        # ---- FF streams ----
        # Stream 1: Fanelli 2009 (published 95% CI 0.86%-4.45%)
        p_fan = sample_beta(rng, a_f, b_f)
        underreport_mult = rng.triangular(1.1, 2.5, 1.5)
        paper_scale_f = rng.triangular(0.55, 1.00, 0.75)
        s_fan = min(0.25, p_fan * underreport_mult * paper_scale_f)
        ffp_streams["fanelli_2009_adjusted"].append(s_fan)

        # Stream 2: Gopalakrishna 2022 (published 95% CI 6.2%-10.3%)
        p_gop = sample_beta(rng, a_g, b_g)
        paper_scale_g = rng.triangular(0.30, 0.70, 0.45)
        s_gop = min(0.25, p_gop * paper_scale_g)
        ffp_streams["gopalakrishna_2022_paper_scaled"].append(s_gop)

        # Stream 3: FDA BIMO OAI (~2% of 644 -> 14/644) * Seife falsification fraction (22/57)
        p_fda_oai = sample_beta(rng, 14.5, 630.5)
        p_fda_fals = sample_beta(rng, 22.5, 35.5)
        sens_fda = rng.triangular(0.50, 0.90, 0.70)
        s_fda = min(0.25, (p_fda_oai * p_fda_fals) / sens_fda)
        ffp_streams["fda_bimo_oai_falsification_adjusted"].append(s_fda)

        # Stream 4: Bik 2016 Cat II+III (unified observation-inversion formula)
        p_bik = sample_beta(rng, 552.5, (20621 - 552) + 0.5)
        p_fp_bik = sample_triangular_clamped(rng, 0.0005, 0.0015, 0.003)
        sens_vis = rng.triangular(0.30, 0.75, 0.50)
        p_int = rng.triangular(0.50, 0.85, 0.70)
        p_bik_defect = (p_bik - p_fp_bik) / max(1e-4, sens_vis - p_fp_bik)
        s_bik = max(0.003, min(0.25, p_bik_defect * p_int))
        ffp_streams["bik_2016_cat23_adjusted"].append(s_bik)

        # Dirichlet(2,2,2,2) scenario average across all 4 FF streams
        w = [rng.gammavariate(2.0, 1.0) for _ in range(4)]
        w_sum = sum(w)
        ffp_val = (
            w[0] * s_fan + w[1] * s_gop + w[2] * s_fda + w[3] * s_bik
        ) / w_sum
        ffp_triangulated.append(ffp_val)

        # Leave-one-out sensitivity: exclude FDA OAI stream (renormalize other 3 weights)
        w3_ff = w[0] + w[1] + w[3]
        ffp_excluding_fda.append((w[0] * s_fan + w[1] * s_gop + w[3] * s_bik) / w3_ff)

        # Across-method mixture (preserves full between-stream spread)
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
        p_sc_test = sample_beta(rng, 2150.5, (16695 - 2150) + 0.5)
        scope_blend = rng.triangular(0.55, 1.00, 0.78)
        substantive_impact = rng.triangular(0.50, 0.90, 0.70)
        s_sc = p_sc_test * scope_blend * substantive_impact
        serious_streams["statcheck_gross_adjusted"].append(s_sc)

        # Stream 3: Carlisle 2017 unretracted published RCTs (82/5,015 = 1.64%)
        p_carl_pub = sample_beta(rng, 82.5, (5015 - 82) + 0.5)
        sens_carl = rng.triangular(0.15, 0.45, 0.25)
        s_carl = min(0.30, p_carl_pub / sens_carl)
        serious_streams["carlisle_rct_adjusted"].append(s_carl)

        # Stream 4: Simmons Tier-3 spot-check (owner's re-audit: 6/30 of 298/1,000 = 5.96%)
        p_sim_flag = sample_beta(rng, 298.5, 702.5)
        p_sim_t3 = sample_beta(rng, 6.5, 24.5)
        sens_sim = rng.triangular(0.50, 0.90, 0.70)
        s_sim = min(0.35, (p_sim_flag * p_sim_t3) / sens_sim)
        serious_streams["simmons_tier3_adjusted"].append(s_sim)

        # Dirichlet(2,2,2,2) scenario average across all 4 serious-error streams (enforcing >= FF)
        ws = [rng.gammavariate(2.0, 1.0) for _ in range(4)]
        ws_sum = sum(ws)
        ser_val = (
            ws[0] * s_sa + ws[1] * s_sc + ws[2] * s_carl + ws[3] * s_sim
        ) / ws_sum
        serious_triangulated.append(max(ffp_val, ser_val))

        # Leave-one-out sensitivity: exclude owner's Simmons Tier-3 spot-check
        ws3 = ws[0] + ws[1] + ws[2]
        ser_no_sim = (ws[0] * s_sa + ws[1] * s_sc + ws[2] * s_carl) / ws3
        serious_excluding_simmons.append(max(ffp_val, ser_no_sim))

        serious_epistemic_mixture.append(
            max(ffp_epistemic_mixture[-1], (s_sa, s_sc, s_carl, s_sim)[rng.randrange(4)])
        )

        # ---- Non-Reproducibility Benchmark (4-study mixture + 3-study direct-only) ----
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

        d_choice = rng.randrange(3)
        if d_choice == 0:
            repro_direct_only_samples.append(sample_beta(rng, 62.5, 35.5))
        elif d_choice == 1:
            repro_direct_only_samples.append(sample_beta(rng, 61.5, 51.5))
        else:
            repro_direct_only_samples.append(sample_beta(rng, 8.5, 13.5))

    # Draw-level honest-error residual & fraud share of serious errors
    honest_error_samples = [
        max(0.0, s - f) for f, s in zip(ffp_triangulated, serious_triangulated)
    ]
    fraud_share_of_serious = [
        min(1.0, f / max(1e-6, s))
        for f, s in zip(ffp_triangulated, serious_triangulated)
    ]
    honest_gt_fraud_pct = round(
        100.0 * sum(1 for x in fraud_share_of_serious if x < 0.5) / N_MC, 1
    )

    return {
        "methodology_note": (
            "All intervals below are 95% Monte Carlo sensitivity intervals (and across-method "
            "mixture intervals) from 100,000 draws combining within-study sampling uncertainty, "
            "evidence-informed and analyst-specified bias/scaling priors, and Dirichlet(2,2,2,2) "
            "stream weighting. They quantify uncertainty under the stated model assumptions; "
            "they are NOT naive binomial confidence intervals and their coverage for the global "
            "population of published papers has not been established."
        ),
        "all_stream_priors": {
            "fanelli_2009": "Beta(mean=1.97%, sd=0.90%) [published 95% CI 0.86%-4.45%] * underreport Tri(1.1, mode=1.5, 2.5) * paper_scale Tri(0.55, mode=0.75, 1.00)",
            "gopalakrishna_2022": "Beta(mean=8.30%, sd=1.05%) [published 95% CI 6.2%-10.3%] * paper_scale Tri(0.30, mode=0.45, 0.70)",
            "fda_bimo_oai_falsification": "Beta(14.5, 630.5) [~2% of 644 FY2013 site inspections, modeled as 14/644] * Beta(22.5, 35.5) [22/57 trials cited for falsification or false information in a separate sample, Seife 2015] / sens Tri(0.50, mode=0.70, 0.90)",
            "bik_2016_cat23": "[(Beta(552.5, 20069.5) - FP Tri(0.05%, 0.15%, 0.30%)) / (sens Tri(30%, 50%, 75%) - FP)] * intent Tri(50%, 70%, 85%)",
            "scienceaudit_inverted": "Conditional open-data inversion of Beta(1373.5, 36269.5) with FP Tri(0.1%, 0.3%, 0.8%), sens Tri(35%, 55%, 80%), P(open) Tri(7%, 14%, 25%), OR_open Tri(0.40, 0.75, 1.15)",
            "statcheck_gross": "Beta(2150.5, 14545.5) * scope_blend Tri(0.55, mode=0.78, 1.00) * substantive_impact Tri(0.50, mode=0.70, 0.90)",
            "carlisle_2017_unretracted": "Beta(82.5, 4933.5) / baseline_sens Tri(0.15, mode=0.25, 0.45), capped at 0.30",
            "simmons_tier3_owner_reaudit": "[Beta(298.5, 702.5) * Beta(6.5, 24.5)] / sens Tri(0.50, mode=0.70, 0.90), capped at 0.35",
            "stream_weights": "Dirichlet(2, 2, 2, 2) across each 4-stream set",
        },
        "floor_to_ceiling_ladder": {
            "1_hard_floor_observed_surface": {
                "range_pct": [0.05, 0.31],
                "anchors": [
                    "Retraction Watch / Crossref 2025 retraction flow ratio: 0.090% (6,041 retractions / 6.72M new articles; retractions mostly concern older papers)",
                    "rpinho/science dual-refereed Fatal yield: 0.053% (61 / 115,369 mixed articles and raw files)",
                    "Audit Science novel high/critical yield: 0.225% (4,737 / 2,108,351 scanned papers)",
                    "DUPED verified image-duplication yield: 0.306% (3,677 duplication events per approximately 1.2 million papers)",
                ],
                "interpretation": "Selected measures of what individual checks found. They cannot bound the share of all papers with serious problems.",
            },
            "2_deliberate_fraud_ffp_estimate": {
                "triangulated_consensus": summarize_samples(ffp_triangulated),
                "sensitivity_excluding_fda_oai": summarize_samples(ffp_excluding_fda),
                "epistemic_mixture_across_domains": summarize_samples(
                    ffp_epistemic_mixture
                ),
                "component_streams": {
                    k: summarize_samples(v) for k, v in ffp_streams.items()
                },
                "interpretation": "Model-based scenario estimate of deliberate fabrication or falsification (FF) across published scientific papers.",
            },
            "3_serious_or_fatal_errors_estimate": {
                "triangulated_consensus": summarize_samples(serious_triangulated),
                "sensitivity_excluding_simmons_owner_reaudit": summarize_samples(
                    serious_excluding_simmons
                ),
                "epistemic_mixture_across_domains": summarize_samples(
                    serious_epistemic_mixture
                ),
                "implied_honest_major_errors": summarize_samples(honest_error_samples),
                "component_streams": {
                    k: summarize_samples(v) for k, v in serious_streams.items()
                },
                "implied_fraud_share_of_serious_errors": summarize_samples(
                    fraud_share_of_serious
                ),
                "draws_where_honest_errors_exceed_fraud_pct": honest_gt_fraud_pct,
                "fang_2012_retraction_benchmark": {
                    "misconduct_pct": 67.4,
                    "fraud_or_suspected_fraud_pct": 43.4,
                    "honest_error_pct": 21.3,
                    "reconciliation": (
                        "Fang et al. (2012) found 43.4% fraud or suspected fraud vs 21.3% honest error "
                        "among RETRACTED PubMed biomedical papers. In our modeled published literature, "
                        "the central scenario places major honest errors slightly above deliberate FF "
                        "(honest errors exceed FF in most draws, though the sensitivity interval includes "
                        "FF being the majority)."
                    ),
                },
                "interpretation": "Model-based scenario estimate of papers with serious/fatal defects (deliberate FF PLUS major honest computational, statistical, or data-handling errors).",
            },
            "4_hard_ceiling_non_reproducibility": {
                "pooled_empirical_benchmarks": summarize_samples(repro_ceiling_samples),
                "direct_replication_three_study_mixture": summarize_samples(
                    repro_direct_only_samples
                ),
                "raw_four_study_median_pct": 46.28,
                "raw_four_study_range_pct": [37.14, 63.92],
                "raw_three_direct_replication_median_pct": 54.46,
                "raw_three_direct_replication_range_pct": [38.1, 63.92],
                "anchors": [
                    "Hardwicke 2018 (Cognition, computational reproduction even with author help; no clear evidence original conclusions seriously impacted): 37.1% failed (13/35)",
                    "Camerer 2018 (Nature/Science Social Science direct replication): 38.1% failed (8/21)",
                    "Errington 2021 (Cancer Biology direct replication): 54.5% failed overall (61/112 effects on >=3/5 criteria); 59.8% positive effects (58/97); 74.1% (143/193) of planned experiments not completed",
                    "Open Science Collaboration 2015 (Psychology direct replication): 63.9% failed p<0.05 in original direction (62/97); 61.0% subjective",
                    "Prinz 2011 (Bayer): ~65% inconsistent across 67 projects",
                    "Begley & Ellis 2012 (Amgen): 88.7% not confirmed (47/53)",
                ],
                "interpretation": (
                    "Empirical non-reproducibility benchmark (illustrative ceiling) combining fraud, "
                    "honest bugs, questionable research practices, underpowered designs, publication bias, and chance. Note: "
                    "this is an illustrative benchmark, not a strict mathematical upper bound, because "
                    "a defective paper can still report a true effect that replicates."
                ),
            },
        },
        "inversion_summary_ref": {
            "serious_all_literature_median_pct": inversion[
                "serious_defects_all_literature_transparency_adjusted"
            ]["median_pct"],
            "inverse_screening_coverage_median_x": inversion[
                "inverse_screening_coverage_equal_prevalence"
            ]["median_x"],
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
        "schema_version": "1.1.0",
        "release_snapshot_utc": "2027-01-01T13:15:00Z",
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
    ffp_nofda = ladder["2_deliberate_fraud_ffp_estimate"]["sensitivity_excluding_fda_oai"]
    ffp_mix = ladder["2_deliberate_fraud_ffp_estimate"][
        "epistemic_mixture_across_domains"
    ]
    ser = ladder["3_serious_or_fatal_errors_estimate"]["triangulated_consensus"]
    ser_nosim = ladder["3_serious_or_fatal_errors_estimate"][
        "sensitivity_excluding_simmons_owner_reaudit"
    ]
    ser_mix = ladder["3_serious_or_fatal_errors_estimate"][
        "epistemic_mixture_across_domains"
    ]
    hon = ladder["3_serious_or_fatal_errors_estimate"]["implied_honest_major_errors"]
    ceil = ladder["4_hard_ceiling_non_reproducibility"]["pooled_empirical_benchmarks"]
    ceil_dir = ladder["4_hard_ceiling_non_reproducibility"][
        "direct_replication_three_study_mixture"
    ]
    f_share = ladder["3_serious_or_fatal_errors_estimate"][
        "implied_fraud_share_of_serious_errors"
    ]
    hon_gt = ladder["3_serious_or_fatal_errors_estimate"][
        "draws_where_honest_errors_exceed_fraud_pct"
    ]

    print("=== CAPTURE-RECAPTURE (Dec 2026 RNG Wave) ===")
    print(
        f"Chapman N_hat = {cr_res['chapman_n_hat']} "
        f"(95% log-Chao CI: {cr_res['ci95_log_chao'][0]} - {cr_res['ci95_log_chao'][1]}); "
        f"Observed union = {cr_res['inputs']['observed_union_unique_papers']}; "
        f"Missed by BOTH scanners = {cr_res['implied_missed_by_both_pct']}% "
        f"(single-scanner miss: {cr_res['implied_single_scanner_miss_observatory_pct']}%-{cr_res['implied_single_scanner_miss_blacklight_pct']}%)"
    )
    print("\n=== GENERATIVE INVERSION (100,000 MC draws) ===")
    sa_open = inv_res["serious_defects_open_data_only"]
    sa_all = inv_res["serious_defects_all_literature_transparency_adjusted"]
    cov = inv_res["inverse_screening_coverage_equal_prevalence"]
    bm = inv_res["whole_corpus_blind_spot_multiplier"]
    print(
        f"Serious defects (open-data only): {sa_open['median_pct']}% "
        f"(95% sensitivity interval: {sa_open['ci95_lo_pct']}% - {sa_open['ci95_hi_pct']}%)"
    )
    print(
        f"Serious defects (transparency-adjusted): {sa_all['median_pct']}% "
        f"(95% sensitivity interval: {sa_all['ci95_lo_pct']}% - {sa_all['ci95_hi_pct']}%)"
    )
    print(
        f"Inverse screening coverage (equal prevalence): {cov['median_x']}x "
        f"(95% sensitivity interval: {cov['ci95_lo_x']}x - {cov['ci95_hi_x']}x)"
    )
    print(
        f"Selection-adjusted defect multiplier: {bm['median_x']}x "
        f"(95% sensitivity interval: {bm['ci95_lo_x']}x - {bm['ci95_hi_x']}x)"
    )
    print("\n=== FLOOR-TO-CEILING TRIANGULATION LADDER ===")
    print("1. Observed Surface Indicators (mixed units): 0.05% - 0.31%")
    print(
        f"2. Deliberate FF (Scenario Median):          {ffp['median_pct']}% "
        f"(95% MC sensitivity: {ffp['ci95_lo_pct']}% - {ffp['ci95_hi_pct']}%)"
    )
    print(
        f"   Deliberate FF (Excl. FDA OAI stream):     {ffp_nofda['median_pct']}% "
        f"(95% MC sensitivity: {ffp_nofda['ci95_lo_pct']}% - {ffp_nofda['ci95_hi_pct']}%)"
    )
    print(
        f"   Deliberate FF (Across-Method Mixture):    {ffp_mix['median_pct']}% "
        f"(95% mixture range:  {ffp_mix['ci95_lo_pct']}% - {ffp_mix['ci95_hi_pct']}%)"
    )
    print(
        f"3. Serious / Fatal Errors (Scenario Median): {ser['median_pct']}% "
        f"(95% MC sensitivity: {ser['ci95_lo_pct']}% - {ser['ci95_hi_pct']}%)"
    )
    print(
        f"   Serious / Fatal (Excl. Simmons re-audit): {ser_nosim['median_pct']}% "
        f"(95% MC sensitivity: {ser_nosim['ci95_lo_pct']}% - {ser_nosim['ci95_hi_pct']}%)"
    )
    print(
        f"   Serious / Fatal (Across-Method Mixture):  {ser_mix['median_pct']}% "
        f"(95% mixture range:  {ser_mix['ci95_lo_pct']}% - {ser_mix['ci95_hi_pct']}%)"
    )
    print(
        f"   Implied Major Honest Errors (Ser - FF):   {hon['median_pct']}% "
        f"(95% MC sensitivity: {hon['ci95_lo_pct']}% - {hon['ci95_hi_pct']}%)"
    )
    print(
        f"   Implied FF Share of Serious Errors:       {f_share['median_pct']}% "
        f"(95% MC sensitivity: {f_share['ci95_lo_pct']}% - {f_share['ci95_hi_pct']}%; "
        f"honest > FF in {hon_gt}% of draws)"
    )
    print(
        f"4. Empirical Non-Reproducibility Benchmark:  {ceil['median_pct']}% "
        f"(4-study Beta mixture; central 95% sim interval: {ceil['ci95_lo_pct']}% - {ceil['ci95_hi_pct']}%; "
        f"raw 4-study median: 46.3%, range: 37.1% - 63.9%)"
    )
    print(
        f"   Direct-Replication Only (3-study mix):    {ceil_dir['median_pct']}% "
        f"(95% sim interval: {ceil_dir['ci95_lo_pct']}% - {ceil_dir['ci95_hi_pct']}%; "
        f"raw 3-study median: 54.5%, range: 38.1% - 63.9%)"
    )
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    main()
