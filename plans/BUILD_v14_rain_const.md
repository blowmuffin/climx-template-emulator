# Build v14: time-constant rain centring and a spatial control

Written 2026-12-11 08:25 IST by the main session. Logic only. Idea A26 in `IDEAS.md` (gate there).

## Why
`center_pr=0.5` (build v13, d5bf66b) gains +0.00048 on the native SSP3-7.0 hold-out, and its control with the
years reversed gains the same. Reversing the years keeps, for each cell and month, the mean of the correction
over the 86 target years. So the gain is in that time-constant part. This build isolates it and gives it a
control that destroys the cell correspondence.

## What exists
`Response.centring_pr` returns, per target year, month and cell, c = fraction x (mean over that year's rain
members of the template's log monthly rain residual from the fitted response), clamped; `_pr_fac` turns it into
the factor exp(-c) on the mapped daily rain (four-day tail: December of its own year). `center_pr_ctl=True`
takes the correction of the reversed year.

## What to add (cfg keys, absent = off, off = byte-identical)
1. `center_pr_const` (bool; only with `center_pr` > 0): after c is computed and clamped, replace it for every
   target year by its mean over the 86 target years (per month and cell). Everything downstream is unchanged.
2. `center_pr_ctl=2` (the existing key keeps `True` / 1 = years reversed): the correction field of every year
   is shifted by half the globe in longitude before use. On the native path the cells are a subset of the
   192 x 288 grid (the grid tuple that `qsmooth` already receives): a cell takes the correction of the cell at
   the same latitude and longitude index + 144; where that cell is not in the cell set (ocean), it takes the
   mean correction of its latitude row over the cells of the set (zero if the row has none). On lite the grid is
   12 x 18: shift by 9. It can be combined with `center_pr_const`.

## Lite keys
`cprconst=1`, `cprctl=2`.

## Tests, in this order
1. Off = identical: lite `tag=v14_off` gives 0.24400 / 0.06311 / 0.28236 with
   `K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 holds=ssp370,ssp126,ssp585`;
   and `cpr=0.5` alone still gives 0.24467 / 0.06313 / 0.28222 (the v13 numbers).
2. Lite, one job at a time, logs `cache/log_lcv_1211_v14_<tag>.txt`: `cpr=0.5 cprconst=1`;
   `cpr=0.5 cprconst=1 cprctl=2`; `cpr=1.0 cprconst=1`. Only the rain indices may move.
3. Local dry run on the small stores (recipe in `EXPERIMENTS.md`, block 12-09 14:02) with
   `center_pr=0.5, center_pr_const=True` and with `center_pr_ctl=2` added: runs through, finite, temperature
   indices identical to the off run.
4. No Kaggle notebook, no submission.

## Report
Commit hash; off-identity evidence; the lite table; the dry-run lines; the key names; anything in this plan
that turned out wrong.
