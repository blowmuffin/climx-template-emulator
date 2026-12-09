# NEXT_SESSION.md — written 12-09 12:22 IST by the session that made the plan

Read `CLAUDE.md`, then this file, then `plans/PLAN_final_week.md` in full. Every time you log comes from `date`.

## Do first, in this order
1. `date`; list the submissions (`python -m kaggle competitions submissions -c climx-main-track`): the last one must be ref 59580591 (v7, 0.10262). Six slots left; the next opens 12-10 05:30 IST.
2. Lite logs started by the previous session: `cache/log_lcv_1209a_gm05.txt`, `cache/log_lcv_1209a_gp05.txt`, `cache/log_lcv_1209b_so2_05.txt`, `cache/log_lcv_1209b_so2_10.txt`. Each is complete with three `nNSE=` lines (about 136 s per line). Wait for them; do not start a second lite run meanwhile. Record all four in `EXPERIMENTS.md` (reference: 0.24089 / 0.06305 / 0.26522 for SSP3-7.0 / SSP1-2.6 / SSP5-8.5, late 0.08299 / 0.02329 / 0.07115, `cache/log_lcv_1208h_off.txt`).
3. Apply the sulphur gate exactly as written in `RULES.md` ("Gates for the last week"): mirror hold-out SSP5-8.5 at least +0.0003 and SSP3-7.0 not below -0.0005, for weight 0.5 or 1.0; SSP1-2.6 reported. Write the outcome in `IDEAS.md` row A2.
   - Passed: follow step 2 of the plan (native hold-outs with centring: SSP5-8.5, SSP3-7.0, SSP1-2.6, one per notebook; build `native_K128_v9so2` in parallel; file checks; ledger row stating the SSP1-2.6 number). Configuration: v7's (`K=128, K_ocean=8, spread, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5`) plus `so2` and `so2_tau=2`; see the rebuild commands of v6/v8fs in `EXPERIMENTS.md` for the notebook pattern.
   - Failed: A2 is closed with its numbers; go to step 4.
4. Write `plans/BUILD_v9.md` (no code): the half-year split of the spread response (A4h), template choice in two dimensions (A5), the placebo predictor and the scoring window (B1), with the stage tests of step 3 of the plan. Give it to an Opus agent. While it builds, nothing else touches `src/`.
5. **By 22:00 IST on 12-09 ask the user about the 12-10 slot.** Default file: `subs/native_K128_v8fs_f64.parquet` (ledger row 9, predicted 0.1026, no expected gain, hold-outs neutral; a draw, since only the best upload counts). If the user says yes, upload after 05:30 IST on 12-10 following `RULES.md` "Submission policy" (list first, one upload, record ref, hash and score, add the row to the board table).

## What needs the user
- Yes or no on each upload, the evening before.
- If A2 is proposed: the yes is given knowing its SSP1-2.6 hold-out number.
- Selecting the two best uploads on Kaggle before 12-15 16:29 IST.

## Standing rules that bite this week
- One change per file; the warming path is closed; no file assembled from the parts that scored well; nothing on index maps; nothing external (elevation is unanswered by the organizers: not used).
- One local job at a time; full resolution only on private Kaggle notebooks; one hold-out per notebook; never push git; never print the token.
- End the session by rewriting this file (plan section 10) and the top block of `HANDOFF.md`, and commit.
