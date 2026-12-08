# ClimX community update, 2026-12-08 (read-only; collected Tue 2026-12-08 ~11:40 IST)

Sources: public leaderboard CSV (2026-12-08T06:07 UTC, 374 teams) vs the 12-07 snapshot (365); `kaggle kernels list` (dateRun, dateCreated, voteCount, search "climx"); `kaggle competitions topics list/show` (17 topics); GitHub REST for IPL-UV/ClimX; one web search on KAIST CILAB. Nothing was run, nothing downloaded except the 13 KB leaderboard CSV. [seen] = read, [inf] = inference.
Scratch: `C:/Users/kasar/AppData/Local/Temp/claude/s/501640054996/scratchpad/peer1208/`.

## Bottom line
Nothing new that explains the top. No new public notebook, no new forum topic, no organizer reply, no GitHub commit since 12-07. The only changes are small leaderboard moves.

## 1. Leaderboard (12-08 06:07 UTC)
- Top 9 unchanged in score: KAIST CILAB 0.12458 (5 subs, last 10-02), Julien Lafrance 0.11072 (62 subs, last 12-04), mkai1981 0.11036 (submitted again 12-08 00:18 UTC, no gain), adversarial looper 0.10891 (last 12-05), SMBU 0.10834 (+0.00007, 26 subs, 12-08 05:51), Emre Cirak 0.10809, mar 0.10797, alexdum 0.10762 (re-submitted 12-07 14:37, unchanged), Kudo 0.10761 [seen].
- Rises: ElliotXie 0.10699 -> 0.10752 (5 subs, now rank 10), Elias T.-H. Shieh 0.10732 -> 0.10752 (22 subs), gilles colling 0.10716 -> 0.10734, Hanh Tran 0.10621 -> 0.10683, AG 0.10319 -> 0.10532 (rank 67 -> 37, 15 subs), COD GIW 0.10283 -> 0.10512 (rank 72 -> 41, 3 subs), Baran Akyildiz 0.09302 -> 0.10213 (2 subs), Behzad Ansarinejad 0.09459 -> 0.10044, ClimNexus -0.4926 -> 0.0984 (4 subs), macleonjinkan 0.10017 -> 0.10216 [seen].
- New teams: MXlop 0.10239 with ONE submission, elo10000 0.10015 with one (same as arsen123's public 0.10015) [seen]. 9 new teams since 12-07.
- Distribution: 138 teams >= 0.100 (132 on 12-07), median 0.0897 (0.0882), 106 negative [seen]. Teams jump from the 0.08 or negative range to 0.100-0.102 in 1-4 submissions, i.e. the public recipe family (arsen123-like) is being copied; the shelf 0.100-0.108 is crowded, the top 9 are not moving [inf].
- Nobody new in the top 9 for 5 days; the top 4 have not improved since 12-04 or before. mkai1981 (50+ subs) and Julien (62) have plateaued at 0.1104/0.1107 [inf].

## 2. Notebooks
- `kernels list --competition climx-main-track` sorted by dateRun, dateCreated, voteCount, and free text "climx": the same 18 kernels as 12-07. Latest runs: attentionjp 12-01, arsen123 11-25, farhanagilalmunzid 11-24 (notebookfcca98bc61, 0 votes, untitled; not pulled; it is not a score claim). No notebook is new or updated since 12-05, so none was pulled again [seen].
- Therefore questions (1) GWL/GMST path, (2) LB-fitted constants, (3) calendar/saturation tricks, are unchanged from `docs/COMMUNITY_1207.md` section 3a (arsen123: linear two-timescale ERF driver tau 5/200 y, `t_shrink=.9`, `extra=.5`, `center=.5`, `qstrength=.8`, `same_w=.6*exp(-i/1.5)`; his constants were chosen on LOSO folds, not the LB, per his text) [seen earlier].
- Public GitHub repos found by search (participants, low scores, not KAIST): th2109252-coder/kaggle-climx (NN on the lite grid, public LB -0.65583), masahiro053/ClimX-Extreme-aware-climate-model-emulation, Haseebi-khan/ClimX-Extreme-Aware-Climate-Model, Agnuxo1/climx-distributional-emulator. Not read; their approaches are not top-tier [inf, from titles only].

## 3. Forum / organizer
- Same 17 topics. Newest still 765349 (Elias T.-H. Shieh, 12-06: is a ~4% same-year share allowed in 2018, and does the reproducibility check fall back to a second selected submission). 1 comment, NO organizer answer as of 12-08 [seen]. Pinned 764979 (12-04): top 6 must submit a private GitHub repo by Dec 15 (grace Dec 22) [seen earlier].
- No new statement on leaderboard use, post-processing, external data, or finalist verification beyond 12-04 [seen].
- GitHub IPL-UV/ClimX: 0 commits since 12-05, pushed_at still 2026-11-04T16:43:48Z, open issues 0 [seen].

## 4. KAIST CILAB
- Team member user name on the leaderboard CSV: `minjeong91232` (first user in team field). 5 submissions, best 0.12458 made 10-02 and never improved. Web search finds no write-up, repo, or forum post [seen]. A score on 10-02, before the 10-15 README tightening and 10-11 clarifications, means the recipe predates the plateau recipe; a 0.0138 gap over the 2nd team could be a different generator or an index-level step later banned [inf, unverified]. Reproducibility check (top 6 repo, Dec 15) will decide whether it stays.

## 5. What we could test (carried over, nothing new from this round)
1. Same-year share beyond 2016 with decay (arsen `.6*exp(-i/1.5)`; Elias asks 2018 ~4%). Wait for the organizer answer before using 2018.
2. Distance-weighted repeats of analogs (`exp(-|dG|/1.5)`) vs flat top-K.
3. SO2 regressor (`extra`) and `pr_extra`, and key the pool to the forced GMST.
4. Quantile-delta mapping for pr (levels .3-.995, strength 0.8).
5. Centring of the finite pool (`center`, `pr_center` 0.5).
6. Check pooled copy risk: single-submission teams at 0.100-0.102 show that the public arsen-type recipe is the floor; to beat 0.1075 the gain must come from elsewhere (the full-resolution, both-hold-out discipline we already use).

## 6. Not found
No evidence of LB-tuned offsets, saturated-cell tricks, or 364-day tricks beyond what is already logged. All score claims above come from the leaderboard CSV (verified); claims about method are unverified inference.
