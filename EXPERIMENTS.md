# Experiments log

Every run and every submission, newest block on top. CV = official nNSE (`rnNSE.score`) on lite truth of the held-out scenario, both grids NN-upscaled to 192×288 (`common.score_indices`); higher is better. Default hold-out SSP3-7.0, trained on hist + SSP1-2.6 + SSP5-8.5.

## 12-15 10:36 IST: upload of v19mix in the last slot: public 0.10526
`subs/native_K160_v19mix_f64.parquet` (SHA-256 c07c63ce9210d0422b1bb455fe0365b8d62fe07e4fc5dfb1668e21d5a1febbc9, re-hashed 10:34 before the upload; no upload in the slot before it), ref 59902531, on the user's yes in chat (10:3x IST). Public **0.10526**: +0.00002 over v14k (0.10524), +0.00018 over v18h1850 (0.10508), +0.00010 over the mean of its two halves (hold-outs: +0.00033 / +0.00065 / +0.00076 over that mean). Ledger row 18 expected 0.1053 (0.1047-0.1059). Final list of our uploads: v19mix 0.10526, v14k 0.10524, v18h1850 0.10508, v11kp 0.10490, v17tilt 0.10465, v9sat 0.10406, v7 0.10262, v3 0.10185, v7lin 0.09508. Choice of the two finals is the user's step.

## 12-14 00:32 IST: divergence pass 13 (idea session): stacking and per-family lenses, 0 survivors
13a (Opus, 6 lite runs): S0 stack (same, wscale=1.5, qeps, csd, qmonth) +73/+64/+250 e-5; S0 without qmonth +73/+66/+204; without same +34/+17/+191; tilt + all but wscale +45/+36/+152 (fails). Additive within 4e-5 on 370 and 126. 13b (Sonnet): per-family deltas of 337 lite lines; wscale=0.5 wcand=1.74 on T picks only (`research_notes/divergence_pass_13b/lite_cv_tonly.py`) K=128 0.24536/0.06386/0.28400. Idea-session check at K=160, rule written 00:13 before the runs: ref 0.24478/0.06408/0.28162, ws05T 0.24518/0.06343/0.28393 -> 370+126 -0.00025 < +0.0008, 126 -0.00065: dropped, no native run.

## 12-13 16:31 IST: divergence pass 12 (idea session): 25 ideas, 0 survivors
Two blind proposers (12a Opus, coverage-gap map; 12b Sonnet, official and own code line by line). 12a: 13 ideas, kill numbers in `research_notes/divergence_pass_12a/d12a_diag_out.txt`, `d12a_shape_out.txt` (shape offsets anti-correlated across hold-outs; terrain |r| <= 0.18; validity-transition cells -0.00064/-0.00022/-0.00026, closed family). 12b: 12 ideas; lite sdresid 0.24443/0.06350/0.28138 and asplit 0.24462/0.06343/0.28153 against 0.24464/0.06346/0.28166, both closed; seam, float16 and GSL checks < 1e-5. Time-shifted template copies bounded at +0.0003 (below native noise), not run.

## 12-13 09:39 IST: v18 small options (workflow wf_a843a144-ccc): A43-A45 closed, A46 read
Opus implemented `qeps`, `tasder`, `srcfx`/`srcfx_pl` (src/core.py, src/pipeline.py, research/lite_cv.py); off is bit-identical (ref18pre = ref18post on all 15 indices of three hold-outs, prediction SHA-256 equal; small-store pipeline byte-identical). Lite against 0.24464 / 0.06346 / 0.28166: qeps 0.05 +0.00002 / -0.00002 / +0.00014; qeps 0.3 -0.00012 / +0.00001 / -0.00059; tasder 0 / -0.00001 / -0.00001; srcfx and placebo bit-identical (empty hist/SSP level band, plan defect). All fail. A46 counts: (a) closed (sign disagreement 71 %), (b) not closed by the letter in small regions, no row. Skeptic (Opus) checked every number against the logs. Laptop GPU env `D:/kaggle/venv_gpu` (torch 2.14.1+cu130) installed with the user's yes.

## 12-13 07:31 IST: b17 (v14k + tilt) built and checked
- `climx-emu-b17` COMPLETE (pushed 06:22, 2757 s on GPU). Log: land T tilt gap by period plain / tilt: 2015-44 +0.063 / +0.004, 2045-72 -0.221 / +0.000, 2073-2100 -0.314 / -0.001; rain +0.051 / +0.023, -0.250 / +0.001, -0.368 / -0.086; land T |dg| mean 0.446 max 1.905, 306 of 308 templates used; ocean K=8 also re-picked (ocean is not scored).
- `research/check_build.py` (now takes `CHECK_PREV`, default v11kp) against v14k: 4,755,456 rows, order and finite OK, `check_submission` passed, all 15 land means inside the range of the three truths. Late-period land shift vs v14k: WSDI +1.28 d, R95p +1.02, ID +0.43, TNn +0.040 K (dry run predicted WSDI +1.07, R95p +1.36).
- `subs/native_K160_v17tilt.parquet` 6628ae71995a54056a1df88fe7cb9561812a26b045d461fb1601079cb1c0fc12; `subs/native_K160_v17tilt_f64.parquet` 9d210a035cd340e18be7a7696a80b53d9883e996d1c2dd28d1eac0cbe1fcc155. Ledger row 15.

## 12-13 06:23 IST: tilt build `climx-emu-b17` pushed (v14k cfg + `tilt=1`, `native_K160_v17tilt`), the 12-14 slot-end fallback

- Offline (`a39_tilt_gap.py`, KT=160): on SSP2-4.5 the tilt changes 12 % of T members; T gap -0.152 -> +0.001 K overall, late -0.312 -> -0.0005; rain (K=200) late -0.367 -> -0.080.
- Dry run on the small local stores (workflow wf_d0c8d462-a48, scratch `%TEMP%/dry17`): plain and tilt test-mode runs finish, finite; tilt logs the gap for land T / land P / ocean; land T |dg| mean 0.406 -> 0.446, max 0.958 -> 1.905; 65 % of values change; land means WSDI +1.07 d, R95p +1.36 mm on the fake-land small grid (to compare natively against v14k).
- Blind review of the build plan (fresh agent, no HANDOFF / EXPERIMENTS): CLEAN WITH NOTES. Code matches the plan for T and P picks; N1 / N1b / N3 respected. Notes: the file fails A39's gate (lite sum -0.00017) and may be uploaded only under the user's slot-end authorization, named as gate-failed; rain gap only partly closed because K_pr=200 nears the pool size; `gap_by_period` assumes 86 years.
- Pushed 06:22 IST (generated by `make.emu` from `src/` at commit 3b1d2d1+, embedded sources byte-identical to `src/`). To do after it finishes: `research/check_build.py` against v14k, float64 copy, SHA-256, ledger row 15 (gate-failed, reason: removes the measured SSP2-4.5 pick gap that no hold-out can test), compare land means with v14k and the truth range.

## 12-13 06:14 IST: divergence pass 6 (workflow wf_a52eadcb-d1c): 40 ideas, top 10 all killed

Two blind proposers (Opus: metric and index definitions outward, `research_notes/divergence_pass_6a/ideas.md`; Sonnet: physics and data outward, `.../6b/ideas.md`), each 20 ideas, then one adversarial verifier with kill tests (`research/d6_*.py`, `cache/log_d6_*.txt`). Constraint given to both: an idea must change the SSP2-4.5 build.

| idea | result |
|---|---|
| per-(cell, year) snap to 365 (incl. WSDI) | killed: index-level snap on saved native arrays <= 0 at every d (d=0.1: -0.000002 / -0.000003 / -0.000002; d=1: -0.0003 to -0.0004); WSDI adds 0 |
| per-year snap to zero | killed: already on record (p5_zeroside_v year rule negative everywhere) |
| templates from 1991, fit from 1961 | killed: 1961-1990 years are 0.20 % of build member-years (max 1.7 % in the 2015s) |
| southern GSL offset | killed: 0 of 12 southern regions with a consistent |z| > 2 |
| circulation-adjusted centring | killed: 5 psl PCs explain median 17 % of monthly residual variance, not half; centring strength closed natively; not buildable by 12-15 |
| distance-capped member count | killed: premise false, build N_eff 152 / 144 / 136 is above every hold-out's |
| volcanic-year exclusion | killed: 0.23 % of build member-years; labels already corrected by `template_level` |
| two-scale centring, super-region constants | killed: inside closed families (A11, A23, A36, A35, A7) |
| efficacy-split driver | killed: LOSO rmse 0.094 / 0.107 / 0.123 K vs 0.108 / 0.033 / 0.054; path moves 0.010 K |

Proposer B also argues the measured ceiling (0.114-0.116) could be 0.125-0.13 given the 65-95 % hold-out-to-board transfer; no local run can decide it.

## 12-13 05:58 IST: build `climx-emu-b16` (v11kp + `wscale=1.5 wcand=1.74`) is bit-identical to v11kp: not a candidate

- `cache/b16/test_land.npy` equals `cache/b11/test_land.npy` exactly (`np.array_equal` True; same pick line: T pool 308, |dg| mean 0.343, max 0.854, 261 templates; P 0.497 / 1.199 / 285). In the SSP2-4.5 build the pool is dense, the weights exp(-|dg|/1.5) are nearly flat over the 223 candidates, so the largest-remainder counts give one member to each of the 128 nearest: the plain picks. The option acts only where the target lies at the pool's edge (the hold-outs), so its hold-out gains (A41) cannot transfer to the test. The 12-12 statement that the build picks change at `wcand=1.74` was not checked and is wrong.
- Lesson: before a build of a pick option, compute the SSP2-4.5 picks offline (seconds, `research/a37a_pick_gap.py` pattern) and require that they change.

## 12-13 04:55 IST: upload of `native_K160_v14k_f64.parquet` (ref 59776679) under the user's slot-end authorization; A41 CLOSED

- **Upload** 04:54:56 IST (Kaggle time 12-12 23:25 UTC, the 12-12 UTC slot that the user had held): `subs/native_K160_v14k_f64.parquet`, SHA-256 e470df2c98c14ed57a8f7074a40d69b5765e870cdc15d4af1c561b4eff82e1a2 (re-checked before the upload), ledger row 14, message "native K160 v14k: v11kp with 160 temperature members". **Public score 0.10524** (read 04:58; v11kp 0.10490, +0.00034; ledger predicted about 0.1050, an even chance of +0.0001). Reason: the user's goal (12-13 ~01:35) to upload the best we have about 30 min before a slot is lost; no gated file existed (A37-A41 closed tonight).
- **A41 native hold-outs complete** (`cache/v26a|b|c/*.log`; the reference variant reproduces 0.18127 / 0.04113 / 0.21639):

| variant | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 | 370 + 126 | gate |
|---|---|---|---|---|---|
| `same_frac=[0.6, 0.31]` | -0.00018 | -0.00003 | +0.00008 | -0.00021 | fail |
| `wscale=1.5 wcand=1.74` | +0.00029 | +0.00002 | +0.00092 (late +0.00234) | +0.00031 | fail (line +0.0007) |

`wscale=1.5 wcand=1.74` is positive on all six measurements (lite +0.00037 / +0.00006 / +0.00126, native above), each below its noise; closed as written.

## 12-13 02:22 IST: A41 native hold-outs, SSP3-7.0 read (`climx-emu-v26a`, GPU, stride 3, log `cache/v26a/climx-emu-v26a.log`)

| variant | nNSE / late | change against the reference variant |
|---|---|---|
| v11kp reference | 0.18127 / 0.05503 | reproduces 0.18127 |
| `same_frac=[0.6, 0.31]` | 0.18109 / 0.05502 | -0.00018 |
| `wscale=1.5 wcand=1.74` | 0.18156 / 0.05564 | +0.00029 (late +0.00061) |

Waiting for v26b (SSP1-2.6, queued) and v26c (SSP5-8.5, pushed 02:22). Gate (A41): 370 + 126 at least +0.0007, neither below -0.0003, 585 not below -0.0005.

## 12-13 02:11 IST: A39 (`tilt=1`) and A40 (`sclip=0.2`) on lite: both fail the gate, CLOSED

Workflow wf_009b0425-56b (Opus build from `plans/BUILD_v17_tilt_clip.md`, then serial lite runs, then a skeptic that read the diff and logs: code CONFIRMED). Off-path reproduction exact (`cache/log_lcv_1213_v17off.txt`: 0.24464 / 0.06346 / 0.28166; prediction arrays have the same SHA-256 as the qdm08kp200 runs).

| option | SSP3-7.0 / SSP1-2.6 / SSP5-8.5 | change | first two together | gate |
|---|---|---|---|---|
| `tilt=1` | 0.24467 / 0.06326 / 0.28177 | +0.00003 / -0.00020 / +0.00011 | -0.00017 | fail |
| `sclip=0.2` | 0.24451 / 0.06346 / 0.28151 | -0.00013 / 0.00000 / -0.00015 | -0.00013 | fail |

- tilt does what it should on the SSP2-4.5 build (`cache/log_a39_tilt_gap.txt`): signed T gap -0.127 -> +0.0002 K overall, late -0.261 -> +0.0005; rain late -0.367 -> -0.080; 13 % of T members change. On the hold-outs it barely acts (126 has no gap; 370 / 585 have no warmer templates: late gap unchanged at -0.889 / -1.738), as the A39 row said before the run. The SSP2-4.5 effect is untestable on these hold-outs, so it stays closed for this deadline.
- Interior windows (`research/v9_scores.py window`, 02:14): tilt on SSP5-8.5 in-range years 2015-2083 +0.00011, but 2015-2040 -0.00083 (126) / -0.00062 (585); sclip in-range -0.00030. The interior check does not rescue either.
- sclip clips 2.8-3.2 % of cell-months; `sclip=0.3` was not run (it lies between 0.2 and off, both below the line).
- Code: keys `tilt`, `sclip` in `src/core.py`, `src/pipeline.py`, `research/lite_cv.py`, off by default (the pipeline path with them on was never executed).

## 12-13 01:25 IST: A37 (four free counts) and A38 (aerosol species in the driver), workflow wf_f9e3e518-df0, each re-checked by a skeptic

Gates written in `IDEAS.md` at 01:11 before any run. Scripts `research/a37a_pick_gap.py`, `a37b_order.py`, `a37c_spread_slope.py`, `a37d_wet_trend.py`, `a38_aerosol_species.py`; logs `cache/log_a37_{a,b,b245,c,d}.txt`, `cache/log_a38.txt`. Skeptics re-ran a, c, d and A38 (identical output) and confirmed all five verdicts.

| item | measured | gate | verdict |
|---|---|---|---|
| A37a pick gap (template minus target level) | SSP2-4.5 build, T (K=128): +0.074 / -0.168 / -0.261 K (2015-40 / 41-70 / 71-00), low -0.286 in 2085; rain (K_pr=200): +0.075 / -0.224 / -0.367. Hold-outs T: 126 about 0; 370 -0.889 and 585 -1.738 late (extrapolation, no warmer templates exist). Reconstruction matches the b11 build log exactly (pool 308, mean abs gap 0.343, max 0.854, 261 templates used) | abs < 0.1 K in every period: drop | **kept: reason for a pick-tilt row.** Size: a level gap, not a field bias; with amp=0.9 about 0.1 x 0.26 = 0.026 K remains late. The hold-outs cannot test a tilt well (126 has no gap, 370 and 585 have no warmer templates); SSP2-4.5 is interior |
| A37b temperature order | lite, every member: SSP3-7.0 hold-out 1,913 of 626.8 M land cell-days (0.00031 %; depth mean 0.085, max 0.55 K), all created by the mapping; lite SSP2-4.5 0.00001 %. Run reproduces 0.24464 | < 0.1 %: drop | **dropped** (300x below; native rate not measured) |
| A37c spread slope above 0.2 per K | lite, all four fits: 2.9-3.0 % of temperature cell-months, area-weighted 0.91-1.04 %; all at 68N / 83N, mostly negative | < 1 %: drop | **kept by the letter** (unweighted 3 %; area-weighted on the line). A clip option is the test |
| A37d trend of the CDD / CWD / R10mm gap | native saved arrays (v22a/b/c last variant = reference rain path, checked): t values below 2 except R10mm on 126 (-2.6 to -2.8) and CWD on 585 (+4.1 to +5.6, AR1); signs disagree across hold-outs. Oracle that removes the region gap trends exactly: total-score -0.00007 to +0.00009 per index and hold-out, sum about -0.0003 | below noise on all three: drop | **kept by the letter, no lever by size**: even a perfect removal of the trends does not gain (oracle at or below +0.0001); no wet-day row |
| A38 aerosol species | reference reproduced (0.1076 / 0.0325 / 0.0536 K, diff 0). LOSO rmse 126 / 370 / 585: bc 0.110 / 0.200 / 0.096; oc 0.133 / 0.181 / 0.137; split SO2 0.127 / 0.035 / 0.062. SSP2-4.5 path moves at most 0.011 / 0.004 / 0.017 K | all three below reference and path moves 0.03 K | **closed** (worse on every hold-out, path does not move) |

## 12-13 00:49 IST: A36 sweep, the six added rows: none meets the gate; A36 CLOSED (16 rows)

| option | SSP3-7.0 / SSP1-2.6 / SSP5-8.5 | change against 0.24464 / 0.06346 / 0.28166 | first two together |
|---|---|---|---|
| `tlevel=1` | 0.24508 / 0.06316 / 0.28106 | +0.00044 / -0.00030 / -0.00060 | +0.00014 |
| `spread=0` | 0.24331 / 0.06343 / 0.27915 | -0.00133 / -0.00003 / -0.00251 | -0.00136 |
| `wscale=0.5 wcand=1.74` | 0.24461 / 0.06323 / 0.28440 | -0.00003 / -0.00023 / +0.00274 | -0.00026 |
| `wscale=1.5 wcand=1.74` | 0.24501 / 0.06352 / 0.28292 | +0.00037 / +0.00006 / +0.00126 | +0.00043 |
| `hist=0` | 0.24348 / 0.05945 / 0.28163 | -0.00116 / -0.00401 / -0.00003 | -0.00517 |
| `same=0.6,0.31` | 0.24503 / 0.06392 / 0.28231 | +0.00039 / +0.00046 / +0.00065 | +0.00085 |

- No row reaches +0.001 on SSP3-7.0 + SSP1-2.6. **A36 is closed by its written gate.**
- Two rows are positive on all three hold-outs and stay below the line: `same=0.6,0.31` (a share of members from the same calendar year in 2015 and 2016; +0.00085 on the two, +0.00065 on SSP5-8.5; natively it lost -0.0003 / -0.0001 on 12-08, on a base without rain mapping) and `wscale=1.5 wcand=1.74` (weighted draws with repeats over the whole hold-out pool; +0.00043 and +0.00126 on SSP5-8.5). Sixteen rows were tried, so two small all-positive rows are what chance gives; they are recorded, not candidates. A combination or a native run of either is a new idea and needs its own row and gate.
- `spread=0` (-0.0013 / 0 / -0.0025) and `hist=0` (-0.0012 / -0.0040 / 0) confirm that the spread response and the historical years in the pool earn their place on today's base.

## 12-12 23:59 IST: A36 sweep, first ten rows (lite, current base): none meets the gate

Gate (written before the runs): SSP3-7.0 + SSP1-2.6 at least +0.001, neither below -0.0003, SSP5-8.5 not below -0.0005. Logs `cache/log_lcv_1212_sw_*.txt`.

| option | SSP3-7.0 / SSP1-2.6 / SSP5-8.5 | change against 0.24464 / 0.06346 / 0.28166 |
|---|---|---|
| `slow=1` | 0.24486 / 0.06346 / 0.28051 | +0.00022 / 0 / -0.00115 |
| `tlevel=3` | 0.24446 / 0.06365 / 0.28189 | -0.00018 / +0.00019 / +0.00023 |
| `tlevel=7` | 0.24479 / 0.06352 / 0.28145 | +0.00015 / +0.00006 / -0.00021 |
| `gearly=1` | 0.24439 / 0.06303 / 0.28119 | -0.00025 / -0.00043 / -0.00047 |
| `gearly=3` | 0.24440 / 0.06354 / 0.28194 | -0.00024 / +0.00008 / +0.00028 |
| `center=0.4` | 0.24442 / 0.06341 / 0.28173 | -0.00022 / -0.00005 / +0.00007 |
| `center=0.6` | 0.24481 / 0.06345 / 0.28161 | +0.00017 / -0.00001 / -0.00005 |
| `K=96` | 0.24453 / 0.06410 / 0.28172 | -0.00011 / +0.00064 / +0.00006 |
| `sdw=0 sdc=1` | 0.24373 / 0.06341 / 0.28072 | -0.00091 / -0.00005 / -0.00094 |
| `so2=0.5` | 0.24553 / 0.04125 / 0.28163 | +0.00089 / -0.02221 / -0.00003 |

- Best sum is `K=96` with +0.00053 (as A28 found natively: SSP1-2.6 likes fewer members, the others are flat). Every other row is inside +-0.0003 or negative. The settings of the best file sit at a flat optimum on today's base as well.
- `so2=0.5`: +0.0009 on SSP3-7.0 and -0.022 on SSP1-2.6, the 12-09 pattern (-0.011 then) and twice as large: with rain mapping on, the sulphur column also enters the rain quantile fit at full weight (`docs/COMPONENTS_1213.md`). Not a candidate.
- The six added rows (`tlevel=1`, `spread=0`, `wscale` 0.5 and 1.5 with `wcand=1.74`, `hist=0`, `same=0.6,0.31`) are running; A36 stays open until they are read.

## 12-12 22:46 IST: last workflow of the session: public recipes against ours (`docs/COMPONENTS_1213.md`); A36 sweep running

- User: "create a plan ... i will start a new session", then "run a last workflow". Plan: `plans/NEXT_SESSION.md`.
- **Workflow** (8 agents; Sonnet readers, read-only toward Kaggle): five public notebooks pulled and read in full, set against `src/` in eight component tables; a skeptic checked each claimed difference in the code and searched the logs for a test. **13 differences never tested, 8 tested on an old base only**, all 21 confirmed as real differences in the code. The ones with a possible size: aerosol species beyond global SO2 in the warming-path model; a tilt of the pick weights that makes the mean template level equal the target's; the order clamp tasmax >= tas >= tasmin; wet-day frequency and denser tail levels in the rain mapping; kernel draws over more than the K nearest (`wscale` with `wcand=1.74`). Queue and kill lines: `plans/NEXT_SESSION.md` step 2.
- **A36 sweep** (gate in `IDEAS.md` before the runs; background, one run at a time): first row `slow=1` 0.24486 / 0.06346 / 0.28051 = +0.00022 / 0 / -0.00115, fails (SSP5-8.5). Nine rows and six added rows (`tlevel=1`, `spread=0`, `wscale` 0.5 and 1.5 with `wcand=1.74`, `hist=0`, `same=0.6,0.31`) still to come; logs `cache/log_lcv_1212_sw_*.txt`. Results to be read and logged by the next session if this one ends first.

## 12-12 18:37 IST: reading of the two scores above our measured ceiling (inference, not a finding)

Measured: a perfect expected-value emulator scores about 0.114-0.116 on the board (12-11, re-measured 12-12 with a skeptic's re-run). The truth is one realization with white year-to-year noise, and the legitimate inputs (prescribed emissions and greenhouse-gas series) hold nothing about that realization (`docs/DATA_AUDIT.md` G). A score above the ceiling therefore needs either (a) information about the SSP2-4.5 realization itself, which the rules do not provide (the NorESM2-MM SSP2-4.5 run is public CMIP6 output, banned as external data), (b) index-level methods from before the 10-15 clarification (the 0.1246 dates from 10-02), or (c) an error in our ceiling (the board conversion factor 0.58 is the weakest part). We cannot tell which, and nothing follows for our files: (a) and (b) are closed to us by `RULES.md`. Practical consequence: the rule-compliant field is the plateau up to about 0.111, 0.006 above us, and finalists are recomputed from code by the organizers.

## 12-12 18:36 IST: A35, mapping-shift strength on the current base (lite): 0.9 stays, CLOSED

Gate written before the run (`IDEAS.md` A35). Reference 0.24464 / 0.06346 / 0.28166 (SSP3-7.0 / SSP1-2.6 / SSP5-8.5). `amp` 0.85: 0.24322 / 0.06358 / 0.28028 (-0.00142 / +0.00012 / -0.00138); 0.95: 0.24523 / 0.06328 / 0.28106 (+0.00059 / -0.00018 / -0.00060); 1.0: 0.24494 / 0.06310 / 0.27862 (+0.00030 / -0.00036 / -0.00304). The optimum is flat between 0.9 and 0.95 on SSP3-7.0 and falls on both sides on SSP5-8.5; nothing reaches the +0.001 line. No native run. Also done 18:2x: `CLAUDE.md` updated (user: /init), `research/check_build.py` kept in the repo.

## 12-12 18:08 IST: asymmetric spread re-run on the current base (lite): flat, stays closed

Reason for the re-run: the option was last tested on 12-05 on an early base (native +0.0002 / 0), and pass 5's ceiling table puts the largest per-index gaps on tail-driven indices (TNn, FD, TXx). `research/lite_cv.py ... qdm=0.8 Kp=200 asym=1` (`cache/log_lcv_1212_asym.txt`), SSP3-7.0 / SSP1-2.6 / SSP5-8.5: **0.24460 / 0.06345 / 0.28209** against the reference 0.24464 / 0.06346 / 0.28166: -0.00004 / -0.00001 / +0.00043. TNn 0.268, FD 0.336, TXx 0.426 on SSP3-7.0, unchanged to three decimals. A separate response of the two sides of the daily temperature distribution adds nothing; a full quantile mapping of temperature would refine the same term and is not built.

## 12-12 17:58 IST: divergence pass 5 (`research_notes/divergence_pass_5/ideas.md`): five first checks run by a workflow, each re-run and attacked by a skeptic; nothing survives as a lever

User: "use workflow". Ten agents (five checks, five skeptics), local diagnostics on the saved native arrays (truth `v22a/b/c`, reference predictions `v23a` / `v23b` / `v19c`), scripts `research/p5_*.py`, logs `cache/log_*_p5*.txt`. Every reported number was reproduced by the skeptic's re-run. The proposer's code audit found no bug above 1e-4.

1. **Ceiling per region and index** (`p5_ceiling.py`, `p5_ceiling_v.py`): our totals reproduce the kernel logs (0.18121 / 0.04112 / 0.21650). The differencing estimate (0.221 / 0.080) is inflated: the noise has lag-2 autocorrelation of -0.07 to -0.12 against -0.04 for shuffled years (an oscillation, not forced signal), which understates the noise variance by 10-15 % on SU, TR, FD, ID, WSDI. Defensible ceiling from trend residuals (degree 3 to 8): **0.197-0.200 on SSP3-7.0 and 0.060-0.062 on SSP1-2.6, a gap of 0.016-0.019 and 0.019-0.021, about 0.009-0.012 on the board**, i.e. a board ceiling of 0.114-0.116, as estimated on 12-11. The gap is diffuse: the ten largest (region, index) pairs hold 8 %, the top 30 hold 18-20 %; FD / ID / TR in regions 26, 16, 1, 34 recur on both hold-outs with 0.0002-0.0005 each. No pocket to work on.
2. **Interior response by calendar-time mixing of the two other scenarios** (`p5_interior.py`): killed. Offset z2 lower by 0.5 in 1 of 46 regions (10 needed), 0 to 8 with other weights; a level-matched mix of the same two runs has the lower offset in every temperature index, so calendar matching adds nothing.
3. **Warming rate as a second pick coordinate** (`p5_rate.py`, `p5_rate_v.py`): killed. The 5 % test passes for random orderings as well (7-41 of 46 regions), slopes have chance-level sign agreement between hold-outs (0.48-0.54), every transferred slope loses score.
4. **Zero-side mirror of the saturated-cell rule** (`p5_zeroside.py`, `p5_zeroside_v.py`): the cells with 1-5 event years cost us -0.00166 / -0.00081 / -0.00101, but predicting exact zero there gains only +0.00076 / +0.00006 / +0.00008 with oracle cell choice (0.00045 of the first from one region), and a rule that chooses cells by the emulator's own rate gains +0.00001 or less at every threshold. Killed.
5. **Official index code against the fast engine on mapped fields** (`p5_official.py`, lite stand-in with the native packing code): identical (worst 7.3e-5 sd, year 2100 and edited cells included) when both use the same hist. With thresholds from the unpacked hist file WSDI, CSDI and R95p differ in 2.6 % / 0.04 % / 1.1 % of member-year values, because `Store.thresholds` is computed from the packed hist (0.005 K steps, float16 rain). Estimated effect on the score about 1e-6; it matters only for a bit-for-bit recompute by the organizers (B4 / B5), not for the board. Native size not measured.

State: no open idea. The board ceiling of this family stays at about 0.115, below the two top teams; how they get there is not visible in anything we can read.

## 12-12 11:46 IST: community refresh (a new team at 0.11726 in three uploads); regional offset map; divergence pass 5 started

- **User, asked what to do with an exhausted search: "Keep searching anyway".**
- **Community refresh** (Sonnet agent, read-only; `docs/COMMUNITY.md` "12-12 update"): no new forum message since 12-09; one new public notebook at 0.0924 (analog recipe without rain mapping, nothing we lack). Leaderboard: 435 teams; **SajayR is rank 2 at 0.11726 with three uploads (0.00899 on 12-10, 0.11726 on 12-11), no public code**; KAIST 0.1246; 4 teams at or above 0.110, 51 at or above 0.105; our 0.10490 is rank 53. Reading (hypothesis): a method worth about +0.012 over the tuned analog recipe exists and was found without board tuning, so either our ceiling estimate (about 0.115, believed to err high) is wrong or that method uses information we do not.
- **Regional map of the 86-year offset** (`research/rain_offset_regions.py`, `research/region44.py`, native arrays `v22a/b/c`): a first version showed offset shares of 0.5-1.3 for rain in East Antarctica (region 44); **that was an artefact** of cells with zero truth variance (R10mm, 43-48 % of the region's cells), which the metric does not score. With those masked every region is at 0.014-0.053 on SSP3-7.0; the largest are the three Australian regions (0.044-0.053 on SSP3-7.0, 0.050-0.089 on SSP1-2.6, opposite signs: -0.09..-0.14 against +0.14..+0.22 sd), a region-wide state that differs between runs. On SSP1-2.6 the temperature offsets have one sign nearly everywhere (+0.1 to +0.3 sd): the left-out path error known since 12-08. No lever.
- **Divergence pass 5** (Opus, blind): framed as reverse-engineering what gives +0.010 over a tuned analog recipe at the first attempt, plus an audit of our pipeline for a loss that our own hold-outs cannot see (index code path, thresholds, calendar, file format). Output `research_notes/divergence_pass_5/ideas.md`.

## 12-12 11:33 IST: pass 4, the remaining buildable ideas read one by one; none opened

- Level-band-out and late-historical fold (validation designs for the pool-start axis): not built. The interior evidence they would give exists already: on SSP3-7.0 the 1850 pool is worse in 2015-2044 for every temperature index and about 0 in 2045-2070 (12-12 08:46), levels where the pool is dense on both sides, as for SSP2-4.5.
- Mixture with the slow-predictor generator: parts within +-0.0007, expected +0.0000 to +0.0002; calendar era as a pick coordinate: A5 did this with log sulphur (0 / -0.0005 / -0.0001); curvature-aware centring: centring 0.5 / 0.75 / 1.0 is natively flat; ratio-metric shading, robust fit, bagging, elevation, learned corrector: rejected by the proposer on size. Opposed pair of finals: against the user's slot rule.
- Nothing enters `IDEAS.md` beyond A34 (closed).

## 12-12 11:32 IST: `native_K128_v15h1850` built and checked; kept as an unoffered file (A31 failed its gate)

Build `climx-emu-b15`: pool 419 years (hist 1850-2013: 82 + 29 + 53), land T K=128 `|dg|` mean 0.343 max 0.854, 272 templates; rain K=200, `|dg|` 0.495, 319 templates. Checks against v11kp: 4,755,456 rows, order right, finite, `common.check_submission` passed, every land mean inside the range of the three truths. All 15 indices change (ocean cells too, as expected: they are built from the same pool and are not scored). Largest land-mean moves sit in 2015-2040: WSDI -0.13 d, GSL +0.09 d, SU +0.06 d, CSDI +0.025 d; after 2070 the temperature indices move by less than 0.025 units and R95p by +0.23 mm. float32 SHA-256 10d0ca114164871190ee18aae69e55520eed1a5834e9d53fe85972d8db5f5063; f64 copy `subs/native_K128_v15h1850_f64.parquet` cc4ae941fcf60596124e3663283d48aff920c4e7e1ad38e0e9544323aebbf662. No ledger row, no blind review, not offered: the hold-outs said -0.00073 / +0.00112 / -0.00083 and the user holds slots for gate-passed files.

## 12-12 11:10 IST: divergence pass 4 (20 ideas, `research_notes/divergence_pass_4/ideas.md`); A34 (half mixture of the 1961 and 1850 pools) killed by its first test

- Proposer: fresh agent on the session's model (passes 2 and 3 were Opus), blind to HANDOFF / EXPERIMENTS / plans, given measured facts only. Its own verdict: no idea worth +0.002.
- **Idea 2 -> A34**, gate written in `IDEAS.md` before the run. `research/a34_mix.py`: mean of the saved hold-out predictions of `hist_from=1850` and the reference, nine temperature indices, in total-score units, SSP3-7.0 / SSP1-2.6 / SSP5-8.5: 1850 alone -0.00060 / +0.00049 / -0.00056; **half mix -0.00013 / +0.00049 / +0.00019**; quarter mix (reported only) -0.00002 / +0.00032 / +0.00022. Kill line: SSP3-7.0 + SSP1-2.6 at least +0.0005; measured +0.00036. **Closed.** The convexity gain is there (+0.0005 on SSP3-7.0 and +0.0005 on SSP5-8.5 over the average of the parts), but every number is at or below the 0.0005 noise.
- **Ideas 1, 3, 4, 5** are diagnostics (slow component of the truth's noise, early/late split of the offset, odd/even-year response oracle, pool bootstrap). Not run: 1 and 3 repeat 12-08 points 1 and 2 (block means of 5/10/20 years white; offsets grow with time: z2 1.4-3.0 early, 2.2-6.1 late for temperature), 4 and 5 would size a family in which nothing validated is left to build. None yields a file.
- State: no open idea; the 12-12 slot stays held by the user's word.

## 12-12 10:55 IST: the truth's noise re-measured natively (white); divergence pass 4 started

- `research/red_noise_ar1.py` (diagnostic, native truth arrays of `cache/v22a/b/c`, log `cache/log_red_noise.txt`): lag-1 autocorrelation of the truth's residual from a cubic, mapped to an AR(1) coefficient by simulation through the same cubic removal. Region mean per index: phi 0.00 to +0.13 (largest WSDI +0.13, temperature indices +0.04 to +0.09, rain 0.00 to +0.05). The noise variance of the truth's 86-year mean is 0.0115-0.0154 of the residual variance against 0.0116 for white noise. Same finding as 12-08 point 2 (`research/red_noise.py`, block means), now with the cubic's own effect removed: the offset above 0.012 of the variance (rain 0.021-0.036, temperature up to 0.07 on SSP1-2.6) is not decadal variability of the truth. No new lever follows from it.
- Divergence pass 4 (skill `divergence-pass`): fresh proposer on a different model than passes 2 and 3, ban list = `IDEAS.md` + both earlier pass files, aimed at the 86-year offset and at interior validation designs. Output `research_notes/divergence_pass_4/ideas.md`; top ideas are checked against code and logs before any enters `IDEAS.md`.

## 12-12 10:48 IST: the user holds the 12-12 slot; `native_K160_v14k` not uploaded

Asked with the file checks, the blind review and the conflict between the plan's fallback rule and the playbook's gate rule stated. Answer: "No, hold the slot". Taken as: slots go only to files whose mechanism passed its gate; plain draws are not proposed again without a new reason. `climx-emu-b15` (hist from 1850) stays an unoffered option.

## 12-12 10:33 IST: build `climx-emu-b15` (v11kp + `hist_from=1850`) pushed, as an option for a later slot, not a candidate

Three slots remain after today (12-13, 12-14, 12-15) and no idea is open. A31 failed its gate (-0.00073 / +0.00112 / -0.00083), so by our rules this file is **not** a candidate. It is built so that the user can choose with a real file on the table: weighted like the SSP2-4.5 path between SSP1-2.6 and SSP3-7.0 (0.57 / 0.43) the hold-out change is +0.0003, and the SSP2-4.5 levels (maximum 289.24 K) stay below the range where the loss sat (SSP5-8.5 after 2070, SSP3-7.0 late SU). Against it: SSP3-7.0, the hold-out the board has followed so far, is down 0.0007, and the first 30 years got worse there. Name `native_K128_v15h1850`. After the build: checks against v11kp and the range check; a ledger row only if the user wants it considered.

## 12-12 10:32 IST: `native_K160_v14k` built and checked; blind review CLEAN WITH NOTES; ledger row 14 revised

- **Build** `climx-emu-b14` (GPU): land T pool 308 years, K=160, `|dg|` mean 0.406 max 0.958, 269 templates; rain K=200 as v11kp (`|dg|` 0.497). float32 `subs/native_K160_v14k.parquet` SHA-256 e426b69a2cfcb79248a2ad79bde42b609338f66149842928e4fce5523ddae35f; upload copy `subs/native_K160_v14k_f64.parquet` SHA-256 **e470df2c98c14ed57a8f7074a40d69b5765e870cdc15d4af1c561b4eff82e1a2** (230,632,211 bytes).
- **Checks against v11kp:** 4,755,456 rows, columns and row order right, finite, `common.check_submission` passed; all 15 indices identical on ocean cells; the six rain indices identical on land; temperature land means move by -0.006 K (TXx), +0.003 K (TNn), -0.03 d (SU, TR), -0.02 d (FD), +0.03 d (ID), -0.18 d (WSDI), -0.04 d (GSL); every land mean inside the range of the three truths; GSL calendar cells 9,439 against 9,438.
- **Blind review** (`cache/review_pack_v14k.md` -> `cache/review_v14k.md`, fresh Sonnet agent, no HANDOFF / EXPERIMENTS / plans): CLEAN WITH NOTES. Notes and answers:
  1. *A28's gate is only partly met (the monotone clause fails; A28 was closed with "no K change"); K=160 has no hold-out of its own.* Agreed, and nothing here claims otherwise: the file goes up, if at all, under the plan's fallback rule, as a draw.
  2. *The file satisfies step 5 of the plan and not the PLAYBOOK line "only a file whose mechanism passed its gate".* Agreed. The two rules disagree; the user is told so and decides.
  3. *The ledger's 0.1050 is not supported; the evidence says "about equal to 0.10490, sign open", probability of a higher score about 50 %.* Accepted: row 14 is revised to **0.1049 (0.1043-0.1055)**, probability of beating 0.10490 about one half.
  4. *Reversing fact: the level-distance mapping.* Checked against the notebooks' own logs instead of the approximation: at each hold-out's best count the mean distance is 0.372 K (SSP1-2.6, K=96), 0.465 K (SSP3-7.0, K=72; 0.554 at K=96) and 0.517 K (SSP5-8.5, K=48); the build has 0.406 K at K=160 and had 0.34 K at K=128. The mapping stands as stated; it remains an argument about distance only.
  5. No N1, N1b or N3 issue, provided no later member count is chosen from this file's board score. Noted as a commitment: K is not revisited after the result.

## 12-12 09:44 IST: fallback file for the open slot: build `climx-emu-b14` (K=160) pushed as a plain draw

Nothing passed a gate on 12-11 / 12-12 and the 12-12 slot is open. `plans/PLAN_final_week.md` step 5 names the fallback: the base with a different, equally justified member count (K=160 or K=96) as a plain draw, reason in the ledger first. A2, A5 and A4h, which come before it in that list, are closed. Chosen K=160 by A28's mapping rule (ledger row 14). `PLAYBOOK.md` section 14 says a slot goes only to a file whose mechanism passed its gate; A28's K=96 met its gate provisionally and its build rule gives K=160, but the build K is not testable, so this file is declared a draw, not a gain, and the user decides with that stated. Build cfg = v11kp with `K=160`, name `native_K160_v14k`, GPU (b11 took 38 min). After the build: file checks (rain indices identical to v11kp, temperature indices changed, range check), f64 copy, SHA-256 into row 14, blind review, then the upload question.

## 12-12 09:42 IST: A33 (level-weighted response fit) fails on lite; half of the reading behind it is wrong

Research key `fith=<h>` in `research/lite_cv.py` (weight exp(-0.5 (d/h)^2), d = distance of a pool year's level from the target's level range; off = identical, the key is only read when given). Logs `cache/log_lcv_1212_a33_<tag>.txt`. Against 0.24464 / 0.06346 / 0.28166:

| setting | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 | effective years (126 hold-out) |
|---|---|---|---|---|
| pool 1961, h = 1.0 | -0.00002 | -0.00025 | +0.00044 | 193 of 223 |
| pool 1961, h = 0.5 | -0.00024 | -0.00055 | +0.00100 | 148 of 223 |
| pool 1850, h = 1.0 | -0.00042 | +0.00111 | +0.00020 | 302 of 334 |
| pool 1850, no weights (12-11) | -0.00042 | +0.00151 | 0.00000 | 334 |

- Gate: SSP3-7.0 + SSP1-2.6 is -0.0003, -0.0008 and +0.0007 (needed +0.001). Failed at every setting.
- The prediction was a gain on SSP1-2.6 and SSP5-8.5 at once. SSP5-8.5 gains when cold years are down-weighted, as predicted. **SSP1-2.6 loses when the hot years are down-weighted**, in step with the number of effective years. So on the low-warming hold-out the pool's size is what counts, whatever the level of the years; on the high-warming one nearness counts. The two hold-outs do not ask for the same thing in different places, they ask for opposite things: one is limited by noise, the other by the straight-line response.
- SSP2-4.5 lies between and nothing in the training data says which side wins there. A33 closed; with A28, A31 and A32 this is four independent runs showing the present pool and fit sit at the balance point of the two hold-outs.

## 12-12 09:08 IST: A32 (later start of the historical pool) fails on lite; the start year trades the hold-outs against each other

Lite, `Kp=200`, v11kp cfg, logs `cache/log_lcv_1212_a32_h1976.txt`, `..._h1991.txt`; with the 1850 run of 12-11:

| pool starts | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 |
|---|---|---|---|
| 1850 | 0.24422 (-0.00042) | 0.06497 (+0.00151) | 0.28166 (0.00000) |
| 1961 (in use) | 0.24464 | 0.06346 | 0.28166 |
| 1976 | 0.24459 (-0.00005) | 0.06326 (-0.00020) | 0.28287 (+0.00121) |
| 1991 | 0.24431 (-0.00033) | 0.06249 (-0.00097) | 0.28371 (+0.00205) |

Gate: SSP3-7.0 + SSP1-2.6 is -0.0003 and -0.0013; failed at both years. The series is monotone on the two edge hold-outs in opposite directions: every colder year added helps the low-warming hold-out and hurts the high-warming one, and SSP3-7.0 is flat within 0.0004 across 140 years of start date. For a target between the two (SSP2-4.5) the start year has no measurable optimum other than where it is. A32 closed; with A31 it closes the pool's level range as a lever.

## 12-12 08:46 IST: what the A31 runs show beyond the score line (`research/a31_where.py`; full logs and saved arrays read)

User: read the outputs and understand what was achieved, not only download them.

- **Logs:** all five notebooks ran clean (no error or warning of ours; pool line "334 years, hist 164 (1850-2013; hist0 82, hist1 29, hist 53)"). The CPU hold-out took 29,850 s (8.3 h: statistics 18 min, saturated-cell rates 31 min, temperature pass 3.7 h, rain pass 3.7 h), not the 5-7 h estimated.
- **CPU against GPU, same cfg:** total scores equal to five decimals. The saved arrays are not bit-equal: truth WSDI differs in 26-28 of 799,026 values, CSDI in 2-6, R95p in 0.9 % of values by 0.002-0.013 mm on average (days exactly at a percentile threshold fall on the other side); predictions differ by at most 1.3 index units in single values. No effect on any decision; a CPU and a GPU array must not be compared with `array_equal`.
- **Temperature indices, hist_from=1850 against the reference** (same truth, GPU pairs `v24a`/`v23a`, `v24b`/`v23b`; SSP5-8.5 `v25c`/`v19c`). Share of the truth's variance, region-weighted:

| | offset, ref -> new | error by period, new - ref: 2015-44 / 2045-70 / 2071-2100 |
|---|---|---|
| SSP1-2.6 TXx | 0.0405 -> 0.0340 | -0.0008 / -0.0051 / -0.0042 |
| SSP1-2.6 TNn | 0.0659 -> 0.0585 | -0.0022 / -0.0058 / -0.0070 |
| SSP1-2.6 WSDI | 0.0712 -> 0.0604 | +0.0011 / -0.0113 / -0.0094 |
| SSP1-2.6 ID | 0.0440 -> 0.0372 | -0.0130 / -0.0043 / -0.0052 |
| SSP1-2.6 CSDI | 0.0286 -> 0.0304 | +0.0658 / +0.0001 / -0.0005 |
| SSP3-7.0 (all nine) | unchanged within 0.002 | +0.001 to +0.006 / about 0 / -0.002 to +0.014 (CSDI +0.028 early, SU +0.014 late) |
| SSP5-8.5 SU / FD / ID | 0.119 -> 0.138 / 0.039 -> 0.048 / 0.025 -> 0.029 | late +0.148 / +0.067 / +0.020 |
| SSP5-8.5 TR / TNn | 0.049 -> 0.044 / 0.036 -> 0.033 | late -0.055 / -0.008 |

- **What was achieved:** on the low-warming hold-out the extra years cut the 86-year offset, the term that holds our gap, by 10-16 % for seven of nine temperature indices, and the gain sits after 2045, in every latitude band (+0.0006 to +0.0025). That is the first direct evidence that the offset responds to more pool data.
- **What it cost:** (1) the first 30 years get worse on SSP3-7.0 for every index and CSDI gets worse early on all three hold-outs (+0.028 / +0.066 / +0.024); (2) at levels beyond the pool's dense part (SSP5-8.5 after 2070) the day-count indices SU, FD, ID lose heavily, in the tropics and northern mid-latitudes (-0.003 to -0.005 by band). Both are what a straight line through a wider level range does: the cold years carry leverage on the slope.
- **Reading (a hypothesis until a run shows it):** one linear response per cell is at a balance of bias and variance: more years lower the variance (offset) and raise the bias (early period, extrapolation); a curved response did the opposite and also lost (quadratic, 12-10). It follows that the years **farthest from the target's levels** cost more than they give. The pool start of 1961 was only ever compared with 1850, never with a later year.

## 12-12 08:43 IST: A31 (historical pool from 1850) natively: gate failed, CLOSED

`climx-emu-v24a/b` (GPU, started after the quota reset) and `-v25a/b/c` (CPU), stride 3, v11kp cfg + `hist_from=1850`; logs `cache/v24a`, `v24b`, `v25a`, `v25b`, `v25c`. GPU and CPU agree to five decimals on both hold-outs that ran twice. Pool 334 years (223 + 111); the picks are unchanged (`|dg|` 0.654 / 0.495 / 0.903 as before).

| hold-out | reference (`K_pr=200`) | `hist_from=1850` | change | late |
|---|---|---|---|---|
| SSP3-7.0 | 0.18127 | 0.18054 | -0.00073 | 0.05503 -> 0.05580 |
| SSP1-2.6 | 0.04113 | 0.04225 | +0.00112 | 0.01184 -> 0.01301 |
| SSP5-8.5 | 0.21639 | 0.21556 | -0.00083 | 0.06349 -> 0.06053 |

Gate (IDEAS A31): SSP3-7.0 is below by more than 0.0002, SSP5-8.5 by more than 0.0005, and the sum of the first two is +0.00039 (needed +0.0005). Three conditions fail. The lite pattern is confirmed in sign (gain only on the low-warming hold-out) and the losses on the two warm hold-outs are larger natively than on lite. Weighted like the SSP2-4.5 path (0.57 / 0.43 of SSP1-2.6 / SSP3-7.0) the change is +0.0003, below the noise. `climx-emu-v24c` was never pushed and is not needed. The code stays behind `hist_from`, off by default; `climx-store-c` stays on Kaggle.

## 12-11 22:41 IST: GPU hold-outs still queued after 35 min; CPU copies `climx-emu-v25a/b/c` pushed

User (22:39): only about 7 minutes of GPU quota were left when last seen. `climx-emu-v24a/b` have been QUEUED since 22:05 and `-v24c` is not pushed. The weekly quota resets on Saturday 05:30 IST (12-12). Fallback pushed 22:40: the same three hold-outs on CPU (`gpu=False`, same cfg, stride 3, `hist_from=1850`), which need no GPU quota; estimated 5-7 hours each from the CPU timings of 12-08. Two background jobs print whichever set finishes. The GPU set stays queued; if both finish, the two must agree to about 1e-4.

## 12-11 22:05 IST: `climx-store-c` complete and verified; `climx-emu-v24a/b` pushed

- Store part C ran 1,377 s. SHA-256 of `hist_train_1850_1931.nc` logged by the notebook: 1bb687b68d99a0028b266ee8e188def6d6965dac3b9b89606d712574f1300bdd, equal to the Hugging Face LFS id of `full/..._hist_train_1850_1931.nc` (API listing, size 31,580,665,406). The 1932-2014 file matches as before. Log and meta in `cache/store_c_log`.
- `climx-emu-v24a` (370) and `-v24b` (126) pushed 22:05; `-v24c` (585) waits for a free GPU session (a background job pushes it and prints the three `LOSO` lines).

## 12-11 21:32 IST: build v16 (A31, commit 12200f1) done; `climx-store-c` pushed; hold-outs `climx-emu-v24a/b/c` made

- Opus agent on `plans/BUILD_v16_hist1850.md`: store part C (`hist0` 1850-1931, `hist1` 1932-1960), cfg `hist_from` (absent = 1961 = present pool), `make.emu(..., store_c=True)`. Off run on lite identical (0.24464 / 0.06346 / 0.28166); small stores A and B rebuilt byte-identical with the new store body; without `hist_from` the hold-out and the test build are byte-identical with or without the third root.
- With `hist_from=1850` on the small stores: hold-out pool 334 years (223 + 111), build pool 419 (308 + 111); packed values of 1931 / 1932 / 1960 / 1961 equal the lite files. The template picks are unchanged (same `|dg|` and templates used): the extra years enter through the fitted response and the centring, not as members. Small-store score 0.23118 -> 0.23067 (stride 3), 0.23480 -> 0.23438 (48 cells, not a test).
- `climx-store-c` pushed 21:31 (private CPU notebook, mirror dataset; about 11 GB, 30-45 min expected). It logs the SHA-256 of the 1850-1931 file, to be compared with the Hugging Face id.
- `climx-emu-v24a/b/c` (370 / 126 / 585, stride 3): v11kp cfg + `hist_from=1850`, one variant. `hist_from` cannot differ between variants of one notebook, so the reference is the `K_pr=200` line of `climx-emu-v22a/b/c` and `-v23a/b` (0.18127 / 0.04113 / 0.21639, reproduced in every notebook that ran it; same sources apart from options that are off). A background job pushes them after the store and prints the `LOSO` lines. If the session dies: push `kernels/climx_emu_v24a` .. `c` by hand once `climx-store-c` is COMPLETE.

## 12-11 21:13 IST: A31, historical pool from 1850 on the current base: lite gate met; build v16 started

`cache/log_lcv_1211_a31_h1850.txt` (`histfrom=1850 Kp=200`, rest as v11kp) against `v15_off`: SSP3-7.0 0.24422 (-0.00042), SSP1-2.6 0.06497 (+0.00151), SSP5-8.5 0.28166 (0.00000); late window +0.0009 / +0.0016 / -0.0008. Sum of the first two +0.00109 (gate 0.001), third run of this option with the same sign on SSP1-2.6 (+0.0008 on 12-08, +0.0010 on 12-10). Per index on SSP1-2.6: five of six rain indices +0.001 to +0.004 (CDD 0), ID +0.004, TNn +0.003, CSDI -0.004. The margin is at the noise; the native run decides. Cost accepted: a third native store (hist 1850-1960). Plan `plans/BUILD_v16_hist1850.md`.

## 12-11 21:02 IST: A30 (mean of several driver forms) killed by its first test

`research/driver_forms.py` (training data only, 20 s): five forms of the forcing non-linearity x two weights of the historical period. Leave-one-scenario-out rmse (126 / 370 / 585) and the SSP2-4.5 path (2050 / 2075 / 2100, K):

| form | LOSO rmse | SSP2-4.5 path |
|---|---|---|
| ghg (in use) | 0.108 / 0.033 / 0.054 | 288.64 / 289.05 / 289.24 |
| ghg, w_hist 0.3 | 0.084 / 0.061 / 0.051 | 288.62 / 289.04 / 289.24 |
| co2 | 0.138 / 0.040 / 0.076 | 288.64 / 289.06 / 289.25 |
| co2, w_hist 0.3 | 0.125 / 0.052 / 0.063 | 288.62 / 289.04 / 289.26 |
| all | 0.158 / 0.042 / 0.079 | 288.66 / 289.07 / 289.26 |
| all, w_hist 0.3 | 0.137 / 0.047 / 0.062 | 288.63 / 289.05 / 289.26 |
| none (linear; v7lin) | 0.278 / 0.069 / 0.147 | 288.74 / 289.15 / 289.35 |
| out | 0.280 / 0.066 / 0.113 | 288.75 / 289.17 / 289.38 |

The six forms with a credible hold-out error agree on the SSP2-4.5 path within 0.02 K at 2050, 0.03 K at 2075 and 0.02 K at 2100; their mean differs from the path in use by 0.01 K or less. Kill line: agreement within 0.03 K. The two forms that sit 0.10 K higher have 2-2.5 times the hold-out error, and one of them is the uploaded v7lin (-0.0075). A mean over the credible forms changes nothing; a mean that includes the poor ones is not justified by training data. **A30 closed; no question left for the user.**

## 12-11 21:01 IST: where the gap to the expected-value ceiling sits (`research/ev_gap_parts.py`, diagnostic)

Same arrays as the block below. Per cell, e = prediction minus a cubic fitted to the truth (proxy of the expected value); mean e^2 as a share of the truth's variance, region-weighted, split into the 86-year offset, the linear-trend part and the rest. The proxy's own fit noise is 4/86 of the noise share: about 0.012 in the offset, 0.012 in the trend, 0.023 in the rest for an index that is all noise.

| share of variance | 370 offset | trend | rest | 126 offset | trend | rest | 585 offset | trend | rest |
|---|---|---|---|---|---|---|---|---|---|
| six rain indices (range) | 0.021-0.028 | 0.014-0.016 | 0.021-0.024 | 0.024-0.036 | 0.013-0.016 | 0.023-0.024 | 0.021-0.026 | 0.017-0.025 | 0.023-0.025 |
| TXx | 0.019 | 0.009 | 0.018 | 0.048 | 0.018 | 0.037 | 0.017 | 0.019 | 0.019 |
| TNn | 0.031 | 0.018 | 0.023 | 0.068 | 0.028 | 0.032 | 0.033 | 0.024 | 0.023 |
| WSDI | 0.014 | 0.010 | 0.014 | 0.073 | 0.024 | 0.046 | 0.015 | 0.017 | 0.017 |
| CSDI | 0.038 | 0.038 | 0.055 | 0.031 | 0.022 | 0.037 | 0.028 | 0.032 | 0.052 |

(SU, TR, FD, ID, GSL: the rest term is 0.05-0.49 because the cubic cannot follow the 364-day step of saturated cells in 2100; not readable this way.)

- **Rain:** the rest equals the proxy's own share (0.023), so the year-to-year sampling noise of the 200-member mean is not measurable here: at most about 0.005. The trend part is 0.002-0.004 above the proxy on 370 / 126. What is left is the **offset: 0.010-0.024 of the variance above the proxy**, about 0.005-0.012 nNSE per rain index.
- **Temperature extremes:** the offset is also the largest part, and on SSP1-2.6 it is 0.04-0.07 (TXx, TNn, WSDI).
- So the gap of 0.010 measured below is mostly a per-cell 86-year offset between the pool and the truth. That is the term already worked on (pool centring 0.5; shared offsets anti-correlated between hold-outs, 12-11 divergence pass 2; rain centring redundant with 200 members). It is the pool's finite state plus any scenario dependence at a fixed level; four runs do not separate the two.
- **Consequence for pass 3:** ideas 4-9 and 18 (antithetic members, moment matching, pair blends, surrogates: all attack year-to-year sampling noise) are closed on size: that term is at most 0.005 of a rain index's variance and is the same for temperature (1/K). Idea 2 (split-half notebook) is answered by this table and not run. Idea 3 (member count by band) stays below 0.0003 by A28's mapping argument. Idea 10 (mean of several driver forms) stays open as a question for the user: one alternative path was already uploaded (v7lin, -0.0075), so any new choice of path is made knowing a board result (N3).

## 12-11 21:00 IST: divergence pass 3 (20 ideas, `research_notes/divergence_pass_3/ideas.md`); two kill tests run; the native expected-value ceiling measured

Proposer: fresh Opus agent, blind to HANDOFF / EXPERIMENTS / LESSONS / plans / reports; ban list = plateau recipe, all of `IDEAS.md`, both earlier passes. It was asked for ideas worth 0.002 or more. Its own verdict: none found; its top item is a measurement that decides whether such an idea can exist.

**Idea 1, native expected-value ceiling** (`research/ev_ceiling_native.py`, diagnostic; saved stride-3 truth and prediction arrays of `cache/v22a/b/c`; the saved prediction is the notebook's last variant, K=48, which is 0.0004 / 0.0017 below and 0.0010 above the K=128 reference). A perfect predictor of the expected index has MSE = the truth's noise variance. Two estimates of that variance per cell: half the variance of first differences (too small for red noise, so the ceiling is too high) and the residual of a cubic in time with the degrees-of-freedom correction (the cubic also absorbs slow internal variability, so still on the high side).

| index | 370 ours | diff | cubic | 126 ours | diff | cubic | 585 ours | diff | cubic |
|---|---|---|---|---|---|---|---|---|---|
| TXx | 0.314 | 0.359 | 0.328 | 0.003 | 0.059 | 0.032 | 0.414 | 0.462 | 0.443 |
| TNn | 0.204 | 0.263 | 0.230 | -0.021 | 0.057 | 0.017 | 0.285 | 0.352 | 0.325 |
| SU | 0.311 | 0.358 | 0.311 | 0.028 | 0.077 | 0.036 | 0.398 | 0.440 | 0.404 |
| TR | 0.390 | 0.381 | 0.322 | 0.078 | 0.099 | 0.037 | 0.460 | 0.473 | 0.416 |
| FD | 0.217 | 0.271 | 0.226 | 0.020 | 0.066 | 0.026 | 0.233 | 0.300 | 0.268 |
| ID | 0.204 | 0.237 | 0.200 | 0.025 | 0.072 | 0.025 | 0.254 | 0.300 | 0.270 |
| WSDI | 0.463 | 0.524 | 0.477 | 0.012 | 0.112 | 0.058 | 0.570 | 0.643 | 0.604 |
| CSDI | -0.001 | 0.052 | 0.030 | -0.017 | 0.028 | 0.010 | -0.001 | 0.047 | 0.029 |
| GSL | 0.617 | 0.256 | 0.099 | 0.541 | 0.197 | 0.043 | 0.623 | 0.272 | 0.119 |
| Rx5day | -0.004 | 0.027 | 0.009 | -0.011 | 0.024 | 0.004 | -0.001 | 0.030 | 0.013 |
| CDD | -0.006 | 0.033 | 0.008 | -0.013 | 0.022 | 0.005 | -0.006 | 0.033 | 0.014 |
| CWD | -0.006 | 0.026 | 0.008 | -0.011 | 0.022 | 0.005 | -0.006 | 0.029 | 0.012 |
| R95p | 0.008 | 0.052 | 0.024 | -0.015 | 0.027 | 0.006 | 0.018 | 0.061 | 0.036 |
| R10mm | 0.000 | 0.047 | 0.016 | -0.016 | 0.026 | 0.005 | 0.008 | 0.053 | 0.027 |
| SDII | 0.003 | 0.039 | 0.018 | -0.013 | 0.024 | 0.005 | 0.012 | 0.047 | 0.029 |

- The noise formula does not hold for GSL and TR: their score comes from cells that sit at 365 days and are exact (A14), which a noise-variance ceiling cannot see. Both are left out of the gap.
- Gap to the cubic ceiling over the other 13 indices, divided by 15: SSP3-7.0 0.012, SSP1-2.6 0.016 (K=128 reference), SSP5-8.5 about 0.020. Times 0.7 for the board: **about 0.010**. With the first-difference ceiling the same sum is about 0.03 x 0.7 = 0.02, but that estimate is known to be too high.
- **Reading (the numbers, not a mechanism):** a perfect expected-value emulator would score about 0.105 + 0.010 = 0.115 on the board by the cubic estimate. The top (0.1246) is above that; the plateau (0.100-0.111) is below it. The gap is spread evenly: about 0.015 per rain index, 0.01-0.03 for TXx / TNn / WSDI / CSDI, near zero for SU / FD / ID. No single index holds it.
- The proposer's kill line was G < 0.004 = stop; G is 0.010, so the search is not stopped by this test. What the test does not say is how much of the 0.010 is the pool's own finite-sample noise (not removable with four runs) and how much is response error.

**Idea 13, CWD saturation pocket:** no scored cell has CWD of 100 days or more in every year, none is constant, on any of the three truths (9,291 cells each). Closed.

**Not run yet:** idea 2 (split-half measurement of the sampling noise, one GPU hold-out), idea 10 (mean of several driver forms for the SSP2-4.5 path; compare their paths first), idea 3 (member count by latitude band through repeats; only after idea 2).

## 12-11 18:15 IST: A29 donor rain members (build v15, commit 4011ec5): fails on lite and on the native small stores; CLOSED, no Kaggle run

Opus agent on `plans/BUILD_v15_donor_rain.md`. Off run identical (0.24464 / 0.06346 / 0.28166); temperature indices identical in every run. Lite, `Kp=200`, logs `cache/log_lcv_1211_v15_<tag>.txt`:

| donor (m, dmin, dmax, tol) | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 |
|---|---|---|---|
| off | 0.24464 | 0.06346 | 0.28166 |
| 4, 1, 2.5, 0.5 | 0.23024 | 0.04780 | 0.27059 |
| 4, 1, 2.5, 1.0 | 0.21610 | 0.03511 | 0.25842 |
| 8, 1, 3.5, 1.0 | 0.21120 | 0.02849 | 0.25283 |
| 4, 1, 2.5, 0.5, half-globe control | 0.23007 | 0.04897 | 0.27139 |

- Donor minus own, fraction of the own mean, SSP3-7.0 (Rx5day / CDD / CWD / R95p / R10mm / SDII): strict run -0.008 / -0.056 / -0.066 / +0.051 / -0.013 / -0.006; loose 8-donor run -0.022 / -0.122 / -0.124 / +0.078 / -0.018 / -0.011. The gate's 2 % limit is broken by CDD, CWD and R95p. The largest score losses are in the spell indices (CWD 0.007 -> -0.069 .. -0.157).
- The control equals the near-donor run, so nearness gives nothing on lite (expected there: lite cells are 16 native cells apart).
- **Native distance, small local stores** (dry run, SSP3-7.0, `K_pr=20`, `donor=dict(m=4, dmin=3.5, dmax=8, tol=0.5)`): stride 3 0.23118 -> 0.20492, stride 1 0.23480 -> 0.21341. A loss of 0.02 at the ring the idea was designed for, with only 20 own members, where extra samples should help most.
- **Decision: closed without a GPU run.** The quantile move between cells matches the seasonal distribution but not the spell structure or the tail, and the bias costs fifty times what the sampling gain could give. Time factor of the rain path 5 (native, m=4). The code stays behind the `donor` key, off by default.

## 12-11 14:28 IST: SUBMISSION `native_K128_v11kp_f64.parquet` -> public 0.10490 (new best, +0.00084 over v9sat)

- User's yes in chat 12-11 ("Yes, upload v11kp"). Uploaded 14:27 IST, ref **59695140**, SHA-256 4f410f4dce0f68702353903d11a2ea3eb30bc4fc19f9ba53973fbdf1cc427531 (verified before upload; float32 bb999656...). Message "native K128 v11kp: rain quantile mapping, 200 rain members".
- Predicted 0.1054 (0.1046-0.1062), ledger row 13: inside the range, 0.0005 below the point. The file holds two changes over v9sat (rain quantile mapping, 200 rain members); native hold-out gains together +0.00174 / +0.00032 / +0.0066 (370 / 126 / 585). The board moved 48 % of the SSP3-7.0 gain, below the 65-95 % of the three earlier results.
- Slot of 12-11 used. Next slot opens 05:30 IST 12-12.

## 12-11 14:21 IST: A29 kill test (donor rain members): survives

`research/donor_corr.py` (diagnostic): native truth index maps of the three hold-out notebooks (`cache/v22a/b/c`, every 3rd scored cell), annual anomalies after removing a quadratic in time, mean correlation between cells by grid distance (1,500 random cells against all others). Identical to 0.02 across the three scenarios; SSP3-7.0:

| distance (cells) | 1-1.5 | 1.5-2.5 | 2.5-3.5 | 3.5-5 | 5-7 | 7-10 | 10-16 |
|---|---|---|---|---|---|---|---|
| Rx5day | 0.71 | 0.46 | 0.41 | 0.26 | 0.19 | 0.11 | 0.06 |
| R95p | 0.83 | 0.66 | 0.62 | 0.48 | 0.39 | 0.27 | 0.15 |
| R10mm | 0.72 | 0.56 | 0.50 | 0.37 | 0.29 | 0.19 | 0.10 |
| SDII | 0.77 | 0.57 | 0.52 | 0.36 | 0.27 | 0.16 | 0.08 |
| CDD | 0.64 | 0.49 | 0.48 | 0.35 | 0.28 | 0.19 | 0.11 |
| TXx (for comparison) | 0.83 | 0.71 | 0.68 | 0.57 | 0.48 | 0.37 | 0.25 |

Gate: below 0.5 at a usable ring. At 4 cells every rain index is below 0.5, at 8 cells below 0.3. Survives. Size estimate: 8 donors at correlation 0.3 with the cell and with each other count as about 9 / (1 + 8 x 0.3) = 2.6 independent series, so 200 members act like about 520. The measured slope (K_pr 128 -> 200: +0.00046 / +0.00031 for 0.0028 in 1/K) gives +0.0005 / +0.0003 if donors were as good as own members; half of that is the realistic figure. Whether the mapped donor series are unbiased in the spell indices (CDD, CWD, Rx5day) is not shown by this test.

## 12-11 14:19 IST: A28 SSP5-8.5 (`climx-emu-v22c`): K=96 meets the gate on three hold-outs; no build, because the mapped build K is unverifiable and worth about 0.0001

| K (rain 0.8 / 200) | SSP5-8.5 | late |
|---|---|---|
| 128 | 0.21639 | 0.06349 |
| 96 | 0.21665 | 0.06450 |
| 72 | 0.21710 | 0.06590 |
| 48 | 0.21734 | 0.06781 |

K=96 against K=128: +0.00028 / +0.00046 / +0.00026 (370 / 126 / 585), sum of the first two +0.00074: the gate is met, provisionally (under twice the noise, three counts compared). Best count per hold-out: 96 (SSP1-2.6), 72 (SSP3-7.0), 48 or fewer (SSP5-8.5); the mean level distance at that count is 0.36, 0.46 and 0.52 K or less (`research/k_distance.py`). The farther the pool, the fewer members win, which is the distance-against-noise trade.
The build is at 0.30 K with K=128: nearer than every hold-out optimum and with more members than every hold-out optimum. The gate's mapping (equal distance) gives a build K of about 160; the two-term fit puts the build's optimum between 128 and 160 with a gain of about 0.0001 (SSP1-2.6 coefficients) or zero (SSP3-7.0 coefficients). No hold-out can test a build K above 128 at the build's distance, since their pool is 223 years.
**Decision: no K change, v11kp's K=128 stands.** A change that cannot be validated and is expected below the noise is not a candidate. What the run does establish: fewer members is not better for the build, and the member count is near its optimum.

## 12-11 13:38 IST: A27 (full-strength rain mapping) gives nothing over v11kp; A28 (temperature member count) K=96 passes two hold-outs, but maps to a build K above 128

Native, stride 3, logs `cache/v21a`, `v21b`, `v22a`, `v22b`. SSP5-8.5 (`v21c`, `v22c`) still running.

**A27** (rain: strength / member count):

| rain | SSP3-7.0 | SSP1-2.6 | sum |
|---|---|---|---|
| 0.8, 128 (old base) | 0.18081 | 0.04082 | 0.22163 |
| 0.8, 200 (v11kp) | 0.18127 | 0.04113 | 0.22240 |
| 1.0, 128 | 0.18051 | 0.04081 | 0.22132 |
| 1.0, 200 | 0.18100 | 0.04107 | 0.22207 |
| 1.0, whole pool | 0.18128 | 0.04097 | 0.22225 |

The gate was written against the old base, and against it two variants pass (+0.00044, +0.00062). That reference was the wrong one: the question is a file better than v11kp, and at every member count strength 1.0 is at or below strength 0.8 (-0.0003 at 128 and 200). No variant beats v11kp's cfg. 12-11 13:43: SSP5-8.5 (`cache/v21c`): 0.8 0.21655; 1.0 with 128 / 200 / whole pool 0.21614 / 0.21609 / 0.21606 (v11kp's cfg 0.21639). Lower on the third hold-out too; the lite hint that full strength removes the SSP5-8.5 loss did not hold natively. A27 closed; mistake noted (a gate names the cfg of the best checked file as its reference).

**A28** (temperature members, rain fixed at 0.8 / 200):

| K | SSP3-7.0 | late | SSP1-2.6 | late | sum |
|---|---|---|---|---|---|
| 128 | 0.18127 | 0.05503 | 0.04113 | 0.01184 | 0.22240 |
| 96 | 0.18155 | 0.05623 | 0.04159 | 0.01256 | 0.22314 |
| 72 | 0.18175 | 0.05762 | 0.04094 | 0.01152 | 0.22269 |
| 48 | 0.18090 | 0.05826 | 0.03940 | 0.00979 | 0.22030 |

K=96: +0.00028 / +0.00046, sum +0.00074: the first two conditions are met, at less than twice the noise, so provisional; the curve is single-peaked (not monotone), which is what a trade of level distance against sampling noise predicts.

**What it means for the build** (`research/k_distance.py`, diagnostic; mean level distance of the K nearest pool years, all years / 2071-2100):

| K | 48 | 72 | 96 | 128 | 160 | 200 | 256 |
|---|---|---|---|---|---|---|---|
| build (308 years) | 0.13/0.21 | 0.19/0.30 | 0.24/0.37 | 0.30/0.44 | 0.36/0.51 | 0.46/0.60 | 0.62/0.75 |
| hold SSP1-2.6 (223) | 0.19/0.22 | 0.28/0.30 | 0.36/0.37 | 0.50/0.51 | 0.63/0.64 | 0.82/0.82 | 0.99/0.97 |
| hold SSP3-7.0 (223) | 0.34/0.59 | 0.46/0.83 | 0.55/0.99 | 0.66/1.13 | 0.77/1.26 | 0.97/1.47 | 1.14/1.62 |
| hold SSP5-8.5 (223) | 0.52/1.07 | 0.69/1.39 | 0.80/1.58 | 0.91/1.74 | 1.03/1.90 | 1.21/2.12 | 1.35/2.27 |

The hold-outs' best count (96) sits at a distance of 0.36 K (SSP1-2.6) and 0.55 K (SSP3-7.0). The build reaches 0.36 K only at K=160 and is at 0.30 K with K=128: the build is already nearer than the hold-outs' optimum, with more members. By the gate's mapping the build K would be about 160, not below 128. A two-term fit to the SSP1-2.6 curve (loss = a d^2 + b/K: a 0.0080, b 0.34, predicts the K=48 step as -0.0020 against -0.0015 measured) puts the build's optimum at K 150-160 with a gain of about 0.0001 over K=128; the SSP3-7.0 curve does not fit the form (K=48 step predicted 0.0000, measured -0.0009). So the hold-out gain of K=96 is a statement about the hold-outs' sparser pool; the expected gain of any K change in the build is about 0.0001, below noise. Decision after SSP5-8.5.

## 12-11 13:35 IST: A26 confirming run with 200 rain members (`climx-emu-v23a/b`, native, stride 3): stays closed

| variant (K=128, qdm 0.8, K_pr 200) | SSP3-7.0 | late | SSP1-2.6 | late |
|---|---|---|---|---|
| reference | 0.18127 | 0.05503 | 0.04113 | 0.01184 |
| + center_pr 0.5, const | 0.18142 | 0.05521 | 0.04109 | 0.01182 |
| + const, longitude-shift control | 0.18121 | 0.05500 | 0.04112 | 0.01181 |

Gain +0.00015 / -0.00004, sum +0.00011: below the reopening bar (+0.0003) and below native noise (0.0005). The control loses on SSP3-7.0 (-0.00006) and ties on SSP1-2.6. Same picture as the lite check: with 200 rain members the constant centring has about a third of the effect it had at 128 (+0.00046 there). A26 stays closed, `climx_emu_b13` is not pushed. Logs: `cache/v23a`, `cache/v23b`.

## 2026-12-11 11:36 IST: blind review of A26 and its check: the option is redundant with 200 rain members; no build

- **Blind review (Sonnet, `cache/review_a26.md`): BUILD WITH CONDITIONS, leaning DO NOT BUILD.** Objections and answers:
  1. *The cfg to be built (K_pr=200) was never run; the correction depends on the picks.* Correct. Check named by the reviewer, run on lite (`cache/log_lcv_1211_k200_ref.txt`, `_k200_cprconst.txt`): with 200 rain members the reference is 0.24464 / 0.06346 / 0.28166 and the constant form 0.24482 / 0.06337 / 0.28150 (+0.0002 / -0.0001 / -0.0002); **mean size of the correction 0.0027 against 0.0066 at 128 members (41 %)**. The reviewer's drop criterion (under half) is met.
  2. *Evidence at noise level, all of it on SSP3-7.0.* Agreed (logged as provisional at 11:14).
  3. *About 15 variants in the family; the A26 gate was written after A18's result.* Agreed; the threshold is the standard one, the idea was shaped by the earlier result.
  4. *Code and rules:* no objection (off when absent, only mapped rain changes, N1 / N1b / N3 not touched).
- **Decision: no build.** `climx-emu-b13` stays unpushed. Reading, supported by the size of the correction: more rain members and the constant centring remove the same thing (the uneven use of pool years by the picks), and v11kp already has the first. `climx-emu-v23a/b` (native, with 200 members) stay queued as the confirming run; A26 is reopened only if they show +0.0003 or more with a losing control.

## 2026-12-11 11:15 IST: A26 (time-constant rain centring) meets its gate natively; blind review running

- **`climx-emu-v20a/b/c` (stride 3; reference / constant form / longitude-shift control):**
  - SSP3-7.0: 0.18081 / **0.18127** / 0.18060
  - SSP1-2.6: 0.04082 / **0.04076** / 0.04062
  - SSP5-8.5: 0.21655 / **0.21660** / 0.21633
  Gains +0.00046 / -0.00006 / +0.00005; control -0.00021 / -0.00020 / -0.00022. Gate A26: neither of 370 / 126 below by more than 0.0002 (met), sum +0.00040 >= 0.0003 (met), control gains less than half (met: it loses on all three), SSP5-8.5 not below by more than 0.0005 (met).
- **Count of comparisons:** this is the fifth variant of rain centring run natively on SSP3-7.0 (0.5, its years-reversed control, constant form, its shift control; 1.0 on lite only). The margin (+0.0004 on the sum) is below the native noise of 0.0005; by `PLAYBOOK.md` 14.6 the pass is provisional. What speaks for it: the same +0.0005 on SSP3-7.0 in three forms (v17a 0.18129, 0.18127; v20a 0.18127) and a control that loses by 0.0002 on every hold-out.
- **Not yet shown:** the option together with `K_pr=200` (hold-outs ran with 128 rain members). `climx-emu-v23a/b` made (K_pr 200 reference / + constant form / + control). Build notebook `climx-emu-b13` (`native_K128_v13cpr` = v11kp cfg + `center_pr=0.5, center_pr_const=True`) made, **not pushed before the blind review** (`cache/review_pack_a26.md` -> `cache/review_a26.md`).
- **`climx-emu-v21a` (SSP3-7.0, rain mapping at full strength):** reference 0.18081; `qdm=1.0` 0.18051; with `K_pr=200` 0.18100 (0.8: 0.18127); whole pool 0.18128 (0.8: 0.18144). Full strength is lower at every count on this hold-out; `-v21b/c` still to come.

## 2026-12-11 10:50 IST: divergence pass 2 (blind Opus proposer): 20 ideas, top five killed by cheap tests, one parked candidate

- **Pass:** `research_notes/divergence_pass_2/ideas.md`. Ban list: the plateau recipe, all of `IDEAS.md`, the 20 ideas of the first pass, everything tested on 12-10 / 12-11. 20 ideas, 12 rated below a 10 % chance that another team proposes them, 5 rejected by the proposer itself.
- **Kill tests (index-level diagnostics on the saved native hold-out arrays `cache/v17a`, `v17b`, `v19c`; nothing enters a file):**
  - *Shared per-cell offsets, removed on the daily fields* (its ideas 1, 10 and the first test of 5): `research/shared_offsets.py`. Correlation of the per-cell standardized 86-year offset between hold-outs: 370-126 **-0.33 to -0.68** on all 15 indices, 126-585 -0.21 to -0.46 (GSL 0), 370-585 -0.37 to +0.26; control (cell list rolled) within +-0.07. Removing the mean offset of the other two hold-outs lowers the unweighted per-cell score: 0.19825 -> 0.18206, 0.06895 -> 0.04149, 0.22866 -> 0.21738. **Killed: the offsets are not shared; they are anti-correlated.** Hypothesis for the sign (not tested): each hold-out's truth is a third of the other hold-outs' pools, so the runs' own 86-year anomalies enter with opposite signs. That reading supports register row 10 (the excess offset is the internal variability of four runs).
  - *Sea-like cells as their own class* (idea 2): `research/sea_class.py`. Cells with detrended TXx sd below 0.6 K and mean TXx - TNn below 20 K are 5.8 % / 9.4 % / 2.9 % of the scored cells (kill line 10 %), and they score **higher** than the rest on TXx, TNn, SU, TR, WSDI, GSL with a smaller offset share. Killed.
  - *Two-band spread mapping* (idea 3 / top-5 no. 4): `research/two_band_spread.py` (lite daily fields, 1961-2100, four runs). Slope of log sd on level for the 7-day running mean against the remainder: tasmax -0.0153 against -0.0123 per K, tasmin -0.0193 against -0.0165; per-cell difference rms 0.021 with a standard error of 0.014, so about 0.015 per K real. At the build's template distance of 0.34 K that is 0.5 % of a standard deviation. Killed on size.
- **Parked with a row:** spatial-donor rain members (A29). Not followed: ozone-recovery predictor south of 45 S (second predictors failed three times; two regions), sharper seasonal response and interannual-band spread (second order at 0.34 K), sea freezing floor (variant of the banned 0 degC pin).
- The proposer's claim that a perfect version of this family reaches 0.110-0.115 rested on removable shared offsets; with the test above it has no support.

## 2026-12-11 10:04 IST: SSP5-8.5 check of the rain member count passes for v11kp; centring at K=72 closed

- **`climx-emu-v19c` (SSP5-8.5, stride 3), reference 0.21655:** `K_pr=200` **0.21639 (-0.00016)**, whole pool 0.21624 (-0.00031); `center_pr=0.5` 0.21654, its years-reversed control 0.21650. The open condition on v11kp (not below by more than 0.0005) is met: v11kp's step is +0.00046 / +0.00031 / -0.00016 on 370 / 126 / 585.
- **`climx-emu-v18b` (SSP1-2.6, rain whole pool):** K=128 0.04108 (from v16b), K=72 0.04088, K=72 with centring 0.75 0.04070, 1.0 0.04004. With `-v18a`: centring 0.75 at K=72 is +0.0002 / -0.0002, 1.0 is -0.0001 / -0.0008: **A23 closed, centring stays 0.5.** K=72 against K=128: +0.0005 / -0.0002.
- Waiting: `climx-emu-v20a/b/c` (time-constant rain centring and its longitude control), then `-v21a/b/c` (rain mapping at full strength with more members).

## 2026-12-11 09:15 IST: whole-pool rain build fails a file check; K=72 beats K=128 on SSP3-7.0; v14 on lite

- **`climx-emu-b12` -> `native_K128_v12kpall`** (rain from all 308 pool years, mean level distance 0.885 K, max 3.55 K). float32 SHA-256 def23525...7401, f64 copy e9cf6415...fbcf. Checks against v11kp: rows, order, finite, `check_submission` pass; temperature indices identical. **The land mean of R10mm (17.956) is below the range of the three truths (17.960-18.044): the range check fails.** R95p in the last period is 2.4 mm below v11kp (first period +0.24): the rain trend flattens. **Not a candidate.** Hypothesis, not shown yet: with `qdm=0.8` a far template is moved only 80 % of the way, so more distant members pull the late years back; lite `Kp=999 qdm=1.0` and `Kp=200 qdm=1.0` running (`cache/log_lcv_1211_r_*_q10.txt`).
- **`climx-emu-v18a` (SSP3-7.0, stride 3, rain from the whole pool in every variant):** K=128 0.18144 (late 0.05522); **K=72 0.18192 (late 0.05780)**; K=72 with centring 0.75 0.18213, 1.0 0.18182. Fewer temperature members score higher here (+0.0005, late window +0.0026); centring above 0.5 adds +0.0002 / -0.0001. `-v18b` (SSP1-2.6) running.
- **Build v14 (5daac81, Opus):** `center_pr_const`, `center_pr_ctl=2`; off byte-identical. Lite (370 / 126 / 585): `cpr=0.5 cprconst=1` 0.24464 / 0.06312 / 0.28227 (as `cpr=0.5`: 0.24467 / 0.06313 / 0.28222); **longitude-shift control 0.24398 / 0.06272 / 0.28188**; `cpr=1.0 cprconst=1` 0.24489 / 0.06278 / 0.28197. All differences are inside the lite noise of 0.001. On the small-store dry run the constant form keeps none of the gain (+0.00006 against +0.0039). Native hold-outs `climx-emu-v20a/b/c` (reference, constant form, its control) are pushed by a background job as sessions free.
- **09:35: lite, full-strength rain mapping:** `Kp=200 qdm=1.0` 0.24422 / 0.06332 / 0.28274; `Kp=999 qdm=1.0` 0.24475 / 0.06302 / 0.28252 (0.8: 0.24464 / 0.06346 / 0.28166 and 0.24487 / 0.06323 / 0.28106). SSP5-8.5 no longer loses at full strength -> A27, `climx-emu-v21a/b/c`.
- Running on Kaggle: `-v18b`, `-v19c` (585: `K_pr` 200 / whole pool, `center_pr` and its control).

## 2026-12-11 09:10 IST: blind review of `native_K128_v11kp` (skill `blind-review`): CLEAN WITH NOTES

- Evidence pack `cache/review_pack_v11kp.md` (CFG lines of b10 / b11, LOSO lines of v15a/b and v16a/b/c, gates A16 / A17, file checks, ledger rows 12 / 13, RULES N1 / N1b / N3); the reviewer (Sonnet, fresh) saw no HANDOFF, plans, reports or LESSONS. Report `cache/review_v11kp.md`.
- Findings: both gates met clause by clause; b11 differs from b10 only by `K_pr=200` and the name, and its embedded sources equal those of the v16a hold-out kernel; no rule broken. Five native variants on the rain axis. **The `K_pr` gains (+0.00046 / +0.00031) are at or below the 0.0005 noise**; adopted on sign agreement across both hold-outs and lite, not margin.
- Notes and answers:
  - **(1) The `K_pr` gains are at noise:** agreed; the ledger range 0.1046-0.1062 already covers zero effect.
  - **(2) SSP5-8.5 natively is open:** lite loses -0.0007 at 200. `climx-emu-v19c` is **not yet pushed** (`kernels status` at 09:10: not found); it follows `-v18b` (running). The upload question must state this.
  - **(3) 200 rain members against 128 temperature members:** allowed by the organizer, who said different K for temperature and precipitation generators is fine (forum 764116, `docs/COMMUNITY.md` item 19). Ledger row 13 already says "rain from 200 members".
  - **(4) The common-gate text was not in the pack:** it is in `RULES.md` / `PLAYBOOK.md`. Next pack includes it.
- Reviewer's estimate: choosing v10qdm instead gives up about 0.0003 at most, which one board draw cannot resolve.

## 2026-12-11 08:37 IST: CDD dry-all-year cells (divergence pass idea 1): none exist; closed

- Idea (`reports/Making Claude take the hard path.md`, trial run): cells whose truth CDD is 365 every year and 364 in 2100 would count only through 2100, like the temperature cells of A14; `sat_edit` covers only the five temperature indices.
- `research/saturated_cdd.py` on `cache/v16a` / `cache/v16b` (every 3rd land cell, 9,291 cells): **0 cells exactly saturated and 0 with a mean dip below 1 day** in either truth. Dry cells exist (364 / 397 cells with mean CDD above 200 days, 8,047 / 10,359 cell-years at 365), but every cell has wet years: the driest cell has a mean of 356.9 / 361.8 days and a minimum of 195 / 284. The prediction never reaches 365 in a cell mean (max 361.5 / 360.7). Gain of any flat rule: 0. **Closed.**

## 2026-12-11 08:25 IST: v13 options natively: none passes; lite pool tests; next notebooks pushed

- **Native stride 3, reference 0.18081 / 0.04082 (370 / 126), logs `cache/v17a`, `cache/v17b`:**
  - `center_pr=0.5` 0.18129 / 0.04079 (+0.00048 / -0.00003); **control (years reversed) 0.18127 / 0.04074 (+0.00046 / -0.00008)**. Size clause met, control clause not: A18 closed as written. The gain survives reversing the years, so it sits in the time-constant part of the correction, which that control keeps; see A26.
  - `center_sd=0.5` 0.18096 / 0.04087 (sum +0.0002, below the gate): A19 closed.
  - `qsmooth` 1 / 2 / 4: 0.18083 / 0.18082 / 0.18075 and 0.04082 each; `qmonth` 0.18079 / 0.04082: A20 closed.
- **Lite, rain from the whole pool (`Kp=999`, pool 226):** 0.24487 / 0.06323 / 0.28106 against 0.24400 / 0.06311 / 0.28236 (+0.0009 / +0.0001 / **-0.0013**). `Kp=200` was +0.0006 / +0.0004 / -0.0007. SSP5-8.5 loses with more rain members on lite; no native SSP5-8.5 run of `K_pr` exists yet -> `climx-emu-v19c`.
- **Lite, 1850 history with the whole pool:** 370 0.24357 (below the 1961 whole pool by 0.0013): A24 closed. The remaining runs of that job died with the session.
- The session ended overnight; the push loop died with it. **Pushed 08:24:** `climx-emu-b12` (build, `K_pr` = whole pool) and `climx-emu-v18a` (370, K=72 centring). To push when sessions free: `-v18b` (126), `-v19c` (585: reference, `K_pr` 200, whole pool, `center_pr` 0.5 and its control).

## 2026-12-10 17:08 IST: `native_K128_v11kp` built and checked (ledger row 13)

- `climx-emu-b11` complete (b10 sources + `K_pr=200`). `subs/native_K128_v11kp.parquet` SHA-256 bb999656c232790b08886f62dc359dc1b40a5b56d0119fd523c9eef456e513b3 (float32, 194 MB); upload copy `subs/native_K128_v11kp_f64.parquet` SHA-256 4f410f4dce0f68702353903d11a2ea3eb30bc4fc19f9ba53973fbdf1cc427531 (227 MB).
- **Checks against v10qdm:** 4,755,456 rows, columns and row_id in order, all finite, `common.check_submission` passed; ocean cells identical; **the nine temperature indices identical on every land cell** (9,438 GSL calendar cells in both); rain land means Rx5day 66.157 -> 66.096, CDD 58.879 -> 58.829, CWD 11.660 -> 11.662, R95p 255.80 -> 255.15, R10mm 17.995 -> 17.979, SDII 5.094 -> 5.090; all 15 land means inside the range of the three truths.
- Ledger row 13: predicted 0.1054 (0.1046-0.1062). Not uploaded; the user held the 12-11 slot.
- `climx-emu-v17b` (126, eight v13 variants) pushed 17:06; `-v17a` (370) running since 16:30.

## 2026-12-10 16:30 IST: build v13 (d5bf66b) on lite: nothing passes there; native hold-outs pushed

- **Code d5bf66b** (Opus agent, plan `plans/BUILD_v13_rain_centre.md`): cfg keys `center_pr`, `center_pr_ctl`, `center_sd`, `qsmooth`, `qmonth`; lite keys `cpr`, `cprctl`, `csd`, `qmonth`, `qbox`. Off = identical: lite 0.24400 / 0.06311 / 0.28236 with byte-identical prediction files; dry run on the small stores byte-identical before and after.
- **Lite (370 / 126 / 585), logs `cache/log_lcv_1210_v13_<tag>.txt`:** `cpr=0.5` 0.24467 / 0.06313 / 0.28222; `cpr=1.0` 0.24479 / 0.06276 / 0.28179; **control `cpr=0.5 cprctl=1` 0.24473 / 0.06315 / 0.28216 (gains as much as the real option: the control clause of the A18 gate fails on lite)**; `csd=0.5` 0.24396 / 0.06323 / 0.28253; `qmonth=1` 0.24399 / 0.06312 / 0.28283. Mean size of the rain correction 0.008, of the spread correction 0.006: both are small on lite cells.
- **Reading:** the year-specific pool state is not what moves rain on lite; whatever helps is constant in time. Lite cells do not carry grid-scale pool noise, so the gates are decided natively, as written.
- **Native hold-outs:** `climx-emu-v17a` (370) pushed 16:30, `-v17b` (126) follows when the b11 build frees a session. Eight variants each on the v9sat + qdm 0.8 base: reference, `center_pr=0.5`, the same with `center_pr_ctl`, `center_sd=0.5`, `qsmooth` 1 / 2 / 4, `qmonth`.
- `climx-emu-b11` (v10qdm + `K_pr=200`) was queued 15:30-16:29 and is running.

## 2026-12-10 15:30 IST: A17 passes (200 rain members), A21 closed, lite re-checks on the qdm base, user holds the 12-11 slot

- **A17 native (stride 3, v9sat + qdm 0.8 as reference 0.18081 / 0.04082):** `K_pr=200` 0.18127 / 0.04113; `K_pr=256` 0.18144 / 0.04108. Gate (neither below by more than 0.0002, sum +0.0003 or more) met by both; 200 taken. Logs `cache/v16a`, `cache/v16b`. `climx-emu-v16c` (585, v9sat against + qdm) still to read.
- **Build `climx-emu-b11` pushed 15:30** (copy of the b10 notebook, cfg + `K_pr=200`, name `native_K128_v11kp`; the embedded sources are those of b10, because `src/` is being edited by the v13 agent). Checks to do: temperature indices identical to v10qdm, then ledger row 13.
- **A21 (shared memory after the 2014 start) closed by `research/ic_memory.py`:** pattern correlation of residual indices between scenario pairs 0.25 / 0.22 in 2015, 0.07 / -0.01 in 2016, noise afterwards.
- **Lite re-checks on the qdm base (0.24400 / 0.06311 / 0.28236):** `histfrom=1850` 0.24422 / 0.06414 / 0.28234 (sum of two +0.0012, at the noise level; a native test needs stores from 1850); `quad=1` 370 0.24285 (-0.0012), others in `cache/log_lcv_1210_q_quad.txt`.
- **Plan `plans/BUILD_v13_rain_centre.md`** (A18 rain centring, A19 spread centring, A20 smoothed rain quantile slopes) given to an Opus agent 15:23.
- **15:53: `climx-emu-v16c` (SSP5-8.5, stride 3): v9sat 0.20971 -> + qdm 0.8 0.21655 (+0.0068; late window 0.04992 -> 0.06399).** The rain mapping gains on all three native hold-outs (+0.0013 / 0 / +0.0068). Quadratic response on lite: 0.24285 / 0.06206 / 0.27433, closed again.
- **User, 12-10 about 15:29: "Hold the slot"** for `native_K128_v10qdm_f64.parquet` on 12-11. Nothing uploaded.

## 12-10 14:52 IST: `native_K128_v10qdm` built and checked (ledger row 12); not uploaded

- **`climx-emu-b10` complete** (GPU; cfg = v9sat + `qdm=0.8`: `K=128, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5, sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8, batch=4, test=True`; src at 5f6ec47). `subs/native_K128_v10qdm.parquet` (float32, SHA-256 7a2145523a4bae3d675974352532698aceb6284fb28bcf6267db0d2fa5a6a066, 193,437,713 bytes); upload copy `subs/native_K128_v10qdm_f64.parquet` (float64, values equal, SHA-256 ec5c546881ea81ca5a43bf163024697f124e8233525690cdbabb878c37bfe4e0, 225,898,129 bytes).
- **Checks against v9sat:** 4,755,456 rows, columns and row_id in order, all finite, `common.check_submission` passed; all 15 land means inside the range of the three truths; **the nine temperature indices are identical to v9sat on every land cell** (same saturated cells: 9,438 for GSL), and all 15 indices are identical on the unscored ocean cells.
- **What the mapping did to rain on land** (mean difference to v9sat in 2015-44 / 2043-72 / 2071-2100, rms over cells of the 30-year mean in brackets): Rx5day -0.08 / +0.26 / +0.38 mm (0.17 / 0.54 / 0.79); R95p -0.6 / +2.1 / +3.1 mm (1.4 / 4.4 / 6.5); SDII -0.004 / +0.014 / +0.019; CDD +0.05 / -0.14 / -0.21 d; R10mm -0.02 / +0.02 / +0.03 d; CWD about 0. Early years get slightly less intense rain and late years more: the templates of an early target year are on average warmer than it, those of a late year cooler, and the mapping now removes that.
- Follow-ups on Kaggle at this time: `climx-emu-v16b` (SSP1-2.6, more rain members) running, `-v16a` (SSP3-7.0) queued since 14:04, `-v16c` (SSP5-8.5) not pushed yet (two GPU sessions).

## 12-10 14:03 IST: A16 rain quantile mapping PASSES the native gate: +0.00128 / +0.00001; build `climx-emu-b10` and follow-ups pushed

**Lite first** (v7 form, K=128; logs `cache/log_lcv_1210_{prc07,qdm08,qdm10,qdm05,qdm08kp200}.txt`), 370 / 126 / 585 against 0.24089 / 0.06305 / 0.26522:
| rain | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 |
|---|---|---|---|
| mean scaling `pr_clip=0.7` | 0.24188 | 0.06300 | 0.27736 |
| `qdm=0.5` | 0.24376 | 0.06310 | 0.27824 |
| `qdm=0.8` | 0.24400 | 0.06311 | 0.28236 |
| `qdm=1.0` | 0.24346 | 0.06309 | 0.28296 |
| `qdm=0.8`, rain from 200 members (`Kp=200`) | 0.24464 | 0.06346 | 0.28166 |

**Native** (`climx-emu-v15a` hold SSP3-7.0, `-v15b` hold SSP1-2.6; GPU, private, stride 3, v9sat settings; logs `cache/v15a`, `cache/v15b`):
| variant | SSP3-7.0 | late | SSP1-2.6 | late |
|---|---|---|---|---|
| v9sat (rain not mapped) | 0.17953 | 0.05192 | 0.04081 | 0.01160 |
| + `qdm=0.8` | **0.18081** | 0.05486 | **0.04082** | 0.01160 |
| + `qdm=0.5` | 0.18078 | 0.05471 | 0.04083 | 0.01160 |
| + `pr_clip=0.7` (mean scaling) | 0.17904 | 0.05154 | 0.04075 | 0.01154 |

- **Common gate: passed by the quantile mapping** (+0.00128 and +0.00001; sum +0.0013). On SSP3-7.0: R95p -0.000 -> +0.007, SDII -0.002 -> +0.002, CDD -0.009 -> -0.006, CWD -0.009 -> -0.007, R10mm -0.005 -> -0.002; the nine temperature indices are unchanged. The per-cell mean scaling loses natively (-0.0005), as on 12-06: it is the quantile form that survives the noise of the native grid.
- **What was wrong before.** QDM was closed on 12-07 from a lite run at K=64 (370 -0.0002) and A8 was parked on "failed on 126". At 64 members the templates are close in level and rain needs no mapping; at the 128 we build with, the far half of the templates carries the wrong rain climate. The closure was never re-checked at the member count of the files. Guard: a closed option is re-run when a setting it depends on (member count, pool) changes.
- **Size expected on the board:** the two adopted changes moved the board about as the SSP3-7.0 hold-out did, so about +0.001.
- **Pushed 14:03 IST:** `climx-emu-b10` (build: v9sat cfg + `qdm=0.8` -> `native_K128_v10qdm.parquet`, GPU, private); `climx-emu-v16a` (hold SSP3-7.0: reference sat + qdm 0.8; `K_pr` 200; `K_pr` 256). Then `-v16b` (hold SSP1-2.6, same variants) and `-v16c` (hold SSP5-8.5: v9sat, + qdm 0.8) when a GPU session is free.

## 12-10 12:30 IST: nothing left in the saturated cells; how the hold-outs track the board

- **Saturated cells still missed after the rule** (one-off on `cache/v14a`, `v14b`, variant gsl 1.0 / tr 0.5): of the truth's exactly saturated cells the prediction is exact in 2,899 of 2,899 (GSL), 200 of 201 (SU), 582 of 582 (TR), 1,663 of 1,663 (FD), 1,490 of 1,490 (ID) on SSP3-7.0, and all but 2 FD cells on SSP1-2.6. What is still on the table there: +0.00002 / +0.00001 of the total. Cells predicted exact whose truth is not (GSL 281 / 272, SU 180 / 145, TR 148 / 155, FD 83 / 125, ID 77 / 76) score about zero to +0.17 on average, i.e. they cost nothing. This vein is fully used.
- **Board against hold-outs, three points now:** pool centring: SSP3-7.0 +0.0012, SSP1-2.6 +0.0004, board +0.0008. Saturated cells: +0.0015, +0.0008, board +0.0014. The warmer path (v7lin) lost on all three. The board moves about as much as the SSP3-7.0 hold-out and about twice as much as SSP1-2.6. Use: an expected board gain is read from SSP3-7.0, with SSP1-2.6 as the guard against harm, as the common gate already does.
- **Re-read of closed rows under that reading:** nothing closed today or before has a native SSP3-7.0 gain above 0.0003 except the sulphur predictor (+0.0007), whose aerosol-interior test (SSP5-8.5) gave +0.0002 against a placebo's +0.0003 and whose SSP1-2.6 loss is 0.010. It stays closed.

## 12-10 12:27 IST: looser saturated-cell limits (A15) are flat: closed; v9sat stays

`climx-emu-v14a` (hold SSP3-7.0), `-v14b` (hold SSP1-2.6), GPU, private, stride 3, v7 settings + `sat`. Logs in `cache/v14a`, `cache/v14b`.

| limits | SSP3-7.0 | SSP1-2.6 | sum against the plan's limits |
|---|---|---|---|
| plan (gsl 0.5, tr 0.2) = v9sat | 0.17953 | 0.04081 | |
| gsl 1.0 | 0.17952 | 0.04079 | -0.00003 |
| gsl 2.0 | 0.17943 | 0.04073 | -0.00018 |
| gsl 1.0, tr 0.5 | 0.17947 | 0.04080 | -0.00007 |

- **Gate (sum +0.0003 or more): failed by all three.** With the halved limits of the morning (0.17952 / 0.04075) the rule is flat from half to twice the plan's limits and falls slowly beyond: the gain is taken by the cells closest to saturation, and the plan's limits are in the flat part. A15 closed.
- The reference variant reproduces 0.17953 / 0.04081 exactly.

## 12-10 12:06 IST: more searches in the form of the score (diagnostics on `cache/v13a`, `v13b`; nothing found beyond A14 / A15)

User, 12-10 after the 0.10406: "keep improving, find more ideas like this one." Three further diagnostics, all index-level and entering no file:
- **Shape of the predicted series** (`research/series_shape.py`): replacing each cell's prediction by its own linear fit, quadratic fit or 11-year running mean changes the total by -0.0042 / -0.0027, -0.0007 / -0.0002, and (running mean) -0.04 because it smears the 364-day year 2100. For the six rain indices every smoothing is worth +0.0001 to +0.0004 per index. The predictions carry no year-to-year noise that could be removed; a prediction without any change in time loses 0.19 / 0.06.
- **Thin entries** (`research/thin_entries.py`): region-index entries resting on at most 30 scored cells (FD and ID in warm regions, SU over Greenland, CSDI in two tropical regions). A protective flat zero for cells with a small predicted mean: +0.0003 on SSP3-7.0 (one cell, SU over Greenland, -0.31 -> -0.01), -0.0002 on SSP1-2.6 at the same limit; worse with larger limits. No common rule.
- **Worst cells per index** (one-off): after the rule, cells below -0.5 number 0-20 per index. The rain indices have no bad cells at all; their score is an even small negative in every cell (negative mass -0.009 to -0.016 per index), which is the sampling error of two 86-year means and nothing a rule can repair.
- **Why the saturated cells were special:** an event-free cell is scored only because the 364-day year 2100 gives it a variance, and then exactness is worth a full point. No other bound has that property (zero-bound cells without events are not scored at all), and no index other than the five day counts and GSL can sit at 365. The mirror cases were all checked today: low end, single regions, thin entries.

## 12-10 11:59 IST: SUBMISSION v9sat: public 0.10406 (v7 0.10262, +0.00144); new best

`subs/native_K128_v9sat_f64.parquet`, SHA-256 d17942d4e7e3261709af3d6fccf434438a398efd092f16f37ac26fb9d8432904 (verified before the upload), **ref 59638994**, uploaded 11:58 IST after the user's "Yes, upload v9sat" (asked "whats the predicted score" first: 0.1037, range 0.1030-0.1045). One upload; list before: last ref 59580591; list after: 59638994 COMPLETE. **Public 0.10406** (ledger row 11: 0.1037).
- v7 0.10262 -> +0.00144: the saturated-cell rule carries to SSP2-4.5 at the size of the SSP3-7.0 hold-out (+0.00152; SSP1-2.6 +0.00076). The prediction scaled from pool centring was 0.0003 low.
- Board points: v3 0.10185, v7lin 0.09508, v7 0.10262, v9sat 0.10406. On the 12-10 04:30 UTC table 0.10406 is equal to rank 57 (0.10406) of 397.
- Slots left: openings 12-11 .. 12-14, and 12-15 before 16:29 IST.
- Running: `climx-emu-v14a` / `-v14b` (A15, looser limits), pushed 11:41 IST.

## 12-10 11:41 IST: `native_K128_v9sat` built and checked (ledger row 11); not uploaded

- **`climx-emu-b9` complete** (GPU, cfg `K=128, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5, sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), batch=4, test=True`; src at 5f6ec47). `subs/native_K128_v9sat.parquet` (float32, SHA-256 339f4597fffca4c8a7f65eabdd35059829225da81a4af89834c03541e1484dd4, 189,136,388 bytes); upload copy `subs/native_K128_v9sat_f64.parquet` (float64, values equal, SHA-256 d17942d4e7e3261709af3d6fccf434438a398efd092f16f37ac26fb9d8432904, 222,066,671 bytes).
- **Checks:** 4,755,456 rows, columns and row_id in order, all finite, `common.check_submission` passed; all 15 land means inside the range of the three truths; the six rain indices and WSDI identical to v7 on land.
- **What the rule did on the 27,871 scored cells** (log: qualifying cells, in brackets those with a rate above zero in the member subsample): GSL 9,438 (602), SU 1,193 (769), TR 2,057 (517), FD 5,384 (516), ID 4,736 (349). Cells exactly saturated (365, and 364 in 2100), v7 -> v9sat: GSL 8,366 -> 9,438, SU 391 -> 1,193, TR 1,516 -> 2,057, FD 4,867 -> 5,384, ID 4,379 -> 4,736. Cells changed: GSL 1,072 (largest change in one cell and year 20.7 days), SU 805 (1.4), TR 541 (1.7), FD 517 (0.23), ID 499 (0.21); side effects through the order of the three temperatures: TNn 541 cells (at most 0.34 K), TXx 357 (0.09 K), CSDI 17 (0.16 day). Land means move by +0.015 to +0.038 day (GSL) and less than 0.003 elsewhere.
- **Unscored ocean cells** also follow the rule (2 of 8 members for the rates), so they differ from v7 in SU, TR, TNn, ID; they do not enter the score.
- Submissions list checked: last is ref 59580591 (v7).

## 12-10 11:06 IST: A14 (saturated cells) PASSES the native gate: +0.00152 / +0.00076; build `climx-emu-b9` pushed 11:06 IST

`climx-emu-v13a` (hold SSP3-7.0), `-v13b` (hold SSP1-2.6), GPU, private, K=128, every 3rd land cell, v7 settings, src at 5f6ec47. Logs in `cache/v13a`, `cache/v13b`.

| variant | SSP3-7.0 | late | SSP1-2.6 | late | GSL 370 / 126 |
|---|---|---|---|---|---|
| off (= v7) | 0.17801 | 0.05084 | 0.04005 | 0.01075 | 0.598 / 0.536 |
| limits of the plan (gsl 0.5, su 0.1, tr 0.2, fd 0.1, id 0.1) | **0.17953** | 0.05192 | **0.04081** | 0.01160 | 0.618 / 0.544 |
| all limits halved | 0.17952 | 0.05174 | 0.04075 | 0.01149 | 0.618 / 0.544 |

- **Common gate: passed** (+0.00152 and +0.00076, sum +0.0023; needed: neither below by more than 0.0005, sum +0.0005). The largest validated gain of the project (pool centring: +0.0012 / +0.0004). The reference lines reproduce 0.17801 / 0.04005 exactly.
- **Where it comes from:** GSL +0.020 / +0.008; SU +0.001, TR +0.001 / +0.002; every other index unchanged to three decimals (TNn too). More than the diagnostic's +0.0008 on SSP3-7.0, the same on SSP1-2.6.
- **Not sensitive to the limits:** halving all of them changes the totals by 0.00001 / 0.00006. The agent's worry about the loose GSL statistic did not bite.
- **Build for the test scenario:** `climx-emu-b9` pushed 11:06 IST (GPU, private): v7 settings + `sat` with the plan's limits -> `native_K128_v9sat.parquet`. One change against v7. To download, check as `native_K160_v7` (block 12-09 15:41) plus a count of edited cells, float64 copy, hashes, ledger row 11. **Upload only with the user's yes for that file.**
- **What the rule is, for the record and any write-up:** in cells that the emulator's own daily fields put on one side of a fixed threshold all but a fraction of a day per year, the rare days on the other side are moved 0.01 K across it in every realization. Daily fields, official index code, unweighted mean; no index map is read. Its reason is the per-cell bounded score.

## 12-10 10:32 IST: A14 built (commit 5f6ec47), stages 0 and 1 pass; hold-outs `climx-emu-v13a` / `-v13b` pushed 10:31 IST

Opus agent, plan `plans/BUILD_v12_saturated.md`; full report `cache/BUILD_v12_report.md`, logs `cache/log_v12_*.txt`.
- **Code:** cfg key `sat` = limits `gsl, su, tr, fd, id` (+ `stride`, default 4), in `src/core.py` (daily statistics, first pass, masks, edit inside `emulate_tm` just before the indices) and `src/pipeline.py` (`sat_setup` for every part: hold-outs, test builds, shards). The decision uses daily statistics only. Rates from every 4th member (32 of 128). Operators checked against the official code: GSL `tas < 278.15` in runs of 6 or more, SU `tasmax <= 298.15`, TR `tasmin <= 293.15`, FD `tasmin >= 273.15`, ID `tasmax >= 273.15`; edited days move 0.01 K to the allowed side; where the order of tasmin, tas, tasmax would break, only the breaking variable follows.
- **Stage 0 (off):** lite 0.24089 / 0.06305 / 0.26522, predictions byte-identical; small stores 0.22487, test SHA a2a02960... as on 12-09.
- **Stage 1 (on, small stores):** qualifying cells of 72 hold-out land cells: gsl 34 (1 with a rate above zero), su 5, tr 9, fd 9, id 9; order broken on 0 edited days; nothing changes outside qualifying cells; inside them the index equals the days of the year. Hold-out 0.22480 (off 0.22487; lite-grid cells, not a test of the idea). A separate run with every limit at 5 days, labelled mechanics only, exercised all five sides.
- **Plan errors found by the agent (accepted):** (1) the edits can move TNn (TR side) and, with loose limits, TXx and CSDI, so "only five indices change" was wrong. (2) **The GSL statistic is not the index dip:** one 6-day cold run after 1 July ends the season and can cost far more than 6 days of GSL; one small-store cell with a rate of 0.24 had a dip of 2.75 days. The limit 0.5 on the rate therefore admits cells beyond the 0.5 day of the diagnostic, where flat loses from about 2 days on. The limits stay as fixed in the plan; the halved-limits variant is in the same notebooks. (3) Cold days among 1-6 January are edited too, or the series is not flat.
- **Hold-outs:** `climx-emu-v13a` (SSP3-7.0), `-v13b` (SSP1-2.6), GPU, private, stride 3, v7 settings, variants off / limits of the plan / all limits halved. Gate: common gate against 0.17801 / 0.04005.

## 12-10 10:24 IST: headroom of any better emulator, measured (oracle templates; diagnostic)

User, 12-10: "focus in the path which other might not take since it is looking expensive but is totall right and can make us win". Before choosing such a path its ceiling was measured. `research/lite_cv.py ... cheat=1` (coded 12-08, never run before): templates are the K nearest years **of the held-out run itself** (never the same year), mapped as usual. The local response is then right by construction and only sampling noise is left; it also carries the run's own decadal state, so it overstates what any emulator can know. Lite, v7 form, `cache/log_lcv_1210_oracle.txt`:

| | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 |
|---|---|---|---|
| our emulator (K=128) | 0.24089 | 0.06305 | 0.26522 |
| oracle K=8 | 0.21846 | 0.04513 | 0.26773 |
| oracle K=16 | 0.23235 | 0.06194 | 0.28511 |
| oracle K=32 | 0.24477 | 0.07119 | 0.29094 |
| oracle K=64 | 0.24291 | 0.07546 | 0.28722 |

- **On SSP3-7.0, the hold-out that lies inside the pool in warming level, a perfect response gains 0.004** (per index the oracle and our emulator agree within 0.01: TXx 0.425 / 0.426, SU 0.516 / 0.506, TR 0.490 / 0.477, WSDI 0.591 / 0.587, GSL 0.694 / 0.690). The oracle pays for its small member count (rain indices 0.005 lower at K=32 than ours at 128); correcting for that and for our own 1/128 of sampling noise puts the absolute ceiling at about 0.250, i.e. **+0.01 or 4 % above us**. On the two edge hold-outs the oracle gains more (+0.012, +0.026) because they extrapolate (path error on SSP1-2.6, levels beyond the pool on SSP5-8.5); SSP2-4.5 is interior like SSP3-7.0.
- **Scaled to the board: a perfect emulator of this kind sits at about 0.107, at most 0.11.** That is the pack at 0.105-0.108 and ranks 2-3 (0.1105-0.1107, 53-62 uploads each). The top score 0.12458 is above what the expected index can give; it cannot be reached by a better emulator, however expensive.
- **Consequence for "expensive but right":** more historical years at full resolution (1850-1960), a heavier response model, a trained generator: all of them work on the 0.004 of response error or the 0.004 of sampling noise, and the first cannot be learned from three scenarios (A2, A13) while the second did not fall with more members (K=160, 223 flat). No expensive build is started on this evidence.

## 12-10 10:11 IST: A14 (saturated cells): the user says "Yes, build and test"

- **User, 12-10: "Yes, build and test"** on the saturated-cell rule, after being told it is allowed by the letter and score-shaped in purpose. Scope of the yes: build and hold-out test. An upload needs its own yes.
- Plan `plans/BUILD_v12_saturated.md` (commit f0fbb2d). An Opus agent builds it and runs stages 0 and 1 locally (started a few minutes before the user's answer, on the standing goal); it prepares `climx-emu-v13a` / `-v13b` (GPU hold-outs, variants off / limits of the plan / halved limits) and does not push them. The main session reviews and pushes.

## 12-10 10:09 IST: saturated cells with the region weights; per-region table; driver forms (diagnostics, nothing built)

- **`research/flat_bands.py`** (region-weighted as the official metric; cells whose predicted 86-year mean lies within tau of a bound are set to the flat bound). Change of the index score, SSP3-7.0 / SSP1-2.6:
  - GSL, high end: tau 0.1 +0.0027 / +0.0020; 0.2 +0.0054 / +0.0045; **0.5 +0.0095 / +0.0066**; 1 +0.0137 / +0.0067; 2 +0.0159 / +0.0074.
  - SU high: tau 0.1 +0.0005 / +0.0014. TR high: tau 0.2 +0.0010 / +0.0016. FD high: +0.0002 / +0.0003. ID high: +0.0003 / 0.
  - Low end (flat zero): no gain on both hold-outs for SU, TR, FD, ID, CSDI (CSDI loses from tau 0.05). SU low gains +0.007 on SSP3-7.0 only (one region, below).
  - **Total with GSL 0.5, SU 0.1, TR 0.2, FD and ID 0.1: about +0.0008 / +0.0006**, confirming the plain-mean estimate of the block below. A14 stays as written: not built, the user's decision.
- **`research/region_table.py`:** score per AR6 region and index. Reproduces the kernel totals (0.17817 / 0.03960). Regions without a scored cell for an index drop out of that index's mean, so single region entries carry 1/40 to 1/46 of an index. Worst entries: SU in region 0 -0.339 (SSP3-7.0; a handful of cells with one or two summer days in 86 years), FD in region 38 -0.127 and region 20 -0.079, TR in regions 40 / 42 -0.180 / -0.126 and WSDI in region 42 -0.171 (SSP1-2.6). Each is worth 0.0002-0.0005 of the total; they are different entries on the two hold-outs, so there is no common rule to take from them.
- **Driver forms** (`research/driver_forms.py`, re-run): the three forms with a good hold-out error (co2, ghg, all; historical weight 1 or 0.3) give the same SSP2-4.5 path within 0.02 K (2050: 288.62-288.66 K; 2100: 289.24-289.26 K). The linear forms are 0.1 K warmer and three times worse on the hold-outs. The path is not a free choice.

## 12-10 10:06 IST: saturated cells: the metric rewards the typical year, not the mean (diagnostic; A14 written, not built: compliance question for the user)

`research/saturated_cells.py` on the native hold-out arrays of `cache/v12a` (SSP3-7.0) and `cache/v12b` (SSP1-2.6), centring run, every 3rd land cell, plain mean over cells.

- **Size of the group.** A cell whose truth is 365 in 2015-2099 and 364 in 2100 is scored (variance just above the cut-off) and an exact prediction gives nNSE 1. For GSL these are 2,899 of 6,312 scored cells (46 %); FD 1,663, ID 1,490, TR 582, SU 201. We predict 96 % of them exactly (GSL mean nNSE 0.967 / 0.980).
- **Where we lose.** In cells that are almost saturated the emulator predicts a small mean dip (rare events of 4-7 days for GSL, 1-2 days for the others). Its mean is calibrated: predicted and true mean dip agree in every band (e.g. GSL 0.33 against 0.27 / 0.43 days per year). But a cell whose truth happens to have no event in 85 years has a variance of 1 day^2 in total, so a mean dip of 0.1 day already gives a strongly negative score, while a cell with events loses almost nothing if the dip is left out. The per-cell bounded score therefore prefers the flat series:

| GSL, predicted mean dip (days / yr) | cells 370 | ours | flat | cells 126 | ours | flat |
|---|---|---|---|---|---|---|
| 0.02-0.05 | 38 | 0.218 | 0.434 | 36 | 0.576 | 0.763 |
| 0.05-0.1 | 38 | 0.016 | 0.221 | 36 | 0.118 | 0.389 |
| 0.1-0.2 | 44 | -0.141 | 0.213 | 47 | -0.143 | 0.263 |
| 0.2-0.5 | 56 | -0.178 | 0.154 | 64 | -0.097 | 0.078 |
| 0.5-1 | 37 | -0.220 | 0.178 | 35 | -0.040 | -0.017 |
| 1-2 | 50 | -0.126 | 0.061 | 46 | -0.090 | 0.006 |
| 2-5 | 100 | -0.077 | -0.020 | 93 | -0.024 | -0.097 |

- **Worth:** flat below 0.5 day for GSL: +0.0084 / +0.0079 on the GSL score; flat below 0.1 day for SU, TR, FD, ID: +0.0011 / +0.0013, +0.0011 / +0.0011, +0.0011 / +0.0005, +0.0007 / +0.0002. Together about **+0.0008 / +0.0007 on the total** (370 / 126), the same sign in every band on both hold-outs, with a mechanism. Above those limits the flat series loses (SU, TR, FD, ID from 0.2 day on).
- **Why it is not built.** The gain needs every realization to have no event in those cells, i.e. daily temperatures edited so that the rare cold (or cool) run does not occur where the emulator itself says it occurs at a calibrated rate. That is a daily-field operation by the letter (corrections belong on daily fields), but its only purpose is the index and the score; it replaces the mean of the realizations by their typical value. `docs/COMMUNITY.md` 7.6 item 3 names "index-level post-processing disguised as daily-field operations" as the thing the organizers' check is meant to catch. Whether to use it is the user's decision; nothing is built before that. This block is a diagnostic on index maps and enters no file (N1b).

## 12-10 10:03 IST: fourth community sweep (Sonnet agent, `docs/COMMUNITY.md` section 8); what it means for us

- **Board 12-10 04:30 UTC:** rank 1 0.12458 (5 uploads, idle since 10-02), rank 2 0.11072, rank 3 0.11053, rank 6 0.10809, rank 10 0.10761. Ours 0.10262, **rank 81** of 397 (77 on 12-09). The top-6 line has not moved; 45 teams are at 0.105 or above.
- **One new ruling (766102, 12-09):** static geographic data (elevation, land-sea mask from ETOPO, GMTED or SRTM) is allowed with a download script; NorESM2-MM's own `orog` / `sftlf`, climatologies and reanalyses stay banned. No use for it here: our response is fitted per cell, and spatial smoothing of its parameters lost natively (12-06).
- **No method hint, no new notebook, no repository change.**
- **Teams near us gain 0.002-0.003 with one upload** (0.10295 -> 0.10572 on a 4th upload; 0.10168 -> 0.10406; 0.10189 -> 0.10399). Nothing we validated on hold-outs is worth a third of that. The one axis on which the board is known to be that sensitive is the warming path of SSP2-4.5 (our v7lin, about +0.085 K, cost 0.0075). The driver's leave-one-out error is 0.03-0.11 K, so path differences of a few hundredths of a kelvin between teams are enough to explain steps of this size [inference]. **This does not reopen the path:** moving it because of board scores is fitting to the board (N3), and the only training-justified variant (historical years at weight 0.3) moves the path by 0.007 K. Driver table re-run today: hold-out rmse 0.108 / 0.033 / 0.054 K (126 / 370 / 585); SSP2-4.5 path 288.19 (2030), 288.64 (2050), 289.05 (2075), 289.24 K (2100).
- **Standing of the search:** A1-A13 closed except A6 and A8. Four upload openings left after today's held slot.

## 12-10 10:00 IST: trained shared response model (A13), stage 0 fails: closed

Opus agent, plan `plans/BUILD_v11_trained.md`, code commit 198808c (`research/response_net.py`). Report `cache/BUILD_v11_report.md`, logs `cache/log_rnet_1210_*.txt` (main session read the inner-check lines of the main log; they agree with the report). Lite, seasonal means of tas / tasmax / tasmin, mean z2 over 30-year windows (noise alone gives about 1), hist from 1961.

| | SSP1-2.6 | SSP3-7.0 | SSP5-8.5 |
|---|---|---|---|
| baseline (per-cell linear in the warming level) | 5.451 | 2.698 | 5.414 |
| network, seed 0 (inner weight w, epochs) | 13.871 (0.250, 20) | 2.659 (0.067, 12) | 5.378 (0.058, 8) |
| network, seed 1 | 4.683 (w 0.737, 1 epoch) | 2.662 | 5.344 |
| control (a): warming level only, no aerosol input | 5.202 | 2.678 | 5.104 |
| control (b): aerosol maps of another scenario | 13.077 | 2.662 | 5.360 |

- **Gate (z2 down by 0.5 or more on two hold-outs): failed.** The network gains 0.04 on two hold-outs and on SSP1-2.6 it moves between +8.4 and -0.8 with the seed. The inner check sets w near zero: at full weight the correction makes the left-out scenario worse in every inner fold. Rotated aerosol maps do as well as the real ones, so the maps carry nothing the model can use across scenarios. The simplest control (sharing only, no extra input) is the best of the three and still gains at most 0.3.
- **Reading:** the regional response error of the hold-outs is not something a shared model learns from two scenarios and the historical run; with three training trajectories every extra input acts as a scenario label. A13 is closed. This was the form of a trained model with the best chance; a network that generates the weather has in addition the bias problem of the organizers' baselines (-0.48 / -0.45).
- Baseline with hist from 1850 reproduces the logged 4.57 / 2.87 / 4.92.

## 12-10 09:57 IST: the user holds the 12-10 slot

- **User, 12-10, on `subs/native_K160_v7_f64.parquet` for the 12-10 slot: "No, hold the slot".** Nothing is uploaded; the slot closes 05:30 IST on 12-11. Four openings remain (12-11 .. 12-14) plus 12-15 before 16:29 IST.

## 12-10 09:49 IST: template choice per latitude band (A7) fails its control on lite: closed; trained response model (A13) planned

Opus agent, plan `plans/BUILD_v10_bands.md`, code commit c6b11f8 (`research/lite_cv.py` only: `bands=N`, `bandw`, `bandmap`, `bandperm`; off = bit-identical). Full report `cache/BUILD_v10_report.md` (per-index table, band statistics). Main session read the result lines in `cache/log_lcv_1210_*.txt` itself; they agree with the report.

| setting (v7 lite form) | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 | d370 | d126 | sum | d585 |
|---|---|---|---|---|---|---|---|
| reference | 0.24089 | 0.06305 | 0.26522 | | | | |
| bands=1 (check, bit-identical) | 0.24089 | 0.06305 | 0.26522 | 0 | 0 | 0 | 0 |
| 2 bands, selection | 0.24106 | 0.06349 | 0.26528 | +0.00017 | +0.00044 | +0.00061 | +0.00006 |
| 2 bands, selection + mapping | 0.24137 | 0.06285 | 0.26507 | +0.00048 | -0.00020 | +0.00028 | -0.00015 |
| 4 bands, selection | 0.24098 | 0.06341 | 0.26517 | +0.00009 | +0.00036 | +0.00045 | -0.00005 |
| 4 bands, selection + mapping | 0.24129 | 0.06321 | 0.26496 | +0.00040 | +0.00016 | +0.00056 | -0.00026 |
| 6 bands, selection | 0.24083 | 0.06316 | 0.26523 | -0.00006 | +0.00011 | +0.00005 | +0.00001 |
| 6 bands, selection + mapping | 0.24090 | 0.06302 | 0.26453 | +0.00001 | -0.00003 | -0.00002 | -0.00069 |
| **control**: 2 bands, each with the other band's state | 0.24111 | 0.06328 | 0.26525 | +0.00022 | +0.00023 | +0.00045 | +0.00003 |

- **Gate (written before the runs): score part met by the named candidate (2 bands, selection: sum +0.00061), control part failed** (the control gains +0.00045 = 74 % of it; limit 50 %). A7 closed. Only 1-4 % of the picks change with two bands (up to 15 % in the southern polar band with six): a band's regional state (sd 0.05-0.25 K) is small beside the spread of levels among 128 nearest templates.
- **What this adds:** a reshuffle of a few per cent of the picks moves the lite sum by about +-0.0005 with no physical reason. Together with the placebo of 12-09 this fixes the resolution of the lite hold-outs: nothing below about 0.001 on the sum can be told from noise there.
- **Plan read differently by the agent (accepted):** the band is regressed on the global-mean tas of the run, not on the template level, because only then does one band reproduce the reference exactly.
- **Per-cell tail check on the native hold-outs** (one-off, arrays of `cache/v12a`, `v12b`): no tail of badly scored cells. Cells below -0.2 are 0-1.3 % per index (4 % for TR on SSP1-2.6) and flooring every cell below -0.05 at the noise floor would add 0.003 (370) / 0.009 (126). Median |86-year mean offset| / sd is 0.07-0.13 (370) and 0.10-0.15 (126) against about 0.09 expected from sampling alone. The loss is spread evenly; there is no group of cells to repair.
- **Next (user 12-09 "if we dont find anything lets train the full model ourself"; goal set 12-10):** `plans/BUILD_v11_trained.md`, IDEAS A13: one small network shared by all cells that corrects the per-cell linear response, weather stays real. Stage 0 is a lite diagnostic with an inner check and two controls; gate written in the plan before any run. Given to an Opus agent 09:49 IST.

## 12-10 08:38 IST: native centring strength (A11) is flat: closed; A12 not planned

`climx-emu-v12a` (hold SSP3-7.0) and `-v12b` (hold SSP1-2.6), GPU, private, K=128, every 3rd land cell, v7 settings, only `center` varied. Logs in `cache/v12a`, `cache/v12b`. Submissions list checked 08:37: last is ref 59580591.

| centring | SSP3-7.0 | late | SSP1-2.6 | late | sum against 0.5 |
|---|---|---|---|---|---|
| 0.5 (v7) | 0.17801 | 0.05084 | 0.04005 | 0.01075 | |
| 0.75 | 0.17824 | 0.05132 | 0.03992 | 0.01068 | +0.00010 |
| 1.0 | 0.17817 | 0.05168 | 0.03960 | 0.01042 | -0.00029 |

- **Gate (IDEAS A11, written 12-09 before the runs): each hold-out not below 0.5 by more than 0.0005, sum above by 0.0005 or more. Neither strength passes** (sums +0.0001 and -0.0003). The native grid gives the same answer as lite: centring strength above 0.5 does not matter. Per index nothing moves by more than 0.003; the rain indices are untouched, as expected.
- **What I had wrong.** I read the 0.014-0.018 cost of the per-cell 86-year mean offset as mostly the pool's own multi-year state. Removing all of that state (strength 1.0) gains nothing, so the offset that remains is not removable pool state in the temperature mean: it is the truth's own noise in its 86-year mean plus response error. A12 (the same centring for rain and for the daily spread) rested on that reading and on "strength matters natively"; by the condition written with it, **no plan is written for A12**.
- State: no candidate with a validated gain. On disk, unsubmitted: `native_K128_v8fs_f64` (row 9), `native_K160_v7_f64` (row 10).

## 12-09 15:41 IST: fallback file K=160 checked (ledger row 10); SSP1-2.6 sulphur native for the record; native centring test queued

- **`climx-emu-b8` complete** (GPU, cfg `K=160, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5, batch=4, test=True`; src at a13c872). Downloaded to `cache/b8`, copied to `subs/native_K160_v7.parquet` (float32, SHA-256 ddf7a203cd0127d1f4f81444fc2709511a59bcc70b7e13da3d64b54d56e460c4, 190,974,008 bytes); upload copy `subs/native_K160_v7_f64.parquet` (float64, values equal, SHA-256 b0b836f94b8ff47a207f6af99c13b9a2006b202119acc571d5ec7ca89d2b0528, 225,359,316 bytes).
- **Checks** (one-off script in the pattern of `research/check_v8.py`, land cells from the `cache/v10` shards): 4,755,456 rows, columns and row_id in order, all finite, `common.check_submission` passed; ocean cells identical to v7 on all 15 indices (K_ocean unchanged); GSL calendar cells on land 8,353 (v7 8,366); all 15 land means (every 3rd land cell) inside the range of the three truths. Difference to v7 on land, mean (rms over cells of the 30-year mean) in 2071-2100: TXx -0.006 K (0.046), TNn +0.004 K (0.061), SU -0.03 d (0.17), WSDI -0.25 d (0.69), Rx5day -0.07 mm (0.88), R95p -0.61 mm (3.67), CDD +0.10 d (0.85). A file as close to v7 as the member noise allows.
- **What the hold-outs say about it: nothing direct.** K=160 for temperature **and** rain was never run natively; the nearest native run is temperature 160 / rain 128 (SSP3-7.0 0.17797 vs 0.17801, SSP1-2.6 0.04023 vs 0.04005, block 12-08). On lite, more rain members cost on SSP3-7.0 (K=180: -0.0020, all in the rain indices). So the file is a draw around v7 with a small risk on rain, not a candidate with an expected gain.
- **`climx-emu-v11c` (record only):** native SSP1-2.6, stride 3, sulphur predictor weight 0.5 tau 2: 0.04005 -> **0.02963** (-0.01042; late 0.01075 -> -0.00127). Same size as on lite (-0.01105). A2 stays closed.
- **A11 (native centring 0.5 / 0.75 / 1.0):** `climx-emu-v12a` (hold SSP3-7.0) pushed 14:41 IST, `-v12b` (hold SSP1-2.6) pushed 15:36 IST; both QUEUED at 15:40. Gate in `IDEAS.md` A11, written before any number.
- Kaggle CLI: the venv's package still fails on a missing `six`; all calls here use `python -m kaggle` (system Python).

## 12-09 14:04 IST: end of session: nothing passed; the user holds the 12-10 slot; fallback build started

- **User, 12-09 about 13:15 IST, on `native_K128_v8fs_f64.parquet` for the 12-10 slot: "No, hold the slot".** Nothing is uploaded on 12-10; that slot is lost. Five remain (12-11 .. 12-15).
- **Build v9 (block below, agent's report merged unchanged; main session re-read the lite lines in the logs and the commit a13c872):** the half-year spread split loses or is flat, the two-dimensional template choice loses on SSP1-2.6 and on the mirror, and the sulphur regression does not beat a placebo (one of five random series gains as much on SSP5-8.5). With the native miss of 13:09 IST, **A2, A4h and A5 are closed.**
- **What the plan had wrong.** (1) It expected the two-dimensional choice to move late SSP2-4.5 members from SSP3-7.0 to SSP5-8.5; they move to SSP1-2.6 years that are 0.8 K cooler (share 0.33 -> 0.51 at scale 0.8), because SSP5-8.5 is hardly cleaner in log terms. (2) The half-year reading of the SU/TR loss was wrong: with the warm half switched off FD and ID fall too, so the season does not separate gain from loss. (3) A gain of 0.0003 on one hold-out is inside what a random smooth predictor produces (placebo sd 0.005 on SSP5-8.5): the sulphur gate's threshold was below the noise of its own test.
- **Fallback for 12-11 (plan step 5, a plain draw):** `climx-emu-b8` pushed 14:04 IST (GPU, private): v7 settings with K=160 -> `native_K160_v7.parquet`. Natively K=160 was flat on both hold-outs (12-08/09). Generated from `src/` at a13c872 (new options off; off is bit-identical on lite and on the small stores). Not downloaded or checked yet.
- **Still on Kaggle:** `climx-emu-v11c` (SSP1-2.6 with the sulphur predictor, for the record; queued), `climx-emu-v11s0..s4` (parts of `native_K128_v9so2`, a file that will not be used; they end by themselves, `-v11s5` and `-v11so` are not pushed).

## 12-09 14:02 IST: build v9 (plan `plans/BUILD_v9.md`): half-year spread strength, two-dimensional template choice, placebo, window scores — no variant passes

Code commit a13c872 (`src/core.py`, `src/driver.py`, `src/pipeline.py`, `research/lite_cv.py`, new `research/v9_scores.py`). Nothing uploaded, no Kaggle command, `kernels/` untouched. Times from `date`.

**Built (all off by default):**
- `sd_warm` / `sd_cold` (pipeline cfg; lite `sdw=`, `sdc=`): `Response.set_halfyear` multiplies the fitted log-spread change by a per-cell strength; warm half-year = the 6 consecutive months (circular) with the largest sum of the cell's own monthly mean tas at P0 (intercept of the monthly mean response), first start on ties; monthly strengths carried to days with `month_matrix`. All three temperatures, land and ocean, both sides when `asym`. Absent keys = old code path. Explicit 1/1 not run (may differ in the last float digit, as the plan allows).
- `so2_sel` (cfg; lite `so2sel=`): `nearest_picks(..., x2_pool, x2_tgt, x2_scale)`, distance sqrt(dg^2 + (scale x d ln SO2)^2); 0 = level only (exact old code). Second coordinate `driver.log_so2(key, tau)` = ln(box(ratio - 1, tau) + 1), ratio = global SO2 emission / 1850 (box started in equilibrium at 1850); no fitted parameter. Distance-weighted repeats (unused in v7) would use the 2-D distance. A diagnostic table (`pipeline.pick_table`) is printed per run when on.
- `pipeline.sulphur_series(route, ...)`: module-level source of the sulphur series of both routes (`reg` = `Driver.so2_fast`, `sel` = `log_so2`); behaviour unchanged; lite_cv substitutes it for the placebo.
- Placebo (lite `placebo=<seed>`): cumulated random walk whose increments are a trailing 30-yr mean of white noise; 1850-2014 shared (asserted), own continuation per scenario (126, 370, 585, 245); scaled per route to the real series' sd over the pool entries (printed factors).
- `research/v9_scores.py window tags=.. ref=v8off [holds=..]`: totals over all years, 2071-2100, 2015-2040 and the in-range years; reproduces the lite logs to 5 decimals for `v8off` (and `v9off`). In-range years: SSP3-7.0 and SSP1-2.6 all 86 years; **SSP5-8.5 2015-2083 (69 years)** (max template level 290.458 K, target 2100 291.272 K). `... picks` = the A5 diagnostic table (no emulation).

**Stage 0, small stores (recipe).** From the repo root, Git Bash:
```
S=<scratch dir>; mkdir -p "$TEMP/st_a" "$TEMP/st_b"
cp kernels/store_a/climx_store_a.py kernels/store_b/climx_store_b.py "$S/"     # generated by kernels/make.py from store_body.py
for p in a b; do CLIMX_IN="D:/kaggle/climate/data/lite/archive" CLIMX_OUT="$(cygpath -m $TEMP)/st_$p" CLIMX_SKIP_SHA=1 \
  .venv/Scripts/python.exe -P "$S/climx_store_$p.py"; done                      # ~1 min each
```
The lite NetCDF files (12x18) are found by `*<stem>.nc`; on a non-192x288 grid `land_mask` takes a fake mask (cell index % 3 != 0: 144 "land", 72 "ocean"); A = hist 1961-2014 + SSP1-2.6, B = SSP3-7.0 + SSP5-8.5; ocean every 4th year. Dry run: a scratch copy of `kernels/emu_body.py`'s steps importing `src/` directly (`dry.py OUTDIR '<json cfg>'`, `CLIMX_STORE_ROOTS="$T/st_a;$T/st_b"`, `external/ClimX` on the path for `rnNSE`). Config `K=12, K_ocean=4, spread, early=2, tlevel=5, amp=0.9, pr_clip=0, center=0.5, batch=6, cv_stride=2, holds=[ssp370], test`. **Unchanged code: hold-out SSP3-7.0 0.22487 (late 0.10904); test parquet SHA-256 a2a02960e32a2162c7ee51df97e4145af3598f8465491712e4dc26e42a0cf240** (86 x 15 x 216, 18,576 rows). Done 12:48-12:51 IST.

**A1 identity** (`log_lcv_1209c_v9off`): 0.24089 (0.08299) / 0.06305 (0.02329) / 0.26522 (0.07115); predictions byte-identical to `v8off` (cmp) for all three hold-outs. Pass.

**A5 diagnostic table** (`research/v9_scores.py picks`, K=128, lite pool hist 1961+, v7 template levels; shares hist/126/370/585, mean |dg| K, mean |d ln SO2|, distinct templates, share of members changed from scale 0):

| target | scale | period | hist | 126 | 370 | 585 | abs dg | abs dlnSO2 | distinct | changed |
|---|---|---|---|---|---|---|---|---|---|---|
| ssp126 | 0 | 2015-44 | 0.27 | 0.00 | 0.40 | 0.33 | 0.488 | 0.627 | 163 | 0.00 |
| ssp126 | 0 | 2045-72 | 0.08 | 0.00 | 0.51 | 0.41 | 0.509 | 1.664 | 136 | 0.00 |
| ssp126 | 0 | 2073-2100 | 0.09 | 0.00 | 0.50 | 0.41 | 0.507 | 2.246 | 137 | 0.00 |
| ssp126 | 0.2 | 2015-44 | 0.27 | 0.00 | 0.40 | 0.33 | 0.488 | 0.622 | 166 | 0.01 |
| ssp126 | 0.2 | 2045-72 | 0.07 | 0.00 | 0.51 | 0.42 | 0.509 | 1.656 | 135 | 0.01 |
| ssp126 | 0.2 | 2073-2100 | 0.08 | 0.00 | 0.51 | 0.42 | 0.508 | 2.232 | 134 | 0.01 |
| ssp126 | 0.4 | 2015-44 | 0.26 | 0.00 | 0.41 | 0.34 | 0.489 | 0.611 | 170 | 0.02 |
| ssp126 | 0.4 | 2045-72 | 0.05 | 0.00 | 0.51 | 0.43 | 0.512 | 1.639 | 133 | 0.02 |
| ssp126 | 0.4 | 2073-2100 | 0.05 | 0.00 | 0.51 | 0.44 | 0.513 | 2.205 | 130 | 0.04 |
| ssp126 | 0.8 | 2015-44 | 0.22 | 0.00 | 0.43 | 0.35 | 0.500 | 0.573 | 176 | 0.07 |
| ssp126 | 0.8 | 2045-72 | 0.00 | 0.00 | 0.50 | 0.50 | 0.569 | 1.544 | 141 | 0.13 |
| ssp126 | 0.8 | 2073-2100 | 0.00 | 0.00 | 0.49 | 0.51 | 0.610 | 2.082 | 130 | 0.17 |
| ssp370 | 0 | 2015-44 | 0.11 | 0.64 | 0.00 | 0.25 | 0.291 | 1.178 | 165 | 0.00 |
| ssp370 | 0 | 2045-72 | 0.00 | 0.61 | 0.00 | 0.39 | 0.545 | 1.083 | 154 | 0.00 |
| ssp370 | 0 | 2073-2100 | 0.00 | 0.48 | 0.00 | 0.52 | 1.153 | 0.984 | 142 | 0.00 |
| ssp370 | 0.2 | 2015-44 | 0.14 | 0.61 | 0.00 | 0.25 | 0.296 | 1.090 | 173 | 0.04 |
| ssp370 | 0.2 | 2045-72 | 0.00 | 0.61 | 0.00 | 0.39 | 0.545 | 1.082 | 154 | 0.00 |
| ssp370 | 0.2 | 2073-2100 | 0.00 | 0.48 | 0.00 | 0.52 | 1.153 | 0.971 | 142 | 0.01 |
| ssp370 | 0.4 | 2015-44 | 0.25 | 0.44 | 0.00 | 0.31 | 0.380 | 0.735 | 173 | 0.20 |
| ssp370 | 0.4 | 2045-72 | 0.01 | 0.55 | 0.00 | 0.44 | 0.590 | 0.885 | 157 | 0.10 |
| ssp370 | 0.4 | 2073-2100 | 0.00 | 0.46 | 0.00 | 0.54 | 1.161 | 0.879 | 143 | 0.06 |
| ssp370 | 0.8 | 2015-44 | 0.37 | 0.26 | 0.00 | 0.36 | 0.531 | 0.459 | 147 | 0.38 |
| ssp370 | 0.8 | 2045-72 | 0.11 | 0.37 | 0.00 | 0.52 | 0.741 | 0.582 | 165 | 0.29 |
| ssp370 | 0.8 | 2073-2100 | 0.00 | 0.38 | 0.00 | 0.62 | 1.230 | 0.570 | 143 | 0.25 |
| ssp585 | 0 | 2015-44 | 0.08 | 0.64 | 0.29 | 0.00 | 0.269 | 0.994 | 176 | 0.00 |
| ssp585 | 0 | 2045-72 | 0.00 | 0.55 | 0.45 | 0.00 | 0.690 | 0.885 | 158 | 0.00 |
| ssp585 | 0 | 2073-2100 | 0.00 | 0.50 | 0.50 | 0.00 | 1.795 | 0.895 | 128 | 0.00 |
| ssp585 | 0.2 | 2015-44 | 0.10 | 0.60 | 0.30 | 0.00 | 0.273 | 0.921 | 183 | 0.03 |
| ssp585 | 0.2 | 2045-72 | 0.00 | 0.55 | 0.45 | 0.00 | 0.690 | 0.885 | 158 | 0.00 |
| ssp585 | 0.2 | 2073-2100 | 0.00 | 0.50 | 0.50 | 0.00 | 1.795 | 0.895 | 128 | 0.00 |
| ssp585 | 0.4 | 2015-44 | 0.17 | 0.47 | 0.36 | 0.00 | 0.334 | 0.674 | 180 | 0.17 |
| ssp585 | 0.4 | 2045-72 | 0.00 | 0.52 | 0.48 | 0.00 | 0.704 | 0.811 | 160 | 0.05 |
| ssp585 | 0.4 | 2073-2100 | 0.00 | 0.51 | 0.49 | 0.00 | 1.796 | 0.884 | 130 | 0.01 |
| ssp585 | 0.8 | 2015-44 | 0.27 | 0.29 | 0.44 | 0.00 | 0.464 | 0.431 | 172 | 0.35 |
| ssp585 | 0.8 | 2045-72 | 0.01 | 0.44 | 0.55 | 0.00 | 0.770 | 0.629 | 160 | 0.20 |
| ssp585 | 0.8 | 2073-2100 | 0.00 | 0.51 | 0.49 | 0.00 | 1.810 | 0.810 | 145 | 0.07 |
| ssp245 | 0 | 2015-44 | 0.04 | 0.56 | 0.21 | 0.18 | 0.204 | 0.838 | 206 | 0.00 |
| ssp245 | 0 | 2045-72 | 0.00 | 0.48 | 0.28 | 0.25 | 0.334 | 0.926 | 162 | 0.00 |
| ssp245 | 0 | 2073-2100 | 0.00 | 0.33 | 0.36 | 0.31 | 0.500 | 1.057 | 148 | 0.00 |
| ssp245 | 0.2 | 2015-44 | 0.06 | 0.51 | 0.23 | 0.20 | 0.209 | 0.740 | 211 | 0.06 |
| ssp245 | 0.2 | 2045-72 | 0.00 | 0.49 | 0.26 | 0.25 | 0.335 | 0.907 | 161 | 0.02 |
| ssp245 | 0.2 | 2073-2100 | 0.00 | 0.36 | 0.34 | 0.29 | 0.501 | 1.022 | 145 | 0.03 |
| ssp245 | 0.4 | 2015-44 | 0.09 | 0.42 | 0.25 | 0.24 | 0.241 | 0.617 | 215 | 0.17 |
| ssp245 | 0.4 | 2045-72 | 0.00 | 0.52 | 0.23 | 0.25 | 0.341 | 0.868 | 161 | 0.07 |
| ssp245 | 0.4 | 2073-2100 | 0.00 | 0.43 | 0.28 | 0.29 | 0.510 | 0.939 | 141 | 0.10 |
| ssp245 | 0.8 | 2015-44 | 0.10 | 0.32 | 0.29 | 0.29 | 0.294 | 0.520 | 213 | 0.28 |
| ssp245 | 0.8 | 2045-72 | 0.00 | 0.56 | 0.13 | 0.31 | 0.401 | 0.792 | 173 | 0.19 |
| ssp245 | 0.8 | 2073-2100 | 0.00 | 0.51 | 0.17 | 0.32 | 0.578 | 0.834 | 141 | 0.22 |

Reading: scale 0.2 changes < 5 % of late members in every fit (max 3 %) -> **dropped**, not run. Scale 0.8 changes 22 % of SSP2-4.5's late members (< 80 %) and keeps its mean level difference at 0.58 K (< 1 K): inside the validated range. For SSP2-4.5 the late members move mainly from SSP3-7.0 (0.36 -> 0.17) to **SSP1-2.6** (0.33 -> 0.51), not to SSP5-8.5 (0.31 -> 0.32) as the plan expected. No scale empties a scenario that scale 0 uses, except hist in SSP1-2.6 / SSP3-7.0 mid-century. The SSP5-8.5 hold-out cannot move late (all late templates are > 1.8 K below its level).

**Lite lines** (v7 settings; total (late) [diff to reference 0.24089 / 0.06305 / 0.26522]; logs `cache/log_lcv_1209c_<tag>.txt`, 13:01-13:35 IST):

| tag | variant | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 |
|---|---|---|---|---|
| hy01 | warm 0, cold 1 | 0.23997 (0.08164) [-0.00092] | 0.06300 (0.02324) [-0.00005] | 0.26429 (0.06885) [-0.00094] |
| hy51 | warm 0.5, cold 1 | 0.24072 (0.08272) [-0.00017] | 0.06303 (0.02330) [-0.00002] | 0.26526 (0.07080) [+0.00004] |
| hy10 | warm 1, cold 0 (control) | 0.24059 (0.08201) [-0.00030] | 0.06307 (0.02324) [+0.00001] | 0.26376 (0.06830) [-0.00147] |
| sel04 | so2_sel 0.4 | 0.24093 (0.08263) [+0.00004] | 0.06258 (0.02272) [-0.00047] | 0.26516 (0.07102) [-0.00006] |
| sel08 | so2_sel 0.8 | 0.24108 (0.08203) [+0.00019] | 0.05839 (0.01629) [-0.00466] | 0.26456 (0.06971) [-0.00066] |

Per-index lines (370 / 126 / 585) are in the logs; the relevant temperature indices (SU / TR / FD / ID), reference 370: 0.506/0.477/0.336/0.281, 585: 0.575/0.529/0.369/0.333:
- hy01 370: 0.504/0.480/0.329/0.278; 585: 0.575/0.539/0.360/0.329 (TR gains on both, SU does not gain, FD and ID lose although their cold-half strength is unchanged; a possible reason, not tested: FD/ID days in the shoulder months of the warm half and the month-to-day blending).
- hy51 370: 0.505/0.479/0.334/0.280; 585: 0.577/0.536/0.365/0.331.
- hy10 370: 0.506/0.477/0.338/0.280; 585: 0.575/0.529/0.356/0.326 (TNn 0.263 on 370 vs 0.268).
- sel04 / sel08: changes spread thinly over all indices; sel08 on 126 loses everywhere (TR 0.102, WSDI 0.047).

**Window scores** (`research/v9_scores.py window`, `cache/log_v9_window.txt`; diffs to `v8off`; in-range = all years for 370 and 126, 2015-2083 for 585):

| tag | 370 all / 2071-2100 / 2015-2040 | 126 all / 2071-2100 / 2015-2040 | 585 all / 2071-2100 / 2015-2040 / in-range |
|---|---|---|---|
| hy01 | -0.00092 / -0.00134 / -0.00007 | -0.00005 / -0.00005 / -0.00006 | -0.00094 / -0.00229 / -0.00021 / -0.00123 |
| hy51 | -0.00017 / -0.00027 / -0.00001 | -0.00002 / +0.00001 / -0.00005 | +0.00004 / -0.00034 / -0.00010 / -0.00036 |
| hy10 | -0.00030 / -0.00097 / +0.00005 | +0.00001 / -0.00005 / +0.00003 | -0.00147 / -0.00285 / -0.00017 / -0.00058 |
| sel04 | +0.00004 / -0.00035 / +0.00169 | -0.00047 / -0.00057 / -0.00046 | -0.00006 / -0.00013 / -0.00040 / -0.00029 |
| sel08 | +0.00019 / -0.00095 / +0.00223 | -0.00466 / -0.00700 / -0.00239 | -0.00066 / -0.00143 / -0.00229 / -0.00129 |
| so2a | +0.00083 / +0.00130 / +0.00129 | -0.01106 / -0.00985 / -0.00489 | +0.00034 / +0.00042 / -0.00009 / +0.00011 |
| so2b | -0.00026 / +0.00065 / +0.00012 | -0.03609 / -0.04002 / -0.01540 | +0.00050 / +0.00117 / -0.00103 / -0.00031 |

**Placebo, regression route at weight 0.5** (`so2=0.5 placebo=1..5`, holds 585 and 370, `cache/log_lcv_1209c_pr05s<seed>.txt`, `cache/log_v9_window_placebo.txt`, 13:35-13:59 IST). Diffs to `v8off`:

| seed | 585 all | 585 in-range | 370 all |
|---|---|---|---|
| 1 | -0.00006 | -0.00113 | -0.00072 |
| 2 | +0.00035 | +0.00046 | -0.00016 |
| 3 | -0.00263 | -0.00143 | -0.00312 |
| 4 | -0.01166 | -0.01562 | -0.00334 |
| 5 | -0.00330 | -0.00172 | -0.00189 |
| mean (sd) | -0.00346 (0.00485) | -0.00389 (0.00661) | -0.00185 (0.00141) |
| real `so2a` | +0.00034 | +0.00011 | +0.00083 |

Placebo scale factors (real sd / placebo sd over the pool) 0.04-0.18 for the regression route. The placebo mostly loses (mean below zero, one seed -0.012) but seed 2 gains as much as the real series on SSP5-8.5.
**Selection-route placebo: not run** — no A5 scale passed its gate (the plan runs it only for passing scales).

**Gate verdicts (rules in `RULES.md`, as written):**
- A4h common gate (370 and 126 each >= -0.0005, sum >= +0.0005): hy01 fails (370 -0.00092; sum -0.00097); hy51 fails (sum -0.00019); hy10 fails (sum -0.00029). The control (1, 0) loses most on SSP5-8.5, as expected if the season matters, but no strength beats the reference. **A4h: fail.**
- A5 (common gate + SSP5-8.5 not below, whole and in-range): sel04 fails (sum -0.00043; 585 -0.00006 / in-range -0.00029); sel08 fails (126 -0.00466; 585 -0.00066 / -0.00129). **A5: fail.**
- Placebo rule for the sulphur regression `so2a` (gain on 585 above placebo mean + 2 sd and above every seed, whole and in-range): whole +0.00034 vs threshold +0.00624 and seed 2 +0.00035; in-range +0.00011 vs +0.00934 and seed 2 +0.00046. **so2a: fail** (indistinguishable from a random smooth series).

**Stage B, small stores after the edits** (14:00-14:02 IST): options off: hold-out 0.22487 and test parquet SHA-256 a2a02960... — **identical to stage 0**. `sd_warm=0, sd_cold=1`: hold-out 0.22474, test parquet finite, 18,576 rows, SHA-256 19fa561de9003d3d2cbce3b40828fba3626c418a11a8422db1598821d8a31946; 3 land shards + ocean joined with `src/join_shards.py`: **same SHA-256 19fa561d...** (max diff 0). `so2_sel=0.4`: hold-out 0.22709, test parquet finite, 18,576 rows, SHA-256 570843079f3f44339a31a3ed29f76a83d1a49a1cc1c14b30abcc958cdb5fa135 (with K=12 the 2-D choice changes 55-75 % of members; not comparable to K=128).

**Odd things:**
- Half-year assignment on lite (all 216 cells): poleward of about 20 deg the warm half starts in Apr-Jun (NH) / Oct-Dec (SH) as expected; at +-7.5 deg, where the seasonal range is 0.5-4.7 K, starts scatter over Jan-Jul (they follow the local wet/dry season). Not wrong by the definition, but the split is arbitrary there.
- A5 moves SSP2-4.5's late templates toward SSP1-2.6, not SSP5-8.5; on the SSP1-2.6 hold-out it costs the most (no clean-air years in that pool).
- A placebo seed (2) matches the real sulphur gain on SSP5-8.5; gains of 0.0003-0.0005 from a second predictor are inside the placebo's spread.

## 12-09 13:09 IST: sulphur predictor fails its native gate by 0.0001 (mirror hold-out +0.0002)

Native hold-outs, stride 3, GPU, v7 settings against v7 + `so2=0.5, so2_tau=2` (outputs in `cache/v11a`, `cache/v11b`):

| hold-out | notebook | v7 settings | + sulphur 0.5 | difference | late window |
|---|---|---|---|---|---|
| SSP5-8.5 (mirror) | `climx-emu-v11a` | 0.20858 | 0.20879 | **+0.00021** | 0.04876 -> 0.04923 |
| SSP3-7.0 | `climx-emu-v11b` | 0.17801 (as before) | 0.17875 | +0.00074 | 0.05084 -> 0.05218 |

Gate (`RULES.md`): SSP5-8.5 at least +0.0003 and SSP3-7.0 not below -0.0005. **SSP5-8.5 is +0.0002: not passed.** No index moves by more than 0.002 on the mirror. Weight 1.0 was not run natively (lite SSP1-2.6 loss -0.036). First native SSP5-8.5 number at v7 settings: 0.20858 (v3 settings had 0.20839). `climx-emu-v11c` (SSP1-2.6, for the record) pushed 13:08 IST. The build parts `climx-emu-v11s0..s4` were left running; `-v11s5` and `-v11so` are not pushed. **A2 is not a candidate for an upload under the declared exception.**

## 12-09 12:47 IST: four lite runs read; sulphur gate passed on the mirror hold-out; native runs and build of v9so2 started; plan v9 handed to the build agent

Submissions list checked 12:27 IST: last ref 59580591 (v7, 0.10262). Lite at v7 settings (`K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5`), all four logs complete at 12:45 IST. Total (late window 2071-2100), difference to the reference in brackets:

| run | log | SSP3-7.0 | SSP1-2.6 | SSP5-8.5 |
|---|---|---|---|---|
| reference | `log_lcv_1208h_off` | 0.24089 (0.08299) | 0.06305 (0.02329) | 0.26522 (0.07115) |
| path -0.05 K | `log_lcv_1209a_gm05` | 0.23889 (0.07909) [-0.0020] | 0.06478 (0.02551) [+0.0017] | 0.26229 (0.06693) [-0.0029] |
| path +0.05 K | `log_lcv_1209a_gp05` | 0.24063 (0.08468) [-0.0003] | 0.05839 (0.01824) [-0.0047] | 0.26620 (0.07329) [+0.0010] |
| sulphur 0.5 | `log_lcv_1209b_so2_05` | 0.24172 (0.08429) [+0.0008] | 0.05200 (0.01344) [**-0.0111**] | 0.26556 (0.07157) [+0.0003] |
| sulphur 1.0 | `log_lcv_1209b_so2_10` | 0.24063 (0.08364) [-0.0003] | 0.02697 (-0.01673) [**-0.0361**] | 0.26572 (0.07232) [+0.0005] |

- **Path offsets (for the record; the path is closed for uploads).** The three leave-one-out fits disagree in sign: SSP1-2.6 wants a cooler path (its fit runs warm), SSP5-8.5 a warmer one, SSP3-7.0 sits near its optimum. Curvature from the pair: (2 x ref - minus - plus) / 0.05^2 = 0.90 (370), 1.17 (126), 0.70 (585) per K^2 on lite, i.e. a 0.1 K error costs 0.002-0.003 in the lite score. Nothing about SSP2-4.5 follows from this.
- **Sulphur gate** (`RULES.md`, written 12:20 IST before these numbers: SSP5-8.5 at least +0.0003, SSP3-7.0 not below -0.0005, for weight 0.5 or 1.0; SSP1-2.6 reported). Weight 0.5: +0.00034 and +0.00083 -> **passes**. Weight 1.0: +0.00050 and -0.00026 -> passes. **Weight 0.5 is taken forward** (positive on both gate hold-outs, a third of the SSP1-2.6 loss). The SSP5-8.5 gain is at the threshold and the same number as on 12-08 (0.26556 / 0.26572): centring does not change it. SSP1-2.6 loses 0.011 at weight 0.5 (TXx 0.029 -> 0.005, TR 0.115 -> 0.073, WSDI 0.058 -> 0.029), as the declared exception expects for a fit without a clean-air year; it is the number the user must see before any upload of such a file.
- **Started on Kaggle 12:46 IST** (private, generated from `src/` at commit e356e15, before the build agent touched it): hold-outs stride 3, variants [v7 settings; v7 + `so2=0.5, so2_tau=2`]: `climx-emu-v11a` (SSP5-8.5, GPU, running), `climx-emu-v11b` (SSP3-7.0, GPU, running), `climx-emu-v11c` (SSP1-2.6; folder made, not pushed: two GPU sessions is the limit). Build `native_K128_v9so2` (v7 settings + `so2=0.5, so2_tau=2`), CPU parts `climx-emu-v11s0..s4` running; `-v11s5` and `-v11so` made, to be pushed when sessions free up.
- **Plan `plans/BUILD_v9.md`** (half-year strength of the spread response, template choice in level and log sulphur, placebo series, window scores) given to an Opus agent at 12:47 IST. Finding while writing it: the small local stores for dry runs (`$TEMP/st_a`, `st_b`) no longer exist; the agent rebuilds them and records the recipe.

## 12-09 12:22 IST: full review, third community sweep, independent review of the plan, lite checks; plan to the deadline

Nothing uploaded. Files: `plans/PLAN_final_week.md` (plan), `plans/REVIEW_final_week.md` (independent reviewer, Opus, read-only), `IDEAS.md` (backlog), `docs/PROBLEM.md` section 10 (assumption register), `RULES.md` (board table, rulings of 12-08, gates for the last week), `PLAYBOOK.md` section 13, `docs/COMMUNITY.md` section 7 (Sonnet sweep, read-only).

- **Leaderboard 12-09 11:58 IST** (384 teams): 0.12458, 0.11072, 0.11041, 0.10891, 0.10834, 0.10809 (top-6 line), then 0.1080-0.1063 for ranks 7-25. We are rank 77 with 0.10262; 76 teams above, 44 at 0.105+, 6 at 0.108+ (unchanged since 12-04). Teams with few uploads near the top: ElliotXie 5 (0.10752), Seong-Min Park 8, gilles colling 14, alexdum 15.
- **Sweep** (checked in the forum dump): the same 18 public notebooks, none run after 12-01; none produces 0.105 within the rules; the two best-scoring ones (`anything`, `rank-1`) are index-level blends that read other notebooks' parquet outputs. New organizer replies of 12-08: a fixed share of realizations from procedure A and the rest from B is one emulator (757704); a same-year share is allowed in any year, and the second selected upload is checked if the first fails (765349); elevation question unanswered (766102). The teams that asked these questions are at 0.1074-0.1077 with 23-30 uploads.
- **Corrections to our own record.** (1) F15's "at the ceiling, the rest is board fitting" was a judgement, not a finding. (2) F16's range for the board's path optimum was overstated: curvature from the native +-0.1 K runs is 0.358 (370) / 0.435 (126) per K^2; one board point cannot fix optimum and curvature together; the optimum is somewhere in 0..-0.12 K and may not be used (N3). (3) SSP2-4.5 is not inside the training scenarios in aerosols (`cache/annual.npz`, full-fit driver levels and the sulphur term of the forcing):

| year | SSP2-4.5 level K / sulphur | nearest-level year: SSP1-2.6 | SSP3-7.0 | SSP5-8.5 |
|---|---|---|---|---|
| 2030 | 288.19 / 7.1 | 2033: 6.5 | 2034: 16.1 | 2031: 11.3 |
| 2045 | 288.54 / 4.5 | 2068: 2.0 (0.10 K below) | 2046: 14.1 | 2042: 10.1 |
| 2060 | 288.83 / 3.2 | never reaches it (max 288.44) | 2056: 13.2 | 2050: 8.2 |
| 2080 | 289.11 / 2.6 | never | 2064: 12.4 | 2056: 7.8 |
| 2100 | 289.24 / 2.8 | never | 2068: 12.1 | 2059: 7.7 |

  From about 2045 every template at SSP2-4.5's level comes from a more polluted world. Mirror hold-out: SSP5-8.5 (cleaner than its SSP3-7.0 templates, sulphur range covered by training). SSP1-2.6 held out leaves no clean-air year in the fit.
- **Lite, driver with the historical years at weight 0.3** (`dwh=0.3`, new option in `research/lite_cv.py`; v7 settings K=128, hist from 1961, tlevel 5, early 2, amp 0.9, rain unchanged, centring 0.5; `cache/log_lcv_1209a_dwh03.txt`), 370 / 126 / 585, late window in brackets: **0.24071 (0.08436) / 0.06534 (0.02539) / 0.26527 (0.06939)** against the reference 0.24089 (0.08299) / 0.06305 (0.02329) / 0.26522 (0.07115). The gain is on SSP1-2.6 only, where the left-out fit runs warm; the full-fit SSP2-4.5 path moves -0.007 K on average (-0.017 K in 2050). A third value on the path axis: **closed, not uploaded.**
- **Lite, path offset -0.05 K** (`goff=-0.05`, `cache/log_lcv_1209a_gm05.txt`): 370 0.23889 (-0.0020), 126 0.06478 (+0.0017); SSP5-8.5 and the +0.05 K run (`..._gp05.txt`) were still running when this block was written. **Sulphur predictor at v7 settings** (`so2=0.5`, `so2=1.0`; `cache/log_lcv_1209b_so2_05.txt`, `..._so2_10.txt`): queued behind them; gate written in `RULES.md` at 12:20 IST before any number. The next session records all four.
- **Driver forms, SSP2-4.5 path** (`research/driver_variants.py`, rerun): 2050 / 2100 level: ours-like 288.64 / 289.25; linear 288.74 / 289.35; quadratic + historical weight 0.3: 288.62 / 289.26. Ours is at the cool end of every form we have.
- **Review of the plan** (9 objections, all answered in section 9 of the plan): path variant and score-built combination dropped; one gate for all with one declared exception; half-year split instead of per-variable; no block hold-outs (they leak); target lowered to 0.1027-0.1040 most likely.

## 12-09 11:45 IST: v8fs file built and checked (not uploaded)
- Parts `climx-emu-v10s0..s5`, `-v10so` complete; joined: `subs/native_K128_v8fs.parquet` (f0af5004…0418d475), `_f64` (66670a93…1c22821), 4,755,456 rows.
- `research/check_v8.py cache/v10 native_K128_v8fs subs/native_K128_v8fs.parquet`: columns, row ids, finite, `check_submission` pass; parquet land cells equal the shards; precipitation indices identical to v7's CPU shards (land 0..4); against v7's GPU file only R95p differs (5,599 cells, max 7.9 mm, land mean +0.0001: the known CPU/GPU threshold ties); GSL calendar cells 8,370 vs 8,366; all 15 land means inside the range of the three truths.
- v8fs - v7 on land (2015-44 / 2043-72 / 2071-2100): TXx -0.028 / -0.010 / +0.057 K; TNn +0.039 / +0.014 / -0.078 K; WSDI -0.25 / -0.16 / +0.65 d; SU -0.10 / -0.04 / +0.23 d. Small; cell rms up to 0.2 K late.
- Ledger row 9: predicted 0.1026 (0.1010-0.1040). No expected gain.

## 12-09 09:08 IST: submission 4, v7 -> public 0.10262

`subs/native_K128_v7_f64.parquet`, SHA-256 5243d297d22aff4396db1c1501a8b98964523644605bdfa2ac13a3c1d08a24e2 (verified before the upload), ref 59580591, after the user's "Upload v7". Two earlier attempts the same morning failed on the connection (a 10-minute timeout, then a connect timeout to api.kaggle.com) and did not register; the list was checked before each retry, one submission was made. **Public 0.10262** (ledger row 8: 0.1027). v3 0.10185 -> +0.00077: pool centring transfers to the board at the size of the hold-outs (+0.0012 / +0.0004). Best on the board is now v7. Board points: v3 0.10185, v7lin 0.09508, v7 0.10262; the linear path costs 0.0075 against the same emulator.

## 12-09 08:34 IST: overnight notebooks read; fast/slow variant neutral on the hold-outs; build of v8fs continues

- **Split member counts, native SSP1-2.6** (`climx-emu-v9b`, stride 3): K=128 0.04005; 180/96 0.03974; 180/128 0.04014; 128/96 0.03965; 160/128 0.04023. With SSP3-7.0 (0.17801 / 0.17814 / 0.17791 / 0.17824 / 0.17797) no variant gains 0.0005 on both: **closed, not adopted.**
- **Fast/slow variant** (plan `plans/BUILD_v8_fastslow.md`, agent's code commit 515f4ba, reviewed by the main session 12-09: the extra slope is a plain regression on the slow part made orthogonal to the level over the pool; it enters only the temperature mean shift under amp; with the option off the predictor rows are sliced to the old columns). Lite, hold 370 / 126 / 585 (`cache/log_lcv_1208h*.txt`): off 0.24089 / 0.06305 / 0.26522; weight 0.5: 0.24121 / 0.06305 / 0.26512; weight 1.0: 0.24111 / 0.06305 / 0.26407. SSP1-2.6 is unchanged to five digits (the split has no effect in that leave-one-out fit). Native hold-out SSP3-7.0 (`climx-emu-v10a`, stride 3): v7 settings 0.17801 (identical to the earlier run: the option off changes nothing), slow 1.0 **0.17796**. Neutral everywhere, as expected for a variant the hold-outs cannot judge.
- **Build `native_K128_v8fs`** (v7 settings + slow 1.0, CPU shards): `climx-emu-v10s0..s3` complete; `-v10s4`, `-v10s5`, `-v10so` pushed 12-09 08:35 IST. Join and stage-D checks pending. The agent was stopped at the user's pause on 12-08 before writing its report; stage B (local dry run) left no record, the native identity above stands in for it.

## 12-08 17:57 IST: two more budgets closed (pool size, near-saturated cells); what the top of the board may have

- **Effective pool size** (`research/pool_neff.py`, K nearest in warming level, 5-yr levels; SSP2-4.5 path approximated by 0.57 x SSP1-2.6 + 0.43 x SSP3-7.0): the 86-year mean of the SSP2-4.5 prediction rests on about 190 independent template years of 308 (257 distinct years used); hold-outs 139 / 164 / 158 of 223. Pool noise in a cell's mean is therefore 86/190 = 0.45 of the truth's own noise; using all 308 years would save 0.17/86 in R2, about 0.001 in nNSE per noise-limited index. Hist from 1850 changes nothing at K=128 (190.9). **A larger or better-used pool is not a lever.**
- **Near-saturated cells** (`research/nearsat.py`): cells whose truth is 365 in 70-99 % of the years are 1-6 % of the valid cells per index and score 0.00-0.16 with us; a perfect smooth predictor with the 2100 dip gets 0.02-0.21 there. No prize. Exact calendar cells (truth 365 every year, 364 in 2100) are 46 % of the valid GSL cells, 26 % FD, 24 % ID, 11 % TR, 4 % SU and score 0.95-1.00 with us. A prediction of "mode plus the 2100 dip" alone would score 0.44 (GSL), 0.24 (FD), 0.23 (ID) cell-mean: the calendar quirk is the largest single block of everybody's score.
- **Leader** (inference from `docs/COMMUNITY*.md`, nothing new read): KAIST CILAB's 0.12458 dates from 10-02 (5 submissions) and has not changed; the organizers' clarification that only the unweighted mean over realizations may be applied to indices is commit 21e6502 of 10-15. An entry of early October may contain index-level steps that are no longer allowed; nothing public says so. Ranks 2-9 have 37-91 submissions each. By our accounting a fair expected-value emulator ends near 0.103-0.105 (pool noise 0.001, calendar cells 0.0015, path at most 0.0025 if the truth sits 0.05-0.1 K below our path for decades); the step to 0.107-0.111 is the size of what many board comparisons of the warming path and its shape can find.

## 12-08 17:55 IST: hypothesis tests while the fast/slow build runs; the "regional response error" is multi-decadal internal variability; split member counts flat natively

**Split member counts, native hold-out SSP3-7.0** (`climx-emu-v9a`, stride 3, centring 0.5): K=128 0.17801; temperature 180 / rain 96 0.17814; 180 / 128 0.17791; 128 / 96 0.17824; 160 / 128 0.17797. All within +-0.0002: below the 0.0005 gate, **not adopted** (`-v9b` on SSP1-2.6 still queued; it cannot change the decision).

**Four hypotheses on the native hold-out arrays** (`research/hypo1.py`):
- Amplitude of the predicted change (pooled slope of truth on prediction): 370 temperature indices 1.01-1.16 (right size), rain 1.0-1.5 (we under-predict the rain change when the target is beyond the pool); 126 0.57-0.90 for temperature (the left-out path is 0.1 K too warm on a run that warms only 0.5 K).
- Share of the squared error by period (2015-44 / 2045-72 / 2073-2100) equals the share of the truth's variance for every index: no period is worse than the others.
- Edge years 2015, 2016, 2099, 2100: land-mean standardized error within +-0.25 except WSDI 2100 on 370 (-0.43) and CSDI 2016 on 126 (-0.51); nothing systematic in the 364-day year.
- Year-by-year land-mean error of the two hold-outs: correlation -0.2..+0.25, no index shows a common calendar-year signal.

**Polar and northern regions** (`research/hypo2.py`): in northern Europe (region 16) frost days in the truth rise 110.8 -> 116.7 on SSP1-2.6 while we predict 115.4 -> 109.0; on SSP3-7.0 the truth falls 120 -> 78 and we predict 115 -> 90. Arctic Russia (region 28) has 293.8 frost days in 2015-44 on SSP3-7.0 and 286.9 on SSP1-2.6, under nearly the same forcing.

**What it is** (`research/hypo3.py`, `research/hypo4.py`, lite annual-mean tas): the largest late errors sit in the land cells north of 60 N (+0.4..+0.8 K on 126, -0.5..-0.8 K on 370). Lagged, cumulative and fast/slow predictors do not remove them (126 late z2 6.7 -> 18-20 with a lag term; 370 4.1 -> 4.4). Residuals of the land mean north of 60 N from the full fit, 30-year means: hist blocks +0.30, -0.27, -0.21, +0.15, -0.07; **2015-44: SSP1-2.6 +0.30, SSP3-7.0 -0.20, SSP5-8.5 +0.11 K**, with an interannual sd of 0.49 K (white noise would give 0.09 K). The three runs differ by 0.5 K in the first 30 years under almost the same forcing and with different signs: this is multi-decadal internal variability of the high latitudes, not a forced response, and its phase is not shared through the 2014 state. 30-60 N land: hist blocks +-0.3, SSP runs mostly below 0.1. Tropics: below 0.1 everywhere.

Reading: most of the excess per-cell offset of the temperature indices (block of 16:25) is the truth's own multi-decadal variability at high latitudes, which no emulator can predict; the antisymmetric errors of the two hold-outs come from each run sitting in the other's training pool. The case for the fast/slow variant is weaker than when it was planned; it stays a board comparison with no expected gain, to be judged after the agent's lite numbers.

## 12-08 16:25 IST: search for a lever of 0.005: per-cell offsets are bias, not noise, but no predictor we can validate removes it

1. **Offsets by period** (`research/offset_windows.py`, native hold-out arrays): z2 = n x (window-mean pred - truth)^2 / interannual variance; sampling noise alone gives 1.3-1.5. Rain indices: 1.3-1.7 in 2015-44 and 2043-72, 1.5-2.8 in 2071-2100. Temperature indices: 1.4-3.0 / 1.8-5.2 / 2.2-6.1 (worst TR 5.2-6.1 and WSDI 3.6-3.9 on 126, FD 5.5 on 370 late). Excess over noise is worth about 0.01 nNSE per temperature index, 0.005-0.006 in total (estimate).
2. **The truth's noise is white** (`research/red_noise.py`): variance ratio of 5/10/20-year block means and lag-1 autocorrelation (+0.01..+0.06) are the same for temperature and rain indices. The excess is therefore our bias, not decadal variability of the truth.
3. **The warming path explains part on SSP1-2.6 only**: lite hold-outs with the true 21-yr GMST of the held-out run (`drv=oracle`, `cache/log_lcv_1208g.txt`): 370 0.24019 against 0.23993, 126 0.06614 against 0.05957 (same settings, hist from 1961): +0.0003 / +0.0066. On SSP1-2.6 the left-out fit of the path (0.09-0.13 K too warm after 2030) is a real part of the loss; that error is 0.00-0.03 K in the fit used for the submission, so it does not carry over.
4. **It is a regional error of the mean response** (`research/response_z.py`, lite, seasonal means of tas/tasmax/tasmin, 30-year windows, same z2): warming level alone 4.6 (126) / 2.9 (370) / 4.9 (585) on average, 6-9 late; with the true warming level still 3.5 / 3.0 / 4.4. That is about 0.15 K of regional error in a 30-year annual mean, invisible to the decadal monthly metric of `response_cv.py` but enough to shift count indices by 1-2 noise units.
5. **No second predictor reduces it**: quadratic 5.6 / 2.8 / 5.3; warming rate 6.9 / 2.6 / 6.3; fast/slow 4.6 / 2.8 / 5.6; local sulphur 4.6 / 3.3 / 4.8; hist from 1961, 1980 or none: equal or worse. Each hold-out removes a scenario at an edge of the forcing space (lowest, highest, most aerosol), so every extra predictor is extrapolated there.

Reading: the hold-outs contain about 0.005 of regional response error, but whether SSP2-4.5 (interior to the three training scenarios) has it cannot be measured, and nothing validated removes it. No build follows. Candidates for a board comparison only (rule N3, training-justified, not validated): fast/slow response (changes SSP2-4.5 local means by 0.10 K rms late, `fs_effect.py`).

## 12-08 16:05 IST: re-review of our own hold-out notebooks by region and index; ours against the public recipe's published hold-outs

`research/region_index.py` (arrays of `climx-emu-v6a/-v6b`, stride 3, official region weighting; reproduces 0.17882 / 0.03995):
- **Where the hold-out score comes from.** Per-index region means, 370 / 126: GSL 0.598 / 0.536, WSDI 0.465 / 0.018, TR 0.391 / 0.078, TXx 0.316 / 0.009, SU 0.309 / 0.030, FD 0.215 / 0.020, TNn 0.206 / -0.018, ID 0.204 / 0.024, CSDI 0.004 / -0.013, the six rain indices -0.009..+0.002 / -0.013..-0.015. On SSP1-2.6, GSL alone is 0.036 of the 0.040 total.
- **GSL is the calendar quirk**: it scores 0.96-1.00 in every tropical and subtropical region (truth is 365 days each year and 364 in 2100; we reproduce the 364-day 2100) and about 0.0-0.3 in the mid and high latitudes where it is a real climate signal. The same quirk gives FD/ID 0.6-0.67 in East Antarctica. Calendar cells (`tail_cells.py`): SU 201, TR 582, FD 1,663, ID 1,490, GSL 2,899 of 9,291, scoring 0.95-1.00.
- **Rain indices are slightly negative in every region** on both hold-outs (no region stands out), i.e. the sampling-noise floor; with each cell's 86-year mean set to the truth's they would reach about +0.00..+0.01. No region or index shows a repairable failure; the worst single entries are SU in region 0 (-0.26 on 370) and WSDI in region 42 (-0.14 on 126), each 1/690 of the score.
- Mean offset per cell ("unbias" gain) is spread evenly: +0.007 (GSL) to +0.027-0.038 (FD, TR, WSDI) per index, +0.016 / +0.019 in total.

Ours against arsen123's published native hold-outs (theirs all land cells, ours every 3rd): SSP1-2.6 **0.0400 vs 0.0360**, SSP3-7.0 0.1780 vs 0.1803, SSP5-8.5 0.2084 (0.2109 with precipitation scaling) vs 0.2165. Their recipe is ahead by 0.002 and 0.006-0.008 on the two high scenarios and behind by 0.004 on the low one; on the board ours is ahead (0.10185 vs 0.10015). The SSP5-8.5 gap fits the earlier finding that a rain signal exists there that needs extrapolation in warming (their quantile mapping of rain); for the interior SSP2-4.5 it did not pay on our tests (QDM failed on 126).

Reading: on the board roughly 0.04 of our 0.10 is the calendar quirk and most of the rest is six temperature indices; rain contributes about zero and cannot contribute much (oracle 0.02-0.05). Nothing in this review opens a route to 0.107+.

## 12-08 15:57 IST: native check of split member counts started (GPU hold-outs, stride 3)

After the full-data audit (block below: data clean, no new lever), the one open candidate from lite is tested natively: `climx-emu-v9a` (hold SSP3-7.0) and `-v9b` (hold SSP1-2.6), private, GPU, batch 8, every 3rd land cell. Variants, all with centring 0.5: K=128 (= v7 reference), temperature 180 / rain 96, 180 / 128, 128 / 96, 160 / 128. Lite gave +0.001 for 180/96. Adopt only if both hold-outs gain more than 0.0005. Results: pending.
Housekeeping: the redundant CPU re-build of v7 (`climx-emu-v8s0..s4` complete, `-v8s5`/`-v8so` never pushed; the waiting loop had failed on a missing `bc`) is dropped; the GPU-built `subs/native_K128_v7_f64.parquet` stays the candidate. Kaggle CLI note: the venv's kaggle package fails on a missing `six`; `python -m kaggle` (system Python) works.

## 12-08 15:56 IST: audit of the full-resolution release (plans/AUDIT_full.md; report `docs/DATA_AUDIT.md`)

Private CPU notebooks `climx-audit-t` (timing, 497 s), `-a` (hist1+hist2, sections E/F/G; 6,637 s), `-b` (ssp126+ssp370; 613 s), `-c` (ssp585; 308 s); code `research/audit_full.py`, `kernels/audit_body.py`, `kernels/make.py: audit()`, tables `research/audit_report.py`; JSON in `cache/audit/`, logs in `docs/audit/`. Every daily value of all 7 variables in all 5 model files was read; D, E, F sampled as stated in the report.
1. Data are clean: 0 non-finite, 0 fill, 0 stuck days, 0 negative pr, 0 tasmax<tasmin or tas outside [tasmin, tasmax]; only 2014 and 2100 have 364 days (31 Dec missing). No file holds SSP2-4.5 model output.
2. Lite = exact unweighted 16x16 block mean of the full field (rms 1.8e-5 K). Annual global-mean tas equals `cache/annual.npz` to 1e-13 K.
3. SSP runs start almost identical on 2015-01-01 (rms difference 1.3 % of its later level) and separate within 2-4 weeks (7-day ratio > 0.5 by day 13-15, > 0.9 by day 18-27). The hist->SSP join is ordinary weather.
4. Aerosols identical in all scenarios through Dec 2015; SO4_PR = SO2/39 and BC_N = 9 BC_AX exactly (three independent aerosol fields). SSP-era files all carry ssp126 global attributes.
5. R95p threshold (1961-90) never zero but < 1 mm/day on some day in 13,963 of 27,871 land cells; 39 cells have the tasmax p90 threshold at 273.15 K. East Antarctica = 5,652 cells (1/46 of the score).
Could matter: copying the shared first ~2-3 weeks of January 2015 from the training SSPs (few 1e-4 at most, testable on hold-outs); caution with any precipitation transform of the drizzle tail. No change to the submitted pipeline implied.

## 12-08 13:10 IST: data audit (user: "evaluate the data first ... fair approach, within the rules")

1. **`sample_submission.parquet` holds no information on the target**: every cell is constant in time (time-sd 0.003 K for TXx), global-mean TXx 294.2 K against our 298-299 K, Rx5day 10.9 mm against 92; it is the organizers' climatology baseline (indices of a mean annual cycle). Its last year also has 364 days.
2. **Competition files**: the seven lite NetCDF files and the sample submission, nothing else. Test forcing file = annual global greenhouse gases + monthly prescribed aerosol emission maps.
3. **Our SSP2-4.5 prediction (v7) against the SSP1-2.6 / SSP3-7.0 truths in 2015-34** (stride 3, units of each cell's interannual sd): heat indices sit +0.09 to +0.15 sd above the mean of the two scenarios, rain indices +0.02 to +0.06. The driver puts SSP2-4.5 +0.05 to +0.11 K above SSP3-7.0 in that period (less aerosol), so about half is expected; the same statistic in the hold-outs has either sign (+0.05 on 370, -0.03 to -0.07 on 126), i.e. it is at the noise level of two runs. No early-period bias to correct.
4. **Systematic bias in the hold-outs**: land-mean (pred - truth)/sd per period is within +-0.1 on every index; the rms over cells of the 86-year mean offset is 0.14-0.17 sd for rain and count indices (what two noisy means give) and 0.18-0.23 sd for TXx, TNn, WSDI, CSDI. The excess in the temperature extremes has opposite sign patterns in the two hold-outs (templates mapped up on 370, down on 126), so it is a one-sided-pool effect that largely cancels for SSP2-4.5, whose templates lie on both sides.
5. That last point suggests more temperature members for an interior target: lite K=180 gives 126 +0.0011 (temperature indices up) but 370 -0.0020 (all of it in the rain indices, which need near templates); K=223 is worse on both. Split member counts (`cache/log_lcv_1208f.txt`; reference K=128: 0.24089 / 0.06305): temperature 180 + rain 128: 0.24096 / 0.06386; temperature 160 + rain 128: 0.24102 / 0.06368. +0.0008 on 126, nothing on 370: flat, not adopted.

## 12-08 12:30 IST: the public recipe's SSP2-4.5 path, recomputed from its own driver code

arsen123 `v3/gm.py` (ridge on two response boxes 4 / 100 yr of [GHG forcing, SO2 emission], hist from 1850; re-implemented on our native annual series): its SSP2-4.5 level minus ours = -0.027 (2015-17), -0.025 (2018-30), +0.013 (2031-50), +0.052 (2051-70), +0.094 K (2071-2100). So it is not "+0.1 K everywhere": it is equal to ours until mid-century and warm only late (mean +0.04 K). With the board's sensitivity (v7lin: ~0.008 for +0.07..+0.10 K throughout) that path costs roughly 0.002-0.003, which puts that recipe's emulator at ~0.102-0.103 with our driver: **the same as ours; no better emulator is hidden in the public recipe.** Its LOSO residuals on SSP1-2.6 reach -0.23 K late (ours -0.09).
What lifts teams to 0.107-0.111 remains unexplained by anything public.

## 12-08 12:29 IST: submission 3, v7lin -> public 0.09508

`subs/native_K128_v7lin_f64.parquet`, SHA-256 6e6eaa729635c6a6aaf1b286a3593fb1f4045f0395ee873a683a225ed5c7ae62, ref 59531834, one upload after the user's "Upload v7lin". **Public 0.09508** (ledger row 7: 0.098, range 0.093-0.108). v3 = 0.10185; v7 (same file with our driver) is expected at ~0.1027, so the linear path (+0.07 to +0.10 K) costs ~0.007-0.008 on the board, the size the hold-outs gave for a 0.1 K error (0.003-0.009). With a quadratic loss of 0.5-0.9 per (0.1 K)^2 x 0.01 this puts the board's optimum within about -0.05..+0.02 K of our path: **the warming-path question is closed; our driver stays.**
Consequence: a public recipe with a linear driver that still scores 0.100 would have to be ~0.005 better than our emulator in its other parts, if its path really is ~0.1 K above ours. Next check: compute that recipe's SSP2-4.5 path from its own code and compare.

## 12-08 11:51 IST: is a cooler or a warmer SSP2-4.5 path justified from training? No

Driver residuals (truth - fit, K) by period 2018-30 / 2031-50 / 2051-70 / 2071-2100:

| run | LOSO fit | full fit (all three SSPs) |
|---|---|---|
| SSP1-2.6 | +0.116 -0.089 -0.130 -0.091 | +0.101 -0.030 -0.023 -0.005 |
| SSP3-7.0 | -0.020 -0.074 +0.010 -0.013 | -0.012 -0.065 +0.018 -0.009 |
| SSP5-8.5 | -0.010 +0.110 -0.042 +0.004 | -0.020 +0.100 -0.050 +0.002 |

The warm bias on SSP1-2.6 exists only when that run is left out; in the fit used for the submission the residuals after 2030 are 0.00-0.03 K apart from decadal swings of the runs themselves (e.g. +0.10 K in SSP5-8.5 2031-50). **No cooler offset is justified** (the suggestion of the block below is withdrawn). Linear driver: LOSO residual on SSP1-2.6 -0.15 / -0.29 / -0.38 K after 2030; for SSP2-4.5 it runs +0.07 to +0.10 K above ours. Hist weight 0.3: within 0.02 K of ours.

Lite hold-outs with the linear driver (`dquad=0`, centring 0.5, K=128; `cache/log_lcv_1208d.txt`): 370 0.23825, 126 0.03008, 585 0.25986 against ours 0.24089 / 0.06305 / 0.26522. **The linear path loses on all three hold-outs (-0.003 / -0.033 / -0.005).**

Reading: from training data our path is the best estimate and v7lin should score below v7 (expect ~0.095-0.099). The only way the board can prefer a warmer path is the truth's own decadal variability of GMST (runs deviate 0.05-0.10 K from their forced path for decades). Public-recipe teams with linear drivers reach 0.100-0.111, which is either that, or a better emulator than ours elsewhere. v7lin on the board separates the two.

## 12-08 11:36 IST: shared calendar-year anomaly of GMST (negative); sign of the driver's hold-out error

`research/common_year.py` (annual native series, LOSO driver): residual of the held-out SSP against the mean residual of the two training SSPs, 2018-2100: correlation -0.02 / -0.18 / -0.16 (annual), +0.40 / +0.15 / +0.10 (11-yr means); subtracting the common part makes the level error worse on 370 and 585 (0.047 -> 0.059, 0.065 -> 0.072) and barely better on 126 (0.117 -> 0.107). No usable calendar-year signal (solar cycle or other forcing common to the SSPs).
By-product: mean LOSO level error (truth - driver, 2018-2100): SSP1-2.6 **-0.065 K**, SSP3-7.0 -0.019 K, SSP5-8.5 +0.022 K. The driver runs warm for the low scenario and cool for the highest; for SSP2-4.5 the training evidence points, if anywhere, to a slightly cooler path than ours, the opposite direction of the linear driver (+0.1 K).

## 12-08 10:50 IST: search for new sources of score (all negative)

1. **Inputs of SSP2-4.5 carry no weather of the run.** The aerosol maps in the test forcing file are prescribed emissions ("Emissions of SO2 from ... in anthrosurf", molecules cm-2 s-1, monthly), not model burdens; greenhouse gases are annual global values. Nothing in the inputs tells which realization the truth is. (The file's daily time axis has 31,389 days = 86 x 365 - 1: the 364-day 2100 again.)
2. **Catastrophic cells are a small loss** (`research/tail_cells.py`, native hold-out arrays, stride 3): cells with nNSE < -0.2 cost 0.0015 (370) / 0.0020 (126) of the total. Calendar cells (truth saturated to 2099, one day less in 2100) score 0.95-1.00 (GSL 2,899 of 6,312 valid cells at 0.965); making the missed ones exact would add ~0.0015 and would need index-targeted tricks.
3. **A direct per-cell regression of the indices on the warming level is worse than the emulator** (`research/index_regress.py`, lite, diagnostic only): best variant (hist from 1961, quadratic) 0.2130 / 0.0443 on 370 / 126 against the emulator's 0.2409 / 0.0631. Temperature maxima/minima and precipitation indices come out equal; the regression fails on CSDI/WSDI and count indices. Only on SSP5-8.5 does it show a precipitation signal we miss (Rx5day +0.028, R95p +0.074, SDII +0.047 against our -0.02), which is extrapolation in warming and does not apply to SSP2-4.5.
4. Shared multi-decadal offsets: none (block above).

Reading: an expected-value emulator is at its ceiling here (about 0.103-0.105 on the board). Scores of 0.107-0.111 are a 0.1 K difference in the warming path away, which no hold-out can settle; the allowed tool is a comparison of training-justified variants on the board (rule N3: comparing yes, systematic fitting no).

## 12-08 10:37 IST: lite tests after the decomposition (K=128, hist from 1961, centring 0.5 as reference); builds

Lite, hold 370 / hold 126 (`cache/log_lcv_1208a/b/c.txt`), reference centring 0.5 = 0.24089 / 0.06305:

| variant | 370 | 126 | reading |
|---|---|---|---|
| centring 0.75 | 0.24125 | 0.06299 | flat |
| centring 1.0 | 0.24149 | 0.06277 | flat |
| centring 1.0 + quadratic response | 0.24016 | 0.06222 | worse |
| centring 0.75 + quadratic response | 0.24003 | 0.06220 | worse |
| hist pool from 1850 | 0.24085 | 0.06381 | +0.0008 on 126 only; native stores start in 1961, not worth a re-pack |
| precipitation from 220 members, unchanged | 0.23395 | 0.06190 | worse: far templates need the scaling |
| precipitation from 220 members, scaling on (pr_clip 0.7) | 0.24037 | 0.06156 | see numbers |

Hold SSP5-8.5 (interpolation in aerosols): reference 0.26522; sulphur predictor weight 0.5 / 1.0: 0.26556 / 0.26572. No gain worth the risk seen on 126 (-0.013).

Reading: on the hold-outs this emulator family is exhausted; every remaining option is worth <= 0.001. The choices hold-outs cannot settle are SSP2-4.5-specific (warming path first).

Builds: `climx-emu-b7` -> `subs/native_K128_v7lin(_f64).parquet` done and checked (ledger row 7). `climx-emu-b6` (v7 = v3 + centring, our driver) QUEUED on GPU since 08:40; fallback pushed 10:25 on CPU shards `climx-emu-v8s0..s4` (name `native_K128_v7`, 6 land shards; `-v8s5` and `-v8so` are pushed by a background loop when two shards finish). Join: `.venv/Scripts/python.exe -P src/join_shards.py cache/v8 native_K128_v7 subs`.

## 12-08 08:47 IST: GPU hold-outs of v6 ingredients (stride 3), score decomposition, shared low-frequency test

**GPU hold-outs** (`climx-emu-v6a` SSP3-7.0, `-v6b` SSP1-2.6, finished overnight; every 3rd land cell, K=128):

| variant | 370 | 126 |
|---|---|---|
| base (v3) | 0.17679 | 0.03964 |
| same-year share 60/31/16/8/4 % | 0.17651 | 0.03951 |
| wscale 1.5 | 0.17789 | 0.03964 |
| centring 0.5 | 0.17801 | 0.04005 |
| same-year + centring (= file v6) | 0.17781 | 0.03995 |
| same-year + wscale + centring | 0.17882 | 0.03995 |

Reading: **centring helps on both (+0.0012 / +0.0004); the same-year share beyond 2015-16 loses a little on both (-0.0003 / -0.0001)** at three times the cells of the CPU run. File v6 (same-year + centring) is therefore superseded by centring only: `climx-emu-b6` -> `native_K128_v7` (pushed 08:40). wscale changes nothing for SSP2-4.5 (same picks). `climx-emu-b7` -> `native_K128_v7lin` = v7 with the linear driver (`driver={"quad": False}`), for a pure comparison of the two warming paths.

**Where the hold-out score is lost** (`research/native_decomp.py`, plain mean over the 9,291 cells, not region-weighted): pred 0.196 / 0.068 (370 / 126); with each cell's 86-year mean set to the truth's ("unbias") 0.210 / 0.086; plus in-sample scale 0.222 / 0.095; smoothed-truth oracle 0.156 / 0.028 (we are above it through the calendar cells and FD/ID/GSL). The per-cell mean offset costs 0.014-0.018, the size of the gap to the top. For precipitation indices the loss is R^2 ~ 2/86 per cell, i.e. what sampling noise of two 86-year means gives (truth 1/86 unavoidable, our pool the rest); temperature indices on 126 lose ~4/86 (some systematic part: hold-outs extrapolate, the test interpolates).

**Shared multi-decadal offsets: none** (`research/shared_lowfreq.py`): correlation over cells of period-mean (truth - pred) between the two hold-outs is ~0 in 2015-34 and -0.3 to -0.4 after 2045. The negative sign is our own pool noise (each hold-out's templates contain the other's truth), so the pool's sampling noise is a large part of the offset; nothing is shared through the 2014 state beyond 2015-16. (The earlier `shared_memory.py` removed each run's 21-yr mean and could not see this.)

## 12-07 11:40-18:05 IST: build plan v7, sharded CPU build -> `subs/native_K128_v6.parquet` (not uploaded)

**Result.** `subs/native_K128_v6.parquet` SHA-256 3693f7de0381226403e20718e8480a0c8c24f45a6d31637d2f258a6708ea0dbd (float32, 189 MB); upload copy `subs/native_K128_v6_f64.parquet` SHA-256 9caad5c2088e82cd4a21f3d0ea3fb42ac2310205f2a61947573ea482d5ce2059 (float64, values equal). Settings: v3 + `same_frac=[0.6,0.31,0.16,0.08,0.04]` (template level) + `center=0.5` (= C1+C2+C3 for this target, see below). Joined 18:00 IST from 6 land shards (4,646 / 4,645 x5 cells; 9,027 / 9,994 / 9,481 / 10,908 / 10,654 / 7,174 s) + ocean (27,425 cells, 4,677 s), every grid cell exactly once, one cfg. Rebuild: `kernels/make.py emu("climx-emu-v7s<i>", dict(K=128, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, name="native_K128_v6", batch=12, holds=[], test=False, same_frac=[0.6,0.31,0.16,0.08,0.04], center=0.5, shard=dict(part="land", i=i, n=6)), gpu=False)` (+ `shard=dict(part="ocean")`), then `src/join_shards.py cache/v7 native_K128_v6 subs`.
Checks (`research/check_v7.py`): 4,755,456 rows, columns, row_id, finite, `common.check_submission` passed; every index's land mean (every 3rd land cell) between the SSP1-2.6 and SSP3-7.0 truths (e.g. WSDI 47.28 / v7 64.56 / 76.37, FD 170.18 / 167.95 / 166.41); GSL 365 through 2099 and 364 in 2100: 8,374 cells (v3 8,367). v7 - v3 on land, rms all / 2015-19 / 2020+ (max): TXx 0.086 / 0.277 / 0.055 K (3.1), TNn 0.128 / 0.404 / 0.086, WSDI 1.90 / 4.28 / 1.65, GSL 0.88 / 2.68 / 0.61, R95p 6.08 / 25.2 / 0.003, Rx5day 1.23 / 5.12 / 0.021, CDD/CWD/R10mm/SDII 0 after 2019: precipitation changes only in 2015-19 (same-year share; centring touches temperatures only), temperature indices everywhere (centring), largest in 2015-19, as expected. Ocean (unscored, 8 members) differs more (WSDI rms 8.6).

- Code (commit 90a8e63): `pipeline.build_part` / `shard_cells` (land cells in 6 contiguous ranges, np.array_split; statistics and fits on all cells as before, then the subset), `emu_body.py` CFG `shard` = {part: land, i, n} or {part: ocean} writes `shard_<name>_<tag>.npz` (float32 indices, flat grid index, cfg), optional `threads`; `src/join_shards.py` joins (every grid cell exactly once, one cfg) and writes the float32 parquet + float64 copy; `research/check_v7.py` (stage-4 checks).
- Stage 1, local stores (K=12, K_ocean=4, C1+C2+C3 on, 11:43 IST): unsharded build_test parquet and 3 land shards + ocean joined: **same SHA-256** (14d7843a...). Caveat: the local shards have 48 cells each, so BLAS block-size effects at full size are not covered by this test.
- Stage 2, timing (`climx-emu-v7s0`, shard 0 of 6 = 4,646 land cells, C1+C3, batch 12): Kaggle CPU = 4 cpus, torch 2 threads; statistics pass 577 s (all 27,871 cells, 308 pool years); first quarter of the 258 templates 1,123 s. `climx-emu-v7s1` with 4 threads: first quarter 1,299 s (slower; threads left at the default 2). Estimate ~2 h per shard of 6. **Kaggle limit: 5 concurrent CPU sessions** ("Maximum batch CPU session count of 5 reached" on the 6th push).
- Full-resolution CPU hold-outs (stride 9 = 3,097 land cells, K=128; `cache/v6cpu`, `cache/v6cpub`), total (late 2071-2100):
| variant | hold 370 | hold 126 | sum |
|---|---|---|---|
| base (v3 settings) | 0.177908 (0.05025) | 0.039150 (0.00932) | 0.217058 |
| C1+C3 (same-year 60/31/16/8/4 %, centre 0.5) | 0.179049 (0.05148) | 0.039479 (0.00994) | 0.218528 |
| C1+C2+C3 (+ wscale 1.5) | 0.180066 (0.05393) | 0.039479 (identical to C1+C3 to 17 digits) | 0.219545 |
  Plan rule: both qualify (neither below base); **C1+C2+C3 has the larger sum -> chosen** (16:10 IST). On SSP1-2.6 wscale 1.5 changes nothing at all (also on lite at K=128: 0.06255 both); not investigated.
- Shards: C1+C3 shards (`climx-emu-v7s0..s5`, `-v7so`, name `native_K128_v6`) were started speculatively before the decision; s0/s1/s2 done in 9,027 / 9,994 / 9,481 s (outputs `cache/v7/s0..s2`); s3-s5 and ocean left running as a complete fallback file. C1+C2+C3 shards `climx-emu-v7w0..w5`, `-v7wo` (name `native_K128_v6w`) built; only w0 pushed (16:12 IST), the rest withdrawn at 16:13 because:
- **wscale 1.5 does nothing for the SSP2-4.5 build.** With wcand=1 the counts are a largest-remainder rounding of exp(-|dg|/1.5) over exactly the K nearest templates, mean count 1; when the weights over those K differ by less than a factor ~2 (|dg| spread < ~1 K) every count rounds to 1, i.e. plain nearest-K. Checked with `core.nearest_picks` + `pipeline.members` on the real driver: the picks arrays (unsorted) of C1+C3 and C1+C2+C3 are identical for the test land pool (308 years, also with each hist year dropped in turn) and the ocean pool (80 years, K=8). The same explains hold 126 (identical to 17 digits) and lite K=128 hold 126; it acts only on hold 370, where the pool lacks templates near the target levels. So the C1+C3 shards already are the C1+C2+C3 file; w0 is kept running as an empirical check (w0 vs s0 must be bit-identical; also tests run-to-run determinism on Kaggle).

## 12-07 09:26-10:35 IST: build plan v6, stage A (lite) and B (local dry run)

Code (commit b617f28, all options off by default): `core.nearest_picks` (wscale/wcand distance-weighted repeats, exclude), `Response.centring` + `center=` in emulate/emulate_tm (pool centring on daily temperatures), `Response.apply(pw, pw_sd, corr)`, `Driver.so2_fast`, `pipeline.members` (shared by lite_cv and native runs: same_lvl, so2), lite_cv options samelvl/wscale/wcand/center/so2/so2tau. Later (uncommitted at this point): `qdm` precipitation quantile-delta mapping (`pr_quantiles`, `fit_quantiles`, `qdm_ratio`).
Off check: lite 0.24130 / 0.05947 (= reference, 5 decimals); local store dry run (K=12, stride 2) base 0.19345 and test parquet identical to the old code.

Lite, `histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0`, hold 370 / hold 126 (late = 2071-2100 unchanged unless noted):
| variant | K | 370 | 126 | verdict |
|---|---|---|---|---|
| reference | 64 | 0.24130 | 0.05947 | |
| C1 same-year 60/31/16/8/4%, template level | 64 | 0.24194 | 0.05964 | pass |
| C1 same, forced level (samelvl=fit) | 64 | 0.24177 | 0.05964 | below threshold |
| C1 same 60/31% (2015-16 only) | 64 | 0.24187 | 0.05971 | pass |
| C1 same 60/31%, samelvl=fit | 64 | 0.24173 | 0.05979 | below threshold |
| C2 wscale 0.5 | 64 | 0.24055 | 0.05939 | fail |
| C2 wscale 1.0 | 64 | 0.24152 | 0.05947 | fail (+0.0002) |
| C2 wscale 1.5 | 64 | 0.24162 | 0.05947 | fail (+0.0003) |
| reference | 128 | 0.23962 | 0.06255 | |
| C2 wscale 1.0 | 128 | 0.24259 | 0.06238 | fail (126 -0.0002) |
| C2 wscale 1.5 | 128 | 0.24140 | 0.06255 | pass at the native K (+0.0018 / 0) |
| C3 centre 0.5 | 64 | 0.24321 | 0.06066 | pass (+0.0019 / +0.0012) |
| C3 centre 0.75 | 64 | 0.24364 | 0.06052 | pass |
| C3 centre 1.0 | 64 | 0.24375 | 0.05996 | pass |
| C3 centre 0.5 | 128 | 0.24089 | 0.06305 | pass |
| C4 SO2 weight 0.5 | 64 | 0.24306 | 0.04660 | fail (126 -0.013) |
| C4 SO2 weight 1.0 | 64 | 0.24230 | 0.02214 | fail |
| C1 + C3 (0.5) | 64 | 0.24357 | 0.06085 | +0.0023 / +0.0014 (additive) |
| C1 + C2 1.5 + C3 0.5 | 128 | 0.24301 | 0.06346 | +0.0034 / +0.0009 |
Stage B (local stores, K=12, stride 2, hold 370): base 0.19345, C1 0.19410, C1 fit-level ok, C2 1.5 0.19345, C3 0.20274, SO2 0.19422, C1+C2+C3 0.20289; test build with C1+C2+C3 on: finite, 18576 rows. No errors.
| C5 precipitation QDM strength 0.8 (seasonal, 8 levels, eps 0.1) | 64 | 0.24113 | 0.05954 | fail |
| C1 + C3 + C5 | 64 | 0.24338 | 0.06094 | no gain over C1 + C3 |
Off check after the QDM code: 0.24130 / 0.05947 again (commit c910f2e).

**Stage C blocked (GPU queue).** `climx-emu-v6a` (hold 370, pushed 10:19) and `climx-emu-v6b` (hold 126, 10:33): variants base, C1, C2 1.5, C3 0.5, C1+C3, C1+C2+C3 (K=128, stride 3); both still QUEUED at 11:36 (v6a 77 min) after `climx-emu-b4` had sat 2 h queued (deleted by the main session). Probably the weekly GPU quota. `kernels/climx_emu_v6c` (hold 585) built, not pushed. CPU fallback `climx-emu-v6cpu` (hold 370) / `-v6cpub` (hold 126), stride 9, variants base, C1+C3, C1+C2+C3, started at once (CPU sessions are not queued) but run ~25 min per quarter of the templates, i.e. ~2 h per variant: results not before ~16:00; left running (LOSO lines appear in their logs per variant). Should have done: check the GPU queue (b4 queued since 08:36) before writing the plan's stage C; a CPU run needs far fewer cells (stride 27) or members to be useful within an hour.
CPU fallback, base variant (read 12:38 IST, stride 9, K=128): hold 370 **0.17791** (late 0.05025; took 6522 s), hold 126 **0.03915** (late 0.00932; 5731 s); close to the stride-3 GPU references 0.1768 / 0.0396. The C1+C3 and C1+C2+C3 lines follow in the same logs (~1.5 h each).
Recommended for the next file, on lite evidence only (no native confirmation yet): v3 settings + `same_frac=[0.6,0.31,0.16,0.08,0.04]` (template level) + `center=0.5`; `wscale=1.5` only if a native hold-out confirms it (passes at K=128 on lite, not at K=64). Not: SO2 predictor, QDM, forced-level same-year mapping.

### 12-07 09:20 IST: shared memory across scenarios (lite diagnostic)

`research/shared_memory.py`: correlation across land cells of per-cell index residuals (from each run's 21-yr running mean) between pairs of training SSPs. 2015: WSDI +0.64, SU +0.48, TR +0.47, R10mm +0.41, R95p +0.38, SDII +0.36, TNn +0.27, TXx +0.24; 2016-17: WSDI +0.46, SU +0.23, others < 0.2; 2018-20: ~0; 2021-25: TR +0.37, WSDI +0.30, SU +0.20 (edge of the running mean, not trusted); after 2026: ~0. Reading: only 2015 (and weakly 2016-17) is shared. With three same-year templates the best weight is about 0.6 and the gain about +0.001 in total: real but not the missing 0.02.

## 12-07 09:09 IST: submission 2, native v3 -> public 0.10185

`subs/native_K128_v3_f64.parquet`, SHA-256 741ef7a06fb4e26b814263ed5703b4925217714498508f9be2000e7d4ce5546e, ref 59472778, uploaded 09:09 IST after the user's "Yes, upload v3", one upload (the CLI took >10 min; the submissions list was checked instead of re-running). **Public 0.10185** (ledger row 5 predicted 0.103). Rebuild: `kernels/make.py emu("climx-emu-b3", dict(K=128, K_ocean=8, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, name="native_K128_v3", batch=4, holds=[], test=True))` on stores `climx-store-a/b` with `cache/annual.npz` (native series). `climx-emu-b4` (precipitation scaling on) still queued at 09:10.

## 12-05 06:45-07:35 IST runs, read 12-07 08:36 IST: driver sensitivity natively, third hold-out, v3

(The session stopped on 12-05 ~07:35 IST and resumed 12-07 08:36 IST. **The 12-05 and 12-06 UTC slots expired unused**; nothing was uploaded.)
- **v3** (`climx-emu-b3`): `subs/native_K128_v3.parquet` SHA-256 704819f27b49e1c8eaaff6611fe9428c8f65ba0b40944c7f2b91ae049d02c442; float64 copy `native_K128_v3_f64.parquet` 741ef7a06fb4e26b814263ed5703b4925217714498508f9be2000e7d4ce5546e. v2 settings, driver on native series. v3 - v2: TXx rms 0.02 K.
- **Driver sensitivity, stride 3, native-series driver** (`climx-emu-cv6a/b`):
| variant | hold 370 | hold 126 |
|---|---|---|
| base | 0.17679 | 0.03964 |
| level +0.1 K | 0.17369 | 0.03047 |
| level -0.1 K | 0.17273 | 0.04011 |
| trend x1.1 | 0.16997 | 0.03293 |
| trend x0.9 | 0.17022 | 0.04264 |
Reading: on 370 the driver is centred (every perturbation loses 0.003-0.007); on 126 the hold-out driver is known to run warm (GMST +0.135 K mid-century), so cooler variants gain there. No shrink of the trend is justified. A 0.1 K error costs 0.003-0.009.
- **Third hold-out SSP5-8.5, stride 3** (`climx-emu-cv7c`): base (v3 settings) **0.20839**; shift x1.0: 0.20469; precipitation scaling on: **0.21088**; no spread: 0.20503. Precipitation scaling over the three hold-outs: -0.0004 (370), +0.0001 (126), +0.0025 (585) -> back on for v4. Shift x0.9: +0.002 / +0.0003 / +0.004. Spread: +0.001 / +0.0003 / +0.003.
- `climx-emu-cv7a/b` (full-land hold-outs of v3) were not pushed.

## 12-05 06:10-06:45 IST: exact native series for the driver, larger official-code check, stalled kernels

- **`climx-annual` v2** (CPU, 54 min, grid assertion): annual global-mean tas and emission means from the full files (`cache/annual_native.npz`). Against the lite-based series: GMST differs by a constant +0.26 K (weighting) with sd 0.003-0.007 K and a drift of -0.02 K over 2015-2100 in SSP3-7.0/5-8.5; **the lite SO2 mean is not a faithful global mean**: native/lite = 1.01 in the historical years, 0.924 in 2015 of every SSP, then 0.97 (126), 1.006 (245), 0.98 (370), 0.95 (585) by 2100. Driver refitted on the native series: hold-out rmse 0.108 / 0.033 / 0.054 K (lite series: 0.113 / 0.034 / 0.058); SSP2-4.5 warming since 2015: +0.48 (2030), +0.93 (2050), +1.34 (2075), +1.53 (2100) against +0.46 / +0.94 / +1.35 / +1.52. **Adopted**: `cache/annual.npz` now holds the native F_ and G_ series (lite copy in `cache/annual_lite.npz`).
- **`climx-verify` v3** (600 land cells x 86 years, v2 settings, xclim 0.59.1): truth of SSP3-7.0 and members 0, 60, 127 of SSP2-4.5: **0 differences on all 15 indices**.
- **Adaptive smoothing, hold 370, stride 3** (`climx-emu-cv5`, base 0.17683): 0.17690 (spread, kappa 1), 0.17694 (spread+mean, kappa 1), 0.17705 (kappa 4), 0.17700 (9x9, kappa 2); with shift x1.0 instead of x0.9: 0.17515. So the x0.9 gain is not slope noise, and smoothing adds 0.0002: not adopted.
- **Stalls:** `climx-emu-cv3b`, `-cv4`, `-cv5` all stopped producing output in their **second** hold-out (after a 3.5x slowdown in cv5) and were deleted after 10-35 min of silence; cv1/cv2 (two hold-outs each, older pipeline with statistics on the cell subset) had been fine. Likely memory pressure on the GPU machines from full-land statistics held twice. Changes: statistics arrays preallocated, regression in blocks of cells (no float64 copy of the whole array), context freed after each hold-out, memory logged (`pipeline.mem`), **one hold-out per kernel**. Lost: the v1-like variant on SSP1-2.6 full land (v2 there: 0.03863).
- **Pushed 06:45:** `climx-emu-b3` (v2 settings, native-series driver -> `native_K128_v3.parquet`), `climx-emu-cv6b` (hold 126, stride 3: driver offset +-0.1 K and trend x1.1 / x0.9); `climx-emu-cv6a` (hold 370) waits for a slot.

## 12-05 05:30-06:10 IST: v2 on all land cells, adaptive smoothing, land-mean index

- **Full-land hold-outs, v2 settings** (`climx-emu-cv4`): **SSP3-7.0 0.17612, SSP1-2.6 0.03863** (v1-like settings on 370: 0.17403; on 126: running).
- **Significance-aware smoothing** (`climx-emu-cv5`, stride 3, hold 370; base = v2 settings 0.17683): log-spread slopes, 5x5, kappa 1: 0.17690. No gain on top of the x0.9 shrink; other variants running.
- **Land-mean tas as the warming index** (lite, `CLIMX_LEVEL=L`, K=64): 0.24000 / 0.05310 against 0.24004 / 0.05856 with the global mean. Rejected: its hold-out fit is relatively worse (0.198 / 0.052 / 0.092 K).
- `climx-emu-cv3b` hung at "templates 42/169" for 25 min and was deleted; its hold-126 values for shift x0.9 / x0.8 with template levels were lost (cv2b gave +0.0003 for x0.9 without them).
- Upload copy of v2 with float64 columns: `subs/native_K128_v2_f64.parquet`, SHA-256 743edeb4f7416952d28b55f2109fddf83d9f3e184d6a64a6c3a238091af90995 (values equal to the float32 file).

## 12-05 03:55-05:30 IST: smoothing and shrinkage natively, candidate v2, full-land hold-out

**Native variants with template levels (tlevel 5), hold 370, stride 3** (`climx-emu-cv3a` (deleted to free a GPU slot after 2 results), `climx-emu-cv3b`; base 0.17482, i.e. +0.0007 from the template levels):
| variant | 370 | note |
|---|---|---|
| shift x0.9 | **0.17661** | SU .307, FD .211 |
| shift x0.8 | 0.17555 | |
| smooth log-spread slopes (5x5 land cells + 1-2-1 over months) | 0.17504 | SU .308 (+.009), FD .199 (-.005), ID .198 (-.003) |
| smooth spread and mean slopes, 3x3 | 0.17424 | FD .193, ID .195 |
| smooth spread and mean slopes, 9x9 | 0.17305 | FD .190, ID .192 |
Reading: plain spatial smoothing trades SU for FD/ID (local structure of the cold-season response is real). The x0.9 shrink wins; its hold-126 value from cv2b (+0.0003). A significance-aware smoothing (`smooth.kappa`: keep the cell's slope where it differs from its neighbourhood by more than its standard error) is coded and queued (`climx-emu-cv5`).

**Lite, how many early years carry the shared anomaly** (tlevel 5, K=64): 0 years 0.23854 / 0.05474; 1: 0.23978 / 0.05743; **2: 0.24004 / 0.05856**; 3: 0.23965 / 0.05839; 5: 0.24002 / 0.05798. In v1 the emulated land TXx of 2016-19 was 0.2 K above both neighbouring truths. Adopted: 2 years.
Lite with the v2 settings, K=128: 0.23965 / 0.06200 (precipitation unchanged from the template costs R95p on lite at K=128: 0.021 vs 0.036; natively R95p is 0.000 either way and the other precipitation indices are slightly better without scaling).

**Candidate v2** (`climx-emu-b2`, 25 min): `subs/native_K128_v2.parquet`, SHA-256 864aebe6310ac23e20dc1e28509c51a42eeed2df4dd34c8f10cb3fb7e8397d76, 190 MB float32. Settings: K=128, tlevel 5, early 2, spread on, shift x0.9, precipitation unchanged, K_ocean 8, CWD operator fixed. Checks: format; land part = `cache/b2/test_land.npy`; grid order agrees with the lite-based file (cell correlation 0.96, south pole row cold); differences from v1 small and as intended (2017-19 cooler, late warming 3% smaller); 8,366 land cells with GSL 365 -> 364.
**Full-land hold-out for the v2 settings** (`climx-emu-cv4`, 27,871 cells): hold 370 **0.17612**; same pool with shift x1.0 and precipitation scaling: 0.17403. Hold 126: running.

**Mistake:** `climx-annual` v1 read the lite files (LESSONS M3); v2 with a grid assertion is running. Purpose: exact native global means for the driver.

## 12-05 02:33-03:55 IST: first native hold-outs, candidate v1, official-code check, native variants

**Native hold-outs** (`climx-emu-cv1`, GPU, every 3rd land cell = 9,291 cells, K=128, early anomaly, outputs `cache/cv1`): **SSP3-7.0 0.17413, SSP1-2.6 0.03867** (16 min for both). Public recipe (arsen123, 160 members, all cells): 0.1803 / 0.0360 -> LB 0.10015.
Per index, 370 / 126: TXx .310/.005, TNn .204/-.019, SU .295/.027, TR .381/.075, FD .203/.019, ID .200/.023, WSDI .459/.012, CSDI .000/-.013, GSL .597/.536, Rx5day -.009/-.012, CDD -.006/-.015, CWD -.008/-.013, R95p .000/-.016, R10mm -.006/-.017, SDII -.007/-.013.

**Candidate v1** (`climx-emu-b1`, 22 min on GPU): `subs/native_K128_v1.parquet`, SHA-256 eb4f5a61125d15904c372a3c5eaad9d772ec863606984380cb23f9ec2ecabe5e, 194 MB float32. Checks: format; land part = `cache/b1/test_land.npy`; every index lies between the SSP1-2.6 and SSP3-7.0 truths (e.g. WSDI 47 / 66 / 76, FD 170.2 / 167.7 / 166.4); 8,388 land cells with GSL 365 in 2015-2099 and 364 in 2100 (SU 397, TR 1,528, FD 4,857, ID 4,383). Built with the first engine version (CWD with >=); the official-code check on that version's members showed 0 differences, so the file stands. **Not uploaded: needs the user's yes** (ledger row 3).

**Official code vs fast engine at full resolution** (`climx-verify` v2, xclim 0.59.1 / xarray 2025.12 / numpy 2.1.3 on Kaggle; 150 land cells x 86 years): truth of SSP3-7.0 and two emulated SSP2-4.5 members: **0 differences on all 15 indices**. The check found the strict operator of CWD (LESSONS F11).

**Native variants, hold 370 / hold 126** (`climx-emu-cv2a/b`, stride 3; base 0.17412 / 0.03867):
| variant | 370 | 126 |
|---|---|---|
| K=64 | 0.17498 | (cv2a still running) |
| K=223 (all templates) | 0.17431 | |
| pr mapping off (pr_clip=0) | 0.17448 | |
| pr from all templates, unmodified | 0.17096 | 0.03839 |
| asymmetric spread (cold/warm side separately) | 0.17435 | 0.03869 |
| no spread scaling | 0.17294 (SU .314, TR .388, FD .182, ID .185) | 0.03834 |
| shift x0.9 (amp) | **0.17634** | **0.03902** |
Reading: the member count does not matter natively between 64 and 223; the spread response helps the cold-side indices and hurts SU/TR; shrinking the shift helps, so the per-cell slopes are noisy -> test spatial/seasonal smoothing of the fitted slopes (`climx-emu-cv3a/b`).

**Lite, template warming level** (`Driver.template_level`: fit + early anomaly + 5-yr running mean of the run's own residual; K=64, base 0.23901 / 0.05654): 0.24002 / 0.05798; windows 7: 0.23941 / 0.05806; (first version that double-counted the early anomaly: 0.23975 / 0.06016, window 1: 0.23710 / 0.05950, 3: 0.23840 / 0.05904, 11: 0.23936 / 0.05821). Adopted with window 5. On top (lite): amp 0.9 +0.0002 / +0.0002, amp 0.8 -0.0003 / +0.0002, seasonal smoothing of slopes 0 / 0 (lite cells are already averages).

**Other diagnostics:** `research/native_cells.py`, `research/calendar_cells.py`, `research/native_resid.py` on `cache/cv1`: true calendar cells score 0.96-1.00 already (no clamp needed); bias cost 0.019-0.020, trend cost 0.010-0.012 (about half of each is the truth's own sampling noise); no shared calendar-year signal in GMST residuals after 2019 (pairwise correlations -0.25 to +0.04).

## 12-05 01:40-02:33 IST: lite diagnostics with the array core; stores complete; native kernels started

All lite, leave one scenario out, official metric (my scorer = official to 6 decimals), fast indices, 2100 with 364 days. `research/lite_cv.py`, logs `cache/log_lcv_*.txt`.

| test | hold 370 | hold 126 | reading |
|---|---|---|---|
| K=32 / 64 / 128 / all(334), first driver form | 0.2319 / 0.2374 / 0.2395 / 0.2352 | 0.0408 / 0.0496 / 0.0539 / n.r. | members help up to ~128; with all templates the temperature indices still rise but the precipitation ones fall (crude rain mapping) |
| perfect analogs (templates = the held-out run's own neighbouring years), K=32 | 0.2417 | 0.0682 | upper bound incl. leaked decadal variability: we are within 0.01 (370) / 0.027 (126) |
| true smoothed GMST as driver, K=32 | 0.2342 (+0.002) | 0.0546 (+0.014) | driver error matters most when the forced signal is small |
| driver +0.1 K everywhere, K=32 | 0.2292 (-0.003) | 0.0226 (-0.018) | same |
| driver trend x1.1, K=32 | 0.2261 (-0.006) | 0.0257 (-0.015) | same |
| driver form 'ghg' (c2 on all GHG forcing), K=32 | 0.2332 | 0.0452 | adopted (LOSO GMST rmse 0.113 / 0.034 / 0.058; `research/driver_forms.py`); SSP2-4.5 path equal to the 'co2' form within 0.02 K; the linear form is 0.1 K higher and clearly worse on all hold-outs |
| same-year SSP templates: 2015 only / 2015+half 2016 / 3 years / 5 years, K=32 | +0.0012 / +0.0014 / -0.0016 / -0.0064 | +0.0007 / +0.0008 / -0.0037 / -0.0084 | only two same-year templates exist in a hold-out, more than 2015-16 costs noise |
| **shared early anomaly added to the warming level of 2015-19 (target and SSP templates), K=32** | **0.2357 (+0.0025)** | **0.0471 (+0.0020)** | adopted (`Driver.level`); same-year templates on top: no gain |
| K=128, adopted settings, hist pool from 1961 (as on the native stores) | **0.2402** | **0.0612** | the lite reference for the native run |

Other diagnostics: `research/response_cv.py` (monthly means, held-out decadal errors): a local SO2/BC predictor, a quadratic term and separate fast/slow warming components do **not** beat the warming level alone (0.22 K vs 0.22-0.24 K on 370; 0.29 vs 0.29-0.31 on 126; errors are at the noise level of decadal means). `research/fs_effect.py`: fast/slow would change SSP2-4.5 local means by 0.10 K rms in 2071-2100 (max 0.5 K); not adopted, kept as a candidate for the second final. `research/driver_boot.py`: block bootstrap sd of the SSP2-4.5 path 0.02 K (0.04 K in 2100). `research/residual_diag.py` on K=128: removing each cell's mean error would add 0.015 (370) / 0.022 (126), the trend error 0.010; about 0.006-0.01 of each is the truth's own sampling noise.

**Stores:** `climx-store-a` done 02:14 (39 min), `climx-store-b` done 02:31 (61 min). SHA-256 of all four source files equal to the Hugging Face LFS ids, so the public Kaggle mirror is the organizers' data. Land arrays 1.02 GB (hist 1961-2014) and 1.63 GB (each SSP) per variable; 27,871 land cells.

**Native kernels pushed 02:32 (GPU):** `climx-emu-cv1` (hold 370 and 126, every 3rd land cell, K=128, early anomaly) and `climx-emu-b1` (SSP2-4.5 build, K=128 on land, 8 members on the unscored cells) -> `native_K128_v1.parquet`.

## 12-05 01:00-01:40 IST: first submission (-0.496), driver with memory, array core, calendar quirk

**Submission 1** (user: "make a submission rn"; the slot would have expired at 05:30): `subs/analog_K16_s11_l1.parquet` (B1, lite, NN-upscaled), SHA-256 a1bd134d1c46c829dc9acea593305447f99ce0eefc6dc33b88a43176929cbf76, ref 59360242, uploaded 01:02 IST. **Public -0.49641** (ledger row 2 predicted -0.30, band -0.55 to -0.05). Lite output is worthless on the LB, as measured in F5.

**Warming-level driver** (`src/driver.py`, inputs `cache/annual.npz`): effective forcing (standard GHG expressions + SO2 log term) -> five response boxes (2, 8, 30, 120, 500 yr, q >= 0). Hold-out error against the held-out scenario's 21-yr smoothed GMST, K:

| variant | hold 126 | hold 370 | hold 585 |
|---|---|---|---|
| B1 ridge (no memory) | 0.709 (11-yr) | 0.18 | n/a |
| boxes, linear CO2 forcing | 0.275 | 0.068 | 0.143 |
| **boxes + c2 (response per unit CO2 forcing grows with level), chosen** | **0.142** | **0.041** | **0.079** |
| same, hist weight 0.3 | 0.126 | 0.052 | 0.064 |

All-scenario fit: SSP2-4.5 GMST 287.45 (2015), 288.39 (2050), 288.99 (2100). Variants in `research/driver_variants.py`. All SSPs sit ~0.1 K above the fit in 2015-24 (shared initial state, see F9).

**Lite hold-out, K nearest warming-level analog years (official index code, `src/emu.py`, 2100 padded to 365 days):** hold 370: K=16 0.155 (no shift) / 0.154 (monthly shift), K=32 0.167; hold 126: K=32 -0.025 (B1: -0.202).

**Array core** (`src/core.py`, `src/fastidx.py`, `src/lite.py`, `research/lite_cv.py`): torch re-implementation of the 15 indices, **identical to the official code on lite SSP3-7.0 truth (0 of 18,576 cell-years differ on every index; thresholds equal to 1e-13)**, `research/check_fastidx.py`; scorer for cell vectors identical to the official metric to 6 decimals (`research/check_scorer.py`). First run, hold 370, K=32, mean+spread response, 2100 with 364 days: **0.232** (GSL 0.68, SU 0.49, TR 0.47). The gain over 0.167 is the 364-day final year (F8).

**Kaggle:** private kernels `ayushkasare/climx-store-a` (hist 1961-2014 + SSP1-2.6) and `-b` (SSP3-7.0 + SSP5-8.5) repack the full-res files (public mirror `dtdoww/climx-full-resolution-data`, checked by SHA-256 against Hugging Face) into land-cell arrays (27,871 scored cells; uint16 temperatures at 0.005 K, float16 pr in mm/day) plus every 4th year for the unscored cells. v1 failed (no cftime on the image: decode the noleap calendar by hand); v2 pushed 01:28, running at 01:38.

**Community** (`docs/COMMUNITY.md`, Sonnet subagent, the user's instruction): see LESSONS F7.


## 12-04 23:18-23:24 IST: B1 fails the second hold-out; not submitted
- **CV hold=SSP1-2.6, K=16: nNSE -0.20157**, GMST rmse 0.709 K (vs 0.178 K on SSP3-7.0). Every index negative (TXx -0.389, SU -0.386, TR -0.489, WSDI -0.513). The forcing -> GMST ridge extrapolates badly to the low scenario: it has no thermal inertia, so it reads falling CO2 / aerosol paths as cooling.
- **SSP2-4.5 GMST path of the B1 file:** 287.45 K in 2015, 289.00 K in 2100. Training scenarios (11-yr smoothed) all start at 287.62-287.77 K in 2015-24, so B1 starts ~0.25 K too cold; the 2100 level lies between SSP1-2.6 (288.15) and SSP3-7.0 (289.98), plausible. (`research/gmst_check.py`)
- **Verdict:** B1 fails the submission gate (RULES.md, "Submission policy" point 1). `subs/analog_K16_s11_l1.parquet` stays unsubmitted; ledger row 1 withdrawn.
- Next: B2 = the same analog resampler driven by a GMST model with inertia (two-box impulse response on an effective forcing, fitted jointly on hist -> each SSP as one continuous run), which must pass both hold-outs.

### 12-04 22:50–23:25 IST: setup and baseline B1 (analog resampling)
- Setup: lite data downloaded (766 MB zip, unzipped to `data/lite/`), official repo cloned to `external/ClimX` (MIT), venv `.venv` (Py 3.13, xclim 0.59.1), competition pages saved to `docs/`. Leaderboard on 12-04: top 0.1246, ~10 teams at 0.107–0.111. Limit: 1 submission/day.
- Truth indices SSP3-7.0 (lite): 16 s via the official code.
- **B1 `src/analog.py`**: forcings → ridge → smoothed (11-yr) global-mean tas; per target year the K nearest-GMST training years give realizations 1…K of the daily fields; indices averaged over realizations. GMST rmse on held-out SSP3-7.0: 0.178 K.

| run | K | smooth | CV (hold 370) | TXx | TNn | SU | TR | FD | ID | WSDI | CSDI | GSL | Rx5day | CDD | CWD | R95p | R10mm | SDII | time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 4 | 11 | 0.08315 | .314 | .165 | .288 | .274 | .153 | .122 | .488 | −.079 | .028 | −.102 | −.087 | −.103 | −.048 | −.090 | −.075 | 62 s |
| B1 | 16 | 11 | **0.14490** | .372 | .229 | .329 | .323 | .224 | .183 | .526 | .001 | .057 | −.015 | −.023 | −.032 | .025 | −.017 | −.007 | 192 s |

- **A47 partial read (12-13 16:59 IST, 5 of 6 runs; `research/a47_score.py`, logs `cache/v27{a,b}{0,1}`, `cache/v27c0`)**: ssp370 whole +0.00031, late-like (14 years, 2043-2062) +0.00015, placebo p80 +0.00012, rank 0.87; ssp585 whole +0.00020, late-like (16 years, 2040-2058) +0.00015, placebo p80 +0.00008, rank 0.985. Condition (1) late-like sum +0.00030 >= +0.0002: pass. Condition (3) whole sum +0.00051 >= -0.0005: pass. Condition (4) both > 0 and >= p80: pass. Condition (2) ssp126 whole >= -0.0004: open; K=160 reference 0.04133 (v27c0), tilt run v27c1 stuck QUEUED on GPU since 14:06, CPU copy `climx-emu-v27c1cpu` running since 16:35. No verdict until (2) is read.

- **A47 verdict (12-13 23:08 IST, all 6 runs; `research/a47_score.py`; logs `cache/v27{a,b,c}{0,1}`)**: PASS by the written gate, with thin margins. ssp126 K=160 0.04133 -> tilt 0.04097, whole -0.00036 (condition (2) line -0.0004: pass by 0.00004; 2041-70 -0.00022, 2015-40 -0.00003; no late-like years). (1) late-like 370+585 +0.00029 >= +0.0002; (3) whole 370+585 +0.00051; (4) both above placebo p80 (ranks 0.87, 0.985). Sum of the three whole-run deltas +0.00015, below native noise 0.0005. v27c1 ran on GPU 21:48-22:08 IST after 7.7 h queued. Next: blind review of `subs/native_K160_v17tilt_f64.parquet` before the 04:45 IST 12-14 upload.

- **Blind review of v17tilt (12-13 23:12 IST; Sonnet, evidence pack `cache/review_v17tilt_pack.md`, report `cache/review_v17tilt.md`)**: meets A47 as written (it re-ran `a47_score.py`, same numbers); no N1/N1b/N3 objection (tilt changes template-year picks, before the index code; nothing chosen from the board); file 4,755,456 rows, finite, hash equals the ledger. Objections and answers: (a) every delta is below native noise 0.0005: accepted, expected board gain about +0.0002, range in ledger row 15 stands (0.1046-0.1060). (b) forking paths, three formulations of one option (A39 lite fail, A42 void, A47 on late-like years): accepted as moderate; the A47 window was fixed from pick geometry before any native number and condition (4) only tightened it. (c) placebo lenient (random years often have equal picks) and the ssp370 gain sits mostly in 2041-70 (+0.00025): accepted, not checked further; it does not change the gate. (d) tilt off not re-verified by the reviewer: it was verified at the b17 build (off = v14k cfg, bit-identical lite). Reviewer's probability of beating 0.10524: about 0.55. Decision: v17tilt is the gate-passed file for the 12-14 slot, upload at 04:45 IST.

- **Upload 12-14 01:49 IST: `subs/native_K160_v17tilt_f64.parquet`** (SHA-256 9d210a035cd340e18be7a7696a80b53d9883e996d1c2dd28d1eac0cbe1fcc155, ref 59827180): public **0.10465**. Below v14k (0.10524) by 0.00059; ledger row 15 expected 0.1053, range 0.1046-0.1060. Uploaded 3 h before the 04:45 slot-end time because the file had passed A47 and the blind review and nothing else could arrive for this slot. CPU cross-check of v27c1 (`cache/v27c1cpu`): ssp126 tilt 0.04097, equal to the GPU run. Board best stays v14k 0.10524; finals by score: v14k, v11kp 0.10490. Lesson candidate: a gate passed with every delta under native noise (three whole-run deltas sum +0.00015) gave a board loss of 0.0006; tilt is closed. One slot left: 12-15 before 16:29 IST, nothing gated.

- **Build `climx-emu-b18` pushed 12-14 05:42 IST (user's yes 12-14: "Build K=160 + 1850 pool")**: plain draw for the last slot (UTC 12-15), no gate. Folder copied from `climx_emu_b15` (src as of 12-12), CFG = v15h1850 with `K=160`, name `native_K160_v18h1850`. No hold-out exists for this cfg. Watcher downloads to `cache/b18`; if QUEUED over 75 min, push a sharded CPU copy (pattern `climx_emu_v10s0..4`).

- **`native_K160_v18h1850` built and checked (12-14 06:39 IST; build `climx-emu-b18`, GPU, 05:41-06:38; log `cache/b18`, checks `cache/log_check_b18.txt` against v14k)**: pool 419 years (hist 1850-2013), land T K=160 `|dg|` mean 0.405 max 0.958, 291 templates; rain K=200 `|dg|` 0.495, 319 templates. 4,755,456 rows, order right, finite, `check_submission` passed, all 15 land means inside the range of the three truths; shifts against v14k are small (largest late: R95p +0.23, WSDI -0.15 early). float32 SHA-256 3e25b48785b482d39009cde37156d16040088fdab0e8bcc50c17824d30bf7188; **upload copy `subs/native_K160_v18h1850_f64.parquet` SHA-256 0c9a697db9a58799b4a39100412fe390f2b54c63972c3788323c37784d0b93ff**. Ledger row 17, expected 0.1050 (0.1043-0.1057). Plain draw for the last slot; no gate.

- **Upload 12-14 07:08 IST: `subs/native_K160_v18h1850_f64.parquet`** (SHA-256 0c9a697d…0b93ff, ref 59839303): public **0.10508**, -0.00016 against v14k 0.10524 (row 17 expected 0.1050). Uploaded in the UTC 12-14 slot, 22 h before its slot-end time, because no gated file can arrive (idea session, passes 10-13 empty) and an early upload cannot be lost to a sleeping laptop. Board best stays v14k; finals by score: v14k 0.10524, v18h1850 0.10508 (v11kp 0.10490 third). **One slot left: UTC 12-15, 05:30 to 16:29 IST 12-15**; fallback row 16 (v15h1850), timer 15:45 IST.

- **Last-slot work, state 12-14 09:33 IST 12-14** (gates A48, A49 and the last-slot rule in `IDEAS.md`): `mix` option implemented by an Opus agent (commit after 'v19: mix option'; off byte-identical on lite and small stores, mix == (A+B)/2 exact, logs `cache/log_v19_*.txt`). Lite mix (370 / 126 / 585): K=128 0.24468 / 0.06476 / 0.28225 against 0.24464 / 0.06346 / 0.28166; K=160 0.24477 / 0.06574 / 0.28208 against 0.24478 / 0.06408 / 0.28162. Native A48 so far: ssp370 1850-pool 0.18018, mix 0.18104 against 0.18125 (-0.00021: misses the gate line -0.0002 by 0.00001, so A48 cannot be a gate-passed file; rule step 3 still open). Running: hold-outs v28b (585), v28c (126) queued on GPU since 08:36 / 09:02, CPU copies `v28bcpu`, `v28ccpu` running since 09:10 (about 8 h); A49 notebooks v29a/b/c waiting for GPU (watcher `bvb486ilb`); mix build `native_K160_v19mix`: GPU notebook `climx-emu-b19` not yet accepted (2 GPU sessions held by queued v28b/c), CPU shards `b19s0..s5`, `b19so` (s0-s2 running since 09:32, rest pushed as CPU sessions free, watcher `b0tikai7e`, output `cache/b19s`; join with `src/join_shards.py`). Last-slot timer 15:30 IST 12-15 (`bc9dk0h2k`); fallback row 16.

- **A48 native result, 12-14 14:04 IST** (`research/a48_score.py`; sides `cache/v27{a,b,c}0` and `cache/v28a/b/c`, all GPU; truth arrays equal): mix against the K=160 reference: ssp370 0.18104 (-0.00021, late +0.00060), ssp126 0.04257 (+0.00125, late +0.00100), ssp585 0.21631 (+0.00022, late -0.00036); 1850 pool alone -0.00108 / +0.00121 / -0.00107. Gate: 370+126 sum +0.00103 (line +0.0005 met), 585 met, 370 floor -0.0002 missed by 0.00001: **A48 is not a gate-passed file.** Three-hold-out sum +0.00126 >= 0, so under last-slot rule step 3 the mixture is the last-slot file unless A49 passes its gate or has a larger sum. Build `climx-emu-b19` (GPU) running since 13:32; v29a queued 14:0x.

- **`native_K160_v19mix` built and checked (12-14 15:06 IST; build `climx-emu-b19`, GPU, 13:32-15:01, 5241 s; log `cache/b19`, checks `cache/log_check_b19.txt` against v14k)**: side A pool 1961 start, side B pool 419 years; log line 'mix land: equal-weight mean of A and B, temperature members 160 + 160, rain members 200 + 200', ocean 8 + 8. 4,755,456 rows, order right, finite, `check_submission` passed, all 15 land means inside the range of the three truths (new against v14k: WSDI 64.399 / 64.436, R95p 255.203 / 255.151). The file equals (v14k + v18h1850)/2 within 1.2e-4 on every index (max at R95p), as the option promises. SHA-256 float32 766e5527...481f77, f64 c07c63ce9210d0422b1bb455fe0365b8d62fe07e4fc5dfb1668e21d5a1febbc9. Ledger row 18 (expected 0.1053). CPU shards b19s0-s2 are now redundant.

- **Blind review of v19mix (12-14 15:07 IST; Sonnet, pack `cache/review_v19mix_pack.md`, report `cache/review_v19mix.md`)**: no blocking objection. Findings and answers: (1) A48 gate missed by 0.00001 on SSP3-7.0, as the ledger row says; step 3 of the last-slot rule holds only while A49 neither passes nor sums above +0.00126: A49 hold-outs v29a/b queued, c not pushed, decided when they land. (2) cfg, member counts (160+160, 200+200, 8+8) and file checks match the ledger row. (3) N1/N1b: the mean of the two sides is the pooled-realization mean because counts are equal (`mix_mean` raises otherwise); the model card must say realizations are pooled (to do before the deadline). Ruling 757704: share 0.5 fixed in advance; N3: no board fit, the rule was written before the numbers. (4) Only the SSP1-2.6 delta is above noise and the same gain in v18h1850 did not carry to the board; realistic 0.1052-0.1055, inside noise of v14k: agreed, ledger row 18 says about even. (5) The user's yes: the upload rests on the standing slot-end instruction in the goal (upload the best we have about 30 min before the slot is lost), told to the user in every status message.

- **A49 native, two of three hold-outs (12-15 03:56 IST; GPU notebooks `v29a`, `v29b`, both variants in one notebook, logs `cache/v29a`, `cache/v29b`)**: ssp370 0.18125 -> 0.18157 (+0.00032; late 0.05421 -> 0.05464, +0.00043); ssp585 0.21609 -> 0.21611 (+0.00002; late 0.06228 -> 0.06219, **-0.00009**). The gate line 'the 2071-2100 window not negative on 370 and 585' is missed on SSP5-8.5, so **A49 is not a gate-passed file** whatever SSP1-2.6 gives. Under rule step 3 it would replace the mixture only with a three-sum above +0.00126, i.e. SSP1-2.6 at +0.00092 or more. `v29c` (GPU, both variants) pushed 03:56; CPU copy due about 06:45. Speculative build `climx-emu-b20` -> `subs/native_K160_v20csd_f64.parquet` (SHA-256 2cfbb2c1e8f9e729b4d6c23494a5032bb1d859be335eea966be291a5bd98efd0; float32 5a018635...261b15): file checks pass (`cache/log_check_b20.txt`; all 15 land means in range; R95p 254.558 against v14k 255.151, CDD 58.702 / 58.829). No ledger row unless the rule selects it.

- **A49 native complete 12-15 04:48 IST (GPU `v29a/b/c`, both variants in each notebook): 370 +0.00032 (late +0.00043), 126 -0.00007 (late +0.00004), 585 +0.00002 (late -0.00009); three-sum +0.00027.** Gate (sum >= +0.0003, none below -0.0003, late not negative on 370 and 585): missed on the sum by 0.00003 and on late 585. Last-slot rule step 3: mixture +0.00126 against A49 +0.00027, so **`subs/native_K160_v19mix_f64.parquet` is the last-slot file**; `native_K160_v20csd` stays unused. Waiting for the user's yes.

- **A50 native 12-15 09:20 IST (`research/a50_score.py`; `cache/v29a/b/c` + `cache/v30a/b/c` against `cache/v27a0/b0/c0`): mix -0.00018 / +0.00139 / +0.00024 on 370 / 126 / 585 (late +0.00057 / +0.00129 / -0.00034), three-sum +0.00145; 1850 side with the A49 settings alone -0.00145 / +0.00136 / -0.00106.** Written line (three-sum >= +0.00156, 370 >= -0.00021): missed on the sum by 0.00011. **v19mix stays the last-slot file**; build `climx-emu-b21` (`cache/b21/native_K160_v21mixcsd.parquet`, done 09:11) is not checked further and not used. Cost: about 2.7 GPU hours. No upload without the user's yes.

- **Final divergence pass (12-15 09:24 IST; Opus, blind, `research_notes/divergence_pass_final/ideas.md`)**: verdict no: nothing new fits a cfg-only change that can be gated and built in the hours left; its three least-bad options are a check of v19mix, A50 (closed by its written line) and another second side for the mixture (at most +0.0002, cannot be gated natively in time). Its check 1 from numbers on record: mix minus the mean of its two halves is +0.00033 / +0.00065 / +0.00076 on 370 / 126 / 585 (positive on every hold-out, not concentrated on SSP1-2.6), so v19mix stands. Writeup draft `docs/WRITEUP.md`. Board at 09:22: top 0.12458, second 0.11726, 13 teams at 0.108 or above; v14k 0.10524 is about rank 55 of 470.
