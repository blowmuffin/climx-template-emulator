# P2: first-principles proposer (workflow 12-14, written 12-14 IST)

Lens: start from the metric, the 15 index definitions and PROBLEM.md, derive what an optimal expected-value (EV) emulator for SSP2-4.5 must do, then compare with the backlog (IDEAS.md, FACTS.md, divergence passes 2-13).

## 1. The optimal EV emulator, from scratch
- Score per cell: R2 = 1 - MSE/Var_t(truth), nNSE = R2/(2-R2). Truth = one realization, so MSE = (our per-cell bias + trend error)^2 + truth noise. The noise is unrecoverable. The best deterministic answer is E[index_t | forcing up to t], which is 0 at the per-cell temporal mean.
- nNSE is convex in R2 (f'' = 4/(2-R2)^3 > 0), so spread of R2 across cells is mildly rewarded. You can only act on that by moving away from the EV per cell, which in practice means index-level post-processing (N1). Pass 7b put the ideal non-EV gain at about +0.0015. Not a lever.
- What an EV emulator needs, in order of score weight:
  1. The forced warming path. 0.1 K costs about 0.004 per hold-out. The driver error budget is about 0.03 K rms (pass 10a).
  2. The per-cell 86-year mean of each index: the climatology, plus a mapping that does not drag the pool's own state into the output (centring).
  3. The per-cell forced trend of the daily distribution near each threshold: mean and spread linear in level, rain quantiles.
  4. Enough members that the sampling noise is under about 1/K of the cell variance.
  5. Exactness in saturated and calendar cells (the 2100 year has 364 days).
- Information about this one realization can only come from the branch state the four SSPs share in 2014, and from calendar-locked forcing that the files do not carry (solar, background volcanic, ozone).
- The emulator already does all five items. Every structural deviation I can derive is closed with a number:
  - second predictors (sulphur, slow warming, ozone): A1, A2, A5, A38
  - response shape (quadratic, tail quantiles): A13, pass 8b
  - label choice (tlevel, forced-only label): A36, pass 2
  - shared branch state: A21 (lite correlation 0.25 in 2015, about 0 from 2016)
  - pool state: A11, A18, A19, A23, A26, A31-A34
  - path: A30, A38, pass 10a
  - saturated cells: A14, A15

## 2. Ideas that survived the novelty filter (none survived the kill test)

### Idea 1: endogenous template label in the response fit (errors-in-variables), killed by a number
- **Mechanism:** a template's level label is the forced fit plus a 5-year running mean of the run's own GMST residual (`Driver.template_level`). Local internal anomalies co-vary with that residual, so the per-cell OLS slope is biased by about (beta_internal - beta_forced) * var(residual)/var(level). Unmodelled volcanic episodes in the hist years make this worse. Possible fixes: fit the response on the forced-only level and keep the residual label only for picking, or use a Deming fit.
- **Novelty:** no backlog row uses errors-in-variables or regression dilution. tlevel 1/3/7 changed the label for both fit and picks together, not the fit alone.
- **Measured (scratchpad `eiv.py`, `Driver.fit(SSPS)`, pool 1961-2100, 312 years):**
  - sd of the level: 1.008 K
  - sd of the label residual: 0.104 K
  - variance ratio: 0.0106
- **What that bounds:** the slope bias is at most about 1 % times (beta_int - beta_forced). At the build's template distance (0.34-0.41 K), that is at most about 0.004 K of mapped shift per cell. A 0.03 K path error is worth about 0.0004 on the board, so this is below 1e-4.
- **Verdict:** killed. Not worth a lite run.

### Idea 2: integrate the members over the uncertainty of the warming path
- **Mechanism:** draw each member's target level from N(L_t, sigma_path) with sigma_path = 0.03 K (pass 10a), so the member mean is E over the path posterior. This is legal: one emulator with a random input, unweighted mean.
- **Kill by arithmetic:** the Jensen gain is about 0.5 * (second derivative of the index in L) * sigma^2. For a count index near a threshold, the curvature in L is at most of order (dE/dL)/(1 K), so the gain is about 1e-3 of the trend term times 0.0009 K^2, which is far below 1e-5. It also does not move the bias, which is what the board measures. "Level jitter" is also in pass 2.
- **Verdict:** killed.

### Idea 3: exploit nNSE convexity across cells
- **Mechanism:** f is convex in R2, so a region score gains from dispersion across cells at equal mean R2.
- **Rule check:** any per-cell choice that trades EV for dispersion is index-level post-processing (N1) or an index-level model (N1b). It cannot be done on daily fields without a per-cell, per-index target.
- **Verdict:** rejected on rules. Pass 7b bound: +0.0015 ideal, about 0 in practice.

## 3. Cost note, not an idea
- If A48 mixes 160 + 160 members, then averaging the index maps of the two existing files (v14k K=160 with the 1961 pool, v18h1850 K=160 with the 1850 pool) is numerically the same mixture-emulator member mean, with no GPU.
- Procedurally that is blending index maps, which RULES N1 names as forbidden. The ruling-757704 mixture must therefore be built in one notebook, as A48 does. If A48's notebook stalls in the queue, check with the user whether the in-notebook route is required. Do not average the files on our own.

## 4. Verdict (blunt)
- From first principles I find nothing worth a GPU hour before 03:00 IST 12-15.
- The EV emulator already contains every component the metric rewards.
- What is left between us (0.10524) and our own ceiling estimate (0.114-0.116) is a diffuse per-cell 86-year offset. On the hold-outs that offset is edge extrapolation plus truth noise (pass 7a). Neither is reachable with training data in 19 hours.
- KAIST 0.1246 and SajayR 0.117 sit above that ceiling. A fair EV emulator does not explain them, so chasing them with a new mechanism today is negative expected value.
- Best use of the remaining time:
  1. Let A48 and A49 finish.
  2. Apply the written last-slot rule.
  3. Upload exactly one gate-passed file in the UTC 12-15 slot.
  4. Keep v14k as a final.
- The expected board gain of either candidate is 0 to +0.0005, inside the board's 0.001-0.002 spread between equally valid variants.
