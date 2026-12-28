# Blue Defense Brief

**Position:** Defensible as a descriptive audit, but not ready for the Arbiter. Items 1-3 below are material, not cosmetic.

## Strengths
- **Econometrics:** Reported coefficients, SEs, p-values and Ns match the JSON. Entity clustering, the 2021 exclusion and the "not a quasi-experiment" caveat are sound.
- **Veterans:** The arithmetic holds (-55.7%, -50.4% vs +27.9%, 3.52 vs 0.41), and AHAR confirms 32,495 and the 56% decline.
- **RCTs:** Ns sum to 6,037. I matched headline results to PubMed abstracts and Urban's Denver reports ([outcomes](https://www.urban.org/sites/default/files/publication/104501/breaking-the-homelessness-jail-cycle-with-housing-first_1.pdf), [costs](https://www.urban.org/sites/default/files/publication/104499/costs-and-offsets-of-providing-supportive-housing-to-break-the-homelessness-jail-cycle_0.pdf)).
- **Auditor:** Placement, exit and Homekey figures are exact.

## Required before review
1. **Disclose the reverse-causality tests.** The report says its results "demonstrate" reactive endogeneity, but its own unreported tests don't support that:
   - Lagged homelessness → CoC spending: p=0.437
   - Lagged homelessness growth → PSH growth: p=0.587
   - Lagged homelessness growth → ES growth: β=-0.060, p=0.023 (opposite sign)

   Call endogeneity plausible, not demonstrated. These CoC tests also use 2021 counts through the 2023 lag, despite the stated exclusion. Dropping 2023 didn't change the conclusions when I reran them.
2. **Disclose the veteran-bed null.** Dedicated veteran PSH doesn't predict veteran homelessness within CoCs (β=0.013, p=0.360; lagged p=0.907). This bears directly on the claimed mechanism.
3. **Reframe the "natural experiment."**
   - Nothing was exogenously assigned, so use "descriptive contrast."
   - Inflow is never measured, so "capacity exceeding inflow" is unsupported.
   - The ratio's denominator is the outcome. Since 2017, veteran beds grew 13% while the ratio rose 40%.
   - Bed data start in 2017, after most of the decline.
   - The 20-25% demographic decline needs a citation.

## Tightening
4. **State models:** Disclose that the +0.203 model controls for rent, PSH and RRH. It weakens to +0.144 (p=0.092) with vacancy added (2015-24), while lagged spending is +0.234 (p=0.020). The "Naive OLS + Rent" row also controls for spending and vacancy.
5. **Nulls:** Replace "shows zero reduction" with "no detectable association" (lagged ES CI: -0.098 to +0.093). Cut "funding volumes are insufficient"; these models can't show it.
6. **RCT synthesis:**
   - The 46-69% offset range comes from Chez Soi and Denver, not HUD-VASH or Welcome Home.
   - "71% to 86%" mixes time housed, placement and retention among living housed participants.
   - Jail reductions appeared in Denver but not Santa Clara.
   - Denver's 127 fewer shelter visits are per person (-40%).
7. **Auditor wording:** The $24 billion covered "homelessness **and housing**." Replace "resource misallocation": the Auditor calls interim housing "a critical service" and partly attributes its use to scarce permanent housing. Note that placements can count the same person repeatedly.
8. **Provenance:**
   - The archived "Aubry 2016" abstract is the wrong paper (PMID 26369882); the report's PMID 26620289 is correct.
   - Archive the Stergiopoulos, Denver and HUD 37-month sources. I didn't verify the HUD report's ">50%", $1,162 or $878 figures; JPAM gives $1,172 and $880.
   - Remove "Court Reviewed" until the ruling.

**Tone:** Largely non-partisan; item 7 is the main exception.

**Recommendation:** Revise, then submit. The core finding survives: strong individual-level housing effects, with no detectable aggregate association.
