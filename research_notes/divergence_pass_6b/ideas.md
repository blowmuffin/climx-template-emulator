# ClimX: divergence pass 6b (independent, read-only idea generator), 2026-12-13

Inputs read: `docs/PROBLEM.md`, `RULES.md`, `docs/COMMUNITY.md` (sections 1, 3, 8), `docs/COMPONENTS_1213.md`, `IDEAS.md`, `CLAUDE.md` Architecture, and `divergence_pass_2..5/ideas.md`. Not read: HANDOFF, plans, reports, LESSONS, EXPERIMENTS, source code. Any claim about code behaviour below is from the docs, not from the code, and the first step of each test says so where it matters.

Blunt summary first: after five passes the response, pool and centring space is mined out. I found no idea with an expected gain above +0.0004 and none with more than a 15 % chance of being real. The 12-13 rule (nothing that acts only at the pool's edge) removes most of what is left. What survives are cheap, interior-acting checks. Do not spend a slot on any of them unless it clears the written gate.

## 1. Consensus and ban list

Plateau moves (0.100-0.111): (1) whole template years from the training runs by closeness of GMST or a driver level; (2) a warming-level driver with memory and an SO2 term; (3) per-cell, per-month linear response of mean and log spread; (4) quantile-delta mapping of rain; (5) a large unweighted mean over members (K 128-256, separate rain K); (6) same-year templates for 2015-2022 and an early-year path correction; (7) kernel or repeated draws, tilts, parameter smoothing, per-band draws.

Banned in this pass: every row A, B, C of `IDEAS.md` (A1-A42, B1-B6, closed list) including A36's 16 sweep rows and A39 to A42 pick tilts; every idea in `divergence_pass_2..5/ideas.md` (cross-scenario offsets, sea cells, two-band spread, interannual spread, index-aware rain knots, ozone, land use, CO2 physiology, composition-weighted fit, per-cell amp, sea freezing floor, sharper seasonal response, donor rain, level jitter, forced-only label, temperature QDM, exceedance calibration, validity-conditioned target, time-shifted members, residual dithering, EV ceiling by differencing, split-half noise, band-wise K, antithetic and surrogate members, moment matching, pair blends, structural driver average, ENSO-balanced sets, R95p and CWD pockets, same-year difference slopes, learned generators and correctors, common random numbers, trajectory analogs, daily regression, two-part rain, slow-component and early/late tests, white-noise split, level-band-out, late-hist fold, jackknife, pool bootstrap, leverage-complete cells, ocean validation, half-share mixtures, calendar-era and rate coordinates, curvature-aware centring, ratio shading, opposed finals, Huber fit, bagging, elevation covariate, interior barycentric response, rare-event zero side, official-path equivalence check).

## 2. Attacking the assumption register and the ceiling

| # | How it could be false | What that would allow |
|---|---|---|
| 1 | Only if an organizer post reverses 756766 | Nothing usable |
| 2 | Hold-out gains carry 1:1. Two different things are mixed. Options that act on the mapping distance (amp, spread, tilt, quadratic terms) are tested at 0.66 K template distance and act at 0.30 K in the build, so their gain shrinks by roughly half or more. Options that act on pool noise and centring are tested on a pool of 223 years and act on 308, so their gain can grow. | Rank candidates by what they do at the build's geometry, not by the hold-out number (ideas 1, 7) |
| 3 | The curvature of the path cost was measured on SSP3-7.0, where the signal share is larger. On SSP2-4.5 the cost per 0.1 K is smaller; the same path model also errs less in the interior (left-out rmse 0.033-0.054 K against 0.108 K for the edge case) | Little; the path is closed for uploads |
| 4 | Not identifiable and not usable (N3) | Nothing |
| 5 | LOSO has only edges. The late SSP2-4.5 years (levels near the top of what SSP2-4.5 reaches) are interior in level but sit where only the fast-warming runs have years, so the pool is thin there; no hold-out has that geometry. Errors specific to thin interior pool regions are invisible to every gate we use | Count-based checks on the build's own picks (idea 7) and a distance-capped member count (idea 1) |
| 6 | "At the ceiling" rests on a reconstruction. The 0.114-0.116 figure comes from hold-out ceilings scaled to the board; `PROBLEM.md` section 3 puts the SSP2-4.5 oracle range at 0.10-0.15 on lite. Hold-out-to-board transfer is 65-95 %, which alone moves the ceiling by about 0.005. A ceiling of 0.125-0.13 is consistent with every number written down, and then KAIST at 0.1246 is simply near the expected-value limit and our gap is 0.02, not 0.01 | If true, offset-reducing work is worth more than it looks; if false, stop. Not decidable by any local run; so choose ideas whose cost is small either way |
| 7 | Untestable | Nothing |
| 8 | Selection effect 0.003 for 30 uploads; we have two slots left | Nothing: user ruled out plain draws |
| 9 | Rain floor of -0.006 per index is exactly the truth's own 86-year offset (1/86 of R2 halved by nNSE) and cannot be removed by any deterministic file | Confirmed; the only rain headroom is the true signal (ceilings 0.02-0.08) |
| 10 | Offset = internal variability is graded J outside 60 N. Second predictors (slow, sulphur, aerosol species, rate) all failed their gates, which supports it | Nothing new |

Ceiling claim: "perfect expected-value emulator about 0.114-0.116, gap = per-cell offset spread thin". Ways it fails: (a) the board ceiling is higher (row 6); (b) the gap is not thin but concentrated in the late block (about 40 of 86 target years share almost the same pick set, so their pool noise is common, not independent across years); (c) hold-out offsets measure the edge geometry, not the build's. Only (b) and (c) lead to a test, and both are in ideas 1 and 7.

## 3. Twenty ideas

p = my estimate that a typical strong team or AI agent also proposes it. All twenty act on the SSP2-4.5 build; how is stated in section 4. "E" = my expected gain on the board if real, before multiplying by P(real).

| # | Idea | p (others) | E, P(real) |
|---|---|---|---|
| 1 | Distance-capped member count K(y): K per target year = number of pool years within a level distance d (clipped 48..224), not a constant | 8 % | +0.0003, 15 % |
| 2 | Super-region constants for amp and centring (8 fixed physical groups, 3 values each), chosen by nested leave-one-hold-out | 8 % | +0.0003, 10 % |
| 3 | Two-scale centring: annual-mean part of the picks' residual centred at 0.5, intra-annual (month minus annual) part at 0.75-1.0 | 2 % | +0.0002, 10 % |
| 4 | Volcanic-year exclusion: hist years under eruption forcing (flagged by the driver residual) leave the fit and the pool, because no scenario run has eruptions | 8 % | +0.0002, 15 % |
| 5 | Efficacy-split driver: CO2 forcing and non-CO2 GHG forcing with separate fitted coefficients | 5 % | +0.004 if the path moves, 4 % |
| 6 | Standard-error-weighted shrinkage of the log-spread slope toward its regional median | 4 % | +0.0002, 10 % |
| 7 | Pool-usage concentration count of the build (N_eff = 1/sum w_j^2) per period, then usage-flattening only if the count is bad | 3 % | bound +0.0007, 8 % |
| 8 | Source fixed effect: per cell-month intercept offset between hist years and SSP years at equal level, shrunk 50 % | 4 % | +/-0.0003, 8 % |
| 9 | Rain-conditioned tasmax shift: the template month's own rain anomaly modulates the level slope (hot-dry coupling) | 2 % | +0.0002, 4 % |
| 10 | Persistence response: per cell-month lag-1 autocorrelation of daily anomalies as a function of level, applied as an AR filter on the template anomaly | 3 % | +0.0003 (WSDI is the largest index), 4 % |
| 11 | QDM floor eps (0.1 mm in the docs) tuned on training scenarios (0.05 / 0.2 / 0.3) | 8 % | +0.0001, 12 % |
| 12 | tas derived from the tasmax and tasmin shifts (GSL only) instead of its own noisier slope | 3 % | +0.0001, 10 % |
| 13 | Anomaly leverage correction: template anomalies are residuals of an OLS fit that contains them, so they are too small by sqrt(1-h); inflate by that factor | 2 % | below 1e-5 (arithmetic: h about 0.007 interior), 90 % real but void |
| 14 | Month-specific warming lag: map each month with the level of the preceding 3 months of the driver path instead of the annual level | 4 % | +0.0002, 5 % (closest relative A1 failed) |
| 15 | Thin-pool guard for rain: rain K_pr per year by the same distance cap as idea 1, separately | 3 % | +0.0001, 10 % |
| 16 | Dry-month soil-state pairing: pick, among near-level templates, those whose preceding-winter rain matches the driver-implied state | 1 % | +0.0002, 3 % (closest relative: ENSO-balanced sets, banned) |
| 17 | Level label from the driver's fast box only (tau 2 yr) for the template label residual, instead of a 5-year mean | 3 % | 0 +/- 0.0002, 5 % (tlevel 3 and 7 already flat) |
| 18 | Hist 1961-1975 weighting by regional aerosol state: down-weight the years of peak Northern pollution in the fit only (not the picks) | 3 % | +/-0.0003, 5 % (relative: so2 predictors failed) |
| 19 | Spread of the 2015-2016 anomaly: apply the `early` shift to the log-spread too (it is applied to the level only) | 2 % | +0.0001, 8 % |
| 20 | Month-boundary smoothing of the mapped shift at the year seam (Dec 31 to Jan 1 jump when two members' response knots differ) | 1 % | below 1e-5, 90 % real but void |

Fourteen are below 10 %; the other six are 2-8 % too; none is above 8 %.

## 4. Filter

Each entry: rule it must respect; mechanism; size; how it changes the SSP2-4.5 build; hold-out test; cheapest kill; fits in 2 days (deadline 12-15 16:29 IST; native build about 1 h on GPU; at most two upload slots, 12-14 and 12-15 IST).

### 1. Distance-capped member count K(y)
- Rule: forum 757634 "GMST-proximity-weighted sampling of training years is a single valid emulator"; 764116 "Different draws ... Both are acceptable"; 757704 "each realization enters every cell's mean once with equal weight". K varies by year only, not by cell or index, which stays inside the rulings; ask the organizer-style question in the model card.
- Mechanism: constant K trades pool noise (wants many) against mapping error (wants near). Where the pool is dense (early SSP2-4.5 years, where hist 2000-2014, SSP1-2.6 and the early fast runs overlap) many years are within 0.3 K; where it is thin (late years) K=128 already reaches farther and one-sided (late T gap -0.26 K per A37). A constant-distance rule gives the dense years more members and the thin years fewer. K sweeps of A28 were constant-count only (96 best on 370 and 126, 48 best on 585), which is the signature of exactly this.
- Size: A28 gives +0.0003 to +0.0005 per hold-out at the better constant K; adaptive keeps the gain where thin and adds the pool gain where dense. +0.0003 on the board if it carries, 15 %.
- Build change: member counts per target year change (concretely, from the K at 0.30 K distance: maybe 200+ in 2015-2040 and 60-90 in 2070-2100). It is a real change, not a no-op, as long as the K(y) profile is not within +/-15 % of 128.
- Hold-out test: lite, three hold-outs, option `Kd=<K distance>` with the cap set from the build's `research/k_distance.py` mapping (cap chosen so that the *build's* mean K equals 128, nothing tuned on scores). Placebo: same K(y) profile but reversed in time.
- Kill, step 0 (no run): compute K(y) for SSP2-4.5 from the picks code. If the profile stays within +/-15 % of 128 for 80 % of the years, closed as a no-op. Step 1: lite sum of 370 and 126 at least +0.0005 above 0.24464 / 0.06346, neither below -0.0003, 585 not below -0.0005, reversed-time placebo below half the gain; else closed.
- Fits: step 0 in minutes, lite 30 min, native only on a pass. Yes.

### 2. Super-region constants for amp and centring
- Rule: N3 (choose on training scenarios only); closest banned neighbour is pass 2 idea 10 (per-cell amp), which is cell-level; this is 8 constants fixed before any run.
- Mechanism: the optimum of amp and centring plausibly differs between the tropics (high signal-to-noise, small spread response), the dry subtropics and high latitudes (large spread, F17 internal variability); a single global value gives up whatever differs. Groups fixed in advance by physical class, not by loss.
- Size: if per-group optima differ by 0.05 in amp or 0.25 in centring, the gain per group is the curvature term, about 0.0003 in total; 10 %.
- Build change: centring per group (amp barely acts at 0.30 K). So the effect on SSP2-4.5 is through centring only.
- Hold-out test: nested: values chosen on two hold-outs are scored on the third, all three rotations; no value is read from the board.
- Kill: any rotation below the global-value reference by more than 0.0003 or the mean of the three rotated gains under +0.0004: closed. Needs a new option (region mask in `Response`) and 3 groups x 3 values x 3 hold-outs = about 20 lite runs of 9 min with the key `holds=` singly: do 8 groups x 2 values only (a 2-level screen), 2-3 h total.
- Fits: tight but yes if the option is a mask on existing keys.

### 3. Two-scale centring
- Rule: daily-field shift only, as `center`.
- Mechanism: the residual of the picks' mean from the fitted response is noise plus true curvature. Curvature is a smooth function of the annual level and shows up mostly in the annual component; the month-specific deviation from the annual mean is mostly independent noise across months. So the intra-annual part should be centred harder than the annual part. Neither A11 nor A23 separated the two parts.
- Size: A11 flat at 0.75-1.0 for the total residual. Splitting can only help if the two parts want different strengths; +0.0002; 10 %.
- Build change: every member's monthly shift changes by (c_dev - 0.5) x (picks' month-minus-annual residual).
- Test: lite, `center=0.5` for the annual part and 0.75 / 1.0 for the deviation part, rotated-month control (deviation part taken from month+6). Gate A36 line.
- Kill: sum of 370 and 126 below +0.0005 or control above half the gain: closed.
- Fits: yes (2 lite runs plus control, 1 h).

### 4. Volcanic-year exclusion
- Rule: only data from ClimX; "Fitted corrections go on the daily fields". An exclusion of training years from the pool is a pool definition, like `hist_from`; no index operation.
- Mechanism (data generation): the scenario runs of CMIP6 ScenarioMIP use constant background volcanic forcing, so no future year has an eruption, while the historical run has Agung (1963-64), El Chichon (1982-83), Pinatubo (1991-93) and smaller ones. Those 6-10 years carry a forced aerosol pattern (tropical and monsoon cooling, winter warming over NH land, rain loss) at a GMST label that the driver already corrects only for the global mean (`tlevel=5` adds the smoothed residual). Their regional anomalies sit in the pool and in the response fit as if they were weather at that level. The other 300 years have none of it. The flag is computed from the driver's own hist residual, not from external data.
- Size: 3 % of the pool; the effect is on years whose level is 0.5-1 K below the early SSP2-4.5 levels, i.e. picked rarely at K=128, plus a small leverage on the fit. +0.0001 to +0.0002, 15 %.
- Build change: fewer than 10 of 308 pool years drop out of fit and picks. Hold-outs have the same hist, so they test it fully (hist is not an edge feature).
- Test: kill by count first: (a) number of flagged years under a fixed rule (hist residual below -0.15 K, plus the next year if below -0.1 K); (b) share of SSP2-4.5 picks that are flagged; (c) change in the per-cell mean-shift slope from refitting without them, in units of the slope's standard error. Then lite: option `dropyrs` (list or the rule). Placebo: drop the same number of random hist years (5 seeds); the real drop must beat the placebo mean by more than 2 sd.
- Kill: flagged picks below 1 % of SSP2-4.5 picks and refit slope change below 0.05 se in 95 % of cells: closed with no run. Else lite gate: sum of 370 and 126 at least +0.0005 and beats the placebo; else closed.
- Fits: yes. Count in 15 min, lite 30 min.

### 5. Efficacy-split driver
- Rule: forum 751312 "physical constants and published forcing expressions fine; parameters calibrated externally not"; RULES gates: a driver variant replaces ours only through the common gate, with the sign and size of the SSP2-4.5 path change in the ledger and the user's explicit yes.
- Mechanism: our single GHG ERF sums CO2 and the non-CO2 gases with fixed relative weights, and the share of non-CO2 differs by scenario (SSP3-7.0 has much more CH4). If NorESM2's effective efficacies differ, the held-out error of 0.108 K on SSP3-7.0 contains a component linear in the non-CO2 share. One extra NNLS coefficient.
- Size: a 0.1 K path change is worth 0.004-0.008. The six forms of A30 agree within 0.03 K; this form probably does too. +0.004 x 4 % = +0.0002 expected.
- Build change: moves the SSP2-4.5 path by whatever it moves; this is the only idea here that can change the level axis.
- Test: `research/driver_forms.py`-style LOSO, seconds. 
- Kill: left-out rmse not below 0.108 / 0.033 / 0.054 K on all three, or SSP2-4.5 path move under 0.03 K: closed (this closes it with high probability). A pass goes to lite with the new path, and then needs the user's explicit yes.
- Fits: yes (the test is minutes); an upload is unlikely.

### 6. SE-weighted shrinkage of log-spread slopes
- Rule: forum 759538 "Smoothing fitted parameters is part of model fitting".
- Mechanism: 3 % of temperature cell-months have a log-spread slope above 0.2 per K, nearly all north of 68 N (A37c), i.e. noise-dominated; A40's clip was flat on lite (-0.00013), but a clip is not a shrinkage. Empirical-Bayes weight w = tau^2/(tau^2+se^2) with the standard error from the fit residual, toward the median of the same region and month. Smoothing of slopes was +0.0002 natively on an old base.
- Size +0.0002; 10 %. Lite cannot show it (cells 16 x larger), so native only.
- Build change: every cell-month spread slope; most change little.
- Test: native hold-outs (370, 126, 585; one notebook each at stride 3). 
- Kill: native sum of 370 and 126 below +0.0007, 585 below -0.0005: closed.
- Fits: only if a free GPU session exists; 40 min each. Marginal.

### 7. Pool-usage concentration count
- Rule: none (diagnostic, in the style of A37).
- Mechanism: the build's 86-year mean offset from pool noise is sigma^2 x sum_j w_j^2, where w_j is pool year j's total weight over all 86 target years. With the late SSP2-4.5 years bunched in level, about half of the target years share nearly the same pick set; N_eff may be far below 308 and far below the hold-outs'. This number is not on any list.
- Size: if N_eff = 100 instead of 150, the pool part of the offset cost is about 0.002-0.003 on the board scale (my arithmetic: 1/N_eff of R2 per index, halved by nNSE); doubling N_eff would recover about half of that, at the price of mapping error: bound +0.0007.
- Build change: none from the count itself; if bad, flattening would move picks (idea 1 is the action).
- Test: 10-minute script on the picks of the SSP2-4.5 build and of the three hold-outs: N_eff by period (2015-45, 2046-75, 2076-2100) and overall.
- Kill: build N_eff above 0.8 x the hold-outs' N_eff in every period: pool noise is not the issue, close ideas 1 and 7.
- Fits: yes; it is a prerequisite of idea 1.

### 8. Source fixed effect (hist versus SSP years)
- Rule: none beyond the daily-field rule.
- Mechanism: the historical run and the scenario runs use different forcing datasets (CEDS history against scenario emissions; land use; ozone). At equal GMST an SSP year and a hist year can differ regionally by that composition alone. `hist=0` removing hist cost -0.004 (A36), so hist carries slope information; an intercept offset keeps the information and removes the composition difference. The overlap in level is hist 2000-2014 against SSP years at the same level.
- Size: unknown sign, +/-0.0003; 8 %.
- Build change: hist templates (54 of 308) are shifted per cell-month by a shrunk offset.
- Test: lite option `srcfx=<shrink>`; fixed shrink 0.5 written in advance. Placebo: offset taken between two random halves of the SSP years.
- Kill: sum of 370 and 126 below +0.0005 or placebo above half: closed.
- Fits: yes if the option is small.

### 9. Rain-conditioned tasmax shift
- Rule: daily-field mapping only.
- Mechanism: warming of hot days is larger in dry soil states; a uniform month shift scaled by spread cannot do that. The template month's own rain anomaly is a free covariate.
- Size: asymmetric spread (nearest relative) gained +0.0002 natively; 4 %.
- Test: first a count on the pool: per cell-month, the slope of tasmax on level for dry versus wet tercile of template months; if the median difference is below 0.1 K per K in every region, closed.
- Fits: the count only.

### 10. Persistence response
- Rule: daily-field mapping only.
- Mechanism: WSDI (ceiling 0.61 on SSP3-7.0) and CSDI depend on run length; our templates keep their own persistence at every level. If the lag-1 autocorrelation of daily anomalies changes with level (soil dryness, blocking), WSDI changes beyond the mean shift.
- Test: count: per cell-month, lag-1 autocorrelation regressed on level over the pool; if the median |d rho/d K| is below 0.01 or its sign disagrees between the three SSP runs in more than 30 % of cells: closed.
- Size: +0.0003 only if a robust slope exists; 4 %. Neighbour: two-band spread (banned), which covers the multi-day variance, not the autocorrelation.
- Fits: count only.

### 11. QDM floor eps
- Rule: none.
- Mechanism: the ratio (q+eps)/(qs+eps) with eps 0.1 mm controls how much light rain is moved; R95p, SDII and R10mm depend on it. It was never tuned in the docs I read.
- Test: lite `qeps=0.05 / 0.2 / 0.3`; only the six rain indices change.
- Kill: the sum of 370 and 126 below +0.0003: closed. Size +0.0001.
- Fits: yes (30 min).

### 12. tas from the tasmax and tasmin shifts
- Mechanism: tas has its own slope; deriving it from the two others removes one noisy fit for GSL (ceiling 0.14). Size +0.0001; cost small; kill if the lite sum is below +0.0003.

### 13. Anomaly leverage correction
- Dead on arithmetic: h about 2/300 interior; void. Included to close it.

### 14. Month-specific warming lag
- Rule: daily-field mapping. Mechanism: a month's response lags annual GMST by the ocean's memory; monthly use of the preceding 3-month driver mean adds the seasonal lag. Neighbour: the slow predictor (A1), which failed. Kill: lite sum below +0.0005. 4 % / +0.0002.

### 15. Thin-pool guard for rain
- Same as idea 1, applied to `K_pr`. Gate follows idea 1. Folded into idea 1.

### 16. Dry-month soil-state pairing
- Banned neighbour (ENSO-balanced). 1 %. Not recommended.

### 17. Fast-box label
- A36 `tlevel` 3 and 7 are flat, so this one is almost certainly flat. Not recommended.

### 18. Aerosol-peak hist years
- The sulphur predictors failed (A2, A5); this is the same information in a different place. Not recommended.

### 19. Early shift on the spread
- Mechanism: `early=2` shifts the level that feeds the mean and spread response, so it already moves the spread. Void unless the code applies it to the mean only (not checked: code not read). First step: read `core.py` for that one line; if the spread already follows, closed.

### 20. Year-seam smoothing
- Void: the seam jump is at most the difference between two adjacent month knots, far below one standard deviation.

## 5. Ranking (E[gain] x P(real) / cost)

| rank | idea | E x P | cost | note |
|---|---|---|---|---|
| 1 | 7 then 1 (count, then K(y)) | +0.0001-0.0002 | 15 min, then 1-2 h | acts on the build's own geometry, the one gap the hold-outs cannot show |
| 2 | 4 volcanic exclusion | +0.00003-0.0003 | 15 min count, 1 h lite | only physics-of-data-generation idea; cheap kill |
| 3 | 3 two-scale centring | +0.00002 | 1 h | cheap, near-miss of a fruitful family (centring) |
| 4 | 5 efficacy-split driver | +0.0002 | minutes | only idea that can move the level axis; probability of surviving is low |
| 5 | 2 super-region constants | +0.00003 | 2-3 h | many runs for a small prize |
| 6 | 8, 11, 6, 12, 14 | below +0.00003 each | | not before the above |
| - | 9, 10 | counts only | 30 min each | cheap information |
| - | 13, 15-20 | void or folded | | closed on arithmetic or by a prior result |

Honest expectation: the probability that any of these produces a file that passes the written gate is about 25 % combined, and the size is +0.0003 at most, below the board's own 0.001-0.002 spread between equal variants. If the user holds the slot rule of "gate-passed files only", the likely outcome is that the 12-14 and 12-15 slots go to v14k and nothing else. The cheap count tests (7, 4 count, 9, 10) are worth the 1-2 hours because they close or open ideas without a GPU run.

## 6. Top 5 with first test and kill criterion

1. **Pool-usage count, then distance-capped K(y) (ideas 7 and 1).**
   - First test: a script on the picks of the SSP2-4.5 build and of the three hold-outs; print N_eff = 1/sum w_j^2 by period, and the K(y) profile at a distance cap equal to the build's mean distance at K=128 (0.30 K).
   - Kill: build N_eff above 0.8 x the hold-outs' in every period, or K(y) within +/-15 % of 128 in 80 % of the years (no-op). If it survives: lite three hold-outs with `Kd`; gate = sum of 370 and 126 at least +0.0005, neither below -0.0003, 585 not below -0.0005, reversed-time placebo under half the gain.

2. **Volcanic-year exclusion (idea 4).**
   - First test: with the driver's hist residuals, list the flagged years under the fixed rule (residual below -0.15 K, plus the following year if below -0.1 K), count their share of the SSP2-4.5 picks, and refit the mean-shift slopes without them.
   - Kill: flagged share of picks below 1 % and refit slope change below 0.05 standard errors in 95 % of cells. If it survives: lite with `dropyrs`, gate = sum of 370 and 126 at least +0.0005, beating a 5-seed placebo of random hist years by more than 2 sd.

3. **Two-scale centring (idea 3).**
   - First test: lite, annual part 0.5, intra-annual part 0.75 and 1.0, plus the month-rotated control.
   - Kill: sum of 370 and 126 below +0.0005 over 0.24464 / 0.06346, or the control above half the gain, or 585 below -0.0005.

4. **Efficacy-split driver (idea 5).**
   - First test: add one NNLS coefficient (CO2 against non-CO2 GHG ERF) to `research/driver_forms.py`, leave-one-scenario-out, print rmse and the SSP2-4.5 path difference.
   - Kill: left-out rmse not below 0.108 / 0.033 / 0.054 K on all three, or path move below 0.03 K. A pass is only a proposal: it needs the written sign and size, the common gate on lite, and the user's explicit yes.

5. **Super-region constants for centring and amp (idea 2).**
   - First test: fix 8 physical groups before any run (tropical land, dry subtropics, monsoon belt, NH mid-latitude, NH high latitude, SH land, mountain and desert plateaus, small islands and coasts), run centring 0.25 and 0.75 against 0.5 per group on lite with the other groups at 0.5.
   - Kill: if the preferred side differs between the three hold-outs in more than half the groups, or the nested (chosen on two, scored on the third) gain is below +0.0004 averaged over rotations: closed.
