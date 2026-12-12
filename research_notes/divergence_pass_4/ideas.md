# ClimX: divergence pass 4 (independent, read-only idea generator), 2026-12-12

Written 2026-12-12 11:07 IST (`date`). Inputs read: `docs/PROBLEM.md` (all), `RULES.md` (all), `docs/COMMUNITY.md` sections 1, 3 and 8, `IDEAS.md` (A, B, C), `CLAUDE.md` "Architecture", `src/core.py` (all), `src/driver.py` (all), the function list and cfg keys of `src/pipeline.py`, the header of `research/a31_where.py` (only to learn that hold-out predictions are saved as `cache/<run>/loso_<key>_pred.npy` / `_truth.npy`). Passes 2 and 3 were read only as ban lists. Not read: HANDOFF, EXPERIMENTS, plans/, reports/, LESSONS. I ran nothing except `date`. Some ideas may therefore have been tried; each says how to check.

Units: board-score units (mean over 15 indices) unless "R2" is written (share of a cell's truth variance; nNSE is about R2/2 near zero). "p" = my estimate that a typical strong team or AI agent would also propose the idea.

---

## 1. Consensus recipe and ban list

**The plateau recipe (0.100-0.111), banned as an answer:**
1. Whole template years of the training runs, picked by closeness of GMST / warming level to the target year.
2. A box or impulse-response driver of the level from GHG and SO2 forcing.
3. Per cell and month, a linear response of the temperature mean and of the log daily spread to the level, applied as a delta to the template; pool centring of the mean.
4. Quantile-delta mapping (or scaling) of rain by level.
5. A large unweighted mean over members, separate member count for rain.
6. Same-year templates in the first years after 2015.
7. Tuning of member count, pool start, centring strength, parameter smoothing, per-band draws.
8. Saturated-cell exactness (the 365-day cells and the 364-day year 2100).

**Banned, small variants included:**
- `IDEAS.md` A1-A33 and A9: slow predictor; sulphur regression; warm/cold half-year spread; 2-D picks by level and log sulphur; fixed-share mixture (parked, see note below); latitude-band picks; rain pool and mapping variants; plain K rebuilds; every centring variant (strength, rain, spread, time-constant, at build distance); trained shared response net with local aerosol maps; saturated cells and looser limits; rain qdm strength and `K_pr`; shared ocean memory; whole-pool rain; 1850-1960 history for rain and for everything; month recombination; temperature member count; spatial-donor rain; later pool start; level-weighted fit.
- `IDEAS.md` B1-B6 (placebo predictor and scoring windows, registry and paired bootstrap, upload script, write-up, timing, CLAUDE.md).
- `IDEAS.md` C: lite upscaling; linear driver; member counts; quadratic response; land-mean level; slope smoothing; same-year templates after 2016; distance-weighted repeats; asymmetric spread; direct index regression; larger effective pool, near-saturated cells, rare-event cells, edge years, common calendar-year signal; January 2015 copy; CDD always-dry cells; cooler path from the board; driver with down-weighted history; block hold-outs inside one scenario; shared per-cell offsets across hold-outs; sea-like cells as a class; two-band spread; per-variable strengths; the variance-reduction family of pass 3; CWD pocket; driver model average (A30).
- Pass 1 (as listed in passes 2 and 3): CDD exactness; leverage audit by (region, index); exactness audit of the build; 0 degC pinning; forcing-mixture driver; pool without 1961-1990 / `histfrom=1991`; volcanic years out; antithetic or level-balanced picks; picks stratified by run segment; 1/SST-weighted target; EB shrinkage of rain; bilateral smoothing; spread around the interpolated curve; leave-year-out base rates; separate templates per temperature variable; per-region hyperparameters; rare-tail calibration; SH GSL timing; humidity-conditioned tasmin; index-code equivalence check.
- Pass 2: cross-scenario offsets; sea cells; two-band and interannual-band spread; index-aware rain knots; ozone/CFC; land-use signature; CO2 physiology; composition-weighted fit; per-cell trend error; freezing-point floor; sharper seasonal response; spatial donors; level jitter; template label; temperature QDM; exceedance-calibrated mapping; validity-conditioned target; time-shifted templates; residual perturbation.
- Pass 3: EV ceiling by differencing; split-half noise; band-wise K by S/N; daily and monthly antithetics; moment matching; pair blends; IAAFT; rain antithetics and cross-pairing; driver model average; ENSO-balanced sets; R95p drizzle regime; CWD pocket; same-year difference slopes; learned generator; common random numbers; trajectory analogs; daily regression emulator; two-part rain mapping.

**Note on one borderline case.** Ideas 11 and 12 below use the mechanism of A6 (fixed-share mixture, ruling 757704). A6 is parked with the words "nothing worth mixing yet", not closed by a number. I list them because the argument (a guaranteed convexity bonus over the average of the parts) and the partner (the 1850 pool, whose hold-out predictions already exist) are new, and the test costs no GPU. If the main session counts A6 as banned in every form, strike 11 and 12.

---

## 2. Attacking the assumption register

| # | Belief | How it could be false | What that would allow |
|---|---|---|---|
| 1 | The board is the final ranking | It holds. One consequence is under-used: the final score is the better of two scored files, so a pair of files whose errors are opposed on the least-known axis is worth more than two near-copies | Idea 16 (small, and it collides with the "gate-passed files only" policy) |
| 2 | Hold-out gains carry one for one | Carried gains so far are all of one kind (noise or exactness: centring, saturated cells, rain mapping). Nothing says a trade between an edge-low and an edge-high hold-out carries, because SSP2-4.5 is at neither edge. The measured fact "pool size, start and weights only trade SSP1-2.6 against SSP5-8.5, SSP3-7.0 flat" means the three hold-outs cannot decide that axis at all | Interior designs 3-8; and a mixture (11) that does not have to decide |
| 3 | 0.1 K of path costs about 0.004 | Not attackable without the board | Nothing |
| 4 | Optimum 0-0.12 K below our path | Closed (N3) | Nothing |
| 5 | Leave-one-scenario-out is the right validation | It is the only design used, and it is pessimistic by construction: the left-out run's scenario-specific response is absent from the fit. The opposite bound has never been run: a design where the response is known and only noise and mapping are tested. With white truth noise (lag-1 +0.00..+0.08) a split of one run into odd and even years gives two series with the same forced response and independent weather, which the 12-09 review ("block hold-outs leak the decadal state") did not have as a measured fact | Ideas 3, 4, 5: an optimistic bound, a level-interior fold, and a bracket gate (pass only if both bounds agree in sign) |
| 6 | The emulator is at the expected-value ceiling | The offset is 0.02-0.07 of variance for temperature against 0.012 from white noise. That excess is exactly what a slow noise component of only 2-4 % of the interannual variance produces: lag-1 autocorrelation f = 0.02-0.04 (inside the measured +0.00..+0.08), and an 86-year mean variance of (1-f)/86 + about f/2..f = 0.02-0.05. **The lag-1 test cannot tell "white" from "white plus a multidecadal component", and that component alone would explain the whole excess.** If so, row 6 is true and the search should stop; if not, the excess is forced and scenario-specific | Ideas 1 and 2 decide this in under an hour on the laptop |
| 7 | Few-upload teams at 0.105-0.108 blend | Untestable | Nothing |
| 8 | Top margins are selection | For 0.001-0.003 yes. Selection is also available to us legally in one form: the max of two finals (idea 16) | Idea 16 |
| 9 | Rain indices cannot contribute | Rain offsets are 0.02-0.03 against 0.012 (truth) + about 0.004 (pool of 223 years in a hold-out) = 0.016. The rain excess is 0.004-0.014 in R2, i.e. at most 0.001-0.003 of score, and rain has less slow variance than temperature, so more of it may be emulator-made than for temperature | Idea 1 run per index says whether the rain excess is internal; idea 7 says how much is the pool |
| 10 | The excess offset is internal variability (T north of 60 N, J elsewhere) | Same as row 6. The sharpest discriminator is time: a scenario-specific forced deviation is near zero in 2015-2035 (the four scenarios have nearly the same forcing) and grows as they diverge; internal variability has the same size in every window | Idea 2; and idea 8 uses the 2015-2034 window, where the three training runs are in effect three realizations of the test scenario |

**What the measured facts imply together (my reading, to be tested, not a finding).**
- Rest at the floor + white noise + offset dominant + "true level still leaves 0.15 K regionally" + "second predictors cannot beat a placebo" + "pool changes only trade the two edges" describe an emulator whose remaining error is either irreducible (slow internal variability) or scenario-specific and unidentifiable from three scenarios.
- In both cases a new regression term is the wrong tool. What can still work: (a) estimators that do not need to identify the right variant (mixtures), (b) validation that is interior, so that the trade axis can be decided, (c) stopping.
- I do not see +0.002 anywhere in this list. The honest total of what survives is +0.0003..+0.0010 on the board.

---

## 3. Twenty ideas

| # | Idea | p |
|---|---|---|
| 1 | **Slow-component test of the truth noise.** Two arms. (a) Hist 1850-1960 (forcing nearly flat; lite locally, native from the 1850 store): per cell and index, variance of detrended 20-, 30- and 43-year block means times the block length, divided by the interannual variance (1 if white). (b) The three training runs in 2016-2030 are three realizations of nearly one forcing: between-run variance of their 15-year means against sigma^2/15 | 8 % |
| 2 | **Early/late split of the excess offset.** On saved hold-out arrays, offset^2 / (sigma^2/n) per cell in the windows 2015-2040 and 2075-2100, sigma from year-to-year differences. Internal: same ratio in both windows. Forced and scenario-specific: about 1 early, large late | 8 % |
| 3 | **White-noise split hold-out (response oracle).** The held-out run's odd years enter the response fit (and optionally the pool); the score is taken on its even years only. Independent weather, known response. Gives the upper bound of every response idea, and with leave-one-scenario-out a two-sided bracket gate | 3 % |
| 4 | **Level-band-out across all runs.** Remove from pool and fit every year of every run whose level lies in a band inside SSP2-4.5's own range (for example the central 0.5 K), with a 3-year guard; emulate the removed years from the rest; score the per-cell mean error of the band in units of its noise (z^2). Interpolation in level, never extrapolation | 5 % |
| 5 | **Late-historical block as a fourth fold.** Hold out hist 1985-2014: colder years below it, all SSP years above it, and it is the test run's own past (the truth run is hist followed by SSP2-4.5). True level in, driver out | 8 % |
| 6 | **Scenario jackknife on the target.** Predict SSP2-4.5 three times, each with one training scenario removed from pool and fit. The per-cell spread of the three 86-year means, in units of the noise, is the response uncertainty at the interior scenario itself. Options are judged by whether they shrink it | 3 % |
| 7 | **Pool-year bootstrap of the build.** Resample the pool years with replacement (20 replicates on lite), rebuild fit and picks, emulate SSP2-4.5. The per-cell variance of the 86-year mean across replicates is the pool's share of the offset at the build's real geometry (308 years, real pick reuse along the SSP2-4.5 path) | 3 % |
| 8 | **Common-forcing window check.** In 2015-2034 the expected indices of SSP2-4.5 are nearly those of the three training runs (30-60 run-years of truth). Compare any candidate build's per-cell mean over that window with the three-run mean, z per cell with sigma/sqrt(n). A truth-based interior check of the offset of the actual submission file | 4 % |
| 9 | **Leverage-complete cell sampling in hold-outs.** Stride 3 leaves one or two cells in (region, index) pairs with few valid cells, each pair worth 1/690. Run every cell of pairs with fewer than about 150 valid cells and stride 3 elsewhere | 5 % |
| 10 | **Unscored ocean cells as extra validation data.** For options whose mechanism is not land-specific (pool, K, mixture), score the ocean part as well: independent spatial degrees of freedom for a comparison whose noise is spatially correlated weather | 5 % |
| 11 | **Fixed half-share mixture of the 1961 pool and the 1850 pool** (ruling 757704). The index mean of a mixture is the mean of the two parts' index means, so its hold-out score follows from saved arrays. Its MSE is the average of the parts' MSEs minus a quarter of their mean squared difference | 12 % |
| 12 | **Fixed-share mixture of the base with a second-predictor generator** (slow part or sulphur at half strength in half of the members). A hedge: an unprovable predictor at half dose plus the same convexity bonus | 6 % |
| 13 | **Calendar era as a second pick coordinate.** Distance = sqrt(dlevel^2 + (lambda x dyear)^2) for SSP-era templates, through the existing `x2` arguments of `nearest_picks`. Early SSP2-4.5 years then draw from 2015-2040 of the training runs, not from SSP1-2.6 after 2060 (clean air, post-peak) or hist 1961-1990 | 7 % |
| 14 | **Curvature-aware centring.** Centre against a local-in-level reference, or shrink the centring per cell where the linear fit's residual inside SSP2-4.5's level band is systematic (ice edge, snow line). Centring toward a straight line removes half of a real curvature signal exactly at interior levels | 5 % |
| 15 | **Ratio-metric shading.** The cell score is a ratio whose denominator (truth variance) is correlated with the truth's mean when the index is skewed; the optimal constant is not the mean but mean - gamma1 x sigma / 86 | 3 % |
| 16 | **Opposed pair of finals on the pool-start axis.** The final score is the max of two files; choose the pair whose hold-out errors are opposed (1961 pool, 1850 pool) | 25 % |
| 17 | **Robust response fit** (Huber weights per cell and month) to cut the intercept noise from volcanic and ENSO outlier years | 15 % |
| 18 | **Bagged emulator**: members split evenly over B bootstrap pools (a B-way fixed-share mixture) | 10 % |
| 19 | **Elevation as a covariate** (ETOPO, ruling 766102) for sharing response slopes between cells of similar height | 30 % |
| 20 | **Learned daily-field residual corrector** with the differentiable index code as loss | 35 % |

Fifteen of the twenty are below 10 %.

---

## 4. Filter

**Rules quoted.**
- N1: "The only operation allowed on computed indices is the unweighted mean across realizations of the same emulator ... Every correction goes on the daily fields."
- N1b: "No model that outputs annual index maps, even as one component of a pipeline"; index-level fits "only as internal diagnostics whose results enter no submission".
- N2: ClimX data only; static geography from a public source is allowed (766102).
- N3: "No fitting to the leaderboard"; every value "justifiable from training data".
- 757704: a fixed share of realizations from procedure A and the rest from B "still counts a single valid emulator", if the share is one constant for all years, cells and indices, chosen on the training scenarios, and every realization enters every cell's mean once with equal weight.
- FAQ: "Using training-scenario indices in loss, validation, hyperparameter selection is allowed if outputs remain daily fields."
- `RULES.md` gates: one common gate; the warming path is closed for uploads; no file from scores.

### 1. Slow-component test
- **Rule:** N1b, diagnostic in `research/`, enters no file.
- **Mechanism:** see register row 6. A component with 2-4 % of the interannual variance and a multidecadal time scale is invisible at lag 1 and explains an offset of 0.02-0.05.
- **Size:** none itself. It decides whether the temperature excess (worth about 0.005 on hold-outs by row 10) exists as a target.
- **Kill test (30-45 min, laptop, lite; no GPU):** arm (a) on lite hist 1850-1960, arm (b) on the cached truth indices of the three runs. Let V = median over scored cells of [block-mean variance x block length / interannual variance] at 30 years.
  - V >= 2.0 for the temperature indices: the excess offset is internal. Close row 10 as "internal everywhere", stop every response idea (12, 13, 14) and the search.
  - V <= 1.3: the excess is forced or emulator-made; ideas 2-8 are worth their cost.
- **Caveat:** detrending removes part of a slow component, so (a) is biased low; arm (b) has only 3 runs but tens of thousands of cells. Report both.
- **Three days:** yes, today.

### 2. Early/late split of the excess offset
- **Rule:** diagnostic.
- **Mechanism:** forced scenario differences are near zero before about 2035 and grow; internal variability does not care about the window.
- **Kill (20 min, saved `loso_*_pred.npy` / `_truth.npy`):** ratio R_w = region-weighted mean of offset_w^2 / (sigma^2 / n_w) for w = 2015-2040 and 2075-2100, per index. If R_late / R_early < 1.5 on all three hold-outs for the temperature indices: internal or mechanical, not scenario-specific; response ideas die. If > 2.5 on SSP3-7.0 and SSP5-8.5: scenario-specific response is real and concentrated late.
- **Caveat:** in an edge hold-out the late window is also where templates are one-sided; read it together with idea 3.
- **Three days:** yes, today.

### 3. White-noise split hold-out
- **Rule:** validation only (FAQ). Nothing of it enters a build.
- **Mechanism:** with white noise, odd and even years of one run share the forced response and nothing else. Fit with the odd years in, score the even years (variance and MSE over the 43 even years; rnNSE form unchanged).
  - Score(oracle) - score(leave-one-scenario-out, even years) = everything a perfect scenario-specific response could give. If below 0.002 on SSP3-7.0, no response idea was ever worth a GPU hour.
  - A bracket gate: an option that changes noise handling must not lose under either bound.
- **Size:** decision value. If the slow component of idea 1 exists, the odd years also carry part of the even years' slow state and the oracle is too optimistic; idea 1 must be read first.
- **Kill (lite, one key in `research/lite_cv.py`, 15 min of runs):** if the oracle gain is < 0.002 on SSP3-7.0 and < 0.001 on SSP1-2.6, close the response family for good and do not build the native version.
- **Three days:** lite yes (small research key; an Opus job of an hour). Native only if lite shows a gap of 0.005 or more.

### 4. Level-band-out
- **Rule:** validation only.
- **Mechanism:** every hold-out so far removes an edge. Removing a level band inside SSP2-4.5's range from all runs tests what the build does: interpolate between colder and warmer years. It is the only design in which "more cold years in the fit" (1850 pool, weights) can be judged for an interior target.
- **Weakness:** the nearest templates are farther than in the build (the band is empty), so mapping errors are overstated; the same runs sit on both sides of the band, so their slow state leaks if idea 1 finds one. The statistic is an offset z^2, not the board metric.
- **Size:** decision value for the pool-start axis; it can move the choice between two existing builds, worth about 0.0005-0.001 either way.
- **Kill (lite, research key, 30 min):** if the z^2 difference between pool starts 1850 / 1961 / 1976 is below its spread over three band positions, the design cannot decide the axis: drop it.
- **Three days:** lite yes. Native no.

### 5. Late-historical fold
- **Rule:** validation only.
- **Mechanism:** a fourth fold that is interior in level and belongs to the truth run. Its aerosol state is the dirty edge, so it is not a mirror of late SSP2-4.5; it is a mirror of 2015-2030.
- **Weakness:** 30 years, low signal, like SSP1-2.6 but shorter; the nNSE is noisy, the offset z^2 is usable. The 12-09 objection (decadal leak) holds only if idea 1 finds a slow component.
- **Size:** decision value, small.
- **Kill:** lite, one run. If the fold's ranking of pool start 1850 / 1961 / 1976 is the same as SSP1-2.6's, it adds nothing: drop.
- **Three days:** lite yes (hold-out by year range needs a small key). **Weak-to-medium.**

### 6. Scenario jackknife on the target
- **Rule:** uses SSP2-4.5 forcings and training data only; no board, no truth (N3 respected). It is a model-selection statistic, not a fit.
- **Mechanism:** the three leave-one-scenario predictions of SSP2-4.5 differ by what each scenario contributes to the response at SSP2-4.5's levels. Spread per cell = (2/3) x sum of squared deviations from their mean. Small spread relative to noise means SSP2-4.5 is interior in practice and the edge hold-outs overstate response error; large spread marks the cells and indices where the answer depends on which scenario is trusted.
- **Use:** an option that lowers the spread without moving the mean is variance reduction at the target; an option that moves the mean is a bet.
- **Size:** decision value. It also gives the first map of where the SSP2-4.5 prediction is fragile.
- **Kill (lite: `lite_cv.py` needs a mode that emulates ssp245 from a reduced pool; 30 min):** if the region-weighted spread is below 0.003 of the truth variance (taken from SSP3-7.0) for every index, response uncertainty at the target is below the truth's own offset noise by a factor of four: stop caring about the response.
- **Three days:** lite yes.

### 7. Pool-year bootstrap of the build
- **Rule:** diagnostic on the target; nothing enters a file.
- **Mechanism:** the hold-outs have 223 pool years and other pick distances; the build has 308 and its own reuse pattern (a target path that stays long in one level range reuses the same templates, and their common state is an offset, not year-to-year noise). The bootstrap measures the pool's share of the 86-year offset where it matters.
- **Use:** choose K, `K_pr`, centring and pool start for the build by their bootstrap variance, with the bias side taken from ideas 3-4.
- **Size:** if the pool share is 0.004 of variance (what 308 independent years give), nothing to gain. If it is 0.010 or more (heavy reuse), a larger K or stronger centring for the build is worth +0.0005..+0.001, and the hold-outs could not have seen it.
- **Kill (lite, 20 replicates, about 1 h of CPU in the background):** pool share below 0.006 of the truth variance for temperature and rain: close.
- **Three days:** yes.

### 8. Common-forcing window check
- **Rule:** validation with training-scenario indices (FAQ). The three-run mean is never written into a file; using it as the prediction would be N1.
- **Mechanism:** until about 2035 the scenarios differ by less than about 0.2 K and little in aerosols, so the three training truths are 60 run-years of near-truth for SSP2-4.5's first 20 years. z per cell = (build mean - three-run mean) / (sigma / sqrt(60)); a forced-difference allowance from the fitted response at the level difference.
- **Use:** compare candidate builds (base, 1850 pool, K=160, mixture) on about a quarter of the scored years with real truth. It is in-sample for the base (those years are templates), so the fair version rebuilds 2015-2034 with those calendar years excluded from the picks: 20 target years, cheap.
- **Size:** decision value on files that already exist. It cannot see the late decades, where the candidates differ most.
- **Kill:** if the candidates' mean z^2 differ by less than 5 %, it decides nothing.
- **Three days:** yes; the in-sample version needs only the parquet files and cached truth indices (30 min).

### 9. Leverage-complete sampling
- **Rule:** validation.
- **Mechanism:** equal region weights and index-specific validity give some (region, index) pairs a handful of valid cells; stride 3 samples them at random. The saturated-cell rule gained exactly there.
- **Size:** lowers the comparison noise for threshold options; no gain by itself. No open option needs it now. **Weak.**
- **Kill:** count pairs with fewer than 30 sampled valid cells in a saved truth array; under 20 of 690: drop.

### 10. Ocean cells as validation data
- **Rule:** validation.
- **Mechanism:** more independent area for mechanism-neutral options.
- **Weakness:** ocean physics differs (small spread, long memory); GPU cost doubles; the lite grid already has them. **Weak.** Only for a comparison that sits at exactly one noise unit.

### 11. Half-share mixture: 1961 pool + 1850 pool
- **Rule:** 757704 (quoted above). The share 0.5 is fixed before any score; both procedures differ only in `hist_from`; every realization enters every cell's mean once. The file must be built as one run with 2 x 128 temperature members, never as the average of two parquet files (that would be N1 in form, although the numbers are equal). Tell the user: this is the first use of 757704.
- **Mechanism:** for predictions A and B with errors e_A and e_B, the mixture's squared error is (e_A^2 + e_B^2)/2 - (A - B)^2/4 in every cell and year. So the mixture's score is the average of the two scores plus a bonus that grows with how different the two are. From the given numbers the averages are 0.18090 / 0.04169 / 0.21598 against the base 0.18127 / 0.04113 / 0.21639: -0.0004 / +0.0006 / -0.0004 before the bonus.
- **Size:** the 1850 pool changed the SSP1-2.6 offsets by 10-16 %, so (A-B)^2 is of the order 0.004-0.010 of variance there and perhaps 0.001-0.003 on the high-signal hold-outs. Bonus in nNSE about +0.0005..+0.0012 on SSP1-2.6 and +0.0001..+0.0004 on the other two. Expected hold-outs about -0.0002 / +0.0012 / -0.0002: the gate (neither of the first two below by 0.0002-0.0005, sum +0.0005) is within reach but not sure. On the board (moves like SSP3-7.0 with a second share of SSP1-2.6): **+0.0000..+0.0004**. Small.
- **Kill test (15 min, laptop, no GPU):** from the saved arrays of the 1850 hold-outs (`cache/v24a`, `v24b`, `v25c`) and of the reference runs with the same rain path, score 0.5 x (pred_A + pred_B) on the nine temperature indices with the `rnNSE` form. Kill if SSP3-7.0 or SSP5-8.5 is below the reference by more than 0.0002 or the sum SSP3-7.0 + SSP1-2.6 gains less than 0.0005. One share only (0.5); no search over shares.
- **Three days:** yes. Offline test today; if it passes, one native hold-out run to confirm that the one-run mixture reproduces the offline number, then a build (the 1850 store exists).

### 12. Mixture with a second-predictor generator
- **Rule:** 757704; the common gate for the mixture as a whole; the sulphur exception in `RULES.md` does not apply to a file that must pass the common gate.
- **Mechanism:** a second predictor that is right gains about what its hold-outs showed where it interpolates; one that is wrong loses a quarter (half dose, squared), minus the bonus. Hold-out predictions of the slow and sulphur variants exist, so the mixture score is again offline.
- **Size:** the parts are within +-0.0007 on SSP3-7.0 and SSP5-8.5; the sulphur part is -0.011 on SSP1-2.6 at lite, which no bonus repairs. The slow part (0 on SSP1-2.6, -0.0012 on SSP5-8.5 at lite) is the only candidate. Expected +0.0000..+0.0002. **Weak.**
- **Kill:** offline as in 11, same criterion; and the 12-09 placebo spread says a pass below 0.001 proves nothing about the predictor, only about the bonus.
- **Three days:** only as a by-product of 11's script.

### 13. Calendar era as a second pick coordinate
- **Rule:** per-year pick rule from forcings and calendar only; one scale for all cells (757634: forcing-dependent sampling is one emulator).
- **Mechanism:** the measured loss of the 1850 pool in the first 30 years says early target years are hurt by templates from another era. The same could hold for SSP1-2.6 years after 2060 serving as templates for 2015-2035.
- **Against it (strong):** A5 did nearly this with log sulphur, which is an era proxy in the early decades: 0 / -0.0005 / -0.0001. The effect is confined to about 20 of 86 years.
- **Size:** +0.0000..+0.0003. **Weak.**
- **Kill (lite, the `x2` path exists, 15 min):** 370 + 126 sum below +0.001, or the control with the year axis reversed gains more than half.
- **Three days:** yes, but low priority.

### 14. Curvature-aware centring
- **Rule:** daily-field correction, one rule for all cells.
- **Mechanism:** at interior levels a curved response leaves a systematic residual from the straight line, and centring at 0.5 removes half of it.
- **Against it:** centring 0.5 / 0.75 / 1.0 is flat natively, so the systematic residual is small on average; a local reference is close to A33, which only traded the edges. It could matter in the few thousand cells with a step response, and those are mostly in polar regions where F17 already says "internal".
- **Size:** +0.0000..+0.0003. **Weak, and adjacent to banned rows.**
- **Kill (lite pool statistics, 20 min, no emulation):** share of scored cell-months whose mean pool residual inside SSP2-4.5's level band exceeds 0.3 of the interannual sd, against the share expected from noise; below twice the noise expectation: close.

### 15. Ratio-metric shading
- **Rule:** would have to be a daily-field rule in the style of the saturated-cell edit; in purpose it moves the mean toward the typical value.
- **Mechanism and size, worked out:** minimizing E[(mean error + d)^2 / S] with S the truth's sum of squares gives d = -Cov(mean, S)/E[S] = -gamma1 x sigma / n. For n = 86 and skewness 2 the shift is 0.023 sigma and the gain 86 d^2 / (85 sigma^2) = 0.0005 in R2. For a rare-event cell (one event in 86 years) the calibrated mean already scores about 0 and the best constant gains at most 0.006 in nNSE.
- **Verdict: reject.** The only regime where the typical value beats the mean by much is the one the saturated-cell rule already covers. Listed so that it is not proposed again.

### 16. Opposed pair of finals
- **Rule:** nothing in the rules forbids it, but the team's policy does: slots only for gate-passed files, and the 1850 build failed the gate on three conditions. It also needs two of the three remaining slots.
- **Size:** E[max of two] exceeds the mean by about 0.56 x the sd of their board difference; with a difference sd of 0.001 that is +0.0006 over a coin flip, and less over simply uploading the better-validated file. Idea 11 gets most of this in one file. **Reject in favour of 11.**

### 17. Robust response fit
- Intercept noise from outliers is a small part of sigma^2/308; a robust mean is biased for skewed monthly statistics (rain). **Reject.**

### 18. Bagged emulator
- Bagging smooths the hard cut of the nearest-K rule, which is distance-weighted picking in another dress (closed: identical picks in the build). Linear parts are unchanged. **Reject.**

### 19. Elevation covariate
- Allowed (766102), but the per-cell fit already has each cell's own data, and slope smoothing gained +0.0002 at best. **Reject.**

### 20. Learned corrector
- Not buildable and testable in three days with ten GPU runs; A13 (the small version) closed. **Reject.**

---

## 5. Ranking: E[gain] x P(real) / cost

| rank | idea | E[gain] on the board if real | P(real) | cost to first answer | verdict |
|---|---|---|---|---|---|
| 1 | 1 Slow-component test | decides whether a target exists (row 6, row 10) | 1 | 30-45 min, laptop | do first; a "yes" ends the response search |
| 2 | 11 Half-share mixture 1961 + 1850 | +0.0002..+0.0004 | 0.35 | 15 min offline, then 1-3 GPU runs | the only candidate for a file; small |
| 3 | 2 Early/late split | decision | 1 | 20 min, saved arrays | run with 1 |
| 4 | 3 White-noise split hold-out | decision; bounds the whole response family | 1 | 1 h code + 15 min lite | do if 1 says "not internal" |
| 5 | 7 Pool bootstrap of the build | +0.0005..+0.001 if the build's pool share is large | 0.15 | 1 h lite | the one place hold-outs are blind by construction |
| 6 | 6 Scenario jackknife on the target | decision; fragility map | 1 | 30 min lite + small key | useful for the write-up as well |
| 7 | 8 Common-forcing window check | decides between existing files, early decades only | 0.3 | 30 min | cheap file check |
| 8 | 4 Level-band-out | decides the pool-start axis | 0.3 | 1 h code + 30 min lite | only if 11 fails and the axis must be decided |
| 9 | 5 Late-historical fold | small decision value | 0.2 | 1 h | weak-to-medium |
| 10 | 13, 14, 12 | at most +0.0003 | 0.1 | 15-30 min each | weak |
| 11 | 9, 10 | validation power only | - | GPU | weak |
| - | 15, 16, 17, 18, 19, 20 | about 0, or against policy, or infeasible | - | - | rejected |

**Plainly.**
- No idea here is worth +0.002. The best file-producing idea (11) is worth a few ten-thousandths and may not pass the gate.
- The most valuable hour is idea 1 with idea 2: if the truth has a slow component of 2-4 % of its interannual variance, the measured offset is explained in full, the emulator is at its ceiling, and the remaining slots should go to the best gate-passed file and to reproducibility.
- If idea 1 says the noise is white at all scales, the excess offset is real and forced, and ideas 3, 6 and 7 are the way to find where, because no further edge hold-out can.

## 6. Top 5: first test and kill criterion

1. **Slow-component test (idea 1).**
   - **Test:** lite hist 1850-1960 and the cached truth indices of the three runs for 2016-2030. Per cell and index: variance of 30-year block means x 30 / interannual variance; between-run variance of 15-year means x 15 / interannual variance.
   - **Kill / decision:** median ratio >= 2.0 for the temperature indices: the excess offset is internal, stop the response search. <= 1.3: go to 2-4.
2. **Half-share mixture of the 1961 and 1850 pools (idea 11).**
   - **Test:** offline, score 0.5 x (pred of the 1850 hold-out + pred of its reference) on the saved arrays of the three hold-outs, nine temperature indices.
   - **Kill:** SSP3-7.0 or SSP5-8.5 below the reference by more than 0.0002, or SSP3-7.0 + SSP1-2.6 below +0.0005. Share fixed at 0.5 beforehand; the user's word on the first use of ruling 757704.
3. **Early/late split of the excess offset (idea 2).**
   - **Test:** saved hold-out arrays; offset^2 / (sigma^2/n) in 2015-2040 and 2075-2100 per index.
   - **Kill:** late/early ratio < 1.5 on all three hold-outs: not scenario-specific; response ideas die.
4. **White-noise split hold-out (idea 3).**
   - **Test:** lite; held-out run's odd years in the fit, score on even years, against leave-one-scenario-out scored on the same even years.
   - **Kill:** oracle gain < 0.002 on SSP3-7.0 and < 0.001 on SSP1-2.6: close the response family; no native version.
5. **Pool-year bootstrap of the SSP2-4.5 build (idea 7).**
   - **Test:** lite, 20 bootstrap replicates of the pool, per-cell variance of the predicted 86-year mean / truth variance (SSP3-7.0's).
   - **Kill:** below 0.006 for temperature and rain: the pool's share is what 308 independent years give; close.
