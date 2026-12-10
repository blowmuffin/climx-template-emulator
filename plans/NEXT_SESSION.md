# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:42 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-10 11:59 IST (replaces the list that stood here)
1. `date`; the submissions list (last must be ref 59638994, 0.10406). Kaggle calls: `python -m kaggle ...` (system Python).
2. **Read `climx-emu-v14a` / `-v14b`** (A15, pushed 12-10 11:41 IST; four variants: plan limits, gsl 1.0, gsl 2.0, gsl 1.0 + tr 0.5). Gate against the first variant (0.17953 / 0.04081): neither hold-out below by more than 0.0002, sum above by 0.0003 or more; the smallest limits that pass are taken. Pass: build with `kernels/make.py emu` (v9sat cfg with the new limits, `test=True`), check as v9sat, ledger row 12, ask the user for the 12-11 slot. Fail: close A15; v9sat stays.
3. **The vein that worked is the form of the score** (per-cell bounded score, cells scored only if their variance is above the cut-off, the 364-day year 2100). Diagnostics: `research/saturated_cells.py`, `flat_bands.py`, `region_table.py`. The low end and single regions gave nothing common to both hold-outs. Any further idea here: `IDEAS.md` first, gate before the run, control where one exists.
4. Ask the user by 22:00 IST each evening about the next day's slot. Files without a validated gain (rows 9, 10) are now behind v9sat; do not propose them.
5. B4 (write-up, model card, export) is due from the top 6 only.

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
