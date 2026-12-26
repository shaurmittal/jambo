---
paths:
  - "ml/**/*"
---

# ML rules

- Read `docs/06-ml-plan.md` before working here. It explains what we forecast, how we judge a model and what to build in which order.
- Every model is compared with the baselines on the same backtest before anyone calls it better. A result without a baseline next to it is not a result.
- Never let information from the future reach a model. Features for a forecast made on date D use only data known before D. Splits are by time, never random. Write a test that fails if a feature uses future data.
- Report results as they are, including when a new model loses. Append every experiment to `ml/results/leaderboard.csv` with the date, data version, model, settings and metrics.
- Simulated data may train a model only as `docs/06-ml-plan.md` describes under "Training on simulated data": many randomized businesses from a program, never rows written by a language model. Such a model is tested on real data it never saw, against the baselines, before anyone calls it good. Files that hold simulated data have `synthetic` in their name, and every leaderboard row says what the model was trained on.
- A store's data is read to make that store's predictions. Do not train, tune or keep a fitted model on it, and do not combine stores' data. `docs/06-ml-plan.md` sorts methods into fixed, fitted on the spot, and trained and kept, under "Store data".
- Every method is called through the model interface (ML-1), and its record says what it was trained on, so one can replace another without the product changing.
- Jambo-Frontier is for evaluation only. Nothing is fitted or tuned on it.
- Raw data never goes into git. Datasets live in `ml/data/`, which is gitignored, and each one has a short README with its source and license.
- Store data from pilot stores is confidential. It stays out of notebooks that get shared, out of prompts to outside services, and out of logs. Customer phone numbers and names are never used as features.
- Use `uv` for the environment. Code is typed, formatted with `ruff`, and tested with `pytest`. Notebooks are for looking at data, and anything that matters moves into `ml/src/`.
- Set and record random seeds so a run can be repeated.

## What ML-0 set up

- "M5" under `ml/` and in `docs/06-ml-plan.md` is the Walmart dataset. It is not Milestone 5 of the web app.
- Run everything from inside `ml/` with `uv run`. Before saying a task is done, run `uv run ruff check`, `uv run ruff format --check` and `uv run pytest`.
- Sales tables are long polars tables: `series_id` (text), `date`, `y` (a decimal number), one row per product and day with no day missing. `check_sales_table` in `backtest/table.py` enforces it.
- A method is tested with `run_backtest`. It is handed the rows before the test date and, for later days, only the columns named in `known_ahead`. Never put sales or price in `known_ahead`, and never give a method its own copy of the full table.
- Run an experiment with `run_and_record` so it lands in the leaderboard, win or lose. Commit the code first: a row marked `-dirty` cannot be repeated for sure.
- Rank models by WRMSSE, and read RMSSE, MASE and bias next to it. MASE alone rewards forecasting zero for products that rarely sell.
- The M5 terms forbid passing the data on. Charts and saved forecasts made from it go in `ml/reports/` and `ml/data/`, which are gitignored.
- Python that reads a downloaded dataset from a scratch script runs with `python -I`.

## The store simulator (S1, from the founders' parallel build guide)

- Read `ml/docs/parallel-build-guide.md` before touching `ml/src/jambo_ml/simulate/`. It splits the work between two founders and says who owns which files.
- **Ishnoor owns `simulate/world/`, `ml/tests/world/` and `ml/docs/world/`. Never edit them.** Shaurya's side is everything else under `simulate/`, `ml/tests/core/`, `ml/pyproject.toml`, the lockfile and CI. Nothing in the runtime is imported by `world/`.
- Simulator work happens on the branch `shaurya/simulation`, in its own folder beside the repo (`../jambo-shaurya-sim`, a git worktree). Web work stays in the main folder. Never reset, stash, clean or force-push. Merging and pushing are Shaurya's to do.
- A run writes an observed layer and a hidden layer (`simulate/observations/`). Nothing from the hidden layer, and no run id, event id, sequence number or seed, may become a model feature. The columns a model may see are the list `FEATURE_ALLOWLIST` in `observations/features.py`.
- A forecast made at a cutoff sees only rows with `available_at` before it. A row available exactly at the cutoff is left out. Rows are only ever added: a correction is a new row and never changes an old one.
- Observed rows are numbered by themselves (`obs-000001`). Do not number them with the hidden events: a gap would show that a shopper left with nothing.
- The order of events depends only on the events (time, then kind, then id), never on the order they were handed in. The same case must give the same rows in any batch.
- The stand-in store and the two-size case are in `ml/tests/core/sim_fixture.py`, and stay in tests. Test files in `ml/tests/` need names that differ across folders (there is a `test_run.py` in `backtest/`), so the simulator's start with `test_sim_`.
