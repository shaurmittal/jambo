# Jambo's forecasting work

This folder is where Jambo learns to predict what a store's customers will want. It is written in Python and is separate from the web app: nothing here runs when someone opens the site.

The plan, and the ideas behind it, are in [docs/06-ml-plan.md](../docs/06-ml-plan.md).

## Set it up once

1. On a Mac, run `brew install libomp`. LightGBM, the library that trains our models, uses it to work on several processor cores at once, and macOS does not come with it. Without it, LightGBM fails to load.
2. From inside this folder (`cd ml`), run `uv sync`. It gets the right Python and the exact library versions listed in `uv.lock`, and puts them in `ml/.venv/`.

## Commands

Run these from inside `ml/`.

| Command              | What it does                                          |
| -------------------- | ----------------------------------------------------- |
| `uv sync`            | Installs everything, or catches up after a change     |
| `uv run pytest`      | Runs the tests                                        |
| `uv run ruff check`  | Looks for mistakes in the code without running it     |
| `uv run ruff format` | Tidies the layout of the code (it rewrites the files) |

`uv run` means "run this with the project's own Python", so there is nothing to switch on first.

To add a library, use `uv add <name>`. Commit both `pyproject.toml` and `uv.lock` afterwards.

## How a forecast is tested

We cannot wait a month to find out whether a forecasting method is any good, so we test it on the past. This is called a **backtest**. The code is in `src/jambo_ml/backtest/` and `src/jambo_ml/metrics/`.

**Cut-off.** The date we pretend is today. With a cut-off of March 10, the method sees sales up to March 9 and forecasts from March 10 on. We already know what happened, so we can compare.

**Fold.** One cut-off together with the days to forecast after it. We use several, because a method can get lucky once. For example, with 7-day forecasts and data that ends on March 31, three folds are:

| Fold | Learns from      | Forecasts      |
| ---- | ---------------- | -------------- |
| 0    | up to March 10   | March 11 to 17 |
| 1    | up to March 17   | March 18 to 24 |
| 2    | up to March 24   | March 25 to 31 |

**No peeking.** A method may only use what was known before the cut-off. Suppose we forecast March 11 and one of the inputs is "average sales in March". That average includes March 11 itself, so the test looks great and the method fails in a real store, where the rest of March has not happened yet. The backtest code never hands over the sales of the test days. A test also changes every sale after the cut-off and checks that the forecast stays the same. One thing it cannot check: a column that was worked out from later days before the backtest started. Whoever builds a column has to get that right.

**The scores.** Say boots sold 1, 2 and 5 pairs on the last three days before the cut-off. In the next two days they sold 5 and 1, and we forecast 3 and 5. Our errors are 2 and 4.

- **MASE** (mean absolute scaled error) divides our average error by how much sales used to change from one day to the next. The changes were 1 and 3, which is 2 on average. Our average error is 3, so MASE is 3 / 2 = **1.5**. Lower is better and 0 is perfect. Above 1 means our errors were bigger than those of someone who, in the past, guessed each day would equal the day before.
- **RMSSE** (root mean squared scaled error) does the same with every number multiplied by itself, so one big miss costs more than several small ones. Errors: (4 + 16) / 2 = 10. Changes: (1 + 9) / 2 = 5. Then 10 / 5 = 2, and the square root of 2 is about **1.41**. Lower is better.
- **Bias** says whether we are too high or too low overall. We forecast 3 + 5 = 8 and 5 + 1 = 6 were sold, so bias is (8 - 6) / 6 = **+0.33**: 33% too high. Close to 0 is best. Misses in opposite directions cancel out, so a bias of 0 does not mean the forecasts are good. Read it next to the other two.

Zeros before a product's first sale are ignored, because it was probably not on sale yet. A product whose past sales never changed has nothing to divide by, so it gets no MASE or RMSSE. The results say how many products that was.

Beware of products that sell on few days. For something that sells one pair every ten days, forecasting 0 every day gets a better MASE than forecasting the true average of 0.1. RMSSE puts those two the right way round, and bias shows the problem at once (-1.0, which is 100% too low). Never pick a method on MASE alone.

**The four-week miss** looks at the total of 28 days and not at each day. Say we forecast 10 boots and 6 sandals for the next four weeks, and 7 boots and 8 sandals sell. We missed by 3 and by 2, which is 5 of the 15 pairs that sold: a miss of **33%**. Lower is better, 0% is perfect, and a forecast of nothing gets 100%. Days of one product make up for each other, and products do not. We need it next to the daily scores because one shoe sells 0 or 1 on most days, and which of the two is mostly chance. That chance hides how good a forecast is. Over four weeks much of it evens out, and four weeks of one item is close to what an owner has to know to reorder.

**WRMSSE** (weighted RMSSE) gives one score to all the forecasts together. It is the score the M5 competition used, so it lets us check our results on the Walmart data against published ones. It adds products up in several ways, called **levels** (the whole business, each store, each department, down to each product in each store), and works out an RMSSE for every total. Within a level, a total counts by its share of the revenue in the last 28 days before the cut-off. The final score is the plain average of the levels. Adding up matters because misses can cancel: if we forecast one boot too many and one sandal too few, each product is wrong but the store's total is right. Lower is better and 0 is perfect.

## The M5 data, and how to look at it

M5 is daily sales of Walmart products from 2011 to 2016. We practise on it until we have data from real stores. The terms allow non-commercial use only, and the data may not be passed on (see `data/m5/README.md`).

`load_m5("CA_1", "FOODS_3")` in `src/jambo_ml/data/m5.py` loads one store and one department as one table, with one row per product and day: the units sold, the price, and what the calendar says about that day. Rows from before a product's first sale are dropped, because it was most likely not on sale yet.

To see what is in it, run this from inside `ml/`:

```bash
uv run python notebooks/look_at_m5.py --store CA_1 --dept FOODS_3
```

It takes a few seconds and writes six charts and a `summary.md`, which explains the numbers in words, into `reports/m5_CA_1_FOODS_3/`. That folder stays out of git, because the charts are made from M5 data. Start with `summary.md`.

## The baselines

A baseline is a simple method that a real model has to beat. If a model cannot do better than "the same as last week", it is not worth running. They are in `src/jambo_ml/models/baselines.py`.

Two words first. The **cut-off** is the date we pretend is today. **Smoothing** means keeping a running average that moves a little towards each new day's sales, so recent days count more than old ones.

| Name | What it does | When it is a sensible guess, and when it fails |
| --- | --- | --- |
| `zero` | Forecasts 0 every day. | Never sensible. It shows what the scores look like for a useless forecast. |
| `naive` | Repeats the last day before the cut-off. | Fine for tomorrow when sales are steady. If the last day was a busy Sunday, it expects a Sunday every day. |
| `seasonal_naive_7` | Repeats the last week, weekday for weekday. | Good when Saturdays look like Saturdays. One odd week (a holiday, an empty shelf) is copied into every week of the forecast. |
| `seasonal_naive_364` | Repeats the same week last year. 364 days is 52 whole weeks, so weekdays match. A product with less than 364 days of history uses `seasonal_naive_7`. | Good for things that follow the time of year, such as winter boots. It knows nothing about the last few months, so it misses a product that has grown or faded. |
| `moving_average_28` | Uses the average of the last 28 days for every day. | Steady and hard to fool. It gives a quiet Tuesday and a busy Saturday the same number, and is slow to notice a change. |
| `weekday_average_4w` | Uses the average of the last four Mondays for Mondays, and so on. | Keeps the weekly pattern, and one odd day counts for only a quarter. It is also slow to notice a change, and knows nothing about the time of year. |
| `moving_average_28_weekend` | `moving_average_28`, with one number per store for how much busier or quieter its weekends have been, over every day so far. All the store's products get that same week. | A whole store shows its week far more clearly than one product does. It misses a product whose own week differs from its store's. Over four weeks it adds up to the same total as `moving_average_28`. |
| `ses` | Simple exponential smoothing: one flat number, the smoothed average on the last day. The library picks how fast it moves for each product. | Like the moving average, but it adapts to each product. It has no weekly pattern either. |
| `auto_ets_7` | Fits several kinds of smoothing, with and without a trend and a weekly pattern, and keeps the one that suits each product best. | The most flexible of these. It is by far the slowest, and it can take a short rise or fall for a trend and carry it on into the forecast. |
| `croston` | For products that sell rarely. Smooths "how many when it sells" and "how many days between sales" separately, then divides the first by the second. | Sensible for something that sells a few times a month. It only learns on days with a sale, so when a product stops selling, the forecast never comes down. |
| `tsb` | Like `croston`, but smooths the chance of a sale each day. | Better when products can die, because the forecast sinks with every day without a sale. A long quiet spell can make it give up on a product too early. |

To run them all on one store and one department (about 3 to 4 minutes, nearly all of it `auto_ets_7`) and add the results to `results/leaderboard.csv`:

```bash
uv run python -m jambo_ml.experiments.m5_baselines --store CA_1 --dept FOODS_3
```

Add `--only naive,ses` to run some of them, and `--results-dir <folder>` to try something without touching the real leaderboard. Commit your code first. The leaderboard notes which commit ran, and the command warns you when there are changes it cannot name.

To read the leaderboard, best run first:

```bash
uv run python -m jambo_ml.experiments.show
```

It shows the newest run of each model and settings. Add `--all` for every run.

## The store simulator (first step)

A simulator is a program that plays out a made-up store, so that we know things a real store never records: what each shopper wanted before they saw the shelf. The founders are building one together. The working agreement is in [docs/parallel-build-guide.md](docs/parallel-build-guide.md): Ishnoor writes the made-up businesses in `src/jambo_ml/simulate/world/`, and everything else under `src/jambo_ml/simulate/` is the runtime that moves a store through time.

The first step (called S1 in the guide) runs one store that sells one boot in two sizes. The shoppers' requests are written out by hand in the tests. Nothing is random yet.

A run writes two layers, and keeping them apart is the point:

| Layer | What it holds | Who may read it |
| --- | --- | --- |
| **Observed** (`observations/observed.py`) | What the store's own systems would show: each sale, the recorded stock at closing time, and changes made to the record. | A forecast, but only the rows that were available before the moment it is made. |
| **Hidden** (`observations/hidden.py`) | The truth: what each shopper asked for first, whether they took something else or left, and what was really on the shelf. | Tests, and later the scoring of a model. Never a model's inputs. |

An example. The store has one size 8 and one size 9. Three shoppers ask for a size 8, and only the second would also take a 9. The till shows two sales, one of each size. The hidden layer shows that three people wanted a size 8: one got it, one took the 9 instead (a **substitution**), and one left with nothing (a **lost sale**). A forecast trained on the till alone would learn that size 8 sells one pair.

Where things are:

| File | What it does |
| --- | --- |
| `core/interfaces.py` | The shapes handed in: a store, a shopper's request, an adjustment to the record, and a store's scenario. |
| `core/clock.py` | When each business day opens and closes, from the store's time zone. |
| `core/ordering.py` | The one order events are processed in: by time, then kind, then id. |
| `core/run.py` | `run_batch`, which runs every store and returns both layers and the run manifest. |
| `inventory/ledger.py` | The stock, as two counts: what is on the shelf and what the record says. |
| `inventory/checkout.py` | A shopper gets the first choice, or the best alternative on the shelf, or nothing. |
| `observations/features.py` | The table a forecast may be shown, built only from observed rows that were available in time. |

The tests are in `tests/core/`. `test_sim_acceptance.py` holds the guide's four acceptance tests, A to D, and is the best place to start reading.

## Good to know

- **Datasets live in `ml/data/` and never go into git.** A fresh copy of the repo does not have them. Tests that need one are marked `needs_data` and are skipped when it is missing.
- **"M5" in this folder means the Walmart forecasting dataset** (from the fifth Makridakis forecasting competition). It is not Milestone 5 of the web app.
- **`notebooks/` is for looking at data only.** Anything that matters moves into `src/jambo_ml/`.
