# IDEA_QUEUE — ideas ready to test, written by the idea session, taken by the runner session

Two sessions share this folder (user, 2026-12-13):
- **Idea session** ([Kaggle agent coding research](claude://claude.ai/epitaxy/local_eb88ff68-8036-45c3-ab41-3ca6652c1bf3), `local_eb88ff68-8036-45c3-ab41-3ca6652c1bf3`): finds new ideas only (divergence passes, diagnostics on saved arrays, literature, kill tests that take minutes on the CPU). It does not push notebooks, build files or upload. It writes rows here, ranked, with a mechanism, first test, kill criterion and a draft gate.
- **Runner session** (the session that owns Kaggle, builds and uploads): takes the top row with status `ready`, writes its gate into `IDEAS.md` before any run (as always), runs it, and sets the status here (`taken <time>`, then `passed` / `closed <number>` with the log name).

Facts both sessions work from: `FACTS.md` (curated) and `logs/RUNS.md` (every hold-out result line, generated). After every `kernels output`, a project hook (`.claude/settings.json`, `research/collect_runs.py --hook`) rewrites `logs/RUNS.md` / `logs/runs.jsonl` and appends new rows to `logs/INBOX.md`; the idea session reads and clears the inbox. The runner also sends the idea session (named "Kaggle agent coding research") a one-line SendMessage when a result settles a gate.

Idea session loop (user, 2026-12-13: "keep getting new ideas until we are really out of them"): divergence passes with two blind proposers, each on its own lens, then kill tests on cached arrays; only survivors enter this table. **Stop rule:** two passes in a row with no survivor. Deadline logic: a row is useful for the 12-15 slot only if lite and one native GPU run can test it by 12-14 evening.

Status values: `ready`, `taken <time> by runner`, `passed <numbers>`, `closed <numbers>`, `withdrawn <reason>`.

| rank | id | idea (mechanism in one line) | first test (cost) | kill criterion | draft gate | status |
|---|---|---|---|---|---|---|
