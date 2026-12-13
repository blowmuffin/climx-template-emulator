# Divergence pass 10a (blind proposer, lens: the SSP2-4.5 warming path itself), 2026-12-13 09:48 IST

Read: src/driver.py, research/d9a_insample.py, research/driver_{forms,variants,boot,ch4}.py headers, FACTS.md, IDEAS.md (driver rows, A30, A38, C table), RULES.md path rule, divergence_pass_9a/ideas.md, ban lists of passes 2-9 (grep on driver/path). Not read: HANDOFF, plans, reports, LESSONS.
Scripts (diagnostic only, nothing a submission reads): `research/d10a_path.py` (13 s: driver variants, LOSO by period, 245 path moves, GLS, run residuals, residual-correction LOSO), `research/d10a_jack.py` (jackknife moves of the 245 path per variant, box weights, forcing bracket), `research/d10a_boot.py` (block-bootstrap path sd, base vs two-box), `research/d10a_taus.py` (runs lite_cv.py unchanged with driver box time scales from `D10A_TAUS`, default 4,250). Logs: `cache/log_lcv_1213_d10a_taus4_250.txt` (126), `..._585.txt` (585).

## 1. Measurements

Periods are 2015-44 / 2045-72 / 2073-2100. LOSO error = driver prediction minus the held-out run's 21-yr running-mean GMST.

**(1) LOSO error by period, build driver:** 126 -0.008 / **+0.127 / +0.085**; 370 +0.022 / +0.015 / +0.006; 585 -0.071 / -0.006 / +0.003 K (rmse 0.108 / 0.033 / 0.054).
- Noise floor of the reference itself: annual residual sd 0.14-0.16 K, lag-1 0.39-0.46, so the 21-yr mean of one realization has sd of about 0.05 K. The 370 and 585 errors sit at that floor. Only 126 mid-century (2.4 sd) is clearly structural.
- Why 126 is bad: without 126 the NNLS fit collapses to one 8-yr box, q = [0, 0.41, 0, 0, 0]. The fit loses its slow (500-yr) and fast (2-yr) parts and over-warms the low-forcing plateau. With 126 in the fit, q = [0.26, 0.07, 0, 0, 0.32].
- **SSP2-4.5 is interior in forcing space.**
  - GHG forcing of 245: 3.54 / 4.51 / 5.01 W m-2, between 126 (3.35 / 3.52 / 3.20) and 370 (3.68 / 5.34 / 7.03).
  - SO2 ratio of 245: 8.7 / 3.4 / 2.6, between 126 (8.9 / 2.4 / 1.4) and 585 (12.1 / 7.7 / 5.3).
  - The closest proxy for an interior case is 370, which is interior in level. Its errors are at the noise floor (<= 0.02 K).
  - The interior error of 245 should therefore be well below 126's edge error. The +0.08 K move when 126 leaves measures how much 126 pins the low end. It is not an error estimate for an interpolation that has 126 in the fit.

**(2) Path spread across defensible variants** (245 minus build, by period; LOSO rmse 126 / 370 / 585):

| variant | LOSO rmse | 245 - build (K) |
|---|---|---|
| build (taus 2,8,30,120,500, quad, ghg form, w_hist 1) | 0.108 / 0.033 / 0.054 | 0 |
| taus 4,30,300 | 0.079 / 0.033 / 0.059 | -0.004 / +0.004 / -0.001 |
| taus 4,250 (two boxes) | 0.078 / 0.034 / 0.059 | -0.004 / +0.004 / -0.001 |
| taus 1,10,100,1000 | 0.130 / 0.032 / 0.051 | +0.002 / -0.001 / 0.000 |
| taus dense (10) / no 500 | 0.108 / 0.032-0.033 / 0.052-0.055 | <= 0.002 |
| GLS AR(1) rho 0.3 / 0.6 | 0.103 / 0.032 / 0.053; 0.099 / 0.032 / 0.059 | <= 0.011 |
| co2 form | 0.138 / 0.040 / 0.076 | <= 0.009 |
| w_hist 0.3 / 3 | 0.084 / 0.061 / 0.051; 0.119 / 0.030 / 0.065 | -0.017 mid; +0.025 mid |
| no quad | 0.278 / 0.069 / 0.147 | +0.08 / +0.10 / +0.10 (excluded, as on the board) |

- The 7 variants within 15 % of the build's LOSO rmse on all three hold-outs agree on the 245 path within **0.010-0.014 K**. Their mean minus the build is at most 0.003 K.
- Block-bootstrap sd of the 245 path (parameter noise from internal variability) is 0.021 / 0.017 / 0.018 / 0.041 K in 2030 / 2050 / 2075 / 2100. The two-box driver gives the same.
- Jackknife moves of 245 (fit without one SSP):

| driver | without 126 | without 370 | without 585 |
|---|---|---|---|
| build | +0.002 / +0.078 / +0.087 | <= 0.008 | <= 0.009 |
| two-box | +0.011 / +0.039 / +0.057 | <= 0.008 | <= 0.014 |

  The two-box driver halves the dependence on 126 and leaves the full-fit path where it is.

**(3) Internal variability in the target.**
- Cross-run correlation of the build-fit residuals 2017-2100: annual -0.17..-0.06, 11-yr means -0.14..+0.11.
- The 3-run mean ("common", that is solar, volcanic background and branch state) residual by decade is +0.049 / -0.037 / +0.025 / -0.027 / -0.005 / -0.006 / -0.018 / -0.023 / +0.097 K. Every value is inside 1-2 SE (0.035-0.061).
- Adding the training runs' mean 21-yr residual to the LOSO path makes 370 worse (0.033 -> 0.042) and 585 worse (0.052 -> 0.064); 126 improves a little (0.107 -> 0.101).
- So beyond the 2-year `early` term there is no shared signal. A GLS fit moves the path by <= 0.011 K.
- The hist residual is -0.069 K in 1961-90 and -0.031 K in 1991-2014. These are volcanic years missing from the forcing file. They are absorbed by the intercept and the templates' `tlevel`, and they do not reach the SSP years.

**(4) Expected vs single path.** The path uncertainty is sigma of about 0.02-0.03 K. A Jensen term of 0.5 f'' sigma^2 is under 1e-3 day on any count index, far below the 0.34 K pick distance and the amp-shrunk mapping. Nothing to do. (Level-jitter members, pass 2 #14, killed by arithmetic.)

**(5) Local vs global.** The land-mean level is closed (lite 0 / -0.005). Band-wise selection, A7, failed its control. Nothing in this lens reopens them: the path issue is global and below 0.03 K.

**Score scale, checked this pass.**
- Two-box driver on lite, best-file cfg: **126 0.06642 vs 0.06346 (+0.0030)** and **585 0.28119 vs 0.28166 (-0.0005)**. 370 was not run: its LOSO path is within 0.004 K of the build driver.
- The quadratic model predicted these from the path errors before the run: 126 about +0.0028 (0.4 per K^2 times the change of the squared mid/late errors), and 585 slightly negative (its early error -0.071 -> -0.079).
- So the 0.0043-per-0.1 K figure transfers as a **quadratic** loss of about 0.35-0.45 per K^2 on the hold-out path error, not as a linear rate.

**Error budget of the SSP2-4.5 forced path:**
- Parameter noise: 0.02 K (0.04 K at 2100).
- Structure: <= 0.014 K.
- Interior interpolation: <= 0.02 K (370 LOSO at the noise floor).
- Total: rms about 0.03 K, expected loss 0.4 x 0.03^2 = **0.0004**. With a board curvature up to 1 per K^2, at most 0.001.
- The unpredictable part is the 245 realization's own 30-yr-mean deviation from its forced path, sd about 0.04-0.05 K. No forcing-based method can remove it, and it may be what the board's "optimum 0-0.12 K below" reflects (inference, not shown).

**Blunt verdict: the SSP2-4.5 path is as good as the training data allow. Variants and corrections move it by 0.01 K or less, while the forced-path uncertainty (~0.03 K) costs at most 0.001 and is not identifiable. No upload lever in this lens.** The one real finding is a validation artefact: the 126 hold-out has about 0.003 lite of path error that the build does not have. Part of it, as 9a noted, comes from a degenerate 5-box NNLS fit, and a two-box driver removes about 70 % of that gap.

## 2. Ideas

p = probability that a strong team tries it.

| # | Idea | p | Rules | Mechanism | Size (score) | Cheapest kill test and criterion | By 12-14 eve? |
|---|---|---|---|---|---|---|---|
| 1 | **Two-box driver (taus 4, 250) as the hold-out harness driver**, and in the build only if the gate is wanted (the build path moves <= 0.004 K) | 25 % | fine: training data only. The path change of <= 0.004 K is below any rule concern, but per RULES it is still a path change, so ledger + user's yes if built | The 5-box NNLS degenerates when 126 leaves: 126 LOSO errors +0.127/+0.085 -> +0.077/+0.059 K. The hold-out becomes build-like without leaking 126's realization | Board: <= 0.0001 (path <= 0.004 K). Hold-out harness: 126 +0.0030 lite (**measured**), 585 -0.0005 lite | Done on lite (126, 585). Remaining: 370 lite (expect within +-0.0002), then native 126 one notebook with `driver={"taus":(4,250)}` (pipeline already passes `cfg["driver"]`). Kill as a harness change if native 126 gain < +0.001 or 370 / 585 below -0.0005 | yes (lite 3 min + 1 GPU notebook); value is cleaner gates, not score |
| 2 | **Re-check 126-tuned settings under the two-box driver** (center 0.5, K, hist share, A45 srcfx, A31-A34 pool start / weights): options whose 126 gain came from absorbing the +0.1 K warm path | 5 % | fine | Under the build driver, 126 includes a path artefact that the build lacks. 9a showed amp survives the in-sample driver. The others are untested | <= 0.0003 each; a guard against false adoptions | Per setting, one 126 lite run with `D10A_TAUS=4,250`. Kill if every setting keeps its sign and stays within 0.0002 of its old difference | yes (lite, 3 min each) |
| 3 | Path uncertainty band in the ledger: write sigma_path of about 0.03 K and its loss (<= 0.001) into PROBLEM s10 row 3/4, and stop re-opening the driver | 3 % | - | Measured budget above | 0 (saves time) | none; a record | yes |
| 4 | Common SSP residual (solar, volcanic background, branch state) added to the 245 path beyond `early` | 8 % | fine | Non-provided forcings are identical across SSPs | **killed**: decadal values inside 1-2 SE; LOSO correction worsens 370 and 585 | done (d10a_path.py) | - |
| 5 | Residual interpolation in forcing space (kriging / forcing-mixture correction of the driver) | 6 % | fine | Correct 245 by the interpolated smoothed residuals of 126 and 370 | **killed**: same LOSO test (2 of 3 worse); it adds about 0.03-0.05 K of realization noise to a path whose structural error is about 0.02 K | done | - |
| 6 | GLS (AR(1)-whitened) driver fit | 10 % | fine | Red-noise residuals over-weight decadal swings | Path moves <= 0.011 K, 585 LOSO worse at rho 0.6: **killed** under the A38 rule (needs path >= 0.03 K and all three LOSO better) | done | - |
| 7 | Jackknife bias-corrected path (3 x full - 2 x mean of the two-SSP fits): -0.05 K (build driver) or about -0.03 K (two-box) cooler late | 2 % | **N3 hazard**: the board's hint points the same way, so choosing this estimator now is selection on the board. It also assumes exchangeable scenarios, and 126 is an edge, not a sample | Its "bias" is the 126 extrapolation failure, not finite-sample bias | not computable fairly | Kill on principle; do not build | - |
| 8 | Level-jitter / expected-path ensemble (pass 2 #14 restated with the measured sigma) | 5 % | fine | Jensen term | sigma 0.03 K: < 1e-5 score | killed by arithmetic | - |
| 9 | Driver target on a different level (land-mean / hemispheric) | 10 % | fine | Local response follows the local level | Land mean closed (0 / -0.005), A7 failed its control; the path error is global and 0.03 K | no new test; banned as is | - |

Half of the ideas (2, 3, 5, 7, 8) are under 10 % typical-team probability. Every idea that would move the build path (4-8) is killed or worth < 1e-4.

## 3. Ranking and top 3

1. **Idea 1, two-box harness driver.** It is measured, not a guess: 126 +0.0030 lite, 585 -0.0005 lite, and the build path within 0.004 K.
   - First test: 370 lite with `D10A_TAUS=4,250` (3 min), then one native 126 notebook with variants [ref, `driver={"taus":(4,250)}`].
   - Kill: native 126 < +0.001, or 370 / 585 < -0.0005.
   - It gains nothing on the board by itself. It makes 126 a fair judge for pick and mapping options.
2. **Idea 2, re-judge 126-tuned settings with the two-box driver.**
   - First test: `center=0.75` and `K=96` on 126 lite under `D10A_TAUS=4,250` against the two-box reference (0.06642).
   - Kill if each setting's difference keeps its sign and changes by < 0.0002.
3. **Idea 3, close the path lens with numbers.**
   - The forced path's rms error is about 0.03 K and its expected loss <= 0.0004-0.001. The variants agree within 0.014 K. No upload should touch the path.
   - The jackknife-cooler path (idea 7) must not be used: its direction is known from the board.
