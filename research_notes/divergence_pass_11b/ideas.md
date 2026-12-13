# Divergence pass 11b: fresh-eyes ideas (blind proposer)

Written 2026-12-13 by a proposer that read only `docs/PROBLEM.md`, `RULES.md`, `docs/page_*.md`, `external/ClimX/rnNSE.py`, `external/ClimX/src/indices_xclim.py` and the Architecture section of `CLAUDE.md`. I did not read the backlog, so some ideas below may already be closed. Where the Architecture text shows an option exists (`sat`, `center`, `amp`, `so2`, `hist_from`), I say so and propose only the part that looks new.

Probability p = my estimate that a strong team would think of the idea on its own. 15 of the 30 ideas are below 5 % (ideas 1, 2, 4, 6, 8, 9, 10, 11, 13, 14, 15, 17, 19, 20, 28).

## 0. Framing: how can 0.125 arise at all?

Arithmetic from the metric (rnNSE.py):
- One region-index pair is worth 1/(46 x 15) = **0.00145** of the score. A gain of +0.01 nNSE on every cell of one index is worth +0.00067.
- In a pure-noise cell, a perfect expected-value (EV) prediction gives E[R2] = -n/(n-1) x 1/n, about -0.0118, so nNSE is about **-0.0058**. The cause: Var uses ddof=0, and the truth's own 86-year mean misses the expected value by sigma/sqrt(86). An EV emulator cannot avoid this floor; only information about **this realization** can.
- nNSE = R2/(2-R2) is convex and bounded below by -1. Cells with tiny truth variance (near-saturated, rare-event) swing between about +1 (exact) and about -1 (slightly off). Every valid cell carries the same weight within its region, however little its truth varies.

So a fair score above an honest EV ceiling needs one of three things:
- (a) The EV ceiling estimate is too low. A better EV is possible.
- (b) Some information about this one realization is predictable from the training data. That means internal variability or calendar-locked forcing shared with the training SSPs, which all branch from the same 2014 historical state and share forcings that are not in the provided files (solar, background volcanic, ozone timing).
- (c) Exact hits in low-variance cells and sparse region-index pairs, where each pair is worth 0.00145.

The ideas below are grouped by these routes.

## A. Information about the realization (route b)

**1. Shared-initial-state residual, estimated from the three training SSPs (p = 4 %)**
- Mechanism: all SSP runs branch from the same end-2014 hist state, so slow ocean modes (AMV, PDV, Southern Ocean) start in the same phase in all four scenarios. The cross-scenario mean of the per-cell, per-month residual (truth daily field minus the level-response fit), taken by calendar year, estimates the shared component plus noise/sqrt(3). Shrink it by the cross-scenario covariance: Cov(res_a, res_b) estimates the shared variance, and Var(res) the total. Low-pass it in time, then add it as a daily-field shift to every member. This differs from same-year templates, which inject whole years with all their noise and a level mismatch.
- Why it could be worth +0.002 or more: the measured "excess per-cell offset" of the temperature indices, worth about 0.005 on hold-outs, points to low-frequency internal variability. If a third of it is shared from the initial state, the gain is about +0.0015 to 0.003. It is also the only route that lifts the -0.0058 floor in noise cells, rain included.
- Cheapest test: on lite, fit the level response on all data. For each pair of training SSPs, correlate the per-cell annual (and 10-year low-pass) residuals of tasmax and tasmin by calendar year, separately for 2015-2030, 2031-2060 and 2061-2100. If the pairwise correlation beyond 2025 is clearly above that of a placebo (a pair with one series shifted by 20 years), the lever exists. Then run a LOSO test with the shift estimated from the two in-fold SSPs only.

**2. Decadal forecast from the late-hist state with a linear inverse model (p = 2 %)**
- Mechanism: the task statement allows autoregressive emulation (x_t depends on x_{t-1}...). Fit a LIM to the low-pass residual EOFs of hist and the SSPs, start it from the 2005-2014 residual state, and forecast the 2015-2045 residual. The three training SSPs are three verifications of the same forecast.
- Why it could be worth +0.002 or more: same pool as idea 1, but with a dynamical decay instead of an empirical mean. It is useful if the shared signal is too noisy to average from three runs.
- Cheapest test: only if idea 1 shows a shared signal. Check the LIM's forecast skill against each training SSP's 2015-2040 residual.

**3. Weather identical in early January 2015, and the ENSO state of 2015-2016 (p = 45 %)**
- Mechanism: for the first about 10 days all SSPs carry nearly the same weather, and ENSO and SST anomalies persist for 1-2 years. Use the three SSPs' own 2015-2016 days as members for those dates.
- Why it could be worth +0.002 or more: probably less than that (1-2 years of 86). The organizer ruling 765349 suggests a top team does this. Listed for completeness and as a sanity check of idea 1.
- Cheapest test: correlate the three training SSPs' daily tasmin for 1-31 January 2015 cell by cell.

**4. Shared forcings that are not provided (p = 2 %)**
- Mechanism: the CMIP6 SSP solar cycle and the background volcanic forcing are identical across SSPs and are not in the forcing files. Their GMST footprint (about 0.05 K, 11-year) shows up in the common residual of idea 1. It is listed separately because it is calendar-locked and does not decay, so it should be kept un-shrunk late in the century.
- Why it could be worth +0.002 or more: small on its own (+0.0003 to 0.001). It matters for how idea 1's estimator treats late years.
- Cheapest test: fit an 11-year harmonic to the cross-SSP mean GMST residual from 2015 to 2100.

**5. Re-estimate the EV ceiling with a cross-scenario oracle (p = 15 %)**
- Mechanism: the ceiling built from a 21-year running mean of one realization both adds noise and smooths away curvature. A better oracle is the EV fitted on the other two SSPs plus hist, and then the truth's own per-cell mean. If the corrected EV ceiling reaches about 0.125, the gap is model quality (route a), not realization information. That decides where the remaining effort goes.
- Why it could be worth +0.002 or more: no direct gain, but it decides between routes a, b and c.
- Cheapest test: a diagnostic on the cached hold-out truth.

**6. Score-optimal rather than MSE-optimal shrinkage (p = 4 %)**
- Mechanism: per cell, the score is f(1 - MSE/V). V (the truth variance) is random and correlated with the realized extremes, and f is convex. The amplitude of the trend that maximizes E[nNSE] is not the one that minimizes E[MSE]. Derive the optimum per index class analytically or by simulation from the training scenarios' noise, then apply it as an amplitude on the daily-field shift.
- Why it could be worth +0.002 or more: uncertain, probably +0.0005. It would justify a value other than amp = 0.9 from first principles.
- Cheapest test: simulate it with each training SSP's realized noise added around its own EV.

**7. Inventory of the test-forcings file (p = 35 %)**
- Mechanism: list every variable and attribute in the SSP2-4.5 forcing file. If anything beyond the prescribed forcings is present (a state field, an initial-condition attribute), ask the organizers before using it.
- Why it could be worth +0.002 or more: unknown, from zero to large. The check costs five minutes.
- Cheapest test: open the file and print its variables and attributes.

## B. Edges of the index code and the metric (route c)

**8. The melting-point pin at 273.15 K for FD and ID (p = 2 %)**
- Mechanism: over melting snow and ice (Greenland and Antarctic coasts, Arctic land during snowmelt), 2 m temperature is pinned within a few hundredths of 0 deg C for weeks. FD (tasmin < 273.15) and ID (tasmax < 273.15) flip on exactly those days. A mean-plus-spread map that shifts the whole distribution by +0.05 K moves pinned days across the threshold, while the truth stays pinned. The map should keep the pin fixed, for example as a quantile map anchored at 273.15 in cells with a spike there.
- Why it could be worth +0.002 or more: polar regions (GIC, NWN, NEN, RAR, EAN, WAN, and others) times two indices is about 10-14 region-index pairs. A gain of +0.1 on each is +0.0015 to 0.002.
- Cheapest test: a histogram of daily tasmin and tasmax within ±0.3 K of 273.15 in polar land cells (hist and SSPs). If there is a spike, compare FD and ID from the mapped members against the truth on a training scenario, in the cells that hold the spike.

**9. Quantization of the stored fields and float32 comparison at the thresholds (p = 3 %)**
- Mechanism: the packed stores hold temperatures in 0.005 K steps. With numpy 2, the comparison `float32 < 273.15` is made in float32. Values at the pin, or exactly on a step at 273.150, 293.150 or 298.150, can be counted differently than in the truth's raw float32 fields. This matters mostly together with idea 8.
- Why it could be worth +0.002 or more: only through pinned cells. Elsewhere about 1e-6.
- Cheapest test: for hist years, compute FD, ID, SU and TR from the store with an identity map and from the raw truth. The difference should be exactly zero.

**10. Saturated rain cells: CDD in deserts and ice sheets, CWD in always-wet cells (p = 4 %)**
- Mechanism: in interior Antarctica, Greenland and the hyper-arid deserts, pr stays below 1 mm/day all year, so CDD = 365 every year and 364 in 2100. Such a cell is scored only through 2100 and is worth +1 when exact and about -1 when a member makes one wet day. The `sat` cfg lists gsl, su, tr, fd and id, but not cdd or cwd. The same can hold for CWD = 365 in drizzle-dominated tropical cells.
- Why it could be worth +0.002 or more: EAN and WAN are 2 of 46 regions, and much of their valid CDD area may be saturated. Moving CDD in EAN, WAN, GIC, SAH and ARP from about 0 to about 0.8 is worth about +0.005.
- Cheapest test: on the hold-out truth, count the cells where CDD equals 365 in every non-2100 year, and read the current native hold-out nNSE in exactly those cells.

**11. R95p where the 95th-percentile threshold is zero (p = 3 %)**
- Mechanism: the threshold uses all days, wet or dry. In arid cells and dry seasons it is 0, so R95p counts every positive rain amount, which is close to the total precipitation on those days. There R95p behaves like a total-rain index with a real forced trend, not a tail index. It also depends on how the QDM rain path handles drizzle frequency.
- Why it could be worth +0.002 or more: several arid regions (SAH, ARP, WSAF, CAU, and others) where R95p is a trend index. A gain of +0.1 on 5 pairs is about +0.0007, more if the drizzle path is currently biased.
- Cheapest test: map the share of day-of-year values with threshold 0, and read the hold-out R95p score there.

**12. GSL in the southern hemisphere: the July 1 rule makes it bimodal (p = 7 %)**
- Mechanism: the end of the season must come after July 1. In cool SH cells, GSL is either about 180-200 (a cold spell in July) or 365 (no 6-day run below 5 deg C after July 1). The expected value depends on the probability of a 6-day cold run in July and August, which is very sensitive to the spread and persistence of tas near 5 deg C.
- Why it could be worth +0.002 or more: SSA, SWS, SAU, NZ, SES and the southern African highlands, about 6 pairs. A gain of +0.2 on each is about +0.0017.
- Cheapest test: on hold-out truth, look at the per-cell GSL distribution in SH regions. Compare the predicted and truth fraction of 365-day years.

**13. In-base inhomogeneity of the percentile indices (p = 3 %)**
- Mechanism: the WSDI, CSDI and R95p thresholds come from the same truth realization's 1961-1990. Exceedance rates inside the base period are biased compared with out-of-base years (Zhang et al. 2005, the reason ETCCDI bootstraps). Template years from 1961-1990 therefore carry an in-base bias into members, while every SSP2-4.5 year is out-of-base. The pool starts at 1961, so early target years may draw on these templates.
- Why it could be worth +0.002 or more: WSDI has the highest ceiling (0.61). An early-period bias in WSDI and CSDI across all regions is worth about +0.001 to 0.003.
- Cheapest test: in hist, compare WSDI and TX90p-type exceedance of 1961-1990 against 1991-2014 after removing the level dependence. Then a lite LOSO with 1961-1990 removed from the pool. This needs an exclusion option, since `hist_from` above 1961 raises.

**14. Calendar: one missing day in hist and one in 2100 (p = 4 %)**
- Mechanism: hist has 60,224 days, which is 165 x 365 - 1, so one hist year is 364 days long. 2100 is also 364 days. If a template year with a missing day is used for a non-2100 target, saturated counts drop by 1 in that member. If our 2100 drops a different date than the truth, near-saturated seasonal counts can differ.
- Why it could be worth +0.002 or more: small unless that template year is used often. Saturated cells are scored only through these one-day differences, so it is cheap insurance.
- Cheapest test: print which date is missing in hist and in 2100, and grep the member assembly for its use.

**15. Rx5day across year and series boundaries in member assembly (p = 4 %)**
- Mechanism: the official Rx5day is a rolling 5-day sum on the continuous series, so the windows ending on 1-4 January include late December of the previous year. If the fast engine computes year by year, or members join unrelated template years, the January windows can be NaN or come from the wrong years. SH-summer monsoon cells have their maximum in January.
- Why it could be worth +0.002 or more: probably below +0.0005. The fast engine was checked against the official code, but perhaps not on members joined from several templates.
- Cheapest test: compare Rx5day from the fast engine and the official code on a member stitched from different template years, January only.

**16. GSL is computed from tas (p = 20 %)**
- Mechanism: if "tas" is missing from the dataset passed to the official code, it silently uses (tasmax + tasmin)/2, which is not the model's tas. Check that our tas is emulated and present, and that its 5 deg C crossings match the truth.
- Why it could be worth +0.002 or more: zero if it is already right, large if not.
- Cheapest test: a single assert in the build log.

**17. WSDI near saturation in the tropics late in the century (p = 4 %)**
- Mechanism: in the tropics, small tasmax variance means that by about 2080 almost every day exceeds the 1961-1990 90th percentile, so WSDI approaches 365, and 364 in 2100. The `sat` cfg does not list WSDI. In cells that become saturated, exact values matter.
- Why it could be worth +0.002 or more: only if real saturation occurs within SSP2-4.5's warming. At 289.2 K, perhaps in parts of the Amazon and the Maritime Continent.
- Cheapest test: on the SSP3-7.0 and SSP5-8.5 truth, count the cells where WSDI is at least 360 in their last decades, and at the warming level SSP2-4.5 reaches.

## C. Forcings that differ by scenario and time but are not in the inputs

**18. Volcanic years in the hist pool and the driver fit (p = 8 %)**
- Mechanism: the hist years after Agung (1963-64), El Chichón (1982-83) and Pinatubo (1991-93) are colder than their forcing-implied level, and they carry volcanic circulation patterns (NH winter warming). The SSPs have no eruptions. If template levels come from the driver, these years bias members cold. If they come from realized GMST, they bias the patterns. Exclude them from the pool and down-weight them in the driver fit.
- Why it could be worth +0.002 or more: early target years (2015-2035) draw heavily on late-hist templates, and Pinatubo falls in that range. Perhaps +0.0005 to 0.0015, more if the driver fit is contaminated.
- Cheapest test: a lite LOSO with those 7 years removed from the pool.

**19. Ozone recovery as a calendar-time signal in the SH extratropics (p = 3 %)**
- Mechanism: ozone depletion (1970-2000) and recovery (2000-2060) drive the summer SAM trend, which cools the Antarctic interior and changes Patagonia and southern Australia. This follows calendar time and is the same across SSPs, not GMST. A level-only emulator mixes hist ozone-hole templates into the SSP2-4.5 recovery era. For SH extratropical regions, select templates only from post-2015 years, or add a calendar-time predictor learned across the SSPs.
- Why it could be worth +0.002 or more: about 8 SH regions times the temperature indices. A gain of +0.02 on each pair is about +0.001.
- Cheapest test: LOSO scores per region for the SH extratropical regions, with the pool restricted to post-2015 years compared with the current pool.

**20. Land-use footprints as scenario fixed effects (p = 3 %)**
- Mechanism: SSP3-7.0 deforests and SSP1-2.6 reforests. Land use is not in the forcings, but it changes local tasmax and the diurnal range in the Amazon, Central Africa and SE Asia. Estimate a per-cell scenario residual at matched level from the diurnal range. SSP2-4.5 sits between the scenarios, so give it the interpolated effect rather than whatever the template mix happens to carry.
- Why it could be worth +0.002 or more: NSA, SAM, CAF, SEA and others, about 5 regions for SU, TXx, WSDI and TR. Perhaps +0.001.
- Cheapest test: map the per-cell residual of tasmax - tasmin between SSP1-2.6 and SSP3-7.0 at matched level. Look for a coherent footprint over the deforestation regions.

**21. Local aerosol from the emission maps, not a global sulphur term (p = 20 %)**
- Mechanism: the five aerosol emission maps are spatial. Local smoothed SO2 and BC over South and East Asia drive local dimming of tasmax and TXx. SSP2-4.5 cleans up Asia earlier than SSP3-7.0. A per-cell second predictor based on local emissions differs from the closed global sulphur predictors.
- Why it could be worth +0.002 or more: SAS, EAS, SEA, ARP and others, about 4-6 regions.
- Cheapest test: per-cell correlation of the residual tasmax with smoothed local SO2 across scenarios, at matched level.

## D. Emulator structure (route a)

**22. Re-tune the damping and centring on an interior hold-out (p = 20 %)**
- Mechanism: leave-one-scenario-out removes an edge of the forcing space, so it rewards damping (amp = 0.9) and conservative centring. SSP2-4.5 is interior, and its path error is small (about 0.03 K). Choose amp, center and K on a pseudo-interior hold-out, for example SSP3-7.0 years whose levels lie inside the SSP1-2.6 / SSP5-8.5 envelope.
- Why it could be worth +0.002 or more: an under-damped or over-damped trend costs on every trend cell. Moving amp from 0.9 to 1.0 could be worth +0.001 to 0.003 if the damping now protects only against extrapolation.
- Cheapest test: a lite run with amp in {0.9, 0.95, 1.0} scored on the interior hold-out only.

**23. Per-cell structural residual shared across the LOSO hold-outs (p = 25 %)**
- Mechanism: if the per-cell 86-year offset of the temperature indices has the same sign in the SSP1-2.6, SSP3-7.0 and SSP5-8.5 hold-outs, it is structural (a property of the emulator), not noise. A daily-field per-cell, per-month shift learned from the LOSO residuals then transfers to SSP2-4.5.
- Why it could be worth +0.002 or more: the excess offset is worth about 0.005 on hold-outs. Whatever part of it is structural can be recovered.
- Cheapest test: correlate the per-cell offsets of the three native hold-outs with each other. Cached arrays exist.

**24. Template selection by regional warming level for the Arctic and sea-ice-adjacent land (p = 10 %)**
- Mechanism: winter TNn and FD on Arctic land follow the sea-ice state, which depends on the regional level and on history (hysteresis). In these regions, choose templates by the Arctic-mean level instead of the global level. Fit the winter spread piecewise, because variance collapses when sea ice leaves.
- Why it could be worth +0.002 or more: RAR, NEN, NWN, GIC, NES and others, about 6 regions for TNn, FD and ID.
- Cheapest test: LOSO per region on lite, with an Arctic-level selection for cells north of 60 N.

**25. Quantile mapping aimed at the index thresholds (p = 8 %)**
- Mechanism: count indices respond only to the quantile at which the threshold sits (0, 5, 20 and 25 deg C). Estimate the change at that quantile, per cell and month, from the training scenarios, and anchor the map there instead of using the mean and log spread.
- Why it could be worth +0.002 or more: SU, TR, FD, ID and GSL are 5 of the 15 indices. A gain of +0.005 each is about +0.0017. This differs from the closed "tails" work, because the threshold quantile is often central.
- Cheapest test: on lite, compare the mean-and-spread map with an anchored map in cells where the threshold lies between the 20th and 80th percentile.

**26. Hierarchical shrinkage of the per-cell response slopes (p = 12 %)**
- Mechanism: per-cell slopes against the level are noisy. Shrink each toward a regional or neighbouring mean in proportion to its estimated variance (James-Stein), on the daily-field shift.
- Why it could be worth +0.002 or more: noise in the slopes adds to the per-cell offset error everywhere.
- Cheapest test: compare the split-sample variance of the slopes with their spatial variance. A lite LOSO only if the noise share is above 20 %.

**27. Smooth the temperature map across month edges (p = 25 %)**
- Mechanism: per-month parameters jump on the 1st of each month, so days near a threshold at month edges get inconsistent shifts. Interpolate the parameters by day of year.
- Why it could be worth +0.002 or more: probably +0.0003. Listed because it is cheap.
- Cheapest test: a lite LOSO.

**28. Analog stratification by circulation regime from psl (p = 2 %)**
- Mechanism: the seven variables include psl. Compute annual SAM and NAO indices from psl per template year, and build each member set so that its circulation mix matches the forced expectation at the target (GHG-driven and ozone-driven SAM trend), instead of whatever the level-nearest years happen to give. This is balanced, antithetic-style sampling that removes circulation-driven offsets in the member mean.
- Why it could be worth +0.002 or more: regional temperature offsets in the extratropics come largely from circulation. Perhaps +0.0005 to 0.0015.
- Cheapest test: the correlation between the template-pool SAM and NAO means and the per-region offset of the member mean in LOSO.

**29. Triage of sparse region-index pairs (p = 25 %)**
- Mechanism: a region counts fully if it has at least one valid cell. For FD in tropical regions (Andes or Ethiopian highland cells only), SU in Arctic regions and TR in cool regions, a handful of marginal cells decides a whole 0.00145 pair. Sort the native hold-out pairs by (number of valid cells, score) and fix the worst with the right physics (rare-event rate, pin, elevation).
- Why it could be worth +0.002 or more: if 10-20 pairs sit near -0.3 and could be brought to about 0, the gain is +0.004 to 0.009.
- Cheapest test: the table from the cached hold-out arrays, ideally at full stride (not every 3rd cell, because sparse pairs need every cell).

**30. Expected value conditional on validity in rare-event cells (p = 6 %)**
- Mechanism: a cell is scored only if the truth varies. Given that it does, the realized mean is at least 1/86 of a single event, which is above the unconditional EV when the event rate is small. The best constant is E[mean | valid], not lambda. On the daily fields this means a slightly higher event rate in cells whose expected rate is very low.
- Why it could be worth +0.002 or more: only through sparse pairs (idea 29). The Architecture section says zero-side rare cells are closed, so listed only for completeness.
- Cheapest test: simulate it with each cell's Poisson rate from the training scenarios.

## Top 6, with reasons

1. **Idea 1, shared-initial-state residual.** It is the only fair mechanism that can lift the score above an EV ceiling, so it is the most likely explanation of a fair 0.125. It also fits the measured "excess offset" (low-frequency, not white). The test is a pure diagnostic on training data, and it is cheap and decisive. It differs from the closed same-year templates because it extracts only the shared, shrunk, low-pass part.
2. **Idea 10, saturated rain cells (CDD = 365 in ice sheets and deserts).** The `sat` cfg visibly omits CDD and CWD, and Antarctica is 2 of 46 regions. A full point per exact pair makes this the largest gain per hour if those cells exist. It needs one counting pass on cached truth.
3. **Idea 8 together with idea 9, the melting-point pin and quantization at 273.15 K.** It is physically certain that 2 m temperature is pinned over melting surfaces, and a mean-and-spread map cannot keep the pin. It affects FD and ID in about 10 polar pairs. The histogram test takes minutes.
4. **Idea 29, triage of sparse region-index pairs.** It shows where the 0.00145 chunks are lost, and its output steers ideas 8, 10, 12 and 17. Run it at full stride, because sparse pairs are exactly what stride 3 undersamples.
5. **Idea 13, in-base inhomogeneity of 1961-1990 templates.** It is ETCCDI-specific and almost certainly not considered by other teams. It acts on WSDI, the highest-ceiling index, in the early years, and the in-base bias is a documented effect with a known direction.
6. **Idea 22, interior re-tune of amp and center.** The damping was chosen on edge hold-outs, which reward damping by construction. With a 0.03 K path error the interior target probably wants less damping. It is one lite sweep, and its reason (the interior hold-out) is defensible at the finalist check (rule N3).

Runners-up: idea 18 (volcanic years in the pool), idea 23 (structural offset shared across hold-outs, a cheap correlation on cached arrays) and idea 12 (GSL July 1 bimodality in the SH).
