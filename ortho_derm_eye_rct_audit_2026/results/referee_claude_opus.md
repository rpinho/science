All three forks have completed and all recomputations match. Let me compile the final referee report.

---

# Independent Blind Referee Report — Factory 101, Wave 2, Lane 8

**`ortho_derm_eye_rct_audit_2026` · 29 December 2026**

---

## 1. Level-3 Paper Verification

### PMC10386671 (ACL rehabilitation · Table 2)

**Metadata** — All confirmed from XML DOM:

| Field | Claimed | Verified |
|---|---|---|
| DOI | 10.1186/s12891-023-06735-w | MATCH |
| PMID | 37516871 | MATCH |
| Year | 2023 | MATCH |
| Journal | BMC Musculoskeletal Disorders | MATCH |
| Corresponding author | Arezoo Abasi, `[redacted - see original publication]` | MATCH (from `<contrib corresp="yes">`) |

**Table 2 structure** — Confirmed: label "Table 2" (id=Tab2), caption "Changes in variables within and between the Wii and CL groups pre- and post-intervention", headers with "Mean ± SD", footnote **a** = "Significant difference between groups (independent sample t-test) post-intervention". All 4 flagged rows are primary/main outcomes per the abstract.

**Independent recomputation** (my scipy output vs. report):

| Row | Student t (18 df) | Student p | Welch df | Welch p |
|---|---|---|---|---|
| MSEBT anterior | 0.3186 | 0.75368 | 15.389 | 0.75430 |
| MSEBT posteromedial | 0.2554 | 0.80135 | 17.993 | 0.80135 |
| Hop distance | 0.00236 | 0.99814 | 17.972 | 0.99814 |
| Hop time | −0.7216 | 0.47979 | 17.836 | 0.47987 |

All match the report to full precision. The rounding-sensitivity lower bound (0.479 for the hop-time row) far exceeds every printed p. **Confirmed: the four post-treatment comparisons fail the authors' specified independent t-test.**

### PMC11490515 (Hip arthroplasty · Table 2)

**Metadata** — All confirmed from XML DOM:

| Field | Claimed | Verified |
|---|---|---|
| DOI | 10.1007/s00264-024-06289-z | MATCH |
| PMID | 39243289 | MATCH |
| Year | 2024 | MATCH |
| Journal | International Orthopaedics | MATCH |
| Corresponding author | Michael Axenhus, `[redacted - see original publication]` | MATCH (from `<contrib corresp="yes">`) |

**Arithmetic contradiction** — Confirmed directly from XML cell values:
- Zone 2, 6 yr: 3D − Standard = 11.2 − (−11.3) = **+22.5**, not −0.1 as printed
- Zone 4, 10 yr: 9.9 − (−4.1) = **+14.0**, not −5.8 as printed

**Independent recomputation:**

| Row | Student t (36 df) | Student p | Welch p |
|---|---|---|---|
| Zone 2 (as printed) | −11.178 | 2.92 × 10⁻¹³ | 3.98 × 10⁻¹³ |
| Zone 4 (as printed) | −5.903 | 9.37 × 10⁻⁷ | 9.77 × 10⁻⁷ |
| Zone 2 (if 3D = −11.2) | — | 0.9607 | 0.9607 |
| Zone 4 (if 3D = −9.9) | — | 0.0195 | 0.0195 |

All match the report. The combined 10-year row (−17.7% vs −5.7%) confirmed from XML — overall advantage for 3D implant preserved. **The report's framing as a zone-level arithmetic/sign breakdown with explicit scope caveat is scientifically accurate and defensible.**

NCT01319227: `hasResults: false`, 0 posted primary results — confirmed.

## 2. Level-2 Papers — All 6 Spot-Checked

| Paper | Key claim | Recomputed | Match |
|---|---|---|---|
| PMC10334586, Table 4 | Quadriceps 48h: Student p = .26459 | 0.26459 | YES |
| PMC12921040, Table 3 | QoL: SD×100 → p = .537 / .231 | 0.5370 / 0.2306 | YES |
| PMC13746650, Table 4 | ΔNK change: Student p = .000990 | 0.000990 | YES |
| PMC12182778, Table 2 | Fisher p for 6/40 vs 0/40 = .02555 | 0.02555 | YES |
| PMC12287057, Table 2 | Fisher p for 0/43 vs 3/35 = .086 | 0.08603 | YES |
| PMC8247421, Table 2 | CI (−2.95, −0.20) vs estimate +1.6 | Registry confirms −1.6 | YES |

All XML cell values, table structures, headers, footnotes, and abstract quotes verified against raw sources.

## 3. Reproducibility

`python3 code/reproduce_all.py` exits **0**: "4314 papers, 1199 registry responses, 8 retained papers. Offline checks passed."

## 4. Integrity & Neutrality

**Retractions/errata:** All 8 papers (+ 1 reviewed exclusion PMC12653538) show 0 retractions, 0 expressions of concern, 0 errata/corrections in both Crossref and PubMed. PubPeer API returned HTTP 404 and search pages required browser challenges — **honestly disclosed** in both the report and integrity file.

**DOI exclusion check:** 0 of 8 DOIs appear in `ALREADY_AUDITED_OR_POSTED_DOIS.txt`.

**Sensationalist language scan:** Zero instances of "smoking_gun", "fraud", "busted", "exposed", "fake", "fabricated", "falsified", "manipulated", "misconduct", "bogus", "rigged", or "tampered" in either `audit_report.md` or `verified_findings.json`. Language is strictly neutral throughout.

## 5. Minor Observations (non-blocking)

- The report correctly notes the internal space in PMC10386671's hop-distance p-value ("0. 017a"), preserved faithfully from the XML source.
- Corpus balance disclosure (68% orthopedics) is transparent and appropriate.
- The registry section's denominator clarification (1,522 cached vs. 1,200 final) prevents misinterpretation.

---

`VERDICT: ACCEPT`
