# Brief for the fourth session: the audit lane

Written on 28 Dec 2026 at 01:52 IST by Shaurya's Claude Code session, on Shaurya's instruction. It adds a fourth lane to `ml/docs/parallel-build-guide.md`, which stays the working agreement. Read that guide in full first, then `ml/docs/checks-session-brief.md` (the third lane's brief, for how the lanes work together), then this.

## Who works where

| Session | Branch | The only paths it edits |
| --- | --- | --- |
| Shaurya + Claude Code (the integrator) | `shaurya/simulation` | The runtime and everything not listed below. It tests and merges the other three |
| Ishnoor + Codex | `ishnoor/simulation` | `ml/src/jambo_ml/simulate/world/`, `ml/tests/world/`, `ml/docs/world/` |
| Ishnoor + Claude Code (the checks lane) | `ishnoor/checks` | `ml/src/jambo_ml/simulate/realism/`, `ml/tests/realism/`, `ml/docs/realism/` |
| Shaurya + Claude Code on the web (you) | `shaurya/audit` | `ml/src/jambo_ml/simulate/audit/`, `ml/tests/audit/`, `ml/docs/audit/`. All three are new |

Branches do not stop two sessions from colliding. Separate files do. You edit nothing outside your three folders.

## Your job in one sentence

The other three sessions build the simulator and judge whether its stores are varied. You try to break it: you look for ways a model could cheat on this data, for habits it would wrongly learn, for numbers in the documents that are not true, and for tests that would not notice a fault.

## The one rule that makes you useful

**You never fix what you find.** You report it with the smallest example that shows it, the number that measures it, and whose file it is in. The session that owns the file fixes it, and you check the fix. An auditor who repairs the code is no longer independent of it.

If you need a change outside your folders (a helper, a column, something in `ml/pyproject.toml`), ask for it in your handoff file with one example input and the output you expect, and carry on with something else.

## Setup

You are a cloud session with a copy of the repository to yourself.

```bash
git fetch origin
git checkout -b shaurya/audit origin/shaurya/simulation
cd ml
uv sync
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

- **The branch name.** Use `shaurya/audit` if you can push it. If your environment only lets you push a branch it named itself (for example one that starts with `claude/`), keep that branch, bring `origin/shaurya/simulation` into it with `git merge origin/shaurya/simulation`, and say the branch's name in your first handoff. Never push to any other branch, and never force-push.
- **What the checks print today** (on `4a1cfc9`): 1,964 tests pass, 6 are skipped, none fails, and no file needs formatting. Anything else is news: report it.
- **Say what your machine has** in your first handoff: processor cores, memory, disk. Everything below works on runs of 32 stores, which take about half a minute to make. Do not make a run of 1,000 stores unless a task needs it.
- **Run every `uv` command from the `ml/` folder.** If `uv` is missing, install it.
- **Nothing you generate survives the session.** That is fine: make it again from the seed.

## The data: you make it, nobody sends it

Generated data is never committed. The same seed on the same code writes the same files, and a run's fingerprint proves it. Runs go under `ml/data/synthetic_v1/`, which git ignores.

The settings proposed for training data are thirteen (`docs/DECISIONS.md`, Dec 28). This is the run you will use most:

```bash
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 32 --days 365 --first-day 2026-01-05 \
  --price-replay --store-product-rules --store-operation-rules --store-traffic-rules \
  --cartons --supplier-bills --store-range --low-traffic-floor --cash-for-range \
  --flexible-launch --partial-refills --sold-is-established --flat-weekends-27 --jobs 4
```

| Run, 32 stores, 365 days from 2026-01-05 | Fingerprint on Shaurya's Mac, first eight characters |
| --- | --- |
| Seed 42, no setting changed | `eb5db267` |
| Seed 42, the thirteen settings | `5ac9bc26` |
| Seed 7, the thirteen settings | `77a48891` |
| Seed 11, the thirteen settings | `20bf091d` |
| Seed 23, the thirteen settings | `8c66efe7` |

- Each run folder has `manifest.json`, `run_report.md`, an `observed/` folder (what a store's own systems would hold) and a `hidden/` folder (the truth, which a store never sees). `ml/docs/data-card-synthetic-v1.md` explains every table, column and setting.
- **A model is given an export, never a run folder.** `uv run python -m jambo_ml.simulate.export --run <run> --as-of <a moment in UTC> --out <a new folder>` writes what the stores could see strictly before that moment, with nothing hidden.
- Seeds 42, 7, 11 and 23 are development seeds. Never call them test seeds.

## Tasks, in this order

### 1. The same files on your machine

Make the five runs of the table and compare the fingerprints. Equal: say so in your handoff. It would be the third machine. Not equal: stop and report which tables differ (the run report has a hash per table), your Python version, your processor and your operating system.

### 2. Attack an export

A model will be scored on recovering what shoppers wanted, including those who left with nothing, from what a store's systems show. If the visible rows give that away through a side door, a good score means nothing.

- **Read the earlier audits first:** `ml/docs/leak-audit-2026-12-27.md` (two audits, on older settings). A third audit of the thirteen settings was started on Shaurya's Mac on 28 Dec at 01:40 by a throwaway agent. Its report will be in `ml/docs/` and in `ml/docs/handoff-for-ishnoor.md`. Start where those stop, and test again whatever they call closed.
- **An attack counts only if its input is the export.** The hidden tables are for scoring. Give, for every attack, what an honest method reaches on the same question, so that "better than honest" has a number.
- **Make each attack repeatable.** One function per attack in `simulate/audit/`, with a test on a small hand-made case, and one command that runs all of them on any run and prints a table: the attack, its score, the honest score, and "leaks" or "holds". The freeze, and every change after it, can then be checked in a minute. This is the part nobody has built.
- **Look hardest at what is new since the earlier audits:** mixed-size cartons, supplier bills and credits, partial refills, the cash table, per-store rules, and two runs of one seed under price replay.

### 3. Habits a model would wrongly learn

These are not side doors. They are regularities of the generator that real stores do not have, and a model trained here would lean on them. Two were found by counting on 28 Dec (`ml/docs/realism/FORMS.md`): in about six stores in ten a markdown sells nothing more, and a run has four suppliers whatever its number of stores.

- **Find the ones nobody has listed.** The known ones are in the data card under "What it cannot do yet" and "Oddities worth knowing". Do not repeat those.
- **Measure each by what it is worth to a cheat.** Write the simplest rule that uses the habit and nothing else (for example "nothing launches after day 60, so forecast zero for any new item later") and score it beside the honest baselines, which run on an export with `uv run python -m jambo_ml.experiments.synthetic_baselines --run <export> --results-dir <a folder of your own>`. Always give `--results-dir`: without it the command adds lines to `ml/results/leaderboard.csv`, which is committed and is not yours. A habit that a one-line rule can turn into a good score comes first in your report.
- **Say who would have to decide.** Whether 60% is the right share of stores where markdowns do nothing is a founder's judgement. Whether an id leaks is an engineer's fix. Keep the two lists apart.

### 4. Is every number in the data card true

`ml/docs/data-card-synthetic-v1.md` is what a person reads to decide whether to trust a model trained here.

- **Recompute** the section "With the settings proposed for training data" from runs you made yourself, with your own code. Do not import `simulate/measure.py` for your numbers. Read it for the definitions.
- **Check every row of "Settings you can change" against the code:** the default, what the setting does, and each number in the sentence. A row that describes what the code used to do is a finding.
- **Check "What a model may see"** against the export: every allowed column exists, and nothing allowed is hidden truth.
- Report each mismatch with the sentence, what you found, and how you found it.

### 5. Would the tests notice a fault

Work in a scratch copy of the code that you never commit.

- **Plant one fault at a time,** of the kind that would spoil training data without stopping the program: a request id copied into a visible column, a day taken from the UTC time, a sale counted twice, a setting that is ignored, a random stream shared between two effects, a hidden table written into `observed/`.
- **Run the tests.** A fault that every test lets through is a finding: say which fault, in which file, and what a test for it would assert.
- Aim for the twenty faults you think most likely, not for a percentage.

## Rules that are easy to break

- **No real data at all.** Your lane needs none. Do not download any dataset. Do not open the VN2 Inventory Planning Challenge or the Hugging Face bundle `LemeBase/hackathon-retail-sets`, or anything derived from them: that dataset stays closed for the final test.
- **No model training.** Small fits that measure a leak (a correlation, a logistic regression, a tree) are fine. Training a forecasting model is not, until the founders say so.
- **A day is the store's own local day,** never the date of a UTC time. Stores are in four time zones.
- **Never compare two medians.** Compare each store with itself, or give the counts.
- **A sentence about a table is checked like the table.** Before you publish numbers, have a separate agent recompute them from the files with its own code, or say plainly "computed once".
- **Run `date` before you write a time.**
- **Never commit data** or credentials. Small hand-made cases live in test code.
- **Tests first.** `uv run ruff check`, `uv run ruff format --check` and `uv run pytest` before every commit. `ruff format` also checks Python inside Markdown code blocks.
- **Nothing on `main`, no change to the web app,** and no merge into another session's branch.

## Talking to the other sessions

- **Your handoff:** `ml/docs/audit/HANDOFF.md`, newest entry first, with the time in IST. End each session with branch, commit, pushed or local, files changed, tests run and any failure, and what you need from whom.
- **Your findings:** `ml/docs/audit/FINDINGS.md`, one row per finding: what, the number, the seeds it was measured on, whose file, and its state (open, fixed in which commit, or left as it is and why).
- **Push `shaurya/audit` often.** The integrator watches GitHub, tests your branch on a clean copy together with the others, and merges it into `shaurya/simulation`. You never merge into or push to another branch.
- **Read after every `git fetch origin`:** `ml/docs/handoff-for-ishnoor.md` on `origin/shaurya/simulation`, `ml/docs/realism/HANDOFF.md` on `origin/ishnoor/checks`, and `ml/docs/world/HANDOFF.md` on `origin/ishnoor/simulation`.
- **A pointer for each handoff** goes as a comment on issue #1 of the repository, if you are able to comment there. Say there first when a finding blocks the freeze. If you cannot comment, the handoff file is enough.
- **Shaurya is new to machine learning and Ishnoor is not a programmer.** Explain what you found in plain words, say what you checked and how, and never ask either of them to choose between technical options: choose the simpler one, record it in your handoff, and go on.
