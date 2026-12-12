# BUILD v17: balanced pick window (A39, `tilt`) and spread-slope clip (A40, `sclip`)

Written 12-13 01:41 IST by the main session. Logic only, no code. Gates: `IDEAS.md` A39, A40.

## A39 `tilt` (core.nearest_picks, threaded through research/lite_cv.py and src/pipeline.py)
- New argument `tilt` (default 0 = present behaviour, bit-identical).
- With tilt=1, for each target year: sort the eligible pool entries (exclusions respected) by level; among all windows of K consecutive entries in that order, choose the one whose mean level is closest to the target level (ties: the window nearest the K-nearest choice). The picks are that window.
- Fractional tilt t in (0,1): target used for the window is the plain K-nearest mean gap times (1 - t) ... keep it simple: only tilt=1 is required now.
- Interaction: with same_frac members, the same-year members are kept and the window is chosen for the remaining K - n; with wscale on, raise an error (not combined in this test).
- Applies to both the temperature picks and the rain picks (K_pr) and to band picks if present.
- lite_cv key `tilt=1`; pipeline cfg key `tilt` (absent = off).

## A40 `sclip` (core.Response)
- New option: after the fit, the slope (per K of level) of the monthly log-spread of each temperature variable is clipped to [-sclip, +sclip]; the intercept is re-set so the fitted log spread at the pool's mean level is unchanged.
- Applies wherever the slope is used (mapping and the pool centring), temperature only (not rain).
- lite_cv key `sclip=0.2`; pipeline cfg key `sclip` (absent = off).

## Tests, in order
1. With both off: lite_cv on the reference cfg must reproduce 0.24464 / 0.06346 / 0.28166 exactly.
2. `tilt=1`: one lite run on the three hold-outs; also print the mean signed pick gap by period for each hold-out with and without tilt.
3. `sclip=0.2`: one lite run on the three hold-outs.
One local job at a time. No Kaggle, no commits by the agent.
