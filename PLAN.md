# PLAN.md — how we go for first place (written 2026-12-05 01:47 IST; update when a decision changes)

## The target
- The public leaderboard **is** the final ranking (organizer, forum 756766). Top on 12-04: 0.12458 (KAIST CILAB, 5 submissions, last on 10-02, method unknown). Then a plateau of ~120 teams at 0.100-0.111 on public analog-year recipes. **We need > 0.1246.**
- We have 10 submission slots left (12-05 05:30 IST to the deadline 12-15 16:29 IST). Nothing may be fitted to the leaderboard, so every choice is made on held-out training scenarios.

## What the score rewards (docs/PROBLEM.md, LESSONS F1-F10)
1. The **expected** annual index per land cell and year, not one weather realization. Noise of our own estimate costs score: with N independent members the loss is about (noise share)/N.
2. **No per-cell bias**: only full-resolution daily fields (lite output scored -0.496).
3. **The calendar**: the truth's 2100 has 364 days, and in saturated cells that single drop is the whole variance (nNSE 1 or ~0). Our 2100 must have 364 days and saturated cells must stay saturated in every member.
4. The **forced change** per cell and season, driven by the right global warming level (the driver) and, where it matters, by regional aerosols.
5. The shared start: all SSPs branch from the same 2014 state, so the first year(s) of SSP2-4.5 share weather with the training SSPs.

## The method (one emulator of daily fields; rules N1/N1b respected, forum rulings in docs/COMMUNITY.md)
- **Templates**: real training years (hist 1961-2014, SSP1-2.6, 3-7.0, 5-8.5; 365-day years only) at full resolution.
- **Driver**: `src/driver.py`, effective forcing -> five response boxes; hold-out error 0.04-0.14 K.
- **Mapping** (`src/core.py`): each template day is moved from the template year's forcing state to the target year's: temperatures by a per-cell, per-season mean shift and spread ratio; precipitation by a per-cell monthly factor. The response is fitted on the training daily fields. A good mapping lets *every* training year serve *every* target year, which is what makes N large.
- **Members**: for each target year the K nearest templates in warming level; early years get same-year templates of the training SSPs. Indices per member, plain mean.
- **Indices**: `src/fastidx.py` (identical to the official code on lite: 0 differences in 18,576 cell-years per index) for all runs; finals are also recomputed with the official code on a sample, because the organizers recompute finalists from the daily fields.
- **Unscored (ocean) cells**: same emulator, few members, thinned template pool; they do not enter the score but must be finite.

## Where the points above the plateau should come from (to be measured, in this order)
| # | lever | test | status |
|---|---|---|---|
| 1 | driver with memory and level-dependent response | hold-out GMST error | done: 0.14 / 0.04 / 0.08 K |
| 2 | exact calendar (364-day 2100) | lite hold-outs | done: +0.06 on lite hold-370 |
| 3 | more members through a wider template window | K sweep on lite and native | running |
| 4 | same-year templates for 2015 (and a fading share after) | lite hold-outs | queued |
| 5 | spread (variance) response; quadratic response | lite hold-outs | queued |
| 6 | regional aerosol predictor (SSP2-4.5's aerosol path differs from its warming-level analogs) | hold-out error of decadal monthly means per cell, then indices | to build |
| 7 | fast/slow warming components as separate predictors (land-sea contrast under stabilisation) | same | to build |
| 8 | smoothing of fitted response parameters in season/space (allowed, forum 759538) | native hold-outs | to build |
| 9 | saturated-cell hygiene (no spurious sub-threshold days) | count of broken saturated cells in hold-outs | to build |

## Validation
- Lite (minutes, laptop): ranks ideas. Both hold-outs (SSP3-7.0 and SSP1-2.6) and the 2071-2100 window.
- Native (Kaggle GPU kernel on the packed stores): confirms a candidate on both hold-outs before any upload. The public recipe's native hold-outs (0.036 / 0.180) gave 0.100 on the board; that is the yardstick.
- A gain smaller than the spread between K=64 and K=128 runs is no gain.

## Compute
- Kaggle kernels, private: `climx-store-a/b` (repack, CPU), `climx-emu-*` (emulation, GPU). Laptop: lite only, one job at a time.
- Reproducibility package from the same code: stores from the organizers' files (SHA-256 checked), fitted response = the weights, fixed picks (no randomness so far), inference well inside 24 h.

## Submissions (gate in RULES.md; the user says yes to each file)
- Next slot (opens 12-05 05:30 IST): the first native build that is positive on both native hold-outs. It calibrates native hold-out vs leaderboard.
- Then one pre-registered step per day (PREDICTIONS.md), largest expected gain first. Last two days: finals only; two finals apart on the least certain choice.
- Top-6 teams must hand a private GitHub repo to the organizers by 12-15 (grace to 12-22): keep the repo clean and the model card current.

## Risks
- KAIST's 0.1246 may come from a method the 10-15 rules now forbid, or from something we have not thought of; we cannot know. We aim at the number.
- Kaggle limits (GPU quota 30 h/week, 20 GB output per kernel, 12 h sessions).
- The driver's SSP2-4.5 path cannot be validated directly; finals differ on it if it stays the least certain choice.
