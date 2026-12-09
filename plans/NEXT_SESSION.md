# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Do first, in this order
1. `date`; the submissions list (last must be ref 59580591).
2. Kaggle status of `climx-emu-b8` (GPU build of the base with K=160 -> `native_K160_v7.parquet`, pushed 12-09 14:04 IST). When complete: download to `cache/b8`, run the file checks as for v7 (`research/check_v7.py` / `check_v8.py` pattern: rows, ids, finite, land means inside the three truths, calendar cells, difference to v7 per index), write the float64 copy as for v7, record both hashes, and write ledger row 10 (expected: v7's score, +-0.001; a plain draw, no expected gain).
3. `climx-emu-v11c` (SSP1-2.6 with the sulphur predictor, for the record): read its two LOSO lines into `EXPERIMENTS.md`. `climx-emu-v11s0..s4` are parts of a file that will not be used: nothing to do with them.
4. **By 22:00 IST on 12-10 ask the user about the 12-11 slot.** Two files, both draws without an expected gain: `native_K128_v8fs_f64` (ledger row 9, declined once for 12-10) and `native_K160_v7` (if checked). Say plainly that neither has a validated gain and that an unused slot is lost.
5. Then the open question of this week: there is no candidate with an expected gain. Before any new build, write a short plan and have it reviewed. Open rows worth a look: A7 (selection per latitude band, asked about by a team at 0.1074), A8 (rain from all templates with monthly quantile mapping), and the rulings of 12-08 not yet used (forcing-dependent sampling, more members for rain). Use the placebo and the window scorer on every second predictor from now on.

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
