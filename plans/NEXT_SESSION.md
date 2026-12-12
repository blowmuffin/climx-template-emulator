# NEXT_SESSION.md — written 12-12 19:18 IST by the session that ran 12-11 and 12-12

Read `CLAUDE.md`, then this file, then the top block of `HANDOFF.md`, then the 12-12 blocks of `EXPERIMENTS.md`. Every time you log comes from `date`. The earlier version of this file (12-09 / 12-10) is in git history.

## 1. State

- **Board: 0.10490** with `subs/native_K128_v11kp_f64.parquet` (ref 59695140, uploaded 12-11), rank 53 of 435 on 12-12. Second best: v9sat 0.10406 (ref 59638994).
- **Deadline 12-15 16:29 IST.** One upload per day, the day starts 05:30 IST. Slots left: 12-13, 12-14, 12-15 (the last one only from 05:30 to 16:29). The 12-12 slot was held by the user.
- **Cfg of the best file:** `K=128, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5, sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8, K_pr=200`.
- **References for every comparison.** Lite (`qdm=0.8 Kp=200`): 0.24464 / 0.06346 / 0.28166 (SSP3-7.0 / SSP1-2.6 / SSP5-8.5). Native, every 3rd scored cell: 0.18127 / 0.04113 / 0.21639. Noise: 0.001 on the lite sum of two hold-outs, 0.0005 natively.
- **Nothing is running** locally or on Kaggle. The repo is clean (local git only, never pushed).
- **No idea is open.** A18-A35, five blind idea passes (`research_notes/divergence_pass_2..5/ideas.md`; pass 1 is listed inside pass 2) and the workflow checks of 12-12 are closed with numbers in `IDEAS.md` and `EXPERIMENTS.md`.

## 2. What is measured about the limits (do not re-derive)

- A perfect expected-value emulator scores **about 0.114-0.116 on the board** (`research/ev_ceiling_native.py` 12-11; `research/p5_ceiling.py` and `p5_ceiling_v.py` 12-12, re-run by a skeptic). The conversion from hold-out to board (factor about 0.58) is the weakest part of that number.
- The truth's year-to-year noise is white (`research/red_noise.py` 12-08, `red_noise_ar1.py` 12-12).
- Our gap to that ceiling is a **per-cell 86-year offset**, spread thin: the ten largest (region, index) pairs hold 8 % of it. Frost days, ice days and tropical nights in regions 26, 16, 1 and 34 recur on both hold-outs with 0.0002-0.0005 each.
- Pool size, pool start and fit weights only trade SSP1-2.6 (wants more years) against SSP5-8.5 (wants near years); SSP3-7.0 stays flat (A28, A31, A32, A33, A34).
- Templates taken from the held-out run itself (an oracle for the local response) gain only +0.004 / +0.012 / +0.026 on lite (12-10).
- The forcing files hold prescribed emissions only; nothing about the SSP2-4.5 run itself (`docs/DATA_AUDIT.md` G).
- Two teams are above the ceiling: 0.1246 (since 10-02) and a new team at 0.11726 after three uploads (12-11). How is unknown; the reading in `EXPERIMENTS.md` 12-12 19:0x is an inference. **The rule-compliant field we can compare with is the plateau, which tops out near 0.111.**

## 3. Target for the new session

First place (0.1246) is above our measured ceiling. The working target is the top of the plateau: **0.108-0.111, i.e. +0.003 to +0.006**. Nothing on record is known to give that; the plan below is the list of what has not been tried, in order of expected value per hour. Be honest in every report about which of these produced nothing.

## 4. The user's rules that decide what may be uploaded

- **A slot goes only to a file whose mechanism passed its gate** (user, 12-12, "No, hold the slot"). No plain draws, no gate-failed files, unless the user asks.
- Two checked files exist and are **held**: `subs/native_K160_v14k_f64.parquet` (K=160 rebuild, ledger row 14, about an even chance of +0.0001, blind review clean with notes) and `subs/native_K128_v15h1850_f64.parquet` (pool from 1850; hold-outs -0.00073 / +0.00112 / -0.00083; no ledger row). Offer them again only if the user asks.
- Every upload: gate passed on the hold-outs, row in `PREDICTIONS.md` first, file checks (`research/check_build.py`), blind review (skill `blind-review`), then the user's yes in chat naming the file.
- Builds by Opus agents from a code-free plan in `plans/`; lite first, then the small local stores, then Kaggle. One light local job at a time. GPU quota: check it before planning (weekly reset Saturday 05:30 IST; about 3 h were used on 12-12).
- The user's own step: select the two finals on Kaggle (v11kp and v9sat by score) before the deadline.

## 5. Work plan, in order

### Step 1 (30 min, no compute): ask the user two things, then go on without waiting
1. Whether the target in section 3 replaces "first place" as the working goal.
2. Whether the slot rule stays as it is for the last three days. If the user relaxes it, the K=160 file is ready (checks and review done).

### Step 2: DONE 12-12 22:45 (workflow, 8 agents, every "never tested" row checked in `src/` and in the logs by a skeptic): `docs/COMPONENTS_1213.md`
Five public notebooks read in full (the 0.10015 recipe, the "above 0.105" kickstart whose claim is unverified, two notebooks at 0.0924, one without a score) and set against our code in eight component tables. **13 differences were never tested by us and 8 only on an old base.** The work queue that follows from it, in order (each needs an `IDEAS.md` row with its gate before the run):
1. **Free counts first (no emulation, minutes each):**
   - mean signed gap (template level minus target level) per period for the SSP2-4.5 build picks. One public recipe tilts its pick weights so that this gap is zero and reports untilted picks 0.45 K too cold by 2100; with `amp=0.9` a gap g leaves 0.1 x g x slope of bias in every late year. Below 0.1 K everywhere: drop. Otherwise a tilt in `core.nearest_picks` (new code).
   - number of mapped cell-days where tasmax < tas or tasmin > tas (we map the three temperatures independently; three public recipes clamp the order). A clamp is a daily-field edit and needs the user's yes if it is score-shaped.
   - share of land cell-months with a log-spread slope above 0.2 per K in absolute value (one recipe clips there). Under 1 %: drop.
   - trend over the 86 years of predicted minus true CDD, CWD and R10mm on the saved native arrays (`cache/v22a/b/c` truth; rain predictions are a control variant, so read with care). Our rain mapping never changes the number of wet days; one recipe does.
2. **Lite runs without new code** (added to the A36 sweep, same gate): `tlevel=1`, `spread=0`, `wscale=0.5 wcand=1.74`, `wscale=1.5 wcand=1.74`, `hist=0`, `same=0.6,0.31`. Note from the skeptic: `wscale` 1.0 and 1.5 gained +0.0005 / 0 / +0.0011-0.0016 on the qdm base on 12-10 (before 200 rain members) and were dropped because the SSP2-4.5 build's picks did not change at `wcand=1`; with `wcand=1.74` they do change.
3. **Small new code, training-only:** aerosol species beyond global SO2 in the warming-path model (`research/driver_forms.py`: BC ratio or a second aerosol mode); kill if the left-out rmse is not below 0.108 / 0.033 / 0.054 K or the SSP2-4.5 path moves less than 0.03 K. A 0.1 K path error costs about 0.008 on the board, so this is the item with the largest possible size; any path change is judged on hold-outs only (N3).
4. **Larger new code, only with a reason from the counts above:** rain quantile levels with dense tails (ours: 8 levels from 0.3); wet-day frequency in the rain mapping; full quantile mapping of temperature (the two-sided version was flat on 12-12).
5. **Reading the sweep's `so2=0.5` row:** with `so2` and `qdm` both on, the rain quantile fit takes the sulphur column at full weight (the 0.5 acts on the temperature shift only), so that run also changes rain: compare rain and temperature indices separately.
Not worth a run by size (stated in the table): 364-day years padded into the pool, Rx5day carry-in, seasonal harmonics, spread about the template's own monthly mean.

### Step 3 (3-4 h of light local runs): re-validation sweep of closed options on the current base
Why: the rule in `CLAUDE.md` ("a closed option is re-run when a setting it depends on changes") found the rain mapping gain on 12-10. Since most options were closed, the base gained pool centring, the saturated-cell rule, rain mapping and 200 rain members. Re-run on 12-12 and flat: `asym`, `amp` 0.85 / 0.95 / 1.0.
- **Started 12-12 22:31 as one background job (gate: `IDEAS.md` A36), logs `cache/log_lcv_1212_sw_*.txt`; a second job with the six runs of step 2 item 2 follows it. First result: `slow=1` 0.24486 / 0.06346 / 0.28051 (+0.00022 / 0 / -0.00115): fails. If the laptop was shut down, finish the missing rows (one log per row; a row is done when its log has three `nNSE=` lines).**
- **Read 12-12 23:59: the first ten rows all fail the gate** (table in `EXPERIMENTS.md`; best `K=96` with +0.00053 on the two hold-outs, `so2=0.5` -0.022 on SSP1-2.6). **All 16 rows read 12-13 00:49: A36 is CLOSED, step 3 is done.** Nearest to the line, both positive on all three hold-outs: `same=0.6,0.31` (+0.00039 / +0.00046 / +0.00065) and `wscale=1.5 wcand=1.74` (+0.00037 / +0.00006 / +0.00126); with 16 tries that is what chance gives, so a native run of either needs its own `IDEAS.md` row and gate first. (Earlier note, now obsolete:) Left to read: the six added rows (`tlevel_1`, `spread_0`, `wscale_0_5_wcand_1_74`, `wscale_1_5_wcand_1_74`, `hist_0`, `same_0_6_0_31`), then close A36 in `IDEAS.md`.
- (list as planned, now run:) Still to re-run on lite against 0.24464 / 0.06346 / 0.28166, one at a time, about 9 min each: `slow=1.0`; slope smoothing (`smooth`); `tlevel` 3 and 7; `gearly` 1 and 3; `center` 0.4 and 0.6; `K` 96 with `Kp=200`; half-year spread strengths (`sdw`, `sdc`); the sulphur predictor at weight 0.5 with its placebo. Write one gate for the sweep in `IDEAS.md` first: lite SSP3-7.0 + SSP1-2.6 at least +0.001, neither below -0.0003, SSP5-8.5 not below -0.0005.
- Anything that meets it goes to native hold-outs on GPU (three notebooks, about 1 h each), with a control where one exists.
- Expected: most rows flat. One hit of +0.001 natively is a real candidate for a slot.

### Step 4 (only if step 2 or 3 gives a reason): one build
Plan in `plans/`, Opus agent, lite, small stores, native hold-outs on three scenarios, `blind-review` before the GPU build and again before the upload question. A build takes 40-60 min on GPU.

### Step 5 (12-14 evening at the latest): end game
- Hand-over block in `HANDOFF.md` with the final state; remind the user to select the two finals.
- If a file passed its gate: ledger row, checks, review, upload question, in that order, with at least one slot to spare.
- The write-up (`IDEAS.md` B4, B5) is due only from the top 6; we are not near it. If that changes: thresholds must then be recomputed from the unpacked hist file, because WSDI / CSDI / R95p differ from the official path in up to 2.6 % of single member values (`research/p5_official.py`; score effect about 1e-6).

## 6. Do not repeat (closed with numbers; grep `IDEAS.md` and `EXPERIMENTS.md` first)

Second predictors of the response (quadratic, warming rate, fast/slow, local sulphur, two-dimensional template choice); per-band template choice; pool start 1850 / 1976 / 1991, level-weighted fit, half mixture of two pools; rain centring, rain smoothing, whole-pool rain, donor rain, full-strength rain mapping; member counts 48-223; pool centring above 0.5; saturated-cell limits; zero-side rare cells; calendar-time mixing of scenarios; warming rate as a pick coordinate; shared calendar-year signal; mean of driver forms; variance-reduction members; asymmetric spread; shift strength. The diagnostics that would only size these families again are also done.

## 7. Traps met in the last two days

- The downloaded `loso_*_pred.npy` of a hold-out notebook is its **last variant**. Reference temperature predictions: `cache/v23a`, `v23b`, `v19c`; truth: `cache/v22a/b/c`.
- CPU and GPU arrays are not bit-equal (ties at percentile thresholds).
- Mask cells with zero truth variance in every offline score (a false lead on 12-12 came from this).
- `make.emu` runs from inside `kernels/` with `../.venv/Scripts/python.exe`, without `-P`.
- Background jobs and agents die when the laptop restarts; Kaggle notebooks do not. Check `python -m kaggle kernels status` and fetch by hand.
- Give time estimates as a range with an outer bound.
