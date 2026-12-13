# ClimX: divergence pass 6a (independent, read-only idea generator), 2026-12-13 06:05 IST

Inputs read: `docs/PROBLEM.md`, `RULES.md`, `docs/COMMUNITY.md` sections 1, 3 and 8, `docs/COMPONENTS_1213.md`, `IDEAS.md` (A, B, C), `CLAUDE.md` "Architecture", passes 2-5 (as ban lists). Code read: `external/ClimX/rnNSE.py` (the scoring loop), the outline of `external/ClimX/src/indices_xclim.py` (`sdii`, the threshold and spell helpers), `src/core.py` lines 770-812 (`SAT_SIDES`, `sat_stats`, `sat_rates`, `sat_mask`).
Not read (as instructed): `HANDOFF.md`, `plans/`, `reports/`, `LESSONS.md`, `EXPERIMENTS.md`. No Python was run.

Diversity source: start from the metric and the index definitions, cell by cell and year by year.

---

## 1. Consensus and ban list

**The plateau recipe (0.100-0.111). All of it is banned as an answer, small tweaks included:**
1. Whole template years picked by closeness of GMST or warming level to the target year.
2. A box or impulse-response warming driver fed by GHG ERF plus an SO2 term, with a 2015-16 early anomaly.
3. A per-cell, per-month linear response of the temperature mean and log daily spread to the level, interpolated to days, with pool centring and a shrink (`amp`).
4. Quantile-delta mapping (or mean scaling) of rain by level.
5. A large unweighted mean over members (128-800), with a separate K for rain, repeats and kernel weights.
6. Same-year templates in the first years after 2015.
7. Member-count, smoothing, per-band and per-cell draw tweaks.

**Banned from `IDEAS.md`:**
- A1-A42 and A9: slow predictor, sulphur regression, half-year spread, 2-D picks, mixtures, band picks, rain pool and mapping variants, K rebuilds, every centring variant (temperature, rain, spread, time-constant), the trained response net, saturated cells (per cell, 365 side) and looser limits, qdm and `K_pr`, shared ocean memory, whole-pool rain, build-distance hold-outs, the 1850 pool (rain and whole), month recombination, spatial-donor rain, 1976 and 1991 starts, the level-weighted fit, the 1961/1850 mixture, `amp`, the A36 re-validation rows, the A37 counts, aerosol species in the driver, the balanced pick window (tilt), the spread-slope clip, the native near-misses (`same`, `wscale`), and the A42 tilt mechanism test.
- B1-B6.
- Every C row: lite files, the linear driver, K, centring above 0.5, quadratic response, land-mean level, slope smoothing, same-year after 2016, wscale, seasonal QDM, rain from 220 templates, 1850 pool, asymmetric spread, direct index regression, the small closures (effective pool, near-saturated, rare-event, edge years, common calendar-year signal), January 2015 copy, CDD dry cells, the cooler path, hist weight 0.3, block hold-outs, shared offsets, sea cells as a class, two-band spread, per-variable strengths, the pass 3 variance-reduction family, and A30.

**Banned from passes 2-5:**
- **Pass 2:**
  - cross-scenario offsets and the trend version;
  - sea cells; two-band and interannual spread; index-aware rain knots;
  - ozone/CFC; land use; CO2 physiology; composition-weighted fit;
  - sea freezing floor; sharper seasonal response; spatial donors; level jitter;
  - template label; temperature QDM; exceedance calibration; validity-conditioned target;
  - time-shifted templates; residual dithering.
  - Pass 1 items listed there: CDD exactness, leverage audit, 0 °C pinning, forcing-mixture driver, pool without 1961-1990, volcanic years out, antithetic picks, run-segment stratification, and the rest.
- **Pass 3:**
  - EV ceiling by differencing; split-half noise; band-wise K; antithetics (daily, monthly, rain);
  - moment matching; pair blends; IAAFT surrogates; occurrence/amount cross-pairing;
  - driver model-average; ENSO-balanced sets; R95p drizzle cells; CWD pocket;
  - same-year difference slopes; learned generator; common random numbers; trajectory analogs;
  - daily regression emulator; two-part rain.
- **Pass 4:**
  - slow-component test; early/late split; white-noise split hold-out; level-band-out;
  - late-hist fold; scenario jackknife; pool bootstrap; common-forcing window;
  - leverage-complete sampling; ocean as validation; 1961/1850 mixture; second-predictor mixture;
  - calendar-era picks; curvature-aware centring; ratio-metric shading; opposed final pair;
  - Huber fit; bagging; elevation covariate; learned corrector.
- **Pass 5:**
  - interior barycentric / calendar-time response; rate of warming as a pick coordinate;
  - zero-side rare-event pocket (per cell); ceiling and loss map;
  - official-path equivalence (C5); units sanity; the audit rows A1-A14 (incl. Rx5day carry-in).

**`COMPONENTS_1213.md` "never tested" rows:** they are not in the ban list formally, but most are consensus by construction (tilt, kernel draws, temperature QDM, wet-day frequency, denser rain levels, 364-day templates, order clamp, spread clip). I treat them as banned too.

---

## 2. Attacking the assumption register and the ceiling claim

A blunt prior first, because it decides everything below.

**At the build's template distance (0.30 K mean, `COMPONENTS` 2), the mapping form hardly matters.**
- Any change of shape between template and target (spread, quantiles, persistence, seasonal phase, skew) is a slope × 0.3 K. That is a second-order term.
- The SSP2-4.5 member mean is therefore close to "the mean of real model years at nearly the target level".
- Its error has four parts:
  - (i) the realized states of those pool years, already centred at 0.5;
  - (ii) scenario structure at the same level (aerosol pattern, rate of warming, land use);
  - (iii) path error;
  - (iv) the bounded metric's preference for the mode over the mean in near-constant cells.
- (i) is closed on measurements (centring 0.5-1.0 flat), (ii) is closed by five passes, and (iii) is closed for uploads (N3).
- **Only (iv) is still open, and it is the only legal mechanism that can beat an "expected-value" ceiling at all.** A14 harvested its first pocket (+0.00144 on the board).

| # | Belief | How it could be false | What that would allow |
|---|---|---|---|
| 1 | The board is final | It holds (organizer 756766) | nothing |
| 2 | Hold-out gains carry one for one | Exactness edits carried at about 1:1 (A14: native +0.0015 / +0.0008, board +0.0014). Response edits carried at 0.6-0.9. If the board has a different share of near-constant cells than SSP3-7.0, exactness edits could carry *better* than response edits. SSP2-4.5 is cooler than SSP3-7.0, so it has more cells near the 365 sides of FD and ID and fewer at the 365 side of TR and SU | Prefer exactness-type ideas. Judge them on the SSP1-2.6 hold-out as well, because its saturation pattern is closest to SSP2-4.5 at high latitude |
| 3 | 0.1 K of path costs about 0.004 | Not attackable without the board | nothing |
| 4 | Optimum 0-0.12 K below our path | Closed (N3) | nothing |
| 5 | Leave-one-scenario-out (LOSO) is the right validation | For per-cell exactness rules, LOSO is about right: the rule uses only the emulator's own member statistics, and the cells involved depend on the level, not on the scenario. For the in-base effect (idea 3), LOSO is exact: the hold-out truths use the same hist thresholds as the board truth | LOSO tests ideas 1-3 honestly |
| 6 | The emulator is at the expected-value ceiling | It is the **wrong ceiling** for cells with near-zero truth variance. There, E[nNSE] is maximised by the mode, not the mean. The ceiling 0.114-0.116 assumes mean-optimal cells everywhere. A14 already beat the EV logic by +0.0014 in one pocket | Pockets beyond A14's per-cell, all-year, five-side rule (idea 1) |
| 7 | Few-upload teams at 0.105-0.108 blend | untestable | nothing |
| 8 | Top margins are selection | For 0.001-0.003, yes | nothing new |
| 9 | Rain cannot contribute | A pure-noise cell with a perfect EV scores -1/86. That loss is fixed and identical for every team | nothing; rain exactness is only on the zero side (R4, banned) |
| 10 | The excess offset is internal variability of the truth | One small, *shared-by-construction* per-cell offset exists and has never been listed: **in-base templates**. Pool years 1961-1990 helped set the WSDI, CSDI and R95p thresholds, so they do not carry the threshold's sampling error, while every out-of-base truth year does (idea 3). Its size is (share of 1961-1990 picks) × (threshold-noise effect). It is probably near zero for SSP2-4.5, because the targets are 0.5-1 K warmer than 1961-1990 | Idea 3, killed or kept by one count |

**The ceiling claim** (a perfect expected-value emulator scores about 0.114-0.116 on the board; our gap is a thin per-cell offset).
- **It could be false in one legal way:** the bounded, ratio-form per-cell metric rewards exact series in cells whose truth barely varies. These are the 2100-only cells (worth 1 point each when exact), A14's saturated cells, and rare-event cells. The sum over such cells is not limited by any EV argument.
- **Every other route to more than +0.01 is closed:** scenario structure (five passes), path (N3), sampling noise (pass 3, at most 0.005 of variance), or forbidden (index operations, external data).
- **What it allows:** a systematic hunt for exactness pockets per (cell, year, index side), not per cell. That is what A14 left on the table. Honest size: a few 1e-4, not 1e-2. I do not see a legal route to KAIST's 0.1246.

---

## 3. Twenty ideas

p = my estimate that a typical strong team or AI agent would also propose it. Thirteen are below 10 %.

| # | Idea | p |
|---|---|---|
| 1 | **Per-(cell, year) bound snapping on the 365 side.** A14's rule decides per cell from the members' mean rate over *all* 86 years (`sat_rates` averages over years and members, `core.py:785-806`). A cell whose dips sit in the early decades never qualifies, even when the late decades are exactly saturated in every truth. Decide per year instead: in year y, where the members' mean dip below the year's day count (365, or 364 in 2100) is at or below a limit, remove the dip days in every member of that year (A14's edit, applied per year). Add the WSDI 365 side (days not in a ≥6-day run above the hist 90th percentile), which A14 never covered | 4 % |
| 2 | **Per-(cell, year) snapping on the zero side** (FD and ID in the subtropics, SU and TR at the poleward edge, CSDI late, R10mm in deserts): the per-year form of pass 5 R4. Listed for completeness; R4 per cell is banned. The same offline script tests both sides at once | 6 % |
| 3 | **In-base inhomogeneity: templates only from outside 1961-1990, fit unchanged.** The WSDI, CSDI and R95p thresholds are sample percentiles of exactly these pool years. A mapped in-base template therefore reproduces the empirical CDF that defined the threshold, not the population CDF that an out-of-base truth year samples. That gives a per-cell offset of (in-base share) × (threshold sampling error). This differs from A32, which moved the start of pool *and* fit | 2 % |
| 4 | **GSL first-passage audit under the northern-hemisphere logic used everywhere** (xclim mid-date 1 July for every cell). In southern mid-latitudes, GSL ≈ 182 + (days to the first 6-day run of tas < 5 °C after 1 July), or 365 when no such run occurs. The index is bimodal and driven by the cold-run probability in SH winter. Check for a one-signed offset there on all three hold-outs; if one exists, the fix is in the tas mapping for SH cells | 2 % |
| 5 | **Dynamical adjustment of the centring estimate.** Regress each cell-month's template residual on 3-5 global monthly psl PCs (lite `psl`, which the data include). Centre only the part that the circulation does not explain. The ocean and land-surface state persists from one target year to the next through overlapping picks; circulation noise does not | 4 % |
| 6 | **Persistence response.** Per cell and month, fit the lag-1 autocorrelation of daily anomalies against level. Re-filter template anomalies with an AR(1) correction to the target's value, which changes WSDI, CSDI, GSL, CDD and CWD runs | 3 % |
| 7 | **Humidity floor of tasmin (TR).** In humid tropics the night minimum is tied to the dew point; huss rises about 7 %/K. Map the lower tail of tasmin with a huss-derived floor | 1 % |
| 8 | **Seasonal-phase mapping.** Shift template days by a level-dependent number of days in the shoulder seasons (earlier spring), for GSL, FD and ID | 3 % |
| 9 | **Model-drift nuisance term**: a calendar-year column in the fit intercept that is not used at prediction time, to deconfound the level slope from a per-cell drift | 6 % |
| 10 | **Consistent tas**: tas = the mapped (tasmax + tasmin)/2 plus the template's own residual, so that GSL sees the same shift as SU, FD and ID | 3 % |
| 11 | **Leave-own-year-out residual for centring** (remove the template's self-leverage in the fit) | 2 % |
| 12 | **Hold-out exactness ledger**: report, per (index, side), the score in cells with truth variance below 1 day², so that every future gate sees the pocket family separately | 5 % |
| 13 | **Per-year snapping for TXx/TNn-free sides only** (guard): edit only days that are not the year's annual extreme, so that TNn and TXx are untouched by idea 1 | 2 % |
| 14 | **WSDI per-year 365 side in scored sea-like tropical cells** (a subset of 1, listed because small-DTR cells saturate first). In SSP2-4.5 at +2-2.7 K, every day can exceed the 1961-1990 90th percentile | 3 % |
| 15 | **2100 bound audit**: confirm that the edit uses 364 (not 365) in 2100 on every side, WSDI included. One wrong bound in 2100 costs a full point in the 2100-only cells | 5 % |
| 16 | **Per-region amp tuned on hold-outs** | 15 % (rejected: per-cell/per-region amp is banned and over-fits) |
| 17 | **Temperature QDM** | 35 % (banned, consensus) |
| 18 | **Kernel draws with an exponential tilt** | 40 % (banned; A39/A42 showed it is a no-op or untestable) |
| 19 | **Wet-day frequency in the rain mapping** | 25 % (banned) |
| 20 | **More members** | 60 % (banned) |

---

## 4. Filter

Rules every idea must respect:
- **N1:** "The only operation allowed on computed indices is the unweighted mean across realizations of the same emulator ... Every correction goes on the daily fields."
- **N1b:** "No model that outputs annual index maps, even as one component of a pipeline."
- **N3:** "No fitting to the leaderboard."
- **N2:** ClimX data only.

### 1. Per-(cell, year) bound snapping, 365 side, with WSDI added

**Rule check.**
- N1: the edit is on daily fields (the days that break saturation are raised or lowered just past the threshold, as `sat_edit` does), and it is identical in every member.
- N1b: the rule reads the members' daily-statistic rates, not an index model.
- **This needs the user's compliance decision, as A14 did** (in purpose it replaces a mean by the typical value).

**Mechanism.**
- In a valid cell with near-zero truth variance V, R2 = 1 - MSE/V. A mean dip of d per year costs about d²/V.
- A14's all-year rate test misses cells where dips are concentrated early: for example, TR in a warm coastal cell that is saturated after 2040, or FD/ID in an ice-sheet margin cell that is saturated before 2060 and thaws later (for ID, the 365 side is `tx >= 0` days).
- In such cells the truth's variance comes mostly from the dip years. The non-dip years carry the over-dip bias d of the emulator (cold templates, spread mapping); A14's success says this bias is real.
- WSDI has no saturation side in `SAT_SIDES` at all.

**Size.**
- Positive only in cells with small V.
- In cells with a strong trend (V of 100 days² or more), a 0.3-day late bias costs below 1e-3 in R2: nothing.
- In cells with 1-5 dip years (V of 1-10 days²) and a late over-dip of 0.1-0.3 days per year, R2 gains are 0.05-0.5 per cell.
- I expect such cells to make up 0.5-2 % of valid cells on 3-4 sides, concentrated in perhaps 10 regions.
- That gives **+0.0001 to +0.0005** on the board. A15 (looser all-year limits) was flat, which caps the upside.

**How it changes the SSP2-4.5 build.**
- `sat_rates` returns (5 or 6, Y, N) instead of (5, N), and `sat_mask` becomes per year.
- `emulate_tm` already loops over target-year batches, so the mask slice is per batch.
- The cells and years edited are those where SSP2-4.5's own member rates fall under the limit. This is not a pool-edge effect: it acts wherever the target's level puts a cell near a bound, which in SSP2-4.5 covers the 365 side of TR and SU in the tropics in late decades and the 365 side of FD and ID at high latitude.

**How a hold-out tests it.**
- The same rule runs on every hold-out; the cells differ but the mechanism is the same.
- **Cheapest kill (30 min, laptop, saved arrays):**
  - On `cache/v23a`, `cache/v23b`, `cache/v19c` predictions against `cache/v22a|b|c` truth (stride 3; mask cells with zero truth variance), apply the mean-array proxy: wherever pred ≥ bound - δ in year y, set pred = bound (364 in 2100).
  - Use δ in {0.05, 0.1, 0.2} on the 365 sides of TR, SU, FD (every day frosty), ID (every day icy) and GSL.
  - Score with the official region weights and nNSE.
  - The proxy is exact for an all-member edit, as long as the edited days are not the year's TXx/TNn day. Report TNn/TXx exposure separately.
- **WSDI** cannot be proxied from mean arrays without a per-member threshold, but the year-cells where pred ≥ 365 - δ can be. Use the same proxy.
- **Kill:** the best δ gains less than +0.0003 on the sum of 370 + 126, or loses more than 0.0001 on any hold-out, or the gain sits entirely in cells A14 already edits (then it is A15 again).
- **If it survives:** the A14 code path with a per-year mask (Opus, half a day), a dry run on the small stores, and native GPU hold-outs with a written gate: SSP3-7.0 and SSP1-2.6 each not below -0.0002, sum at least +0.0004, SSP5-8.5 not below -0.0005. Then a build.

**Two days?** Yes, if the offline test is run this morning: offline 30 min, code 3-4 h, native hold-outs 1 h, build 1 h, checks.

### 2. Per-(cell, year) zero-side snapping

- Same rule check and the same compliance question.
- **Mechanism:** the mirror of 1. The truth is 0 with a few events; the emulator puts in spurious events from cold or hot templates.
- **Build change:** a per-year zero-side mask: event days removed in every member where the member rate is under the limit.
- **Hold-out test and kill:** the same offline script with pred ≤ δ set to 0.
- **Overlap:** this is pass 5 R4 in per-year form. R4 itself was never run (its C4 check has no logged result here), so run both sides in one script and report them separately.
- **Size:** +0.0001 to +0.0005.
- **Two days?** Yes, together with 1.

### 3. In-base inhomogeneity

- **Rule check:** a pool-composition choice for templates, fixed in advance (N3 fine), applied to daily fields.
- **Mechanism:**
  - A 1961-1990 template mapped by ΔT has an exceedance equal to its own empirical CDF at (threshold - ΔT).
  - An out-of-base year has the population CDF there, at a threshold that is itself a noisy sample percentile.
  - Hold-outs share the same hist thresholds as the board truth, so the effect is identical on the hold-outs and the board.
- **Size:** (share s of 1961-1990 member-years in the SSP2-4.5 build) × (the threshold-noise effect on WSDI/CSDI/R95p). The latter is about 1-2 % of exceedance per cell and is amplified for WSDI runs. With s ≈ 0 for targets 0.5-1 K warmer than 1961-1990, this is **probably a no-op on SSP2-4.5**, which is exactly the trap of the 12-13 hard constraint.
- **Build change:** templates are drawn from 1991 onward (or 1961-1990 dropped), while the response fit keeps 1961 onward. This needs a split of `hist_from` into a fit start and a template start.
- **Hold-out test:** lite `research/lite_cv.py` with a new `tmplfrom=1991` key against the reference 0.24464 / 0.06346 / 0.28166.
- **Cheapest kill (10 min, no emulation):**
  - Count the 1961-1990 share of the build picks per target year, as A37a counted the gaps.
  - **Kill if s < 3 % of member-years in every decade.** I expect it to die here.
- **Two days?** Yes, but probably killed at the count.

### 4. GSL first-passage audit (southern hemisphere)

- **Rule check:** diagnostic first; any fix acts on tas fields.
- **Mechanism:** xclim GSL ends at the first 6-day run below 5 °C after 1 July, everywhere. In SH mid-latitudes that is the depth of winter, so GSL is about 182-200 or 365. The expected index depends on the probability of a 6-day cold run in SH JJA-SON. That probability is set by the mean, the spread and the persistence of tas there, and each is mapped from templates 0.3 K away.
- **Size:** at most a few SH regions × one index. If an offset exists, about 0.01-0.03 nNSE per region gives **+0.0001-0.0003**.
- **Build change:** none yet. If the audit finds one-signed SH GSL offsets on all three hold-outs, the lever is a tas-specific spread or persistence in SH cells (idea 6's machinery).
- **Hold-out test / kill (20 min, saved arrays):** per region, the GSL offset z = mean(pred - truth) / (sd_truth / √86) on 370, 126 and 585. **Kill** if fewer than 3 SH regions have |z| > 2 with the same sign on all three.
- **Two days?** The diagnostic, yes; a fix, no.

### 5. Dynamical adjustment of the centring estimate

- **Rule check:** a fitted daily-field correction from ClimX psl; parameter fitting only.
- **Mechanism:** centring 0.5 removes half of the members' mean monthly residual. 0.75 and 1.0 were flat, consistent with an estimate in which half is noise (circulation) and half is persistent state (ocean, land). Centring only the circulation-orthogonal part could let the effective strength rise without the noise.
- **Size:** **+0.0000-0.0004.** At 0.30 K the build's centring correction is smaller than at the hold-outs' 0.66 K.
- **Build change:** in `Response`/centring, the residual is projected off 3-5 monthly psl PCs (computed once from lite psl for every pool year; native cells use the same global PCs). The centring then removes up to 1.0 of the remainder.
- **Hold-out test:** a lite key (`dynadj=1 center=0.75/1.0`) on three hold-outs; gate as A36.
- **Kill:** the PCs explain less than 15 % of the monthly residual variance in more than half of land cell-months (5 min on lite), or the lite gate fails.
- **Two days?** Lite only; native is not realistic by 12-15.

### 6. Persistence response (AR(1) re-filter)

- **Rule check:** daily-field mapping; fine.
- **Size:** at 0.3 K the change of ρ is about 0.3 × dρ/dK, and dρ/dK is perhaps 0.01-0.02. **Essentially 0.**
- **Build change:** template anomalies are filtered per cell-month.
- **Hold-out test:** lite.
- **Kill (10 min, lite):** the fitted |dρ/dK| × 0.3 K is below 0.005 in 95 % of cells. I expect it to die.

### 7. Humidity floor

- **Size:** about 0 at 0.3 K, for the same reason as 6.
- **Kill:** the same distance argument; no run.
- Rejected.

### 8. Seasonal phase shift

- A phase shift of about 1-2 days per K is about 0.5 day at 0.3 K. It is already captured to first order by the monthly knots.
- Rejected on size.

### 9. Drift nuisance term

- **Rule check:** fine.
- **Mechanism:** a calendar-linear per-cell drift is absorbed into the level slope, because level and time are correlated in training. SSP2-4.5 reaches each level at a different time than the pool years.
- **Overlap:** calendar-time variants were closed (pass 4 idea 13, pass 5 R1) and the placebo spread for second predictors is 0.0014-0.005.
- **Build change:** the fit gains a time column, which is set to the template's own year (so it cancels in the shift) and not to the target's.
- **Kill:** a lite placebo run; the gain must exceed twice the placebo spread.
- Low.

### 10. Consistent tas

- GSL alone; the build's tas shift differs from (tx + tn)/2 by the difference of the slopes × 0.3 K, about 0.01-0.03 K.
- Rejected on size.

### 11. Leave-own-year-out centring

- The leverage is 1/308. **Size 0.** Rejected.

### 12. Exactness ledger

- Process only; no build change on its own. Kept as the reporting form of idea 1's test.

### 13. TNn/TXx guard

- A sub-option of 1. Measure the exposure in the offline test (the fraction of edited days that are the annual extreme); add the guard only if the exposure is above 1 % of edited cell-years.

### 14. WSDI per-year 365 side in sea-like tropical cells

- A subset of 1; tested inside it.

### 15. 2100 bound audit

- Part of 1's code review: the bound is `ndays` per year, 364 in 2100.
- It costs nothing and protects the 2100-only cells.

### 16-20

- Rejected or banned, as marked.

---

## 5. Ranking: E[gain] × P(real) / cost

| rank | idea | E[gain] on the board if real | P(real) | cost to kill | verdict |
|---|---|---|---|---|---|
| 1 | 1 per-year 365-side snapping + WSDI side | +0.0001..+0.0005 | 0.3 | 30 min offline | **do first**; the only open family that can beat the EV logic legally |
| 2 | 2 per-year zero-side snapping | +0.0001..+0.0005 | 0.25 | free with 1 | run in the same script; compliance question as A14 |
| 3 | 3 in-base templates | 0..+0.0003 | 0.05 | 10 min count | very likely a no-op on SSP2-4.5; the count settles it |
| 4 | 4 SH GSL audit | +0.0001..+0.0003 | 0.1 | 20 min offline | diagnostic; no fix within 2 days |
| 5 | 5 dynamical adjustment of centring | 0..+0.0004 | 0.1 | 5 min + lite day | lite only before the deadline |
| 6 | 9 drift nuisance | 0..+0.0003 | 0.05 | lite + placebo | weak, near-banned |
| - | 6, 7, 8, 10, 11 | about 0 at 0.3 K | - | - | rejected on the distance argument |
| - | 16-20 | - | - | - | banned or rejected |

Blunt summary:
- At the build's 0.30 K template distance, every shape-mapping idea is second order.
- Every structural idea is closed or banned.
- What remains are **bounded-metric exactness pockets per (cell, year)** that A14's per-cell, all-year rule did not reach: a few 1e-4 at best.
- Nothing here closes the gap to 0.1246, and nothing legal that I can see does. If the offline test of idea 1 is below +0.0003, the right use of the last two days is the finals, not a method.

---

## Top 5 (first test and kill criterion)

1. **Per-(cell, year) bound snapping on the 365 side, WSDI added (idea 1).**
   - **Change to the SSP2-4.5 build:** the A14 edit with a per-year mask. In each year, cells whose members' mean dip below that year's day count (364 in 2100) is at or below the limit are made saturated in every member, on the TR, SU, FD, ID and GSL sides plus a new WSDI side. This acts in the interior: late-century tropical TR/SU/WSDI cells and early-century polar FD/ID cells.
   - **First test (30 min, laptop):** apply the mean-array proxy (pred ≥ bound - δ → bound; δ = 0.05 / 0.1 / 0.2) to `cache/v23a`, `v23b`, `v19c` against the truths in `cache/v22a|b|c`. Mask zero-variance truth cells, use the official region weights and nNSE, and report the gain separately for cells already in A14's mask and for new cells, plus the TNn/TXx exposure.
   - **Kill:** the best δ gives less than +0.0003 on SSP3-7.0 + SSP1-2.6, or any hold-out is below -0.0001, or the whole gain lies in A14's cells.
   - **Then:** the user's compliance decision, an Opus option, a dry run, native hold-outs with the gate written first (each of 370/126 not below -0.0002, sum at least +0.0004, 585 not below -0.0005), and a build.

2. **Per-(cell, year) zero-side snapping (idea 2).**
   - **Change to the build:** event days removed in every member in year-cells whose members' mean event count is at or below a limit (FD and ID in the subtropics, SU and TR at the poleward edge, CSDI, R10mm).
   - **First test:** the same script with pred ≤ δ → 0.
   - **Kill:** as in 1. Report it apart from 1, because it overlaps pass 5 R4 (per cell).

3. **Templates outside 1961-1990, fit unchanged (idea 3).**
   - **Change to the build:** the template pool starts in 1991 while the fit keeps 1961. This removes in-base years whose exceedance of the WSDI, CSDI and R95p thresholds lacks the threshold's sampling error.
   - **First test (10 min):** the share of 1961-1990 member-years in the SSP2-4.5 build picks per decade (the A37a style of count).
   - **Kill:** below 3 % in every decade. Otherwise, a lite run with `tmplfrom=1991` against 0.24464 / 0.06346 / 0.28166 on the A36 line.

4. **SH GSL first-passage audit (idea 4).**
   - **Change to the build if alive:** a tas spread or persistence term for SH cells in JJA-SON. No fix is ready, so this is a diagnostic for the write-up unless the offset is large.
   - **First test (20 min):** per-region GSL offset z on the three saved hold-outs.
   - **Kill:** fewer than 3 SH regions with |z| > 2 of the same sign on all three.

5. **Dynamical adjustment of the centring estimate (idea 5).**
   - **Change to the build:** the members' mean monthly residual is projected off 3-5 global psl PCs (from lite psl) before centring, and the strength is then re-chosen (0.75 / 1.0).
   - **First test (5 min, lite):** the share of the monthly tas residual variance explained by the PCs.
   - **Kill:** below 15 % in more than half of land cell-months, or the lite gate (A36 line) fails. It cannot reach a native build before 12-15, so it is for the record only unless step 1 is strong.
