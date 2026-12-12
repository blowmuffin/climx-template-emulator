# ClimX: divergence pass 5 (independent, read-only), 2026-12-12

Question: two teams sit above the 0.100-0.111 plateau. One is new (SajayR: 0.009, then 0.117, three uploads, no notebook); the other is KAIST at 0.1246 since 10-02. What legal mechanism is worth +0.010 or more over a tuned analog emulator, and could our pipeline be losing score in a way our hold-outs cannot show?

Inputs read: `docs/PROBLEM.md`, `RULES.md`, `docs/COMMUNITY.md` (all, including the 12-12 section), `docs/DATA_AUDIT.md` (sections A-G), `external/ClimX/rnNSE.py` (every line), `external/ClimX/src/indices_xclim.py`, `utils/indices_utils.py` (`format_indices`, `unify_calendar`), `utils/kaggle_submission.py`, `models/emulator.py`, `models/climatology_model.py`, `preprocessing_utils.py` (climatology), xclim 0.59.1 `growing_season_length` / `season` / CWD / CDD / wetdays operators, `docs/playground_index_cells.txt`, `IDEAS.md`, passes 2-4 (used as ban lists), `src/common.py`, `src/fastidx.py`, `src/pipeline.py` (all), `src/native.py`, `src/driver.py`, parts of `src/core.py` (`emulate_tm`, `truth_indices`, the saturated-cell rule), and `kernels/store_body.py` (mask, packing). I ran nothing.

## 0. What bounds the answer

- **The metric is per cell and per (region, index).** For each index, each AR6 land region, it takes the cos-lat mean of nNSE = R2/(2-R2), with R2 measured against the truth's own population variance. Every (region, index) pair carries 1/690 of the score, whatever the region's size. Cells whose truth variance is at or below 1e-6 drop out, separately for each index. NaN values are refused; regions with no valid cell are skipped.
- **For a fixed realization, each cell's expected nNSE is maximised by the expected value.** f(R) = R/(2-R) is convex and increasing, but the bonus from convexity is about 1/40 of the cost of any bias (worked out below in M1). So a deterministic file cannot beat the expected-value ceiling by more than noise, unless it carries information about the SSP2-4.5 realization itself.
- **The only such information in the files is the 2014 branch state.** It is shared with the three training SSPs and is already used: `early=2`, and A21 closed it at 0.25 correlation in 2015 and about 0 afterwards.
- **So 0.117 and 0.1246 have three possible sources:**
  - (a) our expected-value ceiling of about 0.115 is wrong;
  - (b) the plateau shares an expected-value error that these two teams avoid: path, regional response, or a pipeline defect;
  - (c) the method is not legal, or the result is luck.
- **The cheapest discriminator is to locate our loss against the native ceiling by (region, index), not to look for new mechanisms.**

## 1. Reverse-engineering: structurally different routes to +0.010

The probability p is my estimate that this is what a top team does, or that it is a real loss of ours.

### R1. The plateau shares one expected-value error in the regional forced response (aerosol and transient pattern at a fixed warming level). p = 15 %
- **Mechanism.** Picking analogs by global warming level assumes that every cell's climate depends on the warming level alone. SSP2-4.5 is interior in greenhouse forcing but has clean air like SSP1-2.6, and it warms slowly late in the century. Its analog templates come from SSP3-7.0 and SSP5-8.5 at the same level: dirtier, and warming faster (more land-sea contrast). Two biases follow:
  - a per-cell 86-year mean offset in TXx, SU, TR and WSDI over Asia and Europe;
  - a per-cell offset in the rain indices over the monsoon regions.
  Per-cell offset is the dominant measured loss (0.02-0.07 of the variance for temperature, against 0.012 expected from white noise).
- **Why a newcomer gets it right at once.** A climate scientist's first instinct for an interior scenario is interpolation between the neighbouring scenarios at the same calendar time, or STITCHES (Tebaldi et al. 2022), which was built and published for exactly this test: rebuilding SSP2-4.5 of one ESM from its other SSPs, matching on level and rate of warming. Neither method needs a leave-one-scenario-out gate, so neither is ever rejected by the SSP1-2.6 hold-out. Our gates cannot see the effect either: it appears only in an interior hold-out (SSP3-7.0). A2, A5 and A1 were all judged mainly on the edge hold-outs.
- **Lift.** TXx, SU, TR, WSDI, GSL; rain a little.
- **Size.** The response oracle (the held-out run's own years as templates) bounds it at +0.012 on lite SSP3-7.0, which is about +0.007 on the board. Native could be larger, because a lite cell averages 256 native cells' responses.
- **Evidence for.**
  - The offset excess is real and larger than white noise.
  - SSP2-4.5 aerosol emissions are closest to SSP1-2.6 (DATA_AUDIT G).
  - The register's row 5 already says leave-one-scenario-out cannot identify this.
- **Evidence against.**
  - A2 (native SSP3-7.0 +0.0007, SSP5-8.5 +0.0002) and A1 (SSP3-7.0 -0.00005) are small on the interior hold-out.
  - The oracle bound is under +0.012 even with perfect local response.
- **Check.** See section 2, C2 and C3.

### R2. The expected-value ceiling of about 0.115 is too low. p = 20 % (it is the precondition for everything else)
- **Mechanism.** The ceiling was carried from hold-outs to the board by our own emulator's ratio of board to hold-out score (about 0.58). If our emulator's error on SSP2-4.5 is relatively larger than on SSP3-7.0 (R1, or a defect in section 3), that ratio understates the ceiling.
- **Second route.** The exact cells (nNSE = 1) do not scale with signal. If SSP2-4.5 has a different share of saturated cells than SSP3-7.0, the scaling is off.
- **Check.** C1.

### R3. The plateau shares a path (GMST) error. p = 10 %
- **Mechanism.** Every plateau team fits a box or impulse-response driver on historical runs plus SSPs. If NorESM2-MM's SSP2-4.5 warming departs from what such drivers predict, the departure is common to all of them. Possible causes: aerosol efficacy (with the fast clean-up in SSP2-4.5), or the model's own multidecadal swing.
- **Why a newcomer avoids it.** Calendar-time interpolation (R1) uses no driver at all.
- **Size.** With the board's v7 versus v7lin pair, a curvature of 0.4/K^2 gives at most +0.002; a curvature of 0.1/K^2 gives up to +0.016. The curvature is not known.
- **Status.** Closed to us for uploads (N3, the path rule in `RULES.md`). Listed for completeness. The only legal route is a driver-free method (R1), judged on training data.

### R4. Bias in rare-event and thin (region, index) pairs: the zero-side mirror of A14. p = 10 %
- **Mechanism.** A cell is scored only if its truth varies. Near the 0 side (FD in the subtropics, ID in tropical highlands, SU and TR at high latitude, CSDI everywhere late in the century), the truth is 0 with one to a few events. Its variance is then about k/86 day^2. Any member-mean rate well above the realized frequency drives R2 down sharply:
  - 0.3 days a year predicted against 1 event in 86 years gives R2 = -7, nNSE = -0.78.
- **Thin pairs.** Pairs with few valid cells, such as ID in SEA, carry 1/690 each and can be decided by a handful of such cells.
- **What A14 covers.** The saturated-cell rule handles only the 365 side (`SAT_SIDES`: gsl, su, tr, fd, id measured as "days below 365"). C rows close "rare-event cells" at 0.0015 or less, but that number was reconstructed (R), not measured. A14 was reconstructed small too and gave +0.0014 on the board.
- **Why newcomers might win it.** Not by design. A method with fewer cold or hot templates (calendar-time interpolation draws no 1961-1990 years) produces fewer spurious events in warm-era cells. Our pool still starts in 1961, and the pull of the 1961-1990 base period toward cold-spell and frost events is strongest in exactly these cells.
- **Lift.** CSDI (0.01 against a ceiling of 0.06), FD, ID, TR, SU in marginal regions.
- **Check.** C4.

### R5. A board truth that differs from our truth code (units, threshold source, dimension alignment). p = 3 %
- **Clue.** The sample file's R95p (about 1e-7) shows that the organizers' own pipeline once mixed rain units. In `indices_xclim._precip_mm_day` and `_precip_mda_mm_day`, conversion depends on the `units` attribute alone. If the board truth's hist thresholds lacked conversion, R95p would become something like total precipitation. If its scenario dimension misaligned, WSDI, CSDI and R95p would be NaN, then 0, then unscored.
- **Evidence against.**
  - Our board steps match our hold-outs: rain-only changes moved the board (+0.0008 against native +0.0013 on SSP3-7.0).
  - The saturated-cell change also moved it.
  - A 1e-7-scale R95p truth would drop the index; a total-precipitation truth would put every team at -1 on R95p. Neither fits a ratio of 0.58-0.95 between board and hold-out.
- **Verdict.** Mostly killed. Its check (C6) costs nothing, because it uses existing board numbers.

### R6. Index-level operations, or data from outside ClimX (illegal). p = 30 % for KAIST, 10 % for SajayR
- **KAIST.** Last upload 10-02, before the 10-15 ban, with five uploads.
- **SajayR.** An illegal pipeline with real NorESM2-MM SSP2-4.5 data would score near 1, so that is excluded. Training on other CMIP6 models' SSP2-4.5 data is possible but cannot be checked.
- **Not actionable.** Both are checked as finalists (764830).

### R7. Luck and selection. p = 15 % for SajayR's margin
- A different method family has a differently placed error. Our two near-equivalent files already differ by about 0.0015. A spread of one method family across realizations of +-0.005 is plausible, given a path curvature we cannot pin down.
- **Not actionable**, except through a final pair whose errors are opposed (pass 4 idea 16).

### Rejected or covered

| Route | Why it is out |
|---|---|
| Convexity of nNSE (M1) | Variance of R2 from a bias b is about 4b²/(86σ²); the convexity bonus is about b²/(86σ²), against a bias cost of about b²/(2σ²). Under 3 % of the cost |
| huss, psl, sfcWind | They carry no information about the realization; a better expected value from them is the shape family (closed) |
| Calendar, 31 December, leap years | All noleap; 2014 and 2100 have 364 days and are reproduced; `unify_calendar` only relabels the annual outputs |
| Spell runs across year boundaries | The official WSDI, CSDI, CDD and CWD are computed inside each year; only Rx5day crosses the boundary, and its tail is handled |
| Bootstrapping of the base period | The official code does not bootstrap |
| Missing-day handling | The xclim indices are used without missing-value masks |
| The 364-day year | Handled; saturated cells are exact |
| Sample submission leak | None (EXPERIMENTS 12-05) |
| Ocean cells | Unscored; the store's land mask equals the metric mask exactly (`store_body.land_mask`) |
| Row order and dtype | A positive board score proves the order; float32 represents 364 and 365 exactly |

## 2. Quick checks on saved arrays or code

All use the native hold-out arrays `cache/<run>/loso_<key>_pred.npy` / `_truth.npy` (years x 15 x cells, stride 3) and the official `rnNSE` region weights. They are diagnostics only (N1b).

- **C1. Native ceiling and loss map.**
  - Per cell: σ²_n = var(diff_t truth)/2 and R2_EV = 1 - σ²_n/var_t; nNSE per (region, index).
  - Next to it, our nNSE per (region, index), and the share of our loss in each pair.
  - Report three things: the ceiling summed over pairs, our gap to it, and the 30 pairs with the largest gap.
  - **Decides:** if the gap is under 0.004 on the board scale, R1 and R4 cannot reach +0.010; stop the search. If the gap is concentrated in a few pairs, it points to R4 or a defect.
- **C2. Interior response diagnostic (R1).**
  - On the SSP3-7.0 hold-out, build an index-level reference: for each year Y, a barycentric mix of the SSP1-2.6 and SSP5-8.5 truth indices, averaged over years Y-7..Y+7 with each window's linear trend removed. Weights solve the greenhouse ERF of SSP3-7.0 in Y.
  - Compare its per-cell 86-year offset z² = offset²/(σ²_n/86) and its score against our prediction.
  - **Kill R1** if its offset z² is not lower than ours by 0.5 or more in at least 10 regions, or its total score is not above ours by 0.003.
  - The noise of 30 members is known, so correct for it: compare offsets, not the score alone.
- **C3. Rate of warming (STITCHES, R1).**
  - On the SSP3-7.0 and SSP5-8.5 hold-outs, regress our per-cell offset over 20-year windows on (target warming rate - mean pick warming rate), pooled over cells per region.
  - **Kill** if the explained share is under 5 % in all regions. If it passes: `nearest_picks` already accepts a second coordinate (`x2`), so a rate coordinate costs one cfg key. It is a new coordinate, neither sulphur (A5) nor calendar era (pass 4 idea 13).
- **C4. Rare events and thin pairs (R4).**
  - For each index, the cells where the truth has 1-5 nonzero years (or 1-5 years below 365), and the sum over pairs of their nNSE contribution.
  - Counterfactual on the same arrays, as a diagnostic only: replace our series in those cells with max(0, a) of a floor-level rate, to read the bound.
  - Also count, per index, the cells with nNSE < -0.5, and which regions they sit in.
  - **Kill** if the bound is under 0.0005 of total score. If it passes, the legal form is A14's daily-field edit on the zero side (event days removed in every member where the emulator's own rate is under a limit), with the user's compliance decision first, as for A14.
- **C5. Equivalence of the build's own fields with the official code (section 3).**
  - Take the SSP2-4.5 build's daily fields for 4 members x 86 years x 300 cells, chosen to include melt-pinned cells, desert cells for R95p, and saturated-edited cells.
  - Write them as float32 NetCDF with the attributes `units` "K" and "kg m-2 s-1" (pr divided by 86400).
  - Run them through `common.compute_indices`, with official thresholds computed from the full-precision hist file, not the store.
  - Compare with `fastidx` on the store-packed path.
  - **Kill** if every index differs by less than 1e-3 of the cell's standard deviation.
- **C6. Units sanity (R5).**
  - Confirm from `EXPERIMENTS.md` that v9sat to v10qdm/v11kp changed only the rain columns, and that the board moved.
  - If so, R5 is closed. No new upload is needed.

## 3. Audit of the pipeline for losses the hold-outs cannot see

A hold-out truth is computed by `core.truth_indices` with `fastidx`, from the same packed store and the same store thresholds as the prediction. The board truth comes from xclim on float32 fields with thresholds from the full hist file. Everything that is common to our truth and our prediction is therefore invisible.

| # | Item | Finding | Risk |
|---|---|---|---|
| A1 | Thresholds from the packed store | Temperatures uint16, 0.005 K with rounding (`store_body.pack`): bias at most 0.0025 K, negligible. Rain float16 mm/day: relative 5e-4, and subnormal precision 6e-8 mm/day. The R95p threshold is percentile(float16/86400)*86400, against xclim on float32 kg m-2 s-1. Differences show only where a threshold falls between tied drizzle values. | Low; C5 settles it |
| A2 | Operators | SU, TR, FD, ID: float32 constants equal NumPy's float32 comparison against a Python float (NEP 50). CWD uses `>` 1 and CDD `<` 1, as xclim does (read); R10mm and SDII use `>=`. GSL uses `>=` 5 °C with mid-date 1 July. All match the source read. | None |
| A3 | Rain values exactly at 1.0 mm/day | float16 rounds values in [0.99976, 1.00049] to exactly 1.0, which counts neither wet (CWD) nor dry (CDD): about 7e-5 per day. Present in hold-out truth too (from the store), never in the board truth. Members are rescaled by `qdm`, so mostly removed. | Negligible |
| A4 | The 364-day 2100 | The store pads 2100 and 2014 with a repeat of 30 December; `truth_indices` cuts to `ndays`; `emulate_tm` uses `last_days=364` for the last target year; `make_pool` excludes 364-day years. Thresholds use doy 1..364 as the official code does. | None |
| A5 | Rx5day of 2015 | Prediction: `tail=None` for the first target year. Board truth: the same if the organizers computed SSP2-4.5 alone; if they computed it on hist+SSP2-4.5, Jan 1-4 windows differ. One year, one index. | ≤ 1e-4 |
| A6 | Rx5day tails from the previous member | `tails[picks[y-1, r]]` joins a different template's December to this January. The truth is continuous. 5-day sums across the year boundary get an independent tail: right in distribution, wrong in persistence for the 4 boundary windows. | ≤ 1e-4 |
| A7 | Land/ocean split | The store's land set equals the metric mask ≥ 0 (`store_body.land_mask`, the same commit). Scored sea-like cells are in the land part with K=128. The ocean part (K_ocean=8, thinned pool, thresholds from thinned years) is unscored. | None |
| A8 | Driver and early anomaly | `early_anomaly` uses only the fitted keys, so there is no hold-out leakage. The build uses the anomaly of all three SSPs for 2015-16: consistent. | None |
| A9 | The pool differs between hold-out and build | 223 against 308 years; mean level distance 0.66 K against 0.30 K. Settings tuned on the hold-outs (K, centring 0.5, sat limits, qdm 0.8, K_pr) are tuned at the wrong distance. Known (A23, A28), and judged small. | Known, small |
| A10 | Saturated-cell edit, sat rates from a member subsample | Rates come from every 4th member; the edit is applied to all. Same in hold-out and build. The rule covers the 365 side only (see R4). | R4 |
| A11 | Truth thresholds of the board | The official `_percentile_threshold` uses the base period 1961-01-01..1990-12-31 of `dataset.hist` (both hist files, `open_mfdataset`). Ours uses the store's `hist` key (1961-2014). Same years. If the organizers used a lite or preprocessed hist, every team shares the error. | Untestable; R5 |
| A12 | Finalist recompute | Organizers recompute with the official code from our daily fields (748292). C5 doubles as the reproducibility check. Hold-outs scored with `fastidx` alone never test it. | Disqualification risk, not score |
| A13 | Stride-3 cell sampling | Thin (region, index) pairs are judged on 1-2 cells, so gates are blind to R4-type pairs. Pass 4 idea 9. | Measurement |
| A14 | Write and cast | `write_submission` casts to float32; the float64 copy is uploaded; columns are in `COLS` order; rows are years-major. A positive board score proves the order. | None |

**Verdict of the audit.** No bug-class loss above 1e-4 found by reading. The only untested equivalence is C5: the build's own mapped and sat-edited fields, run through xclim with thresholds at full precision. It is worth one CPU hour, because hold-outs cannot show it and finalists are scored by it.

## 4. Ranking and top 5

Score = p x size / cost. My blunt reading:
- The most likely explanation of SajayR is R1, R7 or an expected-value ceiling we underestimate (R2).
- KAIST is most likely R6.
- Nothing in our code is broken at the 1e-3 level.
- The only open lever large enough is a regional-response error that only an interior check can show (R1), and the zero-side pocket (R4) at a few 1e-4 to 1e-3.

1. **C1, native ceiling and loss map by (region, index).**
   - First check: differencing ceiling against our nNSE per pair on SSP3-7.0 and SSP1-2.6.
   - Kill: gap under 0.004 on the board scale. Then stop the method search and spend the days on finals (C5).
2. **R1, interior barycentric or calendar-time response.**
   - First check: C2 on SSP3-7.0, offset z² against ours.
   - Kill: z² not lower by 0.5 in at least 10 regions, or the score not +0.003.
3. **R1/STITCHES, rate of warming as the second pick coordinate.**
   - First check: C3, regression of window offsets on the rate mismatch.
   - Kill: explained share under 5 % in every region.
4. **R4, zero-side rare-event pocket (mirror of A14).**
   - First check: C4, sum of nNSE over cells with 1-5 event-years per index, and the counterfactual bound.
   - Kill: bound under 0.0005 of total score.
5. **A12/C5, equivalence of the official path on the build's own daily fields.**
   - First check: 4 members x 300 cells through `common.compute_indices`, with full-precision hist thresholds, against `fastidx`.
   - Kill: every difference under 1e-3 sd. It also guards the finalist check.
