# ClimX: divergence pass 3 (independent, read-only idea generator), 2026-12-11

Started 18:24 IST (`date`). Inputs: `docs/PROBLEM.md` (all), `RULES.md`, `docs/COMMUNITY.md` sections 1, 3 and 8, `IDEAS.md` (A, B, C), `CLAUDE.md` "Architecture". The two earlier passes were read only for the ban list. Code read to check claims: `src/core.py` (`Response.fit`, `fit_extra`, the centring helpers, `apply`) and `external/ClimX/rnNSE.py` (the scoring loop). I did not read HANDOFF, EXPERIMENTS, LESSONS, plans/ or reports/, so a few ideas may already have been run; each one says how to check. I ran nothing.

Units: score is board-score units (the mean over 15 indices). "p" is my estimate that a typical strong team or AI agent would also propose the idea.

---

## 1. Consensus and ban list

**The plateau recipe (0.100-0.111), banned as an answer:**
1. Whole template years from the training runs, picked by closeness of GMST or warming level.
2. A box or impulse-response driver of the warming level, built from GHG and aerosol forcing, sometimes with an SO2 term.
3. A per-cell, per-month linear response of the temperature mean and log daily spread to the level, applied as a delta on the template (`core.py` `apply`: x_target = x_template + amp·(mu(Py) - mu(Pi)), with the spread scaled).
4. Quantile-delta mapping of rain by level.
5. A large unweighted mean over members, with a separate K for rain.
6. Same-year templates for the first years.
7. Tweaks of member count, smoothing, per-band draws, and centring strength.

**Also banned (small variants included):**
- **`IDEAS.md` A rows:** A1-A29.
- **`IDEAS.md` B rows:** B1-B6.
- **`IDEAS.md` C rows:** every row.
- **Pass 1 ideas:**
  - CDD exactness; leverage audit by (region, index); exactness audit of the build
  - 0 °C pinning; forcing-mixture driver; `histfrom=1991`; volcanic years out
  - level-balanced (antithetic) picks; picks stratified by run segment
  - 1/SST-weighted target; EB shrinkage of rain; bilateral smoothing
  - spread around the interpolated curve; leave-year-out base rates; separate templates per temperature variable
  - per-region hyperparameters; rare-tail calibration; SH GSL timing; humidity-conditioned tasmin; index-code equivalence check
- **Pass 2 ideas:**
  - cross-scenario offsets (closed: anti-correlated); sea cells as a class (closed); two-band spread (closed); interannual-band spread
  - index-aware rain knots; ozone/CFC predictor; land-use signature; CO2 physiology; composition-weighted fit
  - per-cell trend error → amp; freezing-point floor; sharper seasonal response; spatial-donor rain (A29, closed)
  - level jitter; template label; temperature QDM; exceedance-calibrated mapping; validity-conditioned target
  - time-shifted templates; residual-perturbation members

---

## 2. Attacking the register and the ceiling claim

### 2.1 Three facts that bound every idea in this family

**(a) The mapping distance is tiny.** The build picks templates at a mean level distance of 0.30 K (A28). Any error in the *shape* of the mapping (spread, quantiles, seasonal timing, persistence, pinning) enters as shape-slope × 0.3 K. That is why every shape idea has closed at +0.0002. The emulator's expected value is therefore close to E[index | level, the scenario mix of the pool]. Only three kinds of systematic error remain:
- the path (about 0.004 per 0.1 K, row 3);
- scenario dependence at a fixed level (aerosol, land use, transient versus stabilised), which LOSO cannot separate from placebo noise (row 5, B1);
- the pool's own noise (sampling, plus the pool state that centring halves).

**(b) Centring is already first-order antithetic.** After centring at c = 1, the members' monthly anomalies sum to zero, so the linear term of every index in those anomalies cancels. A11 (0.5 → 1.0 flat natively) therefore says the first-order sampling term is already spent. What is left of the variance-reduction family is second order and below it.

**(c) The "oracle ceiling" is not a ceiling.**
- PROBLEM.md section 3 gives the lite SSP3-7.0 oracle (21-year running mean of the truth) as 0.217.
- Our lite CV on that hold-out is **0.244** (CLAUDE.md reference).
- The emulator beats the "ceiling" because a 21-year running mean keeps noise/21 of variance.
- So every statement of the form "the LB top is near the ceiling" or "the emulator is at the ceiling" (row 6) rests on a number that is biased low. **Nobody has measured the native expected-value ceiling.** Idea 1 does it in 30 minutes, and its answer decides whether any idea worth 0.002 can exist.

### 2.2 The register, row by row

| # | Belief | How it could be false | What that would allow |
|---|---|---|---|
| 1 | The board is final | It holds (organizer) | nothing |
| 2 | Hold-out gains carry one for one | Edge hold-outs overstate response-extrapolation errors and understate noise terms. The interior SSP2-4.5 should gain relatively **more** from noise reduction and **less** from response fixes | Weigh noise-reduction ideas by the SSP1-2.6 hold-out (low signal, noise-dominated). Weigh response ideas by neither |
| 3 | 0.1 K path error costs about 0.004 | The curvature on SSP2-4.5 is not identified. The linear-path upload (-0.0075 for +0.07-0.10 K) implies a board curvature anywhere from 0.27 to 1.0 per K² | Path variance reduction (idea 10) is worth more than it looks, if the curvature is near 1 |
| 4 | Optimum 0-0.12 K below our path; unusable | Correct under N3 | nothing from the board. A structurally independent path from training data is still legitimate information (idea 10) |
| 5 | LOSO is right | For second predictors it cannot beat the placebo spread (measured). For noise terms it is fine | Prefer ideas whose effect is identical in all scenarios (noise and metric mechanics) over ideas about scenario physics |
| 6 | Emulator at the EV ceiling (about 0.108) | The basis (the running-mean oracle) is biased low (2.1 c). Pass 2's sum of parts (path 0.004 + offset 0.005 + response 0.005 + sampling 0.002, about 0.7× on the board) gives a perfect member of this family **0.112-0.116**. The register's row 10 says the "excess offset" is partly red-noise truth variability. If so, the real EV ceiling is lower and we are within about 0.005 of it | Idea 1 settles it |
| 7 | Few-upload teams at 0.105-0.108 blend | untestable | nothing |
| 8 | Margins are selection | True for 0.001-0.003. Not for KAIST (+0.014 over rank 2) | see 2.3 |
| 9 | Rain indices cannot contribute | Six indices × even +0.01 nNSE = +0.004. The bound is the truth's own noise. We do not know how far our native rain scores sit below the rain EV ceiling | Idea 1 gives the per-index rain gap. If it is under 0.005 per index, all rain ideas stop |
| 10 | Excess offset = truth internal variability | The anti-correlation of hold-out offsets (-0.33 to -0.68, C row) is what mutual pool inclusion predicts. Each hold-out's pool contains the other truth, giving a leakage weight of about 0.27 per run. For SSP2-4.5 the pool's leaked internal state adds about Σw² ≈ 0.2 of the truth's own offset variance, half removed by centring. A missing second predictor with opposite extremes in 370 and 126 (aerosol) predicts the same sign pattern. The two differ in **spatial structure**, not in sign | Little: removing the leakage further is centring above 0.5, already flat |

### 2.3 What a 0.1246 team must be doing

- **The size of the gap:** +0.014 over rank 2 is 0.014 × 690 ≈ 10 (region, index) pairs lifted from 0 to +1. Alternatively it is +0.028 in R² in every scored cell, i.e. removing an MSE of 2.8 % of the truth variance everywhere.
- **What this family can still remove:**
  - sampling noise: about 1/K of the noise variance, roughly 0.8 % at K = 128;
  - the leaked pool state: about 0.1 × 1/86;
  - the path: at most about 0.004 on the board.
- **Exactness pockets:** A14 has taken the 365-day ones. CDD and sea cells are closed. I see no second pocket of 10 pairs. Idea 13 checks the last count index that could saturate (CWD).
- **My judgement (J):** a fair nearest-template emulator cannot reach 0.1246 unless the native EV ceiling is far above what the sum of parts suggests. KAIST submitted only before the 10-15 rule clarification (last upload 10-02). The most likely explanations are an index-level component that was not yet clearly banned, or a path that was luckily close to this realization's GMST.
- **The only fair route to such a margin** would be a large error shared by the whole plateau. The only shared quantity big enough is the **path**: a common 0.2 K bias from box-model drivers would cost about 0.01. Our path is closed for uploads (N3), so this is information, not an action.

---

## 3. Twenty ideas

| # | Idea | p |
|---|---|---|
| 1 | **Native expected-value ceiling per index by differencing.** On saved native hold-out truth arrays, per cell: σ²_n = var(diff_t truth)/2, R²_EV = 1 - σ²_n / var_t(truth), nNSE and region weights exactly as `rnNSE.py`. Compare per index with our hold-out nNSE. Cross-check red noise with the lag-1 autocorrelation of residuals from a 21-year running mean | 8 % |
| 2 | **Split-half sampling-noise measurement.** One hold-out notebook builds two disjoint 64-member ensembles per target year. var(A - B)/4 per cell is the noise of the 128-mean, and the mean over cells of noise/var_t(truth) is its R² cost | 6 % |
| 3 | **K by signal-to-noise per latitude band through repeats** (one rule, not fitted per region). Where S/N is high (tropics, TR/SU/WSDI), use the nearest K_b templates repeated up to K. Where it is low, use the full K. Legal by 748292 (repeats count) and 764116 (per-band draws) | 6 % |
| 4 | **Antithetic daily anomalies (temperature).** Partner member = same template, the within-month daily anomaly rank-mirrored (u → 1-u through the cell-month quantile function at the template level); the monthly anomaly is left alone. Count indices are monotone, so the covariance is negative | 4 % |
| 5 | **Second-moment matching of the members' monthly anomalies.** Rescale them so that their ensemble variance equals the fitted expected interannual variance. This cancels the g''·(s² - σ²) term that centring leaves | 3 % |
| 6 | **Variance-preserving pair blends** (a1 + a2)/√2 of two templates' anomalies as extra members (308² combinations) | 3 % |
| 7 | **IAAFT surrogates** of each cell's own template year (marginal kept exactly, spectrum approximately) as extra members | 4 % |
| 8 | **Wet-day-preserving antithetic rain.** Keep the occurrence sequence and rank-mirror only the amounts among wet days. CDD and CWD are untouched; R95p, R10mm, SDII and Rx5day get negatively correlated partners | 2 % |
| 9 | **Occurrence × amount cross-pairing.** Occurrence from template j, amounts of template j' assigned by rank | 2 % |
| 10 | **Structural model-average of the driver.** The SSP2-4.5 path is the mean of several equally justified driver forms fitted on training data only (3-box, 5-box, two-timescale impulse response, two ERF aerosol forms). This reduces the expected squared path error under structural uncertainty | 10 % |
| 11 | **ENSO-balanced member sets.** Stratify picks by the template year's Niño3.4 (from ClimX tas), so each target year's members carry the expected ENSO mix | 5 % |
| 12 | **R95p in near-zero-threshold cells.** Where the truth's doy pr95 is below about 0.5 mm/day, R95p is close to a total-rain index (more signal), and the qdm floor (eps 0.1 mm, `core.py:425`) decides it | 3 % |
| 13 | **CWD saturation pocket.** Scored sea cells inside AR6 polygons (Southern Ocean in SSA/NZ) may be wet every day. That would give the A14 situation for CWD | 3 % |
| 14 | **Same-year scenario differences for the slopes.** Fit the level slope from 585-370 and 370-126 differences in the same calendar year, which cancels the shared solar cycle and background forcing | 3 % |
| 15 | **Learned conditional generator** (diffusion or flow at full resolution) trained with the differentiable `fastidx` as an index loss (allowed: training indices in losses) | 12 % |
| 16 | **Common random numbers across target years** (the same templates for every year, only the mapping changes) | 8 % |
| 17 | **Trajectory analogs:** members are contiguous 86-year segments matched in level path | 5 % |
| 18 | **Monthly antithetic** (partner = template with its monthly anomaly reversed) | 5 % |
| 19 | **Daily regression emulator:** per-cell ridge of the daily mean on forcing history, plus resampled residuals | 20 % |
| 20 | **Two-part rain mapping:** separate level slopes for wet-day frequency and wet-day intensity | 15 % |

Sixteen of the twenty are below 10 %.

---

## 4. Filter

**Rules quoted:**
- **N1:** "The only operation allowed on computed indices is the unweighted mean across realizations of the same emulator ... Every correction goes on the daily fields."
- **N1b:** "No model that outputs annual index maps, even as one component of a pipeline."
- **N3:** "No fitting to the leaderboard."
- **757704:** a fixed share of procedures A and B is "a single valid emulator", if every realization enters every cell's mean once with equal weight.
- **748292:** "A realization drawn several times can count several times in the mean."
- **764116:** per-band draws and K_temp ≠ K_precip are "acceptable".
- **FAQ:** training-scenario indices in losses and validation are allowed.

### 1. Native EV ceiling by differencing
- **Rule:** a diagnostic in `research/`; nothing a submission reads (N1b).
- **Mechanism:** for a perfect expected-value predictor, MSE = σ²_n. Differencing removes a smooth forced signal and gives σ²_n exactly for white noise. With red noise it underestimates σ²_n, so the ceiling is overstated: an upper bound, which is what a kill test needs.
- **Size:** none itself; it gates everything.
- **Kill (30 min, laptop, saved stride-3 arrays of 370 and 126):**
  - Let G = Σ_index (ceiling - ours)/15, averaged over the two hold-outs, × 0.7 (board factor).
  - If **G < 0.004**: no single idea can plausibly reach 0.002. Stop the idea search and spend the remaining days on robustness of the finals.
  - If G ≥ 0.008: the per-index location of the gap names where to look (temperature versus rain).
- **4 days:** yes.

### 2. Split-half sampling noise
- **Rule:** a diagnostic.
- **Mechanism:** directly measures the term that ideas 3-9 attack.
- **Size:** none itself.
- **Kill (one GPU hold-out notebook, or from a cfg that excludes half the picks):** if the implied noise cost on the board scale is < **0.0008** (sum over 15 indices / 15, × 0.7), close ideas 4-9 at once.
- **Note:** A28's K = 48 / 96 / 128 numbers already suggest about 0.0008 at K = 128 on SSP1-2.6. This makes the measurement explicit.
- **4 days:** yes.

### 3. Band-wise K through repeats
- **Rule:** 748292, 764116. K_b comes from a fixed S/N formula fitted on training data, not per-region choices. Pass 1 rejected per-region hyperparameters because 46 × 2 parameters overfit; one rule with one exponent does not.
- **Mechanism:** A28 shows the optimum K falls as signal rises (585: 48; 370: 72; 126: 96-128). The global K is a compromise.
- **Size:** +0.0003-0.0006 on hold-outs if it captures half of the per-scenario optima. At the build's 0.30 K distance probably +0.0002 (A28's mapping argument applies again).
- **Kill:** lite first (option `kband=`). 370 + 126 sum < +0.001 (the lite noise), or 585 below by more than 0.0005.
- **4 days:** code half a day (Opus); lite day 1; native day 2. Tight. **Weak-to-medium.**

### 4. Antithetic daily temperature anomalies
- **Rule:** a fixed 50 % share of procedure B (the mirrored member), per 757704. It is a daily field built from a real template day sequence. Tell the user that it is a symmetric-noise construction.
- **Mechanism:** for monotone count indices, Cov(f(u), f(1-u)) < 0.
- **Why it is small:** after centring, the dominant monthly-scale term is already cancelled (2.1 b). The daily part matters only where daily exceedance probability is near 0.5. Rank-mirroring swaps the temporal copula for its survival copula, which biases WSDI and CSDI if hot and cold spells persist differently.
- **Size:** +0.0001-0.0004.
- **Kill (lite, at zero distance):** emulate the pool's own years with and without mirroring. A per-index land-mean bias of WSDI, CSDI, TXx or TNn > 1 % of the interannual sd kills it. Then the lite gate.
- **4 days:** about 1 day of code. **Weak.**

### 5. Second-moment matching
- **Rule:** a daily-field rescaling applied to all members. It is grey: a statistic over the members steers each member, the same character as pool centring, which is adopted.
- **Size:** g'' terms are second order, so +0.0001.
- **Kill:** idea 2 < 0.0008 → dead.
- **Weak.**

### 6. Pair blends
- **Mechanism:** the sum of two anomalies is more Gaussian. Skewed winter tasmin at high latitudes (TNn, FD) gets thinner tails, so it is biased.
- **Size:** at most the idea-2 noise; in practice negative.
- **Reject** unless idea 2 shows more than 0.0015 of noise.

### 7. IAAFT surrogates
- **Same failure mode as A29** (donor rain lost 0.01-0.035 on lite from a 5-7 % run-length bias). The spectrum is kept only approximately, and run-length statistics (WSDI, GSL, CDD, CWD) are not.
- **Reject.**

### 8. Wet-day-preserving rain antithetics
- **Mechanism:** CDD and CWD are unchanged, so no bias there. Mirroring amounts among wet days keeps the wet-day amount marginal exactly. It breaks the clustering of heavy days, which biases Rx5day low and leaves R95p, R10mm and SDII unbiased in expectation (they are additive over days).
- **Size:** rain sampling noise at K_pr = 200 is about 1/200 of the variance on four indices. Halving it gives about +0.0003.
- **Kill:** lite bias test at zero distance (Rx5day bias > 1 % kills it, or keep it with Rx5day excluded? No: per-index generator choice is forbidden, so the whole option dies). Then the lite gate.
- **Weak.**

### 9. Occurrence × amount cross-pairing
- Loses the link between spell length and intensity (Rx5day, R95p).
- **Reject.**

### 10. Structural model-average of the driver
- **Rule:** a path change. `RULES.md`: the path is closed for uploads except through the common gate, with the sign and size of the SSP2-4.5 path change in the ledger first and the user's yes. **Never** informed by the board's hint (N3).
- **Mechanism:** each driver form is equally justified on training data, and they disagree on the interior scenario. The average has lower expected squared error under structural uncertainty (convex loss: 0.36-0.44 per K² on hold-outs, possibly about 1 on the board).
- **Size:**
  - if the forms spread ±0.05 K on SSP2-4.5, the expected gain from averaging is about curvature × (σ² - σ²/n), i.e. 0.0005-0.002;
  - if they agree within 0.02 K, it is 0.
- **Cheapest kill (1 h, laptop, `src/driver.py` level):** fit 4-5 forms on training data, LOSO errors on each hold-out, and the SSP2-4.5 paths. Kill if the 2050-2100 mean paths agree within ±0.03 K, or the average is not at least as good as ours on the LOSO GMST error of all three hold-outs.
- **4 days:** the diagnostic yes; an upload only via gate + yes. The one idea here that can be worth ≥ 0.002, with p(real) about 0.15.

### 11. ENSO-balanced sets
- Centring removes the members' mean monthly anomaly, which already includes the ENSO part at first order. +0.0001.
- **Weak; reject.**

### 12. R95p in near-zero-threshold cells
- **Rule:** a mapping detail on the daily fields.
- **Kill (30 min, saved arrays plus the threshold file):** R95p nNSE in cells whose threshold < 0.5 mm/day is not lower than elsewhere by 0.02, or those cells carry < 5 % of the cos weight.
- **Size:** at most +0.0003.
- **Weak.**

### 13. CWD saturation pocket
- **Kill (10 min):** count valid native truth cells with CWD ≥ 360 in every year 2015-2099. Probably 0 (CDD's mirror case had 0).
- If > 0.5 % of cells: an A14-style rule for rain (needs the user's ruling, like A14). Otherwise dead.

### 14. Same-year difference slopes
- A difference doubles the internal variance. The shared calendar signal was measured at ±0.07 (A21).
- **Reject (0).**

### 15. Learned conditional generator
- Not feasible in 4 days with 30 GPU hours.
- It also cannot beat the EV ceiling, which idea 1 measures.
- **Reject for this deadline.**

### 16. Common random numbers
- The MSE per cell is a mean over years of error², and its expectation is the same whether errors are correlated across years or not.
- **Reject (0).**

### 17. Trajectory analogs
- The score uses only the expected value per year. How members correlate across years is irrelevant.
- **Reject (0).**

### 18. Monthly antithetic
- To first order this equals centring at 1.0 (2.1 b), which A11 found flat.
- **Reject**, and listed to stop it being re-proposed.

### 19. Daily regression emulator
- A smooth mean plus resampled residuals is our emulator with the template replaced by its residual. Same expectation.
- **Reject.**

### 20. Two-part rain mapping
- Next to pass-2 idea 5 and A16/A20 (rain slopes not noise-limited).
- **Weak.**

---

## 5. Ranking (E[gain] × P(real) / cost)

| rank | idea | E[gain] board if real | P(real) | cost | verdict |
|---|---|---|---|---|---|
| 1 | 1 EV ceiling by differencing | decision value: tells whether 0.002 exists at all | 1 (always informative) | 30 min laptop | **do first** |
| 2 | 10 Driver model-average | 0.0005-0.002 | 0.15 | 1 h diagnostic; upload needs gate + yes | the only idea here that can reach 0.002 |
| 3 | 2 Split-half noise | gates 3-9 | 1 | one GPU notebook (or 30 min if half-picks are already loggable) | do second |
| 4 | 13 CWD pocket | 0.001 if present | 0.05 | 10 min | nearly free |
| 5 | 3 Band-wise K by repeats | 0.0002-0.0005 | 0.25 | half a day code + lite | only if idea 2 shows ≥ 0.0008 of noise |
| 6 | 8 Rain amount antithetics | 0.0003 | 0.2 | 1 day | only if idea 2 shows rain noise |
| 7 | 4 Temperature daily antithetics | 0.0001-0.0004 | 0.2 | 1 day | weak |
| 8 | 12 R95p drizzle regime | ≤ 0.0003 | 0.15 | 30 min | weak |
| - | 5, 6, 7, 9, 11, 14-20 | ~0 or infeasible | - | - | rejected |

**Plainly:** I believe no rule-compliant idea reaches +0.002 with a probability above about 0.15.
- The templates sit 0.30 K from the target, so shape fixes are capped.
- Centring has already taken the first-order noise term.
- Scenario-at-level physics cannot be shown against the placebo spread.
- The one quantity big enough is the path, and it is closed to uploads except through the gate and the user's yes.

Idea 1 will say, in half an hour, whether there is even room. If G < 0.004, the honest move is to stop searching and secure the finals (reproducibility, official-code recomputation).

## 6. Top 5: first test and kill criterion

1. **EV ceiling by differencing (idea 1).**
   - **Test:** saved native 370 and 126 pred/truth arrays (stride 3). Per cell σ²_n = var(diff truth)/2, then the region-weighted nNSE of R²_EV per index, compared with ours.
   - **Kill:** G = mean over indices of (ceiling - ours) × 0.7 < 0.004 → stop the idea search.
2. **Driver structural model-average (idea 10).**
   - **Test:** 4-5 driver forms fitted on training data only, with their LOSO GMST errors and SSP2-4.5 paths.
   - **Kill:** the 2050-2100 paths agree within ±0.03 K, or the average is not at least as good as ours on all three hold-outs. An upload only through the gate + the user's yes, never using the board's hint.
3. **Split-half sampling noise (idea 2).**
   - **Test:** two disjoint 64-member ensembles in one hold-out notebook; noise = var(A - B)/4.
   - **Kill:** implied board-scale noise cost < 0.0008 → close the variance-reduction family (ideas 3-9).
4. **CWD saturation pocket (idea 13).**
   - **Test:** count valid native truth cells with CWD ≥ 360 in every year 2015-2099.
   - **Kill:** < 0.5 % of valid cells.
5. **Band-wise K through repeats (idea 3)**, only if test 3 passes.
   - **Test:** lite option `kband=` with one S/N rule.
   - **Kill:** 370 + 126 sum < +0.001, or 585 below by more than 0.0005.
