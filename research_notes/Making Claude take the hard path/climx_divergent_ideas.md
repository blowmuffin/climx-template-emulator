# ClimX: divergent ideas from an independent generator (2026-12-11)

Written 2026-12-11 08:33 IST (`date`) by a read-only agent. Inputs read: `docs/PROBLEM.md`, `RULES.md`, `docs/COMMUNITY.md` sections 1, 3 and 8, `IDEAS.md`, the "Architecture" section of `CLAUDE.md`. To check facts I also read `external/ClimX/rnNSE.py` (mask), `external/ClimX/src/indices_xclim.py` (CDD, SDII), `src/core.py` (header, `apply`, `sat_edit`), `kernels/store_body.py` (encoding) and `research/saturated_cells.py`. I did not read HANDOFF, plans/, reports/ or LESSONS. I ran nothing and changed no other file.

---

## 1. The consensus (banned as answers, small tweaks included)

What nearly every team on the 0.100-0.111 plateau does:
1. Daily fields built from **whole template years** of the training runs, picked by how close their GMST or warming level is to the target year's.
2. A **global warming-level driver with memory** (box model or impulse response) fed by the GHG and aerosol forcings, often with an SO2 term.
3. A **per-cell, per-month linear response** of the temperature mean (and often of the log daily spread) to that level, fitted at full resolution and interpolated to days.
4. **Quantile-delta mapping or scaling of rain** by level.
5. A **large unweighted mean** of members (K 128-256), with a separate K for rain.
6. **Same-year templates** in the first years after 2015 (shared branch state).
7. **Full-resolution native fits**, smoothing of the fitted parameters, draws per latitude band or per cell.

Already in `IDEAS.md`, so also banned: A1 slow predictor, A2 sulphur regression, A4h warm/cold-half spread, A5 2-D template selection, A6 fixed-share mixture, A7 per-band selection, A8/A16/A17/A22/A24 rain pool and mapping variants, A9/A10 rebuilds, A11/A12/A18/A19/A23 centring variants, A13 trained response network, A14/A15 saturated cells for GSL/SU/TR/FD/ID, A20 smoothing of rain quantile slopes, A21 shared ocean memory, A25 month recombination, and everything in block C (quadratic response, land-mean level, slope smoothing, asymmetric spread, distance weights, linear driver, hist weight, hist pool from 1850, copying January 2015, common calendar-year signal, block hold-outs, per-variable strengths).

## 2. Attacking the assumptions

| # | Belief | How it could be false | What that would allow |
|---|---|---|---|
| 1 | The public board is the final ranking | Only if the organizer's re-run of the official index code on our daily fields differs from what `fastidx` gave (rule 748292: "finalists are recomputed with the official one") | Nothing for the score. It is a reproducibility risk: an official-code check on a sample of cells of the final file is worth an hour (section 4, item 22) |
| 2 | Hold-out gains carry to the board one for one | Gains from **exactness** (cells whose truth is flat apart from the 364-day 2100) depend on which cells are flat in *that* realization and scenario: a dry or saturated cell in SSP1-2.6 need not be one in SSP2-4.5 | Size such gains per class of cell, not per scenario; expect them to transfer only in sign |
| 3 | 0.1 K of path error costs about 0.004 | Probably true. The cost could be concentrated in a few threshold indices and regions | Nothing new |
| 4 | The board's optimum lies 0-0.12 K below our path; this cannot be used | True under N3. The only legal source of information about the path is a *different physical route from the training data alone* | A path cross-check that does not use the board (idea 5) |
| 5 | Leave-one-scenario-out is the right validation | Every hold-out removes an edge of forcing space; SSP2-4.5 is interior. LOSO therefore **overstates** errors from extrapolating the response and **understates** effects that depend on pool density or on the classes of cells the truth contains | Diagnostics by class of cell (dry, saturated, icy, sparse-valid regions) on the hold-out arrays we already have |
| 6 | The emulator is at the expected-value ceiling | The ceiling is an *expected-value* ceiling. The metric is a per-cell **bounded ratio**, so a cell whose truth is flat except for the 364-day 2100 is worth a full **+1** when exact and about -0.8 when slightly off. `research/ceiling.py`'s oracle (a 21-year running mean) cannot produce the 2100 drop, so it scores those cells at about 0: **the oracle understates the reachable score**. This is one fair way 0.1246 could exist | The whole "exactness" family: idea 1 (CDD, the one saturating index A14 never examined) and idea 3 (audit of the build) |
| 7 | Teams at 0.105-0.108 with few uploads use blends | Some may instead have the exactness cells right | Nothing we can test |
| 8 | Much of a top team's margin is selection | Probably true | Nothing |
| 9 | Rain indices cannot contribute (about -0.006 each) | **False for CDD in hyper-arid and polar cells.** Where the truth never has a day of 1 mm or more, CDD is 365 every year and 364 in 2100: the cell is valid (variance 0.0115 > 1e-6) and worth +1 when exact. `research/saturated_cells.py` loops over indices (8, 2, 3, 4, 5) only, so CDD (10) was never looked at, and `sat_edit` covers temperatures only | Idea 1 |
| 10 | The excess per-cell offset is internal variability | Where the response is physically non-linear in a known way: a surface pinned near 0 °C over melting snow or ice (ID, FD, TXx), tasmax limited by soil moisture (SU), tasmin limited by humidity (TR). A linear mean-plus-spread shift moves a pinned mode across the threshold, which **exaggerates the trend**, and the score punishes an exaggerated trend most | Idea 4 (diagnostic first) |
| claim | "A perfect emulator of this kind reaches about 0.107; the rest is truth noise" | (a) Exactness cells: see row 6. (b) **Equal region weights with index-specific validity**: in a region where only a handful of cells are valid for an index (FD in tropical regions, GSL in the southern hemisphere, CSDI late), each cell carries a large share of 1/46 of that index, and a biased rare tail there can push the region to about -0.8. That is not truth noise; it is a fixable error concentrated in few cells | Ideas 2 and 3 |

A21's test (index-level residual correlation on lite) is weak for a multi-decadal ocean state. A monthly-mean tas correlation over ocean cells across 2015-2035 between the training SSPs would be far more sensitive. It is a tweak of A21, so I list it only here, not as an idea.

## 3. Verbalized sampling: 20 candidates

p = my estimate of the probability that a typical strong team or LLM agent would also come up with the idea.

| # | Idea | p |
|---|---|---|
| 1 | **CDD exactness in dry cells.** Where the emulator predicts a small mean CDD dip below the year length (hyper-arid SAH/ARP, Antarctic plateau EAN/WAN, Greenland interior), cap daily pr below 1 mm/day in every member, so the cell is predicted 365 and 364 in 2100. This is A14's rule applied to the one count index that saturates at the year length and was never examined | 3 % |
| 2 | **Leverage audit by (region, index).** Score every pair on the saved native hold-out arrays, find pairs with few valid cells or a few cells carrying most of the negative mass (FD and ID in tropical highlands, southern-hemisphere GSL under xclim's northern-hemisphere rule, CSDI late), then fix the cause on the daily fields | 10 % |
| 3 | **Exactness audit of the build file.** For SU, TR, FD, ID, GSL and CDD, check that every cell that is flat at 365 has exactly 364.0 in 2100, and count near-misses (values within 0.05 of saturation but not exact) | 15 % |
| 4 | **0 °C pinning.** Over melting snow and ice, tasmax piles up near 0 °C. Preserve that pinned mode when shifting templates (ID, FD, TXx in GIC, EAN, WAN, NEN, RAR and snow margins). Diagnostic first | 5 % |
| 5 | **Driver from linear response by forcing mixture.** Fit affine weights so that SSP2-4.5's forcing ≈ Σ α_i × forcing of training SSP i (all GHG and aerosol series, identical before 2015). By linear response theory, the forced GMST of SSP2-4.5 ≈ Σ α_i × smoothed realized GMST of the training runs. No box model is needed: a cross-check of the path from training data alone | 8 % |
| 6 | **Pool without in-base years 1961-1990.** These years defined the truth's percentile thresholds, so as templates they under-exceed compared with an independent realization (the Zhang 2005 in-base effect on WSDI, CSDI, R95p). Existing option `histfrom=1991` | 3 % |
| 7 | **Volcanic years detected from driver residuals** (runs of years well below fit in hist), left out of the pool and of the response fit. SSP runs have no eruptions | 8 % |
| 8 | **Level-balanced (antithetic) picks.** Choose the K templates so that mean(L_template - L_target) = 0, which cancels first-order slope errors of the per-cell response in the mean | 10 % |
| 9 | **Picks stratified by run segment**, so the K members do not cluster in one decade of one run (higher moments of the pool's state, beyond what mean centring removes) | 12 % |
| 10 | **Metric-optimal target.** Under E[SSE/SST], the per-year optimum for right-skewed indices is a 1/SST-weighted mean, below the plain mean; push it into the daily fields | 5 % |
| 11 | **Empirical-Bayes shrinkage per cell** of the rain response by its own signal-to-noise ratio | 15 % |
| 12 | **Bilateral smoothing of response fields**, weighting neighbours by similar 1961-1990 climatology or by ETOPO elevation (allowed since ruling 766102) | 10 % |
| 13 | **Spread estimated around the interpolated seasonal curve**, not around the monthly mean (the within-month ramp dilutes the fitted log-spread slope in shoulder months) | 5 % |
| 14 | **Leave-year-out emulation of hist 1961-1990**, to calibrate the exceedance base rates of WSDI, CSDI and R95p | 5 % |
| 15 | **Separate templates per temperature variable.** No index uses two variables, so tasmax and tasmin need not share a template | 5 % |
| 16 | **Hyperparameters per region** (amp, centring) chosen on the hold-outs | 20 % |
| 17 | **Calibrating the rare tail at the 0 side** (tropical frost, late CSDI) from hold-out calibration curves | 5 % |
| 18 | **Southern-hemisphere GSL timing.** Under xclim's northern-hemisphere rule, GSL in the southern hemisphere ≈ the date of the first 6-day cold run after 1 July: a small-variance series that needs precision | 3 % |
| 19 | **Humidity-conditioned tasmin response** (huss as second predictor for TR) | 5 % |
| 20 | **Index-code equivalence check**: official `indices_xclim.py` against `fastidx` on a random 1 % of cells of the final daily fields | 20 % |

## 4. Honest filter

Rules quoted: N1 "The only operation allowed on computed indices is the unweighted mean across realizations of the same emulator"; N1b "No model that outputs annual index maps, even as one component"; N3 "No fitting to the leaderboard"; N2 only ClimX data (the FAQ ruling 766102 allows public static elevation such as ETOPO). Score units below are board-score units (mean over 15 indices).

**1. CDD exactness in dry cells.**
- *Rules:* a daily-field edit applied to every member, with indices from the official code. It has the same legal character as A14, which the user approved on 12-10 ("Yes, build and test"). Same caveat as A14: in purpose it replaces the mean by the typical value. The user should confirm that the approval covers rain too.
- *Mechanism:* truth CDD is 365 in every year and 364 in 2100 wherever no day reaches 1 mm. Such a cell is valid only through 2100. Exact gives +1. A mean dip of 0.3 day gives R² ≈ 1 - 86·0.09/0.99 ≈ -6.8, so nNSE ≈ -0.77. With K_pr = 200 members drawn partly from warmer, wetter templates and mapped up by qdm, one wet day in any member breaks it, so today's predictions there are likely slightly off.
- *Size:* gain ≈ Σ_regions (cos-weighted share of saturated valid cells) × (1 - current) / (46 × 15). Example: shares of 0.4 in EAN, 0.2 in SAH, 0.15 in ARP and 0.1 in GIC, current -0.5: about +0.0018. It is 0 if NorESM2-MM puts a day of 1 mm or more somewhere in nearly every year (possible: model drizzle, more Antarctic snowfall with warming).
- *Side effects in edited cells:* CWD, R10mm and SDII are 0 there; SDII is defined as 0 when there are no wet days (`indices_xclim.py` line 537), so the file stays finite. Rx5day and R95p shrink slightly, toward a drizzle-only truth.
- *Cheapest kill:* minutes on the saved native arrays (below). Feasible in 4 days: Opus option, then 2 GPU hold-outs, then a build.

**2. Leverage audit by (region, index).**
- *Rules:* a diagnostic; any fix goes on daily fields.
- *Mechanism:* equal region weights plus validity per index means a few cells can sink a region-index pair. Examples are FD in tropical highlands and southern-hemisphere GSL, where the series has small variance under the northern-hemisphere rule.
- *Size:* unknown. Upper bound = the sum of negative pair scores lifted to 0, divided by (46 × 15). A single pair at -0.5 is worth 0.0007.
- *Cheapest kill:* minutes on `cache/v16a`, `cache/v16b` (pred and truth, stride 3) with the region codes from `rnNSE._MASK_RLE` in land order.
- *Weak point:* the audit finds symptoms, and the fix may not fit in 4 days.

**3. Exactness audit of the build.**
- *Mechanism:* a 2100 handled one day off, or near-misses at 364.98, cost about 1.8 per cell.
- *Size:* probably 0, because A14 passed. Very cheap insurance: read one parquet.

**4. 0 °C pinning.**
- *Rules:* daily-field mapping, so fine.
- *Mechanism:* a linear shift moves the melt-pinned mode across 0 °C, so ID and FD fall too fast. A trend exaggeration is the expensive error.
- *Size:* +0.0005-0.0015 if real; GIC, EAN, WAN, NEN and RAR are 5 of 46 regions.
- *P(real):* 0.15. The amp = 0.9 shrink may already hide part of it.
- *Kill:* a trend-error diagnostic on the saved arrays.
- *Cost of the fix:* new mapping code, at the edge of 4 days.

**5. Driver from the forcing mixture.**
- *Rules:* fine as a diagnostic. Under `RULES.md` the path is **closed for uploads** unless a variant passes the common gate and the user says yes. This variant cannot be scored on exterior hold-outs (SSP3-7.0's aerosols lie outside the hull of the other two), so it can only inform.
- *Value:* if it agrees with our path within 0.02 K, the path is confirmed (most likely). If it disagrees, the user has evidence from training data alone, worth up to 0.004 per 0.1 K, to weigh.
- *Risks:* a negative α amplifies internal variability; the realized GMST series must be smoothed.
- *Cost:* under an hour at the driver level.

**6. In-base years out (`histfrom=1991`).**
- *Mechanism:* real but small. Only early target years draw 1961-1990 templates (a guess of 10-20 % of members for 2015-2030), and the in-base deficit is about 0.5-1 point of exceedance.
- *Size:* about 0.0001, which is below the noise.
- *Cost:* 5 min lite, no code. Weak; run it only because it costs nothing.

**7. Volcanic years.**
- *Pool side:* about 2-3 % of early members, half of the anomaly already removed by centring: about 0.004 K. Negligible.
- *Driver side:* A3 showed that hist weight moves the path by only 0.007 K.
- *Verdict:* **weak; drop.**

**8. Level-balanced picks.** Nearest picks are already nearly balanced inside the pool's range: mean ΔL about 0.05 K × a slope error of 10-20 % gives about 0.01 K. **Weak.**

**9. Picks stratified by run segment.** Centring 0.5 → 1.0 was flat, so the pool's state is no longer the binding error. **Weak.**

**10. Metric-optimal target.** **Rejected.**
- In spirit it is an index-level bias injected through the fields, a far weaker case than A14's degenerate limit.
- For symmetric noise the optimum equals the mean, and the gain for skewed rain indices is second order.

**11. Empirical-Bayes shrinkage of rain.** A tweak of qdm strength and A20. Natively uncertain, +0.0003 at most. **Weak.**

**12. Bilateral smoothing of response fields.** A tweak of A20 and of the closed slope smoothing. The temperature slopes are well determined, so it helps only rain. ETOPO needs a download by the user. **Weak.**

**13. Spread around the interpolated curve.**
- `core.apply` already uses the interpolated mu_i for anomalies.
- Only the *estimate* of log-spread may be diluted. A4h (season split) was flat.
- **Weak; a code check only.**

**14. Hist emulation for calibration.** The hold-outs already measure this out of base. **Drop.**

**15. Separate templates per temperature variable.** The expected value is unchanged and K is flat. **Zero; drop.**

**16. Hyperparameters per region.** About 46 × 2 parameters on 2-3 hold-outs overfits, and the selection would come close to fitting noise. **Rejected.**

**17 and 18.** Folded into 2: they are what the audit should look for.

**19. Humidity-conditioned tasmin.** A second predictor; the placebo sd (0.005 on SSP5-8.5) makes such gains unprovable. **Weak.**

**20. Index-code equivalence check.** No score gain. It protects the finalist check. **Do it with the final build, not now.**

## 5. Ranking: (expected gain × P(real)) / cost

| rank | idea | E[gain] if real | P(real) | cost | contrarian? |
|---|---|---|---|---|---|
| 1 | 1 CDD exactness in dry cells | +0.001-0.002 | 0.35 | minutes to kill; about 1 day to the build | yes (3 %) |
| 2 | 3 Exactness audit of the build | +0.001+ if anything is off | 0.05 | 10 min | partly |
| 3 | 2 Leverage audit by (region, index) | +0.0005-0.002 | 0.25 | 30 min to kill; fix uncertain | yes (10 %) |
| 4 | 4 0 °C pinning | +0.0005-0.0015 | 0.15 | 30 min to kill; fix 1-2 days | yes (5 %) |
| 5 | 5 Forcing-mixture driver (information only) | up to 0.004, not uploadable without gate + yes | 0.15 that it disagrees materially | 1 h | yes (8 %) |
| 6 | 6 `histfrom=1991` | about 0.0001 | 0.3 | 5 min | yes, but weak |

The rest are weak or rejected, as argued above. In plain words: only idea 1 has a believable path to a gain the size of A14's within the deadline. Ideas 2-4 are cheap diagnostics that could reveal a second such pocket. Nothing here touches the expected-value core, which I agree is near its limit. The remaining headroom I can see is **exactness and leverage in the metric**, not better physics.

## 6. Top 5: exact first test and kill criterion

**1. CDD exactness in dry cells.**
- *Test (minutes):* copy `research/saturated_cells.py` part 1 and change the index loop to `(10,)` (CDD), with `ref` = 365 and 364 in 2100. Run it on the newest saved native hold-out arrays: `cache/v16a/loso_ssp370_{pred,truth}.npy` and `cache/v16b/loso_ssp126_*`. Check in the `.log` which variant the saved pred belongs to; `cache/v12a/b` are the fallback, without qdm. Also print the count of valid cells whose truth equals the flat series exactly, and their AR6 region codes (`rnNSE._MASK_RLE` in land order, stride 3).
- *Kill:* the summed per-index CDD gain from "flat where better", by predicted-dip band, is below +0.003 on **either** hold-out (= +0.0002 in score), **or** fewer than 0.5 % of valid CDD cells are exactly flat in the truth.
- *If it passes:* write a gate in `IDEAS.md` before any run. Then an Opus option `sat` key `cdd` (cap pr at 0.99 mm/day on every day of flagged cells, flag from the emulator's own predicted dip, the limit chosen on the hold-outs as A14 did), lite bit-identity when off, two GPU hold-outs, and the common gate with "only the six rain indices may change".
- *Ask first:* whether the user's A14 approval covers rain.

**2. Exactness audit of the build (`native_K128_v11kp`).**
- *Test (10 min):* load the parquet. For SU, TR, FD, ID, GSL and CDD over the land cells, count (a) cells with 2015-2099 values all exactly 365.0, and among them those whose 2100 value is not exactly 364.0; (b) cells whose 2015-2099 minimum is above 364.9 but which are not all exactly 365 (near-misses).
- *Kill:* (a) has no exceptions, and (b) is below 0.2 % of land cells for every index.

**3. Leverage audit by (region, index).**
- *Test (30 min):* on `cache/v16a` and `cache/v16b`, compute the nNSE of every valid cell, then the cos-weighted score of each (region, index) pair. Print the pairs below -0.1 on **both** hold-outs with their valid-cell count, and the share of the pair's negative mass carried by its worst 10 % of cells.
- *Kill:* fewer than 3 pairs are below -0.1 on both hold-outs, **or** lifting all of them to 0 is worth less than +0.001 in score, **or** the worst cells share no class (highland, polar, SH-GSL, dry) that a daily-field rule could address.

**4. 0 °C pinning.**
- *Test (30 min):* same arrays, indices ID (5), FD (4) and TXx (0). For cells in GIC, EAN, WAN, NEN and RAR, and for cells whose truth ID mean lies between 30 and 330 days, compute the per-cell OLS slope of (pred - truth) over the 86 years.
- *Kill:* the area-weighted mean slope error of ID is not negative (prediction falling faster than truth) at more than 2 standard errors on **both** hold-outs, or it has opposite signs on the two.
- *If it survives:* this becomes a plan for a pinning-preserving mapping, probably too late for this deadline. Do not start the code unless the effect exceeds 0.001 in implied score.

**5. Forcing-mixture driver cross-check.**
- *Test (1 h, driver level only, uses nothing from the board):* least-squares affine weights α (Σα = 1) such that Σ α_i·F_i(t) matches SSP2-4.5's forcing series over 2015-2100 (ERF of CO2, CH4, N2O and CFCs as our driver computes them, plus the global aerosol series). Report the relative misfit. Then GMST_mix(t) = Σ α_i·(21-year smoothed realized GMST of run i), compared with our driver's SSP2-4.5 path.
- *Kill (and stop):* the forcing misfit exceeds 5 % of the SSP2-4.5 ERF change (uninformative), **or** |GMST_mix - our path| stays within 0.02 K in every 10-year mean (path confirmed).
- *Otherwise:* write the sign and size in `IDEAS.md` and bring it to the user as information. Per `RULES.md`, the path stays closed for uploads unless a variant passes the common gate and the user says yes. **Never** combine this with the board's hint about the path.
