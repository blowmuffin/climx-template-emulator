# COMPONENTS_1213.md — public plateau recipes against our emulator

Written 2026-12-12 22:37 IST (for the session of 12-13). Sources: the five readers' reports of the pulled public notebooks (no notebook code or output was copied; nothing was re-pulled for this file), and on our side `src/driver.py`, `src/core.py`, `src/pipeline.py`, `research/lite_cv.py`, `IDEAS.md` (A, B, C), `EXPERIMENTS.md` (grep), `research_notes/divergence_pass_2..5/ideas.md`.

Notebooks (short names used below):

| short | notebook | stated score (all unverified unless a submission id is given) |
|---|---|---|
| RB | rishabhbafnaiiitd/extreme-aware-climate-model-emulation-kickstart | claims ">0.105+"; no outputs, no id, own check on 370 only with an approximate metric |
| AR | arsen123/climx-native-gmst-analog-emulator (v7) | 0.10015 public (submission 58810072); native LOSO 126 / 370 / 585 = 0.0360 / 0.1803 / 0.2165 |
| MA | moranzavdi/climx-native-analog-emulator-lb-0-09240 | LB 0.09240 (author); native 370 0.1742 |
| MC | moranzavdi/climx-cli08-native-analog-emulator | header LB 0.09240; base settings native 0.1749 / 0.0318 / 0.2122; final settings chosen on lite only |
| AJ | attentionjp/notebooka715de674a | none; CV-only notebook, no outputs, no SSP2-4.5 run |
| OURS | cfg of the best file: `K=128, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5, sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8, K_pr=200` | board and hold-out numbers: top block of `HANDOFF.md` |

Status words under each table:
- **tested**: a run on the current base (12-10 or later: rain mapping, 200 rain members) or a training-only driver diagnostic; row id / block date and number given.
- **old base only**: the only test predates 12-10.
- **never tested**: the searches found no run.
- Lite reference for every test proposed here: `K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 Kp=200 holds=ssp370,ssp126,ssp585` = 0.24464 / 0.06346 / 0.28166.
- A36 (written 12-12 22:31, open, running one at a time; `cache/log_lcv_1212_sw_*.txt`) already queues: `slow=1`, `tlevel` 3 / 7, `gearly` 1 / 3, `center` 0.4 / 0.6, `K=96`, `sdw=0 sdc=1`, `so2=0.5`.

---

## 1. Warming path

| | forcing terms | memory | fit | path used for SSP2-4.5 |
|---|---|---|---|---|
| RB | GHG ERF (standard simplified forms) + 2 spatial PCs of five aerosol emission fields (log10, cos-lat weighted) | two low-passes, tau_fast in 1..8, tau_slow in 20..400, chosen by LOSO GMST error | plain OLS, 4 standardized columns | raw fit, no smoothing, no residual term |
| AR | GHG ERF + global SO2 emission (linear) | one-pole EMA, tau 5 and 200 yr (started at 0 in 1850) | ridge 1e-3, 5 coefficients; hist 1850-2014 + three SSPs | fit + mean training residual (Gaussian sigma 1) decaying as exp(-i/3) |
| MA | GHG ERF + global SO2 / hist max | boxes 8 and 300 yr (GHG), 1 and 300 yr (SO2), started in equilibrium | ridge 1e-3, 4 features | raw fit |
| MC | as MA | as MA | as MA | fit + 21-year running mean of the mean training-SSP residual, **added to the whole path** and to the SSP template labels, not to hist labels |
| AJ | ln CO2, sqrt CH4, sqrt N2O, CFCs, five aerosol global means; each also as EMA 5 and 30 (30 features) | EMA 5 and 30 | ridge alpha 10 | CV path only; template labels = 9-year smoothed true GMST |
| OURS | F_ghg x (1 + c2 F_ghg) + s_so2 [ln(1 + E/s0) - ln(1 + 1/s0)], E = global SO2 / 1850 | five boxes 2, 8, 30, 120, 500 yr | non-negative least squares on the boxes, three non-linear parameters; hist counted once | fit + shared early anomaly in 2015-16 (`early=2`); template labels = fit + early + 5-year running mean of the run's own residual (`tlevel=5`) |

Differences and their status:

1. **Linear forcing with two time scales (all four fitted notebooks) against our curved forcing (c2) with five boxes.** Tested: `research/driver_forms.py`, 12-05 and 12-11 21:02 (A30): linear form LOSO rmse 0.278 / 0.069 / 0.147 against 0.108 / 0.033 / 0.054; path +0.10 K. Lite 12-08: -0.003 / -0.033 / -0.005. Board: v7lin 0.09508 against 0.10262 (C, "Linear driver").
2. **SO2 entering linearly (AR, MA, MC) against our log-saturating term.** Tested inside item 1 (the fitted forms of `driver_forms.py`; s0 is a fitted parameter, so the linear case is its limit). No separate number for "c2 on, SO2 linear".
3. **Aerosol information beyond global SO2 in the driver: two spatial PCs of five species (RB), BC / OM / SO4 global means (AJ).** **Never tested** as a driver input. (What was tested is different: local SO2 / BC as a predictor of the *response*, `research/response_cv.py` 12-05, no gain; A13 trained response with emission maps, closed 12-10.) Our `components()` computes a BC ratio and does not use it.
4. **Mean training-SSP residual added to the path of every year (MC, 21-year running mean).** Tested as a driver diagnostic, 12-08 11:36 (`research/common_year.py`): held-out residual against the mean residual of the two training SSPs, 2018-2100, correlation -0.02 / -0.18 / -0.16 annual and +0.40 / +0.15 / +0.10 for 11-year means; subtracting the common part makes the level error worse on 370 and 585 (0.047 -> 0.059, 0.065 -> 0.072), barely better on 126. Predates 12-10 but does not depend on the emulator base (GMST only). No emulator score was ever read for it: **old base only** by the rule, low priority.
5. **Shape of the early correction: AR decays exp(-i/3) from 2015; ours is a two-year step.** Number of years tested 12-05 (lite K=64: 0 / 1 / 2 / 3 / 5 years = 0.23854 / 0.23978 / 0.24004 / 0.23965 / 0.24002 on 370): **old base only**; `gearly` 1 / 3 are in A36. A decaying weight was never run (the A21 diagnostic of 12-10 says nothing is shared after 2015: correlation 0.25 / 0.22 in 2015, 0.07 / -0.01 in 2016).
6. **Template label: the forced fit alone (RB, AR, MA; MC adds the smoothed common residual) against our fit + 5-year running mean of the run's own residual.** Tested 12-05 on lite at K=64 (window 5: 0.24002 / 0.05798 against base 0.23901 / 0.05654; windows 1, 3, 7, 11 lower) and natively (+0.0007 on 370): **old base only**. A36 queues 3 and 7, not the pure forced label (window 1).

## 2. Template choice

| | pool | distance | draw | same-year share |
|---|---|---|---|---|
| RB | hist 1850-2014 + three SSPs, about 423 years, 364-day years padded and kept | abs gap of fitted GMT | Gaussian weight sigma 0.45 K, 48 draws per year without replacement, seed 42; fallback to the 2M nearest | none |
| AR | hist 1933-2014 + three SSPs, about 341 years (short years padded) | abs gap of fitted forced GMST | K=160: nearest, then counts proportional to exp(-d/1.5 K) by largest remainder (repeats) | 0.6 exp(-i/1.5) of the members, 2015 to about 2022 |
| MA | hist 1932-2014 + SSPs 2015-2099, about 338 years | abs gap of forced g | Gaussian b=0.5 K over the whole pool, 200 stratified draws with replacement | option present, off |
| MC | hist 1932-2013 + SSPs 2015-2099, 337 years | abs gap of forced g | Gaussian 1.2 K **with an exponential tilt so that the weighted mean template level equals the target**, 800 stratified draws with replacement | 0.5 exp(-(y-2015)/3), 2015-2022 |
| AJ | hist 1932-2014 only | none | fixed rotation: year (i + 7m) mod 83 | none |
| OURS | hist 1961-2014 + three SSPs, 365-day years only (308 years in the build, 223 in a hold-out) | abs gap of template level | the K nearest, each once (128 temperature, 200 rain, picked separately) | none (`same_frac` empty); the 2015-16 anomaly goes into the level instead |

Differences and their status:

1. **Distance-weighted repeats / kernel draws (RB, AR, MA, MC) against plain nearest-K.** `wscale` 0.5 / 1.0 / 1.5 on lite 12-07 (K=128: 1.5 gives +0.0018 / 0; K=64 fails), native 12-08 0.17789 / 0.03964 (flat); with `wcand=1` the SSP2-4.5 picks are identical to nearest-K (C, "Distance-weighted repeats"). **Old base only**, and `wcand` above 1 (weights over more than the K nearest, which is what the Gaussian draws over the whole pool do) has no run at all.
2. **Exponential tilt (MC).** **Never tested** (no hit for "tilt"; "level-balanced picks" appears only in the ban lists of the divergence passes, without a run). On our side every template is mapped to the target level, so a one-sided pick set costs only through `amp=0.9` (10 % of the mean signed gap) and the response error; MC maps too and still reports a 0.45 K cold bias of the untilted mean at 2100.
3. **Historical pool from 1850 (RB) or 1932-33 (AR, MA, MC, AJ) against 1961.** Tested on the current base: A31, lite 12-11 -0.00042 / +0.00151 / 0.00000, native 12-12 08:43 -0.00073 / +0.00112 / -0.00083 (gate failed); A32, 1976 and 1991 on lite 12-12 09:08 (monotone trade between hold-outs). 1932 itself was not run; it lies between two tested start years.
4. **Same-year share 2015-2022 (AR, MC).** Lite 12-05 (2015 only +0.0012 / +0.0007 at K=32; five years negative), lite 12-07 (60 / 31 / 16 / 8 / 4 %: 0.24194 / 0.05964 against 0.24130 / 0.05947, K=64), native 12-08: 0.17651 / 0.03951, "-0.0003 / -0.0001" against no share (C, "Same-year templates after 2016"). **Old base only.**
5. **364-day years (each run's 2100, hist 2014) kept as templates after padding (RB, AR) against excluded (ours, MA, MC).** **Never tested** (LESSONS F10 and pass 5 audit row A4 state the exclusion as a fact). Adds four years to 308, among them the hottest year of each SSP.
6. **Level-blind rotation over hist-only templates (AJ).** Not run as such and not worth a run: the notebook has no score, and our K sweeps (A28, 12-11) show that distance in level costs score. A hist-only or SSP-only pool (`hist=0` exists in `lite_cv.py`) has no logged run: **never tested**, low priority.
7. **No second coordinate in any final recipe** (MC's aerosol-state and warming-rate kernels are off): same as ours. Ours tested and closed: `so2_sel` (A5, 12-09), warming rate (pass 5 item 3, 12-12 17:58), latitude bands (A7, 12-10).

## 3. Temperature mapping

| | form | variance / tails | shrink | pool correction | order of tasmin, tas, tasmax |
|---|---|---|---|---|---|
| RB | per cell, month and variable: 29 quantile levels regressed (ridge) on [ghg_fast, ghg_slow, 2 aerosol PCs]; each template day keeps its position between the knots; anomalies from a 3-harmonic seasonal cycle, +-30-day windows | the whole distribution moves, tails by tail-width units | none | none | clamp: tasmax >= tas, tasmin <= tas |
| AR | monthly mean slope on forced GMST + orthogonal SO2 term x 0.5 | deviations from the modelled monthly mean x exp(bs dG), bs clipped to +-0.2 | 0.9 | centring 0.5 (non-same picks) | clamp as RB |
| MA | monthly mean slope per variable | none | none | none | nothing |
| MC | as MA | none | 0.9 | none (option off) | nothing |
| AJ | monthly mean slope + second coordinate S1 (SVD mode of the forcings) x 0.6 | anomaly from the template's own monthly mean x exp(b dG), b fitted on lite and interpolated | none | none | clamp as RB |
| OURS | per cell and month, mean linear in the template level, mid-month knots interpolated to days (`Response`) | deviations from the fitted mean at the template's state x exp(delta log sd), no clip (`spread=True`) | `amp=0.9` on the mean shift | `center=0.5`; then the saturated-cell edit | nothing after the mapping; the order is kept only on the days the saturated-cell edit changes |

Differences and their status:

1. **Full quantile mapping of temperature on forcing predictors (RB) against mean + spread.** **Never tested.** Nearest runs: asymmetric spread (cold and warm side separately), native 12-05 +0.0002 / 0 and lite on the current base 12-12 18:08: 0.24460 / 0.06345 / 0.28209 against 0.24464 / 0.06346 / 0.28166 (flat); two-band spread killed on size 12-11 (0.015 per K). Neither moves the tails separately from the body.
2. **No shrink (RB, MA, AJ) against 0.9 (AR, MC, ours).** Tested: A35, 12-12 18:36 on lite: 0.85 -0.00142 / +0.00012 / -0.00138, 0.95 +0.00059 / -0.00018 / -0.00060, 1.0 below the gate; 0.9 stays.
3. **No spread term at all (MA, MC).** Native 12-05: no spread 0.17294 / 0.03834 against 0.17412 / 0.03867 (FD and ID gain from the spread, SU and TR lose). **Old base only**; A36 has only the half-year variant (`sdw=0 sdc=1`).
4. **Clip of the spread slope at +-0.2 per K (AR).** **Never tested**; our slopes are unclipped (only the spread *centring* option has a clamp). At the build's template distance (0.30-0.34 K) a clip can only matter in cells with a noise-dominated slope.
5. **Orthogonal sulphur term on the mean shift (AR x 0.5; AJ's S1 x 0.6).** A2: lite 12-09 weight 0.5 +0.0008 / -0.0111 / +0.0003; native 12-09 13:08 +0.0007 on 370, +0.0002 on 585 (needed +0.0003), placebo not distinguishable (sd 0.0049 on 585). **Old base only**; `so2=0.5` is in A36. Slow-warming predictor (`slow=1`, A1): same status, also in A36.
6. **Clamp tasmax >= tas and tasmin <= tas after the mapping (RB, AR, AJ).** **Never tested.** Our mapped fields can break the order (three independent slopes and spread factors); the saturated-cell log counts "already broken before the edit" on edited days only, and no run measures it over all days.
7. **Pool centring 0.5 (AR, ours) against none (RB, MA, MC, AJ).** Tested: native 12-08 +0.0012 / +0.0004, board +0.0008; strengths 0.75 / 1.0 flat natively (A11, 12-10) and at K=72 (A23, 12-11). 0.4 / 0.6 are in A36.
8. **Seasonal resolution: 3 harmonics and +-30-day windows (RB) against mid-month knots.** **Never tested** (pass 2 idea 12 "sharper seasonal response": not followed, judged second order at 0.34 K).
9. **Spread applied to the anomaly from the template's own monthly mean (AJ) against the anomaly from the fitted mean (AR, ours).** **Never tested**; the two differ by (factor - 1) x the template's monthly residual, about 0.5 % of it at the build's distance.
10. **Spread slope fitted on the coarse grid and interpolated (AJ) / spatial smoothing.** Native 12-05: smoothed log-spread slopes 0.17504 against 0.17482 (+0.0002), mean and spread 3x3 / 9x9 0.17424 / 0.17305. **Old base only** (lite cannot test it; `plans/NEXT_SESSION.md` lists `smooth` for a re-run).
11. **Ridge on the response fit (RB: 1.0 on GHG, 30 on aerosol columns).** Not applicable to a one-predictor fit; no test.

## 4. Rain mapping

| | form | wet-day frequency | strength / centring | windows and levels |
|---|---|---|---|---|
| RB | quantile mapping in cube-root space, same machinery as temperature | **changes**: zero plateau of the fitted quantiles; dry days ranked by depth inside their dry spell, so the days next to rain turn wet first | full strength | 12 months (+-30 days), 29 levels 0.005..0.995 |
| AR | quantile-delta mapping, ratio (qt + 0.1) / (qs + 0.1), linear in forced GMST + SO2 term x 0.3 | unchanged (dry stays dry) | 0.8; `pr_center=0.5` on the quantiles | 4 seasons (v7), 8 levels 0.3..0.995; monthly variant +0.00002 |
| MA, MC | factor exp(slope x dg) per month from the log monthly mean | unchanged | 1.0 | 12 months |
| AJ | log-mean factor per month, coefficient maps 5x5 smoothed and blended 0.5 with the coarse-grid slope, factor clipped to 0.2..5; plus a "sharpening" exponent 0.03 dG that conserves the month total | unchanged | 1.0 | 12 months |
| OURS | quantile-delta mapping, ratio (qt + 0.1) / (qs + 0.1), quantiles linear in the level (`qdm=0.8`); 200 rain members picked separately | unchanged (dry stays dry) | 0.8; no rain centring | 4 seasons, 8 levels 0.3..0.995 |

Differences and their status:

1. **Wet-day frequency allowed to change, with dry-spell-depth ordering (RB).** **Never tested.** Related ideas were written and not run: pass 2 idea 5 (index-aware knots at 1 mm, 10 mm, pr95; its kill test on the trend of predicted minus true wet-day counts has no logged result), pass 3 idea 20 (two-part mapping, rated weak, not run). CDD, CWD, R10mm score -0.006 to +0.008 natively against a ceiling of about 0.01-0.03 each (12-11 21:00).
2. **Levels: 29 with dense tails from 0.005 (RB) against 8 from 0.3.** **Never tested** (`QLEVELS` is a constant).
3. **Month blocks (RB, AR session 9, MA, MC, AJ) against seasons.** Tested: `qmonth` lite 12-10 16:30 0.24399 / 0.06312 / 0.28283 against 0.24400 / 0.06311 / 0.28236; native 12-11 08:25 0.18079 / 0.04082 against 0.18081 / 0.04082 (A20). Flat, as AR's own +0.00002.
4. **Full strength (RB, MA, MC, AJ) against 0.8.** Tested: A27, 12-11 13:38: lite 200 members at 1.0 0.24422 / 0.06332 / 0.28274; native nothing over the reference.
5. **Mean scaling only (MA, MC, AJ).** Tested: `pr_clip=0.7` lite 12-10 +0.0010 / -0.0001 / +0.0121 over unmapped rain (the quantile form: +0.0031 / +0.0001 / +0.0171); native 12-10 14:03 -0.0005 (A16).
6. **Centring of the rain quantiles (AR `pr_center=0.5`).** Tested in another form (log monthly mean): A18 native 12-11 +0.00048 / -0.00003 with the reversed-years control gaining as much; A26 time-constant form redundant with 200 members (12-11 13:35). The quantile-level form itself has no run.
7. **Sulphur term on the rain quantiles at weight 0.3 (AR).** **Never tested.** Note from reading the code (not from a run): with `so2` on and `qdm` on, `fit_quantiles` uses all predictor columns and `qdm_ratio` moves them at full weight (the weight `pw` acts on the temperature mean shift only), so the A36 run `so2=0.5` also changes rain, at weight 1.0. Its rain indices have to be read separately from the temperature ones.
8. **Smoothing of rain coefficients (AJ 5x5 and blend with the coarse slope).** Tested: `qsmooth` 1 / 2 / 4 native 12-11 0.18083 / 0.18082 / 0.18075 against 0.18081 (A20).
9. **Sharpening exponent (AJ).** Not run as such; the quantile mapping gives the upper quantiles their own ratio, which is the fitted form of the same effect. No test needed unless item 2 shows the upper levels matter.
10. **Rain uses the same members as temperature (all notebooks) against a separate set of 200.** Tested: A17 native 12-10 +0.00046 / +0.00031, SSP5-8.5 12-11 10:04; whole pool A22 failed a file check (12-11 09:15).
11. **Rx5day carry-in from the template's own preceding four days (MA, MC) against the member's previous target year (RB, AR, AJ, ours).** **Never tested**; touches only the 5-day sums of 1-4 January.

## 5. Early years (2015 onward)

| | what is done |
|---|---|
| RB | nothing; filters run through 2014 |
| AR | same-year share 0.6 exp(-i/1.5); path offset decaying exp(-i/3); centring from the other picks only |
| MA | nothing (same-year option off); no rain carry-in in 2015 |
| MC | same-year share 0.5 exp(-(y-2015)/3) to 2022; residual-corrected path; no carry-in in 2015 |
| AJ | nothing |
| OURS | mean 2015-16 residual of the training SSPs added to the level of the target and of the SSP templates (`early=2`); no same-year members; no carry-in in 2015 |

Differences: the same-year share (section 2 item 4, **old base only**), the shape and length of the level correction (section 1 item 5, **old base only**, `gearly` 1 / 3 in A36). Copying January 2015 from the training SSPs was closed on size (C, 12-08, a few 1e-4). A21 (12-10 15:20) measured nothing shared after 2015.

## 6. Year 2100 and calendar

| | target 2100 | 364-day template years | thresholds |
|---|---|---|---|
| RB | time axis of ssp126, so 364 days (incidental) | kept, missing day copied | 5-day window, type 8, hist 1961-1990 |
| AR | first 364 days | kept, last day repeated | as official, on GPU |
| MA, MC | first 364 days of the template | excluded | as official; MC truncates the window at the series ends |
| AJ | first 364 days, December with 30 days | n/a (hist only; 2014 kept) | as official |
| OURS | first 364 days (`last_days=364`) | excluded | official logic from the packed hist (pass 5 item 5: identical to the official code on mapped fields, worst 7.3e-5 sd) |

Differences: only the pool membership of the 364-day years (section 2 item 5, **never tested**). The 364-day target itself is LESSONS F8 / M2 (lite 0.167 against 0.232 when padded, 12-05), the same in every recipe.

## 7. Spatial and other steps

| | scored cells | unscored cells | smoothing | other daily-field step |
|---|---|---|---|---|
| RB | all cells alike | emulated | none | none |
| AR | land | emulated in a second pass | none (options at 0) | none |
| MA, MC | land | left at the sample-submission climatology | none | none |
| AJ | land | not produced | rain coefficients 5x5, sulphur slope 3x3 | none |
| OURS | land | emulated with 8 members | none | **saturated-cell edit** (`sat`): cells with a rare dip below 365 days are made event-free in every member |

Differences: the saturated-cell edit exists only on our side (A14: native 12-10 +0.00152 / +0.00076, board +0.00144; looser limits flat, A15). Smoothing: section 3 item 10 and section 4 item 8. Unscored cells do not enter the score. Nothing here is untested on our side.

## 8. Members and aggregation

| | members | repeats | mean |
|---|---|---|---|
| RB | 48 | none within a year | unweighted mean of the indices |
| AR | 160 | yes (counts from the weights) | unweighted |
| MA | 200 | yes (draws with replacement) | unweighted, by multiplicity |
| MC | 800 (lite: saturates near 400) | yes | unweighted, by multiplicity |
| AJ | 16 (CV only) | none | unweighted |
| OURS | 128 temperature + 200 rain, each template once | none | unweighted |

Differences and their status:

1. **Member count.** Tested on the current base: A28, native 12-11, K = 128 / 96 / 72 / 48: 0.18127 / 0.18155 / 0.18175 / 0.18090 (370), 0.04113 / 0.04159 / 0.04094 / 0.03940 (126); no change taken. Rain: A17, A22.
2. **Many more draws than pool years, weighted (MA 200 of 338, MC 800 of 337).** This is section 2 item 1 (kernel weights over the whole pool): `wcand` above 1 **never tested**, `wscale` **old base only**. A plain whole pool was flat natively on 12-05 (K=223: 0.17431 against 0.17412) and lost for unmapped rain.

---

## Summary of what is open

**Never tested** (13): aerosol PCs / BC / OM in the driver; exponential tilt of the picks; 364-day years as templates; hist-only or SSP-only pool; full quantile mapping of temperature; clip of the spread slope; order clamp of tasmax / tas / tasmin; finer seasonal resolution of the response; wet-day frequency change in the rain mapping; denser rain quantile levels; sulphur term on the rain quantiles at its own weight; Rx5day carry-in from the template's own days; spread around the template's own monthly mean (negligible by size).

**Old base only** (8): pure forced template label (`tlevel=1`); kernel / distance-weighted repeats (`wscale`, with `wcand` above 1 new); same-year share; early-anomaly length (A36); no spread term (`spread=0`); sulphur and slow predictors (A36); slope smoothing (native only); common-residual path correction (driver diagnostic only, base-independent).

By expected size, the three that touch the indices with the largest measured gap to the ceiling (12-11 21:00: TXx, TNn, WSDI, CSDI and the six rain indices) are: full quantile mapping of temperature (section 3 item 1), wet-day frequency in the rain mapping (section 4 item 1), and the order clamp (section 3 item 6, a correctness question as much as a score one). The kernel draw with a tilt (section 2 items 1-2) is the one difference that both the 0.100 recipe and the CLI08 notebook have and we have never run at the build's settings.
