# Cardiology, Stroke, Hypertension, Autoimmune & Chronic Pain Open-Access Clinical Trial Audit (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25775622.svg)](https://doi.org/10.5281/zenodo.25775622)

Automated primary-XML statistical verification across **4,496 open-access peer-reviewed clinical trials and meta-analyses** (2015 to 2026) in heart disease, stroke, hypertension, autoimmune disease, and chronic pain, paired with **750 ClinicalTrials.gov v2 API** primary-outcome checks and **blind cross-lab dual refereeing** (Claude Opus 5.6 + GPT-6.3 Astra).

![Summary Card](figures/cardio_autoimmune_rct_audit_card_v1.png)

## Audit Scope & Exact Counts

| Metric | Count |
|---|---:|
| Open-access articles indexed (5 domains x 900; retracted/errata and previously audited DOIs excluded) | 4,500 |
| Full-text JATS XML articles parsed (3,593 RCTs, 903 meta-analyses) | 4,496 |
| Outcome-table articles screened in broadened Pass 2 (4,872 tables; 2,556 Check A rows; 338 Check B rows) | 2,364 |
| ClinicalTrials.gov v2 studies checked (268 with posted results; 156 with primary P-values) | 750 |
| Screening leads (Pass 2 Level-3 candidates / Pass 1 Level-2 papers / Pass 1 Level-1 papers) | 14 / 61 / 22 |
| **Dual-refereed confirmed Level-3 primary-outcome breakdown** | **1** |
| **Dual-refereed verified Level-2 severe table-error papers** | **2** |

All three deeply audited papers returned zero Crossref retraction/erratum links and zero PubPeer comments at the time of verification (2026-12-30). These findings document objective arithmetic and reporting discrepancies in published tables; they do not allege or establish scientific misconduct.

---

## 1. Confirmed Level-3 Finding (Dual-Refereed ACCEPT)

### PMC10996115 | DOI: [10.1186/s13019-024-02699-7](https://doi.org/10.1186/s13019-024-02699-7) (PMID: 38580976)
- **Title:** *Efficacy and safety of intracoronary pro-urokinase combined with low-pressure balloon pre-dilatation during percutaneous coronary intervention in patients with anterior ST-segment elevation myocardial infarction* (*Journal of Cardiothoracic Surgery*, 2024; randomized `n = 179`: ICPpD `n = 90` vs ICP `n = 89`).
- **Verdict:** **LEVEL-3 ACCEPT** (unanimous across Claude Opus 5.6 and GPT-6.3 Astra: primary-outcome statistical support fails).
- **Finding:** Methods define the primary efficacy endpoint as a 4-part composite (`TIMI 3`, `TMPG 3`, `STR >= 70% at 30 min`, and `STR >= 70% at 90 min`) and specify two-sided Chi-square or Fisher's exact tests for nominal outcomes. Every single component is printed as `P < 0.05` in the Abstract and Table 4, yet every component recomputes as non-significant (`Pearson P = 0.152 to 0.278`; `Fisher P = 0.168 to 0.332`). Twelve-month MACE and heart failure in Table 6 also lose significance. Furthermore, the joint primary composite reported in the text (`26.2% vs 14.8%`) has **no reported P-value**, and neither percentage is mathematically achievable from `n = 90` (`23/90 = 25.6%`, `24/90 = 26.7%`) or `n = 89` (`13/89 = 14.6%`, `14/89 = 15.7%`).

| Endpoint (ICPpD `n=90` vs ICP `n=89`) | Published Counts | Printed P | Pearson P | Fisher P | Yates P | Recomputed RR (95% CI) |
|---|---|---:|---:|---:|---:|---|
| TMPG 3 after PCI (Abstract) | 70/90 vs 61/89 | 0.013 | 0.163005 | 0.180045 | 0.220081 | 1.1348 (0.9489 to 1.3571) |
| STR >= 70% at 30 min (Abstract) | 31/90 vs 24/89 | 0.047 | 0.278237 | 0.331663 | 0.356383 | 1.2773 (0.8184 to 1.9935) |
| STR >= 70% at 90 min (Abstract) | 36/90 vs 28/89 | 0.044 | 0.233314 | 0.275681 | 0.300243 | 1.2714 (0.8543 to 1.8921) |
| TIMI 3 flow after PTCA | 72/90 vs 63/89 | 0.017 | 0.152304 | 0.168098 | 0.208448 | 1.1302 (0.9546 to 1.3379) |
| 12-month MACE (Table 6) | 23/90 vs 32/89 | 0.036 | 0.131589 | 0.146652 | 0.177130 | 0.7108 (0.4547 to 1.1110) |
| 12-month Heart failure (Table 6) | 19/90 vs 27/89 | 0.039 | 0.157840 | 0.174351 | 0.214563 | 0.6959 (0.4188 to 1.1563) |

- **Required Disclosures:** The full 3x2 distribution for 90-min STR is significant (`Pearson P = 0.031324`, driven by fewer `STR < 30%` patients: `5/90` vs `16/89`), and several continuous outcomes (`LVEF`, `CTFC`) recompute as significant. However, Table 4 prints separate P-values for every row, complementary baseline rows (`Male`/`Female`, `Killip I`/`II-IV`) print contradictory P-values, and the primary-outcome statistical support in the Abstract fails.

---

## 2. Verified Level-2 Findings (Material Table Errors Without Proven Primary Reversal)

### PMC12870050 | DOI: [10.1186/s12871-025-03588-9](https://doi.org/10.1186/s12871-025-03588-9) (PMID: 41491434)
- **Title:** *Individualized intraoperative blood pressure control with norepinephrine reduces kidney injury biomarkers but not creatinine-defined acute kidney injury in older patients with hypertension undergoing major abdominal surgery* (*BMC Anesthesiology*, 2026; randomized 82/84, analyzed `n = 144`: 74 vs 70).
- **Verdict:** **LEVEL-2 VERIFIED** (reclassified from Level-3 on dual-referee consensus).
- **Finding:** The primary AKI outcome (`10/74` vs `10/70`, printed `RR = 0.95 [0.42 to 2.13]`, `P = 0.893`) reproduces cleanly as null. However, Table 4 secondary outcomes contain severe arithmetic errors:
  - `UCS < 3.5` (`57/148` vs `40/140` pooled measurements, 2 timepoints per patient) prints unadjusted `RR = 0.45 (0.34 to 0.56)`, `P < 0.01`, whereas crude recomputation gives **`RR = 1.3480 (0.9674 to 1.8782)`**, `Pearson P = 0.074376` (`Fisher P = 0.081655`; within-patient pairing increases P further). Moreover, the text reports individualized-arm medians of `2.3 (IQR 1.8-3.4)` and `3.3 (IQR 1.8-4.0)`, which mathematically require at least `74` measurements `< 3.5` rather than `57`.
  - `Pneumonia` (`7/74` vs `12/70`) prints `RR = 0.33 (0.15 to 0.87)`, `P < 0.01`, whereas crude recomputation gives **`RR = 0.5518 (0.2305 to 1.3211)`**, `Pearson P = 0.173306`, `Fisher P = 0.220375`.
  - `Phentolamine use` (Table 3: `13/74` vs `7/70`) prints `P < 0.01` vs `Pearson P = 0.189375`, `Fisher P = 0.231870`.

### PMC11520686 | DOI: [10.1186/s12893-024-02604-y](https://doi.org/10.1186/s12893-024-02604-y) (PMID: 39472848)
- **Title:** *Effect of multimodal opioid-sparing anesthesia on intestinal function and prognosis of elderly patients with hypertension after colorectal cancer surgery* (*BMC Surgery*, 2024; randomized 40/40, analyzed `n = 72`: 36 vs 36).
- **Verdict:** **LEVEL-2 VERIFIED** (reclassified from Level-3 on dual-referee consensus).
- **Finding:** In Table 4, `Preoperative CRP` (`28.58 +/- 13.85` vs `60.62 +/- 16.76`, `n = 36` per arm) prints `t = -0.633, P = 0.529` (claimed baseline equivalence), whereas exact independent-samples recomputation yields **`t = -8.8418, Student P = 5.1578e-13 (Welch P = 6.8370e-13)`**. `Postoperative CRP` (`30.56 +/- 12.57` vs `77.25 +/- 24.51`) prints `t = -3.361` vs recomputed **`t = -10.1701, Student P = 1.9724e-15`**. In the same table, `Preoperative WBC` prints `P = -3.377` while `Postoperative WBC` prints `t = 0.169`, consistent with a diagonal `t`/`P` typesetting cell swap. Principal intestinal-recovery endpoints reproduce.

---

## Reproducibility

```bash
python3 code/verify_findings.py
```

All raw primary JATS XMLs for the verified papers are preserved in `raw_sources/xml/`, full blind referee reports are preserved in `results/referee_opus56.md` and `results/referee_astra.md`, and machine-readable outputs are in `results/verified_audit_report.json`.
