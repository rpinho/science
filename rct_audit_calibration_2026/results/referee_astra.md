# Independent referee report | RCT audit calibration

**Verdict: REVISE**

The scripts regenerate both JSON files byte for byte. The confusion matrices correctly count papers with any flag. The central claims about deployed performance and true prevalence fail independent checks. The original pediatrics screen already found the exact result presented as the unanimous miss. The calibration sample comes from selectively retained files, and the prevalence calculation extrapolates to a much larger group than the one sampled. Several synthetic targets also fail their own ground-truth definitions.

## 1. Establish which scanner and population were tested

**The historical and calibration screens differ.** The clearest counterexample is `../pediatrics_fertility_rct_audit_2026/results/screen_hits.jsonl:506`. It records `TABLE_MEAN_SD_T_FLIP` for PMC10553160, Table 1, row 15, with printed .304 and the same pooled and Welch probabilities reported below. This is a genuine miss by `code/scanner.py` v1. Calling it a miss by the originally deployed pipeline misstates the evidence. Four Test 2 papers and eight Test 1 papers occur in the two original hit logs. The other three Test 2 papers are PMC7801792, PMC11609989 and PMC11523604.

The claim of verbatim reproduction in `scanner.py:4-6` also fails source comparison. Its CI check allows a 0.015 margin (lines 216-218), whereas the cited longevity detector uses strict containment. The inline high-p branch at line 254 omits Yates from the maximum used by the respiratory detector's `flip`. The pediatrics study has its own `code/screening.py`. Identify the calibration implementation as a separate version. For historical performance, replay each original implementation or use its frozen decisions, distinguishing raw detection from subsequent adjudication.

**The denominator is a selected archive.** I reproduced 1,884 respiratory and 325 pediatrics XML filenames with six shared PMCIDs, giving 2,203 unique files. The two source `results/corpus_manifest.jsonl` files contain 4,226 and 5,351 entries, or 9,490 distinct PMCIDs together. Those manifests are also mixed in scope. The respiratory harvest saves files when flagged or registry-linked (`harvest_and_scan.py:613-621`). Pediatrics saves screen hits (`screening.py:379-382`) and additional registry cases. PMC11875618 is in neither manifest. Selection therefore depends in part on earlier screening.

The README's “pure-RCT” description fails even within the archive. I matched 59 pediatrics XMLs to manifest records tagged meta-analysis. Four of the 21 L2-only reports are meta-analyses (PMC9631462, PMC11183281, PMC13032453, PMC12440452). Test 2 includes protocols PMC7326344 and PMC10953165. Define the eligible unit, reconcile the manifests, exclude or separately analyze ineligible reports, and rebuild both numerator and denominator. Neither the archive size nor the full manifest union alone supplies an eligible RCT denominator.

## 2. Replace the prevalence inference

I reran v1 on all 2,203 files in the specified deduplication order. All parsed. I recovered the exact seeded Test 2 sequence of 50 negatives, after 21 skips in 71 draws. Joining v1 to the two source verification files gives the following cross-tabulation. Absence from those files means no listed verification, not proof of a clean paper.

| Local v1 | Listed L2 only | Listed L3 | No listed L2/L3 | Total |
|---|---:|---:|---:|---:|
| Flagged | 18 | 3 | 749 | 770 |
| Unflagged | 3 | 2 | 1,428 | 1,433 |
| Total | 21 | 5 | 2,177 | 2,203 |

The five listed v1 negatives are PMC9631300, PMC8671727 and PMC8186162 (L2), plus PMC12435606 and PMC11069207 (L3). All five are in the original hit logs. None was drawn in the 50. The sample's zero L3 findings are accurately counted. Two known L3 cases nevertheless exist among these v1 negatives.

`compute_calibration_summary.py:91-110,143-146` uses `p_obs + (1 - p_obs) * k/50`. For L2/L3 this assigns the negative-sample rate to 2,177 reports, including 749 flagged reports, while the actual draw was from 1,433 negatives, including five already counted cases. The L3 calculation similarly uses 2,198. All three L2 rows start with the same 26 mixed L2/L3 reports, without establishing which satisfy each narrower endpoint. The quoted intervals condition on a fixed floor and ignore these mismatches and grading uncertainty. Combining the outer endpoints for two different grading rules does not produce one 95% interval.

For each prespecified endpoint, adjudicate representative positives and negatives using the same criteria. Estimate prevalence as the sum of the two stratum rates weighted by their actual population shares. If already verified cases are counted separately, remove them from the corresponding sampling frames and estimate the remaining strata separately. Report uncertainty under that design. The current negative sample measures a **false omission proportion**, P(error given negative). A false-negative rate is P(negative given error). The latter needs the true-positive count as well.

The separate 1.90% adjustment assumes that 31/50 synthetic recovery transfers to the real case mix and that 26 verified reports are detections of the same target by that scanner. Neither condition is established. Withdraw the “calibrated true prevalence” and “strict, high-precision lower bound” claims in README lines 21-25 and 44-49. The counts can be reported descriptively for the specified archive. The arithmetic below can illustrate assumptions if clearly labeled.

## 3. Test 1 reconstruction and failure analysis

I checked 100 unique PMCIDs, all stored source hash prefixes, the 50 mutation records against the original XMLs, and both flags per paper. Recounting from `records` gives the following results at the JSON precision.

| Version | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| v1 | 31 | 0 | 19 | 50 | 1.0000 | 0.6200 | 0.7654 |
| v2 | 48 | 1 | 2 | 49 | 0.9796 | 0.9600 | 0.9697 |

| Injected target | v1 papers flagged | v2 papers flagged |
|---|---:|---:|
| 2x2 p | 10/10 | 10/10 |
| Estimate outside CI | 10/10 | 10/10 |
| Count/percentage mismatch | 5/5 | 5/5 |
| Percentage over 100 | 0/5 | 5/5 |
| Two-arm mean test | 5/5 | 5/5 |
| Labeled three-arm ANOVA | 0/5 | 5/5 |
| Copied column | 1/10 | 8/10 |

The README discloses all 19 v1 misses and both v2 misses. The v1 percentage guard and two-arm restriction are real. I found no mutation label passed to the scanner and no PMCID-specific decision rule. Fresh parsing is genuine. Four problems limit these scores.

1. **Controls and targets are selected using the test itself.** Every original must pass v1 (`test1_injection_recovery.py:407-444`), guaranteeing zero v1 false positives on untouched controls. Target selection reuses scanner parsing, regexes and test statistics, selecting extreme contrasts. All ten 2x2 replacements are .012 and all five two-arm replacements are .008. The CI shift is fixed. v2 was designed using this benchmark and retested on the same files. Report these as development tests. Use independent target construction, varied formats and magnitudes, and a held-out evaluation with adjudicated controls for performance claims. Precision also depends on the artificial 50% mutation fraction. README line 39 places overall precision in the control row. Move it to the overall row.
2. **Any flag counts as recovery** (lines 331-365, 474-495). Three mutated papers already triggered v2 on pristine XML. Only 45/50 changed from negative to positive and 47/50 acquired at least one new detector/location flag. These are diagnostics, not corrected sensitivity estimates. PMC9060133 had the same two ANOVA flags before and after. PMC6134472 and PMC13091607 gained new flags alongside pre-existing ones. The latter's birthweight in grams was falsely read as counts and percentages. Require a new matching finding at the injected location and log baseline, incidental and unrelated flags separately.
3. **The five ANOVA labels are unreliable.** I inspected each selected row and header (`test1_injection_recovery.py:188-226`, `scanner.py:328-341`). Four use four parsed columns. The only three-group example names a different test.

   | PMCID | Problem with the selected target |
   |---|---|
   | PMC9060133 | Two groups measured pre/post. A within-group .038 becomes .004, staying significant. |
   | PMC6134472 | Two strategies at two times. The altered p is for the time effect. |
   | PMC11590700 | Female counts and percentages such as 13 (65) become means and SDs. The footnote specifies chi-square for gender. |
   | PMC12165995 | Four subgroup sizes 81, 83, 81, 78 become 164, 164, 159, 159 by reusing parent totals. |
   | PMC7533165 | Age across three groups. The footnote specifies Fisher/Kruskal-Wallis tests. |

   Replace these with independently validated, distinct-arm one-way ANOVA rows. Reject nested totals, repeated measurements and count cells. The current 5/5 cannot establish recovery of genuine three-arm ANOVA flips.
4. **Column attribution and clean-control claims fail.** PMC8652603 copied the total into an intervention column. Both versions detected count/percentage inconsistencies. Direct duplicate-column hits were 0/10 and 7/10. v2 missed PMC10533958 and PMC9978593 entirely. Targets include demographics (PMC5989765, age copied into height) and diet composition (PMC12710365). Label them as table columns. Of the 49 v2-negative controls, five were graded L2 by Astra (PMC9930691, PMC8371509, PMC9903939, PMC5857106, PMC13057382). Delete “0/49 false alarms on genuinely clean controls.” Only one untouched paper was flagged, and its finding is real. The mutation-label FP remains correct.

## 4. Test 2 reporting and adjudication

All 50 source hash prefixes and both 50-paper registers matched the sample. The same seed and traversal put **48/50** Test 2 originals in Test 1 (25 controls and 23 mutation sources). The original XMLs were reviewed. I found no evidence of injected XML entering Test 2. There is substantial sample reuse, and `test2_auditor_prompt.txt` explicitly names the three relaxed leads. Describe this as a seeded, lead-informed review. Astra counted 163 XML tables and 2,864 rows, which I independently confirmed. Opus reports 162 tables. The JSON contains 2,710 rows with a 45-row cap and only the first table per wrapper. Do not attribute full XML coverage to both reviewers.

| Reviewer | L0 | L1 | L2 | L3 |
|---|---:|---:|---:|---:|
| Opus register, lines 150-199 | 30 | 11 | 9 | 0 |
| Astra register, lines 47-96 | 20 | 19 | 11 | 0 |

README lines 17-20 disclose 0, 1, 7 and 11 but omit Opus's 9/50 (18%, exact 95% interval 8.58% to 31.44%) and the disagreements. The registers share three L2 paper IDs. PMC5857106 and PMC8371509 have different reasons across reviewers. PMC10553160 is the shared table flip. Opus grades PMC13091607 L2 in the register but dismisses the triggering birthweight finding at line 654. Other examples include treating FEV1 mean (SD) as counts in PMC6821007. Reconcile these at finding level before pooling. The raw nine should be disclosed with those limitations.

Astra explicitly derives 7/50 by excluding cases 7, 19, 24 and 36 from 11/50 as a sensitivity analysis (line 28). The seven retain PMC9930691, whose material errors concern secondary outcomes (lines 892-894). Replace “strict primary-outcome” with a description of the exclusions or regrade against prespecified primary endpoints. The broader examples are traceable, including the invalid 3.52, the minimum 167/228 = 0.73246 versus 0.72, and incompatible hospitalization means. Generate counts from an adjudication ledger instead of hard-coding them.

For PMC10553160 I obtain t = -6.435192, pooled p = 2.252554e-9 and Welch p = 2.435599e-9 from the displayed means, SDs and 65 per arm. Both contradict .304. Name the test in place of “true p.” The Table 1 header contains the group sizes, t and P. The Methods specify mean and SD. The local v1 check requires an SD label in the caption, header or footnote. The README's literal “x +/- s” explanation is inaccurate.

## 5. Numerical and editorial verification

I ran `python3 code/verify_spotcheck_6.py`, `python3 code/compute_calibration_summary.py` and `python3 code/test1_injection_recovery.py` in an isolated copy with the original sibling inputs. All exited successfully. The summary stdout and both regenerated JSON files matched their respective archived files exactly. I independently evaluated the six one-liners with SciPy, checked the six DOIs and rows against local JATS, and used SciPy's exact binomial intervals to check the summary.

| Spot-check | Independent two-sided results |
|---|---|
| 1. TMPG 3 | Pearson .163005, Fisher .180045 |
| 2. Mortality | Pearson .100622, Fisher .150209. VAP .117155 and .178575 |
| 3. Breastfeeding | Both counts exceed n. Compatible pairs (114,104) and (115,104) give Pearson .152874 and .105918. Exchanged doubled denominators give chi-square 5.556482. |
| 4. Total efficiency | Pearson .337904, Fisher .476372 |
| 5. Infections | UTI .096700 and .115516. Genital .187607 and .218255 |
| 6. NLR | Independent SE calculation .891037. Welch SD calculation .524199, df 23.677661 |

**Spot-check corrections.** In `HUMAN_SPOTCHECK.md:12`, change .892 to **.891**. The one-liner uses df 23.7 and returns .524193. Compute df directly for exact agreement. The SE calculation assumes zero covariance and 42 df. It does not reconstruct baseline-adjusted ANCOVA. Even allowing covariance, if the printed SEs apply to that same contrast, its SE is at least |.83 - .21| = .62, so |t| is at most .1904. This supports an internal inconsistency. Table 3's interaction is a different test.

Line 7 labels derived percentages as exact XML. Table 4 prints `61 (68.5)` and `70 (77.8)`, with denominators in the header. Line 9's statistic header is `t`, not `t/chi2`. Separate transcription from reconstruction. The other three STEMI component Pearson values are .152304, .278237 and .233314. Component tests do not recover the joint composite. The script uses hard-coded inputs and broad assertions. Include checks for the additional claims, and fix shell quoting for rows 3, 5 and 6 under the double-quoted wrapper. Document SciPy for the one-liners and the hard-coded sibling XML and verification paths required for the benchmark and summary. The local `raw_sources/` is empty.

| Quantity | Independent exact 95% limits in percent | Stored transformation in percent |
|---|---:|---:|
| 31/50 | 47.17492 to 75.34989 | 1.90 (1.57 to 2.50) |
| 48/50 | 86.28624 to 99.51186 | |
| 26/2,203 | 0.77236 to 1.72453 | |
| 5/2,203 | 0.07373 to 0.52886 | |
| 0/50 | 0 to 7.11217 | 0.23 (0.23 to 7.32) |
| 1/50 | 0.05062 to 10.64695 | 3.16 (1.23 to 11.70) |
| 7/50 | 5.81917 to 26.73960 | 15.01 (6.93 to 27.60) |
| 11/50 | 11.52658 to 35.96119 | 22.92 (12.57 to 36.72) |

All eight intervals and five transformations agree at stored precision. README lines 10, 19 and 47 reflect double rounding. Directly rounding the upper limits to one decimal gives **75.3%** and **10.6%**, compared with 75.4% and 10.7% after rounding the proportions to four decimals first. Retain precision through computation and round once for presentation. The other headline metric and interval displays agree at their stated precision. Binomial arithmetic alone does not justify coverage for fixed synthetic quotas or uncertain adjudications.

Both Markdown files contain **zero U+2014 em dashes**. Neutral scientific language still needs revision. Replace “RANDOM NOISE” throughout the pack and verifier with the specific finding, such as “the displayed counts do not reproduce significance under these tests.” A nonsignificant test does not establish absence of an effect. Distinguish endpoint discrepancies from trial-level reversals. Explain that the six examples span other archives, with only three among the five listed L3 cases here. No timed human verification study is documented.

**Decision.** Retain the reproducible arithmetic and the explicit disclosure of v1 misses. Rebuild the sampling frame, validate the synthetic targets, reconcile the audit grades and restrict the conclusions to evidence from the identified scanner and population before acceptance.
