# Emulating climate extremes by moving real model years: a template-mapping emulator for ClimX

**ClimX main track (extreme-aware emulation of NorESM2-MM). Final score 0.10526, rank 52 of 475 teams (public and private scores are equal).**
Team of one, working with Claude Code. Written 2026-12-15.

**Code, logs and every experiment:** https://github.com/blowmuffin/climx-template-emulator (file names below refer to this repository).

## Abstract

The task is to produce daily temperature and precipitation fields of the climate model NorESM2-MM for a scenario that was withheld (SSP2-4.5, 2015–2100), from the scenario's greenhouse-gas and aerosol forcings alone. The fields are scored through 15 indices of climate extremes.

Our emulator contains no neural network. It predicts one number per year, the global warming level, from the forcings. For each target year it then takes real simulated years from the training scenarios that sit at a similar warming level, moves each of them to the exact target level with a response fitted per grid cell and calendar month, computes the 15 indices of each moved year with the official definitions, and averages them with equal weight. Everything runs on the native 192 × 288 grid.

The design follows from three properties of the task that we measured before building anything: the truth is a single noisy realization, so only the *expected* index can be predicted; a constant bias in a cell costs more than a missing trend; and coarse-grid predictions score below zero. The method reaches 0.181 and 0.041 on the held-out scenarios SSP3-7.0 and SSP1-2.6 at full resolution, and 0.10526 on the public board. We also report what did not work, which was most of what we tried in the last week, and our estimate of why the scores of all methods of this family stop near 0.11.

## 1. The task and the metric

NorESM2-MM was run once for the historical period 1850–2014 and once for each of four future scenarios. Participants get the daily output of the historical run and of three scenarios (SSP1-2.6, SSP3-7.0, SSP5-8.5), and the forcings of all four: annual global greenhouse-gas concentrations and monthly aerosol emission maps. For the fourth scenario, SSP2-4.5, only the forcings are given.

A submission is built in three steps that the rules fix:

1. Emulate **daily** maps of mean, maximum and minimum near-surface temperature (`tas`, `tasmax`, `tasmin`) and of precipitation (`pr`) for 2015–2100.
2. Compute 15 annual ETCCDI extreme indices from them with the organizers' code (hottest day, frost days, warm-spell days, wettest five days and so on; the full list is in the appendix).
3. Submit 86 annual maps per index. The only aggregation allowed is an unweighted mean over realizations of one emulator. A model that predicts or corrects index maps directly is not allowed.

**The metric.** For every index and every land cell, the 86 submitted annual values are compared with the 86 values of the true run:

$$R^2 = 1 - \frac{\text{mean squared error over the 86 years}}{\text{variance of the truth over the 86 years}}, \qquad \text{nNSE} = \frac{R^2}{2 - R^2}$$

The cell scores are averaged with area weights inside each of 46 land regions, the regions count equally, and the 15 indices count equally. Ocean cells are not scored. A score of 0 is what the cell's true 86-year mean would earn; the score cannot fall below −1.

## 2. Three observations that decided the design

**2.1 The truth is one realization, so the target is the expected value.** The weather of a single climate-model run cannot be predicted from forcings. Figure 1 shows what this means in one cell: the best an emulator can do is follow the forced change and stay in the middle of the year-to-year noise. The noise share of the variance is lost to every method. An oracle that knows the smoothed true trajectory of every cell scores only 0.05, 0.22 and 0.27 on SSP1-2.6, SSP3-7.0 and SSP5-8.5 (coarse grid). The six precipitation indices are close to pure noise: their ceiling is 0.02 to 0.08 each.

![Figure 1](https://raw.githubusercontent.com/blowmuffin/climx-template-emulator/master/docs/figs/fig5_one_cell.png)

*Figure 1. Truth and emulator in one land cell, with SSP3-7.0 held out of training. Left: hottest day of the year (TXx). Right: warm-spell days (WSDI). Each panel shows the cell whose score is the median over all scored cells. The emulator's line is a mean over 160 members; it is smooth because the year-to-year weather has been averaged away.*

Two consequences follow. The emulator should output a **mean over many plausible realizations**, and an index must be computed on each realization *before* averaging, because every index is a nonlinear function of the daily values (the hottest day of an averaged year is not the average hottest day).

**2.2 A bias costs more than a missing trend.** Because the error is divided by the cell's own variance, a mean that is wrong by one year-to-year standard deviation costs about 1 in R² for that cell, while predicting the correct mean with no trend at all scores 0. Whatever the emulator does, it must first reproduce each cell's own climate.

**2.3 Resolution decides the sign of the score.** The organizers also provide a 16× coarsened "lite" data set. We measured the cost of coarse predictions one level down: a perfect-trend oracle on the lite grid scores +0.217; block-averaged to half the resolution and upscaled back it scores **−0.404**, and with each cell's mean restored still only +0.104. Our own first upload, a lite-grid emulator upscaled to the full grid, scored **−0.496** on the board. Every later file was built from full-resolution daily fields (about 95 GB of input for the four variables).

These three points lead to the method: real simulated days at full resolution carry each cell's climate, its day-to-day persistence and the links between the variables without any modelling; a small fitted correction carries them to the right warming level; and many of them are averaged.

## 3. Method

![Figure 2](https://raw.githubusercontent.com/blowmuffin/climx-template-emulator/master/docs/figs/fig1_pipeline.png)

*Figure 2. The pipeline. Blue boxes are the steps of the emulator; the numbers refer to the subsections below.*

### 3.1 Warming level of each year from the forcings

One scalar per year, the warming level $g(y)$, summarizes the state of the climate. It is the forced global-mean near-surface temperature, predicted from the forcings:

- **Effective forcing.** The greenhouse-gas forcing $F$ is the sum of the standard simplified expressions for CO2, CH4, N2O and the two CFC series, relative to 1850. Two fitted terms are added: the response per unit forcing may grow with the forcing level, $F(1 + c_2 F)$, and sulphur enters as a logarithm of the global SO2 emission.
- **Memory.** The effective forcing passes through five response boxes with fixed time scales of 2, 8, 30, 120 and 500 years. Their weights are fitted with non-negative least squares on the annual global-mean temperature of the training runs. The memory matters: our first driver, a regression without inertia, was 0.71 K off on held-out SSP1-2.6, where the forcing falls while the ocean keeps the heat.
- **Shared start.** All scenario runs branch from the same state at the end of 2014, which happens to be about 0.4 K warm. The mean residual of the training scenarios in the first two years is added to the target's level in 2015 and 2016.

![Figure 3](https://raw.githubusercontent.com/blowmuffin/climx-template-emulator/master/docs/figs/fig2_warming_level.png)

*Figure 3. Global-mean temperature of the training runs, the fitted warming level, and the predicted path of SSP2-4.5 (288.19 K in 2030, 288.64 K in 2050, 289.24 K in 2100).*

Held out in turn, the three scenarios are predicted with errors of 0.03 K (SSP3-7.0), 0.05 K (SSP5-8.5) and 0.11 K (SSP1-2.6) against the 21-year running mean of the true series. This is the most valuable single component: an upload with a simpler, linear path that was 0.07 to 0.10 K too warm scored 0.09508 against 0.10185 for the same emulator with the path above.

### 3.2 Template years

The pool of templates is every training year with 365 days: the historical run and the three scenarios (2014 and 2100 have 364 days in the files and are left out). A template year's own level is the fit of 3.1 plus a 5-year running mean of that run's residual, so a year that was warm for internal reasons is treated as warm.

For each target year the K pool years **nearest in warming level** become the templates of its K members (Figure 4). With K = 160 and the pool that starts in 1961 (308 years), a template is on average 0.41 K away from its target, and 269 different pool years are used.

![Figure 4](https://raw.githubusercontent.com/blowmuffin/climx-template-emulator/master/docs/figs/fig3_template_picks.png)

*Figure 4. Template selection for three target years. Dots are the pool years at their own warming level; circled dots are the 160 years picked for the target year marked on the dashed line. Late targets draw on all three scenarios at once, including years of SSP1-2.6 that are cooler and years of SSP5-8.5 that are warmer.*

### 3.3 Mapping temperatures to the target level

A template year is real model output, but at the wrong warming level. The correction is fitted on the training data per land cell and per calendar month: the monthly mean $\mu$ and the logarithm of the day-to-day spread within the month, $s$, are linear functions of the warming level (Figure 5, left and middle). Monthly values are interpolated to days. A template day $x$ from a year at level $g_i$ becomes, at the target level $g_y$,

$$x' = \mu(g_i) + a\,[\mu(g_y) - \mu(g_i)] + [x - \mu(g_i)]\; e^{\,s(g_y) - s(g_i)}, \qquad a = 0.9$$

The first two terms move the monthly mean; the last one keeps the day's anomaly and rescales it to the spread of the target climate. The factor $a = 0.9$ damps the mean shift slightly. It was chosen on held-out scenarios and agrees with observation 2.2: an exaggerated shift is punished more than a damped one. The three temperature variables are mapped with their own parameters.

![Figure 5](https://raw.githubusercontent.com/blowmuffin/climx-template-emulator/master/docs/figs/fig4_response.png)

*Figure 5. The response in one cell (coarse development grid, for illustration; the submitted files use the same fit at full resolution). Left: July mean of daily maximum temperature against the warming level of each pool year, with the fitted line. Middle: the same for the day-to-day spread. Right: one template July before and after mapping. The sequence of days is unchanged; only level and spread move.*

Because the day-to-day sequence, the spatial fields and the relations between `tas`, `tasmax` and `tasmin` are those of the climate model, heat-wave lengths, frost-day counts and growing seasons need no model of their own.

### 3.4 Pool centring

The members of one target year are a finite sample of the pool's internal variability, so their mean carries some of the weather of the years that happened to be picked. For each cell and month we remove **half** of the members' mean residual against the fitted mean $\mu$. Removing all of it was worse on the hold-outs; half was worth +0.0012 and +0.0004 on the two hold-outs and +0.0008 on the board.

### 3.5 Precipitation

Rain does not scale with a mean and a spread. We use quantile-delta mapping: the seasonal quantiles of daily precipitation are fitted as linear functions of the warming level in each cell, and each template rain day is multiplied by the fitted change of *its own* quantile between the template's level and the target's, at strength 0.8. Dry days stay dry. The rain path uses 200 members instead of 160, because the precipitation indices are the noisiest. Its purpose is mainly to do no harm: the hold-out scores of the six precipitation indices are within ±0.02 of zero (Figure 6).

### 3.6 Saturated cells

Some count indices sit at their limit almost every year: a growing season of 365 days in the tropics, 365 ice days on the ice sheets, 365 tropical nights in the hot tropics. In such a cell the truth varies only through the last year, which has 364 days in the organizers' files, so the cell is worth a full point if the emulator is exactly at the limit in every year and close to nothing otherwise. One member with a single day on the wrong side of the threshold breaks it.

Where the members cross a threshold on almost no days (at most 0.1 to 0.5 days per member and year, depending on the index), the few daily temperatures that cross it are moved just to the other side. This is an edit of the daily fields, made before the index code, and it also needs the emulated calendar to equal the truth's day for day. On the board it was worth +0.0014, the largest step after the warming path.

### 3.7 Indices and the mean over members

The 15 indices are computed for every member with a vectorized re-implementation of the official definitions (checked against the official code: 0 differences on 15 indices, 150 cells and 86 years). The percentile thresholds of the warm-spell, cold-spell and heavy-rain indices come from the historical run 1961–1990, as the official code prescribes. The submitted value is the unweighted mean over the members.

The number of members is the plainest lever of the method. With everything else fixed, the coarse-grid hold-out score on SSP3-7.0 rose from 0.232 (32 members) to 0.237 (64) and 0.240 (128); on SSP1-2.6 from 0.041 to 0.050 and 0.054.

### 3.8 Two pools in one mean

The pool may start in 1961 (308 years) or in 1850 (419 years). The longer pool adds cool, pre-industrial years, which help the low-warming case and hurt the others (Section 5). The final file draws half of its realizations from each: 160 + 160 temperature members and 200 + 200 rain members per target year, all with equal weight. The share of one half was fixed before any run. The daily-field realizations are pooled and each enters every cell's mean once; no index maps are blended (the organizers confirmed this form in forum topic 757704).

There are no random numbers anywhere in the pipeline. A rebuild matches up to floating-point differences between machines, and takes about 90 minutes on one 16 GB GPU.

## 4. Validation

- **Leave one scenario out.** Each training scenario in turn is removed from the fit and from the pool and then emulated, at full resolution on every third scored land cell, and scored with the official metric against its true indices. SSP3-7.0 and SSP1-2.6 are the two required hold-outs (SSP2-4.5 lies between them); SSP5-8.5 is a third for anything that touches the pool.
- **Development ladder.** A change was first ranked on the coarse grid (three hold-outs in 3 to 5 minutes on a laptop), then dry-run on small local stores, and only then run at full resolution. The coarse grid ranks methods but is blind to resolution: the same emulator scores about 0.7 of its coarse-grid value at full resolution.
- **Gates written first.** For every change the pass line was written down before the run, against the configuration of the best file so far. A result that missed its line was closed, also when the mechanism was visibly real. Run-to-run noise at full resolution is about 0.0005.
- **Predictions.** The expected public score of every upload was written down before uploading (for example 0.103 against a result of 0.10185 for the first full-resolution file, and 0.1053 against 0.10526 for the last).
- **Nothing was chosen from board scores.** The public board is the final ranking in this competition, so fitting to it would be fitting to the test set.

## 5. Results

### 5.1 Hold-outs

![Figure 6](https://raw.githubusercontent.com/blowmuffin/climx-template-emulator/master/docs/figs/fig6_per_index.png)

*Figure 6. Score per index with each scenario held out (full resolution, single pool from 1961, 160 members).*

Three things stand out in Figure 6.

- **The score follows the forced signal.** SSP1-2.6 warms little, so there is little to explain beyond each cell's mean, and the temperature indices score near zero. This is the ceiling of observation 2.1, not a failure of the emulator.
- **GSL scores 0.54 to 0.62 everywhere, even on SSP1-2.6.** More than half of its weight lies in saturated cells that score through the 364-day last year (Section 3.6).
- **The precipitation indices contribute nothing**, as expected, and do not subtract either.

| Configuration | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 |
|---|---|---|---|
| Single pool from 1961 (file v14k) | 0.18125 | 0.04133 | 0.21609 |
| Single pool from 1850 (file v18h1850), difference | −0.00108 | +0.00121 | −0.00107 |
| Both pools, half each (final file v19mix), difference | −0.00021 | +0.00125 | +0.00022 |

The mixture keeps the gain of the long pool on SSP1-2.6 and avoids its loss on the two others. On each hold-out it is better than the mean of its two halves (by +0.0003 to +0.0008).

### 5.2 Public board

![Figure 7](https://raw.githubusercontent.com/blowmuffin/climx-template-emulator/master/docs/figs/fig7_board.png)

*Figure 7. Public score of each full-resolution upload. The first upload (coarse grid, −0.49641) is not shown.*

| Date | File | Change | Public score |
|---|---|---|---|
| 12-04 | lite analog, upscaled | coarse grid (calibration upload) | −0.49641 |
| 12-07 | v3 | template mapping at full resolution, 128 members | 0.10185 |
| 12-08 | v7lin | linear warming path (comparison) | 0.09508 |
| 12-09 | v7 | pool centring | 0.10262 |
| 12-10 | v9sat | saturated-cell edit | 0.10406 |
| 12-11 | v11kp | rain quantile mapping, 200 rain members | 0.10490 |
| 12-12 | v14k | 160 temperature members | 0.10524 |
| 12-13 | v17tilt | two-sided template picks | 0.10465 |
| 12-14 | v18h1850 | pool from 1850 | 0.10508 |
| 12-15 | **v19mix** | both pools, half each | **0.10526** |

The board moved like the SSP3-7.0 hold-out: three kept changes carried 65 to 95 % of their SSP3-7.0 gain to the board. For reference, the public analog-year notebook behind the large group of teams between 0.100 and 0.111 scores 0.10015, the top of the final board is 0.12458, second place is 0.11726 and third place is 0.11090.

## 6. What did not work

About fifty ideas were tested and closed with numbers; the repository keeps every one with its gate and its log (`IDEAS.md`, `EXPERIMENTS.md`). The main groups:

- **Pool and fit choices** (pool size, start year, fit weights). They only trade SSP1-2.6, which wants more years, against SSP5-8.5, which wants near years. SSP3-7.0 stays flat.
- **Second predictors next to the warming level** (sulphur aerosols, the rate of warming, fast and slow parts of the warming, calendar time). No gain on the hold-outs. A placebo series gained as much as the sulphur predictor (+0.00035 against +0.00034), which is how we learned that the hold-outs cannot resolve effects of this size.
- **Two-sided template picks** (choosing the K templates so that their mean level equals the target). It passed its gate with every margin below noise and lost 0.0006 on the board. A gate passed inside the noise is not a pass.
- **Other mixtures** (unequal shares, a third pool, different settings on each side). None beat the equal mixture by more than noise. The errors of the two pools correlate 0.999, so pooling them gains little.
- **Tails of the temperature distribution, cells with rare events, centring of the spread, more rain members, smoothing of the response in space.** Each within noise.
- **A pick option that changed nothing.** One weighting of the template choice gained on all six hold-out measurements, and the SSP2-4.5 build came out bit-identical to the previous file: in the dense middle of the pool it selects the same years. Since then we compute the target's picks offline before building.

## 7. Where the method stops, and why

We measured what separates the emulator from a perfect expected-value emulator on the hold-outs:

- The year-to-year noise of the truth is white. There is no memory to exploit beyond the first two years.
- The gap is a **diffuse offset per cell over the 86 years**: the ten largest region–index pairs hold only 8 % of it. There is no single weak region or index to repair.
- Part of that offset is internal variability of the truth itself. Land north of 60° N has multi-decadal swings of ±0.3 K in 30-year means; the three training scenarios differ there by 0.5 K in 2015–2044 under nearly the same forcing.
- SSP2-4.5 is inside the training scenarios in warming level but not in aerosols: from about 2045 it is warmer *and* cleaner than every training year at its level. No hold-out reproduces this, so we could not validate an aerosol correction and did not submit one.

From these numbers we put the ceiling of this family of methods at about 0.114 to 0.116 on the board. This is an estimate, not a proof: the top team is at 0.12458 with a method we do not know, and about 54 teams are above us. What we can say is that inside our own design every change of the last week was worth 0.0005 or less, and that our hold-out scores are close to those of the public recipe (0.180 / 0.036 / 0.217 for it, 0.181 / 0.041 / 0.216 for ours) although our board score is 0.005 higher: the differences that matter on the board are the warming path, the saturated cells and the per-cell bias, not the hold-out total.

If we started again, we would spend the first days, not the last, on the two things the hold-outs cannot see: the position of SSP2-4.5 in aerosol space, and the per-cell offset of the member mean.

## 8. Rules

- **Data.** Only the organizers' ClimX release. No CMIP6 data and no pretrained model.
- **Form.** Daily fields → index code → unweighted mean over realizations of one emulator. No index map is predicted, corrected, smoothed or blended. Index-level fits exist in the repository only as diagnostics that no submission reads.
- **No fitting to the board.** Every choice was made on held-out training scenarios; gates and predictions are in the repository with their dates.
- **Compute.** One 16 GB GPU, about 90 minutes from forcings to the submission file.

## 9. Reproducing

`README.md` has the steps: `research/build_annual.py` (input of the warming-level model), `kernels/store_body.py` with `PART="A"`, `"B"` and `"C"` (packed full-resolution stores; the source files are checked by SHA-256 against the Hugging Face release), `kernels/emu_body.py` with the configuration below, and `kernels/verify_body.py` (re-check with the official index code). The figures of this document come from `research/writeup_figs.py`.

```
K=160, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5,
sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8, K_pr=200,
mix={'hist_from': 1850}
```

Without the last line the same configuration gives the single-pool file v14k (0.10524, about 40 minutes).

## Appendix: the 15 indices

| Index | Meaning | Daily input |
|---|---|---|
| TXx | hottest day of the year | `tasmax` |
| TNn | coldest night of the year | `tasmin` |
| SU | summer days, maximum above 25 °C | `tasmax` |
| TR | tropical nights, minimum above 20 °C | `tasmin` |
| FD | frost days, minimum below 0 °C | `tasmin` |
| ID | ice days, maximum below 0 °C | `tasmax` |
| WSDI | days in warm spells of 6 days or more above the 90th percentile of 1961–1990 | `tasmax` |
| CSDI | days in cold spells of 6 days or more below the 10th percentile of 1961–1990 | `tasmin` |
| GSL | growing season length, mean temperature above 5 °C | `tas` |
| Rx5day | wettest five consecutive days | `pr` |
| CDD | longest run of dry days (below 1 mm) | `pr` |
| CWD | longest run of wet days (above 1 mm) | `pr` |
| R95p | rain that falls on days above the 95th percentile of 1961–1990 | `pr` |
| R10mm | days with 10 mm or more | `pr` |
| SDII | mean rain on wet days | `pr` |
