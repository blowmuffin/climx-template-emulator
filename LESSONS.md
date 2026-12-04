# LESSONS.md

## Findings that hold
- F1 (12-04): the score rewards the **expected** index trajectory under the forcing; unpredictable internal variability must be averaged away. Averaging indices over more realizations of one emulator raised lite CV from 0.083 (K=4) to 0.145 (K=16) with nothing else changed. Precipitation indices need the most realizations (all near 0 at K=16; temperature indices 0.2–0.5).
- F2 (12-04): with the official code the truth `R95p` is in mm (SSP3-7.0 lite mean 175), so it is scored. The sample submission's `R95p` (~1e-7) is in other units; never copy its values.
- F3 (12-04): the last year (2100) has 364 days in the files (ends 12-30); code that builds year blocks must pad it.

- F4 (12-05): ceilings. An oracle that knows each cell's smoothed truth trajectory scores only 0.05 / 0.22 / 0.27 on lite SSP1-2.6 / 3-7.0 / 5-8.5 (0.01-0.10 on 2071-2100). The LB top (0.125) is near the SSP2-4.5 ceiling. Temperature indices carry the score; the precipitation indices are close to noise (ceiling ~0.02-0.08). `research/ceiling.py`, `docs/PROBLEM.md` section 3.
- F5 (12-05): resolution decides everything. The perfect-trend oracle drops from +0.217 to **-0.404** when coarsened 2x and NN-upscaled back (+0.104 with each cell's own mean restored). So a lite model NN-upscaled to the full grid is scored against full-res truth with large per-cell biases: expect a negative score. Full-res daily fields are mandatory. `research/resolution_cost.py`.
- F6 (12-05): the full-res files hold one gzip daily map per chunk, so single variables and days stream by HTTP range requests (`research/probe_full.py`).

## Things that did not work
- B1's forcing -> GMST ridge (no inertia): fine on held-out SSP3-7.0 (0.18 K), fails on SSP1-2.6 (0.71 K, nNSE -0.20), and puts SSP2-4.5 in 2015 0.25 K below every training scenario. The global warming level must come from a model with memory (or be anchored to the shared 2015 state).

## Mistakes and their guards
- M1 (12-04): ledger row 1 predicted +0.08 for a lite NN-upscaled file without first asking what NN upscaling does to the score. It would likely have scored negative and burned a slot. Guard: before any new kind of file, measure the effect of each step that the local CV does not cover (here: resolution) on a proxy.

## Questions the leaderboard will answer
- How far below the lite CV a lite-grid, NN-upscaled emulator lands on full-res truth (ledger row 1), i.e. how much full resolution is worth.
