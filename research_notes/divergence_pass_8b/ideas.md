# Divergence pass 8b: literature lens (what published daily/extreme emulators do that we do not), 2026-12-13

Method: read FACTS.md, RULES.md, CLAUDE.md Architecture, IDEAS.md headings, `docs/COMPONENTS_1213.md`, passes 2-7b; ran web searches (read-only). Caveat on evidence: the fetch of the Tebaldi 2020 full text failed (connection refused), so I have abstracts and snippets only. **I give no paper numbers I did not see.** Where a number would help (gain of a method on extremes), the honest answer is "not verified"; the sizes below are from our own cached quantities, not from the papers.

## 0. Bottom line (blunt)

- Almost every published idea for forced-response emulation of daily extremes is already inside our emulator, or is closed by a number in FACTS section 4. Our emulator is a STITCHES / time-shift hybrid with per-cell linear response (the form ClimateBench found hard to beat) plus QDM rain.
- Methods that **cannot** help in the time left: diffusion/generative emulators, MESMER/MESMER-X as such, STITCHES decade windows, Sippel/Wills dynamical adjustment, MBCn, kNN weather generators. Reasons per method in section 2.
- What is left from the literature is **two untested response-form items** (upper-tail quantile response of temperature; sub-monthly seasonal response) and a handful of free diagnostics. Together I expect +0.0003 to +0.002 on the board if everything goes right, and probably 0. Nothing here is a +0.01 lever. This agrees with 7b.
- Time budget: lite test 3-5 min; one native GPU hold-out (370+126, 40-60 min per notebook per CLAUDE.md, two sessions at once) fits before 12-14 evening only for ONE option, and only if the free count in idea 1 passes this evening.

## 1. Ban list respected (not proposed)

Pool/centring/start/size/weights (A5, A7, A11, A23, A31-A34, A39, A41); amp/tlevel/gearly/spread variants (A35, A40, A4h, asym); rain QDM/K_pr/centring/donor/smoothing (A16-A29, A43); slow/SO2/efficacy drivers (A38, A30); saturated-cell rules (A14/A15, zero-side mirror); path from the board (N3); A44 `tasder`, A45 source offset, A46 persistence and dry/wet slope counts; calendar-time mixing, warming rate as coordinate, volcanic exclusion, distance-capped K; order clamp (A37b); pass 7a/7b conclusions.

## 2. Literature, method by method

Format: mechanism / evidence / difference from ours / allowed / testable by 12-14.

**STITCHES** (Tebaldi, Snyder, Dorheim 2022, Earth Syst. Dyn. 13:1557, https://esd.copernicus.org/articles/13/1557/2022/). Mechanism: split a target GMST path into decade windows; for each, pick a real ESM window with the nearest warming level (and slope), concatenate. Evidence (abstract): no stitching artefacts for GMST in the great majority of cases; poor for accumulation over windows longer than a decade. Ours: we match single years by level and then *map* them by a fitted response, so we are strictly more flexible (STITCHES does no per-cell mapping). Contiguous windows only preserve multi-year autocorrelation; our truth noise is white (AR(1) 0.00-0.13, EXPERIMENTS 12-12 10:55) and "warming rate as coordinate" is at chance. Allowed: yes (ClimX data). Testable: not worth it. **Dead for us.**

**Time-shift vs pattern scaling for extreme indices** (Tebaldi, Armbruster, Engler, Link 2020, ERL 15:074006, https://www.osti.gov/pages/servlets/purl/1728606; Herger et al. 2015 GRL 42:3486 "Improved pattern scaling approaches", abstract only, not read). Mechanism: pattern scaling shifts means and so "significantly resizes" internal variability; time-shift reuses real years and keeps it. Evidence: both accurate relative to internal variability for many indices; they differ in variability. Ours: we shift the mean, scale log-spread, and keep template shape = time-shift plus a variance correction. Already beyond both. No new idea. Gap that remains in their framing: the *shape* of the response of the upper tail (see idea 1).

**MESMER / MESMER-M / MESMER-X** (Beusch et al. 2020; Nath et al. 2022 for the monthly harmonic model; Quilcaille et al. 2022 GRL for MESMER-X, https://pmc.ncbi.nlm.nih.gov/articles/PMC9541273; v1.0 package preprint https://egusphere.copernicus.org/preprints/2025/egusphere-2025-4917/egusphere-2025-4917.pdf). Mechanism: GMST-driven local mean (pattern scaling, then AR(1) plus spatial covariance for noise); MESMER-M gives monthly local response by harmonics of the seasonal cycle; MESMER-X fits a GEV (location/scale/shape) of annual maxima with covariates (GMST, optionally local variables). Evidence from snippets: GMST alone is the best complexity/skill compromise; MESMER-X reproduces TXx variability. Ours: the noise model (AR, covariance) is irrelevant because we average realizations and want the expected value; MESMER-X is an index-level model: **forbidden (N1b)** as a component. What transfers: (a) harmonic seasonal response (idea 2); (b) the finding that tails (GEV location/scale) need their own covariate dependence, i.e. a response that is not mean + scale (idea 1). Testable in lite for the transferred parts only.

**Generative/diffusion emulators** (DiffESM, Bassetti et al., JAMES 2024, https://arxiv.org/html/2409.11601v1: monthly-to-daily downscaling, errors comparable to inter-realization differences; ClimForGe NeurIPS 2025 https://neurips.cc/virtual/2025/poster/126981: forcing-conditioned daily CESM2). Mechanism: learn p(daily field | forcing/monthly mean). Evidence: realistic extreme statistics and spatial/temporal structure *per sample*. Why useless here: our score needs the expected index over realizations; a sample-realistic generator only adds noise we then average away, and with only 3 training SSPs plus hist (308 years) a diffusion model cannot extrapolate the forcing response better than a linear fit (ClimateBench-follow-up arXiv 2408.05288 reports linear regression beats deep nets on 3 of 4 variables, https://arxiv.org/pdf/2408.05288v2.pdf; my reading of the snippet, not verified in full). Also GPU hours and risk. **Blunt: cannot help by 12-14.**

**ClimateBench / aerosol-driven regional response** (Watson-Parris et al. 2022 JAMES, doi 10.1029/2021MS002954). Inputs there are *regional* aerosol/CO2/CH4 fields (EOF-reduced); ClimX gives only global forcing series. So the regional aerosol pattern route is blocked by the data, and our own tests (A2, A5, A38; 7b M6: aerosol composition < 10 % of the offset) agree. **Dead.**

**Quantile mapping variants** (QDM: Cannon, Sobie, Murdock 2015 J. Climate 28:6938; MBCn: Cannon 2018 Clim. Dyn. 50:31, https://link.springer.com/doi/10.1007/s00382-017-3580-6). QDM preserves the model's *change in each quantile* (additive for temperature, ratio for rain). We use it for rain (adopted, +0.0013 native 370) but for temperature use mean + log-spread (two moments). Temperature QDM = "full quantile mapping of temperature", listed "never tested" in COMPONENTS_1213 (one public notebook, "RB", does it with 29 levels and ridge on forcing predictors). MBCn is multivariate rank-structure repair for bias correction between a model and observations: we have no observation/model gap (emulating one model), so it does nothing for us. **QDM-T is the only live item (idea 1).** Closest closed neighbour: asymmetric spread (native +0.0002; lite on the current base 0.24460 / 0.06345 / 0.28209 vs reference 0.24464 / 0.06346 / 0.28166), which captures skew only through two half-spreads.

**Forced response from few realizations** (Sippel et al. 2019 J. Climate, ridge "dynamical adjustment", needs 3-5x fewer members, https://www.osti.gov/pages/biblio/1609295-uncovering-forced-climate-response-from-single-ensemble-member-using-statistical-learning; Wills et al. 2020, up to 10x fewer, https://staff.cgd.ucar.edu/cdeser/docs/wills.forced_climate_reponse.jclim20.pdf). Mechanism: regress out the circulation-driven part of local anomalies using psl/Z500 fields. Ours: pool-state offset is our dominant loss, so this looks attractive, but the closed item "circulation-adjusted centring: psl PCs explain median 17 %" (EXPERIMENTS 12-13 06:14) puts the upper bound at 17 % of a centring gain worth +0.0012, about +0.0002. The remaining offset is the edge extrapolation of the level response (7a), which dynamical adjustment does not touch. **Not worth a slot.**

**Conditional kNN weather generators** (Lall and Sharma 1996; Rajagopalan and Lall 1999; Sharif and Burn perturbation; climate-informed kNN of Armal et al.). Same family as ours (resample real days/years from nearest states) with the known fix "perturb to extrapolate", which is exactly our response mapping. **Nothing new.**

**Count/threshold indices near saturation, percentile indices with a fixed baseline.** I found no emulator paper that treats the saturation boundary; the literature emulates mean changes of indices and does not target bounded-count exactness. Our A14 (exact 365/364-day cells, board +0.00144) is already beyond published practice. The fixed-baseline percentile problem is handled because members use the truth's hist 1961-1990 thresholds (in-base share 0.2 % of build member-years; ETCCDI bootstrap in-base correction is irrelevant for 2015-2100). **Nothing to import.**

## 3. Ideas (8-12), ranked by expected gain x P(real) / cost

Typical-team probability = chance that a strong Kaggle team on this competition tries it.

### 1. Upper/lower-tail quantile response of tasmax/tasmin on top of mean + spread (QDM-T, tails only)
- **Mechanism:** hot extremes (TXx, SU, TR, WSDI) and cold extremes (TNn, FD, ID, CSDI) sit in the 0.95-0.999 / 0.001-0.05 quantiles of the seasonal distribution. The warming of those quantiles differs from mean + exp(log-sd) scaling when skewness or kurtosis changes (soil-moisture and snow feedbacks; MESMER-X's separate GEV location and scale dependence). Fit, per cell and month, the level slope of a few anomaly quantiles (e.g. 0.01, 0.05, 0.95, 0.99, 0.999) after the mean+spread mapping; apply as an extra additive piecewise-linear shift to template days by their anomaly rank; mean-zero in the bulk.
- **Rules:** daily-field edit; fit uses daily training fields only (RB-like). Allowed.
- **Typical-team P:** 0.10 (one public notebook already does a full-quantile form; most teams use mean shifts only).
- **Size:** prior +0.0003 to +0.0015 on the board (it targets TXx, TNn, WSDI, CSDI where the measured gap is largest; but asym spread, the nearest closed neighbour, gave only +0.0002 natively). My estimate: 25 % chance of >= +0.0005, 10 % of >= +0.001.
- **First test (free count, 30 min, lite, laptop):** per cell-month, residual of the pool's upper/lower quantile versus the *predicted* quantile from mean+spread mapping, regressed on level; report the share of the TXx/TNn variance of the held-out oracle error explained, on 370 and 126 separately. Then lite option `qtail=...` with off = bit-identical.
- **Kill:** free-count residual slope below 0.1 sd per K at the 0.99 quantile in more than 80 % of land cell-months, or lite sum (370+126) < +0.001 vs the 0.24464 / 0.06346 / 0.28166 line (A36 gate), or 585 below -0.0005.

### 2. Sub-monthly (harmonic or 2-week) seasonal response for threshold-crossing counts
- **Mechanism:** MESMER-M models the seasonal cycle by harmonics; GSL, FD, ID, SU, TR depend on the *date* the daily curve crosses 0/25/20 degC, i.e. on the response at the crossing day, not on the mid-month average. Monthly knots linearly interpolated blur a response that peaks over two weeks at the shoulder season. Fit 3-harmonic (or +-30-day window) slopes instead of 12 monthly means ("finer seasonal resolution": never tested, COMPONENTS item 8).
- **Rules:** daily-field edit, allowed.
- **Typical-team P:** 0.05.
- **Size:** +0.0002 to +0.0010 (calendar cells carry 54 % of GSL, FD/ID/SU/TR counts are ~0.2-0.4 each natively). 15 % chance of >= +0.0005.
- **First test (free count, 20 min):** on the lite pool, residual of daily-of-year slope (smoothed 15 days) minus interpolated monthly slope; take the variance share at days within +-10 of the 0 degC and 25 degC crossings. If the RMS of that residual is below 0.02 K per K-of-level, stop.
- **Kill:** share below 0.02 K/K, or lite sum < +0.001, or any of 370/126 below -0.0003.

### 3. Time-scale-aware level in the tails: hot-tail response referenced to the template's own seasonal anomaly, not the level (Herger-type scenario residual pattern)
Dropped: reduces to A46 and idea 1. Do not run separately.

### 4. Path-uncertainty integration (posterior-predictive mean over the warming level)
- **Mechanism:** the emulator is a plug-in at the point estimate of the level; the EV under path uncertainty (LOSO rmse 0.03-0.11 K) is the mean of the index over a level distribution. Spread members over level offsets drawn at fixed fractions (e.g. +-0.5 sigma).
- **Rules:** a fixed unweighted offset ensemble inside one emulator; allowed. It is not fitting to the board if sigma comes from LOSO.
- **P:** 0.05.
- **Size:** about +0.00001 to +0.0002. Reason: index curvature in level is small compared with the 0.36-0.44/K^2 score curvature; the score gain from integration is 0.5 x (index curvature) x sigma^2 x derivative terms, order sigma^2 = 0.002-0.01 K^2 times a few percent. Only count indices very near saturation have enough curvature, and A14 already fixes those.
- **First test:** free: compute the fast-engine index for the lite SSP3-7.0 hold-out at level shifts -0.1, 0, +0.1 K; the second difference sets the bound. **Kill** if the second difference times 0.01 K^2 is below 1e-4 in total units. Probably dies in 5 minutes.

### 5. Circulation-removed pool anomalies for centring (Sippel/Wills ridge)
- **Mechanism:** replace PC-based circulation adjustment by a ridge regression on the full psl/tas anomaly field to estimate each template year's non-forced part, then centre on the forced remainder.
- **P:** 0.03. **Size:** bounded by +0.0002 (17 % of the centring gain +0.0012; ridge on full fields may raise 17 % to 30 %, still +0.0004). **Kill:** lite centring-variant gain below half of the placebo/rotated control (A18 and A41 showed controls gain as much). I rank this low because 17 % was measured.

### 6. Hot-extreme moisture-feedback term from rain-deficit antecedents
Already A46 (b); not re-proposed.

### 7. Seasonal-cycle phase shift as an explicit response coordinate (MESMER-M harmonic phase)
- **Mechanism:** warming advances the seasonal cycle by a few days per K at mid-high latitudes; instead of a per-month slope, fit amplitude and phase of the 1st harmonic of the mean response, and shift days by the phase before adding the mean change. This is a restricted form of idea 2 with 2 parameters per cell instead of 12 or 29, so it is less noisy.
- **P:** 0.03. **Size:** +0.0001 to +0.0005, mostly GSL/FD/ID at high latitudes. **Test:** run only if idea 2's free count passes; phase estimate per cell from the pool in-sample. **Kill:** phase slope below 0.5 day per K in more than 90 % of cells at latitude > 45.

### 8. Cross-validated shrinkage of the *tail* slopes toward their regional median (empirical Bayes)
- **Mechanism:** the tail-quantile slopes of idea 1 are noisy (few extreme days per cell-month in 223-308 years, tail count ~ 0.01 x 31 x 308 ~ 100). Without shrinkage, idea 1 will lose to noise. Partial pooling over a 5x5 native box for the tail slopes only (not the mean slopes; smoothing of mean slopes is closed at +0.0002).
- **P:** 0.05. **Size:** only matters as the enabling detail for idea 1; in idea 1 build it in from the start. Not a separate run.

### 9. Direct reuse of the training scenarios' realized extremes as control variates (diagnostic only)
Index-level regression and calibration of emulator indices against training-scenario indices are N1b/diagnostics only (RULES); allowed in `research/`, nothing a submission reads. Could size idea 1's true effect: compare oracle-corrected index with tail-only correction. Included only as a measurement tool, no score gain.

### 10. Things that look attractive in the literature but I recommend not running
- Diffusion/generative emulation (ClimForGe, DiffESM): no EV benefit, no time.
- STITCHES decade-contiguous windows: noise is white; no benefit.
- MBCn / multivariate quantile mapping: no model-vs-observation gap exists.
- MESMER-X GEV fits for TXx/TNn: index-level model, forbidden (N1b).
- kNN/climate-informed weather generators: same family as the existing pool.
- Regional aerosol patterns (ClimateBench): ClimX has global forcing only.

Ideas actually worth running: 1 (with 8 built in), then 2 and 7 if its free count passes. Ideas 4 and 5 are 5-minute free checks to close them with a number.

## 4. Ranking (expected gain x P(real) / cost)

| Rank | Idea | E[gain] board | P(real) | Cost | Verdict |
|---|---|---|---|---|---|
| 1 | 1 (+8) tail-quantile response of temperature | +0.0005 | 0.25 | 30 min count + lite option + 1 native run | run the free count tonight |
| 2 | 2 sub-monthly seasonal response | +0.0003 | 0.15 | 20 min count, then option | run count after 1 |
| 3 | 7 phase shift | +0.0002 | 0.10 | after 2 | only if 2 passes |
| 4 | 5 full-field ridge circulation removal | +0.0002 | 0.10 | 1 h | probably skip |
| 5 | 4 path-uncertainty integration | +0.0001 | 0.20 | 5 min count | close with a number |

Everything else in sections 2 and 3.10 is not worth a GPU hour. Expected total from the live items: about +0.0005 on the board, with a 70 % chance of nothing. Given one upload per day and 2-3 days left, the free counts of ideas 1 and 2 (about 50 min on the laptop) are the whole recommendation.
