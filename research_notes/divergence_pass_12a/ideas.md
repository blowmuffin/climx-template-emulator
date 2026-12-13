# Divergence pass 12a (meta lens: coverage gaps), Sun 2026-12-13 16:08 IST (`date` at start; written 16:2x)

Read: `docs/PROBLEM.md` (section 10 included), `RULES.md`, `docs/COMMUNITY.md` sections 1, 3, 8 (and the 12-12 sweep), `IDEAS.md`, `FACTS.md`, `CLAUDE.md` Architecture, `docs/DATA_AUDIT.md` (inventory only), `research_notes/divergence_pass_{2..11b}/ideas.md`. Not read: HANDOFF, plans, reports, LESSONS.
Scripts (diagnostic only, saved native hold-out arrays, nothing a submission reads): `d12a_diag.py` (D1 validity transitions, D2 terrain proxy, D3 cross-index coherence; 40 s), `d12a_shape.py` (D4 shape residuals; 20 s). Outputs: `d12a_diag_out.txt`, `d12a_shape_out.txt`. Zero-variance truth cells masked in every number.
Cached arrays used: truth/pred `cache/v23a` (370), `v23b` (126), `v19c` (585) = best-file temperature cfg (rain = notebook's last variant). Also present and not needed: `v22a/b/c` (K=48), `v24a/b`, `v25c` (1850 pool), `v26a/b/c` (wscale), `v20*`, `v21*` (rain variants), 485 `cache/pred_lite_*` arrays, `cache/idx_ssp*.nc`, `cache/lite_*_{tas,tasmax,tasmin,pr}.npy`, `cache/d11a_pairs.npz`, `cache/ceiling.csv`.

## 0. Verdict first (blunt)
The coverage map has no uncovered cell with a lever above native noise. Every pipeline step and every index has at least one measured closure. The thin cells are thin for a structural reason: no index reads them (huss, psl, sfcWind, cross-variable structure), or they are about the validation statistic, not the file. The four measurements below close the last thin cells that could still hold a systematic error:
- **D3/D4:** the remaining per-cell offset is about half one field-mean factor per variable (first factor 41-53 % of z variance). The rest, the index-specific "shape" part, is **anti-correlated** across hold-outs (whole -0.00..-0.47, 2015-40 -0.02..-0.25; one pair at +0.21, ID 370-585 early). That is the mutual-pool-inclusion signature of noise. So no mapping-shape error is systematic, which closes every shape family for the remaining gap.
- **D2:** a terrain proxy does not predict the offset sign consistently across hold-outs (|r| <= 0.18, signs disagree).
- **D1:** cells whose validity differs between truths carry 2.2-2.6 % of the weight and cost at most -0.0006, all in the closed zero-side family.

No idea here fits a 12-14 native run with an expected gain above 0.0002. A47 (tilt) stays the only live test.

## 1. Coverage map
Depth: **M** = measured closure with a number, **A** = closed by argument or arithmetic only, **U** = proposed, never run, **-** = not touched. IDs: A/B rows of `IDEAS.md`, `pN#k` = pass N idea k, C = IDEAS closed table, F = FACTS.

### 1a. Pipeline steps (forcing -> score)
| Step | Touched by | Depth |
|---|---|---|
| Forcing ingest (GHG, 3 independent aerosol fields, monthly) | A38, p6b#5, DATA_AUDIT G, p2#6 (ozone/CFC) | M (A38, efficacy split), U (ozone) |
| Warming path / driver | A30, A38, C linear, C hist 0.3, p3#10, p9a, p10a (whole pass), register 3/4 | M, saturated |
| Template level label | A36 tlevel 1/3/5/7, p6b#17, p2#15 (forced-only label), p6b#4 volcanic | M (tlevel), U (p2#15) |
| Pick rule (who, how many) | A5, A7, A10, A28, A39, A41, A42, A47, wscale, same-year, p3#3/#16/#17, p6b#1, rate, era, p9a | M, saturated |
| Response fit (mean, log spread) | quad, slow A1, so2 A2, A4h, A13, A33, smoothing (C), p4#17, p6b#6 (U), p6a#9 drift (U) | M, plus two U |
| Mapping form (shift, spread, shape) | A35 amp, spread, asym, A40 sclip, two-band (C), p8b#1 tails (count), p2#16 QDM-T (U), p11b#8 pin | M; shape closed by 0.34 K distance (p9b) |
| Rain mapping | A16, A17, A20, A22, A24, A27, A29, A43, p2#5 (U), p3#12/#20 | M, saturated |
| Centring | A11, A18, A19, A23, A26, p6a#5 (17 %), p6a#11, p6b#3 | M, saturated |
| Saturated-cell edit | A14, A15, p6a#1/#2, p5 R4, p8a#2 | M, saturated |
| Index engine | F (fastidx = official), p5 A1-A6, p8a, p11b#9/#14/#15/#16 | M, saturated |
| Member mean / mixtures | A6, A34, p9b P1, p4#12, p4#18, p3 variance-reduction | M |
| File, finals | p8a#5, p4#16, RULES table | M |

### 1b. Indices
| Index | Touched by | Depth |
|---|---|---|
| TXx | p8b#1 tails, A25, p6a#13 | M (count) |
| TNn | p7b#7 (cold-regime concentration) | **U**, the thinnest temperature index; **D4 now** |
| SU, TR, FD, ID | A14, A15, p6a#1/#2, p11b#8 pin, A4h | M |
| WSDI | A46a persistence, p6a#14, p11b#17, packed thresholds | M |
| CSDI | p7b CSDI shrink, p11a#4 | M |
| GSL | A44, p6a#4, p11b#12, sat | M |
| Rx5day | p5 A5/A6, A25 | M/A |
| CDD, CWD | C (0 saturated cells), p3#13, A37d | M |
| R95p | A43, p3#12, p11b#11 | M |
| R10mm | A37d, A22 range check | M |
| SDII | p11a#1 | A |

### 1c. Variables
| Variable | Touched by | Depth |
|---|---|---|
| tasmax, tasmin, pr | everything | saturated |
| tas | A44 | M |
| psl | p6a#5 (psl PCs explain 17 %) | M (one use) |
| huss | p6a#7 (humidity floor) | **U** |
| sfcWind | none | **-** |
| Cross-variable joint structure | A37b (order clamp), A44, A46b, p6b#9 | M/A; **structurally empty: each of the 15 indices reads one variable** |

### 1d. Time scales
| Scale | Touched by | Depth |
|---|---|---|
| Day (persistence) | A46a, p6a#6, p6b#10 | M |
| Sub-month / day of year | p2#12, p8b#2 (Q1 queued), p6a#8, p8b#7 | M (count) / U |
| Month | qmonth (A20), knots | M |
| Season | A4h | M |
| Year boundary | p5 A5/A6, p8a#7, p11b#15 | M |
| Year (noise) | F (white noise) | M |
| Decade (offset) | A21, p4#1/#2, p7a, p11a | M |
| Century (curvature) | quad (C), path | M |

### 1e. Space
| Scale | Touched by | Depth |
|---|---|---|
| Cell | per-cell fit, A14 | M |
| Neighbour | A29 donors, smoothing (C), A20 | M |
| **Sub-region (terrain, coast)** | p4#19 elevation (argument), p9b P4 (argument), p11a#5 SAH | **A only; D2 now** |
| Region, band | A7, p6b#2, p7b#5 | M/U |
| Hemisphere, polar | p6a#4, F17, p11b#8 | M |
| Land/sea | p2#2 sea-like cells | M |

### 1f. Metric components
| Component | Touched by | Depth |
|---|---|---|
| nNSE convexity, non-EV target | p7b M2, p11b#6, p4#15 | M |
| **Validity mask (which cells exist in which truth)** | A14, p5 R4, p6a#12 (U) | M for the saturated side; **the domain difference between truths: D1 now** |
| Equal region weights, cos-lat | p7b#5 (U), p4#9 | U |
| ddof / -1/86 floor | p11b section 0, p6b row 9 | A |

### 1g. Data provenance
| Item | Touched by | Depth |
|---|---|---|
| Hist vs SSP source | A45 (void by construction) | M |
| Packing, quantization | p8a#1/#3, p11b#9 | M |
| 364-day 2014 and 2100 | p8a#5, F | M |
| Lite = exact block mean, sample submission, test-forcing inventory | DATA_AUDIT, EXPERIMENTS 12-04 | M |
| piControl drift | p6a#9 | U |

### 1h. Validation design
| Item | Touched by | Depth |
|---|---|---|
| LOSO, both edges, 585 mirror | register 5, B1 | M |
| Build-like geometry | p9a, p10b, A47 | M (A47 running) |
| Windows | p7a P1 | M |
| Path artefact of 126 | p9a, p10a (two-box harness) | M |
| Placebo/control | B1, A7, A18, A26, p10b | M |
| **Gate statistic itself (dependence between indices, multiplicity, paired inference)** | B2 (deferred), p7b#9 (U), p10b (chance counts) | **thin** |
| Interior hold-out | B1 (not built: leak), p4#4/#5 (U) | U |

## 2. The least-covered cells (my lenses)
1. **L1 unused variables** (huss, sfcWind; psl once). They are thin because no index reads them, so they can only enter as conditioning information.
2. **L2 validity domain**: the set of scored (cell, index) pairs differs between truths, so the board scores cells that no hold-out scores, and vice versa.
3. **L3 sub-region space** (terrain, coast). Closed only by argument (p4#19, p9b P4).
4. **L4 composition of the residual across indices and variables.** Is the remaining offset a field-mean error (pool state or realization) or a distribution-shape error? No pass split it this way. p7a measured coherence across hold-outs and halves, not across indices.
5. **L5 the gate statistic itself.** B2 is deferred.

## 3. Measurements (run, under 1 min each)
**D1 validity transitions** (`d12a_diag.py`). These are (cell, index) pairs valid in one or two of the three hold-out truths, not all three: SU 234, TR 540, FD 127, ID 88, CSDI 1,238, GSL 290, R10mm 203 cells (of 9,291).
- Weight share of the total score: 0.0218 (370), 0.0230 (126), 0.0261 (585).
- Our score there: -0.00064 / -0.00022 / -0.00026. The largest part is SU on 370: 0.0035 of weight at mean nNSE -0.105, giving -0.00057.
- These are rare-event onset cells (zero side). The oracle bound of that family is +0.00076 (pass 5 R4), and the own-rate rule gave at most +0.00001.
- **Kill criterion** (written before the run): transition cells under 3 % of weight and costing under 0.001 → close L2. **Met: closed.**

**D2 terrain proxy** (`d12a_diag.py`). Proxy = the cell's truth 86-year mean TNn minus the cos-weighted mean of its region's cells within ±3° latitude (cold = elevated).
- Correlation with the offset z, temperature indices, whole run: -0.07..+0.13. 2015-40: -0.18..+0.16.
- **The sign agrees on all three hold-outs only for FD and CSDI (whole, all |r| <= 0.06) and GSL (2015-40: +0.02 / +0.16 / +0.05).** In 2015-40, FD runs -0.18 on 126 against +0.11 on 585.
- **Kill criterion:** |r| >= 0.1 with the same sign on all three hold-outs for some index → keep, else close. **Not met: closed.** This also puts a number on p4#19 and p9b P4, which were closed by argument only.
- The within-region permutation placebo (p95 0.014) is too weak: it breaks spatial autocorrelation. It is reported only and does not change the reading.

**D3 cross-index coherence** (`d12a_diag.py`): correlation of per-cell z between indices of one variable within a hold-out.
- tasmax: TXx-SU +0.49..+0.55, TXx-WSDI +0.29..+0.45, WSDI-ID -0.39..-0.51.
- tasmin: TNn-FD -0.23..-0.31, TR-FD -0.14..-0.44.
- The offset is largely a field-mean temperature error per cell: one sign of tasmax error moves TXx, SU and WSDI up and ID down.

**D4 shape residuals** (`d12a_shape.py`): z minus its projection on the group's first factor.
- The first factor carries 41-53 % of z variance.
- Cross-hold-out correlation of the shape residual: whole run 370-126 -0.32..-0.47, 370-585 -0.15..+0.01, 126-585 -0.03..-0.45. 2015-40: -0.25..-0.02, with a single +0.21 (ID 370-585).
- TNn shape residual: -0.32 / -0.12 / -0.45 whole, -0.07 / -0.13 / -0.21 early.
- **Kill criterion:** some index above +0.15 on all three pairs → a systematic shape error exists. **Not met.**
- Shape errors behave like the anti-correlated noise of mutual pool inclusion (p7a: about -0.38 expected). This closes the TNn cell (p7b#7's question, from the other side) and all remaining mapping-shape ideas for the residual gap.

## 4. Ideas
p = my estimate that a typical strong team proposes it. 10 of the 13 are below 10 %.

| # | Lens | Idea | p | Rule it must respect (quote) | Mechanism | Size (score units, reasoning) | Cheapest kill test, criterion | Fits by 12-14 eve? |
|---|---|---|---|---|---|---|---|---|
| 1 | L1 | **psl regime-mix weighting of templates**: repeats so that each target year's members carry the circulation-regime frequencies (psl PCs) fitted as a function of level | 3 % | "Forcing-dependent sampling probability ... is a single valid emulator"; repeats allowed "as long as draws are the same for all indices and cells" (757634, 748292) | if regime frequencies change with level, near-level picks carry them already; the mismatch is d(freq)/dK x 0.34 K (build pick distance) | about 1e-5: psl PCs explain 17 % of the residual (p6a#5) and the frequency mismatch at 0.34 K is about 1 % | lite: slope of the annual regime frequencies on level over the pool; dead if slope x 0.34 K < 0.05 of the frequency sd | yes, but dead by arithmetic; not run |
| 2 | L1 | **sfcWind-conditioned spell persistence** (low-wind template months get a longer AR filter under warming) | 2 % | daily-field correction (N1: "corrections ... to the daily fields") | stagnation lengthens hot spells (WSDI) | at most the persistence family; A46a: sign of d rho/dK disagrees between runs in 71 % of cell-months | none needed: A46a closes the premise | no |
| 3 | L1 | **huss-conditioned wet-day occurrence** in the rain mapping (moist templates wet up faster) | 4 % | field level (757704) | wet-day frequency response depends on moisture state | rain indices sit at the noise floor; removing all rain trend error is <= +0.0004 per hold-out (p11a#1), realistic +0.0001 | dead by the p11a bound; not run | no |
| 4 | L2 | **Validity-matched gate**: reweight hold-out deltas so that the (cell, index) validity classes match what SSP2-4.5 would have (between 126 and 370) | 2 % | validation only | the board scores cells that no hold-out does | **D1: transition cells are 2.2-2.6 % of weight**, so the reweighting moves any delta by <= 3 % | D1, done: **closed** | - |
| 5 | L2 | **Onset-cell column in every gate** (score of cells valid in one hold-out only) | 5 % | validation only | rare-event onset cells are where an option can lose without being seen in the whole-run sum | D1: -0.00057 on 370 SU, the zero-side family (closed) | D1, done; bookkeeping only | - |
| 6 | L3 | **Coastal bimodality** (sea-breeze regimes make tasmax bimodal in coastal cells; a location-scale map moves both modes alike) | 3 % | daily fields | shape error at coasts | shape error x 0.34 K distance; **D4: no shape error is systematic across hold-outs** | D4, done: **closed** | - |
| 7 | L3 | **Terrain class from the cells' own climatology** (no external file) to share the response intercept in mountains | 6 % | parameter smoothing allowed (759538) | elevation-dependent warming | **D2: |r| <= 0.18, signs disagree between hold-outs** | D2, done: **closed** (also gives p4#19 a number) | - |
| 8 | L4 | **Variable-factor diagnosis as the family selector**: any remaining fix must act on the per-variable field mean, not on shape | 2 % | - | D3/D4 | the field-mean part is the pool or realization state, closed by A11/A23 (centring), p11a, p7a | D3/D4, done | - |
| 9 | L4 | **TNn cold-tail term** (separate lower-tail spread slope in cold months) | 8 % | daily fields | TNn has the largest temperature gap | **D4: TNn shape residual anti-correlated (-0.12..-0.45 whole)**; no systematic tail error to fix | D4, done: **closed** | - |
| 10 | L5 | **Effective-N gate noise**: index deltas within a variable are correlated (D3 r 0.3-0.55), so a 15-index sum has about 10 independent units; native noise per gate is about 1.2x the independent-index estimate | 2 % | process | - | 0 score; it raises the bar a near-miss must clear | arithmetic from D3; record only | yes |
| 11 | L5 | **Factor-projected gate**: judge an option by its delta on the per-variable common factor and on the shape part separately; a shape-part gain is noise unless its sign agrees across hold-outs | 3 % | process | D4 shows the shape part is anti-correlated noise | 0 score; it filters false positives | minutes per option on saved arrays | yes, no candidate to apply it to |
| 12 | L1/metric | **WSDI at the melting pin**: 39 cells have a tasmax p90 within 0.05 K of 273.15 K on more than 30 days (DATA_AUDIT F); mapped pinned days all cross the threshold | 1 % | daily fields | pinned surfaces | 39 cells of 27,871, mostly in two large polar regions: <= 1e-4 | arithmetic: dead | no |
| 13 | metric/index | **Year-seam spells under the organizers' recompute** (WSDI, CDD, CWD spells across 31 Dec / 1 Jan in members joined from different templates) | 3 % | finalists recomputed with the official code (748292) | if xclim did not cut runs at year ends, seams would bias SH summer spells | 0: fastidx equals the official code on continuous multi-year series (p8a#4, 0 of 3,600 cells x 4 years), so the official runs are cut per year as ours are | p8a#4 already: **dead** | - |

Not counted (banned as earlier ideas; I only added a number): p4#19 elevation covariate (D2), p7b#7 TNn cold-regime concentration (D4).

## 5. Ranking (E[gain] x P(real) / cost)
Every row has E[gain] x P <= 1e-5 on the board. Ranked by information value per minute instead:
1. **D4 / idea 9 + 8 (done).** The shape part of the residual is anti-correlated across hold-outs for all eight temperature indices. No mapping-shape idea (tails, persistence, pinning, coasts, seasonal phase) can have a systematic target for the remaining gap. Record in FACTS as a closure.
2. **D2 / idea 7 (done).** The terrain lens is closed with a number (|r| <= 0.18, sign-inconsistent). Gives p4#19 and p9b P4 a measured closure.
3. **D1 / ideas 4-5 (done).** The validity-domain difference is 2.2-2.6 % of weight and costs -0.0002..-0.0006, all zero side (closed family).
4. **Idea 10/11 (process, minutes).** Use effective N about 10 and the factor projection when reading A47 and any later near-miss. It changes no file.
5. **Nothing to build.** A47 (tilt at K=160, native) remains the only test with a non-zero expected board effect (+0.0003..+0.0006 if real, pass 9a). No idea from this pass justifies a GPU notebook or a lite run before 12-14 evening.

Stop-rule note: passes 10, 11 and 12a have now produced no survivor. The coverage map shows why. Every cell is either measured closed, structurally empty (unused variables, cross-variable joints), or about validation rather than the file. The remaining gap to the 0.114-0.116 ceiling behaves like realization and pool noise in every slicing tried: across hold-outs (p7a), negative pairs (p11a), indices and variables (D3/D4), and terrain (D2).
