---
name: blind-review
description: Review a build, a closure or an upload candidate with a fresh agent that sees the evidence (diff, log lines, file checks, ledger row, rules) but not our conclusion. Use before every upload question, before a build plan costs a GPU day, and before a "found" or "closed" entry goes into LESSONS.md or IDEAS.md.
---

# Blind review

Why (`reports/Kaggle AI agent practices.md`): models agree with the hypothesis they are handed, a reviewer that has seen the argument inherits it, and debate between identical models amplifies agreement. Reviews that worked in agent loops got the evidence without the author's reasoning, ideally from another model family, and had to answer a fixed question.

## Steps

1. **Collect the evidence pack.** All of it is raw; no summary of ours.
   - the diff or the cfg change (`git diff`, or the `CFG` line of the kernel);
   - the `LOSO` lines of the hold-out logs, for the variant and the reference from the same notebook;
   - the gate text from `IDEAS.md`, which was written before the run;
   - the file-check output (rows, finite values, `check_submission`, unchanged indices, land means against the three truths);
   - the ledger row in `PREDICTIONS.md`;
   - `RULES.md` rows N1, N1b and N3, word for word.
2. **Launch a fresh agent** (Agent tool; Sonnet is enough). It is read-only and writes one file, `cache/review_<name>.md`. It does not get `HANDOFF.md`, `EXPERIMENTS.md` prose, plans or our verdict.
3. **Questions, always the same:**
   - Does the evidence meet the gate as written? Quote the numbers.
   - Does the file do what the ledger row says and nothing else?
   - Does anything break N1, N1b or N3? Quote the rule.
   - How many variants were tried before this one passed? Is the margin above the stated noise (0.0005 native, 0.001 on the lite sum of two hold-outs)?
   - What single fact, if wrong, would reverse the decision, and how could it be checked in under 10 minutes?
4. **The main session answers every objection** in `EXPERIMENTS.md` before the upload question goes to the user, and runs any check under 10 minutes that a reviewer names. A rule objection blocks until the user decides.

## Notes
- For decisions with a real stake, the three-seat review in `PLAYBOOK.md` section 6 still applies; this skill is the light, daily version.
- The reviewer's report is a claim. Check its numbers before they enter a log.
