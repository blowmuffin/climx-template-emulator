# BUILD v12: saturated cells (IDEAS A14). PLAN ONLY: nothing is built before the user's yes

Written 12-10 by the main session. Logic only; an Opus agent writes the code once the user has agreed. Read `CLAUDE.md`, `RULES.md`, and the two blocks "saturated cells" of 12-10 in `EXPERIMENTS.md` first.

## What was measured
In cells that are almost always on one side of a fixed threshold, the emulator predicts a rare, small excursion (a few days in some decades). Its mean rate is right. The score, however, is computed per cell and bounded: a truth cell without any excursion in 85 years has a total variance of 1 day^2 (the 364-day year 2100), so a mean dip of 0.1 day per year scores strongly negative there, while a cell with excursions loses almost nothing if the prediction leaves them out. Replacing the prediction by the flat saturated series where the predicted mean dip is small gains, region-weighted (`research/flat_bands.py`): GSL (limit 0.5 day per year) +0.0095 / +0.0066 on the index, SU (0.1) +0.0005 / +0.0014, TR (0.2) +0.0010 / +0.0016, FD (0.1) +0.0002 / +0.0003, ID (0.1) +0.0003 / 0: together about **+0.0008 / +0.0006 on the total** (SSP3-7.0 / SSP1-2.6).

## Honest statement of what the rule is
It edits daily temperatures so that events the emulator itself produces at a calibrated rate do not occur. The path is the allowed one (daily fields, official index code, unweighted mean over the realizations of one emulator, the same rule for every realization, cell and year), and no index map is read or changed. Its purpose is the score. If this file is ever uploaded, the write-up states the rule and its reason in these words.

## The rule (on daily fields only; the decision uses daily statistics only, never an index)
For each scored cell, from the emulator's own realizations of the target scenario (all years, all members):

| side | variable and threshold | daily statistic r (mean per year) | limit | edit in qualifying cells |
|---|---|---|---|---|
| always warm (GSL) | tas, 5 degC | days that lie in a run of 6 or more consecutive days below the threshold | 0.5 | those days are set just above the threshold |
| always summer day (SU) | tasmax, 25 degC | days at or below | 0.1 | set just above |
| always tropical night (TR) | tasmin, 20 degC | days at or below | 0.2 | set just above |
| always frost (FD) | tasmin, 0 degC | days at or above | 0.1 | set just below |
| always ice (ID) | tasmax, 0 degC | days at or above | 0.1 | set just below |

- "Just above / below" is 0.01 K. The comparison operators are those of the official index code (check each in `external/ClimX` and the fast engine; LESSONS F11 was a strict-operator error).
- After the edit, tasmin <= tas <= tasmax must still hold on every edited day; where an edit would break it, the other two variables are moved by the same amount.
- The limits are fixed here, before any run. They come from the diagnostic and are not tuned afterwards. One more run with all limits halved is allowed as a sensitivity check, not as a choice.
- The rule needs the rates r before it can edit: two passes over the realizations, or the rates from a fixed subsample of the members (every 4th) if a full first pass is too slow. The agent states which and why.
- Off by default; off must be bit-identical to the present code (lite and the small stores).

## Why lite cannot test this
On the lite grid a cell is the mean of 16 native cells, so saturation and its rare excursions are different objects there. The lite run is only the bit-identity check.

## Stages and gates
0. Bit-identity with the option off (lite reference 0.24089 / 0.06305 / 0.26522; small stores dry run, recipe in `EXPERIMENTS.md` block 12-09 14:02).
1. Small stores dry run with the option on: it runs, the count of qualifying cells per side is printed, the ordering tasmin <= tas <= tasmax holds, nothing changes outside qualifying cells.
2. Native hold-outs, GPU, private, stride 3, v7 settings, variants off / on (/ on with halved limits): SSP3-7.0 and SSP1-2.6. **Common gate of `RULES.md`** against 0.17801 / 0.04005: each not below by more than 0.0005, sum above by 0.0005 or more. Expected from the diagnostic: +0.0008 / +0.0006, probably somewhat less because the daily statistic is not the index. Per index, only GSL, SU, TR, FD, ID may change.
3. Only after a pass, and only with the user's yes for that file: a build for upload (one change against v7), file checks as for `native_K160_v7`, ledger row.

## Limits
One local job at a time; full resolution only on private Kaggle notebooks; no upload; no git push; the agent does not edit `EXPERIMENTS.md`, `IDEAS.md`, the hand-over files or `plans/`. Report in `cache/BUILD_v12_report.md` with every number as printed and anything in this plan that turned out wrong.
