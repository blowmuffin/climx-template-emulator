# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:42 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-10 09:49 IST (replaces the list that stood here)
1. `date`; the submissions list (last must be ref 59580591 unless the user said yes to an upload since). Kaggle calls: `python -m kaggle ...` (system Python).
2. **Read `cache/BUILD_v11_report.md`** (Opus agent, `plans/BUILD_v11_trained.md` stage 0: trained shared response model, lite diagnostic). Check that the baseline line reproduces, that the held-out scenario entered nothing, the inner weight w, and control (b). Merge into `EXPERIMENTS.md`, update `IDEAS.md` A13.
   - Passes the gate (z2 down by 0.5 or more on two hold-outs, not up by more than 0.2 on the third, control (b) under half): write the stage 1 plan (the correction as an extra mean shift in the lite emulator, common gate; then native on the small stores and GPU hold-outs).
   - Fails: close A13 with the numbers and tell the user plainly that the trained model was tried in the form with the best chance.
3. **Slots.** Two files on disk without a validated gain (`native_K128_v8fs_f64` row 9, `native_K160_v7_f64` row 10). The user was asked on 12-10 whether to use the 12-10 slot; ask again by 22:00 IST each evening for the next day's slot. An unused slot is a lost draw; the board is the only test of the interior scenario.
4. Closed on 12-10: A7, A11, A12. Still open: A8 (rain from all templates with monthly quantile mapping; our seasonal form failed on SSP1-2.6).

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
