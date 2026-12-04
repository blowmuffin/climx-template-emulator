# Experiments log

Every run and every submission, newest block on top. CV = official nNSE (`rnNSE.score`) on lite truth of the held-out scenario, both grids NN-upscaled to 192×288 (`common.score_indices`); higher is better. Default hold-out SSP3-7.0, trained on hist + SSP1-2.6 + SSP5-8.5.

### 12-05 01:00-01:40 IST: first submission (-0.496), driver with memory, array core, calendar quirk

**Submission 1** (user: "make a submission rn"; the slot would have expired at 05:30): `subs/analog_K16_s11_l1.parquet` (B1, lite, NN-upscaled), SHA-256 a1bd134d1c46c829dc9acea593305447f99ce0eefc6dc33b88a43176929cbf76, ref 59360242, uploaded 01:02 IST. **Public -0.49641** (ledger row 2 predicted -0.30, band -0.55 to -0.05). Lite output is worthless on the LB, as measured in F5.

**Warming-level driver** (`src/driver.py`, inputs `cache/annual.npz`): effective forcing (standard GHG expressions + SO2 log term) -> five response boxes (2, 8, 30, 120, 500 yr, q >= 0). Hold-out error against the held-out scenario's 21-yr smoothed GMST, K:

| variant | hold 126 | hold 370 | hold 585 |
|---|---|---|---|
| B1 ridge (no memory) | 0.709 (11-yr) | 0.18 | n/a |
| boxes, linear CO2 forcing | 0.275 | 0.068 | 0.143 |
| **boxes + c2 (response per unit CO2 forcing grows with level), chosen** | **0.142** | **0.041** | **0.079** |
| same, hist weight 0.3 | 0.126 | 0.052 | 0.064 |

All-scenario fit: SSP2-4.5 GMST 287.45 (2015), 288.39 (2050), 288.99 (2100). Variants in `research/driver_variants.py`. All SSPs sit ~0.1 K above the fit in 2015-24 (shared initial state, see F9).

**Lite hold-out, K nearest warming-level analog years (official index code, `src/emu.py`, 2100 padded to 365 days):** hold 370: K=16 0.155 (no shift) / 0.154 (monthly shift), K=32 0.167; hold 126: K=32 -0.025 (B1: -0.202).

**Array core** (`src/core.py`, `src/fastidx.py`, `src/lite.py`, `research/lite_cv.py`): torch re-implementation of the 15 indices, **identical to the official code on lite SSP3-7.0 truth (0 of 18,576 cell-years differ on every index; thresholds equal to 1e-13)**, `research/check_fastidx.py`; scorer for cell vectors identical to the official metric to 6 decimals (`research/check_scorer.py`). First run, hold 370, K=32, mean+spread response, 2100 with 364 days: **0.232** (GSL 0.68, SU 0.49, TR 0.47). The gain over 0.167 is the 364-day final year (F8).

**Kaggle:** private kernels `ayushkasare/climx-store-a` (hist 1961-2014 + SSP1-2.6) and `-b` (SSP3-7.0 + SSP5-8.5) repack the full-res files (public mirror `dtdoww/climx-full-resolution-data`, checked by SHA-256 against Hugging Face) into land-cell arrays (27,871 scored cells; uint16 temperatures at 0.005 K, float16 pr in mm/day) plus every 4th year for the unscored cells. v1 failed (no cftime on the image: decode the noleap calendar by hand); v2 pushed 01:28, running at 01:38.

**Community** (`docs/COMMUNITY.md`, Sonnet subagent, the user's instruction): see LESSONS F7.


## 12-04 23:18-23:24 IST: B1 fails the second hold-out; not submitted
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
