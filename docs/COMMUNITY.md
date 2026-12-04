# ClimX community and organizer intelligence

Collected: Sat 2026-12-05 01:14 IST (run `date`); leaderboard snapshot file stamp 2026-12-04T19:48 UTC.
Updated with the Kaggle discussion tab (16 topics, all read via KaggleApi, read-only; user permission in CLAUDE.md line 48). Replies signed "Oscar" are by organizer oscarpv (Oscar Pellicer-Valero); the API gives no author on messages, so authorship of replies is from the signature.
Marking: **[seen]** = read in the cited source; **[inf]** = my inference. Kaggle discussions were NOT read (see section 6).
Notebook URL pattern: https://www.kaggle.com/code/<ref>. Sources of the organizer text: GitHub `IPL-UV/ClimX` README.md and docs/index.html (FAQ), commits 21e6502 (2026-10-15, "Clarify allowed post-processing..."), 48f5d1f (prizes), 0c6fc70 (metric).

## 1. Top takeaways for winning (most actionable first)

1. **Lite-grid output is useless for the leaderboard; full-res (192x288) real weather is the entry ticket.** Public notebooks report lite submissions at about -0.45 on the LB while lite validation says +0.19 to +0.23 [seen: honghanhhh baseline, maverickss26 notebook]. Even the TRUE lite indices, coarsened 2x and NN-upsampled, score -0.29 locally [seen: honghanhhh]. Cause: per-cell offsets in the index climatology (mountains, coasts). Matches our -0.496.
2. **The score ladder seen in public code**: full-res delta mapping of ONE real historical year (54 members, one per reference year) = 0.0337 [seen: honghanhhh title]; maverick's quantile/PIT mapping 32/64 members = 0.0285/0.0307 [seen: franciscoangulo D01, reproducibility notebooks]; same recipe, 128 members, monthly quantile ridge = 0.0370 [seen: giswlh]; native "GMST analog" emulator with 160 members + per-month temperature/variance fits + seasonal quantile-delta rain = **0.10015** public [seen: arsen123]. The jump from 0.03 to 0.10 is not the ensemble size alone; see 3 and 4.
3. **Select the weather template years by closeness of global temperature (GMST) to the target year, not by a fixed stride.** Both the 0.10015 notebook ("native weather-year analogs ... forcing proximity") and the kickstart claiming ">0.105" (TEMPLATE_SIGMA = 0.45 K analog matching) do this; the 0.03 notebooks use a fixed year stride (`ref_year_for(i, member, stride=7)`) [seen]. Our B1 does the analog selection already but on lite; port it to full-res.
4. **Per-cell, per-month native-grid fits for the forced change (not bilinear-interpolated lite deltas).** arsen123 v7 and attentionjp use full-res monthly pattern scaling, a fitted daily SD response (temperature variance scaling) and precipitation quantile-delta mapping, all on daily fields [seen]. The honghanhhh baseline interpolates the lite delta bilinearly and scores 0.034 [seen].
5. **Include a global-temperature response with explicit memory and an aerosol (SO2) term.** arsen123: "5/200-year greenhouse-gas + SO2 global-temperature response"; attentionjp: aer2d score term (aer_w=0.6); maverick: two-box fast/slow response (tau 4 y / 60 y), aerosol PCs [seen]. This matters because SSP2-4.5 is not in the training span of any single scenario.
6. **Expect SSP2-4.5 public ~ between SSP1-2.6 and SSP3-7.0 hold-out scores, closer to 3-7.0.** arsen123 measured native leave-one-scenario-out: SSP1-2.6 0.036, SSP3-7.0 0.180, SSP5-8.5 0.217 (mean 0.144), and the public score for the same model was 0.100 [seen]. So local SSP3-7.0 holdout overstates the public score by ~0.08; SSP1-2.6 holdout is the pessimistic bound [inf].
7. **Ensemble size has strongly diminishing but real returns; budget members, not hours.** Public notebooks use 32-160 members; the 0.10015 notebook uses 160, the top-0.108 claims use 48-54 [seen]. Our own result K=16 -> 0.145 vs K=4 -> 0.083 on lite agrees [CLAUDE.md]. Reproducibility limit (one accelerator, 256 GB RAM, 24 h organizer-side inference) bounds this [seen: FAQ].
8. **Many top entries are index-map blends and are rule violations; do not copy them and do not fear them.** "Anything" and "ClimX Rank 1 SOTA Emulator" (OBSTACLE DEVELOPER) blend other notebooks' submission parquets with fixed per-index weights and fit least squares on index maps, and a "savgol entropic" weighting of TRAINING index maps by GMT analog [seen: anything.py, rank-1 notebook]. The README of 2026-10-15 calls exactly this ("weighted blending of indices from different models", "temporal smoothing") direct index prediction and not allowed [seen]. Prizes require passing reproducibility checks, so such entries should be disqualified from prize ranking [inf].
9. **Rule that decides what you may do with the winners' pipeline**: the only operation allowed on computed indices is the unweighted mean over realizations of the same emulator; per-cell bias correction, smoothing and blending must be applied to DAILY fields. Fitted parameter files count as "weights" for non-neural pipelines [seen: README/FAQ]. Parameter smoothing (spatial/seasonal smoothing of fitted parameters, not indices) is cited as allowed by organizer discussion 759538 and unweighted realizations by 750174, training weather at inference by 752230, fixed same-year daily sampling chosen by validation by 757634 [now read directly in the forum, see section 3 table].
10. **The big plateau is 0.100-0.111 (about 120 of 343 teams).** Histogram of the 12-04 leaderboard: 17 teams at 0.100-0.101, 30 at 0.101-0.102, 12, 16, 5, 16 (0.105), 12, 7, 3 (0.108), 0 at 0.109, 2 at 0.110; one outlier at 0.12458 (KAIST CILAB, 5 submissions, last on 2026-10-02) [seen: leaderboard CSV]. Median team 0.083, 98 teams negative. Winning means beating ~0.111, so the margin to find is about 0.01-0.02; the KAIST score shows 0.1246 is reachable by a method nobody has published [inf].
11. **KAIST CILAB (0.12458) is the only thing above the plateau and has not changed since 10-02 after 5 submissions** [seen]. It is likely a different (possibly more principled) method found early; no public notebook matches. Treat 0.125 as the target to beat [inf].
12. **Public notebooks differ hugely in how honest their claims are.** Titles with "SOTA", "Rank 1", "Gold" are mostly clones or blends; only the arsen123 notebooks and giswlh/franciscoangulo publish checkable submission ids/scores [seen]. Do not trust a score claim without a submission id.
13. **Metric details others verified**: cell valid if temporal variance of truth > 1e-6 (ddof=0), only AR6 land regions, cos(lat) weights within region, regions weighted equally, nNSE = R2/(2-R2) [seen: repo metric]; truth-index extractor (vikramtiwari) and a public full-res dataset mirror (dtdoww/climx-full-resolution-data, 170.6 GB, 79 downloads) exist [seen: kernel/dataset listings].
14. **Practical**: the full data stream from Hugging Face in ~35 GB files; public notebooks repack to int16/float16 memmaps (hist 1961-2014: 8.7 GB) and compute indices with numba/OpenMP C engines; one 86-year x 54-member run takes 1.5-2 h on 4 CPUs [seen: honghanhhh, maverickss26, truth extractor].
15. **Prize/finalist facts**: 1st EUR 1800, 2nd 1000, 3rd 500; must open-source code and weights and pass reproducibility; final deadline 2026-12-15; top 3 invited as co-authors on a journal paper [seen: README/FAQ].

### Additions from the discussion tab (read 2026-12-05)
16. **No hidden split: the public leaderboard IS the final ranking**, computed on the full SSP2-4.5 test set; "Rule 7a comes from Kaggle's standard rules template" [seen: topic 756766, Oscar, 2026-11-09]. Public overfitting is not a risk, but leaderboard-fitting is banned (item 21).
17. **The daily submission limit is 1** since 2026-11-15, to deter leaderboard probing [seen: 759444]. Comparing a few variants is fine; "systematically fitting parameters or hyperparameters to leaderboard scores is NOT allowed" (disqualifying). Keep a leave-one-scenario-out justification for every parameter.
18. **Same-year training-scenario weather for the first years after 2015 is explicitly allowed** (all SSPs branch from one state on 2015-01-01): a fixed fraction of realizations may draw anomalies from the same calendar year of ssp126/370/585 for 2015-2017, fraction chosen on training scenarios [seen: 757634, 2026-11-10]. arsen123's recipe uses it (same_w = 0.6*exp(-i/1.5)). We can do this too.
19. **Forcing-dependent sampling probability of template years (GMST proximity) is a single valid emulator** [seen: 757634, 2026-11-15]. **Repeats of the same realization in the mean are allowed**, as long as draws are the same for all indices and cells [seen: 748292, 2026-10-16]. Per-cell template years / per-latitude-band draws are fine if each realization enters every cell's mean once with equal weight [seen: 757704 and 764116, 2026-12-04]. Different K for temperature and precipitation generators is fine (equivalent to repeats) [seen: 764116].
20. **Training data may be used at inference** [seen: 752230]; **parameter smoothing across neighbouring cells during fitting is allowed**; the 24 h limit covers only inference from fitted parameters/precomputed files, precomputation counts as training but those files are "weights" to be released [seen: 759538, 2026-11-16].
21. **Combining generators is allowed only at FIELD level** (temperature from one, precipitation from another, then all indices from that single field set). Choosing a generator per index is forbidden ("weighted blend with weights 0 and 1") [seen: 757704, 2026-11-15]. Median or weighted summary of realizations is not allowed in the main track (only the plain unweighted mean) [seen: 748292, 2026-12-04].
22. **A re-implementation of the index code is allowed, but finalists' daily fields are recomputed with the official `indices_xclim.py`** [seen: 748292, 2026-10-16]. Our release must be able to write the daily fields.
23. **Finalist process (announced 2026-12-04):** top 6 at the deadline must send a GitHub repo (MIT/Apache-2.0: train + inference code, weights, README with commands/hardware/runtime, model description, selected submission id and score) to the organizer by Dec 15, grace until Dec 22; share privately with GitHub user OscarPellicer, public after verification; every top-3 entry is checked however old; a disqualified team is replaced by the next one [seen: 764979, 764830]. Plan reproducibility from now.
24. **Physics components are welcome**: energy-balance / ERF forcing expressions (5.35 ln C/C0 etc.) count as physical constants; coefficients/timescales must be fitted on ClimX only; default FaIR calibration, NeuralGCM, anything pretrained on weather/climate data is banned; synthetic data only from ClimX or own emulator; non-climate backbones (ImageNet) allowed if base weights are publicly licensed compatibly with MIT/Apache [seen: 751312, 759521].
25. **Quoted hints about top teams:** none. No topic mentions KAIST CILAB or any score/submission id. Third-party method hints in the threads: the team behind 748292/757704/764116 (users amiben/andriamaro/mainguyenanhvu, likely related) runs a resampling emulator with PIT-style quantile mapping of historical-year sequences, two generators (K=128 temperature, K=256 precipitation) combined at field level, per-latitude-band draws, forcing-dependent sampling; a second team (sunny114514) draws whole years from training runs with probability depending on GMST proximity [seen: 748292, 757634, 764116]. Both resemble arsen123's recipe; the pattern "analog-year template + forced adjustment + big mean over realizations" is what the 0.10-0.11 plateau does [inf].

## 2. Public notebooks

The Kaggle CLI lists 18 public notebooks of this competition (votes at time of listing; public score only where the author states it; the CLI does not show scores).

| Notebook (ref) | Author | Votes | Last run | Resolution | Members | Claimed/verified public score | Method in one line |
|---|---|---|---|---|---|---|---|
| honghanhhh/climx-baseline-lb-0-03368 | Hanh Tran | 22 | 2026-10-08 | full (ref year from full hist cache) | 54 (each ref year once) | 0.03368 (title) | Ridge forcing->GMST, lite pattern scaling, bilinear delta, one real hist year |
| avikdas567/pinn-clim-... | Avik Das | 18 | 2026-10-17 | full forcings, lite train | n/a | none shown | Long physics-informed NN essay; no score evidence |
| giswlh/climateweaver-quantile-ridge-weather-mapping | Longhao Wang | 9 | 2026-10-20 | full | 128 | 0.03697 (sub 57385437) | Monthly quantile ridge + shared template-day quantile mapping (from maverick); replay of a frozen output |
| obstacledeveloper/anything | OBSTACLE DEV | 5 | 2026-11-12 | full | blend | none | Index-map blend of other submissions + analog weights of training indices: **rule violation** |
| rishabhbafnaiiitd/extreme-aware-...-kickstart | Rishabh Bafna | 4 | 2026-11-05 | full | 48 | claims ">0.105+" | maverick's recipe + 29 quantiles, 2-timescale response, GMT-analog templates (sigma 0.45 K) |
| chaitanyajamble/...-1 | Chaitanya Jamble | 4 | 2026-10-09 | operates on index tables | n/a | none | Polynomial ridge on index tables built from the template: probable direct index prediction |
| obstacledeveloper/climx-rank-1-sota-emulator | OBSTACLE DEV | 3 | 2026-11-12 | full | blend | none | Weighted blend of two other kernels' parquets per index (weights 0.25-0.92): **rule violation** |
| arsen123/climx-native-gmst-analog-emulator | Arsen Zakaryan | 2 | 2026-11-25 | native | 160 | **0.10015** (sub 58810072) | See below; best verified public method |
| chaitanyajamble/...-2 | Chaitanya Jamble | 2 | 2026-10-09 | full | 54 | none | Copy of Hanh's delta mapping with time budget |
| franciscoangulo/climx-d01-... and -reproducibility-audit | F. Angulo de Lafuente | 1/0 | 11-10/11-15 | full | 64/32 | 0.03070 / 0.02852 | maverick's engine; own quadratic-GHG study rejected; audits |
| masakane/climx-baseline-lb-0-03368 | masahiro | 1 | 2026-11-03 | full | 54 | copy | Copy of Hanh |
| maverickss26/climx-sota-main-track | maverick_ss_26 | 1 | 2026-10-10 | full | 32 | ~0.0285 (control) | Distributional pattern scaling + PIT weather resampling |
| attentionjp/notebooka715de674a | myo | 0 | 2026-12-01 | full, numba | 16 in CV | CV only | Hanh baseline + full-res 2D pattern scaling, var scaling, aerosol term; 3-fold LOSO CV |
| farhanagilalmunzid/notebookfcca98bc61 | farhan | 0 | 2026-11-24 | lite NN upscaled | 1 | ~0 expected | Organizer climatology baseline |
| arsen123/climx-native-daily-delta-scenario-validation | Arsen Zakaryan | 0 | 2026-11-19 | native | 53 | native val 0.1445 (SSP370, 368 cells) | Predecessor of the analog emulator |
| rishabhbafnaiiitd/sota-climx-high-res-... | Rishabh Bafna | 0 | 2026-11-03 | full | 54 | none | Clone of Hanh's notebook with new prose |
| vikramtiwari/climx-native-192x288-truth-extractor | Vikram Tiwari | 0 | 2026-10-22 | native | - | - | C++/OpenMP extractor of truth indices and GMT of training scenarios |

Datasets also public: dtdoww/climx-full-resolution-data (170.6 GB mirror), arsen123/climx-statistical-emulator-source and -daily-delta-reproducible-source (code only).

### arsen123 native GMST analog emulator (score 0.10015, the one to study)
[seen: https://www.kaggle.com/code/arsen123/climx-native-gmst-analog-emulator] Native 192x288, 160 daily realizations; real historical weather years chosen as analogs by forcing proximity; 5/200-year GHG+SO2 temperature response; per-month native temperature mean/variance fits; seasonal precipitation quantile-delta mapping (Cannon et al. 2015); only the unweighted realization mean is applied to indices. Native leave-one-scenario-out: SSP1-2.6 0.0360, SSP3-7.0 0.1803, SSP5-8.5 0.2165; a monthly (+-30 d) quantile window changed these by about +0.00002 to +0.0001 only. Reproduction needs about 450 GB disk and an 80-GB GPU (their GPU index implementation). The attached source zip is embedded in the notebook JSON (not executed by me). Improvement room: SSP1-2.6 is weak (0.036) so the response to low forcing / aerosol decline is the weak point; the hold-out gap to the public score is 0.08.

### arsen123 0.10015 recipe in numbers (from the attached source zip, `v3/emu.py`, `v3/gm.py`, `validate6.py`, `candidate9.json`; read, not run) [seen]
- **GMST/forcing model (gm.py):** ERF design from the 5 GHG columns (CO2 5.35*ln(C/C0); CH4 0.036*(sqrt-sqrt0); N2O 0.12*(sqrt-sqrt0); CFC 0.00025/0.00032 coefficients) plus global-mean SO2, each convolved with exponential kernels of tau 5 y and 200 y (design columns: ghg, SO2 at both taus), ridge alpha 1e-3, fitted on hist 1850+ and the training SSPs (held-out scenario excluded in validation). GMST target of the year i also gets a shared-residual term `shared_resid * exp(-i/3)` (mean annual GMST residual of the training SSPs, i.e. the common branch-point state).
- **Analog pool:** all days of whole years from hist 1933-2014 plus the training SSPs (2015-2100); the "same year" candidates are the training SSP runs of the target calendar year. Selection `hybrid`, K=160 realizations per target year: a fraction `same_w(i)=0.6*exp(-i/1.5)` (so 60% in 2015, 13% in 2018, ~0 later) are drawn from the same calendar year of the training SSPs; the rest are the K nearest years in "forcing GMST" (sum of ghg and aerosol parts of the ERF model, not raw GMST), with integer counts proportional to exp(-|dG|/1.5 K) (largest-remainder rounding, so nearer years are repeated). No stochastic kernel width other than this 1.5 K weight tau; members differ only by which analog year (with repeats) they use; seed 0.
- **Temperature (tas, tasmax, tasmin):** for the analog year (forcing level gs) shifted to the target (Gt): `x = mu + t_shrink*shift + (x - mu)*exp(bs*dG)`, with `mu = a + b*gs` per cell and month (linear interp between mid-months), `shift = b*dG`, b from per-cell/month regression of monthly mean on the forcing-GMST proxy over hist+training SSPs, bs = same regression for log monthly std (clipped to +-0.2), t_shrink 0.9, an extra SO2 regressor weighted 0.5, and a "centre" correction 0.5 that removes the finite-pool mean residual (done on daily fields). tasmax >= tas >= tasmin enforced.
- **Precipitation:** quantile-delta mapping (`qdm=('pr',)`) with strength 0.8, linear-in-forcing quantile functions per cell and (final) per month with +-30-day window and smoothing (`quant_month`, `qsmooth`), SO2 extra term 0.3 (`pr_extra`), centre 0.5; earlier versions used a multiplicative factor exp(shift) clamped to [0.5, 2].
- **Final candidate JSON:** center 0.5, qlinear, t_shrink 0.9, extra 0.5 (so2), pr_center 0.5, pr_extra 0.3, qstrength 0.8, w_tau 1.5, quant_month, qsmooth; validated per held-out SSP (126/370/585) on land cells only (ocean cells run by the same emulator with CLIMX_DOMAIN=ocean, so all 55,296 cells are submitted).
- **Per-index hold-out scores:** the notebook lists only the three per-scenario means (0.0360/0.1803/0.2165); the per-index table is written to `v6/validation.jsonl` at run time and is not in the source. Not available.
- **Final day:** year 2100 uses 364 days (`n = 364 if year == 2100`).

### maverick / kickstart family (quantile + PIT)
[seen] 25-29 tail-dense daily quantiles per cell, variable and month regressed (ridge) on a small predictor matrix (two-timescale GHG forcing + 2 aerosol PCs); template days converted to a forcing-free probability coordinate and pushed through the target year's quantile function; tails beyond the 1st/99th percentile rescaled; dry days ranked by dry-spell depth; same template day for all cells/variables. The three variants scored 0.028-0.037 publicly; the kickstart's ">0.105" is an unverified claim (the arsen123 notebook explicitly says its score claims "are not evidence"). One run: two 165 GB download passes, about 1.5-2 h compute on 4 CPUs.

### Is the 0.107-0.111 cluster one shared notebook? (inference)
Evidence for: 38 teams sit in 0.105-0.110 and about 120 in 0.100-0.111, far too dense for independent discoveries; the kickstart states ">0.105+" with 48 members; arsen123's 0.10015 is in the same band; all use organizer-recommended recipe (real historical weather + forced delta at full-res, mean over members). Evidence against a single one: the three verified family scores are 0.028-0.037 and 0.100, so the plateau is more likely **several public recipes converging** (kickstart-style GMT-analog + full-res pattern scaling, arsen123 v7) plus many private re-implementations. I could not run or score anything, so this is unconfirmed [inf]. What a plateau notebook does (best guess): full-res weather templates from historical years with GMST-matched selection, per-month native forced delta, daily-SD scaling, 32-160 members.

## 3. Organizer clarifications

All [seen] in the official repo (README + FAQ in docs/index.html, current main, commits above) unless noted.

| Question | Answer (short quote) | Link |
|---|---|---|
| Direct index prediction? | "Direct index prediction is not allowed." Model must output daily fields first. | https://github.com/IPL-UV/ClimX (FAQ) |
| What may be done to computed indices? | "The only operation allowed ... is aggregation across several realizations of the same emulator" (unweighted mean, main track). | commit 21e6502 |
| Forbidden examples | Per-cell bias correction, temporal smoothing, weighted blending of indices from different models; also per-cell regression of indices on GMT or extreme-value fits, "even as one component". | same |
| Allowed with indices | Using training-scenario indices in loss, validation, hyperparameter selection is allowed if outputs remain daily fields. | same |
| Where to apply corrections | "Apply such corrections ... to the daily fields instead." | same |
| External data? | External CMIP6 data and models pretrained on climate/weather data prohibited; only ClimX data and open-source ML tooling. | FAQ |
| Test split | Train hist + SSP1-2.6/3-7.0/5-8.5; test SSP2-4.5, only forcings public. | FAQ |
| Reproducibility | One modern accelerator or equivalent CPU, <=80 GB accelerator memory, <=256 GB RAM, organizer-side inference <=24 h; organizers run from test forcings to submission; only final selected submissions checked; fix seeds; small numeric differences ok. Non-neural: "fitted parameter files ... count as the weights". | FAQ |
| Prizes/eligibility | EUR 1800/1000/500; open-source code and weights; passing finalist checks. UQ track: no cash prize. | commit 48f5d1f |
| Anti-cheating | Held-out SSP2-4.5, restricted data use, organizer review of suspicious entries, re-evaluation of finalists. | FAQ |
| Metric | Published as rnNSE.py (commit 0c6fc70): valid cell var > 1e-6, cos-lat weights, equal region weights, expects full 192x288, NaN/inf invalid. | repo rnNSE.py |
| Leaderboard files | Must use full 192x288 grid; lite is a playground; starter uses NN upscaling (valid but poor). | Kaggle data/abstract pages (docs/page_*.md) |
| Second-hand (now confirmed from the forum, see table below) | 759538 parameter smoothing; 750174 unweighted realizations; 752230 training weather at inference; 757634 fixed same-year daily sampling chosen by training-scenario validation. | https://www.kaggle.com/competitions/climx-main-track/discussion/<id> cited by arsen123 notebooks |

### Organizer rulings read in the forum (all by oscarpv unless noted; replies in Kaggle threads)
| Topic id | Date | Ruling (short quote) |
|---|---|---|
| 748292 | 2026-10-15 | Averaging over realizations of one emulator allowed; "Temporal smoothing of index maps: not allowed"; per-cell bias correction of index maps not allowed. Applying them to daily fields is fine. |
| 748292 | 2026-10-16 | "A realization drawn several times can count several times in the mean." Reimplementation of the index code allowed, but finalists are recomputed with the official one. |
| 748292 | 2026-10-19 | PIT/quantile reuse of historical day sequences as stochastic component: "Yes, this is allowed." |
| 748292 | 2026-12-04 | Only "plain unweighted mean over realizations"; "medians or weighted means are not allowed." |
| 750174 | 2026-10-19 | "Instances that differ only in the training seed count as the same emulator." Bootstrapped residual perturbation of daily fields is allowed. |
| 752230 | 2026-10-25 | "You may use the provided training data at inference, alongside the test forcings." |
| 751312 | 2026-10-21 / 12-04 | Synthetic data only from ClimX; NeuralGCM not allowed (ERA5); physical constants and published forcing expressions fine; parameters calibrated externally (FaIR default) not. |
| 756766 | 2026-11-09 | "The leaderboard is computed on the full SSP2-4.5 test set and there is no hidden split." |
| 757634 | 2026-11-10 | Same-year training-SSP weather for early years: "Yes, this is allowed" if a single fixed fraction applies to all indices and cells; chosen by validation on training scenarios. |
| 757634 | 2026-11-15 | GMST-proximity-weighted sampling of training years is "a single valid emulator". |
| 757704 | 2026-11-15 | Per-index generator choice "counts as mixing indices from different models"; field-level combination is allowed. |
| 757704 | 2026-12-04 | Per-cell template years allowed; each realization must enter every cell's mean once with equal weight. |
| 759444 | 2026-11-15 | Few variants on the LB fine; tuning to LB scores not allowed; limit reduced to 1 submission/day. |
| 759521 | 2026-11-16 | Non-climate pretrained backbones allowed; time-series foundation models with weather pretraining not; base weights must permit MIT/Apache release. |
| 759538 | 2026-11-16 | 24 h limit covers only inference from fitted parameters; "Smoothing fitted parameters is part of model fitting"; precomputed files count as weights. |
| 764116 | 2026-12-04 | Different draws per latitude band and K_temp != K_precip: "Both are acceptable." |
| 764830 / 764979 | 2026-12-04 | Reproducibility packages for the top 6, due Dec 15 (grace Dec 22); next team replaces a disqualified one. |
| 746358 | 2026-10-06 | EUR 3,300 prizes, deadline Dec 15, journal paper; evaluation unchanged. |
| 739774 | 2026-09-07 | Metric published; mask index-specific: cell valid if population variance of truth > 1e-6. |

Contradiction check: nothing contradicts the team's knowledge. New relevant point: the 2026-10-15 README tightening means index-level tricks that the honghanhhh notebook called "confirm on forum" (N_MEMBERS>1) are explicitly legal as an unweighted mean of one emulator. GitHub has 6 closed pull-request items only (no issues, no discussions readable).

## 4. Discussion topics (all 16 read; URL https://www.kaggle.com/competitions/climx-main-track/discussion/<id>)

| id | Title | Date | Author (role) | Gist |
|---|---|---|---|---|
| 764979 | Reproducibility packages for the top 6 teams | 2026-12-04 | oscarpv (organizer, pinned) | Top 6 must send private GitHub repo by Dec 15 (grace Dec 22); contents list; next team replaces a disqualified one. |
| 764830 | What happens to the ranking if a top entry does not pass...? | 2026-12-04 | b05204047elias (participant); answer oscarpv | Teams below move up; every top-3 entry checked however old. |
| 764116 | Same source years across latitude bands, same number of realizations? | 2026-12-02 | amiben (participant); answer oscarpv | Per-band draws and K_temp=128 vs K_pr=256 acceptable (equal weights, repeats ok). |
| 759538 | 24 h inference limit scope, smoothing of fitted parameters | 2026-11-16 | mainguyenanhvu; answer oscarpv | 24 h covers inference only; parameter smoothing allowed; precomputed files = weights. |
| 759521 | Fine-tuning weights pretrained on non-climate data | 2026-11-16 | mainguyenanhvu; answer oscarpv | ImageNet-type backbones fine; weather-containing foundation models not; licence must allow MIT/Apache. |
| 759444 | Clarification: using leaderboard feedback | 2026-11-15 | oscarpv (organizer) | No systematic LB tuning; 1 submission/day from now. |
| 757704 | Per-index choice of daily-field generator | 2026-11-10 | amiben; answers oscarpv | Per-index generator = forbidden; field-level mix fine; per-cell template years fine. |
| 757634 | Sampling weather from training-scenario runs for first years after 2015 | 2026-11-10 | sunny114514; answers oscarpv | Same-year SSP weather fraction allowed; GMST-proximity sampling is one valid emulator. |
| 756766 | Is the final ranking computed on the same test data as the LB? | 2026-11-07 | b05204047elias; answer oscarpv | Yes, same data, no hidden split. |
| 752230 | Use of training data during inference | 2026-10-24 | dododo99; answer oscarpv | Allowed. |
| 751312 | Synthetic training data and physics models | 2026-10-21 | pierrelouispll; answers oscarpv | Synthetic only from ClimX; NeuralGCM banned; physical constants/ERF formulas ok. |
| 750174 | Training seeds as "same emulator"; bootstrapped residuals | 2026-10-17 | andriamaro; answer oscarpv | Seed instances = same emulator; residual perturbation of daily fields ok. |
| 749891 | ClimX full resolution data set on Kaggle | 2026-10-16 | dtdoww (participant) | Announces a 170 GB Kaggle mirror dataset of the full-res data. |
| 748292 | Are averaging, temporal smoothing, bias correction of index maps allowed? | 2026-10-11 | amiben; answers oscarpv | The key ruling thread (see section 3); 9 comments. |
| 746358 | ClimX Update: EUR 3,300 prizes, extended deadline, journal | 2026-10-06 | oscarpv (pinned) | Prizes 1800/1000/500, deadline Dec 15, evaluation unchanged. |
| 739774 | Evaluation code | 2026-09-06 | ambrosm (participant); answer oscarpv | Metric published (rnNSE.py), mask index-specific. |

No topic gives a measured score with a submission id, mentions the official-vs-own index implementation beyond 748292, ocean cells, 364-day years or units. No topic mentions KAIST CILAB.

## 5. Findings about data / metric / indices / leaderboard split

- Leaderboard (12-04, 343 teams): max 0.12458, rank 2 0.11072, median 0.083, 75th pct 0.1017, 98 negative. Counts per 0.001 bin: 0.100:17, 0.101:30, 0.102:12, 0.103:16, 0.104:5, 0.105:16, 0.106:12, 0.107:7, 0.108:3, 0.109:0, 0.110:2 [seen: CSV].
- Top teams submit a lot: 62, 47, 91, 37, 39 submissions for ranks 2-9, while KAIST has 5 [seen]. Many last submissions at ~00:00-00:05 UTC, i.e. at the daily reset [seen].
- Public/private split: no statement found; the only test is SSP2-4.5 and one truth run, so public = private probably (same file) [inf]. The README says finalist submissions are re-evaluated.
- Calendar: files use noleap calendar; the final year has 364 days (2100, ends Dec 30); historical 2014 also 364; padding the final day was an error in one early run [seen: arsen123, honghanhhh].
- Index definitions per organizer code `src/indices_xclim.py`: temperature in K, pr to mm/day, TXx/TNn/Rx5day annual, percentiles per day-of-year, 5-day window, 1961-1990; GSL uses mid-date 1 July [seen: honghanhhh numpy re-implementation tested against xclim 0.59.1]. Pin xclim 0.59.1 (we do).
- Largest remaining per-index weakness in a lite-proxy analysis: precipitation indices (Rx5day, CDD, CWD, R95p, R10mm, SDII) around -0.05 to -0.08 while temperature indices 0.2-0.5, WSDI 0.53 [seen: arsen123 daily-delta validation]. Native 53-member daily-delta SSP3-7.0 gets 0.1445 (spatial sample).
- Lite coarsening harms even the truth: coarsen 2x + NN upsample gives -0.29, 3x -0.47 [seen: honghanhhh].
- Single-member emulators score far lower than ensembles: native mean 0.038 (1 member) vs 0.1445 (53 members + variance + rain shape) on SSP3-7.0 hold-out [seen: arsen123].
- Hardware: public full-res runs fit in Kaggle with ~67 GB disk via int16 repack and two latitude halves; full SSP3-7.0 truth indices cached at ~290 MB [seen].

## 6. Could not access

- Kaggle discussions are now read (the earlier version of this file skipped them; the user's CLAUDE.md line 48 allows reading, no posting/voting). The API returns topics and nested replies but no author field on replies; replies signed "Oscar" are attributed to organizer oscarpv by signature. Deleted or hidden topics, if any, are not visible.
- GitHub: `gh` not authenticated (used public REST API instead); GitHub Discussions need GraphQL auth, not read. The repo has 6 closed PR-type items only.
- Per-notebook public scores are not exposed by `kaggle kernels list`; scores come from authors' own text. No notebook outputs were stored in the pulled sources.
- No per-index hold-out table for arsen123's recipe (written at run time to a file not in the source zip).
- Did not run or score any notebook; no competition data downloaded. A 12 KB public leaderboard CSV and the embedded source zip of arsen123's notebook (small, extracted to the scratchpad, read only) were the only files saved.
- Project-venv Kaggle CLI fails (`No module named six`); system Python 3.13 used.
- Pulled sources: `C:/Users/kasar/AppData/Local/Temp/claude/s/501640054996/scratchpad/kernels/<slug>/`; forum dump: `.../scratchpad/topics2.txt`; arsen123 source: `.../scratchpad/arsen_src/`.
