# Divergence pass 11a: where we score below the zero baseline (2026-12-13 09:51 IST)

Scripts: `research/d11a_neg.py` (pair table, decomposition, writes `cache/d11a_pairs.npz`), `research/d11a_sign.py` (sign and trend tests). Logs: `cache/log_d11a_neg.txt`, `cache/log_d11a_sign.txt`. Arrays: truth/pred `cache/v23a` (370), `v23b` (126), `v19c` (585); temperature indices = reference cfg, rain indices = the notebooks' last variant (`center_pr` controls), totals 0.18121 / 0.04112 / 0.21650 vs reference 0.18127 / 0.04113 / 0.21639. Zero-variance cells masked.

## Verdict
The negatives are noise of the held-out realization against the pool, not an emulator bias. No variable- or index-specific setting is indicated; nothing here is worth a lite run, let alone a native one. Lens closed.

## (1) Loss in pairs below zero (total-score units)
- All indices: 370 -0.00392, 126 -0.01228, 585 -0.00278. Temperature part: -0.00119 / -0.00701 / -0.00057.
- On 126 the temperature negatives are broad (TNn 35/46 regions, FD 25/36, TXx 21/46) and absent on 370/585 (TNn, TXx, WSDI 0/46). This is the 126 LOSO path error (+0.13 K warm, passes 9a/10a: TNn predicted change +0.56 sd vs truth +0.37), a harness artefact, not a pair-level problem.
- Rain indices are negative in most regions on every hold-out (Rx5day 31/46/29 of 46, CDD 35/46/36, CWD 40/46/38).
- Robust (negative on all 3): 159 of 651 pairs; chance expectation from the per-hold-out rates (0.32 / 0.72 / 0.28) is 42. 150 rain, 8 CSDI, 1 other (FD SAH).
- Robust-pair loss: -0.00265 / -0.00328 / -0.00237. Gap from our score to the cubic-EV ceiling in those same pairs: +0.00252 / +0.00221 / +0.00303. Most of these pairs sit at -0.005..-0.01, where the zero-signal floor is about -1/86 (the baseline knows the realization's own 86-yr mean).

## (2) Decomposition of the robust pairs (share of truth variance, mean over hold-outs)
- Rest (truth year-to-year noise) 0.96-0.99, offset 0.02-0.09, trend 0.01-0.06. Largest offsets: Australian rain (CAU R10mm 0.093, R95p 0.086; NAU R95p 0.062; SAU R95p 0.052), FD SAH 0.048, CSDI TIB/ECA 0.065/0.053.
- The offsets flip sign between hold-outs: same-sign offset on all three in **8 of 159** robust pairs, against 40 expected for independent signs. Correlation of pair offset z between hold-outs: rain 370-126 -0.76, 370-585 -0.23, 126-585 0.00; temperature -0.59 / +0.07 / -0.45. Mean z over the three hold-outs has rms 0.025 (rain) / 0.038 (temperature) against 0.082 / 0.116 per hold-out. Example CAU R10mm z -0.26 / +0.42 / +0.08.
- Reading: offset = (held-out run's multi-decadal anomaly) minus (pool's anomaly); leaving a run out puts it in the pool of the others, hence the anti-correlation. Neither part is predictable for the SSP2-4.5 realization. The consistent remainder (z rms 0.025, offset share about 0.0006) is worth at most about 0.0001 in total score, and part of it is still noise.
- Trend: on robust rain pairs the predicted 86-yr change tracks truth on 370/585 (corr +0.58 / +0.61, |pred| 0.17-0.20 vs |truth| 0.21-0.25 sd) and is near zero on 126 (|pred| 0.035 vs 0.142, corr -0.08: truth change there is mostly noise).

## (3) Clusters, checked against FACTS / IDEAS
- Rain indices in low-signal regions (129 pairs, all continents): zero forced signal, offsets flip sign; matches FACTS "rain ~0 natively", "rain ceiling 0.004-0.036", "per-cell offsets anti-correlated". Nothing new.
- Australian rain (21 pairs, NAU/CAU/EAU/SAU, all six rain indices): the largest offsets, 0 of 21 same-sign. Regional multi-decadal variability of the held-out run (ENSO/IPO-like), the same kind as F17 north of 60 N. Not a lever.
- CSDI (8 pairs: TIB, ECA, NEAF, WCA, SCA, ARP, NCA, SAS): z positive on 370/585, mixed on 126; 0 of 8 same-sign. Gap to ceiling 0.0002-0.0004. CSDI shrink closed (pass 7b).
- FD SAH (1 pair, 52 cells, Saharan mountains): -0.059 / -0.011 / -0.047; worth about 1e-4 at most.
- One systematic signal seen, outside the negative lens: region-mean predicted change of rain-intensity indices is low on all three hold-outs (R95p 0.35/0.07/0.40 vs truth 0.41/0.14/0.49; SDII 0.32/0.06/0.44 vs 0.39/0.13/0.50; Rx5day 0.22/0.04/0.27 vs 0.27/0.10/0.38, in truth sd). This is the shrinkage of `qdm=0.8` and pick dilution; `qdm=1.0` is closed (A27, at or below 0.8 on all three), so the shrinkage is paying for itself per cell. FD/ID overshoot on 585 (FD -2.25 vs -1.87 sd) is edge extrapolation, irrelevant for the interior SSP2-4.5.

## (4) Candidate fixes (all fail on size or are closed)
| # | Fix (daily-field option) | Mechanism | Size from arrays | Typical-team prob. | Kill test / verdict |
|---|---|---|---|---|---|
| 1 | Index-aware QDM strength: 1.0 on the upper tail (R95p, Rx5day, SDII), 0.8 below | rain-intensity trends 15-20 % weak on 370/585 | removing all rain trend error in robust pairs above the white-noise trend share (1/86) <= +0.0004 per hold-out; realistic 25 % -> +0.0001 | 0.1 | lite 370+126 >= +0.001; expected to fail. Overlaps A27 and pass 2 #5 (untested). Not queued |
| 2 | Wider rain pool / more rain members in low-signal regions to average out pool anomalies | pool-anomaly half of the offset | consistent offset remainder <= 1e-4; K_pr 999 already -0.00031 on 585 | 0.2 | closed by A17/A22/A27 |
| 3 | Zero-trend rain in cells with no forced signal | spurious trend | predicted trends correlate +0.6 with truth; pred |change| already below truth | 0.05 | killed by these numbers (it would also be a per-cell rule close to N1) |
| 4 | CSDI-specific cold-tail spread | CSDI too high on 370/585 | 8 pairs, gap 0.0002-0.0004, 0/8 same sign | 0.1 | killed; CSDI shrink closed (7b) |
| 5 | Elevation/terrain treatment of FD in desert mountains (SAH) | 52 cells, mapped frost near 0 C | <= 1e-4 | 0.02 | killed on size |
| 6 | Region-coherent multi-decadal anomaly removal from pool years (Australia) | pool-anomaly part of the offset | shared-offset removal on fields lost 0.011-0.027 (IDEAS C); 0 of 21 same-sign | 0.1 | closed |

None reaches the native noise (0.0005). The 126 temperature negatives (-0.007) belong to the driver harness (two-box taus, pass 10a), not to this lens.
