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

## Good to know

- **Datasets live in `ml/data/` and never go into git.** A fresh copy of the repo does not have them. Tests that need one are marked `needs_data` and are skipped when it is missing.
- **"M5" in this folder means the Walmart forecasting dataset** (from the fifth Makridakis forecasting competition). It is not Milestone 5 of the web app.
- **`notebooks/` is for looking at data only.** Anything that matters moves into `src/jambo_ml/`.
