# REVIEW_final_week.md — independent review of `plans/PLAN_final_week.md`

Reviewer: independent agent, 12-09 (`date` 12:13 IST at the start of the checks). I read the plan, `IDEAS.md`, `docs/PROBLEM.md` section 10, `RULES.md`, `PLAYBOOK.md` sections 5 and 13, `LESSONS.md`, `EXPERIMENTS.md` (blocks 12-05 to 12-09), `PREDICTIONS.md`, `docs/COMMUNITY.md` sections 3 and 7, `src/pipeline.py` (`members`, `run`, `loso`, `build_part`), `src/driver.py`, `kernels/emu_body.py`, `research/lite_cv.py` and the lite logs `cache/log_lcv_1209a_dwh03.txt` and `cache/log_lcv_1208h_off.txt`. I ran two read-only Python snippets of a few seconds each (driver paths and SO2 ratios from `cache/annual.npz`; numbers quoted below).

## Verdict table

| # | Claim | Verdict | Re-derived numbers |
|---|---|---|---|
| a | Curvature 0.36-0.44 per K^2; board optimum 0.04-0.10 K below our path, worth 0.001-0.004 | **Arithmetic CONFIRMED (slightly narrow); the conclusion does not follow from the data** | 370: (0.17369+0.17273-2x0.17679)/0.01 = -0.716, so c = 0.358 and the hold-out optimum is +0.007 K. 126: c = 0.435, optimum -0.055 K. Solving c[(d-d*)^2 - d*^2] = 0.00754 for d = 0.07..0.10 K gives d* = -0.036..-0.115 K and a gain c d*^2 = 0.0006..0.0047. But one board point cannot fix two unknowns: with the optimum at 0 the same drop needs a board curvature of 0.0075/0.085^2 = 1.04, which is 2.5x the hold-out value. v7lin is also not a uniform offset (+0.07 K early, +0.10 K late, so partly a trend change), and the trend x1.1 / x0.9 runs cost 0.007 / 0.007 on 370 but go -0.007 / **+0.003** on 126, so shape matters as much as level. My range: optimum between 0 and -0.12 K, worth 0 to 0.005. Not identifiable, and N3 forbids using it anyway |
| b | A2 (`so2=0.5`) and A3 (`driver={"w_hist":0.3}`) need no new code | **CONFIRMED** | `emu_body.py` passes the whole CFG to `P.build_part` / `P.loso`; both call `Driver(**cfg.get("driver", {}))` (pipeline.py 161/191/218); `run` calls `members(..., cfg)` (line 119), which reads `so2` and `so2_tau` (lines 81-91); `Driver.so2_fast("ssp245")` only needs the forcing in `annual.npz`, which has `F_ssp245`. Caveat: so2 together with centring 0.5 has run on lite 585 only and natively never (only the local stage-B dry run at K=12, 12-07) |
| c | Gains and spreads in `IDEAS.md` block A | **Inputs CONFIRMED; two expected values WRONG** | Sulphur K=64: 0.24306 / 0.04660 against 0.24130 / 0.05947 = +0.0018 / -0.0129, CONFIRMED; 585 at K=128: +0.0003 / +0.0005 (weights 0.5 / 1.0), CONFIRMED. Fast/slow lite +0.0002 / 0 / -0.0012 and native -0.00005, CONFIRMED. A3 lite (today, complete): 0.24071 / 0.06534 / 0.26527, i.e. -0.0002 / **+0.0023** / +0.0001 (passes its own gate). WRONG: A2 "+0.0005" (see objection 1: the relevant hold-out says negative). WRONG: A4 "+0.001" (see objection 5: the upper bound is +0.0017 on 370 and the closest test already gave +0.0002) |
| d | Rule compliance of A1-A9 and of the board rules | **Mostly compliant; A3 and A9 break the playbook's own rule; A2's gate breaks `RULES.md` submission policy item 1** | Objections 2, 3, 4 |
| e | Interior hold-out (B1) design | **Premise WRONG; block design leaks** | SSP2-4.5 is interior in warming level but sits on the clean edge in sulphur for 2045-2100 (objection 1); a block hold-out leaks the run's own decadal state and, unless refitted, the driver (objection 6) |
| f | Slot calendar and compute | **Cannot be met from 12-12 on** | Objection 7 |
| g | Honest target 0.1035-0.105, 1 in 6 for 0.105 | **Too optimistic** | No candidate has a validated expected gain above +0.0005; my central estimate for the best upload is 0.1029-0.1035, chance of 0.105 under 1 in 20, top-6 about 1 in 100 |
| h | Closed rows contradicted / better ideas | One minor contradiction (K=64 native +0.0009 on 370 at v1 settings, 12-05, against the closed row "within +-0.0005"); missed ideas below | |

## Objections (by severity)

**1. "SSP2-4.5 is interior" is false for aerosols, and the gate for A2 throws away the one hold-out that resembles the test.** Driver levels (full fit, K) / SO2 emission ratio to 1850 (`F[:,8]`), from `cache/annual.npz`:
- SSP2-4.5: 2050 288.64 / 4.0; 2070 288.98 / 2.8; 2090 289.19 / 2.6.
- Templates at those levels: SSP3-7.0 (288.66 in 2050) at 13.8, (288.97 in 2060) at 12.8. SSP5-8.5 (288.85 in 2050) at 8.2. SSP1-2.6 never exceeds 288.44 K.
- So from about 2045 on, SSP2-4.5 is cleaner than every template at its warming level. That is extrapolation toward clean air, the direction in which held-out SSP1-2.6 lost 0.0129 at K=64 (12-07 table, C4). On held-out 370 (extrapolation toward dirty air) the same predictor gained +0.0018.
- The plan treats 126 as "an extrapolation, reported, not the gate" (`IDEAS.md` A2) and treats SSP2-4.5 as interior. For anything aerosol-driven, 126 is the closest hold-out to the test. `PROBLEM.md` section 10 row 5 and plan section 2 item 3 need correcting.
- Change: gate A2 on 126 like every other idea. Expect it to fail. Drop A2 as an upload unless its v7-settings lite run on 126 is within -0.003. That run is not in `cache/` yet (no `log_lcv_1209*so2*`), so plan section 4 step 1's claim that it was started is not borne out.

**2. A3 is a third value on the warming-path axis.** `PLAYBOOK.md` section 5 says "Never: ... a third value after seeing two; moving a value toward what the scores imply". v7 and v7lin are two scored paths. A3 changes the SSP2-4.5 path by -0.007 K on average (+0.023 K in 2015, -0.017 K in 2050, -0.016 K in 2070, +0.002 K in 2100; my snippet). That is a cooler mid-century, the direction that register row 4 says the board prefers. Calling it "fit weighting, not driver form" is a relabelling.
- Its lite gain is almost all on 126 (+0.0023). That reflects the left-out fit's known warm bias on 126 (oracle path +0.0066 on 126 vs +0.0003 on 370, 12-08 16:25 item 3). The bias is absent in the full fit used for the build, so the gain does not transfer.
- Expected board effect: |dE| at most about 0.0005 either way, so the slot buys almost no information and carries N3 optics.
- Change: do not upload A3. If the user wants it anyway, log it in the board table as the last path-axis value, with the sign of its path change written down before the upload.

**3. A9 as written is a file built from board scores.** "One combination file of the parts that beat v7 on the board" means the file's content is chosen by the scores. Naming it in advance does not change that: the selection is still conditional on the scores. That is "moving a value toward what the scores imply" (`PLAYBOOK.md` section 5) and is close to the "systematic fitting" of N3 / 759444.
- Change: either pre-register A9 unconditionally as "all options adopted on training hold-outs", built and decided before any part is scored, or drop it. A6 (fixed-share mixture) is compliant under 757704 only if the share comes from training. It must never be "half v7, half whichever scored better".

**4. The plan's gates contradict `RULES.md`.** Submission policy item 1 requires a lite-CV gain on both 370 and 126, or a question that no local test answers.
- A1: 126 0 / 370 +0.0002 lite, -0.00005 native. It fails the gate and can only go up as a "question". The ledger row says so honestly, which is fine.
- A2: the gate is rewritten to skip 126.
- A3: a summed gate in which 126 is the whole gain.
- So one gate drops 126 when it hurts and another counts it when it helps: an inconsistent rule, applied after the numbers were known for A2.
- Change: one gate for all (both natives >= -0.0005 and the sum >= +0.0005), with 585 as the tie-breaker. Write any exception into `RULES.md` before the run.

**5. A4's per-variable split cannot separate the trade-off it targets.** In the 12-05 native table (`EXPERIMENTS.md`, line ~297), the spread response changes SU by -0.019, TR by -0.007, FD by +0.021 and ID by +0.015. The plan says "loses 0.007 on SU and TR"; in fact SU loses 0.019.
- SU and ID are both tasmax; TR and FD are both tasmin. A per-variable strength therefore moves the gain and the loss together.
- Only the warm/cold half-year split can separate them. The closest test already run, the asymmetric (cold-side / warm-side) spread, gave +0.0002 / +0.00002 natively.
- Upper bound if the SU/TR loss were fully removed: (0.019+0.007)/15 = **+0.0017** on 370 (v1 settings, before amp 0.9). Realistic: +0.0003..+0.0008.
- Change: build only the half-year option, and put it first in step 2. It is the only open idea with a measured mechanism behind it.

**6. B1 interior hold-out: the design leaks and its pass mark cannot fail.**
- (i) Blocks of one run leave the adjacent years of the same run in the pool. Their regional multi-decadal state (F17: +-0.3 K in 30-yr means north of 60 N) is shared with the scored block. Any predictor that is smooth in time within a scenario (slow part, sulphur residual) can fit that state, so the design rewards exactly the flexible predictors it is meant to judge.
- (ii) `pipeline.loso` fits the Driver on the training keys. If the scenario stays "in training" for the block, the target block's own GMST enters the driver fit, the path is in-sample, and the dominant real error (path, +0.0066 on 126) disappears.
- (iii) Pass mark: centring gained and the linear driver lost on every hold-out ever run, so any design passes.
- (iv) "585 scored while inside 370's level range" is interior in level only. In sulphur it is on the clean side of 370 (objection 1).
- Better design: block hold-out with a buffer of at least 15 years each side removed from the pool and from every fit, and the driver refitted without the block and buffers. Add a **placebo test** as the pass mark: a second predictor made of a smooth random series (or a scenario-shuffled sulphur series) must not gain. Also report 585 scored 2015-2040, which is interior in both level and sulphur.

**7. The calendar breaks on 12-11/12-12.** The CPU hold-out at stride 9 took 6,522 s / 5,731 s (12-07), so stride 3 on CPU is about 5 h per scenario. One candidate needs 3 hold-outs plus 6 land parts plus ocean = 10 notebook-jobs, at 5 at a time, about 8-10 h.
- 12-10: only A1 can be ready by 22:00 tonight. The A2 lite run had not been started at 12:13.
- 12-11: at most one of A2 / A3.
- 12-12 (due 12-11 22:00): needs an Opus build (B1+B2+A4+A5+A6), lite screening, native hold-outs and a build in about 34 h. This is where the calendar breaks first.
- Change: one Opus build containing only A4 (half-year) and A5. B1 is reduced to the 585 window plus a placebo, B2 is dropped, A6 is not built until something worth mixing exists.

**8. Packaging (B4/B5) on 12-13/12-14 is spent on an obligation the plan itself rates at a few percent.** The packages are due only from the top 6 (grace to 12-22, 764830/764979). Keep the rebuild command, SHA and seed in `EXPERIMENTS.md` (already done) and write the write-up after the deadline if a top-6 place happens. Use the two days for candidates.

**9. Section 3 numbers.** "Up to 0.005 exists on hold-outs" is the per-cell excess offset estimate (12-08 16:25, graded "estimate"). Nothing validated recovers any of it, and the best-of-six selection effect with candidate spreads of about 0.001 adds about +0.0005. The honest statement: best upload 0.1027-0.1035 most likely; 0.105 under 1 in 20.

## Ideas the plan misses

1. **Two-dimensional template choice (A5) before any regression on sulphur.** With nearest neighbours in (level, ln SO2), SSP2-4.5's late years draw more from SSP5-8.5 (SO2 ratio 6.8-8.2) than from SSP3-7.0 (11-14) and cannot extrapolate beyond the pool. Its failure mode on 126 is bounded, unlike A2's -0.013. Size: unknown; at most the sulphur effect on 370 (+0.0018 lite K=64, about +0.0013 native at the 0.7 lite-to-native ratio of F13). Gate it on 126 as well.
2. **Half-year spread/shift split** (objection 5): +0.0003..+0.0008 realistic, +0.0017 bound on 370.
3. **Use the late window as a diagnostic for path-shape variants.** A3 lost 0.0018 late on 585 (0.06939 vs 0.07115) while the totals were flat. Late-window splits show path-shape effects that totals hide. Free from existing logs.
4. **Placebo predictor** as a standing check for every second predictor (objection 6). Cost: one lite run.
5. Not recommended, with sizes: calendar-cell field fixes (about 0.0015, R, index-targeted and rule-risky); rain (floor about -0.01 per index natively, all logged routes closed: 220 templates -0.0005 / -0.0015, QDM flat); per-variable amp (amp 0.8 lost natively: 0.17555 vs 0.17634).

## What I could not check

- The A2 lite run at v7 settings on 370/126 (no log in `cache/`).
- The board curvature itself (one point).
- Whether `so2` combined with centring behaves natively (never run on Kaggle).
- GPU queue state today.
- The leave-one-out GMST errors quoted for A3 (0.125 / 0.052 / 0.063 K).
- Topic texts of the rulings beyond `docs/COMMUNITY.md`.
- Whether the half-year split exists as a code path. I did not read `core.Response` fully.
