# Data audit of the full-resolution release (plans/AUDIT_full.md)

Written 12-08 15:54 IST by the build agent. Read only: nothing here changes a submission.

## How it was run
- Code: `research/audit_full.py` (all measurements; streams daily maps with h5py, the noleap calendar decoded by hand), `kernels/audit_body.py` (Kaggle wrapper: finds the full files, excludes the `subsampled` lite files, asserts 192 x 288, checks lat/lon against `rnNSE._LATS` and 1.25 deg longitudes, takes the land mask from the official metric at commit 142de09), `kernels/make.py: audit(slug, part, opt)`, `research/audit_report.py` (tables).
- Stage 1, lite dry run on the laptop (`.venv/Scripts/python.exe -P research/audit_full.py lite`, 17 s): 364-day 2014 and 2100 reproduced, annual global-mean tas equal to `cache/annual_lite.npz` to 1e-12 K.
- Stage 2, timing notebook `climx-audit-t` (hist2, first two years, every section on a reduced range): 497 s; about 2 s per variable-year per process, so no thinning was needed.
- Stage 3, three private CPU notebooks on the public mirror `dtdoww/climx-full-resolution-data` (4 processes each): `climx-audit-a` (hist1 + hist2 values, sections E, F, G, inventories of the two forcing files; 6,637 s, its VM read about 5x slower than the others), `climx-audit-b` (ssp126 + ssp370; 613 s), `climx-audit-c` (ssp585; 308 s). Results: `cache/audit/{a,b,c,t}/audit_*.json` (git-ignored), logs copied to `docs/audit/`, all tables in `cache/audit/tables_all.md` and in the appendix below.

**Read in full:** every daily value of all seven daily variables (tas, tasmax, tasmin, pr, huss, psl, sfcWind) in all five model-output files, every year, every cell (423 file-years x 7 variables, about 151 GB of compressed data); every forcing field of all seven files (G). **Sampled:** section D compares lite and full on every 6th day of one year per file (61 days, tas and pr); section E uses land cells only, the last year of hist2 and the first five years (1,825 days) of each SSP; section F uses land cells, 1961-1990, three variables. Nothing was thinned in C.

## A. Inventory
- Seven files, as documented: hist 1850-1931 (29.41 GB), hist 1932-2014 (29.74), ssp126 (30.87), ssp370 (30.85), ssp585 (30.83), forcings_all (6.02), test_forcings_ssp245 (1.28). Dataset names and global attributes are identical to the lite files of the same name.
- Daily variables in the five model files: tas, tasmax, tasmin, pr, huss, psl, sfcWind; float32, shape (1, time, 192, 288) with a leading `forcing_scenario` dimension of length 1, one chunk per daily map, gzip level 4 + shuffle, `_FillValue` NaN; units K, K, K, kg m-2 s-1, 1 (huss), Pa, m s-1.
- Forcings in every file: 5 annual greenhouse-gas series (CO2, CH4, N2O, CFC11eq, CF2CL2 `_LBC`, no units attribute) and 5 monthly emission maps (BC_AX, BC_N, OM_NI, SO2, SO4_PR, molecules cm-2 s-1). The hist files carry 1850-2014 forcing (165 years, 1,980 months) as float32; the SSP files carry 2015-2100 (86 years, 1,032 months) as float64. Both hist halves hold identical forcing.
- **No file contains SSP2-4.5 model output.** `test_forcings_ssp245.nc` and `forcings_all.nc` (scenarios ssp126, ssp245, ssp370, ssp585) hold only the ten forcing variables plus coordinates; they have a daily `time` axis of 31,389 steps but no daily variable.
- Global attributes: hist files say experiment historical, parent piControl, "Hybrid-restart from year 1200-01-01 of piControl". **All four SSP-era files (ssp126, ssp370, ssp585, forcings_all, test ssp245) carry the ssp126 file's global attributes** (experiment_id ssp126, same tracking_id, creation date 2019-12-24). Only `forcing_scenario` identifies the scenario. The values do differ (ssp585 warms to 291.4 K, ssp126 to 288.4 K), so this is copied metadata, not a mixed-up file.

## B. Axes
- lat (192, -90 to 90, ascending) and lon (288, 0 to 358.75 by 1.25) identical in all seven files and equal to the metric's grid (asserted).
- Time: noleap calendar, integer days "since ... 12:00", so every step is at noon. No gap, duplicate or backward step in any file.
- Day counts: every year has 365 days except **2014 (hist2) and 2100 (every SSP file, and the two forcing files' axes), both 364 days, missing 31 December**. No other short or long year. Same as the lite files (F8, F10).
- `time_year` in the hist files is in hours with steps of 8,748 / 8,760 / 8,772 h (mid-year stamps); `time_month` steps 28-31 days. Harmless.

## C. Values (all years, all cells)
- Non-finite values: 0. Values equal to the fill value: 0. Days whose whole map equals the previous day: 0, for every variable and file.
- Temperature consistency: tasmax < tasmin, tas > tasmax + 0.01 K, tas < tasmin - 0.01 K: **0 cell-days** in every file. The tightest cases are within float rounding (tasmax - tasmin >= +0.004 K; tas - tasmax <= -0.002 K).
- Precipitation: 0 negative values; exact zeros are 1.0-1.2 % of all cell-days; largest daily values 400 mm (hist1), 414 (hist2), 489 (ssp126), 477 (ssp370), 658 mm/day (ssp585, ocean at 3.3 N 171 E, 2080-10-31).
- Ranges are physical: tas 192.5-324.1 K (minima on the East Antarctic plateau, maxima in the Arabian peninsula / Indus region), tasmin down to 179.3 K (ssp126, 86 S, June 2018), tasmax up to 331.4 K (ssp585, 2099); huss 4e-7 to 0.036; psl 900-1074 hPa; sfcWind 0.09-34.5 m/s.
- Global means (cos-lat): tas 287.16 K (1850) -> 288.01 (2014) -> 288.43 / 290.57 / 291.40 K in 2100 for ssp126 / 370 / 585. Per-year values in the JSON.

## D. Consistency with earlier series and with the lite release
- Annual global-mean tas from this pass equals `cache/annual.npz` (built by `climx-annual` from the same files) to 1e-13 K in all 423 years.
- Against the lite series (`cache/annual_lite.npz`) the full series is warmer by +0.259 to +0.273 K on average per file (sd 0.003-0.007 K, largest 0.283 K), drifting about -0.014 K from hist1 to ssp585: the known weighting offset (EXPERIMENTS 12-05).
- **The lite field is exactly the unweighted mean of each 16 x 16 block of the full field**: rms difference 1.8e-5 K for tas and 2.5e-7 mm/day for pr (float32 rounding), correlation 1.000000, in all five files. Lite coordinates equal the block-mean coordinates exactly. A cos-lat-weighted block mean is off by 1.4 K rms, and the best single-cell sub-sample by 2.6 K (tas) and 4.2 mm/day (pr), so the lite release is neither weighted nor sub-sampled.

## E. Join between historical and the scenarios; separation of the runs (land cells, cos-lat weighted)
- The last historical day is 2014-12-30; the first SSP day is 2015-01-01, so the join is a two-day step. tas: rms(2015-01-01 - 2014-12-30) = 4.00 K against two-day steps within 2014 of median 3.18, p95 3.90 K; land-mean change -0.06 K. pr: 5.40 mm/day against a median two-day step of 6.80. So the join is ordinary weather (slightly above the 95th percentile for tas, which the missing 31 December explains); no jump in the mean. hist1 -> hist2 (1931-12-31 -> 1932-01-01): 3.18 K against neighbouring steps 2.64 median, 3.28 max: continuous.
- **The three SSP runs start almost identical and separate within two to four weeks.** rms difference between two runs' daily tas, as a share of its 2018-19 level (4.6-4.7 K): 0.013 on 1 January 2015, 0.06 on day 5, 0.21-0.23 on day 10, 0.55-0.84 on day 15, about 1 from day 20-30 on. The 7-day mean ratio passes 0.5 on day 13-15 and 0.9 on day 18-27. pr: 0.025 on day 0, 0.44-0.46 on day 10, ratio > 0.5 from day 11, > 0.9 from day 19-23. All three pairs behave the same, so SSP2-4.5 (same branch, same date) almost surely shares roughly the first two to three weeks of January 2015 with the training SSPs, and only that at daily resolution.

## F. Scored cells and base-period thresholds (hist2, 1961-1990, land cells)
- Metric mask: 27,871 land cells in 46 regions; region sizes 134 (code 41, eastern Australia) to 5,652 cells (code 44, East Antarctica, 20 % of all land cells but 1/46 of the score); West Antarctica (45) 1,494, code 28 (northern Asia, 65-82 N) 1,582.
- R95p threshold (95th percentile of all days, 5-day window, the official `percentile_doy` definition, Hyndman-Fan 8): **never zero** in any land cell and day of year. But it is below 0.1 mm/day on some day of year in 3,947 cells, below 1 mm/day on some day in 13,963 cells (half of the land), and below 1 mm/day on every day in 855 cells. Wet days (>= 1 mm) per year: median cell 98, 5th percentile 6.0, 1st percentile 0.6; 1,200 cells average fewer than 5 wet days a year; 27 cells are exactly dry on more than half of their days. In those cells R95p is the sum of drizzle above a sub-millimetre threshold.
- WSDI / CSDI thresholds (tasmax p90, tasmin p10): no degenerate threshold (p85-p95 spread never below 0.01 K; below 0.1 K on some day in 280 cells for tasmax, 107 for tasmin; no cell has more than 10 % of its base samples tied at the threshold). In 39 cells the tasmax p90 threshold sits within 0.05 K of 273.15 K on more than 30 days of the year (melting surfaces).

## G. Forcing fields
- Aerosol maps: monthly, 192 x 288, one map per chunk. forcings_all slices equal the per-scenario files exactly (max difference 0) for all ten variables and all four scenarios, including SSP2-4.5 against the test file. The full SSP2-4.5 test file has the same datasets as its lite version and nothing more.
- **2015 aerosol emissions are identical in all four scenarios** (first differing month: January 2016). Relative rms difference SSP2-4.5 vs the others grows 0.01-0.05 (2016) to 0.12-0.53 (2020); in SO2, SSP2-4.5 is closest to SSP1-2.6 (0.16 in 2020) and farthest from SSP3-7.0 (0.53). Greenhouse-gas series differ by float noise (relative 1e-7) in 2015-16 and diverge from 2017.
- **Two of the five aerosol fields are exact multiples of others, in every cell and month: SO4_PR = SO2 / 39 (ratio 0.0256410 +- 3e-9) and BC_N = 9 x BC_AX.** OM_NI / BC_AX varies (0.4-207), BC_AX / SO2 varies. So the five maps carry three independent fields.

## Surprises (against CLAUDE.md, docs/PROBLEM.md, LESSONS.md)
1. All SSP-era files, including the SSP2-4.5 test forcing, carry the ssp126 file's global attributes; only the `forcing_scenario` variable names the scenario.
2. SO4_PR = SO2/39 and BC_N = 9 BC_AX exactly: the "5 aerosol emission maps" (PROBLEM.md) are 3 independent fields.
3. Aerosol emissions are identical across all scenarios through December 2015; GHG nearly so through 2016.
4. The lite release is an exact unweighted 16 x 16 block mean (PROBLEM.md / CLAUDE.md say only "16x coarsened").
5. The SSP runs share only about the first two to three weeks of daily weather (LESSONS F9 speaks of the 2015 annual GMST; at daily scale the memory is weeks; what persists after January is the slow state, not the weather).
6. The data themselves are clean: no NaN, no fill values, no stuck days, no negative precipitation, no tasmax < tasmin, no calendar defect beyond the two known 364-day years. Nothing contradicts the docs.

## Could matter for the score
- **January 2015** (small, positive): the SSP2-4.5 truth almost surely follows the common weather of the three training runs for about the first 14-20 days. Using the training SSPs' own 1-20 January 2015 days (they are nearly identical) as the first days of every member is training data, within the rules, and fixes 2015 values of indices whose annual extreme often falls in early January (TNn, FD/ID, CSDI, Rx5day in some cells). One year of 86, a few indices: worth at most a few 1e-4; testable on the hold-outs with the same-year days of the other two SSPs.
- **Pool centring / "shared early anomaly"**: since the weather separates within weeks, any 2015-16 sharing beyond January must come from the slow state (ocean, snow), which the annual GMST shows (F9). No change suggested; it explains why the same-year share for 2016-19 did not help (12-08 GPU hold-outs).
- **R95p in dry cells** (could matter for any precipitation post-step): in 855-13,963 land cells the R95p threshold is a drizzle amount (< 1 mm/day). Any change to small precipitation values (clipping, quantile mapping of the low tail, float16 rounding of drizzle) moves R95p there. Our templates are real model days, so they keep drizzle; but the store's float16 mm/day encoding rounds 0.01-0.1 mm/day values to about 3 significant digits, harmless for thresholds of this size. Worth a check before any precipitation transform is adopted.
- **WSDI near melting surfaces** (39 cells): the tasmax threshold sits at 273.15 K; emulated tasmax that lacks the melt plateau (e.g. after an additive shift) will cross it far more often. A mean shift applied to template temperatures (ours: shift x0.9 + spread ratio) can move these plateau days across the threshold; the cells are few (0.14 % of land), so the expected effect is tiny.
- **Driver features**: the driver (`src/driver.py`) uses the SO2 series and, in some forms, BC_AX + BC_N; since SO4_PR and BC_N are fixed multiples, no information is lost and any model that regresses on all five maps is collinear by construction (no gain from adding SO4_PR or BC_N).
- **Lite CV proxy**: lite truth is an exact block mean of the full truth, so lite CV ranks methods on block-averaged fields, which damps daily extremes (rms tas difference to a single cell 2.6 K). This is consistent with F5 (resolution decides) and adds no new risk.
- Nothing in the data argues for a change of the submitted pipeline's calendar (364-day 2014 and 2100 confirmed at full resolution).

## Appendix: generated tables (research/audit_report.py on cache/audit/{a,b,c}/audit_*.json)

### A. Inventory

| file | GB | experiment_id | variant | parent / branch | daily vars | other vars |
|---|---|---|---|---|---|---|
| hist_train_1850_1931.nc | 29.41 | historical | r1i1p1f1 | piControl / 438000.0 | huss, pr, psl, sfcWind, tas, tasmax, tasmin | BC_AX, BC_N, CF2CL2_LBC, CFC11eq_LBC, CH4_LBC, CO2_LBC, N2O_LBC, OM_NI, SO2, SO4_PR, forcing_scenario, time_month, time_year |
| hist_train_1932_2014.nc | 29.74 | historical | r1i1p1f1 | piControl / 438000.0 | huss, pr, psl, sfcWind, tas, tasmax, tasmin | BC_AX, BC_N, CF2CL2_LBC, CFC11eq_LBC, CH4_LBC, CO2_LBC, N2O_LBC, OM_NI, SO2, SO4_PR, forcing_scenario, time_month, time_year |
| train_ssp126.nc | 30.87 | ssp126 | r1i1p1f1 | historical / 60225.0 | huss, pr, psl, sfcWind, tas, tasmax, tasmin | BC_AX, BC_N, CF2CL2_LBC, CFC11eq_LBC, CH4_LBC, CO2_LBC, N2O_LBC, OM_NI, SO2, SO4_PR, forcing_scenario, time_month, time_year |
| train_ssp370.nc | 30.85 | ssp126 | r1i1p1f1 | historical / 60225.0 | huss, pr, psl, sfcWind, tas, tasmax, tasmin | BC_AX, BC_N, CF2CL2_LBC, CFC11eq_LBC, CH4_LBC, CO2_LBC, N2O_LBC, OM_NI, SO2, SO4_PR, forcing_scenario, time_month, time_year |
| train_ssp585.nc | 30.83 | ssp126 | r1i1p1f1 | historical / 60225.0 | huss, pr, psl, sfcWind, tas, tasmax, tasmin | BC_AX, BC_N, CF2CL2_LBC, CFC11eq_LBC, CH4_LBC, CO2_LBC, N2O_LBC, OM_NI, SO2, SO4_PR, forcing_scenario, time_month, time_year |
| forcings_all.nc | 6.02 | ssp126 | r1i1p1f1 | historical / 60225.0 |  | BC_AX, BC_N, CF2CL2_LBC, CFC11eq_LBC, CH4_LBC, CO2_LBC, N2O_LBC, OM_NI, SO2, SO4_PR, forcing_scenario, time_month, time_year |
| test_forcings_ssp245.nc | 1.28 | ssp126 | r1i1p1f1 | historical / 60225.0 |  | BC_AX, BC_N, CF2CL2_LBC, CFC11eq_LBC, CH4_LBC, CO2_LBC, N2O_LBC, OM_NI, SO2, SO4_PR, forcing_scenario, time_month, time_year |

- `hist1` forcing_scenario = ['historical']
- `hist2` forcing_scenario = ['historical']
- `ssp126` forcing_scenario = ['ssp126']
- `ssp370` forcing_scenario = ['ssp370']
- `ssp585` forcing_scenario = ['ssp585']
- `forcings_all` forcing_scenario = ['ssp126', 'ssp245', 'ssp370', 'ssp585']
- `ssp245` forcing_scenario = ['ssp245']

| file | variable | shape | dtype | chunks | compression | _FillValue | units | long_name |
|---|---|---|---|---|---|---|---|---|
| hist1 | BC_AX | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_AX from AGRTRADOMSOLWSTSHP in anth |
| hist1 | BC_N | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_N from AGRTRADOMSOLWSTSHP in anthr |
| hist1 | CF2CL2_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist1 | CFC11eq_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist1 | CH4_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist1 | CO2_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist1 | N2O_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist1 | OM_NI | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of OM_NI from AGRTRADOMSOLWSTSHP in anth |
| hist1 | SO2 | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO2 from AGRTRADOMSOLWSTSHP in anthro |
| hist1 | SO4_PR | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO4_PR from AGRTRADOMSOLWSTSHP in ant |
| hist1 | forcing_scenario | [1] | object | None | None | - | - | - |
| hist1 | huss | [1, 29930, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | 1 | Near-Surface Specific Humidity |
| hist1 | lat | [192] | float64 | None | None | nan | degrees_north | Latitude |
| hist1 | lon | [288] | float64 | None | None | nan | degrees_east | Longitude |
| hist1 | pr | [1, 29930, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | kg m-2 s-1 | Precipitation |
| hist1 | psl | [1, 29930, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | Pa | Sea Level Pressure |
| hist1 | sfcWind | [1, 29930, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | m s-1 | Daily-Mean Near-Surface Wind Speed |
| hist1 | tas | [1, 29930, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Near-Surface Air Temperature |
| hist1 | tasmax | [1, 29930, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Maximum Near-Surface Air Temperature |
| hist1 | tasmin | [1, 29930, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Minimum Near-Surface Air Temperature |
| hist1 | time | [29930] | int64 | None | None | - | days since 1850-01-01 12:00:00.000000 | time |
| hist1 | time_month | [1980] | int64 | None | None | - | days since 1850-01-17 00:00:00.000000 | Time |
| hist1 | time_year | [165] | int64 | None | None | - | hours since 1850-07-02 12:00:00.000000 | - |
| hist2 | BC_AX | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_AX from AGRTRADOMSOLWSTSHP in anth |
| hist2 | BC_N | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_N from AGRTRADOMSOLWSTSHP in anthr |
| hist2 | CF2CL2_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist2 | CFC11eq_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist2 | CH4_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist2 | CO2_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist2 | N2O_LBC | [1, 165] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| hist2 | OM_NI | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of OM_NI from AGRTRADOMSOLWSTSHP in anth |
| hist2 | SO2 | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO2 from AGRTRADOMSOLWSTSHP in anthro |
| hist2 | SO4_PR | [1, 1980, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO4_PR from AGRTRADOMSOLWSTSHP in ant |
| hist2 | forcing_scenario | [1] | object | None | None | - | - | - |
| hist2 | huss | [1, 30294, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | 1 | Near-Surface Specific Humidity |
| hist2 | lat | [192] | float64 | None | None | nan | degrees_north | Latitude |
| hist2 | lon | [288] | float64 | None | None | nan | degrees_east | Longitude |
| hist2 | pr | [1, 30294, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | kg m-2 s-1 | Precipitation |
| hist2 | psl | [1, 30294, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | Pa | Sea Level Pressure |
| hist2 | sfcWind | [1, 30294, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | m s-1 | Daily-Mean Near-Surface Wind Speed |
| hist2 | tas | [1, 30294, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Near-Surface Air Temperature |
| hist2 | tasmax | [1, 30294, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Maximum Near-Surface Air Temperature |
| hist2 | tasmin | [1, 30294, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Minimum Near-Surface Air Temperature |
| hist2 | time | [30294] | int64 | None | None | - | days since 1932-01-01 12:00:00.000000 | time |
| hist2 | time_month | [1980] | int64 | None | None | - | days since 1850-01-17 00:00:00.000000 | Time |
| hist2 | time_year | [165] | int64 | None | None | - | hours since 1850-07-02 12:00:00.000000 | - |
| ssp126 | BC_AX | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_AX from AGRTRADOMSOLWSTSHP in anth |
| ssp126 | BC_N | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_N from AGRTRADOMSOLWSTSHP in anthr |
| ssp126 | CF2CL2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp126 | CFC11eq_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp126 | CH4_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp126 | CO2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp126 | N2O_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp126 | OM_NI | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of OM_NI from AGRTRADOMSOLWSTSHP in anth |
| ssp126 | SO2 | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO2 from AGRTRADOMSOLWSTSHP in anthro |
| ssp126 | SO4_PR | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO4_PR from AGRTRADOMSOLWSTSHP in ant |
| ssp126 | forcing_scenario | [1] | object | None | None | - | - | - |
| ssp126 | huss | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | 1 | Near-Surface Specific Humidity |
| ssp126 | lat | [192] | float64 | None | None | nan | degrees_north | Latitude |
| ssp126 | lon | [288] | float64 | None | None | nan | degrees_east | Longitude |
| ssp126 | pr | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | kg m-2 s-1 | Precipitation |
| ssp126 | psl | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | Pa | Sea Level Pressure |
| ssp126 | sfcWind | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | m s-1 | Daily-Mean Near-Surface Wind Speed |
| ssp126 | tas | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Near-Surface Air Temperature |
| ssp126 | tasmax | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Maximum Near-Surface Air Temperature |
| ssp126 | tasmin | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Minimum Near-Surface Air Temperature |
| ssp126 | time | [31389] | int64 | None | None | - | days since 2015-01-01 12:00:00.000000 | time |
| ssp126 | time_month | [1032] | int64 | None | None | - | days since 2015-01-15 00:00:00.000000 | - |
| ssp126 | time_year | [86] | int64 | None | None | - | days since 2015-07-02 12:00:00.000000 | - |
| ssp370 | BC_AX | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_AX from AGRTRADOMSOLWSTSHP in anth |
| ssp370 | BC_N | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_N from AGRTRADOMSOLWSTSHP in anthr |
| ssp370 | CF2CL2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp370 | CFC11eq_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp370 | CH4_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp370 | CO2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp370 | N2O_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp370 | OM_NI | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of OM_NI from AGRTRADOMSOLWSTSHP in anth |
| ssp370 | SO2 | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO2 from AGRTRADOMSOLWSTSHP in anthro |
| ssp370 | SO4_PR | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO4_PR from AGRTRADOMSOLWSTSHP in ant |
| ssp370 | forcing_scenario | [1] | object | None | None | - | - | - |
| ssp370 | huss | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | 1 | Near-Surface Specific Humidity |
| ssp370 | lat | [192] | float64 | None | None | nan | degrees_north | Latitude |
| ssp370 | lon | [288] | float64 | None | None | nan | degrees_east | Longitude |
| ssp370 | pr | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | kg m-2 s-1 | Precipitation |
| ssp370 | psl | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | Pa | Sea Level Pressure |
| ssp370 | sfcWind | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | m s-1 | Daily-Mean Near-Surface Wind Speed |
| ssp370 | tas | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Near-Surface Air Temperature |
| ssp370 | tasmax | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Maximum Near-Surface Air Temperature |
| ssp370 | tasmin | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Minimum Near-Surface Air Temperature |
| ssp370 | time | [31389] | int64 | None | None | - | days since 2015-01-01 12:00:00.000000 | time |
| ssp370 | time_month | [1032] | int64 | None | None | - | days since 2015-01-15 00:00:00.000000 | - |
| ssp370 | time_year | [86] | int64 | None | None | - | days since 2015-07-02 12:00:00.000000 | - |
| ssp585 | BC_AX | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_AX from AGRTRADOMSOLWSTSHP in anth |
| ssp585 | BC_N | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_N from AGRTRADOMSOLWSTSHP in anthr |
| ssp585 | CF2CL2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp585 | CFC11eq_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp585 | CH4_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp585 | CO2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp585 | N2O_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp585 | OM_NI | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of OM_NI from AGRTRADOMSOLWSTSHP in anth |
| ssp585 | SO2 | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO2 from AGRTRADOMSOLWSTSHP in anthro |
| ssp585 | SO4_PR | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO4_PR from AGRTRADOMSOLWSTSHP in ant |
| ssp585 | forcing_scenario | [1] | object | None | None | - | - | - |
| ssp585 | huss | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | 1 | Near-Surface Specific Humidity |
| ssp585 | lat | [192] | float64 | None | None | nan | degrees_north | Latitude |
| ssp585 | lon | [288] | float64 | None | None | nan | degrees_east | Longitude |
| ssp585 | pr | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | kg m-2 s-1 | Precipitation |
| ssp585 | psl | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | Pa | Sea Level Pressure |
| ssp585 | sfcWind | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | m s-1 | Daily-Mean Near-Surface Wind Speed |
| ssp585 | tas | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Near-Surface Air Temperature |
| ssp585 | tasmax | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Maximum Near-Surface Air Temperature |
| ssp585 | tasmin | [1, 31389, 192, 288] | float32 | [1, 1, 192, 288] | gzip4+shuffle | nan | K | Daily Minimum Near-Surface Air Temperature |
| ssp585 | time | [31389] | int64 | None | None | - | days since 2015-01-01 12:00:00.000000 | time |
| ssp585 | time_month | [1032] | int64 | None | None | - | days since 2015-01-15 00:00:00.000000 | - |
| ssp585 | time_year | [86] | int64 | None | None | - | days since 2015-07-02 12:00:00.000000 | - |
| forcings_all | BC_AX | [4, 1032, 192, 288] | float64 | [4, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_AX from AGRTRADOMSOLWSTSHP in anth |
| forcings_all | BC_N | [4, 1032, 192, 288] | float64 | [4, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_N from AGRTRADOMSOLWSTSHP in anthr |
| forcings_all | CF2CL2_LBC | [4, 86] | float32 | [4, 1] | gzip4+shuffle | nan | - | - |
| forcings_all | CFC11eq_LBC | [4, 86] | float32 | [4, 1] | gzip4+shuffle | nan | - | - |
| forcings_all | CH4_LBC | [4, 86] | float32 | [4, 1] | gzip4+shuffle | nan | - | - |
| forcings_all | CO2_LBC | [4, 86] | float32 | [4, 1] | gzip4+shuffle | nan | - | - |
| forcings_all | N2O_LBC | [4, 86] | float32 | [4, 1] | gzip4+shuffle | nan | - | - |
| forcings_all | OM_NI | [4, 1032, 192, 288] | float64 | [4, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of OM_NI from AGRTRADOMSOLWSTSHP in anth |
| forcings_all | SO2 | [4, 1032, 192, 288] | float64 | [4, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO2 from AGRTRADOMSOLWSTSHP in anthro |
| forcings_all | SO4_PR | [4, 1032, 192, 288] | float64 | [4, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO4_PR from AGRTRADOMSOLWSTSHP in ant |
| forcings_all | forcing_scenario | [4] | object | None | None | - | - | - |
| forcings_all | lat | [192] | float64 | None | None | nan | degrees_north | Latitude |
| forcings_all | lon | [288] | float64 | None | None | nan | degrees_east | Longitude |
| forcings_all | time | [31389] | int64 | None | None | - | days since 2015-01-01 12:00:00.000000 | time |
| forcings_all | time_month | [1032] | int64 | None | None | - | days since 2015-01-15 00:00:00.000000 | - |
| forcings_all | time_year | [86] | int64 | None | None | - | days since 2015-07-02 12:00:00.000000 | - |
| ssp245 | BC_AX | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_AX from AGRTRADOMSOLWSTSHP in anth |
| ssp245 | BC_N | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of BC_N from AGRTRADOMSOLWSTSHP in anthr |
| ssp245 | CF2CL2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp245 | CFC11eq_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp245 | CH4_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp245 | CO2_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp245 | N2O_LBC | [1, 86] | float32 | [1, 1] | gzip4+shuffle | nan | - | - |
| ssp245 | OM_NI | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of OM_NI from AGRTRADOMSOLWSTSHP in anth |
| ssp245 | SO2 | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO2 from AGRTRADOMSOLWSTSHP in anthro |
| ssp245 | SO4_PR | [1, 1032, 192, 288] | float64 | [1, 1, 192, 288] | gzip4+shuffle | nan | molecules cm-2 s-1 | Emissions of SO4_PR from AGRTRADOMSOLWSTSHP in ant |
| ssp245 | forcing_scenario | [1] | object | None | None | - | - | - |
| ssp245 | lat | [192] | float64 | None | None | nan | degrees_north | Latitude |
| ssp245 | lon | [288] | float64 | None | None | nan | degrees_east | Longitude |
| ssp245 | time | [31389] | int64 | None | None | - | days since 2015-01-01 12:00:00.000000 | time |
| ssp245 | time_month | [1032] | int64 | None | None | - | days since 2015-01-15 00:00:00.000000 | - |
| ssp245 | time_year | [86] | int64 | None | None | - | days since 2015-07-02 12:00:00.000000 | - |

### B. Axes

| file | first | last | steps | years | years not 365 days (missing) | gaps | dups | calendar | time of day |
|---|---|---|---|---|---|---|---|---|---|
| hist1 | 1850-01-01 | 1931-12-31 | 29,930 | 82 | none | 0 | 0 | noleap | [0.5] |
| hist2 | 1932-01-01 | 2014-12-30 | 30,294 | 83 | 2014: 364 (2014-12-31) | 0 | 0 | noleap | [0.5] |
| ssp126 | 2015-01-01 | 2100-12-30 | 31,389 | 86 | 2100: 364 (2100-12-31) | 0 | 0 | noleap | [0.5] |
| ssp370 | 2015-01-01 | 2100-12-30 | 31,389 | 86 | 2100: 364 (2100-12-31) | 0 | 0 | noleap | [0.5] |
| ssp585 | 2015-01-01 | 2100-12-30 | 31,389 | 86 | 2100: 364 (2100-12-31) | 0 | 0 | noleap | [0.5] |
| forcings_all | 2015-01-01 | 2100-12-30 | 31,389 | 86 | 2100: 364 (2100-12-31) | 0 | 0 | noleap | [0.5] |
| ssp245 | 2015-01-01 | 2100-12-30 | 31,389 | 86 | 2100: 364 (2100-12-31) | 0 | 0 | noleap | [0.5] |

lat equal across files: True; lon equal: True; lat[0], lat[-1] = -90.0000, 90.0000; lon[0], lon[-1] = 0.0, 358.75

### C. Values (all years read unless stated)

| file | var | years read | non-finite | fill | stuck days | min (where) | max (where) | global mean first -> last year |
|---|---|---|---|---|---|---|---|---|
| hist1 | tas | 82 (1850-1931) | 0 | 0 | 0 | 192.7 (1863-08-01, -75.86N, 113.75E) | 317.8 (1855-06-30, 26.86N, 80.00E) | 287.16 -> 287.28 |
| hist1 | tasmax | 82 (1850-1931) | 0 | 0 | 0 | 193.9 (1863-08-01, -75.86N, 112.50E) | 326.3 (1866-06-24, 27.80N, 68.75E) | 288.98 -> 289.1 |
| hist1 | tasmin | 82 (1850-1931) | 0 | 0 | 0 | 185.4 (1866-04-20, -88.12N, 265.00E) | 312.8 (1855-06-29, 26.86N, 80.00E) | 285.43 -> 285.58 |
| hist1 | pr | 82 (1850-1931) | 0 | 0 | 0 | 0 (1850-01-01, -29.69N, 137.50E) | 0.004635 (1921-10-08, 15.55N, 116.25E) | 3.3151e-05 -> 3.3237e-05 |
| hist1 | huss | 82 (1850-1931) | 0 | 0 | 0 | 5.333e-07 (1877-10-05, -88.12N, 120.00E) | 0.02744 (1855-06-16, 19.32N, 86.25E) | 0.0097152 -> 0.0097878 |
| hist1 | psl | 82 (1850-1931) | 0 | 0 | 0 | 9e+04 (1918-08-13, -65.50N, 30.00E) | 1.072e+05 (1897-01-01, 81.52N, 145.00E) | 1.0113e+05 -> 1.0113e+05 |
| hist1 | sfcWind | 82 (1850-1931) | 0 | 0 | 0 | 0.09356 (1902-01-05, 82.46N, 128.75E) | 33.38 (1890-01-23, 65.50N, 330.00E) | 6.1715 -> 6.1884 |
| hist2 | tas | 83 (1932-2014) | 0 | 0 | 0 | 192.5 (2008-08-27, -75.86N, 115.00E) | 317.4 (1979-06-25, 27.80N, 68.75E) | 286.92 -> 288.01 |
| hist2 | tasmax | 83 (1932-2014) | 0 | 0 | 0 | 193.6 (2008-08-27, -75.86N, 115.00E) | 326.5 (1979-06-26, 27.80N, 68.75E) | 288.74 -> 289.81 |
| hist2 | tasmin | 83 (1932-2014) | 0 | 0 | 0 | 191.9 (2008-08-27, -75.86N, 115.00E) | 313 (2004-06-24, 23.09N, 87.50E) | 285.21 -> 286.31 |
| hist2 | pr | 83 (1932-2014) | 0 | 0 | 0 | 0 (1932-01-01, -30.63N, 147.50E) | 0.00479 (2003-07-01, 26.86N, 91.25E) | 3.2696e-05 -> 3.3276e-05 |
| hist2 | huss | 83 (1932-2014) | 0 | 0 | 0 | 5.501e-07 (1952-05-12, -74.92N, 117.50E) | 0.02859 (2005-06-21, 20.26N, 87.50E) | 0.009547 -> 0.010287 |
| hist2 | psl | 83 (1932-2014) | 0 | 0 | 0 | 9.066e+04 (1956-09-04, -68.32N, 241.25E) | 1.074e+05 (1984-01-03, 82.46N, 162.50E) | 1.0112e+05 -> 1.0114e+05 |
| hist2 | sfcWind | 83 (1932-2014) | 0 | 0 | 0 | 0.08684 (1948-05-13, 90.00N, 25.00E) | 33.42 (1942-02-04, 73.04N, 343.75E) | 6.2047 -> 6.1606 |
| ssp126 | tas | 86 (2015-2100) | 0 | 0 | 0 | 194.9 (2054-08-21, -75.86N, 116.25E) | 320.8 (2074-07-28, 30.63N, 47.50E) | 288.16 -> 288.43 |
| ssp126 | tasmax | 86 (2015-2100) | 0 | 0 | 0 | 195.6 (2054-08-21, -75.86N, 116.25E) | 327.8 (2064-06-05, 25.92N, 58.75E) | 289.96 -> 290.25 |
| ssp126 | tasmin | 86 (2015-2100) | 0 | 0 | 0 | 179.3 (2018-06-09, -86.23N, 280.00E) | 314.9 (2044-07-02, 25.92N, 81.25E) | 286.47 -> 286.73 |
| ssp126 | pr | 86 (2015-2100) | 0 | 0 | 0 | 0 (2015-01-01, -23.09N, 141.25E) | 0.005657 (2029-08-13, 25.92N, 91.25E) | 3.3216e-05 -> 3.3739e-05 |
| ssp126 | huss | 86 (2015-2100) | 0 | 0 | 0 | 4.342e-07 (2057-08-13, -88.12N, 111.25E) | 0.03207 (2055-08-06, 29.69N, 48.75E) | 0.010354 -> 0.010492 |
| ssp126 | psl | 86 (2015-2100) | 0 | 0 | 0 | 9.047e+04 (2017-09-14, -69.27N, 273.75E) | 1.072e+05 (2054-01-24, 68.32N, 162.50E) | 1.0114e+05 -> 1.0114e+05 |
| ssp126 | sfcWind | 86 (2015-2100) | 0 | 0 | 0 | 0.0969 (2071-07-26, 83.40N, 338.75E) | 33.66 (2038-09-25, -70.21N, 6.25E) | 6.1882 -> 6.1595 |
| ssp370 | tas | 86 (2015-2100) | 0 | 0 | 0 | 193.9 (2061-08-17, -75.86N, 118.75E) | 323.1 (2096-08-15, 31.57N, 46.25E) | 288.08 -> 290.57 |
| ssp370 | tasmax | 86 (2015-2100) | 0 | 0 | 0 | 194.9 (2061-08-17, -75.86N, 120.00E) | 330.3 (2089-06-29, 30.63N, 72.50E) | 289.89 -> 292.38 |
| ssp370 | tasmin | 86 (2015-2100) | 0 | 0 | 0 | 183.2 (2036-08-27, -78.69N, 181.25E) | 316.4 (2099-06-26, 24.03N, 87.50E) | 286.38 -> 288.89 |
| ssp370 | pr | 86 (2015-2100) | 0 | 0 | 0 | 0 (2015-01-01, -23.09N, 141.25E) | 0.00552 (2082-01-22, 10.84N, 146.25E) | 3.33e-05 -> 3.4098e-05 |
| ssp370 | huss | 86 (2015-2100) | 0 | 0 | 0 | 5.755e-07 (2062-08-10, -88.12N, 97.50E) | 0.03355 (2091-07-18, 26.86N, 51.25E) | 0.010326 -> 0.011875 |
| ssp370 | psl | 86 (2015-2100) | 0 | 0 | 0 | 9.017e+04 (2068-06-05, -72.09N, 236.25E) | 1.073e+05 (2026-01-11, 62.67N, 225.00E) | 1.0114e+05 -> 1.0117e+05 |
| ssp370 | sfcWind | 86 (2015-2100) | 0 | 0 | 0 | 0.09552 (2032-01-21, 74.92N, 203.75E) | 33.11 (2089-08-26, -69.27N, 170.00E) | 6.1794 -> 6.1261 |
| ssp585 | tas | 86 (2015-2100) | 0 | 0 | 0 | 193.5 (2017-06-27, -79.63N, 43.75E) | 324.1 (2096-07-21, 31.57N, 46.25E) | 288.09 -> 291.4 |
| ssp585 | tasmax | 86 (2015-2100) | 0 | 0 | 0 | 194.3 (2017-06-27, -79.63N, 43.75E) | 331.4 (2099-07-15, 27.80N, 68.75E) | 289.89 -> 293.2 |
| ssp585 | tasmin | 86 (2015-2100) | 0 | 0 | 0 | 191.4 (2064-08-21, -89.06N, 142.50E) | 318 (2096-07-24, 31.57N, 46.25E) | 286.41 -> 289.73 |
| ssp585 | pr | 86 (2015-2100) | 0 | 0 | 0 | 0 (2015-01-01, -23.09N, 141.25E) | 0.007615 (2080-10-31, 3.30N, 171.25E) | 3.3253e-05 -> 3.4717e-05 |
| ssp585 | huss | 86 (2015-2100) | 0 | 0 | 0 | 5.293e-07 (2043-04-20, -86.23N, 98.75E) | 0.036 (2098-07-30, 24.97N, 53.75E) | 0.010329 -> 0.012481 |
| ssp585 | psl | 86 (2015-2100) | 0 | 0 | 0 | 9.03e+04 (2075-07-29, -67.38N, 323.75E) | 1.072e+05 (2060-03-13, 85.29N, 166.25E) | 1.0114e+05 -> 1.0118e+05 |
| ssp585 | sfcWind | 86 (2015-2100) | 0 | 0 | 0 | 0.08753 (2026-02-19, 83.40N, 171.25E) | 34.51 (2031-03-09, 67.38N, 333.75E) | 6.1511 -> 6.1144 |

Precipitation:

| file | negative values | most negative (kg m-2 s-1) | largest daily (mm/day, where) | share of exact zeros |
|---|---|---|---|---|
| hist1 | 0 | 0 | 400.5 (1921-10-08, 15.55N, 116.25E) | 0.0102 |
| hist2 | 0 | 0 | 413.9 (2003-07-01, 26.86N, 91.25E) | 0.0104 |
| ssp126 | 0 | 0 | 488.7 (2029-08-13, 25.92N, 91.25E) | 0.0111 |
| ssp370 | 0 | 0 | 477.0 (2082-01-22, 10.84N, 146.25E) | 0.0120 |
| ssp585 | 0 | 0 | 657.9 (2080-10-31, 3.30N, 171.25E) | 0.0123 |

Temperature consistency (counts of cell-days over all years; tolerance 0.01 K unless stated):

| file | tasmax<tasmin | ... by >0.1 K | ... on land | tas>tasmax | ... by >0.5 K | tas<tasmin | ... by >0.5 K | worst tasmax-tasmin | worst tas-tasmax | worst tasmin-tas |
|---|---|---|---|---|---|---|---|---|---|---|
| hist1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.005 | -0.003 | -0.002 |
| hist2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | -0.002 | -0.002 |
| ssp126 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.005 | -0.003 | -0.002 |
| ssp370 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.004 | -0.002 | -0.002 |
| ssp585 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.006 | -0.003 | -0.002 |

### D. Consistency with earlier series and with the lite release

| file | years | max abs diff vs cache/annual.npz G_ (K) | mean diff vs annual_lite.npz G_ (K) | sd of that diff | max abs |
|---|---|---|---|---|---|
| hist1 | 82 | 1.14e-13 | +0.2731 | 0.0033 | 0.2830 |
| hist2 | 83 | 1.14e-13 | +0.2707 | 0.0036 | 0.2792 |
| ssp126 | 86 | 1.14e-13 | +0.2653 | 0.0030 | 0.2719 |
| ssp370 | 86 | 1.14e-13 | +0.2612 | 0.0056 | 0.2758 |
| ssp585 | 86 | 5.68e-14 | +0.2594 | 0.0070 | 0.2719 |

Lite field against the full field (sample days of one year per file):

| file | year | var | lite coords = block-mean coords | block mean rms / corr | cos-lat block mean rms | best sub-sample (offset) rms / corr |
|---|---|---|---|---|---|---|
| hist1 | 1890 | tas | lat 0.0e+00, lon 0.0e+00 | 1.8e-05 / 1.000000 | 1.41 | 2.63 / 0.9926 ([7, 8]) |
| hist1 | 1890 | pr | lat 0.0e+00, lon 0.0e+00 | 2.39e-07 / 1.000000 | 0.156 | 4.24 / 0.5797 ([4, 6]) |
| hist2 | 1975 | tas | lat 0.0e+00, lon 0.0e+00 | 1.8e-05 / 1.000000 | 1.41 | 2.65 / 0.9927 ([7, 8]) |
| hist2 | 1975 | pr | lat 0.0e+00, lon 0.0e+00 | 2.48e-07 / 1.000000 | 0.177 | 4.21 / 0.5697 ([12, 7]) |
| ssp126 | 2057 | tas | lat 0.0e+00, lon 0.0e+00 | 1.83e-05 / 1.000000 | 1.41 | 2.59 / 0.9927 ([7, 8]) |
| ssp126 | 2057 | pr | lat 0.0e+00, lon 0.0e+00 | 2.55e-07 / 1.000000 | 0.191 | 4.19 / 0.6658 ([9, 6]) |
| ssp370 | 2057 | tas | lat 0.0e+00, lon 0.0e+00 | 1.83e-05 / 1.000000 | 1.37 | 2.58 / 0.9927 ([8, 8]) |
| ssp370 | 2057 | pr | lat 0.0e+00, lon 0.0e+00 | 2.57e-07 / 1.000000 | 0.211 | 4.31 / 0.6411 ([6, 8]) |
| ssp585 | 2057 | tas | lat 0.0e+00, lon 0.0e+00 | 1.85e-05 / 1.000000 | 1.38 | 2.53 / 0.9928 ([7, 8]) |
| ssp585 | 2057 | pr | lat 0.0e+00, lon 0.0e+00 | 2.53e-07 / 1.000000 | 0.198 | 4.21 / 0.6125 ([11, 8]) |
(pr in mm/day)

### E. Join between historical and the scenarios; separation of the three runs

**tas** (land, cos-lat weighted rms, K). Last historical day 2014-12-30. Day-to-day step in the last historical year: median 2.197, p95 2.707, max 2.980; two-day step: median 3.176, p95 3.898.

| scenario | first day | rms(first SSP day - last hist day) | land-mean jump | SSP daily step median / p95 | steps into 1 Jan (2016...) |
|---|---|---|---|---|---|
| ssp126 | 2015-01-01 | 4.002 | -0.060 | 2.224 / 2.770 | 2.556, 2.373, 2.873, 2.301 |
| ssp370 | 2015-01-01 | 4.002 | -0.061 | 2.252 / 2.892 | 2.535, 2.561, 2.395, 2.343 |
| ssp585 | 2015-01-01 | 4.001 | -0.060 | 2.199 / 2.694 | 2.109, 2.194, 2.570, 2.178 |

| pair | identical first days | long-run rms | ratio day 0 / 1 / 2 / 5 / 10 / 15 / 20 / 30 / 60 / 365 | first day 7-day ratio > 0.5 / > 0.9 |
|---|---|---|---|---|
| ssp126-ssp370 | 0 | 4.744 | 0.013 / 0.025 / 0.035 / 0.059 / 0.214 / 0.819 / 0.957 / 0.927 / 1.105 / 0.932 | 13 / 19 |
| ssp126-ssp585 | 0 | 4.596 | 0.013 / 0.025 / 0.036 / 0.059 / 0.210 / 0.548 / 0.819 / 0.931 / 1.022 / 1.342 | 15 / 27 |
| ssp370-ssp585 | 0 | 4.706 | 0.013 / 0.024 / 0.035 / 0.060 / 0.230 / 0.838 / 0.982 / 1.101 / 1.098 / 1.282 | 13 / 18 |

**pr** (land, cos-lat weighted rms, mm/day). Last historical day 2014-12-30. Day-to-day step in the last historical year: median 5.616, p95 6.757, max 7.322; two-day step: median 6.796, p95 8.143.

| scenario | first day | rms(first SSP day - last hist day) | land-mean jump | SSP daily step median / p95 | steps into 1 Jan (2016...) |
|---|---|---|---|---|---|
| ssp126 | 2015-01-01 | 5.403 | -0.248 | 5.742 / 6.922 | 6.301, 6.226, 5.577, 6.242 |
| ssp370 | 2015-01-01 | 5.405 | -0.247 | 5.734 / 6.913 | 5.556, 5.936, 5.593, 5.410 |
| ssp585 | 2015-01-01 | 5.406 | -0.250 | 5.678 / 6.849 | 5.519, 5.443, 5.659, 5.774 |

| pair | identical first days | long-run rms | ratio day 0 / 1 / 2 / 5 / 10 / 15 / 20 / 30 / 60 / 365 | first day 7-day ratio > 0.5 / > 0.9 |
|---|---|---|---|---|
| ssp126-ssp370 | 0 | 7.598 | 0.025 / 0.078 / 0.128 / 0.208 / 0.438 / 0.939 / 0.789 / 0.806 / 0.855 / 1.093 | 11 / 23 |
| ssp126-ssp585 | 0 | 7.504 | 0.023 / 0.073 / 0.112 / 0.234 / 0.461 / 0.831 / 0.852 / 0.767 / 0.855 / 1.201 | 11 / 19 |
| ssp370-ssp585 | 0 | 7.627 | 0.026 / 0.075 / 0.118 / 0.230 / 0.464 / 0.848 / 0.851 / 0.769 / 0.889 / 1.071 | 11 / 21 |

hist1 -> hist2 (1931-12-31 -> 1932-01-01): tas step rms 3.183 K against median 2.641, max 3.282 of the 58 neighbouring steps.

### F. Scored cells and base-period thresholds

Base period [1961, 1990], land cells 27,871, regions 46. Cells per region: 0:1175, 1:1194, 2:1218, 3:298, 4:266, 5:491, 6:245, 7:273, 8:224, 9:219, 10:365, 11:252, 12:224, 13:210, 14:396, 15:269, 16:753, 17:407, 18:336, 19:640, 20:726, 21:309, 22:361, 23:264, 24:208, 25:378, 26:281, 27:173, 28:1582, 29:504, 30:672, 31:633, 32:488, 33:265, 34:185, 35:766, 36:258, 37:396, 38:1146, 39:360, 40:315, 41:134, 42:446, 43:420, 44:5652, 45:1494

```
pr {"quantiles": [90, 95, 99], "cells_p95_zero_any_doy": 0, "cells_p95_zero_all_doy": 0, "cells_p95_lt_0p1mm_any": 3947, "cells_p95_lt_1mm_any": 13963, "cells_p95_lt_1mm_all": 855, "celldoy_p95_zero_frac": 0.0, "wetdays_ge1mm_per_year_quantiles": {"0": 0.03333333333333333, "1": 0.6333333333333333, "5": 5.966666666666667, "50": 98.06666666666666}, "cells_lt_5_wetdays_per_year": 1200, "cells_with_exact_zero_days_frac_gt_50pct": 27, "neg_values": 0, "worst_cells_p95_zero_doys": [], "regions_with_p95_zero_cells": {}}
tasmax {"quantiles": [85, 90, 95], "celldoy_spread_lt_0p01K": 0, "celldoy_spread_lt_0p1K": 655, "cells_any_doy_spread_lt_0p01K": 0, "cells_any_doy_spread_lt_0p1K": 280, "spread_quantiles_K": {"0": 0.0443115234375, "0.1": 0.151275634765625, "1": 0.234039306640625, "50": 1.712158203125}, "cells_max_tie_share_gt_10pct": 0, "most_common_value_near_273K_cells": 39, "worst_cells_flat_doys": []}
tasmin {"quantiles": [5, 10, 15], "celldoy_spread_lt_0p01K": 0, "celldoy_spread_lt_0p1K": 141, "cells_any_doy_spread_lt_0p01K": 0, "cells_any_doy_spread_lt_0p1K": 107, "spread_quantiles_K": {"0": 0.060455322265625, "0.1": 0.16400146484375, "1": 0.239593505859375, "50": 1.642486572265625}, "cells_max_tie_share_gt_10pct": 0, "most_common_value_near_273K_cells": 0, "worst_cells_flat_doys": []}
```

### G. Forcing fields

Scenarios in forcings_all: ['ssp126', 'ssp245', 'ssp370', 'ssp585']

| variable | shape | same as per-scenario files (max rel diff) | first differing month index per pair | rel rms diff by year 2015-2020 (pairs with ssp245) |
|---|---|---|---|---|
| BC_AX | [4, 1032, 192, 288] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 12, ssp126-ssp370: 12, ssp126-ssp585: 12, ssp245-ssp370: 12, ssp245-ssp585: 12, ssp370-ssp585: 12 | ssp126-ssp245: 0.000/0.021/0.075/0.149/0.226/0.284; ssp245-ssp370: 0.000/0.017/0.057/0.109/0.158/0.194; ssp245-ssp585: 0.000/0.011/0.038/0.072/0.104/0.125 |
| BC_N | [4, 1032, 192, 288] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 12, ssp126-ssp370: 12, ssp126-ssp585: 12, ssp245-ssp370: 12, ssp245-ssp585: 12, ssp370-ssp585: 12 | ssp126-ssp245: 0.000/0.021/0.075/0.149/0.226/0.284; ssp245-ssp370: 0.000/0.017/0.057/0.109/0.158/0.194; ssp245-ssp585: 0.000/0.011/0.038/0.072/0.104/0.125 |
| OM_NI | [4, 1032, 192, 288] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 12, ssp126-ssp370: 12, ssp126-ssp585: 12, ssp245-ssp370: 12, ssp245-ssp585: 12, ssp370-ssp585: 12 | ssp126-ssp245: 0.000/0.027/0.095/0.184/0.271/0.334; ssp245-ssp370: 0.000/0.010/0.035/0.066/0.097/0.119; ssp245-ssp585: 0.000/0.015/0.055/0.114/0.182/0.245 |
| SO2 | [4, 1032, 192, 288] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 12, ssp126-ssp370: 12, ssp126-ssp585: 12, ssp245-ssp370: 12, ssp245-ssp585: 12, ssp370-ssp585: 12 | ssp126-ssp245: 0.000/0.007/0.026/0.061/0.112/0.160; ssp245-ssp370: 0.000/0.048/0.167/0.315/0.450/0.527; ssp245-ssp585: 0.000/0.015/0.060/0.138/0.239/0.288 |
| SO4_PR | [4, 1032, 192, 288] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 12, ssp126-ssp370: 12, ssp126-ssp585: 12, ssp245-ssp370: 12, ssp245-ssp585: 12, ssp370-ssp585: 12 | ssp126-ssp245: 0.000/0.007/0.026/0.061/0.112/0.160; ssp245-ssp370: 0.000/0.048/0.167/0.315/0.450/0.527; ssp245-ssp585: 0.000/0.015/0.060/0.138/0.239/0.288 |
| CO2_LBC | [4, 86] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 0, ssp126-ssp370: 0, ssp126-ssp585: 0, ssp245-ssp370: 0, ssp245-ssp585: 0, ssp370-ssp585: 0 | - |
| CH4_LBC | [4, 86] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 0, ssp126-ssp370: 0, ssp126-ssp585: 0, ssp245-ssp370: 0, ssp245-ssp585: 0, ssp370-ssp585: 0 | - |
| N2O_LBC | [4, 86] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 0, ssp126-ssp370: 0, ssp126-ssp585: 0, ssp245-ssp370: 0, ssp245-ssp585: 0, ssp370-ssp585: 0 | - |
| CFC11eq_LBC | [4, 86] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 0, ssp126-ssp370: 1, ssp126-ssp585: 0, ssp245-ssp370: 0, ssp245-ssp585: 0, ssp370-ssp585: 0 | - |
| CF2CL2_LBC | [4, 86] | ssp126: 0.0e+00; ssp370: 0.0e+00; ssp585: 0.0e+00; ssp245: 0.0e+00 | ssp126-ssp245: 0, ssp126-ssp370: 0, ssp126-ssp585: 2, ssp245-ssp370: 2, ssp245-ssp585: 0, ssp370-ssp585: 0 | - |

Forcing fields in hist1 and hist2 identical: True (10 variables)

### Task timing

| part | section | file | group | years | seconds |
|---|---|---|---|---|---|
| a | E |  |  | 0 | 484.7 |
| a | C | hist1 | tas+tasmax+tasmin | 28 | 1367.0 |
| a | F |  |  | 0 | 1411.0 |
| a | C | hist1 | tas+tasmax+tasmin | 27 | 1280.5 |
| a | G |  |  | 0 | 2120.9 |
| a | C | hist1 | pr | 82 | 1091.2 |
| a | C | hist1 | tas+tasmax+tasmin | 27 | 1285.4 |
| a | C | hist1 | huss | 82 | 1085.9 |
| a | C | hist1 | psl | 82 | 1237.4 |
| a | C | hist1 | sfcWind | 82 | 1109.1 |
| a | C | hist2 | tas+tasmax+tasmin | 28 | 1335.6 |
| a | C | hist2 | tas+tasmax+tasmin | 28 | 1256.4 |
| a | C | hist2 | tas+tasmax+tasmin | 27 | 1216.6 |
| a | C | hist2 | pr | 83 | 1112.7 |
| a | D | hist1 |  | 0 | 20.3 |
| a | D | hist2 |  | 0 | 16.7 |
| a | C | hist2 | huss | 83 | 1111.3 |
| a | C | hist2 | psl | 83 | 1263.4 |
| a | C | hist2 | sfcWind | 83 | 1124.6 |
| b | C | ssp126 | tas+tasmax+tasmin | 28 | 151.9 |
| b | C | ssp126 | tas+tasmax+tasmin | 29 | 158.6 |
| b | C | ssp126 | tas+tasmax+tasmin | 29 | 159.0 |
| b | C | ssp126 | pr | 86 | 173.4 |
| b | C | ssp126 | psl | 86 | 141.5 |
| b | C | ssp126 | huss | 86 | 148.3 |
| b | C | ssp126 | sfcWind | 86 | 149.6 |
| b | C | ssp370 | tas+tasmax+tasmin | 29 | 152.2 |
| b | C | ssp370 | tas+tasmax+tasmin | 28 | 139.7 |
| b | C | ssp370 | tas+tasmax+tasmin | 29 | 145.3 |
| b | C | ssp370 | huss | 86 | 143.0 |
| b | C | ssp370 | pr | 86 | 161.4 |
| b | D | ssp126 |  | 0 | 19.6 |
| b | D | ssp370 |  | 0 | 18.6 |
| b | C | ssp370 | psl | 86 | 127.8 |
| b | C | ssp370 | sfcWind | 86 | 135.2 |
| c | C | ssp585 | tas+tasmax+tasmin | 21 | 113.9 |
| c | C | ssp585 | tas+tasmax+tasmin | 21 | 115.2 |
| c | C | ssp585 | tas+tasmax+tasmin | 22 | 120.8 |
| c | C | ssp585 | tas+tasmax+tasmin | 22 | 121.3 |
| c | C | ssp585 | huss | 86 | 154.2 |
| c | C | ssp585 | psl | 86 | 150.8 |
| c | C | ssp585 | sfcWind | 86 | 158.3 |
| c | D | ssp585 |  | 0 | 18.8 |
| c | C | ssp585 | pr | 86 | 173.8 |
