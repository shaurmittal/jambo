# Brief for Shaurya's second Claude Code on the web: you finish three pieces the Mac was building

Written on 28 Dec 2026 at 12:25 IST by Shaurya's Claude Code session on his Mac (the integrator). `ml/docs/parallel-build-guide.md` stays the working agreement. Read it in full first, then this.

## Why you exist

Shaurya's Mac crashed at about 12:15 IST with a full disk. It was running three builders, two test runs and a merge round at once. From now on the Mac only tests and merges, one job at a time, and the building it was doing moves to you. Nothing was lost: every builder had committed, and the three branches are on GitHub.

## Who works where

| Session | Branch | The only paths it edits |
| --- | --- | --- |
| Shaurya + Claude Code on his Mac (the integrator) | `shaurya/simulation` | It tests and merges the others. It builds nothing heavy any more |
| Shaurya + Claude Code on the web (the world lane) | `shaurya/world` | `ml/src/jambo_ml/simulate/world/`, `ml/tests/world/`, `ml/docs/world/` |
| Shaurya + a second Claude Code on the web (you, the wiring lane) | `shaurya/record-habits`, `shaurya/wire-drops`, `shaurya/four-week-score`, and new `shaurya/wire-*` branches | The runtime: `ml/src/jambo_ml/simulate/` outside `world/`, `realism/` and `audit/`. Also `ml/src/jambo_ml/metrics/`, `experiments/` and `models/`, the tests of all these, and `ml/docs/data-card-synthetic-v1.md` |
| Ishnoor + Claude Code in the cloud (the checks lane) | `ishnoor/checks` | `ml/src/jambo_ml/simulate/realism/`, `ml/tests/realism/`, `ml/docs/realism/` |
| Ishnoor + Codex (the audit lane, not started yet) | `ishnoor/audit` | `ml/src/jambo_ml/simulate/audit/`, `ml/tests/audit/`, `ml/docs/audit/` |

Branches do not stop two sessions from colliding. Separate files do.

- **The world's folders are not yours.** A piece of the world is wired by calling it. If the world's code has to change, write what you need on issue #1 for the world lane.
- **The lists of the checks lane and the audit lane.** A new setting needs a line in `realism/gate.py` (`KNOWN_OPTIONS` or `ANNOUNCED_OPTIONS`) and in `audit/dice.py` (`FOR_TRAINING`, `WITH_HABITS`). Say the setting's name on issue #1 first. If a test still fails only because a name is missing from such a list, add that one line, change nothing else in those folders, and say in your handoff that you did.
- **You never push to `shaurya/simulation` or `main`.** The integrator merges your branches after testing them on a clean copy.

## Setup

```bash
git fetch origin
git checkout shaurya/record-habits
cd ml
uv sync
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

- **If your environment only lets you push a branch it named itself,** merge the branch you are working on into it, keep working there, and say its name in every handoff. Never force-push.
- **What the checks print on `shaurya/simulation` today** (`2d937fc`): 2,686 tests pass, 6 are skipped, none fails, and no file needs formatting.
- **Run every `uv` command from the `ml/` folder.**
- **Bring the shared code in with a merge, never a rebase:** `git fetch origin` and `git merge origin/shaurya/simulation` at the start of every piece and again before you say a piece is ready.

## Read these before you write code

1. The top entry of `ml/docs/handoff-for-ishnoor.md`: where every setting stands.
2. `ml/README.md` and the data card `ml/docs/data-card-synthetic-v1.md`.
3. `.claude/rules/ml.md`: the rules for measuring. They load by themselves when you work in `ml/`.
4. One finished piece of wiring as a pattern: the commits of `ishnoor/wire-codex` that are merged in `9ee649e` (`assembly.py`, `assembly_back_office.py`, `generate.py`, and `tests/integration/test_sim_world_owner_habits.py`).
5. For each world piece you wire, the last section of its document in `ml/docs/world/`: "What the runtime has to change to switch it on".

## The rules of wiring

1. **Off by default, and off means nothing moved.** Both reference runs keep their fingerprints. From `ml/`:

```bash
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 \
  --out /tmp/reference-none
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 \
  --price-replay --store-product-rules --store-operation-rules --store-traffic-rules \
  --cartons --supplier-bills --store-range --low-traffic-floor --cash-for-range \
  --flexible-launch --partial-refills --sold-is-established --flat-weekends-27 --out /tmp/reference-thirteen
```

The first prints a fingerprint that starts `eb5db267`, the second `5ac9bc26`. `tests/integration/test_sim_stored_fingerprint.py` holds two small ones as well. A stored fingerprint is changed only with a row in `docs/DECISIONS.md` that says which rows of the data moved and why.

2. **Tests first.** Write the failing test, see it fail, then write the code.
3. **Each draw has its own name.** `uv run python -m jambo_ml.simulate.audit.dice` must still say that no two stores and no two effects share dice.
4. **A short run is the beginning of a longer run of the same seed.**
5. **What is hidden stays hidden.** What a store draws goes into the private manifest. No new column in an observed table, and nothing hidden in the list of forecast features (`observations/features.py`).
6. **A run made twice is the same run.** Try a new setting once with `--check-repeat`.
7. **The data card gets a row** for every new setting, and the test of the data card passes.
8. **Measure on the four development seeds:** 42, 7, 11 and 23, with 32 stores and 480 days, with the setting off and on. Report what a shopper misses (first choices not met) over the whole run and after day 90, the worst store, and the money at the end. Never compare two medians. Say "computed once" for a number no second program has checked.
9. **Mind your disk.** Make runs under `/tmp` or the ignored `ml/data/synthetic_v1/`, and delete a run when you have its numbers. Never commit generated data.

## Work, in this order

### 1. `shaurya/record-habits` (`bf92d5d`): find out where it stopped, then finish it

A new setting `record_habits`, off by default. Each store draws its own record keeping: how often a delivery is typed in wrong and by how much, how often and how late a day's sales are entered, how much stock goes missing and how much of that is theft. The code is in `simulate/record_habits.py` and `troubles.py`, with tests in `tests/core/test_sim_record_habits.py` and `tests/integration/test_sim_world_record_habits.py`. The builder was stopped by the crash and left no report, so trust nothing until you have run it.

- Run the whole suite, both reference fingerprints, `audit.dice` and one run with `--check-repeat`.
- Check that every range holds today's value and that the data card says each range is an assumption.
- Run `uv run python -m jambo_ml.simulate.realism.fixed --runs <a run with every habit on>` and see that the four numbers it listed as the same in every store are gone: the longest delay of a late entry (120 minutes), the chance of a wrong receipt (0.03), and the shares of damage (0.3) and theft (0.7).
- Measure on four seeds (rule 8).
- Merge `origin/shaurya/simulation` in, run everything again, and say on issue #1 that it is ready.

### 2. `shaurya/wire-drops` (`f6d7f8d`): check `range_drops`, then wire `style_markdowns`

`range_drops` is wired: the owner drops slow items at a review, a hidden table `range_drops` says what was dropped and when, and the two simple buying rules leave dropped lines out. `style_markdowns` (one markdown for all sizes of a shoe) is in the world and is not wired. The world lane's note says the runtime's `_line` must pass `marked_bps=`. Read `ml/docs/world/` for both.

- Check `range_drops` the same way as piece 1, then wire and check `style_markdowns`.
- What the world lane measured, computed once: with drops, 79 of 128 stores drop something, 637 of 5,950 items, and shoppers miss 13.8% against 13.6%. With style markdowns, two sizes of one shoe have different prices in 6.4% of cases against 68.3%. Your runs should land near these. If they do not, say so.
- This branch is based on an older `shaurya/simulation`. Expect conflicts when you merge the new one in, next to `supplier_habits` in `WorldOptions`, in `WorldBackOffice.__post_init__`, in the lists of options in the tests, and in the data card. Keep both sides.

### 3. `shaurya/four-week-score` (`9f8bb4d`): make the table Shaurya is waiting for

Shaurya decided on 28 Dec to score a model two ways, side by side: the daily score (WRMSSE) and the total of the next four weeks for each item. Beside both stands a yardstick, a forecast that knows every hidden setting and not the later chance. An eleventh baseline is added: the last 28 days with one weekend number per store. The code and the documents are on the branch. What is missing is the table.

- Run the whole suite. `ml/results/leaderboard.csv` must be the same file, byte for byte, as on `main`. The four-week scores go to `four_week_scores.csv` beside it.
- Run the baselines with `--yardstick` on the four development seeds, with the thirteen settings. Read `ml/src/jambo_ml/experiments/synthetic_baselines.py` for the command.
- Post one table on issue #1 in plain words: every method, both scores, the yardstick last. Under it say in two sentences what the table shows. The audit lane's numbers to compare with are in `ml/docs/audit/FINDINGS.md`, finding T1.
- **Do not ask for this branch to be merged.** The integrator shows Shaurya the table first.
- Baselines are simple rules, such as "the last 28 days". Running them is not training. **Train no model**: no gradient boosting, no neural network, nothing that is fitted. That waits until the bar of ML-4 in `docs/06-ml-plan.md` is met.

### 4. After those

- Wire what the world lane finishes next. It has announced `fixed_costs` (rent and wages).
- Two gaps in the runtime that nobody has started: the owner pays for the true units of a delivery while the stock record stays wrong (`_settle_with_a_bill`), and a third box for one order in the purchase ledger. Write three lines on issue #1 before you start either.

## Saying that a piece is ready

Comment on issue #1 of `shaurmittal/jambo`. Start the comment with `**Wiring lane (Shaurya's second web Claude), <day>, <time> IST:**` and run `date` before you write the time. Give the branch, the commit, how many tests passed, skipped and failed, the two reference fingerprints, the numbers of rule 8, the names of new settings, and anything you changed outside your paths. The integrator's watcher sees the comment.

End every session with the handoff of the working agreement: branch, commit, pushed or local, files changed, tests run and any failure, interface changes, and the next dependency.

## Rules that have no exception

- **The VN2 Inventory Planning Challenge and the Hugging Face bundle `LemeBase/hackathon-retail-sets` stay closed.** Nobody downloads, opens, reads or summarises them, and nobody uses a number that comes from them, until the simulator, the model and the scores are frozen.
- **Real data only tests.** No range in the simulator comes from a dataset.
- **No model training.**
- **Never push to `main` or `shaurya/simulation`. Never force-push, reset, stash or clean another session's work.**
- **Never commit generated data, credentials or merchant records.**
- **The latent rates, weights, simulation IDs and random seeds stay out of model features.**
- **Write for two founders who are new to this.** Plain words, and say what you checked and what you did not.
