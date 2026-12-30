## Round 2 CLEAN_ROOM re-audit

| # | Check | Result | Finding |
|---|---|---|---|
| 1 | Former BR-01 withdrawal | PASS | Correctly withdrawn. Text/Table 2 mismatch and five-dataset median-p imputation confirmed. |
| 2 | BR-01–03 significance claims | FAIL | False-significance labels removed and both Table 3 corroborations confirmed. However, BR-01 still explicitly asserts that χ² brackets represent model parameter counts (`verified_findings.json:9`). |
| 3 | BR-06 iron CI | PASS | Negative textual CI correctly distinguished from Table 7’s 0.68–0.98. |
| 4 | BR-10 denominator | PASS | Correctly identifies 100-per-arm counts under n=91 headers. |
| 5 | BR-12–13 GRIM qualifications | PASS | Independently confirmed rounding n≥286, truncation n≥251, both MMSE arms, and conditional BDI incompatibility. |
| 6 | Live PubPeer verification | FAIL | All 13 records match the saved API summaries, including six comments for BR-12. However, HTTP 200 and raw responses are not preserved, and BR-12’s six-comment narrative remains hardcoded (`04_build_verified_bundle.py:195`). |
| 7 | Clinical conclusion survival | PASS | All 13 cases explicitly contain `conclusion_survives: true`. |

**5/7 passed.** All 13 source XML hashes independently matched. Items 2 and 6 require revision.

**VERDICT: REVISE**