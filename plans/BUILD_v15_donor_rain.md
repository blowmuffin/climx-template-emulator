# Build v15: donor rain members (rain realizations borrowed from nearby cells)

Written 2026-12-11 14:22 IST by the main session. Logic only. Idea A29 in `IDEAS.md` (gate there).

## Why
The rain indices are limited by sampling noise: the mean over K members leaves 1/K of a cell's year-to-year
variance, and the pool has at most 308 years (223 in a hold-out). More distant years flatten the trend (A22).
Annual rain-index anomalies of cells 4 grid cells apart correlate 0.26 (Rx5day) to 0.48 (R95p), 8 cells apart
0.11 to 0.27 (`research/donor_corr.py`, `EXPERIMENTS.md` 12-11). The daily rain of a nearby cell in the same
template year, moved to the target cell's rain climate, is therefore a partly independent realization at the
template's own warming level.

## What exists
Rain path of `pipeline.run` (the pass with kind "P" or "both"): for each template year the daily rain of every
cell of the part is mapped to the target level (`Response.qdm_ratio` with the fitted seasonal quantile curves
`resp.q`, knots `QLEVELS`, offset `q_eps`), the six rain indices are computed per member and averaged.

## What to add (cfg key `donor`, absent = off, off = byte-identical)
`donor = dict(m=<max donors per cell>, dmin=<inner radius>, dmax=<outer radius>, tol=<climate distance cap>)`.
Rain path only, land part only; needs `qdm` (error if qdm is off). Temperatures are never touched.

1. **Donor table, once per run.** For each cell of the part's cell set, candidates are the other cells of the
   same set whose distance lies in [dmin, dmax]. Distance is in grid cells of the part's grid (the grid tuple
   `qsmooth` already receives): sqrt(drow^2 + (dcol x cos(latitude of the target row))^2), columns wrap. The
   climate distance of a candidate is the root mean square, over the four seasons and all knots, of
   log((q_c + eps) / (q_d + eps)) with q the fitted quantile intercepts (the curves at the reference state).
   Keep the m candidates with the smallest climate distance, and of those only the ones below `tol`. A cell
   may end with fewer than m donors, or none. Deterministic, no random numbers. Log: mean donors per cell,
   share of cells with none, mean grid distance and mean climate distance of the donors used.
2. **Donor realization.** For template year i, donor d of cell c: take the daily rain of cell d in that year
   (already loaded: d is in the cell set). Move it to c's climate at the template's own state Pi: per season,
   multiply each day by the ratio (q_c(Pi) + eps) / (q_d(Pi) + eps), interpolated between the donor's knots in
   the donor's value and constant beyond the ends, dry days stay dry; this is the form of `qdm_ratio` with the
   two cells in the place of the two states (monotone knots as there). The four-day tail of the previous year
   is treated the same way with the last season. From here on the series is handled exactly like cell c's own
   series of that template year: mapping to the target level with c's curves and the configured strength,
   `pr_clip`, rain centring if on, the six rain indices.
3. **Mean.** For each cell and target year the rain indices are the unweighted mean over all its realizations:
   K_pr own members and K_pr x (number of donors of that cell) donor members. Every realization has weight 1.
4. **Diagnostic, logged per run** (never used by the emulator): for the six rain indices, the mean over cells
   and target years of (mean over donor realizations) minus (mean over own realizations), and the same as a
   fraction of the own mean; and the same split over the cells' donor counts if cheap.
5. **Control key `donor_ctl=1`:** the donor table is built from candidates whose column is shifted by half the
   globe (same latitude band rule, same climate-distance ranking and cap). Donors are then fully independent
   but come from an unrelated weather regime; it shows how much of an effect needs nearness.

Memory and time: process donors one at a time per batch of template years (gather the donor columns), so the
peak memory is that of the present rain path. The rain path's time grows by the factor 1 + m.

## Lite keys
`donor=m,dmin,dmax,tol` (four numbers) and `donorctl=1`. On the 12 x 18 lite grid a cell spans 16 native
cells, so lite donors are almost independent and far in climate: lite tests the code and the mapping under hard
conditions, not the size of the gain.

## Tests, in this order
1. Off = identical: lite `tag=v15_off` gives 0.24464 / 0.06346 / 0.28166 with
   `K=128 Kp=200 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 holds=ssp370,ssp126,ssp585`.
2. Lite, one job at a time, logs `cache/log_lcv_1211_v15_<tag>.txt`, all with `Kp=200`:
   `donor=4,1,2.5,0.5`; `donor=4,1,2.5,1.0`; `donor=8,1,3.5,1.0`; `donor=4,1,2.5,0.5 donorctl=1`.
   Only the rain indices may move (the nine temperature indices identical to the off run). Report the three
   scores, the per-index scores of the six rain indices, and the logged diagnostic of each run.
3. Local dry run on the small stores (recipe in `EXPERIMENTS.md`, block 12-09 14:02) with
   `donor=dict(m=4, dmin=3.5, dmax=8, tol=0.5)`, with cv_stride 3 and without: runs through, finite,
   temperature indices identical to the off run, donor table log printed.
4. No Kaggle notebook, no submission, no edit outside `src/core.py`, `src/pipeline.py`, `src/lite.py`,
   `research/lite_cv.py`. One commit with explicit paths, message ending with
   `Co-Authored-By: Claude Opus <noreply@anthropic.com>`. Times in any log from `date`.

## Report back
The commit id, the off-run numbers, the table of the four lite runs with diagnostics, the dry-run result, the
measured time factor of the rain path, and anything in the plan that had to be decided differently, with the
reason. Scores are reported as measured; no reading of why.
