# ClimX: divergence pass 2 (independent, read-only idea generator), 2026-12-11

Inputs read: `docs/PROBLEM.md`, `RULES.md`, `docs/COMMUNITY.md` sections 1, 3 and 8, `IDEAS.md`, `CLAUDE.md` "Architecture", the earlier pass (only to learn what is banned). Code read: `external/ClimX/rnNSE.py` (all), `external/ClimX/src/indices_xclim.py` (all), `src/fastidx.py` (all), `src/core.py` (lines 1-480), `src/native.py`, the mask part of `kernels/store_body.py`, and the calendar rows of `docs/DATA_AUDIT.md`. I did not read HANDOFF, plans/, reports/, LESSONS or EXPERIMENTS, so some ideas may have been tried; each one says how to check. I ran nothing. Score units are board-score units (the mean over 15 indices). "p" is my estimate that a typical strong team or AI agent would also propose the idea.

---

## 1. Consensus and banned list

**The plateau recipe (0.100-0.111), banned as answers:**
1. Whole template years from the training runs, picked by closeness of GMST or warming level to the target year.
2. A global warming-level driver with memory (boxes or impulse response) fed by the GHG and aerosol forcings, often with an SO2 term.
3. A per-cell, per-month linear response of the temperature mean and log daily spread to the level, fitted at full resolution and interpolated to days. Pool centring of the mean is included.
4. Quantile-delta mapping (or scaling) of rain by level.
5. A large unweighted mean over members (K 128-256), with a separate K for rain.
6. Same-year templates in the first years after 2015.
7. Member-count tweaks, parameter smoothing, and per-band or per-cell draws.

**Also banned:**
- **`IDEAS.md` A rows:** A1-A27 (slow predictor, sulphur regression, warm and cold half-year spread, 2-D picks, fixed-share mixture, latitude-band picks, rain pool and mapping variants, rebuilds, every centring variant, trained response net, saturated cells and looser limits, rain qdm and `K_pr`, shared ocean memory, whole-pool rain, hold-outs at build distance, 1850-1960 rain pool, month recombination, time-constant rain centring, `qdm=1.0` with more rain members).
- **`IDEAS.md` B rows:** B1-B6.
- **`IDEAS.md` C rows:** all of them.
- **Earlier pass:** CDD exactness, leverage audit by (region, index), exactness audit of the build, 0 °C pinning over snow and ice, forcing-mixture driver, pool without 1961-1990, volcanic years out, antithetic picks, picks stratified by run segment, 1/SST-weighted target, empirical-Bayes shrinkage of rain, bilateral smoothing, spread around the interpolated curve, leave-year-out emulation of 1961-1990 for base rates, separate templates per temperature variable, per-region hyperparameters, rare tail at the 0 side, SH GSL timing, humidity-conditioned tasmin, index-code equivalence check.
- **Tested since:** rain and spread centring, time-constant rain centring, smoothing of rain quantile slopes, monthly rain quantile blocks, rain from the whole pool, rain mapping strength, the 1850-1960 history, a quadratic response, shared ocean memory, cross-month recombination.

---

## 2. Attacking the assumption register and the ceiling claim

| # | Belief | How it could be false | What that would allow |
|---|---|---|---|
| 1 | The board is the final ranking | It holds (organizer, 756766). The final score is the better of the two selected files, and both are already scored, so there is nothing to hedge | Nothing |
| 2 | Hold-out gains carry about one for one | Leave-one-scenario-out (LOSO) mixes two kinds of error. Response extrapolation errors are scenario-specific and edge-heavy, so LOSO overstates them for the interior SSP2-4.5. **Emulator-mechanical** errors (mapping shape, thresholds, template effects) are scenario-independent, so they would show the **same per-cell sign in all three hold-outs**. Nobody has measured how large that shared part is | Idea 1: estimate the shared part from the three LOSO runs and remove it on the daily fields |
| 3 | 0.1 K of path error costs about 0.004 | The curvature was measured on SSP3-7.0. SSP2-4.5 has less signal, so its curvature is probably about 0.6 of that | Nothing usable (the path is closed for uploads) |
| 4 | The board optimum lies 0-0.12 K below our path | Cannot be used (N3) | Nothing |
| 5 | LOSO is the right validation | For cells whose forced signal is dominated by something other than GMST (land-use change, CO2 physiology, ozone in the far south), LOSO removes the **scenario that carries that signal**: SSP3-7.0 has the strongest deforestation and SSP1-2.6 the reforestation. The pooled level slope then holds a land-use term whose SSP2-4.5 value lies between the two. The LOSO number measures this badly | Ideas 6, 7 and 8 are diagnosed by the **sign pattern** of the per-cell offsets across hold-outs, not by hold-out score |
| 6 | Nothing above about 0.105 is fairly reachable | See the arithmetic below: a perfect version of this family reaches about 0.110-0.115, not 0.105 | The remaining room is in per-cell offsets and in the scored sea cells (ideas 1 and 2), not in more members |
| 7 | Teams at 0.105-0.108 with few uploads use blends | Untestable | Nothing |
| 8 | Much of a top team's margin is selection | True for 0.001-0.003. False for KAIST: +0.020 with 5 uploads, frozen since 10-02, is 10x the spread between variants | KAIST used information or a mechanism outside this family (below) |
| 9 | Rain indices cannot contribute (about -0.006 each) | Mostly true: a perfect expected value of a pure-noise cell scores R² ≈ -1/86 (the truth's own 86-year mean noise), nNSE about -0.006. The only fixable parts are the systematic offsets and the wet-day and 10 mm thresholds | Idea 5 (small) |
| 10 | The excess per-cell offset of the temperature indices (about 0.005 on hold-outs) is internal variability | **Testable directly and cheaply**: internal variability of three independent truths is uncorrelated across scenarios, while an emulator-mechanical offset is correlated. "TR and WSDI offsets in warm regions" also fits a **sea-cell** story. Tropical sea cells inside AR6 polygons have daily sd of about 0.3-0.5 K, so a 0.1 K mean error moves TR and WSDI strongly | Ideas 1 and 2; this row is the most promising attack |

**The "a perfect emulator is only a few percent above us" claim, by parts** (hold-out numbers, about 0.7x on the board):
- Path error: at most about 0.004 (0.1 K).
- Excess per-cell offset: about 0.005 (row 10).
- Regional response error: about 0.005 (A13 text). Part of it is the same thing as the offset.
- Member sampling: about 1/K of the noise variance. That is about 0.001 for temperature at K = 128 and about 0.001 for rain at K = 200.
- Exactness pockets: mostly harvested by A14 (+0.0014 on the board).

A perfect version of the family is therefore about **+0.008 to +0.012 on the board, i.e. 0.112-0.116**. That is above the register's claim and still below 0.1246.

**What could mechanically put a legitimate team 20 % (+0.02) above the plateau:**
- (a) A pocket of exactness. +0.02 is about 14 (region, index) pairs going from about 0 to +1 (1/(46x15) = 0.00145 each). The 2100-only cells are already exact in every realistic field set (tropical GSL, polar FD and ID are 365/364 in every member). The remaining near-saturated cells are what A14 covers. I see no second pocket of that size.
- (b) Removing nearly all systematic per-cell offset and response error at native resolution: worth about 0.007 on the board at most.
- (c) Information about SSP2-4.5's realized weather, which no training run shares after 2015 (A21).
- (d) External data (e.g. a published NorESM2 SSP2-4.5 GMST or regional response). That is forbidden.

Honest conclusion: KAIST's +0.02 is very probably (c) or (d), or an index-level method. A fair team can reach about 0.112-0.116. The path from our 0.104 (0.1054 with v11kp) to there runs through (b).

**A fact the team may not have priced:** the "land" mask is the AR6 *polygon* mask, not a land-sea mask.
- `rnNSE.py:210` reports "land cells=27871/55296", which is 50.4 % of all cells.
- Rows such as `rnNSE.py:140` "(8,16)" show CAR 20° of longitude wide. `rnNSE.py:79` "(15,19)" shows SSA 24° wide at 50-55 S. The 43 runs (NZ) are 25° wide.
- So coastal sea and sea ice inside the polygons are scored. `kernels/store_body.py:70-71` (`m >= 0`) stores them as "land", so they get the land treatment. That is correct for coverage.
- Their physics differs, though: small daily spread, SST-driven decadal memory, a freezing-point floor. Nobody has looked at how well they score.

---

## 3. Twenty new ideas

| # | Idea | p |
|---|---|---|
| 1 | **Cross-scenario-consistent per-cell offset, removed on the daily fields.** The per-cell 86-year mean offsets (pred - truth) of the three LOSO hold-outs split into a part shared across scenarios (emulator mechanics) and noise. Estimate the shared part per cell, variable and half-year, turn it into an additive tasmax/tasmin/tas shift via finite-difference index sensitivities, shrink by the measured cross-scenario correlation, and apply it to every member | 7 % |
| 2 | **Sea cells inside AR6 polygons as their own class.** Classify cells from the ClimX fields themselves (mean diurnal range below about 3 K; or ETOPO land-sea mask, allowed by ruling 766102). Audit scores and offsets by class. If sea cells carry the excess offset, give them a class-specific centring strength (1.0 where land keeps 0.5) and/or amp | 6 % |
| 3 | **Two-band spread mapping**: split each template anomaly into a 7-day running-mean part and a day-to-day remainder, and scale each with its own fitted log-sd response. WSDI, CSDI and the GSL start/end depend on multi-day runs (`fastidx.py:66`, `:45-56`); TXx, SU and FD depend on single days | 4 % |
| 4 | **Interannual-band spread**: scale the template's own monthly-mean residual by a response of the interannual variance of monthly means (fitted from squared pool residuals against level), separately from the daily spread (ENSO and sea-ice variability change differently from synoptic variance) | 3 % |
| 5 | **Index-aware rain quantile knots**: per cell and season, add qdm knots at the quantile levels where the pool climatology equals 1 mm/day (CDD, CWD, SDII), 10 mm/day (R10mm) and the cell's doy pr95 (R95p). Today's knots are fixed levels (`core.py:450`) with linear interpolation of the ratio between them (`core.py:439-444`), so the wet-day frequency change is an interpolation artefact | 5 % |
| 6 | **Ozone recovery from the given CFC series** (CFC11eq, CF2CL2 are in the forcings) as an extra predictor of DJF temperature south of 45 S (`fit_extra` machinery exists, `core.py:184-191`). At equal level, SSP2-4.5 reaches each level later than SSP5-8.5 and SSP3-7.0, so with more recovered ozone. The level-only fit attributes the ozone-driven DJF SAM signal over EAN, WAN, SSA, NZ and SAU to the level | 3 % |
| 7 | **Land-use signature diagnostic**: in tropical-forest and cropland cells, do the LOSO per-cell offsets of SU, TXx and WSDI have **opposite signs** for SSP3-7.0 (deforests) and SSP1-2.6 (reforests)? If so, the pooled slope carries land use, and those cells' response should be fitted without the dominant land-use scenario or with a scenario-by-time term. SSP2-4.5's land use (not given) lies between the two | 3 % |
| 8 | **CO2 physiological predictor**: ln CO2 orthogonalized to level, on the tasmax mean shift (stomatal closure warms tasmax over vegetation at fixed GMST) | 8 % |
| 9 | **Forcing-composition-weighted response fit**: locally weighted per-cell regression, weighting pool years by similarity of their GHG/aerosol ERF composition to SSP2-4.5 at the same level (a soft A5 applied to the fit, not to the picks) | 6 % |
| 10 | **Cross-scenario-consistent per-cell trend error → per-cell amp** (the slope version of 1, from the same arrays: per-cell OLS slope of pred - truth) | 5 % |
| 11 | **Sea freezing-point floor**: over open polar sea (RAR, GIC, NEN, EAN/WAN coasts) winter tasmin is held near -1.8 °C, so FD stays high after the ice goes. A linear mean-plus-spread shift moves that mode across 0 °C. Keep the floor in the mapping. (Same family as the banned 0 °C pin, but on the sea side and at a different temperature) | 2 % |
| 12 | **Sharper seasonal response**: fit the mean and spread response on 31-day windows per day of year (or 4 harmonics) instead of mid-month knots with linear interpolation (`core.py:25-38`), for melt-onset and monsoon-onset months where FD, ID and GSL cross thresholds | 10 % |
| 13 | **Spatial-donor rain members**: extra rain realizations from neighbouring cells' daily series, quantile-mapped to the target cell's climate (per-cell templates are allowed, 757704) | 4 % |
| 14 | **Level-jitter members**: each member gets target level L + e, with e drawn from the driver's LOSO error spread, integrating path uncertainty through the convex/concave index response | 5 % |
| 15 | **Template label forced-only vs. "fit + 5-year residual"** (MODEL_CARD) | 15 % |
| 16 | **Temperature quantile-delta mapping** (per-cell, per-season quantile slopes for tasmax/tasmin, like rain) instead of mean + spread | 30 % |
| 17 | **Exceedance-calibrated mapping**: regress monthly exceedance rates of 0, 20 and 25 °C and tx90 on level, and choose shift and spread to reproduce them | 15 % |
| 18 | **Validity-conditioned target**: a cell is scored only if the truth varies (`rnNSE.py:310`), so in rare-event cells the relevant expectation is E[I given at least one event] | 3 % |
| 19 | **Time-shifted templates (±k days) as extra members** | 6 % |
| 20 | **Small residual-perturbation members** (750174) to "dither" threshold counts | 12 % |

Twelve of the twenty are below 10 %.

---

## 4. Filter

Rules quoted:
- **N1:** "The only operation allowed on computed indices is the unweighted mean across realizations of the same emulator ... Every correction goes on the daily fields."
- **N1b:** "No model that outputs annual index maps, even as one component of a pipeline."
- **N3:** "No fitting to the leaderboard."
- **N2:** ClimX data only (ETOPO-type static masks allowed, 766102).
- **FAQ (COMMUNITY section 3):** "Using training-scenario indices in loss, validation, hyperparameter selection is allowed if outputs remain daily fields."

**1. Cross-scenario-consistent offsets → daily-field shift.**
- **Rules:** the corrector outputs a per-cell daily-field shift (N1: "Apply such corrections to the daily fields"). Index values of the training scenarios enter only as a loss (FAQ, allowed). Nothing uses SSP2-4.5 truth or the board (N3).
- **Grey point:** in purpose it is a per-cell bias correction. It is done on fields exactly as the organizer's text asks, but tell the user before building.
- **Mechanism:** `rnNSE.py:309` `mse_cell = ((gt - pred) ** 2).mean(axis=0)` contains offset² in full. Row 10 says the excess offset costs about 0.005 on hold-outs. The three truths' internal 86-year means are independent, so any cross-scenario correlation of per-cell offsets is emulator-made.
- **Candidate causes of such a shared offset:**
  - mapping shape near thresholds (`core.py:366`, one factor for the whole distribution);
  - the in-base use of 1961-1990 templates;
  - pooled-intercept errors in cells whose climate differs between hist and SSP years.
- **Size:** if the cross-scenario correlation ρ ≈ 0.4, about ρ x 0.005 ≈ 0.002 on hold-outs, about +0.0013 on the board. If ρ < 0.15, zero.
- **Cheapest kill (30 min, saved arrays, no GPU):**
  - **Data:** the newest native LOSO pred/truth index arrays of one cfg for 370, 126 and 585 (stride 3).
  - **Statistic:** per index and cell, o = mean_t(pred - truth) / sd_t(truth).
  - **Comparison:** the cos-weighted Pearson ρ for each pair of scenarios, and a control in which B's field is shifted half the globe in longitude (`core.lon_shift`).
  - **Kill:** median ρ - control < 0.15 over the nine temperature indices, **or** the implied gain Σ_index ρ² · (offset cost) < 0.0005.
- **4 days:** diagnostic day 1. Code (Opus, one option: per-cell per-half-year shift from finite-difference sensitivities of one extra +0.1 K LOSO run) day 2. Validation day 3: the hold-out-370 correction is estimated from the 126 + 585 runs only, under the common gate. Build day 4. Tight but feasible; the slot calendar decides.

**2. Sea cells as a class.**
- **Rules:** one class mask derived from ClimX fields (or ETOPO, 766102), with 1-2 parameters chosen on hold-outs. Daily-field shifts only.
- **Mechanism:** 50.4 % of cells are in the mask (`rnNSE.py:210`); CAR, NZ, SSA and RAR rows include sea (`rnNSE.py:79,140,197`). In sea cells:
  - daily sd is small, so a fixed mean error weighs 2-4x more in TR, SU and WSDI counts;
  - SST decadal memory makes the pool's state larger relative to the daily spread, so the optimal centring may be 1.0 there even though A11 was flat on average.
- **Size:** assume sea cells carry about 20 % of cos weight in about 15 regions, and a class-specific centring lifts their temperature indices by 0.01-0.02 in nNSE. That is about +0.0004-0.0008.
- **Kill (30 min, same arrays):** classify cells by the truth's interannual sd of TXx (< 0.6 K) and mean TXx - TNn (< 20 K); refine with DTR from the store on Kaggle if it survives. Kill if sea-like cells are < 10 % of the cos weight, **or** their per-index nNSE and offset share do not differ from land-like cells (Δ nNSE < 0.02 in every temperature index, offset² / MSE ratio < 1.5x).
- **4 days:** yes if the class reuses the `center` option per class (small code).

**3. Two-band spread.**
- **Rules:** field mapping, fine.
- **Mechanism:** `core.py:366` scales all time scales by one factor f fitted from daily sd. WSDI and CSDI (`indices_xclim.py:373-375`, run ≥ 6) and GSL (6-day runs) depend on the multi-day variance. If synoptic variance falls faster than day-to-day variance with warming (Arctic winter, sea-ice loss) or rises (soil-moisture persistence), run counts are mis-scaled. WSDI has the highest ceiling (0.61).
- **Size:** +0.0002-0.0008. The A4h (season) and asym (cold/warm side) splits were flat, which lowers P.
- **Kill:** lite, 30 min after the option exists. 370 + 126 sum < +0.001, or WSDI and CSDI per-index gains < 0.003 on both.
- **4 days:** code half a day (Opus); lite day 1; native only if lite passes.

**4. Interannual-band spread.** Same logic at the monthly-mean scale.
- **Size:** +0.0001-0.0003.
- **Kill:** the per-cell slope of log variance of pool monthly residuals against level has |t| > 3 in < 10 % of cells.
- **Weak.**

**5. Index-aware rain knots.**
- **Rules:** fine (rain mapping).
- **Mechanism:**
  - the qdm ratio at 1 mm/day decides how many days cross the CDD/CWD/SDII threshold (`fastidx.py:77,81`);
  - at 10 mm/day it decides R10mm (`fastidx.py:83`);
  - at the doy pr95 it decides R95p.
  - With `QLEVELS = (0.3, 0.5, 0.7, ...)` the 1 mm point in dry cells can lie between the 0.7 and 0.8 knots, and the eps = 0.1 mm floor (`core.py:425`) damps drizzle ratios.
- **Size:** rain ceilings are about 0.03-0.08 per index, so at most +0.0002-0.0005 in total.
- **Kill:** on saved native hold-outs, if the predicted-minus-truth trend of wet-day counts (CDD, CWD, R10mm) shows no systematic sign across the three scenarios (same ρ test as idea 1, rain indices), kill.
- **4 days:** code half a day; native hold-outs needed (lite cannot judge knot placement).

**6. Ozone recovery (CFC).**
- **Rules:** fine. It is a predictor from the given forcings, fitted per cell, acting on fields.
- **Mechanism:** SH summer temperature and SAM respond to ozone. At equal level, SSP2-4.5 templates come from earlier calendar years, with less recovery.
- **Size:** 4-5 regions x 2-4 indices, 0.05-0.2 K DJF. About +0.0002-0.0006.
- **Weakness:** the placebo spread of second predictors (sd 0.0014 on 370, 0.005 on 585) is larger than the effect. Restrict the predictor to cells south of 45 S, where the placebo spread is smaller.
- **Kill (1 h, lite or native monthly stats):** in the per-cell fit with e = CFC11eq orthogonalized to level, the DJF tasmax slope t-stat has |t| > 3 in < 15 % of cells south of 60 S, or signs disagree between hist-only and SSP-only fits.
- **4 days:** diagnostic yes; an upload candidate only under the declared-exception route.

**7. Land-use signature.** A diagnostic that comes free with idea 1's arrays: the sign pattern of o_370 versus o_126 in tropical-forest cells.
- **Size if real:** +0.0003-0.001, concentrated in NSA, CAF, WAF, SEA and SAS.
- **Kill:** no cells with opposite-signed offsets beyond the longitude-shift control.
- **Fix is crude:** drop a scenario from the fit in flagged cells. That is a per-cell choice and should be argued carefully.

**8. CO2 physiology.** The same placebo problem as A1/A2. **Weak.** Kill: lite gain < placebo sd.

**9. Composition-weighted fit.** It moves the same identifiability problem into the fit. **Weak.**

**10. Per-cell trend error.**
- **Kill:** cross-scenario ρ of per-cell slope errors < 0.15.
- **Size:** half of idea 1 at best.
- Runs on the same arrays as 1, so it costs nothing to test.

**11. Freezing-point floor.** Diagnostic only after idea 2 shows polar sea cells losing on FD and TNn. **Weak** within 4 days.

**12. Sharper seasonal response.** The delta between template and target is small at the build's 0.34 K distance, so interpolation error x delta is small. +0.0001-0.0002. **Weak.**

**13. Spatial donors.** Bound: rain sampling loss 1/200, about +0.0008 if fully removed. Donor bias and spatial correlation of rain noise eat most of it. **Weak.**

**14. Level jitter.** Second-order effect. With σ_L = 0.1 K against local daily spreads of 1-3 K, Δ ≈ 0. **Reject.**

**15. Template label.**
- Probably already tested via `tlevel` (grep `EXPERIMENTS.md`).
- **Size:** ±0.0003.
- **Cheap:** one lite line if an option exists.

**16. Temperature QDM.** Asymmetric spread (the two-quantile version) was +0.0002 natively. A fuller version may give +0.0003-0.0005. Native quantile fits for three temperatures are memory-heavy. Medium.

**17. Exceedance-calibrated mapping.** **Rejected under N1b**: a per-cell regression of monthly exceedance counts on level is a regression of a monthly SU/FD index on GMT, "even as one component".

**18. Validity-conditioned target.**
- **Rejected, size ≈ 0.** For a truth with one event in 86 years, the best constant gives R² = 0. Predicting 0 gives R² = -1/85, i.e. nNSE -0.006 per cell.
- It overlaps the banned rare-tail idea.

**19. Time-shifted templates.** **Rejected.** The same weather sequence relabelled adds no independent realization; it adds seasonal bias.

**20. Residual-perturbation members.** **Rejected.** Dithering does not change expectations; added variance biases threshold counts.

---

## 5. Ranking: E[gain] x P(real) / cost

| rank | idea | E[gain] board if real | P(real) | cost to kill | verdict |
|---|---|---|---|---|---|
| 1 | 1 Cross-scenario offsets → field shift | +0.001-0.0015 | 0.2 | 30 min, saved arrays | best bet; the only idea with a path to more than +0.001 |
| 2 | 2 Sea cells as a class | +0.0004-0.0008 | 0.25 | 30 min, same arrays | cheap and structural; likely missed by others |
| 3 | 10 Trend-error version of 1 | +0.0003 | 0.15 | free with 1 | run with 1 |
| 4 | 3 Two-band spread | +0.0002-0.0008 | 0.2 | half a day of code + lite | worth one lite run if code is cheap |
| 5 | 5 Rain knots | +0.0002-0.0005 | 0.3 | diagnostic 30 min; code half a day | small but honest |
| 6 | 6 Ozone / CFC | +0.0002-0.0006 | 0.15 | 1 h | probably unprovable against the placebo spread |
| 7 | 7 Land-use signature | +0.0003-0.001 | 0.1 | free with 1 | fix is awkward |
| 8 | 16 Temperature QDM | +0.0003 | 0.25 | 1-2 days | consensus-adjacent |
| 9 | 12, 15, 4, 8, 9, 13, 11 | ≤ +0.0003 | ≤ 0.15 | medium | weak |
| — | 14, 17, 18, 19, 20 | 0 or forbidden | — | — | rejected |

Plainly: nothing here gets near +0.02. The realistic sum of what survives is +0.0005 to +0.0015 on the board, and most of it rides on one cheap test: are the per-cell offsets shared across scenarios?

## Top 5: first test and kill criterion

1. **Cross-scenario offsets (idea 1).**
   - **Test:** on saved native LOSO pred/truth arrays for 370, 126 and 585 (same cfg), compute o = mean_t(pred - truth) / sd_t(truth) per index and cell, then the cos-weighted pairwise ρ, with a control where one field is longitude-shifted by half the globe.
   - **Kill:** median (ρ - control) over the nine temperature indices < 0.15, or Σ ρ² x offset cost < 0.0005.
   - **Rests on:** `rnNSE.py:309`; `PROBLEM.md:91` (row 10).
2. **Sea cells (idea 2).**
   - **Test:** same arrays. Class = truth sd_t(TXx) < 0.6 K and mean(TXx - TNn) < 20 K. Per index, compare nNSE and offset² / MSE by class, and report the class's cos-weight share.
   - **Kill:** share < 10 %, or no index with Δ nNSE ≥ 0.02 and offset ratio ≥ 1.5x.
   - **Rests on:** `rnNSE.py:210, 299, 324`; `store_body.py:70-71`.
3. **Trend-error version (idea 10).**
   - **Test:** per-cell OLS slope of (pred - truth), with the same ρ and control.
   - **Kill:** ρ - control < 0.15.
4. **Two-band spread (idea 3).**
   - **Test:** a lite option (7-day running-mean band and remainder band, each with its own log-sd response).
   - **Kill:** lite 370 + 126 sum < +0.001, or the WSDI per-index gain < 0.003 on both hold-outs.
   - **Rests on:** `core.py:366`; `fastidx.py:66`.
5. **Rain knots (idea 5).**
   - **Test:** the ρ test of idea 1 on CDD, CWD, R10mm and SDII offsets and trends.
   - **Kill:** ρ - control < 0.15.
   - **Rests on:** `core.py:450` (`QLEVELS`), `:425` (eps), `:439-444`; `fastidx.py:77-84`.
