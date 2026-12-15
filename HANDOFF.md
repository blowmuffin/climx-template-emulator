# HANDOFF — ClimX main track (resume here)

**12-15 20:56 IST: COMPETITION CLOSED.** Final: rank 52 of 475, 0.10526 (v19mix, ref 59902531); private = public for every file. Top 0.12458 (KAIST CILAB, last submission 10-02), 2nd 0.11726, 3rd 0.11090. Repo public since 12-15 16:35 IST: https://github.com/blowmuffin/climx-template-emulator. Nothing left to run.


- **12-15 10:36 IST: LAST SLOT USED. `subs/native_K160_v19mix_f64.parquet` uploaded on the user's yes (ref 59902531): public 0.10526**, our best (v14k 0.10524, v18h1850 0.10508; row 18 expected 0.1053). No slots left; deadline 16:29 IST. Left for the user: choose the two finals on Kaggle (v19mix 0.10526 and v14k 0.10524). Writeup: `docs/WRITEUP.md`.
- **12-15 09:20 IST: A50 closed** (three-sum +0.00145, line +0.00156). Last-slot file unchanged: `subs/native_K160_v19mix_f64.parquet` (row 18). **No upload without the user's yes** (user repeated 'dont upload' 08:2x). Slot closes 16:29 IST.
- **12-15 04:48 IST: decision ready.** A49 closed (three-sum +0.00027, gate missed). Last-slot file by the written rule: `subs/native_K160_v19mix_f64.parquet` (SHA-256 c07c63ce9210d0422b1bb455fe0365b8d62fe07e4fc5dfb1668e21d5a1febbc9, row 18). **Do not upload without the user's yes.** Slot closes 16:29 IST 12-15.
- **12-14 22:24 IST, USER: "dont submit until i say".** The standing slot-end authorization is withdrawn for the last slot (UTC 12-15). No upload, by timer or otherwise, without the user's explicit yes in chat. Keep the file ready and remind the user before 16:29 IST 12-15.
- **12-14 21:33 IST: last-slot file ready**: `subs/native_K160_v19mix_f64.parquet` (SHA-256 c07c63ce...a1febbc9, ledger row 18, file checks `cache/log_check_b19.txt`, blind review `cache/review_v19mix.md` answered in `EXPERIMENTS.md`). Upload in UTC 12-15 (05:30-16:29 IST 12-15): list submissions first, one submit, record the score. A49: GPU v29a/b queued since 14:04 without starting; CPU single-variant copies `v29acpu/bcpu/ccpu` pushed 21:32 (about 9 h, due about 06:45; reference `cache/v27a0/b0/c0`, note in `IDEAS.md` A49). A49 replaces the mixture only if it passes its gate AND a GPU build of it is checked by 14:30 IST. Watchers die with the session: `bz39w5ajw` (v29 download), `b8ero5o51` (timer 14:30). To do if v19mix is uploaded: one line in `docs/MODEL_CARD.md` that the two pools' realizations are pooled with equal weight.
- **12-14 14:04 IST: A48 native done**: mix -0.00021 / +0.00125 / +0.00022 (370 / 126 / 585), gate missed by 0.00001 on 370, three-sum +0.00126: the mixture `native_K160_v19mix` is the last-slot file under rule step 3 unless A49 (v29a/b/c, v29a queued) beats it. GPU build `climx-emu-b19` running since 13:32 -> `cache/b19`; then file checks, ledger row 18, blind review, upload after 05:30 IST 12-15.
- **Last-slot work, state 12-14 09:33 IST 12-14** (gates A48, A49 and the last-slot rule in `IDEAS.md`): `mix` option implemented by an Opus agent (commit after 'v19: mix option'; off byte-identical on lite and small stores, mix == (A+B)/2 exact, logs `cache/log_v19_*.txt`). Lite mix (370 / 126 / 585): K=128 0.24468 / 0.06476 / 0.28225 against 0.24464 / 0.06346 / 0.28166; K=160 0.24477 / 0.06574 / 0.28208 against 0.24478 / 0.06408 / 0.28162. Native A48 so far: ssp370 1850-pool 0.18018, mix 0.18104 against 0.18125 (-0.00021: misses the gate line -0.0002 by 0.00001, so A48 cannot be a gate-passed file; rule step 3 still open). Running: hold-outs v28b (585), v28c (126) queued on GPU since 08:36 / 09:02, CPU copies `v28bcpu`, `v28ccpu` running since 09:10 (about 8 h); A49 notebooks v29a/b/c waiting for GPU (watcher `bvb486ilb`); mix build `native_K160_v19mix`: GPU notebook `climx-emu-b19` not yet accepted (2 GPU sessions held by queued v28b/c), CPU shards `b19s0..s5`, `b19so` (s0-s2 running since 09:32, rest pushed as CPU sessions free, watcher `b0tikai7e`, output `cache/b19s`; join with `src/join_shards.py`). Last-slot timer 15:30 IST 12-15 (`bc9dk0h2k`); fallback row 16.


- **Upload 12-14 07:08 IST: `subs/native_K160_v18h1850_f64.parquet`** (SHA-256 0c9a697d…0b93ff, ref 59839303): public **0.10508**, -0.00016 against v14k 0.10524 (row 17 expected 0.1050). Uploaded in the UTC 12-14 slot, 22 h before its slot-end time, because no gated file can arrive (idea session, passes 10-13 empty) and an early upload cannot be lost to a sleeping laptop. Board best stays v14k; finals by score: v14k 0.10524, v18h1850 0.10508 (v11kp 0.10490 third). **One slot left: UTC 12-15, 05:30 to 16:29 IST 12-15**; fallback row 16 (v15h1850), timer 15:45 IST.


- **`native_K160_v18h1850` built and checked (12-14 06:39 IST; build `climx-emu-b18`, GPU, 05:41-06:38; log `cache/b18`, checks `cache/log_check_b18.txt` against v14k)**: pool 419 years (hist 1850-2013), land T K=160 `|dg|` mean 0.405 max 0.958, 291 templates; rain K=200 `|dg|` 0.495, 319 templates. 4,755,456 rows, order right, finite, `check_submission` passed, all 15 land means inside the range of the three truths; shifts against v14k are small (largest late: R95p +0.23, WSDI -0.15 early). float32 SHA-256 3e25b48785b482d39009cde37156d16040088fdab0e8bcc50c17824d30bf7188; **upload copy `subs/native_K160_v18h1850_f64.parquet` SHA-256 0c9a697db9a58799b4a39100412fe390f2b54c63972c3788323c37784d0b93ff**. Ledger row 17, expected 0.1050 (0.1043-0.1057). Plain draw for the last slot; no gate.


- **Build `climx-emu-b18` pushed 12-14 05:42 IST (user's yes 12-14: "Build K=160 + 1850 pool")**: plain draw for the last slot (UTC 12-15), no gate. Folder copied from `climx_emu_b15` (src as of 12-12), CFG = v15h1850 with `K=160`, name `native_K160_v18h1850`. No hold-out exists for this cfg. Watcher downloads to `cache/b18`; if QUEUED over 75 min, push a sharded CPU copy (pattern `climx_emu_v10s0..4`).


- **Slot count corrected (12-14 01:52 IST):** slots are UTC days (reset 05:30 IST). The 01:49 IST upload used UTC 12-13. **Two slots remain:** UTC 12-14 (until 05:30 IST 12-15) and UTC 12-15 (05:30 IST to the 16:29 IST deadline). Timers: 04:45 IST 12-15 and 15:45 IST 12-15. Fallback for the first: ledger row 16 (v15h1850). Fallback for the last: not chosen.


- **Upload 12-14 01:49 IST: `subs/native_K160_v17tilt_f64.parquet`** (SHA-256 9d210a035cd340e18be7a7696a80b53d9883e996d1c2dd28d1eac0cbe1fcc155, ref 59827180): public **0.10465**. Below v14k (0.10524) by 0.00059; ledger row 15 expected 0.1053, range 0.1046-0.1060. Uploaded 3 h before the 04:45 slot-end time because the file had passed A47 and the blind review and nothing else could arrive for this slot. CPU cross-check of v27c1 (`cache/v27c1cpu`): ssp126 tilt 0.04097, equal to the GPU run. Board best stays v14k 0.10524; finals by score: v14k, v11kp 0.10490. Lesson candidate: a gate passed with every delta under native noise (three whole-run deltas sum +0.00015) gave a board loss of 0.0006; tilt is closed. One slot left: 12-15 before 16:29 IST, nothing gated.


- **Blind review of v17tilt (12-13 23:12 IST; Sonnet, evidence pack `cache/review_v17tilt_pack.md`, report `cache/review_v17tilt.md`)**: meets A47 as written (it re-ran `a47_score.py`, same numbers); no N1/N1b/N3 objection (tilt changes template-year picks, before the index code; nothing chosen from the board); file 4,755,456 rows, finite, hash equals the ledger. Objections and answers: (a) every delta is below native noise 0.0005: accepted, expected board gain about +0.0002, range in ledger row 15 stands (0.1046-0.1060). (b) forking paths, three formulations of one option (A39 lite fail, A42 void, A47 on late-like years): accepted as moderate; the A47 window was fixed from pick geometry before any native number and condition (4) only tightened it. (c) placebo lenient (random years often have equal picks) and the ssp370 gain sits mostly in 2041-70 (+0.00025): accepted, not checked further; it does not change the gate. (d) tilt off not re-verified by the reviewer: it was verified at the b17 build (off = v14k cfg, bit-identical lite). Reviewer's probability of beating 0.10524: about 0.55. Decision: v17tilt is the gate-passed file for the 12-14 slot, upload at 04:45 IST.


- **A47 verdict (12-13 23:08 IST, all 6 runs; `research/a47_score.py`; logs `cache/v27{a,b,c}{0,1}`)**: PASS by the written gate, with thin margins. ssp126 K=160 0.04133 -> tilt 0.04097, whole -0.00036 (condition (2) line -0.0004: pass by 0.00004; 2041-70 -0.00022, 2015-40 -0.00003; no late-like years). (1) late-like 370+585 +0.00029 >= +0.0002; (3) whole 370+585 +0.00051; (4) both above placebo p80 (ranks 0.87, 0.985). Sum of the three whole-run deltas +0.00015, below native noise 0.0005. v27c1 ran on GPU 21:48-22:08 IST after 7.7 h queued. Next: blind review of `subs/native_K160_v17tilt_f64.parquet` before the 04:45 IST 12-14 upload.


- **A47 partial read (12-13 16:59 IST, 5 of 6 runs; `research/a47_score.py`, logs `cache/v27{a,b}{0,1}`, `cache/v27c0`)**: ssp370 whole +0.00031, late-like (14 years, 2043-2062) +0.00015, placebo p80 +0.00012, rank 0.87; ssp585 whole +0.00020, late-like (16 years, 2040-2058) +0.00015, placebo p80 +0.00008, rank 0.985. Condition (1) late-like sum +0.00030 >= +0.0002: pass. Condition (3) whole sum +0.00051 >= -0.0005: pass. Condition (4) both > 0 and >= p80: pass. Condition (2) ssp126 whole >= -0.0004: open; K=160 reference 0.04133 (v27c0), tilt run v27c1 stuck QUEUED on GPU since 14:06, CPU copy `climx-emu-v27c1cpu` running since 16:35. No verdict until (2) is read.

**Deadline 2026-12-15 10:59 UTC (16:29 IST). 1 submission per day (resets 05:30 IST); up to 2 finals; the public board is the final ranking (organizer, forum 756766).** The block below is the whole current state; older blocks go underneath as history.

## STATUS 12-13 09:45 IST (read first)
- Board 0.10524 (v14k). 12-14 slot-end file: `subs/native_K160_v17tilt_f64.parquet` (row 15), wake 04:45 IST (`bc9q18xcm`).
- **Two sessions** (CLAUDE.md): this is the runner; the idea session writes `plans/IDEA_QUEUE.md`; send it one line after every event.
- **A47 (queue Q2) running:** native tilt on build-like years, gate written 09:36. Six one-variant notebooks `climx-emu-v27{a,b,c}{0,1}` (370/585/126 x K160 / K160+tilt); a0, a1 pushed 09:37, the rest chained by a background script that downloads to `cache/v27XY`. Score: `.venv/Scripts/python.exe -P research/a47_score.py`. Pass -> v17tilt becomes gate-passed -> blind review.
- **v18 workflow `wf_a843a144-ccc`:** qeps 0.05 / 0.3 and tasder are flat on lite (fail); srcfx running; then counts and skeptic.
- Laptop GPU allowed (user 12-13): `D:/kaggle/venv_gpu` (torch 2.14.1+cu130). lite_cv has no device key yet.

## STATUS 12-13 08:20 IST (read first)
- Board 0.10524 (v14k). 12-14 slot-end file ready: `subs/native_K160_v17tilt_f64.parquet` (row 15), wake 04:45 IST (`bc9q18xcm`).
- **Running for 12-15:** workflow `wf_a843a144-ccc` (plan `plans/BUILD_v18_small_options.md`, IDEAS A43-A46 gates written 08:16): Opus implements `qeps`, `tasder`, `srcfx` (+ placebo); serial lite runs `cache/log_lcv_1213_*.txt`; A46 counts; skeptic. A passer then needs native 370 + 126 on Kaggle (12-14), a build, checks, row, by 12-15 ~15:30 IST.

## STATUS 12-13 07:31 IST (read first)
- Board 0.10524 (v14k). b17 built and checked: `subs/native_K160_v17tilt_f64.parquet` (SHA-256 9d210a03…), ledger row 15 (gate-failed; removes the SSP2-4.5 pick gap that no hold-out can test).
- **12-14 slot:** wake at 04:45 IST (background `bc9q18xcm`). If no gated file exists by then, upload row 15 under the standing slot-end authorization: re-hash, list submissions first, one submit, record the score. 12-15 fallback: v15h1850 (needs its own row).

## STATUS 12-13 06:23 IST (read first)
- Board 0.10524 (v14k). Divergence pass 6 done: 40 ideas, top 10 killed (`EXPERIMENTS.md` 12-13 06:14).
- **On Kaggle:** `climx-emu-b17` (v14k + `tilt=1` -> `native_K160_v17tilt`), the 12-14 slot-end fallback in place of the 1850 file (reason in `plans/BUILD_v17_tilt_clip.md` addendum). After it finishes: download to `cache/b17`, `check_build.py` vs v14k, f64 copy, SHA-256, ledger row 15, upload at about 04:50 IST 12-14 if no gated file exists (wake set for 04:45).

## STATUS 12-13 06:00 IST
- Board 0.10524 (v14k). Closed since 04:58: b16 is bit-identical to v11kp (wscale no-op on SSP2-4.5; lesson in `LESSONS.md`), A42 (tilt mechanism test) void at step 1.
- **Running:** divergence pass 6 as workflow `wf_a52eadcb-d1c` (two blind proposers, `research_notes/divergence_pass_6a|6b/ideas.md`, then a verifier with kill tests `research/d6_*.py`). Background wake at 04:45 IST 12-14 for the slot-end upload.
- **12-14 slot-end fallback** if no gated file by 04:50: `subs/native_K128_v15h1850_f64.parquet` (A31 failed its gate natively -0.00073 / +0.00112 / -0.00083; checked 12-12 11:32; it does change the SSP2-4.5 picks: 272 templates vs 261). Needs a ledger row and its SHA-256 re-checked before the upload.

## STATUS 12-13 04:58 IST
- **Board 0.10524: `native_K160_v14k_f64.parquet` (ref 59776679) uploaded 04:54 under the user's slot-end authorization; new best (v11kp 0.10490).** Finals to select by score: v14k and v11kp. The 12-13 UTC slot opens 05:30 IST and ends 05:30 IST 12-14.
- Closed tonight with numbers: A37 (a, c gave reasons; b, d nothing), A38, A39 `tilt`, A40 `sclip`, A41 (native: `same_frac` fails; `wscale=1.5 wcand=1.74` +0.00029 / +0.00002 / +0.00092, below its line but positive on all six measurements).
- **05:58: b16 is bit-identical to v11kp (wscale is a no-op on the SSP2-4.5 picks); not a fallback.** Old line: `climx-emu-b16` (pushed 04:57): build of v11kp + `wscale=1.5 wcand=1.74` -> `native_K128_v16ws`. It is the fallback for the 12-14 05:00 slot-end upload (not a gated file). To do: download to `cache/b16`, `research/check_build.py` (reference file inside the script: switch to v14k or keep v11kp, the one-change base), f64 copy + SHA-256, ledger row 15, blind review.

## STATUS 12-13 01:41 IST
- **User goal 12-13 ~01:35 (/goal): "make sure that before todays slot goes to waste u also upload the best we have at 30 before the slot goes to waste ... keep improving".** Read as a standing authorization: about 30 min before each slot resets (05:00 IST for a 05:30 reset; for 12-15, before the 16:29 deadline), if no gated file exists, upload the best checked file not yet uploaded. It overrides the 01:15 "option A" for the end of each slot only. Competition rules unchanged.
- Today's candidate at 05:00 IST: `subs/native_K160_v14k_f64.parquet` (ledger row 14, SHA-256 e470df2c...82e1a2 re-checked 01:40, blind review clean with notes). Background wake at 04:55 IST.
- **On Kaggle (pushed 01:43):** `climx-emu-v26a` (370), `-v26b` (126); `-v26c` (585) is pushed by a background loop when a GPU frees. Each has 3 variants: v11kp reference, `same_frac=[0.6,0.31]`, `wscale=1.5 wcand=1.74` (gate `IDEAS.md` A41). If the session died: push v26c by hand, `kernels output ayushkasare/climx-emu-v26X -p cache/v26X`, grep `LOSO`.
- **Running:** workflow `wf_009b0425-56b` (A39 `tilt`, A40 `sclip`, plan `plans/BUILD_v17_tilt_clip.md`, gates in `IDEAS.md`; edits `src/core.py`, `src/pipeline.py`, `research/lite_cv.py`: no `make.emu` until it is reviewed and committed).

## STATUS 12-13 01:15 IST
- **User decision 12-13 01:15 ("option A"): the slot rule stays strict for the last three slots. A slot goes only to a file whose mechanism passed its gate; the K=160 draw (`native_K160_v14k_f64.parquet`) and the 1850 file are not offered again unless the user asks. Unused slots are accepted.** The working-target question (plateau top 0.108-0.111 vs first place) is unanswered.
- **01:25: workflow done (A37/A38, `EXPERIMENTS.md` 12-13 01:25).** A38 closed (worse on every hold-out); A37b dropped; A37d no lever by size. Two reasons for new code remain: A37a (SSP2-4.5 build picks run 0.26 K cooler than the target late; a pick tilt in `core.nearest_picks`) and A37c (3 % of cell-months with spread slope above 0.2 per K; a slope clip). Neither has a row or gate yet; nothing runs.
- (done) workflow `wf_f9e3e518-df0` (A37 four free counts, A38 aerosol species in the driver; gates in `IDEAS.md`, commit cb737ff), serial light local jobs, logs `cache/log_a37_*.txt`, `cache/log_a38.txt`. If the laptop restarted: resume it with the script under the session's workflows folder, or run the items by hand.

## STATUS 12-13 00:49 IST
- **A36 sweep finished and CLOSED: 16 options re-run on the current base, none meets the gate (tables in `EXPERIMENTS.md`). Nothing is running. The 12-13 slot is open from 05:30 IST; no gated file exists. Start from `plans/NEXT_SESSION.md` (steps 2 and 3 are done; the queue is step 2's list).**
- **22:46: `docs/COMPONENTS_1213.md` written (public recipes against ours: 13 differences never tested, 8 on an old base only; queue in `plans/NEXT_SESSION.md` step 2). The A36 lite sweep (16 rows) runs in the background: read `cache/log_lcv_1212_sw_*.txt`, compare with 0.24464 / 0.06346 / 0.28166, log every row, finish missing rows.**
- **Next session: start from `plans/NEXT_SESSION.md` (written 12-12 19:18): state, measured limits, working target 0.108-0.111 (top of the rule-compliant plateau), work plan in five steps, traps.** Since the last line below: A35 (`amp` 0.85 / 0.95 / 1.0) and `asym` re-run on the current base, both flat and closed; `CLAUDE.md` updated; nothing is running; no idea is open; the 12-12 slot stays held.
- **17:58: community refresh: a new team at 0.11726 after three uploads (rank 2), ours rank 53 of 435. Divergence pass 5 and its five checks (workflow, each re-run by a skeptic): all killed or no lever; ceiling re-measured at 0.114-0.116 on the board. User said "Keep searching anyway" (12-12). Known non-score issue: thresholds come from the packed hist store (WSDI / CSDI / R95p differ from the official path in up to 2.6 % of member-year values, score effect about 1e-6; relevant only for a recompute).**
- **11:10: divergence pass 4 done (different proposer model): A34 (half mixture of the 1961 and 1850 pools) closed by its kill test (-0.00013 / +0.00049 / +0.00019). No open idea.** `climx-emu-b15` may still be running; its file is not offered.
- **The user holds the 12-12 slot ("No, hold the slot", 12-12 10:48, asked about `native_K160_v14k_f64.parquet`, ledger row 14).** That file is not uploaded and is not offered again unless the user asks; the user's choice follows the stricter rule (a slot only for a file whose mechanism passed its gate), so plain draws are not proposed again without a new reason. `climx-emu-b15` (`hist_from=1850` build) was pushed as an option before this answer; it failed its gate and is not a candidate.
- **Board 0.10490 (v11kp, ref 59695140, uploaded 12-11).** The 12-12 slot is open (since 05:30 IST) and **no checked file is waiting for it**. Slots left: 12-12, 12-13, 12-14, 12-15 (deadline 16:29 IST).
- **09:44: `climx-emu-b14` pushed (v11kp with K=160, `native_K160_v14k`), the plan's fallback draw for the open 12-12 slot (ledger row 14, predicted 0.1050). To do: download to `cache/b14`, checks against v11kp, f64 copy + SHA-256, blind review, ask the user. No upload without the user's yes.**
- **A33 (level-weighted fit) closed 09:42 on lite** (research key `fith=` in `lite_cv.py`): SSP1-2.6 wants pool size, SSP5-8.5 wants nearness; the present pool and fit sit at the balance (A28, A31, A32, A33).
- **A32 (pool start 1976 / 1991) closed 09:08 on lite**: the start year only trades SSP1-2.6 against SSP5-8.5. What the A31 arrays showed is in `EXPERIMENTS.md` 12-12 (offset on SSP1-2.6 down 10-16 %; early period and extrapolation pay).
- **A31 (historical pool from 1850) closed 12-12:** native -0.00073 / +0.00112 / -0.00083, gate failed. Everything opened on 12-11 is closed (A18-A20, A22-A24, A26-A31; divergence pass 3). Nothing runs locally or on Kaggle.
- **GPU quota:** spent on 12-11 (user saw 7 min left); it reset Saturday 05:30 IST (the queued GPU runs started after it). Hold-outs also run on CPU with identical scores (`gpu=False`, 5-7 h at stride 3); use CPU unless the quota is known.
- Measured ceiling: a perfect expected-value emulator is about 0.115 on the board (`research/ev_ceiling_native.py`); our gap is per-cell 86-year offsets (`research/ev_gap_parts.py`).
- **Open for the user:** the two finals (v11kp 0.10490 and v9sat 0.10406 by score). No idea is open; a new one goes to `IDEAS.md` with its gate first.

## STATUS 12-11 21:14 IST
- **Board 0.10490 (v11kp, ref 59695140, uploaded 12-11 14:27).** The 12-11 slot is used; the next opens 05:30 IST 12-12. No checked file is waiting.
- **In work: A31, historical years 1850-1960 in the native pool.** Lite gate met on the current base (-0.00042 / +0.00151 / 0.00000). Plan `plans/BUILD_v16_hist1850.md` (b6349f9); Opus agent building (store part C, cfg `hist_from`; edits `kernels/store_body.py`, `kernels/make.py`, `src/native.py`, `src/pipeline.py`: no `make.emu` before its commit). **Next, by the main session:** push `kernels/store_c` (private CPU notebook, reads the mirror `dtdoww/climx-full-resolution-data`), compare the logged SHA-256 of the 1850-1931 file with the Hugging Face id, then hold-outs `hist_from=1850` against the `K_pr=200` reference (0.18127 / 0.04113 / 0.21639), gate in `IDEAS.md` A31, blind review, build on the v11kp cfg, range check, ledger row 14.
- Closed 12-11: A18-A20, A22-A24, A26-A30. Divergence pass 3 done; a perfect expected-value emulator is about 0.115 on the board (`research/ev_ceiling_native.py`); our gap is per-cell offsets (`research/ev_gap_parts.py`).
- Open for the user: the two finals (now v11kp and v9sat by score).

## STATUS 12-11 21:01 IST
- **Board 0.10490 (v11kp, ref 59695140, uploaded 12-11 14:27).** The 12-11 slot is used; the next opens 05:30 IST 12-12. **No checked file is waiting and no idea is open that could make one.**
- Closed 12-11 with numbers: A18-A20, A22-A24, A26, A27, A28 (build K stays 128), A29 (donor rain, build v15 4011ec5, off by default). Nothing runs locally or on Kaggle.
- **Divergence pass 3** (`research_notes/divergence_pass_3/ideas.md`, 20 ideas, none claimed above 0.002). Measured: a perfect expected-value emulator is about +0.010 on the board above us (about 0.115; top 0.1246), `research/ev_ceiling_native.py`; the gap is mostly per-cell 86-year offsets, not sampling noise (`research/ev_gap_parts.py`). Variance-reduction ideas closed on size; CWD pocket closed.
- A30 (mean of driver forms) closed 21:02: credible forms agree within 0.03 K. **Open question for the user:** which files to select as the two finals (now v11kp and v9sat by score).
- Remaining slots: 12-12, 12-13, 12-14, 12-15 (deadline 16:29 IST). An unused slot is a lost draw, but there is no untested-yet-validated file to spend one on.

## STATUS 12-11 14:28 IST
- **Board 0.10490 (v11kp, ref 59695140, uploaded 12-11 14:27 with the user's yes; predicted 0.1054).** Previous best 0.10406 (v9sat). The 12-11 slot is used; the next opens 05:30 IST 12-12. No checked file is waiting.
- **A29 (donor rain members) CLOSED 18:15:** build v15 committed (4011ec5, key `donor`, off by default); loses 0.011-0.035 on lite and 0.02 on the native small stores. No GPU run. **The backlog is empty: next is a `divergence-pass` (ban list = all of `IDEAS.md` and both earlier passes).** Nothing is running locally or on Kaggle.
- Closed 12-11 with numbers: A18-A20, A22-A24, A26, A27, A28 (build K stays 128). Nothing is running on Kaggle.

## STATUS 12-11 13:38 IST
- Board 0.10406 (v9sat, ref 59638994). **Best checked file, not uploaded: `subs/native_K128_v11kp_f64.parquet`** (ledger row 13, SHA-256 4f410f4d...27531, predicted 0.1054; three hold-outs +0.00046 / +0.00031 / -0.00016). **The 12-11 slot is held** (user 08:29 "Hold the slot"; later "keep looking for better candidates"). It closes 05:30 IST 12-12. No upload without a yes naming the file.
- **Nothing found today beats v11kp.** Closed with numbers (`EXPERIMENTS.md` 12-11): A18-A20, A22 (whole-pool rain build fails the range check), A23, A24, A26 (constant rain centring: redundant with 200 rain members, +0.00015 / -0.00004 natively), A27 (rain mapping at full strength: at or below 0.8 at every count). Divergence pass 2: 20 ideas, top five killed by cheap tests, A29 (donor rain members) parked.
- **14:19: all hold-outs are read; nothing is running on Kaggle. A27 lower on SSP5-8.5 too. A28 closed without a build: K=96 gains on all three hold-outs (+0.00028 / +0.00046 / +0.00026), but that reflects their sparser pool; build K stays 128. Next: new ideas (A29 parked; `divergence-pass` if two days pass without a gain) and the upload question for v11kp.**
- **14:23: A29 (donor rain members) started.** Kill test survives (`research/donor_corr.py`), plan `plans/BUILD_v15_donor_rain.md` (c46a0dc), Opus agent building (lite + dry run; edits `src/core.py`, `src/pipeline.py`, `src/lite.py`, `research/lite_cv.py`: do not run `make.emu` until its commit). Then native hold-outs against the gate in `IDEAS.md` A29, blind review before a build.
- A28 detail (temperature member count). In the hold-outs K=96 is +0.00028 / +0.00046 over K=128 (provisional). `research/k_distance.py`: the hold-outs' best count sits 0.36-0.55 K from the target; the build is already at 0.30 K with K=128 and reaches 0.36 K at K=160. The mapped build K is about 160, expected gain about 0.0001. Decision after SSP5-8.5 (`climx-emu-v22c`, running). A build needs `blind-review` first.
- **On Kaggle:** `climx-emu-v21c` and `-v22c` (SSP5-8.5) running; two background jobs of the session print them. If the session died: `python -m kaggle kernels output ayushkasare/climx-emu-v22c -p cache/v22c`, grep `LOSO`. `climx_emu_b13` is not to be pushed.
- Mistake of the day: A27's gate named the old base as reference; a gate names the cfg of the best checked file.

## STATUS 12-11 08:25 IST
- Board 0.10406 (v9sat). Best checked file, not uploaded: `subs/native_K128_v11kp_f64.parquet` (row 13, predicted 0.1054). **The 12-11 slot is held: the user said "Hold the slot" again on 12-11 08:29 IST (asked about v11kp). It closes 05:30 IST 12-12. No upload without a yes naming the file.**
- v13 options closed natively (A18 as written, A19, A20); A24 closed on lite. A18's gain is time-constant -> **A26**, Opus agent on `plans/BUILD_v14_rain_const.md` since 08:25 (lite and dry run only).
- **On Kaggle:** `climx-emu-b12` (build, rain from the whole pool, A22) and `-v18a` (370, centring at K=72, A23) pushed 08:24; a background job pushes `-v18b` (126) and `-v19c` (585: `K_pr` 200 / whole pool, `center_pr` and control) and prints all four. If the session died: push by hand, then `kernels output` and grep `LOSO`.
- **Rain member count on SSP5-8.5 settled 12-11 10:04:** `K_pr=200` is -0.00016 natively (tolerance 0.0005), so v11kp stands on all three hold-outs (+0.00046 / +0.00031 / -0.00016). The whole-pool build `native_K128_v12kpall` failed the range check and is not a candidate. A23 closed. Waiting for `climx-emu-v20a/b/c` (A26) and `-v21a/b/c` (A27).

## STATUS 12-10 17:43 IST (read first) — where we stand and what we are waiting for
**Where we stand**
- Public board: **0.10406** (v9sat, ref 59638994), about rank 57. Top 0.1246, top-3 line 0.1105, top-6 line 0.1081 (12-10).
- Gains banked today: saturated cells (A14, board +0.00144), rain quantile mapping (A16, native +0.0013 / 0 / +0.0068 on 370 / 126 / 585), rain from 200 members (A17, native +0.00046 / +0.00031).
- **Best checked file, not uploaded:** `subs/native_K128_v11kp_f64.parquet` (SHA-256 4f410f4d...27531, ledger row 13, predicted 0.1054, range 0.1046-0.1062). It contains v10qdm (row 12) plus `K_pr=200`.
- Closed today: A7, A11, A12 (reopened as A18), A13, A15, A21 (shared memory after 2014: gone after 2015), quadratic response (lite -0.0012 / -0.0011 / -0.0080), 1850 pool (lite noise level). On lite, none of the v13 options passes and rain centring equals its control.
- Honest ceiling: a perfect version of this emulator scores about 0.108 by the oracle run; the open ideas are worth +0.001 to +0.002 together if they pass.

**Reports of 12-10 17:56:** `reports/ClimX situation and best plan.md` (verdict: 0.1246 out of reach fairly, top 6 unlikely, target 0.1055-0.1065; one validated file a day, slot table 12-11..12-15, finals with an A14-free hedge) and `reports/Kaggle AI agent practices.md` (audit of our agent practice, 12-item transcript checklist). Notes in `research_notes/Kaggle AI agent practices/`.

**Waiting for**
1. **The user's yes for an upload.** The user said "Hold the slot" for 12-11 (12-10 15:29). No file goes up without a new yes naming the file. The slot opens 05:30 IST each day; deadline 12-15 16:29 IST.
2. **`climx-emu-v17a`** (SSP3-7.0, running at 17:43 after about an hour in the queue) and **`climx-emu-v17b`** (SSP1-2.6, queued since 17:06): eight variants each (reference, `center_pr=0.5`, its control, `center_sd=0.5`, `qsmooth` 1 / 2 / 4, `qmonth`), about 85 min of GPU each. A background job of the session prints both; otherwise `python -m kaggle kernels output ayushkasare/climx-emu-v17a -p cache/v17a` and grep `LOSO`.
3. **Then:** apply the gates of `IDEAS.md` A18-A20 against the reference variant of the same notebook (expected 0.18081 / 0.04082). An option that passes gets a build on top of the v11kp cfg (one change per file), the file checks, and ledger row 14. Rain centring is closed unless its control gains less than half natively.
4. Kaggle GPU quota resets in about two days (user, 12-10); notebooks queue for up to an hour meanwhile.

## UPDATE 12-10 17:08 IST (read first) — `native_K128_v11kp` ready (ledger row 13); v13 options at full resolution running
- **Best candidate: `subs/native_K128_v11kp_f64.parquet`** (4f410f4d..., row 13, predicted 0.1054): v9sat + rain mapping + 200 rain members. It supersedes v10qdm (row 12). **The user held the 12-11 slot (15:29); no upload without a new yes for this file.**
- **Running:** `climx-emu-v17a` (370) and `-v17b` (126), eight variants each (reference, `center_pr=0.5`, its control, `center_sd=0.5`, `qsmooth` 1 / 2 / 4, `qmonth`). Gates in `IDEAS.md` A18-A20, references 0.18081 / 0.04082. On lite nothing passed and rain centring equalled its control.
- A21 (shared memory) and the quadratic response are closed; the 1850 pool is at the lite noise level.

## UPDATE 12-10 15:31 IST (read first) — slot of 12-11 held by the user; rain from 200 members passes; v13 build running
- **User 12-10 15:29: "Hold the slot"**: `native_K128_v10qdm_f64.parquet` (ledger row 12) is NOT to be uploaded on 12-11 without a new yes.
- **A17 passed** (native +0.00046 / +0.00031 with `K_pr=200`): build `climx-emu-b11` -> `native_K128_v11kp` pushed 15:30 (b10 sources + `K_pr=200`). To do: download to `cache/b11`, checks as for b10 (temperature indices identical to v10qdm), f64 copy, ledger row 13 (predicted about v10qdm + 0.0003).
- **Opus agent on `plans/BUILD_v13_rain_centre.md`** (A18 `center_pr`, A19 `center_sd`, A20 `qsmooth` / `qmonth`): lite and dry run by the agent; native hold-outs by the main session against 0.18081 / 0.04082 (with `K_pr=200`: 0.18127 / 0.04113), gates in `IDEAS.md`.
- `climx-emu-v16c` (585: v9sat against + qdm) still to read. Lite: 1850 pool at the noise level (+0.0002 / +0.0010 / 0), quadratic response negative.

## UPDATE 12-10 14:52 IST (read first) — second gain of the day: rain quantile mapping; `native_K128_v10qdm` ready for the 12-11 slot
- **Best on the board: v9sat 0.10406 (ref 59638994).**
- **Candidate with a validated gain for 12-11:** `subs/native_K128_v10qdm_f64.parquet` (ec5c5468..., ledger row 12, predicted 0.1051). v9sat + `qdm=0.8` (A16): native hold-outs +0.00128 / +0.00001; temperature indices identical to v9sat. Built by `climx-emu-b10`, checked. **Upload only with the user's yes for this file** (asked 12-10; the slot opens 05:30 IST on 12-11).
- **Running on Kaggle:** `climx-emu-v16a` (370) and `-v16b` (126): A17, rain from 200 / 256 members with the mapping; `-v16c` (585: v9sat against + qdm) is pushed by a background loop when a GPU session is free (if the loop died: `python -m kaggle kernels push -p kernels/climx_emu_v16c`). Gates in `IDEAS.md` A17. References: 0.18081 / 0.04082.
- **If A17 passes:** build v10qdm cfg + `K_pr` (smaller passing count), check, ledger row 13, for the slot after.
- Slots after 12-11: 12-12, 12-13, 12-14, and 12-15 before 16:29 IST.
- Kaggle CLI: `python -m kaggle` (system Python). `CLAUDE.md` was updated on 12-10 (architecture, workflows).

## UPDATE 12-10 11:59 IST (read first) — v9sat uploaded: 0.10406, new best
- **Best on the board: v9sat 0.10406 (ref 59638994)**, v7 + saturated-cell rule (`sat`, commit 5f6ec47). v7 was 0.10262. The base for every further candidate is v9sat (cfg in `EXPERIMENTS.md`, block "v9sat built and checked").
- **Slots:** 12-10 used. Openings 12-11 .. 12-14, and 12-15 before 16:29 IST.
- **A15 (looser limits) closed 12-10 12:27: flat.** Nothing runs on Kaggle or locally. No candidate for the 12-11 slot yet.
- **Measured ceiling:** about 0.107 for a perfect emulator of this kind (oracle block of 12-10). The saturated-cell gain is on top of that accounting, since it comes from the form of the score.
- If this file is among the finals, the write-up states the rule and its reason openly (`plans/BUILD_v12_saturated.md`).
- Kaggle CLI: `python -m kaggle` (system Python).

## UPDATE 12-10 11:41 IST (read first) — A14 passed; `native_K128_v9sat` ready, waits for the user's yes
- **Start from `plans/NEXT_SESSION.md`.** Best on the board: v7 0.10262 (ref 59580591), rank 81 on 12-10.
- **Candidate with a validated gain:** `subs/native_K128_v9sat_f64.parquet` (d17942d4..., ledger row 11, predicted 0.1037). v7 + saturated-cell rule (`sat`, commit 5f6ec47): native hold-outs +0.00152 / +0.00076, not sensitive to the limits. Built by `climx-emu-b9`, checked. **Upload only with the user's yes for this file.** The user said "Yes, build and test" on 12-10; the upload was asked separately.
- **The 12-10 slot is open until 05:30 IST on 12-11.** After it: 12-11 .. 12-14 openings, 12-15 before 16:29 IST.
- **Measured ceiling (oracle templates, block 12-10):** a perfect emulator of this kind is about 4 % above us, about 0.107 on the board; 0.1246 is out of reach by any better emulator.
- **Next ideas in the same vein** (the form of the score): a looser GSL limit (the diagnostic gains up to 2 days per year on SSP3-7.0) as its own row with its own gate. Everything else in A1-A13 is closed except A6, A8.
- If this file is ever among the finals, the write-up states the rule and its reason openly (`plans/BUILD_v12_saturated.md`, section "Honest statement").
- Kaggle CLI: `python -m kaggle` (system Python). Nothing runs locally or on Kaggle.

## UPDATE 12-10 10:09 IST (read first) — one finding waits for the user: saturated cells (A14)
- **Start from `plans/NEXT_SESSION.md`.** Best on the board: v7 0.10262 (ref 59580591), rank 81 of 397 on 12-10. Goal (user, 12-10): first place, hardest measures, inside the rules.
- **Open decision (asked 12-10, not answered):** build and hold-out test A14 or not. In almost-saturated cells (growing-season length within 0.5 day of 365, day counts within 0.1-0.2) the per-cell score prefers a flat series to our calibrated mean: about +0.0008 / +0.0006 region-weighted on the native hold-outs (`research/saturated_cells.py`, `research/flat_bands.py`, two blocks of 12-10). Using it means editing daily fields so that rare events do not occur: allowed by the letter, score-shaped in purpose. **Nothing is built before the user says yes.**
- **Closed on 12-10:** A7, A11, A12, A13 (trained shared response model). The warming path cannot be moved on training grounds (forms agree within 0.02 K).
- **Slots:** the user held 12-09's and 12-10's. Files on disk without a validated gain: ledger rows 9 and 10.
- Kaggle CLI: `python -m kaggle` (system Python). Nothing runs locally or on Kaggle.

## UPDATE 12-10 10:01 IST (read first) — trained model closed too; 12-10 slot held; community sweep running
- **Start from `plans/NEXT_SESSION.md`.** Best on the board: v7 0.10262 (ref 59580591). Goal (user, 12-10): first place, hardest measures, inside the rules.
- **Closed on 12-10 with numbers** (`EXPERIMENTS.md`, four blocks of 12-10): A11 native centring strength, A12 (not built), A7 band selection (fails its control), A13 trained shared response model (stage 0: z2 not reduced, inner weight near zero, rotated aerosol maps do as well).
- **User, 12-10, on `native_K160_v7_f64` for the 12-10 slot: "No, hold the slot".** Openings left: 12-11 .. 12-14, plus 12-15 before 16:29 IST. Files on disk without a validated gain: rows 9 and 10 of the ledger.
- **Running:** a Sonnet agent, fourth read-only community sweep, appends section 8 to `docs/COMMUNITY.md`.
- **Honest state:** no open idea with an expected gain above the noise of the hold-outs (about 0.001 on the lite sum, 0.0005 natively). Everything measured puts this family of methods at 0.103-0.108; no rule-abiding route to 0.1246 has been found.
- Kaggle CLI: `python -m kaggle` (system Python).

## UPDATE 12-10 09:49 IST (read first) — band selection closed; trained response model (stage 0) with an Opus agent
- **Start from `plans/NEXT_SESSION.md`.** Best on the board: v7 0.10262 (ref 59580591). Goal set by the user on 12-10: first place, hardest measures, inside the rules.
- **Closed today:** A11 (native centring strength flat), A12 (not built), A7 (band selection: lite sum +0.00061, control +0.00045, fails the control). Lite cannot tell anything below about 0.001 on the sum from noise.
- **Running:** an Opus agent on `plans/BUILD_v11_trained.md` stage 0 (IDEAS A13: small network shared by all cells that corrects the per-cell linear response; lite diagnostic `research/response_net.py`; report `cache/BUILD_v11_report.md`). Gate in the plan.
- **On disk, unsubmitted, neither with a validated gain:** `subs/native_K128_v8fs_f64.parquet` (row 9), `subs/native_K160_v7_f64.parquet` (row 10). The 12-10 slot is open until 05:30 IST on 12-11; the user held it on 12-09 and was asked again on 12-10 (see the last message). No upload without the user's yes for that file.
- Kaggle CLI: `python -m kaggle` (system Python).

## UPDATE 12-10 08:42 IST (read first) — native centring flat; band selection (A7) on lite with an Opus agent
- **Start from `plans/NEXT_SESSION.md`.** Best on the board: v7 0.10262 (ref 59580591). The 12-10 slot is held (user, 12-09); four slots remain after it (12-11 .. 12-14 openings, plus 12-15 before 16:29 IST).
- **A11 closed (block 12-10 08:38):** native centring 0.75 / 1.0 against 0.5: sums +0.0001 / -0.0003. A12 closed without a build.
- **Running:** an Opus agent builds and runs `plans/BUILD_v10_bands.md` (template choice per latitude band, lite only, local, one job at a time). Its report: `cache/BUILD_v10_report.md`. Gate in the plan and in `IDEAS.md` A7.
- **On disk, unsubmitted, neither with a validated gain:** `subs/native_K128_v8fs_f64.parquet` (row 9), `subs/native_K160_v7_f64.parquet` (row 10). Ask the user about the 12-11 slot by 22:00 IST on 12-10.
- **User, 12-09:** "if we dont find anything lets train the full model ourself"; then "continue". A7 is tried first because it is the last open idea with an outside signal; if it fails, the trained model is the user's stated next step and needs a plan and a lite test first.
- Kaggle CLI: `python -m kaggle` (system Python).

## UPDATE 12-09 15:42 IST (read first) — K=160 file ready; native centring test queued
- **Start from `plans/NEXT_SESSION.md`.** Best on the board: v7 0.10262 (ref 59580591). No upload on 12-10 (user: "No, hold the slot"); five slots remain (12-11 .. 12-15), deadline 12-15 16:29 IST.
- **Two files on disk, unsubmitted, neither with a validated gain:** `subs/native_K128_v8fs_f64.parquet` (66670a93..., ledger row 9) and `subs/native_K160_v7_f64.parquet` (b0b836f9..., ledger row 10, checked 15:41). Ask the user about the 12-11 slot by 22:00 IST on 12-10.
- **Open lead (`IDEAS.md` A11, A12):** stronger pool centring tested natively. `climx-emu-v12a` (hold SSP3-7.0) and `-v12b` (hold SSP1-2.6), GPU, private, variants centre 0.5 / 0.75 / 1.0, both QUEUED at 15:40 IST. Gate: each hold-out not below 0.5 by more than 0.0005, sum above by 0.0005 or more. If strength matters natively, write `plans/` for A12 (centring for rain and for the daily spread) and give it to an Opus agent.
- **User, 12-09:** "if we dont find anything lets train the full model ourself". Asked back whether to start a trained full-resolution model if the centring lead fails; no answer yet. My view is in `plans/NEXT_SESSION.md`.
- **Kaggle CLI:** use `python -m kaggle` (system Python); the venv's package lacks `six`.
- Nothing runs locally.

## UPDATE 12-09 14:06 IST (read first) — v9 screen: nothing passed; 12-10 slot held by the user
- **Start from `plans/NEXT_SESSION.md`.** Best on the board: v7 0.10262 (ref 59580591). **No upload on 12-10** (user, 12-09: "No, hold the slot"); five slots remain (12-11 .. 12-15), deadline 12-15 16:29 IST.
- **Closed today with numbers** (`EXPERIMENTS.md` blocks 12:47, 13:09, 14:02, 14:04; `IDEAS.md`): sulphur predictor A2 (lite +0.0008 / -0.0111 / +0.0003 for 370 / 126 / 585; native 585 +0.0002, 370 +0.0007; a placebo gains as much), half-year spread split A4h, template choice by level and log sulphur A5. The base is still v7.
- **Code:** commit a13c872 adds `sd_warm`/`sd_cold`, `so2_sel` (off by default; off is bit-identical on lite and on the small stores), lite `placebo=`, `research/v9_scores.py`.
- **On Kaggle (private):** `climx-emu-b8` (GPU build, K=160 at v7 settings -> `native_K160_v7`, pushed 14:04 IST; the fallback draw, not yet downloaded or checked); `climx-emu-v11c` (SSP1-2.6 sulphur hold-out, for the record); `climx-emu-v11s0..s4` (unused build parts, end by themselves).
- **On disk, unsubmitted:** `subs/native_K128_v8fs_f64.parquet` (66670a93..., ledger row 9).
- **Nothing runs locally.** Ask the user about the 12-11 slot by 22:00 IST on 12-10.

## UPDATE 12-09 12:22 IST — plan to the deadline
- **Start from `plans/NEXT_SESSION.md`, then `plans/PLAN_final_week.md`** (review of everything, order of work, gates, slot calendar). Backlog: `IDEAS.md`. Assumptions: `docs/PROBLEM.md` section 10. Gates for the last week and the board table: `RULES.md`.
- **Board:** v7 0.10262 is our best, rank 77 of 384; top-6 line 0.10809. The board is the final ranking. Six slots left (12-10 .. 12-15, each from 05:30 IST); deadline 12-15 16:29 IST.
- **Slot of 12-10:** `subs/native_K128_v8fs_f64.parquet` (SHA-256 66670a93..., ledger row 9, predicted 0.1026) is built and checked. **Not uploaded; needs the user's yes. Ask by 22:00 IST on 12-09.**
- **Running locally when this was written:** lite runs `cache/log_lcv_1209a_gm05.txt`, `..._gp05.txt` (path offsets, for the record) and `cache/log_lcv_1209b_so2_05.txt`, `..._so2_10.txt` (sulphur predictor at v7 settings). Each log is complete when it has three `nNSE=` lines. Do not start another lite run before that.
- **Decided today:** driver with historical weight 0.3 closed (path axis); no combination built from scores; sulphur predictor (A2) is the next candidate under the declared exception in `RULES.md`; then one small Opus build (half-year spread split, two-dimensional template choice, placebo predictor and scoring window).
- **Nothing runs on Kaggle.** Kaggle CLI: system `python -m kaggle`; kernel owner from `kernels/*/kernel-metadata.json`.
- **User's steps:** yes/no on each upload; select the two best uploads before the deadline; $100 of Anthropic credits offered for extra agents (a key is the user's to create and enter).

## UPDATE 12-09 11:46 IST (read first)
- **v8fs is built and checked**: `subs/native_K128_v8fs_f64.parquet` (66670a93…), ledger row 9, predicted 0.1026 (no expected gain). **Not uploaded; needs the user's yes.** Next slot 12-10 05:30 IST; 6 slots left (deadline 12-15 16:29 IST).
- Best on the board: v7 0.10262. Finals so far: v7 (and v3 or v8fs as the second).
- Kaggle CLI: system `python -m kaggle`; kernel owner from `kernels/*/kernel-metadata.json`.

## UPDATE 12-09 09:10 IST (read first)
- **Slot of 12-09 used: v7 -> 0.10262** (ref 59580591; predicted 0.1027). Best on the board. Next slot 12-10 05:30 IST; 6 slots left to the deadline (12-15 16:29 IST).
- **v8fs (fast/slow variant)**: hold-outs neutral (native SSP3-7.0 0.17796 vs 0.17801; lite +0.0002 / 0 / -0.001); agent's code reviewed. Build: `climx-emu-v10s0..s3` complete, `-v10s4`, `-v10s5`, `-v10so` running since 08:35. Then: download all seven outputs to `cache/v10`, `src/join_shards.py cache/v10 native_K128_v8fs subs`, stage-D checks of `plans/BUILD_v8_fastslow.md`, a `PREDICTIONS.md` row (expect about v7's score, +-0.003), and the user's yes. No expected gain: a board comparison only.
- Split member counts: closed, not adopted (both native hold-outs flat).
- Kaggle CLI: system `python -m kaggle`; uploads can time out, check the submissions list before any retry.

## UPDATE 12-08 17:59 IST (read first) — paused by the user ("pause everything i wanna logoff")
- **Nothing runs locally.** The build agent for `plans/BUILD_v8_fastslow.md` and the waiting loop were stopped mid-work. Kaggle notebooks were left running (remote, private).
- **Candidate for the 12-09 slot (05:30 IST): v7**, `subs/native_K128_v7_f64.parquet`, ledger row 8 (predicted 0.1027). Needs the user's yes. Best on the board: v3 0.10185; v7lin 0.09508.
- **Fast/slow variant (v8fs), unfinished, agent's work NOT yet reviewed by the main session:**
  - Code committed by the agent: 515f4ba (option `slow`, `slow_split` on the temperature mean shift; said to be bit-identical when off). `research/check_v8.py` is untracked and unfinished.
  - Lite (`cache/log_lcv_1208h*.txt`; hold 370 / 126 / 585): off 0.24089 / 0.06305 / 0.26522; slow 0.5: 0.24121 / 0.06305 / 0.26512; slow 1.0: 0.24111 / 0.06305 / (see log). SSP1-2.6 is identical: the fast/slow split is degenerate in that leave-one-out fit. Gate (no loss > 0.002) passed; no gain shown.
  - Kaggle: `climx-emu-v10a` (native hold-out pair, GPU) QUEUED; CPU shards of the SSP2-4.5 build `climx-emu-v10s0..s3` RUNNING (name `native_K128_v8fs`, slow=1.0, 6 land shards); `-v10s4`, `-v10s5`, `-v10so` created locally in `kernels/` but NOT pushed. To finish: push those three when sessions free up, download all outputs, join with `src/join_shards.py`, run the file checks of the plan (stage D), read `-v10a`.
  - No stage B (local dry run) result is recorded; check the agent's commit and rerun the off-identity check before trusting the file.
  - Since the plan was written, `research/hypo4.py` showed the motivating error is mostly multi-decadal internal variability north of 60 N (LESSONS F17): v8fs has no expected gain; it is a board comparison only, and needs a `PREDICTIONS.md` row before any upload.
- **Split member counts: not adopted** (native SSP3-7.0 flat within +-0.0002; `climx-emu-v9b` on SSP1-2.6 still QUEUED, cannot change that).
- **Today's analysis** (EXPERIMENTS blocks 12-08 13:10 to 17:57): full-data audit clean (`docs/DATA_AUDIT.md`); no lever of 0.005 found; pool size, near-saturated cells, calendar cells, edge years, common-year signal, extra response predictors all closed. Kaggle CLI: use system `python -m kaggle` (venv package lacks `six`).

## UPDATE 12-08 12:29 IST (read first)
- **Slot of 12-08 used: v7lin -> 0.09508** (ref 59531834). The linear path loses ~0.008; our driver stays, path question closed. Best on the board: v3 0.10185. Next slot 12-09 05:30 IST; candidate `subs/native_K128_v7_f64.parquet` (ledger row 8, predicted 0.1027), needs the user's yes. 7 slots left.

## UPDATE 12-08 11:30 IST (read first)
- **Two candidates ready, none uploaded; the user wants to submit at 17:00 IST and said "Wait for v7" this morning.**
  - `subs/native_K128_v7_f64.parquet` (SHA-256 5243d297...d08a24e2; `climx-emu-b6`; ledger row 8, predicted 0.1027): v3 + centring 0.5. Upload: `python -m kaggle competitions submit -c climx-main-track -f "subs/native_K128_v7_f64.parquet" -m "native K128 v7: pool centring"`.
  - `subs/native_K128_v7lin_f64.parquet` (ledger row 7, predicted 0.098): same with the linear driver, for the warming-path comparison.
- Checks on both: 4,755,456 rows, finite, row ids equal to v3's, land means between the SSP1-2.6 and SSP3-7.0 truths on all 15 indices; GSL calendar cells 8,366 (v7) / 8,370 (v7lin) / 8,367 (v3) by the same strict count (the 8,388 quoted earlier used another count).
- CPU shards `climx-emu-v8s0..s4` (same v7 settings) are now redundant; they finish as an identity check of the GPU file (outputs to `cache/v8`, join with `src/join_shards.py`). A background loop pushes `-v8s5` and `-v8so`.
- New-idea search 12-08 is logged (EXPERIMENTS top blocks, LESSONS F15): all negative; expected-value ceiling about 0.103-0.105.

## UPDATE 12-08 09:13 IST (read first)
- GPU works again (one session at a time). GPU hold-outs stride 3 (`climx-emu-v6a/b`): centring 0.5 helps (+0.0012 / +0.0004), same-year share 2015-19 loses (-0.0003 / -0.0001). **File v6 is withdrawn** (ledger row 6).
- Built and checked: `subs/native_K128_v7lin_f64.parquet` (SHA-256 6e6eaa72...5c7ae62; v3 + centring, linear driver; `climx-emu-b7`; ledger row 7, predicted 0.098). Checks: 4,755,456 rows, finite, land means between the SSP1-2.6 and SSP3-7.0 truths on every index, 8,370 GSL calendar cells (v3: 8,388).
- Still queued 09:15: `climx-emu-b6` -> `native_K128_v7` (v3 + centring, our driver; expected ~0.1027). When done: download to `cache/b6`, same checks as in EXPERIMENTS top block, float64 copy, ledger row.
- Slot of 12-08 is open; nothing uploaded; the user said "Not yet" to v6 on 12-07. Proposal to the user: v7lin today (learn the warming path), v7 tomorrow, or the reverse.
- Diagnostics 12-08 (`research/native_decomp.py`, `shared_lowfreq.py`): the emulator is at the noise floor on hold-outs; the per-cell 86-year mean offset (0.014-0.018) is mostly sampling noise; no shared multi-decadal offsets. Remaining uncertainty is SSP2-4.5-specific (driver path, amp).

## PAUSED 12-07 18:04 IST (user closed the laptop; read first)
- No agent and no local job is running. Kaggle: `climx-emu-v7w0` (identity check only) may still be running; `climx-emu-v6a/v6b` (GPU) still QUEUED since the morning, harmless, delete if the GPU is needed.
- Next action: ask the user's yes for `subs/native_K128_v6_f64.parquet` (ledger row 6, predicted 0.1025). Slot opens 05:30 IST 12-08; 8 slots remain to the deadline. Main session verified the file hash and the six hold-out lines against the agent's report.
- After that: the gap to first place (0.1246) is still unexplained; plateau ingredients are worth about +0.001. Next plan must be a new idea, not more tuning.

## UPDATE 12-07 18:05 IST (build v7 done, Opus agent)
- **Candidate ready, not uploaded: `subs/native_K128_v6_f64.parquet`** (SHA-256 9caad5c2088e82cd4a21f3d0ea3fb42ac2310205f2a61947573ea482d5ce2059; float32 original `native_K128_v6.parquet` 3693f7de...). v3 settings + same-year share 60/31/16/8/4 % + pool centring 0.5. All stage-4 checks pass (EXPERIMENTS top block). Native CPU hold-outs (stride 9): 370 0.17905 vs base 0.17791, 126 0.03948 vs 0.03915. Needs a ledger row in PREDICTIONS.md and the user's yes; upload command: `python -m kaggle competitions submit -c climx-main-track -f "subs/native_K128_v6_f64.parquet" -m "native K128 v6: same-year share + pool centring"`.
- Built on Kaggle CPU notebooks `climx-emu-v7s0..s5` (land, 6 shards) + `-v7so` (ocean), outputs in `cache/v7/<shard>/`; `-v7w0` (wscale on, shard 0) runs only as an identity check against s0.
- Settings by the plan rule from the CPU hold-outs: C1+C2+C3 won (370 0.18007 / 126 0.03948 vs C1+C3 0.17905 / 0.03948, base 0.17791 / 0.03915), but wscale 1.5 gives the same picks as C1+C3 for SSP2-4.5 (EXPERIMENTS top block), so the C1+C3 shards are that file.
- To resume: download each finished shard `python -m kaggle kernels output ayushkasare/climx-emu-v7sN -p cache/v7/sN`; join `.venv/Scripts/python.exe -P src/join_shards.py cache/v7 native_K128_v6 subs`; check `.venv/Scripts/python.exe -P research/check_v7.py cache/v7 native_K128_v6 subs/native_K128_v6.parquet`. Not uploaded; needs the user's yes.
- Kaggle allows 5 concurrent CPU sessions; CPU notebooks are 4 cpus / 2 torch threads (4 threads was slower).

## UPDATE 12-07 10:31 IST
- `climx-emu-b4` (v3 + precipitation scaling) deleted: 2 h in the queue/running with no log line (user saw it running in the UI; the API said QUEUED). No v4 file exists. Its gain on hold-outs was within noise (-0.0004 / +0.0001 / +0.0025), so it is not re-run by itself; precipitation scaling is re-tested inside build v6.
- Opus agent is executing `plans/BUILD_v6.md` (stage A, lite). Uncommitted edits in `src/core.py`, `src/pipeline.py`, `research/lite_cv.py` are the agent's.
- Guard: a Kaggle notebook with no log line 15 min after start is stalled; record and remove it.

## UPDATE 12-07 09:40 IST (read first)
- Peer research refreshed: `docs/COMMUNITY_1207.md`. We are rank 89 of 365 (0.10185); rank 2 is 0.11072, ranks 6-30 are 0.1060-0.1081, top 0.12458 unchanged since 10-02. arsen123's public recipe (0.10015) uses a **linear** driver (0.1 K warmer than ours) and otherwise the same class of emulator: so the two warming paths score about the same and the driver is not the missing 0.02. Ingredients it has that we lack: same-year share 60/31/16/8/4% for 2015-19, distance-weighted repeated analogs, an SO2 regressor (orthogonal to GMST) for temperature and rain, precipitation quantile-delta mapping, pool centring (subtract half the pool-mean residual on the daily fields), hist pool from 1933.
- Own tests 12-07: shared weather across SSPs only in 2015 (strong) and 2016-17 (weak): worth ~+0.001 (`research/shared_memory.py`). Free CH4 / non-CO2 weights do not move the SSP2-4.5 path (`research/driver_ch4.py`). `kernels/climx_emu_b5` (linear driver, cfg `driver={"quad": False}`) is built, not pushed. `climx-emu-b4` still QUEUED at 09:16 (GPU queue or quota).
- Honest status: a route to ~0.106-0.108 exists (the plateau's ingredients, each tested on the three hold-outs); no identified route to 0.125 yet.

## UPDATE 12-07 09:12 IST (read first)
- **Submission 2: `native_K128_v3_f64.parquet` -> public 0.10185** (ref 59472778; predicted 0.103). We are on the plateau; top 0.12458. 8 slots left (12-08 ... 12-15); next opens 05:30 IST 12-08.
- Open question now: where the missing 0.023 is. Hold-outs say the emulator is near its ceiling given the warming path, so the candidates are (a) the SSP2-4.5 warming path (ours vs linear form differ by 0.10 K; one pre-registered A/B on the board would tell which side is better), (b) something the top team does that we have not thought of.

## UPDATE 12-07 08:57 IST (read first; the 07:20 block below still holds otherwise)
- The session stopped 12-05 ~07:35 and resumed 12-07 08:36. **The 12-05 and 12-06 UTC slots expired unused.** Today's slot (12-07 UTC) is open until 05:30 IST 12-08; 9 slots remain incl. today. Lesson: ask the user for the upload as soon as a candidate is ready instead of working on.
- Candidate ready now: `subs/native_K128_v3_f64.parquet` (ledger row 5). `climx-emu-b4` (v3 + precipitation scaling on, `native_K128_v4`) was pushed 08:36 and is still QUEUED at 08:57 (GPU queue); it would differ from v3 only in the six precipitation indices (hold-outs: -0.0004 / +0.0001 / +0.0025).
- New native results (EXPERIMENTS top block): driver centred on hold 370 (+-0.1 K and trend +-10% all lose 0.003-0.007); hold 585 base 0.2084, shift x0.9 confirmed (+0.004).

## CURRENT STATE — 12-05 07:20 IST: candidate v3 ready and validated, waiting for the user's yes

1. **Read `PLAN.md`, `docs/PROBLEM.md`, `docs/COMMUNITY.md`, `LESSONS.md` (F7-F14, M1-M4).** Public LB = final ranking. Target > 0.12458; plateau 0.100-0.111. User (12-05 ~01:05): keep developing till 21:00 IST, do the very best, analyse each failure.
2. **Submitted so far:** only B1 lite (-0.49641). The 12-05 UTC slot (05:30 IST 12-05 to 05:30 IST 12-06) is unused. **Every upload needs the user's yes.**
3. **Upload candidate: `subs/native_K128_v3_f64.parquet`**, SHA-256 741ef7a06fb4e26b814263ed5703b4925217714498508f9be2000e7d4ce5546e (float64 copy of `native_K128_v3.parquet` 704819f2..., kernel `climx-emu-b3`). Settings (`docs/MODEL_CARD.md`): K=128 nearest templates in warming level; driver fitted on **native** annual series (`cache/annual.npz`; lite copy in `annual_lite.npz`), form 'ghg'; template levels from each run's 5-yr smoothed residual; shared early anomaly 2015-16; mean shift x0.9 + spread ratio; precipitation unchanged; 364-day 2100; 8 members on unscored cells. Hold-outs: SSP3-7.0 0.1761 (full land, lite-series driver), SSP1-2.6 0.0396 (stride 3, native-series driver). Official code = fast engine on 600 cells x 86 years x 3 members. Ledger row 5 predicts 0.103 (0.088-0.120). **Upload command after the user's yes:** `python -m kaggle competitions submit -c climx-main-track -f "subs/native_K128_v3_f64.parquet" -m "native template mapping K128 v3"`; then `python -m kaggle competitions submissions -c climx-main-track`, log the score in PREDICTIONS.md and EXPERIMENTS.md.
4. **Kaggle kernels (private, account ayushkasare):** stores `climx-store-a/b`; builds `climx-emu-b1/b2/b3`; `climx-verify`; `climx-annual`; running: `climx-emu-cv6a` (hold 370) and `-cv6b` (hold 126): driver offset +-0.1 K and trend x1.1/x0.9 (so far on 126: base 0.0396, +0.1 K 0.0305, -0.1 K 0.0401, x1.1 0.0329). Rules learned the hard way: **one hold-out per kernel**, at most 2 GPU sessions, watch `ram used` lines, stores are read with plain file reads (`native.Store.raw`).
5. **Evidence so far:** emulator near its ceiling on hold-outs; member count, asymmetric spread, spatial smoothing (plain or significance-aware), precipitation mapping, land-mean index, local aerosol predictor: no gain. Kept: template levels, early anomaly (2 yr), shift x0.9, native-series driver. The warming path is the lever: natively +0.1 K costs 0.009 on SSP1-2.6. Non-linear driver forms agree on SSP2-4.5 within 0.02 K; the linear form is 0.10 K warmer and worse on all hold-outs.
6. **Next:** finish cv6; full-land hold-outs of the v3 settings for the record (one kernel per hold-out); after the first native LB score decide the next pre-registered comparison (PLAN.md): if v3 lands on the plateau, a linear-driver build tells whether the driver matters on the LB; if above, refine.
7. **Laptop:** lite only (`research/lite_cv.py histfrom=1961 K=64 tlevel=5 gearly=2 amp=0.9 pr_clip=0` = current settings: 0.2413 / 0.0595). System `python -m kaggle` (venv CLI lacks `six`).

## History
### 12-05 05:45 block (superseded)
1. **Read `PLAN.md`, `docs/PROBLEM.md`, `docs/COMMUNITY.md`, `LESSONS.md` F7-F13 + M1-M3.** Public LB = final ranking. Target > 0.12458; plateau 0.100-0.111. User (12-05 ~01:05): keep developing till 21:00 IST, do the very best, analyse each failure.
2. **Submitted so far:** only B1 lite (-0.49641). The 12-05 UTC slot opened 05:30 IST and is unused. **Every upload needs the user's yes.**
3. **Upload candidate: `subs/native_K128_v2_f64.parquet`** (float64 copy of `subs/native_K128_v2.parquet`, same dtypes as the file that already scored; SHA-256 743edeb4f7416952d28b55f2109fddf83d9f3e184d6a64a6c3a238091af90995; float32 original 864aebe6...). Settings: K=128 nearest templates in warming level, template levels from each run's 5-yr smoothed residual (`Driver.template_level`), shared early anomaly 2015-16, mean shift x0.9 + spread ratio, precipitation unchanged, 364-day 2100, 8 members on unscored cells. **Full-land native hold-out: 0.17612 on SSP3-7.0** (v1-like settings 0.17403); SSP1-2.6 running in `climx-emu-cv4` (v1, stride 3: 0.0387). Ledger row 4 predicts 0.103 (0.088-0.120). Command when approved: `python -m kaggle competitions submit -c climx-main-track -f "subs/native_K128_v2_f64.parquet" -m "native template mapping K128 v2"`, then list submissions, log score.
4. **Running on Kaggle (05:45):** `climx-emu-cv4` (GPU, full land, v2 vs v1 settings, hold 126 phase), `climx-emu-cv5` (GPU, stride 3: significance-aware smoothing of slopes, 6 variants), `climx-annual` v2 (CPU: exact native global-mean tas and emission series -> `annual_native.npz`, to refit the driver; v1 had read the lite files by mistake). Built and waiting for a GPU slot: `kernels/climx_emu_cv6` (driver sensitivity natively: g +-0.1 K, trend x1.1 / x0.9). Two GPU sessions at most; `climx-emu-cv3a/b` were deleted (cv3b had hung for 25 min).
5. **What the evidence says** (EXPERIMENTS.md): the emulator is near its ceiling on hold-outs; member count (64-223), asymmetric spread, plain spatial smoothing, precipitation tweaks: no gain natively. Gains kept: template levels (+0.0007 native 370, +0.001/+0.0014 lite), early anomaly for 2 years, shift x0.9 (+0.002 native 370, +0.0003 on 126). The decisive unknown is the SSP2-4.5 warming path: a 0.1 K offset cost 0.018 on the lite SSP1-2.6 hold-out. All non-linear driver forms agree within 0.03 K; the linear form is 0.1 K warmer and clearly worse on every hold-out.
6. **Next:** read cv4/cv5/annual; if the native series differ from lite, refit the driver and rebuild; run cv6; write `docs/MODEL_CARD.md` updates; ask the user for the upload. After the first native LB score: decide the next pre-registered comparison (PLAN.md).
7. **Laptop:** lite only. Use system `python -m kaggle` (venv CLI lacks `six`). Live logs: `timeout 25 python -m kaggle kernels logs -f ayushkasare/<slug> | tail`.

### 12-05 03:03 block (superseded)
1. **Read `PLAN.md`, `docs/PROBLEM.md`, `docs/COMMUNITY.md`, `LESSONS.md` F7-F13.** Public LB = final ranking. Target > 0.12458; plateau 0.100-0.111. User (12-05 ~01:05): "keep developing till 9 pm ... do the very best; at each failed step think where we went wrong".
2. **Submitted so far:** only B1 lite (-0.49641, 12-05 01:02 IST). 10 slots left; the next opens 12-05 05:30 IST. **Every upload needs the user's yes.**
3. **Candidate ready: `subs/native_K128_v1.parquet`** (SHA-256 eb4f5a61125d15904c372a3c5eaad9d772ec863606984380cb23f9ec2ecabe5e, 194 MB, float32, format checked, land values between the SSP1-2.6 and SSP3-7.0 truths on every index, 8,388 land cells with GSL 365 -> 364 in 2100). Native hold-outs (every 3rd land cell, K=128): **0.174 (SSP3-7.0), 0.039 (SSP1-2.6)**; the public recipe (0.180 / 0.036) scored 0.10015. Ledger row 3 predicts 0.100 (0.085-0.115); it may land higher if the plateau's linear drivers are ~0.1 K too warm for SSP2-4.5 (ours is non-linear and 0.1 K lower; a 0.1 K offset cost 0.018 on the lite SSP1-2.6 hold-out).
4. **How to rebuild:** `python kernels/make.py` style calls (see `kernels/make.py: emu(slug, cfg)`), `python -m kaggle kernels push -p kernels/<slug>`, live log `timeout 25 python -m kaggle kernels logs -f ayushkasare/<slug> | tail`, outputs `python -m kaggle kernels output ayushkasare/<slug> -p cache/<dir>`. Kernels (private): `climx-store-a/b` (packed land/ocean stores, SHA-256 of the source files = Hugging Face), `climx-emu-cv1` (native hold-outs, outputs in `cache/cv1`), `climx-emu-b1` (the candidate, `cache/b1`), `climx-verify` (official xclim code vs fast engine at native: 0 differences), `climx-emu-cv2a/b` (running since 02:59: K=64/128/all, pr mapping off, pr from all templates unmodified, asymmetric spread, no spread, amp 0.9; ~7 min per variant and hold-out).
5. **Findings that steer the next build:** the method is near its ceiling on hold-outs (perfect-analog test, residual analysis); what is left is small and additive: all templates as members (+0.002), precipitation mapping off (lite: +0.001 on 370, 0 on 126; native pr indices are below their -0.006 floor), asymmetric spread (testing), template warming level from the run's own smoothed GMST (lite test `gres`, running). The big unknown is the SSP2-4.5 warming path (driver): all non-linear forms agree within 0.03 K, bootstrap sd 0.02-0.04 K.
6. **Next:** read cv2a/b, build v2 (fixed CWD operator is already in the code), compare with v1 on the same hold-outs, keep the ledger current, ask the user for the upload of the better file. Then: lossless stores only if needed; second final = a driver hedge.
7. **Laptop:** lite only (`research/lite_cv.py`, ~1 min per hold-out at K=64). The venv Kaggle CLI is broken (no `six`): use system `python -m kaggle`.

### 12-05 01:50 block (superseded)
1. **Read `PLAN.md` (the route to first place), then `docs/PROBLEM.md`, `docs/COMMUNITY.md`, `LESSONS.md` F7-F10.** The public LB is the final ranking (no hidden split). Target: > 0.12458. Plateau of ~120 teams at 0.100-0.111.
2. **Submitted:** 12-05 01:02 IST `subs/analog_K16_s11_l1.parquet` (B1 lite) on the user's instruction -> **-0.49641**. 10 slots left (next opens 05:30 IST 12-05). **Every further upload needs the user's yes.**
3. **Code that matters now:** `src/driver.py` (warming level with memory; hold-out 0.14/0.04/0.08 K), `src/fastidx.py` (indices, identical to the official code on lite), `src/core.py` (template mapping emulator: mean shift + spread ratio per cell and season; `emulate` and `emulate_tm` agree), `src/lite.py` + `research/lite_cv.py` (lite hold-outs in ~1 min for K=64), `src/native.py` + `src/pipeline.py` (same on the packed full-res stores), `kernels/make.py` (builds the Kaggle kernel folders; `store_body.py`, `emu_body.py`). `src/analog.py` and `src/emu.py` are superseded (official-code path, 365-day 2100).
4. **Lite hold-outs with the array core (K nearest templates, hist + 2 SSPs):** hold 370: K=32 0.232, K=64 0.237, K=128 0.240, K=all(334) 0.235 (temperature indices still rise, precipitation falls: the rain mapping is too crude for far templates); hold 126: K=64 0.050 (GSL 0.60 from the 364-day year; rest ~0.01).
5. **Kaggle (account ayushkasare, all private):** `climx-store-a` (hist 1961-2014 + ssp126) and `climx-store-b` (ssp370 + ssp585), v2 running since 01:28 IST, ~14 s per year and variable, expected done ~02:20. Live log: `timeout 25 python -m kaggle kernels logs -f ayushkasare/climx-store-a | tail`. Next: build and push the GPU emulator kernel with `kernels/make.py: emu("climx-emu-1", cfg)` (dry run on fake lite stores passed locally: `kernels/climx_emu_test`), config holds=[ssp370, ssp126], cv_stride=3, K=128, test build, then download the parquet and ask the user.
6. **Queued lite tests** (`research/lite_cv.py` options): oracle driver, same-year templates for 2015+, quadratic response, amp 0.9, no spread, hist from 1950; `research/response_cv.py` (aerosol and fast/slow predictors on monthly means).
7. **User's steps:** yes/no to each submission; the finals. The Kaggle CLI in the venv is broken (`six` missing): use the system `python -m kaggle`.

### 12-05 00:10 block (superseded)
1. **Read `docs/PROBLEM.md` first.** Key facts: (a) the truth is one noisy realization; even a perfect-trend oracle scores only 0.05 / 0.22 / 0.27 on lite SSP1-2.6 / 3-7.0 / 5-8.5, so the LB top 0.125 is near the SSP2-4.5 ceiling; (b) temperature indices carry the score, precipitation is near noise (goal: no bias); (c) **per-cell bias is the enemy, and NN-upscaled lite output is badly biased at full res** (oracle 0.217 -> -0.404 when coarsened 2x), so lite submissions are out; (d) the FAQ forbids any index-level model even as one component; (e) full-res files stream per variable and day (one gzip map per chunk); (f) reproducibility: inference within 24 h on one accelerator / 256 GB RAM.
2. **B1** (`src/analog.py`, lite): withdrawn (fails SSP1-2.6 hold-out; lite resolution). Never submit `subs/analog_K16_s11_l1.parquet`.
3. **Plan (PROBLEM.md section 8):** full-res per-cell daily climatology from the truth; per-cell change scaled by a global warming-level model with memory (+ aerosol term), learned on hist + 3 SSPs; daily fields by quantile mapping / resampling real model days; many realizations averaged. Develop methods on lite with both hold-outs; build full-res in a private Kaggle kernel that streams `tas/tasmax/tasmin/pr` from Hugging Face (~95 GB read, reduced on the fly).
4. **Unknowns:** public/private split (maybe late years); legality of resampling is judged OK (RULES "Open questions").
5. **User's steps:** go-ahead for the Kaggle-kernel streaming of the full data; yes/no to each submission; the finals at the end.

### 12-04 23:25 block (superseded)

1. **Ready.** Lite data in `data/lite/`, official repo in `external/ClimX/`, venv `.venv`, all five competition pages in `docs/` and digested in `RULES.md` (incl. the **submission policy**: CV gate on both hold-outs, ledger row first, file checks, the user's yes). Pipeline `src/common.py` (official indices + metric + submission writer) checked end to end. Local git repo.
2. **B1** (`src/analog.py`): lite CV +0.145 on hold-out SSP3-7.0 but **-0.202 on hold-out SSP1-2.6**; its forcing -> GMST ridge has no inertia, and its SSP2-4.5 path starts 0.25 K below every training scenario's 2015 level. **Fails the gate; not submitted.** The file `subs/analog_K16_s11_l1.parquet` exists and is valid, but must not be uploaded as is.
3. **Next: B2** = analog resampler driven by a GMST model with memory (two-box impulse response on an effective forcing, fitted on hist -> SSP as continuous runs; must reproduce the shared 2015 state). Gate: positive and better than B1 on both hold-outs. Then more realizations (K=32+), then pattern-scaled daily fields, then full resolution.
4. **Unknown that matters:** the public/private split is not stated anywhere; the official helper suggests a time split (example: 2071+ private). CV now also prints the 2071-2100 window.
5. **User's steps:** yes/no to each submission; how to get full-resolution data (~170 GB; D: has ~60 GB free); the two finals at the end. Today's slot (until 05:30 IST) is unused unless B2 passes in time.

### 12-04 23:15 block (superseded)

1. **Ready.** Lite data in `data/lite/`, official repo in `external/ClimX/`, venv `.venv`, pages in `docs/`, rules in `RULES.md`, pipeline in `src/common.py` (official indices + official metric + submission writer, checked end to end). Local git repo (no remote; commit with explicit paths).
2. **Baseline B1** (`src/analog.py`, analog resampling by forcing-predicted warming level, indices averaged over K realizations): lite CV **0.145** at K=16 (hold-out SSP3-7.0). Submission file `subs/analog_K16_s11_l1.parquet` (ledger row 1 predicts 0.08, band 0.04–0.12). **Not submitted: waiting for the user's yes.**
3. **Where the score is (judgement):** (a) more realizations, especially for the precipitation indices (near 0 now); (b) a better daily-field model than whole-year analogs: per-cell mean/variance shifts as a function of forcing (pattern scaling) applied to resampled anomalies, so regional aerosol effects and scenario-specific patterns are captured; (c) full resolution: the LB truth is 192×288, and NN-upscaled lite output cannot carry sub-lite structure. The full release is ~170 GB (seven ~32 GB netCDF files, each holding all variables) and D: has ~60 GB free; options are a private Kaggle kernel reading only `tas/tasmax/tasmin/pr` from HF by byte ranges, or a per-variable download. Needs the user's decision.
4. **Next steps, in order:** submit B1 once (pipeline check on the real LB, calibrates lite CV against the LB); CV on `hold=ssp126` too; K=32/64; pattern-scaled analogs (B2) on lite; then the full-resolution plan.
5. **User's steps:** say yes or no to each submission (or give a standing authorization with limits); decide how to get full-resolution data; choose the two finals on Kaggle at the end.
