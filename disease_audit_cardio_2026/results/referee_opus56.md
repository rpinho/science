# Adversarial referee report: Heart Disease & Stroke Publication Error Audit (2024–2026)

**Outcome: 20 of the 23 papers survive and 3 should be excluded. Most of the survivors need softer labels.**

- **Printed strings:** all 31 flagged strings appear in the raw JATS XML as reported, so there are no extraction artifacts.
- **False positives:** two GRIM papers have innocent explanations, and one paper is a review quoting another study's result.
- **Labels:** most of the 11 "substantive" CI contradictions are single-digit slips. None is shown to overturn a paper's conclusion.
- **PubPeer:** the "0 PubPeer-flagged" claim is unsupported, because every PubPeer lookup failed.

**Method:** I recomputed CIs on the log scale, using √(low × high) as the expected estimate. P-values are two-tailed normal or t; I also checked one-tailed values for the Z tests.

**Limits:** I checked the PMC XML, not the publishers' PDFs. I did not re-query Crossref. "Implied" values below are my inferences, not author-confirmed corrections.

## 1. Verification table

| # | PMCID | DOI | Journal | Check and printed value | Recomputed math and innocent-explanation test | Verdict | Impact |
|---|---|---|---|---|---|---|---|
| 1 | PMC11474723 | 10.1136/openhrt-2024-002975 | Open Heart | CI: HR 1.68 (159 to 1.78) | The paper's own Results print 1.59 to 1.78; √ = 1.682. Slip is in the Discussion only. | RETAIN | Low-Typo |
| 2 | PMC12170341 | 10.1038/s44161-025-00657-7 | Nature Cardiovascular Research | CI: RR = 079 (0.63 to 0.98) | 0.79 fits: √ = 0.786, p = 0.037 against printed 0.03. | RETAIN | Low-Typo |
| 3 | PMC12398432 | 10.1007/s00228-025-03878-8 | Eur J Clin Pharmacol | CI: OR 0.62 (043–0.90) | Results print 0.43–0.90; √ = 0.622. Slip is in the abstract. | RETAIN | Low-Typo |
| 4 | PMC13343796 | 10.1186/s12872-026-06220-x | BMC Cardiovasc Disord | CI: OR 1.63 (1194–2.217) | The paper's table prints 1.6327 (1.194–2.217), p = 0.002; recomputed p = 0.0019. | RETAIN | Low-Typo |
| 5 | PMC13912109 | 10.3389/fcvm.2026.2011430 | Front Cardiovasc Med | CI: HR 0737 (0.116–4.681) | 0.737 fits: √ = 0.7369, p = 0.746. The p-value cell also lost its decimal ("0746"). | RETAIN | Low-Typo |
| 6 | PMC12138801 | 10.1001/jamacardio.2025.1592 | JAMA Cardiology | CI: aHR 1.42 (1.06–1.37), p = .02 | Implied upper bound is 1.90, giving p = 0.019. The 1.37 matches the upper bound in the row directly above (1.01, 0.75–1.37), which suggests a copy slip. Significance is unaffected. | REVISE label | Moderate |
| 7 | PMC13477359 | 10.1161/jaha.125.042507 | JAHA | CI: PSM HR 0.53 (0.66–1.36), p = 0.768 | √ = 0.947; an HR of about 0.95 gives p ≈ 0.78. The printed 0.53 falsely suggests MI was halved. The result is null. | REVISE label | Moderate |
| 8 | PMC13679212 | 10.1186/s12872-026-06142-8 | BMC Cardiovasc Disord | CI: AOR 1.292 (0.616–0.993) | Table 2 and the Results text both print 1.061–1.573; √ = 1.292. The abstract's CI points the opposite way. | REVISE label | Moderate |
| 9 | PMC13576611 | 10.1111/jce.70430 | J Cardiovasc Electrophysiol | CI: OR 0.665 (0.026–0.163) | Raw counts 5/189 vs 97/329 give OR 0.0650 (0.026–0.163). This is a confirmed tenfold decimal shift; direction and p-value hold. | REVISE label | Moderate |
| 10 | PMC11631320 | 10.1002/ehf2.14956 | ESC Heart Failure | CI: HR 2.40 (2.78–55.44), p = 0.001 | √ = 12.41; 12.40 gives p = 0.0010. A leading "1" was probably lost, so the effect is understated about fivefold. | REVISE label | Moderate |
| 11 | PMC13070555 | 10.1093/eschf/xvag066 | ESC Heart Failure | CI: HR 1.13 (1.05–0.122), p = .001 | 1.22 fits: √ = 1.132, p = 0.0014. | REVISE label | Low-Typo |
| 12 | PMC13195502 | 10.1093/eschf/xvag123 | ESC Heart Failure | CI: BMI HR 2.01 (1.00–1.03) | √ = 1.015, so 1.01 is implied. A doubling of risk per kg/m² is implausible. | REVISE label | Low-Typo |
| 13 | PMC12313486 | 10.3389/fendo.2025.1579836 | Front Endocrinol | CI: HR 0.23 (0.26–0.33) | Implied lower bound is 0.160. The text's "77% reduced risk" supports 0.23, so the CI bound is wrong. | REVISE label | Low-Typo |
| 14 | PMC13621940 | 10.2147/ijgm.s637306 | Int J Gen Med | CI: HR 1.480 (1.66–2.055), p = 0.019 | 1.066 fits: √ = 1.4801, p = 0.0192. | REVISE label | Low-Typo |
| 15 | PMC13390230 | 10.1186/s12872-026-05671-6 | BMC Cardiovasc Disord | CI: HR 1.928 (1.051–1.603), p = 0.015 | 1.298 fits: √ = 1.2980, p = 0.0154. Digits were transposed. The multivariable HR is 1.315. | REVISE label | Low-Typo |
| 16 | PMC13852640 | 10.1016/j.ijcha.2026.102031 | IJC Heart & Vasculature | CI: RR 0.94 (0.99–1.01) | The contradiction is real, but the paper is a review quoting Walkey 2016 [20]. See 2.1. | **EXCLUDE** | Low-Typo |
| 17 | PMC13013570 | 10.1038/s41598-026-40600-9 | Scientific Reports | Sex counts: 136 + 50 = 186, N = 185 | The percentages use 186: 136/186 = 73.1%, 50/186 = 26.9%. The AF rows also sum to 186, and the other arm sums to 115 against a header of 116. One patient is misallocated between groups. | RETAIN | Low-Typo |
| 18 | PMC13099228 | 10.1093/eurheartj/ehaf347 | European Heart Journal | Sex %: 6416 (32.3%), N = 18,201 | 6416/18,201 = 35.25%. Counts sum exactly to N, so missing data cannot explain it. | REVISE label | Low-Typo |
| 19 | PMC13495618 | 10.1016/j.nicl.2026.104048 | NeuroImage: Clinical | Sex %: 5 (31.8%), n = 12 | 5/12 = 41.7%. Counts sum to 12. | REVISE label | Low-Typo |
| 20 | PMC13120919 | 10.3389/fcvm.2026.1648797 | Front Cardiovasc Med | Z = 0.235 and Z = 0.4930, both P < 0.0001 (2 instances) | Two-tailed p = 0.814 and 0.622; one-tailed p = 0.407 and 0.311. The mismatch is real, but the Z values are the likely error. See 2.4. | REVISE wording | Moderate |
| 21 | PMC13810420 | 10.3389/fneur.2026.1953733 | Front Neurol | GRIM: MMSE 26.79 and 25.62, n = 22 (2 instances) | Neither rounding nor truncation works at n = 22 or 23. Stronger errors exist in the same table. See 2.3. | REVISE evidence | Moderate |
| 22 | PMC12246069 | 10.1038/s41598-025-07961-z | Scientific Reports | GRIM: NIHSS and mRS means (6 instances) | The authors disclose missing data. See 2.2. | **EXCLUDE** | None |
| 23 | PMC13872423 | 10.2147/rmhp.s668033 | Risk Manag Healthc Policy | GRIM: 4.26 and 2.68, n = 51 (2 instances) | Last-digit rounding differences. See 2.2. | **EXCLUDE** | None |

No paper earns a **High** impact rating.

## 2. False positives and required caveats

### 2.1 PMC13852640: exclude as a secondary citation
- The flagged value is attributed to Walkey et al. (2016) in both places it appears.
- PMC12573834 was excluded for exactly this reason, so keeping this one is inconsistent.
- It is also a systematic narrative review, which the corpus query was meant to filter out.
- I could not confirm the original value. It is not in Walkey's readable text and is probably in Figure 2, which I could not open.

### 2.2 Two GRIM papers to exclude

**PMC12246069 is a clear false positive.**
- Its Methods state: "Minimal missing data were present in certain sociodemographic and clinical variables due to incomplete medical records… descriptive statistics (such as means) were calculated using only the valid data for each variable."
- The header n is therefore not the denominator, and GRIM does not apply.
- Small amounts of missing data fit every flagged cell. For example, 6.95 fits n = 22, 3.76 fits n = 25, and 2.77 fits n = 44.
- Three of the six cells (3.76, 2.88, 2.77) are also simple truncations at the full n.

**PMC13872423 has a plausible rounding explanation.**
- 137/51 = 2.6863, which truncates to the printed 2.68.
- 217/51 = 4.2549, which becomes 4.26 if rounded first to 4.255. It misses the GRIM tolerance by only 0.0001.
- No single rounding rule explains both cells, but each deviation is a trivial last-digit slip.
- Missing data is not a good explanation. The authors claim complete cases, and the printed t = 5.066 fits n = 51 (4.96–5.09) but not n = 50 (4.92–5.05).

### 2.3 PMC13810420: keep the paper, change the lead evidence
Unreported missingness would need n = 19 and n = 21. That is unlikely, because MMSE > 20 was an entry criterion, but GRIM alone cannot rule it out. Table 1 has stronger problems:

| Row | Printed "t", p | t and p from printed means and SDs | p if the statistic is F(1,42) |
|---|---|---|---|
| Onset | 0.914, 0.345 | −0.34, 0.734 | **0.345** |
| BMI | 1.057, 0.310 | −0.49, 0.628 | **0.310** |
| MMSE | 0.878, 0.354 | 1.15, 0.257 | **0.354** |
| Age | 2.014, 0.354 | −0.85, 0.399 | 0.163 |

- Three rows match an F distribution exactly, and none matches the stated t-test. The authors may have copied Levene's test output, but that is my inference.
- The age p-value repeats the MMSE p-value and fits neither test.
- The baseline ARAT median of 3.00 lies outside its own printed interval (4.14, 14.22), which the Methods describe as an IQR.

Lead with the t/p mismatch and the ARAT row, and keep GRIM as secondary evidence.

### 2.4 PMC13120919: the subtype points the wrong way
- `z_reported_sig_actually_nonsig` implies the AUC gains are not significant, which is probably false.
- The printed AUC CIs give conservative (unpaired) Z values of about 5.2 and 6.4, so P < 0.0001 is credible.
- Describe it as "the printed Z is incompatible with the printed P; the Z is probably wrong or mislabelled".

### 2.5 Decimal-drop typos: separation is correct but incomplete
All five are genuine printed errors in the XML and are properly separated. However, `substantive_ci_contradiction` overstates the other papers. I recommend these classes for the 15 retained CI papers:

| Class | Papers |
|---|---|
| Decimal point lost (5) | PMC11474723, PMC12170341, PMC12398432, PMC13343796, PMC13912109 |
| Probable digit or decimal slip (7) | PMC11631320, PMC12313486, PMC13070555, PMC13195502, PMC13390230, PMC13576611, PMC13621940 |
| Wrong value printed; conclusion not shown to change (3) | PMC12138801, PMC13477359, PMC13679212 |

Similarly, PMC13099228 and PMC13495618 are percentage misprints with correct counts. "Table arithmetic impossibility" is too strong for them.

### 2.6 Audit-level defects
1. **PubPeer result is invalid.** All 31 lookups failed (22 returned HTTP 422 and 9 returned HTTP 429), and the script recorded each failure as 0 comments. Re-run them or report "not assessed".
2. **The corpus is not balanced across 2024–2026.** It holds 2,751 papers from 2026 (85%), 468 from 2025 and 27 from 2024. The rate describes this sample, not the literature for those years.
3. **"Zero-false-positive" is untenable.** Three of the 23 papers failed this review.

### 2.7 Optional leads, not counted
- PMC12398432's abstract also prints "OR 64 (95%CI: 0,37–0,81)", while its Results give 0,55. The scan missed this.
- PMC13477359's Table 3 has two more cells to check in the same section: 0.57 (0.544–0.72) and the IPTW MI cell 0.79 (0.55–1.33).

## 3. Changes required before release

1. Exclude PMC12246069, PMC13872423 and PMC13852640.
2. Update the totals:

| Quantity | Current | Corrected |
|---|---|---|
| Papers | 23 | **20** |
| Error instances | 31 | **22** |
| CI / table / GRIM / statcheck instances | 16 / 3 / 10 / 2 | **15 / 3 / 2 / 2** |
| Excluded papers | 8 | **11** |
| Paper rate (of 3,246) | 0.709% | **0.616%** |
| Wilson 95% CI | 0.473–1.061% | **0.399–0.950%** |

3. Replace `substantive_ci_contradiction` with the classes in 2.5, and relabel the two percentage misprints.
4. Reword PMC13120919 as described in 2.4.
5. Rebuild the PMC13810420 entry around the t/p mismatch and the ARAT row.
6. Fix the PubPeer check, or withdraw the zero-flag claim.
7. Disclose the year skew, and remove "zero-false-positive".
8. State that no retained error is shown to overturn a paper's conclusion, and mark implied values as inferred unless the paper itself prints or yields the correct number (PMC11474723, PMC12398432, PMC13343796, PMC13679212, PMC13576611, PMC13099228, PMC13495618).
9. Check the flagship items against the publisher's current version before naming them publicly.

VERDICT: REVISE — exclude PMC12246069, PMC13872423 and PMC13852640 (leaving 20 papers and 22 instances), and complete changes 2–9 above.
