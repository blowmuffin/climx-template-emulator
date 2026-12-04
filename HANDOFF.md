# HANDOFF — ClimX main track (resume here)

**Deadline 2026-12-15 10:59 UTC (16:29 IST). 1 submission per day (resets 05:30 IST); up to 2 finals; private LB decides.** The block below is the whole current state; older blocks go underneath as history.

## CURRENT STATE — 12-04 23:25 IST: setup done, first baseline built, nothing submitted

1. **Ready.** Lite data in `data/lite/`, official repo in `external/ClimX/`, venv `.venv`, pages in `docs/`, rules in `RULES.md`, pipeline in `src/common.py` (official indices + official metric + submission writer, checked end to end). Local git repo (no remote; commit with explicit paths).
2. **Baseline B1** (`src/analog.py`, analog resampling by forcing-predicted warming level, indices averaged over K realizations): lite CV **0.145** at K=16 (hold-out SSP3-7.0). Submission file `subs/analog_K16_s11_l1.parquet` (ledger row 1 predicts 0.08, band 0.04–0.12). **Not submitted: waiting for the user's yes.**
3. **Where the score is (judgement):** (a) more realizations, especially for the precipitation indices (near 0 now); (b) a better daily-field model than whole-year analogs: per-cell mean/variance shifts as a function of forcing (pattern scaling) applied to resampled anomalies, so regional aerosol effects and scenario-specific patterns are captured; (c) full resolution: the LB truth is 192×288, and NN-upscaled lite output cannot carry sub-lite structure. The full release is ~170 GB (seven ~32 GB netCDF files, each holding all variables) and D: has ~60 GB free; options are a private Kaggle kernel reading only `tas/tasmax/tasmin/pr` from HF by byte ranges, or a per-variable download. Needs the user's decision.
4. **Next steps, in order:** submit B1 once (pipeline check on the real LB, calibrates lite CV against the LB); CV on `hold=ssp126` too; K=32/64; pattern-scaled analogs (B2) on lite; then the full-resolution plan.
5. **User's steps:** say yes or no to each submission (or give a standing authorization with limits); decide how to get full-resolution data; choose the two finals on Kaggle at the end.
