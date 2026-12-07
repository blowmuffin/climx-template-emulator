# BUILD v7 — submission build without the GPU (plan written 2026-12-07 11:40 IST by the main session; no code here on purpose)

## Why
GPU notebooks have sat in Kaggle's queue for 3 h (b4, v6a, v6b); the weekly GPU quota is probably used up and may not return before 12-12. The deadline is 12-15 16:29 IST and seven upload slots remain. We must be able to build a full submission file on CPU notebooks alone. CPU notebooks start at once but are slow: a hold-out on every 9th land cell takes about 2 h per variant.

## Goal
One submission parquet, `native_K128_v6`, built on CPU notebooks only, ready (with all checks) before 05:00 IST on 12-08. Do **not** upload it; the main session asks the user.

## Settings of the file
Start from the v3 settings recorded in EXPERIMENTS.md (the build line of `climx-emu-b3`). Add build-v6 ingredients by this rule, using the full-resolution CPU hold-outs now running (`climx-emu-v6cpu` = SSP3-7.0, `climx-emu-v6cpub` = SSP1-2.6; each prints one LOSO line per variant: base, C1+C3, C1+C2+C3):
- A variant qualifies if it is not below base by more than 0.0005 on either hold-out and its sum over the two hold-outs is above base.
- Among qualifying variants take the larger sum. If none qualifies, the file is not built with new ingredients: stop after the infrastructure tests and report.
- If the hold-outs have not produced the needed lines by 17:00 IST, use C1+C3 (same-year share 60/31/16/8/4 % with template-level mapping, pool centring 0.5), the lite recommendation, and say so plainly in the report: full-resolution evidence missing.
Do not add anything that was not in those hold-outs.

## Design: shards
- The scored land cells are split into N shards of contiguous cell ranges; each CPU notebook builds the per-member indices and their mean for its shard only and writes a small array file plus its cell list. One more notebook (or one of the shards) builds the unscored cells with the existing thinned-pool setting. A final cheap step, runnable on the laptop in minutes, joins the shard outputs and writes the parquet with the existing writer.
- Everything that is fitted (driver, template levels, picks, response parameters) is per cell or global, so a shard must give bit-identical values to the same cells in an unsharded run. This is the main thing to prove.
- Choose N from a timing test, so that one shard finishes in under 5 h (limit 12 h). Find out how many CPU notebooks Kaggle runs at once for this account by pushing and watching; stay at or under it and run the rest in a second wave.
- Before sharding, look for cheap CPU speed: thread count, batch size, avoiding repeated work across members. Take only changes that keep outputs identical on the local stores. Do not spend more than 45 min on this.
- Memory: the lessons from M4 hold (one job per notebook, plain file reads, memory logging). A shard should read only what it needs if that is easy; if not, keep the full read, it fitted before.

## Stages (test small first; never skip one)
1. **Local, small stores** (`$TEMP/st_a`, `$TEMP/st_b`): run the test build unsharded and as 3 shards plus the unscored part; the joined parquet must be identical to the unsharded one (same SHA-256, or zero maximum difference with the reason for any byte difference stated). Laptop rule: one job at a time, minutes.
2. **One Kaggle CPU timing notebook**: one shard of realistic size with the chosen settings; read its log after 15 min, extrapolate, fix N. A notebook with no log line after 15 min is stalled: record, remove.
3. **All shards** on Kaggle CPU, private notebooks, in waves. Poll with loops of at most 10 min; do not sit idle longer than needed.
4. **Join and check** on the laptop: row count 4,755,456 and format check with the existing checker; no NaN or infinity; 2100 has the 364-day behaviour (count of land cells with GSL 365 through 2099 and 364 in 2100 should be near v3's 8,388); every index's land mean lies between the SSP1-2.6 and SSP3-7.0 truths; difference to `subs/native_K128_v3.parquet` per index (rms and maximum) is small and largest in 2015-19 if the same-year share is on. Write the float64 copy as for v3 and record both SHA-256 sums.
5. **Report** to the main session: settings used and why, hold-out lines, shard timings, checks, file names and hashes, anything that failed. Add a block on top of EXPERIMENTS.md and update HANDOFF.md's top block. Commit code and logs with the project's commit command (explicit paths, LF line endings, no push).

## Limits
- No upload, no forum activity, notebooks and datasets private, token never printed, no email in any request.
- Leave `climx-emu-v6a/v6b` queued; if they start, record their numbers. Do not push more GPU notebooks.
- Do not change default behaviour of existing options; new options are off by default and the off run must reproduce the existing lite reference (0.24130 / 0.05947).
- Every time written into a log comes from `date`.
- Stop and report if blocked for more than 30 min on something not covered here.
