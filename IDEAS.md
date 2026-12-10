# IDEAS.md — backlog of ideas, open and closed

One row per idea. New ideas are written here first. Sorted by value per cost inside each block; the top open rows are the next session's work. Nothing is closed without the number that closed it. Grades as in `PLAYBOOK.md` section 4 (S board, T hold-out, R reconstruction, N notebooks/forum, J judgement). "Spread" = how far the board score can move either way. Reference: v7 = 0.10262 on the board; lite hold-outs 370 / 126 / 585 = 0.24089 / 0.06305 / 0.26522; native 370 / 126 = 0.17801 / 0.04005 (stride 3).

Last full rewrite: 12-09 12:22 IST (after the independent review, `plans/REVIEW_final_week.md`).

## A. Open: candidates for an upload (one change from v7 each)

| id | Idea | Why it could work | Expected / spread | Cost | Gate (written before the run) | Status |
|---|---|---|---|---|---|---|
| A1 | `native_K128_v8fs`: slow part of the warming as a second predictor of the temperature mean shift (`slow=1.0`) | regional warming differs between a transient and a stabilising climate; SSP2-4.5 stabilises late | -0.0003 / 0.001 | built, checked, ledger row 9 | none left; board comparison only | **ready, not uploaded: the user held the 12-10 slot ("No, hold the slot", 12-09)**. Hold-outs: lite +0.0002 / 0 / -0.0012, native 370 -0.00005 (T). The most test-like hold-out (585) is the negative one |
| A2 | Regional sulphur predictor on the temperature mean shift (`so2`, tau 2 yr), as the public 0.100 recipe has | from about 2045 SSP2-4.5 is warmer and cleaner than every training year at its level (sulphur term 2.6-2.8 against 12 in SSP3-7.0 and 7.8 in SSP5-8.5 at the same level): every late template comes from a more polluted world | +0.0005 / 0.002-0.003 (the widest spread we have) | no new code; native hold-outs 3 notebooks; build 6 h CPU | declared exception in `RULES.md`: mirror hold-out SSP5-8.5 at least +0.0003 and SSP3-7.0 not below -0.0005; SSP1-2.6 reported (no clean-air year is left in that fit; K=64: -0.013). Upload only as a declared question with the user's yes | **lite gate passed 12-09 12:45 IST** (v7 settings, 370 / 126 / 585): weight 0.5 +0.0008 / **-0.0111** / +0.0003; weight 1.0 -0.0003 / **-0.0361** / +0.0005 (T). Weight 0.5 taken forward. Native hold-outs with centring running (`climx-emu-v11a` 585, `-v11b` 370; `-v11c` 126 to push), build `native_K128_v9so2` running (`-v11s0..s4`; `-v11s5`, `-v11so` to push). **Native gate not passed 12-09 13:08 IST**: SSP5-8.5 0.20858 -> 0.20879 (+0.0002, needed +0.0003), SSP3-7.0 0.17801 -> 0.17875 (+0.0007). Not a candidate; build parts s0..s4 left running, s5 and ocean not pushed. Placebo (5 seeds, weight 0.5): mean -0.0035, sd 0.0049 on SSP5-8.5, one seed +0.00035 against the real +0.00034: not distinguishable. **Closed 12-09** |
| A4h | Separate strength of the spread response for the warm and the cold half-year (per cell, by its own seasonal cycle) | natively the spread response gains +0.021 on FD and +0.015 on ID and loses 0.019 on SU and 0.007 on TR (12-05); SU and ID are both tasmax, TR and FD both tasmin, so only the season separates them | +0.0003..+0.0008 / 0.0005; bound +0.0017 on SSP3-7.0 | new option (Opus, `plans/BUILD_v9.md`), lite 30 min, native hold-outs | common gate in `RULES.md` | **closed 12-09**: lite (warm, cold) = (0,1) -0.0009 / 0 / -0.0009; (0.5,1) -0.0002 / 0 / 0; control (1,0) -0.0003 / 0 / -0.0015. FD and ID fall with the warm half off: the season does not separate the indices. Option `sd_warm`/`sd_cold` stays in the code, off |
| A5 | Templates chosen by distance in two dimensions (warming level and log sulphur level) | late SSP2-4.5 then draws more from SSP5-8.5 (7.8) than from SSP3-7.0 (12); nothing is regressed, so it cannot extrapolate the way A2 can | +0.0003 / 0.001; at most the sulphur effect on 370 (+0.0018 lite) | new option in `core.nearest_picks` (Opus, same build), lite 30 min | common gate, and the SSP5-8.5 mirror not below | **closed 12-09**: scale 0.4: 0 / -0.0005 / -0.0001; 0.8: +0.0002 / -0.0047 / -0.0007. Late SSP2-4.5 members move to SSP1-2.6 (0.8 K cooler), not to SSP5-8.5. Option `so2_sel` stays in the code, off |
| A6 | Fixed-share mixture of two procedures (ruling 757704) | legal way to average two procedures; the share must come from training, never from scores | 0 / 0.0005 | small option | common gate | parked: nothing worth mixing yet |
| A7 | Template selection per latitude band by the band's own warming level (ruling 764116; asked by a team at 0.1074) | removes the pool's regional decadal state at selection; our pool centring already removes its mean | +0.0003 / 0.0005 | new code, medium | common gate on lite, plus: a control with the bands' states rotated must gain less than half (written 12-10 before any run) | 12-10: plan `plans/BUILD_v10_bands.md`, lite stage given to an Opus agent |
| A8 | Precipitation from all templates with a monthly quantile mapping, 256 members | larger effective pool for the six rain indices (1/190 -> 1/390 of a variance) | +0.0005 / 0.0005 | new code; our seasonal QDM failed on 126 (12-07: 0.05954 vs 0.05947 flat, +C1+C3 no gain) | as A4 | parked |
| A10 | Rebuild of the base with K=160 (plan step 5: a plain draw; natively flat) | only the best upload counts; an equally justified file is another draw | 0 / 0.001 | GPU 25 min | none (member count closed as flat) | built and checked 12-09 15:41 IST: `subs/native_K160_v7_f64.parquet` (b0b836f9…), ledger row 10; not uploaded, needs the user's yes |
| A11 | Pool centring above 0.5, tested **natively** (0.75 and 1.0) | the per-cell 86-year mean offset costs 0.014-0.018 on native hold-outs (`research/native_decomp.py`, 12-08); for rain the loss is 2/86 in R2, i.e. our pool's share is as large as the truth's own, about twice what 190 independent years would give. Centring 0.5 is the only change that ever gained (+0.0012 / +0.0004 native, +0.0008 on the board). Stronger centring was judged flat on lite only, and lite cells (16 x larger) do not carry grid-scale pool noise | +0.0005 / 0.001 | no new code; 2 GPU hold-outs | common gate, native (written 12-09 14:20 IST before any number): SSP3-7.0 and SSP1-2.6 each not below centring 0.5 by more than 0.0005, sum above by 0.0005 or more | `climx-emu-v12a` (370), `-v12b` (126) made 12-09 14:20 IST, pushed when a GPU session frees  **CLOSED 12-10 08:38: native 370 / 126 at 0.5, 0.75, 1.0 = 0.17801 / 0.04005, 0.17824 / 0.03992, 0.17817 / 0.03960; sums +0.0001 and -0.0003, gate not met.** |
| A12 | Centring for precipitation and for the daily spread (same principle as A11 on what is not centred yet: rain has no correction at all, six indices) | each rain index loses about 1/86 in R2 to our pool's own multi-year state; halving it is worth about +0.003 per rain index, +0.001 in total; the spread residual of the picked templates is likewise uncorrected (TXx, TNn, WSDI) | +0.0005..+0.0015 / 0.001 | small new option (Opus, plan first); native hold-outs only (lite cannot judge) | common gate, native | idea only; plan to write if A11 shows that native centring strength matters  **CLOSED 12-10 without a build: its condition (A11 shows native strength matters) is not met.** |
| A9 | Base with every option adopted by the gate | the natural last file; decided before it is scored | sum of the adopted parts | 6 h CPU | each part passed the gate | nothing adopted so far, so A9 = v7. (The earlier "combination of the parts that scored well" is dropped: a file built from scores.) |

## B. Open: method and process

| id | Item | Why | Cost | Status |
|---|---|---|---|---|
| B1 | Placebo predictor (a smooth random series, several seeds) and a scoring window in `research/lite_cv.py` (SSP5-8.5 scored 2015-2040 and while inside SSP3-7.0's level range) | a second predictor must beat a placebo's spread; SSP5-8.5 is the mirror of the test in sulphur. Block hold-outs inside a scenario are **not** built: they leak the run's decadal state and put the target's path into the driver fit | Opus, with A4h and A5 | **done 12-09** (`placebo=` in `research/lite_cv.py`, `research/v9_scores.py`; SSP5-8.5 is inside the pool's level range for 2015-2083). Placebo sd for a regression predictor: 0.005 on SSP5-8.5, 0.0014 on SSP3-7.0: no second predictor is accepted on a gain below that |
| B2 | Run registry and paired-bootstrap comparison of two saved predictions | gains of 0.0005 judged by eye | Opus, 1 h | deferred (after the deadline or if a day is free) |
| B3 | Upload script (ledger and hash check, list before and after, one upload) | three uploads timed out | Opus, 1 h | deferred; until then: list the submissions before any retry |
| B4 | `WRITEUP.md`, model card, README, clean export for a private GitHub repo | due from the top 6 by 12-15, grace to 12-22 | 3 h | only if we are in or near the top 6 |
| B5 | Time the full inference on one machine and build the final twice | reproducibility check | with the last build | only with B4 |

## C. Closed (number that closed it)

| Idea | Result | Where |
|---|---|---|
| Lite-grid file NN-upscaled | board -0.496 (S) | 12-05 |
| Linear driver (warmer path by 0.07-0.10 K) | board 0.09508 vs 0.10262 (S); lite -0.003 / -0.033 / -0.005 | 12-08 |
| More or fewer members (K 64..223), split member counts | native within +-0.0005 on both (T) | 12-05, 12-09 |
| Pool centring above 0.5 | lite flat (T) | 12-08 |
| Quadratic response in the warming level | lite -0.0007 / -0.0008 (T) | 12-08 |
| Land-mean temperature as the level | lite 0 / -0.005 (T) | 12-05 |
| Spatial / seasonal smoothing of fitted slopes | native +0.0002 at best (T) | 12-05 |
| Same-year templates after 2016 | native -0.0003 / -0.0001 (T) | 12-08 |
| Distance-weighted repeats (wscale) | no effect on the SSP2-4.5 build (identical picks) | 12-07 |
| Seasonal quantile-delta mapping of rain, strength 0.8 | lite flat (T) | 12-07 |
| Rain from 220 templates | lite -0.0005 / -0.0015 (T) | 12-08 |
| Historical pool from 1850 | lite 0 / +0.0008, native store starts 1961 (T) | 12-08 |
| Asymmetric spread (cold and warm side) | native +0.0002 (T) | 12-05 |
| Direct regression of indices (diagnostic; forbidden in a file) | lite 0.213 / 0.044, below the emulator (T) | 12-08 |
| Larger effective pool, near-saturated cells, rare-event cells, edge years, common calendar-year signal | each <= 0.0015 (R) | 12-08 |
| Copying January 2015 from the training SSPs | a few 1e-4 at most (R) | 12-08 |
| A cooler path set from the board | forbidden (N3); see `RULES.md` board table | 12-09 |
| Driver with the historical years at weight 0.3 (was A3) | lite -0.0002 / +0.0023 / +0.0001; the gain is the left-out fit's warm bias on SSP1-2.6 and does not carry to the full fit; SSP2-4.5 path -0.007 K on average; a third value on the path axis. Not uploaded | 12-09 |
| Block hold-outs inside one scenario | not built: leak the run's decadal state (review 12-09) | 12-09 |
| Per-variable strengths of shift and spread | cannot separate SU from ID or TR from FD (same variable); amp 0.8 lost natively | 12-09 |
