# V: adversarial verdicts on the 9 proposals (workflow 12-14)

Checked against IDEAS.md, FACTS.md, RULES.md and research_notes/divergence_pass_*/ideas.md. The proposers' scratchpad scripts (p1_*.py, eiv.py) are not in the repo and were not re-run. Every number they quote is still unverified.

| # | Idea | Survives | Reason |
|---|------|----------|--------|
| 1 | Ceiling with a year-2100 dummy (P1) | yes, as a diagnostic only | It is consistent with FACTS l.27 (2100 has 364 days and saturated cells score only through it) and with the untested pass 6a #15 "2100 bound audit" (FACTS l.207). It is new as a ceiling method. It gives no board gain: the headroom it reports (0.011-0.014, diffuse) restates FACTS l.33 and the CLAUDE.md "ceiling 0.114-0.116". |
| 2 | Board deltas precise, residual systematic (P1) | no (unverified) | It rests on one permutation Monte Carlo of board points. It changes how every native gate is read, but the proposer's own confirmation run on saved native pairs was not done. Taking z-scores of v11kp/v17tilt/v18h1850 from board deltas edges toward N3 (RULES l.19) if used to pick a cfg. Keep it as a diagnostic to run, not as a fact. |
| 3 | Year-to-year noise check (W12) | no | This is the closed divergence pass 3 (IDEAS l.99) and FACTS l.32-33. It confirms a closure and has no action. |
| 4 | Count offsets by truth-mean band | no | This is the zero-side family, closed: FACTS l.143-144 (pass 5 R4 oracle +0.00076), pass 12a (FACTS l.188, SU 370 -0.00057). The mid band flips sign between hold-outs, which pass 12a already found. |
| 5 | Errors-in-variables in the response fit (P2) | no | Killed by its own number (variance ratio 0.0106, bias at most about 1 %, <1e-4). This agrees with the driver residual sizes in FACTS l.45 (0.03-0.11 K rmse). |
| 6 | Members over the path posterior (P2) | no | This duplicates pass 2 #14 / pass 10a #8 "level jitter", killed by arithmetic (divergence_pass_10a/ideas.md l.51, l.82; FACTS l.180 "path-uncertainty averaging" killed). |
| 7 | Exploit nNSE convexity (P2) | no | It breaks RULES N1/N1b (l.17). It is the closed pass 7b M2 / p11b#6 / p4#15 (divergence_pass_12a/ideas.md l.84). |
| 8 | I1 spatial shrinkage of intercepts (P3) | no | This is pass 12a #7 (terrain-shared intercept, closed, |r|<=0.18) and pass 4 #17 (closed on size). Its own bound (<+0.0002) is under native noise (0.0005). Centring 0.75/1.0 was flat (A11, A23). |
| 9 | I2 path as the root difference (P3) | no | This is register row 4 / FACTS l.44 and l.213 ("0 to 0.12 K below ours, not identifiable, not usable (N3)"). Every legal variant is closed in FACTS l.180 (pass 10a) and IDEAS A30 (l.100). |

## Ranking of survivors
1. Idea 1. Its board gain is 0. It gives a valid single ceiling and saves GPU time on ceiling questions. It costs about 2 min of CPU, and the run is already done.

None of the nine proposals is a new angle that can raise the board score. The only lever still under test before the deadline is A49 (queue Q3), whose gate was written 12-14 08:37.

## Best next action
Finish A49 under its written gate (IDEAS l.56). Then, before reading its numbers, run idea 2's confirmation on saved native arrays. This tells whether A49's +0.0003 line is above realization noise. It is diagnostic, one local CPU job of about 5 min, and enters no file.

Gate line to paste into IDEAS.md before the run:

| A50 | Realization-noise check of a native gate delta (workflow 12-14 P1 idea 2, diagnostic only, written 12-14 before any number): on the saved native hold-out arrays of one pair (v23a vs v19c reference temperature arrays, ssp370 and ssp126, stride 3, zero-variance truth cells masked), add eps drawn from the cubic+1[2100] residuals of the same hold-out truth (years permuted, space kept, numpy seed 50, 200 draws) and record the sd of the paired whole-run score delta | separates truth-realization noise from hold-out-to-board transfer error | 0 (sets how A49 is read) | one local CPU job, under 10 min | **Read only: if the sd is <= 0.00015 on both hold-outs, A49's +0.0003 sum line is at least 2 sd and stands as written; if the sd is > 0.00015, A49 is read as no gain unless its sum is >= +0.0006. Nothing here moves any cfg; not moved after any number is seen.** | |
