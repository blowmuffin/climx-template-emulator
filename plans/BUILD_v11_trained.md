# BUILD v11: a trained response model (IDEAS A13), stage 0 = diagnostic on lite

Written 12-10 by the main session after the user's words of 12-09 ("if we dont find anything lets train the full model ourself") and the goal set on 12-10 (first place, hardest measures, inside the rules). Logic only; the Opus agent writes the code. Read `CLAUDE.md`, `RULES.md`, `research/response_z.py` and the block "12-08 16:25 IST" of `EXPERIMENTS.md` first.

## What is trained, and why this and not a network that generates weather
- A network that generates daily fields from forcings is what the organizers' baselines do; at full resolution they score -0.48 and -0.45. The metric scores every cell against its own 86-year mean, so a small bias of the local climate turns a cell negative. Real model days as templates have no such bias. The weather therefore stays real.
- What we have measured as wrong is the **forced response of the local mean**: on the hold-outs the 30-year regional means are off by about 0.15 K, z2 = 4.6 / 2.9 / 4.9 where pure noise gives about 1 (`research/response_z.py`), worth about 0.005 of score. Every second predictor tried so far was fitted **cell by cell** (216 or 27,871 separate regressions on three scenarios) and none helped; a random series did as well as sulphur.
- A trained model can do one thing those regressions cannot: **share what it learns between cells**. One set of weights sees all cells, months and years, and gets the local aerosol emission maps as input. If the remaining error has a common cause (local aerosol cooling, a slow pattern, a rate effect), a shared model can learn it from 800,000 samples where a per-cell fit sees 300.
- So the trained part is a correction to the per-cell linear response. It changes daily fields only (through the mean shift between template year and target year); nothing touches index maps.

My expectation, written before any run: one chance in five that stage 0 passes. The hold-outs each remove an edge of the forcing space, so anything that learns scenario differences extrapolates there. The inner check below is what guards against that.

## Stage 0 (this plan): does a shared model reduce the response error? Diagnostic only, `research/`, lite grid, local CPU
No emulator run, no index. New script `research/response_net.py`, built on the data handling of `research/response_z.py` (seasonal or monthly means of tas, tasmax, tasmin per cell and year; same z2 score, same windows, same weights).

1. **Baseline:** per cell and month, mean = a + b x warming level, fitted on the training runs (historical from 1961 + two SSPs), as `response_z.py` kind `g`. Its z2 must reproduce the logged 4.6 / 2.9 / 4.9 (hist from 1850) or the agent states which historical start reproduces which logged number, and uses 1961 from there on.
2. **Target of the network:** the baseline's residual on the training runs (monthly mean minus the linear fit), per cell, month, year, variable.
3. **Inputs** per sample: features of the year from the driver (warming level, fast and slow parts, rate of warming over 21 years), local emission of SO2 and of BC at the cell and its mean over the 3 x 3 neighbourhood (log relative to the historical mean, as `local()` does), month (sine and cosine), a learned vector per cell (small, 4 to 8 numbers), latitude and the land share if available. All inputs standardized on the training runs.
4. **Model:** a small fully connected network (two or three hidden layers of 32 to 64 units), one output per variable, squared error, weight decay, fixed seed. Nothing larger: the point is sharing, not capacity.
5. **Inner check (the guard):** among the training runs, leave each of the two training SSPs out in turn, train on the rest, and measure on the left-out one how much of the network's correction should be kept: the single factor w in [0, 1] that minimizes the squared error of baseline + w x correction (mean of the two inner folds; also choose the number of epochs there). Then train on all training runs and apply w. If w comes out near zero the model has switched itself off, and that is the result.
6. **Outer score:** z2 of baseline + w x correction on the held-out scenario, for all three hold-outs, same table layout as `response_z.py`, and the decadal monthly error in K of `response_cv.py` if cheap.
7. **Controls:** (a) the same network with the warming level as its only year feature and no aerosol input (what sharing alone does); (b) the full network with the aerosol maps of each run replaced by those of another run (rotate the scenarios), which must gain less than half of the real one.

## Gate for stage 0 (written before the run)
Mean z2 falls by 0.5 or more on at least two of the three hold-outs, rises by no more than 0.2 on the third, and control (b) gains less than half as much. Only then is stage 1 planned: the correction enters the lite emulator as an extra mean shift (the mechanism of `Response.fit_extra`, with one value per cell, month and year), judged by the common gate on the lite hold-outs; then native. If stage 0 fails, the trained model is closed with these numbers.

## Limits
One local job at a time; each training run must take minutes on the laptop CPU (if not, reduce the network, not the checks). No Kaggle calls, nothing external, no index-level fit. Do not edit `EXPERIMENTS.md`, `IDEAS.md`, the hand-over files or `plans/`.

## Deliverable
`cache/BUILD_v11_report.md`: the reproduced baseline line, the inner-check weights w and epochs per hold-out, the outer z2 table for baseline, network, control (a), control (b), the verdict against the gate, and anything in this plan that turned out wrong. Commit the script by explicit path (local, never push).
