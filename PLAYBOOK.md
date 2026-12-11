# PLAYBOOK.md — how we run a competition

The working method for this folder and for every competition after it. It was distilled from the soil grain-size competition (private rank 22 of 1070, public rank 128), where the process below is what moved us up, and where each rule here was either a thing that worked or a mistake that cost points.

This file is about **how to work**. What the task is, the current state and the competition's own rules live in the files named in section 2. Where this file and the competition's rules disagree, the rules win. Where this file and the user disagree, the user wins.

## 1. The rules

1. **Understand what decides the score before modelling anything.** Read the metric code, find the ceiling, find which part of the data carries the score. Write it down (`docs/PROBLEM.md`).
2. **Trust validation you built over the public leaderboard.** The public board is a small, possibly unrepresentative sample. Decide by cross-validation that mimics the hidden split; use the board to confirm, never to tune. (Where the organizers state that the public board is the final ranking, as in ClimX, section 13.5 replaces the first sentence; the ban on tuning stands.)
3. **Write the prediction before the result.** Every experiment and every submission gets its expected outcome and its pass mark in `PREDICTIONS.md` first. A pass mark set after the result is not a pass mark.
4. **Change one thing at a time.** One idea, one changed axis, one comparison. It is the only way to know what a change did.
5. **Look at the stake, not only the expected value.** For every change state how far it can move the score in each direction. In the soil competition changes estimated at "+0.05" turned out as −1.14 and +0.76.
6. **A change you believe in goes into every final. A pure hedge goes alone into the second final.** Never stack several hedges in one file: one bad layer cancels the good ones.
7. **Every final must rebuild from code, byte for byte.** If a file cannot be regenerated, it is not a candidate.
8. **Log as you go, from the clock.** Context gets compacted and sessions end. What is not in a file did not happen.
9. **Never break a competition rule, and separate the competition's rules from our own stricter ones.** When unsure, the answer is no until the rules page has been re-read.
10. **Stop on time.** Freeze before the deadline. The last day is for verification.
11. **Search off the consensus, decide by the gates.** When the field shares one recipe (and one kind of AI assistant), more of the same buys little; a team that is behind gains most from candidates that are less correlated with the field. Generate those deliberately (section 14, skill `divergence-pass`), then give them exactly the same gates as everything else. Novelty earns a place in the queue, never an exemption.
12. **A claim needs its number; a review needs a fresh mind.** An agent's explanation is a hypothesis until a run shows it. A reviewer who has seen our argument inherits it: reviews get the evidence and not our conclusion (skill `blind-review`).

## 2. Files every competition folder has

| File | Holds | Updated |
|---|---|---|
| `CLAUDE.md` | what the task is, commands, architecture, the standing rules; a short "current state" that points to `HANDOFF.md` | when commands, architecture or rules change |
| `HANDOFF.md` | the live state in one numbered block on top; older blocks below as history. A new session resumes from here | after every milestone |
| `docs/PROBLEM.md` | what the task really asks, the metric, ceilings, what carries the score, open unknowns | when understanding changes |
| `RULES.md` | the competition's rules as a "Never" list and a "Must" list with section numbers; our own stricter rules kept apart; a table of every use of the public board; the pre-selection checklist | when a rule is read, re-read or used |
| `PREDICTIONS.md` | the ledger: number, clock time, what, method, prediction with pass mark, result, hit or miss, lesson; a hit-rate table per method | before and after every experiment and submission |
| `EXPERIMENTS.md` | every run with its validation score and every submission with ref, hash and score, newest first | after every run |
| `LESSONS.md` | findings that hold (numbered, with evidence grade), things that did not work, mistakes with cause and guard, open questions | when a result surprises |
| `WRITEUP.md` | the method description a winner must hand over: data, licences, each step, how the board was used, limitations, reproduction steps | from the first working pipeline on, kept in step with the finals |
| `PLAYBOOK.md` | this file | when the method itself improves |

Folders: `src/` (the code that builds submissions), `research/` (diagnostics; nothing a submission reads), `kernels/` (private Kaggle kernels), `cache/` (intermediate results, not in git), `subs/` (submission files), `data/` and `external/` (not in git), `docs/` (competition pages saved verbatim).

## 3. The first day

1. Save the competition pages verbatim into `docs/` (overview, data, rules, evaluation). Re-read the rules page before the finals are selected.
2. Turn the rules into `RULES.md`: one line per rule that can disqualify, one per duty of a winner (external data, licences, code hand-over, deadlines, team and account limits, submission limits, number of finals).
3. Implement the metric locally and check it against a known score (a sample submission or the organizer's baseline).
4. Find the ceiling and the floor: the score of a trivial prediction, of the organizer's baseline, and of the best answer the information allows. This tells how much is noise.
5. Find what carries the score: per group, per target, per region. Put effort where the points are.
6. Design validation that mimics the hidden split (by group, by site, by time, by scenario; never a random split when the test is a different group). Check that a known-better model wins in it.
7. Build the simplest end-to-end pipeline that produces a valid submission file, with a format check.
8. Set up git (local, no remote), the files of section 2, and the virtual environment with a lock file.
9. Agree with the user on the limits of section 9.

## 4. The working loop

One pass is small: one idea, at most about two hours. A pass with nothing new is a verification pass, and that is a normal outcome.

1. **Start.** Read the top block of `HANDOFF.md` and the "Never" list. Run the audit if any file changed.
2. **Rule gate.** Before anything is built, downloaded, pushed or submitted: is it allowed by the competition, by the user, by the laptop?
3. **Plan.** State the idea, the single axis it changes, the evidence that would support it, and the stake in both directions. Grep `EXPERIMENTS.md` and `LESSONS.md` first: was it tried?
4. **Predict.** Write the ledger row: expected result, range, and the pass mark. For a change to a final, the pass mark needs an interval, not a point (bootstrap over groups).
5. **Run.** Heavy compute on Kaggle, light checks locally. Results go to files, not only to the screen.
6. **Evaluate.** Compare with the pass mark as written. Do not reinterpret a miss. Check every hold-out, not only the favourable one.
7. **Decide.** Fixed rules: a gate passed and no rule objection means adopt or go to the next gate; a gate failed means the idea is closed and goes to `LESSONS.md` under "did not work", with the number.
8. **Log.** `EXPERIMENTS.md`, the ledger result, `LESSONS.md` if it surprised, `HANDOFF.md` if the state changed. Commit.

### Evidence grades
Every claim in the logs carries one: **S** scored one-change test on the board, **T** cross-validation on training or external data, **R** a fit or reconstruction from scores, **N** public notebooks, **J** judgement. A final changes on S or T. J alone changes nothing.

### How a final changes (the only path)
A pass mark written before the result → evidence of grade T or S → a review (section 6) for anything with a stake above about one tenth of the gap to the next rank → a rebuild that passes the audit → one submission with its predicted score written first → the user changes the selection. A changed route gets a new option and a new file name, so that older scored files keep rebuilding to the same bytes.

## 5. Validation and the public board

- **Group the folds the way the test is grouped.** A random split of a grouped problem flatters every model.
- **Report the spread.** A gain smaller than the fold-to-fold noise is not a gain. Use a paired bootstrap over groups for any gate.
- **Find out what the public board measures.** Which rows, which share, which branch of the pipeline. In the soil competition the public board sat almost entirely on the branch that mattered least for the private score.
- **Use additivity when the metric is a mean over groups.** Two files that differ on one group of rows give that group's exact score difference. Predict it beforehand; it also validates the local metric.
- **Allowed uses of the board:** choosing between complete, code-built candidates; one-change comparisons planned in the ledger.
- **Never:** setting a number in a file from a score; a sweep of a parameter on the board; a third value after seeing two; moving a value toward what the scores imply. Once the scores bound a value on an axis, that axis is closed for further tests.
- **Record every use** in the table "Uses of the public board" in `RULES.md`, and describe it plainly in `WRITEUP.md`.
- Keep a hit-rate table per prediction method in the ledger. Trust a method as far as its record goes.

## 6. Agents and reviews

Agents are used when the user asks, for a review of a decision that changes a final, and at two fixed points: a **blind review** (skill `blind-review`) before every upload question and before a build plan costs a GPU day, and a **divergence pass** (skill `divergence-pass`) at the triggers of section 14. They are read-only, write only to their own file, and return a short summary. A reviewer gets the raw evidence (diff, log lines, gate text, file checks, ledger row, the rules word for word), never our verdict; a second model family where one is available. Builds follow the user's split: the main session writes a code-free plan, an Opus agent implements it, small tests come before any big resource.

### The three-seat review ("debate")
For a decision with a real stake. Three seats, one per model, with separate reading lists in round one so that they cannot simply agree:

| Seat | Reads | Job |
|---|---|---|
| Hunter (strongest model, weight 3) | the data and the code only | re-derive from the data how well the change is supported; build scenarios of what it gains and loses |
| Opponent (weight 2) | the scores and the ledger only | the strongest case against; what the pair of finals gains or loses |
| Auditor (weight 1) | the record and the rules | re-derive the stated facts; rule check line by line; is the record true to the code |

- A brief with one facts sheet, the questions, the roles, hard limits (no code execution under `src/`, no network, no submissions, a tool-call budget) and the output format.
- Round one: each seat writes its position, its vote, three numbers (expected gain, worst case, chance it does not lose), its five load-bearing facts with grades, and at most two requests for commands it could not run.
- The moderator (the main session) runs the requested commands, does not vote, and writes a round-two sheet with the results.
- Round two: each seat checks at least four facts of each other seat, states the strongest objection to the leading proposal, and votes again.
- An action needs two thirds of the weight. A seat loses one weight if one of its listed facts is shown wrong or it overruns its budget. **A rule objection from any seat blocks, whatever its weight. A vote never replaces evidence.**
- The verdict follows from the vote table and states the case against the decision and what would reverse it.
- At most two a day. A light check (two seats, one round) for small changes with an exact scored result.

### Other agent work
- Reading and searching: a cheaper model, a narrow question, a file path to write to.
- Parallel agents keep each command under a minute and never run training or image work on the laptop.
- An agent's report is a claim, not a fact. Check the number before it enters a log.
- Only one session owns submissions and timers. Record the owner in a file the submission script checks. Two sessions once uploaded the same file six seconds apart.

## 7. Engineering practice

- **One script builds a final from cached inputs**, with every option encoded in the file name, so that a name can be turned back into its build command.
- **An audit script** run before every submission and at the freeze: the file is valid; the build code names no test record; it reads nothing from `research/`; every input exists and comes from our own code; the two finals differ only where intended; a submitted file still has the bytes recorded at upload; what the write-up claims holds in the file; every kernel is private; and with `rebuild=1`, both finals regenerate byte for byte in an empty folder.
- **A submission gate script** as the only way to upload: owner check, valid file, audit passed, an open ledger row, not a duplicate, slots left. It records ref, hash and score. If an upload is unconfirmed, read the list; never run it again.
- **Check old routes before reusing them.** A file sitting in `subs/` is not proof that its inputs still reproduce.
- **Run every kernel behind a final twice** and compare outputs. Record package versions, the container image and the revision of every pretrained model.
- **Git:** local, commit after each milestone with explicit paths, never push, no remote without the user's word. Keep other people's notebooks and the competition data out of it from the first commit, because history is hard to clean.
- **Environment:** a virtual environment with a lock file. Paths through environment variables, so the same code runs locally and in a kernel.
- **Shell (Windows):** multi-line Python goes into a script file, not a here-document. Quote paths. Scripts that edit a document keep its line endings.
- **Output discipline:** short command output, results written to files, long jobs in the background, no polling.

## 8. Logging findings

- **Every time comes from the clock** (`date`, a file time, the submissions list). Never an estimate.
- **`EXPERIMENTS.md` block:** heading with clock time and one line of what it was; the command; the numbers with their hold-outs; the comparison with the pass mark; what it means; what is not known. Newest on top.
- **`PREDICTIONS.md` row:** written in two steps. First the prediction and the pass mark, then, after the result, the result, hit or miss, and one sentence of lesson. Rows are never rewritten; a correction is added with its time.
- **`LESSONS.md`:** a finding gets a number, a grade and its source script. A failed idea gets one row with the number that killed it, so nobody retries it without new evidence. A mistake gets its cause and the guard that now prevents it.
- **`HANDOFF.md`:** the top block is complete on its own. It names the finals with refs, scores and hashes, what is running, what is decided, what is unknown, the checks by hand, the user's own steps and the calendar. When the state changes much, write a new top block and move the old one to history.
- **Negative results are results.** Log them with the same care.
- **Say what was verified and what was not.** "Not checked on a second machine" is a sentence that belongs in the log.

## 9. Limits and authority

Agreed with the user at the start, and written into `CLAUDE.md`:

- **Always the user's own step:** selecting the finals on Kaggle; downloading any external or large dataset (state name, source, size, licence first); anything outside this folder and the one Kaggle account; account settings; rotating the API token; publishing anything.
- **Submissions:** ask before each one, unless the user grants a standing authorization with limits (for example: only files that passed the adoption path, a cap per day, never the day's last slot). A new session confirms once that it still holds.
- **One Kaggle account. Kernels and datasets private. Nothing shared outside the competition's own pages before the deadline.**
- **The laptop is not a compute node:** one background job at a time, minutes not hours, no local training. Heavy work goes to private Kaggle kernels within their quotas.
- **Sources:** open-access papers and documentation. Kaggle forums: banned in the soil competition; in ClimX read-only through a Sonnet agent (user, 12-05), never posting, voting or copying anyone's files.
- **Privacy:** the API token is never printed; the user's e-mail and account details never go into a request to an outside service.
- **Timers** set inside a session die with the session and when the computer sleeps. Anything that must happen at a time also gets by-hand commands in `HANDOFF.md`.

## 10. The end game

| When | What |
|---|---|
| About three days before the deadline | no new directions; only ideas already in the queue with a written gate |
| About one day before | **freeze**: rebuild audit passes; nothing running that feeds a final; the names in the code equal what is selected on Kaggle; the submission gate is locked; `HANDOFF.md` rewritten as "frozen" |
| The last day | read-only checks of the selection (script and the Submissions page); the user's own look; nothing else |
| After the deadline | private scores into the ledger and `EXPERIMENTS.md`; for each rule, the private effect from pairs of files that differ in that rule alone; `LESSONS.md` updated with what the private board taught; write-up; token rotated |

**Choosing the two finals.** The first final is the conservative file: every choice in it tested on validation or by a planned one-change test. The second is either the same file with one hedge, or a second model family. Decide the pair from validation and the stakes, written down before the last submissions, not from the public rank of the day. Where the public board is the final ranking (ClimX), the two finals are the two best scored files (section 13.5); a hedge is kept only for a risk the board cannot show, such as a rule interpretation (in ClimX: one final without the saturated-cell edit, if the user wants it).

**If the result is in the prize ranks:** answer the host within the stated time; deliver the write-up, the code and the environment. The public repository is a new repository made from a clean export that has been scanned for other people's material, competition data, personal paths and tokens. Never push the working history.

## 11. Mistakes we have already paid for

| Mistake | Guard |
|---|---|
| Conclusions drawn for days from a wrong assumption about which test record was public | state such assumptions in an assumption register with their grade; test them with a planned one-change submission early |
| A write-up that said one thing while the code did another | the audit checks the write-up's claims against the files |
| Two sessions uploading the same file | one owner, a lock file, a gate script |
| Timers lost while the computer slept | by-hand commands in the hand-off; important steps are not left to a timer |
| Times in the log written from estimates | every time from the clock |
| An old cached input from older code used for a new final | rebuild an old route and compare before proposing it |
| Several hedges stacked in the second final; one cost its full worst case and cancelled a real gain | rule 6 |
| A real improvement put only into the hedge file because its estimated gain looked small | when the physical reason is sound and the stake is large, test it properly and put it in both, or in neither |
| Advice against a change that turned out right, and a rejected change adopted that turned out wrong | record the recommendation, the decision and the outcome in the ledger, and read the hit rates before the next call |
| Other participants' notebooks committed to git | ignore file from the first commit; clean export for anything public |

## 12. Checklist before any submission

- [ ] A ledger row with the predicted score, a range and what the result will decide.
- [ ] Validation on every hold-out, with the spread.
- [ ] The file passes the format check and the audit.
- [ ] A blind review (skill `blind-review`) found no unanswered objection; its file is named in `EXPERIMENTS.md`.
- [ ] The number of variants tried before this one passed is written next to its gate.
- [ ] It rebuilds from code.
- [ ] Not a duplicate of a file already on the list; slots counted for the current UTC day.
- [ ] Allowed by `RULES.md`; if it uses the board, a row in "Uses of the public board".
- [ ] The user's yes, or a standing authorization that covers it.
- [ ] After the score: ledger result, `EXPERIMENTS.md`, hit-rate table, and `HANDOFF.md` if the state changed.

## 13. What ClimX added to the method (12-09)

Written after a review of the first five days, in which the process held on rules and logging but lost time in three ways: two slots expired unused, one judgement ("the teams above us fit the board") stood for a day without a test, and one derived number (the curvature of the score in the warming path) was taken from the wrong end of its range.

1. **Assumption register** (`docs/PROBLEM.md`, last section). Every belief a decision rests on gets a row: the belief, its grade (S/T/R/N/J), what would break it, when it was last checked. A row graded J or R is re-tested before a second decision is built on it. When the leaderboard contradicts a row (many teams above a "ceiling"), the row is wrong until shown right.
2. **Idea backlog** (`IDEAS.md`). One row per idea: mechanism, expected gain, spread (how far the board score can move either way), cost in hours and Kaggle sessions, the gate, status, the number that closed it. New ideas go there first, not into a session's memory. Sorted by value per cost; the top of it is the next session's work.
3. **Run registry** (`logs/runs.jsonl`, in git). *Status 12-11: not built (`IDEAS.md` B2, deferred); until it exists, the `LOSO` lines of the downloaded kernel logs in `cache/` are the registry and gains are judged against the stated noise.* Every hold-out run appends one line: clock time, git commit, command, settings, hold-out, total, late window, the 15 per-index scores, path of the saved prediction. Prose in `EXPERIMENTS.md` explains; the registry is what gets compared. Two runs are compared per index with a paired bootstrap over regions (`research/compare_runs.py`), so "a gain below the noise" is a measured statement.
4. **Slot calendar** (top block of `HANDOFF.md`). Each remaining upload day has a candidate and a fallback named a day ahead. The candidate is on disk, checked and in the ledger by 22:00 IST the evening before; the upload question goes to the user then, not after more development (guard for M5).
5. **Know what the board is.** Here the organizers state that the public board is the final ranking (no hidden split). Then: the best selected upload is the result; an unused slot is a lost draw; two finals are the two best scores, not a main file and a hedge. Section 5's warnings about a small public sample do not apply; the ban on fitting to the board (their rule) applies in full: every uploaded file is a complete, code-built variant with its reason from the training data written in the ledger first, one change per file, never a second value on an axis after the first was scored.
6. **A plan is reviewed before it costs a day.** The session that writes a plan gives it to an independent reviewer (reads the plan, the logs and the code; not the author's reasoning) with one question: what in this plan will fail or is already known to be false. Its objections are answered in the plan.
7. **Session protocol.** Start: `date`; top block of `HANDOFF.md`; the slot calendar; the first five rows of `IDEAS.md`; `kernels status` of everything listed as running; the submissions list; the divergence triggers of section 14. If today's slot has a checked file, the upload question goes to the user first, before any new work. End: results in the registry and `EXPERIMENTS.md`; `HANDOFF.md` top block rewritten; `IDEAS.md` statuses; commit; a brief for the next session in `plans/NEXT_SESSION.md` (what to do first, what is running, what needs the user).

## 14. The approach for Claude sessions: take the path others will not, and keep it honest (12-11)

Written from three research reports (`reports/Kaggle AI agent practices.md`, `reports/ClimX situation and best plan.md`, `reports/Making Claude take the hard path.md`). What they found, in one paragraph: LLM agents in Kaggle work rarely lose for lack of ideas. They lose on discipline: invalid files, a validation number over-trusted at selection, scores gamed where the scorer is visible, conclusions written into memory and believed later, ceilings declared early. Models and the teams that use them also converge: in one study only 5 % of 4,000 generated ideas were not duplicates; lower idea diversity cost 7-8 medal-rate points on MLE-bench, and temperature changed nothing. Our validation discipline is already better than most agent loops. What we lacked was breadth of search (24 of 25 ideas in one method family), blind review, and one current state.

**How a session thinks**
1. **Start from what decides the score, not from the last idea.** Before choosing work, read the per-index and per-region losses and the assumption register (`docs/PROBLEM.md` section 10). Ask: where is the field not looking (the exact metric form, index definitions, calendar, what the truth run shares with the training runs, physical thresholds, variance of an expected value)?
2. **Name the consensus before proposing.** Write down what the plateau does (`docs/COMMUNITY.md` 7.6) and what our backlog already holds; an idea that is a small tweak of either is ranked as such, not as new.
3. **Prefer the less correlated candidate at equal evidence.** Behind in a winner-take-all contest, a candidate that differs from the field is worth more than one that moves along the field's own axis by the same expected amount. Expected gain still has to pass the gate; this only orders the queue.
4. **Attack our own ceilings.** A ceiling is a measurement of one method family with stated assumptions; write which. When teams sit above a ceiling, that row is wrong until shown right (section 13.1).
5. **Generate wide, kill cheap.** Many ideas, then a rule check (quote the rule), a size estimate, and the cheapest test that can kill it (cached arrays in minutes, then lite, then native). 12-11 example: the CDD idea was true in the code and worth 0 in the data, settled in two minutes of CPU.
6. **Count comparisons.** Write how many variants were tried before one passed; a pass after many tries at one or two times the noise is provisional.
7. **A finding needs its number and its run;** an agent's explanation is a hypothesis. Wrong findings already had to be corrected three times here (F15, F16, a QDM closure).
8. **Ask the decision early.** The upload question goes out as soon as a file is checked; two slots were lost to waiting. Score-shaped edits of daily fields (like the saturated-cell rule) go to the user with their honest statement before they are built.

**Triggers for a divergence pass** (skill `divergence-pass`, one fresh proposer that does not see HANDOFF, plans, reports or LESSONS):
- the start of a new phase or a new competition;
- the top five rows of `IDEAS.md` are all one method family;
- two working days without a gain that passed a gate;
- the user asks for ideas other teams would not try.

**What the hard path never means:** a rule bent (N1, N1b, N3 in `RULES.md`), a file shaped by board scores, an untested contrarian upload, or outside climate data. On a board that is the final ranking, a slot is a draw that counts; spend it only on a file with a mechanism that passed its gate.

**Cost so far:** one divergence pass is about 10-15 minutes of an Opus agent; one blind review is a few minutes of a Sonnet agent. Both are cheap next to one GPU build or one slot.
