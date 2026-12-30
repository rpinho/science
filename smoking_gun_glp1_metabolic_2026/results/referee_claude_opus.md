# Referee report: four claimed Level-3 smoking guns

**OVERALL VERDICT: REVISE**

| Case | Verdict | Reason |
|---|---|---|
| SG1 PMC8090899 | **ACCEPT_LEVEL_3** | Both abstract p-values fail under every test I ran. |
| SG2 PMC13341338 | **ACCEPT_LEVEL_3**, rewritten | The n mismatch is real, and stronger than claimed. The "randomization failure" claim must go. |
| SG3 PMC11742681 | **ACCEPT_LEVEL_3 for NLR only** | NLR p=0.018 fails. The MDA claim is wrong because ANCOVA can rescue it. |
| SG4 PMC2858197 | **DOWNGRADE_LEVEL_2** | The omission is real, but the paper names the endpoint as primary and prints p=0.282. |

- **Level definition:** the project code doesn't define Level 3. I used "an abstract-level result, or the sample size behind it, is contradicted by the paper's own printed data, with no adequate explanation in the source."
- **Sources:** all five SHA-256 hashes match, and the transcribed values for these cases match the sources. Crossref lists no correction or retraction for any of the four DOIs. I did not check PubPeer.
- **Independence:** I did not read the other referee's report.

## SG1: PMC8090899, ACCEPT_LEVEL_3

| Endpoint (empagliflozin vs dapagliflozin) | Reported p | Fisher | Chi2 | Yates | OR (95% CI) | RR (95% CI) |
|---|---|---|---|---|---|---|
| UTI, 7/155 vs 14/150 | 0.002 | 0.1155 | 0.0967 | 0.1513 | 2.18 (0.85–5.55) | 2.07 (0.86–4.98) |
| Genital infection, 6/155 vs 11/150 | 0.001 | 0.2183 | 0.1876 | 0.2855 | 1.97 (0.71–5.46) | 1.89 (0.72–4.99) |

**Rescue attempts, all failed:**
- Likelihood-ratio, Barnard and Boschloo tests give p ≥ 0.094.
- Table 2's denominators (128/127) and the randomised 171/171 give p ≥ 0.10.
- Reaching the reported p-values would take 23 dapagliflozin events, not 14 or 11.

**Caveats to add:**
- These are secondary safety endpoints, and the paper's conclusion calls both drugs safe.
- "Not significant" does not mean "no difference".
- If no patient had both infections, the pooled outcome (13 vs 25) gives Fisher p=0.037.

**Missed by the audit:**
- Baseline total cholesterol, 164±32.5 vs 142±26.5, is reported as p=0.52. It recomputes to 4×10⁻¹⁰.
- LDL is reported as 0.42 and recomputes to 0.001. HDL is reported as 0.64 and recomputes to 0.008.

## SG2: PMC13341338, ACCEPT_LEVEL_3 after a rewrite

**The n=17 finding holds.** Table 1 has 26 mean±SD rows, tested with Student and Welch and allowing for rounding:
- 23 rows fit n=17 and exclude n=30.
- Age and WHR fit both.
- LH/FSH (reported 0.783) fits neither; I get 0.979 at n=17.

**The means give independent support.** This assumes blood pressure and DXA grams were recorded as whole numbers:

| Table | Means possible at the inferred n | Means possible at the stated n |
|---|---|---|
| Table 1 (BP, DXA) | 8 of 8 at n=17 | 1 of 8 at n=30 |
| Table 2 (BP, DXA) | 22 of 24 at n=16 | 6 of 24 at n=28 |
| Table 2 (DXA only) | 11 of 12 at n=16 | 2 of 12 at n=28 |

- Averaging repeated BP readings could explain the BP rows, but not the DXA rows.
- Most Table 2 change p-values also fit n=16 rather than n=28. For SBP, the reported 0.006 compares with 0.0063 at n=16 and 0.0003 at n=28.
- The problem therefore reaches the efficacy table, which the audit missed.

**Legitimate explanations checked in the XML:**
- **Missing data or a subgroup of 17:** neither is disclosed. The paper reports 60 randomised and 56 completers.
- **Partial missingness:** this is implausible for weight and BMI. Obesity is classified for all 60 (chi2 p=0.067, matching n=30), and weight-loss strata cover all 56.
- **Non-parametric tests:** the Methods allow Mann–Whitney, but it would not reproduce n=17 t-test values across 23 rows.

**What must be removed:**
- **"Severe baseline randomization failure" and Carlisle p=3.9×10⁻⁹.** This assumes n=30, while the main finding says the data came from about 17 per arm. Both cannot be asserted.
  - At n=17 the seven "hidden" imbalances have p of about 0.05 to 0.125, as printed.
  - Naive Stouffer z falls to about 2.6. Even that wrongly treats weight, BMI, waist, VAT and fat mass as independent.
- **"Every single continuous p-value matches n=17."** LH/FSH does not, and the JSON omits that row. The median/IQR rows cannot be tested.
- **"Masking" and "hiding".** These allege intent that the data cannot show.

The weight-loss result itself survives at n=16 (p≈5×10⁻⁹). This is a sample-size discrepancy, not a reversed efficacy result.

## SG3: PMC11742681, ACCEPT_LEVEL_3 for NLR only

**NLR (reported p=0.018) fails:**

| Method | p |
|---|---|
| Table 4 spreads read as SE | 0.89 |
| Table 4 spreads read as SD, Student / Welch | 0.522 / 0.524 |
| Table 3 time×group | 0.51 |
| ANCOVA reconstructed from Tables 3 and 4 | **0.30** (0.25–0.36 with rounding) |

- **ANCOVA does not rescue it.** The Table 3 interaction alone gives the same 0.25–0.36 range, without using Table 4's disputed spreads.
- **Log transformation is unlikely to help.** The Methods allow it. In simulations with an interaction p near 0.51, log-scale ANCOVA reached 0.018 about 1.4% of the time.
- **Wording:** replace "mathematically impossible" with "not reproducible, and incompatible with untransformed ANCOVA."

**Stronger evidence the audit missed:**
- The same Results paragraph says NLR fell significantly, then lists it among markers with "no significant differences".
- The abstract takes MDA, catalase, AST and ALT p-values from the repeated-measures tables. Only NLR comes from the ANCOVA table, where it is significant.

**MDA (reported p<0.001) must be withdrawn:**
- ANCOVA on Table 3's printed values gives p between 4×10⁻⁹ and 1.7×10⁻⁴ at any correlation, so p<0.001 is reachable. Coarse rounding means it is not certain.
- Table 4's control spread of ±0.09 cannot be a change SD, because Table 3 caps that at about 0.013. It is probably a typo for 0.009.
- The abstract cites P=0.02, which matches Table 3, not the disputed p<0.001.

**Catalase** should not be listed as impossible either. It is significant in both tables, and the abstract uses Table 3's 0.004.

**Also missed:** baseline waist, 112.17±7.16 vs 100.2±9.2, is reported as p=0.54 and recomputes to 2×10⁻⁵. BMI is reported as 0.50 and recomputes to 0.008.

## SG4: PMC2858197 / NCT00135330, DOWNGRADE_LEVEL_2

**Confirmed:**
- The registered primary endpoint is ASI-iAUC. The posted ANCOVA for combination vs rosiglitazone gives p=0.282, and I get 0.281 from the LS means.
- The abstract never mentions ASI-iAUC, and the Results text never says the powered comparison was null.

**Why it is not Level 3:**
- The Methods explicitly name the endpoint as primary, and Table 2 prints 0.282. No number is wrong and nothing contradicts the registry result.
- "Null primary endpoint" needs qualifying. It applies to the powered contrast; the other two ASI-iAUC contrasts were significant (0.039 and 0.004), both favouring exenatide alone.
- The clamp analysis had 16–18 per arm against a planned 39, so 0.282 is inconclusive rather than evidence of no effect.

This is selective abstract reporting, which is a standard Level 2 finding.

**Worth adding:**
- The abstract says 1st and 2nd phase secretion were both higher with the combination than with rosiglitazone. Table 2 gives p=0.252 for 1st phase alone; only 2nd phase (0.019) and the combined measure (0.02) support it.
- Clamp counts differ: 17/18/15 in the registry and 16/18/16 in the paper.

## Required before acceptance

1. Move SG4 to Level 2, and change the Level-3 count from 4 to 3.
2. Rewrite SG2 around the n discrepancy, and delete the Carlisle and randomization-failure claims.
3. Limit SG3 to NLR, and withdraw the MDA claim.
4. Write down a definition of each level.
5. Fix `code/05_verify_smoking_guns.py`. It hardcodes the table values and `retracted_or_corrected: False`, so "verified offline" currently means checking typed-in numbers. It should parse the tables from the XML.
6. Remove any wording that implies intent. These data show reporting errors, not misconduct.

I did not change any project files.
