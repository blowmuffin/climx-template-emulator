# P3 ideas: what a fair 0.1246 pipeline would do differently at the root (proposer P3, 2026-12-14 09:02 IST, from `date`)

Read: docs/COMMUNITY.md (all), E1/E2/E3 audits, IDEAS.md (all rows), the idea titles of every `research_notes/divergence_pass_*/ideas.md`, FACTS.md s1-s4, `src/core.py` (mapping, centring), `src/native.py` and `kernels/store_body.py` (the land/ocean split). No Python run; the numbers below are arithmetic on recorded figures.

## Verdict (blunt)
Nothing I found is worth a GPU hour before 03:00 IST 12-15 beyond A48/A49, which are already running.

Every root-level alternative I could construct is one of three things:
- the plateau family we already run;
- already in the backlog (temperature QDM is pass 4 #16 and pass 5 #17; intercept noise is pass 4 #17, rejected on size; calendar-time interior mixing was killed by `p5_interior.py`; the two-box harness and the jackknife path are pass 10a #1 and #7; per-band picks is A7; aerosol second predictors are A2, A5, A13 and A38);
- or it needs days, not hours (a learned conditional generator, pass 4 #15).

## What a fair 0.1246 / 0.117 pipeline most likely differs in

### 1. Not pool noise or fit noise
Arithmetic from `core.Response.centring` and FACTS s2:
- The mapping x + b*dG contains no intercept.
- With centring 0.5, the member-mean monthly mean is made of two parts:
  - 0.5 x the picks' mean state, carrying sigma^2/N_eff;
  - 0.5 x the fit prediction, carrying about sigma^2/308 at an interior level.
- So the fit's share of offset variance is about 0.25 x 86/308 = 0.07 of the truth's own irreducible 1/86. In R² that is about 0.0008 per index.
- Shrinkage could recover less than half of that: under 0.0002 on the board.
- Centring at 0.75 and 1.0 was flat natively (A11, A23), which fits both noise sources being small.
- So E3's two "offset-halving" candidates can't be where 0.012 lives:
  - intercept shrinkage, by the bound above;
  - temperature QDM, by the flat results for asymmetric spread, tail and quantile forms.

### 2. The warming path is the only lever we know of that is the size of the gap
Board points: v7lin was +0.07 to +0.10 K warmer (mid 0.085 K) and scored -0.0075. Write the board loss as c x delta^2, with delta = how warm our path sits above the board optimum. Then c = 0.0075 / (0.0072 + 0.17 delta):

| delta (K) | c (per K^2) | loss we carry now |
|---|---|---|
| 0 | 1.04 | 0 |
| 0.05 | 0.48 | 0.0012 |
| 0.10 | 0.31 | 0.0031 |
| 0.20 | 0.18 | 0.0073 |

- The hold-out curvature is 0.36-0.44 per K^2, and board/hold-out transfer is 0.5-1. That puts c at 0.2-0.44, hence delta 0.07-0.18 K and a carried loss of 0.002-0.006.
- A team whose driver structure happens to sit about 0.1 K cooler on SSP2-4.5 gets most of SajayR's margin with the same weather machinery.
- This is the register's row 4 again, reached by another road. It is **not usable**:
  - Choosing the path from these board points is N3.
  - The training-only structural fixes (two-box harness, jackknife path, efficacy split, aerosol species, structural model average) are all in pass 10a and A30/A38, and are closed or banned here.
- I list it so that the final account says where a fair gap most plausibly sits.
  - It is a hypothesis from one board point plus a curvature, not a finding.
  - It must not set the direction of any file.

### 3. Not selection luck
E1 W9 agrees: our own four near-equivalent uploads span 0.0006.

## Ideas

### I1. Spatial shrinkage of the per-cell response intercepts (E3 candidate 2)
- **Mechanism:** less fit noise in the half of the monthly mean that comes from the fit.
- **Rule:** parameter smoothing is part of fitting (759538), so it is allowed.
- **Expected gain:** under +0.0002 on the board, by the bound in section 1.
- **Kill:** killed by arithmetic. A lite run would be needed only if someone disputes that the mapping has no intercept (`core.Response.apply`: shift = b*dG). Not proposed.

### I2. A cooler SSP2-4.5 path justified from training data only
- **Mechanism:** the path is the largest board slope we know; see section 2.
- **Rule hazard:**
  - N3 if any part of the choice comes from v7lin, v17tilt or v18h1850.
  - Every training-only variant is already in pass 10a: #1 two-box harness; #7 jackknife path, -0.03 to -0.05 K, flagged as an N3 hazard; #2 re-judging 126-tuned settings.
- **Expected gain:** 0.002-0.006 if the board optimum really is 0.07-0.18 K cooler. That is unknowable without the board.
- **Kill test:** none legal by the deadline that is not a banned row. Not proposed.

## Recommendation for the last slot
- Run only A48/A49.
- Choose by E2's rule: the mean of the native 370 and 126 deltas at K=160 on the v14k cfg, with a sum above about +0.0006. SSP5-8.5 and the windows serve only as harm guards.
- If neither A48 nor A49 clears that sum, the expected gain of any upload over v14k is under the 0.0004 transfer residual. A slot-end file then has a 0.25-0.35 chance of beating 0.10524.
