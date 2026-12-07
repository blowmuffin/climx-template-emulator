# Build plan v6 — close the gap to the top of the plateau (written by Fable, 2026-12-07; executed by an Opus agent)

## Goal
Find which of the plateau's ingredients improve our emulator on held-out training scenarios, and deliver the settings for the next submission file. Current file: v3, public 0.10185. Hold-out reference at full resolution (every 3rd land cell, 128 members): SSP3-7.0 0.1768, SSP1-2.6 0.0396, SSP5-8.5 0.2084. Lite reference with the same settings (64 members): 0.2413 / 0.0595.

## Read first
HANDOFF.md (top two update blocks), CLAUDE.md, RULES.md (Never list), LESSONS.md (F7-F14, M1-M5), docs/COMMUNITY_1207.md, docs/MODEL_CARD.md. Code: src/driver.py, src/core.py, src/pipeline.py, src/native.py, research/lite_cv.py, kernels/make.py, kernels/emu_body.py.

## Hard limits
- No submission, no upload to the competition, nothing public. Kaggle notebooks stay private.
- Everything acts on daily fields; indices only through the existing index code and the plain mean over members. No per-index switches.
- Choices are made on held-out training scenarios only, never from the leaderboard.
- Laptop: one light job at a time, minutes not hours. No large downloads.
- Kaggle: at most two GPU sessions; one hold-out per notebook; if a live log is silent for three times its last step, treat the run as stalled, record what finished, and remove it. Do not rebuild the stores.
- Do not edit CLAUDE.md, RULES.md, PLAN.md or memory. Log results in EXPERIMENTS.md (newest block on top, times from the clock), commit with the project's git command and explicit paths.

## Candidates, in this order (one at a time, each against the current settings)
1. **Same-year share for 2015-2019.** A share of the members of each early target year takes the same calendar year of the training scenarios as template; the share decays year by year (the public recipe uses 60, 31, 16, 8, 4 percent). The option already exists in the member selection (`same_frac`). Interaction to respect: template years already carry the shared early anomaly in their level, so same-year templates must map with almost no shift. Try the public schedule, a 2015-16 only schedule, and none.
2. **Distance-weighted repeated templates.** Instead of the flat nearest 128, give each template a number of members proportional to a decaying function of its distance in warming level (public recipe: exponential with scale 1.5 K, 160 members, counts by largest remainder). Needs a new way to build the member table; the emulation code accepts repeats. Try scales 0.5, 1.0, 1.5 K.
3. **Pool centring.** For each cell and month, the mean over the pool of (template monthly mean minus fitted value at its level) is not exactly zero for the subset of templates a target year uses. Subtract a fraction (public recipe: half) of the used templates' mean residual from the mapped daily temperatures of that target year. Check first on paper that this is a daily-field operation with one fraction for all cells and indices.
4. **Sulphur regressor.** A second predictor for the monthly-mean response: a fast-response (about 2-year) sulphur-emission series, made orthogonal to the warming level over the pool years, with one global weight on its fitted effect (public recipe 0.5). The response fit already accepts several predictors; the driver has the emission series.
5. **Precipitation quantile-delta mapping.** Per cell and month (or season), the change of wet-day quantiles with the warming level; map each template wet day by the ratio at its own quantile, leave dry days dry, one global strength (public recipe 0.8). Only if 1-4 are done and time remains: it is the largest piece of code and the precipitation indices carry almost no signal at full resolution.

## Stages (do not skip; this is how we avoid wasting GPU time)
- **Stage A, lite (laptop).** Implement the candidate behind an option that is off by default. Confirm that with the option off the lite scores are unchanged to five decimals. Score both hold-outs on lite at 64 members. A candidate passes if it is not worse on either hold-out and better by at least 0.0005 on one. Record every result, including failures.
- **Stage B, dry run (laptop).** For candidates that pass, run the full notebook code path on the small local stores (the fake stores built from lite; see how `kernels/climx_emu_test` is built and run in EXPERIMENTS/HANDOFF) with the option on and off. It must finish without error and the off run must reproduce the earlier output.
- **Stage C, full resolution (Kaggle GPU).** Only after B. One notebook per hold-out (SSP3-7.0, SSP1-2.6, SSP5-8.5), every 3rd land cell, variants = current settings plus the passing candidates singly and combined. Check the first log lines (device, store keys, memory) before leaving a run alone. If the GPU queue does not start a run within 30 minutes, report that instead of waiting longer.
- **Stage D, report.** A table of all variants on the three hold-outs, the recommended settings for the next file, and what was not done. Do not build the submission file; the main session decides.

## What done looks like
EXPERIMENTS.md has the new block; code changes are committed; the final message gives the table, the recommended settings, and any stall or failure with its cause and what should have been done instead.
