---
name: divergence-pass
description: Run a blind idea-generation pass that bans the consensus recipe and our own backlog, samples low-probability ideas, attacks the assumption register, then filters by rules and cheap kill tests. Use at the start of a new phase, when the top of IDEAS.md is all one method family, when two days pass without a gain, or when the user asks for ideas other teams would not try.
---

# Divergence pass

Why (`reports/Making Claude take the hard path.md`): models and the teams using them converge. In one study only 5 % of 4,000 generated ideas were not duplicates. Lower idea diversity cost agents 7-8 medal-rate points on MLE-bench, and temperature changed nothing. A trailing team in a winner-take-all contest should spend effort on candidates that are less correlated with the field, but only on candidates with a mechanism that still pass the gates.

## Steps

1. **Run `date`.** Read the top block of `HANDOFF.md` and `IDEAS.md` sections A and C, only to build the ban list. Do not pass their reasoning on.
2. **Write the ban list:**
   - the plateau recipe from `docs/COMMUNITY.md` 7.6 and 8.5: analog-year templates by global-temperature proximity, a per-cell monthly linear response, quantile mapping of rain, a large mean over members, same-year templates, member-count tweaks;
   - every idea in `IDEAS.md` (A, B and C);
   - every idea from earlier divergence passes in `research_notes/`.
   
   Small variants of a banned idea count as banned too. Renew the list each pass, because the model drifts to the next default.
3. **Launch one fresh agent** (Agent tool, general-purpose, Opus) with the brief below. Withhold `HANDOFF.md`, `plans/`, `reports/` and `LESSONS.md`: the proposer must not inherit our conclusions. Where one is available, run a second proposer on a different model or with a different set of diversity sources, independently; never a debate between the two.
4. **Verify the top ideas yourself** before reporting them: open the code or the log line each claim rests on. An agent's claim stays a hypothesis until checked (12-11: the CDD claim was true in the code and worth 0 in the data).
5. **Write each surviving idea into `IDEAS.md` section A** with its mechanism, size, cost and gate, written before any run. Its first test is the cheapest kill test: local arrays in `cache/`, then lite (`research/lite_cv.py`), then native. An idea that is score-shaped, like A14 (it changes daily fields to suit the form of the metric), needs the user's yes before any build.
6. **Log the pass in `EXPERIMENTS.md`:** how many ideas were generated, how many survived, and the kill results.

## Brief for the proposer (fill in the paths; keep the structure)

> You are an independent idea generator for ClimX (`climx-main-track`). Read-only: write only `research_notes/<pass name>/ideas.md`; run no Python, no Kaggle, no git writes. Read `docs/PROBLEM.md`, `RULES.md` (hard limits: daily fields -> official index code -> unweighted mean over realizations of one emulator; no index-map post-processing; no fitting to the leaderboard; ClimX data only), `docs/COMMUNITY.md` sections 1, 3, 8, `IDEAS.md`, `CLAUDE.md` "Architecture". Do NOT read HANDOFF.md, plans/, reports/, LESSONS.md.
> 1. Name the consensus (5-8 moves of the 0.100-0.111 plateau) and list every idea in IDEAS.md: all BANNED, including small tweaks. Also banned: <ideas of earlier passes>.
> 2. Attack each row of the assumption register (PROBLEM.md section 10) and our ceiling claim: how could it be false, and what would that allow?
> 3. Give 20 ideas, each with your estimated probability that a typical strong team or AI agent would also propose it; at least 10 below 10 %. Draw on: the exact metric form (per-cell nNSE, equal region weights, cells excluded when the truth has no variance, the 364-day 2100), the index definitions and thresholds, what the truth run shares with the training runs, physical thresholds, and variance-reduction statistics for an expected value from few realizations.
> 4. Filter: quote the rule each idea must respect; give its mechanism, size in score units with reasoning, the cheapest test that could kill it with a kill criterion, and whether it fits in the days left.
> 5. Rank by expected gain x probability real / cost. Be blunt about weak ideas. End with the top 5, each with its first test and kill criterion.

## Never
- Treat novelty as a pass: every idea takes the normal gates in `RULES.md` and `PLAYBOOK.md`.
- Upload an untested contrarian file. On this board a slot is a draw that counts.
- Choose or tune anything from board scores (N3), or touch index maps (N1, N1b).
