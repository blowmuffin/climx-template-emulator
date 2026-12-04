# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is
Kaggle competition work (`climx-main-track`, ClimX: extreme-aware emulation of the NorESM2-MM climate model). From greenhouse-gas and aerosol forcings, emulate **daily** fields (`tas, tasmax, tasmin, pr`, plus `huss, psl, sfcWind`) for the held-out SSP2-4.5 scenario (2015–2100), compute **15 ETCCDI extreme indices** from them with the official code, and submit 86 annual maps per index on the full 192×288 grid (4,755,456 rows). Metric = region-wise nNSE (`external/ClimX/rnNSE.py`), higher is better, 0 = per-cell temporal mean of the truth.
Training data: historical 1850–2014 and SSP1-2.6, SSP3-7.0, SSP5-8.5 (2015–2100). Lite release (12×18 grid, 16× coarsened, <1 GB) on Kaggle and in `data/lite/`; full release (192×288, ~170 GB, seven files of ~32 GB) on Hugging Face `isp-uv-es/ClimX` (not downloaded).
**Deadline 2026-12-15 10:59 UTC (16:29 IST). One submission per day** (resets 05:30 IST).
Not a software project: no build and no tests. It is a research log plus scripts.

## Read before doing anything
- `HANDOFF.md`: current state in one block on top; resume from there.
- `PLAYBOOK.md`: how we run a competition (the working loop, validation and use of the public board, the prediction ledger, agents and reviews, logging, limits, the end game, mistakes already paid for). Follow it for every new idea and before every submission.
- `docs/PROBLEM.md`: what the task really asks and what decides the score (ceilings, bias, resolution, index definitions, data access). Read it before designing anything.
- `RULES.md`: the competition's rules as "Never" and "Must" lists. The big one: **no direct prediction or post-processing of index maps** — only daily fields → official index code → unweighted mean over realizations of one emulator.
- `EXPERIMENTS.md`: every run with CV and every submission with its public score, newest block on top. Grep before running anything.
- `PREDICTIONS.md`: expected public score written before each upload, result after.
- `LESSONS.md`: findings that hold, things that did not work, mistakes and their guards.
- `docs/page_*.md`: the competition pages verbatim (overview = `page_abstract.md`, data, rules, foundational rules). `docs/playground_index_cells.txt`: the starter notebook's index and submission cells.

## Commands (run from repo root; always the project venv and `-P`)
- Python: `.venv/Scripts/python.exe -P <script>` (Python 3.13 venv; xclim 0.59.1 as the organizers pin, xarray 2025.7, pandas 2.3, numpy 2.2; `requirements-lock.txt`). The system Python lacks xarray/xclim. Python 3.12 from the Store cannot make a venv here.
- Kaggle CLI: `.venv/Scripts/python.exe -m kaggle ...` (token in `~/.kaggle/access_token`, never print it). `competitions pages` in CLI 2.x mis-parses its arguments; use the API (`KaggleApi().competition_list_pages('climx-main-track')`).
- Baseline B1: `python -P src/analog.py cv K=16 [hold=ssp370] [smooth=11] [lag=1]` (≈3 min for K=16) and `python -P src/analog.py test K=16` → `subs/analog_K16_s11_l1.parquet` (90 MB).
- Truth indices of a training scenario (cached): `python -P research/build_truth_idx.py ssp126 ssp370 ssp585` → `cache/idx_<key>.nc` (16 s each on lite).
- Submissions: only after a row in `PREDICTIONS.md`, and only with the user's yes (one slot a day): `.venv/Scripts/python.exe -m kaggle competitions submit -c climx-main-track -f "subs/<file>.parquet" -m "<msg>"`. Record ref, SHA-256 and score in `EXPERIMENTS.md`.

## Architecture
- `src/common.py`: paths (`CLIMX_DATA`, `CLIMX_CACHE`, `CLIMX_SUBS` env vars let the same code run in a Kaggle kernel), `open_lite` / `daily` (strip the `forcing_scenario` dim; key `hist` = both halves), `compute_indices` (the official `SELECTED_INDICES` + `format_indices` logic: monthly TXx/Rx5day → annual max, TNn → annual min; percentile thresholds from the truth `hist` 1961–1990), `upscale_nearest` (starter-notebook NN upscaling to 192×288), `to_frame` / `check_submission` / `write_submission`, `score_indices` (official `rnNSE.score` on lite truth and prediction, both NN-upscaled: a CV proxy, not the leaderboard), `truth_indices`.
- `src/analog.py` (B1): ridge from annual forcings (ln CO2, CH4, N2O, CFCs, global-mean aerosol emissions) to smoothed global-mean `tas`; for each target year the K training years with the closest smoothed GMST supply realization 1…K of the daily fields; indices per realization, then their mean.
- `external/ClimX/`: shallow clone of the official repo (MIT): index code, metric, loaders (`src/utils/hugging_face_utils.py` for the full set), baselines, `results_full/*_results.md` (organizer baseline scores). Imported via `sys.path`, never edited.
- `research/`: diagnostics and one-off scripts; nothing a submission reads.
- `cache/` (indices, intermediate arrays), `subs/` (submission files), `data/lite/` (Kaggle data, unzipped), `kernels/` (Kaggle kernels, private).

## Validation
- Leave-one-scenario-out on the training SSPs, default hold-out **SSP3-7.0** (train on hist + 126 + 585). SSP2-4.5 lies between 126 and 370, so held-out 370 is a fair, slightly harder proxy; also check `hold=ssp126` before trusting a change. Score = official metric on lite truth upscaled; the leaderboard uses full-res truth, so absolute levels differ (lite truth is smoother) but rankings should carry over.
- One realization of internal variability cannot be predicted; the best deterministic answer is the **expected** index given the forcing. Averaging over many realizations is the lever (K=4 → 0.083, K=16 → 0.145).

## Rules (competition + user)
- Everything in `RULES.md`. No index-map post-processing; no CMIP6 data or CMIP6-pretrained models; no fitting to the LB.
- Do not use Kaggle forums or discussions (user rule from the soil project, 2026-11-26).
- **Do not strain the laptop** (user, 2026-11-28): locally one background job at a time, minutes not hours. Heavy compute (full-resolution data, training) goes to private Kaggle kernels. Laptop: RTX 4050 6 GB, but torch here is CPU-only.
- The user's own steps: choosing the finals on Kaggle, downloading any external or large dataset (state name, source, size, licence; the full HF release is ~170 GB and D: has ~60 GB free), rotating the Kaggle token. Ask before each submission unless the user gives a standing authorization.
- Kernels and datasets on Kaggle stay private. The user's email never goes into a request to an outside service.
- Every time written into a log comes from `date`, never an estimate. Keep command output short; update `EXPERIMENTS.md` + `HANDOFF.md` after each milestone, because context gets compacted.
