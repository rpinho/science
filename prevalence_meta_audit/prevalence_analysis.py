#!/usr/bin/env python3
"""
Scientific Literature Audits: Detection Rates, Methods & Blind Spots (v4).

Court-adjudicated rebuild following independent primary-data fact-checking,
hostile statistical red-teaming (GPT-6.3 Astra), and blue-team fairness review
(Claude Opus 5.6).

Key v4 statistical rules:
- Zero synthetic global prevalence ranges and zero ">99% clean" claims.
- Wilson score 95% CIs are labeled "sampling error only" and OMITTED on flow
  ratios, panel extrapolations, incomplete-review lower bounds, clustered
  item-level counts, and non-deduplicated finding/file ratios.
- Source counts are computed dynamically from detectives_ledger.json (never
  hardcoded).
- rpinho/science is strictly 1 entry in systematic_prevalence_estimates, and
  none of our own numbers is used in the 3-number summary.

Zero external dependencies (Python 3.10+ standard library).
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def wilson_score_ci(
    k: int,
    n: int,
    *,
    include_ci: bool = True,
    z: float = 1.959963984540054,
) -> dict[str, Any]:
    """
    Compute proportion k/n and (only when statistically valid) a Wilson score
    95% confidence interval reflecting binomial sampling error only.
    """
    if n <= 0:
        raise ValueError(f"Denominator n must be positive, got {n}")
    if k < 0 or k > n:
        raise ValueError(f"Numerator k={k} out of bounds for n={n}")
    p = k / n
    out: dict[str, Any] = {
        "k": int(k),
        "n": int(n),
        "rate": round(p, 6),
        "pct": round(p * 100.0, 4),
        "ci_lo_pct": None,
        "ci_hi_pct": None,
    }
    if include_ci:
        z2 = z * z
        denom = 1.0 + z2 / n
        center = (p + z2 / (2.0 * n)) / denom
        half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
        lo = max(0.0, center - half)
        hi = min(1.0, center + half)
        out["ci_lo_pct"] = round(lo * 100.0, 4)
        out["ci_hi_pct"] = round(hi * 100.0, 4)
    return out


def load_rpinho_science_live() -> dict[str, Any]:
    """Load exact live counts from local rpinho/science/audit_ledger.json (fail loud)."""
    ledger_path = Path(__file__).resolve().parent.parent / "audit_ledger.json"
    with ledger_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    tally = data["aggregate_tally"]
    outcomes = tally["author_reply_outcomes_all_time"]
    active_status = tally["author_status_breakdown"]
    contacted = (
        tally["dual_refereed_major_plus_active_ledger_papers"]
        - active_status["verified_not_yet_contacted"]
    )
    journals = {
        paper["journal"] for paper in data["confirmed_author_corrections"]
        if paper["publication_type"] == "peer_reviewed_journal"
    }

    return {
        "updated_utc": data["updated_utc"],
        "unique_archived_pmc_oa_articles_reswept": int(
            tally["unique_archived_pmc_oa_articles_reswept"]
        ),
        "ongoing_wave_raw_files_screened": int(
            tally["ongoing_wave_raw_files_screened"]
        ),
        "published_audit_studies_total": int(tally["published_audit_studies_total"]),
        "unique_science_audit_zenodo_dois": int(
            tally["unique_science_audit_zenodo_dois"]
        ),
        "dual_refereed_major_plus": int(
            tally["dual_refereed_major_plus_active_ledger_papers"]
        ),
        "dual_refereed_fatal": int(tally["dual_refereed_fatal_count"]),
        "dual_refereed_major": int(tally["dual_refereed_major_count"]),
        "active_contacted": contacted,
        "active_substantive_replies": contacted - active_status["contacted_pending"],
        "active_ledger_author_status": {
            "confirmed": int(active_status["confirmed"]),
            "under_investigation": int(active_status["under_investigation"]),
            "explained_benign": int(active_status["explained_benign"]),
            "disputed": int(active_status["disputed"]),
            "contacted_pending": int(active_status["contacted_pending"]),
            "verified_not_yet_contacted": int(
                active_status["verified_not_yet_contacted"]
            ),
        },
        "author_reply_outcomes_all_time": {
            "confirmed_total": int(outcomes["confirmed"]),
            "confirmed_peer_reviewed_journals": int(
                tally["author_confirmed_peer_reviewed_journals"]
            ),
            "distinct_journals": len(journals),
            "confirmed_arxiv_preprints": int(tally["author_confirmed_arxiv_preprints"]),
            "investigating": int(outcomes["investigating"]),
            "explained_benign": int(outcomes["explained_benign"]),
            "disputed": int(outcomes["disputed"]),
            "total_substantive_replies": int(outcomes["total_substantive_replies"]),
        },
    }


def load_ledger_counts(ledger_path: Path) -> dict[str, Any]:
    """Compute exact directory counts dynamically from detectives_ledger.json."""
    with ledger_path.open("r", encoding="utf-8") as f:
        ledger = json.load(f)
    detectives = ledger["detectives"]
    by_section: dict[str, int] = {"A": 0, "B": 0, "C": 0, "D": 0}
    valid_ids: list[str] = []
    for d in detectives:
        sec = d["section"]
        by_section[sec] = by_section.get(sec, 0) + 1
        if d["valid_for_base_rate"]:
            valid_ids.append(d["id"])
    return {
        "total_entries": len(detectives),
        "external_entries": sum(1 for d in detectives if d["id"] != "rpinho_science"),
        "rpinho_science_entries": sum(
            1 for d in detectives if d["id"] == "rpinho_science"
        ),
        "section_a_count": by_section["A"],
        "section_b_count": by_section["B"],
        "section_c_count": by_section["C"],
        "section_d_count": by_section["D"],
        "numeric_denominator_sources_count": len(valid_ids),
        "numeric_denominator_source_ids": valid_ids,
    }


def build_prevalence_estimates(live_rpinho: dict[str, Any]) -> list[dict[str, Any]]:
    """
    27 court-verified detection-rate rows across all 19 numeric-denominator
    sources in detectives_ledger.json (with rpinho/science represented as
    strictly 1 row). Every numerator, denominator, unit, scope, and CI rule
    matches primary published sources or dated 2027-01-01 snapshots.
    """
    rpinho_total_mixed = (
        live_rpinho["unique_archived_pmc_oa_articles_reswept"]
        + live_rpinho["ongoing_wave_raw_files_screened"]
    )

    replies = live_rpinho["author_reply_outcomes_all_time"]
    active = live_rpinho["active_ledger_author_status"]
    snapshot = live_rpinho["updated_utc"][:10]

    entries: list[dict[str, Any]] = [
        # --- 1. Published Statistical, Arithmetic & Text Audits ---
        {
            "id": "statcheck_any",
            "source_id": "statcheck",
            "error_class": "Statistical & Arithmetic Checks",
            "unit_of_analysis": "paper",
            "denominator_scope": "Testable APA-NHST subset (16,695 of 30,717 scanned)",
            "verification_stage": "Deterministic software check",
            "demonstrated_claim_impact": "Unknown (any reported p-value mismatch)",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "statcheck (Nuijten et al. 2016, Behav Res Methods)",
            "domain": "Psychology (8 journals, 1985-2013)",
            "denominator_note": "16,695 papers with extractable APA NHST results (floor across all 30,717 scanned: 26.9%)",
            "metric": "Papers with >=1 inconsistent p-value (8,273/16,695 exact printed count)",
            "stats": wilson_score_ci(8273, 16695, include_ci=True),
            "primary_url": "https://doi.org/10.3758/s13428-015-0664-2",
            "snapshot_date": "2016-10-01",
        },
        {
            "id": "statcheck_gross",
            "source_id": "statcheck",
            "error_class": "Statistical & Arithmetic Checks",
            "unit_of_analysis": "paper",
            "denominator_scope": "Testable APA-NHST subset (16,695 of 30,717 scanned)",
            "verification_stage": "Deterministic software check",
            "demonstrated_claim_impact": "Crossed p=0.05 threshold (main conclusion impact unknown)",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "statcheck (Nuijten et al. 2016, Behav Res Methods)",
            "domain": "Psychology (8 journals, 1985-2013)",
            "denominator_note": "16,695 papers with extractable APA NHST results (3,581/258,105 = 1.4% individual p-values; floor across 30,717: 7.0%)",
            "metric": "Papers with >=1 significance-changing p-value mismatch (2,150/16,695 exact printed count)",
            "stats": wilson_score_ci(2150, 16695, include_ci=True),
            "primary_url": "https://doi.org/10.3758/s13428-015-0664-2",
            "snapshot_date": "2016-10-01",
        },
        {
            "id": "grim_any",
            "source_id": "grim_brown_heathers_2017",
            "error_class": "Statistical & Arithmetic Checks",
            "unit_of_analysis": "paper",
            "denominator_scope": "Testable integer-mean subset (71 of 260 screened)",
            "verification_stage": "Deterministic check (9/9 shared datasets confirmed)",
            "demonstrated_claim_impact": "Inconsistent reported mean (main conclusion impact unknown)",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "GRIM (Brown & Heathers 2017, SPPS)",
            "domain": "Psychology (3 journals, empirical integer-scale subset)",
            "denominator_note": "71 testable empirical articles (floor across all 260 screened: 13.8%)",
            "metric": "Papers with >=1 mathematically inconsistent mean (36/71)",
            "stats": wilson_score_ci(36, 71, include_ci=True),
            "primary_url": "https://doi.org/10.1177/1948550616673876",
            "snapshot_date": "2017-05-01",
        },
        {
            "id": "publicpaper_paper_level",
            "source_id": "publicpaper",
            "error_class": "Statistical & Arithmetic Checks",
            "unit_of_analysis": "paper",
            "denominator_scope": "Completion-order subset (257 of 5.01M indexed; non-random)",
            "verification_stage": "Multi-model consensus + deterministic server recomputation",
            "demonstrated_claim_impact": "Any flag incl. minor citation/table notes",
            "intent_evidence": "Unknown",
            "estimate_type": "selected_cohort_descriptor",
            "ci_method": "omitted_non_random_completion_subset",
            "source": "PublicPaper.org (@bsilone, Snapshot 2027-01-01 01:48 UTC)",
            "domain": "Multi-discipline OA (59.7% Medicine, 23.9% Biology)",
            "denominator_note": "257 fully confirmed papers out of 5,014,262 indexed (0.0051%; completion-order bias possible)",
            "metric": "Fully confirmed papers with >=1 flag (176/257)",
            "stats": wilson_score_ci(176, 257, include_ci=False),
            "primary_url": "https://publicpaper.org/api/stats",
            "snapshot_date": "2027-01-01",
        },
        {
            "id": "publicpaper_item_level",
            "source_id": "publicpaper",
            "error_class": "Statistical & Arithmetic Checks",
            "unit_of_analysis": "checked_item",
            "denominator_scope": "Item-level checks clustered within papers (NOT per-paper)",
            "verification_stage": "Multi-model consensus + deterministic server recomputation",
            "demonstrated_claim_impact": "Individual claim/table/reference discrepancy",
            "intent_evidence": "Unknown",
            "estimate_type": "clustered_item_rate",
            "ci_method": "omitted_clustered_items",
            "source": "PublicPaper.org (@bsilone, Snapshot 2027-01-01 01:48 UTC)",
            "domain": "Multi-discipline OA (items: stats, tables, references)",
            "denominator_note": "11,082 consensus items (10,253 consistent + 829 flagged); clustered inside papers",
            "metric": "Flagged items per 100 checked items (829/11,082)",
            "stats": wilson_score_ci(829, 11082, include_ci=False),
            "primary_url": "https://publicpaper.org/api/stats",
            "snapshot_date": "2027-01-01",
        },
        {
            "id": "simmons_009_flagged",
            "source_id": "simmons_llm_audits",
            "error_class": "Statistical & Arithmetic Checks",
            "unit_of_analysis": "paper",
            "denominator_scope": "Highly cited OA subset (psych, social sci, humanities)",
            "verification_stage": "AI-flagged (30/30 random flags confirmed by Ricardo Pinho)",
            "demonstrated_claim_impact": "6/30 spot-checked reached Tier 3 (5.96% projected, CI 2.83-11.12%)",
            "intent_evidence": "Unknown",
            "estimate_type": "selected_cohort_descriptor",
            "ci_method": "wilson_score_sampling_only",
            "source": "Simmons AI Audit (Dr. Josh C. Simmons, Research/009, 2026)",
            "domain": "Psychology, social science & humanities (highly cited OA)",
            "denominator_note": "1,000 screened papers; independent 30-paper spot-check by Ricardo Pinho (doi:10.5281/zenodo.25313693)",
            "metric": "Papers with AI-flagged statistical/table discrepancy (298/1,000)",
            "stats": wilson_score_ci(298, 1000, include_ci=True),
            "primary_url": "https://x.com/drjoshcsimmons/status/2133206660693049519",
            "snapshot_date": "2026-12-20",
        },
        {
            "id": "cjhandmer_astro_deep_subset",
            "source_id": "casey_handmer",
            "error_class": "Statistical & Arithmetic Checks",
            "unit_of_analysis": "paper",
            "denominator_scope": "Selected deep-recomp subset (659 of 50,269 screened / 158,059 mapped)",
            "verification_stage": "AI-flagged (33/40 upheld by 3rd AI; human review pending)",
            "demonstrated_claim_impact": "872 AI-identified math/theory errors across 433 papers",
            "intent_evidence": "Unknown",
            "estimate_type": "selected_cohort_descriptor",
            "ci_method": "omitted_selected_deep_subset",
            "source": "Casey Handmer (@CJHandmer, 2026 Astrophysics Audit)",
            "domain": "Theoretical astrophysics (selected for expensive recomputation)",
            "denominator_note": "659 papers selected for deep recomputation (NOT 50,000; 50,269 full texts were initial screen only)",
            "metric": "Selected deep-recomp papers with AI-flagged errors (433/659)",
            "stats": wilson_score_ci(433, 659, include_ci=False),
            "primary_url": "https://science.caseyhandmer.com/physics/",
            "snapshot_date": "2026-12-15",
        },
        # --- 2. Clinical Trials (Published vs Pre-Pub Submitted) ---
        {
            "id": "carlisle_2017_baseline",
            "source_id": "carlisle_2017_anaesthesia",
            "error_class": "Clinical Trials (Published & Pre-Pub)",
            "unit_of_analysis": "paper",
            "denominator_scope": "Published unretracted RCTs (8 medical journals, 2000-2015)",
            "verification_stage": "Statistical screening signal (requires follow-up)",
            "demonstrated_claim_impact": "Baseline anomaly (NEJM 11-trial check: 5 wrong, 5 terminology, 1 retracted)",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Carlisle (2017, Anaesthesia)",
            "domain": "8 Anaesthetic & general medical journals (published RCTs)",
            "denominator_note": "5,015 unretracted published RCTs (of 5,087 analyzed)",
            "metric": "Published RCTs with baseline distribution anomaly p<1e-4 (82/5,015)",
            "stats": wilson_score_ci(82, 5015, include_ci=True),
            "primary_url": "https://doi.org/10.1111/anae.13938",
            "snapshot_date": "2017-06-01",
        },
        {
            "id": "carlisle_2021_submitted_all_zombie",
            "source_id": "carlisle_2021_ipd_zombie",
            "error_class": "Clinical Trials (Published & Pre-Pub)",
            "unit_of_analysis": "submitted_manuscript",
            "denominator_scope": "Pre-publication submitted RCTs to 1 journal (all 526 submitted)",
            "verification_stage": "Direct editorial review (153 with IPD, 373 without IPD)",
            "demonstrated_claim_impact": "Investigator-classified fatally flawed ('zombie') submission",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Carlisle (2021, Anaesthesia, All Submitted)",
            "domain": "Pre-publication RCT submissions to Anaesthesia (NOT published)",
            "denominator_note": "526 submitted manuscripts (73/526 = 13.9% false data; 43/526 = 8.2% zombie; without IPD: 3/373)",
            "metric": "Submitted RCTs classified as 'zombie' across all 526 submissions (43/526)",
            "stats": wilson_score_ci(43, 526, include_ci=True),
            "primary_url": "https://doi.org/10.1111/anae.15263",
            "snapshot_date": "2020-10-14",
        },
        {
            "id": "carlisle_2021_ipd_zombie",
            "source_id": "carlisle_2021_ipd_zombie",
            "error_class": "Clinical Trials (Published & Pre-Pub)",
            "unit_of_analysis": "submitted_manuscript",
            "denominator_scope": "Pre-publication submitted RCTs with raw IPD (153 of 526)",
            "verification_stage": "Direct editorial raw-spreadsheet inspection",
            "demonstrated_claim_impact": "Investigator-classified fatally flawed ('zombie') submission",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Carlisle (2021, Anaesthesia, Raw IPD Subset)",
            "domain": "Pre-publication RCT submissions with raw IPD (NOT published)",
            "denominator_note": "153 submitted manuscripts with raw IPD spreadsheets (67/153 = 43.8% false/flawed; 40/153 = 26.1% zombie)",
            "metric": "Submitted IPD RCTs classified as 'zombie' (40/153)",
            "stats": wilson_score_ci(40, 153, include_ci=True),
            "primary_url": "https://doi.org/10.1111/anae.15263",
            "snapshot_date": "2020-10-14",
        },
        # --- 3. Source Data, Spreadsheets & Multi-Modal Scanners ---
        {
            "id": "scienceaudit_random_any",
            "source_id": "scienceaudit_ai",
            "error_class": "Source Data & Multi-Modal Scans",
            "unit_of_analysis": "paper",
            "denominator_scope": "Random sample of OA papers with released data files (48 journals)",
            "verification_stage": "Reproduced by two independent AI systems (human review separate)",
            "demonstrated_claim_impact": "Any data-file inconsistency (1,373 serious, 1,978 moderate, 1,861 minor)",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Science Audit (scienceaudit.ai, 48-Journal Random Sample 2026)",
            "domain": "OA papers with released data files (48 journals, 2018-2026)",
            "denominator_note": "37,642 randomly sampled papers with data files (journal clustering not reflected in Wilson CI)",
            "metric": "Papers with dual-AI reproduced data-file flags (5,212/37,642)",
            "stats": wilson_score_ci(5212, 37642, include_ci=True),
            "primary_url": "https://scienceaudit.ai/breakdown",
            "snapshot_date": "2026-12-31",
        },
        {
            "id": "scienceaudit_random_serious",
            "source_id": "scienceaudit_ai",
            "error_class": "Source Data & Multi-Modal Scans",
            "unit_of_analysis": "paper",
            "denominator_scope": "Random sample of OA papers with released data files (48 journals)",
            "verification_stage": "Reproduced by two independent AI systems",
            "demonstrated_claim_impact": "Platform-rated 'serious' data-file inconsistency",
            "intent_evidence": "Unknown",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Science Audit (scienceaudit.ai, 48-Journal Random Sample 2026)",
            "domain": "OA papers with released data files (48 journals, 2018-2026)",
            "denominator_note": "Two AI systems flagged 5,212 of 37,642 open-access papers with data files across 48 journals. They rated 1,373 serious (3.65% of the sample). Those ratings were not individually verified by humans.",
            "metric": "Papers with serious dual-AI data-file flags (1,373/37,642)",
            "stats": wilson_score_ci(1373, 37642, include_ci=True),
            "primary_url": "https://scienceaudit.ai/breakdown",
            "snapshot_date": "2026-12-31",
        },
        {
            "id": "observatory_copypaste_scan",
            "source_id": "metascience_observatory",
            "error_class": "Source Data & Multi-Modal Scans",
            "unit_of_analysis": "paper",
            "denominator_scope": "Incomplete lower bound (~8% of 80,684 suspicious candidates AI-screened)",
            "verification_stage": "Interim AI-flagged (33 published, 18 embargoed so far)",
            "demonstrated_claim_impact": "Copy-paste spreadsheet anomaly (awaiting full screening & review)",
            "intent_evidence": "Unknown",
            "estimate_type": "incomplete_lower_bound",
            "ci_method": "omitted_incomplete_review_lower_bound",
            "source": "Metascience Observatory Copy-Paste Scan (Snapshot 2027-01-01)",
            "domain": "OA papers with supplementary data tables (246,133 of 534,756 queued)",
            "denominator_note": "Only 6,484 (~8%) of 80,684 suspicious candidates have been AI-screened; 33 findings published so far",
            "metric": "AI-flagged copy-paste candidates so far (1,559/246,133 incomplete lower bound)",
            "stats": wilson_score_ci(1559, 246133, include_ci=False),
            "primary_url": "https://metascienceobservatory.org/scaling-forensic-metascience/findings",
            "snapshot_date": "2027-01-01",
        },
        {
            "id": "auditscience_novel_high_crit_papers",
            "source_id": "audit_science_marcus_buffett",
            "error_class": "Source Data & Multi-Modal Scans",
            "unit_of_analysis": "paper",
            "denominator_scope": "Selective multi-modal PMC/OA corpus (methodology warns not global rate)",
            "verification_stage": "Platform-confirmed high/critical (1,918 with visual proof; 41 retracted)",
            "demonstrated_claim_impact": "Platform-rated high or critical multi-modal anomaly",
            "intent_evidence": "Unknown",
            "estimate_type": "platform_detection_yield",
            "ci_method": "omitted_selective_platform_corpus",
            "source": "Audit Science (audit.science / @MarcusBuffett, Snapshot 2027-01-01)",
            "domain": "Selective PMC/OA multi-modal scan (images, vectors, PRNG, stats)",
            "denominator_note": "4,737 novel high/crit papers (and 5,595 finding-level high/crit) across 2,108,351 scanned papers; audit.science/methodology warns against global base-rate use",
            "metric": "Novel high/critical papers (4,737/2,108,351; 5,595 findings)",
            "stats": wilson_score_ci(4737, 2108351, include_ci=False),
            "primary_url": "https://audit.science/",
            "snapshot_date": "2027-01-01",
        },
        {
            "id": "rpinho_science_unified",
            "source_id": "rpinho_science",
            "error_class": "Source Data & Multi-Modal Scans",
            "unit_of_analysis": "mixed_articles_and_raw_files",
            "denominator_scope": (
                f"{live_rpinho['unique_archived_pmc_oa_articles_reswept']:,} archived PMC OA articles "
                f"+ {live_rpinho['ongoing_wave_raw_files_screened']:,} ongoing raw files"
            ),
            "verification_stage": (
                "Dual blind AI referees (Opus 5.6 + GPT-6.3 Astra). "
                f"{replies['confirmed_total']} papers with written author confirmation all-time"
            ),
            "demonstrated_claim_impact": (
                f"{live_rpinho['dual_refereed_major_plus']} active tracked records "
                f"({live_rpinho['dual_refereed_fatal']} Fatal + {live_rpinho['dual_refereed_major']} Major). "
                f"{live_rpinho['active_contacted']} contacted, "
                f"{live_rpinho['active_substantive_replies']} active substantive replies "
                f"({active['confirmed']} confirmed, {active['under_investigation']} investigating, "
                f"{active['explained_benign']} benign, {active['disputed']} disputed)"
            ),
            "intent_evidence": "Unknown",
            "estimate_type": "mixed_unit_pipeline_yield",
            "ci_method": "omitted_mixed_article_file_denominator",
            "source": f"rpinho/science (Author's Own Project, Snapshot {snapshot})",
            "domain": "PMC OA trials, disease waves, journals & supplements",
            "denominator_note": (
                f"{rpinho_total_mixed:,} mixed records, without paper-level deduplication. "
                f"{replies['total_substantive_replies']} all-time substantive replies, "
                f"{replies['confirmed_total']} confirmed "
                f"({replies['confirmed_peer_reviewed_journals']} journal articles across "
                f"{replies['distinct_journals']} journals + {replies['confirmed_arxiv_preprints']} arXiv preprints), "
                f"{replies['investigating']} investigating, {replies['explained_benign']} benign, "
                f"{replies['disputed']} disputed"
            ),
            "metric": f"Fatal ledger entries per mixed archive/file tally ({live_rpinho['dual_refereed_fatal']}/{rpinho_total_mixed:,})",
            "stats": wilson_score_ci(
                live_rpinho["dual_refereed_fatal"],
                rpinho_total_mixed,
                include_ci=False,
            ),
            "primary_url": "https://github.com/rpinho/science/blob/main/LEDGER.md",
            "snapshot_date": snapshot,
        },
        # --- 4. Image Duplication, Reagents & AI Use / Disclosure ---
        {
            "id": "bik_2016_any",
            "source_id": "bik_mbio_2016",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "paper",
            "denominator_scope": "Published biomedical papers with photographic/blot figures (40 journals)",
            "verification_stage": "3-author human visual consensus",
            "demonstrated_claim_impact": "Inappropriate image duplication (230 simple, 356 repositioning, 196 alteration)",
            "intent_evidence": "Not established by authors",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Bik, Casadevall & Fang (2016, mBio)",
            "domain": "Biomedical research (40 journals, 1995-2014)",
            "denominator_note": "20,621 visually screened biomedical papers (782/20,621 = 3.79%)",
            "metric": "Papers with inappropriate image duplication (782/20,621)",
            "stats": wilson_score_ci(782, 20621, include_ci=True),
            "primary_url": "https://doi.org/10.1128/mBio.00809-16",
            "snapshot_date": "2016-06-07",
        },
        {
            "id": "bik_2016_cat2_3",
            "source_id": "bik_mbio_2016",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "paper",
            "denominator_scope": "Published biomedical papers with photographic/blot figures (40 journals)",
            "verification_stage": "3-author human visual consensus",
            "demonstrated_claim_impact": "Duplication with repositioning (356) or alteration (196); intent not assumed",
            "intent_evidence": "Not established by authors",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Bik, Casadevall & Fang (2016, mBio, Cat II+III)",
            "domain": "Biomedical research (40 journals, 1995-2014)",
            "denominator_note": "20,621 visually screened papers (552 = 356 repositioning + 196 alteration)",
            "metric": "Papers with Category II+III repositioning/alteration (552/20,621)",
            "stats": wilson_score_ci(552, 20621, include_ci=True),
            "primary_url": "https://doi.org/10.1128/mBio.00809-16",
            "snapshot_date": "2016-06-07",
        },
        {
            "id": "acuna_2018_fraudulent_reuse",
            "source_id": "acuna_2018_pmc_images",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "paper",
            "denominator_scope": "PMC OA corpus (760,036 articles; panel-extrapolated estimate)",
            "verification_stage": "Automated CV + human-panel extrapolation (preprint)",
            "demonstrated_claim_impact": "Panel-classified fraudulent reuse (~0.59% reported)",
            "intent_evidence": "Panel judgment (extrapolated)",
            "estimate_type": "extrapolated_estimate",
            "ci_method": "omitted_panel_extrapolation",
            "source": "Acuna, Brookes & Kording (2018, bioRxiv preprint)",
            "domain": "PubMed Central Open Access (~2M figures)",
            "denominator_note": "760,036 PMC OA articles; ~0.59% is a panel extrapolation, so binomial CI is omitted",
            "metric": "Panel-extrapolated fraudulent figure reuse (~0.59% across 760,036 PMC)",
            "stats": wilson_score_ci(4484, 760036, include_ci=False),
            "primary_url": "https://doi.org/10.1101/269415",
            "snapshot_date": "2018-02-22",
        },
        {
            "id": "cjhandmer_biomed_images",
            "source_id": "casey_handmer",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "image_example_over_papers",
            "denominator_scope": "Incomplete lower bound (~9% of candidates reviewed)",
            "verification_stage": "Partial candidate review (~9% complete)",
            "demonstrated_claim_impact": "Image duplication examples identified so far",
            "intent_evidence": "Unknown",
            "estimate_type": "incomplete_lower_bound",
            "ci_method": "omitted_incomplete_review_lower_bound",
            "source": "Casey Handmer (@CJHandmer, 2026 Biomed Image Screen)",
            "domain": "Parkinson's, skin cancer, ALS (143,560 full texts; Alzheimer's also noted)",
            "denominator_note": "~700 image examples found at ~9% candidate review (incomplete lower bound; no binomial CI)",
            "metric": "Image duplication examples at ~9% review (~700 / 143,560 lower bound)",
            "stats": wilson_score_ci(700, 143560, include_ci=False),
            "primary_url": "https://x.com/CJHandmer/status/2137474093846827102",
            "snapshot_date": "2026-12-28",
        },
        {
            "id": "melissa_duped_1_2m",
            "source_id": "melissa_duped",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "dupes_over_papers",
            "denominator_scope": "Multi-disease OA biomedical corpus (rounded 1.2M papers / 8.3M figures)",
            "verification_stage": "Multi-model verified (234 corrected/flagged/retracted)",
            "demonstrated_claim_impact": "Verified duplication events. The count of distinct affected papers is unknown.",
            "intent_evidence": "Unknown",
            "estimate_type": "dupe_density_yield",
            "ci_method": "omitted_dupe_level_and_rounded_n",
            "source": "DUPED (@melissa / rtrd.dev, Snapshot 2027-01-01)",
            "domain": "OA biomedical corpus (1.20M papers, 8.3M figures)",
            "denominator_note": "3,677 verified image dupes (3,649 within-paper + 28 cross-paper) across 1.2M papers / 8.3M figures",
            "metric": "Verified image dupes across 1.20M papers / 8.3M figures (3,677 dupes)",
            "stats": wilson_score_ci(3677, 1200000, include_ci=False),
            "primary_url": "https://rtrd.dev/duped/",
            "snapshot_date": "2027-01-01",
        },
        {
            "id": "strangemodels_full_index",
            "source_id": "strangemodels",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "paper",
            "denominator_scope": "OA biomedical/cancer inventory (942,606 articles / 4.68M figures)",
            "verification_stage": "OpenCV/SIFT + multi-LLM verified (author warns not misconduct prevalence)",
            "demonstrated_claim_impact": "Cross-paper image reuse listed in index",
            "intent_evidence": "Unknown (author explicitly warns against inferring misconduct rate)",
            "estimate_type": "platform_detection_yield",
            "ci_method": "omitted_author_non_prevalence_disclaimer",
            "source": "strangemodels (strangemodels.com/index/, Dec 2026)",
            "domain": "OA cancer/biomedical literature (subsumes earlier 866/99k subset)",
            "denominator_note": "942,606 articles (4,684,380 figures); author states: 'Dividing listed papers by the inventory size would not measure the frequency of misconduct'",
            "metric": "Listed cross-paper image-reuse papers (2,672/942,606)",
            "stats": wilson_score_ci(2672, 942606, include_ci=False),
            "primary_url": "https://strangemodels.com/index/methods.html",
            "snapshot_date": "2026-12-27",
        },
        {
            "id": "park_byrne_labbe_gene",
            "source_id": "park_byrne_labbe_seek_blastn_2022",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "paper",
            "denominator_scope": "Journal-wide cohort: Gene (all screened human gene papers)",
            "verification_stage": "NCBI BLAST + manual molecular-biology review",
            "demonstrated_claim_impact": "Wrongly identified nucleotide sequence reagent",
            "intent_evidence": "Unknown (reagent-reporting error)",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Park, Byrne & Labbe (2022, Life Sci Alliance, Gene)",
            "domain": "Human gene papers in Gene (journal-wide cohort)",
            "denominator_note": "7,399 screened papers in Gene (128 confirmed)",
            "metric": "Papers with wrongly identified nucleotide reagent in Gene (128/7,399)",
            "stats": wilson_score_ci(128, 7399, include_ci=True),
            "primary_url": "https://doi.org/10.26508/lsa.202101203",
            "snapshot_date": "2022-01-13",
        },
        {
            "id": "park_byrne_labbe_oncreports",
            "source_id": "park_byrne_labbe_seek_blastn_2022",
            "error_class": "Images, Reagents & AI Disclosure",
            "unit_of_analysis": "paper",
            "denominator_scope": "Journal-wide cohort: Oncology Reports (8.3%-12.6%/yr)",
            "verification_stage": "NCBI BLAST + manual molecular-biology review",
            "demonstrated_claim_impact": "Wrongly identified nucleotide sequence reagent",
            "intent_evidence": "Unknown (reagent-reporting error)",
            "estimate_type": "observed_proportion",
            "ci_method": "wilson_score_sampling_only",
            "source": "Park, Byrne & Labbe (2022, Life Sci Alliance, Oncology Reports)",
            "domain": "Human gene papers in Oncology Reports (journal-wide cohort)",
            "denominator_note": "3,778 screened papers in Oncology Reports (436 confirmed; 8.3%-12.6%/yr)",
            "metric": "Papers with wrongly identified nucleotide reagent in Onc. Rep. (436/3,778)",
            "stats": wilson_score_ci(436, 3778, include_ci=True),
            "primary_url": "https://doi.org/10.26508/lsa.202101203",
            "snapshot_date": "2022-01-13",
        },
        {
            "id": "imagetwin_genai_2026",
            "source_id": "imagetwin_genai_2026",
            "error_class": "AI Use & Disclosure (Not Error/Fraud)",
            "unit_of_analysis": "paper",
            "denominator_scope": "PMC OA papers Aug-Nov 2026 (vendor white paper; sensitivity unevaluated)",
            "verification_stage": "Vendor detector (0 FPs on 101,592 pre-AI control figures from 24,872 papers)",
            "demonstrated_claim_impact": "AI-generated or AI-edited figure present (~5.02% without disclosure; NOT an error rate)",
            "intent_evidence": "Not applicable (AI use is not misconduct)",
            "estimate_type": "observed_detector_yield",
            "ci_method": "wilson_score_sampling_only",
            "source": "ImageTwin White Paper (Dec 3, 2026)",
            "domain": "PMC OA papers published Aug-Nov 2026 (29,395 flagged figures)",
            "denominator_note": "268,157 PMC papers; 16,023 (5.98%) had >=1 AI-generated/edited figure (~84% lacked disclosure -> ~5.02% undisclosed)",
            "metric": "Papers with AI-generated or AI-edited figures (16,023/268,157; ~5.02% undisclosed)",
            "stats": wilson_score_ci(16023, 268157, include_ci=True),
            "primary_url": "https://imagetwin.ai/posts/ai-images-in-scientific-papers-white-paper/",
            "snapshot_date": "2026-12-03",
        },
        # --- 5. Seeded Synthetic Data (PRNG) & Administrative Retractions ---
        {
            "id": "blacklight_overall_bound",
            "source_id": "blacklight_science",
            "error_class": "PRNG Scans & Administrative Retractions",
            "unit_of_analysis": "paper",
            "denominator_scope": "Accessible source-data deposits (>1,000,000 papers; exact N unpublished)",
            "verification_stage": "Automated seed match (Ricardo Pinho 30-paper check: 22/30 clean replay, 6/30 Tier 3)",
            "demonstrated_claim_impact": "Data matched known PRNG seed (168 in Nature Comms, ~0.45% reported; 20 Nature)",
            "intent_evidence": "Unknown (mix of fabrication & placeholder code)",
            "estimate_type": "upper_bound_yield",
            "ci_method": "omitted_approximate_denominator",
            "source": "Blacklight Science (@BlacklightSci, Dec 2026)",
            "domain": "Papers with accessible source-data deposits (>1M)",
            "denominator_note": "500 unique paper DOIs across >1,000,000 papers (<0.05%); ~0.45% reported in Nature Comms (true N unpublished, no CI)",
            "metric": "Unique paper DOIs matching PRNG output (500 / >1,000,000)",
            "stats": wilson_score_ci(500, 1000000, include_ci=False),
            "primary_url": "https://blacklight.science/posts/papers-report-rng-data/",
            "snapshot_date": "2026-12-10",
        },
        {
            "id": "observatory_prng_screen",
            "source_id": "metascience_observatory",
            "error_class": "PRNG Scans & Administrative Retractions",
            "unit_of_analysis": "paper",
            "denominator_scope": "Broad PMC OA corpus (9.49M screened; only extractable numeric data testable)",
            "verification_stage": "564 live published (48 human-reviewed; 606 passed AI screening)",
            "demonstrated_claim_impact": "Data matched known PRNG seed (sensitivity to untested seeds = 0%)",
            "intent_evidence": "Unknown",
            "estimate_type": "platform_detection_yield",
            "ci_method": "omitted_near_census_narrow_detector",
            "source": "Metascience Observatory PRNG Screen (Snapshot 2027-01-01)",
            "domain": "PubMed Central OA corpus (tables, supplements, PDF vectors)",
            "denominator_note": "9,486,407 PMC articles screened (564 live published = 0.0059%; 606 AI-screened = 0.0064%; 48 reviewed)",
            "metric": "Live published PRNG matches across PMC OA (564/9,486,407)",
            "stats": wilson_score_ci(564, 9486407, include_ci=False),
            "primary_url": "https://metascienceobservatory.org/scaling-forensic-metascience/findings",
            "snapshot_date": "2027-01-01",
        },
        {
            "id": "crossref_retractions_2025",
            "source_id": "retraction_watch_crossref",
            "error_class": "PRNG Scans & Administrative Retractions",
            "unit_of_analysis": "annual_flow_ratio",
            "denominator_scope": "2025 retraction notices divided by 2025 new articles (different cohorts)",
            "verification_stage": "Formal publisher retraction notices",
            "demonstrated_claim_impact": "Formal retraction (not all retractions are fatal scientific errors)",
            "intent_evidence": "Mixed (error, duplication, misconduct, peer-review manipulation)",
            "estimate_type": "administrative_flow_ratio",
            "ci_method": "omitted_flow_ratio_different_cohorts",
            "source": "Retraction Watch / Crossref (2025 Annual Flow Ratio)",
            "domain": "Global scholarly journal articles indexed in Crossref (2025)",
            "denominator_note": "6,041 Retraction Watch retractions dated 2025 vs 6,719,628 Crossref journal articles published in 2025 (most retractions concern older papers; total RW retractions = 69,635; 2023 = 13,377, 2024 = 6,521, 2025 = 6,041)",
            "metric": "Annual retraction flow ratio (~1 in 1,100; 6,041 / 6,719,628)",
            "stats": wilson_score_ci(6041, 6719628, include_ci=False),
            "primary_url": "https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv",
            "snapshot_date": "2027-01-01",
        },
    ]
    return entries


def build_evidence_map_by_class() -> list[dict[str, str]]:
    """
    Replaces the v3 severity matrix with 3 independent dimensions per class:
    observed anomaly, verification stage, and demonstrated claim impact.
    """
    return [
        {
            "error_class": "1. Statistical, Arithmetic & Text Checks",
            "observed_range": "7.5% (PublicPaper items) to 12.9% (statcheck p=0.05 flips) to 49.6% (statcheck any) / 50.7% (GRIM testable) / 68.5% (PublicPaper 257-paper subset)",
            "verification_stage": "Deterministic R/Python recomputation (statcheck, GRIM); multi-model consensus (PublicPaper); AI flags + 30/30 spot-check (Simmons); AI deep-recomp subset (Handmer 433/659)",
            "demonstrated_claim_impact": "Mostly reporting/arithmetic mismatches; main-conclusion impact is generally unknown except in individual follow-ups",
        },
        {
            "error_class": "2. Clinical Trials (Published vs Pre-Pub Submitted)",
            "observed_range": "1.64% (Carlisle 2017 published baseline anomaly) vs 8.17% (Carlisle 2021 all 526 submitted) / 26.1% (Carlisle 2021 153 raw-IPD submitted)",
            "verification_stage": "Statistical screening (Carlisle 2017) vs direct editorial inspection of raw patient spreadsheets before publication (Carlisle 2021)",
            "demonstrated_claim_impact": "Carlisle classified 40/153 submissions with patient records (26.1%) and 3/373 without (0.8%) as unreliable. Selection differences prevent isolating the effect of data access.",
        },
        {
            "error_class": "3. Source Data, Spreadsheets & Multi-Modal Scans",
            "observed_range": "0.225% (Audit Science novel high/crit papers) to 0.63% (Observatory copy-paste ~8% screened) to 3.65% serious / 13.85% any (Science Audit 37.6k random data-file sample)",
            "verification_stage": "Automated Rust/AI pipelines (Audit Science, Observatory), dual-AI reproduction (Science Audit), dual blind AI referees + author replies (rpinho/science)",
            "demonstrated_claim_impact": "Ranges from minor table/formula discrepancies to serious source-data mismatches; open data makes papers checkable",
        },
        {
            "error_class": "4. Image Duplication & Bio Reagents",
            "observed_range": "0.28% (strangemodels 942.6k) / 0.31% (DUPED 3,677 dupes / 1.2M) / ~0.59% (Acuna) to 2.68% Cat II+III & 3.79% any (Bik 2016) to 1.73% Gene & 11.54% Onc Rep (Park/Byrne/Labbe)",
            "verification_stage": "Human visual consensus (Bik), BLAST + manual review (Park/Byrne/Labbe), CV + LLM pipelines (DUPED, strangemodels, Handmer ~9% reviewed)",
            "demonstrated_claim_impact": "Demonstrates duplicated figures or misidentified nucleotide reagents; intent is rarely established from the anomaly alone",
        },
        {
            "error_class": "5. AI Use & Disclosure (Separate from Error/Fraud)",
            "observed_range": "5.98% of 268,157 PMC papers had >=1 AI-generated or AI-edited figure (~5.02% without identified disclosure; ImageTwin Dec 2026)",
            "verification_stage": "Vendor white paper (0 FPs on 101,592 pre-AI control figures from 24,872 papers; sensitivity unevaluated)",
            "demonstrated_claim_impact": "Measures AI tool adoption and disclosure compliance, not scientific error or fabrication",
        },
        {
            "error_class": "6. Seeded Synthetic Data (PRNG) & Administrative Retractions",
            "observed_range": "0.0059% (Observatory 564/9.49M PMC) / <0.05% (Blacklight 500/>1M) / 0.090% (Retraction Watch / Crossref 2025 retraction flow ratio: 6,041/6.72M)",
            "verification_stage": "Deterministic seed replay (PRNG) and formal publisher retraction notices (Crossref/Retraction Watch)",
            "demonstrated_claim_impact": "Narrow PRNG checks only catch specific seeds in accessible files; retraction flow ratio tracks formal editorial actions across older cohorts",
        },
    ]


def run_self_checks(
    summary: dict[str, Any], ledger_counts: dict[str, Any]
) -> None:
    """Automated court guardrails preventing v3 regressions."""
    estimates = summary["systematic_prevalence_estimates"]

    # 1. Exactly 1 row for rpinho_science
    rpinho_rows = [e for e in estimates if e["source_id"] == "rpinho_science"]
    assert len(rpinho_rows) == 1, f"Expected 1 rpinho_science row, got {len(rpinho_rows)}"

    # 2. Every numeric_denominator source_id in detectives_ledger.json is covered
    covered_ids = {e["source_id"] for e in estimates}
    expected_ids = set(ledger_counts["numeric_denominator_source_ids"])
    assert covered_ids == expected_ids, (
        f"Source mismatch: missing={expected_ids - covered_ids}, extra={covered_ids - expected_ids}"
    )

    # 3. Omitted CI methods must have null CI bounds
    for e in estimates:
        if e["ci_method"].startswith("omitted_"):
            assert e["stats"]["ci_lo_pct"] is None and e["stats"]["ci_hi_pct"] is None, (
                f"Invalid CI present on {e['id']} ({e['ci_method']})"
            )

    # 4. Forbidden v3 phrases must never appear in serialized JSON
    raw_json = json.dumps(summary)
    for banned in ("exact Wilson", ">99% clean", "96-99%", "96\u201399%", "bik_2016_deliberate", "\u2014"):
        assert banned not in raw_json, f"Forbidden phrase found in summary JSON: {banned!r}"


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    ledger_path = out_dir / "detectives_ledger.json"

    ledger_counts = load_ledger_counts(ledger_path)
    live_rpinho = load_rpinho_science_live()
    estimates = build_prevalence_estimates(live_rpinho)
    evidence_map = build_evidence_map_by_class()

    summary: dict[str, Any] = {
        "schema_version": "4.0.0",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "conflict_disclosure": (
            "Compiled by Ricardo Pinho, who operates one of the included audit projects. "
            "None of our own numbers is used in the 3-number summary."
        ),
        "ecosystem_scope": {
            "total_entries": ledger_counts["total_entries"],
            "external_entries": ledger_counts["external_entries"],
            "rpinho_science_entries": ledger_counts["rpinho_science_entries"],
            "section_a_rng_wave": ledger_counts["section_a_count"],
            "section_b_ai_scanners_and_platforms": ledger_counts["section_b_count"],
            "section_c_classic_audits_and_registries": ledger_counts["section_c_count"],
            "section_d_targeted_sleuths_and_bounties": ledger_counts["section_d_count"],
            "numeric_denominator_sources": ledger_counts["numeric_denominator_sources_count"],
            "estimates_in_table": len(estimates),
        },
        "three_number_summary": {
            "headline": "How often do published papers have problems? It depends on what you check.",
            "numbers": [
                {
                    "label": "1 in 1,100 (0.090%)",
                    "what": "Retractions dated 2025 relative to annual new articles",
                    "detail": "Retraction Watch / Crossref 2025: 6,041 retractions vs 6.72M new articles (administrative flow ratio, mostly older papers; not a binomial cohort rate).",
                },
                {
                    "label": "1 in 26 (3.8%)",
                    "what": "Inappropriate image duplication in biomedical papers",
                    "detail": "Bik, Casadevall & Fang 2016: 782/20,621 papers (552/20,621 = 2.68% Cat II+III repositioning/alteration; intent not assumed).",
                },
                {
                    "label": "1 in 2 (49.6%)",
                    "what": "Inconsistent p-values among testable psychology papers",
                    "detail": "Nuijten et al. 2016: 8,273/16,695 testable papers; 1 in 8 (2,150/16,695 = 12.9%) crossed p = 0.05.",
                },
            ],
            "automated_scans_note": (
                "Narrow automated AI scans (2026) typically flag under 1% of what they check. "
                "That is what one metal detector found on the surface, not everything buried on the beach."
            ),
            "caveat": "Different papers and different checks. Do not add or average them. None of them is a global fraud rate.",
        },
        "metal_detector_two_way_bias": {
            "metaphor": (
                "Think of a metal detector on a beach. It finds metal near the surface. "
                "It misses plastic, misses what is buried deep, and some beeps are bottle caps."
            ),
            "could_be_higher": "We can only check accessible data; careful fabrication can look consistent; most tools check one narrow pattern.",
            "could_be_lower": "Some flags are false alarms, benign conventions, or minor typos that do not change the main conclusion.",
            "transparency_paradox": "Journals and authors who share raw data are easier to check; more flags in open data does not mean open journals are worse.",
            "core_rule": "A flag is not fraud, and no flag is not a clean bill of health.",
        },
        "rng_wave_highlights": {
            "combined_unique_prng_papers": 844,
            "blacklight_unique_paper_dois": 500,
            "observatory_pmc_scanned": 9486407,
            "observatory_ai_screened": 606,
            "observatory_live_published": 564,
            "observatory_human_reviewed": 48,
            "observatory_overlap_with_blacklight": 220,
            "observatory_unique_beyond_blacklight": 344,
            "separate_giorcelli_stata_papers": 5,
            "sergei_pond_numpy_share_of_detected_hits": {
                "note": "Share of Blacklight's 500 detected matches by year (not overall prevalence; multiple explanations including AI coding and Python adoption).",
                "2014_2022": "1/57 (1.8%)",
                "2023": "2/27 (7.4%)",
                "2024": "22/56 (39.3%)",
                "2025": "92/140 (65.7%)",
                "2026": "168/220 (76.4%)",
                "matlab_2022_to_2026": "16 -> 29 (+81%)",
            },
        },
        "rpinho_science_live": live_rpinho,
        "supplementary_rpinho_notes": {
            "rct_arithmetic_two_stage": {
                "note": "Not included as a second row in systematic_prevalence_estimates (rpinho/science is strictly 1 row).",
                "checkable_denominator": 15363,
                "scanned_denominator": 31545,
                "flagged_stage1": 4175,
                "validated_stage2": "92/118",
                "projected_rate_pct": 21.19,
                "fixed_frame_scaled_wilson_95_ci_pct": [18.93, 22.96],
                "floor_over_all_scanned_pct": 10.3,
                "primary_evidence_range_pct": "0.46%-0.69% depending on adjudication",
            },
            "blacklight_30_paper_spot_check": {
                "sampled": 30,
                "clean_replays": 22,
                "replays_including_spectral": 24,
                "tier_3_count": 6,
            },
        },
        "systematic_prevalence_estimates": estimates,
        "evidence_map_by_class": evidence_map,
    }

    run_self_checks(summary, ledger_counts)

    out_path = out_dir / "prevalence_summary.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    print(
        f"PASS: Wrote {out_path} ({len(estimates)} estimates across "
        f"{ledger_counts['numeric_denominator_sources_count']} numeric-denominator sources "
        f"/ {ledger_counts['total_entries']} total entries)"
    )
    for e in estimates:
        s = e["stats"]
        ci_txt = (
            f"[{s['ci_lo_pct']:.2f}%-{s['ci_hi_pct']:.2f}%]"
            if s["ci_lo_pct"] is not None
            else f"[CI omitted: {e['ci_method']}]"
        )
        print(f"  [{e['error_class']}] {e['id']}: {s['k']:,}/{s['n']:,} = {s['pct']:.4f}% {ci_txt}")


if __name__ == "__main__":
    main()
