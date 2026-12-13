# ClimX divergence pass 7b: reverse engineering the two scores above our ceiling

Written Sun 2026-12-13 09:0x IST (`date`). Blind proposer 7b: I read FACTS, PROBLEM, RULES, COMMUNITY, rnNSE.py, IDEAS, passes 1-6. I did not read HANDOFF, plans, reports or LESSONS.
Lens: assume SajayR (0.11726) or KAIST (0.1246) is fair. List every mechanism that could fairly add +0.01 to +0.02 over a good analog emulator, and check each one against our numbers.
New diagnostics, all research-only (N1b), on the saved native hold-out arrays (truth and prediction from `v23a`, `v23b`, `v19c`; zero-variance cells masked):
- `research/d7b_target.py`
- `research/d7b_target2.py`
- `research/d7b_shrink.py`
- `research/d7b_ceil245.py` (it also reads `subs/native_K160_v14k.parquet`)
- `research/d7b_fprint.py` (it also reads `cache/lite_aer.npz`)

## 0. Bottom line

- **No fair mechanism worth +0.005 or more survives our numbers.** An expected-value emulator has a board ceiling of about 0.112-0.117. I now get that from a second route that does not use the 0.58-0.7 conversion factor (section 1, M1). One less defensible noise choice gives up to 0.13; that rests on the bounded-count indices and is settled by idea 4.
- **SajayR (0.117)** sits at that ceiling. Any of these would explain it:
  - an emulator that is about 0.01 better than ours at the SSP2-4.5 per-cell offsets;
  - a path that is luckily about 0.1 K cooler (worth at most +0.002 to +0.0045 on the board, see M8);
  - some mix of the two.
- **KAIST (0.1246)** is about 0.008-0.01 above any expected-value emulator.
  - The fair mechanisms that could beat the expected value are: the metric-optimal target, information about the realization, and luck. Together they bound at about +0.002 on the board.
  - KAIST uploaded before the 10-15 rule tightening, so index-level post-processing is the most likely explanation. It is not open to us.
- **Recommendation:** stop the search for +0.01 fair levers. What remains is worth 1e-4 to 1e-3 each.

## 1. Mechanism check

Units are total score, i.e. the sum over the 15 indices divided by 15, on native hold-outs. Hold-outs are written as 370 / 126 / 585.

### M1. Our ceiling is wrong (the precondition for everything else)

The new route, `d7b_ceil245.py`, computes the formula ceiling per scored cell as 1 - s2/(S + s2*85/86):
- S is the temporal variance of our own member mean;
- s2 is the noise from the cubic residuals of the training truths;
- cells our file predicts as saturated count 1.

How the formula compares on the hold-outs:

| | 370 | 585 | 126 |
|---|---|---|---|
| Formula ceiling | 0.230 | 0.278 | 0.096 |
| Ours | 0.181 | 0.2165 | 0.041 |
| Ours / formula | 0.79 | 0.78 | 0.43 |

- The formula overstates count indices (CSDI 0.199 against a truth-cubic 0.027). That does not matter here, because I only compare ratios.
- **On the board** the formula depends on which noise source stands in for SSP2-4.5's own noise:
  - the per-cell mean of the 126 and 370 noise (the defensible choice for an interior scenario): **0.130-0.136**;
  - 126 noise alone: 0.152; 370 noise alone: 0.150.
- With the mean noise, our board score is 0.10524 / 0.130-0.136 = **0.77-0.81 of the formula, the same fraction as on 370 and 585.**
- On 370 the defensible ceiling (0.1985) is 0.863 of the formula. Applying the same factor to the board formula gives a board EV ceiling of **0.112-0.117**. This agrees with the 12-11 and 12-12 estimate.
- The single-scenario noise variants would give up to about 0.13. That spread comes entirely from FD, ID, CSDI, SU and TR, where the formula is uncalibrated (bounded counts). Idea 4 settles it.
- Verdict: **probably not wrong by +0.01**. The residual doubt sits in the count indices.

### M2. A different target than the expected value (convexity, the 1/Var weighting of the ratio, validity masking)

Derived from rnNSE: for a fixed prediction the cell score is f(m) = (1-m)/(1+m) with m = MSE/Var(truth). The optimum is a weighted mean of truth realizations with weights 1/((1+m)^2 Var). Two measurements, `d7b_target2.py`: a bootstrap world per cell (EV = cubic of the truth, noise = resampled residuals), with the weighted target fitted on 600 worlds and scored on 600 fresh ones.

- **Analytic trend shrink** a = 1 - 2(1-rho)/86 (the first-order effect for symmetric noise): **-0.00002 / -0.00002**. The EV is already optimal.
- **Out-of-sample weighted target:**
  - Continuous indices (TXx, TNn, WSDI, Rx5day, CDD, CWD, R95p, SDII): **at most 1e-5 each**.
  - Count indices: CSDI +0.00055 / +0.00045, GSL +0.0003, SU/TR/FD/ID +0.0001-0.0003 each, R10mm +0.00005-0.00009.
  - **Total +0.0015 / +0.0016** on 370 / 126.
- This sits in the A14 / zero-side family: mode over mean in bounded, zero-inflated cells.
- My first, in-sample version showed +0.0035-0.004. That number is optimism from fitting 86 values on the same worlds and must not be quoted.
- On the real arrays, `d7b_shrink.py` tested the legal shapes of it:
  - CSDI scaled by 0.85 everywhere: +0.00036 / -0.00001 / +0.00053.
  - CSDI scaled by 0.7: +0.00047 / -0.00017 / +0.00077.
  - The sign follows the path bias: SSP1-2.6's driver runs warm, so CSDI is already too low there.
  - Soft shrink of low-rate FD/ID/SU/TR cells: +0.0001-0.0005 on 370, about 0 on 126.
  - All of these grid points were picked in-sample.
- **Verdict:** at most about +0.001 on the board, and it is a variant of banned ideas (pass 1 #10, pass 2 #18, pass 5 R4, pass 6a #1-2). It fails the A36-style line: 370 + 126 = +0.00035 against the +0.001 needed. **Closed. The continuous-index part is now closed by a number, not by argument.**

### M3. Trend amplitude (per-index damping or amplification)

`d7b_target.py` gives an oracle bound of the best global anomaly scale per index, chosen with the truth: **+0.0003 / +0.0012 / +0.0020**.
- On 126 every index wants a of 0.6-0.8; on 585, FD and ID want 0.8-0.9. Both are extrapolation and path effects.
- CSDI wants 0.6-0.7 on all three hold-outs, worth 0.0001-0.0003 only.
- Applying it per index would be index-level, which is illegal; per variable it is `amp`, which is closed.
- **Dead.**

### M4. Systematic per-index signed bias (mapping bias)

Oracle removal of a per-index, per-28-year-window bias in truth-sd units: **+0.0004 / +0.0019 / +0.0023**.
- The signs flip with the hold-out: TR, WSDI and TNn are +0.1 to +0.2 sd on 126, and -0.05 to -0.1 sd on 585.
- That matches the driver's LOSO bias (126 warm, 585 cool), so it is a path effect (N3).
- The one exception is early CSDI: +0.09 / +0.11 sd on 370 / 585 but -0.02 on 126. Its bound is 0.0003. **Dead.**

### M5. Information the truth run shares with the training runs

- **The 2014 branch state:** used (`early=2`; `gearly` closed).
- **Solar cycle or other calendar-year forcing common to all SSPs:** closed by `research/common_year.py` (12-08). The annual correlations are -0.02 to -0.18.
- **The thresholds from truth hist 1961-1990:** they enter our members and the truth identically, so there is nothing to exploit. The in-base share is 0.2 % of build member-years.
- **The forcing files:** prescribed and smooth.
- **Dead.** The only realization information that exists is already used.

### M6. Scenario composition (aerosols): the fair way SajayR could have a better SSP2-4.5 response

`d7b_fprint.py` tests whether the per-cell 86-year offset difference between hold-outs tracks the emission difference of the same pair, with a rotated-map placebo:

| Pair | Real r | Placebo r | Reading |
|---|---|---|---|
| 370-126 | +0.09 to +0.21 | +0.02 to +0.21 | indistinguishable |
| 585-126 | (no clear signal) | as large as the real r | indistinguishable |
| 585-370 | TR +0.30, TXx +0.15, WSDI +0.12 (SO2) | -0.15 to +0.01 | real but weak |

- Even in the 585-370 pair, r² is at most 0.09.
- The offsets are anti-correlated only against 126 (TXx: 370-126 -0.62, 585-126 -0.37, 585-370 -0.04). The anti-correlation is a property of the SSP1-2.6 run, not a general per-run state.
- **Verdict:** aerosol composition explains under 10 % of the offset, at most about 0.001 on the board. This agrees with A2, A5 and A38.

### M7. Pool-state offset (finite pool reused across target years)

- From arithmetic: variance ≈ sigma² × sum(u_j²) = sigma²/N_eff. With N_eff 136-152 (FACTS) that is about 0.007 of the noise variance before centring removes half of the mean part.
- So a generator with unlimited independent weather (a diffusion or AR model trained on ClimX) gains at most about 0.002 on the hold-outs and 0.001 on the board.
- The rest of the hold-out offset excess (0.005-0.06) is response error at the hold-out edges, and that error is smaller in the interior.
- **Not +0.01.**

### M8. The warming path

- Board curvature from v7lin (+0.07-0.10 K cost -0.0075) together with the hold-out curvature (0.36-0.44/K²) puts the board optimum 0.07-0.13 K below our path. Moving there is worth **+0.002 to +0.0045**.
- So a team whose driver happens to run cooler can gain that much. It is part of SajayR's margin at most.
- It is closed to us (N3, the path rule). Training-justified driver forms agree within 0.03 K (A30, A38, efficacy split).

### M9. Luck and selection

- For two expected-value emulators whose errors differ by about 0.2 sd per cell, the realization-driven sd of their board difference is about 0.001. That is analytic, with spatially correlated cells; I did not run it.
- Selection over 3 uploads adds about 0.001. **Under 0.002 together.**

### M10. Metric form (zero-variance exclusion, equal region weights, R²/(2-R²))

- The exclusion uses the truth only.
- The region pattern is diffuse: the top-10 pairs hold 8 %.
- Convexity: see M2.
- **Dead.**

### M11. Illegal routes (for completeness)

- Index-level post-processing before 10-15: KAIST's dates fit it.
- Training on other CMIP6 runs: unverifiable.
- Real NorESM2-MM SSP2-4.5 output: it would score near 1, so excluded.
- Not actionable.

**How the +0.012 to +0.020 could add up for a fair team:**
- ceiling gap (response error): about +0.010 at most;
- path luck: +0.002 to +0.0045;
- metric target: about +0.001;
- luck and selection: about +0.002.

The sum reaches about 0.12 only if everything goes right at once. **SajayR is explainable. KAIST is not, by any fair route I can find.**

## 2. Ban list (not proposed again, small variants included)

- **Consensus recipe:** level-picked whole template years; box driver with memory and SO2; per-cell, per-month linear mean and log-spread response; pool centring; rain QDM; large K with a separate K_pr; same-year early templates; parameter smoothing; per-band or per-cell draws.
- **IDEAS.md:** A1-A46, A6-A9, B1-B6, and every C closure: quadratic response; land-mean level; smoothing; asym; spread variants; amp; tlevel; gearly; trained net; two-band spread; sea cells; circulation centring; TQDM; rain options A16-A29 and A43; driver forms A30, A38 and the efficacy split; saturated and zero-side snapping; K and member counts; second predictors; tilt and wscale; srcfx; tasder; qeps; persistence counts.
- **Pass 1:** CDD exactness, leverage audit, build exactness audit, 0 °C pinning, forcing-mixture driver, histfrom 1991, volcanic exclusion, antithetic or balanced picks, run-segment strata, the 1/SST target, EB rain shrinkage, bilateral smoothing, spread around the seasonal curve, leave-year-out WSDI calibration, per-variable templates, per-region hyperparameters, the 0-side tail, southern GSL, the humidity tasmin, the official-code check.
- **Pass 2:** cross-scenario offsets, sea cells, two-band and interannual spread, rain knots, ozone, land use, CO2 physiology, composition fit, per-cell amp, freezing floor, sharper seasonal response, spatial donors, level jitter, template label, TQDM, exceedance calibration, validity-conditioned target, time-shifted members, residual dither.
- **Pass 3:** EV ceiling, split-half, band K, antithetic and moment matching, pair blends, IAAFT, rain antithetics, cross-pairing, driver average, ENSO sets, R95p drizzle, CWD pocket, same-year difference slopes, learned generator, CRN, trajectory analogs, monthly antithetic, daily regression, two-part rain.
- **Pass 4:** slow-component test, early/late split, white-noise split, level-band-out, late-hist fold, scenario jackknife, pool bootstrap, common-forcing window, leverage sampling, ocean validation, the 1961+1850 mixture, second-predictor mixture, calendar-era picks, curvature centring, ratio shading, opposed finals, robust fit, bagging, elevation, learned corrector.
- **Pass 5:** R1-R7, C1-C6.
- **Pass 6a and 6b:** the 365 and 0 snaps, in-base templates, GSL audit, psl centring, persistence response, humidity floor, seasonal phase, drift term, consistent tas, leave-own-year-out, exactness ledger, the TNn/TXx guard, WSDI tropical saturation, 2100 audit, K(y), super-region constants, two-scale centring, volcanic, efficacy driver, spread shrinkage, usage count, source effect, rain-conditioned shift, qeps, leverage correction, month lag, rain K cap, soil pairing, fast-box label, aerosol-peak weighting, early spread, year seam.

## 3. Ideas that survive the ban list

p = my probability that a typical strong team would try it.

| # | Idea | p | Rule check | Mechanism | Size | Cheapest kill test and criterion | By 12-14? |
|---|---|---|---|---|---|---|---|
| 1 | **Direct SSP2-4.5 EV ceiling from the build's own signal variance** (no hold-out-to-board factor) | 4 % | Diagnostic in research/ (N1b: "allowed only as internal diagnostics") | S of the member mean + training noise -> formula ceiling; compare our ratio to it on the board and on the hold-outs | Decision only | **DONE** (`d7b_ceil245.py`, 7 s). Criterion: a board ratio below the 370/585 ratio by more than 0.1 would mean hidden room. **Result: 0.77-0.81 vs 0.78-0.79 with the mean noise, so no room; ceiling 0.112-0.117. Single-scenario noise gives 0.69-0.70, ceiling up to about 0.13, all from the uncalibrated count indices, so idea 4 is needed** | yes |
| 2 | **Out-of-sample metric-optimal target** (closes M2 with a number) | 3 % | Diagnostic | 1/((1+m)² Var)-weighted target vs EV in bootstrap worlds, fitted and scored on disjoint worlds | Continuous indices 0; counts +0.0015 (idealized) | **DONE** (`d7b_target2.py`, 3.3 min). Criterion: under +0.0005 on continuous indices closes it. **Closed for continuous indices; the count part is the banned A14/R4 family and fails its line on real arrays (`d7b_shrink.py`)** | yes |
| 3 | **Aerosol fingerprint of the hold-out offset differences, with a rotated-map placebo** | 5 % | Diagnostic | If offsets were composition-driven, z_a - z_b would track the emission difference a - b | Decision: is the second-predictor family worth anything on the board | **DONE** (`d7b_fprint.py`, 2 s). Criterion: r above 2x placebo in most temperature indices. **Result: only 585-370 for TR/TXx/WSDI (r ≤ 0.30, r² ≤ 0.09); closes composition as a +0.01 route** | yes |
| 4 | Per-index calibration of idea 1: truth-cubic / formula ratios for TXx, TNn, WSDI and rain from the hold-outs, and our hold-out scores for the saturating indices, giving a board ceiling with a band | 3 % | Diagnostic | The formula overstates bounded counts (CSDI 0.199 vs 0.027) | Decision; narrows 0.115-0.117 | 15 min on the same arrays; kill if the band stays inside ±0.003 of 0.116 | yes |
| 5 | **Board-weighted gate**: weight each (region, index) gain of a hold-out gate by that pair's share of the SSP2-4.5 formula ceiling (idea 1) instead of equally | 3 % | Validation only; no score input (N3 untouched) | Hold-outs weight pairs by their own signal, while the board weights them by SSP2-4.5's. Close calls (tilt, wscale, K=96) could flip | Decision on close calls; at most 0.0003 | 30 min: re-score the saved A41/K=96 variant arrays with board weights; kill if no gate decision of A35-A46 changes | yes |
| 6 | Early-window CSDI trace: which template sources (run x decade) carry the +0.09 / +0.11 sd early CSDI excess on 370 / 585 | 4 % | Diagnostic; any fix goes on fields | CSDI has the largest relative gap (ours ~0 against a ceiling of ~0.027) | At most 0.0003 (bound from M3/M4) | Needs per-member logs, which are not saved; kill now on size. **Not worth a run** | no |
| 7 | TNn gap concentration in cold-regime cells (TNn below 250 K: polar inversions, sea-ice coasts) | 8 % | Diagnostic | TNn has the largest temperature-index gap (0.024-0.042 per index) | Decision only; the fix families (asym, TQDM) are closed | 10 min on the arrays; kill if under 50 % of the TNn gap is in those cells | yes, low value |
| 8 | Pool-state bound from the build's own usage weights: sigma²·sum u_j² per cell with the v14k picks (not a hold-out split-half) | 6 % | Diagnostic | Decides whether a ClimX-trained weather generator (unlimited independent members) can pay | Arithmetic says ≤ 0.001 on the board | Needs the build's pick table (one log read); kill the generator route if sum u² ≤ 1/120 | yes |
| 9 | Realization-luck sd: bootstrap the truth noise on the hold-out arrays and score two of our saved variants (v23 vs v22 K=48) across worlds; sd of their difference | 2 % | Diagnostic | Tells how much of a rival's margin can be luck | Decision (M9 says about 0.001) | 2 min; kill if the sd is under 0.002 (then SajayR's +0.012 is not luck) | yes |
| 10 | Fixed-share "cold-spell-thinned" generator (ruling 757704: in a fixed 15 % of members, one day of each 6-day cold run raised to just above the CSDI threshold; FD and TNn untouched where the threshold is below 0 °C) | 2 % | Field-level mixture of two procedures with a constant share: allowed by the letter, but score-shaped (like A14; needs the user's call) | The metric-optimal CSDI target lies below the mean (M2) | +0.0004 / 0.0000 / +0.0005 at best, picked in-sample | **Killed on paper by `d7b_shrink.py`: fails the 370+126 ≥ +0.001 line and is negative on 126 at s=0.7.** Listed so nobody re-derives it; it is a banned-family variant | no |

All ten have p below 10 %. The strong-team probabilities are low because every obvious route is already on the ban list.

## 4. Ranking and top 5

None of these is a lever of +0.005. Ranked by decision value per minute:

1. **Ideas 1 (done) and 4 together.**
   - Result: board EV ceiling 0.112-0.117 with the defensible noise source, from a second, factor-free route.
   - The upper variant (about 0.13) rests only on bounded-count indices where the formula is uncalibrated. Idea 4 (15 min, same arrays) calibrates them per index.
   - Kill criterion of idea 4: if the calibrated band stays below 0.12, the 0.1246 target is not reachable fairly. Stop spending GPU on +0.01 hunts.
2. **Idea 3 (done).**
   - Result: aerosol composition explains r² ≤ 0.09 of the offset differences, which closes the last physical route that SajayR's margin could come from in our family.
   - Kill criterion met (placebo-level in 2 of 3 pairs).
3. **Idea 2 (done).**
   - Result: the metric-optimal target equals the EV for continuous indices (≤ 1e-5 per index); for counts it is the A14/R4 family at about +0.001 on the board, and it fails on real arrays.
   - Record it in IDEAS C as closed by number.
4. **Idea 5, board-weighted gate.**
   - First test: re-score saved arrays of close-call variants with SSP2-4.5 pair weights.
   - Kill if no A35-A46 decision flips.
   - The only item here that could change a file choice before 12-15, and then only between existing files.
5. **Idea 9, luck sd.**
   - First test: 2 min bootstrap.
   - Kill if sd < 0.002. That would confirm that SajayR's margin is a real expected-value improvement (or a cooler path, M8), not noise. It changes nothing in our files, but it settles the question the user asked.

**Blunt summary:** the idea that a bounded ratio metric rewards something other than the mean is true only in zero-inflated count cells, and there it is worth about 0.001. Path luck is worth at most 0.0045 and is closed to us. Composition is under 10 % of the offset. With the slots left, the best expected value is to keep v14k and v11kp as finals, spend no more GPU on lever hunts, and put the time into the reproducibility package (B4/B5), which decides prize eligibility if a top-3 team is disqualified (764830).
