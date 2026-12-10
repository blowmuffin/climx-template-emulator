# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:42 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-10 11:41 IST (replaces the list that stood here)
1. `date`; the submissions list. Kaggle calls: `python -m kaggle ...` (system Python).
2. **`subs/native_K128_v9sat_f64.parquet` (ledger row 11) waits for the user's yes.** If yes: verify the SHA-256 (d17942d4e7e3261709af3d6fccf434438a398efd092f16f37ac26fb9d8432904), list before, one upload (`-m "native K128 v9sat: saturated cells"`), list after (uploads have timed out before: check the list, never upload twice), record ref and score in `EXPERIMENTS.md` and the ledger.
3. After the score: if it carries (0.1030 or more), the same vein has one more step, a looser GSL limit (new row in `IDEAS.md` with its own gate before any run: hold-outs with gsl 1.0 and 2.0 against 0.5). If it does not carry, say so plainly and keep v7.
4. Remaining slots: ask the user by 22:00 IST each evening.
5. The measured ceiling is about 0.107 (oracle block of 12-10). B4 (write-up, model card, export) is due from the top 6 only.

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
