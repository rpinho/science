**VERDICT: ACCEPT.** Release the classified list below, not the raw dossier.

| Category | Count | Cases |
|---|---|---|
| `VERIFIED_IRRECONCILABLE_REVERSAL` | 5 | S06, S08, S12, S19, S21 |
| `VERIFIED_IMPOSSIBLE_STAT_TYPO` | 16 | S01–S05, S07, S09–S11, S13–S18, S20 |
| `VERIFIED_IMPOSSIBLE_PERCENTAGE` | 3 | P01, P02, P03 |
| `DISMISSED_NOTATION` | 0 | none |

**Top 5:** S21, S06, P03, S19, S12.

**Where I departed from the two briefs**
- **S05:** downgraded to typo. 0.6604 read as R² gives F(4,47) = 22.85, which fits p < 0.0001.
- **S14:** typo. The figure legend's `**p<0.01` post-hoc marker is a credible source for the printed p.
- **S08:** upgraded to reversal. The F was probably copied from the virus effect, but nothing printed gives the true fear F.
- **S10 and S20:** neither is valid notation, so neither is dismissed.

**Conditions on release wording**
- Say "cannot be correct as printed". Do not say the findings are false or allege misconduct.
- "Irreconcilable" means from the article text only. I did not check source-data or supplementary files, which could resolve S08, S12 or others. Check them for the five reversals before publishing.
- I did not verify the dossier's "no PubPeer comments, no corrections" claim. Re-check it on release day.
- Remove the "min 1-tailed p" figures for F and χ² tests, and count S06's repeated sentence once.

**Checks on the XML:** I ran targeted searches of the source XML for the contested cases, not a full re-read of all 24. In S19's caption, two other F/p pairs also disagree (panels J and K). This suggests p-values may have been taken from other output lines, so describe S19 as a reporting inconsistency only.

```json
{
  "overall_verdict": "ACCEPT",
  "counts": {
    "VERIFIED_IRRECONCILABLE_REVERSAL": 5,
    "VERIFIED_IMPOSSIBLE_STAT_TYPO": 16,
    "VERIFIED_IMPOSSIBLE_PERCENTAGE": 3,
    "DISMISSED_NOTATION": 0
  },
  "top_5_case_ids": ["S21", "S06", "P03", "S19", "S12"],
  "cases": {
    "S01": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "t(3)=-1.756 gives p=.177. A one-digit slip to 3.756 gives p=.033."},
    "S02": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "t(2)=0.582 gives p=.619. The transposition 5.082 gives p=.0366."},
    "S03": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "Printed means and SEMs rescue the t-test and the genotype effect. The interaction F=0.66, p=.009 is weakest: 7.66 reproduces p exactly but equals the adjacent sex effect, so its true value is unconfirmed."},
    "S04": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "Z=1.54 and Z=2.29 match each other's p-values when swapped. Which network was significant is unresolved from the text."},
    "S05": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "F(4,47)=0.6604 gives p=.62. Read as R-squared it implies F=22.85, consistent with p<.0001. This is an inference; the supplementary statistics were not checked."},
    "S06": {"verdict": "VERIFIED_IRRECONCILABLE_REVERSAL", "rationale": "F(1,7)=2.52 gives p=.156, not .015; df (1,14) gives .135. No exact reconstruction found. The sentence recurs in the author response and counts once."},
    "S07": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "Decimal slip: F(1,12)=7.584 gives p=.0175."},
    "S08": {"verdict": "VERIFIED_IRRECONCILABLE_REVERSAL", "rationale": "F(2,39)=1.190 gives p=.315 against p<.05, and the results text relies on the effect. The identical virus F suggests a copy error, but the true fear F is not printed. Figure source data not checked."},
    "S09": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "F=3.9 gives p=.0247, and the printed eta-squared values imply F of about 3.9."},
    "S10": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "Chi-square(2)=2.46 gives p=.29. R-squared=.40 with N=25 supports significance at .05 (F-test p=.0036), though not the printed p<.001. The deviance explanation is unconfirmed."},
    "S11": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "Two-genotype comparison: with 1 df, chi-square=4.13 gives p=.042."},
    "S12": {"verdict": "VERIFIED_IRRECONCILABLE_REVERSAL", "rationale": "F(14,314)=0.44 gives p=.96, not .002. A slip to 2.44 gives p=.0028 at printed df and rounds to .002 only at the extreme of df rounding, so it is not a clean rescue."},
    "S13": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "The interaction has 5 numerator df: F(5,79)=2.43 gives p=.042."},
    "S14": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "F(1,22)=3.85 gives p=.063, not <.01. The p likely belongs to the post-hoc marker in the same panel (**p<.01). This attribution is credible but not provable."},
    "S15": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "Seven F/P pairs are incompatible. Sidak comparisons are named and mismatches run in both directions, which points to post-hoc p-values beside omnibus F values."},
    "S16": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "The two one-sample statistics are swapped; means, SEMs and p-values confirm it."},
    "S17": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "F(1,2)=11.89 gives p=.075. df (1,4), as in the companion test, gives p=.026, which satisfies P<.0309; a Bonferroni contrast is also possible."},
    "S18": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "The striatum group has n=6: F(1,5)=9.6001 gives p=.0269."},
    "S19": {"verdict": "VERIFIED_IRRECONCILABLE_REVERSAL", "rationale": "F(8,306)=1.283 gives p=.252, not .0497, and the text relies on it. No clean reconstruction. Other F/p pairs in the same caption also disagree, so the p may come from a different output line."},
    "S20": {"verdict": "VERIFIED_IMPOSSIBLE_STAT_TYPO", "rationale": "Printed df are wrong. Conventional repeated-measures df reproduce all four p-values and partial eta-squared values, so the inferences hold."},
    "S21": {"verdict": "VERIFIED_IRRECONCILABLE_REVERSAL", "rationale": "F(1,2)=4.7 gives p=.162, and the design-consistent df (1,6) gives .073. The claimed interaction rests on this test."},
    "P01": {"verdict": "VERIFIED_IMPOSSIBLE_PERCENTAGE", "rationale": "30/35 is 85.7%, not 80%."},
    "P02": {"verdict": "VERIFIED_IMPOSSIBLE_PERCENTAGE", "rationale": "1194/2877 is 41.5%, not 51.6%. Which of the printed numbers is wrong is unknown."},
    "P03": {"verdict": "VERIFIED_IMPOSSIBLE_PERCENTAGE", "rationale": "Three rows sum to 110% (84, 88 and 85 should be about 74, 78 and 75). 5/41 is 12%, not 21%, and 36/41 is 88%, not 79%."}
  }
}
```
