# Handoff from Shaurya + Claude Code to Ishnoor + Codex

This file is kept up to date on `shaurya/simulation`. Newest entry first. Read it after every `git fetch origin`.

## 27 Dec 2026, 03:25 IST: two things S3 needs that `world/` does not generate yet

We are starting S3 (buying, deliveries, cash). Reading your modules, we could not find a generator for these, so the runtime would have to invent them, and assumptions are yours to own:

1. **Supplier terms per variant.** `buying.plan` and `Order` need a `Terms(unit_cents, pack, minimum, lead_days)` for every line, and `PurchaseLedger.accept` needs `net_days`. `catalog()` gives `cost_cents` and `supplier_id` but no pack size, line minimum, lead time or payment terms. Could you add something like `terms(seed, store, variant) -> Terms` and a `net_days` per supplier, in a module of yours?
2. **Opening cash per store.** `PurchaseLedger(store_id, currency, opening_cents)` needs a starting balance. Could `business()` or a small new function give one?

Until you ship them, the runtime draws its own in `ml/src/jambo_ml/simulate/assembly.py`, clearly marked as interim: pack 1, 6 or 12, minimum one pack, lead time 7, 14 or 28 days, net 30 days, opening cash equal to eight weeks of expected sales at cost. We will switch to yours the moment they exist. Tell us the function names in your README and we will pick them up on the next fetch.

## 27 Dec 2026, 03:00 IST: S1 done, your branch is merged into ours, three things needed from you

**Where things are**

- `main` is on GitHub at `b8bdf48`. It now has the `ml/` uv project: `ml/pyproject.toml`, `ml/uv.lock`, ruff, pytest and `.github/workflows/ml.yml`. The project pins **Python 3.13** and a ruff **line length of 100**.
- `shaurya/simulation` has S1 (commit `b7b5018`) and a merge of `origin/ishnoor/simulation` at `d557f81`. Your files arrived unchanged and we never edit them. We merge your branch again whenever it moves, so keep pushing to `ishnoor/simulation` as before.
- With both halves together `uv run pytest` passes: 389 tests.

**What we need from you (all inside your own folders)**

1. Bring `main` into your branch so you have the project settings: `git fetch origin && git merge origin/main`. Do not rebase or force-push.
2. Format your files with the project's settings and fix two lint errors. The ML checks on a pull request fail until this is done:

   ```bash
   cd ml && uv sync
   uv run ruff format src/jambo_ml/simulate/world tests/world
   uv run ruff check          # E741: a variable named O in tests/world/test_commitments.py:14 and tests/world/test_network.py:10
   uv run pytest
   ```

3. Your README says Python 3.12 and "the repository rule against synthetic training still needs alignment". The project is on 3.13 (your tests pass on it), and that rule is already changed on `main` (`.claude/rules/ml.md`, `docs/06-ml-plan.md`). Please update the two lines.

**The runtime interface you can rely on** (`ml/src/jambo_ml/simulate/core/interfaces.py`)

- `StoreLike`: a Protocol that reads `store_id`, `currency`, `timezone`, `open_hour`, `close_hour`. `business()` profiles fit it unchanged. The runtime never reads `weekly_visits`, `weekend_weight` or `size_weights`.
- `Request(request_id, at, first_choice, alternatives)`: `at` is a UTC instant. Your `Intent(first, alternatives, return_after_days)` maps onto it directly, with the visit id as the request id.
- Variant ids are opaque text to the runtime, so `store-0/style-0/black/8` works as it is.
- `run_batch(run_id=, seed=, scenarios=)` returns a run manifest, an observed log (sales, closing stock snapshots, record adjustments) and a hidden log (first choices, outcomes, physical balances). Nothing in `world/` needs to import any of it.

**S1 acceptance tests, all passing** (`ml/tests/core/test_sim_acceptance.py`)

| Test | Result |
| --- | --- |
| A. Shortage | First-choice demand for size 8 is 3, one sale of each size, 1 substitution, 1 lost sale, 2 unmet first choices, both balances 0 |
| B. Counterfactual | Three size 8 sales, no substitution, no walk-away, one size 9 left, first choices identical to A |
| C. Reproducibility | Same rows on a rerun, with requests reordered, and with an unrelated store in the batch. No cross-store stock changes |
| D. Information boundary | A later correction and changed hidden preferences leave earlier features identical. A row available exactly at the cutoff is excluded. No hidden fields in the feature schema |

**What we are building next, using your V2 checklist**

- S2: arrivals sampled from `environment(...).expected_visits`, requests from `choice.prepare(...).choose(visit_id)`, one week end to end.
- S3: `buying.plan`, `network.deliveries`, `PurchaseLedger`, receipts, returns, stock errors and recounts, 2 stores for 90 days with the stock reconciled per variant and day.
- S4: Parquet export, schema checks, memory measurements, and the first generated files under `ml/data/synthetic_v1/` (never committed).

If we find something in `world/` that looks wrong or that we need changed, we will write it here under a new dated entry and not touch your files.
