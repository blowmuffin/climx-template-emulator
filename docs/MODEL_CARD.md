# Model card — ClimX main track, template-mapping emulator (draft, 2026-12-05)

**Update 2026-12-15 (final file `native_K160_v19mix`, public 0.10526).** This card is the 12-05 draft; `docs/WRITEUP.md` has the method as submitted. Changes since the draft: pool centring, the saturated-cell edit of daily temperatures, quantile-delta mapping of rain (200 rain members), 160 temperature members, and two template pools (start 1961 and start 1850) whose daily-field realizations are pooled with equal weight: 160 + 160 temperature and 200 + 200 rain members per target year, every realization entering each cell's mean once. Cfg: `K=160, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5, sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8, K_pr=200, mix={'hist_from': 1850}`.

## What it is
A non-neural emulator of NorESM2-MM daily fields (`tas`, `tasmax`, `tasmin`, `pr`) for SSP2-4.5, 2015–2100, on the native 192×288 grid. It outputs daily fields; the 15 indices are computed from them and averaged (unweighted) over the members of this one emulator. No index is predicted, corrected or smoothed.

## How a member is made
1. **Warming level** `g(y)` of each target year from the provided forcings (`src/driver.py`): effective forcing = standard greenhouse-gas expressions with one fitted term that lets the response grow with the forcing level, plus a logarithmic SO2-emission term; five response boxes (2–500 years, non-negative weights). Fitted on annual global-mean `tas` of historical + SSP1-2.6/3-7.0/5-8.5, computed from the full-resolution files (`kernels/annual_body.py`). The first two SSP years carry the anomaly shared by all runs that branch from the same 2014 state (mean residual of the three training SSPs).
2. **Template**: a real training year (historical 1961–2014 or one of the three SSPs; 365-day years only). For each target year the K = 128 training years nearest in warming level are the K members' templates. A template year's own level is the fit plus a 5-year running mean of that run's residual.
3. **Mapping** of every template day to the target year's level, per land cell and season (`src/core.py`): temperatures `x' = mu(g_i) + a*(mu(g_y) - mu(g_i)) + (x - mu(g_i)) * exp(s(g_y) - s(g_i))`, with `mu` (monthly mean) and `s` (log within-month spread) linear in the warming level, fitted on the training daily fields and interpolated to days; `a` = 0.9, chosen on held-out scenarios. Precipitation is used unchanged from the template.
4. **Calendar**: the last year (2100) has 364 days, as in the organizers' files.
5. Cells outside the 46 AR6 land regions are not scored; they get 8 members of the same emulator from a thinned template pool (every 4th year).

## Indices
`src/fastidx.py` is a vectorised re-implementation of the official `indices_xclim.py` definitions. It agrees with the official code on every one of the 15 indices for a sample of 150 land cells × 86 years (truth of SSP3-7.0 and two emulated members; Kaggle kernel `climx-verify`, xclim 0.59.1). `src/verify.py` writes the daily fields of any member in the organizers' file layout and runs the official code on them.

## Data
Only the organizers' full-resolution release (templates; annual forcing and global-mean temperature series for the driver). The lite files were used for development only. The full files were read from a public Kaggle mirror whose SHA-256 sums equal the Hugging Face LFS ids. No CMIP6 data, no pretrained model.

## Weights
Fitted parameter files and code: the driver's 3 + 6 numbers, and per cell/month the response fields (intercept and slope of the mean and of the log spread, 3 temperature variables). The packed template stores (uint16 temperatures at 0.005 K, float16 precipitation in mm/day) are derived from the organizers' files by `kernels/store_body.py`.

## Validation (training scenarios only)
Leave one scenario out, official metric, all figures in `EXPERIMENTS.md`. Nothing was fitted to the leaderboard.

## Reproducibility
No randomness (templates are chosen deterministically). Compute: repack of the organizers' files about 1 h on 4 CPUs; inference from the test forcings to the submission file about 25 min on one 16 GB GPU, well inside the 24 h limit. Licence: MIT.
