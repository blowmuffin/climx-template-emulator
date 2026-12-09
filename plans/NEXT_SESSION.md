# NEXT_SESSION.md — written 12-09 14:06 IST by the session that ran the v9 screen; do-first list rewritten 15:45 IST

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` (sections 4 to 6), then the top three blocks of `EXPERIMENTS.md`. Every time you log comes from `date`.

## State in five lines
- Best upload: v7 0.10262 (ref 59580591). No upload on 12-10: the user said "No, hold the slot" on 12-09 for `subs/native_K128_v8fs_f64.parquet`. Five slots remain (12-11 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- Everything the plan had as a candidate is closed with numbers: sulphur predictor (lite gate passed, native mirror +0.0002 against the +0.0003 needed, and a placebo gains as much), half-year spread split, template choice by level and log sulphur (`IDEAS.md` A2, A4h, A5). Nothing is adopted; the base is still v7.
- New tools in the code (off by default, commit a13c872): `sd_warm`/`sd_cold`, `so2_sel`, lite `placebo=<seed>`, `research/v9_scores.py` (window scores of saved lite predictions). The small local stores are back in `%TEMP%\st_a`, `st_b`; recipe in `EXPERIMENTS.md` (block 12-09 14:02).
- A placebo regression predictor moves the lite score by sd 0.005 (SSP5-8.5) and 0.0014 (SSP3-7.0). No second predictor is accepted on less.
- No local job is running.

## Update 12-09 15:45 IST (replaces the list that stood here)
1. `date`; the submissions list (last must be ref 59580591). Kaggle calls: `python -m kaggle ...` (system Python; the venv's package lacks `six`).
2. **Read `climx-emu-v12a` (hold SSP3-7.0) and `-v12b` (hold SSP1-2.6)**: three LOSO lines each (centre 0.5 / 0.75 / 1.0; stride 3; references 0.17801 and 0.04005). Download with `kernels output ... -p cache/v12a|v12b`. Apply the gate of `IDEAS.md` A11 (each hold-out not below centre 0.5 by more than 0.0005, sum above by 0.0005 or more) and record the lines in `EXPERIMENTS.md` and A11.
   - Passes: build the file with the passing strength (one change against v7; `kernels/make.py emu`, GPU, `test=True`), check it as `native_K160_v7` was checked (block 12-09 15:41), ledger row 11. Then write the code-free plan for A12 (the same centring for rain and for the daily spread) and give it to an Opus agent; lite first, then the small stores, then native hold-outs.
   - Fails or flat: close A11 and A12 with the numbers. Then the user's question below decides what comes next.
3. **By 22:00 IST on 12-10 ask the user about the 12-11 slot.** On disk: `native_K128_v8fs_f64` (row 9, declined once) and `native_K160_v7_f64` (row 10, checked). Say plainly that neither has a validated gain, that K=160 for rain was never run natively, and that an unused slot is lost.
4. **Open question to the user (12-09, not answered):** "if we dont find anything lets train the full model ourself". The rules allow a trained emulator. Against it: the organizers' neural baselines score -0.48 / -0.45 at full resolution, the metric punishes per-cell bias first, the full data is about 170 GB, and six days remain. Do not start it without the user's word; if the user says yes, write a plan first and test on lite.
5. Other open rows: A7 (selection per latitude band), A8 (rain from all templates with monthly quantile mapping). Use the placebo and the window scorer on every second predictor.

## Needs the user
- Yes or no on each upload, the evening before.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external.
- One local job at a time; full resolution only on private Kaggle notebooks; never push git; never print the token.
- End the session by rewriting this file and the top block of `HANDOFF.md`, and commit.
