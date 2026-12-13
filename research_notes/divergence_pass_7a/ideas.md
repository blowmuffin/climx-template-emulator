# Divergence pass 7a (blind proposer, offset lens), 2026-12-13 08:53 IST

Lens: the gap between the board (0.10524) and a perfect expected-value emulator is said to be a diffuse per-cell 86-year offset. Question: what is the offset made of, and does any of it apply to SSP2-4.5 and can it be fixed on daily fields?

**Verdict: no lever here.** The large hold-out offsets come from LOSO edge extrapolation. They grow late and change sign between the low hold-out and the high ones, so a pure-interior target like SSP2-4.5 does not have them. In the window that looks like the build, the offsets of TXx, TNn, TR, WSDI, GSL and all six rain indices are no larger than what an oracle can harvest from pure noise. What is left above that sits in the rare-event cells of FD, ID, CSDI and SU. That is the zero-side family, which is already closed. It amounts to about 0.001-0.002 in hold-out units per 26-year window, and that is an oracle figure. I propose no offset fix. Section 4 has one process consequence, which is free.

## 1. Ban list (what I did not propose)
- The plateau recipe: level-picked whole template years; a box driver with an SO2 term; a per-cell monthly linear mean and log-spread response with pool centring and `amp`; QDM rain; large K with a separate K_pr; same-year early templates; tweaks to K, smoothing, bands, pool start and centring.
- IDEAS A1-A46, B1-B6 and every C row (FACTS section 4).
- Pass 1-6 ideas. This includes: shared-offset removal; cross-scenario trend and amp per cell; sea cells; two-band and interannual spread; index-aware rain knots; ozone, land use, CO2 physiology and composition-weighted fits; donors; level jitter; temperature QDM; exceedance calibration; time-shifted or perturbed members; antithetic, moment-matching, blend, surrogate and cross-pairing members; ENSO sets; CWD pocket; same-year slope differences; learned generators; common random numbers; trajectory analogs; slow-component, early/late, white-noise-split, band-out and late-hist folds; jackknife and bootstrap; ocean validation; mixtures; calendar-era picks; curvature-aware centring; ratio shading; opposed finals; robust or bagged fits; elevation; the learned corrector; R1-R7 of pass 5; per-(cell, year) snapping; in-base templates; GSL first passage; psl dynamical adjustment; persistence response; humidity floor; seasonal phase; drift term; consistent tas; leave-own-year-out; exactness ledger; distance-capped K; super-region constants; two-scale centring; volcanic years; efficacy split; SE-shrunk slopes; usage concentration; source fixed effect; rain-conditioned shift; qeps; month lag; thin-pool guard; soil-state pairing; fast-box label; aerosol-peak weights; early shift on spread; year-seam smoothing.

## 2. Diagnosis (numbers; scripts `research/d7a_offset.py`, `d7a_offset2.py`, `d7a_sign.py`, `d7a_early.py`, `d7a_windows.py`, each under 10 s)
Arrays used:
- Truth: `cache/v22a|b|c`, identical to `v23a|b` and `v19c` (asserted).
- Reference temperature: `v23a`, `v23b`, `v19c`. Their last variants change only rain, so their temperature columns are the v11kp cfg.
- Reference rain: `v22*` (last variant K=48, rain at K_pr=200 with qdm 0.8, which K does not change).
- K=48 temperature: `v22*`.
- Variants: hist 1850 `v24a`, `v24b`, `v25c`; wscale 1.5 `v26*`.
- Zero-variance cells are masked. Weights are region-equal as in the metric.

### 2.1 Parts of the 86-year offset, as shares of var_t(truth)
Definitions:
- **obs** = (mean_t(P-T))².
- **truth floor** = σ²/86, with σ² the residual variance about a cubic fit.
- **pool** = 0.6·(mean_t(P48-P128))². This is nested-subset sampling noise. It does **not** capture noise in the response fit.

| hold-out | temperature indices obs / floor / pool | z² = obs/floor | rain obs / floor | rain z² |
|---|---|---|---|---|
| 370 | TXx 0.022/0.006/0.001, TNn 0.032/0.008, SU 0.038/0.007/0.005, FD 0.048/0.008, WSDI 0.014/0.004, GSL 0.012/0.010 | 3.1-7.3 (GSL 1.3) | 0.021-0.028 / 0.011-0.012 | 1.8-2.5 |
| 126 | TNn 0.066, TR 0.097, WSDI 0.071 (floor ~0.011) | 2.5-8.8 (GSL 1.5) | 0.024-0.036 / 0.012 | 2.0-3.1 |
| 585 | SU 0.119 (pool 0.015), TR 0.049, WSDI 0.017 | 2.8-9.9 (GSL 1.4) | 0.022-0.026 / 0.011 | 1.9-2.3 |

The pure-noise expectation for z² is the truth floor plus the noise of the pool and of the fit. That noise is roughly 86/(pool years) ≈ 0.38 in z units, so z² ≈ 1.4. Rain sits 0.4-1.7 above that. Temperature sits 2-8 above it.

### 2.2 Coherence
- **Across hold-outs (same cell and index, whole period):**
  - 370-126 is negative for every index: -0.34 to -0.67.
  - For rain, 370-585 is -0.42 to -0.46 and 126-585 is -0.18 to -0.35.
  - A pure-noise model in which each hold-out's pool contains the other truths predicts about -0.38. I computed it from pool year counts: hist 54, 2 SSPs × 86. **Rain matches noise.**
  - For temperature, 370-585 is about 0 (TXx +0.04, SU +0.04, FD +0.02, ID +0.09). So there is a positive component shared by the two high-end hold-outs, cancelling the noise anti-correlation. That is the signature of an error that depends on which edge is held out.
- **Signed bias, whole period (mean z):**
  - 126 runs warm: TNn +1.08, TR +1.44, WSDI +1.23, FD -0.69.
  - 585 runs cold on the warm side (TXx -0.59, TNn -0.94, WSDI -1.42, SU -0.71) but warm in cold cells (FD -1.21 late, ID -0.53 late). That is a spatial-pattern error at the top of the level range.
  - All of this grows late. Temperature z² is 1.4-2.4 in 2015-2040 and 2.4-12 in 2075-2100.
  - **This is LOSO edge extrapolation.** SSP2-4.5 is interior with a dense pool: build template distance 0.34-0.41 K, against 0.5-0.9 K for the hold-outs, which is larger still late.
- **Across halves (2015-57 against 2058-2100, within a hold-out):** +0.3 to +0.7 for TXx, SU, TR and WSDI. The offset persists across halves, so it comes from the pool or the fit, not from truth noise.
- **Spatial lag-1 correlation of z:** 0.5-0.88, against 0.4-0.84 for a pure-noise null field (one shared random sign sequence on the truth residuals). Spatial coherence is the same as noise, so it says nothing either way.

### 2.3 The build-like regime (early window 2015-2040: dense pool, small template distance, all scenarios close in forcing)
- **Cross-hold-out correlation of z:** -0.21 to +0.22, mostly slightly negative. The only positive values are FD and ID for 370-585 (+0.15, +0.22). Nothing is shared across all three hold-outs.
- **Oracle value of removing only the excess offset** (the part over the truth floor plus pool, applied only to the window years, total units):
  - Totals: +0.0061 / +0.0064 / +0.0067.
  - **Calibration:** each rain index harvests +2.2 to +4.5e-4, even though rain matches noise. That is what an oracle takes from pure noise.
  - Temperature indices at the same level: TXx 3.1-4.1, TNn 3.5-4.8, TR 3.7-4.7, WSDI 2.0-3.9, GSL 1.9-2.6 (1e-4). **They are indistinguishable from noise.**
  - Above the noise baseline: FD 8.3 / 5.7 / 8.5, CSDI 12.0 / 5.7 / 12.5, ID 5.0 / 5.3 / 7.5, SU 5.2 / 6.0 / 4.2.
  - Excess over the baseline is about 0.002 (370, 585) and 0.001 (126) per 26-year window, **with oracle knowledge of each cell**.
  - It sits in rare-event cells: FD early z² is 4.9 where the truth averages under 3 frost days a year, and CSDI z² is 5.1 in those cells. Mean z there is FD +0.69 / -0.18 / +0.48 and CSDI +0.45 / -0.06 / +0.55. The sign is not the same on all three hold-outs.
  - That is the zero-side or skewed-count family (pass 5 R4: oracle +0.00076; own-rate rule ≤ +0.00001; per-year zero-side snap negative). It is closed.
- **Variants scored with their values in one window only** (temperature indices, total units; `d7a_windows.py`):

| variant | hold-out | early | mid | late |
|---|---|---|---|---|
| wscale 1.5 | 370 | 0 | 0 | +0.00017 |
| wscale 1.5 | 126 | 0 | 0 | 0 |
| wscale 1.5 | 585 | 0 | 0 | +0.00066 |
| K=48 | 370 | -0.00059 | -0.00059 | +0.00079 |
| K=48 | 126 | -0.00012 | -0.00089 | -0.00082 |
| K=48 | 585 | -0.00065 | -0.00022 | +0.00178 |
| hist 1850 | 370 | -0.00059 | | |
| hist 1850 | 126 | -0.00040 | | |
| hist 1850 | 585 | -0.00016 | | |

  - wscale gains **only late**. Its native "gain" (A41) is pure edge, which explains the identical build.
  - K=48 wins only where the pool thins at the edge. **In the interior, more members win on all three hold-outs.**
  - hist 1850 loses in the early window on all three.

## 3. Reading
1. Most of the hold-out offset is real and systematic, but it is the extrapolation error of the level response at the held-out edge. It changes sign with the edge (126 warm, 585 cold) and grows late. SSP2-4.5 does not extrapolate, so this part does not transfer. A daily-field fix tuned to it would be tuning to the hold-out design.
2. In the interior regime, temperature and rain offsets are at the noise baseline. The small excess in FD, ID, CSDI and SU rare-event cells is not of one sign across hold-outs, and its family is closed.
3. One untested piece: noise in the response fit is not in my pool estimate. It is the pool runs' internal state carried in through the fitted intercept, about 86/N_pool in z units. It is reducible only by more independent years (1850: closed, loses in the interior window) or by stronger centring (closed). **No lever here.**

## 4. What follows (not offset fixes; listed because the numbers above make them free)
| # | Item | p (others) | Size | Cost and kill |
|---|---|---|---|---|
| P1 | **Interior-window readout for every gate.** Alongside the whole-period score, report the delta of every variant with its values in 2015-2040 and 2041-2070 only (`d7a_windows.py` pattern, saved arrays, seconds). A variant whose gain is late-only (like wscale) is an edge artifact and does not count for SSP2-4.5. | 3 % | Saves a build or slot on false positives; no score of its own | 1 min per variant. Apply to A43-A45 if any passes lite (lite `lite_cv.py` would need the same window split; the native arrays already allow it). |
| P2 | **Re-read K with the interior window.** Interior windows prefer 128 over 48 on all three hold-outs (-0.0006 early). That fits v14k (K=160) beating v11kp on the board (+0.00034). The window delta of K=96/72 against 128 is not available: only the last variant (K=48) of v22 was saved. | 10 % (member count is consensus; the window reading is not) | Information only. Any K>160 build is a plain draw under the slot rule | No GPU run is justified by 12-15 under the rules. Close. |

Top 5: none. The ranking would be P1 (free filter) and then nothing. **No GPU or lite test from this pass is worth a 12-14 slot.**
