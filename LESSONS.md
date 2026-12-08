# LESSONS.md

## Findings that hold
- F1 (12-04): the score rewards the **expected** index trajectory under the forcing; unpredictable internal variability must be averaged away. Averaging indices over more realizations of one emulator raised lite CV from 0.083 (K=4) to 0.145 (K=16) with nothing else changed. Precipitation indices need the most realizations (all near 0 at K=16; temperature indices 0.2–0.5).
- F2 (12-04): with the official code the truth `R95p` is in mm (SSP3-7.0 lite mean 175), so it is scored. The sample submission's `R95p` (~1e-7) is in other units; never copy its values.
- F3 (12-04): the last year (2100) has 364 days in the files (ends 12-30); code that builds year blocks must pad it.

- F4 (12-05): ceilings. An oracle that knows each cell's smoothed truth trajectory scores only 0.05 / 0.22 / 0.27 on lite SSP1-2.6 / 3-7.0 / 5-8.5 (0.01-0.10 on 2071-2100). The LB top (0.125) is near the SSP2-4.5 ceiling. Temperature indices carry the score; the precipitation indices are close to noise (ceiling ~0.02-0.08). `research/ceiling.py`, `docs/PROBLEM.md` section 3.
- F5 (12-05): resolution decides everything. The perfect-trend oracle drops from +0.217 to **-0.404** when coarsened 2x and NN-upscaled back (+0.104 with each cell's own mean restored). So a lite model NN-upscaled to the full grid is scored against full-res truth with large per-cell biases: expect a negative score. Full-res daily fields are mandatory. `research/resolution_cost.py`.
- F6 (12-05): the full-res files hold one gzip daily map per chunk, so single variables and days stream by HTTP range requests (`research/probe_full.py`).

- F7 (12-05, from the forum via `docs/COMMUNITY.md`): **the public leaderboard is the final ranking, no hidden split** (organizer, topic 756766). A re-implementation of the index code is allowed, but finalists' daily fields are recomputed with the official code (748292). Training weather at inference, analog sampling by GMST proximity, repeats, per-cell template years and same-year SSP weather for the early years (one fixed fraction) are all allowed. ~120 of 343 teams sit at 0.100-0.111 on a public analog-year recipe (arsen123, 160 members, public 0.10015; its native hold-outs: 0.036 / 0.180 / 0.217). Top: KAIST CILAB 0.12458, 5 submissions, last on 10-02 (before the 10-15 rule tightening), method unknown.
- F8 (12-05): **the truth's last year (2100) has 364 days, and that is scored.** In every cell where a count index is saturated (GSL = 365 in the tropics, ID/FD = 365 on the ice sheets, SU/TR = 365 in the hot tropics, CDD = 365 in deserts) the only variance of the truth is the drop to 364 in 2100, so the cell scores nNSE = 1 if our 2100 has 364 days and the cell is saturated in every member, and about 0 or worse otherwise. SSP5-8.5 truth used as a "prediction" of SSP3-7.0 scores GSL +0.54 for this reason. The oracle ceilings of F4 (running means) miss this and are too low. Any spurious sub-threshold day in a saturated cell is expensive (variance there is 0.0115).
- F9 (12-05): all SSPs branch from the same 2014 state: annual GMST 2015 is 287.8-287.9 K in all three training SSPs against ~287.6 in 2016-19. The first year(s) of SSP2-4.5 share this weather; same-year templates for the early years are allowed (F7).
- F10 (12-05): hist 2014 also has 364 days. Template years with 364 days are left out of the pool.

- F11 (12-05): xclim's CWD counts days with pr **> 1 mm** (strict), CDD pr < 1, R10mm and SDII >=. Found only by comparing with the official code on data with exact ties (the float16 store); the lite truth has no ties, so the first check passed with the wrong operator. `src/fastidx.py` fixed; full-res check `climx-verify`: 0 differences on 15 indices, 150 cells x 86 years, truth and two emulated members. Thresholds for pr are computed as the official code does (percentile of the kg m-2 s-1 field, then x 86400) and pr is passed through the same kg -> mm/day conversion.
- F12 (12-05, native hold-outs `cache/cv1`, `research/native_cells.py`): at full resolution the "calendar" cells (truth varies only by the 364-day 2100) carry 54% of the GSL weight, 10% of TR, 2-3% of SU/FD/ID, and score 0.96-0.99 (GSL) but only 0.69-0.89 on the others: a member with one spurious sub-threshold day costs there. FD and ID are invalid (constant truth) on more than half of the land weight. The six precipitation indices are slightly negative natively (-0.006 to -0.017 each), where lite had 0 to +0.04.
- F13 (12-05): native vs lite for the same emulator (K=128): hold 370 0.174 vs 0.240; hold 126 0.039 vs 0.061. Lite ranks ideas; the native level is ~0.7 of lite.

## Things that did not work
- B1's forcing -> GMST ridge (no inertia): fine on held-out SSP3-7.0 (0.18 K), fails on SSP1-2.6 (0.71 K, nNSE -0.20), and puts SSP2-4.5 in 2015 0.25 K below every training scenario. The global warming level must come from a model with memory (or be anchored to the shared 2015 state).

- Kaggle kernel v1 of the store died on `xr.open_dataset(decode_times=True)`: the Kaggle image has no cftime. Should have checked the image's packages or avoided the dependency; the calendar is now decoded by hand with h5py.
- Reopening lite netCDF files many times in one process crashes HDF5 on this laptop (access violation). Experiments read cached arrays (`cache/annual.npz`, `cache/lite_*.npy`).

- A local aerosol predictor, a quadratic warming-level term and separate fast/slow warming components in the monthly-mean response: no gain on held-out decadal means (lite, `research/response_cv.py`).
- Same-year SSP templates for more than 2015-16 (lite): the two or three same-year templates add more noise than the shared state removes. The shared early anomaly as a warming-level offset does the job better.

## Mistakes and their guards
- M1 (12-04): ledger row 1 predicted +0.08 for a lite NN-upscaled file without first asking what NN upscaling does to the score. It would likely have scored negative and burned a slot. Guard: before any new kind of file, measure the effect of each step that the local CV does not cover (here: resolution) on a proxy.

- M2 (12-05): `src/emu.py` padded 2100 to 365 days, like B1. That threw away the saturated-cell score of F8 (lite hold-370 0.167 instead of 0.232). Guard: the emulated calendar must equal the truth's calendar day for day; check the per-year day counts of every build against the training files.

- M3 (12-05): the `climx-annual` kernel v1 searched `/kaggle/input/**/*<stem>.nc` and found the competition's lite files before the full-resolution mirror, so it "confirmed" the lite series against themselves in 86 s. Caught because the run was far too fast and the numbers were identical to 4 decimals. Guard: every kernel that reads the organizers' files prints the path and asserts the grid size (192 x 288); a check that agrees perfectly and instantly is suspect.

- M4 (12-05): three GPU kernels stalled silently in their second hold-out after the pipeline began to keep full-land statistics per hold-out. I lost about an hour waiting on logs that had stopped. Guards: one hold-out per kernel; memory printed in the log; if a kernel's live log is silent for more than 3x the time of its last step, treat it as stalled and remove it.
- F14 (12-05): the lite files' emission means are not faithful global means (SO2 up to 8% off, differently per scenario), the lite GMST is (constant offset). The driver now uses annual series computed from the full files.
- F15 (12-08): the emulator is at the expected-value ceiling. Per-cell 86-year mean offset costs 0.014-0.018 on hold-outs and is sampling noise (truth + template pool); test inputs are prescribed emissions (no realization information); no shared multi-decadal memory; direct index regression scores below the emulator; stronger centring, quadratic response, longer hist pool, more rain members, sulphur predictor: each <= 0.001. Only centring 0.5 (+0.0012 / +0.0004 native) is kept. What is left is the SSP2-4.5 warming path.
- F16 (12-08): the board confirms the driver. v7lin (linear path, +0.07..+0.10 K) scored 0.09508 against 0.10185 for v3: a 0.1 K path error costs ~0.008 on the board, as on hold-outs, and the optimum lies within about -0.05..+0.02 K of our path. The public recipe's path equals ours until 2050 and is +0.05..+0.09 K warm after; its emulator is no better than ours.

- M5 (12-07): two daily slots (12-05, 12-06 UTC) expired with a validated candidate on disk, because I kept developing instead of stopping to ask for the upload, and the session then ended. Guard: the moment a candidate passes the gate, end the turn with the upload question; improvements go into the next day's file.

## Questions the leaderboard will answer
- How far below the lite CV a lite-grid, NN-upscaled emulator lands on full-res truth (ledger row 1), i.e. how much full resolution is worth.
