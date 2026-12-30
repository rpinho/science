All checks are finished, so here is the Round 3 report.

# Round 3 referee report: `longevity_nutrition_rct_audit_2026`

Both blocking items from Round 2 are fixed, and all four requested checks pass. The deliverables did not change while I was reviewing them.

| # | Check | Result |
|---|---|---|
| 1 | Card code and PNG | **Pass** |
| 2 | README and JSON wording | **Pass** |
| 3 | `audit_bundle.zip` | **Pass** |
| 4 | `python3 code/reproduce_all.py` | **Pass**: exit 0, 10 records verified |

## Evidence
- **Card text:** it now reads "1 Resistance training RCT prints transposed smoking cells (column sum 25, n = 16)". In the raw XML, the AE + FE column is 13 + 12 = 25 under an n = 16 header.
- **Card legend:** it now says "Min feasible t-test p after rounding" and "Recomputed two-sided p-value". Running `make_card.py` from the bundle gives a PNG byte-identical to the shipped one.
- **VRS change conflict:** the README and `verified_findings.json` both state at most 0.41 versus at least 0.45. From Table 4, the pooled maximum is (15 × 0.35 + 19 × 0.45) / 34 = 0.406. Table 2 prints 0.5, which means at least 0.45.
- **PMC12271695 wording:** the record now says the count-and-percentage cells "appear transposed relative to the row and column labels". Of the seven tables with these margins, only 13/3 vs 12/3 matches all four arm percentages (Fisher p = 1.0).
- **Bundle:** all 45 files match the current lane files, and the retracted sentence is gone. The verifier exits 0 from a separate directory with a clean environment. It exits 1 when I alter a stored p-value, so it does catch changes.

## Not blocking
- **Card headline:** "4,650 Nutrition, Supplement & Exercise Trials Audited" overstates the scope, and I missed this in earlier rounds. The README says 4,650 *articles* were *screened*, including secondary analyses, and only selected flags got detailed review. I recommend "4,650 Nutrition, Supplement & Exercise RCT Articles Screened" before any public release. The footer's "4,650 PMC open-access RCTs" needs the same change.
- **Mann–Whitney wording:** "17 of 567 compatible integer distributions" should say "distribution *pairs*".
- **Release packaging:** the parent `.gitignore` excludes `results/` files and the zip. Pushing only the tracked files would break the README's links.

As in Round 2, I checked the other eight records only through the script, not by a fresh reading of each paper.

VERDICT: ACCEPT

- **Blocking items fixed:** the card describes the smoking cells correctly, and the README and JSON both include the 0.41 vs 0.45 VRS conflict, which I confirmed against the raw XML.
- **Reproducible:** `reproduce_all.py` exits 0 with 10 records in the lane and from the isolated bundle, and the card regenerates byte for byte.
- **Fix before public release:** change the card's "4,650 … Trials Audited" to "RCT Articles Screened", then rebuild the zip. No statistics or findings need to change.
