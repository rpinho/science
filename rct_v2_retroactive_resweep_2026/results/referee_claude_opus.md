# Referee report: 0 of 3 survive as Level-3

All three flagged cells are printed exactly as claimed, and all three recompute as inconsistent. None of them overturns its paper's primary conclusion. For paper 1, the main reason is that **the paper's own Figure 2 contradicts Table 2**, which an XML-only scan cannot see.

I parsed the XML with Python's standard library and recomputed everything with scipy. I went outside the XML once, to fetch the publisher's public image of paper 1's Fig 2.

---

## 1. PMC11924782 (BMC Pediatrics, KMC trial): **DOWNGRADE TO LEVEL-2**

**What the XML says**
- The Table 2 "Weight After" row is as claimed: n = 33/33/32, P = 0.006.
- The footnote reads "mean ± Standard Deviation; a ANOVA".
- Methods list one-way ANOVA, Kruskal-Wallis and a Bonferroni post hoc. They mention no ANCOVA, gain-score or repeated-measures model.
- The abstract says weight was "significantly greater in the two experimental groups… (p = 0.006)".

**Recomputation**
- The flagged row gives F(2,95) = 0.742, p = 0.479 (Welch p = 0.436).
- Getting p = 0.006 from these means needs a pooled SD of about 192 g. The printed SDs pool to 518 g.

**Do the other rows match one-way ANOVA? Not all of them.**

| Row | Printed P | Recomputed p | Match |
|---|---|---|---|
| Head, after | 0.076 | 0.072 | Close |
| Chest, after | 0.313 | 0.318 | Yes |
| Height, after | 0.366 | 0.365 | Yes |
| Head, before | 0.186 | 0.185 | Yes |
| Weight, before | 0.159 | 0.177 | Approximate |
| Chest, before | 0.287 | 0.374 | **No** |
| Height, before | 0.145 | 0.657 | **No** |

In Table 1, gestational age (0.56 vs 0.84) and birth weight (0.44 vs 0.70) also fail.

**Benign explanations**
- **SE instead of SD:** fails, since p rises to 0.98.
- **Gain score or ANCOVA:** numerically possible.
  - It gives p = 0.006 if the before/after correlation is about 0.79 (gain) or 0.78 (ANCOVA), which is realistic for infant weights.
  - However, the other three "After" rows track raw ANOVA, not gain scores.
  - With Table 2's means it also supports only KMC vs control. KMC-TA vs control stays at p ≈ 0.5 for correlations of 0.79–0.9.
- **Wrong means in Table 2:** this is what breaks the Level-3 claim. I digitised Fig 2:

| Group | Table 2 after | Fig 2 after | Table 2 before | Fig 2 before |
|---|---|---|---|---|
| KMC | 3199.8 | **≈3123** | 2138.3 | ≈2141 |
| KMC-TA | 3179.3 | ≈3179 | 2312.6 | ≈2312 |
| Control | 3054.9 | **≈2859** | 2240 | ≈2266 |

- Digitising error is about ±2 g, so the 196 g control gap is real.
- With Fig 2's means and Table 2's SDs, raw ANOVA gives **F = 3.53, p = 0.033**.
- With Fig 2's gains, p < 0.05 at every correlation I tested from 0 to 0.9.

**Verdict:** the error is confirmed, but the headline is unresolved rather than overturned. The likelier fault is Table 2's means, not the P value. A Level-3 claim here could be rebutted with the paper's own figure. The defensible claim is: *"Table 2 is incompatible with its P value and with Fig 2; raw data or a correction is needed."*

---

## 2. PMC7840267 (BioMed Res Int, prodom-urokinase): **DOWNGRADE TO LEVEL-2** (strongest of the three)

**What the XML says**
- The Table 3 values are as claimed, and Methods give mean ± SD with one-way ANOVA and chi-squared.
- The arm numerators sum to 82, but the printed Total is 76/154.
- The SAUT→TT arm is 6/14 in the table but 8/19 in the text.

**Recomputation, Stage 2**

| Outcome | Printed | Recomputed |
|---|---|---|
| Pregnancy | χ² = 8.405, P = 0.015 | χ²(8) = 7.848, p = 0.448 (permutation p = 0.460) |
| Time, all patients | F = 39.876, P < 0.0001 | F(8,145) = 1.549, p = 0.145 |
| Time, conceivers only | same | F(8,73) = 0.880, p = 0.537 |
| Cost | F = 129.567, P < 0.0001 | F = 189.8, p ≈ 10⁻⁷² (conclusion holds) |

**Benign explanations**
- **Wrong degrees of freedom:** χ² = 8.405 gives P = 0.015 only at **df = 2**. A 9-arm test has df = 8, where the same statistic gives p = 0.395. None of the 3,025 ways to collapse nine arms into three reproduces 8.405.
- **Using the text's 8/19:** p = 0.417, so no rescue.
- **SE instead of SD:** time to conception becomes p = 0.9995.
- **Unequal variances:** a caveat you must disclose. Welch ANOVA on all patients gives **p = 0.026**. On conceivers, the only patients who can have a time to conception, it gives p = 0.311.
- **Printed Total SD:** 11.20 disagrees with the arms, which imply 10.31.

**The "TT→PAUT is superior to the other treatments" claim**
- **Pregnancy:** this fails on the face of the table. TT→PAUT is 69.2%, below TT→SAUT (75.0%) and PAUT→AIH (70.0%). Every pairwise Fisher test has p ≥ 0.16.
- **Time, conceivers only:** 1 of 8 comparisons reaches p < 0.05, uncorrected.
- **Cost:** all 8 comparisons are significant.

**Is Stage 1 unaffected? Its main conclusion holds, but its statistics are not clean.**
- **Pregnancy:** the printed χ² = 256.075 is wrong. The correct value is **46.77**, p ≈ 7×10⁻¹¹, so the conclusion holds.
- **Time:** the abstract prints PAUT as 2.66 ± 1.44, but Table 2 prints 1.44 ± 2.66. The printed F = 20.411 roughly matches the table version on all patients (21.3). With the abstract's values on conceivers only, p = 0.029 (Welch p = 0.072).
- **Cost:** printed P = 0.717, recomputed 0.950. Both are non-significant.

**Verdict:** two of the three Stage 2 claims in the abstract's Results are unsupported. The abstract's Conclusion ("can effectively treat") rests on Stage 1 pregnancy (69% vs 29% vs 23%), which survives. Call it a *"Level-2 error affecting an abstract-reported secondary result"*. It reaches Level-3 only if your rubric counts any abstract claim as a headline.

---

## 3. PMC10163645 (Heliyon, ultra-fast-track anesthesia): **DOWNGRADE TO LEVEL-2**

**What the XML says**
- The Table 3 values are as claimed, with n = 33 and 34.
- Table 3's footnote doesn't define the ±. Table 1 says "Mean ± SD", and Methods say continuous data are "mean ± standard deviation".
- Tests are Student t or Mann-Whitney.
- The stated primary outcome is the immediate operating-room extubation rate.

**Recomputation (Welch t-test)**

| Measure | Printed P | If ± is SD | If ± is SE |
|---|---|---|---|
| Lac | 0.189 | t = −21.0, p ≈ 7×10⁻²⁵ | t = −3.61, **p = 0.0008** |
| PaO2 | 0.681 | p = 0.0015 | p = 0.569 |
| PaCO2 | 0.347 | p = 2×10⁻⁷ | p = 0.306 |

**Benign explanations**
- **SE instead of SD:** plausible for PaO2 and PaCO2, though neither printed P is reproduced exactly. **It cannot rescue Lac**, which stays at p ≈ 0.001 even with worst-case rounding.
- **Mann-Whitney:** cannot rescue Lac under SD. A Cantelli bound on the printed moments caps the p-value at about 10⁻⁹ for any distribution shape. The same bound does not exclude it for PaO2 or PaCO2.
- **Paired or adjusted analysis:** none is described, and the groups are independent.

Only **Lac** is robust to every reading, so lead with that one.

**Effect on conclusions**
- The primary outcome doesn't depend on Table 3. Extubation succeeded in 31/33 (93.9%, 95% CI 80–99%) versus 0/34.
- Lac favours the study group, so correcting it doesn't hurt the safety claim.
- PaCO2 could matter for safety. The study group's 6.58 kPa is about 49 mmHg, above the paper's own 45 mmHg extubation limit. That difference is significant only if ± means SD.

**Wider problem:** many other P values also fail to recompute.

| Row | Printed P | Recomputed p |
|---|---|---|
| Age | 0.119 | 0.79 |
| ICU stay | 0.003 | ≈10⁻¹⁴ |
| Return to work or school | 0.047 | ≈3×10⁻⁸ |
| Cost | 0.022 | ≈4×10⁻⁶ |

The Table 2 errors understate significance, so they don't weaken the paper's conclusions. The paper also contradicts itself on cost: the Results text says the study group cost more, while Table 2 says it cost less.

---

## Summary

| Paper | Flag real? | Best benign explanation | Primary conclusion | Verdict |
|---|---|---|---|---|
| PMC11924782 | Yes: 0.006 vs 0.479 | Table 2 means are wrong; Fig 2 means give p = 0.033 | Unresolved, not overturned | **DOWNGRADE TO LEVEL-2** |
| PMC7840267 | Yes: pregnancy and time | None for pregnancy; Welch on all patients gives p = 0.026 for time | Stage 1 pregnancy survives | **DOWNGRADE TO LEVEL-2** |
| PMC10163645 | Yes: Lac robust; PaO2 and PaCO2 only if ± is SD | SE, for PaO2 and PaCO2 only | Survives | **DOWNGRADE TO LEVEL-2** |

**Changes for the pipeline**
1. Compare table means against figures before assigning Level-3 to any `TABLE_ANOVA_FLIP`.
2. Report Welch alongside classical ANOVA when SDs differ widely between arms.
3. Run `TABLE_MEAN_SD_FLIP` under both SD and SE, and flag only the rows that fail both.
