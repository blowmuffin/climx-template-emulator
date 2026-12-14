# E3: the gap to the top (auditor, workflow 12-14)

Read-only audit. Sources: docs/COMMUNITY.md, docs/PROBLEM.md, FACTS.md s2, EXPERIMENTS.md 12-11 21:00/21:01 and 12-12 17:58/18:37, research_notes/divergence_pass_6b and 7b, external/ClimX/rnNSE.py, external/ClimX/results_full/*_results.md, docs/page_*.md, RULES.md. No Python was run, so there are no new numbers here. Every number below is copied from those files.

## Answer in brief
- **The assumption most likely to be wrong:** that the gap to the ceiling we measure on the hold-outs reaches the board scaled by one factor (0.58-0.7, or the 0.863 defensible/formula ratio taken from SSP3-7.0). The recorded numbers do not support any single factor:
  - The absolute gap to the cubic ceiling is almost the same on all three hold-outs: 0.012-0.0175 (370), 0.016-0.020 (126), about 0.020 (585). Our scores on those hold-outs differ by a factor of five (0.041 to 0.216).
    - So the gap does not scale with the signal, and multiplying it by the score ratio has no basis.
    - Bias costs bias²/Var. Var is mostly noise and is similar in every scenario, so the cost of a given bias is about the same, or larger, in low-signal scenarios.
  - Pass 7b's formula route borrows the defensible/formula factor from 370 (0.863). On 126 the same factor is 0.061/0.096 = 0.64. The factor depends on the scenario, so moving it to SSP2-4.5 is a judgement, not a measurement.
- **Range that fits every recorded number:** a board ceiling for an expected-value emulator of about 0.112-0.125.
  - The 12-11 / 12-12 / 7b estimate of 0.112-0.117 is the low half.
  - The high end comes from the constant-gap reading: 0.105 + 0.012-0.020 = 0.117-0.125.
  - A middle path applies the measured transfer of gains (board ≈ 0.48-0.95 × the 370 gain) to the 370 gap: 0.113-0.122.
  - Linear interpolation of both score and ceiling between 126 and 370, weighted by where our own board score sits (w = 0.46), gives 0.124.
- **What this means for the leaders:**
  - SajayR (0.117, three uploads, after the 10-15 rule clarification) is then an expected-value emulator about 0.01 better than ours at per-cell offsets. Seen this way, his score is weak outside evidence that the fair ceiling is at least 0.117.
  - KAIST (0.1246, 10-02) is at the top of the range or above it. It needs a near-perfect expected-value emulator, or pre-10-15 index-level post-processing. Nothing we can read tells the two apart.

## Other ceiling assumptions, ranked
1. **Board gap = 0.58-0.7 × hold-out gap.** Most likely wrong, see above.
   - Counter-evidence: the build's geometry is denser than the hold-outs' (mean level distance 0.34-0.41 K against 0.5-0.9 K), so response error should be smaller on the board.
   - Pass 7b's efficiency ratio (ours/formula) is 0.77-0.81 on the board, the same as 370 and 585. That supports the low end.
2. **The noise of the bounded count indices (FD, ID, SU, TR, CSDI) in the formula ceiling.**
   - The board formula moves from 0.130-0.136 to 0.150-0.152 depending on which scenario's noise is used, and all of that spread sits in these indices (7b M1).
   - Pass 7b idea 4 would settle it. Its result is not on record.
3. **"The truth shares nothing with the training runs after 2015."**
   - It rests on the annual residual correlation (0.25 / 0.22 in 2015, about 0 from 2016). An annual correlation cannot see a slow shared mode, such as an ocean state common to all SSP branches from the 2014 state, that carries a small share of annual variance.
   - The practical lever is already closed, though: same-year templates after 2016 scored -0.0003 / -0.0001 natively.
   - An untested diagnostic remains: per-cell 10-15-year-mean residuals (after the level response) correlated between pairs of training SSPs for 2015-2040, against a time-shifted placebo. If it is positive, the branch state lasts longer than we assume.
4. **Metric form (convexity of R²/(2-R²), equal region weights, zero-variance mask).** Measured and dead: at most +0.0015 / +0.0016 on hold-outs, all from count cells (7b M2).

## What the organizer baselines say
- Climatology, NN, GNN and LPS all score -0.45 to -0.57 on SSP2-4.5 (results_full/*_results.md).
- They are deterministic regressions of daily means without weather. Their daily R² is decent (LPS tas 0.666), but their indices are wildly biased (CDD R² -855, CWD -611, SDII -62).
- They point to no other method family. They confirm that the score needs realistic daily weather plus a mean over many members, which is the family we use. LPS doing best on daily R² agrees with our linear-in-level response.

## What kind of emulator could fairly reach 0.12 or more
- One that keeps our structure (real-day templates, many members) but roughly halves the per-cell 86-year offset. That is where the gap sits: diffuse, mostly offset, and largest for TXx, TNn and WSDI on 126 (0.048-0.073 of the variance).
- Candidates not yet built:
  - a per-cell, per-month quantile response of temperature to the warming level (full temperature QDM, named "not built" in EXPERIMENTS 12-12 18:08), fitted jointly on all four runs;
  - per-cell climatology estimated with spatial shrinkage of the intercepts rather than the slopes. Smoothing of slopes is closed.
- In both cases the lite signal is weak: asymmetric spread came out flat, and centring 1.0 lost. Neither has a lite or native result, and neither can pass the gate chain by 03:00 12-15 with confidence.
- Add path luck (+0.002 to +0.0045, which we cannot use under N3) and selection (about +0.001-0.002). A fair team reaches 0.12 only if the high-end ceiling is right and most of the gap is closed.

## Consequence for the last slot
- If the ceiling is about 0.12, the board gap left to us is about 0.012-0.017, not 0.010. Changes that cut the offset are worth up to twice what was assumed.
- None exists that has passed its gates. Nothing here justifies an upload outside the gate rules.
