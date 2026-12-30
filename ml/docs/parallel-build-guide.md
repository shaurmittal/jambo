# Jambo • Parallel build guide for the retail simulator

**Ishnoor + Codex and Shaurya + Claude Code** | 27 December 2026 | Working agreement v1

Give this whole file to Claude Code in Shaurya’s Jambo checkout. The first block is the instruction to execute. The remaining sections define the work and the tests. Apart from the existing repo layout and the store interface marked implemented below, these are proposed engineering decisions for this build.

## Shaurya’s first Claude Code session

> Work in shaurmittal/jambo as Shaurya’s development assistant. Read this guide fully. Start S1 now in an isolated worktree. Inspect the local state first, including unpushed work. Follow the repository’s coding and safety conventions. Preserve existing changes. Never reset, stash, clean or force-push another session’s work.
>
> Deliver a runnable Python simulation of one store with two sizes, deterministic customer requests, finite stock, and separate observed and hidden outputs. Write and run acceptance tests A–D below. Use an in-memory fixture until Ishnoor’s module is integrated. Keep the fixture in tests. Do not implement a second business generator. If the existing local ML harness already solves part of this, reuse it and identify the commit it depends on.
>
> Finish S1 with a summary of changed paths, test results, any local dependencies missing on GitHub and the smallest next integration step. Leave merging and publishing to Shaurya unless he instructs you otherwise. Do not start model training, alter the web app, or block on Ishnoor finishing his engines.

### Start safely on Shaurya’s Mac

The shared base at inspection was `3fb76f5` on `main`. Run from the repo root. Review the output before creating a worktree.

```bash
git remote -v
git fetch origin
git status --short --branch
git branch -avv
git worktree list
git log --oneline --branches --not --remotes=origin
git log -1 --oneline origin/main
```

If the remote matches, the branch is new and the sibling path is free, use:

```bash
git worktree add -b shaurya/simulation ../jambo-shaurya-sim origin/main
cd ../jambo-shaurya-sim
```

If that branch already has a worktree, use it. For an existing remote-only branch use `git worktree add --track -b shaurya/simulation ../jambo-shaurya-sim origin/shaurya/simulation`. Preserve any local-only harness in its original checkout. Agree which commits to bring over before depending on it. Avoid copying uncommitted work. Keep web development in the original checkout.

Read `CLAUDE.md`, `.claude/rules/ml.md`, `docs/STATUS.md`, `docs/05-roadmap.md` and `docs/06-ml-plan.md`. Inspect any newer local instructions. GitHub at the base above reports M4 complete and ML-0 unstarted. That snapshot cannot tell us what is on Shaurya’s laptop.

**Resolve the training policy separately.** At this base the ML rule prohibits synthetic training, and the model plan proposes pooling store data. S1 only tests simulator code. Shaurya owns a separate documentation change before training. Align the ML rule, plan, roadmap and status around synthetic-only training for this experiment, frozen inference, public evaluation, and no merchant training or pooling. Retain time splits, baselines, seed tracking, licensing checks and confidentiality. Record the experiment as unproven. Do not revive the two discarded simulators.

## Who builds what

One shared world advances through time. The eight numbers below identify responsibilities, not the order in which to finish the engines. A single writer owns each changing record.

| Engine | Owner and proposed module | Job and boundary | Test that matters |
|---|---|---|---|
| 1. Business and assortment | Ishnoor · `world/business.py` and `world/catalog.py` | Store profiles, assigned assortment, style and colour, ordered size options, launches, costs, initial units. Hand opening stock to the core once. | A size never offered differs from a stocked size that sold zero. |
| 2. Environment | Ishnoor · `world/environment.py` | Local calendar, holidays, closures, weather and shocks. Emit factors and timing. | Turning an effect off gives a neutral factor. No walk-ins during closures. |
| 3. Shopper behaviour | Ishnoor · `world/shopper.py` | First choice preferences, substitution ranking, willingness to leave, response assumptions and return intent. | An unavailable first choice can lead to a substitute or no purchase, never two sales. |
| 4. Demand | Shaurya · `demand/` | Generate visits over time, bursts, conversion and first-choice requests using the shopper rules. Apply each effect once. | Given identical offers, changing inventory alone leaves first choices unchanged. |
| 5. Merchant decisions | Ishnoor · `world/merchant.py` | Use visible past sales, recorded units, budget and open orders to propose buys, markdowns and counts. Include delayed or skipped decisions. | A manager cannot order using tomorrow’s demand or hidden stock. |
| 6. Supply | Ishnoor · `world/supply.py` | Validate packs and minimums, simulate promised and actual deliveries, late or partial fills and cancellations. | A split shipment cannot deliver the same unit twice. |
| 7. Finance | Ishnoor · `world/finance.py` | Derive invoices, payments, refunds, credits and cash from posted events. Amounts in integer cents per currency. | Paying one invoice in two parts settles it once. Returns reduce cash only when refunded. |
| 8. Inventory and observations | Shaurya · `inventory/` and `observations/` | Own physical inventory, recorded inventory, checkout, returns, loss, recording errors, counts and the two output layers. | Hidden loss can make recorded units positive when the shelf is empty. |

**Shaurya also owns the shared runtime** in `core/`, including event ordering, typed interfaces, batch runs, storage, validation and later the forecasting harness. That is why the engine count is uneven. Ishnoor owns the assumptions register and scenario review. Both review interface changes. Start with engines 1, 4 and 8. The remaining engines can initially return neutral values.

### File ownership

All module paths above are relative to `ml/src/jambo_ml/simulate/`.

- **Ishnoor** on `ishnoor/simulation` owns only `world/`, `ml/tests/world/` and the proposed `ml/docs/world/`. No shared package setup or orchestration.
- **Shaurya** on `shaurya/simulation` owns other simulator paths, `ml/tests/core/`, integration tests, package initializers above `world/`, `ml/pyproject.toml`, lockfile, and CI. He owns shared plans and the final integration branch.
- **A third session from 27 Dec 2026: Ishnoor + Claude Code** on `ishnoor/checks` owns only the new `realism/`, `ml/tests/realism/` and `ml/docs/realism/`. It checks what the simulator makes (the same files on a second machine, the gap to real data, how much stores differ) and edits nothing else. Its brief is `ml/docs/checks-session-brief.md`. Shaurya decided this on 27 Dec; everything above still holds.
- A shared interface change starts with one example input and expected output. Shaurya adds the compatible type or adapter first. Ishnoor then adopts it and both run the same test before removing the old interface. No imports from the runtime into the business generator.
- Keep generated files under ignored `ml/data/synthetic_v1/`. Keep small hand-authored test cases in test code. Never commit bulk data, credentials or merchant records.

## Interface available today

Ishnoor’s branch contains the [store generator](https://github.com/shaurmittal/jambo/blob/b58cd199098b29dc209e23f7657ca3f2f87e6513/ml/src/jambo_ml/simulate/world/business.py) and [tests](https://github.com/shaurmittal/jambo/blob/b58cd199098b29dc209e23f7657ca3f2f87e6513/ml/tests/world/test_business.py). To inspect without changing branches, run `git show origin/ishnoor/simulation:ml/src/jambo_ml/simulate/world/business.py` after fetching. The module only requires Python’s standard library.

```python
from jambo_ml.simulate.world.business import business

profile = business(seed=42, index=0)
assert profile.store_id == "store-0"
assert profile.segment == "apparel"
assert profile.currency == "CAD"
assert profile.timezone == "America/Toronto"
assert (profile.open_hour, profile.close_hour) == (10, 18)
assert profile.weekly_visits == 267
assert len(profile.size_weights) == 5
```

The frozen Store object also exposes `weekend_weight` (about 1.885 here) and a tuple of positive size probabilities summing to one. Use a structural Python Protocol or pass attributes explicitly so a fixture can stand in until integration. The two-size S1 case bypasses visit and size sampling and injects explicit requests. Test the full profile separately.

| Field | Meaning and current assumptions |
|---|---|
| seed, index | Integer seed and nonnegative store index. Store IDs repeat across runs. Use run ID plus store ID for joins. Pin Python version and record generator revision. |
| segment | Equal draws of apparel and footwear. Five or seven ascending size positions respectively. Actual size labels belong to the catalog. |
| currency, timezone | Uniform draw across USD paired with New York or Los Angeles and CAD paired with Toronto or Vancouver. |
| open_hour, close_hour | Local start inclusive 8–11 and end exclusive 17–21, both uniform integers. Later overrides belong to the environment. |
| weekly_visits | Equal chance of 30–149, 150–599 or 600–2,400, then a uniform integer within the band. Expected visits in an ordinary week. Never treat this as units sold. |
| weekend_weight | Equal choice of 1, a uniform 0.4–0.95 or a uniform 1.1–3.0. For a seven-day week divide expected visits by 5 + 2 × weight for weekday volume. Multiply that daily volume by weight on weekends. Apply closure shocks afterwards. |
| size_weights | Flat, peaked or mirrored profiles. Center spans positions 1 through count minus 2, width 0.65–2.2. Mirrored peaks may overlap. These are hidden preferences, never observed size shares. |

All ranges above are engineering assumptions. They are deliberately varied and have no claim to representing North American retailers. This first module generates profiles only. Keep the latent rates, weights, simulation IDs and random seeds out of model features.

## Parallel milestones

| Checkpoint | Ishnoor + Codex | Shaurya + Claude | Shared exit condition |
|---|---|---|---|
| I1 / S1 | Store generator delivered. Next add catalog and opening inventory with missing sizes and staggered launches. | Set up or reuse uv, pytest and Ruff. Build the clock, request injection, checkout and separate outputs. | Both sides pass their own tests independently. |
| I2 / S2 | Add calendar and shopper choice. Expose neutral and extreme settings. | Generate arrivals and first-choice demand, plug in the actual profiles, add scenario replay. | Run one week end to end. Every request has one outcome. |
| I3 / S3 | Add merchant and supplier decisions, packs, lead times, markdown and return scenarios. | Add receipt processing, inventory errors, recounts, return handling and time-aware data exports. | Two stores run for 90 days. Inventory reconciles by variant and day. |
| I4 / S4 | Add finance, data card and edge-case review. | Stream batches to Parquet, validate schema, measure memory and prepare benchmark adapters. | Repeat a run, compare outputs and explain failures before scaling. |

### Runtime contract for S1

Shaurya owns these proposed interfaces. Keep the first implementation small. Use one variant ID for one style, colour and size. Every event carries run ID, store ID, event ID, UTC event time, and a stable sequence number. Visible records also carry the time they became available. Derive local dates using the store’s timezone. Record seed, Python version, code revision and scenario settings in a separate run manifest.

1. Initialize inventory once. Apply due deliveries and restockable returns at their actual arrival time. Apply published price and assortment changes when effective.
2. Generate requests before checking availability. Each request has one first-choice variant, quantity one and a ranked list of acceptable alternatives. Empty alternatives mean walk away if unavailable. Use separate random streams for requests, choice, supply and errors. Never use Python’s process-dependent hash for seeding.
3. The core attempts the first item and then alternatives in order, changing physical stock exactly once on success. Commit an observed sale only for the item actually sold. Handle delayed POS recordings separately. Reject duplicate event IDs.
4. At close, record stock snapshots and let merchant policies read only visible information. A submitted order changes on-order units. Only a receipt changes physical stock. Never apply later corrections retroactively to earlier model inputs.
5. For equal timestamps process receipts, price changes, requests, then counts in deterministic sequence order within each group. Record physically lost units separately from corrections to recorded stock.

**Observed output** includes sale ID, store, sold variant, timestamp, available time, units, paid price, currency and separately recorded inventory snapshots. Event and run identifiers are for joins only. A missing stock snapshot stays unknown.

**Hidden output** includes first choice, fulfilled variant or null, substitution, walk-away, physical balances and cause of discrepancy. Keep a private mapping from request to sale. Never expose unfulfilled request IDs in observed data. Use an explicit allowlist for forecast features. Hidden labels can be joined as synthetic training targets only after policy alignment.

### Acceptance tests for Claude

| Test | Input | Required result |
|---|---|---|
| A. Shortage | Start with size 8 × 1 and size 9 × 1. Three shoppers request size 8. Only shopper two accepts size 9. | First-choice demand for 8 is 3. POS sells one of each. One substitution, one lost store sale, two unmet first choices. Both balances end at zero. |
| B. Availability counterfactual | Replay A with three size 8s and one size 9. Keep the injected requests identical. | Three size 8 sales, zero substitutions, zero walk-aways, one size 9 left. |
| C. Reproducibility | Run the same case twice. Change batch order and add an unrelated store. | Same original store events and totals, ignoring run metadata. No cross-store stock changes. |
| D. Information boundary | Add a late correction tomorrow and mutate a hidden preference. Rebuild yesterday’s features from the same visible prefix. | Identical features. A row available exactly at the forecast cutoff is excluded. No hidden fields in the feature schema. |

For later cases require physical closing units = opening + receipts + sellable returns − sales − losses, with explicit transfer terms if enabled. Recorded stock has its own ledger. A count corrects the record without creating physical units. A shopper who substitutes still completes one transaction. Never count the substitution as a lost store sale.

## Integration and review

Shaurya can start immediately with fixtures. When both branches are ready, push the reviewed S1 commits to Shaurya’s branch. From a clean checkout, fetch again. For a new disposable integration worktree, run the following from the repository root. If any branch or directory already exists, inspect and reuse it safely or choose a fresh name.

```bash
git fetch origin
git worktree add -b integration/sim-v1 ../jambo-sim-check origin/shaurya/simulation
cd ../jambo-sim-check
git merge --no-ff --no-edit origin/ishnoor/simulation
cd ml
uv sync --dev
uv run ruff check src tests
uv run ruff format --check src tests
PYTHONPATH=src uv run pytest -q
```

These integration commands assume S1 has configured the uv project with Ruff and pytest as development dependencies. Resolve conflicts with the file owner. Never force-push. If the merge conflicts, stop before running tests and resolve in this temporary worktree. Run one integration test that imports the actual generator, verifies the seed-42 example and simulates an ordinary week from that profile. Keep the injected two-size tests as separate regression cases. Review the integrated changes in a pull request before merging to main. Neither founder edits the other’s branch.

**End each session with a short handoff** giving branch, commit, pushed or local status, files changed, tests run and any failure, interface changes and next dependency. A commit on one laptop is invisible to the other until pushed. If the interface stays stable both people can keep moving independently.

## What earns a larger run

Start with 2 stores × 7 days. Move to 2 × 90, then 32 × 365 as a resource test on a 16 GB laptop. These are debugging checkpoints, not training-size estimates. Write one batch at a time. Record wall time, peak memory, disk per store-year, share of zero-sales periods, stockout duration, substitution rate, size concentration and variation by store. Include a scenario with each optional effect disabled. Inspect distributions by segment and extreme cases before increasing volume. Keep the data card explicit about assumptions, unsupported behaviours and parameter sources.

### First research question after integration

Can a frozen model trained only on generated examples forecast next week’s style-colour sales on unseen real stores? Separately ask how well it estimates demand when sales are capped by stock. Real sales during stockouts cannot establish true lost demand.

- Start with weekly sales and score in-stock periods separately. For demand recovery, use known synthetic truth and deliberately masked in-stock real periods as a proxy. Label that proxy clearly. Verify public data fields, availability timing and usage terms before evaluating. Do not fabricate sizes or unavailable fields.
- Use Mendeley and other eligible retail data for evaluation. Reserve one real dataset untouched for final testing. Freeze generator, model and metrics before opening that holdout. Keep development results separate. Never feed these datasets into the synthetic training run.
- Compare on identical rolling forecast dates against recent averages, a seasonal baseline where history permits, Croston-style forecasts and an eligible frozen pretrained model. Report a separately fitted real-history comparator only where allowed, clearly labelled as a research comparison. Score median absolute errors in units or mean absolute error, bias, quantile loss and interval coverage by store and sales volume. Record experiments in the project leaderboard.
- Synthetic success is a simulator check. Recommend the best validated approach per task for a read-only pilot, including a simple fallback when evidence is weak. Keep markdown lift, lost demand and staffing claims separate from the weekly sales result. Owner approval remains required.

**First coordination point:** Shaurya sends the S1 commit and the four test outcomes. Ishnoor sends the catalog interface and an opening-stock example. Agree the variant IDs and units before connecting checkout. Neither founder needs to finish all eight engines before that meeting.

