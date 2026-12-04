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
| N2 | **No external CMIP6 data, no model pre-trained on CMIP6** (NorESM2-MM included) | §2, §4a | Only the organizers' lite (Kaggle) and full (Hugging Face `isp-uv-es/ClimX`) releases as climate data. Pretrained weather/climate foundation models trained on CMIP6 or reanalysis derived from it: no. Ask before any other data. |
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
| M4 | Full-grid files; lite predictions may be NN-upscaled (allowed explicitly) | `common.upscale_nearest` = the starter notebook's method. |

## Open questions (judgement, check before relying on them)
- The analog-resampling emulator builds daily fields of SSP2-4.5 from **training-scenario daily fields** selected by a forcing-predicted warming level, then averages indices over realizations. It predicts daily fields first and aggregates only by an unweighted mean of realizations, so it reads as allowed; the choice of analogs is a fitted model of the daily fields, not of the index maps. If a later version adds per-cell corrections, they go on the daily fields.
- Percentile thresholds (WSDI, CSDI, R95p) come from the **truth** historical run, 1961–1990 (official code). Our daily fields must therefore have the right climatology, not only the right trend.
