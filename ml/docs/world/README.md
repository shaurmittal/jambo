# Current integration guide

Start with the [current handoff](HANDOFF.md) for the latest integration status.

| Task | Guide |
| --- | --- |
| Inspect optional assumptions and limitations | [Data card supplement](OPTIONAL-RULES.md) |
| Replay markdowns for fixed visitors | [Price replay and repeatable audit](PRICE.md) |
| Change traffic, style mix and store operations | [Store rules](MECHANISMS.md) |
| Give each supplier its own delivery, billing and payment habits | [Supplier habits](SUPPLIER-HABITS.md) |
| Give each owner habits of their own | [Owner habits](OWNER-HABITS.md) |
| Give each store demand habits of its own, and each region trends without a grid | [Demand habits](DEMAND-HABITS.md) |
| Bring in new styles through the year | [Collections](COLLECTIONS.md) |
| Give each store seasons, closed holidays, a week and good and bad months | [Calendar](CALENDAR.md) |
| Let owners see the seasons coming, some well, some badly, some not at all | [Season view](SEASON-VIEW.md) |
| Let owners drop slow items from the range | [Range drops](RANGE-DROPS.md) |
| Keep the stock about level over a year, and open with enough money | [Level shelves](LEVEL-SHELVES.md) |
| Give a store shoppers of different kinds, and people who only try on | [Shopper types](SHOPPER-TYPES.md) |
| Let owners cancel an order that is late | [Late orders](LATE-ORDERS.md) |
| Mark down a whole shoe, and not size by size | [Style markdowns](STYLE-MARKDOWNS.md) |
| Judge the shoe and not its sizes, take more off later, or let it run out | [Markdown steps](MARKDOWN-STEPS.md) |
| Choose from what is there, and not ask for a shoe that is gone | [On the wall](ON-THE-WALL.md) |
| Take the next size of the same shoe | [Next size](NEXT-SIZE.md) |
| Cut the hours of the staff after a loss | [Cuts hours](CUTS-HOURS.md) |
| The people of a shop, their shifts, and who comes and goes | [People](PEOPLE.md) |
| A floor that can be full, and shoppers who leave because nobody is free | [Busy floor](BUSY-FLOOR.md) |
| Better and worse sellers, and new ones who learn | [Able staff](ABLE-STAFF.md) |
| Mistakes that come when it is busy | [Stretched](STRETCHED.md) |
| Boxes that wait until somebody unpacks them | [Boxes wait](BOXES-WAIT.md) |
| An owner with only so much time in an evening | [Owner evenings](OWNER-EVENINGS.md) |
| A belief that is told against the average shoe | [Fair beliefs](FAIR-BELIEFS.md) |
| Owners who try to save the shop: what they see, what they try, and how it fails | [Rescues](RESCUES.md) |
| Asking the landlord and the suppliers for more time | [Asks for time](ASKS-FOR-TIME.md) |
| Winning shoppers back with messages and events | [Wins back](WINS-BACK.md) |
| What an owner takes out of the shop to live on | [Owner pay](OWNER-PAY.md) |
| The smallest and the largest shop of the world | [Shop limits](SHOP-LIMITS.md) |
| How many boxes an owner buys | [Nearest box](NEAREST-BOX.md) |
| On which evenings an owner orders | [Order days](ORDER-DAYS.md) |
| An adviser with a short list, and how far the owner trusts it | [Adviser](ADVISER.md) |
| How often stock is counted | [Stock counts](STOCK-COUNTS.md) |
| Rent and staff as shares of what is sold, and which shops are new | [Costs of sales](COSTS-OF-SALES.md) |
| How a new shop begins | [New openings](NEW-OPENINGS.md) |
| How many boxes come on time, by kind of brand | [Supplier kinds](SUPPLIER-KINDS.md) |
| Seasonal hits: who orders one again, and what the brand still has | [Hits again](HITS-AGAIN.md) |
| A card or a credit line for a month or two | [Credit line](CREDIT-LINE.md) |
| A range that is on the shelf when the run begins | [Steady start](STEADY-START.md) |
| Orders for a season, months ahead | [Season orders](SEASON-ORDERS.md) |
| Shoes that run small or large | [Runs small](RUNS-SMALL.md) |
| Prices that go up with a new list | [Price rises](PRICE-RISES.md) |
| A brand's smallest order | [Smallest order](SMALLEST-ORDER.md) |
| Pairs in the wrong box, and a till that is wrong on the first day | [Wrong boxes](WRONG-BOXES.md) |
| Pairs rung up as another size | [Wrong rings](WRONG-RINGS.md) |
| What is ordered on one evening comes in one box | [Shipments](SHIPMENTS.md) |
| A landlord who takes less rent for a time | [Lower rent](LOWER-RENT.md) |
| What the founders told us, beside the world as it is now | [Beside the answers](BESIDE-THE-ANSWERS.md) |
| Why shoppers do not get what they wanted: a count | [Why missed](WHY-MISSED.md) |
| Half sizes, wide fits, and sizes for men, women and children | [Size runs](SIZE-RUNS.md) |
| What the till files a style under, the weeks before school, and how hard the winters are | [Departments](DEPARTMENTS.md) |
| When new goods come, and in which months they are wanted | [The trade's calendar](TRADES-CALENDAR.md) |
| A sale that never ends is only a lower price | [Used to a sale](USED-TO-A-SALE.md) |
| Bring a pair back for another size | [Exchanges](EXCHANGES.md) |
| Suppliers that have none left, or stop making a shoe | [Supplier stock](SUPPLIER-STOCK.md) |
| Let shoppers stay away after an empty shelf | [Lost shoppers](LOST-SHOPPERS.md) |
| Let shoppers learn to wait for a markdown | [Patient shoppers](PATIENT-SHOPPERS.md) |
| Let shoppers come back for a size that was gone | [Comes again](COMES-AGAIN.md) |
| Let stores pay rent and wages, and go broke | [Fixed costs](FIXED-COSTS.md) |
| Let a shopper buy two things | [Baskets](BASKETS.md), after this [proposal](BASKETS-PROPOSAL.md) |
| Make stores smaller and mid-sized shops with a few of each size, and many suppliers | [Breadth](BREADTH.md) |
| Size first buys by what the store sells | [Catalog habits](CATALOG-HABITS.md#first-buys-that-follow-what-the-store-sells) |
| Give each store catalog habits of its own: price level, price endings, opening cover, buyer's eye, suppliers, colours | [Catalog habits](CATALOG-HABITS.md) |
| Evaluate supplier discounts, size surplus and cash | [Carton quotes](SUPPLIERS.md#optional-mixed-size-orders) |
| Compare first-buy carton policies | [Matched annual trials](CARTON-TRIAL.md) |
| Match a bill and hold an overcharge | [Purchase commitments](COMMITMENTS.md#optional-supplier-bill-matching) |
| Audit receipt errors and settlement timing | [Invoice audit](INVOICE-AUDIT.md) |
| Reproduce the earlier development comparisons | [Results](RESULTS.md) |

**Shaurya and Claude Code** — start with the [V2 integration checklist](V2.md) for mixed promotions, lifecycle weights, shared purchasing budgets, initial buys and supplier shocks. The V1 instructions below remain usable for comparison.

## Verify the S1 checkout boundary

In a checkout containing both S1 and world, run from ml/ with the shared pyproject.toml and uv.lock. The world-only branch uses the separate commands below. Shared-runtime tests skip when their dependencies are absent. Verify that they execute in a combined checkout.

```bash
uv run ruff check src/jambo_ml/simulate tests/core tests/world
uv run ruff format --check src/jambo_ml/simulate tests/core tests/world
uv run pytest -q -rs tests/core tests/world
```

See [V2 checkout mapping](V2.md#s1-checkout-mapping) for the exact request, inventory and price fields.

# Retail world v1 • integration guide and assumptions

Branch `ishnoor/simulation` • Python 3.13 • standard library at runtime • pytest for tests

## Start here on Shaurya's laptop

Fetch the branch from any Jambo checkout. To inspect this snapshot independently of an active worktree, use an unused sibling directory.

```bash
git fetch origin
git worktree add --detach ../jambo-world-check origin/ishnoor/simulation
cd ../jambo-world-check/ml
PYTHONPATH=src uv run --no-project --python 3.13 --with pytest pytest -q tests/world
PYTHONPATH=src uv run --no-project --python 3.13 python -m jambo_ml.simulate.world.audit
```

For joint testing, bring these changes into a separate integration branch based on Shaurya's work. No shared runtime files, package initializers or lockfiles are required from this branch. Use the public functions below. The executable example in `tests/world/test_world_contract.py` injects a confirmed sale and a recorded snapshot. Replace those fixtures with the core's observed events. Never use the audit as the arrivals engine.

## One store and one request

```python
from datetime import date
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.environment import environment
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.shopper import preferences, shopper

seed, start = 42, date(2026, 1, 1)
store = business(seed, 0)
rows = catalog(seed, store, start)
policy = preferences(seed, store)
day = start
traffic = environment(seed, store, day, conditions(seed, store, day))
assert len(traffic.expected_visits) == store.close_hour - store.open_hour
if any(traffic.expected_visits):
    request = shopper(seed, store, day, "visit-001", rows, policy)
```

1. Build each catalog once. Initialize physical units once from opening_units. Missing rows mean sizes never offered. Zero units on a launched row mean an offered size with no opening inventory. Future launches have zero stock and need a scheduled receipt or initial buy from the runtime. A launch alone creates no units. Version 1 has no automatic retirement or launch buys.
2. Namespace IDs by run. A variant ID already includes store, style, colour and size. Group by store, style_id and color for weekly forecasts. Use size_index for ordering. Never infer order from label sorting.
3. Interpret expected_visits as the mean number of visits in each local hour starting at first_hour. The runtime samples actual arrivals. Apply no additional calendar multipliers. Use environment without conditions for neutral weather, event and holiday effects. Pass seasonal=False and hourly=False to disable annual and hourly variation. Set weekend_weight to 1 for neutral weekends.
4. Call shopper once per arrival with a stable unique visit ID. Supply the full ranged selection including empty shelves. Never filter by availability. None means no request, including a desired size missing from the entire selection. Otherwise attempt first then alternatives in order, stopping after one sale. Record unmet first choice separately from store-level walk-away. A return delay only applies following a purchase. The runtime decides actual receipt condition and refund posting.
5. In the merchant module, construct Snapshot from records available at decision time. Use 28 completed days for sold_28d, elapsed days since the last sale or launch if never sold, and unreserved budget. The caller excludes unlaunched products. Pass supplier Terms to decide. Recount is advisory. Markdown is a proposed absolute discount in basis points, with zero meaning no new proposal. Apply accepted prices once. The shopper discount input affects a whole supplied selection. It cannot estimate individual price effects in a mixed-price assortment.
6. On acceptance, reserve budget and increment outstanding units before evaluating the next line. Call supply once per Order with a globally unique order_id per line. Only Order.promised is available at placement. Schedule returned events privately. On the due date decrement outstanding by received plus cancelled, add only received to stock, and release or settle the reservation. Deduplicate by event_id. A cancellation cannot create an invoice.
7. Open one Ledger per store and currency. Use globally distinct event IDs within a ledger and positive integer cents. Sale and refund reference the same unique sale-line ID. Invoice, payment and credit reference a unique invoice ID including supplier. Convert confirmed sales, refunds and settled payments into postings in chronological order. The ledger rejects duplicates. Invoice amount and credits affect payables, payments affect both cash and payables. due_through includes arrears. Cash can be negative. No taxes, FX, accrual accounting or automatic payment policy are assumed.

## Assumptions register

All ranges are deliberately chosen stress scenarios. No merchant, benchmark or historical frequency estimates were used. Uniform draws and equal choices apply unless specified. Pin Python, seed, code revision, start date and arguments in each run manifest.

| Module | Synthetic settings |
|---|---|
| business | Apparel XS–XL or footwear 6–12. Four currency/timezone pairs. Open 8–11, close 17–21 local. Initial weekly visits in three bands 30–149, 150–599, 600–2400, then a [traffic floor](V2.md#traffic-and-recount-controls) based on base conversion. Weekend multiplier 1, 0.4–0.95 or 1.1–3.0. Flat, peaked or mirrored size weights with width 0.65–2.2 and center between positions 1 and count minus 2. |
| catalog | Default 24 styles per store, 1–3 colours, four possible supplier IDs. Cost 500–12,000 cents, price 1.35–3.5 times cost. First style launches on day zero. Others launch 1–180 days earlier, on day zero or 1–60 days later. Keep one anchor size. Omit other sizes at 0%, 15% or 40%. Scale [opening depth](V2.md#opening-depth) to expected store volume, apply the buyer’s estimated size share and 0.3–1.7 noise, use stochastic rounding and independently zero 12% of launched rows. |
| environment and scenarios | Annual amplitude zero or 0.1–0.65. Weekday-specific hourly peaks with 15% flat probability. Peak at 10–90% of opening window and width 8–32%. Optional regional three-day weather index from −1 to 1 with exposure −0.35, 0, 0.5 or 0.9. Holiday multiplier 0.55, 1, 1.8 or 3.5 on Jan 1, Dec 25–26 and July 1 in Canada or July 4 in US. Closure probability 0.8% daily. Shock probability 2.5% with factors 0.1, 2 or 6. |
| shopper | Conversion 5–65%. Response zero or 0.2–4 applied as conversion × (1 + response × discount fraction), capped at one. First choice uniform among eligible variants of one sampled size. Substitution disabled or 10–95%, up to three same-size alternatives, same style preferred. Return probability 0–40%, delay 1–30 days. |
| merchant | Direct decide defaults to seven-day reviews, 10% skipped. Generated buyers use [adaptive replenishment](BUYING.md#adaptive-replenishment). Target covers lead time and one review interval at recent sales pace, with a [one-unit floor](BUYING.md) for established variants. Deduct recorded and incoming units, round up for line minimum and pack. Skip unaffordable orders. Negative recorded units prompt recount. Positive stock prompts a [pace-based recount](V2.md#traffic-and-recount-controls) by 28 quiet days and a 0%, 15%, 25% or 40% proposal at 60 days. |
| supply | Default line minimum and pack one, promised lead time seven days. Late probability 25% with 1–28 extra days. Split probability 20% on lines larger than one, remainder 1–14 days later. Final cancellation probability 5%. Splits may break packs. |
| finance | Posting rules are deterministic. Opening cash, settlement dates, payment amounts and invoice terms come from the caller. No trained cash forecast. |

## Checkpoint and limitations

With seed 42, 32 stores and 365 days from 2026-01-01, the audit generated 8,340 variants, 1,154 already launched with zero opening stock, 2,716 future launches, 91 closures and 283 open days with shocks. One artificial probe per open day produced 4,221 requests from 11,589 probes. Of those requests 1,305 had alternatives and 687 had conditional return intent. These counts describe the software only. They are neither transaction totals nor real retail estimates.

Shaurya owns realized demand, checkout, inventory reconciliation, time-aware observations, Parquet export and feature isolation. Keep latent profiles, future events, shopper intents and physical balances out of features. Model training and real-data evaluation have not run. The newer main branch documents the synthetic pretraining experiment. Confirm that the relevant rules and evaluation plan are present before any training.
