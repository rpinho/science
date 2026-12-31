# Claude Instructions for `rpinho/science`

Read this file first before querying, summarizing, or updating this repository. (Mirrors [`AGENTS.md`](AGENTS.md).)

## Start Here: Canonical Files

- **Human-Readable Scorecard & Full Ledger:** [`LEDGER.md`](LEDGER.md) (Top scorecard strip, 34 published audit studies / 33 unique Zenodo DOIs, 42 all-time author-confirmed Claim -> Reality corrections (27 peer-reviewed journals + 15 arXiv preprints), paper-level status summary, and 25 historical `@rpinho_sci` X launch threads).
- **Machine-Readable Database:** [`audit_ledger.json`](audit_ledger.json) (Single source of truth consumed by agents, scripts, and dashboards).
- **Row-by-Row Active-Wave Table:** [`AUDIT_LEDGER.md`](AUDIT_LEDGER.md) (Full 265-paper dual-refereed `Major`/`Fatal` ledger table).
- **MIT-Licensed Open-Source Detectors (18 `$0` Families):** [`rpinho/rstack/tree/main/skills/literature-audit-factory`](https://github.com/rpinho/rstack/tree/main/skills/literature-audit-factory)

## Key Schema Fields (`audit_ledger.json`)

Keep existing keys backward-compatible for `audit_worker.py` and `telemetry_dashboard.py`:
- `aggregate_tally`: top-level metrics and `author_status_breakdown` (`confirmed`, `under_investigation`, `contacted_pending`, `verified_not_yet_contacted`)
- `published_studies`: all 34 published Zenodo-archived science-audit studies (33 unique DOIs)
- `confirmed_author_corrections`: all 42 all-time written author confirmations (17 Historical Pre-Dec 29 + 25 Dec 29-31 Wave) with plain-English `claim` and `reality` fields
- `x_launch_threads`: all 25 historical `@rpinho_sci` science-audit root threads
- `verified_major_plus_ledger`: all dual-refereed `Major` / `Fatal` entries (`doi`, `pmcid`, `journal`, `year`, `severity`, `short_finding`, `author_status`)

## ERROR (`error.reviews`) Taxonomy

- **`Not an error`**: No reproducible discrepancy after primary-source verification.
- **`Minor`** (`Erratum`): Reproducible cosmetic or baseline slip leaving findings intact.
- **`Major`** (`Correction / Corrigendum`): Reproducible numerical, statistical, source-data, or code error materially affecting a reported estimate or secondary claim while the headline conclusion survives.
- **`Fatal`** (`Expression of Concern or Retraction`): Reproducible primary-endpoint, source-data, or evaluation-logic error that flips significance or invalidates a headline claim.

## Hard Rules

1. **Claim -> Reality:** Always pair (a) what the paper claimed in plain English with (b) what actually changed once fixed.
2. **Pro-Science Base Rate:** >99% of scanned papers pass cleanly; report reproducible math/code checks only, never author intent or misconduct.
3. **Zero PII / Zero Author Emails:** NEVER store or commit any author email address, phone number, or private header in this repo. Always run `egress-gate scan` before pushing.
4. **Zero Em Dashes:** Never use em dashes in public prose or ledger files.
