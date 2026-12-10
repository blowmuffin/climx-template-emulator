# ClimX: where we stand and the best plan for the last five slots

Written 2026-12-10 17:56 IST by the main session, after the agent-practice research (`reports/Kaggle AI agent practices.md`), a re-read of `HANDOFF.md`, `docs/PROBLEM.md` section 10, `docs/COMMUNITY.md` sections 1, 5, 7.6 and 8, `IDEAS.md`, the oracle and decomposition blocks of `EXPERIMENTS.md`, and outside sources on emulating extreme indices and on agent-driven Kaggle work (listed at the end). No code, no upload, nothing pushed.

## 1. The situation in numbers

| Item | Value | Source |
|---|---|---|
| Our board score | 0.10406 (v9sat), about rank 57 of 397 | HANDOFF 12-10 17:43 |
| Best checked file, not uploaded | `native_K128_v11kp_f64.parquet`, predicted 0.1054 (0.1046-0.1062) | ledger row 13 |
| Lines | top 0.12458 (KAIST, idle since 10-02); rank 2 0.11072; rank 3 0.11053; top-6 0.10809; rank 10 0.10761 | COMMUNITY 8.3 |
| Gap from v11kp to the top-6 line | about +0.0027 | arithmetic |
| Slots left | 12-11, 12-12, 12-13, 12-14, 12-15 (before 16:29 IST): five | calendar |
| Running | `climx-emu-v17a/b` (A18-A20), built `b12` (A22) waits for GPU, `v18a/b` (A23) wait; Kaggle GPU quota resets in about two days | HANDOFF, IDEAS |
| Prediction record | four full-resolution uploads landed within 0.0001-0.0012 of the prediction | PREDICTIONS |

## 2. Is first place, or the top 6, reachable?

**First place (0.1246): no, not by a fair method in five days.** Three independent pieces of our own evidence agree, and the outside literature supports the reading.
- *Oracle ceiling* (`EXPERIMENTS.md` 12-10 10:24): templates from the held-out run itself, i.e. a perfect response, gain about +0.01 on lite SSP3-7.0 (the interior hold-out); per index the oracle and our emulator agree within 0.01. On the board that is about 0.107-0.108.
- *Native loss decomposition* (`EXPERIMENTS.md`, `research/native_decomp.py`): setting each cell's 86-year mean to the truth's gains 0.014-0.018 on the hold-outs, and for rain indices the loss equals R² ≈ 2/86 per cell, the sampling noise of two 86-year means (the truth's own 1/86 cannot be removed by anyone). Most of what is left is the noise of the single truth realization.
- *Board structure*: 145 teams above 0.100, a dense plateau, the top-6 line frozen since 11-18, and no team in ranks 1-30 moving by more than 0.002 on 12-09/12-10. Teams at 0.108-0.111 have 26-95 uploads each. The best of 30 valid uploads sits about 0.002-0.003 above a typical one (assumption 8, graded R), which is the size of the gap between the plateau and the top 6.
- *Outside:* Tebaldi et al. (2020, ERL 15 074006) find that for most extreme indices the error of a pattern-scaling or time-shift emulator is dominated by internal variability; systematic error matters mainly for counts above a high threshold. That matches what we see (temperature indices near the oracle, rain at the noise floor).
- KAIST's 0.1246 predates the 10-15 README that bans index-level operations, and every top-3 entry is checked however old (forum 764830). Nothing public explains it. Chasing it would mean a new method family with no time left to validate it.

**Correction to the first report.** It says our ceiling "bounds the method family, not the task". That is only half right. The oracle uses our family with a perfect response, so it bounds the family. The decomposition, however, shows the remaining loss is mostly the truth's own noise, which bounds every method. The honest reading is that a different family could add at most a few thousandths, and nobody can show such a family in five days. The diversity critique still holds for the *process* (24 of 25 ideas in one family since 12-05); it does not mean a hidden +0.02 exists.

**Top 6 (0.1081): unlikely, but not impossible.** It needs about +0.0027 over v11kp. Open validated ideas add +0.0003 (A22) and +0.0005 (A23, if it passes). The rest would have to come from the spread between equally valid files on the board, which is luck and cannot be planned. **Realistic target: 0.1055-0.1065, roughly rank 25-40.**

## 3. What the outside research changes for us

From the agent-practice research (full report: `reports/Kaggle AI agent practices.md`), plus sources read in this session:
1. **Our validation discipline is already above what agent studies show is typical.** Pre-registered predictions, two hold-outs, placebos and a written ban on board fitting are the guards most agent loops lack ("Chasing the Public Score", arXiv 2604.20200: 12 of 13 agents exploited visible labels under pressure; METR 2025: reward hacking in 30 % of RE-Bench runs). Keep them unchanged.
2. **Agents prefer easy local wins and declare ceilings early** (Lukyanenko, ROGII silver write-up, 2026-09-10: the agent preferred seed averaging, claimed the ceiling was reached, and wrote wrong conclusions into memory; the winners reframed the task). Our ceiling is measured, not claimed, so it stands, but the same write-up is a warning to grade every "closed" entry by its number, which `IDEAS.md` section C already does.
3. **Selection by validation overfits** (AIRA, arXiv 2507.02554: choosing by validation instead of test costs 9-17 medal points; keeping the top few candidates recovers part). For us, each upload is a draw that counts. The right policy is to upload a *different validated file each day* and choose the finals among them, which is what "an unused slot is a lost draw" says.
4. **Statistical promotion gates and a cross-vendor or blind critic** (kaggriculture-agent-loop: paired CI on fixed seeds, re-test on a new seed band when a result looks too good; kaggle-war-room: a critic that does not see the planner's reasoning). Our gates use a fixed noise threshold, not a paired interval; B2 (paired bootstrap) is deferred. Too late to change the gate; a blind Sonnet review of each build is cheap and can be added today.
5. **Human approval that does not reach the human stalls everything** (kaggriculture: nine days of stalled submissions). Two of our slots were lost the same way (12-05, 12-06). One question a day, asked early, fixes it.

## 4. The plan for 12-11 to 12-15 (ranked by expected value)

| Day | File | Why | Expected board | Needs |
|---|---|---|---|---|
| 12-11 | `native_K128_v11kp` (row 13) | best checked file; v9sat + rain mapping + 200 rain members, all three passed natively | 0.1054 | the user's yes |
| 12-12 | `native_K128_v12kpall` (A22, rain from the whole pool) if its build checks pass; else the best A18-A20 option that passed v17a/b | +0.0003 predicted, evidence from the A17 whole-pool variant | 0.1057 | GPU for b12, checks, ledger row, yes |
| 12-13 | A23 (stronger temperature centring at the build's distance) on top of 12-12's file, only if v18a/b pass the written gate | +0.0005 if it passes | 0.106 | two GPU hold-outs and one build before 12-13 05:30 |
| 12-14 | the next passing option, one change at a time; if none passed, a rebuild with a different but equally justified member count as a plain draw (`PLAN_final_week.md` step 5) | a draw from the same expected value | 0.1055-0.106 | build by 12-14 |
| 12-15 | a file already built before the 12-14 22:00 IST freeze | the last draw | same | nothing new runs |

**Finals (the user chooses on Kaggle):** the best-scoring upload, plus, as the second, the best upload **without** the saturated-cell edit (A14) if the user wants a hedge against a ruling on it. If every file carries A14, v7 (0.10262) is the clean hedge already on the board.

**GPU order** (quota is short until it resets in about two days): b12 build first (it feeds 12-12), then v18a/b, then anything else. Do not push a third session; it queues.

**Process changes for these five days (cheap, from the audit):**
1. One upload question a day, asked as soon as the file is checked, with file name, SHA-256 and the ledger row; the decision stays with the user.
2. A blind Sonnet reviewer for each build: it gets the diff, the hold-out log lines and the file-check output, not our conclusion, and answers "does this file do what the ledger row says, and does anything break RULES N1/N1b/N3".
3. One current-state block on top of `HANDOFF.md`; older blocks moved to an archive file after the deadline (not now: moving files costs time and risks losing context).
4. The submission hook from the first report (blocks `kaggle competitions submit` unless the file's SHA-256 is in `PREDICTIONS.md`): a guard the user adds, if they want it.

**What not to do:** start a new method family; tune anything to the board (N3); touch index maps (N1); copy or blend anyone's files; push more than two GPU sessions; spend time on the write-up package unless we are near the top 6 on 12-14.

## 5. Sources read in this session (beyond the five research notes)
- Lukyanenko, "How AI agents helped me win a Kaggle silver medal — and how they failed me", 2026-09-10: https://andlukyane.com/blog/rogii-geosteering-kaggle
- kaggriculture-agent-loop README (run 2026-08-30 to 09-20): https://github.com/Shinzo0821/kaggriculture-agent-loop
- kaggle-war-room README (undated): https://github.com/JunhaoLiXD/kaggle-war-room
- claude-code-kaggle-grandmaster README (undated): https://github.com/TranBaDat2607/claude-code-kaggle-grandmaster
- ClimX challenge page and baseline pages: https://ipl-uv.github.io/ClimX/
- Tebaldi et al. 2020, "Emulating climate extreme indices", ERL 15 074006 (title, abstract-level only; the PDF text was not readable): https://www.osti.gov/pages/servlets/purl/1728606
- Not readable: the Kaggle write-ups "101 place Pure Claude-Code Solution (Got Removed from Competition)" (BirdCLEF 2026) and "2nd Place - Claude Code and Codex - GPU LogReg" (Playground S6E4) returned titles only; the MIT daily-Tmax emulator PDF returned 404; arXiv 2408.05288 returned unreadable PDF bytes.
