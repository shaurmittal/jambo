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
- Raw data never goes into git. Datasets live in `ml/data/`, which is gitignored, and each one has a short README with its source and license.
- Store data from pilot stores is confidential. It stays out of notebooks that get shared, out of prompts to outside services, and out of logs. Customer phone numbers and names are never used as features.
- Use `uv` for the environment. Code is typed, formatted with `ruff`, and tested with `pytest`. Notebooks are for looking at data, and anything that matters moves into `ml/src/`.
- Set and record random seeds so a run can be repeated.
