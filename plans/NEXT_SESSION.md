# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:42 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-10 10:09 IST (replaces the list that stood here)
1. `date`; the submissions list (last must be ref 59580591 unless the user said yes to an upload since). Kaggle calls: `python -m kaggle ...` (system Python).
2. **A14 waits for the user's answer** (build and test, or close). If yes: write a code-free plan first. Outline: a two-pass rule on daily fields, per cell and realization, that removes the rare run which ends the saturation (for GSL the 6-day run below 5 degC after 1 July; for SU, TR, FD, ID the few days on the wrong side of the threshold) only where the emulator's own rate of such events is below the limit; limits fixed in advance from the diagnostic (GSL 0.5 day per year, SU 0.1, TR 0.2, FD and ID 0.1); lite cannot test it (lite cells are not saturated in the same way), so small stores dry run, then native hold-outs with the common gate; describe it openly in the write-up. If no: close A14 in `IDEAS.md`.
3. **Slots.** Ask the user by 22:00 IST each evening about the next day's slot, but not again about the same two files (rows 9, 10) without something new.
4. Ideas: everything in A1-A13 is closed except A6 and A8. The metric-structure diagnostics of 12-10 (`saturated_cells.py`, `flat_bands.py`, `region_table.py`) are the last place something was found; the low end (flat zero) and single regions gave nothing common to both hold-outs.

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
