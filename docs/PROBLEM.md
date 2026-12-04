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
- Public/private split (whole period vs late years; unknown).
- Whether the truth's percentile thresholds use the full-res historical run (almost certainly; the code passes the historical dataset of the same resolution).
- Resampling real training days into SSP2-4.5 years is an emulator of daily fields and aggregates only by an unweighted mean of realizations. It reads as allowed, but if in doubt the organizers can be asked publicly on GitHub issues (the user's call).
