# Brief for the third session: Ishnoor + Claude Code, the checks lane

Written on 27 Dec 2026 by Shaurya's Claude Code session, on Shaurya's instruction. It adds a third lane to `ml/docs/parallel-build-guide.md`, which stays the working agreement. Read that guide in full first, then this.

## Who works where

| Session | Branch | The only paths it edits |
| --- | --- | --- |
| Shaurya + Claude Code | `shaurya/simulation` (side branch `shaurya/wire-world`) | The runtime and everything not listed below. It also merges the other two |
| Ishnoor + Codex | `ishnoor/simulation` | `ml/src/jambo_ml/simulate/world/`, `ml/tests/world/`, `ml/docs/world/` |
| Ishnoor + Claude Code (you) | `ishnoor/checks` | `ml/src/jambo_ml/simulate/realism/`, `ml/tests/realism/`, `ml/docs/realism/`. All three are new |

Branches do not stop two sessions from colliding. Separate files do. You edit nothing outside your three folders. If you need a change anywhere else (a shared helper, `ml/pyproject.toml`, something in `world/`), ask for it in your handoff file with one example input and the output you expect, and carry on with something else.

## Your job in one sentence

The other two sessions build the simulator. You find out whether what it makes is right: the same on a second machine, like real stores where it should be, and different enough from store to store.

## Setup

Codex works in its own copy of the repository (a cloud session started from the browser, or a folder on Ishnoor's laptop). You work in a copy of your own, so that neither session ever changes the files under the other.

**If you are a cloud session** (started from the browser, with the repository cloned for you): you already have a copy to yourself. Make your branch from the side branch and set up:

```bash
git fetch origin
git checkout -b ishnoor/checks origin/shaurya/wire-world
cd ml
uv sync
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

- **The branch name.** Use `ishnoor/checks` if you can push it. If your environment only lets you push a branch it named itself (for example one that starts with `claude/`), keep that branch, bring `origin/shaurya/wire-world` into it with `git merge origin/shaurya/wire-world`, and say the branch's name in your first handoff. Never push to any other branch.
- **What a cloud machine may not have.** Say in your handoff how many processor cores, how much memory and how much disk you have. If the thousand-store run does not fit, make 100 stores and say so. If you cannot download a real dataset because the network is closed, report it and go on to the next task: Shaurya's session can run that part.
- **Nothing you generate survives the session.** That is fine: make it again from the seed.

**If you are on Ishnoor's laptop** and a clone already exists there: look first (`git status`, `git worktree list`), do not switch its branch, never reset, stash, clean or force-push anything, and make a folder of your own next to it:

```bash
git fetch origin
git worktree add ../jambo-ishnoor-checks -b ishnoor/checks origin/shaurya/wire-world
cd ../jambo-ishnoor-checks/ml
uv sync
```

**In both cases:**

- **Why `shaurya/wire-world` and not `shaurya/simulation`:** everything since 13:22 on Dec 27 is on that side branch (Ishnoor's five options, traffic rules, the buying rules, the dollars table) until two small fixes on Codex's side land. It will be merged into `shaurya/simulation` as it is, so a branch made from it stays valid.
- **What the checks print today.** `pytest` reports one failure, `tests/world/test_policy_replay.py::test_replay_modes_are_independent_of_worker_order`. `ruff format --check` reports two files, `docs/world/SUPPLIERS.md` and `docs/world/MECHANISMS.md`. Both are known and are Codex's to fix (handoff entry 13:22). Anything else that fails is news: report it.
- **Run every `uv` command from the `ml/` folder of your own copy.** If `uv` is missing, install it.

## The data: you make it, nobody sends it

Generated data is never committed. It does not need to be: the same seed on the same code writes the same files, and a run's fingerprint proves it. Runs go under `ml/data/synthetic_v1/`, which git ignores.

```bash
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 --check-repeat
```

| Run | Fingerprint on Shaurya's Mac | Size and time there |
| --- | --- | --- |
| Seed 42, 32 stores, 365 days | `eb5db26777670cae759e9a472fdf957116db558f8dd458dcb979f3ec9f25e97d` | 70 MB, about half a minute to make with six cores |
| Seed 42, 1,000 stores, 365 days (`--stores 1000 --jobs 8`) | `110666459d79a9d8cd382f871841451858f7ef0e99cd59978cb092cbc6552ff4` | 2.3 GB, 30 minutes for the whole command, 3.6 GB of memory at the peak |

- Each run folder has `manifest.json`, `run_report.md`, an `observed/` folder (what a store's systems would hold) and a `hidden/` folder (the truth, which a store never sees). `ml/docs/data-card-synthetic-v1.md` explains every table and setting.
- Use as many `--jobs` as your machine has cores to spare. The fingerprint does not depend on the number of jobs.
- Check the free disk space before a large run.

## Tasks, in this order

### 1. The same files on a second machine

Make the 32-store run above with `--check-repeat` and compare its fingerprint with the table. Then the thousand-store run.

- **Equal:** write it in your handoff. It is the first proof that the files do not depend on the machine.
- **Not equal:** stop there and report it. Say which tables differ (the run report lists a hash per table), your Python version, your processor and your operating system. Do not try to fix it in the runtime. That is Shaurya's side.

### 2. Does the data look like real stores

ML-4 in `docs/06-ml-plan.md` asks for this, and nobody has started it. Read that section first.

- **Measure three things** on generated stores and on real ones, with the same code for both: the share of periods with no sales, the spread of sales, and how strong the weekly and yearly patterns are. Write each definition down with one small example worked by hand before writing code, in `ml/docs/realism/PLAN.md`.
- **Use only what a real store could have.** On the generated side read the `observed/` tables. The `hidden/` tables may be used to explain a gap, never to compute a measure that is compared with real data.
- **Real data to use:** the footwear and apparel set "Retail Transactions and Stocks Data" (Mendeley, DOI 10.17632/27x8mjm8k4.1, CC BY 4.0), and M5 (see `ml/README.md` for how the project loads it; its terms forbid passing the data on, so download it yourself). Keep every real file under the ignored `ml/data/` and confirm with `git check-ignore` before downloading.
- **Do not open** the VN2 Inventory Planning Challenge or the Hugging Face bundle `LemeBase/hackathon-retail-sets`, which contains it. One real dataset stays closed for the final test, the founders have not named it yet, and VN2 is the candidate.
- **Report, never tune.** The result is a table: for each measure, the range over generated stores and where each real set falls, with every gap listed. Do not suggest a new range for the simulator from a real set. The plan forbids choosing ranges from test data.
- **After that,** the second half of the same item: whether a classifier can tell generated series from real ones. `scikit-learn` and `lightgbm` are already installed. This is a measurement of the gap. It is not model training for the product, which stays forbidden until ML-4 is met.

### 3. Are a thousand stores different enough

From the thousand-store run: how much stores differ in size, range, sell-through, stockouts and seasonality, whether any two are near copies, and which settings in the manifest explain the differences. One report in `ml/docs/realism/`.

## Rules that are easy to break

- **A day is the store's own local day,** never the date of a UTC time. Stores are in four time zones.
- **Measure on the four development seeds,** 42, 7, 11 and 23. Never call them test seeds.
- **Never compare two medians.** Compare each store with itself, or give the counts.
- **A sentence about a table is checked like the table.** Before you publish numbers, have a separate agent recompute them from the files with its own code.
- **Never commit data,** generated or real, and no credentials.
- **Tests first,** small hand-made cases in the test code. `uv run ruff check`, `uv run ruff format --check` and `uv run pytest` before every commit. `ruff format` also checks Python inside Markdown code blocks.
- **No model training, no change to the web app, nothing on `main`.**

## Talking to the other sessions

- **Your handoff:** `ml/docs/realism/HANDOFF.md`, newest entry first, with the time. End each session with branch, commit, pushed or local, files changed, tests run and any failure, and what you need from whom.
- **Push `ishnoor/checks` often.** Shaurya's session watches GitHub for it and merges your branch into `shaurya/simulation`. You never merge into or push to another branch.
- **Read after every `git fetch origin`:** `ml/docs/handoff-for-ishnoor.md` and `ml/docs/overnight-log.md` on `origin/shaurya/simulation`, and `ml/docs/world/` on `origin/ishnoor/simulation`.
- **A pointer for each handoff** goes as a comment on issue #1 of the repository, if you are able to comment there. If not, the handoff file is enough.
- **Ishnoor is not a programmer.** Explain what you found in plain words, say what you checked and how, and never ask him to choose between technical options: choose the simpler one, record it in your handoff, and go on.
