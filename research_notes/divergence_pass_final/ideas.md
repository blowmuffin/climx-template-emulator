# Divergence pass, final (12-15, last slot)

**Nothing new fits (a)-(d).** Every lever that is only a change of cfg values is a row of IDEAS.md (A1-A50, C) or a small variant of one. The best use of the remaining hours is to make the v19mix vs v14k choice safely, not to look for a new gain.

## 1. Banned
- Plateau recipe: analog templates by warming level, box driver with SO2, per-cell monthly linear mean and log-spread response, rain QDM, large member mean, separate K_pr, same-year early templates.
- IDEAS A1-A50, B1-B6, every C row; FACTS section 4 (pool start/size/weights, centring of every kind, amp, tlevel, gearly, K, wscale, tilt, sclip, qeps, tasder, srcfx, so2/so2sel/slow, quad, sat limits, zero-side snaps, driver forms, path).
- Passes 1-13 and workflow 12-14: path jitter, EIV labels, convexity exploits, intercept shrinkage, elevation, tail quantiles, sub-monthly seasonality, variance-reduction members, donor rain, share sweep of saved arrays (d15: 1961/1850/tilt pairs and thirds).
- Small variants: any other share of the same two pools, any second partner that is one closed option (amp 0.95, tlevel 7, center 0.6, ...) mixed with the 1961 pool. These are A48 with a different B side.

## 2. Register and ceiling, one more attack
- **Row 2 (hold-out gains carry)** is the only row whose failure matters today. Two board results moved against their hold-outs: v17tilt (-0.00059, E2 model predicts about 0) and v18h1850 (-0.00016 against v14k, A31 predicts about +0.0002). Both are pool-edge effects. The v19mix gain (-0.00021 / +0.00125 / +0.00022) is mostly SSP1-2.6, the hold-out that likes more years. So it could repeat the 1850 miss.
- **What bounds that risk, and has not been written down.** For each cell and index, MSE(mean of A and B) = ½ MSE_A + ½ MSE_B - ¼ mean_t(A-B)². The last term is never negative. We know both sides on the board: v14k 0.10524 and v18h1850 0.10508 (same K=160, the same procedures as the two halves of v19mix up to floating point). So v19mix ≥ about 0.10516 minus a convexity term. That term is second order, because the two sides' per-cell R² are nearly equal (pool errors correlate 0.999). Expected: 0.10516 plus a diversity term. Hold-outs give that term: the three-sum of the mix +0.00126 against the sides' mean (0 + (-0.00093))/2 gives diversity of about +0.0017 over three hold-outs, about +0.0006 each. At the 0.5-0.6 board ratio this is about +0.0003, so **v19mix ≈ 0.1054-0.1055, worst case about 0.1051.** This uses the board only to bound a file already chosen on training data (selection between code-built candidates, N3-compatible). It sets no value.
- **Row 6 (ceiling).** Nothing new. A fair 0.12 needs a different response model, which cannot be built in 7 h.

## 3. Ideas (none new; the three least bad first)

**1. Diversity decomposition of the mix (decision check, not a gain).** Mechanism: section 2. Rule: none touched, diagnostic only ("index-level fits only as diagnostics", N1b). Size: 0 board gain. It tells whether v19mix's lower bound holds per index and window. Kill test (15 min, saved arrays `cache/v28a/b/c` plus the K=160 and 1850 arrays, pattern `research/d15_share`): per hold-out, per index, 2015-40 / 2041-70 / 2071-2100, compute score(mix) - ½(score(A)+score(B)). Kill v19mix in favour of v14k if the term is negative on any hold-out as a whole, or if more than half of it comes from 126 after 2070. P(it confirms v19mix): 75 %.

**2. A50 against v19mix under the E2 transfer model.** Board ≈ 0.51 × (Δ370 + Δ126): v19mix +0.00053, A50 +0.00062, v14k 0. The gap of 0.00009 is under the 0.0004 residual, and A50 missed its written line. Rule: "a result that misses the written line is closed". Size: ≤ +0.0001. No test: decided. P(A50 really better on the board): 55 %. Not worth a build.

**3. Second mixture partner on lite (`mixtag`), e.g. B = `hist_from=1850, tlevel=7`.** Mechanism: more template diversity in side B, so a larger ¼|A-B|² term. Rule: 757704, "a fixed share ... chosen on the training scenarios". Size: ≤ +0.0002 (d15: thirds beat halves by only +0.00014). Kill test: 6 lite runs (about 30 min); kill if 370+126 does not beat lite v19mix by +0.0005 or any hold-out loses 0.0003. Then a native hold-out (about 2.5 h GPU, not available) and a 60 min build. **It does not fit (b)+(c) inside 7 h with a native gate.** P: 8 %.

(Rejected on size or time before listing: rain-only mixture partner (rain is about 0); three-sided mixture (needs code beyond 20 lines; +0.00014); member-count mixtures (counts must be equal per side, `mix_cfgs` raises).)

## 4. Verdict
**No.** No new idea is worth 3 of the remaining 7 hours. Every candidate is a closed family or a variant of A48, and the only one with a mechanism (idea 3) cannot pass a native gate before the deadline. Spend 15 minutes on idea 1, which protects the slot: it checks that v19mix's gain is diversity spread over hold-outs and windows, and not a late SSP1-2.6 edge effect like 1850 and tilt. If it holds, upload v19mix (expected about 0.1054, floor about 0.1051 from the two scored halves). If it fails, keep v14k as the best file and leave the slot to the user's call.
