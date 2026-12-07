# ClimX community update, 2026-12-07 (read-only; collected Mon 2026-12-07 09:20 IST)

Sources: public leaderboard CSV (2026-12-07T03:44 UTC, 365 teams) vs 12-04 snapshot (343 teams); Kaggle kernels list (dateRun) and forum API; arsen123 source zip (`v3/emu.py`, `v3/gm.py`, `candidate9.json`, `final9.py`, `validate6.py`, `demo_workflow9.py`) and the kickstart/attentionjp notebooks re-read. Nothing was run. [seen] = read in a source, [inf] = my inference.
Scratch files: `C:/Users/kasar/AppData/Local/Temp/claude/s/501640054996/scratchpad/lb1207/`, `.../topics_all1207.txt`, `.../arsen_src/`.

## 1. Leaderboard

Top 30 (12-07):

| Rank | Team | Score | Subs | Last submission (UTC) | Rank 12-04 / score 12-04 |
|---|---|---|---|---|---|
| 1 | KAIST CILAB | 0.12458 | 5 | 2026-10-02 00:52:50 | 1 / 0.12458 |
| 2 | Julien Lafrance | 0.11072 | 62 | 2026-12-04 00:02:27 | 2 / 0.11072 |
| 3 | mkai1981 | 0.11036 | 50 | 2026-12-07 00:01:36 | 3 / 0.11036 |
| 4 | adversarial looper | 0.10891 | 92 | 2026-12-05 00:08:06 | 4 / 0.10891 |
| 5 | SMBU | 0.10827 | 25 | 2026-12-07 02:52:57 | 5 / 0.10825 |
| 6 | Emre Cirak | 0.10809 | 37 | 2026-11-18 06:15:02 | 6 / 0.10809 |
| 7 | mar | 0.10797 | 17 | 2026-11-28 19:11:32 | 7 / 0.10797 |
| 8 | alexdum | 0.10762 | 14 | 2026-12-05 08:15:52 | 8 / 0.10762 |
| 9 | Kudo | 0.10761 | 39 | 2026-11-27 09:13:28 | 9 / 0.10761 |
| 10 | U Magha | 0.10741 | 41 | 2026-12-04 00:05:27 | 10 / 0.10741 |
| 11 | Seong-Min Park | 0.10741 | 8 | 2026-12-04 07:16:00 | 11 / 0.10741 |
| 12 | Andri Amaro | 0.10737 | 30 | 2026-12-03 00:02:49 | 12 / 0.10737 |
| 13 | Elias T.-H. Shieh | 0.10732 | 21 | 2026-12-06 13:44:28 | 17 / 0.10666 |
| 14 | gilles colling | 0.10716 | 13 | 2026-12-06 18:33:52 | 13 / 0.10701 |
| 15 | ElliotXie | 0.10699 | 4 | 2026-12-06 17:17:35 | 37 / 0.10514 |
| 16 | Salty Taro | 0.10699 | 32 | 2026-11-29 17:54:30 | 14 / 0.10699 |
| 17 | James Holland | 0.10695 | 40 | 2026-11-20 07:30:37 | 15 / 0.10695 |
| 18 | Stefano Blando | 0.10686 | 13 | 2026-12-07 00:57:39 | 24 / 0.10605 |
| 19 | Szymon Kłapiński | 0.10673 | 19 | 2026-12-06 08:07:35 | 26 / 0.10589 |
| 20 | Karmanya Iyer | 0.10667 | 20 | 2026-12-07 00:28:30 | 16 / 0.10667 |
| 21 | MasatoAI | 0.10663 | 46 | 2026-11-22 01:47:40 | 18 / 0.10663 |
| 22 | WBF_USA_NYC | 0.10659 | 4 | 2026-12-04 00:01:12 | 19 / 0.10659 |
| 23 | IONode Online | 0.10634 | 18 | 2026-12-05 00:05:28 | 20 / 0.10634 |
| 24 | Antonio Gonzalez Fernandez | 0.10626 | 32 | 2026-11-19 05:39:44 | 21 / 0.10626 |
| 25 | Hasan Cömert | 0.10626 | 28 | 2026-11-22 15:13:19 | 22 / 0.10626 |
| 26 | Hanh Tran | 0.10621 | 31 | 2026-11-27 07:19:25 | 23 / 0.10621 |
| 27 | JImmit | 0.10615 | 25 | 2026-12-06 19:08:45 | 30 / 0.10555 |
| 28 | Luke Finigan | 0.10614 | 17 | 2026-12-05 05:44:54 | 28 / 0.10571 |
| 29 | Ethan Xie (Ethan) | 0.10606 | 2 | 2026-12-06 02:53:22 | new |
| 30 | Viet-Tien | 0.10604 | 3 | 2026-11-16 00:26:57 | 25 / 0.10604 |

Movement since 12-04 [seen]:
- Rank 1 KAIST CILAB 0.12458 unchanged (5 subs, last 10-02). Rank 2 Julien Lafrance 0.11072 unchanged (62 subs). Rank 3 mkai1981 0.11036 (50 subs; was already there, submitted again 12-07 00:01 without improving). Rank 4 0.10891, rank 5 SMBU 0.10827 (+0.00002).
- The 0.105-0.108 group gained steady small increments: ElliotXie 0.10514 -> 0.10699 (4 subs, rank 37 -> 15), Elias T.-H. Shieh 0.10666 -> 0.10732 (13th), Stefano Blando 0.10605 -> 0.10686 (24 -> 18), Szymon Klapinski 0.10589 -> 0.10673, Doctor Bic 0.10036 -> 0.10386 (rank 116 -> 54 with 4 subs), Milad Mohammadi 0.09938 -> 0.10233, Ethan Parker 0.01564 -> 0.10193 (4 subs; now rank 84, just above us). We (Ayush Kasare) -0.49641 -> 0.10185, rank 89 of 365.
- New entrants (22): Ethan Xie 0.10606 on 2 subs (rank 29); Jacky Billy 0.10387, Boysband 0.10386 and Chroniques Enchantees 0.10384, each with ONE submission, within 0.00003 of each other [inf: the same recipe or notebook, shared outside Kaggle's public notebook list]. Three teams sit at 0.10017 (macleonjinkan 4 subs, jump from -0.565; this equals arsen123's public 0.10015/0.10017, so probably his recipe) [inf].
- Several teams are at 0.103-0.106 with only 2-4 submissions (Ethan Xie, Viet-Tien 3 subs 0.10604, victor 2 subs 0.10504, Jacob Metoyer 3, TharunKandukuri 3, Rene-Marcel Lehner 3), so the plateau is reached by a recipe, not by LB grinding [inf].
- Authors of the old public notebooks moved up to the plateau: Hanh Tran (0.03368 notebook) now 0.10621 after 31 subs; maverick_ss_26 (0.0285 notebook) 0.10356 after 48; arsen123 0.10017 (8 subs, last 11-25); noxeyy (pierrelouispll, physics/ERF forum questions) 0.10569; sunny114514 (same-year/GMST-proximity thread) 0.10502 (38 subs); Andri Amaro (andriamaro, K=128/256 resampling) 0.10737 (rank 12, 30 subs); Elias T.-H. Shieh (b05204047elias) rank 13; Stefano Blando rank 18 and also UQ-track rank 1.
- Distribution: 163 teams >= 0.095 (149 on 12-04), 132 teams >= 0.100, median 0.0882, 104 negative, 75th pct 0.1018. 88 teams are above our 0.10185; the gap to rank 2 is 0.0089 and to rank 1 0.0227.

Histogram (0.001 bins; bins not listed are empty up to 0.130):

| bin start | 12-07 | 12-04 |
|---|---|---|
| 0.095 | 7 | 7 |
| 0.096 | 3 | 3 |
| 0.097 | 4 | 2 |
| 0.098 | 6 | 5 |
| 0.099 | 11 | 11 |
| 0.100 | 17 | 17 |
| 0.101 | 33 | 30 |
| 0.102 | 12 | 12 |
| 0.103 | 21 | 16 |
| 0.104 | 7 | 5 |
| 0.105 | 12 | 16 |
| 0.106 | 16 | 12 |
| 0.107 | 8 | 7 |
| 0.108 | 3 | 3 |
| 0.110 | 2 | 2 |
| 0.124 | 1 | 1 |

Reading [inf]: ranks 6-30 are packed into 0.1060-0.1081 (25 teams in 0.0021), a very flat shelf; the step from 0.1019 (us) to 0.1060 is ~0.004, from 0.1060 to 0.1107 another 0.005, then 0.0138 to KAIST.

## 2. New public items since 12-04

- Kernels (competition filter and free-text searches `climx`, `NorESM2-MM`, sorted by dateRun/dateCreated/votes): NONE new. Most recent run dates: attentionjp 12-01, arsen123 11-25 (unchanged since the 12-05 read). Datasets: no new ClimX dataset.
- Forum: one new topic, **765349 "Two quick clarifications on 2018 same-year templates and top-6 fallback check"** (Elias T.-H. Shieh, 2026-12-06 01:48 UTC, plus a "seconding" reply 02:08). No organizer answer yet. Content: whether a small training-validated same-year template share (~4%) is allowed in **2018** (the 757634 ruling named 2015-2017), and whether the check falls back to a team's second selected submission if the first fails reproducibility. [seen] Implication [inf]: a rank-13 team (0.10732) already uses a validated same-year share that still is ~4% in 2018; arsen's decay 0.6*exp(-i/1.5) gives 8% in 2018 and 4% in 2019 (the 12-05 COMMUNITY.md said 13% in 2018, which was wrong).
- All 17 existing topics re-read: no other new messages (latest earlier message 2026-12-04 18:49).
- UQ track (climx-uq-track, 16 teams, metric differs): top 0.54323 (Stefano Blando, 12-06), 0.5431 azmicozgen, 0.5425 Rene-Marcel Lehner, ... baselines 0.209 / 0. One topic (756157 UQ metric), one public notebook (avikdas567 quantile UQ, 10-18). No method details, nothing that transfers.

## 3. Deep read of notebooks with a score claim above 0.100

Only arsen123's notebook has a verified score (0.10015, sub 58810072, = frozen v7). The Rishabh kickstart ">0.105+" has no submission id (Rishabh's own LB entry: 0.03368, 1 sub) and is maverick's 0.03 engine, see 3b. No new notebook exists.

### 3a. arsen123 (v7 = scored 0.10015; candidate9 = monthly rain quantiles, not scored publicly, LOSO gain only +0.00002 to +0.0001)

Run config (`final6.py` for v7, `final9.py` for v9) [seen]: `K=160,gmodel='erf',pat_g='forc1',select='hybrid',same_w=lambda i:.6*np.exp(-i/1.5),qdm=('pr',),Gt_override=Gt`; v7 adds `center=.5,qlinear=True,t_shrink=.9,extra=.5,extra_kind='so2',pr_center=.5,pr_extra=.3,fix_ex_center=True,qstrength=.8,w_tau=1.5`; v9 adds `quant_month=True,qsmooth=True`.

Ingredient list, with exact numbers, and how it differs from our recipe (K=128, GWL-chosen, monthly mean shift x0.9 + spread scaling, 364-day 2100, shared 2015-16 warm start, nonlinear driver):

1. **Driver (the GMST the templates and shifts are keyed to)** (`gm.py`). Forcing-GMST = sum of a GHG part and an SO2 part of a 2-box-like linear model: ERF per year `F_co2=5.35*log(co2/co2[0])`, `F_ch4=0.036*(sqrt(ch4)-sqrt(ch4[0]))`, `F_n2o=0.12*(...)`, `F_cfc=0.00025*(cfc11-..)+0.00032*(cfc12-..)`, SO2 = global-mean area-weighted lite SO2 / 1e9 (BC/OM columns exist but are NOT used: `cols=(0,1)`). Each series passed through `conv(x,tau)`: `acc=a*acc+(1-a)*x[i]` with `a=exp(-1/tau)`, **tau = 5 and 200 years, acc starts at 0 in 1850** (not equilibrium init). Design = [ghg5, so2_5, ghg200, so2_200], ridge `alpha=1e-3` with intercept, fitted on hist 1850-2014 + training SSPs. Pre-1932 target GMST comes from the lite grid with a hand-set offset: `a = lite_gmst('hist_train_1850_1931') + 0.2707`. GMST used to key the pool = `ghg part + aerosol part` of that fit (`FC[k].sum(1)`), NOT the raw simulated GMST, so analogs and shifts use the model's forced component (internal variability of the template year is not in "gs"). Ours: nonlinear driver; theirs is linear in forcing with two timescales.
2. **Shared warm start**: `Gt = G['ssp245'] + shared_resid(train,1.)*np.exp(-np.arange(86)/3.)`; shared_resid = mean over training SSPs of (true annual GMST - ERF model), Gaussian-smoothed sigma=1 y. e-folding 3 y (hand-set, picked on LOSO). Ours: 2015-16 warm start; theirs decays smoothly over ~6 years.
3. **Same-year share (2015+)**: `same_w(i)=.6*np.exp(-i/1.5)` -> 60% (2015), 31% (2016), 16% (2017), 8% (2018), 4% (2019). Those members take the SAME calendar year of the training SSPs (`same=[...c[0]!='hist' and c[1]==yr]`), repeated `ceil(nsame/len(same))` times, with no GMST shift shortcut: they still get the forced shift from `dG = Gt[i]-gs`. Ours: shared 2015-16 only. (Elias's ~4% share is what arsen's decay gives in 2019; ours stops at 2016.)
4. **Template sampling**: pool = hist 1933-2014 (hist_from=1933) + every year of the 3 training SSPs (2015-2100); K=160 in total; non-same members = K-nsame nearest in forcing-GMST, then **integer counts proportional to `exp(-|dG|/1.5)` with largest-remainder rounding**, so nearer years repeat several times (`near=list(np.repeat(near,cnt))`, `w_tau=1.5` K). No pool restriction by scenario (an SSP585 year and a 1990 year with equal forcing GMST are interchangeable). Ours: K=128 chosen by GWL; need to check repeated/weighted counts. Seed 0, no randomness otherwise.
5. **Temperature shift (tas, tasmax, tasmin each its own regression)**: `x = mu + shift*t_shrink + (x-mu)*exp(bs*dG)` with `mu = a + b*gs` (per cell, per month, linearly interpolated mid-month to day, `month_to_day`), `shift = b*dG + EP*(EX[target]-EX[k])` (SO2 extra), `t_shrink=0.9`, `bs` = slope of log(monthly std) on forcing-GMST, `np.clip(bs,-0.2,0.2)`. Regression is on the forcing-GMST proxy over hist+training SSPs, with intercept. **Spread scaling is on deviations from the regression mean `mu` (not the template-year's own monthly mean)**, so the year's own anomaly vs model mean is kept as weather and (x-mu) is scaled; ours scales spread, check the reference point. No quantile mapping for temperature (`qdm=('pr',)` only); tail-asymmetric change of tas not modelled.
6. **SO2 'extra' regressor** (`fit_extra`, kind 'so2'): `e = conv(erf(f)[:,1], 2.)` (tau 2 y), orthogonalised to forcing-GMST (`B=lstsq([1,gg], ex)`), per cell/month slope on tas/tasmax/tasmin, applied with weight `extra=0.5` (hand-set, LOSO-picked) as an aerosol-specific regional shift. Ours: none. It is the only handle on spatial aerosol-dependent warming (SSP2-4.5 has aerosol drop between SSP1-2.6 and 3-7.0).
7. **Centring (`center=0.5`)**: with K finite analogs, the mean monthly mean of the picked templates deviates from `a+b*mean(gs)`; they subtract `0.5*(avg - model_avg)` (month_to_day, per cell) from all daily fields, ex-aerosol-corrected (`fix_ex_center`). Equivalent to removing half of the finite-pool bias (this is the per-cell bias idea applied at daily-field level; allowed). Ours: shift x0.9, no explicit pool-residual correction [check].
8. **Precipitation** = quantile-delta mapping of daily values, multiplicative: season blocks JFM/AMJ/JAS/OND (v7) or 12 monthly +-30 d windows with periodic interpolation of the daily mapping (v9). Levels `[.3,.5,.7,.8,.9,.95,.98,.995]`; per cell/block regression of quantiles on forcing-GMST, **linear (not log) in forcing**: `qs=a+b*gs; qt=a+b*(gs+strength*(gt-gs))`, **`qstrength=0.8`**; ratio `r=(qt.clamp(min=0)+PR_EPS)/(qs+PR_EPS)`, `PR_EPS=0.1` mm/day, knots made monotone by `torch.cummax`, `interp_knots` linear in value, constant ratio beyond ends. Zero days stay zero (x*ratio) -> wet-day frequency/CDD/CWD of the template year are NOT changed; only intensities. Plus `pr_extra=0.3` SO2 term and `pr_center=0.5` (subtract half the finite-pool mean quantile error). Earlier versions: `f=exp(shift*pr_shrink).clamp(0.5,2)` per-month ratio from the log-mean regression. Our precipitation: [verify, team's is monthly mean shift]; the QDM adds intensity-dependent tails (levels 0.95-0.995).
9. **2100 and 2015**: `n = 364 if year==2100` (365 days otherwise, 4 preceding days of the template year used for the Rx5day boundary: `Pool.get(... prev=4)` and `x[:4]*(y[-4:]/xp[-4:]).clamp(0,10)`). Pool year beyond data end pads the last day (hist 2014 has 364 days). Same 364 trick as ours.
10. **Clipping / consistency**: `tx=torch.maximum(tasmax,tas); tn=torch.minimum(tasmin,tas)`, nothing else. No explicit clipping at 0/5/20/25 C, no special handling of saturated cells, no per-index/per-variable switches; ocean cells run by the same emulator.
11. **Storage**: temperatures held as int16 centi-Kelvin in the compact pool (`x*0.01+273.15`), pr float; threshold percentiles (tx90, tn10, pr95, doy windows) from the native hist 1961-1990 with own `gidx.pct_doy`, validated against xclim (`check_gidx.py`).
12. **Selection of the hand-set constants** (0.9, 0.5, 0.3, 0.8, 1.5, 0.6, 1.5, 3): chosen on the three LOSO folds (SSP1-2.6 0.036, SSP3-7.0 0.180, SSP5-8.5 0.217; mean 0.144) not on the LB; the public 0.1002 is 0.044 below the LOSO mean (SSP2-4.5 is nearer SSP1-2.6 behaviour) [seen]. The notebook itself states repeated selection on three scenarios is a limitation. The only ingredient with clearly measured size is the monthly pr mapping: +0.00002..+0.0001.
13. Lite-grid coarse model (`demo_workflow9.py`, 4 members, CO2-log only, `np.exp(np.clip(delta,-.7,.7))` pr factor, K from nearest 16) is a teaching demo, not the scored one.

Our 0.10185 already exceeds this recipe's public score (0.10015). Several of its parts that we may not have: items 3 (same-year decay beyond 2016), 6 (SO2 term), 7 (centring), 8 (QDM precipitation), 4 (distance-weighted repeats).

### 3b. Rishabh "Gold SOTA" kickstart (claims ">0.105+", no id) [seen]
Maverick/PIT engine: 48 members (`MEMBERS=48`), `TEMPLATE_SIGMA=0.45` (Config default 0.5): per target year, template weights `exp(-0.5*((g_pool-g_tgt)/sigma)**2)`, drawn WITHOUT replacement; if `n_eff<2M` widen to the 2M nearest; pool = every year of hist (from 1850) + all training SSPs; GMT from ridge (GHG ridge 1.0, aerosol ridge 30, 2 aerosol PCs) with tau_fast/slow grid-searched (fast 1-8 y, slow 20-400 y, defaults 4/100); quantile regression of 25-29 tail-dense daily quantiles per cell/variable on the predictors, template day -> probability coordinate -> new quantile function; `tasmax=max(tasmax,tas)`, `tasmin=min(tasmin,tas)`. The family scored 0.028-0.037 on the LB in every verified instance; kickstart has no evidence. Not informative beyond the Gaussian-weighted sampling and the without-replacement draw.

### 3c. attentionjp (myo, rank 203, 0.06061) and "anything"/"rank-1" notebooks
attentionjp: CV-only baseline (numba engine, 3-fold CV, RIDGE_ALPHA 10, aerosol alpha 60, EMA taus (5,30), pr factor clip `log(0.2)..log(5.0)`, `pr_smooth=5`, spread dilation by 5.0 per cell), no public score above 0.100. "anything" and "rank-1" are index-map blends (RULES violation) and are not read for method.

## 4. Forum / organizer hints about what scores high

- There is no statement of an upper bound, a noise floor, or of what top teams use. No topic mentions KAIST CILAB. No organizer comment on the 0.105+ plateau.
- Organizer rulings relevant to the plateau recipe [seen, previously tabulated in `docs/COMMUNITY.md` section 3]: same-year weather for early years (757634), GMST-proximity sampling is a valid emulator, repeats allowed (748292), per-band template draws and different K for temperature and precipitation allowed if every realization enters once with equal weight (764116, 757704), training weather at inference (752230), parameter smoothing across neighbouring cells during fitting allowed (759538), unweighted mean only (748292, 12-04).
- Method hints from the people who ask (all on or near the plateau): (a) Andri Amaro (0.10737, rank 12) in 764116: resampling emulator, PIT/quantile mapping of historical-year sequences, K_temp=128, K_pr=256, per-latitude-band draws from a forcing-dependent sampling law, same unweighted mean [seen]; (b) Elias T.-H. Shieh (0.10732, rank 13) in 765349: validation-selected same-year share ~4% in 2018 [seen]; (c) sunny114514 (0.10502): GMST-proximity weighted draws of whole years from training runs [seen].
- 765349 asks which of a team's two selected submissions is checked; unanswered as of 12-07 09:20.

## 5. Organizer GitHub (IPL-UV/ClimX)

Public REST API, `since=2026-12-01`: **0 commits**. Latest 5 commits: 142de09 (2026-11-04, UQ track evaluation file), c1b2eab (10-25), 21e6502 (10-15), 11fe7f1, ba8a5a2. `pushed_at` 2026-11-04T16:43Z, `open_issues_count` 0. No README change since the 12-05 read.

## 6. Ideas the team has not tried (my inference; rule-compliant: everything acts on daily fields, one mean over equally weighted realizations)

Ranked by how often strong entries use them (evidence in parentheses).

1. **Same-year training-SSP templates for 2015-2018/19 with a decaying share** (arsen `.6*exp(-i/1.5)`; forum 757634; Elias asks about ~4% in 2018; sunny114514 thread). Our warm start covers only 2015-16. Cheap to test on the three LOSO folds (the SSPs branch from one state), highest confidence as every plateau team discusses it. Ask/watch the organizer reply on 2018.
2. **Distance-weighted repeated analogs instead of a flat top-K** (arsen: counts proportional to `exp(-|dG|/1.5 K)`, largest-remainder; kickstart: Gaussian sigma 0.45-0.5 K; Andri Amaro: forcing-dependent sampling law). Reduces the bias from the far analogs at the end of the century, where the pool is sparse.
3. **Key the pool and the shift to the forced (modelled) GMST, not raw GMST** (arsen `FC[k].sum(1)`, the GHG+SO2 part of a two-timescale 5/200 y ERF model), plus a SO2 (aerosol) regressor on regional temperature (`extra=0.5`, tau 2 y) and on pr quantiles (`pr_extra=0.3`). Fits the SSP2-4.5 mid-range aerosol path better than a single-GMST pattern.
4. **Quantile-delta mapping of precipitation instead of monthly mean ratio**: 8 levels `[.3..995]`, linear in forcing, strength 0.8, eps 0.1 mm/day, zero days preserved, season or monthly (+-30 d) windows; tas has no QDM in their best config (mean+spread only), so only pr. The precipitation indices (Rx5day, CDD, CWD, R95p, R10mm, SDII) are the weakest ones in every public analysis.
5. **Centring of the finite analog pool at daily-field level** (`center=0.5`, `pr_center=0.5`): subtract half of (mean of the picked template months - regression value at the mean forcing GMST). Targets the per-cell bias that costs more than a missing trend.
6. **Per-latitude-band or per-cell independent template draws with K_temp != K_pr** (Andri Amaro, rank 12, organizer confirmed 12-04): more distinct realizations for the same compute, K_pr=256 vs K_tas=128; each realization still enters every cell once.
7. **Shorter smooth warm start**: `shared_resid*exp(-i/3)` on the driver instead of fixed 2015-16.
8. **Parameter smoothing across neighbouring cells during fitting** (organizer-allowed; attentionjp `sp_t/sp_p` option exists in `fit_patterns`, not selected in the final) to reduce noise in per-cell monthly slopes `b` and `bs`.
9. **Log-spread slope clip +-0.2 per K and `t_shrink=0.9`** are LOSO-chosen, not LB-chosen; we use 0.9 already, check that the spread slope is clipped the same way.
10. **Long-memory GMST model fitted from 1850** (lite coarse hist 1850-1931 + 0.2707 K offset): more forcing contrast to anchor the 200 y response; we use the nonlinear driver already, so only test if our driver uses pre-1932 data.

Not recommended: index-map blends (rule violation), per-index generator choice, clipping near 0/5/20/25 C (none found in any source).

## 7. Caveats
- The public notebook list contains no recipe for 0.104-0.111; teams there use private code. The clusters (0.1038 x3 single-submission teams) are the only observable hint that a recipe has been shared outside Kaggle's public list [inf].
- arsen's LOSO to LB gap is 0.044; our numbers are not comparable without our own LOSO.
