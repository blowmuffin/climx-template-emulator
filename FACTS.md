# FACTS — what we know (compiled from the state at HANDOFF 12-13 08:20 IST)

Every line carries its source. "370 / 126 / 585" = hold-outs SSP3-7.0 / SSP1-2.6 / SSP5-8.5. Lite = 12x18 grid; native = full grid, stride 3 (9,291 scored cells). Read-only compilation: no number is new here.

## 1. Board and files (scores of every upload, best file, finals candidates)
- B1 lite analog K=16 NN-upscaled (`analog_K16_s11_l1`): board -0.49641 (ref 59360242), predicted -0.30 [PREDICTIONS row 2]
- v3 `native_K128_v3_f64` (first native build, driver refit on full-res series): 0.10185 (ref 59472778), predicted 0.103 [PREDICTIONS row 5]
- v7lin (v3 + centring 0.5, linear driver, path +0.07..+0.10 K warmer): 0.09508 (ref 59531834), predicted 0.098 [PREDICTIONS row 7]
- v7 (v3 + pool centring 0.5): 0.10262 (ref 59580591), predicted 0.1027 [PREDICTIONS row 8]
- v9sat (v7 + saturated-cell rule A14): 0.10406 (ref 59638994), predicted 0.1037 [PREDICTIONS row 11]
- v11kp (v9sat + rain QDM 0.8 + K_pr=200): 0.10490 (ref 59695140), predicted 0.1054 [PREDICTIONS row 13]
- v14k `native_K160_v14k_f64` (v11kp with K=160, plain draw, uploaded under slot-end authorization): 0.10524 (ref 59776679) = **current best**, predicted 0.1049 [PREDICTIONS row 14; HANDOFF 12-13 04:58]
- Finals to select by score: v14k and v11kp [HANDOFF 12-13 04:58]
- Built, never uploaded: v8fs (`slow=1`, row 9), K160_v7 (row 10), v10qdm (row 12), v15h1850 (A31 gate-failed, no row), v16ws (bit-identical to v11kp), v12kpall (failed range check) [PREDICTIONS rows 9,10,12; EXPERIMENTS 12-12 11:32, 12-13 05:58, 12-11 09:15]
- 12-14 slot-end fallback: `native_K160_v17tilt_f64` (v14k + `tilt=1`, gate-failed), SHA-256 9d210a03…, expected 0.1053 (0.1046-0.1060) [PREDICTIONS row 15; HANDOFF 12-13 07:31]
- Field: KAIST 0.12458 (5 uploads, last 10-02); SajayR 0.11726 (3 uploads, rank 2, no code); plateau 0.100-0.111; 4 teams >= 0.110, 51 >= 0.105 [EXPERIMENTS 12-12 11:46; LESSONS F7]
- Our rank at 0.10490 was 53 of 435 (12-12); rank at 0.10524: number not found [EXPERIMENTS 12-12 11:46]
- Compliant teams reach 0.1074-0.1077 with 23-30 uploads; no public notebook reaches 0.105 within the rules [LESSONS F19]
- Board moved vs native 370 gain: centring 65 % (+0.00077 vs +0.0012), sat cells 95 % (+0.00144 vs +0.00152), v11kp 48 % (+0.00084 vs +0.00174). CLAUDE.md says "65-95 %"; v11kp is below that range [EXPERIMENTS 12-11 14:28; CLAUDE.md Validation]
- Board moves about as SSP3-7.0, about twice SSP1-2.6 [EXPERIMENTS 12-10 12:30]

## 2. What decides the score (metric, where the points are, ceilings, noise)
- Metric = region-wise nNSE, per cell bounded, 0 = per-cell temporal mean of truth; only cells with truth variance > 0 are scored [CLAUDE.md; Validation]
- Target is the expected index; averaging realizations is the lever: lite K=4 0.083 -> K=16 0.145 [LESSONS F1]
- Resolution: perfect-trend oracle +0.217 -> -0.404 when coarsened 2x and NN-upscaled; lite NN-upscaled file scored -0.496 [LESSONS F5; PREDICTIONS row 2]
- Native score ~0.7 of lite for the same emulator (370 0.174 vs 0.240; 126 0.039 vs 0.061) [LESSONS F13]
- Year 2100 has 364 days in the truth and is scored; saturated cells (GSL/SU/TR/FD/ID = 365) score ~1 only if exact incl. 364 in 2100 [LESSONS F3, F8]
- Calendar cells carry 54 % of GSL weight, 10 % TR, 2-3 % SU/FD/ID; FD/ID invalid on > half the land weight [LESSONS F12]
- After A14, saturated truth cells are predicted exact: GSL 2899/2899, SU 200/201, TR 582/582, FD 1663/1663, ID 1490/1490 (370); what remains +0.00002 / +0.00001 [EXPERIMENTS 12-10 12:30]
- Rain indices are ~0 or slightly negative natively (-0.006 to -0.017 each); rain-index ceiling ~0.004-0.036 (cubic) [LESSONS F12; EXPERIMENTS 12-11 21:00]
- Temperature indices carry the score; at native 370: WSDI 0.463, TR 0.390, TXx 0.314, SU 0.311, FD 0.217, TNn 0.204, ID 0.204, CSDI -0.001, GSL 0.617 (K=48 variant) [EXPERIMENTS 12-11 21:00]
- Truth year-to-year noise is white: AR(1) phi 0.00 to +0.13 (WSDI largest); noise of 86-yr mean 0.0115-0.0154 vs 0.0116 white [EXPERIMENTS 12-12 10:55]
- Our gap = per-cell 86-year offset (pool state + response), not year-to-year sampling noise (rain sampling noise <= 0.005 of variance) [EXPERIMENTS 12-11 21:01]
- Offset share of variance: rain 0.021-0.036; TXx/TNn/WSDI on 126 0.048 / 0.068 / 0.073 [EXPERIMENTS 12-11 21:01]
- Gap is diffuse: top-10 (region, index) pairs hold 8 %, top-30 18-20 % [EXPERIMENTS 12-12 17:58; CLAUDE.md Validation]
- Offsets grow with time: z2 1.4-3.0 early, 2.2-6.1 late (temperature) [EXPERIMENTS 12-12 11:10]
- North of 60 N: +-0.3 K multi-decadal internal variability in 30-yr means, ~0.005 of score, not a lever [LESSONS F17]
- Per-cell offsets are anti-correlated between hold-outs (370-126 -0.33 to -0.68) [EXPERIMENTS 12-11 10:50]
- Native ceiling (cubic residual): 0.197-0.200 (370), 0.060-0.062 (126); gap 0.016-0.019 / 0.019-0.021 -> board ceiling 0.114-0.116 [EXPERIMENTS 12-12 17:58]
- DISAGREEMENT on the ceiling: 12-10 oracle-template estimate put a perfect emulator at ~0.107, at most 0.11 on the board; 12-11/12-12 cubic estimate 0.114-0.116; first-difference estimate ~0.02 above us (~0.125, known too high); pass 6b proposer argues 0.125-0.13 (no run) [EXPERIMENTS 12-10 10:24, 12-11 21:00, 12-13 06:14]
- Board conversion factor used for the ceiling: 0.7 (12-11) vs 0.58 named the weakest part (12-12) [EXPERIMENTS 12-11 21:00, 12-12 18:37]
- Oracle templates (held-out run's own years) on lite: 370 +0.004 at best over ours (K=32 0.24477 vs 0.24089) [EXPERIMENTS 12-10 10:24]
- Warming path: 0.1 K error costs ~0.004 on a hold-out (curvature 0.36-0.44 per K^2); v7lin cost 0.0075-0.0077 on the board [PROBLEM 10 row 3; PREDICTIONS row 7]
- Board optimum of the path: 0 to 0.12 K below ours, not identifiable, not usable (N3) [PROBLEM 10 row 4; LESSONS M6]
- Driver LOSO GMST rmse 0.108 / 0.033 / 0.054 K (126 / 370 / 585); SSP2-4.5 path 288.64 / 289.05 / 289.24 K (2050 / 2075 / 2100) [EXPERIMENTS 12-11 21:02]
- Credible driver forms agree on the SSP2-4.5 path within 0.03 K [IDEAS C A30]
- SSP2-4.5 is interior in level, not in aerosols: from ~2045 cleaner than every training year at its level (sulphur 2.6-2.8 vs 12 and 7.8) [LESSONS F18]
- All SSPs branch from one 2014 state; residual correlation 0.25 / 0.22 in 2015, ~0 from 2016; `early=2` uses it [LESSONS F9; IDEAS A21]
- Build geometry: pool 308 years (hold-outs 223); build K=128 mean level distance 0.343 K (A28 text says 0.30 K: two numbers), K=160 0.406 K; hold-outs ~0.65 / 0.50 / 0.90 K [EXPERIMENTS 12-13 05:58, 12-12 10:32, 12-12 08:43; IDEAS A28]
- SSP2-4.5 build picks run cool late: T gap -0.26 K (K=128) / -0.31 K (K=160), rain -0.37 K; `tilt=1` removes it [IDEAS A37; EXPERIMENTS 12-13 07:31]
- In the build the pool is dense, so pick options acting at the pool edge (wscale) are no-ops on SSP2-4.5 [LESSONS 12-13; EXPERIMENTS 12-13 05:58]
- Pool start/size/fit weights trade 126 (wants more years) against 585 (wants near years); 370 flat [CLAUDE.md Validation; IDEAS A31-A33]
- Noise: lite ~0.001 on the sum of two hold-outs; native ~0.0005 [CLAUDE.md Validation]
- Placebo sd for a second predictor: 0.005 on 585, 0.0014 on 370 [IDEAS B1]
- Board spread between equally valid variants ~0.001-0.002 (graded R) [PROBLEM 10 row 8]
- Fast index engine = official code (0 diffs, 150 cells x 86 yrs); thresholds from packed hist differ in up to 2.6 % of WSDI member-years, score effect ~1e-6 [LESSONS F11; EXPERIMENTS 12-12 17:58]
- xclim CWD uses pr > 1 mm strict, CDD < 1, R10mm and SDII >= [LESSONS F11]
- CPU and GPU give scores equal to 5 decimals, arrays not bit-equal [EXPERIMENTS 12-12 08:46]

## 3. Reference numbers for gates (cfg of the best checked file)
- Best-file cfg (v11kp; v14k = same with K=160): K=128, K_ocean=8, spread, early=2, tlevel=5, amp=0.9, pr_clip=0, center=0.5, sat(gsl 0.5, su 0.1, tr 0.2, fd 0.1, id 0.1), qdm=0.8, K_pr=200 [CLAUDE.md Architecture]
- Lite reference (`qdm=0.8 Kp=200`): 0.24464 / 0.06346 / 0.28166; late window 0.08972 / 0.02326 / 0.10213 [CLAUDE.md Commands; cache/log_lcv_1213_ref18post.txt]
- Older lite lines: v7 settings 0.24089 / 0.06305 / 0.26522; `qdm=0.8` 0.24400 / 0.06311 / 0.28236 [CLAUDE.md Commands]
- Native reference (`K_pr=200` variant = v11kp cfg): 0.18127 / 0.04113 / 0.21639; late 0.05503 / 0.01184 / 0.06349 [EXPERIMENTS 12-12 08:43, 12-13 04:55]
- Native history: v7 0.17801 / 0.04005; v9sat 0.17953 / 0.04081 / 0.20971; +qdm 0.18081 / 0.04082 / 0.21655 [IDEAS A14, A16]
- No native hold-out exists for K=160 (v14k) [PREDICTIONS row 14]
- Current lite gate line (A36): 370+126 >= +0.001, neither below -0.0003, 585 not below -0.0005 [IDEAS A36]
- Native common gate: neither 370 nor 126 below by > 0.0002, sum >= +0.0005 (or +0.0007 in A41), 585 not below by > 0.0005, control/placebo gains < half [IDEAS A28, A41]
- Gate names the best checked file's cfg as reference and is written before the run [CLAUDE.md Validation]

## 4. Closed directions (idea -> number that closed it)
### Pool / templates
- Pool centring 0.5 (adopted): native +0.0012 / +0.0004, board +0.0008 [LESSONS F15; PREDICTIONS row 8]
- Centring above 0.5 natively (A11): 0.75 / 1.0 sums +0.0001 / -0.0003 [IDEAS A11]
- Centring at K=72 (A23): 0.75 / 1.0 sums 0.0000 / -0.0009 [IDEAS A23]
- Centring 0.4 / 0.6 on current base: -0.00022/-0.00005/+0.00007; +0.00017/-0.00001/-0.00005 [EXPERIMENTS 12-12 23:59]
- Spread centring (A19): native sum +0.0002 [IDEAS A19]
- Hist pool from 1850 (A31): native -0.00073 / +0.00112 / -0.00083 [IDEAS A31]
- Pool start 1976 / 1991 (A32): sum -0.00025 / -0.0013 on lite [IDEAS A32]
- Level-weighted fit (A33): 370+126 -0.0003 / -0.0008 / +0.0007 (needed +0.001) [IDEAS A33]
- Half mixture 1961+1850 pools (A34): 370+126 +0.00036 (needed +0.0005) [IDEAS A34]
- `hist=0` (no hist years): -0.00116 / -0.00401 / -0.00003 [EXPERIMENTS 12-13 00:49]
- Two-D picks by level + log sulphur (A5): 0.4: 0 / -0.0005 / -0.0001 [IDEAS A5]
- Picks per latitude band (A7): +0.00061, rotated control +0.00045 (74 %) [IDEAS A7]
- Balanced pick window `tilt` (A39): +0.00003 / -0.00020 / +0.00011; A42 mechanism test void at step 1 [IDEAS A39, A42]
- `wscale=1.5 wcand=1.74` (A41): native +0.00029 / +0.00002 / +0.00092 (line +0.0007); bit-identical build [IDEAS A41; LESSONS 12-13]
- `wscale=0.5 wcand=1.74`: -0.00003 / -0.00023 / +0.00274 [EXPERIMENTS 12-13 00:49]
- Same-year templates after 2016: native -0.0003 / -0.0001; `same=0.6,0.31` native -0.00018 / -0.00003 / +0.00008 [IDEAS C; A41]
- Templates from 1991 with fit from 1961 (in-base): 1961-1990 years are 0.20 % of build member-years [EXPERIMENTS 12-13 06:14]
- Volcanic-year exclusion: 0.23 % of build member-years [EXPERIMENTS 12-13 06:14]
- Distance-capped K(y): premise false, build N_eff 152 / 144 / 136 above every hold-out's [EXPERIMENTS 12-13 06:14]
- Calendar-time interior mix (pass 5 R1): z2 lower by 0.5 in 1 of 46 regions (10 needed) [EXPERIMENTS 12-12 17:58]
- Warming rate as pick coordinate: chance-level sign agreement 0.48-0.54 [EXPERIMENTS 12-12 17:58]
- Calendar era as pick coordinate (pass 4 #13): judged as A5 (0 / -0.0005 / -0.0001), not run [EXPERIMENTS 12-12 11:33]
- Shared per-cell offsets removed on fields: removal loses 0.011-0.027 [IDEAS C]
- Variance-reduction members (antithetic, moment matching, pair blends, surrogates, rain cross-pairing): sampling noise <= 0.005 of variance [IDEAS C pass 3]
### Response form
- Quadratic response: lite -0.0007 / -0.0008; again 0.24285 / 0.06206 / 0.27433 [IDEAS C; EXPERIMENTS 12-10 15:30]
- Land-mean temperature as level: lite 0 / -0.005 [IDEAS C]
- Spatial / seasonal smoothing of slopes: native +0.0002 at best [IDEAS C]
- Asymmetric spread: native +0.0002 (12-05); current base -0.00004 / -0.00001 / +0.00043 [IDEAS C; EXPERIMENTS 12-12 18:08]
- Half-year spread strength (A4h): (0,1) -0.0009 / 0 / -0.0009 [IDEAS A4h]
- `spread=0`: -0.00133 / -0.00003 / -0.00251 (spread response earns its place) [EXPERIMENTS 12-13 00:49]
- Spread slope clip `sclip=0.2` (A40): -0.00013 / 0 / -0.00015 [IDEAS A40]
- `amp` 0.85 / 0.95 / 1.0 (A35): best 0.95 sum +0.00041, 585 -0.0006 [IDEAS A35]
- Per-variable shift/spread strengths: cannot separate SU/ID, TR/FD; amp 0.8 lost natively [IDEAS C]
- `tlevel` 1 / 3 / 7: sums +0.00014 / +0.00001 / +0.00021 [EXPERIMENTS 12-12 23:59, 12-13 00:49]
- `gearly` 1 / 3: -0.00025/-0.00043/-0.00047; -0.00024/+0.00008/+0.00028 [EXPERIMENTS 12-12 23:59]
- Trained shared response network (A13): z2 worse (13.87 seed 0) / rotated maps as good [IDEAS A13]
- Two-band spread (7-day vs rest): 0.5 % of an sd at 0.34 K [IDEAS C]
- Sea-like cells as a class: 3-9 % of cells, already score higher [IDEAS C]
- Circulation-adjusted centring: psl PCs explain median 17 % [EXPERIMENTS 12-13 06:14]
- Two-scale centring, super-region amp/centring: inside closed families (A11, A23, A35, A36, A7) [EXPERIMENTS 12-13 06:14]
- Temperature order clamp (A37b): 0.00031 % of cell-days [IDEAS A37]
- Direct index regression (diagnostic only): lite 0.213 / 0.044, below emulator [IDEAS C]
### Rain
- QDM 0.8 (adopted A16): native +0.00128 / +0.00001 / +0.0068 [IDEAS A16]
- K_pr=200 (adopted A17): +0.00046 / +0.00031 / -0.00016 [IDEAS A17]
- `qdm=1.0` at K_pr 128/200/pool (A27): at or below 0.8 on all three [IDEAS A27]
- Rain from whole pool build (A22): R10mm land mean 17.956 below truth range 17.960-18.044 [IDEAS A22]
- 1850 years in rain pool (A24): lite 370 0.24357 vs 0.24487 [IDEAS A24]
- Rain centring per year (A18): control gains as much (+0.00046 vs +0.00048) [IDEAS A18]
- Time-constant rain centring (A26): with K_pr=200 +0.00015 / -0.00004 [IDEAS A26]
- Rain quantile slope smoothing / monthly blocks (A20): 0.18083-0.18075 vs 0.18081 [IDEAS A20]
- Donor rain members (A29): lite -0.011 to -0.035; small stores -0.026 [IDEAS A29]
- Mean-scaling rain `pr_clip=0.7`: native -0.0005 [IDEAS A16]
- CDD dry-all-year cells: 0 such cells [IDEAS C]
- CWD saturation pocket: no cell with CWD >= 100 every year [EXPERIMENTS 12-11 21:00]
- Wet-day trend of CDD/CWD/R10mm (A37d): oracle removal <= +0.0001 [IDEAS A37]
- R95p in East Antarctica "offset": artefact of zero-variance cells [EXPERIMENTS 12-12 11:46]
### Warming path / driver
- Lite forcing->GMST ridge without memory (B1): 126 rmse 0.71 K, nNSE -0.20 [LESSONS "did not work"]
- Linear driver: board 0.09508 vs 0.10262 [IDEAS C]
- Driver with hist weight 0.3: lite -0.0002 / +0.0023 / +0.0001, gain from left-out warm bias [IDEAS C]
- Mean of driver forms (A30): forms agree within 0.03 K [IDEAS C A30]
- Aerosol species BC / OC / split SO2 (A38): LOSO worse, path moves <= 0.017 K [IDEAS A38]
- Efficacy-split driver: LOSO 0.094 / 0.107 / 0.123 K vs 0.108 / 0.033 / 0.054; path moves 0.010 K [EXPERIMENTS 12-13 06:14]
- Path from the board: forbidden (N3) [IDEAS C]
### Saturated cells / calendar
- A14 saturated-cell rule (adopted): native +0.00152 / +0.00076, board +0.00144 [IDEAS A14]
- Looser limits (A15): sums -0.00003 / -0.00018 / -0.00007 [IDEAS A15]
- Per-(cell, year) snap to 365 incl. WSDI: <= 0 at every d (d=1 -0.0003 to -0.0004) [EXPERIMENTS 12-13 06:14]
- Zero-side mirror (pass 5 R4): oracle +0.00076 / +0.00006 / +0.00008, own-rate rule <= +0.00001 [EXPERIMENTS 12-12 17:58]
- Per-year zero-side snap: negative everywhere [EXPERIMENTS 12-13 06:14]
- Southern GSL offset: 0 of 12 southern regions consistent |z| > 2 [EXPERIMENTS 12-13 06:14]
- Thin entries flat zero: +0.0003 / -0.0002, no common rule [EXPERIMENTS 12-10 12:06]
- Smoothing predicted series: linear fit -0.0042 / -0.0027 [EXPERIMENTS 12-10 12:06]
- Padding 2100 to 365 days: lite 0.167 vs 0.232 [LESSONS M2]
### Members / K
- K 64..223, split counts: native within +-0.0005 [IDEAS C]
- K=96/72/48 (A28): K=96 +0.00028 / +0.00046 / +0.00026, mapped build K ~160, gain ~0.0001; lite K=96 -0.00011 / +0.00064 / +0.00006 [IDEAS A28, A36]
- K=160 build (v14k): no hold-out; board +0.00034 over v11kp [PREDICTIONS row 14]
- Month-recombined members (A25): bound +0.0002, parked [IDEAS A25]
### Second predictors
- Sulphur predictor (A2): native 585 +0.0002 (needed +0.0003), placebo seed +0.00035; current base `so2=0.5` 126 -0.022 [IDEAS A2; EXPERIMENTS 12-12 23:59]
- Slow-warming predictor (A1 / `slow=1`): native 370 -0.00005; lite current base +0.00022 / 0 / -0.00115 [IDEAS A1; EXPERIMENTS 12-12 23:59]
- Local aerosol predictor, fast/slow components: no gain on decadal means [LESSONS "did not work"]
- Ozone, land use, CO2 physiology, composition-weighted fit (pass 2 #6-9): not followed, judged below placebo spread [EXPERIMENTS 12-11 10:50]
### Other
- Pass 1 CDD exactness: 0 cells [EXPERIMENTS 12-11 08:37]
- Pass 4 slow-component and early/late tests: answered by white noise and z2 growth, no lever [EXPERIMENTS 12-12 11:10]
- Pass 4 robust fit, bagging, elevation, ratio shading, learned corrector: rejected on size; opposed finals against slot rule [EXPERIMENTS 12-12 11:33]
- Official path vs fast engine (pass 5 C5): identical to 7.3e-5 sd on lite stand-in [EXPERIMENTS 12-12 17:58]
- Board truth units differ (pass 5 R5): mostly killed by board/hold-out ratios [divergence_pass_5 R5]
- Block hold-outs inside one scenario: not built (leak) [IDEAS C]

- Pass 7 (12-13, idea session): 7a: the hold-out per-cell offset is edge extrapolation (sign flips SSP1-2.6 warm / SSP5-8.5 cold, grows late) plus noise; 2015-40 remainder at noise; no lever. Window scores: wscale 1.5 early 0/0/0, late +0.00017/0/+0.00066; K=48 vs 128 early -0.0006..-0.0001 (more members win in the interior), late +0.0008/+0.0018 [divergence_pass_7a; research/d7a_windows.py]
- Pass 7b: no fair +0.005 mechanism. Non-EV target: count indices only, about +0.0015 ideal; CSDI shrink x0.85 +0.00036/-0.00001/+0.00053 (below gate, closed). Aerosol fingerprint of offsets about 0.001 at most. Direct EV ceiling 0.112-0.117 with mean noise [divergence_pass_7b; research/d7b_*.py]
- Ceiling calibration per index (12-13 09:30, idea session): inconclusive. The truth-cubic ceiling is below our own score on the count/calendar indices (370: cubic 0.151 vs ours 0.181; GSL ratio 0.15), so it is no ceiling there; calibrating counts by max(cubic, ours) gives 0.114 / 0.120 / 0.127 (noise mean / 370 / 126). Whether 0.12 is reachable fairly stays open [research/d7_ceilcal.py]

- Pass 8a (audit, 12-13): v14k and v17tilt files clean; largest leftover about 1e-5 (hold-out truth ties from packing, 5 missed saturated cells, packed thresholds about 1e-6); fast engine = official code on synthetic edge cases (0 of 3,600 cells x 4 years differ) [divergence_pass_8a; research/d8a_*.py]
- Pass 8b (literature): no +0.01 lever. Temperature tail-quantile response killed by its free count: |slope| of standardized q0.99 tasmax median 0.016 sd/K (placebo 0.014), share >= 0.1 sd/K 4 % (tasmin 1 %) [research/d8b_tailcount.py]. Sub-monthly seasonal response: count passes (near-crossing RMS 0.082 vs placebo 0.042 K/K) but size about +0.0001-0.0003; queued as Q1 low priority [research/d8b_seasoncount.py]

- Pass 9b (unused freedoms, 12-13): none above noise; spare inference compute cannot change the expected index (exact expectation = sampling only, 0.001 bound). K=48/K=128 half mix of saved hold-out arrays (9 temperature indices): +0.00078 / -0.00022 / +0.00128 overall, but all from 2071-2100 (+0.0030 / -0.0005 / +0.0031); 2041-70 -0.00042 / -0.00066 / +0.00059: edge effect like wscale, killed [research/d9b_kmix.py]. Spread slopes on lite: 57-62 % of cell-months |t|<2 (noisy), but shrinking them is slope smoothing, closed 12-05 at native +0.0002 at best; not queued [research/d9b_sdslope.py]

- Pass 9a (build vs hold-out geometry, 12-13): the only signed mismatch is the build's one-sided cold late picks (gap -0.19..-0.26 K at K=128); hold-outs have it only in 370 2043-62 and 585 2040-58. tilt on those years (lite): +0.00017 / +0.00030, 126 -0.00020: lead, queued as Q2. In-sample driver lifts 126 lite 0.06346 -> 0.06773 (+0.0043): a large part of the 126 hold-out loss is its LOSO path error (+0.13 / +0.09 K warm), not the mapping; amp=1.0 still loses with the in-sample driver (0.06748), so amp=0.9 is not a path artefact. SSP2-4.5 path moves +0.08 K when 126 leaves the driver fit (risk, not a lever) [divergence_pass_9a; research/d9a_*.py]

- Pass 10b (12-13): 75 closed lite options re-scored on the d9a build-like years with random-year and calendar-shift placebos: 0 flips beyond the random placebo (chance 0.44), 1 under the shift placebo (tilt, chance 0.97). tilt 370 +0.00017 is at the 87th percentile of random year sets; 585 +0.00030 at the 100th. Every option that warms late mapped temperatures (tilt, amp 1.0, tlevel 1, gp05, linear driver) gains on build-like years; all but tilt lose on 126 or the whole run. qdm 0.8 scores about 0 on build-like years, so build-like reweighting is a second view, never the gate [divergence_pass_10b; research/d10b_*.py]

- Pass 10a (warming path, 12-13): SSP2-4.5 path error budget about 0.03 K rms (bootstrap 0.017-0.021 K to 2075, 0.041 K at 2100; 7 equally good driver structures agree within 0.010-0.014 K), worth about 0.0004, at most 0.001; direction not identifiable from training data. Loss is quadratic in path error (0.35-0.45 per K^2). Two-box driver taus (4, 250) on lite: 126 0.06642 (+0.0030), 585 0.28119 (-0.0005), both as predicted; moves the build path <= 0.004 K (no board gain), halves the path's dependence on 126. Killed: shared cross-run residual, neighbour-residual interpolation, AR(1) fit, path-uncertainty averaging; jackknife-cooled path forbidden (N3). The lens is closed [divergence_pass_10a; research/d10a_*.py; cache/log_lcv_1213_d10a_taus4_250*.txt]
- Harness note (not a lever): with the two-box driver the 126 hold-out loses about 70 % of its own path error, so it would judge mapping options more fairly; not adopted mid-gate (A47 runs on the current harness)

- Pass 11a (negative pairs, 12-13): below-zero pairs cost -0.0039 / -0.0123 / -0.0028 (370/126/585); the 126 temperature part is its LOSO path error. 159 of 651 pairs negative on all three (150 rain, 8 CSDI, FD SAH), but their gap to the cubic ceiling is only +0.0022..+0.0030 (most sit near the -1/86 floor of a perfect EV prediction); offsets keep one sign in 8 of 159 pairs (40 expected if independent) and are anti-correlated across hold-outs (rain 370/126 -0.76): the held-out run's own decadal anomaly. Australian rain = realization noise. Six fixes all below 0.0005 or closed; lens closed [divergence_pass_11a; research/d11a_*.py]

- Pass 11b (fresh eyes, no history, 30 ideas, 12-13): top 6 all closed by numbers. 0 degC pin (pass 1, never counted): lite tasmax spike at 273.15 only 1.6x neighbouring bins (83N, mostly ocean); native polar ID/FD offsets flip sign between hold-outs north of 60N (126 +0.18 / 585 -0.14 sd ID) = path/edge pattern, not a pin; Antarctica consistent but -0.005..-0.036 sd (about 1e-4 of variance) [research/d11b_pin.py]. Shared start-state residual: 10a/11a (anti-correlated offsets); CDD saturation: 0 cells (12-11, 8a); in-base threshold bias: 4 % early hist picks, 0 after 2045 (9a); amp re-tune: loses with in-sample driver (9a); tas used and 364-day years excluded (8a) [divergence_pass_11b]
- **Stop rule met 12-13 (idea session):** passes 10 and 11 in a row with no survivor (pass 9 gave Q2 = A47, running). Out of ideas above native noise under the current evidence

- **Pass 12 (idea session, 12-13 16:31 IST), lens = uncovered cells of the problem (12a) and code mechanics line by line (12b): no survivor.** 12a: index-specific shape part of the per-cell offset is anti-correlated across hold-outs for all 8 temperature indices (whole -0.47..+0.01), first factor holds 41-53 % (field-mean, centring covers it); terrain proxy |r| <= 0.18, sign never agrees on all three (elevation lens closed); cells valid in only some truths carry 2.2-2.6 % of weight, mostly SU 370 -0.00057, zero-side family (closed) [research_notes/divergence_pass_12a/d12a_*_out.txt]. 12b: official index/metric code and ours match step by step; spread refit on residual about the fitted mean -0.00021/+0.00004/-0.00028 lite, spread on within-month part only -0.00002/-0.00003/-0.00013 (both closed); Rx5day year seam, float16 rain flips, GSL edges < 1e-5 [research_notes/divergence_pass_12b/log_sdresid.txt, log_asplit.txt]. Process note: the 10 smallest regions hold 7.4 % of cells and 21.7 % of weight; index deltas within a variable correlate 0.3-0.55, so gate noise is ~1.2x the independent-index value.

- **Pass 13 (idea session, 12-14 00:32 IST): no survivor.** 13a stacking of sub-noise options: stack without tilt passes lite (+0.00139 on 370+126) but 62 % is `same` (native-lost); without `same` +0.00051; on top of tilt +0.00081, below line; effects add within 4e-5 [research_notes/divergence_pass_13a]. 13b per-family split of 337 lite lines: only `wscale=0.5 wcand=1.74` on the temperature picks qualified; K=128 lite +0.00072/+0.00040/+0.00234, changes the SSP2-4.5 build picks (71 % of years at K=160, late gap -0.31 -> -0.24 K); **at the build's K=160 it fails its pre-written check: +0.00040/-0.00065/+0.00231 (ref 0.24478/0.06408/0.28162)**, the 126 gain reverses with K [cache/log_lcv_1214_k160*.txt, research_notes/divergence_pass_13b/k160_rule.txt]. Passes 10-13: four in a row with no survivor.

- `wscale=1.5 wcand=1.74` (A41) leaves the SSP2-4.5 build picks identical to plain picks at K=128 and K=160 (100 % of years): a build no-op, whatever its hold-out gains [research_notes/divergence_pass_13b/build_picks_ws15.py, 12-14 01:55 IST]. Board transfer: v17tilt -0.00059 on the board against +0.00031 / -0.00036 / +0.00020 natively (370 / 126 / 585), the first board result of four that did not move with SSP3-7.0 [runner 12-14 01:49; information, not a selection signal, N3].

- **Workflow 12-14 (idea session, 7 agents, 08:53-09:22 IST; research_notes/workflow_1214/):** 9 proposals, 0 survive the adversarial verifier (V_verdicts.md). Audit findings that hold: (E2) over six native uploads the board delta is best predicted by the sum of the native SSP3-7.0 and SSP1-2.6 deltas (slope 0.51, r 0.91, LOO rmse 0.00038) vs SSP3-7.0 alone (LOO 0.00051); SSP5-8.5 does not predict (r 0.47); native hold-outs are deterministic, so '0.0005 native noise' is a judgement, the real uncertainty is the ~0.0004 transfer residual; gates had power only where 370+126 >= +0.0015. (E3) the board EV ceiling range that fits all records is ~0.112-0.125, not 0.114-0.116. A48 first hold-out: mix 370 -0.00021 (1850 pool at K=160 -0.00108), pool errors correlate 0.999 [research/d14_mix_score.py].

- Share sweep on saved native arrays (idea session 12-14 22:25, rule written first, `research_notes/d15_share/`): three-hold-out sums against K=160: 1961/1850 at 1/2 +0.00126 (v19mix), 2/3-1/3 +0.00124, 1/3-2/3 +0.00090, 1/4-3/4 +0.00058, 1850 alone -0.00093; with the tilt procedure: thirds +0.00140, 1850/tilt halves +0.00143, 1961/tilt halves +0.00022. Nothing beats v19mix by native noise 0.0005; the half share sits on a flat top. No queue row.
## 5. Open or untested
- A43 `qeps` 0.05 / 0.3, A44 `tasder`, A45 `srcfx` (+ placebo), A46 counts (persistence, dry/wet slope): gates written 12-13 08:16, lite runs in progress, no result recorded (small-store K=16 smoke logs only) [IDEAS A43-A46; HANDOFF 12-13 08:20]
- A passer of A43-A45 needs native 370 + 126 on 12-14 and a build by 12-15 ~15:30 IST [HANDOFF 12-13 08:20]
- A6 fixed-share mixture: parked ("nothing worth mixing"); A34 used it and closed [IDEAS A6]
- A8 rain from all templates, monthly QDM, 256 members: parked [IDEAS A8]
- A25 month-recombined members: parked below noise [IDEAS A25]
- A9 base with every gate-passed option: = v11kp cfg [IDEAS A9]
- B2 bootstrap comparison, B3 upload script, B4 write-up (top 6 only), B5 reproducibility timing, B6 shorten CLAUDE.md: deferred [IDEAS B]
- Pass 1 untested (no recorded result found): 0 degC pinning (ID/FD/TXx slope test), forcing-mixture driver cross-check, picks stratified by run segment, empirical-Bayes rain shrinkage, separate templates per temperature variable, leave-year-out hist calibration of WSDI/CSDI/R95p [climx_divergent_ideas.md 3; grep EXPERIMENTS]
- Pass 1 exactness audit of the build file (not the hold-outs): number not found [climx_divergent_ideas.md 6]
- Pass 2 untested: index-aware rain knots (#5), interannual-band spread (#4), sharper seasonal response (#12), temperature QDM (#16, "not built" after asym flat), forced-only template label (#15) [divergence_pass_2 3; EXPERIMENTS 12-12 18:08]
- Pass 3 untested: band-wise K by repeats (bounded < 0.0003 by argument), R95p drizzle regime (#12, overlaps A43) [EXPERIMENTS 12-11 21:01]
- Pass 4 untested diagnostics: white-noise split oracle (#3), level-band-out (#4), late-hist fold (#5), scenario jackknife (#6), pool bootstrap of the build (#7), common-forcing window check (#8), leverage-complete sampling (#9), ocean cells as validation (#10) [EXPERIMENTS 12-12 11:10, 11:33]
- Pass 6a untested: drift nuisance term (#9), exactness ledger (#12), TNn/TXx guard (#13), 2100 bound audit (#15) [divergence_pass_6a 3]
- Pass 6b untested: SE-weighted spread-slope shrinkage (#6), month-specific warming lag (#14), `early` shift on the spread (#19, needs one code read) [divergence_pass_6b 3]
- Native size of the packed-threshold difference (WSDI/CSDI/R95p): not measured [EXPERIMENTS 12-12 17:58]
- Native rate of tasmax < tas / tasmin > tas: not measured [EXPERIMENTS 12-13 01:25]
- Effect of the SSP2-4.5 pick gap (tilt) on the board: untestable on hold-outs; row 15 would measure it [PREDICTIONS row 15]
- How SajayR (0.11726) and KAIST (0.1246) exceed our ceiling: unknown; options (a) realization info, (b) pre-10-15 index methods, (c) our ceiling wrong [EXPERIMENTS 12-12 18:37]
- Register row 4 (path optimum 0..-0.12 K): R, not usable [PROBLEM 10]
- Register row 5 (LOSO right): J for second predictors [PROBLEM 10]
- Register row 6 (at EV ceiling, nothing above 0.105 fairly): J, open (v14k already 0.10524) [PROBLEM 10]
- Register row 7 (teams at 0.105-0.108 use blends): J [PROBLEM 10]
- Register row 8 (top margins are selection): R, open [PROBLEM 10]
- Register row 10 (excess offset is internal variability): T north of 60 N, J elsewhere, open [PROBLEM 10]

## 6. Hard limits
- N1: daily fields -> official index code -> unweighted mean over realizations of one emulator; no per-cell correction or blending of index maps [RULES N1]
- N1b: no model that outputs annual index maps, even as a component; index-level fits only as diagnostics in `research/` [RULES N1b]
- N2: no CMIP6 data or models pretrained on climate/weather data [RULES N2]
- N3: no fitting to the leaderboard; every value justifiable from training data; board only chooses between code-built candidates [RULES N3]
- Warming path closed for uploads except via common gate + user's yes, never using the board's hint [IDEAS C A30; RULES]
- One submission per day (resets 05:30 IST); deadline 2026-12-15 10:59 UTC (16:29 IST); up to 2 finals; public board is final [HANDOFF top]
- Upload only with a ledger row, file checks, blind review and the user's yes [CLAUDE.md Commands; RULES]
- Slots only for gate-passed files; no plain draws unless the user asks (12-12 "No, hold the slot"; 12-13 01:15 "option A") [CLAUDE.md Rules; HANDOFF 12-13 01:15]
- Standing slot-end authorization: ~30 min before a slot is lost, upload the best checked file not yet uploaded (user goal 12-13 ~01:35) [HANDOFF 12-13 01:41]
- A pick option must change the SSP2-4.5 picks offline before any build [LESSONS 12-13]
- Builds by Opus from a written plan; test lite -> small-store dry run -> Kaggle GPU [CLAUDE.md Rules]
- Laptop: one light background job; full-res work on private Kaggle kernels [CLAUDE.md Rules]

- **A47 verdict (12-13 23:08 IST, all 6 runs; `research/a47_score.py`; logs `cache/v27{a,b,c}{0,1}`)**: PASS by the written gate, with thin margins. ssp126 K=160 0.04133 -> tilt 0.04097, whole -0.00036 (condition (2) line -0.0004: pass by 0.00004; 2041-70 -0.00022, 2015-40 -0.00003; no late-like years). (1) late-like 370+585 +0.00029 >= +0.0002; (3) whole 370+585 +0.00051; (4) both above placebo p80 (ranks 0.87, 0.985). Sum of the three whole-run deltas +0.00015, below native noise 0.0005. v27c1 ran on GPU 21:48-22:08 IST after 7.7 h queued. Next: blind review of `subs/native_K160_v17tilt_f64.parquet` before the 04:45 IST 12-14 upload.

- **Upload 12-14 01:49 IST: `subs/native_K160_v17tilt_f64.parquet`** (SHA-256 9d210a035cd340e18be7a7696a80b53d9883e996d1c2dd28d1eac0cbe1fcc155, ref 59827180): public **0.10465**. Below v14k (0.10524) by 0.00059; ledger row 15 expected 0.1053, range 0.1046-0.1060. Uploaded 3 h before the 04:45 slot-end time because the file had passed A47 and the blind review and nothing else could arrive for this slot. CPU cross-check of v27c1 (`cache/v27c1cpu`): ssp126 tilt 0.04097, equal to the GPU run. Board best stays v14k 0.10524; finals by score: v14k, v11kp 0.10490. Lesson candidate: a gate passed with every delta under native noise (three whole-run deltas sum +0.00015) gave a board loss of 0.0006; tilt is closed. One slot left: 12-15 before 16:29 IST, nothing gated.

- **Slot count corrected (12-14 01:52 IST):** slots are UTC days (reset 05:30 IST). The 01:49 IST upload used UTC 12-13. **Two slots remain:** UTC 12-14 (until 05:30 IST 12-15) and UTC 12-15 (05:30 IST to the 16:29 IST deadline). Timers: 04:45 IST 12-15 and 15:45 IST 12-15. Fallback for the first: ledger row 16 (v15h1850). Fallback for the last: not chosen.

- **`native_K160_v18h1850` built and checked (12-14 06:39 IST; build `climx-emu-b18`, GPU, 05:41-06:38; log `cache/b18`, checks `cache/log_check_b18.txt` against v14k)**: pool 419 years (hist 1850-2013), land T K=160 `|dg|` mean 0.405 max 0.958, 291 templates; rain K=200 `|dg|` 0.495, 319 templates. 4,755,456 rows, order right, finite, `check_submission` passed, all 15 land means inside the range of the three truths; shifts against v14k are small (largest late: R95p +0.23, WSDI -0.15 early). float32 SHA-256 3e25b48785b482d39009cde37156d16040088fdab0e8bcc50c17824d30bf7188; **upload copy `subs/native_K160_v18h1850_f64.parquet` SHA-256 0c9a697db9a58799b4a39100412fe390f2b54c63972c3788323c37784d0b93ff**. Ledger row 17, expected 0.1050 (0.1043-0.1057). Plain draw for the last slot; no gate.

- **Upload 12-14 07:08 IST: `subs/native_K160_v18h1850_f64.parquet`** (SHA-256 0c9a697d…0b93ff, ref 59839303): public **0.10508**, -0.00016 against v14k 0.10524 (row 17 expected 0.1050). Uploaded in the UTC 12-14 slot, 22 h before its slot-end time, because no gated file can arrive (idea session, passes 10-13 empty) and an early upload cannot be lost to a sleeping laptop. Board best stays v14k; finals by score: v14k 0.10524, v18h1850 0.10508 (v11kp 0.10490 third). **One slot left: UTC 12-15, 05:30 to 16:29 IST 12-15**; fallback row 16 (v15h1850), timer 15:45 IST.
- A48 (half-share mixture of the 1961 and 1850 pools, K=160), native 12-14 14:04: -0.00021 / +0.00125 / +0.00022 on 370 / 126 / 585; gate missed by 0.00001 on 370; three-sum +0.00126 [research/a48_score.py, cache/v28a/b/c].
- A49 (center_sd=0.5 + K_pr=256 on v14k), native 12-15: +0.00032 / -0.00007 / +0.00002 on 370 / 126 / 585, gate missed, closed [cache/v29a/b/c]. Last-slot rule selects v19mix.
- A50 (v19mix + center_sd=0.5 + K_pr=256 on both sides), native 12-15: -0.00018 / +0.00139 / +0.00024, three-sum +0.00145, +0.00019 over v19mix, written line +0.00156 missed, closed [research/a50_score.py].
- Board 12-15 10:36 IST: v19mix (A48 mixture file) 0.10526, ref 59902531; our best, +0.00002 over v14k and +0.00010 over the mean of its two halves [EXPERIMENTS.md 12-15 10:36]. Last slot used.
