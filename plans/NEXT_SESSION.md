# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:42 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-10 14:52 IST (replaces the list that stood here)
1. `date`; the submissions list (last must be ref 59638994, 0.10406, unless an upload was made since). Kaggle calls: `python -m kaggle ...` (system Python).
2. **`subs/native_K128_v10qdm_f64.parquet` (ledger row 12, predicted 0.1051) waits for the user's yes for the 12-11 slot** (opens 05:30 IST). If yes: verify SHA-256 ec5c546881ea81ca5a43bf163024697f124e8233525690cdbabb878c37bfe4e0, list before, one upload (`-m "native K128 v10qdm: rain quantile mapping"`), list after, record ref and score.
3. **Read `climx-emu-v16a` / `-v16b` / `-v16c`** into `EXPERIMENTS.md`: A17 gate (against 0.18081 / 0.04082: neither below by more than 0.0002, sum above by 0.0003 or more; the smaller member count if both pass); v16c is the SSP5-8.5 record for A16. A17 passes: build (`kernels/make.py emu`, v10qdm cfg + `K_pr`, `test=True`), check against v10qdm (temperature indices must be identical), ledger row 13.
4. **Re-check other closed options at the settings of the files** (guard of 12-10): anything closed at K=64 or before pool centring. Candidates: distance-weighted repeated templates (`wscale=1.5` passed lite at K=128 on 12-07 and was never run natively), the asymmetric spread, QDM with more quantile levels. Each as its own row in `IDEAS.md` with a gate first.
5. Ask the user by 22:00 IST each evening about the next day's slot.

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
