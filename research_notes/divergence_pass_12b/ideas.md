# Divergence pass 12b (lens: code mechanics, line by line), written Sun Dec 13 16:31 IST 2026 (from `date`)

Read-only pass. Scripts and logs are in this folder: `lcv.py` (copy of `research/lite_cv.py` with two test switches `sdmode=resid`, `amode=split`), `log_sdresid.txt`, `log_asplit.txt`, `f1_drift.py`, `c1_seam.py`, `c2_gsl_nan.py`. Reference line for every lite run: `K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 Kp=200`, 0.24464 / 0.06346 / 0.28166 (370 / 126 / 585).

## 0. Verdict first (blunt)
The code path from our daily fields to the score holds **no lever above about 0.0003**. Every step I read matches the official code (below), and the two real mechanical mismatches I found in how the daily fields are made (the spread response is measured on something other than what `apply` scales) move the three lite hold-outs by -0.0002 .. +0.00004, i.e. noise. What is left in this lens is (a) things the fast engine already reproduces exactly, (b) things that only matter for a truth file we cannot see, (c) sampling-noise ideas whose bound is below the native noise. If the idea session wants a stop signal for the code lens, this is it.

## 1. What the official code does with our numbers, and what ours does (step by step)

| Step | Official (file:line) | Ours | Match |
|---|---|---|---|
| Units | pr kg m-2 s-1 x 86400 to mm/day, float32 (`indices_xclim.py` `_precip_da_mm_day`, KG_M2_S_TO_MM_DAY); temperatures K | store: tas* int16 steps of 0.005 K (`kernels/store_body.py:107-110`, `native.py:decode`), pr float16 in mm/day | yes up to rounding: float16 flips `pr>=1` on 7e-5 and `pr>1` on 1.3e-4 of days, `pr>=10` on 4e-5 (`research_notes/divergence_pass_12b` inline check on lite SSP3-7.0) |
| SU, TR, FD, ID | `xci.generic.threshold_count`, strict `>` for SU/TR, `<` for FD/ID, K thresholds 298.15, 293.15, 273.15 (`indices_xclim.py:fd..tr`) | `fastidx.py:67-69` with float32 constants | yes (0 diffs, 8a) |
| TXx, TNn | monthly `tx_max` / `tn_min`, then `resample(YS).max/min` (`utils/indices_utils.py:format_indices`) | annual `max` / `min` (`fastidx.py:66`) | identical (max of monthly max = annual max) |
| WSDI, CSDI | `data > tx90[doy]` (`<` tn10), `windowed_run_count(window=6)` per calendar year (`_spell_stat_from_mask`), runs do not cross years | `spell_days(mask, 6)` per year (`fastidx.py:44-48`) | yes |
| Percentile base | `percentile_doy(da, window=5, per)`, no bootstrap, hist 1961-01-01..1990-12-31 of the TRUTH run (`_percentile_threshold`), window runs over the contiguous series (Dec 31 sees Jan 1-2 of the next year) | `fastidx.percentile_doy` (alpha=beta=1/3, contiguous padded series), from the packed hist store (`native.py:thresholds`) | yes; packed 0.005 K and float16 rain change thresholds by <=0.0025 K (about 1e-6 score, 8a) |
| GSL | xclim `growing_season_length(tas, 5 degC, window 6, mid 07-01)` from **tas** (`indices_xclim.py:gsl`, `_ensure_var`: tas if present, else (tasmax+tasmin)/2) | `growing_season(tm)` with the mapped `tas` (`fastidx.py:51-64`); my edge test: never-warm 0, always-warm 365, no NaN anywhere (`c2_gsl_nan.py`), same values as `I.gsl` | yes |
| Rx5day | `max_n_day_precipitation_amount(window=5, freq=MS)` on the continuous series then annual max: windows ending Jan 1-4 use the previous December; first 4 days of 2015 are NaN | `indices_pr` with a 4-day tail of the member's previous year (`fastidx.py:78-83`, `core.py:1049-1053`), `None` in 2015 | yes. The tail comes from another template than January (a seam). Only 1.22 % of annual Rx5day maxima end on Jan 1-4 on lite SSP3-7.0 (uniform 1.10 %, `c1_seam.py`) and the lag-1 rain correlation is small, so the seam cost is <1e-5 |
| CDD, CWD | `pr < 1`, `pr > 1`... per year (resample_before_rl) | `run_back(pr < 1.0)`, `run_back(pr > 1.0)` | yes |
| R95p | threshold = 95th pct of ALL days (wet and dry) of hist 1961-90, window 5, converted to mm/day; sum of pr on days `>` threshold | `fastidx.py:84` | yes |
| R10mm, SDII | `wetdays(10 mm/day)` (`>=`), SDII `pr >= 1`, 0 if no wet day | `>= 10.0`, `cnt>0` ratio, 0 else | yes. Mean over members of the per-member SDII ratio is the right target (the truth is a per-year ratio) |
| 2100 / 2014 | 364 days, ends Dec 30; truth variance includes the 364-day year | `last_days=364`, `thr[:D]`, 364-day years kept out of the pool (`pipeline.make_pool`, `nd == 365`) | yes |
| nNSE | per cell `1 - mse/var` (ddof 0), `valid = var > 1e-6`, `r2/(2-r2)`, cos-lat weights inside each of 46 regions, regions equal, indices equal (`rnNSE.py:score`) | `core.Scorer` | yes |
| Submission order | row = t*192*288 + lat*288 + lon, lat ascending | `pipeline.write_submission` | yes (board scores prove it) |

Metric facts that fall out of the lines (no code change implied): the ten smallest AR6 regions hold 7.4 % of the scored cells and 21.7 % of the score weight (`rnNSE._MASK_RLE`, 46 regions, 134 to 5652 cells); cell influence ranges over a factor 9.6 (cos weights included). nNSE = r/(2-r) has slope 0.5 at R2 = 0 and 1.0 at R2 = 0.6, so one unit of R2 on WSDI/GSL/SU/TR is worth twice one unit on a low-R2 index; nothing in a mean-of-members emulator can use this, because it has no per-index knob (closed in 7b M2/M3).

## 2. Where the mean over members meets a nonlinearity (what I found)
1. `core.py:659-664` (`monthly_stats`): the log spread is `d.std(0)` of the days of a calendar month, about the month's own mean. It contains the seasonal drift inside the month and none of the template year's monthly-mean anomaly. `core.py:432-436` (`apply`) scales `x - mu_i`, the deviation from the FITTED interpolated seasonal curve, which has no drift and has the monthly anomaly. So the fitted slope and the thing it multiplies are different quantities. Measured on lite hist 1961-2013 (tasmax, `f1_drift.py`): variance of `x - mu_fit` over variance of the within-month spread is 1.05-1.48 (all cells), 1.4-2.0 in |lat|<30, 0.8-1.5 in mid-latitudes (below 1 in Sep-Oct at 30-60 deg because the drift share is largest there). Real mismatch, no score value (section 3, ideas 1 and 2).
2. The member mean of an index is the right target for every index (counts, runs, sums, ratios, annual max): each is a function of one member-year, and the truth is one more draw of the same function. The only places where an average of members could differ from E[index] are (i) the pool-state offset (finite templates reused over many target years), already measured and attacked by centring, (ii) the level mapping error, which is quadratic in the pick distance (0.34 K in the build), closed (quadratic response, tilt). Nothing new in the code.

## 3. Ideas (each: P that a strong team also finds it; rule; code lines; mechanism; size; kill test)

All of them respect RULES N1: the change is on the daily fields, the indices come from the official code, the final step is the unweighted mean over members. None uses the board.

**1. Spread slope measured on what `apply` scales (drift-free, with monthly anomaly) (P 3 %). TESTED, CLOSED.**
- Rule: "daily fields -> official index code -> unweighted mean over realizations of one emulator".
- Lines: `core.py:659-664` (measure) vs `core.py:432-436` (apply).
- Mechanism: refit `logsd` from `sqrt(mean((x - level(P_i))^2))` per month (lcv.py `sdmode=resid`; two-stage: fit the mean response first, then the spread on the residual).
- Size predicted: up to the spread-response worth in the transition months, +0.0003..0.0006.
- Result: 0.24443 / 0.06350 / 0.28138 against 0.24464 / 0.06346 / 0.28166 = -0.00021 / +0.00004 / -0.00028. Kill criterion (sum of 370+126 >= +0.001, neither below -0.0003) fails by an order of magnitude. The spread response is evidently insensitive to this definition at the 0.34-0.65 K pick distances.

**2. Spread factor on the within-month part only; the template's monthly anomaly stays unscaled (P 2 %; same family as pass 2 idea 4, interannual-band spread). TESTED, CLOSED.**
- Lines: `core.py:432-436`; implemented as `y_new = y - (m_i - mu_i)(f - 1)` with `m_i` the template's own monthly means interpolated by `month_matrix` (lcv.py `amode=split`).
- Mechanism: the monthly anomaly variance is 5-100 % of the scaled variance (section 2, item 1) and its true change with warming is not the within-month change.
- Result: 0.24462 / 0.06343 / 0.28153 = -0.00002 / -0.00003 / -0.00013. A no-op, as expected when f - 1 is a few percent. Closed with the number.

**3. Centring that includes the damping term (P 1 %; subsumed by tilt).**
- Lines: `core.py:346-356` (`_pool_resid`: members' mean residual minus the fit at the members' mean state) against `core.py:410` (`amp * delta`).
- Mechanism: the mapped members' mean level is fit(Py) + (amp - 1) * slope * (Py - Pbar) + the pool residual. Centring removes only the pool residual. With amp 0.9, slope about 1.2 K/K and the build's late signed gap -0.26 K, the members sit about 0.03 K too cool late. That is the same signed gap that `tilt` removes by picks (A39 / A47, native running).
- Size: curvature 0.4 per K^2 x 0.03^2 x about half the years = 2e-4. Below the native noise.
- Kill test: none worth GPU; if A47 passes it is moot, if it fails this is below the same noise. Do not run.

**4. Time-shifted copies of the templates (sub-seasonal bootstrap of the anomalies) (P 4 %).**
- Rule: still one emulator, members are realizations. Needs no new data.
- Lines: `core.py:941-992` (`emulate`), `core.py:1009-1075` (`emulate_tm`): a member is one template year; copies with the anomaly series `x - mu_i` rolled by s in {-9, -5, +5, +9} days (circular, seasonal cycle kept) enter as extra pool rows through the `src` mechanism (`pipeline.members`, duplicated rows exist already for same-year templates).
- Mechanism: K = 128 nearest templates x 5 shifts = 640 members at the SAME level distance. This removes the doy-placement part of the Monte-Carlo noise of the count and run indices near their thresholds (SU, TR, FD, ID, WSDI, GSL). It cannot remove the interannual part (the monthly anomalies survive a shift) nor the pool-state offset.
- Size: sampling noise of the member mean is about 1/K of the truth variance (0.8 % at K = 128, 0.6 % at 160); the placement share is at most a third of it on 6 of 15 indices: +0.0003 at the very best, and K 48-223 is flat natively (+-0.0005), so below the noise.
- Kill test (about 12 min on lite, three hold-outs): `lcv.py` with shifted virtual pool rows for the temperature pass only. Kill if the sum 370+126 < +0.0007 or any hold-out below -0.0003. I did not run it; it needs about 40 lines in the lite harness and the bound is under the lite noise of 0.001 for two hold-outs.

**5. Truth calendar assumption (P 2 %; cannot be tested).**
- Rule: n/a. Lines: `indices_utils.py:unify_calendar` is applied to the index outputs only, the daily files are cftime noleap (checked on lite: 31389 = 86 x 365 - 1 days, no Feb 29, stamped 12:00, ends Dec 30 2100).
- Mechanism: if the organizers had produced the truth from a standard-calendar copy, doy of March-December in leap years would be one day off against thresholds, a 4-year period in WSDI, CSDI, R95p. Our hold-outs could not see it (training truths are computed with our own code).
- Size: unknown, could be 0.005 if true; probability tiny because the same code made the baseline scores in `external/ClimX/results_full` and the organizers state the code path.
- Kill test: none available without the truth. Do nothing.

**6. Stitched Rx5day seam (P 1 %). CHECKED, NO LEVER.** 1.22 % of annual maxima end on Jan 1-4 (`c1_seam.py`), seam rain from an independent template; cost <1e-5.

**7. float16 rain and 0.005 K packing as a threshold-tie source (P 3 %). CHECKED, NO LEVER.** Flip rates 7e-5 / 1.3e-4 / 4e-5 of days at 1 mm (>=, >) and 10 mm (>=). After the multiplicative or quantile mapping the template amounts are continuous anyway.

**8. GSL NaN or zero-season handling in the official code (P 1 %). CHECKED, NO LEVER.** `I.gsl` returns 0 for never-warm, 365 for always-warm cells, no NaN (`c2_gsl_nan.py`), same as `fastidx.growing_season`.

**9. Region-weight-aware validation noise (P 8 %; process, not model).** Ten regions carry 21.7 % of the score and have 134-224 cells; the native hold-outs use every 3rd cell, so those regions are scored on 45-75 cells and carry the largest sampling noise of the gate sum. Mechanism: gates written as sums over all regions can pass or fail on a few small regions. Size: changes decisions, not the file. Kill test: bootstrap the stride-3 native arrays over cells within regions (`research/a34_mix.py` pattern, 5 min) and report the sd of the 370+126 sum from the 10 smallest regions alone; if it is under 0.0002 drop the idea.

**10. Fast-engine / official equivalence on STITCHED members, with the build's actual seams (P 5 %; audit).** 8a tested synthetic edge cases and single-template years; no test joins Dec of template A with Jan of template B in the official path. Rx5day is the only index that reads across the seam, and the official code on a stitched series equals the sum I described (rolling on the continuous series). Size: 0. Kill: already dead by the argument; listed so that nobody spends GPU on it.

**11. Gate-side mismatch between lite and native scoring of the same hold-out (P 6 %; process).** Lite: scorer weights are children counts of the NN-upscaled cell (`lite.scorer`, 12 x 18 cells weigh as 16 x 16 blocks with region codes of the children); native: cos weight per cell. The lite gate therefore weights coastal/region-border cells differently from the native and board score. Size: changes which lite option looks real; the three native-checked options moved the board within the stated 48-95 % ratio, so no action. Kill: n/a.

**12. Day-of-year threshold ripple and member sampling per day (P 3 %; analysis only).** The truth thresholds carry ripple (150 days per doy, 30 years of autocorrelated weather: sd about 0.2 of the daily sd). Our members exceed these same thresholds, so the ripple is reproduced exactly; the member mean estimates the exceedance probability of each day with sd sqrt(p(1-p)/128) = 0.026 per day, and WSDI integrates about 365 such days with runs. This is the Monte-Carlo noise of idea 4 seen from the other side; same size bound.

## 4. Top 5 and ranking
1. **Idea 9** (region-weighted gate noise): only item that can change a decision before the deadline; costs 5 minutes on saved arrays.
2. **Idea 4** (time-shifted template copies): the only mechanism that adds members at no level distance; bound +0.0003, not run.
3. **Idea 1 / 2** (spread definition): run, closed, numbers above; record them in IDEAS so the family is not re-proposed.
4. **Idea 3**: only as a note under A47 (tilt removes the same gap).
5. **Idea 5**: do nothing, but keep the assumption visible in the register (truth calendar = noleap, untestable).

## 5. Honest answer to the lens question
Is there a place where the member mean meets a nonlinearity so that a rule-respecting different formation of fields or members changes the expected score? Only through sampling noise and pool-state offset, and both are measured at <= 0.001 with the data we have. Is there a mismatch between how the truth is computed and how ours is? In all the lines read, no: the fast engine equals the official code, thresholds come from the same truth hist and the same window and percentile method, 364-day years are reproduced, the unit conversions agree. The only unverifiable item is the calendar of the board's own truth file.
