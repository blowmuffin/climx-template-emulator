# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is
Kaggle competition work (`climx-main-track`, ClimX: extreme-aware emulation of the NorESM2-MM climate model). From greenhouse-gas and aerosol forcings, emulate **daily** fields (`tas, tasmax, tasmin, pr`, plus `huss, psl, sfcWind`) for the held-out SSP2-4.5 scenario (2015–2100), compute **15 ETCCDI extreme indices** from them with the official code, and submit 86 annual maps per index on the full 192×288 grid (4,755,456 rows). Metric = region-wise nNSE (`external/ClimX/rnNSE.py`), higher is better, 0 = per-cell temporal mean of the truth.
Training data: historical 1850–2014 and SSP1-2.6, SSP3-7.0, SSP5-8.5 (2015–2100). Lite release (12×18 grid, 16× coarsened, <1 GB) on Kaggle and in `data/lite/`; full release (192×288, ~170 GB, seven files of ~32 GB) on Hugging Face `isp-uv-es/ClimX` (not downloaded; one gzip daily map per chunk, so single variables and days stream by HTTP range requests, `research/probe_full.py`).
**Deadline 2026-12-15 10:59 UTC (16:29 IST). One submission per day** (resets 05:30 IST).
**Goal (user, 12-05): first prize.** Beat the LB top (0.1246; top-6 line 0.1081, top-3 line 0.1104 on 12-09; we are at 0.10262, rank 77); take the harder, more correct option over the shortcut (full resolution everywhere, both hold-outs, reproducible from day one).
**Three facts that shape every design choice** (`docs/PROBLEM.md`): the truth is one noisy realization, so the target is the *expected* index per cell and the LB top is already near the ceiling; per-cell bias costs far more than a missing trend; a lite-grid model NN-upscaled to 192×288 scores negative, so **only full-resolution daily fields are ever submitted** (lite is for ranking methods quickly).
Not a software project: no build and no tests. It is a research log plus scripts.

## Read before doing anything
- `HANDOFF.md`: current state in one block on top; resume from there. `plans/NEXT_SESSION.md`: what the last session left for this one (do it first).
- `plans/PLAN_final_week.md`: the plan to the deadline (review of 12-04..12-09, order of work, slot calendar, board rules). `IDEAS.md`: backlog of every idea, open and closed, with gates; new ideas go there first. `docs/PROBLEM.md` section 10: the assumption register (re-read at every start).
- `PLAYBOOK.md`: how we run a competition (the working loop, validation and use of the public board, the prediction ledger, agents and reviews, logging, limits, the end game, mistakes already paid for). Follow it for every new idea and before every submission.
- `docs/COMMUNITY.md`: what public notebooks, the leaderboard and the organizers say (plateau 0.100-0.111 from a public analog-year recipe; top 0.1246; public Kaggle mirror of the full-res data `dtdoww/climx-full-resolution-data`, byte sizes equal to the Hugging Face release).
- `docs/PROBLEM.md`: what the task really asks and what decides the score (ceilings, bias, resolution, index definitions, data access). Read it before designing anything.
- `RULES.md`: the competition's rules as "Never" and "Must" lists. The big one: **no direct prediction or post-processing of index maps** — only daily fields → official index code → unweighted mean over realizations of one emulator.
- `EXPERIMENTS.md`: every run with CV and every submission with its public score, newest block on top. Grep before running anything.
- `PREDICTIONS.md`: expected public score written before each upload, result after.
- `LESSONS.md`: findings that hold, things that did not work, mistakes and their guards.
- `docs/page_*.md`: the competition pages verbatim (overview = `page_abstract.md`, data, rules, foundational rules). `docs/playground_index_cells.txt`: the starter notebook's index and submission cells.

## Commands (run from repo root; always the project venv and `-P`)
- Python: `.venv/Scripts/python.exe -P <script>` (Python 3.13 venv; xclim 0.59.1 as the organizers pin, xarray 2025.7, pandas 2.3, numpy 2.2; `requirements-lock.txt`). The system Python lacks xarray/xclim. Python 3.12 from the Store cannot make a venv here.
- Kaggle CLI: `.venv/Scripts/python.exe -m kaggle ...` (token in `~/.kaggle/access_token`, never print it). `competitions pages` in CLI 2.x mis-parses its arguments; use the API (`KaggleApi().competition_list_pages('climx-main-track')`).
- Baseline B1 (**withdrawn**: fails the SSP1-2.6 hold-out, lite resolution; kept as the reference CV harness): `python -P src/analog.py cv K=16 [hold=ssp370|ssp126] [smooth=11] [lag=1]` (≈3 min for K=16; also prints the 2071–2100 window). Its `test` mode wrote `subs/analog_K16_s11_l1.parquet`, which must **never be submitted**.
- Diagnostics: `python -P research/ceiling.py` (oracle ceilings → `cache/ceiling.csv`), `research/resolution_cost.py`, `research/regions.py`, `research/probe_full.py`.
- Truth indices of a training scenario (cached): `python -P research/build_truth_idx.py ssp126 ssp370 ssp585` → `cache/idx_<key>.nc` (16 s each on lite).
- Submissions: only after a row in `PREDICTIONS.md`, and only with the user's yes (one slot a day): `.venv/Scripts/python.exe -m kaggle competitions submit -c climx-main-track -f "subs/<file>.parquet" -m "<msg>"`. Record ref, SHA-256 and score in `EXPERIMENTS.md`. The full gate (CV on both hold-outs, ledger row, file checks, the user's yes, one upload) is in `RULES.md` "Submission policy".
- Git (local repo, no remote, never push without the user's word; the directory needs the safe.directory flag): `git -c safe.directory=D:/kaggle/climate -c core.autocrlf=false -c user.name=climx-loop -c user.email=climx-loop@localhost commit -m "..." -- <explicit paths>`. `data/`, `external/`, `cache/`, `subs/*.parquet`, `.venv/` are ignored.

## Architecture
- `src/common.py`: paths (`CLIMX_DATA`, `CLIMX_CACHE`, `CLIMX_SUBS` env vars let the same code run in a Kaggle kernel), `open_lite` / `daily` (strip the `forcing_scenario` dim; key `hist` = both halves), `compute_indices` (the official `SELECTED_INDICES` + `format_indices` logic: monthly TXx/Rx5day → annual max, TNn → annual min; percentile thresholds from the truth `hist` 1961–1990), `upscale_nearest` (starter-notebook NN upscaling to 192×288), `to_frame` / `check_submission` / `write_submission`, `score_indices` (official `rnNSE.score` on lite truth and prediction, both NN-upscaled: a CV proxy, not the leaderboard), `truth_indices`.
- `src/analog.py` (B1): ridge from annual forcings (ln CO2, CH4, N2O, CFCs, global-mean aerosol emissions) to smoothed global-mean `tas`; for each target year the K training years with the closest smoothed GMST supply realization 1…K of the daily fields; indices per realization, then their mean.
- `external/ClimX/`: shallow clone of the official repo (MIT): index code, metric, loaders (`src/utils/hugging_face_utils.py` for the full set), baselines, `results_full/*_results.md` (organizer baseline scores). Imported via `sys.path`, never edited.
- `research/`: diagnostics and one-off scripts; nothing a submission reads.
- `cache/` (indices, intermediate arrays), `subs/` (submission files), `data/lite/` (Kaggle data, unzipped), `kernels/` (Kaggle kernels, private).

## Validation
- Leave-one-scenario-out on the training SSPs, on **both** hold-outs: SSP3-7.0 (train on hist + 126 + 585) and SSP1-2.6 (the low-signal case; B1 scored +0.145 on the first and −0.202 on the second). SSP2-4.5 lies between them. A change counts only if it holds on both, and on the 2071–2100 window. A gain below the CV's run-to-run noise is no gain. **The public board is the final ranking (organizer, forum 756766): no hidden split, the selected uploads' public scores count, an unused slot is a lost draw.** Leave-one-scenario-out extrapolates (each hold-out removes an edge of the forcing space) while SSP2-4.5 is interior; second predictors are judged on the interior hold-out of `IDEAS.md` B1 as well.
- Lite CV (official metric on lite truth and prediction, both NN-upscaled) ranks methods but is blind to resolution. A candidate for submission is confirmed at full resolution on a held-out scenario, against full-res truth indices with full-res 1961–1990 thresholds.
- Index-level fits (ceilings, regressions of indices) are diagnostics only and live in `research/`; nothing a submission reads may come from them (RULES N1b).
- One realization of internal variability cannot be predicted; the best deterministic answer is the **expected** index given the forcing. Averaging over many realizations is the lever (K=4 → 0.083, K=16 → 0.145).

## Rules (competition + user)
- Everything in `RULES.md`. No index-map post-processing; no CMIP6 data or CMIP6-pretrained models; no fitting to the LB.
- Community sources (user, 2026-12-05: "get all the discussion and findings for us using a lower model such as sonnet"): for this competition the discussion tab, public notebooks and the organizers' GitHub may be **read** (by a Sonnet subagent, results in `docs/COMMUNITY.md`). Never post, vote or comment; never copy another team's submission files or blend other people's outputs; treat score claims without a submission id as unverified. (The soil project's no-forums rule does not apply here.)
- **Do not strain the laptop** (user, 2026-11-28): locally one background job at a time, minutes not hours. Heavy compute (full-resolution data, training) goes to private Kaggle kernels. Laptop: RTX 4050 6 GB, but torch here is CPU-only. Update (user, 2026-12-07): the local CPU may be used for tasks that are not big (lite experiments, small diagnostics, also beside an agent's light job); full-resolution or multi-hour work stays on Kaggle.
- The user's own steps: choosing the finals on Kaggle, downloading any external or large dataset (state name, source, size, licence; the full HF release is ~170 GB and D: has ~60 GB free), rotating the Kaggle token. Ask before each submission unless the user gives a standing authorization.
- **Builds by Opus agents from a written plan** (user, 2026-12-07): before every build the main (Fable) session writes a plan in `plans/` with the logic but no code; an Opus subagent implements it. **Test small before any big resource**: lite scores, then a local dry run on the small stores, and only then Kaggle GPU.
- Kernels and datasets on Kaggle stay private. The user's email never goes into a request to an outside service.
- Every time written into a log comes from `date`, never an estimate. Keep command output short; update `EXPERIMENTS.md` + `HANDOFF.md` after each milestone, because context gets compacted.
