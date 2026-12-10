# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:42 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-10 08:42 IST (replaces the list that stood here)
1. `date`; the submissions list (last must be ref 59580591). Kaggle calls: `python -m kaggle ...` (system Python).
2. **Read `cache/BUILD_v10_report.md`** (Opus agent, plan `plans/BUILD_v10_bands.md`: template choice per latitude band, lite). Check its reference lines (0.24089 / 0.06305 / 0.26522) and the control, merge it into `EXPERIMENTS.md`, update `IDEAS.md` A7.
   - Passes the lite gate: plan the native stage (per-band picks in `src/pipeline.py`, small stores dry run, then GPU hold-outs stride 3 against 0.17801 / 0.04005).
   - Fails: close A7. Then the user's stated next step is a trained model: write a plan first (what is trained, on what, the lite test and its gate) and say plainly what the evidence is (organizer neural baselines -0.48 / -0.45; three training scenarios only; bias first).
3. **By 22:00 IST on 12-10 ask the user about the 12-11 slot.** On disk: `native_K128_v8fs_f64` (row 9, declined once) and `native_K160_v7_f64` (row 10). Neither has a validated gain; K=160 for rain was never run natively; an unused slot is lost.
4. Closed on 12-10: A11 (native centring strength flat), A12 (not built). Still open: A8 (rain from all templates with monthly quantile mapping; our seasonal form failed on SSP1-2.6).

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
