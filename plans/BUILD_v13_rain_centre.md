# Build v13: centring for rain and spread, smoothed rain quantile slopes

Written 2026-12-10 15:23 IST by the main session. Logic only; the Opus agent writes the code.
Ideas A18, A19, A20 in `IDEAS.md` (gates are there and are not changed by this plan).

## Base
The cfg of `native_K128_v10qdm`:
`K=128, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5, sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8`.
Lite form: `K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 holds=ssp370,ssp126,ssp585`,
reference 0.24400 / 0.06311 / 0.28236. Native references (stride 3): 0.18081 / 0.04082.

## Rule for all three options
Each is a new cfg key, absent = off. With all three absent, lite must return the three reference numbers
to the last printed digit, and the local dry run on the small stores must give byte-identical index arrays
to the code before the change. Show this before reading any score. One commit for the code, explicit paths,
no push. Nothing here reads an index map: every option acts on fitted response parameters or on daily fields.

## Option 1: `center_pr` (float, fraction; A18)
What exists: `Response.centring` computes, for the three temperatures, for each target year the mean over its
members of the template's monthly-mean residual from the fitted response at the template's own state, times
a fraction; `_daily_corr` turns it into a daily shift that is subtracted in `Response.apply`. Rain is skipped
(`kind != "P"`), and the rain path may use its own member list (`K_pr`).

What to add: the same quantity for rain, in the log domain in which the rain response is fitted
(`mean["pr"]` is the log monthly mean of each pool year).
- For each target year, month and cell: c = fraction x (mean over the rain members of that year of
  [template log monthly mean - fitted log monthly mean at the template's state]).
- Use the rain path's own picks (the `K_pr` list when it differs from `K`).
- Clamp c to [-0.5, 0.5].
- The mapped daily rain of every member of that target year (after the quantile mapping, or after the monthly
  scaling when `qdm` is off) is multiplied by exp(-c) of the day's month. The four-day tail used for 5-day
  sums across the year boundary gets December's factor of its own year.
- Dry days stay dry; the conversion to the file's units stays where it is.
- The saturated-cell rule does not touch rain; no interaction.
Control variant `center_pr_ctl=1`: the correction of target year y is taken from target year (last - y)
(years reversed). Same size, no physical reason.

## Option 2: `center_sd` (float, fraction; A19)
For the three temperatures: per target year, month and cell, the mean over the members of
[template log daily spread - fitted log spread at the template's state], times the fraction, clamped to
[-0.3, 0.3]. In `Response.apply` the spread factor f of every member of that year is multiplied by exp(-c)
(both halves when `asym` is on). It applies only when `spread=True`. It must also be used inside the rate pass
of the saturated-cell rule (`sat_rates`), exactly as the mean centring is, so that the rates describe the fields
that are written.

## Option 3: `qsmooth` (int box radius; A20) and `qmonth` (bool)
What exists: `fit_quantiles` regresses the per-year seasonal quantiles (4 blocks x 8 levels) on the predictors
per cell; `qdm_ratio` forms the ratio of the fitted quantiles at two states.
- `qsmooth=b`: after the fit and before any cell subset is taken, the slopes are smoothed in relative form:
  relative slope = slope / (intercept clamped at 0 + eps), box mean over the (2b+1)^2 neighbouring cells of
  the cell set with `smooth_params` (periodic in longitude; it needs the same grid tuple that the `smooth`
  option already receives), then slope = smoothed relative slope x (intercept clamped at 0 + eps).
  Intercepts are never smoothed. Land and ocean parts are fitted on their own cell sets; smooth within the
  set that is being run.
- `qmonth=1`: twelve month blocks instead of four season blocks, in `pr_quantiles`, in the stores' quantile
  statistics if they are precomputed there (check `kernels/store_body.py` and `src/native.py`; if the native
  quantiles are computed at run time from the daily store, nothing else changes), and in `qdm_ratio`
  (the four-day tail uses the last block). If the native path would need a store rebuild for this, stop,
  leave `qmonth` out and say so in the report.

## Lite keys
`cpr=<fraction>`, `cprctl=1`, `csd=<fraction>`, `qmonth=1`; `qbox=<b>` only to exercise the code (the lite
grid has no scale to smooth; no score is read from it).

## Tests, in this order
1. Off = identical (above).
2. Lite, three hold-outs each, logs `cache/log_lcv_1210_v13_<tag>.txt`, one job at a time on the laptop:
   `cpr=0.5`, `cpr=1.0`, `cpr=0.5 cprctl=1`, `csd=0.5`, `qmonth=1`. Report the three numbers and the per-index
   lines that moved. For `cpr` only the rain indices may move; for `csd` only the temperature indices.
3. Local dry run on the small stores (recipe in `EXPERIMENTS.md`, block 12-09 14:02) with each key on once,
   and `qsmooth=1`: runs through, finite output, the untouched index group identical to the off run.
4. Do not push any Kaggle notebook and do not submit anything. The main session makes the native hold-outs.

## Report
Commit hash; the off-identity evidence; the lite table; the dry-run lines; anything in this plan that turned
out wrong (say it plainly, do not work around it silently).
