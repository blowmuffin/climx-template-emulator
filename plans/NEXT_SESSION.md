# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:42 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-10 10:01 IST (replaces the list that stood here)
1. `date`; the submissions list (last must be ref 59580591 unless the user said yes to an upload since). Kaggle calls: `python -m kaggle ...` (system Python).
2. **Read section 8 of `docs/COMMUNITY.md`** (fourth sweep, Sonnet agent, started 12-10 about 10:00 IST). Any new ruling or method hint goes to `IDEAS.md` first, with a gate, before any build.
3. **Slots.** Ask the user by 22:00 IST each evening about the next day's slot. Files: `native_K128_v8fs_f64` (row 9), `native_K160_v7_f64` (row 10); the user held the slot for both (12-09, 12-10). Do not re-ask about the same file without something new to say.
4. **Ideas: all of A1-A13 are closed except A6 (nothing to mix) and A8 (rain from all templates with monthly quantile mapping; our seasonal form failed on SSP1-2.6).** Before any new build: the control rule of 12-10 (a version of the change without its physical reason must gain less than half) and the noise figures above.
5. Due from the top 6 only: B4 (write-up, model card, clean export). Not started.

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
