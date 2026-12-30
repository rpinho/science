Four of the five fixes pass. Fix 5 passes as worded, but the verifier contradicts the 23/26 figure. I re-ran `05_verify_smoking_guns.py` in place; it passes and the JSON comes out byte-identical.

| # | Fix | Status | Evidence |
|---|---|---|---|
| 1 | PMC13200013 parsed | **Pass** | Table 3 is parsed from the XML and the hash matches. Control is 16/37 and dapagliflozin 7/31, with Fisher p = 0.1217. |
| 2 | Dynamic counts | **Pass** | The 94 comes from unique DOIs, and the level counts (2 and 3) from the itemized lists. The 14 and 80 are gone. |
| 3 | README credits | **Pass** | The NLR ANCOVA and n=16 checks are credited to the referee report, and the verifier claim is narrowed. |
| 4 | Linked PMC count | **Pass** | 1,984 identified minus 2 XML errors gives 1,982 in both README and JSON. |
| 5 | 23/26 wording | **Text passes, JSON conflicts** | The card and README say 23/26, but the JSON field `rows_fitting_n17_and_excluding_n30_within_0p015` says **22**. |

**Why 22 and not 23:** the script uses a flat ±0.015 tolerance on p. Total fat mass (reported p = 0.010, n=30 p = 0.0006) falls within 0.015 of both sizes, so it isn't counted as excluding n=30. Allowing for rounding of the printed values, I get 23 rows that fit only n=17, 2 that fit both (Age, WHR) and 1 that fits neither (LH/FSH). That matches the README, so **23/26 is correct and the script's test is too crude**.

This blocks release because anyone running the published verifier gets 22 for a number headlined on the card.

**Required fix:** in `verify_l2_tirzepatide_dom()`, replace the ±0.015 test with a rounding-interval test:
- Vary each mean and SD by half a unit in its last printed digit.
- Check whether the reported p, ±0.0005, falls in the resulting range.
- Rename the two `0p015` fields, assert 23/2/1, and regenerate the JSON.

No classification, card or README change is needed. Both Level-3 findings stand.

VERDICT: REVISE
