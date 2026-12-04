# Experiments log

Every run and every submission, newest block on top. CV = official nNSE (`rnNSE.score`) on lite truth of the held-out scenario, both grids NN-upscaled to 192×288 (`common.score_indices`); higher is better. Default hold-out SSP3-7.0, trained on hist + SSP1-2.6 + SSP5-8.5.

### 12-04 23:18-23:24 IST: B1 fails the second hold-out; not submitted
- **CV hold=SSP1-2.6, K=16: nNSE -0.20157**, GMST rmse 0.709 K (vs 0.178 K on SSP3-7.0). Every index negative (TXx -0.389, SU -0.386, TR -0.489, WSDI -0.513). The forcing -> GMST ridge extrapolates badly to the low scenario: it has no thermal inertia, so it reads falling CO2 / aerosol paths as cooling.
- **SSP2-4.5 GMST path of the B1 file:** 287.45 K in 2015, 289.00 K in 2100. Training scenarios (11-yr smoothed) all start at 287.62-287.77 K in 2015-24, so B1 starts ~0.25 K too cold; the 2100 level lies between SSP1-2.6 (288.15) and SSP3-7.0 (289.98), plausible. (`research/gmst_check.py`)
- **Verdict:** B1 fails the submission gate (RULES.md, "Submission policy" point 1). `subs/analog_K16_s11_l1.parquet` stays unsubmitted; ledger row 1 withdrawn.
- Next: B2 = the same analog resampler driven by a GMST model with inertia (two-box impulse response on an effective forcing, fitted jointly on hist -> each SSP as one continuous run), which must pass both hold-outs.

### 12-04 22:50–23:25 IST: setup and baseline B1 (analog resampling)
- Setup: lite data downloaded (766 MB zip, unzipped to `data/lite/`), official repo cloned to `external/ClimX` (MIT), venv `.venv` (Py 3.13, xclim 0.59.1), competition pages saved to `docs/`. Leaderboard on 12-04: top 0.1246, ~10 teams at 0.107–0.111. Limit: 1 submission/day.
- Truth indices SSP3-7.0 (lite): 16 s via the official code.
- **B1 `src/analog.py`**: forcings → ridge → smoothed (11-yr) global-mean tas; per target year the K nearest-GMST training years give realizations 1…K of the daily fields; indices averaged over realizations. GMST rmse on held-out SSP3-7.0: 0.178 K.

| run | K | smooth | CV (hold 370) | TXx | TNn | SU | TR | FD | ID | WSDI | CSDI | GSL | Rx5day | CDD | CWD | R95p | R10mm | SDII | time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 4 | 11 | 0.08315 | .314 | .165 | .288 | .274 | .153 | .122 | .488 | −.079 | .028 | −.102 | −.087 | −.103 | −.048 | −.090 | −.075 | 62 s |
| B1 | 16 | 11 | **0.14490** | .372 | .229 | .329 | .323 | .224 | .183 | .526 | .001 | .057 | −.015 | −.023 | −.032 | .025 | −.017 | −.007 | 192 s |
