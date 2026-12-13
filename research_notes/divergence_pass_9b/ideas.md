# Divergence pass 9b: freedoms the rules allow that we do not use (blind proposer)

Written Sun 2026-12-13 09:25 IST (`date`). Read-only pass: no script, no run. Sources: `docs/COMMUNITY.md` (section 3 table, 7.3, 8.1), `docs/page_*.md`, `RULES.md`, `FACTS.md`, `IDEAS.md`, `logs/RUNS.md`, `CLAUDE.md` (Architecture), `research_notes/divergence_pass_2..8b/ideas.md`. HANDOFF, plans, reports and LESSONS were not read.

## 0. Verdict first

Almost every freedom is either in use, closed with a number, or limited by one of three bounds already measured:
- **Mapping distance.** The build moves templates 0.34-0.41 K (FACTS 2). So any error in the shape of the mapping (pinning, tails, seasonality, persistence) enters as slope x 0.3 K. Every shape idea so far closed at +0.0002 or less (pass 3 (a); A4h, asym, sclip, tail quantiles).
- **Pool-state noise.** With unlimited independent weather, the gain is at most 0.002 on the hold-outs and 0.001 on the board (pass 7b M7). Centring above 0.5 loses (A11, A23), so the removable part is smaller still.
- **Information limit of the interior response.** One truth realization and four training runs. In the 2015-40 window the hold-out offset is at noise (pass 7a). Aerosol composition explains under 10 % of the offsets (7b M6).

**Spare inference compute (24 h on an 80 GB accelerator) does not buy a better expected index.** There are three ways compute could, in principle, change the expectation rather than add members. Each is bounded by our own numbers:
1. **Exact conditional expectation instead of sampling.** This only removes sampling noise, so the M7 bound applies (≤ 0.001 board).
2. **Cross-fitting or refitting at inference** (leave-own-run-out residuals, per-target local fits). Self-leverage is about 2/308 per cell, which is about 0. Level-weighted per-target fits were closed in A33 (126 and 585 want opposite things).
3. **Bootstrap bias correction of the nonlinear mapping** (Jensen terms from noisy slopes). The size is var(slope) x dG^2 / 2 with dG ≈ 0.34 K, so 1e-5 level. Only the SE-weighted shrinkage of noisy spread slopes has a mechanism above that, and its ceiling is about +0.0002 (slope smoothing gave +0.0002 at best).

What limits the score is information, not compute. **No freedom in this lens gives an upload-worthy gain before 12-14 evening.** Two items are worth minutes, and one of them is worth one GPU variant only if its free count passes.

## 1. Table of freedoms

| # | Freedom (ruling) | Used? (cfg key / IDEAS row) | Tested, number | What a full use would be |
|---|---|---|---|---|
| F1 | Per-cell template years (757704, 12-04) | partly: picks are global per target year; only the saturated-cell edit (`sat`) is per cell | per-cell picks by any criterion: never run. Per band: A7 +0.00061, rotated control +0.00045 (74 %), closed | per-cell picks by a per-cell criterion. The metric is per cell, so spatial coherence is worth nothing; only the criterion matters |
| F2 | Per-latitude-band draws (764116) | no | A7 closed (control) | as F1 |
| F3 | Repeats of a realization (748292) | partly: `wscale`/`wcand` (distance-weighted repeats) | A41 native +0.00029 / +0.00002 / +0.00092 (line +0.0007); **identical picks in the SSP2-4.5 build** (dense pool) | repeats give any rational nonnegative weight per template, and with F1 per cell |
| F4 | Different K for T and pr (764116) | yes: K=128/160, `K_pr=200` | A17 +0.00046 / +0.00031; whole pool A22/A27 closed | per-variable K (tasmax vs tasmin): bounded by the flat K sweep (± 0.0005) |
| F5 | Fixed-share realization mix of two generators (757704, 12-08) | no (A6 parked) | A34 (1961 + 1850 pools) +0.00036 (needed +0.0005), closed | the mixture's index mean is exactly the share-weighted mean of the two generators' index means, so any pair of saved arrays scores offline |
| F6 | Same-year share in any year (765349) | partly: `gearly=2` on the level; `same_frac` off | same after 2016 native -0.0003 / -0.0001; `same=0.6,0.31` -0.00018 / -0.00003 / +0.00008 | early anomaly on the spread and rain too (6b #19, untested, about +0.0001) |
| F7 | Training data at inference (752230) | yes: the whole method | - | - |
| F8 | Parameter smoothing across cells (759538) | no (off) | slopes +0.0002 at best; `qsmooth` rain flat (A20) | SE-weighted shrinkage instead of boxes (6b #6, untested) |
| F9 | External elevation / land-sea mask (766102, answered 12-09) | no. **RULES.md line 63 is stale ("not used until answered")** | not run; pass 4 #19 rejected on argument | edge-aware smoothing or a lapse-rate covariate. The per-cell fit already has each cell's own data, and smoothing was flat |
| F10 | Physics constants (751312) | yes in the driver (ERF forms, A30/A38) | path forms agree within 0.03 K | constants in the mapping (0 °C, Clausius-Clapeyron): killed by the 0.34 K mapping distance (below) |
| F11 | Synthetic data from our own emulator (751312) | no | the M7 bound covers its only EV use (independent weather) | parametric-bootstrap validation of the procedure. Diagnostic only |
| F12 | Non-climate pretrained backbones (759521) | no | - | nothing in this task benefits; no time |
| F13 | Own index code (748292) | yes: `fastidx` = official to 0 diffs | - | - |
| F14 | Bootstrapped residual perturbation of daily fields (750174) | no | pass 2 #20 rejected (dithering biases threshold counts) | - |
| F15 | Seed instances = same emulator (750174) | n/a (deterministic) | bagging = repeats (pass 4 #18 rejected) | - |
| F16 | 24 h / 80 GB / 256 GB inference | about 40-60 min GPU of 24 h | see section 0 | exact expectation, cross-fitting, bootstrap debiasing: all bounded |
| F17 | Ocean cells unscored | yes: `K_ocean=8` | - | nothing to gain |
| F18 | Two finals; the second is checked if the first fails (765349) | yes: v14k + v11kp | - | selection, not EV |

## 2. Proposals for the no/partly freedoms without a closing number

### P1. Offline audit of fixed-share mixtures on saved arrays (F5 + F3)
- **Mechanism.** For predictions A and B, the half mix has e^2 = (e_A^2 + e_B^2)/2 - (A-B)^2/4 per cell and year. It beats the average of the two parts, and beats the better part only if A and B score about the same and differ a lot. The index mean of a realization-level mix is exactly linear in the share, so the score is exact offline with no emulation.
- **Pairs to try.** A pair is useful only if its build counterpart is not a no-op on SSP2-4.5 (so not `wscale`, and not `tilt` on hold-outs). The saved arrays are the reference (`cache/v23a`, `v23b`, `v19c`, temperature indices) and K=48 (v22 last variant, rain at 200). K=48 is -0.00037 / -0.00173 / +0.00095, and the K=48 and K=128 errors differ mainly by sampling noise. That is the case where the bonus is largest.
- **Size.** The average of the parts is about -0.0002 / -0.0009 / +0.0005, plus a bonus of perhaps +0.0002-0.0004. Expect a sum on 370 + 126 near 0. P(passes the A34 line) is about 5 %.
- **Do typical strong teams use it?** About 10 %. They ask about it (757704 12-08) but have no offline harness.
- **Kill test.** Copy `research/a34_mix.py` with v22 K=48 in place of v24 (10 min, temperature indices). Dead if 370 or 585 falls more than 0.0002 against the reference, or if 370 + 126 gains less than 0.0005 (A34's written line).
- **Timeline.** It fits (no GPU). A pass would need a `mix` option, a build and a check, so 12-14 is tight.

### P2. SE-weighted shrinkage of the log-spread slope, with standard errors from an inference-time pool bootstrap (F8 + F16; 6b #6, untested)
- **Mechanism.** In cells where the spread slope is noise-dominated, exp(bs x dG) carries the noise into TXx, TNn, WSDI, CSDI and FD/ID. Shrinking toward the regional median by SE^2 / (SE^2 + tau^2) removes noise where it exists and leaves well-determined cells alone. Box smoothing (+0.0002) could not do that.
- **Size.** Box smoothing gave +0.0002 at best, and only about 1 % of cell-months by area have |slope| > 0.2/K (A37c). Expect +0.0001-0.0003 natively. P(above +0.0007) is about 7 %.
- **Do typical strong teams use it?** About 5 %.
- **Kill test (free count, 10 min lite, no scoring).** Take the share of land cell-months with |bs|/SE(bs) < 2, weighted by cos(lat), restricted to months that drive TXx/TNn/FD/ID. Dead if it is below 20 %, because then there is little noise to shrink. Lite cannot judge the score (lite cells average the noise away). The next step is one native GPU notebook with the variant beside the reference, gate +0.0007 on 370 + 126.
- **Timeline.** The count today. The native variant needs an Opus option and one GPU run, so it fits 12-14 only if started by midday.

### P3. Early-year anomaly applied to the spread and rain as well as the level (F6; 6b #19)
- **Mechanism.** The shared 2014 state correlates 0.25 / 0.22 in 2015 and about 0 after (A21). `gearly=2` moves only the level.
- **Size.** Two years of 86 at a quarter-strength correlation: about +0.0001. P real 30 %, but below every gate.
- **Kill test.** A lite key run. It cannot reach a line of +0.001, so it is an addition to a file only if something else is built. **Not a lever.**

### P4. Elevation or land-sea mask (F9)
- **Blunt: cannot help.** The native per-cell fit already uses each cell's own 308 years. Isotropic smoothing of the slopes was flat (+0.0002) and rain slopes are not noise-limited (A20). An elevation-aware neighbourhood can only beat isotropic smoothing in the shrinkage regime that P2 tests directly, and P2 needs no external file.
- **Other cost.** It adds a download (a user step) and a package item. Update `RULES.md` line 63 (the ruling is answered).

### P5. Physics constants in the mapping: 0 °C pinning, sea freezing floor, Clausius-Clapeyron rain (F10)
- **Blunt: cannot help in the build.** A pinning error matters only for days within about the mapping distance (0.34 K) of 273.15 K, times the shape-slope error. That is the same arithmetic that closed every shape idea at +0.0002 or less.
- **Clausius-Clapeyron.** As a prior on rain quantile slopes it only helps where slopes are noise-limited, and A20 says they are not.
- Pass 1 proposed the 0 °C pin and pass 2 the sea floor. I add only the size argument.

### Not proposed (cannot help)
- **F12 backbones.** Nothing in this task benefits.
- **F14 dither.** It biases counts and leaves the expectation unchanged.
- **F15 seeds.** Same as repeats.
- **F17 ocean.** Unscored.
- **Synthetic independent weather (F11).** At most 0.001 on the board (M7), with a fidelity risk on the tails that matter (WSDI, TXx), and not buildable by 12-14.
- **Per-cell picks by a local criterion (F1).** The band version failed its control at 74 %. A per-cell local level is noisier than a band level.

## 3. Ranking (E[gain] x P(real) / cost)

| Rank | Idea | E[gain] board if real | P(real) | Cost to the first answer | First test, and the kill criterion |
|---|---|---|---|---|---|
| 1 | P1 offline mixture audit (K=48 + K=128) | +0.0002 | 0.05 | 10 min, no GPU | `a34_mix.py` pattern on v22 K=48 vs v23a/v23b/v19c. Dead if 370 or 585 is below -0.0002 or 370 + 126 is below +0.0005 |
| 2 | P2 SE-weighted spread-slope shrinkage | +0.0002 | 0.07 | 10 min count, then about 1 h Opus + 1 GPU run | dead if cos-weighted share of relevant land cell-months with abs(bs)/SE below 2 is under 20 %. Native: 370 + 126 at least +0.0007, neither below -0.0003, 585 not below -0.0005 |
| 3 | P3 early anomaly on spread and rain | +0.0001 | 0.3 | lite key | below every gate by construction. Add only if a build happens anyway (needs its own gate row) |
| 4 | Pool bootstrap of the build (F16 diagnostic; pass 4 #7, untested) | 0 (diagnostic) | - | about 1 h lite | tells whether the M7 bound (≤ 0.001 board) holds at the build geometry. If the per-cell variance of the 86-year mean across 20 replicates is below 0.01 of the truth variance, stop all pool work for good |
| 5 | P4 elevation / P5 physics constants | about 0 | < 0.03 | - | none worth running. Record as closed by argument (mapping distance 0.34 K; slope smoothing flat) |

**Recommendation.** Run P1 (10 min) and the P2 count (10 min) today. If both die, close the lens: the freedoms we leave unused are unused because our own numbers bound them below the noise, not because we missed them. Nothing here explains SajayR (0.117) or KAIST (0.125). If their margins are fair, they come from information we do not have in our pipeline (a different path, or a better interior response), not from a freedom we leave unused. The path is closed to us by N3.
