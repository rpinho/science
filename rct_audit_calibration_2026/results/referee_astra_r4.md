# Independent referee report, Round 4

**Verdict: REVISE**

The published counts reproduce. The remaining acceptance issue is the requirement that every numerical card label follow `calibration_summary.json`. In an isolated test, the same card showed two different sample sizes for Test 2.

## Remaining correction

I changed a temporary summary and inspected the text and bar widths produced by `code/render_card.py`.

| Probe | Observed result |
|---|---|
| Set Test 2 to 51 papers and recompute the displayed fractions and intervals | The upper heading and all four bar labels used 51. The lower chart title still read `N = 50` (line 154). |
| Increase the flipped 2×2 class to 11 and total mutations to 51 in both versions, updating the metrics | The subtitle showed 51 mutations. The class label still read `n=10` and overall recall still read `n=50`. All five class sizes are literals (lines 69–77). |

Use `n_sampled` for the lower title, `by_class[key]["n"]` for each class and `n_mutated` for overall recall. The Astra callout also embeds `p=3.52` (line 114), and the legend footnote asserts a sole flagged control and names PMC10553160 (line 163). Supply those details through the summary or omit them from the card. The current embedded PNG agrees with the original data.

## Verified fixes

- **Summary and ledger.** Opus/Astra L3 margins of (1, 0), (0, 1) and (1, 1) each raised `ValueError` after offsetting L0 to preserve each reviewer total. Both actual margins are zero. The two protocol IDs belong to the 50-paper sample. Excluding them gives 11/48. Adding PMC10553160 to the temporary exclusion list changed the result to 10/47.
- **XML coverage.** I verified the sample paths and hashes and independently counted 163 table elements and 2,864 rows across 50 distinct XMLs. Both computed summary fields match.
- **Round 3 card probe.** Retaining PMC12020190 moved sensitivity to 8/50. The bar and label showed 16.0% and 8/50, and the callout showed 8–11/50 and 16%–22%. The headline, legend metrics and displayed interval limits also followed the summary in the rendering tests.
- **ANOVA.** The source methods and table notes support the split in `README.md:19`. PMC7817311 specifies one-way ANOVA and PMC9597160 specifies ANOVA. PMC13184453 allows one-way ANOVA or Kruskal–Wallis. PMC9474493 compares BQT with MIT only, and PMC12535129 Table 2 names two-way ANOVA.
- **Controls and recovery.** All 50 controls had zero new flags in both versions. The sole v2 positive, PMC10553160, has `any_flag=true`, `any_new_flag=false` and `n_new_flags=0`. Strict recovery stayed at 30/50 and 46/50. The pure-RCT and deployed comments are gone.

I regenerated the Test 1 JSON, summary JSON and summary stdout byte for byte in a temporary copy. All altered inputs were confined to that copy.
