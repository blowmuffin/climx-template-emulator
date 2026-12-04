# HANDOFF — ClimX main track (resume here)

**Deadline 2026-12-15 10:59 UTC (16:29 IST). 1 submission per day (resets 05:30 IST); up to 2 finals; private LB decides.** The block below is the whole current state; older blocks go underneath as history.

## CURRENT STATE — 12-05 00:10 IST: problem understood (docs/PROBLEM.md); full resolution is mandatory; nothing submitted

1. **Read `docs/PROBLEM.md` first.** Key facts: (a) the truth is one noisy realization; even a perfect-trend oracle scores only 0.05 / 0.22 / 0.27 on lite SSP1-2.6 / 3-7.0 / 5-8.5, so the LB top 0.125 is near the SSP2-4.5 ceiling; (b) temperature indices carry the score, precipitation is near noise (goal: no bias); (c) **per-cell bias is the enemy, and NN-upscaled lite output is badly biased at full res** (oracle 0.217 -> -0.404 when coarsened 2x), so lite submissions are out; (d) the FAQ forbids any index-level model even as one component; (e) full-res files stream per variable and day (one gzip map per chunk); (f) reproducibility: inference within 24 h on one accelerator / 256 GB RAM.
2. **B1** (`src/analog.py`, lite): withdrawn (fails SSP1-2.6 hold-out; lite resolution). Never submit `subs/analog_K16_s11_l1.parquet`.
3. **Plan (PROBLEM.md section 8):** full-res per-cell daily climatology from the truth; per-cell change scaled by a global warming-level model with memory (+ aerosol term), learned on hist + 3 SSPs; daily fields by quantile mapping / resampling real model days; many realizations averaged. Develop methods on lite with both hold-outs; build full-res in a private Kaggle kernel that streams `tas/tasmax/tasmin/pr` from Hugging Face (~95 GB read, reduced on the fly).
4. **Unknowns:** public/private split (maybe late years); legality of resampling is judged OK (RULES "Open questions").
5. **User's steps:** go-ahead for the Kaggle-kernel streaming of the full data; yes/no to each submission; the finals at the end.

## History
### 12-04 23:25 block (superseded)

1. **Ready.** Lite data in `data/lite/`, official repo in `external/ClimX/`, venv `.venv`, all five competition pages in `docs/` and digested in `RULES.md` (incl. the **submission policy**: CV gate on both hold-outs, ledger row first, file checks, the user's yes). Pipeline `src/common.py` (official indices + metric + submission writer) checked end to end. Local git repo.
2. **B1** (`src/analog.py`): lite CV +0.145 on hold-out SSP3-7.0 but **-0.202 on hold-out SSP1-2.6**; its forcing -> GMST ridge has no inertia, and its SSP2-4.5 path starts 0.25 K below every training scenario's 2015 level. **Fails the gate; not submitted.** The file `subs/analog_K16_s11_l1.parquet` exists and is valid, but must not be uploaded as is.
3. **Next: B2** = analog resampler driven by a GMST model with memory (two-box impulse response on an effective forcing, fitted on hist -> SSP as continuous runs; must reproduce the shared 2015 state). Gate: positive and better than B1 on both hold-outs. Then more realizations (K=32+), then pattern-scaled daily fields, then full resolution.
4. **Unknown that matters:** the public/private split is not stated anywhere; the official helper suggests a time split (example: 2071+ private). CV now also prints the 2071-2100 window.
5. **User's steps:** yes/no to each submission; how to get full-resolution data (~170 GB; D: has ~60 GB free); the two finals at the end. Today's slot (until 05:30 IST) is unused unless B2 passes in time.

### 12-04 23:15 block (superseded)

1. **Ready.** Lite data in `data/lite/`, official repo in `external/ClimX/`, venv `.venv`, pages in `docs/`, rules in `RULES.md`, pipeline in `src/common.py` (official indices + official metric + submission writer, checked end to end). Local git repo (no remote; commit with explicit paths).
2. **Baseline B1** (`src/analog.py`, analog resampling by forcing-predicted warming level, indices averaged over K realizations): lite CV **0.145** at K=16 (hold-out SSP3-7.0). Submission file `subs/analog_K16_s11_l1.parquet` (ledger row 1 predicts 0.08, band 0.04–0.12). **Not submitted: waiting for the user's yes.**
3. **Where the score is (judgement):** (a) more realizations, especially for the precipitation indices (near 0 now); (b) a better daily-field model than whole-year analogs: per-cell mean/variance shifts as a function of forcing (pattern scaling) applied to resampled anomalies, so regional aerosol effects and scenario-specific patterns are captured; (c) full resolution: the LB truth is 192×288, and NN-upscaled lite output cannot carry sub-lite structure. The full release is ~170 GB (seven ~32 GB netCDF files, each holding all variables) and D: has ~60 GB free; options are a private Kaggle kernel reading only `tas/tasmax/tasmin/pr` from HF by byte ranges, or a per-variable download. Needs the user's decision.
4. **Next steps, in order:** submit B1 once (pipeline check on the real LB, calibrates lite CV against the LB); CV on `hold=ssp126` too; K=32/64; pattern-scaled analogs (B2) on lite; then the full-resolution plan.
5. **User's steps:** say yes or no to each submission (or give a standing authorization with limits); decide how to get full-resolution data; choose the two finals on Kaggle at the end.
