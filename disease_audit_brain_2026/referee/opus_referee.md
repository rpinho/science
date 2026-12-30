**All 14 papers contain a real misprint, but only 6 records are correct as filed.** Seven need rewording and one should be rejected. Three "false significance" claims (BR-01, 03, 04) are contradicted by the papers' own tables.

**Provenance:** the DOI, journal, title and XML SHA-256 match the raw XML for all 14. The key printed numbers are there too, though the BR-02 and BR-07 quotes are abridged. I did not open `referee/`.

## Per-case verdicts

| Case | Verdict | Independent check | Attempt to break it |
|---|---|---|---|
| BR-01 | **REJECT as filed** | F(2,162)=2.162 gives p=0.118 | **Table 2 prints F=3.240, p=0.026 for this same test**, and 3.240 gives p=0.042, still significant. The paper uses median p-values over 5 imputed datasets, so p need not follow from the printed F. The T1–T3 stress contrast is also significant (p=0.007). Only a text/table F mismatch survives. |
| BR-02 | **CAVEAT** | t(69)=9.693 gives p≈10⁻¹⁴; t(47)=−2.2827 gives p=0.027, not 0.001 | Both χ² p-values are correct at df=2 (0.0232 and 0.0022). The brackets appear to hold model parameter counts, so delete the "recomputed" 0.675 and 0.198. t=0.693 gives p=0.491, a dropped-digit typo. No significance decision changes. |
| BR-03 | **CAVEAT** | F(1,74)=0.22 gives p=0.640 | The effect is real: Table 3 gives p=0.002, d=0.58, CI −0.55 to −0.13. That CI implies F≈10.4, which supports a typo for 10.22. "False significance" is wrong. |
| BR-04 | **CAVEAT** | F(1,41.89)=2.30 gives p=0.137 | Table 3 gives the interaction as t=2.67, p=0.011, CI 0.01 to 0.05. t²=7.13 gives p=0.011, so the interaction is significant. The main-effect F was probably pasted in. "False significance" is wrong. |
| BR-05 | **CONFIRM** | HR 1.01 lies outside 0.53–0.92, and p=0.99 contradicts that CI | Rounding cannot explain it. The likely typo is 0.92 for **1.92**: √(0.53×1.92)=1.009, p≈0.98. HR, p and conclusion stand. |
| BR-06 | **CONFIRM** | aHR 1.38 is below the lower bound 1.52 | The CI is identical to the diabetes CI just before it. This is a review misquoting Giang et al., not an error in primary data. I did not check the Giang paper. |
| BR-07 | **CAVEAT** | Energy OR 1.003 has CI 0.001–0.004; iron OR has a negative CI | These are log-odds CIs. Exponentiated, they are 1.001–1.004 and 0.68–0.98, and both p-values hold. **The record is wrong about Table 7**, which prints the iron CI correctly as 0.68–0.98. Only energy is wrong in both places. These results are not in the Abstract, so "headline" is also wrong. |
| BR-08 | **CONFIRM** | CI 1.91–1.04 is inverted and excludes 0.97 | Table 3 has the correct 0.91–1.04 (p=0.41). The Results text has a second typo, 0.96–1.04. The conclusion is unaffected; the record should say so. |
| BR-09 | **CONFIRM** | 114/178=64.0%, not 69.0%; the column sums to 105% | Missing data cannot explain it, since 64+114=178. It is a one-digit typo, and the total row is correct. |
| BR-10 | **CONFIRM** | 9+23=32, above 23; 60.9% means 14 | The total should be 25 women, not 24. The text's 73.9% is 34/46, which is 11+**23**, so the bad count probably carried into the text. |
| BR-11 | **CAVEAT** | 21+79 and 28+72 both sum to 100 under n=91 headers | Every categorical row uses N=100. The paper states 200 patients randomized 1:1 and uses /100 for adverse events. This is a wrong header, not impossible data, and "without disclosure" is overstated. |
| BR-12 | **CONFIRM** | 17+9=26, above 25; males total 28, not 27 | 65%/35% are correct for n=26, and hand dominance is also 25+1=26. Group I was therefore tabulated at n=26, which is stronger than a typo. |
| BR-13 | **CAVEAT** | 25.003 is impossible at n=27; the smallest n is 286 if rounded, 251 if truncated | 675/27=25.000, so a stray digit is likely, and the impact is trivial. The record missed that the other arm also fails: 25.41 at n=26. **The PubPeer claim is unsupported** (see below). |
| BR-14 | **CAVEAT** | 43.13 at n=19 and 40.31 at n=21 both fail | Undisclosed missing data is likely. Both baseline BDI means fit n=16, and all four HAM-A means fit n=15 but fail at 19/21. Post-treatment BDI fits n=14 as well as 19/21, so "match exactly" proves little. The cytokine t(25) implies 26 pairs, not 40. Say "incompatible with the stated n", not "impossible". The IL-17F "decrease" (26.60 to 40.05) is a real error. |

**Tally:** 6 CONFIRM, 7 CAVEAT, 1 REJECT.

## Problems in the evidence bundle
- **PubPeer:** all 17 saved lookups failed with HTTP 405. The "6 comments" for BR-13 is hardcoded in `scripts/04_build_verified_bundle.py:39`, with no saved response. Nothing shows those comments concern the MMSE score. `pubpeer_found: false` on the other 13 means "not checked".
- **Tables not compared:** BR-01, 03, 04 and 07 were filed without reconciling the text against the paper's own tables.

## Stronger lead in BR-13
In Table 6 (heart rate), all five printed 95% CIs reproduce to within 0.01 using **n=30 per arm**. None reproduce at the stated 27/26. All ten means also fit n=30, allowing truncation and assuming whole-number heart rates. The paper randomized only 58 patients, so this matters more than the MMSE digit. It needs its own check before anyone claims it.

## Top 3
None of these overturns a paper's conclusion.
1. **BR-08:** an impossible CI for a primary outcome, in the Abstract of a study of about 2 million patients.
2. **BR-05:** the printed CI falsely implies a significant protective effect of EPA in a dementia cohort.
3. **BR-10:** an impossible sex count in a randomized arm, which probably also corrupted the Results text.

## Required before acceptance
1. Withdraw BR-01, or refile it as a text/table mismatch (2.162 vs 3.240).
2. Remove "false significance" and "decision error" from BR-02, 03 and 04, and delete the χ² recomputations in BR-02.
3. Correct the Table 7 claim in BR-07, and reword BR-11 and BR-14.
4. Remove the PubPeer claim or save evidence for it, and mark the other lookups as failed.
5. State in each record whether the paper's conclusion survives.

Only 6 cases are confirmed as filed, below the threshold of 10, and one false positive was in the set.

**VERDICT: REVISE**
