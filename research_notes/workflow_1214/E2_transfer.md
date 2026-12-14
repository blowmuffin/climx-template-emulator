# E2: does our validation predict the board? (auditor E2, 2026-12-14 08:55 IST)

Sources: PREDICTIONS.md rows 2-17, EXPERIMENTS.md submission blocks, logs/RUNS.md (native notebooks v6..v27), FACTS.md section 1. Regression: scratch script (numpy, six points), not in the repo.

## 1. Upload table (board delta = this file minus the file it changed)

| file | public | change vs base (base) | native d370 | d126 | d585 | lite d370 / d126 / d585 | source of hold-out deltas |
|---|---|---|---|---|---|---|---|
| B1 lite analog | -0.49641 | - | - | - | - | +0.145 abs (370) | lite NN-upscaled; not comparable |
| v3 | 0.10185 | first native | 0.1761 abs | 0.0396 abs | - | - | row 5 |
| v7lin | 0.09508 | -0.00754 (v7, same emulator) | not run (est. -0.003..-0.007) | (est. -0.009) | - | -0.0026 / -0.0330 / -0.0054 | EXP 12-08; lite log_lcv_1208d |
| v7 (centring) | 0.10262 | +0.00077 (v3) | +0.00122 | +0.00041 | ? (cv7c ref unclear) | - | row 8 |
| v9sat | 0.10406 | +0.00144 (v7) | +0.00152 | +0.00076 | +0.00113 (v11a ref 0.20858 -> v16c ref 0.20971) | - | row 11, RUNS |
| v11kp (qdm + K_pr 200) | 0.10490 | +0.00084 (v9sat) | +0.00174 | +0.00032 | +0.00668 | +0.0038 / +0.0004 / +0.0164 (vs v7-cfg lite ref) | row 13, RUNS v15/v16 |
| v14k (K=160) | 0.10524 | +0.00034 (v11kp) | -0.00002 (v27a0 vs v26a ref) | +0.00020 (v27c0) | -0.00030 (v27b0) | +0.00014 / +0.00062 / -0.00004 | RUNS (measured after upload) |
| v17tilt | 0.10465 | -0.00059 (v14k) | +0.00032 | -0.00036 | +0.00019 | +0.00003 / -0.00020 / +0.00011 (K=128) | A47, RUNS v27 |
| v18h1850 | 0.10508 | -0.00016 (v14k) | -0.00073 (K=128) | +0.00112 (K=128) | -0.00083 (K=128) | +0.00022 / +0.00103 / -0.00002 (qdm base, K=128) | A31, RUNS v24/v25 |

## 2. Fits (six native points: v7, v9sat, v11kp, v14k, v17tilt, v18h1850; no intercept)

| predictor | slope | rmse | r | leave-one-out rmse | sign agreement |
|---|---|---|---|---|---|
| d370 only | 0.61 | 0.00043 | 0.76 | 0.00051 | 4/6 |
| d126 only | 0.78 | 0.00064 | 0.38 | 0.00111 | 5/6 |
| d370 + d126 (sum) | 0.51 | 0.00033 | 0.91 | 0.00038 | 5/6 |
| 0.43 d370 + 0.57 d126 (path weights) | 1.08 | 0.00034 | 0.91 | - | 5/6 |
| d585 only (5 pts) | 0.15 | 0.00066 | 0.47 | - | - |
| OLS d370, d126 | 0.52, 0.49 | 0.00033 | - | - | - |

Reading:
- The best predictor is the plain mean of the SSP3-7.0 and SSP1-2.6 native deltas (or the 0.43/0.57 path weighting), at slope about 1. The project's working rule "board moves like SSP3-7.0 (65-95 %)" fits worse (LOO rmse 0.00051 vs 0.00038) and was built on the two points where both hold-outs agreed.
- v7lin is a check outside the fit: the native estimates weighted 0.43/0.57 give about -0.006..-0.008, board -0.0075. Consistent with the mean rule. Lite overstates the SSP1-2.6 effect about 4x on the path axis.
- SSP5-8.5 does not predict: v11kp's +0.0067 on 585 gave the smallest board/370 ratio (48 %); in the three small-delta uploads 585 has the wrong sign twice.
- Residuals after the mean rule (board minus 0.512 x sum): v7 -0.00006, v9sat +0.00027, v11kp -0.00021, v14k +0.00025, v17tilt -0.00057, v18h1850 -0.00036. Transfer residual sd about 0.0003-0.0004 on the board.

## 3. Board noise between near-identical files

Native hold-outs are deterministic: identical cfgs give identical scores to five decimals (v22a/v23a/v26a ref 0.18127; v24a = v25a 0.18054; v27c1 GPU = CPU 0.04097). So the "native noise 0.0005" in CLAUDE.md is not run-to-run noise; it is a judgement about how much equally justified variants differ. The real uncertainty for an upload decision is the transfer residual above: about 0.0004 (1 sd) on the board, for files whose native mean delta is below 0.0005. The three near-identical uploads (v14k, v17tilt, v18h1850; path-weighted native mean delta +0.00011, -0.00007, +0.00033) moved the board +0.00034, -0.00059, -0.00016 (sd 0.00047). Sign agreement with the path-weighted native mean in that regime: 2 of 3 (v18h1850 wrong); with d370: 1 of 3 (only v18h1850); with d585: 1 of 3.

## 4. Do the gates select the right files?

- Large effects (native sum >= +0.0015: centring, sat, qdm+K_pr): all three gated files gained on the board, at 50-100 % of the sum's mean. Gates work there.
- Small effects (sum below ~0.0005): the gate has no power. v17tilt passed A47 (a gate weighted on SSP3-7.0/5-8.5 "late-like" years, with SSP1-2.6 only as a guard at -0.0004) and lost 0.0006; by the mean rule its expected board change was about -0.00002. v18h1850 failed A31 natively and lost 0.00016 (mean rule expected +0.0002: inside noise either way). v14k had no gate and gained 0.00034 (mean rule +0.0001). The board ranking of these three is what the residual noise predicts, not what the gates said.
- A47's design (late-like years, 370 + 585 sums, ssp126 only as a floor) used exactly the two predictors that transfer worst (585) or lose information (126 as guard only). The common gate in RULES/IDEAS that asks each hold-out not to lose and the sum to gain >= 0.0005 is closer to the mean rule and should be preferred.
- Selection effect: v14k is the current best partly through a positive residual (+0.00025). A new file with the same expected score beats 0.10524 with probability about 0.25-0.35 (z about 0.6-0.7 with residual sd 0.0004). To beat v14k with probability above one half, a change needs a path-weighted native mean delta above about +0.0003 (sum of 370 + 126 above about +0.0006), and above +0.0008 for 80 %.

## 5. Consequences for the last slot and for "the angle that wins"

- The gap to the top (0.02) is 50 times the transfer residual; validation is good enough to detect anything that matters for first place, and useless for anything at the scale of the last ten options tested. Changes under +0.0006 on the native 370+126 sum should not be built for the last slot on the expectation of a gain.
- Gate for any last-slot candidate: the mean of native d370 and d126 (or 0.43/0.57) at K=160 on the v14k cfg, expected board = that mean +- 0.0004; SSP5-8.5 and window sub-scores only as guards against harm, never as the gain criterion.
- Hypothesis only (two points, and acting on it would be N3): the two board losses not explained by the mean rule (v17tilt, and v7lin's large loss) both warmed the SSP2-4.5 late period. If the truth realization of SSP2-4.5 sits on the cool side of our forced path, any mechanism that warms the late build will lose on the board more than hold-outs say. This cannot be used to choose a direction (N3); it is a reason to treat a late-warming change as carrying an unvalidated risk.
