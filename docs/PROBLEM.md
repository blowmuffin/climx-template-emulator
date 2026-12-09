# PROBLEM.md — what the ClimX main track really asks, and what decides the score

Written 2026-12-05 from the five Kaggle pages (`docs/page_*.md`), the website FAQ (`docs/website.txt`), the dataset card (`docs/hf/README.md`), the official code (`external/ClimX`) and measurements on the lite training data (`research/ceiling.py`, `research/resolution_cost.py`, `research/regions.py`, `research/probe_full.py`). Measured numbers are on lite truth (12×18) scored with the official metric after NN upscaling.

## 1. The task in one paragraph
NorESM2-MM, one climate model, was run once (one realization, `r1i1p1f1`) for 1850–2014 and for four future scenarios. We get the daily output of the historical run and three scenarios (SSP1-2.6, 3-7.0, 5-8.5), plus the forcings (5 global greenhouse-gas series per year; 5 aerosol emission maps per month) of all four. For the fourth scenario, **SSP2-4.5**, we get only the forcings. We must produce SSP2-4.5 **daily** maps of `tas, tasmax, tasmin, pr` (the 7 variables are listed, but the 15 scored indices only use these 4), turn them into 15 annual extreme-index maps with the official code, and submit 86 years × 192 × 288 cells × 15 indices. The truth is the single NorESM2-MM SSP2-4.5 run.

## 2. Anatomy of the score
- For each index and each land cell: R² of our 86 annual values against the truth's, relative to the truth's own temporal variance. nNSE = R²/(2−R²); for small R² this is ≈ R²/2, at R² = 0 it is 0, and it never goes below −1.
- Cells: cos-latitude weighted mean within each of **46 AR6 land regions**; the regions are weighted **equally** (smallest 134 full-res cells, largest 5,652); the 15 indices are weighted equally. Ocean is not scored. Cells with truth variance ≤ 1e-6 are dropped (e.g. FD in the tropics, where it is always 0).
- **The truth is one noisy realization.** The best possible deterministic answer is the *expected* index given the forcing. Then MSE = (our bias)² + (truth's weather noise), and R² ≈ (signal share of the variance) − (bias² + trend error²) / variance. The noise share can never be recovered.
- **Bias is the enemy.** A per-cell mean that is off by one interannual standard deviation costs about 1 in R² for that cell. Predicting the right per-cell 86-year mean with no trend at all scores 0. Damping the trend toward the mean is cheap; exaggerating it is expensive.

## 3. How much is predictable (oracle ceilings, diagnostic only)
The oracle knows each cell's 21-year running mean of the truth (perfect forced trend plus a little noise, so it overstates the ceiling slightly). Lite grid:

| scenario | whole 2015–2100 | 2071–2100 only |
|---|---|---|
| SSP1-2.6 | 0.046 | 0.009 |
| SSP3-7.0 | 0.217 | 0.066 |
| SSP5-8.5 | 0.266 | 0.102 |

- SSP2-4.5 lies between SSP1-2.6 and SSP3-7.0 in forcing, so on the lite grid its ceiling is perhaps **0.10–0.15**. The LB top (0.1246) and the pack at 0.107–0.111 are therefore **close to the ceiling**: the competition is about the last few hundredths, and those come from getting the forced trend and the per-cell climate exactly right, not from fancy weather.
- Per index on SSP3-7.0 (ceiling): WSDI 0.61, TXx 0.45, SU 0.41, TR 0.40, FD 0.33, TNn 0.31, ID 0.27, GSL 0.14, R95p 0.08, CSDI 0.06, SDII 0.05, Rx5day 0.04, R10mm 0.04, CDD 0.03, CWD 0.02. **Seven temperature indices carry the score; the precipitation indices are nearly pure noise** (the most they can add is ~0.03 each, but bias can make them as low as −1). For them, the goal is *no harm*: an unbiased, nearly flat expected value.
- **If the private set is a block of late years** (the official helper's example is 2071+), the ceiling drops to 0.01–0.10 and the ranking becomes close to noise. The split is not stated anywhere (RULES.md); a model that is right over the whole period is the safe target.

## 4. Resolution decides everything (measured one level down)
On SSP3-7.0 lite truth, the perfect-trend oracle scores 0.217 at native 12×18. Block-averaged to 6×9 and NN-upscaled back, it scores **−0.404**. Every cell's long-term mean is now wrong, and with the right per-cell mean restored it still reaches only **+0.104**, because threshold indices (SU, TR, ID, GSL, FD) change at a rate that depends on each cell's own climate.
- **Consequence:** the starter workflow (lite model, NN upscaling to 192×288) is scored against full-resolution truth. It must lose heavily wherever terrain or coastlines make a full-res cell differ from its lite parent, which is almost everywhere. Ledger row 1 (B1 lite, predicted +0.08) was mis-founded: such a file would very likely score **negative**. B1 is withdrawn anyway.
- **Full-resolution daily fields are mandatory** for a competitive score. Lite stays useful for developing *methods* (the CV numbers on lite rank methods), never as the resolution of a submission.

## 5. The 15 indices exactly as the official code computes them
All annual (calendar year, 365-day noleap calendar; 2100 has 364 days in the files). `pr` arrives in kg m⁻² s⁻¹ and is converted to mm/day (×86400) where needed.

| index | definition in code | depends on |
|---|---|---|
| TXx | annual max of monthly max of `tasmax` (K) | tail of tasmax |
| TNn | annual min of monthly min of `tasmin` (K) | tail of tasmin |
| SU | days `tasmax` > 298.15 K | tasmax distribution near 25 °C |
| TR | days `tasmin` > 293.15 K | tasmin near 20 °C |
| FD | days `tasmin` < 273.15 K | tasmin near 0 °C |
| ID | days `tasmax` < 273.15 K | tasmax near 0 °C |
| WSDI | days in runs ≥ 6 days with `tasmax` > day-of-year 90th percentile of the **truth historical run 1961–1990** (5-day window); runs do not cross years | warming relative to 1961–90, persistence |
| CSDI | same with `tasmin` < 10th percentile | rare under warming (mostly 0) |
| GSL | xclim `growing_season_length`, `tas` > 5 °C (xclim defaults; northern-hemisphere logic) | tas seasonality |
| Rx5day | annual max of monthly max 5-day `pr` sum (mm) | pr tail + persistence |
| CDD / CWD | longest run of days with `pr` < / ≥ 1 mm/day | wet-day frequency, persistence |
| R95p | annual sum of `pr` on days above the day-of-year 95th percentile of **all** days (wet or dry) of the truth historical run 1961–1990 (mm) | pr tail |
| R10mm | days `pr` ≥ 10 mm/day | pr tail |
| SDII | mean `pr` on days ≥ 1 mm/day | wet-day intensity |

- The three percentile indices compare **our** days against the **truth's** 1961–1990 thresholds, so a bias in our daily climatology shows up directly (a +0.5 K bias in tasmax inflates WSDI strongly).
- Every count index is a nonlinear function of the daily distribution. Getting the mean of tasmax right is not enough: its variance, skew and day-to-day persistence near each threshold matter. This is why a daily-field emulator built from real model days (resampling, quantile mapping) has an edge over a smooth regression of daily means.

## 6. Rules that shape the design (from the FAQ, stricter than the Kaggle pages)
- Only the organizers' data. **No CMIP6 data and no models pretrained on other climate or weather data** (FAQ).
- **No model that outputs annual index maps, even as one component of a pipeline** (e.g. per-cell regressions of indices on global temperature, extreme-value fits to annual maxima). Such things are allowed only as internal diagnostics whose results enter nothing (all of `research/ceiling.py` is such a diagnostic). Fitted corrections go on the daily fields.
- Allowed: an unweighted mean of indices over **realizations of the same emulator**; training-scenario indices in losses, validation and model selection.
- Finalist reproducibility: one modern accelerator (≤ 80 GB) or equivalent CPU, ≤ 256 GB RAM, inference from test forcings to submission file within **24 h**, fixed seeds, score reproduced within a small tolerance. For non-neural pipelines, the fitted parameter files plus their code count as the weights.

## 7. Data access for full resolution
- Seven NetCDF-4 files on Hugging Face (`isp-uv-es/ClimX/full/`), 31.6–33.1 GB each (hist ×2, SSPs ×3), forcings 6.5 GB, SSP2-4.5 forcings 1.4 GB. **Chunking: one daily 192×288 map per chunk, gzip level 4.** So a single variable on selected days can be read with HTTP range requests (probe: header read in 3 s, ~1 MB). One variable for one scenario is about 4.7 GB compressed; `tas/tasmax/tasmin/pr` for hist + 3 SSPs is about 95 GB.
- The laptop's D: has ~60 GB free and must not be strained. The realistic path: a private Kaggle kernel (internet on) that streams the four variables and reduces them on the fly to compact statistics (per-cell daily climatology, quantiles, trends against the warming level), saved as kernel output. Final inference must also run there and stay within the 24 h / 256 GB limits.

## 8. What this means for the plan
1. **Full-resolution per-cell climatology right first.** It is where nearly all of the gap between a negative and a positive score lies.
2. **Forced change per cell from a global warming-level driver with memory** (B1's driver failed SSP1-2.6). Scale per-cell daily distributions with the warming level (and an aerosol term), learned from hist + 3 SSPs.
3. **Daily fields by quantile-mapping or resampling real model days**, so the threshold and spell indices see realistic distributions and persistence; **many realizations** averaged (the only allowed aggregation).
4. **Precipitation: do no harm.** Unbiased per-cell climatology, a modest trend; expect ~0.
5. Validate method choices on lite with both hold-outs (SSP1-2.6 is the tougher, low-signal case; SSP2-4.5 sits between), then confirm one full-res build on a held-out scenario before spending a submission.

## 9. Open questions
- Public/private split: **answered** (forum 756766, 11-09): the leaderboard is computed on the full SSP2-4.5 test set, no hidden split. The public score of a selected upload is its final score.
- Whether the truth's percentile thresholds use the full-res historical run (almost certainly; the code passes the historical dataset of the same resolution).
- Resampling real training days into SSP2-4.5 years is an emulator of daily fields and aggregates only by an unweighted mean of realizations. It reads as allowed, but if in doubt the organizers can be asked publicly on GitHub issues (the user's call).

## 10. Assumption register (12-09; re-read at every session start)
Grades: S scored on the board, T hold-out on training data, R reconstructed from scores or other numbers, N notebooks or forum, J judgement. A row graded R or J is re-tested before a second decision rests on it.

| # | Belief decisions rest on | Grade | What would break it | Last checked |
|---|---|---|---|---|
| 1 | The public board is the final ranking | N (organizer, 756766) | a contrary organizer post | 12-09 |
| 2 | Hold-out gains carry to the board one for one | S (centring: +0.0012 / +0.0004 on hold-outs, +0.0008 on the board) | a hold-out gain of 0.001 or more that loses on the board | 12-09 |
| 3 | A 0.1 K error of the warming path costs about 0.004 on a hold-out (curvature 0.36-0.44 per K^2 from the +-0.1 K runs of 12-05) and the linear driver cost 0.0075 on the board | T + S | lite runs with +-0.05 K at v7 settings (12-09) | 12-09 |
| 4 | From 3: the board's optimum lies between 0 and 0.12 K **below** our path. One board point cannot fix both the optimum and the curvature, and the linear path differs in shape too, so it is not identifiable. (F16's "-0.05..+0.02 K" was overstated.) Not usable: the path is closed for uploads (N3) | R | nothing we may test | 12-09 |
| 5 | Leave-one-scenario-out is the right validation | T for the level response; **J for sulphur and other second predictors**. SSP2-4.5 is inside the training scenarios in warming level but **not** in aerosols: from about 2045 it is warmer and cleaner than every training year at its level (sulphur term 2.6-2.8 against 12 and 7.8). SSP5-8.5 held out is the nearest mirror; SSP1-2.6 held out removes every clean-air year from the fit | **happened 12-09**: a placebo seed gains +0.00035 on SSP5-8.5 against the sulphur predictor's +0.00034; placebo sd 0.005. The mirror hold-out cannot resolve a second predictor at this size, and natively the gain is +0.0002. Template choice by level and log sulphur moves late SSP2-4.5 members to SSP1-2.6, not SSP5-8.5 | 12-09 14:02 (`cache/BUILD_v9_report.md`) |
| 6 | The emulator is at the expected-value ceiling; nothing above 0.105 is reachable fairly | **J** (was written as a finding on 12-08) | 76 teams above us; teams that asked careful rule questions sit at 0.1074-0.1077 with 23-30 uploads | open |
| 7 | The teams at 0.105-0.108 with 1-4 uploads use public index-blend files (not allowed) | J (the two best-scoring public notebooks are such blends; exact ties between teams) | nothing we can test | 12-09 |
| 8 | Much of a top team's margin is selection: board differences between equally valid variants are about 0.001-0.002, and the best of 30 uploads sits about 0.003 above the typical one | R | our own variants scoring within 0.0005 of each other | open; our remaining uploads measure it |
| 9 | Rain indices cannot contribute (sampling-noise floor, about -0.006 each) | T | an interior hold-out with a positive rain score | 12-08 |
| 10 | The excess per-cell offset of the temperature indices (worth about 0.005 on hold-outs) is internal variability of the truth | T north of 60 N (F17); **J elsewhere** (TR and WSDI offsets are in warm regions) | second predictors gaining on an interior hold-out | open |
