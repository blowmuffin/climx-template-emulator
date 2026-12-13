# BUILD v18: three small options for the 12-15 slot (IDEAS A43-A46)

Written 12-13 08:16 IST by the main session. Logic only; the Opus agent writes the code. Gates are in `IDEAS.md` A43-A46 and are fixed.

## Base and rules
- Reference cfg (best checked file v11kp on lite): `K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 Kp=200`, holds ssp370, ssp126, ssp585: 0.24464 / 0.06346 / 0.28166.
- Each option is a cfg key in `src/core.py` / `src/pipeline.py` plus a `key=value` in `research/lite_cv.py`; absent = off. **Off must be bit-identical**: run the reference line before and after the edit and compare the three scores to all printed digits; if lite_cv can save prediction arrays, compare their SHA-256 too.
- No index-map post-processing: every option acts on daily fields before the index code. No board scores anywhere.
- Laptop: one lite run at a time.

## A43 `qeps=<float>`
`Response.fit_quantiles` takes `eps` (default 0.1) and stores it as `q_eps`, used by `qdm_ratio` (and the donor path). Pass the cfg value through wherever `fit_quantiles` is called (lite and pipeline). Default stays 0.1. Only rain changes.

## A44 `tasder=1`
In `Response.apply`, after tasmax and tasmin are mapped (including the centring correction `corr` and spread), replace the mapped tas by: template tas + 0.5 * ((mapped tasmax - template tasmax) + (mapped tasmin - template tasmin)), per day and cell. Before any later edit that reads tas (the saturated-cell edit for GSL acts after, unchanged). Only GSL changes.

## A45 `srcfx=<shrink>` and `srcfx_pl=1`
After the Response fit (the same rows it uses), per cell and calendar month and per temperature variable:
- residual of each pool year = its monthly mean minus the fitted mean at its level;
- shared band = levels in [max(min SSP level, min hist level), min(max hist level, max SSP level)];
- offset = mean residual of hist pool years in the band minus mean residual of SSP pool years in the band (if either side has fewer than 5 years, offset 0 for all cells and print a warning);
- in the mapping, a template from the hist run gets `shrink * offset` (its month's value, constant over the month's days) subtracted from its mapped tas, tasmax and tasmin; SSP templates unchanged. Rain unchanged.
- Placebo `srcfx_pl=1`: the same with "hist" replaced by "odd calendar years among the SSP pool years in the band" and "SSP" by "even calendar years among them"; the shift is applied to odd-year SSP templates. Same shrink.
- Print the band, the year counts per side, and the land mean |offset| per variable.
- Native: the hist flag per template must be available in `pipeline` (the pool entry's source); implement it for both paths, but only lite runs now.

## A46 counts
`research/a46_counts.py` on lite arrays (read-only): (a) per land cell and month, lag-1 autocorrelation of daily tasmax anomalies (from the cell-month mean of that year) for every pool year, regressed on the year's level within each of SSP1-2.6, 3-7.0, 5-8.5 separately; report median |slope| over cell-months (per K) and the share of cells whose sign disagrees between the three runs. (b) per land cell and month, terciles of the template month's rain total over the pool; slope of monthly mean tasmax on level within the dry and the wet tercile; median dry-minus-wet difference per region. Print the kill numbers of IDEAS A46.

## Runs (serial, logs in `cache/log_lcv_1213_<tag>.txt`)
1. reference (off check), 2. `qeps=0.05`, 3. `qeps=0.3`, 4. `tasder=1`, 5. `srcfx=0.5`, 6. `srcfx=0.5 srcfx_pl=1`, 7. the counts.
