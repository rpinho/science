The remaining Round 3 defect is fixed. `python3 code/report.py` now generates the corrected report instead of undoing the fix.

| Check | Result |
|---|---|
| `python3 code/report.py` | Exits 0. The regenerated `results/audit_report.md` is byte-identical to the file on disk (SHA-256 `7974b4d8…`). |
| U+2014 em dashes in `results/audit_report.md` | 0, and no HTML-entity em dashes either |
| Corrected wording | `Prose prints 138/147 with 25.9% (138/147 would be 93.88%)` appears exactly once, at `results/audit_report.md:72` |
| Old misquote `138/147 (93.88%)` | Gone from both the report and the script |

**Generator fixes:** all three causes named in Round 3 are corrected in `code/report.py`:
- The prose line now uses the corrected wording (line 114).
- The correspondence line uses a colon instead of an em dash.
- Em dashes in paper titles are replaced when the heading is written.

**Source check:** the paper's XML reads `29/151 vs. 138/147, 19.2 vs. 25.9%, p = 0.170`, and its table gives BPD as `38 (25.9)` with p = 0.170. The arithmetic agrees: 138/147 is 93.88%, 38/147 is 25.85%, and the Pearson p from the table counts is about 0.170.

`README.md` also has zero em dashes and the same corrected statement, with the numbers in backticks.

I checked only this defect and did not re-run the other Round 3 checks, which both referees had already passed. I made no edits beyond regenerating the report.

VERDICT: ACCEPT
