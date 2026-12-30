# Referee report: cancer disease audit, CANCER-01 to CANCER-12

**Method.** I parsed each `raw_sources/{PMCID}.xml` directly, read the full tables with footnotes and captions, and recomputed all the arithmetic. I also looked for benign explanations: hidden minus signs or superscripts, nested or overlapping categories, missing data and one-sided tests.

**Result.** All 12 findings contain a genuine error in the source XML, and none is a false positive. Before release, one needs a level downgrade (CANCER-02) and two contain sub-claims that must be corrected (CANCER-04 and CANCER-10).

## Verification table

"DOI/PMCID" means both match the article's own metadata (DOI compared ignoring case). "Quote" means the reported values appear in the XML at the stated location.

| ID | DOI/PMCID | Quote | Independent arithmetic | Benign explanation checked | Claimed level | Referee level | Decision |
|---|---|---|---|---|---|---|---|
| CANCER-01 | ✓ PMC11404760 | ✓ | 94 is outside [84, 89]; 0.12 is outside [0.14, 1.13]; 59 is outside [66, 76]; 11/62 = 17.7%, not 12% | None. A one-sided test cannot put an estimate outside its own CI. | 2 | **2** | Accept |
| CANCER-02 | ✓ PMC13099413 | ✓ | +0.04 is outside [2.3, 2.4]; recomputed CI is −2.30 to 2.38 | **Partial.** Table 2 prints the correct CI, (−2.3, 2.4). | 2 | **1** | Accept, **downgrade** |
| CANCER-03 | ✓ PMC11333283 | ✓ | 38/135 = 28.1%, not 280% | None. The raw cell is plain `38 (280)`, with no superscript. | 1 | **1** | Accept |
| CANCER-04 | ✓ PMC11405286 | ✓ | 1,703/4,141 = 41.1%, not 20% | **Partial.** Colorectal appears to be nested in "Other", so the +1,002 figure fails. | 1 | **1** | Accept, **correct the proof** |
| CANCER-05 | ✓ PMC12834270 | ✓ | 3.51 is above the upper bound of 3.35 | None. Model 1 gives 3.51 (2.30 to 5.35), whose geometric midpoint is 3.51. | 1 | **1** | Accept |
| CANCER-06 | ✓ PMC13781445 | ✓ | 1.480 is above the upper bound of 1.326 | None. An upper bound of 2.326 reproduces the printed P = .089. | 1 | **1** | Accept |
| CANCER-07 | ✓ PMC12058371 | ✓ | 609 + 285 = 894 (n = 893); 349 + 162 = 511 (n = 508); ypN 686 + 208 = 894 | None in the footnote. Missing data could only lower the sums. | 1 | **1** | Accept |
| CANCER-08 | ✓ PMC11191044 | ✓ | 110/252 = 43.7%, not 34.5%; percentages sum to 90.9% | None. Counts sum to exactly 252. | 1 | **1** | Accept |
| CANCER-09 | ✓ PMC12981536 | ✓ | 630/1,610 = 39.1%, not 30.1%; percentages sum to 91.0% | None. Male counts across subtypes (630 + 65 + 73 + 112) equal the overall 880. | 1 | **1** | Accept |
| CANCER-10 | ✓ PMC13190242 | ✓ | 236/1,031 = 22.9%, not 6%; percentages sum to 84% | **Partial.** The +7 count excess may be overlap. | 1 | **1** | Accept, **soften one sub-claim** |
| CANCER-11 | ✓ PMC12136030 | ✓ | 123 + 342 + 277 = 742 (n = 692); 606/1,042 = 58.2%, not 38.2% | None. 227/692 = 32.8% and 55 + 227 = 282, so 277 should be 227. | 1 | **1** | Accept |
| CANCER-12 | ✓ PMC13557492 | ✓ | 142 + 40 = 182 (n = 168); 40/168 = 23.8%, not 15.5% | None. 26/168 = 15.5%, and 27 + 26 = 53 matches Tables A1, A3 and A4. | 1 | **1** | Accept |

## Required changes

**1. CANCER-02: downgrade from Level 2 to Level 1.**
- The finding does not mention that Table 2 of the same paper prints the interval correctly as (−2.3, 2.4), with P = 0.500.
- The sentence itself says the PPV "was similar in both strategies".
- This is a dropped minus sign in one line of text, and no inference was affected. "Flips Null CI to Positive" overstates it, so the Table 2 value must be disclosed.

**2. CANCER-04: the headline error stands, but the "+1,002 phantom patients" proof does not.**
- The finding assumes the 10 cancer rows are mutually exclusive. The validation column suggests otherwise: its rows sum to 1,486 against n = 1,426. The excess of 60 is exactly the colorectal count.
- With colorectal nested in "Other", validation sums to 1,426 exactly.
- The same reading of the discovery cohort gives "Other" = 817, or 19.7%, which matches the printed 20%. The finding's proposed 701 (16.9%) does not.
- The likely correct value is therefore **817**, and the excess is **+886**, not +1,002. This nesting is my inference from the numbers; the footnote does not state it.
- Remove "mutually exclusive", "+1,002", "124.2%" and "701 (16.9%)", including from the `error_category` field.

**3. CANCER-10: the percentage error stands, but "Category Count Exceeds N" is not proven.**
- The excess of 7 equals the biclonal count of 7. The other four rows sum to exactly 1,031.
- Biclonal patients may therefore also be counted under IgA or IgG. The table does not say, and the validation 1 and 3 columns do sum to n without overlap.
- Report the excess as an unexplained inconsistency, or drop it.

## Minor objections

- **CANCER-01, missed error:** there is a fourth impossible interval. The 70-month overall survival is given as 92% (95% CI, 82 to 89) in both the Abstract and the Results. "3x" should be "4 distinct intervals".
- **CANCER-01, terminology:** the 94% is freedom from progression (the paper's TTP endpoint), not "progression-free survival", which the paper defines separately to include death.
- **CANCER-01, level:** Level 2 holds because the errors affect several time-to-event results, including Abstract headline figures. The primary endpoint (uMRD, 56/90 = 62%) is unaffected, so it should not be described as a primary-endpoint error.
- **CANCER-01, table detail:** the 11 (12%) cell is in the Consolidation column, which the finding should name. 11/90 = 12.2% suggests the wrong denominator was used.
- **CANCER-07, extra support:** Table 2 gives 955 men and 446 women, which sums to the correct 1,401. Table 1 gives 958 and 447, an excess of 4 that matches the finding (+1 and +3).
- **CANCER-12, caveat:** Table A1 also lists one patient of unknown age, so the corrected count of 26 could be off by one. The error itself is unaffected.
- **The `exact_quote` fields are not strictly verbatim.** Several join table cells with added labels, "=" and "%" signs, and CANCER-06 uses a hyphen where the XML has an en dash. The values are exact, but the field should be described as "values as printed".

## Not verified

I did not check citation counts, PubPeer counts or Crossref update status, which need outside sources. The XML files contain no correction or erratum notices, but they may predate one.

## Final assessment

- **Level 0:** none
- **Level 1:** CANCER-02 to CANCER-12 (11 findings)
- **Level 2:** CANCER-01
- **Level 3:** none

The acceptance covers the core error in each finding. The current text of CANCER-02, CANCER-04 and CANCER-10 should not be published until the required changes are made.

VERDICT: ACCEPT
