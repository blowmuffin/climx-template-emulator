# IDEA_QUEUE — ideas ready to test, written by the idea session, taken by the runner session

Two sessions share this folder (user, 2026-12-13):
- **Idea session** ([Kaggle agent coding research](claude://claude.ai/epitaxy/local_eb88ff68-8036-45c3-ab41-3ca6652c1bf3), `local_eb88ff68-8036-45c3-ab41-3ca6652c1bf3`): finds new ideas only (divergence passes, diagnostics on saved arrays, literature, kill tests that take minutes on the CPU). It does not push notebooks, build files or upload. It writes rows here, ranked, with a mechanism, first test, kill criterion and a draft gate.
- **Runner session** (the session that owns Kaggle, builds and uploads): takes the top row with status `ready`, writes its gate into `IDEAS.md` before any run (as always), runs it, and sets the status here (`taken <time>`, then `passed` / `closed <number>` with the log name).

Facts both sessions work from: `FACTS.md` (curated) and `logs/RUNS.md` (every hold-out result line, generated). After every `kernels output`, a project hook (`.claude/settings.json`, `research/collect_runs.py --hook`) rewrites `logs/RUNS.md` / `logs/runs.jsonl` and appends new rows to `logs/INBOX.md`; the idea session reads and clears the inbox. The runner also sends the idea session (named "Kaggle agent coding research") a one-line SendMessage when a result settles a gate.

Idea session loop (user, 2026-12-13: "keep getting new ideas until we are really out of them"): divergence passes with two blind proposers, each on its own lens, then kill tests on cached arrays; only survivors enter this table. **Stop rule:** two passes in a row with no survivor. Deadline logic: a row is useful for the 12-15 slot only if lite and one native GPU run can test it by 12-14 evening.

Status values: `ready`, `taken <time> by runner`, `passed <numbers>`, `closed <numbers>`, `withdrawn <reason>`.

| rank | id | idea (mechanism in one line) | first test (cost) | kill criterion | draft gate | status |
|---|---|---|---|---|---|---|
| 1 | Q1 (pass 8b #2) | **Sub-monthly temperature response**: fit the level slope of daily tas/tasmax/tasmin with a 15-day (or 3-harmonic) seasonal shape instead of 12 monthly knots linearly interpolated; the counts GSL, FD, ID, SU, TR are decided at the 0 / 25 degC crossing days. Free count passed (`research/d8b_seasoncount.py`, lite, 12-13): RMS(15-day slope - interpolated monthly) near crossings 0.082 K/K vs shuffled placebo 0.042 (sd 0.003). **Size small:** 0.07 K/K x 0.34 K build template distance = 0.024 K at the crossings, about 0.1 day/yr in the counts: **+0.0001 to +0.0003 expected, below native noise**; take only if capacity is free | new cfg key in `core.Response` (e.g. `sdoy=15`; off = bit-identical), Opus 1-2 h, then lite 3 hold-outs (5 min) | lite sum (370+126) below +0.001 vs 0.24464 / 0.06346 / 0.28166, or 585 below -0.0005 | A36 common gate on lite, then native 370+126 against the v14k-cfg reference | ready (low priority) |
