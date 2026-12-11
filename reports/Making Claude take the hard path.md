# Making Claude take the hard path

Written 2026-12-11 by the main session from three research notes and one trial run on ClimX (all in `research_notes/Making Claude take the hard path/`): `llm_homogeneity_and_divergence.md`, `contrarian_competition_strategy.md`, `climx_divergent_ideas.md`. Most papers were read at abstract level; claims seen only in search snippets are marked *(unverified)*.

## 1. The problem is real: models converge, and so do the teams that use them

- **Across models and within one model.** "Artificial Hivemind" (arXiv 2510.22954, 2025) reports 71-82 % average similarity between different models' answers to open questions. Within one model, 79 % of queries had pairwise similarity above 0.8, and min-p decoding did not fix it. A 2026 critique (arXiv 2609.33936, *id as returned by search*) argues part of this is shared prompt framing that simple prompting can reduce. The size is disputed; the direction is not.
- **Research ideas.** Si et al. (arXiv 2409.04109, 2024): of 4,000 ideas one model generated on a topic, only about 200 (5 %) were not duplicates.
- **Alignment narrows outputs.** Kirk et al. found that RLHF reduces output diversity. Anthropic's own design guidance says an unguided Claude samples from the high-probability centre. Banning a named default works at once, but the model then drifts to the *next* default. Bans have to be renewed, not set once.
- **It costs medals.** Meta's MLE-bench study (arXiv 2511.15593, about 11,000 runs) found that prompts which lowered idea diversity cut the medal rate by 6.9-8.4 points. **Temperature did not change the medal rate.** Raising temperature is not the lever.
- **For ClimX specifically:** about 145 teams sit at 0.100-0.111, mostly variants of one public analog-year recipe (`docs/COMMUNITY.md` 7.6). Our own backlog has 24 of 25 ideas inside that recipe. That is the hivemind pattern at the scale of one team.

## 2. Should a team in our position take the hard path? Yes, but in a specific sense

- **Theory.** In winner-take-all contests, a competitor who is behind should prefer a riskier performance distribution. Gaba, Tsetlin and Winkler (2004) find this holds whenever fewer than half the contestants win. Hvide (2002) finds that winner-take-all prizes produce low-mean, high-spread play. Lichtendahl and Winkler (2007) show that competing forecasters exaggerate their reports. Lichtendahl et al. (2013) show they shift weight from public to private information. Correlation with the field is itself a choice variable: being right where the plateau is wrong pays more than being slightly better on the same axis.
- **What no source gives:** how much extra variance is optimal. That stays a judgement.
- **For us:** we are rank about 57, so first place needs a large move, not +0.0003 steps. The theory supports spending slots on candidates that are **less correlated with the plateau**, provided each has a stated mechanism and passes our gates.
- **What "hard path" must not mean:** anything that bends RULES (index maps, fitting to the board, outside data), and upload gambles without a hold-out. The board is the final ranking, so a failed gamble is a wasted slot, not a lesson.
- **Evidence it can work:** Kaggle winners who left the consensus did it by reframing the problem or by exploiting the exact metric. Examples are Philipp Singer's LANL Earthquake 1st place (trusted CV over a misleading board), the Santander "magic" features, and the 2025 Open Polymer winner. Failures are mostly unrecorded, which is survivorship bias in the evidence. *(Kaggle examples from write-ups and secondary sources.)*

## 3. The protocol: how to make Claude think off the common path

Each step has a source. Paste-ready, in this order.

1. **Name the consensus, then ban it** (denial prompting, NeoCoder arXiv 2407.09007). The agent first lists what nearly everyone does, plus every idea already in our backlog. Those, and small tweaks of them, are banned as answers. Renew the ban each round, because Claude drifts to the next default.
2. **Sample the tail on purpose** (Verbalized Sampling, arXiv 2510.01171: 1.6-2.1x diversity, reported to work on Claude; authors' numbers, not replicated). Ask for 20 ideas, each with an estimated probability that a typical strong team or a typical AI agent would also propose it. Require that a fixed share, say half, sit below 10 %.
3. **Attack the assumptions, not the code.** Hand the agent the assumption register (`docs/PROBLEM.md` section 10) and our ceiling claims as things to *break*. Each row gets "how could this be false, and what would that open?".
4. **Independent proposers, not a debate.** Use a fresh context that is not shown our conclusions (HANDOFF, plans, LESSONS withheld). Where possible, use a second model family. Debate among identical models amplifies agreement *(2026 preprints, abstract level)*.
5. **Point it at diversity sources.** Name the specific places where the plateau is not looking: the exact metric form, the index definitions, the calendar, what the truth run shares with the training runs, physical thresholds, and variance-reduction statistics. Generic "be creative" prompts are what produce the centre.
6. **Filter hard, after generating wide.** Novel LLM ideas lose more score after execution than human ideas (Ideation-Execution Gap, arXiv 2506.20803). Run the generation in this order:
   - generate wide;
   - check against RULES, quoting the rule;
   - write down a mechanism and a size estimate;
   - run the cheapest kill test;
   - rank by expected gain times probability, divided by cost, as in Google co-scientist's Elo tournament (arXiv 2502.18864).
   
   Our existing gates stay unchanged. Novelty buys a place in the queue, not an exemption.
7. **Count comparisons.** Many tries mean selection on noise (AIRA, arXiv 2507.02554: choosing by validation instead of the true score cost 9-13 points). Log how many variants were tried before each pass.
8. **Keep the decision with the human where a rule is open to interpretation.** "Hard path" ideas that are score-shaped, like the saturated-cell edit, go to the user with their honest statement before they are built.

## 4. Trial run on ClimX (12-11): what the protocol produced

One fresh Opus agent got the problem, the rules, the community notes and our backlog. It did not get HANDOFF, plans, reports or lessons. It produced 20 ideas; 5 survived its own filter (`climx_divergent_ideas.md`).

| Rank | Idea | Why it is off the common path | Size claimed | First test and kill rule |
|---|---|---|---|---|
| 1 | **CDD exact cells:** in cells where the truth never reaches 1 mm/day (deserts, ice sheets), CDD is 365 every year and 364 in 2100. Our saturated-cell rule covers only the five temperature indices, so one wet day in any of 200 rain members breaks the exact value | metric form + index definition; nobody on the plateau talks about it | +0.001-0.002 if such cells are common; 0 if the model drizzles every year | count exactly flat CDD cells in the truths of the saved hold-outs and score the flat fix there; kill if fewer than 0.5 % of valid cells or the gain is below +0.003 in CDD on either hold-out |
| 2 | Audit of the 364-day year in the best file for SU, TR, FD, ID, GSL and CDD: every cell that is 365 in 2015-2099 must be exactly 364 in 2100 | metric form | small; protects what A14 already gained | 10-minute check of `native_K128_v11kp` |
| 3 | Region-by-index table of the worst pairs (frost days in tropical highlands, southern growing season), looking for one class of bad cells a daily rule could fix | equal region weights amplify a few cells | unknown | kill if fewer than 3 pairs below -0.1 on both hold-outs |
| 4 | Ice and snow surfaces pinned near 0 °C: a straight template shift moves days across the threshold, so ice days and frost days fall too fast | physics threshold | unknown | trend of (prediction − truth) for ID/FD/TXx in Greenland, Antarctica and the Arctic; kill unless above 2 standard errors on both hold-outs |
| 5 | Warming path rebuilt as a weighted mix of the training scenarios | independent check of an assumption | information only (RULES: the path is closed for uploads) | kill if the misfit is over 5 % or it agrees with our path within 0.02 K |

**Verified by the main session (12-11):**
- `src/core.py` `sat_edit` uses a mask of shape (5, N), only for the temperature indices.
- `research/saturated_cells.py` scores only those five indices.
- `LESSONS.md` F8 already names "CDD = 365 in deserts" as a saturated case.
- CDD scores below zero on both hold-outs (`EXPERIMENTS.md` line 733: −0.006 / −0.015).

So idea 1 is a real gap in our own coverage. It is the kind the protocol is meant to find: we wrote down the mechanism on 12-05 and never applied it to rain. Whether it is worth anything depends on how many cells are truly dry all year in NorESM2-MM. Nobody has counted them yet.

**Cost of the trial:** one agent, about 11 minutes, about 170k tokens. Of 20 ideas, 1 is a strong, cheap test, 4 are diagnostics, and 15 are weak or rejected. That ratio matches the literature: wide generation, then a hard filter.

## 5. What to do with this

1. **Now (cheap, local):** run idea 1's count on the saved hold-out arrays, a few minutes of CPU. If it passes, it is a new kind of change: rain is held below 1 mm in cells that are dry in every member. It is score-shaped like A14, so it needs your yes before any build. Then a native hold-out and a build, one change on top of the best file.
2. **Now (10 minutes):** idea 2's check of `native_K128_v11kp`.
3. **Make the protocol a standing rule.** Add section 3 as a short "divergence pass" to `PLAYBOOK.md`: one blind pass per new phase, run before any new direction is chosen, with outputs in `IDEAS.md` under their gates. Ask the user first, since this changes how we work.
4. **Do not** spend slots on untested contrarian files. On this board a slot is a draw that counts, and theory favours variance only from candidates with a mechanism that passed a gate.

## Sources
- Artificial Hivemind, arXiv 2510.22954; critique, arXiv 2609.33936 (id as returned by search)
- Si, Yang, Hashimoto, "Can LLMs Generate Novel Research Ideas?", arXiv 2409.04109
- Kirk et al., "Understanding the effects of RLHF on LLM generalisation and diversity", arXiv 2310.06452
- Verbalized Sampling, arXiv 2510.01171
- NeoCoder / denial prompting, arXiv 2407.09007
- Meta, ideation diversity in AI research agents, arXiv 2511.15593; AIRA-dojo, arXiv 2507.02554
- Ideation-Execution Gap, arXiv 2506.20803
- Google AI co-scientist, arXiv 2502.18864; QDAIF, arXiv 2310.13032
- Peeperkorn et al., temperature and creativity, arXiv 2405.00492
- Gaba, Tsetlin, Winkler (2004), risk taking in contests; Hvide (2002), tournament rewards and risk taking; Lichtendahl & Winkler (2007), Management Science; Lichtendahl, Grushka-Cockayne & Pfeifer (2013), "The wisdom of competitive crowds"
- Kaggle write-ups and secondary sources as cited in `contrarian_competition_strategy.md`

## Result of idea 1 (12-11 08:37 IST)
Counted with `research/saturated_cdd.py` on the native hold-outs: **no cell is dry in every year** in either truth (0 exact cells, 0 with a mean dip below one day). The driest cell still has years with only 195 (SSP3-7.0) or 284 (SSP1-2.6) dry days, so the flat rule gains nothing. Closed (`EXPERIMENTS.md` 12-11 08:37, `IDEAS.md` section C). The idea was sound and cheap to kill; the trial's cost was about 11 minutes of agent time and 2 minutes of CPU.
