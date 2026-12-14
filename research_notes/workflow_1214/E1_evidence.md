# E1 evidence audit (12-14 08:53 IST, read-only)

Sources read: FACTS.md, LESSONS.md, IDEAS.md (A, B, C), EXPERIMENTS.md (headers and the ceiling, transfer and A47 blocks), docs/PROBLEM.md s10, HANDOFF.md top, external/ClimX/rnNSE.py, research_notes/divergence_pass_10a/ideas.md. No Python was run.

Board points used below: v3 0.10185, v7lin 0.09508, v7 0.10262, v9sat 0.10406, v11kp 0.10490, v14k 0.10524 (K=160), v17tilt 0.10465, v18h1850 0.10508.

## Weakly supported conclusions (ranked by how much of the approach rests on them)

W1. **The board ceiling is 0.114-0.116, so the top two (0.1246, 0.11726) must use information we may not use.**
Source: FACTS s2 l28; EXPERIMENTS 12-11 21:00, 12-12 17:58, 12-12 18:37; CLAUDE.md Validation.
Why weak: it is contradicted by a later result. The idea session's ceiling calibration (FACTS s4 "Ceiling calibration per index", 12-13 09:30, `research/d7_ceilcal.py`) found the truth-cubic "ceiling" is *below our own score* on the count and calendar indices (370: cubic 0.151 against ours 0.181; GSL ratio 0.15), so the method does not give a ceiling there. Calibrating with max(cubic, ours) gives 0.114 / 0.120 / 0.127. The board conversion factor is also uncertain (0.7 or 0.58, FACTS l30). Three estimates disagree (oracle 0.107-0.11, cubic 0.115, first-difference about 0.125). The 12-10 oracle used lite at v7 settings, before centring, A14 and rain mapping.
If false: up to 0.01-0.02 of legal headroom exists. "Top = forbidden information" (register row 6, graded J) stops being a reason to stop searching. It would also mean "out of ideas above noise" (stop rule 12-13) is a statement about our search, not about the problem.

W2. **Hold-out gains carry to the board about one for one, like SSP3-7.0 (register row 2; "65-95 %").**
Source: PROBLEM s10 row 2; EXPERIMENTS 12-10 12:30; FACTS l8-9.
Why weak: it rests on 3 points (centring, A14, v7lin), and the later points break it. v11kp moved 48 % of its 370 gain. v17tilt passed its native gate (+0.00031 / -0.00036 / +0.00020) and lost 0.00059 on the board. v18h1850 (1850 pool; native at K=128 -0.00073 / +0.00112 / -0.00083) scored -0.00016 against v14k. Only the two large changes (A14 +0.0015, centring +0.0012) transferred. Every change below about 0.001 natively has an unknown sign on the board.
If false: all gates with lines at +0.0002 to +0.0007 select noise. They then cannot tell us which file to upload. The only signal that reaches the board is a change of 0.001 or more natively.

W3. **Native noise is about 0.0005 (and lite about 0.001).**
Source: CLAUDE.md Validation; used in A17, A26, A34, A41, A47 and every gate line.
Why weak: the lite figure has a measurement: a pick reshuffle moves the lite sum by +-0.0005 (EXPERIMENTS l757), and the 12-09 placebo gives sd 0.0014 on 370 and 0.005 on 585. No run that measures the native 0.0005 was found. The pipeline is deterministic, so "noise" can only mean sensitivity to arbitrary choices (picks, seeds), which has not been measured natively. Pass 12 notes that index deltas correlate 0.3-0.55, so the gate noise is about 1.2x the independent-index value. The 585 placebo sd (0.005) is 10x the line used for 585.
If false (if the noise is larger): A17 (K_pr=200, +0.00046 / +0.00031) and the K=160 choice are not distinguishable from 0. Several "passes" and "closures" swap places.

W4. **SSP1-2.6 as the harm guard ("neither below -0.0003") is a fair judge of mapping options.**
Source: every gate from A28 on; pass 9a and pass 10a (FACTS l165, l169-170).
Why weak: the 126 hold-out carries its own LOSO path error of +0.127 / +0.085 K warm in 2041-70 / 2071-2100. The in-sample driver lifts 126 lite by +0.0043, which is larger than every option tested. Pass 10b found that every option that warms late mapped temperatures (tilt, amp 1.0, tlevel 1, gp05, linear driver) gains on build-like years and loses on 126. So the 126 guard has a known sign bias against warming options and in favour of cooling ones (A31/A32 "colder years help 126"). The fix (the two-box driver as harness, 126 +0.0030 lite) was measured and not adopted.
If false: the closures of amp 0.95/1.0 (A35), tlevel 1, 1850 vs later pool start (A31/A32/A33), and partly tilt, rest on a biased veto. The pool-start "trade-off between 126 and 585" (CLAUDE.md) may be largely the 126 path artefact.

W5. **Options closed on lite alone are closed.**
Source: A32, A33, A35, A36 (16 rows), A39, A40, A43, A44; FACTS s4 "Response form".
Why weak: lite cannot see grid-scale pool noise (stated in A18 and A11). Rain mapping was closed on lite at K=64 and won +0.0068 natively on 585 when re-run (A16), which is the precedent. The A36 near-misses that went native were mixed: wscale positive on all six measurements, `same` lost. amp 0.95 (+0.00059 / -0.00018 / -0.0006 lite) was never run natively. The lite line (+0.001 on 370 + 126) is at the lite noise, so a native-sized gain of +0.0005 fails it by construction.
If false: a few per-cell-acting options (amp, centring 0.4/0.6, tlevel) could hold +0.0003-0.0005 natively. That is small, but the same size as everything adopted since v11kp.

W6. **The member count is settled (K=160 for temperature in the build).**
Source: A28; PREDICTIONS row 14; FACTS l139-141; pass 7a and 9b.
Why weak: K=160 has no hold-out; it was a plain draw (+0.00034 on the board). Natively, A28 found K=96 better than 128 on all three hold-outs (+0.00028 / +0.00046 / +0.00026) and fewer members win late (K=48 vs 128 late +0.0008 / +0.0018). The build K was then chosen by a distance-mapping argument (graded R) that pointed the opposite way. Direction and size are inferred from one board point that is inside the board spread of our own variants (0.0006).
If false: the build's temperature K is not at its optimum. The hold-out signal (fewer, nearer members late) and the board point disagree, and nothing reconciles them.

W7. **The per-cell 86-year offset is internal variability of the truth (or pool noise) and cannot be removed.**
Source: register row 10 (J outside 60 N); EXPERIMENTS 12-10 08:38 l773, 12-11 21:01; pass 7a, 11a, 12a.
Why weak: ev_gap_parts says itself that "four runs do not separate" pool noise from scenario-dependent response. The offset decomposition was done on the saved K=48 variant arrays (the last variant of `cache/v22*`), not on the file's cfg. Anti-correlation of offsets across hold-outs shows edge extrapolation. It does not show that the interior (SSP2-4.5) offset is noise. For 245, F18 shows an aerosol state that no training year has at its level: a systematic, regionally structured offset the hold-outs cannot see.
If false: the largest single block of the gap (0.010-0.024 of variance per rain index; 0.04-0.07 for TXx, TNn and WSDI on 126) has a deterministic, aerosol-shaped part in SSP2-4.5 that our files leave in.

W8. **Aerosol/sulphur information gives nothing (A2, A5, A38; register row 5).**
Source: IDEAS A2 (585 +0.0002 vs placebo +0.00035, sd 0.005), A5, A38; F18.
Why weak: these were closed by tests without power, not by a number showing no effect. The placebo sd on 585 (0.005) is 15x the effect sought. 126 drops every clean-air year from the fit, so it fails any sulphur option by design. Register row 5 itself grades LOSO "J for second predictors". So this is "not testable on hold-outs", which the files record as "closed".
If false: the one known way in which SSP2-4.5 is out-of-sample (clean air at high warming, F18) is not modelled. Every late template comes from a dirtier world, which biases regional warming in aerosol-source regions (South and East Asia, Europe, the eastern US).

W9. **Top teams' margin is mostly selection over many uploads (register row 8: board spread between equally valid variants 0.001-0.002; best of 30 about 0.003 above typical).**
Source: PROBLEM s10 row 8 (R).
Why weak: our own 4 near-equivalent variants (v11kp, v14k, v17tilt, v18h1850) span 0.00059, sd about 0.00025. Best of 30 draws at that sd is about +0.0005, not +0.003.
If false (as our data suggest): the 0.002-0.003 gap to the compliant 0.1074-0.1077 teams, and the 0.012 to SajayR (3 uploads), are method differences, not luck. Something structural is missing from our emulator.

W10. **The SSP2-4.5 warming path is right to about 0.03 K rms, so the path is closed (pass 10a).**
Source: FACTS l169; IDEAS A30, A38.
Why weak: the budget is parameter noise (block bootstrap) plus agreement between driver forms. All the forms share one structure: GMST from forcings, with aerosol efficacy fitted on dirty-world runs. That common structural bias is not in the budget. The 126 LOSO error (+0.13 K warm mid-century) shows the structure misses low-forcing, cleaner futures in one direction. One board point (v7lin) and the curvature put the optimum 0 to 0.12 K *below* our path (register row 4, R). N3 forbids using the board for this, but a training-only structural change is allowed.
If false: 0.05 K of structural bias is worth about 0.001-0.002 on the board (0.36-0.44 per K^2 from the curvature, 0.0075 for v7lin's +0.07-0.10 K). That is more than any mapping option has earned since v9sat.

W11. **Native is about 0.7 of lite; board is about 0.58-0.7 of native 370.**
Source: F13 (one emulator, two hold-outs); FACTS l30.
Why weak: two ratios from a handful of pairs. They are used to turn every ceiling and gap into board units.
If false: the ceiling and the "remaining gap" numbers shift by up to 20 %.

W12. **The year-to-year sampling noise of the member mean is negligible (<= 0.005 of variance), so variance-reduction ideas are closed.**
Source: EXPERIMENTS 12-11 21:01; IDEAS C pass 3.
Why weak: the cubic proxy's own noise (0.023) is as large as the term it bounds. The bound is "not measurable", not "zero".
If false: small, about 0.001 at most. Listed for completeness.

## Solid findings (number on the board or replicated across hold-outs)

- Only full-resolution daily fields: the lite NN-upscaled file scored -0.496 on the board; the oracle coarsening test gives -0.404 (F5, S).
- The warming path matters most: the linear driver (+0.07-0.10 K) lost 0.0075 on the board; the driver needs memory (B1 126 -0.20) (S + T).
- The saturated-cell rule A14: native +0.0015 / +0.0008, board +0.00144 (S); the truth's 364-day 2100 is scored (F3, F8).
- Pool centring 0.5: native +0.0012 / +0.0004, board +0.0008 (S); stronger centring flat natively (A11, A23).
- Rain QDM 0.8 plus more rain members: native +0.0013 (370) / +0.0068 (585), board +0.00084 for v11kp (S, size below prediction).
- Averaging realizations is the lever behind the base (lite K=4 0.083 -> K=16 0.145).
- The fast index engine equals the official code (0 diffs; CWD strict >1 mm, F11); packed thresholds about 1e-6.
- The truth's year-to-year noise is white natively (AR1 0.00-0.13); nothing is shared across scenarios after 2015 (A21).
- The SSP2-4.5 build picks are one-sided and cold late (-0.26 / -0.31 K), and wscale is a no-op on them (checked offline, bit-identical b16).
- Hold-out offsets are anti-correlated between 370 and 126 (-0.33 to -0.68): shared-offset removal loses (T).
- Per-cell spread response earns its place (`spread=0` -0.0013 / -0.0025); the quadratic response and land-mean level lose (T, replicated).
- Donor rain members, whole-pool rain (range check), `qdm=1.0`, and the trained shared response network lose (T, natively or with controls).

## Where this points (for the angle search, not a proposal)

1. W1 + W9 together: our own board variance says the gap to 0.1075 and 0.117 is method, not selection, and the ceiling evidence no longer rules out 0.12.
2. W4 + W10: the one lever with a measured large board slope (the path, 0.004 per 0.1 K on a hold-out, 0.0075 on the board) and the harness that judges warming options share one known bias (126's warm LOSO error). Fixing the harness (two-box driver, measured +0.0030 lite on 126) is training-only and could re-open closed warming-side mapping options. It is cheap on lite (3-5 min each).
3. W7 + W8: the only systematic out-of-sample property of SSP2-4.5 (clean air at high level) was closed by tests without power. Any work on it must be judged by a test with power (for example a mirror built from within-scenario aerosol contrasts), not by 126/585 LOSO.
4. Any new file must move natively by 0.001 or more to have a known sign on the board (W2). Sub-noise options are not worth the last slot.
