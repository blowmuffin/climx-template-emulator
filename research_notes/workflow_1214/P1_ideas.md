# P1: attack on the weak conclusions (workflow 12-14, proposer P1)

Written 12-14, about 09:30 IST. Read-only except this file. Three small local Python runs used cached arrays only (`cache/v23a`, `v23b`, `v19c` hold-out truth and prediction arrays, and the `subs/*.parquet` build files at stride-3 land cells). The scripts are in the session scratchpad (`p1_ceil2100.py`, `p1_countgap.py`, `p1_countband.py`, `p1_ceil245.py`, `p1_boardnoise.py`, `p1_rough.py`). Every number below comes from those runs. No GPU, no Kaggle.

## Verdict
No fair idea worth a GPU hour by 03:00 IST 12-15. Two weak conclusions are now settled by numbers:
- **The ceiling (W1, W19, W23).** With a year-2100 dummy the cubic ceiling is valid on every index. The board ceiling is 0.116-0.119.
- **Board deltas are measurements, not luck (W2, W3, W9, W13-W16).** A board delta between two of our files has a truth-realization sd of only 0.0001-0.00026. The 0.0004-0.0006 residual is a systematic error in carrying hold-out results to the board, not noise.

Together these say three things:
- First prize is out of reach by fair means.
- Our fair headroom is about 0.011-0.014, spread over many cells and indices.
- No native gate with a line below about 0.001 can tell the sign of a board change.

## 1. Ceiling with a year-2100 dummy (settles W1, W19, W23). Done, no GPU
- **Mechanism.** The truth-cubic ceiling fell below our own score on the count and calendar indices only because a cubic cannot fit the 364-day year 2100. Add one regressor, 1[2100], and correct the degrees of freedom to 86/81. With that, the ceiling sits at or above our score on every index. For GSL it goes from 0.098 to 0.627 (ours 0.618). It replaces the max(cubic, ours) patch used in d7_ceilcal.
- **Native ceiling (stride 3), ours / cubic / cubic+2100:**
  - 370: 0.18121 / 0.15060 / 0.19737
  - 126: 0.04112 / 0.01503 / 0.06053
  - 585: 0.21650 / 0.19812 / 0.24448
  - Gaps: **0.0162 / 0.0194 / 0.0280**.
- **Board ceiling.** I re-ran d7_ceilcal's formula on v14k with the corrected noise:
  - Formula value: 0.1297 with all-scenario noise, 0.1357 with the 126+370 noise, 0.1496 with 370 noise alone.
  - Our efficiency (ours/formula) is 0.786 on 370, 0.776 on 585 and 0.429 on 126.
  - The 126+370 noise choice reproduces our board score: 0.10524 / 0.13574 = 0.775, the same efficiency as 370 and 585.
  - With that noise, the ceiling/formula ratio (0.856 on 370, 0.876 on 585) gives a **board EV ceiling of 0.116-0.119**. The per-index calibrated median over the noise choices is 0.112-0.129.
- **What it means.**
  - SajayR (0.117) is at the fair ceiling. KAIST (0.1246) is at least 0.006 above it.
  - Our gap is 0.011-0.014, diffuse, and mostly per-cell offset plus trend. Per-cell offsets are anti-correlated across hold-outs: 370-126 is -0.67 for TXx, -0.54 TNn, -0.50 WSDI and -0.46 to -0.53 for rain.
  - The 12-13 stop rule describes the problem, not only our search.
- **Rule check.** Diagnostic only (N1b). Nothing a submission reads.
- **Board gain.** 0 directly. It saves GPU hours.

## 2. Board deltas between our files are precise; the transfer residual is systematic (settles W2, W3, W9, W13-W16). Done, no GPU
- **Method.**
  - Write the board truth as EV + eps.
  - The random part of score(A) - score(B) is the region-weighted sum of -2 * mean_t(d * eps) / V, with d = A - B.
  - eps comes from the dummy-cubic residuals of the three hold-out truths. Years are permuted and space is kept, so the spatial correlation is real; 120 draws.
  - I cross-checked with a full nonlinear Monte Carlo of the per-cell nNSE, with truth = midpoint of the pair + eps (30 draws).
- **Noise sd of the board delta against v14k (z = observed board delta / sd):**

  | file | board delta | linear sd | z | nonlinear sd |
  |---|---|---|---|---|
  | v11kp | -0.00034 | 0.00010 | -3.6 | 0.00014 |
  | v17tilt | -0.00059 | 0.00021 | -2.8 | 0.00026 |
  | v18h1850 | -0.00016 | 0.00012 | -1.4 | 0.00012 |
  | v9sat | -0.00118 | 0.00022 | | |
  | v7 | -0.00262 | 0.00022 | | |
  | v3 | -0.00339 | 0.00025 | | |
  | v7lin | -0.01016 | 0.00028 | | |
- **Consequences.**
  - (a) **W9 is false.** Near-equivalent variants differ on the board by real expected effects on this truth, not by draw luck. Best-of-30 luck at sd 0.0002 is about +0.0004, so selection cannot explain 0.1075 teams with 23-30 uploads. Probing the warming path against the board can explain them (worth up to +0.004, forbidden for us by N3).
  - (b) **The transfer residual is not noise.** v17tilt (+0.00031 / -0.00036 / +0.00020 natively, -0.00059 on the board) and v11kp's 48 % transfer show that hold-out-to-build geometry differs systematically. W2 and W14 are false as stated: changes below about 0.001 natively have **no known board sign**, and averaging more native hold-outs will not fix that.
  - (c) **W15 is false.** A plain redraw of v14k's cfg would land within 0.0002 of 0.10524. A last-slot upload has value only if its expectation differs.
- **Rule warning (N3).** The board says three things: K=160 beats K=128 (z -3.6), warmer late picks lose (z -2.8), and the 1850 pool is slightly worse. These are real facts about this truth. Building K=200, or a cooler pick rule, *because of them* would be fitting to the board. Only a training-justified reason may use them.
- **Kill test for this claim, if anyone doubts it.** Run the same Monte Carlo on one native hold-out pair with saved arrays. If the realization sd there is also 0.0001-0.0003, the 0.0005 "native noise" of CLAUDE.md is transfer error and not noise (W3, W18). 5 min of CPU.

## 3. Year-to-year sampling noise (W12): checked; it stands
- Smoothing our hold-out predictions with cubic + 2100 (diagnostic only, forbidden as a method by N1) **loses**: -0.00042 / -0.00029 / -0.00003.
- The rough part of our series is dominated by 2015 and 2016, the shared 2014 state used by `early=2`: 30-47x the mean power in 2015, 1.5-9.6x in 2016.
- The remaining rough part has lag-1 autocorrelation 0.3-0.75, so it is real, not white sampling noise.
- **Trap to avoid.** A pseudo-truth "smooth(v14k)" says the rough part costs 0.018. That number is an artefact of the 2015-16 signal. Do not cite it.
- Variance reduction stays closed.

## 4. Count indices by truth-mean band (W7, part): no new lever
- Cells whose truth mean is at most 1 day are over-predicted on all three hold-outs. Signed cost in units of the land-weighted R² of each index:
  - SU: +0.0084 / +0.0019 / +0.0965
  - TR: +0.0043 / +0.0041 / +0.0208
  - CSDI: +0.029 / +0.006 / +0.025
- In nNSE over the 15 indices this is about 0.0003-0.0006 per hold-out. That matches the closed zero-side oracle (pass 5 R4: +0.00076 at best), so the family stays closed.
- The middle band (60-305 days) holds most of the count cost, and its sign flips between hold-outs. That is edge extrapolation, as on record.

## 5. Not worth testing (blunt)
- **W4/W5** (re-judge amp, tlevel and pool start with the two-box harness): all candidates are at most +0.0005 natively. By item 2, their board sign is unknown. No.
- **W6** (K): the board already measured K=160 against K=128 at z -3.6. Any further K change chosen from that is N3.
- **W7/W8/W10** (aerosol offset, path structure): pass 7b bounded the aerosol fingerprint at about 0.001. Path forms agree within 0.03 K. The 126 LOSO path error has an edge sign, and SSP2-4.5 is interior. A cheap, training-only, decisive test does not exist before 03:00.
- **W21** (temperature QDM / intercept shrinkage): no lite result exists. It cannot pass lite, then dry run, then native, then build by 03:00 with a positive sign it could trust (item 2 b).

## Last-slot consequence (decision, not a lever)
- The final score is the best of the selected uploads, so any last-slot file can only add.
- By item 2, its board delta is a real effect measured to about 0.0002, but our prediction of that delta from native runs has an error of about 0.0005.
- Pick the candidate with the largest *training-justified* expected delta (A48 or A49 by their written gates). Do not pick a same-cfg redraw.
- Expected gain over v14k is about +0.0001 to +0.0002 either way. No path to first place exists within the rules.
