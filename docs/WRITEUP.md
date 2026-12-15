# ClimX main track: template-mapping emulator (public score 0.10526)

Draft written 2026-12-15. Team of one, working with Claude Code. Rank about 55 of 470 on the public board at the time of writing.

## Summary

The emulator is not a neural network. For every target year of SSP2-4.5 it takes real daily fields of training years that sit at a similar global warming level, moves them to the target year's level with a per-cell, per-month response fitted on the training data, computes the 15 indices for each such member with the official definitions, and averages the members with equal weight. Everything runs at the native 192×288 grid. No index map is predicted, corrected or smoothed.

The best file (`native_K160_v19mix`, 0.10526) pools the realizations of two template pools, one starting in 1961 and one in 1850: 160 + 160 temperature members and 200 + 200 rain members per target year, all with equal weight. The best single-pool file (`native_K160_v14k`, 0.10524) uses the 1961 pool alone.

## Why this design

Three facts about the task decided the design (details in `docs/PROBLEM.md`):

1. The truth is one realization of a noisy model. The best a deterministic answer can do is the *expected* index per cell given the forcing, so the lever is a mean over many plausible realizations.
2. The score is a per-cell normalized NSE, so a constant bias in a cell costs far more than a missing trend.
3. A model on the 16× coarsened lite grid, upscaled to the full grid, scores negative (our first upload: −0.496). Only full-resolution daily fields are worth submitting.

Real training years as templates keep the day-to-day structure, the spatial fields and the links between `tas`, `tasmax`, `tasmin` and `pr` exactly as the climate model made them. The response only has to carry a template a short distance in warming level (0.3 to 0.4 K on average).

## Method

1. **Warming level of each year from the forcings** (`src/driver.py`). Effective forcing from the greenhouse-gas concentrations and a logarithmic SO2-emission term, passed through five response boxes with time scales from 2 to 500 years. Fitted on the annual global-mean `tas` of the historical run and SSP1-2.6, 3-7.0 and 5-8.5. The first two SSP years carry the anomaly shared by all runs that branch from the same 2014 state.
2. **Template pool.** Training years with 365 days from historical 1961–2014 and the three SSPs. For each target year the K pool years nearest in warming level are the members' templates; a template's own level is the fit plus a 5-year running mean of that run's residual.
3. **Temperature mapping** (`src/core.py`). Per land cell and calendar month, the mean and the log of the within-month spread are linear in the warming level. A template day `x` at level `g_i` becomes `mu(g_i) + 0.9·(mu(g_y) − mu(g_i)) + (x − mu(g_i))·exp(s(g_y) − s(g_i))` at the target level `g_y`. The factor 0.9 on the mean shift was chosen on held-out scenarios.
4. **Pool centring.** Half of the members' mean monthly residual against the fitted mean is removed, so the member mean sits closer to the expected state at the target level.
5. **Precipitation** by quantile-delta mapping: seasonal quantiles are linear in the warming level and each template rain day is scaled by the change of its own quantile, at strength 0.8. The rain path uses 200 members.
6. **Saturated cells.** In cells where a day-count index (growing season length, summer days, tropical nights, frost days, ice days) sits at its limit in almost every year, the rare template days that break the limit are moved just across the threshold in the daily fields, so every member is event-free there. This is an edit of daily temperatures, applied before the index code.
7. **Indices and mean.** The 15 ETCCDI indices per member (`src/fastidx.py`, a vectorised re-implementation checked against the official xclim code), then the unweighted mean over members. Percentile thresholds come from the historical run 1961–1990. The year 2100 has 364 days, as in the organizers' files.
8. Cells outside the 46 scored land regions get 8 members of the same emulator.

There are no random numbers anywhere; a rebuild matches up to floating-point differences between machines. A build takes about 40 minutes on one 16 GB GPU.

## What each step was worth on the public board

| Date | File | Change | Public score |
|---|---|---|---|
| 12-04 | lite analog, upscaled | calibration of lite against full resolution | −0.49641 |
| 12-07 | v3 | template mapping at full resolution, 128 members | 0.10185 |
| 12-08 | v7lin | linear warming-path model (comparison) | 0.09508 |
| 12-09 | v7 | pool centring | 0.10262 |
| 12-10 | v9sat | saturated-cell edit | 0.10406 |
| 12-11 | v11kp | rain quantile mapping, 200 rain members | 0.10490 |
| 12-12 | v14k | 160 temperature members | 0.10524 |
| 12-13 | v17tilt | two-sided template picks | 0.10465 |
| 12-14 | v18h1850 | template pool from 1850 | 0.10508 |
| 12-15 | **v19mix** | realizations of the 1961 and 1850 pools together, equal weight | **0.10526** |

The warming-path model matters most: the linear version cost 0.007. After that every step was worth 0.0003 to 0.0015.

## Validation

Leave one scenario out on the three training SSPs, at full resolution on every third scored land cell, with the official metric. A change counted only if it held on both SSP3-7.0 and SSP1-2.6, and each gate was written down before the run. Board results moved like the SSP3-7.0 hold-out (65 to 95 % of its gain). Each upload had a predicted score written before it (`PREDICTIONS.md`): for example 0.103 against 0.10185 for the first full-resolution file and 0.1050 against 0.10508 for the pool from 1850, and 0.1053 against 0.10526 for the last.

## What did not work

About fifty ideas were tested and closed with numbers (`IDEAS.md`). The main groups:

- **Pool and fit choices** (pool size, start year, fit weights): they trade SSP1-2.6, which wants more years, against SSP5-8.5, which wants near years. SSP3-7.0 stays flat.
- **Second predictors** (sulphur, warming rate, calendar time): no gain on the hold-outs.
- **Two-sided template picks**: passed its gate with every margin below noise and lost 0.0006 on the board.
- **Other mixtures of two pools** (unequal shares, a third side, the settings below on both sides): none beat the equal-share mixture by more than noise. The two pools' errors correlate 0.999, so pooling them gains little: +0.0013 on the sum of three hold-outs and +0.0001 on the board over the mean of the two halves.
- **Tails of the temperature distribution, rare-event cells, spread centring, more rain members**: each within noise.

Our measured gap to a perfect expected-value emulator is a diffuse per-cell offset over the 86 years; the ten largest region–index pairs hold 8 % of it. We found no single weak spot to fix, which is why the last week produced steps of 0.0003.

## Rules

Only the organizers' ClimX data was used: no CMIP6 data, no pretrained model. The submission is daily fields → index code → unweighted mean over members of one emulator. Nothing was fitted to the leaderboard: every choice was made on held-out training scenarios, and the gates and predictions are in the repository with their dates.

## Reproducing

`README.md` has the steps: `research/build_annual.py` (driver input), `kernels/store_body.py` (packed full-resolution stores, source SHA-256 checked against the Hugging Face release), `kernels/emu_body.py` with the cfg below (the single-pool file v14k), `kernels/verify_body.py` (re-check with the official index code).

```
K=160, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5,
sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8, K_pr=200
```

## The final file

`native_K160_v19mix` is the cfg above plus `mix={'hist_from': 1850}`: the same emulator with half of its realizations drawn from the 1961 pool and half from the 1850 pool (160 + 160 temperature members, 200 + 200 rain members, equal weight; the share was fixed before any run). The daily-field realizations are pooled and every one enters each cell's mean once; no index maps are blended (organizer ruling, forum 757704). Full-resolution hold-outs against the v14k procedure: −0.00021 / +0.00125 / +0.00022 on SSP3-7.0 / SSP1-2.6 / SSP5-8.5. Predicted public score 0.1053; result 0.10526. The 1850 pool needs the third packed store (`PART="C"` of `kernels/store_body.py`), and the build takes about 90 minutes on one GPU.
