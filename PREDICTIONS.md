# PREDICTIONS.md — the prediction ledger

Every expected public score is written here **before** the upload, with the method behind it; the result and one line on what it taught come after. The leaderboard only chooses between code-built candidates (RULES N3).

| # | When (IST) | File | Method | Predicted | Result | Hit | What it taught |
|---|---|---|---|---|---|---|---|
| 1 | 12-04 23:20 | `subs/analog_K16_s11_l1.parquet` (B1, lite, NN-upscaled) | judgement from lite CV 0.145 (hold-out SSP3-7.0, lite truth): full-res truth carries more local variability that a lite emulator cannot see, so lower | 0.08 (band 0.04–0.12) | withdrawn 12-04 23:24: failed the SSP1-2.6 hold-out (-0.20) and starts 0.25 K too cold | — | a gate on one hold-out is not enough; and the prediction itself was mis-founded: a lite NN-upscaled file would likely score negative (LESSONS F5, M1) |
