# Differentiation and risk-taking when trailing in a Kaggle-style contest

Method note: web search returned abstracts and index pages only. Full texts of the papers were not read, and fetches of Medium pages returned HTTP 403. Everything below is marked by what was actually seen. Items from the assignment brief that I could not source are in the Gaps sections, not asserted.

## 1. Contest theory: when should a trailing competitor add variance, and how much?

### Takeaway
Theory says a trailing contestant in a top-heavy contest should choose a riskier, less correlated performance distribution. The direction is solid. The optimal amount is not given by any source I could access, and the sources warn that the same incentive also lowers the mean (expected performance) when it is overdone.

### Cited Findings
- Gaba, Tsetlin and Winkler (2004), "Modifying Variability and Correlations in Winner-Take-All Contests", Operations Research 52(3). In a multinormal model, a riskier performance distribution is preferred when fewer than half of contestants win, and a less risky one when more than half win. Riskier choice is the dominant best response when the share of winners is low. Winning probability changes substantially with variability and correlation. (Abstract only.) — [IDEAS](https://ideas.repec.org/a/inm/oropre/v52y2004i3p384-395.html); [Duke record](https://scholars.duke.edu/publication/806467)
- Hvide (2002), "Tournament Rewards and Risk Taking", Journal of Labor Economics 20(4). Where agents can choose the spread of output as well as its mean, a top-ranked-wins prize leads to an equilibrium of low mean and high spread. The paper proposes giving the top prize to the most "moderate" output to sustain low risk and high effort. A secondary summary says the favorite prefers low risk and the underdog the opposite. (Abstract and secondary summaries; the underdog statement is from a search-engine summary, not the paper text.) — [Econbiz record](https://econbiz.de/Record/tournament-rewards-and-risk-taking-hvide-hans/10005725584); [JOLE](https://www.journals.uchicago.edu/doi/10.1086/342041)
- Seel and Strack (2013), "Gambling in Contests", Journal of Economic Theory 148(5). In an n-player winner-take-all contest where players choose when to stop a privately observed Brownian motion, equilibrium involves gambling. Highest expected losses occur at an intermediate negative drift. An experimental follow-up (Embrey, Seel, Reiss, 2024) reports risk-taking in all treatments. I did not confirm a specific "trailing player" result from this paper. — [EconPapers](https://econpapers.repec.org/RePEc:eee:jetheo:v:148:y:2013:i:5:p:2033-2048)
- Lichtendahl and Winkler (2007), "Probability Elicitation, Scoring Rules, and Competition Among Forecasters", Management Science 53(11):1745-1755. Forecasters who care about relative performance tend to report more extreme probabilities than they believe. A decision maker who adjusts for this can still be well calibrated. Joint scoring rules are proposed to restore truthful reporting. (Abstract-level.) — [INFORMS](https://pubsonline.informs.org/doi/abs/10.1287/mnsc.1070.0729); [IDEAS](https://ideas.repec.org/a/inm/ormnsc/v53y2007i11p1745-1755.html)
- Lichtendahl, Grushka-Cockayne and Pfeifer (2013), "The Wisdom of Competitive Crowds", Operations Research 61(6):1383-1398. Forecasters competing for a top prize exaggerate their private signal, shifting weight away from public information. In their model the average of strategic forecasts is more accurate than the truthful average. As private-signal correlation rises, the equilibrium moves from a pure to a mixed strategy. The result is model-specific. — [IDEAS](https://ideas.repec.org/a/inm/oropre/v61y2013i6p1383-1398.html); [INFORMS](https://pubsonline.informs.org/stoken/default+domain/EC-crowds/full/10.1287/opre.2013.1213)
- A 2021 arXiv paper (Witkowski et al.) states that winner-take-all forecasting contests can distort incentives toward big risks rather than truthful reports. — [arXiv 2101.01816](https://arxiv.org/pdf/2101.01816.pdf)
- Pfeifer, Grushka-Cockayne and Lichtendahl (2014), "The Promise of Prediction Contests", The American Statistician 68(4). Reported (via search summary, unverified in full text) to argue that exaggeration reduces "public knowledge bias". — [IDEAS](https://ideas.repec.org/a/taf/amstat/v68y2014i4p264-270.html)

### Inferences
- Top-1 only (share of winners tiny): Gaba et al. imply the dominant move is a riskier distribution. Top-k with k near half the field would flip the sign. A rank prize that pays top-6 or top-3 is still a "fewer than half win" setting, so variance is favoured, but less strongly than for top-1. This is my extrapolation from the abstract, not a stated result.
- The theory gives direction, not magnitude. A practical rule: add variance only up to the point where the expected-score cost is smaller than the gain in probability of crossing the target line. This is an inference, not sourced.
- Variance without edge is just a lower mean. The models assume the contestant can raise spread cheaply (Hvide, Gaba). In a Kaggle setting the "spread" must come from a real alternative hypothesis, not noise injection.
- Rational vs mistake: rational when the gap to the target line is larger than the plausible noise of your own incremental improvements. A mistake when the gamble has a negative expected value with no matching upside (for example overfitting a public board that already counts as final).

### Gaps
- M4/M5 forecasting competition results and Good Judgment tournament results on the payoff of contrarian forecasters: not found in the searches done (M4/M5 not searched deeply). The brief's "optimal amount of extra variance" has no closed-form source I could read.
- Full texts of Gaba et al., Hvide, Lichtendahl papers were not read. Lazear and Rosen (1981) was not searched.

## 2. Correlated competitors: payoff of being different when the field uses the same recipe

### Takeaway
Gaba et al. frame the payoff through correlation with rivals as well as variance: lowering correlation with the field helps when few contestants win. Forecasting literature shows that herded, highly overlapping information leaves little extra to gain by aggregation, while independent information adds the most.

### Cited Findings
- Gaba et al. study modifying correlation with other contestants' performance, not only variance, and report that winning probability can change substantially. — [IDEAS](https://ideas.repec.org/a/inm/oropre/v52y2004i3p384-395.html)
- Lichtendahl et al. (2013): under competition for the top prize, forecasters put less weight on public information and more on private information. — [IDEAS](https://ideas.repec.org/a/inm/oropre/v61y2013i6p1383-1398.html)
- Good Judgment Project literature: extremizing generally improves average aggregates, but teams of superforecasters need little or none because their forecasts already carry most of the information. How much to extremize depends on information diversity of the pool. — [arXiv 1501.06943](https://arxiv.org/pdf/1501.06943); [AI Impacts summary](https://aiimpacts.org/evidence-on-good-forecasting-practices-from-the-good-judgment-project/)
- Powell, Satopaa, MacKay, Tetlock (Decision, 2024), skew-adjusted extremized mean, proposes to identify and learn from contrarian minorities in forecaster groups. (Secondary search summary.) — [Wharton PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/Skew-Adjusted.pdf)
- A practitioner talk on high-scoring public notebooks (Japanese, secondary) says copying the top public notebook quickly reaches bronze or silver but going further is hard. — [Speaker Deck](https://speakerdeck.com/takaito/di-2hui-guan-dong-kagglerhui-how-are-you-handling-high-score-public-notebook)
- A Kaggle ISIC 2024 9th-place write-up reports sitting between 10th and 20th on the public board until a strong public notebook appeared, then blending it with the author's own features since both used the same CV. This shows how a public recipe collapses the field onto one point. — [Zenn write-up](https://zenn.dev/yuto_mo/articles/faef74147012df)

### Inferences
- If the plateau comes from one public recipe (or one assistant's default choices), the field's errors are highly correlated. Being right where the field is wrong has unusual value because the rank gain is large per unit of correct deviation, while being wrong where the field is wrong costs little relative rank only if the deviation is small. Reasoning, not a sourced measurement.
- A useful test of differentiation: the residual of your prediction against the plateau recipe should be explainable by a stated mechanism. A deviation that you cannot explain is noise.

### Gaps
- No source found that quantifies the effect of AI-assistant homogenization on Kaggle leaderboard correlation. One AWS Builder Center post (secondary) says open-weight Qwen models appear in nearly every recent winning text solution, which hints at convergence, but I did not verify it. — [AWS Builder Center](https://builder.aws.com/content/3GPG0ESURRFojzYvMfSMLuHTRhh/how-to-compete-on-kaggle-in-the-generative-ai-era)

## 3. Kaggle examples: non-consensus wins, and failures

### Takeaway
Documented cases exist of wins from distrusting the public board, building trusted CV, and exploiting data structure, but I could not retrieve the specific writeups for several cases named in the brief (ROGII). Public-board shake-ups can be very large in some competitions and small in others.

### Cited Findings
- LANL Earthquake Prediction: Philipp Singer's 1st-place writeup says the public LB gave bad feedback for the private LB and the hard part was finding a CV setup the team trusted. A LightGBM plus neural-net blend gave the best private score he reports (private MAE 2.259 for the blend). (Search summary; page itself returned 403.) — [Medium](https://medium.com/@ph_singer/1st-place-in-kaggle-lanl-earthquakeprediction-competition-15a1137c2457)
- Santander Customer Transaction Prediction: test set contained synthetic rows not scored; a kernel counting unique values per row identified them, and this produced "magic" features used by top teams. The exact count of fake rows was not confirmed. This is an exploit of dataset construction, which sits near the rules boundary (see section 5). — [Medium write-up](https://medium.com/pendulibrium/how-we-won-a-silver-medal-on-kaggle-b06cbe3dee8c) (secondary)
- Shake-up scale: a DataCamp lesson notes shake-up size differs a lot by competition and cites one case where the winner sat 1485th on the public board; the Kaggle Book calls trusting the public board "quite often misleading". A Jigsaw competitor reports a jump of nearly 1700 ranks after private scoring. — [DataCamp](https://campus.datacamp.com/courses/winning-a-kaggle-competition-in-python/kaggle-competitions-process?ex=8); [Kaggle Book ch.6](https://www.oreilly.com/library/view/the-kaggle-book/9781801817479/Text/Chapter_6.xhtml)
- Chris Deotte (NVIDIA) describes simulating the public/private split with CV folds to estimate shake-up risk. — [NVIDIA blog](https://developer.nvidia.com/blog/kaggle-grandmasters-unveil-winning-strategies-for-data-science-superpowers/)
- NeurIPS Open Polymer Prediction 2025: 1st place (James Day) used an ensemble including a ModernBERT text model on SMILES strings plus AutoGluon on chemistry features. This is a model-choice differentiation, reported via a reproduction blog. — [DEV Community](https://dev.to/nk_maker/trying-to-reproduce-the-1st-place-neurips-polymer-prediction-solution-scaled-down-experiment-5d72)
- Porto Seguro: an equal-weight rank blend of LightGBM and a neural net scored 0.28502 public / 0.29192 private (about 7th private) per Kaggle Workbook; Jahrer's winner differed in approach. — [Packt](https://subscription.packtpub.com/book/data/9781804611210/1/ch01lvl1sec04/examining-the-top-solution-ideas-from-michael-jahrer)
- ROGII (192nd-place retrospective): the author's final ensemble was 100th public and 192nd private; they note a last-day report of a whole-well-as-one-sample model with well-grouped CV about 5, i.e. a reframing of the unit of modelling. The 1st-place solution itself was not found. — [Zenn](https://zenn.dev/fusic/articles/240bd206835c53)
- Contrarian bets that failed: the brief asks for them; I found no clean documented case in these searches. The 192nd-place ROGII example (strong public rank, weaker private) is the closest, and the Kaggle Handbook warns against using the public board as an extra validation fold. — [Medium handbook](https://medium.com/global-maksimum-data-information-technologies/kaggle-handbook-tips-tricks-to-survive-a-kaggle-shake-up-23675beed05e) (search summary; page 403)

### Inferences
- A recurring pattern in the sources: the winners' edge was a validation scheme or structural insight that others did not trust or find, not extra model variance by itself.
- In this project the public board is the final ranking (per CLAUDE.md), so the LANL and shake-up lessons transfer only in reverse: there is no private split to protect against, but the public noise (single noisy truth realization) plays a similar role.

### Gaps
- ROGII 1st-place writeup (the "2D alignment" reframing) not found; unverified.
- No M5 or climate/forecasting-competition winner analysis retrieved. No grandmaster quote on "what everyone else is doing" analysis found.

## 4. Choosing finals with a variance view

### Takeaway
Advice found is thin: pick one submission best on trusted CV and one that hedges. When the public board is the final ranking, the safe/risky split matters less to protect against shake-up and more to spend each draw on distinct bets.

### Cited Findings
- A DataCamp course suggests selecting one submission best on local validation and another best on the public leaderboard; the result counts the better of the two. — [DataCamp](https://campus.datacamp.com/courses/winning-a-kaggle-competition-in-python/modeling?ex=12)
- A DrivenData forum user proposed using two picks so one can hedge and the contest is not a lottery. — [DrivenData forum](https://community.drivendata.org/t/how-to-pick-which-submission-is-used-as-the-final-one/10990)
- A Kaggle Days Tokyo talk advises using post-processing in only one of the two finals, since it can inflate CV and public scores without helping private. — [SlideShare](https://www.slideshare.net/slideshow/kaggle-days-tokyo-jin-zhan-204409794/204409794) (secondary)
- Ideally choose models from more than one class so one wrong class does not sink all picks. — [Machine Learning Mastery](https://www.machinelearningmastery.com/model-selection/) (secondary)

### Inferences
- When "best of N daily slots" counts and there is one submission per day, each slot is an option. Payoff is convex in the best of the draws, so spreading slots over mutually less-correlated, individually plausible candidates raises the expected maximum. This follows from the order-statistics logic in Gaba et al., not from a Kaggle source.
- Gate each high-variance slot with a stated mechanism, a hold-out result on both extremes, and a written prediction before upload (already in PLAYBOOK).

### Gaps
- No source on selection when the public score is final and daily slots are limited; the above is reasoning.

## 5. Ethics and rules: legitimate differentiation vs probing

### Takeaway
Differentiation through a new modelling hypothesis, domain mechanism, or better validation is legitimate. Using the leaderboard as an oracle or exploiting data-construction artifacts is a separate category that rules or hosts may forbid.

### Cited Findings
- "How to LB probe on Kaggle" (Towards Data Science) documents leaderboard probing as a technique; one writeup says a team first on the public board used a probing strategy, knowing the public portion was 13% of test segments. This is an exploit of the public split, not a private-board gain. — [Towards Data Science](https://towardsdatascience.com/how-to-lb-probe-on-kaggle-c0aa21458bfe)
- The Santander fake-row detection (section 3) is a dataset-artifact exploit.

### Inferences
- For ClimX specifically, RULES.md already bans post-processing of index maps and fitting to the LB; those rules are the controlling boundary, not the generic Kaggle norms above. A contrarian path must stay inside "daily fields, official index code, unweighted mean over realizations". Reading of host rules for other competitions not done.

### Gaps
- No host statement on probing legality for this competition was retrieved; see the project RULES.md.
