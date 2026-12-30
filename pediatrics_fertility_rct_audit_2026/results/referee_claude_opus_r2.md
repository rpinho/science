# Round 2 referee report: pediatrics_fertility_rct_audit_2026

**Bottom line:** all 10 Round 1 fixes are in place, and `reproduce_all.py` exits 0 with matching numbers. I found no blocking issues; six optional notes are at the end.

**How I checked**
- I recomputed the numbers from the raw XML with a separate script that imports none of the repo's code.
- I checked the quoted claims against the article text.
- I did not read the other referee's reports.
- I did not re-query retraction or PubPeer status. That rests on the archived checks dated 2026-12-30 UTC.

## Reproduction

| Check | Result |
|---|---|
| `../.venv/bin/python3 code/reproduce_all.py` | **Exit 1**: that shared environment has no `lxml` |
| Same script in a fresh Python 3.12.13 environment from `code/requirements.txt` | **Exit 0**: "10 papers", 6 Level-3 rows and 9 Level-2 rows |
| `verified_findings.json` before and after | Byte-identical, SHA-256 `eb4a7524…aafd15`, matching `validation.json` |
| `code/validate.py` | **Exit 0**, with no other results file changed |

The failure comes from the shared environment, not the package. The README's own install steps work.

## Round 1 fixes

| # | Fix | Status | Evidence |
|---|---|---|---|
| 1 | Reject PMC12217873 | **Done** | It is absent from the findings and logged in `rejected_candidates.json`. Z = −2.123 gives p = 0.0338; the t test on the means gives 0.666. |
| 2 | Move three papers to Level 2 | **Done** | PMC9631462, PMC11183281 and PMC13032453 are Level 2 only, with no significance change claimed. |
| 3 | Cite the table intervals | **Done** | Table I gives 1.197 to 1.773. Table 3 repeats 2.18 to 2.40. The "218" misprint is also confirmed. |
| 4 | Rewrite PMC11069207 | **Done** | The text is built on 226 > 130 and 210 > 128. It discloses 226/256 vs 210/260 and says reversal is unresolved. |
| 5 | Rewrite PMC12667153 | **Done** | It adds the Hb row, both SD conflicts and the results that remain significant. |
| 6 | Extend PMC10710382 | **Done** | It adds the Table 4 contradiction, states that the three rows share one 2×2 table, and words the halved-count pattern neutrally. |
| 7 | Add likely explanations | **Done** | All three are present and hedged. |
| 8 | Update totals | **Done** | 10 papers: 3 at Level 3 and 7 at Level 2. 15 rows: 6 and 9. |
| 9 | Add the Z versus t screen | **Done** | All 71 mean comparisons were checked. The respiratory row went to method review, and PT was kept because its footnote names an independent t test. |
| 10 | Remove em dashes | **Done** | There are none in the README, code, or findings, rejection and validation files. |

## Independent recomputation

Every value below matches the README.

| Paper | Result |
|---|---|
| PMC10710382 | 2/32 vs 6/32: χ² = 2.2857, Pearson p = 0.1306, Fisher p = 0.2565. The printed χ² of 2.143 implies p = 0.1432, not 0.0485. |
| PMC11069207 | Lowest mother-level p is 0.1059 in the printed arm order and 0.0956 with the arms exchanged. 226/256 vs 210/260 gives χ² = 5.5565, p = 0.0184. |
| PMC12667153, Hb change | p = 0.1371; lowest under rounding 0.0629 |
| PMC12667153, RBC change | p = 0.4440; lowest under rounding 0.1246 |
| PMC12667153, primary HCT change | p = 0.0018; highest under rounding 0.0040 |
| PMC12667153, impossible SDs | Sharp-arm RBC change: at most 0.290, printed 0.87. Blunt-arm HCT change: at most 1.412, printed 1.51. |
| PMC12667153, PT and INR | Highest p under rounding: 0.0227 and 0.0312 |
| PMC13663280 | 5/59 vs 9/59: χ² = 1.297, p = 0.255. Combined abscess outcome: p = 0.014. |
| PMC12487245 | RR 4.727 [1.078, 20.736], Fisher p = 0.036. Live births: p = 0.0686 with 39 events, 0.0940 with 38. |
| PMC11849827 | Crude OR 0.103, or 0.095 using the denominator implied by the percentage |
| PMC12440452 | Implied lower limit 0.178 |

## Scope and tone
- **Level 3 set:** it contains exactly PMC10710382, PMC11069207 and PMC12667153, each limited to what the arithmetic supports.
- **Limits disclosed:** the README says the audit cannot establish a reversal of clinical benefit, infer misconduct or estimate error prevalence.
- **Language:** neutral throughout. "Misconduct" appears once, in that disclaimer. The old `IMPOSSIBLE_COUNT_ARITHMETIC` label is now `COUNT_EXCEEDS_DENOMINATOR`.
- **Links:** every relative link in the README resolves.

## Optional notes, not blocking
1. **Referee transcripts:** the two `referee_codex_astra` files contain local machine paths or an email address (26 and 42 matching lines). Exclude or scrub them before any public release.
2. **Summary card:** it labels 0.049 as "Printed", but the paper prints 0.0485. Use the exact value.
3. **Primary HCT:** where the README says this result remains significant, it could repeat that the blunt-arm SD behind it is itself infeasible. Both facts are already disclosed separately.
4. **PMC12667153 wording:** the review note calls the overall clinical conclusion "unresolved", while the README says the audit "does not overturn" it. Use one phrasing.
5. **AI disclosure:** it mentions two blind reviews. Add that Round 2 was a non-blind check of the fixes.
6. **Shared environment:** install `lxml` there if others will run the package from it.

VERDICT: ACCEPT
