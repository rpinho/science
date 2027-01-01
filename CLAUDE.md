# Claude Instructions for `rpinho/science`

Read this file first before querying, summarizing, or updating this repository. (Mirrors [`AGENTS.md`](AGENTS.md).)

## Canonical entry points

[The Global Science Audit (2026-2027)](https://rpinho.github.io/science/) | [Prevalence meta-audit](prevalence_meta_audit/) | [Zenodo v1.0](https://doi.org/10.5281/zenodo.25867554) | [Anonymous Dropbox](https://rpinho.github.io/science/#tips)

- [`audit_ledger.json`](audit_ledger.json) supplies the audit counts as of `2027-01-01T14:06:15Z`. Use the arrays and `aggregate_tally` together. The index has **34 studies / 33 unique Zenodo DOIs** (27 local and 7 companion studies). Two Pyramid v2 studies share one DOI.
- [`prevalence_meta_audit/`](prevalence_meta_audit/) adds a separate [v1.0 archive](https://doi.org/10.5281/zenodo.25867554), bringing [Table 1](LEDGER.md#table-1-published-audits) to **35 studies / 34 unique version DOIs** (28 local and 7 companion studies). Exclude concept DOIs from both totals.
- [Table 2](LEDGER.md#table-2-author-confirmed-corrections) pairs each claim with the verified change for **55 written author confirmations** (40 peer-reviewed journal papers and 15 arXiv preprints). The 17 historical cases predate Dec 29. The 38 recent cases cover Dec 29 through Jan 1.
- [Table 3](LEDGER.md#table-3-paper-status-and-reply-outcomes) separates **111 substantive replies** all-time (55 confirmed, 49 investigating, 3 benign, 4 disputed) from the [268-paper active ledger](AUDIT_LEDGER.md) (61 Fatal and 207 Major). [Table 4](LEDGER.md#table-4-historical-x-launch-threads) preserves 25 historical `@rpinho_sci` launch threads.
- Use [the prevalence data](prevalence_meta_audit/detectives_ledger.json) for the Oransky-verified 2025 annual ratio of **6,041 retractions / 6,719,628 new articles (0.090%, ~1 in 1,100)**. Most retractions concern older papers.
- The [18 MIT-licensed detector families](https://github.com/rpinho/rstack/tree/main/skills/literature-audit-factory) cost `$0` to run.

## Key Schema Fields (`audit_ledger.json`)

Keep existing keys backward-compatible for `audit_worker.py` and `telemetry_dashboard.py`:
- `aggregate_tally` contains `author_reply_outcomes_all_time` and the separate active `author_status_breakdown`. See [the full schema](AGENTS.md) for all six statuses.
- `published_studies` contains the JSON study index only.
- `confirmed_author_corrections` contains the plain-English `claim`, `reality`, `wave` and `publication_type` for each written confirmation.
- `x_launch_threads` preserves the original titles and root links.
- `verified_major_plus_ledger`: all dual-refereed `Major` / `Fatal` entries (`doi`, `pmcid`, `journal`, `year`, `severity`, `short_finding`, `author_status`)

## ERROR (`error.reviews`) Taxonomy

- **`Not an error`**: No reproducible discrepancy after primary-source verification.
- **`Minor`** (`Erratum`): Reproducible cosmetic or baseline slip leaving findings intact.
- **`Major`** (`Correction / Corrigendum`): Reproducible numerical, statistical, source-data, or code error materially affecting a reported estimate or secondary claim while the headline conclusion survives.
- **`Fatal`** (`Expression of Concern or Retraction`): Reproducible primary-endpoint, source-data, or evaluation-logic error that flips significance or invalidates a headline claim.

## Hard Rules

1. **Claim -> Reality:** Always pair (a) what the paper claimed in plain English with (b) what actually changed once fixed.
2. **Pro-Science Base Rate:** >99% of scanned papers pass cleanly; report reproducible math/code checks only, never author intent or misconduct.
3. **Zero PII / Zero Author Emails:** NEVER store or commit any author email address, phone number, or private header in this repo. Always run `egress-gate scan` before every commit and push.
4. **Zero Em Dashes:** Keep Unicode em dashes and double hyphens out of public prose and ledger entries.
