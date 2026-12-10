# Kaggle validation craft: CV vs public LB, final-submission choice, experiment discipline (as agent rules)

Research date: 2026-12-10. Read-only web research (no logins, posts or votes). About 17 tool calls. Several primary sources (Medium handbook, Kaggle Book chapters on O'Reilly, PDF slide decks, the Ladder PDF) were unreadable (HTTP 403 or compressed PDF); claims from them are only included where a search snippet or a secondary summary gave the text, and that is flagged. No direct Grandmaster write-ups by CPMP, Puget, Tunguz or Thakur were retrieved.

## 1. "Trust your CV": when is the public LB informative vs noise?

### Takeaway
Consensus: build local validation that mimics the test split, treat the public LB as one noisy extra fold, and track whether CV and LB move together. Empirically, adaptive overfitting to a public LB is usually mild (Roelofs et al.) but real among the top scorers; most shake-ups are random fluctuation in crowded rankings and small test sets. Overfitting is worst when the public sample is small.

### Cited Findings
- Meta-analysis of 100+ Kaggle competitions (NeurIPS 2019, Roelofs, Fridovich-Keil, Miller, Recht et al.): little evidence of substantial overfitting to the public holdout. Competitions limited to those with at least 1,000 submissions. A reviewer notes statistical evidence of some overfitting exists but its extent is mild. — [NeurIPS paper page](https://papers.nips.cc/paper/9117-a-meta-analysis-of-overfitting-in-machine-learning); [NeurIPS poster/search summary](https://nips.cc/virtual/2019/poster/14665)
- Effect sizes of overfitting were typically under 1 percentage point of accuracy, "though the picture is more nuanced among the highest scoring submissions". — summarized in [Reducing overfitting in challenge-based competitions (arXiv 1607.00091)](https://arxiv.org/abs/1607.00091v1) search snippet
- Blum and Hardt, "The Ladder" (ICML 2015): participants who repeatedly query a leaderboard can overfit to its holdout; the Ladder releases a new score only if it is a statistically significant improvement over the participant's best, otherwise repeats the old best. Parameter-free variant exists. They show a boosting-style attack that overfits a full-disclosure leaderboard. — [arXiv 1502.04585 abstract](https://arxiv.org/abs/1502.04585); [PMLR](https://proceedings.mlr.press/v37/blum15)
- Follow-up (Hardt 2017 "Climbing a shaky ladder") gives randomized Ladder with error O(1/n^0.4) vs O(1/n^(1/3)). — [arXiv 1706.02733](https://arxiv.org/pdf/1706.02733) (via search summary)
- Small-sample vulnerability: with n = 120 and p = 1000 simulated, a step-forward attack drove public-board MSE to about 0.4 while true final score was near 1 under permuted responses; "full-disclosure was completely defenseless" against boosting-style attacks. Authors propose releasing bootstrapped scores (LadderBoot) and rejecting identical submissions. — [Reducing overfitting in challenge-based competitions](https://ar5iv.arxiv.org/html/1607.00091)
- Same paper: public-board ranks don't determine final winners; Higgs challenge example: the public leader fell to 8th on the final board after tuning to the public split (reported in search snippet). — [arXiv 1607.00091](https://arxiv.org/abs/1607.00091v1)
- Reader summary of the Kaggle Book (Banachewicz, Massaron, Tunguz) validation chapter: treat the public test as a holdout for final checks, since frequent querying invites adaptive overfitting; log every experiment with CV score, seed and LB result; plot or correlate CV vs LB; systematic gaps signal a validation flaw, zero correlation is a red flag; most shake-ups come from random fluctuation in crowded rankings and from small or non-i.i.d. data rather than widespread adaptive overfitting. (Secondary summary, not the book text.) — [alibakh62 Kaggle Book summary](https://alibakh62.github.io/pages/content/book_summary/the_kaggle_book/designing_good_validation.html)
- Same summary, noise estimation: report standard deviation of scores across folds; if inconsistent use larger k, repeated k-fold with different seeds, or repeated bootstrapping. — same link
- Adversarial validation: label train 0 / test 1, classify out-of-fold, ROC-AUC near 0.5 = indistinguishable, about 0.8+ = test is peculiar; fixes: drop separating features, train on test-like rows, or validate only on test-like training rows (probability above 0.5 or 0.9). Cannot be run when the test set is hidden. — [alibakh62 summary](https://alibakh62.github.io/pages/content/book_summary/the_kaggle_book/designing_good_validation.html); [Packt adversarial validation section](https://subscription.packtpub.com/book/data/9781835083208/9/ch09lvl1sec67/using-adversarial-validation) (preview only)
- Mimic the test split: work out whether organizers split randomly, stratified, grouped or by time and replicate that in CV. — [alibakh62 summary](https://alibakh62.github.io/pages/content/book_summary/the_kaggle_book/designing_good_validation.html)
- Chris Deotte / Grandmaster panel (NVIDIA blog, 2025-04-29): Bhatia simulates the public/private LB split using multiple CV folds to estimate potential shake-up, "a sanity check against overfitting to public scores"; Deotte's first tip is robust local validation and analyzing differences between train and test. — [NVIDIA Technical Blog](https://developer.nvidia.com/blog/kaggle-grandmasters-unveil-winning-strategies-for-data-science-superpowers/)
- Shake-up metric commonly used: mean(|private_rank - public_rank| / number_of_teams). Slide-deck claims that CV-based picks had lower rank variation and that a rule of thumb favors CV "90%+ of the time" with a CV/LB blend near 0.5 are from a search summary of slide decks I could not open; treat as unverified. — [Medium handbook (403 on fetch)](https://medium.com/global-maksimum-data-information-technologies/kaggle-handbook-tips-tricks-to-survive-a-kaggle-shake-up-23675beed05e); [Speaker Deck](https://speakerdeck.com/rsakata/shake-upwoke-xue-suru)
- Slide deck argument: trusting CV only makes sense when public and private follow the same distribution and the public set is small; under domain shift or a very small test set the public LB may deserve more weight. (From search summary of a Japanese deck; unverified.) — [Speaker Deck](https://speakerdeck.com/rsakata/shake-upwoke-xue-suru)
- Participants' report (AIcrowd, 2021-05-28 to 06-10): local CV gains often did not transfer to the LB when the test set was tiny (362 test rows, 1,500 LB rows) and the classes imbalanced; some suspected small LB gains (0.610 to 0.606) were noise. — [AIcrowd forum](https://discourse.aicrowd.com/t/do-you-trust-your-leaderboard-score/5850)

### Inferences
- Candidate agent rules: (a) write the CV protocol so it matches the organizers' split before any modelling; (b) for every uploaded file log (CV, LB, date) and recompute the CV-vs-LB scatter and rank correlation; stop trusting a CV variant once its sign disagrees with LB repeatedly; (c) treat an LB difference as signal only if it exceeds the bootstrap/fold standard error of the CV difference; (d) never accept a change that gains less than the measured run-to-run noise.
- The bootstrap suggestion for score-difference error bars (resample test units, recompute paired difference) is the standard approach but I did not find a Kaggle-specific source stating it; mark as general statistics practice.

### Gaps
- No primary Grandmaster text (CPMP, Puget, Tunguz, Thakur) retrieved; the Kaggle Book chapter text and the Medium handbook were behind 403/paywalls.
- No quantitative public/private split-size rule (e.g. how large a public set must be for LB differences to be meaningful) was found.
- Roelofs paper body (specific null-model numbers) not read; only abstract-level facts.

## 2. Special cases: LB is the final ranking, single small/unique test sample, forecasting/climate, one submission per day, NSE-type metrics

### Takeaway
When the public board is the final ranking there is no shake-up to hedge against, so the standard "trust CV over LB" advice shifts to "use CV to select, the LB as the scoring event, and don't waste a slot on an untested file". For forecasting, winners build validation from the last horizon-length windows plus a year-ago window, and note rankings can be lottery-like. I found little direct literature on one-upload-per-day regimes or bounded NSE skill-score tricks.

### Cited Findings
- M5 forecasting (nearly 6,400 teams): a winning write-up validated on the last 28 days of training, two earlier 28-day windows, and a window one year earlier; a robustness study concluded inconsistent performance across time periods makes M5 final rankings "somewhat of a lottery". — [M5 methods repo](https://github.com/umitkaanusta/m5-methods); [arXiv 2310.13029](https://pdf.arxiv.org/pdf/2310.13029) (search snippets, not opened in full)
- Kaggle Book summary: for time-series or trending data, leaderboard probing can reveal scaling/post-processing needs; probing works best when private resembles public; no general recipe. — [alibakh62 summary](https://alibakh62.github.io/pages/content/book_summary/the_kaggle_book/designing_good_validation.html)
- Schaefli and Gupta 2007: NSE uses the observed mean as baseline and can overstate skill for highly seasonal variables; recommend a seasonal/climatological mean benchmark and reporting reference values. NSE is a skill score against a benchmark. Alternatives: bounded NSE (Mathevet et al. 2006), Kling-Gupta efficiency (decomposes correlation, variability, bias). Klotz et al. 2024 (HESS): the NSE of a pooled dataset is not bounded by the NSEs of its partitions. — [Schaefli & Gupta 2007](https://infoscience.epfl.ch/record/162489/files/Schaefli_Gupta_2007.pdf); [HESS 28, 3665 (2024)](https://hess.copernicus.org/articles/28/3665/2024/); [HESS 23, 4323 (2019)](https://hess.copernicus.org/articles/23/4323/2019/)
- Ladder / LadderBoot authors: limiting submissions and rejecting identical resubmissions reduces leaderboard overfitting; the number of safe submissions scales with noise added. — [ar5iv 1607.00091](https://ar5iv.arxiv.org/html/1607.00091)

### Inferences
- With a hard limit of one upload a day, each upload should be pre-registered (predicted score and tolerance written before upload), and untested ideas should not go through the LB; this follows from the Ladder logic (each query leaks holdout information) but no source states it for daily limits.
- For a single, unique target realization (climate truth), LB differences between top entries partly reflect irreducible noise; the Ladder-style rule "ignore improvements smaller than the estimated standard error" is a reasonable agent rule. My inference, not a cited finding.
- NSE-type skill (1 - MSE / variance of truth) is unbounded below, so one badly biased cell or region can dominate a mean of cell scores; a bias-first check (per-cell mean bias vs temporal spread of the truth) and the sign of per-region skill before submission are natural pre-upload checks. Inference from the Schaefli-Gupta baseline argument.

### Gaps
- No source found on climate or scientific-emulation competitions' validation practice (e.g. ClimateBench, ClimX organizers), or on public-LB-equals-final-ranking competitions specifically.
- No source found on one-submission-per-day strategy.
- No source retrieved for tricks specific to clipping/shrinking predictions under bounded or unbounded skill metrics.

## 3. Experiment discipline

### Takeaway
Sources agree on logging every run with CV, seed and LB result, building a cheap baseline first, using light scripts for debugging and heavy runs only for finals, measuring CV variance via fold SD and repeated seeds, and treating models as hypotheses to drop. I did not find primary sources for pre-registration or explicit kill criteria in Kaggle culture; those below are my recommendations.

### Cited Findings
- Bhatia (NVIDIA panel): lightweight scripts for debugging, heavy models only for final runs; save intermediate features and predictions; reproducible, runtime-aware notebooks like a production pipeline; simple baseline then iterate; models as hypotheses to test and drop. — [NVIDIA Technical Blog, 2025-04-29](https://developer.nvidia.com/blog/kaggle-grandmasters-unveil-winning-strategies-for-data-science-superpowers/)
- Deotte: build a baseline, study how it behaves, derive new ideas, "repeat this process as fast as possible". — same
- Log each experiment with CV score, seed and LB result; examine SD across folds; repeated k-fold with different seeds when fold results are inconsistent. — [alibakh62 Kaggle Book summary](https://alibakh62.github.io/pages/content/book_summary/the_kaggle_book/designing_good_validation.html)
- Hedging in a lottery-like competition: choose two finals as a hedge (DrivenData forum, opposing views exist on volatile picks). — [DrivenData: final submission selection](https://community.drivendata.org/t/final-submission-selection/11307)

### Inferences
- Rule candidates (my synthesis, not directly sourced): one change per experiment; run the control and variant with identical seeds; measure noise floor by re-running the control with a different seed and require gain greater than 2x that noise; run a placebo version of the change; write the expected score before looking; define a kill criterion (e.g. drop an idea if two independent hold-outs disagree in sign); cap time per idea; freeze the build pipeline a fixed number of days before deadline.
- "Idea pre-registration" and "kill criteria" are borrowed from general experimental science; no Kaggle source retrieved.

### Gaps
- No source on time budgeting toward a deadline or final-week strategy found beyond generic advice.
- No Grandmaster text on seed-noise measurement beyond the Kaggle Book summary.

## 4. Self-deception patterns

### Takeaway
Documented patterns: adaptive overfitting from repeated LB queries (worst on small public sets), validation not matching test distribution, and chasing small LB gains that are noise. Leakage and full-data preprocessing are standard warnings but I did not retrieve a dedicated source for them in this pass.

### Cited Findings
- Higgs challenge: the public leader (Lubos Motl's team) ended 8th after tuning to the public split. — [arXiv 1607.00091 search snippet](https://arxiv.org/abs/1607.00091v1)
- Full-disclosure leaderboards are vulnerable to boosting-style attacks that fit noise in the public set; the number of safe probes depends on sample size. — [Blum & Hardt](https://arxiv.org/abs/1502.04585); [ar5iv 1607.00091](https://ar5iv.arxiv.org/html/1607.00091)
- Participants report gains in local CV that fail on the LB and small LB moves that are likely noise, with composition of a tiny public set rewarding different models. — [AIcrowd forum](https://discourse.aicrowd.com/t/do-you-trust-your-leaderboard-score/5850)
- Sample selection bias: when picking by public rank, the winner's curse applies (a 2026 arXiv paper title "SOTA or Luck? The Winner's Curse in LLM Leaderboards" surfaced in search; not opened). — [arXiv 2611.22227](https://arxiv.org/pdf/2611.22227)
- Another team (chaii competition, reported on Zindi) found their folds seemed tuned to perform well on the public LB only and hedged by keeping multiple fold configurations. — [Zindi discussion](https://zindi.africa/competitions/ix-mobile-banking-prediction-challenge/discussions/6499) (search snippet)

### Inferences
- Agent guards: count LB probes and divide any claimed gain by the number tried; don't tune CV folds to match LB; fit all preprocessing (thresholds, scalers, climatologies) inside the training fold only; require an independent hold-out agreeing before accepting a change; log disconfirming results as prominently as confirming ones.

### Gaps
- No retrieved source on leakage or preprocessing-on-full-data tied to Grandmaster advice; confirmation bias and sunk-cost advice not found in a citable form.

## 5. How winners generate ideas

### Takeaway
Study the data first, read past solutions and forums like papers, error-analyse the baseline, and compare train vs test.

### Cited Findings
- Austin (NVIDIA panel): spends the first days visualizing and understanding the data; Bhatia: reads discussion forums "like research papers", studies top solutions and asks "why did this work"; Deotte: analyze train/test differences, optimize for the competition metric. — [NVIDIA Technical Blog, 2025-04-29](https://developer.nvidia.com/blog/kaggle-grandmasters-unveil-winning-strategies-for-data-science-superpowers/)
- Probing the LB for composition of the test set is an idea-generating tool when validation shows group differences, with the caveat that it consumes probes. — [alibakh62 summary](https://alibakh62.github.io/pages/content/book_summary/the_kaggle_book/designing_good_validation.html)

### Inferences
- For a physical-emulation task: read prior-competition and benchmark papers (e.g. ClimateBench-type baselines), do worst-cell/region error analysis, and encode physical priors; this is my suggestion, not a cited practice.

### Gaps
- No retrieved write-ups on physics/structure priors by Kaggle winners; no "worst-case error analysis" procedure from a named Grandmaster.
