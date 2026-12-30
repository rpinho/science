## Round 2 verification — Factory 101, Wave 2, Lane 8

All three requested revisions pass verification.

| Check | Result | Evidence |
|---|---|---|
| Registry correction | PASS | `audit_ctgov.py:40` applies both required filters. Independent recomputation confirms 581 posted primary measures across 312 studies. All 1,345 comparison records match. |
| Level-3 scope | PASS | `audit_report.md:52,69` explicitly identifies both sets of examples as non-exhaustive, acknowledges additional discrepancies and limits Table 3 agreement to printed p-values. |
| Reproduction | PASS | Unmodified `python3 code/reproduce_all.py` exited **0**. All offline checks passed, and the regenerated findings were byte-identical. |
| Em dashes | PASS | `results/audit_report.md` contains exactly **0** Unicode em dashes. |

Both Level-3 and all six Level-2 findings remain substantiated. No further revisions are required.

VERDICT: ACCEPT