# BUILD v10: template choice per latitude band (IDEAS A7), lite stage only

Written 12-10 by the main session. Logic only; the Opus agent writes the code. Read `CLAUDE.md`, `RULES.md`, the top two blocks of `EXPERIMENTS.md` and `IDEAS.md` row A7 first.

## Why
Every candidate of 12-09 and the native centring test of 12-10 failed. The one open row with an outside signal is A7: the organizers ruled (forum 764116) that realizations may use different template years in different latitude bands, and the team that asked sits at 0.1074 on the board. In our emulator all cells of realization j use the same template year, chosen by the **global** level of that year (forced fit + early anomaly + 5-year mean of the run's own global residual, `Driver.template_level`). A template year can be at the right global level while a band is in a warm or cold regional decade. Choosing per band by the band's own state removes that at selection.

My expectation, written before any run: +0.0003 with a spread of 0.0005 on the sum of the two hold-outs. Pool centring already removes the mean of this state from the temperatures; what band selection could add is the part centring cannot reach (rain, spread, day-count indices). It may well be nothing.

## What to build (only in `research/lite_cv.py` and, if needed, small helpers in `src/`; everything off by default)

Option `bands=N` (N latitude bands made of whole lite rows, as equal in area as whole rows allow; N = 2 means the two hemispheres), with `bandw=<years>` (default 5, the window of `tlevel`) and `bandmap=0|1` (default 0).

1. **Band state of each pool year.** For every run (hist continued by its SSP, as the driver sees it) and band: annual mean `tas` of the band, area weighted. Regress it per band on the global template level of the same years over the pool years (intercept and slope s_b). Take the residual, smooth it with a running mean of `bandw` years along the continuous run (as `template_level` does for the global residual), and divide by s_b. This is the band's regional state r_b in units of global level.
2. **Band level of a template year:** L_b = global template level + r_b. The target years keep the global target level g_t for every band (the expected regional state of the unknown run is zero).
3. **Selection (`bandmap=0`):** for each band, pick the K nearest template years by |L_b − g_t| with the existing pick routine and options. Cells of that band use those picks. The mapping (response fit, pool predictor in the mean and spread shift, centring) stays on the global level exactly as now, with the centring computed from that band's picks.
4. **Selection and mapping (`bandmap=1`):** as 3, and in addition the pool predictor used when mapping a template year to the target (mean shift, spread shift, centring) is L_b for the cells of band b. The response fit itself stays on the global level.
5. **Control `bandperm=1`:** as `bandmap=0` but each band uses the regional state of another band (rotate the bands by one). It has the same amount of reshuffling without the physical reason. If the control gains as much as the real option, the gain is noise.
6. Print per band: the slope s_b, the sd of r_b over the pool, and the share of picks that differ from the global picks (mean over target years).

How to restrict a set of picks to a band's cells is the agent's choice (running the emulation once per band on all cells and keeping the band's cells is acceptable on lite). Realization j must still be one template year per band and enter every index of that band's cells; the mean over the K realizations stays unweighted.

## Checks before any score is read
- Without the new options the three reference lines reproduce exactly: `K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 holds=ssp370,ssp126,ssp585` gives 0.24089 / 0.06305 / 0.26522.
- `bands=1` gives the same three numbers (one band = the global mean; its regional state against the global level must be zero up to rounding, or the agent explains the difference before going on).
- The band weights and the band rows are printed once.

## Runs (lite, one local job at a time, the v7 form above plus the option)
`bands=2`, `bands=4`, `bands=6`, each with `bandmap=0` and `bandmap=1`; then `bandperm=1` for the best of them. Three hold-outs each. If the first two settings are both below the reference by more than 0.001 on both SSP3-7.0 and SSP1-2.6, stop and report: no need to finish the grid.

## Gate (the common gate of `RULES.md`, written before the run)
Against 0.24089 / 0.06305: SSP3-7.0 and SSP1-2.6 each not below by more than 0.0005, their sum above by 0.0005 or more; SSP5-8.5 (0.26522) as tie-break; and the control must gain less than half of it. One setting is named in advance as the candidate if several pass: the one with the fewest bands. A pass on lite is only a ticket to the native hold-outs (a later plan); nothing is built for upload from this stage.

## Deliverable
`cache/BUILD_v10_report.md`: what was built, the check lines, a table of all runs (total and late, three hold-outs, per-index differences for the best setting), the printed band statistics, the control, and a plain verdict against the gate, including anything in this plan that turned out wrong. Commit the code with explicit paths (local, never push; commit line format in `CLAUDE.md`). Do not edit `EXPERIMENTS.md`, `IDEAS.md` or the hand-over files: the main session merges the report. No Kaggle calls, no uploads, no index-map operations, nothing external.
