---
paths:
  - "ml/**/*"
---

# ML rules

- Read `docs/06-ml-plan.md` before working here. It explains what we forecast, how we judge a model and what to build in which order.
- Every model is compared with the baselines on the same backtest before anyone calls it better. A result without a baseline next to it is not a result.
- Never let information from the future reach a model. Features for a forecast made on date D use only data known before D. Splits are by time, never random. Write a test that fails if a feature uses future data.
- Report results as they are, including when a new model loses. Append every experiment to `ml/results/leaderboard.csv` with the date, data version, model, settings and metrics.
- Jambo's own model is trained only on data from the simulator in `ml/src/jambo_ml/simulate/`, as `docs/06-ml-plan.md` describes under "Training on simulated data": many randomized businesses from a program, never rows written by a language model. Then it is frozen (no further training, tuning or fitting) and tested on real data it never saw, against the baselines, before anyone calls it good. Doing well on the simulator is not evidence about real stores.
- Real public data only tests that model. It never trains it, tunes it or sets a range in the simulator. One real dataset stays closed until the simulator, the model and the scores are frozen (the founders choose which). Models trained on M5 in ML-0 are practice and never ship.
- Check a dataset's licence and terms before using it. Test only on fields it really has: do not make up sizes or any other missing field.
- Files that hold simulated data have `synthetic` in their name, and every leaderboard row says what the model was trained on.
- A store's data is read to make that store's predictions. Do not train, tune or keep a fitted model on it, and do not combine stores' data. `docs/06-ml-plan.md` sorts methods into fixed, fitted on the spot, and trained and kept, under "Store data".
- Every method is called through the model interface (ML-1), and its record says what it was trained on, so one can replace another without the product changing.
- The two older simulators in `~/Downloads` (`jambo-retail-simulator` and `Jambo-Frontier`) are retired (Dec 27, 2026). Do not build, train or test on them.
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
- Compare models on two scores side by side, WRMSSE (daily) and the four-week miss (`metrics/four_weeks.py`, written to `four_week_scores.csv`), and read RMSSE, MASE and bias next to them. The daily one alone is mostly chance (audit, T1). MASE alone rewards forecasting zero for products that rarely sell.
- The M5 terms forbid passing the data on. Charts and saved forecasts made from it go in `ml/reports/` and `ml/data/`, which are gitignored.
- Python that reads a downloaded dataset from a scratch script runs with `python -I`.

## The store simulator (S1, from the founders' parallel build guide)

- Read `ml/docs/parallel-build-guide.md` before touching `ml/src/jambo_ml/simulate/`. It splits the work between two founders and says who owns which files.
- **Ishnoor owns `simulate/world/`, `ml/tests/world/` and `ml/docs/world/`. Never edit them.** Shaurya's side is everything else under `simulate/`, `ml/tests/core/`, `ml/pyproject.toml`, the lockfile and CI. Nothing in the runtime is imported by `world/`.
- Simulator work happens on the branch `shaurya/simulation`, in its own folder beside the repo (`../jambo-shaurya-sim`, a git worktree). Web work stays in the main folder. Never reset, stash, clean or force-push. Merging and pushing are Shaurya's to do.
- A run writes an observed layer and a hidden layer (`simulate/observations/`). Nothing from the hidden layer, no hidden rate or weight from a store's profile (such as `weekly_visits` or `size_weights`), and no run id, event id, sequence number or seed, may become a model feature. The columns a model may see are the list `FEATURE_ALLOWLIST` in `observations/features.py`.
- A forecast made at a cutoff sees only rows with `available_at` before it. A row available exactly at the cutoff is left out. Rows are only ever added: a correction is a new row and never changes an old one.
- Observed rows are numbered by themselves (`obs-000001`). Do not number them with the hidden events: a gap would show that a shopper left with nothing.
- The order of events depends only on the events (time, then kind, then id), never on the order they were handed in. The same case must give the same rows in any batch.
- Generated files go under `ml/data/synthetic_v1/` and are never committed.
- The stand-in store and the two-size case are in `ml/tests/core/sim_fixture.py`, and stay in tests. Test files in `ml/tests/` need names that differ across folders (there is a `test_run.py` in `backtest/`), so the simulator's start with `test_sim_`.
- **One seed belongs to one split** (leak audit, Dec 27, `ml/docs/leak-audit-2026-12-27.md`). Two runs made from the same seed give each other's lost shoppers away, and a short run is the start of the same seed's longer run. Never give both to one model or put them on both sides of a train and test split. Hold out whole seeds, not stores of one run. The code that loads exports for a model must call `exports_that_share_a_seed` (`simulate/export.py`) on its whole list and refuse when it finds a pair: nothing calls it yet (audit, Dec 28: two runs of one seed under two buying rules name 31% to 38% of the shoppers who left with nothing).
- **A seed used for testing is large and random** (128 random bits) and is not stored where a model can read it. A small seed can be found by trying seeds.
- **Give a model an export, never a run folder.** A run folder has the hidden tables, the manifest and the seed in every row's `run_id`. `python -m jambo_ml.simulate.export` writes only what a store could hand over at a given moment.
- **`style_id` is not a feature across stores.** `style-7` in one store has nothing to do with `style-7` in another. Runs made before Ishnoor's `e9d8ea3` (05:05 on Dec 27, 2026) also gave one style number the same hidden trend in every store.
- Make a dataset with `uv run python -m jambo_ml.simulate.generate`, from committed code (a clean checkout such as `../jambo-sim-datagen`), never from a folder with uncommitted edits. Each run has a `run_report.md`. `ml/docs/data-card-synthetic-v1.md` describes every table and assumption, and a test keeps it in step with the code.
- Values the world's generators do not make are chosen by the runtime, marked INTERIM in the code and written to each run's manifest under `interim`. Do not add one without marking it.
- **The first 90 days of a run are a store finding its feet** (Dec 27, 2026): 28% to 47% of first choices go unmet in the first two months against 12% to 18% from March to December (round 14, four seeds: 16.5%, 18.1%, 14.4%, 11.6%). The measured cause is opening stock spread evenly over items that sell unevenly. Every run's `run_report.md` has the table by month. Do not test or train a forecast on those days until the founders decide otherwise. The baselines' five test dates in a 365-day run are already after them.
- **The owner (`WorldBackOffice` in `assembly_back_office.py`) may only use what `Visible` shows**, and what it wrote down itself on earlier evenings. The count of in-stock days for buying works that way (`stock_aware_buying`). Every effect has a switch in `WorldOptions` (`assembly.py`), which becomes a `--no-...` flag, a line in the manifest and a row in the data card by itself. A test fails if the card misses one.
- **Scoring against true demand reads the hidden layer** (`experiments/demand_scores.py`, `--score-against-demand`). It runs only after every forecast is saved, and its scores go to `demand_scores.csv`, never into the leaderboard. A model can lower that score by forecasting more of everything, so compare it with the best baseline times one number too.
- Group by year and month, never by month alone, and use the store's own day: a 365-day run that starts on Jan 5 ends in the next January, and adding those four days to the first January made a wrong number in three documents.
- **Measure on the four development seeds (42, 7, 11, 23), never on one.** On the same code seed 7 had 42% of first choices not met where seed 42 had 36%, and a night of statements about "the data" were about seed 42 only. None of the four may ever be a test seed.
- **Do not compare two middle values (medians) to say how late or how large something is.** Suppliers promise 7, 14 or 28 days, so a median jumps from one to the next when a few orders move: "28 days where 14 were promised" was really a wait 1.3 times the promise. Compare order by order: the share that came late, and by how many days.
- **Before telling Ishnoor's session why something happens, measure the cause and not only the symptom.** His session acts on a handoff within minutes. A wrong reason sent at 07:12 on Dec 27 had to be corrected at 07:30.
- **A trial that changes a rule in `world/` is made in a scratch copy and never committed.** Say so in the handoff, restore the copy, and send him the numbers. The rule on the branch is his.
- **A request's day is the store's own day, never the date of its UTC time** (Dec 27, 2026). The hidden `outcomes` table has only `at` (UTC), and 8% to 14% of requests fall on another UTC day because a North American evening is already tomorrow in UTC. Convert `at` to the store's time zone first. The generator (`choice.py`) and the run report both use the store's day. A by-hand spike table joined by the UTC day was off by up to a point.
- **Sentences about a table get checked like the table** (Dec 27, 2026). An independent recheck found 514 of 516 table cells right and eight sentences about them wrong or too strong: "costs nothing else" (18 stores got worse), "the worst store stays" (it was a different store), "the only month above". Before writing "only", "every", "nothing else" or "stays", measure that exact claim, per store and not only per group. Work out a range or a difference from the unrounded numbers, not from rounded table cells. After a morning of measurements, have an agent that did not write them re-measure the numbers and the sentences.
- When several agents work in the simulator folder at once, commit by path and check the commit on a clean copy before pushing: another agent's half-finished lines in a shared file (the data card above all) can ride along in `git add`.
- **VN2 is the real dataset that stays closed** (Shaurya, Dec 27, 2026; it may be exchanged later by a decision recorded in `docs/DECISIONS.md`). Never download, open, read or summarise the VN2 Inventory Planning Challenge, or the Hugging Face bundle `LemeBase/hackathon-retail-sets` that contains it, and never use a number derived from it, until the simulator, the model and the scores are frozen. If a task seems to need it, stop and ask.
