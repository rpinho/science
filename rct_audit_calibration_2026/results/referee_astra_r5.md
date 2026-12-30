# Independent referee report, Round 5

**ACCEPT**

All four Round 4 items are resolved. I traced the numerical labels in `code/render_card.py` to `results/calibration_summary.json` and inspected the rendered text before and after changing a temporary copy of the summary.

| Label | Source in the renderer | Result with changed inputs |
|---|---|---|
| Five class sizes | Lines 70–74 use each v1 `by_class[key]["n"]` for the shared v1/v2 sample. | The five labels showed 11, 12, 13, 14 and 15 in the correct rows. |
| Overall recall | Line 75 uses `n_mutated`. | The label showed `n=65`. |
| Lower Test 2 title | Line 154 uses `n_sampled`, matching line 108. | Both headings showed `N = 51`. |
| Astra callout and control footnote | Line 114 uses the Astra sensitivity and full results. Line 163 uses v2 `fp` and `n_controls`. | The callout changed from 7–11/50 to 8–12/51, with 16%–24% and interval limits of 7.0%–37.5%. The footnote changed from 1/50 to 3/53. |

The renderer omits the fixed `p=3.52` and `PMC10553160` details, as Round 4 allowed.

## PNG verification

`figures/calibration_card_v1.png` is newer than both the renderer and the summary. I rendered the unchanged summary in a temporary directory and converted the raw PNG to an indexed palette with FFmpeg (`palettegen` and `paletteuse=dither=none`). The resulting 1600 × 1200 PNG matched the published file byte for byte.

Both files have SHA-256 `1854fff6fa7ed8ec940bd929728337acec278c2ad648873121001c2c29db667a`.
