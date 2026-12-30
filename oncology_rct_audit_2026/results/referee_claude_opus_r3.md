# Referee A report, Round 3 sign-off (Claude Opus 5.6): oncology_rct_audit_2026

Date: 2026-12-29. Scope: the four blockers in `results/referee_claude_opus_r2.md`.

Files reviewed (SHA-256 prefix): `README.md` 27d1c009, `results/verified_findings.json` a30473c6, `code/reproduce_all.py` e3c7a4f4.

README and script were edited during this review (from fe42b576 and 76ba99bf). The diff is a reworded title and stricter arm-label checks in the survival table. I reran the script, the table comparison and the altered-input tests on the versions listed here, with the same results. This sign-off covers only these versions.

## Blockers

| Blocker | Status | Evidence |
|---|---|---|
| B1. README CI bounds | **Resolved** | All 8 corrected upper bounds match the JSON. I also compared every count, p-value, OR, CI and filter flag in the 13-row pain table with the JSON and with my own recomputation: 0 mismatches. Both survival rows match too. |
| B2. Level-3 row total | **Resolved** | README, JSON and script all say 9. Recomputed: 7 moderate-to-severe rows + mild pain at rest 6 h + 12-month survival = 9. Five pass the 0.12 filter (4 pain, 1 survival). |
| B3. Posted-results counts; HR conflict | **Resolved** | README reports 391 of 1,101 papers with posted results and 253 with a primary p-value. I queried ClinicalTrials.gov again and got the same counts (1,171 NCT IDs, 1,170 returned). README reports OS HR 0.48 (Results) and 0.63 (Discussion), and both match the XML. |
| B4. Script and scope claims | **Resolved by narrower wording** | The script exits 0 under the project `.venv` and regenerates a byte-identical JSON. The "every reported count" and "zero hardcoded" claims are gone. README and docstring now claim the two Level-3 tables, the NCT01251861 primary fields, and "key" or "core" Level-2 anchors. |

## Altered-input tests for B4

Run in a temporary copy; the unaltered baseline passes.

- **Script fails, as it should (9):** Level-3 pain p-value, 12-month survival count, Level-3 PMID, registry p-value, DHA abstract CI, goserelin arm size, goserelin printed p, NC count 154, AST count 133.
- **Script still passes (4):** registry arm values, AST printed p, NP/NC printed p, a wrong CI in the README.

The four misses are consistent with the narrower wording, which no longer claims those checks. The four-grade AST p-value (0.000085) and the NP/NC Fisher p-value (0.0043) are not computed by the script, but both are in `results/audit_*.json` and I reproduced both.

## Limits of this sign-off

I did not rescan the corpus, rerun the Carlisle simulations, or repeat the Crossref, PubMed and PubPeer checks this round.

## Recommended before release, not blocking

1. **Posted-results counts have no project artifact.** 391 and 253 are typed constants in `reproduce_all.py`, and `audit_ctgov.py` does not output them. Save the query result, or say that the counts come from a referee query.
2. **Quadrature claim has no project artifact.** README says the Carlisle results were "verified by bivariate normal quadrature". I found no such calculation in `code/` or `results/audit_carlisle.json`. A keyword search finds the term only in the other referee's Round 2 report, which I did not read. Archive the calculation or attribute it.
3. **Other typed values.** Integrity flags, Carlisle totals and Level-3/Level-2 totals in `verified_findings.json` are typed in, not derived. One README sentence should say so.
4. **Older audit text.** `audit_2x2_ci.json` still calls the PMC12847656 result a regimen imbalance that crosses a model-screening threshold. README correctly drops that reading, so mark the archived rationale as superseded.
5. **PFS hazard ratio.** The same Results/Discussion conflict affects PFS (0.53 vs 0.59). README mentions only OS.
6. **Portability.** `BASE_DIR` is an absolute local path and SciPy is not listed as a dependency.
7. **Folder name.** Rename `oncology_rct_audit_2026` before any public release, to match the neutral framing.

VERDICT: ACCEPT
