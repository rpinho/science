# Round 2 verification report

**All five required Round 1 revisions have been satisfactorily addressed.** Independent recalculation and offline validation confirm the revised findings.

## 1. Classification and rejection

| PMCID | Required disposition | Verified |
|---|---|---|
| PMC10710382 | Level 3 | PASS |
| PMC11069207 | Level 3 | PASS |
| PMC12667153 | Level 3 | PASS |
| PMC9631462 | Level 2 | PASS |
| PMC11183281 | Level 2 | PASS |
| PMC13032453 | Level 2 | PASS |
| PMC12217873 | Rejected and logged | PASS |

The revised totals are internally consistent.

| Classification | Findings | Papers at highest level |
|---|---:|---:|
| Level 3 | 6 | 3 |
| Level 2 | 9 | 7 |
| **Total retained** | **15** | **10** |

The additional hemoglobin finding explains the increase from five to six Level-3 findings following Round 1.

## 2. Independent statistical verification

### PMC10710382 — PASS

- Pearson χ² = 2.285714, p = 0.130570.
- Printed χ² = 2.143 implies p = 0.143222.
- Table 4 reports OR 0.289 [0.054, 1.557] and adjusted OR 0.289 [0.053, 1.568]. Both intervals include unity despite the repeated p = 0.0485.
- The README correctly identifies the three outcomes as sharing one arithmetic pattern.

### PMC11069207 — PASS

Independent enumeration confirms every material denominator reconstruction.

| Reconstruction | Pearson p |
|---|---:|
| 114/130 vs 104/128 | 0.152874 |
| 115/130 vs 104/128 | 0.105918 |
| 226/258 vs 210/258 | 0.051647 |
| 226/256 vs 210/260 | 0.018412 |

The doubled and exchanged denominators reproduce the published statistic. The README appropriately distinguishes this hypothetical reconstruction from an established explanation.

### PMC12667153 — PASS

| Outcome | Recomputed Student p | Most favorable rounding p |
|---|---:|---:|
| Hb change | 0.137119 | 0.062941 |
| RBC change | 0.443965 | 0.124618 |

Both findings survive worst-case rounding.

The primary HCT dispersion contradiction is independently confirmed.

\[
s_{\max}=\frac{2.80}{2}\sqrt{\frac{60}{59}}
=1.411815<1.505.
\]

The sharp-arm RBC change SD contradiction is also confirmed. The revised report correctly preserves the distinction between these reporting inconsistencies and the primary HCT comparison remaining statistically significant using the printed summaries.

### PMC12217873 — PASS

The candidate is absent from verified findings and explicitly recorded in `rejected_candidates.json`.

Independent reconstruction of the synthetic Mann-Whitney example gives U = 1,416, Z = −2.123198 and p = 0.033737. This supports the rejection decision while leaving the actual statistical method uncertain.

## 3. Reproducibility and editorial standards

| Check | Result |
|---|---|
| Full offline validation | PASS |
| Two deterministic reconstructions | PASS |
| Byte equality with archived findings | PASS |
| Byte equality with archived validation | PASS |
| All ten retained XML hashes | PASS |
| Em dashes across all five revised files | **0** |
| Neutral scientific language | PASS |
| Appropriate qualification of clinical uncertainty | PASS |

The reconstruction produced the archived SHA-256 digest exactly.

`eb4a7524672697484ba6cef11ac4155ec8d1e5653a5715da5175ad7567aafd15`

Validation was executed with output writes redirected to memory to preserve the read-only workspace. Publication-status verification remains limited to the archived checks.

## 4. Final determination

The revised audit satisfies all five Round 1 requirements. The classifications, statistical calculations, rejection record, reproducibility checks and scientific framing are consistent with the available evidence.

**No further required revisions identified.**

VERDICT: ACCEPT
tokens used
57,316
# Round 2 verification report

**All five required Round 1 revisions have been satisfactorily addressed.** Independent recalculation and offline validation confirm the revised findings.

## 1. Classification and rejection

| PMCID | Required disposition | Verified |
|---|---|---|
| PMC10710382 | Level 3 | PASS |
| PMC11069207 | Level 3 | PASS |
| PMC12667153 | Level 3 | PASS |
| PMC9631462 | Level 2 | PASS |
| PMC11183281 | Level 2 | PASS |
| PMC13032453 | Level 2 | PASS |
| PMC12217873 | Rejected and logged | PASS |

The revised totals are internally consistent.

| Classification | Findings | Papers at highest level |
|---|---:|---:|
| Level 3 | 6 | 3 |
| Level 2 | 9 | 7 |
| **Total retained** | **15** | **10** |

The additional hemoglobin finding explains the increase from five to six Level-3 findings following Round 1.

## 2. Independent statistical verification

### PMC10710382 — PASS

- Pearson χ² = 2.285714, p = 0.130570.
- Printed χ² = 2.143 implies p = 0.143222.
- Table 4 reports OR 0.289 [0.054, 1.557] and adjusted OR 0.289 [0.053, 1.568]. Both intervals include unity despite the repeated p = 0.0485.
- The README correctly identifies the three outcomes as sharing one arithmetic pattern.

### PMC11069207 — PASS

Independent enumeration confirms every material denominator reconstruction.

| Reconstruction | Pearson p |
|---|---:|
| 114/130 vs 104/128 | 0.152874 |
| 115/130 vs 104/128 | 0.105918 |
| 226/258 vs 210/258 | 0.051647 |
| 226/256 vs 210/260 | 0.018412 |

The doubled and exchanged denominators reproduce the published statistic. The README appropriately distinguishes this hypothetical reconstruction from an established explanation.

### PMC12667153 — PASS

| Outcome | Recomputed Student p | Most favorable rounding p |
|---|---:|---:|
| Hb change | 0.137119 | 0.062941 |
| RBC change | 0.443965 | 0.124618 |

Both findings survive worst-case rounding.

The primary HCT dispersion contradiction is independently confirmed.

\[
s_{\max}=\frac{2.80}{2}\sqrt{\frac{60}{59}}
=1.411815<1.505.
\]

The sharp-arm RBC change SD contradiction is also confirmed. The revised report correctly preserves the distinction between these reporting inconsistencies and the primary HCT comparison remaining statistically significant using the printed summaries.

### PMC12217873 — PASS

The candidate is absent from verified findings and explicitly recorded in `rejected_candidates.json`.

Independent reconstruction of the synthetic Mann-Whitney example gives U = 1,416, Z = −2.123198 and p = 0.033737. This supports the rejection decision while leaving the actual statistical method uncertain.

## 3. Reproducibility and editorial standards

| Check | Result |
|---|---|
| Full offline validation | PASS |
| Two deterministic reconstructions | PASS |
| Byte equality with archived findings | PASS |
| Byte equality with archived validation | PASS |
| All ten retained XML hashes | PASS |
| Em dashes across all five revised files | **0** |
| Neutral scientific language | PASS |
| Appropriate qualification of clinical uncertainty | PASS |

The reconstruction produced the archived SHA-256 digest exactly.

`eb4a7524672697484ba6cef11ac4155ec8d1e5653a5715da5175ad7567aafd15`

Validation was executed with output writes redirected to memory to preserve the read-only workspace. Publication-status verification remains limited to the archived checks.

## 4. Final determination

The revised audit satisfies all five Round 1 requirements. The classifications, statistical calculations, rejection record, reproducibility checks and scientific framing are consistent with the available evidence.

**No further required revisions identified.**

VERDICT: ACCEPT
