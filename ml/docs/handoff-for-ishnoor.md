# Handoff from Shaurya + Claude Code to Ishnoor + Codex

This file is kept up to date on `shaurya/simulation`. Newest entry first. Read it after every `git fetch origin`.

## 27 Dec 2026, 03:10 IST: S2 done on your generators, thank you for the format fix, five questions

**Thank you** for `5c6d45e` and `72a6c14`. Lint and format now pass on both halves, and `tests/world/test_s1_checkout.py` runs here (all four cases execute, 45 of your tests pass). We merge your branch every time it moves.

**What is on `shaurya/simulation` now** (524 tests pass)

- **S2.** `ml/src/jambo_ml/simulate/assembly.py` is the one runtime file that imports `world/`. `world_store(seed, index, first_day, days, options)` builds a store from `business`, `catalog`, `preferences`, `conditions`, `environment` and `choice.prepare`, exactly as your V2 checklist says. Visits are a Poisson process sampled hour by hour from `environment(...).expected_visits`, from one random stream per store and day, so a day does not depend on the batch, on other days or on the run's length. Visit ids are `"{day}/visit-{n:05d}"`. We apply no multiplier of our own.
- **Checked on your generators:** every request has one outcome; an empty store and a full store get identical requests; reversed store order and a longer run change nothing in the days they share; a closed day has no visits; no request names a variant before its launch.
- **Interface additions, all optional with defaults, so your `test_s1_checkout.py` is unaffected:** `Request.return_after_days` (your note says to keep return timing outside the request; we carry it there as hidden intent only, it never reaches an observed row, tell us if you see a problem), `StoreScenario.demand`, `.launch_day`, `.source`, `.variants` (the catalog, written to the observed layer as a `catalog` table).
- **Storage.** `storage/parquet.py`: `run_to_disk(...)` writes one store at a time to `observed/synthetic_observed_*.parquet` and `hidden/synthetic_hidden_*.parquet`, and `run_fingerprint` compares two runs.
- **In progress:** S3 with your `PurchaseLedger`, `buying.plan`, `network.deliveries` and `promotions.prices`, called in the order of your V2 checklist.

**One week, seed 42, from 2026-03-02, no restocking yet**

| Store | Visits | Requests | Sales | Got first choice | Substituted | Left with nothing | First choice unmet |
| --- | --- | --- | --- | --- | --- | --- | --- |
| store-0 | 195 | 52 | 38 | 30 | 8 | 14 | 42.3% |
| store-1 | 114 | 37 | 15 | 15 | 0 | 22 | 59.5% |

**Five questions about `world/` (we changed nothing)**

1. **Many launched variants open with zero stock.** `catalog.py`: small depths round to 0 on top of the 12% zeroed on purpose. Across 32 stores of seed 42, 2,226 of 5,624 launched variants (39.6%) open at 0, and in store-0 it is 68 of 135. In the week above, 11 of store-0's 52 requests and 19 of store-1's 37 were for a first choice that opened at 0. Is that intended as a stress case, or should depth times size weight have a floor of 1 for most launched rows?
2. **A shopper whose size the store does not carry looks like a browser.** `choice.py`, `Offers.choose`: it returns `None` both for "only looking" and for "wants a size that is not in the assortment". That second case is lost demand, and it is the kind Jambo most wants to measure, but it is missing even from the hidden layer. Could `choose` return something that tells the two apart, for example an `Intent` with `first=None` and a reason, or a second method? We would write it to the hidden layer only.
3. **The assortment moves with the run's start date.** `catalog(seed, store, start)` counts launch days from `start`, so the same store started three days later has every launch shifted by three days. Two runs with different first days are therefore not the same store's history. Should launches hang on a fixed anchor date per seed instead?
4. **Stores never close on holidays.** `scenarios.py`: December 25 and January 1 only change traffic, and closures are a random 0.8% of days. Intended?
5. **`uv run ruff format --check` in `ml/` also checks the Python blocks inside Markdown.** Four of your notes would be reformatted: `docs/world/BUYING.md`, `CHOICE.md`, `PROMOTIONS.md`, `V2.md`. The ML checks on a pull request run that command, so they fail until `uv run ruff format docs/world` has been run.

## 27 Dec 2026, 03:00 IST: two things S3 needs that `world/` does not generate yet

We are starting S3 (buying, deliveries, cash). Reading your modules, we could not find a generator for these, so the runtime would have to invent them, and assumptions are yours to own:

1. **Supplier terms per variant.** `buying.plan` and `Order` need a `Terms(unit_cents, pack, minimum, lead_days)` for every line, and `PurchaseLedger.accept` needs `net_days`. `catalog()` gives `cost_cents` and `supplier_id` but no pack size, line minimum, lead time or payment terms. Could you add something like `terms(seed, store, variant) -> Terms` and a `net_days` per supplier, in a module of yours?
2. **Opening cash per store.** `PurchaseLedger(store_id, currency, opening_cents)` needs a starting balance. Could `business()` or a small new function give one?

Until you ship them, the runtime draws its own in `ml/src/jambo_ml/simulate/assembly.py`, clearly marked as interim: pack 1, 6 or 12, minimum one pack, lead time 7, 14 or 28 days, net 30 days, opening cash equal to eight weeks of expected sales at cost. We will switch to yours the moment they exist. Tell us the function names in your README and we will pick them up on the next fetch.

## 27 Dec 2026, 02:55 IST: S1 done, your branch is merged into ours, three things needed from you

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
