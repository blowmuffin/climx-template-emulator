# Build v16: historical years 1850-1960 in the native pool

Written 2026-12-11 21:13 IST by the main session. Logic only. Idea A31 in `IDEAS.md` (gate there).

## Why
The remaining error against the expected value is a per-cell 86-year offset (`research/ev_gap_parts.py`): the
noise of the pool's own state and of the fitted response. The native stores start in 1961; the release has 111
more historical years. On lite the full historical period gave +0.0008, +0.0010 and +0.0015 on SSP1-2.6 in
three runs on three bases, and 0 / +0.0002 / -0.0004 on SSP3-7.0 (12-11: 0.24422 / 0.06497 / 0.28166 against
0.24464 / 0.06346 / 0.28166).

## What exists
- `kernels/store_body.py` with `PART` "A" (hist from the file `hist_train_1932_2014`, years from 1961, and
  ssp126) and "B" (ssp370, ssp585); `kernels/make.py: store(part)` writes the kernel folder; `make.emu`
  lists the two store kernels as sources.
- `src/native.py: Store` reads every store root it is given; one directory per key.
- `src/pipeline.py: make_pool / prepare` build the pool from the key "hist" and the training SSPs; the level
  of a hist year comes from the driver series of the run hist -> first training SSP; several places treat the
  key "hist" specially (sulphur series, same-year lists, the pick table).
- Thresholds (tx90, tn10, pr95 of 1961-1990) come from the existing stores and must not change.

## What to add
1. **Store part "C"** in `store_body.py` / `make.store`: two new keys in one kernel, `hist0` = all years of
   the file `hist_train_1850_1931`, and `hist1` = the years 1932-1960 of the file `hist_train_1932_2014`
   (a job needs a last year as well as a first year; parts A and B keep their present output byte for byte:
   do not change what they write). Same encodings, same land / ocean split and ocean thinning, same meta
   fields. No thresholds are written by part C (if the body writes thresholds per part, part C skips them).
   The SHA-256 of the 1850-1931 file is not in `make.py`: the store notebook computes and logs it and does
   not assert it; the main session compares it with the Hugging Face LFS id afterwards.
   `make.store("C")` writes `kernels/store_c/`. Do not push it.
2. **Pool option** cfg `hist_from` (int, absent = 1961 = present behaviour, byte-identical): when below 1961,
   the pool also takes the years >= hist_from of `hist0` and `hist1` when the store has those keys (error if
   it has not). Everywhere the pipeline or core asks "is this a hist year" (level series, sulphur series,
   same-year lists, the pick table shares, anything else found by reading), the two new keys count as hist.
   Year lists, day counts and the four-day tails across the joins 1931/1932 and 1960/1961 must be right: the
   tail of 1932 is the end of 1931 (other key), the tail of 1961 is the end of 1960. Every 364-day year is
   left out as now.
3. **`make.emu`**: an optional argument that adds `ayushkasare/climx-store-c` to the kernel sources; without it
   the metadata is what it is now.

## Tests, in this order
1. Off = identical on lite (the lite path should not change at all; show one run:
   `K=128 Kp=200 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8` gives
   0.24464 / 0.06346 / 0.28166).
2. Small local stores (recipe in `EXPERIMENTS.md`, block 12-09 14:02; a scratch copy of the dry-run script is
   at the scratchpad path named in the report of build v15, rebuild it if it is gone): build a small part C
   from the lite files the same way the small A and B were made. Then (a) without `hist_from`, with the third
   root present or absent: indices identical to the present code; (b) with `hist_from=1850`: the log shows a
   pool of 54 + 111 more hist years (minus 364-day years), runs through at stride 1 and 3, finite; (c) check
   by direct comparison that the daily values of one cell for 1931, 1932, 1960 and the tails of 1932 and 1961
   in the small store equal the lite files.
3. No Kaggle command, no submission. Edit only `kernels/store_body.py`, `kernels/make.py`, `src/native.py`,
   `src/pipeline.py`, `src/core.py` if needed, and the generated folder `kernels/store_c/`. One commit with
   explicit paths, message ending with `Co-Authored-By: Claude Opus <noreply@anthropic.com>`.

## Report back
The commit id; the off-run numbers; the dry-run results of 2a-2c; the size on disk part C will have at full
resolution (from the array shapes) and the expected run time from the logs of parts A and B if they are in
`cache/` or `kernels/`; every point decided differently from the plan, with the reason.
