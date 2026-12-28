VERDICT: ACCEPT_WITH_CAVEATS

**Verified as fixed (code, numbers, prose):**
- **National totals:** The HUD State-workbook totals reproduce every figure you listed, and the JSON and REPORT.md agree. `MO-604a` is now in the CoC panel (19 rows), and CoC PIT sums equal the official totals.
- **2021 masking:** PIT outcomes are set to NaN before lags and differences, with consecutive-year checks. My independent rebuild of the reverse-causality sample contains only 2009-2020 and 2024-2025 (N=5,363) and reproduces p=0.890 and p=0.026.
- **Disclosure:** The state (p=0.428), CoC PSH (p=0.890), opposite-signed ES (p=0.026) and veteran-bed (p=0.360 / 0.907) results are all reported.
- **Veteran section:** It is now a "descriptive contrast" carrying all five caveats.
- **RCTs and tone:** Duration, placement and conditional retention are labeled separately. Auditor wording is corrected. There are zero em dashes in the report and code.

**Remaining caveats:**
1. **Red's HIC merger defect is only half fixed.** The CoC regression panel still uses the unharmonized PIT-left-HIC join: its PSH sums are 179,423 (2007) and 406,044 (2025) against the official 188,636 and 408,167. All CoC-level regressions therefore run on understated, merger-distorted bed series, which plausibly biases the headline PSH nulls toward zero. The report does not say so. Harmonize with a merger crosswalk and re-estimate, or disclose it explicitly, before release.
2. **The veteran population decline is uncited and unquantified.** "Non-trivial share" is asserted without a figure or source, which Blue asked for.
3. **Some interpretation labels assert mechanisms the models do not identify.** Examples are "need-based allocation" and the inflow drivers in Section 2.1.3. The executive summary also omits the significant negative ES reverse-causality result, which appears only in the table.
4. **Figure panel D mixes metrics under a "Causal RCT Evidence" title.** It puts duration, placement, retention and the non-randomized Auditor exits on one axis, and the Denver bar has no control.
5. **Wording slips:** "all-time record of 771,480 in 2024 and 745,652 in 2025" (2025 is not a record), plus evaluative adjectives such as "modest", "markedly" and "Gold-Standard".
6. **Provenance is incomplete.** No Denver or HUD 37-month source is archived in `raw_sources/`, and I did not confirm the mislabeled Aubry abstract was corrected.
7. **Verification limits:** RCT and Auditor figures were checked for internal consistency only, not re-verified against the primary sources. I did not rerun the pipeline end to end.

Caveat 1 is the one condition on acceptance; the others are editorial.
