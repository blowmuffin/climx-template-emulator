# PLAN_final_week.md — review of 12-04..12-09 and the plan to the deadline

Written 12-09 by the main session after a full re-read of `EXPERIMENTS.md`, `LESSONS.md`, `RULES.md`, `PLAYBOOK.md`, `docs/COMMUNITY.md` (with a third community sweep, section 7) and today's leaderboard; revised the same day after an independent review (`plans/REVIEW_final_week.md`, section 9 below). No code in this file. Deadline 12-15 16:29 IST. Six upload slots are left: 12-10 to 12-15 (each opens 05:30 IST).

## 1. Where we stand

| Fact | Value | Grade |
|---|---|---|
| Our best | v7 = 0.10262 (ref 59580591), rank 77 of 384 | S |
| Line for the top 6 / top 3 / first | 0.10809 / 0.11041 / 0.12458 | board, 12-09 11:58 IST |
| Teams above us | 76; 44 at 0.105 or more; 6 at 0.108 or more (unchanged since 12-04) | board |
| The board | is the final ranking, no hidden split; the two selected uploads count, the better one first | N (organizer) |
| Our uploads | lite -0.496; v3 0.10185; v7lin 0.09508; v7 0.10262. Predictions for the three full-resolution files were off by 0.001, 0.003, 0.0001 | S |
| Hold-outs of v7 (native, stride 3) | SSP3-7.0 0.17801, SSP1-2.6 0.04005; SSP5-8.5 0.2084 (v3 settings) | T |

## 2. What the review found

**Right.** Full resolution, the 364-day 2100, the expected-value target, a driver with memory, pool centring: each was measured on hold-outs and held on the board. The ledger's predictions are accurate, so hold-outs can be trusted for changes of the warming-level response.

**Wrong or untested.**
1. **"We are at the ceiling; the teams above fit the board"** was a judgement logged as a finding (F15). The sweep of 12-09: no public notebook produces 0.105 within the rules; the two best-scoring public notebooks are index-level blends that read other notebooks' output files (not allowed); two teams that asked the organizers careful rule questions sit at 0.1074 and 0.1077 with 23-30 uploads. A compliant method does get there. What they asked about is small and allowed: same-year shares in later years, draws per latitude band, more members for rain, forcing-dependent sampling, a fixed-share mix of two procedures.
2. **The warming-path conclusion (F16) was overstated.** The +-0.1 K hold-out runs give a curvature of 0.36-0.44 per K^2. With the one board comparison (linear driver, -0.0075) the board's optimum would lie 0.04-0.12 K below our path, but one board point cannot fix both the optimum and the curvature, and the linear path differs in shape as well. Honest statement: the optimum is somewhere between 0 and -0.12 K. No file may be built from this (N3). **The path is closed for uploads.**
3. **SSP2-4.5 is not inside the training scenarios.** In warming level it is; in aerosols it is not: from about 2045 it is warmer and cleaner than every training year at its level (level 289.1-289.2 K with a sulphur term of 2.6-2.8; SSP3-7.0 at that level has 12, SSP5-8.5 7.8; SSP1-2.6 never passes 288.44 K). All late templates come from more polluted worlds. This is a systematic feature of the test that no hold-out reproduces exactly; SSP5-8.5 held out is the nearest mirror (cleaner than its SSP3-7.0 templates, sulphur range covered by the training runs). A sulphur response is therefore the one physical lever we have a reason for, and also a way to make things worse if it is fitted badly (SSP1-2.6 held out, where no clean-air year is left in the fit, lost 0.013).
4. **Selection matters because the board is final.** Only the best selected upload counts, so a file with the same expected score and a larger spread is the better draw, and an unused slot is a lost draw (two were lost on 12-05 and 12-06). A team with 30 uploads keeps its best one; we have used four.
5. **Process gaps against our own playbook:** no assumption register, no idea backlog, no table of board uses, gates set per idea, gains of 0.0005 judged by eye. Fixed on 12-09: `PLAYBOOK.md` section 13, `IDEAS.md`, `docs/PROBLEM.md` section 10, `RULES.md` (board table, rulings of 12-08, one gate for the last week written before the runs).

## 3. What is realistic

- Most likely end state: **best upload 0.1027-0.1040**. Chance of 0.105 or more: about 1 in 15-20. Chance of today's top-6 line (0.1081): about 1 in 100. No candidate has a validated expected gain above +0.0005; the hold-outs contain about 0.005 of unexplained regional offset, and nothing validated recovers it.
- What can still move the score: a sulphur response for the late, clean years (item 3 above; mirror hold-out +0.0003..+0.0005 on lite, size on the test unknown and possibly larger because the test's sulphur gap is larger), the half-year split of the spread response (bound +0.0017 on SSP3-7.0, realistic +0.0003..+0.0008), and the draw between equally reasoned variants (about 0.001 each way).
- The plan is built so that no slot is lost and each upload is the best-reasoned, widest-spread file available that day.

## 4. The work, in order

Gates for everything are in `RULES.md` ("Gates for the last week"); ideas and numbers in `IDEAS.md`.

**Step 0. Start of every session (15 min).** `date`; `plans/NEXT_SESSION.md`; top block of `HANDOFF.md`; the slot calendar (section 6); `docs/PROBLEM.md` section 10; status of every Kaggle notebook listed as running; the submissions list.

**Step 1. The 12-10 slot (no new code).** A1 (`native_K128_v8fs`) is on disk, checked, ledger row 9: it is the file for 12-10 unless A2 is built and checked by 22:00 IST on 12-09. The upload question goes to the user by 22:00 IST.

**Step 2. A2, the sulphur predictor (no new code; `so2` with `so2_tau` in the configuration).** Lite at v7 settings, weights 0.5 and 1.0, was run on 12-09 (`EXPERIMENTS.md`). If SSP5-8.5 gains 0.0003 or more and SSP3-7.0 is not below -0.0005: native hold-outs with centring (never run natively with it): SSP5-8.5 and SSP3-7.0 for the gate, SSP1-2.6 for the record; one scenario per notebook; GPU if the queue starts within 15 minutes, else CPU at stride 9 (about 1.8 h each). Build in parallel (6 CPU land parts + ocean, 5 at a time, about 6 h, or 25 min on a GPU). Join, file checks (`research/check_v8.py` pattern, rain indices must equal v7's), ledger row with the SSP1-2.6 number stated. It can go up only as a declared question (see `RULES.md`), with the user's yes.

**Step 3. One small Opus build from a plan the main session writes (`plans/BUILD_v9.md`).** Only three things, in this order:
- A4h: separate strength of the spread response for the warm and the cold half-year (per cell by its own seasonal cycle, so that both hemispheres are handled). Not per variable: SU and ID are both tasmax, TR and FD both tasmin, so only the season separates the loss (SU -0.019, TR -0.007) from the gain (FD +0.021, ID +0.015).
- A5: template choice by distance in two dimensions (warming level and log sulphur level), with one scale parameter. Late SSP2-4.5 then draws more from SSP5-8.5 than from SSP3-7.0 and cannot extrapolate.
- A placebo predictor for the lite script: a smooth random series (several seeds) used in place of the sulphur or slow series. A second predictor counts only if it beats the placebo's spread on the same hold-out. Also a scoring window option, so that SSP5-8.5 can be scored for 2015-2040 (inside the others in level and sulphur) and for the years its level stays inside SSP3-7.0's range.
- With every new option off the lite reference must come out to five decimals (0.24089 / 0.06305 / 0.26522) and the local dry run on the small stores must reproduce the old parquet hash. Lite first, then the local dry run, then Kaggle.
- Not built this week: block hold-outs inside a scenario (they leak the run's own decadal state and put the target's path into the driver fit), the run registry, the upload script, the fixed-share mixture (nothing worth mixing yet).

**Step 4. Screening and adoption.** Lite (136 s per hold-out) with the common gate; then native on both gate scenarios. What passes becomes part of the base; the next variant is one change from the new base. The last files are the base with everything adopted, decided before they are scored.

**Step 5. If nothing passes on a day:** the slot still gets a file, in this order: A2 as a declared question (if its mirror gate passed), A5, A4h, then a rebuild of the base with a different but equally justified member count (K=160 or K=96, natively flat) as a plain draw. Each with its reason in the ledger first.

**Step 6. Freeze on 12-14 22:00 IST.** Nothing running that feeds a file; the 12-15 slot takes a file already built. Write-up and repository package only if we are in or near the top 6 at the deadline (due from the top 6, grace to 12-22); the rebuild command, hash and seed of every upload are already in `EXPERIMENTS.md`.

## 5. Rules for the board this week (N3; full text in `RULES.md`)

- A file goes up because of a reason written before, from the training data or from physics; never because of what an earlier score implies about a number.
- One change per file. The warming path is closed. No file is assembled from the parts that scored well.
- Every upload gets a row in the board table of `RULES.md` the same day.

## 6. Slot calendar (IST)

| Slot opens | Candidate | Fallback | On disk and in the ledger by | User's step |
|---|---|---|---|---|
| 12-10 05:30 | A1 `native_K128_v8fs` (ready) | none needed | done | yes/no |
| 12-11 05:30 | A2 sulphur predictor, if its mirror gate and native runs pass | K=160 rebuild of the base | 12-10 22:00 | yes/no, knowing the SSP1-2.6 number |
| 12-12 05:30 | A5 or A4h, whichever passes first | the other of A2 / K rebuild | 12-11 22:00 | yes/no |
| 12-13 05:30 | the next of A4h / A5 that passed | best unscored file | 12-12 22:00 | yes/no |
| 12-14 05:30 | base with every adopted option | best unscored file | 12-13 22:00 | yes/no |
| 12-15 05:30 | a file already built by 12-14 22:00 | none | 12-14 22:00 | yes/no; **select the two best uploads on Kaggle before 16:29** |

Where the calendar is tight: the 12-12 slot needs the Opus build, lite screening, native hold-outs and a full build in about 34 hours; if it slips, the fallback goes up and the variant moves one day. An unused slot is lost. If a session ends before the upload question was asked, the next session asks it first.

## 7. Resources

- Kaggle: 5 CPU notebooks at a time; a full build is about 6 hours on CPU, 25 minutes on a GPU when the queue moves (it stalled on 12-07); a native hold-out is 16 minutes for two scenarios on a GPU, about 1.8 h per scenario on CPU at stride 9 and about 5 h at stride 3. One candidate (three hold-outs and a build) is about ten notebook jobs. This is the real limit.
- Laptop: lite runs only, one at a time.
- Agents: Opus builds from a code-free plan; Sonnet reads the forum (read-only); an independent reviewer for each plan.
- The user's $100 of Anthropic credits pay for Claude usage only and do not buy Kaggle time. Use: reviewer or research agents, and overflow if the subscription limit stops work in the last days (creating and entering the key is the user's step; a key is never typed into a chat).

## 8. What was verified on 12-09 before the hand-over

| Claim the plan rests on | How it was checked |
|---|---|
| A2 needs no new code | config keys traced by the reviewer through `kernels/emu_body.py` and `src/pipeline.py` (`members` reads `so2`, `so2_tau`; `Driver.so2_fast("ssp245")` needs only `cache/annual.npz`). Not yet run natively together with centring |
| SSP2-4.5 is clean and warm outside the training combinations | driver levels and sulphur terms from `cache/annual.npz`, computed by the reviewer and again by the main session |
| The two rulings of 12-08 | read in the forum dump (topics 757704, 765349) |
| No public notebook explains 0.105+ | 18 notebooks in every sort order, six sources re-pulled unchanged (`docs/COMMUNITY.md` section 7) |
| Curvature and the cost of a path offset | native +-0.1 K runs of 12-05; lite +-0.05 K at v7 settings on 12-09 (`EXPERIMENTS.md`) |
| Driver with historical weight 0.3 (was A3) | lite 0.24071 / 0.06534 / 0.26527 against 0.24089 / 0.06305 / 0.26522; the gain sits on SSP1-2.6, where the left-out fit runs warm, and does not carry to the full fit (path change -0.007 K on average). Closed, not uploaded |
| Build and hold-out times | from the logged runs |

## 9. Independent review (12-09, `plans/REVIEW_final_week.md`) and what changed

| Objection | Answer |
|---|---|
| SSP2-4.5 is not interior in aerosols; the sulphur gate must not skip SSP1-2.6 silently | accepted as a fact (section 2 item 3). The gate keeps SSP5-8.5 as the mirror, for the stated reason (SSP1-2.6 held out leaves no clean-air year in the fit), is written in `RULES.md` before the run, and the file can go up only as a declared question with the SSP1-2.6 number in front of the user |
| A driver with historical weight 0.3 is a third value on the path axis | accepted: closed, not uploaded |
| A combination of the parts that scored well is a file built from scores | accepted: dropped. The last files are the base with everything adopted on hold-outs |
| Gates differed per idea | accepted: one gate in `RULES.md`, one declared exception |
| A per-variable split cannot separate SU from ID or TR from FD | accepted: half-year split only |
| Block hold-outs leak; the pass mark could not fail | accepted: no block hold-out; placebo predictor and a scoring window instead |
| Calendar breaks at 12-12; packaging is premature | accepted: build reduced to three items, fallbacks named, packaging only if near the top 6 |
| Target too optimistic | accepted: section 3 rewritten |

## 10. How every later session plans

Each session ends by writing `plans/NEXT_SESSION.md`: what to do first, what is running on Kaggle (names, started when), which slot is next and what is proposed for it, what needs the user, and which rows of `IDEAS.md` and of the assumption register changed. The next session starts from that file and from the top block of `HANDOFF.md`. A new direction gets its own plan file and a reviewer before it costs a day.
