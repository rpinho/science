# Independent referee report, Round 3

**Verdict: REVISE**

The current counts check out. The remaining blocker is the claim that the ledger drives **all** Test 2 results. The summary fixes the L3 numerator at zero, and the card repeats several counts as literal text. A controlled change to the ledger produced conflicting results in the regenerated card. The ANOVA disclosure also needs a small source correction.

## Verification by Round 2 issue

| Issue | Decision | Evidence |
|---|---|---|
| Archive extrapolation | Resolved | The README, summary and embedded card separate the retained archive census from the unflagged sample. The weighted floors and transformed intervals are gone. |
| Test 1 recovery | Counts verified, disclosure partly resolved | Matching the edited locations independently gave 30/50 for v1 and 46/50 for v2. Both are described as conditional development diagnostics. The README overstates which source tables specify one-way ANOVA. |
| Test 2 reconciliation | Adjudication verified, derivation incomplete | All 17 candidate records agree with both raw registers. The L3 result bypasses the ledger and several card labels bypass the summary. |
| Human checks and paths | Resolved | All six rows have six cells, L3 is attributed to the source archives, and the README identifies both sibling roots and required inputs. |

## Remaining blocker and reproducible test

`README.md:23` and `results/calibration_summary.json:191` claim direct derivation from the ledger. In `code/compute_calibration_summary.py:104–115,151–168`, the L2 totals and dispositions are computed, but **`k_l3 = 0`** ignores both reviewers' L3 fields. The ledger lists the union of L2 candidates only. Its two zero L3 margins establish the current zero. Nonzero margins alone would not identify shared reversals. The non-protocol calculation also takes 48 as supplied and reuses the full numerator without filtering the protocol IDs. This happens to work because both protocols are L0.

I changed only a temporary ledger, moving one L0 to L3 in each reviewer's totals while keeping each total at 50, and retaining PMC12020190 in the sensitivity set. I reran the summary and renderer.

| Probe | Observed output |
|---|---|
| Both L3 margins became 1, with agreement unspecified | The summary still reported unanimous 0/50 without detecting the missing agreement information. |
| Sensitivity increased from 7 to 8 | The summary and plotted bar updated to 8/50 (16%). The bar label still read 7/50 and the callout still read 7–11/50 (14%–22%). |

The headline, callouts and count labels in `code/render_card.py:40–41,88–95,108–113` are hard-coded. Only the plotted rates and limits in the FOP panel follow the summary. The current embedded PNG agrees with the unchanged data.

**Required correction.** Derive the shared L3 count from identified, reconciled findings. For this zero-only ledger, checking both L3 margins and stopping for adjudication if either is nonzero would suffice. Derive the non-protocol subset by PMCID and check its denominator. Populate the card's counts, percentages and limits from the same summary fields used for the bars. The XML coverage totals at summary lines 156–157 are also literals. Identify their source separately or compute them from the sample.

## Test 1 and source interpretation

I replayed all 100 originals, subtracted pristine findings and checked the intended detector against the edited row and columns, copied pair, percentage reason and cell, or CI paragraph and quotation. The scorer itself checks detector class after subtraction (`code/test1_injection_recovery.py:494–533`). The stronger location check produced the same results on this benchmark.

| Version | TP | FP | FN | TN | Any new warning on mutants | Direct copied-column hits |
|---|---:|---:|---:|---:|---:|---:|
| v1 | 30 | 0 | 20 | 50 | 31/50 | 0/10 |
| v2 | 46 | 1 | 4 | 49 | 47/50 | 6/10 |

PMC8652603 generated nine incidental count/percentage warnings in each version and received no recovery credit. All four v2 copy misses have two header rows. PMC10553160 was the sole flagged control. Its v2 record calls `any_new_flag` true despite zero new flags (`results/test1_injection_recovery.json:3183–3208`). Use `any_flag` for control positivity and reserve `any_new_flag` for a change from baseline. This field inconsistency does not change the scores.

**Correct the source wording in `README.md:19`.** The five edits are now described as stress rows, which is appropriate. The claim that two source tables explicitly specify one-way ANOVA is too strong. I checked the XML notes and methods and reproduced the synthetic one-way probabilities below.

| PMCID | One-way p | Source evidence |
|---|---:|---|
| PMC9474493 | .404391 | Table 1 compares BQT with MIT only. The synthetic calculation adds CTT. |
| PMC12535129 | 1.000000 | Table 2 names two-way ANOVA. |
| PMC9597160 | .483430 | Methods specify ANOVA for normally distributed variables. One-way is plausible but not explicit. |
| PMC7817311 | .910040 | Methods explicitly specify one-way ANOVA. |
| PMC13184453 | .629414 | Methods allow one-way ANOVA or Kruskal–Wallis. The row does not identify the test. |

Describe two rows as compatible with one-way ANOVA, one as ambiguous and two as using other contrasts or models. Label `true_anova_p` as the synthetic one-way reference. The selector's claim to strictly exclude repeated measures (`code/test1_injection_recovery.py:188–201`) exceeds what its header filters establish. The same script retains “pure-RCT” and “deployed” at lines 37 and 438.

## Independent checks that passed

- **Census.** I rescanned 2,203 unique XMLs and joined both historical lists. In L2-only, L3, unlisted order, the 770 flagged reports split 18/3/749 and the 1,433 unflagged reports split 3/2/1,428. The listed shares are 26/2,203 (1.18%) and 5/2,203 (0.23%). These are fixed census fractions. The binomial intervals printed alongside them do not measure sampling uncertainty in that census.
- **Reconciliation.** The registers give Opus 30/11/9/0 and Astra 20/19/11/0 at L0 through L3. Of three overlapping L2 IDs, only PMC10553160 shares the same L2 finding. PMC5857106 and PMC8371509 have separate Astra findings. PMC8071399 Table 1 prints `0.9 (0.6, 0.1)`, a real discrepancy graded L2/L1. This confirms one shared flip, one severity dispute and seven Opus parsing false positives. The four named sensitivity exclusions give 7/50 from 11/50. Removing the two L0 protocols gives 11/48.
- **Human checks.** I ran the six SciPy commands and the standard-library verifier and confirmed the DOI/PMCID pairs. Row 6 uses `abs(t)`, separates the Table 3 interaction from Table 4 ANCOVA and gives the correct bound of .118/.62 ≤ .1904 for the displayed contrast. The offline verifier checks supplied constants and covers only part of the supporting arithmetic. README lines 66–74 document the XML globs and sibling findings files.
- **Reproduction.** I reviewed all eight requested files. In an isolated copy, Python 3.15.2 regenerated both requested result JSONs, summary stdout, the seeded Test 2 sample and its dossier byte for byte. I checked the source hash prefixes, the 48-paper overlap, all reported binomial limits with SciPy 1.18.1, and the embedded card against the current results. The interval calculations reproduce under a binomial model. They do not account for grading uncertainty or the fixed mutation quotas.

The verified descriptive findings can stand. Acceptance requires closing the Test 2 derivation gap and correcting the ANOVA source description. Neither correction requires changing the observed recovery counts.
