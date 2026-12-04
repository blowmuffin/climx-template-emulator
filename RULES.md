# RULES.md — what we must follow to stay eligible

Source: the competition's Rules, Overview and Data pages, read through the Kaggle API on 2026-12-04 and saved verbatim in `docs/page_*.md` (re-read them before choosing the finals; if this file and the page disagree, the page wins). Not from the forum.

## Facts
- Competition `climx-main-track` (ClimX: extreme-aware climate model emulation). Sponsor IPL, Universitat de València; prizes from ESA Φ-lab: €1,800 / €1,000 / €500. A paper follows; top three invited as co-authors.
- **Deadline 2026-12-15 10:59:59 UTC (16:29 IST).** Entry already accepted on the account `ayushkasare`.
- **1 submission per day** (CLI `submission-limits`, 12-04: "Remaining today: 1"). Up to 2 finals selected (Kaggle default; check the Submissions page). Day resets at 00:00 UTC = 05:30 IST.
- Winners decided by the **private** leaderboard; ties go to the earlier submission.
- Score: region-wise nNSE (`external/ClimX/rnNSE.py`, exact), mean over 15 indices of the mean over AR6 land regions of the cos-lat-weighted mean of nNSE = R²/(2−R²) per cell over the 86 years. 0 = per-cell temporal mean of the truth; 1 = perfect. Cells with truth variance ≤ 1e-6 are dropped per index.
- Leaderboard on 12-04: top 0.1246, about ten teams 0.107–0.111. Organizer baselines (full-res): climatology −0.565, GNN −0.483, LPS −0.449.

## Never (each can disqualify)
| # | Rule | Where | What it means for us |
|---|---|---|---|
| N1 | **No direct prediction of indices.** The model outputs daily fields; indices are computed from them with the **official index code**. The only operation allowed on computed indices is the **unweighted mean across realizations of the same emulator**. Per-cell bias correction, temporal smoothing, weighted blending of index maps from different models = direct prediction, forbidden | Specific rules §2, README | Indices only through `common.compute_indices` (calls `external/ClimX/src/indices_xclim.py` unchanged). Every correction goes on the **daily fields**. Never blend two models' index maps; an ensemble of different models must be built at the daily-field level or as realizations of one emulator. |
| N1b | **No model that outputs annual index maps, even as one component of a pipeline** (per-cell regressions of indices on global temperature, extreme-value fits to annual maxima, ...); allowed only as internal diagnostics whose results enter no submission | website FAQ (`docs/website.txt`) | Index-level fits live only in `research/` as diagnostics (e.g. `research/ceiling.py`). |
| N2 | **No external CMIP6 data, no model pre-trained on CMIP6** (NorESM2-MM included); the FAQ widens it: **no models pretrained on other climate or weather data** | §2, §4a, FAQ | Only the organizers' lite (Kaggle) and full (Hugging Face `isp-uv-es/ClimX`) releases as climate data. Pretrained weather/climate foundation models trained on CMIP6 or reanalysis derived from it: no. Ask before any other data. |
| N3 | **No fitting to the leaderboard.** Comparing variants is allowed; "systematically fitting parameters or hyperparameters to leaderboard scores is not". Every value must be justifiable from training data at the finalist check | §2 | Hyperparameters chosen by CV on held-out training scenarios. The LB only chooses between code-built candidates, written in `PREDICTIONS.md` before the upload. |
| N4 | One Kaggle account; no private sharing of code or data outside the team | intro, §5, §6 | All through `ayushkasare`. Kernels and datasets on Kaggle stay private. |
| N5 | Competition data: competition use only, no redistribution | §1.7, §4b | Never upload the data anywhere else (a private Kaggle dataset of derived arrays for our own kernels is our own use; keep it private). |
| N6 | No hand labelling of test records | general §3.4b | Nothing to hand-label here; no test-scenario truth exists for us. |

## Must (to be eligible for a prize and the final ranking)
| # | Rule | What it means for us |
|---|---|---|
| M1 | Format: `row_id` 0…4,755,455 + the 15 columns `TXx,TNn,SU,TR,FD,ID,WSDI,CSDI,GSL,Rx5day,CDD,CWD,R95p,R10mm,SDII`, rows year (2015–2100) → lat ↑ → lon ↑, full 192×288 grid, all finite. Parquet or CSV without index | `common.check_submission` in every write. |
| M2 | **Open-source code + weights under MIT or Apache 2.0** (top teams) | Only OSI libraries that allow commercial use; no non-commercial weights. Plan for a public repo after the deadline. |
| M3 | Organizers may ask for training code, inference code and weights and re-run them | Every submitted file must be rebuildable from code + seeds; record the command and SHA-256 of each upload in `EXPERIMENTS.md`. |
| M3b | Reproducibility limits (FAQ): one modern accelerator (≤ 80 GB) or equivalent CPU, ≤ 256 GB RAM, organizer-side **inference from test forcings to the submission file within 24 h**, fixed seeds, score reproduced within a small tolerance; only the selected finals are checked; for non-neural pipelines the fitted parameter files + code are the weights; a short model card | Design the final pipeline to fit; time it in a kernel. |
| M4 | Full-grid files; lite predictions may be NN-upscaled (allowed explicitly) | `common.upscale_nearest` = the starter notebook's method. |

## Also in the rules (full read of all five pages, 12-04 23:22 IST)
- **Order of precedence:** the Kaggle Foundational Rules override any contrary competition-specific rule.
- **Eligibility (general §1, §9e):** 18+ (or age of majority), a registered Kaggle account, not resident in Crimea/DNR/LNR, Cuba, Iran, Syria or North Korea, and not under US sanctions. A prize cannot go to a country where prizes cannot legally be paid. The user confirms this; there is nothing for the code to do.
- **Teams:** max 10; mergers only up to one month before the deadline, so the **merger window closed on 2026-11-15**. We stay a solo team.
- **Void submissions (general §4d):** illegible, incomplete, damaged or late files are void. Ours must be complete and full-grid.
- **Data use (§1.7):** competition use only, plus the Kaggle forums. Nothing may be passed to non-participants.
- **Code sharing (general §6):** none in private. Public sharing only in this competition's Kaggle notebooks or forum, and it then counts as OSI-licensed. Every library used must have an OSI licence that allows commercial use.
- **Winner duties (general §8, §9):** answer the winner email within **1 week**, return prize documents within **2 weeks**, and fix any non-compliance (e.g. licence conflicts) within 1 week of notice. Before ranking, open-source code + weights under MIT or Apache 2.0, and pass the reproducibility check (organizers may ask for training code, inference code and weights). Taxes are the winner's. The sponsor may use the winner's name for publicity.
- **Finals (general §18c):** "selected by the user, or automatically selected by Kaggle" if none is selected. We always select explicitly.
- **Ties (general §7b):** the earlier submission wins.
- **Disqualification (general §8d, §16):** cheating, deception, tampering with the submission process, or harassment. Kaggle Terms of Service apply as well.
- **Public vs private split: not stated on any page.** The official repo has `make_time_based_usage(private_from_year=...)` (default: all public; its docstring example is 2071, "the last 30 years private"). **So the private set may be a block of later years.** If so, the private score measures per-cell R² inside that window, where the forced trend is a smaller share of the variance. Do not assume either way; prefer models that are right over the whole period and in the late decades (check CV on 2071–2100 as well).

## Submission policy (user, 12-04 23:1x IST: "everyday we get only one submission so we have to be extra careful for it")
About 11 slots remain until the deadline (one per UTC day, reset 05:30 IST; an unused slot is lost, not saved). Each one is spent only after all of these hold:
1. **Gate on CV.** The candidate beats the best submitted file on lite CV on **both** hold-outs (SSP3-7.0 and SSP1-2.6), or it answers a question written in `PREDICTIONS.md` that no local test can answer (e.g. lite vs full resolution). A gain below the run-to-run noise of the CV is not a gain.
2. **Ledger first.** A row in `PREDICTIONS.md` with predicted score, band and the reason for spending the slot, written before the upload.
3. **File checks.** `common.check_submission` passes (row count, column order, row ids, finite values); column means sit next to the CV build's; SHA-256 recorded; the file rebuilds from one command.
4. **The user's yes** for that file, in chat, unless the user gives a standing authorization with limits.
5. **One upload.** Never re-run the submit command after an unclear result: list the submissions first (`competitions submissions -c climx-main-track`).
6. **Afterwards.** Score into `EXPERIMENTS.md` and the ledger the same day; nothing in a file is ever derived from a public score (N3).
Aim: one valid, informative submission per day and two finals that are well apart on the axis we are least sure about. The last 2–3 days are reserved for final candidates, not exploration.

## Open questions (judgement, check before relying on them)
- The analog-resampling emulator builds daily fields of SSP2-4.5 from **training-scenario daily fields** selected by a forcing-predicted warming level, then averages indices over realizations. It predicts daily fields first and aggregates only by an unweighted mean of realizations, so it reads as allowed; the choice of analogs is a fitted model of the daily fields, not of the index maps. If a later version adds per-cell corrections, they go on the daily fields.
- Percentile thresholds (WSDI, CSDI, R95p) come from the **truth** historical run, 1961–1990 (official code). Our daily fields must therefore have the right climatology, not only the right trend.
