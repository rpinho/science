Five of the six Round-1 revisions are resolved, but #5 is not. I re-ran `05_verify_smoking_guns.py` in a scratch directory. It passes and reproduces the JSON byte for byte. I changed no project files.

| # | Revision | Status | Evidence |
|---|---|---|---|
| 1 | SG4 to Level 2 | **Resolved** | It is Level 2 in the script, JSON, README and card, with the split verdict and the significant ASI-iAUC contrasts disclosed. |
| 2 | SG2 rewritten | **Resolved** | It is now an n=17 vs n=30 discrepancy at Level 2. Carlisle, randomization failure and intent appear only as disclaimers. All 26 rows are parsed, including LH/FSH. |
| 3 | SG3 limited to NLR | **Resolved** | MDA is withdrawn and catalase excluded, with correct reasons. |
| 4 | 3-level taxonomy | **Resolved** | Defined in the README, script and JSON. |
| 5 | Zero hardcoded table values | **Not resolved** | See below. |
| 6 | No intent wording | **Resolved** | README, JSON and card are clean. Optional: rename "Null-Hiding" and `ctgov_null_primary_spin` in `03_ctgov_switch_audit.py`. |

**Why #5 fails**
- **Typed-in finding:** SG1, SG3, tirzepatide and exenatide do parse their sources. `L2_DAPA_EKIR_2026` is a literal string in `main()`, including its counts, percentages, reported p and all three recomputed p-values. The script never opens `PMC13200013.xml`. I checked the numbers against the XML and they are correct, but the script does not verify them.
- **Typed-in counts:** `94`, `2`, `14` and `80` are literals. The 94 is reproducible from unique DOIs in `ncbi_xml_findings.jsonl`. I found no per-paper list behind 14 and 80; only 3 of the 14 Level-2 findings are itemized.
- **False README claims:** "every statistic below is parsed directly" and "zero hardcoded numbers" are therefore untrue. The script also does not compute the NLR ANCOVA p≈0.30, the n=16 granularity checks or the weight-loss effect.

**Required fixes**
1. Add a parser function for PMC13200013, with a source hash and computed p-values. Label the arms: it is **control** 16/37 vs **dapagliflozin** 7/31, and the README currently gives no arm labels.
2. Compute 94 and the level counts from a saved per-paper classification file, or drop the 14 and 80.
3. Limit the README claim to what the script computes, and credit the remaining figures to the referee reports.
4. Reconcile the linked-article count: 1,982 in the README, 1,984 in the JSON. The gap matches the two XML download failures, so "audited" should probably read 1,982.
5. Correct the card's "25/26 P-VALUES FIT n = 17, NOT 30". Age and WHR fit both sizes, so only 23 rows exclude n=30. Use "23/26 fit n = 17, not 30", and fix the matching "23 to 25 … rather than n = 30" in the README.

The two Level-3 findings stand, and none of these fixes should change a classification.

VERDICT: REVISE
