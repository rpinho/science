# Agent Instructions for `rpinho/science`

Read this file first before querying, summarizing, or updating this repository.

## Canonical entry points

[The Global Science Audit (2026-2027)](https://rpinho.github.io/science/) | [Prevalence meta-audit](prevalence_meta_audit/) | [Zenodo v1.0](https://doi.org/10.5281/zenodo.25867554) | [Anonymous Dropbox](https://rpinho.github.io/science/#tips)

- [`audit_ledger.json`](audit_ledger.json) supplies the audit counts as of `2027-01-01T14:06:15Z`. Use the arrays and `aggregate_tally` together. The index has **34 studies / 33 unique Zenodo DOIs** (27 local and 7 companion studies). Two Pyramid v2 studies share one DOI.
- [`prevalence_meta_audit/`](prevalence_meta_audit/) adds a separate [v1.0 archive](https://doi.org/10.5281/zenodo.25867554), bringing [Table 1](LEDGER.md#table-1-published-audits) to **35 studies / 34 unique version DOIs** (28 local and 7 companion studies). Exclude concept DOIs from both totals.
- [Table 2](LEDGER.md#table-2-author-confirmed-corrections) pairs each claim with the verified change for **55 written author confirmations** (40 peer-reviewed journal papers and 15 arXiv preprints). The 17 historical cases predate Dec 29. The 38 recent cases cover Dec 29 through Jan 1.
- [Table 3](LEDGER.md#table-3-paper-status-and-reply-outcomes) separates **111 substantive replies** all-time (55 confirmed, 49 investigating, 3 benign, 4 disputed) from the [268-paper active ledger](AUDIT_LEDGER.md) (61 Fatal and 207 Major). [Table 4](LEDGER.md#table-4-historical-x-launch-threads) preserves 25 historical `@rpinho_sci` launch threads.
- Use [the prevalence data](prevalence_meta_audit/detectives_ledger.json) for the Oransky-verified 2025 annual ratio of **6,041 retractions / 6,719,628 new articles (0.090%, ~1 in 1,100)**. Most retractions concern older papers.
- The [18 MIT-licensed detector families](https://github.com/rpinho/rstack/tree/main/skills/literature-audit-factory) cost `$0` to run.

## `audit_ledger.json` Schema (Backward-Compatible Contract)

Do NOT rename or break existing top-level keys used by downstream automation (`audit_worker.py`, `telemetry_dashboard.py`):

- `schema_version`, `updated_utc`, `repository`, `concept_doi`, `author`, `detector_suite`
- `error_taxonomy`: list of ERROR (`error.reviews`) severity definitions
- `aggregate_tally`: live counts (`published_studies_in_repo`, `published_audit_studies_total`, `unique_science_audit_zenodo_dois`, `science_audit_x_threads`, `dual_refereed_major_plus_active_ledger_papers`, `dual_refereed_fatal_count`, `dual_refereed_major_count`, `author_confirmed_papers`, `author_confirmed_peer_reviewed_journals`, `author_confirmed_arxiv_preprints`, `author_confirmed_breakdown_by_wave`, `author_reply_outcomes_all_time`, `author_status_breakdown`)
- `published_studies`: array of Zenodo-archived studies (`id`, `category`, `title`, `folder`, `entry_doc`, `zenodo_doi`, `x_thread_url`, `corpus_size`, `corpus_unit`, `verified_error_papers`, `severity_summary`, `status`)
- `confirmed_author_corrections`: array of written author-confirmed cases (`rank`, `wave`, `publication_type`, `doi`, `pmcid`, `journal`, `year`, `severity`, `claim`, `reality`, `author_response`, `author_status: "confirmed"`)
- `x_launch_threads`: array of historical `@rpinho_sci` science-audit root threads (`date`, `title`, `url`, `study_id`)
- `verified_major_plus_ledger`: array of dual-refereed `>= Major` findings (`doi`, `pmcid`, `journal`, `year`, `severity`, `short_finding`, `author_status`)

Allowed `author_status` values:
- `confirmed` (written author confirmation of error / correction or code fix initiated)
- `under_investigation` (author replied and is actively checking raw data or code)
- `contacted_pending` (private right-of-reply email sent; awaiting response)
- `explained_benign` (author provided valid explanation showing no error)
- `disputed` (author disputed flagged finding)
- `verified_not_yet_contacted` (dual-refereed; private outreach queued)

## ERROR (`error.reviews`) Severity Taxonomy

- **`Not an error`** (COPE: No action): No reproducible discrepancy after primary-source verification, or explained by an explicit convention/erratum.
- **`Minor`** (COPE: Erratum): Reproducible cosmetic, label, or baseline cell typo leaving quantitative findings and conclusions intact.
- **`Major`** (COPE: Correction / Corrigendum): Reproducible numerical, statistical, source-data, or code error materially affecting a reported estimate, p-value, or secondary claim while the headline conclusion survives on unaffected evidence.
- **`Fatal`** (COPE: Expression of Concern or Retraction): Reproducible error in primary-endpoint, ITT, source-data, or evaluation logic that flips statistical significance or invalidates an abstract-level headline claim.

## Mandatory Editorial & Privacy Rules

1. **Claim -> Reality Rule:** Whenever summarizing an audit finding for humans, never list only raw paper counts or p-values. Always state in plain English (a) what the paper claimed in the real world and (b) what actually changed once the error was fixed.
2. **Pro-Science Framing & Neutrality:** Over 99% of scanned papers pass cleanly. Measure mathematical and code reproducibility against primary sources only. Never allege misconduct or author intent.
3. **Strict Zero-PII / Zero-Author-Email Rule:** NEVER commit or publish author email addresses, personal phone numbers, home addresses, or private correspondence headers anywhere in this repo. Run `egress-gate scan` before every commit and push.
4. **Zero Em Dashes:** Keep Unicode em dashes and double hyphens out of public prose and ledger entries.
