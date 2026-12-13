# Divergence pass 9a (blind proposer, lens: build vs hold-out mismatches), 2026-12-13 09:34 IST

Read: FACTS.md, logs/RUNS.md, RULES.md, IDEAS.md, src/core.py, src/pipeline.py, src/driver.py, build logs cache/b12, b14, b17, native logs v22*, v26*, ban lists of passes 2-8. Not read: HANDOFF, plans, reports, LESSONS.
Scripts (diagnostic only): `research/d9a_geom.py` (pick geometry and driver error, seconds), `research/d9a_insample.py` (runs lite_cv.py unchanged with the driver fitted on all three SSPs, the build's path accuracy), `research/d9a_windows.py` (saved lite predictions scored with the variant put in only on target years whose pick geometry is like the build's). Side effect: `cache/pred_lite_ssp126_d9a_ins_ref.npy`, `..._d9a_ins_amp1.npy`.

## 1. Where the build differs from what the hold-outs validated (d9a_geom.py, lite pool = native pool, 223 / 308 years)

| Setting / quantity | Hold-outs (126 / 370 / 585) | Build (SSP2-4.5) | Evidence it matters | Size |
|---|---|---|---|---|
| Pool | 223 (hist 53 + 2 x 85) | 308 (hist 53 + 3 x 85) | density near target below | via the rows below |
| Pool years within 0.25 K of target, by 2015-44 / 45-72 / 73-00 | 126: 36 / 26 / 27; 370: 58 / 24 / 10; 585: 63 / 17 / 5 | 82 / 42 / 26 | build is denser than every hold-out early and mid; late equals 126 | - |
| Pick sidedness at K=128 (share of picks above target, mean signed gap) | 126: 0.47-0.49, gap 0.00 (two-sided all 86 years); 370: 0.64/+0.10, 0.17/-0.40, 0.18/-0.91; 585: 0.59/+0.06, 0.18/-0.53, 0.02/-1.79 | 0.58/+0.06, 0.26/-0.19, 0.31/-0.26 (K=160: -0.22 / -0.31) | **no hold-out has the build's 2045-2100 geometry over a whole run**; only 14 years of 370 (2043-62) and 16 of 585 (2040-58) do | tilt row below |
| Mean pick distance at K=128 | 126 0.49-0.51; 370 0.29 / 0.55 / 1.15; 585 0.27 / 0.69 / 1.80 K | 0.20 / 0.33 / 0.50 K | options acting on distance (amp, spread, quadratic) tested at 2-4x the build's distance late | amp row |
| Hist templates in picks (K=128, by period) | 126: 27 % / 8 % / 9 % (20-25 % at K=160-200); 370, 585: 0-11 % | 4 % / 0 % / 0 % | every decision whose evidence is the 126 hold-out's hist templates (hist=0 -0.004 on 126, A31-A34, A45 srcfx) has no lever in the build after 2045 | qualitative |
| Driver path error (minus 21-yr smoothed truth), 15-44 / 45-72 / 73-00 | LOSO: 126 -0.01 / **+0.13 / +0.09** K; 370 +0.02 / +0.02 / +0.01; 585 -0.07 / -0.01 / 0.00 | in-sample proxy: 126 -0.02 / +0.03 / 0.00 | 126 lite with the in-sample driver: 0.06773 vs 0.06346 (+0.0043) | settings tuned on 126 absorb a 0.1 K warm path |
| SSP2-4.5 path, two-SSP fit minus three-SSP fit | - | without 126: +0.00 / +0.08 / +0.09 K; without 370 or 585: <= 0.01 K | the build path is pinned by SSP1-2.6 alone; its accuracy is the accuracy of interpolating 126 -> 370 | a risk, not a lever (N3, path closed) |
| Rain members K_pr=200 | 90 % of the pool; rain |dg| 0.83 / 0.97 / 1.21 K (native logs v22/v26) | 65 % of the pool; |dg| 0.50 K (b14) | by A28's own distance mapping the build K_pr would be about 300; whole-pool rain failed the R10mm range check (A22) | <= 0.0002 (rain sampling noise <= 0.005 of variance) |
| Temperature K | 128 (|dg| 0.50-0.90) | 160 (|dg| 0.41) | 126 (two-sided, the build-like geometry) is best natively at K=96, |dg| 0.37 K; the build's 160 sits at 0.41 K: consistent | none |
| Early anomaly / same-year runs | mean of 2 runs | mean of 3 runs | same_frac closed with 2 runs (-0.0003 / -0.0001) | <= 0.0001 |
| amp 0.9 | tuned with one-sided late picks and, on 126, a +0.1 K path | two-sided early, mildly one-sided late | in-sample driver on 126: amp 1.0 0.06748 vs 0.9 0.06773 (-0.00025; LOSO -0.00036): **amp 0.9 is not a path artefact** | none |
| Centring 0.5 | 126 native prefers <= 0.5 (0.75 -0.00013, 1.0 -0.00045); 370 prefers 0.75 | mix | build early is 126-like, late is 370-mid-like | <= 0.0002 |

## 2. Measured on saved lite arrays: options on build-like years only (d9a_windows.py, against ref18post = best-file cfg)

"late-like" = years where the K=128 picks are one-sided by pool density at an interior level (share above 0.15-0.45, gap -0.45..-0.10 K), the geometry of SSP2-4.5 2045-2100 (56 of its 86 years); "two-sided" = the geometry of SSP2-4.5 2015-44. Criteria were written before scoring.

| variant | 126 whole (all two-sided) | 370 late-like (14 yr) | 585 late-like (16 yr) | 370 / 585 2045-72 |
|---|---|---|---|---|
| tilt=1 (A39, = v17tilt build cfg) | -0.00020 | **+0.00017** | **+0.00030** | +0.00023 / +0.00013 |
| amp 1.0 | -0.00036 | +0.00015 | +0.00011 | +0.00012 / -0.00013 |
| amp 0.95 | -0.00018 | +0.00009 | +0.00008 | +0.00013 / +0.00003 |
| amp 0.85 | +0.00013 | -0.00013 | -0.00012 | -0.00027 / -0.00025 |

Reading: on the only hold-out years that look like the build's 2045-2100, removing the cold pick gap (tilt) gains on both hold-outs, about 1.2e-5 (370) and 1.9e-5 (585) per year; amp toward 1 gains there too (same mechanism: the gap times 0.1 is a cold bias), and loses where picks are two-sided. Weighted to the build's own geometry (56 late-like years at the hold-outs' per-year gain, 30 two-sided years at 126's per-year cost): tilt about +0.0007 to +0.0011 lite minus 0.0001, i.e. +0.0006 to +0.0010 lite, roughly +0.0003 to +0.0006 on the board after the 0.6-0.7 lite-to-native and 0.65-0.95 board factors. Below twice the noise on any single number; the sign agrees on both late-like sets and in the 2045-72 window. This is the first build-geometry evidence for the v17tilt fallback file.

## 3. Ideas (probability a strong team tries it; rule check; mechanism; size; cheapest kill test)

| # | Idea | p | Rules | Mechanism | Size | Kill test and criterion | By 12-14 eve? |
|---|---|---|---|---|---|---|---|
| 1 | **Geometry-matched gate**: judge pick/mapping options only on hold-out years whose pick geometry matches the build's (late-like / two-sided, defined from levels before scoring), weighted by the build's year counts | 4 % | fine (training data only, geometry from the forcing path) | LOSO whole-run scores are dominated by edge years (370/585 late) that the build never has | a decision tool; flips A39 from closed to positive | done on lite (table 2). Native: one notebook per 370 / 585 with a tilt variant at K=128 (and K=160), scored by d9a_windows logic on native arrays; kill if native late-like sum (370+585) < +0.0002 or 126 whole < -0.0004 | yes (2 GPU notebooks, ~40 min each, + 126 one) |
| 2 | **tilt=1 justified on build geometry** (the v17tilt file already built) | 8 % | fine | late build picks 0.26-0.31 K cold, amp 0.9 leaves 0.03 K cold bias plus the spread mapping over 0.3 K | +0.0003..+0.0006 board (estimate above) | as idea 1; cheapest: native 370 + 585 tilt variants at K=160 (the build K) | yes |
| 3 | In-sample-driver hold-outs (build-like path accuracy) to re-check settings tuned on 126 | 5 % | fine (only GMST of held-out run enters the driver, as the build interpolates) | 126 carries +0.1 K path error the build does not have | amp: **killed** (still -0.00025 at 1.0). Left: centring, K on 126 | lite 4.5 min per setting on 126; kill if every setting keeps its LOSO sign | yes, low value |
| 4 | amp toward 1 for the build (0.95-1.0) | 6 % | fine | same cold-gap mechanism as tilt | <= +0.0002 on late-like years, but -0.0002..-0.0004 on two-sided years, and natively 0.9 beat 1.0 by +0.0022 / +0.0004 (12-05) | killed by table 2 and idea 3; tilt does the gap's job more cleanly (both cost about -0.0002 on 126) | - |
| 5 | Centring fraction by geometry (0.5 early, 0.6-0.75 on late-like years) | 3 % | fine, one rule from levels | 126 (two-sided) wants <= 0.5, 370 (one-sided) 0.75 | <= +0.0002 | lite run c=0.75 saved, score late-like years with d9a_windows; kill if 370+585 late-like < +0.0002 | yes (lite) but small; a year-dependent rule is a new option |
| 6 | Rain member count mapped by distance (K_pr ~ 280-300) | 10 % | fine | build rain picks at 0.50 K, hold-outs validated 0.83-1.2 K | <= 0.0002 | none fair; A22 range check already failed at 308; **drop** | - |
| 7 | Hist-template evidence discounted: do not adopt options whose hold-out gain comes from 126's hist templates (A45 srcfx, pool start) | 3 % | - | build uses 0 % hist templates after 2045 | protects against a false build | count per option: share of its 126 gain in years with hist share > 10 %; if > 50 %, require 370/585 evidence | yes, minutes |
| 8 | Same-year 2015-16 share re-judged with 3 runs | 10 % | fine | anomaly mean of 3 runs is less noisy | <= 0.0001 | drop (2 of 86 years) | - |
| 9 | K re-mapped by two-sidedness | 6 % | - | bias cancels with two-sided picks, so more members | none: 126 (two-sided) peaks at K=96 natively, |dg| 0.37 K, matching the build's 160 | killed by existing v22b numbers | - |
| 10 | Driver path robustness to the 126 pin (jackknife +0.08 K without 126) | 15 % | N3: path closed; only a training-data argument | build path depends on one run | a risk of 0.003 if 126's +0.13 K LOSO miss mirrors into interpolation; nothing to do | none fair; record only | - |

## 4. Ranking and top 5

1. **Idea 2 / 1, tilt on build-like years.** First test: native 370 and 585 notebooks with variants [ref K=160, tilt K=160] (and 126 for the two-sided cost), scored whole and on the late-like years (definition above, fixed now). Kill: native late-like sum < +0.0002, or 126 whole below -0.0004, or the whole-run 370+585 sum below -0.0005. Pass makes the v17tilt file a gate-passed candidate rather than a fallback.
2. **Idea 1 as a gate rule** for any remaining pick option: written into IDEAS before use; the geometry definitions above are its content.
3. **Idea 7** (minutes): re-read A45 / A31-A34 gains by hist share of picks before any of them reaches a build.
4. **Idea 5** (lite, one run + window scoring): only if a GPU slot is idle.
5. **Idea 3** remaining checks (centring on 126 in-sample): low value; amp already killed.

Blunt summary: the only build-vs-hold-out mismatch with a measurable, signed effect is the build's cold, one-sided late picks; no hold-out has them over a whole run, so A39 was judged on the wrong years. On the 30 hold-out years that do have them, tilt gains on both hold-outs. Everything else (K, K_pr, amp, centring, early, driver) is either consistent with the build or below 0.0002.
