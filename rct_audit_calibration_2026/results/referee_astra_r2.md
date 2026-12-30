# Independent referee report, Round 2

**Verdict: REVISE**

Both JSON files reproduce byte for byte. Three Round 1 blockers remain. The archive estimates combine different endpoints, the benchmark credits an incidental detector and still mislabels ANOVA targets, and the summary dismisses reviewer disagreements without adequate adjudication. The archive census, sample counts and numerical spot-checks are useful on their own. A descriptive release can retain them without claiming population bounds or validated detection performance.

## Review scope and reproducibility

I read `results/referee_astra.md` first. This directory has no tracked Git baseline. I compared both Markdown files with their numbered Round 1 copies in `results/referee_astra.stdout.log` and the four scripts and two JSON files with the retained Round 1 run identified in that log. I reviewed all eight current files, including all 100 Test 1 records. The SHA-256 prefixes identify the reviewed snapshots.

| File | SHA-256 prefix | Round 2 assessment |
|---|---|---|
| `README.md` | `9ee2071fe525e1ac` | Scope and arithmetic improved. Recovery, adjudication and archive claims need revision. |
| `HUMAN_SPOTCHECK.md` | `9be68877822cded6` | Six commands work. The NLR interpretation and table formatting still need correction. |
| `code/scanner.py` | `a3bde6e369afb97b` | Documentation changed. Detection logic is unchanged. |
| `code/test1_injection_recovery.py` | `df2fbb1d73a7ae45` | New target filters and baseline subtraction are partial fixes. |
| `code/compute_calibration_summary.py` | `ac4a0bd68fdb24c0` | Census and rounding pass. Endpoint definitions and statistical bounds fail. |
| `code/verify_spotcheck_6.py` | `fff0d5687393abb6` | All assertions pass on the supplied constants. Coverage is incomplete. |
| `results/test1_injection_recovery.json` | `dbf73339d132f98d` | All record fields and metric calculations reproduce under the implemented scoring rule. |
| `results/calibration_summary.json` | `9954944f944ec00b` | All stored numbers reproduce. The labels inherit the inference and grading defects. |

I ran the verifier, benchmark and summary in an isolated copy with Python 3.15.2 and the existing sibling archives. Both generated files matched the originals, as did summary stdout. I also regenerated the Test 2 sample byte for byte, checked all 150 source hash prefixes across both tests, and independently recomputed the statistics with SciPy 1.18.1. Rerunning the Astra audit reproduced its report except for the NumPy and SciPy versions printed on line 34.

## 1. Scanner identity and sampling frame

**Resolved for descriptive use.** README lines 9–11 and the scanner docstring distinguish local v1 from the historical screens. I confirmed the 0.015 CI tolerance, the inline Fisher/Pearson branch and the historical pediatrics hit in `../pediatrics_fertility_rct_audit_2026/results/screen_hits.jsonl:506`. PMC10553160 Table 1 has no SD label in the caption, header or footnote. From 13.15 ± 2.35 and 16.08 ± 2.82, with 65 per group, I obtain t = −6.435192, pooled p = 2.252554e−9 and Welch p = 2.435599e−9 against .304. The explanation of the local miss is correct. Four Test 2 and eight current Test 1 originals occur in historical hit logs.

I parsed all 1,884 respiratory and 325 pediatrics XMLs, retaining the respiratory copy for six shared IDs. The manifests have 4,226 and 5,351 entries, 9,490 distinct IDs together. PMC11875618 is retained outside both manifests. I confirmed 59 retained pediatrics meta-analysis tags. Earlier flags and registry linkage influence retention (`harvest_and_scan.py:613–621`, `screening.py:379–382`). State this selection mechanism explicitly.

| Local v1 | Listed L2 only | Listed L3 | Unlisted | Total |
|---|---:|---:|---:|---:|
| Flagged | 18 | 3 | 749 | 770 |
| Unflagged | 3 | 2 | 1,428 | 1,433 |
| Total | 21 | 5 | 2,177 | 2,203 |

All 26 listed IDs are present. The two listed shares, 1.18% and 0.23%, are accurate. The five listed negatives remain PMC9631300, PMC8671727, PMC8186162, PMC12435606 and PMC11069207. None was sampled. The terms “deployed” and “pure-RCT” persist in the benchmark, stdout and `v1_deployed_scanner` key (lines 4, 37, 411, 438, 554, 561). Controls include meta-analysis PMC12046897 and both protocols. Use archive and calibration labels throughout. A representative RCT denominator remains unestablished.

## 2. Archive inference remains blocking

The 1.90% synthetic-recall adjustment is gone. The summary now uses the correct full negative weight, 1,433/2,203, and avoids separately adding the five listed negatives to the extrapolation. I independently reproduced every Clopper-Pearson limit and every transformed value below. The final column shows the authors' calculation in percent, with no endorsement of its interpretation.

| Quantity | Count | Exact binomial 95% limits, % | Reported weighted result, % |
|---|---:|---:|---:|
| v1 benchmark | 31/50 | 47.2–75.3 | |
| v2 benchmark | 47/50 | 83.5–98.7 | |
| L3 | 0/50 | 0.0–7.1 | 0.14 (0.14–4.76) |
| Shared table flip | 1/50 | 0.1–10.6 | 2.25 (0.99–7.88) |
| Opus raw L2 | 9/50 | 8.6–31.4 | |
| Astra sensitivity | 7/50 | 5.8–26.7 | 10.06 (4.74–18.35) |
| Astra full | 11/50 | 11.5–36.0 | 15.26 (8.45–24.35) |
| Astra excluding protocols | 11/48 | 12.0–37.3 | 15.86 (8.78–25.22) |

Three defects affect README lines 27–32 and 51–57, `compute_calibration_summary.py:105–125,172–177` and `calibration_summary.json:167–274`.

1. **Different events are being added.** Every L2 row uses all 21 flagged L2/L3 reports. Four are meta-analyses with CI findings (PMC9631462, PMC11183281, PMC13032453, PMC12440452). These records supply no evidence of unanimous table flips. Historical L3 also includes headline secondary results. For example, flagged PMC12667153 retains a significant primary hematocrit comparison, and flagged PMC11827159 lacks a formally designated primary endpoint. Test 2 requires a primary reversal (`test2_auditor_prompt.txt:15–16`). The code never harmonizes those grades.
2. **A sample estimate can exceed the true rate.** Even with a common endpoint, the inequality on line 106 requires the actual negative-stratum rate. Substituting k/n gives a noisy estimate of a partial total. Its point estimate is no guaranteed minimum. Its upper limit cannot bound total prevalence while 749 flagged records remain unclassified. Under the historical labels alone, five L3 reports are already listed, exceeding the three used for the 0.14% point. The exact binomial intervals omit grading uncertainty and are not exact design intervals for fixed mutation quotas or a finite draw without replacement.
3. **The non-protocol denominator is inconsistent.** Line 176 applies 11/48 to all 1,433 negatives and keeps N = 2,203. Even a literal JATS “Study Protocol” subject search found five v1 negatives, including unsampled PMC7031783, PMC10821568 and PMC5960488. The 11/48 sample statistic is valid. The 15.86% extrapolation lacks an eligible population weight.

**Required change.** Keep the census, listed fractions and reviewer-specific negative-sample results. Withdraw the weighted floors and intervals, including the embedded card, or define one endpoint at a time, determine eligibility across the frame and adjudicate representative samples in both strata under the same rules. Account for separately enumerated cases and sampling uncertainty in that design. The card also rounds 2.2542% through 2.25% to 2.2% instead of 2.3% and carries a hard-coded listed-rate interval (`render_card.py:113–141`).

## 3. Test 1 still credits the wrong finding

I replayed the 50 mutations and both scans on all 100 unique originals. Relative to Round 1, five IDs entered and five left. PMC12165995 moved from ANOVA to column duplication and PMC6510910 moved from duplication to control. I verified every class, subtype, confusion count and metric against the records. No PMCID-specific rule or mutation label enters the scanner.

| Version | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| v1 | 31 | 0 | 19 | 50 | 1.0000 | .6200 | .7654 |
| v2 | 47 | 1 | 3 | 49 | .9792 | .9400 | .9592 |

Lines 496–540 now subtract pristine detector/table/row/paragraph signatures. The scorer then accepts **any** new flag. I additionally matched the intended detector and changed row and columns, copied pair, percentage reason or CI paragraph and quotation, as applicable.

| Injected class | New flag v1 / v2 | Matching finding v1 / v2 |
|---|---:|---:|
| 2×2 p, 10 | 10 / 10 | 10 / 10 |
| CI, 10 | 10 / 10 | 10 / 10 |
| Count/percentage mismatch, 5 | 5 / 5 | 5 / 5 |
| Above 100%, 5 | 0 / 5 | 0 / 5 |
| Two-arm mean test, 5 | 5 / 5 | 5 / 5 |
| Labeled ANOVA, 5 | 0 / 5 | 0 / 5 |
| Copied column, 10 | 1 / 7 | **0 / 6** |
| Total, 50 | 31 / 47 | **30 / 46** |

PMC8652603 (`test1_injection_recovery.json:1241–1279`) copies Total into Intervention. Both versions issue nine count/percentage warnings and zero duplicate-column findings. The three completely missed v2 copies are PMC10533958, PMC12165995 and PMC9978593. All four have two header rows. `scanner.py:287–305` skips only one, leaving distinct second headers in the compared columns. Three mutated originals already flagged in v2 (PMC9474493, PMC12535129, PMC13091607) each gained a new flag. Only 44/50 changed from negative to positive. Log expected locations, baseline findings, matching recoveries and incidental flags separately. The 30 and 46 are diagnostic counts pending target validation.

**Replacement ANOVA rows.** The new filters remove the five old selections. I independently reconstructed all five one-way probabilities from the displayed groups and inspected the JATS rows, notes and methods. All five replacements use .004.

| PMCID and JSON line | Original p | One-way p | Source check |
|---|---:|---:|---|
| PMC9474493, 555 | .905 | .404391 | Table 1 explicitly compares BQT and MIT only. Methods specify t-tests. CTT (581 patients) is outside this contrast. |
| PMC12535129, 1379 | .233 | 1.000000 | Table 2, spontaneous-breathing GI, three displayed means of .51. The note names two-way ANOVA and Methods discuss repeated measurements. A one-way target is unverified. |
| PMC9597160, 1419 | .47 | .483430 | Table 1 age, mean ± SD, compatible with the stated ANOVA rule. |
| PMC7817311, 1941 | .85 | .910040 | Table 1 age, rounded means, one-way ANOVA specified. |
| PMC13184453, 1981 | .665 | .629414 | Table 3 sedation time. Methods permit ANOVA or Kruskal-Wallis depending on assumptions. The row does not identify which was used. |

The first case alone disproves “5 validated.” The selector (lines 188–256) still allows four arms, treats ± as sufficient and takes the first p column. Require independently documented contrasts or explicitly construct synthetic one-way tests with known group definitions. The stored probabilities describe the chosen calculation.

**Selection and presentation.** README now labels v2 as development, moves precision to the overall row and removes the claim of genuinely clean controls. The sole flagged control is correctly explained. Five v2-negative controls retain Astra L2 grades. Preselection guarantees zero v1 control flags. Both target generation and detection use scanner parsing and statistics. All ten 2×2 edits use .012, all five two-arm edits use .008, and CI estimates use the same upper-limit shift. Describe both versions as conditional development checks. Independent performance claims require held-out, independently constructed targets and adjudicated controls.

## 4. Test 2 counts pass, reconciliation remains blocking

I recovered the seeded 50 after 21 skips in 71 draws. The 48 shared originals now comprise 26 controls and 22 mutation sources. The sample matches pristine XML. The prompt discloses three leads. I confirmed 162 dossier tables with 2,710 rows and 163 XML tables with 2,864 rows plus 2,508 paragraph entries after clearing table wrappers. The two coverage descriptions and the false omission proportion terminology are appropriate. Specify what remained blinded.

Opus records 30/11/9/0 and Astra 20/19/11/0 at L0/L1/L2/L3. The four named exclusions reproduce 7/50 and dropping the two L0 protocols gives 11/48. I confirmed the invalid 3.52, the minimum 167/228 = .73246 and the conflicting hospitalization means. The former “strict primary” label has been removed.

**The statement that eight Opus cases were regex false positives fails source review** (README line 25, summary JSON line 274). I checked all nine L2 entries against the underlying tables.

| Opus case | Disposition of the triggering finding |
|---|---|
| PMC6231690 | Decimal-comma percentages were read as intervals. |
| PMC6821007 and PMC13091607 | FEV1 and birthweight means and SDs were read as counts and percentages. |
| PMC7974321 | Birthweight is a median and IQR. |
| PMC5857106 | The total column uses 78, not 39. Astra's L2 concerns the recurrence CI. |
| PMC8371509 | The denominator is 19 × 7 patient-days. Astra identifies separate direction and symptom discrepancies. |
| PMC11917019 | The negative number is a change in sedation score. |
| PMC8071399 | Table 1 actually prints `0.9 (0.6, 0.1)` for baseline mMRC grade 2. The interval limits are reversed. Astra grades this L1 (`test2_audit_astra.md:779–791`). This is a real reporting discrepancy with disputed severity. |
| PMC10553160 | Both identify the same material table flip. |

The registers share three L2 IDs and just one matching L2 finding. Preserve raw grades, decisions and reasons in a finding-level ledger. Derive counts and exclusions from it. The summary currently hard-codes all five sample rows and the Opus narrative without reading either register.

## 5. Human verification pack

All six DOI/PMCID pairs, denominators and main cell values agree numerically with local XML. Three cases belong to the calibrated archives. The other three come from cardiology and metabolic archives. I executed the six quoted shell commands with SciPy available and checked the stdlib verifier separately with site packages disabled. The latter finished in under one second here. The shell quoting, SciPy requirement, TMPG percentages, breastfeeding statistic header, NLR rounding and Welch degrees of freedom are corrected. Both Markdown files have zero U+2014 characters. The “random noise” language is gone.

| Check | Independent results |
|---|---|
| STEMI | TMPG Pearson .163005, Fisher .180045. Other component Pearson values .152304, .278237, .233314. Marginal counts cannot recover the composite. |
| ARDS | Mortality .100622 and .150209. VAP .117155 and .178575. Oxygenation was primary. |
| Breastfeeding | Both counts exceed n. Compatible pairs (114,104) and (115,104) give Pearson .152874 and .105918. Exchanged doubled denominators give χ² = 5.556482. |
| Total efficiency | Pearson .337904, Fisher .476372. |
| Infections | UTI .096700 and .115516. Genital .187607 and .218255. Safety was secondary. |
| NLR | Independent SE check .891037 at 42 df. Welch SD check .524199 at 23.677661 df. |

Remaining corrections in `HUMAN_SPOTCHECK.md:1–12` and `verify_spotcheck_6.py:19–70` follow.

- Label L3 as the source archives' classification. The checks establish endpoint discrepancies. They do not establish six primary conclusion reversals under Test 2's definition.
- Table 3's time-by-group interaction and Table 4's baseline-adjusted ANCOVA are different tests. The .51 alone does not contradict .018. If the displayed SEs apply to the same contrast, its SE is at least .62 and the absolute t is at most .118/.62 = .190323. Use ≤ .1904. The unescaped vertical bars around t split the last Markdown row. Use `abs(t)`. Label abbreviated headers and ASCII substitutions as normalized transcriptions.
- The offline script adds VAP but still tests hard-coded constants with broad inequalities. Add the other STEMI components, exchanged-denominator statistic and covariance bound or specify the narrower script coverage. The 60-second human claim remains unmeasured.
- README lines 63–74 should identify both absolute archive roots, their `raw_sources/PMC*.xml` files and both `results/verified_findings.json` files. The summary rescans all XMLs and reads the Test 1 output. Local `raw_sources/` is empty.

**Decision.** Retain the verified arithmetic and the narrower description of the archive. Acceptance requires resolving the endpoint mismatch, correcting the mutation labels and scoring, and documenting the reviewer reconciliation before presenting those conclusions.
