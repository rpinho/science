**Item 2 (BR-01): PASS**
- No "parameter" or "bracket" wording remains in the results JSONs, `summary_table.csv`, README, REPORT, or the bundle and card scripts.
- `verified_findings.json:9` now says only that the two chi2 values are excluded because contrast df=2 reproduces both printed p-values.
- I recomputed this at df=2: 7.527 gives p = 0.0232 (printed 0.023), and 12.281 gives p = 0.00215 (printed 0.002).

**Item 6 (PubPeer receipt): PASS**
- `pubpeer_raw_receipt.json` holds the POST endpoint, HTTP 200, UTC timestamp `2026-12-30T00:45:48Z`, all 17 queried DOIs and the response JSON.
- `03_verify_external.py` sets `status: "ok"` only after `isinstance(feedbacks, list)`; any other HTTP 200 JSON object becomes `malformed_body`.
- BR-12's count of 6 comes from saved data (`04_build_verified_bundle.py:216,231`), and the hardcoded prose is gone from the script.
- Receipt, `external_verification.json` (17/17) and `verified_findings.json` (13/13) agree on every count.

Non-blocking: README and REPORT still hand-type the "6 PubPeer comments" and "12/13" figures. They match the receipt today, so recheck them if script 03 is rerun.

VERDICT: ACCEPT
