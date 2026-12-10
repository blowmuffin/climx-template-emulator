# Our current practice: how Claude Code sessions run the ClimX Kaggle competition (local record, read 2026-12-10)

Scope: local files only, no web. Citations are `file:line` or `file section`, with line numbers as of 2026-12-10 ~18:00 IST. "Fact" = stated in a file; "Observation" = my reading, kept separate. Competition: ClimX main track, deadline 2026-12-15 10:59 UTC (CLAUDE.md:8), 1 upload/day (RULES.md "Facts"), board = final ranking, no hidden split (RULES.md "Facts"; LESSONS.md F7).

File sizes (bytes): EXPERIMENTS.md 120,380; HANDOFF.md 44,543 (241 lines, 27 `##` blocks); PLAYBOOK.md 22,263; IDEAS.md 23,052; CLAUDE.md 15,632 (60 lines); RULES.md 14,044; LESSONS.md 10,795; PREDICTIONS.md 10,755. Git: 106 commits, 2026-12-04 to 12-10 (per day: 12-04 2, 12-05 10, 12-06 0, 12-07 20, 12-08 24, 12-09 11, 12-10 39).

---

## Q1. What rules and loops do the instruction files prescribe?

### Takeaway
A heavy, ledger-driven process, inherited from a previous "soil" competition: validate on leave-one-scenario-out hold-outs, write the predicted score before every upload, one change per file, one gate for everything, a user "yes" per upload, Opus subagents build from code-free plans written by the main session, independent reviewers for plans, a read-only Sonnet agent for forum sweeps. Logging is mandatory after every milestone and times must come from `date`. The rule set is long (about 260 KB across 8 core files) and partly duplicated between files.

### Cited Findings
**Reading order and structure**
- CLAUDE.md:14-23 "Read before doing anything" lists 10+ files to read first: HANDOFF.md (state block on top), plans/NEXT_SESSION.md ("do it first"), plans/PLAN_final_week.md, IDEAS.md, docs/PROBLEM.md section 10 (assumption register, "re-read at every start"), PLAYBOOK.md, docs/COMMUNITY.md, RULES.md, EXPERIMENTS.md ("grep before running anything"), PREDICTIONS.md, LESSONS.md.
- PLAYBOOK.md section 13 item 7 (session protocol): start = `date`, HANDOFF top block, slot calendar, first five IDEAS rows, `kernels status`, submissions list. End = results into registry and EXPERIMENTS.md, rewrite HANDOFF top block, update IDEAS statuses, commit, write plans/NEXT_SESSION.md.
- plans/PLAN_final_week.md "Step 0" repeats this as a 15-minute start routine (about 8 reads/checks).

**Ten rules (PLAYBOOK.md section 1)**: understand what decides the score first; trust own validation over public board; write prediction before result; change one thing at a time; state the stake in both directions; a believed change goes into every final, a pure hedge goes alone into the second final; every final rebuilds byte for byte; log from the clock; never break competition rules; stop on time (freeze about a day before).

**Working loop (PLAYBOOK.md section 4)**: one pass = one idea, at most ~2 h; steps Start / Rule gate / Plan (grep EXPERIMENTS and LESSONS first) / Predict (ledger row with pass mark; interval via bootstrap) / Run (heavy on Kaggle) / Evaluate ("do not reinterpret a miss"; check every hold-out) / Decide (gate passed = adopt; failed = closed with the number in LESSONS) / Log. Evidence grades S (board), T (training CV), R (reconstruction), N (notebooks/forum), J (judgement); "J alone changes nothing" (PLAYBOOK.md section 4).

**Validation (CLAUDE.md "Validation"; RULES.md "Gates for the last week")**
- Leave-one-scenario-out on both SSP3-7.0 and SSP1-2.6 hold-outs (SSP5-8.5 as tie-break/mirror); lite grid ranks ideas, native (full-resolution, Kaggle GPU, every 3rd cell) confirms. Order: lite hold-outs, local dry run, native hold-outs, build (CLAUDE.md "Validation").
- One common gate (written 12-09 12:20 IST): each of 370 and 126 not below reference by more than 0.0005 and sum above by 0.0005 or more; SSP5-8.5 breaks ties (RULES.md "Gates for the last week"). Declared exception for sulphur predictors (SSP5-8.5 as mirror).
- Noise floor stated: ~0.001 on the lite sum of two hold-outs, ~0.0005 natively (CLAUDE.md "Validation").
- Placebo/rotated-control required for second predictors (CLAUDE.md "Validation"; IDEAS.md A7, B1).
- Closed options re-run when a setting they depend on changes (CLAUDE.md "Validation"; this rule was added 12-10 after rain mapping was found closed at the wrong member count, EXPERIMENTS.md:57).

**Prediction ledger (PREDICTIONS.md, RULES.md "Submission policy")**: every upload needs a ledger row first with predicted score, band, and the question it answers (PREDICTIONS.md:3; RULES.md Submission policy item 2). 13 rows exist (PREDICTIONS.md:7-19).

**Submission gate (RULES.md "Submission policy")**: (1) CV gate on both hold-outs, or a question no local test answers; (2) ledger row first; (3) file checks (`common.check_submission`, column means, SHA-256, rebuild from one command); (4) the user's "yes" in chat; (5) one upload, never re-run submit after an unclear result; (6) record score same day. CLAUDE.md:"The user's own steps": ask before each submission unless a standing authorization exists. Also "Uses of the public board" table (RULES.md, 4 rows) and "No file from scores" rule (no value set from a leaderboard score; no "combination of the parts that scored well").

**Agents and reviews**
- CLAUDE.md "Rules": builds by Opus agents from a code-free plan written by the main session (user rule 2026-12-07); "Test small before any big resource". Plan files: plans/BUILD_v6 .. BUILD_v13 (8 build plans) plus AUDIT_full.md.
- PLAYBOOK.md section 6: optional three-seat "debate" review (Hunter weight 3, Opponent 2, Auditor 1, two-thirds vote, rule objection blocks); "An agent's report is a claim, not a fact. Check the number before it enters a log." No evidence in the files that the three-seat debate has been run in this competition; what exists is one independent single-reviewer review (plans/REVIEW_final_week.md, 12-09) and a "review: member sampling noise" commit on 12-10 (git 62e30e9).
- PLAYBOOK.md section 13 item 6: every plan is reviewed by an independent reviewer before it costs a day.
- Community: a Sonnet subagent reads forum/notebooks/leaderboard read-only; four sweeps so far (docs/COMMUNITY.md sections 1-8; section 8 dated 12-10 10:00).

**Logging**: EXPERIMENTS.md (55 `##` blocks, newest on top), HANDOFF.md top block "complete on its own", LESSONS.md (findings F1-F19, mistakes M1-M6), IDEAS.md backlog (A1-A25, B1-B5, closed list C), docs/PROBLEM.md section 10 assumption register (10 rows, grades S/T/R/N/J). Every time must come from `date` (CLAUDE.md last bullet; PLAYBOOK section 8). PLAYBOOK section 13 item 3 specifies a run registry `logs/runs.jsonl` and `research/compare_runs.py`; IDEAS.md B2 lists the registry as "deferred (after the deadline or if a day is free)".

**Resource and authority limits**: laptop kept light (CPU only, minutes not hours; user rule 11-28, relaxed 12-07 for small jobs); heavy compute on private Kaggle kernels, max two GPU sessions at once, GPU jobs can sit queued up to an hour (CLAUDE.md Commands). User's own steps: choosing finals, large downloads, token rotation. No forum posting.

**Hard competition rules that shape the design (RULES.md)**: N1 no direct prediction/post-processing of index maps (only daily fields -> official index code -> unweighted mean over realizations); N1b no index-level model even as a component; N2 no CMIP6-pretrained models; N3 no fitting to the leaderboard; M2/M3 open-source MIT/Apache and reproducibility within 24 h.

**plans/PLAN_final_week.md (12-09)**: slot calendar 12-10..12-15 with candidate/fallback/"on disk by 22:00 the evening before" (section 6); freeze 12-14 22:00 IST (Step 6); packaging only if near top 6; realistic target stated as "best upload 0.1027-0.1040; chance of 0.105 or more about 1 in 15-20; top-6 line about 1 in 100" (section 3). plans/REVIEW_final_week.md gives its own centre 0.1029-0.1035, chance of 0.105 "under 1 in 20".

**plans/NEXT_SESSION.md**: written 12-09 14:06, with an "Update 12-10 14:52" list replacing the old do-first list; 5 do-first items (verify last ref, wait for user yes on v10qdm, read v16 notebooks, re-check closed options at current settings, ask user by 22:00 each evening). It is already stale relative to HANDOFF top (HANDOFF names v11kp and v17a/b as current, NEXT_SESSION still names v10qdm and v16a/b).

### Inferences / Observations
- Observation: the prescribed loop is a strong match to common "ledger + gate + hold-out" practice; the main departures from its own letter are listed in Q2 (hit-rate table never created; run registry not built; three-seat debate not evidenced).
- Observation: the start-of-session reading list (CLAUDE.md:14-23, PLAYBOOK 13.7, PLAN Step 0) is long: roughly 10 files plus ~260 KB of core text and 120 KB of EXPERIMENTS. CLAUDE.md itself is 15.6 KB and contains operational detail (cfg strings, kernel recipes, file-check procedure) that duplicates HANDOFF/EXPERIMENTS.
- Observation: HANDOFF.md holds 27 stacked "UPDATE ... (read first)" blocks; seven of them are dated 12-10 and each carries "(read first)" in its title (HANDOFF.md:3-60), so the "complete on its own top block" rule (PLAYBOOK section 8) is met by STATUS 12-10 17:43 but the older blocks still say "read first".

### Gaps
- Whether the three-seat debate was ever run: no trace found in the files read (only REVIEW_final_week.md single reviewer).
- Contents of `logs/runs.jsonl`: not checked; IDEAS B2 says deferred.

---

## Q2. What does the record show: ideas tried vs passed, prediction accuracy, mistakes, time, idea generation?

### Takeaway
Many small, well-gated experiments; a few pass and are adopted (about 5 adopted changes total since the first native build). Board score moved from -0.496 to 0.10406 in 6 days, almost all of it from the first full-resolution build (0.10185); later work added about +0.0022 on the board. Predictions for uploaded full-resolution files were accurate to 0.0001-0.0012 except the lite-file prediction (off by 0.196) and the deliberately risky linear-driver comparison. Two upload slots were lost to process failure and four candidate files were held back by the user. Idea generation is almost entirely within one family (analog-year emulator with per-cell linear response and tweaks), with a few exceptions.

### Cited Findings
**Score history (board, public = final ranking)**
| Date IST | File | Predicted | Public | Source |
|---|---|---|---|---|
| 12-05 01:02 | B1 lite NN-upscaled | -0.30 (band -0.55..-0.05) | -0.49641 | PREDICTIONS.md:8 (row 2); the earlier row 1 predicted +0.08 and was withdrawn (row 1) |
| 12-07 09:09 | native_K128_v3 | 0.103 (0.088-0.120) | 0.10185 | PREDICTIONS.md row 5 |
| 12-08 12:29 | native v7lin (linear driver, deliberate comparison) | 0.098 (0.093-0.108); revised 0.095-0.099 | 0.09508 | PREDICTIONS.md row 7 |
| 12-09 09:08 | native v7 (centring 0.5) | 0.1027 (0.1019-0.1040) | 0.10262 | PREDICTIONS.md row 8 |
| 12-10 11:58 | native v9sat (saturated-cell rule) | 0.1037 (0.1030-0.1045) | 0.10406 | PREDICTIONS.md row 11 |
Five uploads in total (RULES.md board-use table lists 4 numbered uses #1-#4 and v9sat is added only in PREDICTIONS/HANDOFF/EXPERIMENTS; RULES.md table was not updated with v9sat as use #5: observation).
- Current position: 0.10406, about rank 57 of 397; top 0.12458 (KAIST CILAB, 5 uploads, last 10-02), rank 2 0.11072, rank 3 0.11053, rank 6 0.10809, rank 10 0.10761 (HANDOFF.md:7; docs/COMMUNITY.md section 8.3). Rank history: 89 of 365 with 0.10185 (HANDOFF.md:169), 77 of 384 with 0.10262 on 12-09 (PLAN_final_week.md section 1), 81 of 397 on 12-10 04:30 UTC (COMMUNITY 8.3), 57 after v9sat. Gap to top = 0.0205; to rank 6 = 0.0040; to rank 3 = 0.0065.
- Next unuploaded candidate: v11kp, predicted 0.1054 (range 0.1046-0.1062), ledger row 13 (PREDICTIONS.md:19). User said "Hold the slot" for 12-11 (HANDOFF.md:15-17).
- Number of daily slots available vs used: window 12-04..12-15 gives about 12 UTC-day slots; 5 used (12-04 UTC slot used at 12-05 01:02; 12-07, 12-08, 12-09, 12-10). Slots expired unused: 12-05 and 12-06 UTC (LESSONS.md M5; HANDOFF.md:178). Slots deliberately held by the user: 12-10 candidate on 12-09 ("No, hold the slot") then used 12-10 for v9sat; 12-11 held on 12-10 15:29 (HANDOFF.md:15-17, 56). Remaining: 12-11 .. 12-14 plus 12-15 before 16:29 IST (HANDOFF.md:10).

**Prediction accuracy (ledger)**
- Uploaded full-resolution files: errors vs public = -0.0012 (v3), +0.0027 (v7lin vs initial 0.098; +0.0001 vs the revised 0.095-0.099 band edge), -0.00008 (v7), +0.0004 (v9sat). All four inside their stated bands. Observation: stated bands are 0.001-0.03 wide; v7 and v9sat bands (+-0.0008 / +-0.0007) are about the size of the effect being predicted.
- Lite-file prediction: -0.30 vs -0.496 (in band at the low end). The earlier prediction (row 1: +0.08) was "mis-founded" per its own post-mortem; LESSONS M1.
- Not-uploaded rows: 3, 4, 6, 9, 10, 12, 13 (7 of 13 rows). Row 3 predicted 0.100, row 6 0.1025, row 9 0.1026, row 10 0.1026; none ever scored, so there is no result on them. Row 9 and 10 are labelled "costs a slot for information only" / "a second draw around v7" (PREDICTIONS.md rows 9-10).
- Mapping from hold-out gains to board gains, per ledger row 12 text: board moved by 65 % (centring) and 95 % (saturated cells) of the SSP3-7.0 hold-out gain (PREDICTIONS.md row 12). N = 2 data points.
- No per-method hit-rate table in PREDICTIONS.md: PLAYBOOK sections 2, 5 and 8 call for "a hit-rate table per method in the ledger"; grep for "hit rate" in PREDICTIONS.md returned nothing (observation: not created).
- Ledger format drift: result for rows 7 and 8 was written into the "Predicted" cell rather than the "Result" column (PREDICTIONS.md rows 7-8); PLAYBOOK section 8 says "rows are never rewritten".

**Ideas tried vs passed (IDEAS.md, status columns, 12-10 18:00)**
- Backlog ids A1-A25 (A3 closed 12-09 in section C; A9 is a placeholder = v7). Counting statuses from IDEAS.md section A:
  - Passed native gate and adopted/built: A14 (saturated cells, +0.00152 / +0.00076 native, board +0.00144), A16 (rain quantile mapping qdm 0.8, +0.00128 / +0.00001), A17 (200 rain members, +0.00046 / +0.00031). Earlier (pre-backlog) adopted: warming driver with memory, shared early anomaly, same-year templates 2015-16, pool centring 0.5 (+0.0012 / +0.0004; board +0.00077), 364-day 2100 (LESSONS F8, M2), K=128.
  - Closed with a number: A2 sulphur predictor (lite passed on 585 mirror, native +0.0002 vs +0.0003 needed, placebo gains as much; 126 lite -0.0111), A4h half-year spread split, A5 two-dimensional template choice, A7 latitude-band selection (fails rotated control: control gains 74 % of the effect), A11 native centring strength, A12, A13 trained shared response model (stage 0 fails), A15 looser saturated limits (flat), A21 shared memory after 2014, A3 driver historical weight. Plus section C closed list (about 20 rows: lite NN-upscaled, linear driver, member counts, quadratic response, land-mean level, slope smoothing, same-year templates after 2016, weighted repeats, QDM at K=64 (later reopened), asymmetric spread, direct index regression, etc.).
  - Ready but not uploaded: A1 (v8fs, neutral), A10 (K=160, flat).
  - Pending as of 12-10 18:00: A18, A19, A20 (native hold-outs `climx-emu-v17a/b` running/queued; lite: rain centring equals its control, others flat), A22, A23, A24 (A24 expensive).
  - Parked: A6, A8, A25 (A8 later reopened as A16).
  - Rough tally from section A (25 ids): 3 passed natively and built, ~12 closed, 2 ready-not-uploaded, 3 pending, 3 parked, 1 placeholder, 1 not yet run. Roughly 1 in 5 ideas screened passes; the passing ones are small (+0.0003 to +0.0015 native).
- Where the passing ideas came from: A14 (saturated cells) comes from reading the metric ("the form of the score"), not from physics; the log itself says "by the letter a daily-field operation, in purpose a replacement of the mean by the typical value" and "allowed by the letter, score-shaped in purpose" (IDEAS.md A14; HANDOFF.md:56-60 UPDATE 12-10 10:09). It was held for a user decision, user said "Yes, build and test" 12-10 10:11 (EXPERIMENTS.md:146). Plan states the write-up must "state the rule and its reason openly" (plans/BUILD_v12_saturated.md "Honest statement"; HANDOFF.md:31).
- Measured ceiling: oracle templates (K nearest years of the held-out run itself) give a perfect emulator of this kind about +0.004 on SSP3-7.0 hold-out, "about 0.107, at most 0.11" on the board; "0.12458 is above what the expected index can give; it cannot be reached by a better emulator" (EXPERIMENTS.md:130-145, block 12-10 10:24). HANDOFF.md:11 repeats "open ideas worth +0.001 to +0.002 together if they pass."
- Contrast: org-level evidence that other teams exceed 0.105 by compliant methods: teams at 0.1074-0.1077 with 23-30 uploads (PLAN_final_week.md section 2.1; docs/COMMUNITY.md 7.6). Our own sweep inference: rank 3 and 4 still submit daily (47->52, 91->94 uploads) (COMMUNITY 7.5). The user's own stated goal is first prize (CLAUDE.md:9). Current honest summary in HANDOFF.md:3-14: "no rule-abiding route to 0.1246 has been found" (HANDOFF.md:60 UPDATE 12-10 10:01).

**Time per idea (from commit stamps and EXPERIMENTS block times)**
- 12-10 shows the fastest cycle: A14 idea 10:06 -> user yes 10:11 -> built 10:31 -> hold-outs pushed -> passes 11:06 -> v9sat built 11:41 -> uploaded 11:58 -> board 0.10406 (git log 12-10 10:06 .. 11:59). A16: idea 12:49 -> native pass 14:03 -> build 14:52. A17: pass 15:30 -> build 17:08. So one idea = about 1.5-3 h wall time when GPU queue is short.
- Native hold-outs: about 85 min GPU each for 8 variants (HANDOFF.md:15-17); GPU notebooks sat QUEUED up to an hour (HANDOFF.md:15-17; CLAUDE.md Commands). CPU build about 6 h; GPU build 25 min (PLAN_final_week.md section 7).
- 12-07 to 12-09 used heavier cycles: build plans v6/v7 (CPU sharded build 12-07 11:40-18:05; v6 withdrawn because the same-year share lost on both GPU hold-outs, PREDICTIONS row 7 text), K=160, v8fs. Several 12-08/12-09 days produced no passing change (EXPERIMENTS.md 12-09 14:04 "end of session: nothing passed").
- User holds: 4 uploads of ready files were not made (rows 3/4 never uploaded because superseded, 6 withdrawn, 9 held, 10 held). Counted slots: 2 expired, 2 held in 12-09/12-10 by the user ("No, hold the slot"), 1 held (12-11).

**Mistakes and rule slips recorded (LESSONS.md M1-M6 and elsewhere)**
- M1 (12-04): predicted +0.08 for a lite NN-upscaled file without measuring what upscaling does; would likely have burned a slot. 12-05 it was uploaded with -0.30 prediction instead; scored -0.496.
- M2 (12-05): emulator padded 2100 to 365 days, losing the saturated-cell score (0.167 vs 0.232 on lite hold-370).
- M3 (12-05): a kernel found lite files instead of the full-res mirror and "confirmed" the lite series in 86 s, identical to 4 decimals; caught by suspicion of speed.
- M4 (12-05): three GPU kernels stalled silently; about an hour lost waiting.
- M5 (12-07): two daily slots expired with a validated candidate on disk because the session kept developing; guard "end the turn with the upload question the moment a candidate passes".
- M6 (12-09): F15 ("at the ceiling; the rest is board fitting") and F16 ("board optimum within -0.05..+0.02 K") were written as findings but were judgement / over-read of one board point (corrected: optimum not identifiable). Guards: assumption register, reviewer for every plan, derived numbers carry inputs.
- Other plan/process slips documented in PLAN_final_week.md section 2 and REVIEW_final_week.md: gate for A2 skipped the hold-out most like the test (SSP1-2.6) and was inconsistent with other gates; A3 was a third value on the path axis (relabelled); A9 as written was a file built from scores (N3 risk); B1 block hold-out leaked; the slot calendar could not be met from 12-12; the plan's target was too optimistic. All "accepted" in the plan's section 9.
- 12-10: "QDM closed on 12-07 from a lite run at K=64... at the 128 we build with, the far half of the templates carries the wrong rain" -> A16 passes (EXPERIMENTS.md:57). A12 was closed on a wrong condition and reopened as A18 (IDEAS.md A18). New guard: re-run closed options at current settings (NEXT_SESSION.md item 4).
- LESSONS.md has no 12-10 entries (last mistake M6 dated 12-09; findings F1-F19 end 12-09), although 12-10 contained the A16 reopening and A12 mis-closure (observation).
- RULES.md "Uses of the public board" table has 4 rows ending at v7 (12-09); v9sat (12-10) is not in it (observation; PLAYBOOK says "record every use").
- IDEAS.md header still says "Reference: v7 = 0.10262" and "Last full rewrite: 12-09 12:22 IST" while statuses have been edited after (IDEAS.md lines 3-5) (observation: header stale).

**How idea generation has worked**
- Source mix, from the log: (a) metric/ceiling analysis of the score's form (saturated cells A14/A15, calendar-cell oracle, F8); (b) organizer/forum rulings and what top-rank teams asked about (A6 mixture 757704, A7 per-latitude-band 764116, same-year share 765349, rain members A17 "the team at 0.1074 uses 128/256"); (c) own diagnostics (offset decomposition, residual region tables, oracle templates); (d) review agents (A22-A25 from the 12-10 review of member sampling noise); (e) user directives: 12-09 "train a model ourselves" -> A13 trained response model (closed at stage 0); 12-10 "focus in the path which others might not take ... expensive but totally right" -> oracle ceiling measured first and expensive paths declined (EXPERIMENTS.md:130-145).
- All 25 backlog ideas but A13 are variants inside one family: analog-year resampling of training daily fields with per-cell linear response in a warming level (CLAUDE.md "Architecture"): driver form, member count K, centring, spread, rain mapping, sulphur predictor, template-selection distance, saturated cells. A13 (small shared network on the response) is the only learning-based idea and failed its stage-0 gate. Direct index models are forbidden (RULES N1/N1b) and one index-regression diagnostic scored below the emulator (IDEAS section C).
- Family-level alternatives considered: "direct regression of indices" (diagnostic only, forbidden), "trained generator" (closed because the oracle ceiling says 0.004), full-res pool back to 1850 (A24 expensive). I found no logged entry exploring a different generative model family (e.g. a conditional generative model of daily fields or a different recipe such as the "index-blend" families seen in public notebooks, which were judged not allowed: COMMUNITY.md items 8, 7.2).
- Public recipe is the baseline: the arsen123 GMST-analog recipe (public 0.10015) is cited as the nearest rival; our emulator and its hold-outs are compared against it (docs/COMMUNITY.md 2, 7.2; LESSONS F7, F16). Our first native file was predicted from "the public recipe's hold-outs scored 0.10015, so by proportion" (PREDICTIONS.md row 3).
- Ideas are written to IDEAS.md first with a gate before the run (PLAYBOOK section 13.2; seen in A14-A24 "gate written 12-10 HH:MM before the run").

### Inferences
- Observation: fine-grained, honest negative-results logging is a visible strength (every closed idea carries its number; M-series mistakes carry guards; the review caught gating inconsistencies).
- Observation: score gain per day is dominated by day 3 (first native build); thereafter +0.0008 (centring) +0.0014 (sat) per accepted idea, each costing 1-2 days of session work. Remaining credible gap to ranks 3-6 (0.004-0.0065) is 3-5x the total of all gains since the first native build (0.10185 -> 0.10406 = +0.0022).
- Observation: the stated oracle ceiling (about 0.107) and the claim "0.12458 cannot be reached by a better emulator" are our own measurements within one method family (templates = real model days of the same run); they bound that family, not the task. External teams near 0.108-0.1107 (ranks 2-6) are above our own ceiling estimate for many of them, with unknown methods.
- Observation: three separate user "hold the slot" decisions mean the user, not the agent, kept the day's best file back on at least 3 occasions; the agent then queued more variants. As a result no more than 5 of ~12 slots will have been used by 12-10.

### Gaps
- Exact number of Kaggle GPU hours consumed and the number of notebooks pushed: not tallied in the files read.
- Whether the board's rank list contradicts our "ceiling" (6 teams >=0.108; two near 0.1105-0.1107): listed in COMMUNITY.md 7.5/8.3 but their methods are unknown.
- I did not diff the code (src/) to verify claims such as "off = bit-identical" (CLAUDE.md Architecture); I only read logs/ledgers.

---

## Q3. Where is the score now vs the leaderboard top, and how has it moved?

### Takeaway
0.10406 public (about rank 57 of 397 on 12-10), against a top of 0.12458 (idle since 10-02) and a top-6 line of 0.10809. Our best ready-but-unuploaded file is predicted at 0.1054. Remaining slots: 12-11 to 12-14 plus 12-15 before 16:29 IST (5 slots), with 12-11 currently held by the user.

### Cited Findings
- Timeline (IST): -0.49641 (12-05) -> 0.10185 (12-07) -> 0.09508 (12-08, deliberate comparison) -> 0.10262 (12-09) -> 0.10406 (12-10) (PREDICTIONS.md rows 2, 5, 7, 8, 11).
- Rank context: 89/365 (HANDOFF.md:169, 0.10185); 77/384 (12-09, 0.10262); 81/397 (12-10 04:30 UTC with 0.10262; 80 teams above); 57/397 after 0.10406 (EXPERIMENTS.md:93).
- Leaderboard lines (12-10): 1 0.12458 (KAIST, 5 uploads, 10-02); 2 0.11072 (62 uploads, idle since 12-04); 3 0.11053 (53); 4 0.10891 (95); 5 0.10834; 6 0.10809; 10 0.10761 (docs/COMMUNITY.md 8.3). >=0.105: 45 teams; >=0.108: 6 (COMMUNITY 8.3).
- Compliant public-recipe cluster: about 120 of 343 teams at 0.100-0.111 on a public analog recipe (LESSONS F7; PLAN_final_week.md section 2.1). Teams with 23-24 uploads at 0.1040 (Mike93JD, Lingling232323) match our v9sat (COMMUNITY 8.3).
- Documented upper bounds: "a perfect emulator of this kind sits at about 0.107, at most 0.11" (EXPERIMENTS.md:130-145) and "open ideas worth +0.001 to +0.002 together if they pass" (HANDOFF.md:11).
- User goal and priorities: first prize (CLAUDE.md:9); "take the harder, more correct option over the shortcut".

### Inferences
- Observation: even adopting v11kp (predicted 0.1054) and all pending ideas at their stated size would leave about 0.003 to the top-6 line and about 0.02 to rank 1.
- Observation: HANDOFF.md:60 states "no rule-abiding route to 0.1246 has been found", so the plan implicitly targets 0.105-0.108, while CLAUDE.md:9 still states "first prize" as the goal.

### Gaps
- Position among compliant methods versus the unknown top-6: not knowable from local files.

---

## Q4. Signs of known agent failure modes (observations, each tied to evidence)

### Takeaway
Strongest evidence: (1) anchoring on one model family for 6 days; (2) incremental tweaks with sub-0.002 gains, judged against noise of about 0.0005-0.001; (3) several self-corrected unverified claims (F15, F16, "ceiling", QDM closure); (4) very long, partly redundant instruction/handoff files with stale pointers; (5) context loss around compaction handled by heavy file logging, with visible duplication and drift. Counter-evidence: gates written before runs, placebo/rotated controls, independent reviewer, a measured oracle ceiling, and repeated honest closures.

### Cited Findings (each followed by what the record shows)
**Anchoring on one family**
- All emulator work from 12-05 01:40 onward builds on the same template-resampling core (EXPERIMENTS.md 12-05 01:40-02:33 block; CLAUDE.md Architecture). IDEAS A1-A25 are one family except A13 (failed). The two adopted gains since 12-09 (A14 saturated cells, A16/A17 rain) were still within this core (EXPERIMENTS 12-10).
- The oracle-ceiling check measured "better emulator of this kind", not a different method family (EXPERIMENTS.md:130-145). It then concluded "0.12458 cannot be reached by a better emulator, however expensive" (same block). The gap between that conclusion and the top-of-board evidence (ranks 2-6 at 0.108-0.1107; organizer says rules prohibit index-level tricks) is not tested by any alternative-family experiment in the logs.
- The user explicitly asked for "the path which others might not take" (12-10); the response was the oracle-ceiling check and a decision not to start an expensive build (EXPERIMENTS.md:130-145 last bullet), then continued with in-family rain/score-form work.

**Incremental tweaks**
- Native noise 0.0005, lite 0.001 (CLAUDE.md Validation); accepted gains: +0.0012/+0.0004 (centring), +0.0015/+0.0008 (sat), +0.0013/0.0000 (qdm), +0.0005/+0.0003 (K_pr). Several are 1-2x the noise on one hold-out only; second-hold-out gains are near zero in A16 (+0.00001) and A17.
- The gate allows a pass with 126 at -0.0005 as long as the sum is +0.0005 (RULES.md gates). Observation: this permits adoption on SSP3-7.0 alone (the extrapolation-friendly hold-out); the ledger row 12 notes the mapping "validated only where the hold-out extrapolates least".
- 39 commits on 12-10 alone; many are single-gate micro-iterations (git log).

**Confirmation bias / unverified claims**
- F15 and F16 written as findings with J-grade evidence, corrected as M6 (LESSONS.md).
- "SSP2-4.5 is interior" was false in aerosols and was used to deprioritize the hold-out that resembled the test (REVIEW_final_week.md objection 1; PROBLEM.md section 10 row 5; LESSONS F18).
- Idea rows carry predicted gains that mostly fail: A2 "+0.0005" -> reviewer says "WRONG"; A4 "+0.001" -> bound +0.0017, realized negative (REVIEW row c; IDEAS A4h).
- A prediction anchored on public-recipe proportion (row 3, 0.100) and on hold-out proportion (rows 8, 11) worked in 4 of 4 uploaded native cases; row 3's anchor and rows' bands are tied to hold-out gains of the same family. N is small.
- Observation: ledger prediction of the board for A14 rested on "65 % / 95 % of the SSP3-7.0 gain"; the 95 % came from A14 itself, so row 12-13 predictions inherit a 2-point calibration.

**Overlong instruction files and handoff clutter**
- 8 core files total about 260 KB; HANDOFF.md 44.5 KB with 27 stacked update blocks (7 on 12-10); NEXT_SESSION.md stale vs HANDOFF top (see Q1). IDEAS.md header stale (v7 as reference). CLAUDE.md has current cfg string, kernel recipes and file-check recipe (60 lines but 15.6 KB, with multi-hundred-character lines).
- CLAUDE.md says "Read before doing anything" with 10+ items; PLAYBOOK section 13.7 adds the session protocol; PLAN Step 0 adds more.
- Duplicate sources of truth: score and slot status appear in CLAUDE.md:9, HANDOFF top block, IDEAS header, PLAN_final_week section 1, NEXT_SESSION "State in five lines", RULES board table. At least IDEAS header, NEXT_SESSION, RULES table and PLAN section 1 are behind the HANDOFF top block as of 12-10 18:00.

**Lost context / compaction**
- CLAUDE.md last bullet: "context gets compacted"; PLAYBOOK rule 8 "What is not in a file did not happen". The session stopped 12-05 07:35 and resumed 12-07 08:36 (HANDOFF.md:178) with two slots expired (M5). Times in logs were corrected several times after the fact ("Logged times corrected to the clock", git 2b5f5c6; commits "Correct a log time" 12-08, 12-09; "Hand-over times from the clock" 12-09): the "from `date`" rule was broken at least 3-4 times.
- Hand-over commits recur ("Hand-over 12-10 08:42", "Hand-over 12-10 09:52", "Hand-over 12-10 10:01"), suggesting frequent session restarts/compactions on 12-10.

**Rule-edge behaviour to flag**
- A14 saturated-cell edit: "allowed by the letter, score-shaped in purpose" (IDEAS A14; HANDOFF UPDATE 12-10 10:09). Plan commits to disclose it openly. Related N1 line: "per-cell bias correction ... forbidden" applies to index maps; A14 edits daily temperatures (RULES.md N1). The only external check available is the organizers' reproducibility review; no organizer ruling on A14 recorded (COMMUNITY.md 3 rulings listed in RULES.md "Organizer rulings added 12-08": 757704, 765349, 766102 unanswered).
- RULES.md "Never" list says no fitting to leaderboard (N3). The record shows board points used for comparisons (v7lin) and "no value set from a score" claims; the 12-09 review had to catch A3 and A9 as board-derived (REVIEW objections 2-3).

**Controls and counter-signs (credit)**
- Gate-before-run pattern (e.g., A14-A24 rows state "gate written ... before the run"); rotated-state control that killed A7 (74 % of gain); placebo series that killed A2 (+0.00035 on a placebo vs +0.0002 for the real predictor, PROBLEM.md section 10 row 5); suspicion rule that caught M3; "re-check closed options at current settings" guard after QDM.
- The three-hold-out convention (370 / 126 / 585) plus oracle ceiling and decomposition diagnostics (`research/native_decomp.py`, `research/region_table.py`, ~55 research scripts) give a rich evidence base.

### Inferences
- Observation: the process is built to prevent overfitting to the leaderboard and rule violation, and does; the risk shifted to under-exploration (one family, tiny steps, strong prior that "better emulator" is the only route) and to documentation overhead (about 20 files of state, several stale).
- Observation: agent-reported numbers are generally verified by the main session or reviewers (PLAYBOOK section 6 "claim, not a fact") but I found no automated check that ledger/IDEAS/HANDOFF agree.
- Observation: the same session both writes gates and reads results; independent review was applied to plans once (12-09) and to member-sampling noise once (12-10), not to each build plan (8 BUILD plans; only PLAN_final_week.md has a REVIEW file).

### Gaps
- Chat transcripts were not read; user instructions are known only through quotes in HANDOFF/EXPERIMENTS (e.g. "No, hold the slot", "Yes, build and test", "focus in the path ... other might not take").
- Whether other teams' leaderboard jumps (e.g., +0.0028 for webmaking) use methods outside our family is unknown (COMMUNITY 8.3 lists them with [inf] labels only).
- No evidence either way in these files on compute cost beyond statements of GPU queue/quota (HANDOFF.md:17 "GPU quota resets in about two days").
