# Agent Instructions for `rpinho/science`

Read this file first before querying, summarizing, or updating this repository.

## Canonical Entry Points

1. **Human-Readable Scorecard & Full Ledger:** [`LEDGER.md`](LEDGER.md)
   - Contains the live pro-science base rate, top scorecard summary, Table 1 (all 34 published audit studies / 33 unique Zenodo DOIs), Table 2 (all 42 all-time author-confirmed corrections (27 peer-reviewed journals + 15 arXiv preprints; 17 Historical Pre-Dec 29 + 25 Dec 29-31 Wave) in plain-English Claim -> Reality format), Table 3 (full paper-level status summary), and Table 4 (all 25 `@rpinho_sci` X launch threads).
2. **Machine-Readable Source of Truth:** [`audit_ledger.json`](audit_ledger.json)
   - Single JSON file containing all aggregate counts, published Zenodo studies, X launch threads, structured author-confirmed corrections, and the full active-wave dual-refereed `Major`/`Fatal` ledger.
3. **Full Row-by-Row Append Log:** [`AUDIT_LEDGER.md`](AUDIT_LEDGER.md)
   - Complete Markdown table of every dual-refereed `Major`/`Fatal` paper (kept in sync with `audit_ledger.json` for automated workers).
4. **MIT-Licensed Open-Source Detectors (18 `$0` Families):** [`rpinho/rstack/tree/main/skills/literature-audit-factory`](https://github.com/rpinho/rstack/tree/main/skills/literature-audit-factory)

## `audit_ledger.json` Schema (Backward-Compatible Contract)

Do NOT rename or break existing top-level keys used by downstream automation (`audit_worker.py`, `telemetry_dashboard.py`):

- `schema_version`, `updated_utc`, `repository`, `concept_doi`, `author`, `detector_suite`
- `error_taxonomy`: list of ERROR (`error.reviews`) severity definitions
- `aggregate_tally`: live counts (`published_studies_in_repo`, `published_audit_studies_total`, `unique_science_audit_zenodo_dois`, `science_audit_x_threads`, `dual_refereed_major_plus_active_ledger_papers`, `dual_refereed_fatal_count`, `dual_refereed_major_count`, `author_confirmed_papers`, `author_status_breakdown`)
- `published_studies`: array of Zenodo-archived studies (`id`, `category`, `title`, `folder`, `entry_doc`, `zenodo_doi`, `x_thread_url`, `corpus_size`, `corpus_unit`, `verified_error_papers`, `severity_summary`, `status`)
- `confirmed_author_corrections`: array of written author-confirmed cases (`rank`, `doi`, `pmcid`, `journal`, `year`, `severity`, `claim`, `reality`, `author_response`, `author_status: "confirmed"`)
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
4. **Zero Em Dashes:** Do not use em dashes (`--` or Unicode em dash) in public prose or ledger entries; use colons, parentheses, or commas instead.
