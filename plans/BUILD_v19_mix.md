# BUILD v19: fixed half-share mixture of two pool procedures (`mix`)

Written 12-14 08:36 IST 12-14 by the runner session. Gate: `IDEAS.md` A48. No code here; the Opus agent implements it.

## What it is
One emulator whose realizations come half from procedure A (the cfg as given) and half from procedure B (the same cfg with the keys of `cfg['mix']` laid over it, in practice `{'hist_from': 1850}`). Organizer ruling 757704 (`RULES.md`): a fixed share from procedure A and the rest from B is one valid emulator if the share is one constant for all years, cells and indices and every realization enters every cell's mean once with equal weight.

## Logic
- New optional cfg key `mix` (a dict). Absent or empty = off, and off must be bit-identical to today.
- With `mix` on, wherever the pipeline today prepares one pool context and calls `run` once for a target (the hold-out path `loso`, the build `build_test`, the sharded build `build_part`), it does this twice: once with the cfg without `mix`, once with the cfg overlaid by `mix` (also without the `mix` key), each with its **own** prepared context (own pool from its own `hist_from`, own response fit, own centring, own rain mapping, own saturated-cell setup). The result is the equal-weight mean of the two returned index arrays.
- Equal weight is only right when both procedures have the same member counts. Check and raise if `K`, `K_pr` or `K_ocean` differ between the two cfgs. State in the log line how many temperature and rain members each side contributed.
- The two runs must not be held in GPU memory together: finish A, keep its result on the CPU as numpy, free its context (as `loso` does at its end), then B.
- `loso`: `mix` may appear in the base cfg or in a variant. The existing rule that `hist_from` is the same in every variant stays for the A side. Context A is prepared once as today; the B context is prepared once and reused by every variant that has the same `mix` dict. A variant without `mix` is scored exactly as today. The `LOSO` log line format is unchanged (the variant dict printed already shows `mix`).
- Thresholds and truth are untouched: the same thresholds serve both sides.
- `research/lite_cv.py`: add `mix=1850` as a `key=value` that sets `mix={'hist_from': 1850}`, if the lite harness can prepare a second pool with a different `histfrom` at reasonable cost; if that needs more than a small change, leave lite out and say so.
- `kernels/emu_body.py` needs no change unless `build_part` signature changes.

## Tests, in this order (report every number)
1. Off is bit-identical: lite reference line `python -P research/lite_cv.py K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 Kp=200 holds=ssp370,ssp126,ssp585 tag=mixoff` must print 0.24464 / 0.06346 / 0.28166 (compare prediction hashes if the harness prints them), and the small-store dry run (recipe in `EXPERIMENTS.md`, block 12-09 14:02) gives the same output with and without the new code when `mix` is absent.
2. On, small-store dry run: a hold-out with variants `[{}, {'hist_from'...}]` is not possible in one notebook (hist_from must be equal across variants), so check the identity directly: run A alone, run B alone (base cfg with `hist_from=1850`, if the small stores hold part C; if not, use another overlay key that changes the result, e.g. `{'amp': 1.0}`, only for this test), run the mix, and confirm mix == (A + B) / 2 to float tolerance.
3. If lite got the key: the three lite hold-outs with `mix=1850` at K=128 and at K=160 (`K=160`), against the references 0.24464 / 0.06346 / 0.28166 (K=128) and 0.24478 / 0.06408 / 0.28162 (K=160). Information only; the gate is native.

## Rules
- Do not touch Kaggle, do not push, do not upload, do not commit. One light local job at a time; use `.venv/Scripts/python.exe -P`.
- Files to change: `src/pipeline.py` (and `research/lite_cv.py` if cheap). Nothing else in `src/`.
- Report: the diff summary, each test's numbers and log file names, and anything that did not work.
