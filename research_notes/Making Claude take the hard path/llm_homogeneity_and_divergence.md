# LLM homogeneity and methods to produce genuinely different (but correct) ideas and decisions

Notes compiled 2026-12-11 from web search and fetch (read-only). "Snippet-only" = seen only in a search snippet or a secondary summary, not in the paper text. Where a figure came from a fetch-tool summary of the paper rather than my own reading, it is cited to the paper but small-model summarization error is possible.

## 1. Evidence of cross-model and within-model homogeneity

### Takeaway
Homogeneity is well documented: one model repeats itself, different models agree, RLHF/preference tuning narrows output, and LLM idea generators saturate at about 5% unique ideas. The strongest headline (Artificial Hivemind) has been challenged (2026): much "homogeneity" is shared prompt geometry, and prompting alone raises diversity. So the effect is real but its size depends on the measure, and the cheap fixes work better than the original paper suggested.

### Cited Findings
- Artificial Hivemind (Jiang, Choi et al., NeurIPS 2025 D&B oral, arXiv 2510.22954, Oct 2025): Infinity-Chat has 26,070 open-ended queries, 31,250 human annotations (25 per item), 70+ LMs studied (25 in the main text). Two effects: intra-model repetition and inter-model homogeneity. — [arXiv abstract](https://arxiv.org/abs/2510.22954); numbers via [HTML](https://arxiv.org/html/2510.22954)
- Intra-model: at top-p 0.9, temperature 1.0, 79% of queries had average pairwise similarity above 0.8. With min-p decoding (min-p 0.1, T=2.0), 61.2% of response pairs still exceeded 0.8 and 81% exceeded 0.7. So decoding tricks did not remove repetition. — [arXiv HTML](https://arxiv.org/html/2510.22954)
- Inter-model: average pairwise similarity between different models was 71% to 82% (DeepSeek-V3 vs qwen-max 0.82; DeepSeek-V3 vs gpt-4o 0.81). The top-50 most similar responses to a query came from about 8 distinct models on average. — [arXiv HTML](https://arxiv.org/html/2510.22954)
- Judges and reward models (56 LMs, 6 reward models, 4 LM judges) are less well calibrated to humans on items where human raters disagree or where quality is similar. That implies an LLM judge will favor the consensus answer and mis-rank idiosyncratic ones. — [arXiv abstract](https://arxiv.org/abs/2510.22954)
- Critique (Schaeffer, Miranda, Kazdan, Chudnovsky, Koyejo, arXiv 2609.33936): the flagship "time metaphor" example is among the least diverse of 12 topics; the original compared same-prompt similarity with unrelated-prompt similarity (weak null). Against a stronger baseline (same prompt, different ideas), 20-32% of pairs still exceed 0.8, versus 28-44% for all same-prompt pairs, so a residual effect remains. No human baseline in the original. They argue simple prompting reduces measured homogeneity and dispute the claim that training-level fixes are needed. — [arXiv abstract](https://arxiv.org/abs/2609.33936)
- Wenger and Kenett, "We're Different, We're the Same: Creative Homogeneity Across LLMs" (arXiv 2501.19361, Jan 2025; published PNAS Nexus Mar 2026 as "Large language models are homogeneously creative"): on Alternative Uses, Forward Flow and Divergent Association tasks, a single LLM answer is rated about as creative as or more creative than an average human, but across trials the models cluster together; population-level diversity is lower than humans. Press coverage notes that forcing diversity produced random responses that no longer met the prompt. — [arXiv](https://arxiv.org/abs/2501.19361v1); [PsyPost](https://www.psypost.org/scientists-tested-the-creativity-of-ai-models-and-the-results-were-surprisingly-homogeneous/) (secondary)
- Kirk et al., "Understanding the Effects of RLHF on LLM Generalisation and Diversity" (arXiv 2310.06452, ICLR 2024): RLHF improves generalisation but significantly reduces output diversity versus SFT across several measures, including diversity across different inputs. — [ICLR page](https://proceedings.iclr.cc/paper_files/paper/2024/hash/5a68d05006d5b05dd9463dd9c0219db0-Abstract-Conference.html)
- Verbalized Sampling paper attributes mode collapse to typicality bias in preference data: annotators prefer familiar text. Estimated bias weight alpha about 0.57 +/- 0.07 (Llama 3.1 405B Base) and 0.65 +/- 0.07 (GLM 4.5 Base) on HelpSteer. This predicts collapse even with a perfect reward model. — [arXiv 2510.01171v2](https://arxiv.org/html/2510.01171v2)
- Si, Yang, Hashimoto, "Can LLMs Generate Novel Research Ideas?" (arXiv 2409.04109, ICLR 2025): for each topic the agent generated 4,000 seed ideas; with a duplicate defined as cosine similarity above 0.8 (all-MiniLM-L6-v2) to any earlier idea, only about 200 (roughly 5%) were non-duplicates and the unique count plateaued. — [arXiv HTML](https://arxiv.org/html/2409.04109v1)
- Same study, human review (1-10): novelty human 4.84 vs AI 5.64 vs AI+human rerank 5.81; feasibility 6.61 vs 6.34 vs 6.44. AI ideas judged more novel (p<0.05) but slightly less feasible (difference not significant). — [arXiv HTML](https://arxiv.org/html/2409.04109v1)
- Bommasani et al., "Picking on the Same Person: Does Algorithmic Monoculture lead to Outcome Homogenization?" (NeurIPS 2022, arXiv 2211.13972): extends Kleinberg and Raghavan's (2021) monoculture notion to systems sharing a foundation model or data ("component sharing"); experiments in vision and language gave mixed results, and the adaptation method strongly affected homogenization. — [NeurIPS page](https://proceedings.neurips.cc/paper_files/paper/2022/hash/17a234c91f746d9625a75cf8a8731ee2-Abstract.html)
- Kleinberg and Raghavan (2021): monoculture is suboptimal for decision makers when decisions are interconnected (correlated failures). Described only through Bommasani et al. and a secondary snippet; I did not open the original. — [Bommasani et al.](https://arxiv.org/pdf/2211.13972v1)
- Multi-agent ideation (arXiv 2604.18005, 2026, preprint): collapse comes mainly from interaction structure, not weak models; "compute efficiency paradox" (stronger, more aligned models show diminishing marginal diversity); adding agents yields diminishing returns; dense communication topologies accelerate premature convergence; authority-driven groups suppress diversity. Recommends preserving independence and disagreement. Abstract-level only, no numbers read. — [arXiv](https://arxiv.org/abs/2604.18005)
- Persona collapse ("The Chameleon's Limit", arXiv 2604.24698, 2026): across 10 LLMs persona-assigned agents cluster into a few behavioral types; the highest-fidelity models gave the most stereotyped populations (snippet-level, unverified). — [arXiv](https://arxiv.org/pdf/2604.24698)
- Homogeneous agents saturate early because outputs are correlated; heterogeneous agents add complementary evidence (arXiv 2602.03794, snippet-only, unverified). — [arXiv](https://www.arxiv.org/pdf/2602.03794)

### Inferences
- For our setting (many Claude sessions/agents proposing ideas for one Kaggle task), independent samples from one model should be treated as strongly correlated: expect about 5% effective uniqueness at high sample counts, and a Claude reviewer/judge will tend to favor the consensus option.
- Cross-model similarity of 71-82% means swapping to another vendor's model helps somewhat but does not escape the shared center.
- Because the Hivemind headline is contested, plan around the robust parts (repeat-sample saturation, RLHF narrowing, judges that prefer consensus) rather than the specific similarity numbers.

### Gaps
- No Claude-specific similarity numbers found for Artificial Hivemind; per-model table not read.
- Original Kleinberg and Raghavan paper not opened.
- No data on homogeneity of agentic engineering choices (as opposed to text) other than the MLE-bench study in section 2.

## 2. Methods that raise diversity or novelty, with evidence

### Takeaway
Best-supported prompt/orchestration methods: (a) Verbalized Sampling (ask for a distribution with probabilities below a threshold), (b) denial/ban prompting with explicit, specific exclusions, (c) forced structural diversity in agent ideation (Meta MLE-bench: removing it cost 7-8 medal-rate points), (d) heterogeneous independent generators rather than same-model debate, (e) tournaments/QD archives to select among diverse candidates. Temperature is weak and unreliable as the lever.

### Cited Findings
- Verbalized Sampling (Zhang et al., arXiv 2510.01171, ICML 2026): training-free prompt asking for several responses with probabilities (example: "Generate 5 jokes about coffee and their corresponding probabilities"); the ready-made prompt asks to sample from the tails such that each response's probability is below 0.10; lowering the threshold raises diversity. Creative writing diversity up 1.6-2.1x over direct prompting; human-rated diversity +25.7%; after DPO on Tulu-70B poems VS keeps about 66.8% of base-model diversity vs 23.8% for direct prompting; larger models gain 1.5-2x more; synthetic math data downstream accuracy 37.5% (VS-Multi) vs 30.6% (direct) vs 32.8% (baseline); factual accuracy and safety not reduced (authors' claim). Orthogonal to temperature, top-p, min-p. Beats sequence-list and multi-turn baselines at matched budget. Quality degrades if too many candidates requested per call. Claude-3.7-Sonnet and Claude-4-Sonnet were among the models tested. All numbers are the authors' own; I did not find independent replications. — [arXiv v2](https://arxiv.org/html/2510.01171v2); [ICML 2026](https://proceedings.mlr.press/v306/zhang26hy.html)
- Denial Prompting / NeoCoder (Lu et al., "Benchmarking Language Model Creativity: A Case Study on Code Generation", arXiv 2407.09007, NAACL 2025): 199 Codeforces problems; iteratively forbid the technique used in the previous solution, adding constraints; NeoGauge scores correctness plus constraint compliance plus technique novelty (versus prior states and historical human solutions). GPT-4 best but below human-like creativity; MCTS and self-correction reasoning strategies gave no significant creativity gain. — [arXiv](https://arxiv.org/html/2407.09007v2); [ACL](https://aclanthology.org/2025.naacl-long.141)
- Meta FAIR/UCL ideation-diversity study (arXiv 2511.15593, Nov 2025): 6 LLM backbones, 2 scaffolds, 75 MLE-bench tasks, 11,000 trajectories. Diversity = Shannon entropy of the architecture families in the first five draft ideas. Controlled ablation (22 tasks, 10 seeds): lowering ideation diversity cut medal rate by 6.9 points (AIRA Greedy) and 8.4 points (AIRA MCTS); about half the drop came from two text-normalization tasks where low-diversity agents kept trying T5 and timed out. Higher-performing agents had higher ideation diversity. Mechanisms used: sibling memory (new drafts see summaries of siblings), prompt-adaptive complexity (minimal, moderate, advanced for successive ideas), and a system prompt requesting different solution aspects each time. — [arXiv HTML v2](https://arxiv.org/html/2511.15593v2)
- Temperature in that study (appendix): with diversity mechanisms removed, raising temperature did not change medal rate; Elo improved significantly; authors say results are hard to interpret. This confirms the premise from the brief. — [arXiv HTML v2](https://arxiv.org/html/2511.15593v2)
- Temperature elsewhere: Peeperkorn et al. (arXiv 2405.00492, ICCC'24): temperature has a weak link to novelty, moderate link to incoherence, no clear link to cohesion or typicality (Llama 2-Chat stories). — [arXiv](https://arxiv.org/abs/2405.00492v1)
- Min-p did not fix repetition in Artificial Hivemind (61.2% of pairs above 0.8), but the critique says one failed decoding method does not exclude inference-time prompting. — [arXiv 2510.22954](https://arxiv.org/html/2510.22954); [critique](https://arxiv.org/abs/2609.33936)
- Quality-Diversity through AI Feedback (QDAIF, Bradley et al., arXiv 2310.13032, ICLR 2024): MAP-Elites with LM-generated variations and LM-judged quality and diversity axes; on creative writing it covers more of the specified search space with high-quality samples than non-QD controls; human raters agree reasonably with AI feedback. A 2025 image-generation attempt found VLM-based QD feedback not nuanced enough to guide search, and defining diversity axes needs human input. — [arXiv](https://arxiv.org/pdf/2310.13032); [arXiv 2511.00686](https://arxiv.org/pdf/2511.00686)
- Google AI co-scientist (arXiv 2502.18864): multi-agent system with an Elo-ranked idea tournament using pairwise comparison and simulated scientific debates, an evolution agent that refines top hypotheses, and fresh-knowledge injection; wet-lab validation in liver fibrosis organoids reported. — [arXiv](https://arxiv.org/pdf/2502.18864v1); [DeepMind blog](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/)
- Persona prompting alone is insufficient: persona-assigned agents collapse to a few types (see section 1). Structure matters: in 2604.18005 the effect of communication topology was large under a "Naive" persona and near zero under a "Horizontal" persona (snippet-level). Heterogeneous model mixes add complementary evidence (2602.03794, snippet-only). — [2604.24698](https://arxiv.org/pdf/2604.24698); [2604.18005](https://arxiv.org/pdf/2604.18005)
- Prompting lowers measured homogeneity under the Hivemind embedding measure (critique). — [arXiv 2609.33936](https://arxiv.org/abs/2609.33936)

### Inferences
- Combining a proposal stage that is structurally forced to be diverse (distinct families, banned lists, sibling memory) with independent generation (no shared context between proposers) matches the evidence best. Debate/consensus among same-model agents likely reduces diversity.
- "List the obvious approaches then ban them" is the denial-prompting pattern; it is supported by NeoCoder for code but NeoCoder also shows models fall short of human novelty and that extra reasoning (MCTS, self-correction) does not help, so bans should be paired with an external filter.
- Because bans alone can shift to the next-commonest choice (see section 4), iterate the ban list across rounds (denial prompting is iterative by design) and add a probability or typicality threshold (VS) to reach the tail.
- Techniques not found: no evidence located for "retrieval of unusual sources" or inversion/first-principles prompts as measured diversity interventions; list as untested here.

### Gaps
- OMNI (interestingness-based open-endedness) searched but no source retrieved.
- AI Scientist / AI Scientist-v2 have no verified novelty-search or QD component in what I read (v2 uses best-first agentic tree search); no Elo or tournament numbers extracted from the co-scientist paper.
- No clean head-to-head of debate versus independent generation on idea diversity; only the 2026 multi-agent preprints (abstract-level).
- No independent replication of VS found; no Claude-model-specific VS gain table read.

## 3. Quality cost of pushing for novelty, and how systems filter

### Takeaway
Novelty pushed without verification gives ideas that look good and fail: LLM ideas rated novel before execution lose significantly more score after execution than human ideas, and forced diversity can yield random off-task output. Systems that work add external filters: execution feedback (validation scores), pairwise tournaments, feasibility review, human reranking.

### Cited Findings
- Ideation-Execution Gap (Si, Hashimoto, Yang, arXiv 2506.20803, ICLR 2026): 43 expert researchers executed randomly assigned human or LLM ideas (over 100 hours each, 4-page papers, blind review). LLM-idea scores fell significantly more than human-idea scores on novelty, excitement, effectiveness and overall; rankings flipped on many metrics. A secondary paper cites novelty dropping about 1.05 points for LLM ideas vs about 0.01 for human (unverified). — [ICLR 2026 page](https://www.iclr.cc/virtual/2026/poster/10010564); [arXiv](https://arxiv.org/abs/2506.20803v1)
- Human reranking of AI ideas improved novelty (5.81) and feasibility (6.44) over unranked AI ideas (5.64, 6.34), showing a judging filter helps a bit. — [arXiv 2409.04109](https://arxiv.org/html/2409.04109v1)
- Wenger and Kenett press coverage: forcing more diversity produced random responses that failed the task's basic requirements. — [PsyPost](https://www.psypost.org/scientists-tested-the-creativity-of-ai-models-and-the-results-were-surprisingly-homogeneous/) (secondary)
- Peeperkorn et al.: higher temperature raises incoherence moderately while novelty gain is weak. — [arXiv](https://arxiv.org/abs/2405.00492v1)
- Meta AIRA-dojo (arXiv 2507.02554): best operator/search pairing raised MLE-bench Lite medal rate from 39.6% to 47.7%; selecting the final solution by test score instead of validation would add 9-13 points, i.e. there is a sizeable validation-overfitting/selection-noise risk when exploring many ideas; operators, not the search algorithm, were the bottleneck. — [arXiv](https://arxiv.org/html/2507.02554v2)
- NeoCoder scoring requires correctness and constraint compliance before counting novelty, i.e. validity is a gate, not a trade-off term. — [arXiv](https://arxiv.org/html/2407.09007v2)
- VS paper: quality degrades when too many candidates are requested per call; factual accuracy preserved in their tests. — [arXiv v2](https://arxiv.org/html/2510.01171v2)
- Co-scientist: ideas pass through reflection/review, Elo pairwise tournament and evolution before surfacing; results validated in lab. — [arXiv](https://arxiv.org/pdf/2502.18864v1)

### Inferences
- Gate order that the sources support: generate wide (diverse prompts, independent), validity check (rules, can it run), cheap empirical test (validation/CV), then rank. Never let an LLM judge alone pick the "novel" winner, since judges lean toward consensus (Hivemind calibration result) and executed performance diverges from judged novelty.
- For this competition, the project's lite-CV hold-outs, rules gate and noise thresholds in CLAUDE.md already act as the empirical filter; the risk is the proposal side, not the filter side.
- Selection among many variants on a noisy score can overfit (AIRA-dojo 9-13 point validation-to-test gap); the board noise levels in CLAUDE.md matter when testing many tail ideas.

### Gaps
- No quantified invalid-idea rate versus novelty setting.
- Original Ideation-Execution Gap numbers not read from the paper itself.

## 4. Claude-specific evidence and countering over-caution

### Takeaway
Anthropic's own materials say Claude, unguided, "samples from the high-probability center" and that explicit, concrete steering away from named defaults works, but bare bans drift to the next-commonest default. I found no system card or paper quantifying Claude's preference for safe/incremental choices in research or engineering decisions.

### Cited Findings
- Anthropic blog (Nov 2025), "Improving frontend design through Skills": calls the problem "distributional convergence": safe, widely used design dominates training data, so "Without direction, Claude samples from this high-probability center." Naming specific defaults to avoid (e.g. overused fonts) improves results "immediately," but the model then drifts to other common choices (example given: Space Grotesk). The skill ends with a reminder to vary choices ("think outside the box"). — [Anthropic blog](https://claude.com/blog/improving-frontend-design-through-skills)
- Anthropic cookbook (Oct 2025), "coding prompting for frontend aesthetics": says Claude tends toward generic conservative designs without guidance; provides a prompt block for CLAUDE.md or the system prompt. — [Cookbook](https://platform.claude.com/cookbook/coding-prompting-for-frontend-aesthetics)
- A UX Planet article (secondary, community) argues bare "avoid generic design" is too vague and concrete direction works better. — [UX Planet](https://uxplanet.org/claude-opus-5-5-official-prompting-guide-25eaa238acdb)
- VS paper tested Claude-3.7-Sonnet and Claude-4-Sonnet (open-ended QA KL divergence from a RedPajama reference of 0.12 for Claude-4-Sonnet, precision near 1.0), so the method is at least applicable to Claude models. — [arXiv v2](https://arxiv.org/html/2510.01171v2)
- Hivemind and VS both treat aligned (RLHF-style) models in general as narrowed; they do not isolate Claude as better or worse. — [arXiv 2510.22954](https://arxiv.org/abs/2510.22954)

### Inferences
- Practical counter-pattern for Claude Code: (1) have the agent first write out the obvious/default plan and its choices; (2) make the ban list concrete (named methods, thresholds, library defaults) and update it each round; (3) request N alternatives with stated probabilities below a threshold (VS) and keep the low-probability ones that pass a rule check; (4) require a stated reason it could be correct (physical or statistical), a falsifiable test, and a cheap trial; (5) run proposers independently with different framings or personas on a shared problem statement but no shared drafts, then merge only after validation.
- Rules-compliance and caution are different: a ban/divergence instruction should be explicitly scoped "within RULES.md," with the rules listed as hard constraints, so the model does not read "be bold" as permission to bend rules. This is design advice from the evidence (NeoCoder treats constraint compliance as a gate), not a tested Claude result.
- Explicit license to deviate and to report failed risky attempts likely reduces hedging, but I found no source measuring it.

### Gaps
- No Anthropic system card or paper quantifying Claude's caution, hedging, or preference for incremental choices in agentic work was found; did not check specific system cards (not retrieved).
- No evidence on effect of "think outside the box" style reminders beyond Anthropic's own anecdotal claim.
- No measurement of role-based or adversarial reviewer prompts on Claude idea novelty.

## Sources not opened (snippet-only, unverified)
- 2602.03794 heterogeneous vs homogeneous agent scaling, 2604.24698 persona collapse details, 2604.18005 numbers, 2609.35875 cognitive diversity in debate, 2608.05179 survey on autonomous research agents, Padmakumar and He "Does Writing with Language Models Reduce Content Diversity?" (arXiv 2309.05196: InstructGPT, not GPT-3, reduced content diversity in a controlled essay experiment; snippet-level), Agarwal et al. cultural homogenization (arXiv 2409.11360).
- Search tool returned some arXiv ids with 2026 numbering (e.g. 2609.xxxxx); they were fetched or listed by the search tool and are reported as given.
